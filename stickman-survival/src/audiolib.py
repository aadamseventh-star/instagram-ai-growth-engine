import numpy as np,sys,wave
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;rng=np.random.default_rng(73)
def bp(x,lo,hi,o=2):return sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x)
def lp(x,f,o=2):return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x)
def hp(x,f,o=2):return sosfilt(butter(o,f,'high',fs=SR,output='sos'),x)
T=lambda d:np.arange(int(d*SR))/SR
nz=lambda d:rng.standard_normal(int(d*SR))
def add(b,t,x,g=1,pan=0):
    i=int(t*SR);
    if i<0 or i>=len(b):return
    x=x[:len(b)-i]*g;b[i:i+len(x),0]+=x*np.sqrt((1-pan)/2)*1.414;b[i:i+len(x),1]+=x*np.sqrt((1+pan)/2)*1.414
def fade(x,a=.003,r=.02):
    n=len(x);a=max(1,int(a*SR));r=max(1,int(r*SR));x=x.copy();x[:a]*=np.linspace(0,1,a);x[-r:]*=np.linspace(1,0,r);return x
def sweep(f0,f1,d,p=1):t=T(d);f=f0+(f1-f0)*(t/d)**p;return np.sin(2*np.pi*np.cumsum(f)/SR)
def drum(f=62,d=.7,cl=.3):t=T(d);return fade(np.tanh(1.6*sweep(f*2.6,f,d,.22)*np.exp(-t*6.5))+cl*bp(nz(d),200,1800)*np.exp(-t*38))
def thud(d=.35,f=95):t=T(d);return fade(sweep(f*2,f,d,.3)*np.exp(-t*13)+.7*bp(nz(d),120,1400)*np.exp(-t*30))
def step(d=.09):t=T(d);return fade(bp(nz(d),300,2600)*np.exp(-t*55)+.5*np.sin(2*np.pi*130*t)*np.exp(-t*50))
def whoosh(d=.4,lo=300,hi=3500,up=True):
    x=nz(d);n=len(x);k=np.linspace(0,1,n);a=bp(x,lo,lo*2.6);b=bp(x,hi*.45,hi);m=k if up else 1-k;return fade((a*(1-m)+b*m)*np.sin(np.pi*k)**1.6)
def shing(d=1.1,f=2100):t=T(d);return fade(sum(np.sin(2*np.pi*f*r*t+i)*np.exp(-t*(3.2+i*1.3))/(1+i*.6) for i,r in enumerate([1,1.47,2.09,2.76,3.6]))*.4+hp(nz(d),5000)*np.exp(-t*26)*.4)
def clang(d=1.2,f=410):t=T(d);return fade(sum(np.sin(2*np.pi*f*r*t+i)*np.exp(-t*(3+i*2))/(1+i*.45) for i,r in enumerate([1,1.52,2.41,3.17,4.3,5.6]))*.5+bp(nz(d),800,6000)*np.exp(-t*60))
def boing(d=.6,f=170):t=T(d);return fade(np.sin(2*np.pi*np.cumsum(f*(1+.5*np.sin(2*np.pi*(15-9*t/d)*t)*np.exp(-t*4)))/SR)*np.exp(-t*5))
def pop(f=600,d=.09):t=T(d);return fade(sweep(f,f*1.9,d)*np.exp(-t*30))
def bell(f=1320,d=1.1):t=T(d);return fade((np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*2.01*t)*np.exp(-t*5)+.25*np.sin(2*np.pi*f*3.02*t)*np.exp(-t*9))*np.exp(-t*4))
def creak(d=.35,f=230):t=T(d);return fade(lp(np.sign(np.sin(2*np.pi*np.cumsum(f*(1+.5*np.sin(9*t)))/SR))*np.exp(-t*6),2200))*.35
def snap():t=T(.16);return fade(hp(nz(.16),900)*np.exp(-t*60)*1.4+sweep(500,140,.16)*np.exp(-t*30),.0005)
def rustle(d=.4):t=T(d);return fade(hp(nz(d),2500)*(.5+.5*np.sin(2*np.pi*23*t+np.sin(17*t)*2))*np.sin(np.pi*t/d))
def horn(f=98,d=2.3):t=T(d);v=f*(1+.004*np.sin(2*np.pi*5*t));ph=2*np.pi*np.cumsum(v)/SR;x=sum(np.sin(ph*k)/k**1.05 for k in range(1,11));return fade(lp(x,1500)*np.minimum(1,t/.18)*np.minimum(1,(d-t)/.6)*.45,.01,.2)
note=lambda m:440*2**((m-69)/12)
def pluck(m,d=.5):t=T(d);f=note(m);return fade(sum(np.sin(2*np.pi*f*k*t)/k**1.3*np.exp(-t*(5+k*2.2)) for k in range(1,8)))*.5
def pad(ms,d):t=T(d);return fade(sum(lp(sum(np.sin(2*np.pi*note(m)*k*(1+dt)*t+k)/k for k in range(1,7) for dt in(-.0025,.0025)),700) for m in ms)*.07,.4,.4)
def splash(d=1.3):t=T(d);return fade((lp(nz(d),1800)*np.exp(-t*4)*1.6+hp(nz(d),2500)*np.exp(-t*3)*.5)*np.minimum(1,t/.01))
def bubble(d=.6):
    x=np.zeros(int(d*SR));
    for i in range(7):p=pop(260+rng.random()*380,.07);j=int(rng.random()*(len(x)-len(p)));x[j:j+len(p)]+=p*.6
    return x
def glass(d=.9):t=T(d);return fade(hp(nz(d),3000)*np.exp(-t*7)+sum(np.sin(2*np.pi*f*t+f)*np.exp(-t*(6+i))*(t>i*.03) for i,f in enumerate([2600,3400,4300,5200,6100]))*.35)
def roar(d=3):t=T(d);return fade((lp(nz(d),500)*2+bp(nz(d),400,2500)*.6)*np.sin(np.pi*np.minimum(1,t/d*.9+.1))**.8,.2,.4)
def heart(d=.5):t=T(d);return fade(sweep(80,45,d)*(np.exp(-t*14)+.7*np.exp(-np.maximum(0,t-.18)*14)*(t>.18)))
def ding():return bell(1568,.9)*.8
def rise(d=1.2):return whoosh(d,200,4000)
def tickk():return pop(1500,.03)
def yelp(a=420,b=800,d=.35):
    t=T(d);f=np.linspace(a,b,len(t))*(1+.03*np.sin(2*np.pi*18*t));p=2*np.pi*np.cumsum(f)/SR
    return fade(bp(sum(np.sin(p*k)/k for k in range(1,6)),300,2600)*np.sin(np.pi*t/d)**.6)*.5
