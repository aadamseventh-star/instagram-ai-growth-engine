# Original synthesised sound effects + soft music bed. Usage from a film's sfx.py: from sfxlib import *; m=Mix('film',dur)
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
SR=48000
def tt(d): return np.arange(int(d*SR))/SR
def bp(x,lo,hi): return sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),x)
def lp(x,f): return sosfilt(butter(2,f,'low',fs=SR,output='sos'),x)
def hp(x,f): return sosfilt(butter(2,f,'high',fs=SR,output='sos'),x)
R=np.random.default_rng(7); nz=lambda n:R.standard_normal(n)
def whoosh(d=.4,lo=400,hi=3500): t=tt(d); return bp(nz(len(t)),lo,hi)*np.sin(np.pi*t/d)**3
def pop(f=520,d=.16): t=tt(d); return np.sin(2*np.pi*np.cumsum(f*(1+1.2*np.exp(-t*60)))/SR)*np.exp(-t*28)
def pluck(f,d=.5): t=tt(d); return (np.sin(2*np.pi*f*t)+.3*np.sin(8*np.pi*f*t)*np.exp(-t*25))*np.exp(-t*8)
def ding(f=1400,d=1.1): t=tt(d); return (np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*4)+.25*np.sin(2*np.pi*f*5.4*t)*np.exp(-t*9))*np.exp(-t*4.5)/1.6
def thud(f=80,d=.35): t=tt(d); return np.tanh(2*np.sin(2*np.pi*np.cumsum(f*(.6+.9*np.exp(-t*30)))/SR)*np.exp(-t*11))+lp(nz(len(t)),700)*np.exp(-t*40)*.8
def boom(d=1.8): t=tt(d); f=32+60*np.exp(-t*7); return np.tanh(2.2*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*2.6))
def riser(d=1.5,a=200,b=900): t=tt(d); f=a*(b/a)**(t/d); return (np.sin(2*np.pi*np.cumsum(f)/SR)*.4+bp(nz(len(t)),300,5000)*.5)*(t/d)**2
def tick(f=2600): t=tt(.03); return np.sin(2*np.pi*f*t)*np.exp(-t*190)+hp(nz(len(t)),3000)*np.exp(-t*260)*.4
def clang(f=620,d=.8): t=tt(d); return sum(a*np.sin(2*np.pi*f*k*t+k)*np.exp(-t*(4+k*1.5)) for k,a in [(1,1),(2.32,.8),(3.87,.6),(5.41,.45),(7.1,.3)])/2.6
def splash(d=.9): t=tt(d); x=bp(nz(len(t)),500,6000)*np.exp(-t*5)*(1+.6*np.sin(2*np.pi*9*t)); return x
def bubble(d=.12,f=500): t=tt(d); return np.sin(2*np.pi*np.cumsum(f*(1+3*t/d))/SR)*np.sin(np.pi*t/d)
def step(): t=tt(.07); return lp(nz(len(t)),900)*np.exp(-t*70)*1.6+np.sin(2*np.pi*150*t)*np.exp(-t*60)*.6
def squeak(d=.18,f=1500): t=tt(d); return np.sin(2*np.pi*np.cumsum(f*(1+.35*np.sin(np.pi*t/d)))/SR)*np.sin(np.pi*t/d)*.6
def boing(d=.5,f=180): t=tt(d); return np.sin(2*np.pi*np.cumsum(f*(1+.5*np.sin(2*np.pi*11*t)*np.exp(-t*4)+t))/SR)*np.exp(-t*6)
def zap(d=.25): t=tt(d); return np.sign(np.sin(2*np.pi*np.cumsum(1400*np.exp(-t*9)+80)/SR))*np.exp(-t*10)*.4
def spinner(d,f=5,lo=250,hi=1600): t=tt(d); return bp(nz(len(t)),lo,hi)*(.5+.5*np.sin(2*np.pi*f*t))**2*np.minimum(1,t/.08)*np.minimum(1,(d-t)/.12)
def motor(d,f=140): t=tt(d); g=np.minimum(1,t/.12); p=np.cumsum(f*(.6+.4*g))/SR; return lp(np.sign(np.sin(2*np.pi*p))*.5+np.sin(4*np.pi*p),2200)*g*np.minimum(1,(d-t)/.08)*.5
def crowd(d): t=tt(d); return sum(bp(nz(len(t)),220+90*k,420+150*k)*(.6+.4*np.sin(2*np.pi*(2.1+k*.7)*t+k)) for k in range(5))*.3*np.minimum(1,t/.4)*np.minimum(1,(d-t)/.4)
class Mix:
    def __init__(s,D): s.D=D; s.N=int(D*SR); s.fx=np.zeros(s.N); s.mu=np.zeros(s.N)
    def add(s,t,x,g=1,b=None):
        b=s.fx if b is None else b; i=int(t*SR); n=min(len(x),s.N-i)
        if n>0 and i>=0: b[i:i+n]+=g*x[:n]
    def music(s,bpm,seq,bass,holes=(),g=.05):
        B=60/bpm/2
        for i in range(int(s.D/B)):
            x=i*B
            if any(a<=x<b for a,b in holes): continue
            f=seq[i%len(seq)]
            if f: s.add(x,pluck(f,.45),g,s.mu)
            if i%4==0: t=tt(B*3.5); s.add(x,np.tanh(1.6*np.sin(2*np.pi*bass[(i//8)%len(bass)]*t))*np.exp(-t*2.5),g*1.7,s.mu)
            if i%4==2: s.add(x,hp(nz(2400),6000)*np.exp(-np.arange(2400)/420),g*.45,s.mu)
    def finish(s,fg=.42):
        v,sr=sf.read('audio/vo.wav'); v=v if v.ndim==1 else v[:,0]; v=resample_poly(v,SR,sr); vo=np.zeros(s.N); n=min(s.N,len(v)); vo[:n]=v[:n]; vo/=np.abs(vo).max()
        g=np.sqrt(lp(vo**2,8).clip(0)); duck=1-.55*np.clip(g/.12,0,1); fx=np.tanh((s.fx*.8+s.mu*1.6)*duck)
        t=np.arange(s.N)/SR; fade=np.minimum(1,(s.D-t)/.08)
        L=vo*.85+fx*fg; x=L*fade; x/=np.abs(x).max()/.95; sf.write('audio/mix.wav',np.stack([x,x],1),SR)
        k=g>.05; print('voice over fx+music while speaking: %.1f dB'%(20*np.log10(np.sqrt(np.mean((vo*.85)[k]**2))/np.sqrt(np.mean((fx*fg)[k]**2)))))
