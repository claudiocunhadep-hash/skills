# Trilha instrumental leve e alegre (violão dedilhado + marimba + baixo + chocalho), sintetizada do zero.
import numpy as np, sys, wave
SR=44100; BPM=104; beat=60/BPM; DUR=float(sys.argv[1]) if len(sys.argv)>1 else 45
N=int(SR*(DUR+2)); L=np.zeros(N); R=np.zeros(N)
rng=np.random.default_rng(7)
def hz(m): return 440*2**((m-69)/12)
def pluck(m, dur=1.6, bright=0.5):
    f=hz(m); p=int(SR/f); buf=rng.uniform(-1,1,p)
    buf=np.convolve(buf,np.ones(3)/3,'same')*bright+buf*(1-bright)
    n=int(SR*dur); out=np.zeros(n)
    for i in range(n):
        out[i]=buf[i%p]; buf[i%p]=0.4985*(buf[i%p]+buf[(i+1)%p])
    return out*np.linspace(1,0.6,n)
cache={}
def gtr(m):
    if m not in cache: cache[m]=pluck(m)
    return cache[m]
def marimba(m, dur=0.9):
    t=np.arange(int(SR*dur))/SR; f=hz(m)
    return (np.sin(2*np.pi*f*t)+0.25*np.sin(2*np.pi*4*f*t)*np.exp(-t*25))*np.exp(-t*5)
def bass(m, dur):
    t=np.arange(int(SR*dur))/SR; f=hz(m)
    env=np.minimum(1,t*80)*np.exp(-t*2.2)
    return (np.sin(2*np.pi*f*t)+0.3*np.sin(4*np.pi*f*t))*env
def shaker(dur=0.07):
    n=int(SR*dur); x=rng.normal(0,1,n); x=np.diff(np.concatenate([[0],x]))
    return x*np.exp(-np.arange(n)/SR*60)
def add(sig, t, g, pan=0.0):
    i=int(t*SR); s=sig[:max(0,N-i)]*g
    L[i:i+len(s)]+=s*(1-pan)/1.0; R[i:i+len(s)]+=s*(1+pan)/1.0
# I - vi - ii - V em Ré maior (D, Bm, Em7, A7)
chords=[(50,[62,66,69,74]),(47,[62,66,71,74]),(52,[62,64,67,71]),(45,[61,64,67,69])]
mel=[78,76,74,76, 74,71,73,74, 71,74,76,79, 76,73,74,None]
bar=4*beat; nb=int(DUR/bar)+1
for b in range(nb):
    root,notes=chords[b%4]; t0=b*bar
    add(bass(root,bar*0.9),t0,0.35); add(bass(root+7,beat*1.2),t0+2.5*beat,0.2)
    pat=[0,2,1,3,2,1,3,2]
    for k,ix in enumerate(pat):
        add(gtr(notes[ix]),t0+k*beat/2,0.22,pan=-0.3)
    for k in range(8):
        add(shaker(),t0+k*beat/2+(0.02 if k%2 else 0),0.05 if k%2 else 0.03,pan=0.4)
    if b>=2:
        for k in range(4):
            m=mel[(b%4)*4+k]
            if m: add(marimba(m),t0+k*beat,0.16,pan=0.25)
out=np.stack([L,R],1)[:int(SR*DUR)]
fade=int(SR*1.5); out[-fade:]*=np.linspace(1,0,fade)[:,None]; out[:int(SR*0.3)]*=np.linspace(0,1,int(SR*0.3))[:,None]
out/=np.abs(out).max()*1.12
w=wave.open(sys.argv[2] if len(sys.argv)>2 else 'trilha.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
