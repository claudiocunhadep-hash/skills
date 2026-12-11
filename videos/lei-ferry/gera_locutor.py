# Narração com voz de locutor: voz mais grave, graves e presença realçados, compressão e um leve eco de estúdio
import json, subprocess, os, sys
d=sys.argv[1]; os.chdir(d); os.makedirs("vozes_loc",exist_ok=True)
falas=json.load(open("falas_locutor.json"))
def dur(f): return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f]))
LOC="highpass=f=70,equalizer=f=120:t=q:w=1:g=5,equalizer=f=3000:t=q:w=1.5:g=3,acompressor=threshold=0.08:ratio=4:attack=5:release=120:makeup=2,aecho=0.8:0.85:28|55:0.12|0.07"
inputs,filt=[],[]
for i,(a,b,t) in enumerate(falas):
    mp3=f"vozes_loc/{i:02d}.mp3"
    subprocess.run(["edge-tts","--proxy",os.environ["HTTPS_PROXY"],"--voice","pt-BR-AntonioNeural","--rate","+8%","--pitch=-7Hz","--text",t,"--write-media",mp3],check=True,capture_output=True)
    off=0.3 if i>0 else 0.1; slot=(b-a)-(0.5 if i>0 else 0.2)-off
    L=dur(mp3); tempo=max(1.0,L/slot)
    print(f"{i:02d} slot={slot:.1f}s voz={L:.1f}s tempo={tempo:.2f}")
    inputs+=["-i",mp3]; ms=int((a+off)*1000)
    filt.append(f"[{i+2}:a]atempo={tempo:.3f},{LOC},adelay={ms}|{ms}[v{i}]")
n=len(falas)
filt.append("".join(f"[v{i}]" for i in range(n))+f"amix=inputs={n}:normalize=0,asplit=2[voz][sc]")
filt.append("[1:a]volume=0.55[m];[m][sc]sidechaincompress=threshold=0.03:ratio=6:attack=40:release=400[md]")
filt.append("[voz][md]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5[a]")
subprocess.run(["ffmpeg","-y","-v","error","-i","src.mp4","-i","trilha.wav",*inputs,"-filter_complex",";".join(filt),
 "-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","192k","-ar","48000","-t","91","Lei_Ferry_locutor.mp4"],check=True)
print("ok")
