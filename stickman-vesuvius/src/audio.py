# Original sound design + score, fully synthesised (numpy). Usage: python3 audio.py out.wav
import numpy as np,sys,wave
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;D=46.05;N=int(D*SR);rng=np.random.default_rng(73);sfx=np.zeros((N,2));mus=np.zeros((N,2))
def bp(x,lo,hi,o=2):return sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x)
def lp(x,f,o=2):return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x)
def hp(x,f,o=2):return sosfilt(butter(o,f,'high',fs=SR,output='sos'),x)
T=lambda d:np.arange(int(d*SR))/SR
nz=lambda d:rng.standard_normal(int(d*SR))
def add(b,t,x,g=1,pan=0):
    i=int(t*SR);
    if i<0 or i>=N:return
    x=x[:N-i]*g;b[i:i+len(x),0]+=x*np.sqrt((1-pan)/2)*1.414;b[i:i+len(x),1]+=x*np.sqrt((1+pan)/2)*1.414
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
def yelp(f0,f1,d=.28):t=T(d);ph=2*np.pi*np.cumsum(f0+(f1-f0)*(t/d)**.6+18*np.sin(2*np.pi*22*t))/SR;x=sum(np.sin(ph*k)*w for k,w in[(1,1),(2,.55),(3,.35),(4,.12)]);return fade(x*np.sin(np.pi*np.minimum(1,t/d+.12))**.7,.01,.06)*.4
A=sfx;s1,s2,s3,s4,s5,s6,s7,s8,s9,s10=[0,5,7.8,11.6,16,19.1,28.5,32.4,36.7,41]
# S1
add(A,0,drum(55,1.0),.9);add(A,0,whoosh(.45),.5,-.4)
for i in range(4):add(A,.02+i*.11,step(),.8,-.5+i*.2)
add(A,.43,bp(nz(.38),500,3000)*np.linspace(1,0,int(.38*SR))**1.5,.4)
for i in range(4):add(A,.62+i*.17,whoosh(.17,500,2600),.3)
for i in range(5):add(A,1.0+i*.13,step(.05),.25*(1-i*.12),.5)
for i in range(24):add(A,max(0,-.15+i/23*3.3),whoosh(.24,250,1500)+.5*drum(80+i*3,.24,.5)[:int(.24*SR)],.2+.012*i,.5*(-1)**i)
add(A,3.35,drum(48,1.4),1.1);add(A,3.6,yelp(420,210,.42),.28)
# S2 shields
for i in range(6):add(A,s2+.3+i*.17,thud(.4,80),1.0,-.6+i*.24);add(A,s2+.3+i*.17,clang(.35,300+i*14),.16,-.6+i*.24)
add(A,s2+1.2,drum(45,1.3),.9)
# S3 cleaver
add(A,s3+.3,whoosh(.28),.5);add(A,s3+.52,shing(),.62);add(A,s3+.55,drum(60),.7);add(A,s3+1.6,pop(500),.35)
add(A,s3+2.2,sweep(520,250,.55)*np.linspace(1,0,int(.55*SR)),.2);add(A,s3+2.92,whoosh(.24,600,3500),.4);add(A,s3+3.13,pop(380),.4);add(A,s3+3.45,pop(800),.15)
# S4
for i in range(4):add(A,s4+.05+i*.17,step(),.6,-.3)
add(A,s4+.7,rustle(.15),.6);add(A,s4+.72,yelp(380,820,.35),.42);add(A,s4+.8,sweep(1150,260,.74)*.8,.2);add(A,s4+1.0,whoosh(.55,400,3000,False),.45)
add(A,s4+1.55,boing(.8,140),.6);add(A,s4+1.55,thud(),.6);add(A,s4+1.6,rustle(.5),.4)
for k in(2.35,3.2,3.95):add(A,s4+k,creak(),.4)
add(A,s4+3.44,bell(1318),.4);add(A,s4+3.53,bell(1976),.38)
# S5 weaving
for i in range(26):add(A,s5+.05+i*.115,rustle(.1),.4,.6*np.sin(i*2));add(A,s5+.05+i*.115,pop(300+ (i%5)*70+i*9,.05),.2,.5*np.sin(i))
add(A,s5+.1,whoosh(2.7,250,2600),.22)
# S6
prev=0
for i in range(1,300):
    tt=i/300*3.3;x=tt/3.3;d=420+1640*(x*x*.55+x*.45);k=int(d//74)
    if k!=prev:
        if prev:add(A,s6+tt,creak(.12,260+(k%3)*40),.3,(-1)**k*.2);add(A,s6+tt,step(.05),.3)
        prev=k
add(A,s6+3.3,snap(),.95);add(A,s6+3.33,yelp(480,900,.28),.42);add(A,s6+3.34,whoosh(.3,400,4000,False),.5)
add(A,s6+3.64,thud(),.7);add(A,s6+3.66,creak(.5,180),.8);add(A,s6+3.66,boing(.5,120),.3)
add(A,s6+4.42,thud(.15,300),.6,.4);add(A,s6+4.6,step(),.25,.4)
add(A,s6+4.75,yelp(150,235,.32),.45,.5);add(A,s6+4.95,rustle(.22),.75);add(A,s6+5.1,pop(700),.25)
add(A,s6+5.75,pop(1000,.05),.12,.5);add(A,s6+6.35,pop(1000,.05),.12)
add(A,s6+6.45,yelp(190,120,.4),.4,.5)
for i in range(7):add(A,s6+7.05+i*.145,step(),.5*(1-i*.1),.4+i*.08)
add(A,s6+7.75,rustle(.2),.4);add(A,s6+8.1,whoosh(.38,400,2600,False),.4);add(A,s6+8.5,thud(),.9);add(A,s6+8.95,bp(nz(.4),500,1600)*np.sin(np.pi*T(.4)/.4)**2,.16)
# S7
for t0,p in((.62,.3),(1.12,-.3),(1.34,.5),(1.52,.7),(1.68,-.2)):
    add(A,s7+t0-.28,whoosh(.28,700,5000),.4,p);add(A,s7+t0,thud(.25,150),.95,p);add(A,s7+t0,shing(.4,2500+t0*250),.22,p)
add(A,s7+.68,yelp(600,900,.16),.35);add(A,s7+2.35,sweep(1300,480,.37),.13);add(A,s7+2.72,clang(1.3,430),1.0);add(A,s7+2.72,thud(),.7)
for i in range(4):add(A,s7+3.1+i*.19,bell(1700+(i%2)*330,.3),.12)
add(A,s7+3.55,clang(.5,520),.28,.6)
# S8
for i in range(9):add(A,s8+.05+i*.15,step(.06),.3,.8-i*.08);add(A,s8+.05+i*.15,pop(330 if i%2 else 420,.07),.13,.5)
for k in(1.52,1.9):add(A,s8+k,clang(.12,700),.3);add(A,s8+k,pop(500),.4)
add(A,s8+2.35,whoosh(.2),.45);add(A,s8+2.5,pop(260,.12),.4);add(A,s8+3.05,pop(1000,.05),.14);add(A,s8+3.12,pop(760),.28);add(A,s8+3.3,pop(900),.2)
add(A,s8+3.62,yelp(330,1050,.62),.55,-.2);add(A,s8+3.65,boing(.4,300),.35);add(A,s8+3.9,clang(.4,600),.25)
# S9
t=T(3.6);boom=np.tanh(2.2*sweep(95,30,3.6,.3)*np.exp(-t*1.7)+lp(nz(3.6),900)*np.exp(-t*2.3)*1.4);add(A,s9,fade(boom,.001,.5),.95)
t=T(4.3);fire=lp(nz(4.3),1100)*.35+hp(nz(4.3),2500)*(rng.random(len(t))>.9993).astype(float)*9;add(A,s9,fade(fire,.1,.4),.42)
for i in range(7):add(A,s9+.2+i*.36,yelp(300+rng.random()*260,520+rng.random()*420,.45),.32,(-1)**i*.6)
for i in range(38):add(A,s9+.2+i*.105,step(),.38,.7*np.sin(i*1.7))
add(A,s9+.35,whoosh(2.7,300,2000,False),.3)
for i in range(9):add(A,s9+2.85+i*.14,step(),.6,-.7+i*.17)
# S10
for i in range(6):add(A,s10+.12+i*.48,thud(.14,140),.3);add(A,s10+.2+i*.48,yelp(430+i%2*90,640,.16),.17,(-1)**i*.5)
t=T(2.4);add(A,s10,fade(lp(nz(2.4),900)*(1-t/2.4),.1,.2),.13)
add(A,s10+2.5,horn(98),.75);add(A,s10+2.5,horn(147),.35);add(A,s10+2.55,drum(45,1.5),1.1)
for i in range(18):add(A,s10+2.6+i*.09,whoosh(.2,250,1500),.16+.012*i,.6*(-1)**i)
add(A,s10+3.02,clang(.25,520),.35);add(A,s10+3.82,pop(420),.4);add(A,s10+3.9,yelp(300,760,.3),.4)
for i in range(8):add(A,s10+4.22+i*.105,step(),.8,-.2+i*.13)
add(A,s10+4.2,whoosh(.8,300,3200),.45,.3)
# ---- music: D minor-ish pulse, silences written for the jokes
note=lambda m:440*2**((m-69)/12)
def pluck(m,d=.5):t=T(d);f=note(m);return fade(sum(np.sin(2*np.pi*f*k*t)/k**1.3*np.exp(-t*(5+k*2.2)) for k in range(1,8)))*.5
def pad(ms,d):t=T(d);return fade(sum(lp(sum(np.sin(2*np.pi*note(m)*k*(1+dt)*t+k)/k for k in range(1,7) for dt in(-.0025,.0025)),700) for m in ms)*.07,.4,.4)
B=60/132/2
def groove(a,b,seq,g=.32,dr=.5,every=4):
    i=0;t0=a
    while t0<b-.02:
        m=seq[i%len(seq)]
        if m:add(mus,t0,pluck(m),g,.25*(-1)**i)
        if i%every==0:add(mus,t0,drum(58,.45,.4),dr)
        elif i%every==every-1:add(mus,t0,drum(95,.2,.6),dr*.4)
        t0+=B;i+=1
A1=[50,57,62,57,53,57,65,57];A2=[50,58,62,58,53,58,65,62];Q=[62,None,65,None,69,None,65,63]
groove(0,5,A1,.24,.55);add(mus,0,pad([38,45,50],5),.8);groove(s2,s2+2.75,[38,38,50,38,41,38,49,38],.42,.8,2)
groove(s3+.55,s3+2.1,A1,.3,.45);groove(s4,s4+.7,Q,.26,.0);add(mus,s4+1.7,pad([50,53,57],2.4),.5)
groove(s5,s5+3.05,[62,65,69,74,65,69,74,77],.36,.7,4);groove(s6,s6+3.28,A2,.3,.5);add(mus,s6,pad([38,46,50],3.3),.8)
add(mus,s6+4.95,pad([61,62],1.6),.35);groove(s6+7.05,s6+9.35,Q,.24,.0);groove(s7,s7+.6,Q,.25,0)
groove(s8,s8+2.3,[50,None,53,None,50,None,56,None],.38,.0)
groove(s9,s9+4.3,[50,62,57,62,53,65,57,62],.42,1.0,2);add(mus,s9,pad([38,45,53,57],4.3),1.1)
groove(s10,s10+2.4,[62,66,69,74,69,66,69,74],.34,.45);groove(s10+2.75,s10+5.0,A1,.34,.8,2);add(mus,s10+2.5,pad([38,45,50,53],2.5),1)
# night ambience
amb=lp(nz(D),420)*.05*(1+.5*np.sin(2*np.pi*.13*np.arange(N)/SR));cr=np.sin(2*np.pi*4300*np.arange(N)/SR)*(np.sin(2*np.pi*31*np.arange(N)/SR)>0)*(np.sin(2*np.pi*1.4*np.arange(N)/SR)>.35)*.006
for b in(0,1):sfx[:,b]+=amb+cr
t=T(1.3);ir=nz(1.3)*np.exp(-t*4.8);ir[:int(.012*SR)]=0;ir=lp(ir,4200);ir/=np.sqrt((ir**2).sum())
mix=sfx*.8+mus*.62;send=sfx*.8+mus*.62
wet=np.stack([fftconvolve(send[:,k],np.roll(ir,k*37))[:N] for k in(0,1)],1)
x=mix+wet*.16;x=hp(x.T,32).T;x=np.tanh(x*1.05/np.percentile(np.abs(x),99.7)*.8);x*=.9/np.abs(x).max()
x[-int(.012*SR):]*=np.linspace(1,0,int(.012*SR))[:,None]
w=wave.open(sys.argv[1],'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32767).astype('<i2').tobytes());w.close()
