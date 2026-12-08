import json, subprocess, os, numpy as np, re
L = [('m1', 'Bom dia, meus amores! Aqui é a dupla mais famosa da internet, mais uma vez no Instagram do nosso deputado! Hoje é sábado, 12 de dezembro. E tem um fato importante nesta data!'), ('f1', 'Em 1901, o inventor italiano Guglielmo Marconi recebeu a primeira mensagem de rádio que atravessou o Oceano Atlântico!'), ('m2', 'O sinal saiu da Inglaterra e chegou do outro lado do mar, numa antena presa a uma pipa. Era só a letra S, em código Morse: três pontinhos!'), ('f2', 'Três pontinhos que abriram caminho pro rádio, pro celular e pra internet sem fio!'), ('m3', 'E hoje a nossa mensagem atravessa o Maranhão inteiro num piscar de olhos!'), ('f3', 'Pois é! Um ótimo sábado pra vocês. Até amanhã, meus amores!')]
FPS=30
for n,t in L:
    open(n+'.txt','w').write(t)
    if not os.path.exists(n+'.mp3'):
        v='pt-BR-AntonioNeural' if n[0]=='m' else 'pt-BR-FranciscaNeural'
        subprocess.run(['edge-tts','--proxy',os.environ['HTTPS_PROXY'],'--voice',v,'--rate','+8%','--text',t,'--write-media',n+'.mp3'],check=True)
def pcm(f):
    r=subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True,check=True)
    return np.frombuffer(r.stdout,np.float32)
t=0.833; plan=[]; env={'m':{},'f':{}}; srt=[]
for n,txt in L:
    a=pcm(n+'.mp3'); dur=len(a)/16000
    hop=16000//FPS; rms=np.array([np.sqrt(np.mean(a[i:i+hop]**2)) for i in range(0,len(a)-hop,hop)])
    nz=np.where(rms>0.01)[0]; a0=t+nz[0]/FPS; a1=t+nz[-1]/FPS
    plan.append([n,t,a0,a1])
    for i,r in enumerate(rms): env[n[0]][int(round(t*FPS))+i]=r
    # subtitles: chunks of ~5 words, timed by character share
    w=txt.split(); chunks=[]; cur=[]
    for x in w:
        cur.append(x)
        if len(' '.join(cur))>=22 or re.search(r'[,.!?]$',x) and len(' '.join(cur))>=12: chunks.append(' '.join(cur)); cur=[]
    if cur: chunks.append(' '.join(cur))
    tot=sum(len(c) for c in chunks); s=a0
    for c in chunks:
        e=s+(a1-a0)*len(c)/tot; srt.append((s,e,c)); s=e
    t=t+dur+0.25
T=t+1.2; N=int(np.ceil(T*FPS))
out={'plan':plan,'T':T}
for k in 'mf':
    arr=np.zeros(N)
    for i,r in env[k].items():
        if i<N: arr[i]=r
    p=np.percentile(arr[arr>0],90) if (arr>0).any() else 1
    arr=np.clip(arr/p,0,1); sm=np.zeros(N); v=0
    for i in range(N): v=max(arr[i],v*0.55); sm[i]=v
    out[k]=[round(float(x),3) for x in sm]
json.dump(out,open('falas.json','w'))
fmt=lambda x:'%02d:%02d:%02d,%03d'%(x//3600,x%3600//60,x%60,round((x%1)*1000)%1000)
open('d12.srt','w').write('\n'.join(f'{i+1}\n{fmt(s)} --> {fmt(e)}\n{c}\n' for i,(s,e,c) in enumerate(srt)))
ins=' '.join(f'-i {n}.mp3' for n,_ in L)
dl=';'.join(f'[{i+2}]adelay={int(p[1]*1000)}|{int(p[1]*1000)},volume=1.6[v{i}]' for i,p in enumerate(plan))
mx=''.join(f'[v{i}]' for i in range(len(L)))
open('mux.sh','w').write(f'''cd "$(dirname "$0")"
sleep 20; while pgrep -f "guara_viagem.py v_d12" >/dev/null; do sleep 20; done
ffmpeg -v error -y -stream_loop 20 -i ../amb.wav -t {T:.2f} -ar 48000 amb.wav
ffmpeg -v error -y -framerate 30 -i ../v_d12/%04d.png -i amb.wav {ins} -filter_complex "[0]scale=1080:1920:flags=lanczos,format=yuv420p,drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:text='☕ Café com Depo':fontsize=44:fontcolor=white:shadowcolor=black@0.6:shadowx=2:shadowy=2:x=(w-tw)/2:y=140:enable='between(t,0.2,3)',subtitles=d12.srt:force_style='FontName=DejaVu Sans,Fontsize=10,Bold=1,PrimaryColour=&H00FFFFFF,OutlineColour=&H00202020,BorderStyle=1,Outline=2,Shadow=1,Alignment=2,MarginV=24'[v];[1]volume=0.35[a];{dl};[a]{mx}amix=inputs={len(L)+1}:normalize=0,loudnorm=I=-14:TP=-1.5,aresample=48000[o]" -map "[v]" -map "[o]" -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart guaras-12-dezembro-radio.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 guaras-12-dezembro-radio.mp4
''')
print(plan, T, N)
