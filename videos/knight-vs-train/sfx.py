import numpy as np, wave
from scipy.signal import butter, sosfilt
SR=44100; N=int(28.4*SR); T=np.arange(N)/SR; rng=np.random.default_rng(7); out=np.zeros(N); mus=np.zeros(N)
def bp(x,lo,hi): return sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),x)
def lp(x,f): return sosfilt(butter(2,f,'low',fs=SR,output='sos'),x)
def add(buf,t,x,g=1):
    i=int(t*SR); n=min(len(x),N-i); buf[i:i+n]+=g*x[:n]
def t_(d): return np.arange(int(d*SR))/SR
def env(pts): return np.interp(T,[p[0] for p in pts],[p[1] for p in pts])
def clang(f,d=0.9,seed=0):
    t=t_(d); r=np.random.default_rng(seed)
    x=sum(a*np.sin(2*np.pi*f*k*t+r.random()*6)*np.exp(-t*(4+k*1.5)) for k,a in [(1,1),(2.32,.8),(3.87,.6),(5.41,.45),(7.1,.3),(9.6,.2)])
    return (x+bp(r.standard_normal(len(t)),2500,9000)*np.exp(-t*70)*2)/3
def boom(d=1.8,f0=95,f1=32):
    t=t_(d); f=f1+(f0-f1)*np.exp(-t*7); return np.tanh(2.2*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*2.6))+lp(rng.standard_normal(len(t)),900)*np.exp(-t*7)*1.6
def crash(d=1.1):
    t=t_(d); g=np.zeros(len(t))
    for _ in range(26): i=int(rng.random()**2*0.6*SR); m=min(3000,len(t)-i); g[i:i+m]+=np.exp(-np.arange(m)/700)*rng.random()
    return bp(rng.standard_normal(len(t)),500,6500)*g
def whoosh(d=0.45):
    t=t_(d); return bp(rng.standard_normal(len(t)),500,3500)*np.sin(np.pi*t/d)**3
def horn(d):
    t=t_(d); e=np.minimum(1,t/.06)*np.minimum(1,(d-t)/.18)
    x=sum(np.tanh(1.8*np.sin(2*np.pi*f*t+.3*np.sin(2*np.pi*5*t))) for f in (311,370,466,622))/4; return lp(x,2600)*e
def pluck(f,d=.5): t=t_(d); return (np.sin(2*np.pi*f*t)+.3*np.sin(2*np.pi*f*4*t)*np.exp(-t*25))*np.exp(-t*9)
# train bed
rum=lp(rng.standard_normal(N),130)*6+bp(rng.standard_normal(N),200,900)*.5
e=env([(0,.12),(1.8,.55),(1.84,.0),(8.2,0),(8.25,.5),(10.85,.55),(10.9,.3),(12.75,1.1),(12.96,.5),(15.6,.6),(18.4,.6),(18.45,0),(19.97,0),(20,.6),(22.2,.7),(23.15,1.1),(23.3,.22),(25.8,.18),(25.85,.15),(28.4,.55)])
out+=rum*e*.5
for a,b,p,g in [(8.3,10.8,.32,.2),(13.2,18.4,.3,.13),(20,23.2,.24,.2),(23.3,25.8,.3,.07)]:
    x=a
    while x<b:
        for o in (0,.085): add(out,x+o,bp(rng.standard_normal(3000),300,2200)*np.exp(-np.arange(3000)/500),g*2)
        x+=p
add(out,8.3,horn(.5),.10); add(out,12.05,horn(.75),.26); add(out,22.3,horn(.7),.2)
add(out,2.76,clang(620,1,1),.4); add(out,2.55,whoosh(.3),.5)
for i,x in enumerate((3.98,4.32,4.65)): add(out,x,clang(1150+i*170,.5,i+3),.22); add(out,x-.16,whoosh(.2),.35)
add(out,5.45,whoosh(.35),.5); add(out,5.71,clang(330,1.3,9),.5); add(out,5.71,boom(.8),.35)
add(out,12.96,boom(2.2),.85); add(out,12.96,clang(240,1.6,11),.6); add(out,12.96,crash(),.7)
add(out,15.65,boom(.9,70,38),.3); add(out,18.86,crash(1.0),.9); add(out,18.86,boom(.9),.45)
for b in range(4): add(out,20+b*.625,boom(.45,75,40),.32)
for x in (1.70,10.75,15.5,19.85,23.05): add(out,x,whoosh(.3),.35)
add(out,25.87,pluck(520,.25)+pluck(1040,.25),.25)
# music: quiet pulse, dropped for the 'But' and the impact, playful for the snail
B=60/112/2; notes=[55,55,65.4,55,82.4,55,73.4,65.4]
for i in range(int(28.4/B)):
    x=i*B
    if 7.95<x<8.35 or 12.6<x<13.4 or 23.0<x<25.8: continue
    t=t_(.3); f=notes[i%8]; add(mus,x,np.tanh(2*np.sin(2*np.pi*f*t)+.6*np.sin(4*np.pi*f*t))*np.exp(-t*9),.13)
    if i%4==2: add(mus,x,bp(rng.standard_normal(2600),5000,12000)*np.exp(-np.arange(2600)/500),.12)
    if i%2==0: add(mus,x,pluck(notes[(i//2)%8]*8,.35),.035)
for i,f in enumerate([523,659,784,659,587,698,880,698,523,784]): add(mus,23.28+i*.25,pluck(f,.35),.09)
r=wave.open('audio/vo.wav'); sr=r.getframerate(); v=np.frombuffer(r.readframes(r.getnframes()),np.int16)/32768.
if r.getnchannels()==2: v=v[::2]
v=np.interp(np.arange(int(len(v)*SR/sr))/SR,np.arange(len(v))/sr,v); vo=np.zeros(N); n=min(N,len(v)); vo[:n]=v[:n]; vo/=np.abs(vo).max()
g=np.sqrt(lp(vo**2,8).clip(0)); duck=1-.6*np.clip(g/.12,0,1)
fx=np.tanh((out*.55+mus*.9)*duck)
fade=np.minimum(1,(28.4-T)/.12)
mix=(vo*.85+fx*.42)*fade; mix/=np.abs(mix).max()/.95
wave_=wave.open('audio/mix.wav','wb'); wave_.setparams((1,2,SR,0,'NONE','')); wave_.writeframes((mix*32767).astype(np.int16).tobytes())
vr=np.sqrt(np.mean((vo*.85)[g>.05]**2)); fr=np.sqrt(np.mean((fx*.42)[g>.05]**2)); print('voice over fx while speaking dB',20*np.log10(vr/fr))
