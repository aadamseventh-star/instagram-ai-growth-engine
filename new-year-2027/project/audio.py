"""Original score + foley, synthesised from scratch (no samples, no third-party audio). 80 bpm, loops at 31.5 s."""
import numpy as np, math, sys
from scipy.signal import butter,sosfilt,fftconvolve,lfilter
from scipy.io import wavfile
SR=48000; DUR=31.5; N=int(SR*DUR); rng=np.random.default_rng(7); PAD=SR*6
buf={k:np.zeros((N+PAD,2)) for k in('music','rev','fx','fxrev')}
def f(m): return 440*2**((m-69)/12)
def env(n,a,r): e=np.ones(n); A=max(1,int(a*SR)); e[:A]=np.linspace(0,1,A)**.7; R=int(r*SR); e[-R:]*=np.linspace(1,0,R)**1.5; return e
def put(bus,t,x,g=1.,pan=0.,rev=0.,rb='rev'):
    i=int(t*SR); 
    if i<0: i+=N
    x=x[:max(0,N+PAD-i)]; l=math.cos((pan+1)*math.pi/4)*g*1.2; r=math.sin((pan+1)*math.pi/4)*g*1.2
    buf[bus][i:i+len(x),0]+=x*l; buf[bus][i:i+len(x),1]+=x*r
    if rev: buf[rb][i:i+len(x),0]+=x*l*rev; buf[rb][i:i+len(x),1]+=x*r*rev
def bp(x,lo,hi,o=2): return sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x)
def lp(x,h,o=2): return sosfilt(butter(o,h,fs=SR,output='sos'),x)
def hp(x,h,o=2): return sosfilt(butter(o,h,'high',fs=SR,output='sos'),x)
def noise(d): return rng.normal(0,1,int(d*SR))
def piano(m,d=3.2,v=.7):
    n=int(d*SR); t=np.arange(n)/SR; F=f(m); o=np.zeros(n); B=.0004
    for k in range(1,14):
        fk=F*k*math.sqrt(1+B*k*k)
        if fk>9000: break
        a=(1/k**(1.15+.9*(1-v)))*(1-.35*(k%7==0)); dec=(1.0+.33*k)*(F/260)**.45
        for det in(-.35,.4): o+=a*.5*np.sin(2*np.pi*(fk+det*k**.3)*t+rng.random()*6)*(.72*np.exp(-dec*1.5*t)+.28*np.exp(-dec*.38*t))
    h=lp(noise(.05),1400)*np.exp(-np.arange(int(.05*SR))/SR*90)*.25*v; o[:len(h)]+=h
    return lp(o*env(n,.003,.25),2200+5200*v,1)*v*.33
def pad(ms,d,a=.8,r=1.,br=1400):
    n=int(d*SR); t=np.arange(n)/SR; o=np.zeros(n)
    for m in ms:
        for det in(-.09,.0,.08):
            F=f(m+det); ph=2*np.pi*F*t+rng.random()*6+.25*np.sin(2*np.pi*4.6*t+rng.random()*6)
            for k in range(1,9): 
                if F*k<7000: o+=np.sin(ph*k)/k**1.25
    return lp(o,br)*env(n,a,r)*.022
def bell(m,d=2.2): n=int(d*SR); t=np.arange(n)/SR; F=f(m); return (np.sin(2*np.pi*F*t+1.3*np.exp(-5*t)*np.sin(2*np.pi*F*3.01*t))*np.exp(-2.6*t)+.3*np.sin(2*np.pi*F*2.76*t)*np.exp(-6*t))*.13
def boom(d=1.8,f0=95,f1=38): n=int(d*SR); t=np.arange(n)/SR; F=f1+(f0-f1)*np.exp(-9*t); return np.sin(2*np.pi*np.cumsum(F)/SR)*np.exp(-2.6*t)*.8+lp(noise(d),240)*np.exp(-5*t)*.5
def tick(hi): n=int(.07*SR); t=np.arange(n)/SR; F=2350 if hi else 1720; return (np.sin(2*np.pi*F*t)*np.exp(-95*t)+.5*np.sin(2*np.pi*F*1.52*t)*np.exp(-140*t)+bp(noise(.07),1800,6500)*np.exp(-260*t)*.7)*.34
def step(w=.5): n=int(.13*SR); t=np.arange(n)/SR; return (lp(noise(.13),420)*np.exp(-42*t)*1.6+bp(noise(.13),1500,5200)*np.exp(-50*t)*.35*w)*.42
def whoosh(d,lo=300,hi=3500,pk=.5): n=int(d*SR); u=np.arange(n)/n; e=np.where(u<pk,(u/pk)**2,((1-u)/(1-pk))**1.6); return bp(noise(d),lo,hi,1)*e*.45
beat=.75
# ---- clock: opens, returns on the countdown, and closes the loop
for i in range(7): put('fx',i*beat,tick(i%2==0),.95,-.12,.35,'fxrev')
for t in(20.25,21,21.75,22.5): put('fx',t,tick(True),1.1,0,.4,'fxrev')
for t in(20.625,21.375,22.125,): put('fx',t,tick(False),.8,.1,.3,'fxrev')
put('fx',30.75,tick(False),.7,-.12,.35,'fxrev')
# ---- harmony: A minor -> F -> C ; resolves in C major (brightest lift at HIT)
def ch(t,ms,v=.5,roll=.03,d=3.4):
    for i,m in enumerate(ms): put('music',t+i*roll,piano(m,d,v),1,(m-62)/40,.55)
def mel(L):
    for t,m,v in L: put('music',t,piano(m,3.2,v),1.15,(m-66)/45,.6)
ch(0,[45,57],.42); mel([(.75,76,.38),(1.5,72,.36),(2.25,71,.42)])
ch(3,[41,53,57],.40); mel([(3.75,72,.36),(4.5,69,.36)])
ch(5.25,[45,52,60],.42); mel([(6.0,76,.42),(6.75,74,.38),(7.5,72,.36)])
ch(8.25,[38,50,57],.42); mel([(8.25,69,.40),(9.0,65,.34)])
put('music',0,pad([33,45,52],3.4,.6,.9,520),.9,0,.4); put('music',3,pad([41,48,53],2.6,.5,.9,560),.9,0,.4); put('music',5.25,pad([45,52,57],3.3,.6,1,560),.9,0,.4); put('music',8.25,pad([38,50,53],2.6,.6,1.2,480),.9,0,.4)
# umbrella: everything drops out, then one warm phrase
mel([(11.625,64,.34),(12.0,67,.38),(12.6,72,.56)]); ch(12.6,[53,60,64],.44); put('music',12.2,pad([53,60,64,69],2.4,1.0,1.1,1100),1.1,0,.5)
ch(13.5,[48,55,64],.44); mel([(14.25,67,.42),(15.0,72,.5),(15.75,71,.42)]); ch(15,[43,55,59],.42)
put('music',13.4,pad([48,55,60,64],1.9,.5,.7,1200),1.1,0,.5); put('music',14.9,pad([43,55,59,62],1.9,.5,.7,1200),1.1,0,.5)
ch(16.5,[45,57,60],.48); mel([(17.25,69,.46),(17.625,71,.46)]); put('music',16.4,pad([45,57,60,64],1.9,.5,.7,1300),1.15,0,.5)
ch(18,[41,53,60,65],.50,.05); mel([(18.0,69,.5),(18.64,72,.58),(19.5,76,.52)]); put('music',17.9,pad([41,53,57,60,64],2.8,.6,1.,1500),1.25,0,.6); [put('music',18.75+i*.09,bell(m),.5,.5-i*.2,.8) for i,m in enumerate((96,91,88,84))]
# countdown: pulse + strings climb
for i in range(8): put('music',20.25+i*.375,piano(43,1.2,.42+.05*i),1.,-.1,.3)
put('music',20.25,pad([43,55,62,67],3.1,1.6,.15,1700),1.35,0,.5); mel([(21.0,67,.5),(21.75,71,.56),(22.5,74,.64),(22.875,76,.66)])
for i,t in enumerate((21,21.75,22.5)): put('fx',t,boom(.9,80,46),.36+.08*i,0,.3,'fxrev')
put('fx',22.72,boom(1.2),.8,0,.5,'fxrev'); put('fx',22.55,whoosh(.75,250,5000,.45),1.0,0,.5,'fxrev')
# the held breath, then midnight
n=int(1.5*SR); tt=np.arange(n)/SR; ris=np.sin(2*np.pi*np.cumsum(220*2**(tt/1.5*2))/SR)*(tt/1.5)**2.5*.06+bp(noise(1.5),900,7000,1)*(tt/1.5)**3.2*.16; put('fx',23.25,ris,1,0,.5,'fxrev')
mel([(23.4,79,.3),(23.775,83,.32),(24.15,86,.34),(24.45,88,.36)]); put('music',23.3,pad([55,62,67],1.5,.8,.12,900),.8,0,.5)
H=24.75; put('fx',H,boom(2.4,110,36),1.25,0,.6,'fxrev'); put('fx',H,hp(noise(1.8),3500)*np.exp(-np.arange(int(1.8*SR))/SR*2.6)*.16,1,0,.6,'fxrev')
P=[(H,[36,48,55,60,64,67],[48,60,64,67,72]),(26.25,[43,55,59,62,67],[43,59,62,67,71]),(27.75,[45,57,60,64,69],[45,57,60,64,72]),(29.25,[41,53,57,60,65],[41,57,60,65,69])]
for i,(t,c_,p) in enumerate(P):
    ch(t,c_,.78-.07*i,.012,3.6); put('music',t-.03,pad(p,2.0 if i<3 else 2.5,.10 if i==0 else .3,.6 if i<3 else 1.5,(3000,2700,2300,1800)[i]),(2.0,1.7,1.45,1.15)[i],0,.55)
    for k in range(8 if i<3 else 4): put('music',t+k*.1875,piano(c_[1:][k%len(c_[1:])]+12,1.6,.42-.05*i),.8,.3*(-1)**k,.5)
    if i<3: put('music',t+.75,piano(c_[0]+12,1.6,.5),1,0,.4)
mel([(H,84,.80),(25.5,83,.62),(25.875,79,.58),(26.25,79,.66),(27.0,76,.62),(27.375,74,.55),(27.75,76,.62),(28.35,72,.58),(28.74,79,.60),(29.25,77,.50),(30.0,76,.44),(30.75,71,.38)])
for i in range(16): put('music',H+.1+i*.13,bell(84+[0,4,7,12,16,19,24,12][i%8],1.8),.45*(1-i/22),math.sin(i*1.9)*.7,.8)
for i,t in enumerate((27.0,27.16,27.64,28.35,28.74)): put('music',t,bell((91,95,96,88,91)[i]),.35,.3*(-1)**i,.8)
put('music',30.55,pad([33,45,52],1.6,.8,.3,520),.8,0,.4)
# ---- rain bed (ducked & muffled the instant the umbrella arrives)
tt=np.arange(N)/SR; ip=lambda *k: np.interp(tt,[a for a,_ in k],[b for _,b in k])
base=rng.normal(0,1,(N,2)); hi=np.stack([bp(base[:,i],700,9000,1) for i in(0,1)],1); lo=np.stack([lp(base[:,i],650) for i in(0,1)],1)
g=ip((0,0),(4.1,0),(5.25,.35),(6.6,.3),(8.4,.95),(11.15,1.),(11.6,.34),(15.8,.36),(17.8,.06),(18,0),(20.2,0),(20.3,.5),(22.7,.5),(22.9,0),(31.5,0)); m=ip((0,0),(11.1,0),(11.65,1),(18,1),(18.1,0),(31.5,0))
buf['fx'][:N]+=(hi*(1-.8*m)[:,None]*.055+lo*(.05+.09*m)[:,None])*g[:,None]
for i in range(150):   # drops tapping on the canopy
    t=11.5+rng.random()*5.6; n=int(.05*SR); q=np.arange(n)/SR; F=380+rng.random()*520; put('fx',t,np.sin(2*np.pi*F*q)*np.exp(-q*110)*.085*(1 if t<16 else .5),1,rng.random()*1.2-.6,.3,'fxrev')
wind=bp(rng.normal(0,1,N),180,900,1)*(.5+.5*np.sin(tt*1.3))*ip((0,.25),(3,.35),(4.5,.9),(6,.3),(11,.4),(11.6,.05),(18,.08),(20.2,.2),(23,.2),(23.3,.05),(30.5,.03),(31.5,.25))*.05; buf['fx'][:N]+=wind[:,None]
# ---- foley locked to animation (footfalls computed from the gait phase)
import film
def falls(phase,t0,t1,fr=.5):
    o=[];p=None
    for i in range(int(t0*240),int(t1*240)):
        q=math.floor(phase(i/240)*2)
        if p is not None and q!=p: o.append(i/240)
        p=q
    return o
x1=lambda t:film.kf(t,(-1,-300,film.lin),(.72,430,film.lin),(1.12,520,film.out))
for t in falls(lambda t:(x1(t)+300)/330,-.9,.80): put('fx',t if t>=0 else t+DUR,step(.8),1.0,-.2,.35,'fxrev')
put('fx',.78,bp(noise(.36),700,4200,1)*np.linspace(1,0,int(.36*SR))**1.4*.30,1,0,.3,'fxrev')
for i in(0,1):
    for t in falls(lambda t:150*max(0,t-(5.72,5.98)[i])/200,5.6,8.2): put('fx',t,step(.4),.5*(1-(t-5.6)/3),(-.5,.5)[i],.6,'fxrev')
for t in falls(lambda t:-(film.you_x(t)-1260)/215,9.9,11.2): put('fx',t,step(1),.72,.45-(t-9.9)*.2,.35,'fxrev')
for t in falls(lambda t:(560-film.kf(t,(20.72,560,film.io),(21.42,316,film.io)))/320,20.7,21.45)+falls(lambda t:film.kf(t,(21.66,0,film.lin),(21.95,34,film.inn),(22.95,334,film.lin))/300,21.7,22.95): put('fx',t,step(.8),1.,-.1,.35,'fxrev')
for t in falls(lambda t:film.kf(t,(21.72,0,film.lin),(22.05,20,film.inn),(23.05,294,film.lin))/290+.35,21.8,22.95): put('fx',t,step(.6),.7,-.3,.35,'fxrev')
put('fx',0,lp(noise(3.0),130)*np.interp(np.arange(3*SR)/SR,[0,.1,2.7,3],[.5,.6,.5,0])*.55,1); put('fx',30.9,lp(noise(.6),130)*np.linspace(0,.5,int(.6*SR))*.55,1); put('fx',20.25,lp(noise(2.4),130)*.35,1)
for (x,y,t0,r) in film.HANG:
    land=t0+math.sqrt(2*(film.GY+40-y)/5200); put('fx',t0,whoosh(land-t0,600,4200,.9),.35,(x-540)/500,.3,'fxrev'); put('fx',land,step(1)*1.3,1,(x-540)/500,.6,'fxrev')
    for k,m_ in enumerate((88,83,79)): put('fx',land+k*.035,bell(m_+rng.integers(-1,2),1.2),.62,(x-540)/500,.7,'fxrev')
put('fx',8.95,step(.4)*1.2,.9,-.1,.4,'fxrev'); put('fx',11.0,whoosh(.6,250,1600,.6),.55,.1,.4,'fxrev'); put('fx',11.52,lp(noise(.18),500)*np.exp(-np.arange(int(.18*SR))/SR*26)*.55,.9,0,.3,'fxrev')
put('fx',16.95,step(.2),.6,0,.4,'fxrev'); put('fx',18.7,whoosh(.7,1800,8000,.4),.28,-.3,.7,'fxrev'); put('fx',21.44,step(.3),.7,-.3,.4,'fxrev')
put('fx',26.35,step(.5),1.1,.1,.4,'fxrev'); put('fx',26.38,step(.5),.9,-.1,.4,'fxrev'); put('fx',27.58,whoosh(.22,500,3500,.5),.9,.1,.3,'fxrev'); put('fx',27.68,lp(noise(.16),900)*np.exp(-np.arange(int(.16*SR))/SR*34)*.7,1,.1,.3,'fxrev')
for j,(t0,x,y,col,R,_n) in enumerate(film.FW):  # distant fireworks
    if j==0 or t0>30.2: continue
    d=1.5; n=int(d*SR); q=np.arange(n)/SR; b=lp(noise(d),420)*np.exp(-q*5.5)*.55+bp(noise(d),2500,8500,1)*(rng.random(n)>.9985).astype(float).cumsum()*0
    cr=np.zeros(n); idx=rng.integers(int(.12*SR),n-400,40)
    for k in idx: cr[k:k+240]+=rng.normal(0,1,240)*np.exp(-np.arange(240)/50)*(1-k/n)*.12
    put('fx',t0+.03,b+cr,.62*(.8 if t0>27 else 1),(x-540)/560,.8,'fxrev'); 
    if j>2: put('fx',t0-.5,whoosh(.5,1500,4500,.9),.12,(x-540)/560,.5,'fxrev')
# ---- space + master
def ir(d,dec,lpf):
    n=int(d*SR); q=np.arange(n)/SR; o=np.stack([lp(rng.normal(0,1,n),lpf)*np.exp(-q*dec) for _ in(0,1)],1); o[:int(.012*SR)]*=.2; return o/np.sqrt((o**2).sum(0))
def rv(x,I): return np.stack([fftconvolve(x[:,i],I[:,i])[:len(x)] for i in(0,1)],1)
mix=buf['music']*1.0+rv(buf['rev'],ir(3.4,1.9,4200))*.75+buf['fx']*.95+rv(buf['fxrev'],ir(2.4,2.8,5200))*.5
out=mix[:N].copy(); 
# hard silence before the door + wrap tail so the loop has no seam
tail=mix[N:N+int(1.2*SR)]*np.linspace(1,0,int(1.2*SR))[:,None]**2; out[:len(tail)]+=tail*.6
out=hp(out.T,28).T; du=ip((0,1),(23.2,1),(23.27,.55),(24.5,.8),(24.73,.8),(24.75,1),(31.5,1)); out*=du[:,None]
pk=np.abs(out).max(); x=out/pk*1.9; x=np.tanh(x)*.86; k=int(.004*SR); x[-k:]*=np.linspace(1,.6,k)[:,None]
wavfile.write(sys.argv[1],SR,(x*32767*.93).astype(np.int16)); print('peak before',pk)
