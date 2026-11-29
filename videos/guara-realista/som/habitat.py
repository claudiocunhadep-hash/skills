# Som do habitat: gravações reais de guarás (Maranhão e Caroni) + bem-te-vi + mar suave sintetizado
import numpy as np, subprocess, sys, wave, json
SR=44100; T=float(sys.argv[1]); out=sys.argv[2]; plan=json.load(open(sys.argv[3]))['plan'] if len(sys.argv)>3 else []
def load(f):
    r=subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-af','highpass=f=180,afftdn=nf=-30','-f','f32le','-'],capture_output=True,check=True)
    a=np.frombuffer(r.stdout,np.float32).astype(float); return a/ (np.sqrt(np.mean(a**2))+1e-9)
N=int(SR*T); L=np.zeros(N); R=np.zeros(N); rng=np.random.default_rng(3)
def add(a,t,g,pan=0.0,fade=0.4):
    i=int(t*SR); a=a[:max(0,N-i)].copy(); f=min(int(fade*SR),len(a)//2)
    if f>0: a[:f]*=np.linspace(0,1,f); a[-f:]*=np.linspace(1,0,f)
    L[i:i+len(a)]+=a*g*(1-pan); R[i:i+len(a)]+=a*g*(1+pan)
# mar: ruído rosa filtrado com ondas lentas
w=np.cumsum(rng.normal(0,1,N)); w-=np.convolve(w,np.ones(2000)/2000,'same'); w/=np.std(w)
t=np.arange(N)/SR; swell=0.55+0.45*np.sin(2*np.pi*t/7.5)**2
L+=w*swell*0.05; R+=np.roll(w,900)*swell*0.05
# leito: revoada de guarás no Caroni, bem baixinho e em loop
bed=load('xc462230.mp3'); reps=int(np.ceil(N/len(bed)))+1; bed=np.tile(bed,reps)[:N]
add(bed,0,0.045,fade=1.0)
# chamados de guarás do Maranhão e bem-te-vi nas pausas entre as falas
calls=[load('xc943696.mp3'),load('xc1016019.mp3')]; btv=[load('xc248680.mp3'),load('src/Canto_do_Bem-te-vi.ogg')]
gaps=[(0,plan[0][1])] if plan else []
for a,b in zip(plan,plan[1:]): gaps.append((a[3],b[1]))
if plan: gaps.append((plan[-1][3],T))
for k,(a,b) in enumerate(gaps):
    src=btv[k%2] if k%2==0 else calls[(k//2)%2]
    seg=src[int(SR*rng.uniform(0,max(0.1,len(src)/SR-4))):][:int(SR*(b-a+1.2))]
    add(seg,max(0,a-0.2),0.11 if src is btv[k%2] else 0.14,pan=(-0.4 if k%2 else 0.4))
# guarás distantes ao longo de todo o vídeo, bem baixinho
for tt in np.arange(3,T-3,6.5):
    s=calls[int(tt)%2]; o=int(SR*rng.uniform(0,len(s)/SR-3)); add(s[o:o+SR*3],tt,0.035,pan=rng.uniform(-.6,.6))
m=np.stack([L,R],1); f=int(SR*1.5); m[-f:]*=np.linspace(1,0,f)[:,None]; m[:int(SR*.5)]*=np.linspace(0,1,int(SR*.5))[:,None]
m/=np.abs(m).max()*1.12
wv=wave.open(out,'wb'); wv.setnchannels(2); wv.setsampwidth(2); wv.setframerate(SR); wv.writeframes((m*32767).astype(np.int16).tobytes()); wv.close()
