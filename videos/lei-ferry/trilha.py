# Trilha leve e otimista, sintetizada (sem direitos autorais). 96 BPM, Dó maior: C - G - Am - F
import numpy as np, wave, sys
SR=48000; DUR=91.0; BPM=96; beat=60/BPM; bar=4*beat
t_all=np.arange(int(SR*DUR))/SR
out=np.zeros((len(t_all),2))
def midi(n): return 440*2**((n-69)/12)
def env(n,a,r):
    e=np.ones(n); A=int(a*SR); R=int(r*SR)
    e[:A]=np.linspace(0,1,A); e[-R:]*=np.linspace(1,0,R); return e
def add(sig,start,pan=0.0,g=1.0):
    i=int(start*SR)
    if i>=len(out): return
    j=min(len(out),i+len(sig)); s=sig[:j-i]*g
    out[i:j,0]+=s*(1-pan)/1.0; out[i:j,1]+=s*(1+pan)/1.0
chords=[[48,52,55,60,64],[43,47,50,55,59],[45,48,52,57,60],[41,45,48,53,57]]
rng=np.random.default_rng(7)
nbars=int(DUR/bar)+1
for b in range(nbars):
    t0=b*bar; ch=chords[b%4]
    # pad
    n=int(bar*SR*1.05); t=np.arange(n)/SR
    pad=sum(np.sin(2*np.pi*midi(m)*t+0.3*np.sin(2*np.pi*0.3*t))+0.5*np.sin(2*np.pi*midi(m)*1.003*t) for m in ch[1:])
    add(pad*env(n,0.6,0.6)*0.035,t0)
    # baixo
    for k in (0,2):
        n=int(beat*1.8*SR); t=np.arange(n)/SR
        add(np.sin(2*np.pi*midi(ch[0]-12)*t)*np.exp(-t*1.5)*0.18,t0+k*beat)
    # arpejo (pluck), entra depois da abertura
    if t0>=bar:
        seq=[ch[2]+12,ch[3]+12,ch[4]+12,ch[3]+12]*2
        for k,m in enumerate(seq):
            n=int(beat*0.9*SR); t=np.arange(n)/SR
            s=(np.sin(2*np.pi*midi(m)*t)+0.3*np.sin(2*np.pi*2*midi(m)*t))*np.exp(-t*6)
            add(s*0.05,t0+k*beat/2,pan=0.4*(-1)**k)
    # bumbo suave e chimbal, a partir do 3º compasso
    if t0>=2*bar and t0<DUR-bar:
        for k in range(4):
            n=int(0.25*SR); t=np.arange(n)/SR
            f=50+80*np.exp(-t*30)
            add(np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*12)*0.22,t0+k*beat)
            n2=int(0.06*SR); hh=rng.standard_normal(n2)*np.exp(-np.arange(n2)/SR*60)
            hh=np.diff(hh,prepend=0)
            add(hh*0.02,t0+k*beat+beat/2,pan=0.3)
# acorde final sustentado
n=int(4*SR); t=np.arange(n)/SR
add(sum(np.sin(2*np.pi*midi(m)*t) for m in chords[0][1:])*np.exp(-t*0.8)*0.04,DUR-4.2)
# fade in/out
fi=int(1.0*SR); fo=int(3.0*SR)
out[:fi]*=np.linspace(0,1,fi)[:,None]; out[-fo:]*=np.linspace(1,0,fo)[:,None]
out/=np.abs(out).max()*1.12
w=wave.open(sys.argv[1],"wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
