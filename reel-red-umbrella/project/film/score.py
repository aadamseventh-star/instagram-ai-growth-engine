# Original score + synthesized sound design. Everything here is generated from maths; no samples, no library music.
import numpy as np, json
from scipy.signal import fftconvolve, butter, sosfilt
from scipy.io import wavfile
SR=48000; TL={x['id']:x for x in json.load(open('tl_C.json'))}; S=lambda i:TL[i]['start']; E=lambda i:TL[i]['end']
DUR=E('30')+3.0; N=int(DUR*SR); R=np.random.default_rng(7)
def bp(x,lo=None,hi=None,o=2):
    if lo: x=sosfilt(butter(o,lo,'hp',fs=SR,output='sos'),x)
    if hi: x=sosfilt(butter(o,hi,'lp',fs=SR,output='sos'),x)
    return x
def env(pts,n=N):
    t,v=zip(*pts); return np.interp(np.arange(n)/SR,t,v)
def add(b,x,t,g=1,pan=0):
    i=int(t*SR); 
    if i<0: x=x[-i:]; i=0
    n=min(len(x),N-i)
    if n<=0: return
    b[0,i:i+n]+=x[:n]*g*np.cos((pan+1)*np.pi/4); b[1,i:i+n]+=x[:n]*g*np.sin((pan+1)*np.pi/4)
def rev(b,sec=3.2,wet=.3,lp=4200,seed=3):
    r=np.random.default_rng(seed); n=int(sec*SR); t=np.arange(n)/SR; o=b.copy()
    for c in (0,1):
        ir=bp(r.standard_normal(n),180,lp)*np.exp(-t*6.0/sec); ir[:int(.018*SR)]*=.1; ir/=np.sqrt((ir**2).sum()); o[c]+=wet*fftconvolve(b[c],ir)[:N]
    return o
NT={'C':0,'Db':1,'D':2,'Eb':3,'E':4,'F':5,'Gb':6,'G':7,'Ab':8,'A':9,'Bb':10,'B':11}
def hz(n): return 440*2**((NT[n[:-1]]+12*(int(n[-1])+1)-69)/12)
def piano(n,vel=.5,d=5):
    f=hz(n); t=np.arange(int(d*SR))/SR; x=np.zeros_like(t)
    for k in range(1,15):
        fk=f*k*np.sqrt(1+.0004*k*k)
        if fk>7000: break
        a=k**(-1.55-.9*(1-vel))*(1 if k!=7 else .3); x+=a*np.exp(-t*(.42+.22*k)*(f/260)**.45)*(np.sin(2*np.pi*fk*1.0004*t)+np.sin(2*np.pi*fk*.9997*t+.6))
    felt=bp(R.standard_normal(int(.05*SR)),120,900)*np.exp(-np.arange(int(.05*SR))/SR*90); x[:len(felt)]+=felt*.10
    a=int(.006*SR); x[:a]*=np.linspace(0,1,a); x[-4800:]*=np.linspace(1,0,4800); return bp(x,60,900+2600*vel)*vel*.32
def bow(n,d,vel=.5,att=.9,rel=1.2,vib=.0045,bright=1500,voices=3):
    f=hz(n); m=int((d+rel)*SR); t=np.arange(m)/SR; x=np.zeros(m)
    for v in range(voices):
        dt=1+(v-(voices-1)/2)*.0016; ph=2*np.pi*np.cumsum(f*dt*(1+vib*np.minimum(t/1.4,1)*np.sin(2*np.pi*(5.1+.23*v)*t+v)))/SR
        for k in range(1,16):
            if f*k>6000: break
            x+=np.sin(k*ph+v*1.7)*k**-1.15*(1+.35*np.cos(k*1.9))
    e=np.interp(t,[0,att,d*.6,d,d+rel],[0,1,.86,.8,0])**1.4; x=bp(x,70,bright); x+=bp(R.standard_normal(m),900,3200)*.02; return x*e*vel*.075/np.sqrt(voices)
def pad(ns,d,vel=.4):
    m=int((d+3)*SR); t=np.arange(m)/SR; x=np.zeros(m)
    for n in ns:
        for q in (.997,1,1.0035): x+=np.sin(2*np.pi*hz(n)*q*t+q*900)+.25*np.sin(4*np.pi*hz(n)*q*t)
    return bp(x,80,900)*np.interp(t,[0,2.2,d,d+3],[0,1,.9,0])*vel*.045
P,C,D_=np.zeros((2,N)),np.zeros((2,N)),np.zeros((2,N))
def p(t,ns,v=.45,sp=.025,pan=-.1):
    for i,n in enumerate(ns.split()): add(P,piano(n,v*(1-.05*i)),t+i*sp+R.uniform(-.008,.012),1,pan+.05*i)
def arp(t,step,ns,v=.36):
    for i,n in enumerate(ns.split()):
        if n!='-': add(P,piano(n,v*R.uniform(.86,1.08)),t+i*step+R.uniform(-.012,.012),1,-.25+.5*(NT[n[:-1]]+12*int(n[-1])-36)/48)
def s(t,n,d,v=.5,pan=0,**k): add(C,bow(n,d,v,**k),t,1,pan)
def pd(t,ns,d,v=.4): add(D_,pad(ns.split(),d,v),t,1,-.1)
# --- 1 hook: open fifth, one repeated note (the "name" motif: A4 – C5 – A4 – F4)
p(.02,'D2 A2 A4',.55); pd(0,'D3 A3 F4',9,.42); p(1.6,'C5',.34); p(2.45,'A4',.3); p(3.1,'D2 F4',.5); s(4.2,'D3',5.2,.42,.2); p(5.9,'Bb2 F4',.36); p(7.9,'A4',.27); p(9.0,'G2 E4',.33)
# --- 2 rain, the invitation: warm F major arpeggios
t0=S('04')-.4; st=.34
arp(t0,st,'F2 C3 A3 C4 F4 C4 A3 C4 D2 A2 F3 A3 D4 A3 F3 A3'); pd(t0,'F3 A3 C4',5,.35); pd(t0+5.4,'Bb2 F3 D4',5.5,.4)
arp(t0+16*st,st,'Bb2 F3 Bb3 D4 F4 D4 Bb3 F4 C3 G3 C4 E4 G4 E4 C4 G4'); arp(t0+32*st,st,'F2 C3 A3 C4 F4 A4 - -',.32)
s(S('06'),'A4',2.2,.26,.3,bright=1900); s(S('06')+2.3,'C5',2.4,.24,.3,bright=1900); s(S('07')+1,'F4',2.2,.22,.3)
# --- 3 corridor: the floor drops out
t=S('08')-.3; s(t,'D2',7,.6,0,bright=500); s(S('09')-.1,'A2',4,.5,-.2,bright=700); p(S('09')+.95,'D2 Eb3 A3',.5); s(S('09')+.6,'Eb4',8.0,.2,.35,vib=.006); s(S('10')+.1,'D4',7,.2,-.3,vib=.006); s(S('10')+1.2,'E5',5.0,.09,.4,vib=.007)
p(S('11')+1.7,'Bb1 F4',.36); p(E('11')+.15,'A1 E4',.42)
# --- 4 folding: cello theme in D minor, piano pulses thinning
t=S('12')-.2
for i,(n,d) in enumerate([('A3',2.1),('C4',1.0),('A3',1.7),('F3',2.4),('G3',1.6),('E3',1.3),('F3',2.4),('D3',3.4)]): s(t,n,d,.62,.12,att=.4,rel=.9); t+=d
for q,ns in [(0,'D2 A2 F3'),(2.7,'Bb1 F2 D3'),(5.4,'G1 D2 Bb2'),(7.7,'A1 E2 C3'),(9.9,'D2 A2 F3'),(12.1,'Bb1 F2 D3'),(14.5,'G1 D2 Bb2')]: p(S('12')-.2+q,ns,.38,.05)
pd(S('12'),'D3 F3 A3',7,.35); pd(S('13')+3.5,'Bb2 D3 F3',8,.32)
t=S('17')-.3; s(t,'G2',4.2,.5,-.2,bright=800); s(t+1.5,'Bb3',3.4,.32,.2); p(S('18')-.05,'A1 E2 Bb3',.45); s(S('18'),'Ab4',2.2,.14,.35,vib=.007)
# --- 5 years later: innocent, light, almost forgetful
t=S('19')-.3; st=.32
arp(t,st,'F3 C4 A4 C5 F4 C5 A4 - Bb2 F4 D5 F5 D5 Bb4 F4 -',.3); arp(t+16*st+.3,st,'G2 D4 Bb4 D5 G4 D5 Bb4 - C3 G4 E5 G4 C5 - - -',.28); pd(t,'F3 C4 A4',5,.28); pd(t+5.4,'Bb2 D4 F4',5,.26); arp(S('21')-.05,.5,'F2 A4 C5 A4 F4',.24)
# (silence from the end of line 21 until she says: "she doesn't even remember")
p(E('22')+.15,'A4',.3); p(E('22')+.95,'C5',.24)
# --- 6 one word / fifteen years
s(S('23')-.5,'D2',3.6,.55,0,bright=420); t=S('24')-.35
for q,(n,v) in enumerate([('D2',.6),('A2',.5),('F3',.45),('C4',.4),('E4',.34)]): s(t+q*.55,n,3.9-q*.5,v,-.4+q*.2,att=1.4,bright=900+q*250)
p(t,'D2 A2',.42); p(E('24')+.3,'Bb1 F2',.36)
# --- 7 rain again: the opening motif returns, then opens into F major
t=S('25')-.3; p(t,'D2 A4',.36); p(t+1.6,'C5',.3); p(t+2.45,'A4',.27); p(t+3.4,'Bb1 F4',.33); s(t+.5,'D3',5,.4,.1); pd(t,'D3 F3 A3',5,.3)
U=S('27')+.35
p(U,'F1 C2 F2 A3 C4 F4 A4',.66,.03); pd(U-.1,'F3 A3 C4 E4',9,.5)
for n,pn,v in [('F2',0,.6),('C3',-.3,.5),('A3',.3,.42),('C4',-.2,.38),('F4',.4,.3)]: s(U,n,3.0,v,pn,att=.35,rel=1.8)
def mel(t,seq,v):
    for n,d in seq: s(t,n,d,v,.18,att=.28,rel=.8,bright=2100); t+=d
mel(U+1.4,[('C5',1.5),('A4',.8),('F4',1.5),('G4',.9),('A4',2.2),('D5',1.3),('C5',1.2),('A4',1.2),('G4',1.5)],.3)
for q,ns in enumerate(['F2 C3 A3 C4 F4 C4 A3 C4','D2 A2 F3 A3 D4 A3 F3 A3','Bb1 F2 D3 F3 Bb3 F3 D3 F3','C2 G2 E3 G3 C4 G3 E3 G3']): arp(U+1.4+q*2.72,.34,ns,.36)
for q,(ns) in enumerate(['F2 C3 A3','D2 A2 F3','Bb1 F2 D3','C2 G2 E3']):
    for i,n in enumerate(ns.split()): s(U+1.4+q*2.72,n if n!='Bb1' else 'Bb2',2.6,.34,-.3+.3*i,att=.6,rel=.9)
t=E('30')-.35; p(t,'F2 C3 A3 C4 F4',.5,.05); s(t,'F2',2.6,.4,0,rel=.6); s(t,'C4',2.4,.3,.2,rel=.6); p(t+1.15,'A4',.34); p(t+1.95,'C5',.3); p(t+2.6,'A4',.24) # motif left hanging → answers itself when the Reel loops
mus=rev(P,3.0,.34)*1.0+rev(C,3.6,.42,seed=5)*.95+rev(D_,3,.2,seed=9)*.8
M=env([(0,1),(E('21')-.05,1),(E('21')+.35,0),(E('22')+.08,0),(E('22')+.12,1),(E('30')+2.75,1),(DUR,.0)]); mus*=M
# ================= sound design
X=np.zeros((2,N)); n1=lambda n:R.standard_normal(n)
rain=np.stack([bp(n1(N),500,7500)*.6+bp(n1(N),150,1200)*.35 for _ in (0,1)]); lfo=1+.12*np.sin(2*np.pi*.13*np.arange(N)/SR); 
drops=np.zeros((2,N))
for _ in range(int(DUR*38)):
    d=int(R.uniform(.004,.014)*SR); f=R.uniform(1400,5200); q=np.sin(2*np.pi*f*np.arange(d)/SR)*np.exp(-np.arange(d)/d*5); add(drops,q,R.uniform(0,DUR),R.uniform(.05,.35)*.5,R.uniform(-1,1))
G=env([(0,.95),(S('02')+.3,.9),(S('03')-.4,.8),(S('03')-.1,.3),(S('04')-.6,.3),(S('04')-.2,1),(S('06')-.4,1),(S('06')-.2,.7),(S('08')-.5,.75),(S('08')-.1,.06),(S('12')-.6,.05),(S('12'),.3),(S('13')+1,.2),(S('14')-.4,.0),(S('17')-.4,0),(S('17'),.14),(S('19')-.6,.1),(S('19')-.3,0),(S('25')-.6,0),(S('25')-.2,1),(U-.1,1.05),(U+.3,.72),(S('30')-.4,.62),(E('30')+.3,.7),(DUR-.05,.95),(DUR,.95)])
X+=(rain*.05*lfo+drops*.16)*G
def thunder(t,g):
    m=int(4.5*SR); q=np.arange(m)/SR; x=bp(n1(m),25,150,3)*(np.exp(-q*.9)*(1-np.exp(-q*9)))*(1+.7*np.sin(2*np.pi*1.7*q+1)); add(X,x,t,g)
thunder(.0,1.0); thunder(S('04')-.2,.6); thunder(S('25')-.2,.8)
def step(t,g,pan=0,wet=True):
    m=int(.16*SR); q=np.arange(m)/SR; x=bp(n1(m),90,420)*np.exp(-q*45)*2.2+(bp(n1(m),900,5200)*np.exp(-q*26)*.45 if wet else bp(n1(m),500,2200)*np.exp(-q*60)*.5); add(X,x,t,g,pan)
def walk(a,b,per,g,wet=True,pan=0):
    t=a; i=0
    while t<b: step(t,g*R.uniform(.8,1.1),pan+(.12 if i%2 else -.12),wet); t+=per; i+=1
walk(.3,S('03')-.6,.62,.10); walk(S('04')+.3,S('05')+1.6,.5,.09,pan=-.4); walk(S('07')-.2,S('08')-.4,.54,.13); walk(S('08')-.1,S('10')-.4,.59,.15,False); walk(S('29')-.2,S('30')-.4,.58,.11); walk(E('30')+.45,DUR,.62,.10)
def bell(t,g):
    m=int(3.0*SR); q=np.arange(m)/SR; x=sum(a*np.sin(2*np.pi*f*q)*np.exp(-q*d) for f,a,d in [(1180,1,1.4),(2420,.6,2.2),(3580,.4,3.5),(5150,.25,6),(590,.35,1.1)]); add(X,bp(x,300,4500),t,g,.4)
for i in range(3): bell(S('08')-.35+i*.42,.022)
def babble(a,b,g,ped=14,hush=False):
    m=int((b-a)*SR); o=np.zeros((2,N))
    for _ in range(ped):
        q=np.arange(m)/SR; f0=R.uniform(170,300); syl=np.clip(np.interp(q,np.arange(0,b-a+1,.09),R.uniform(-.8,1,len(np.arange(0,b-a+1,.09)))),0,1)
        src=n1(m) if hush else np.sign(np.sin(2*np.pi*np.cumsum(f0*(1+.12*np.interp(q,np.arange(0,b-a+1,.3),R.uniform(-1,1,len(np.arange(0,b-a+1,.3))))))/SR))
        y=sum(sosfilt(butter(1,[c*.85,c*1.15],'bp',fs=SR,output='sos'),src) for c in ((R.uniform(1500,2400),R.uniform(3200,5200)) if hush else (R.uniform(450,800),R.uniform(1200,2000)))); add(o,y*syl,a,1,R.uniform(-.9,.9))
    k=np.clip(np.interp(np.arange(N)/SR,[a,a+.35,b-.4,b],[0,1,1,0]),0,1); return o*k*g
X+=rev(babble(S('08')-.3,S('09')+.75,.011),1.6,.8)             # corridor chatter stops dead
X+=rev(babble(S('10')-.3,S('11')+3.2,.05,12,True),1.8,.7)      # whispers
def giggle(t,g,pan):
    for i in range(5): m=int(.09*SR); q=np.arange(m)/SR; add(X,bp(n1(m),1400,5200)*np.sin(np.pi*q/q[-1])**2+.25*np.sin(2*np.pi*(430-i*14)*q)*np.sin(np.pi*q/q[-1])**2,t+i*.125,g*(1-.1*i),pan)
giggle(S('10')+.9,.05,-.6); giggle(S('10')+1.5,.04,.6); giggle(E('10')+.05,.03,.2)
def swish(t,d,lo,hi,g,pan=0,up=True):
    m=int(d*SR); q=np.linspace(0,1,m); x=bp(n1(m),lo,hi)*np.sin(np.pi*(q**(1.6 if up else .6)))**2; add(X,x,t,g,pan)
def click(t,g,f=1900): m=int(.05*SR); q=np.arange(m)/SR; add(X,np.sin(2*np.pi*f*q)*np.exp(-q*130)+bp(n1(m),900,6000)*np.exp(-q*170)*.8,t,g)
def breath(t,g,out=False): swish(t,1.0 if out else .75,500,2600,g,0,not out)
breath(S('03')-.38,.035); u=S('12')-.4; swish(u+.7,1.2,250,2600,.16,0,False); click(u+1.88,.16)
swish(S('13')+.6,3.4,60,260,.35); breath(S('14')+.95,.05); swish(S('14')+.3,.6,700,4000,.05)
for i in range(6): click(S('15')-.1+i*.22,.02,2900)
swish(S('15')+.2,.7,500,3500,.09,.4); swish(S('15')+1.75,.8,500,3500,.09,.6)
t=S('16')-.35; click(t+2.3,.09,1300)
for i,f in enumerate((880,660,440)): m=int(.3*SR); q=np.arange(m)/SR; add(X,np.sin(2*np.pi*f*q)*np.exp(-q*16),t+2.5+i*.08,.022)
swish(t+2.6,.9,300,3000,.06)
X+=babble(S('17')+2.9,E('18')+.3,.05,9,True)
# street: birds + soft chatter, cut to nothing when the question lands
X+=rev(babble(S('19')-.4,E('21')+.12,.0035,10),1.2,.4)
for _ in range(16):
    t=R.uniform(S('19')-.2,S('21')+2); f=R.uniform(2600,4200)
    for k in range(R.integers(2,5)): m=int(.07*SR); q=np.arange(m)/SR; add(X,np.sin(2*np.pi*(f*q+900*q*q*R.choice([-4,5])))*np.sin(np.pi*q/q[-1]),t+k*.11,.010,R.uniform(-.8,.8))
breath(E('21')+1.15,.022)
H=S('23')-.7+.95; m=int(1.6*SR); q=np.arange(m)/SR; dx=np.zeros((2,N)); add(dx,np.sin(2*np.pi*(520*q+260*(1-np.exp(-q*22))/22*3))*np.exp(-q*13)*.5+np.sin(2*np.pi*58*q)*np.exp(-q*3.4)*.9,H,.32); X+=rev(dx,4,.8)
for i in range(int((S('25')-S('24'))/.24)): click(S('24')-.3+i*.24,.028*(1 if i%2 else .7),2300 if i%2 else 1800)
swish(U-.35,.45,200,3000,.18); m=int(.5*SR); q=np.arange(m)/SR; add(X,bp(n1(m),60,900)*np.exp(-q*17)*1.6+np.sin(2*np.pi*72*q)*np.exp(-q*12),U-.02,.34); swish(U+.02,.8,1500,8000,.07); breath(S('28')-.35,.02); breath(S('30')-.55,.03)
X*=env([(0,1),(E('21')+.1,1),(E('21')+.3,.02 if 0 else .3),(E('22')+.2,.6),(S('23')-.7,1),(DUR,1)])
room=np.stack([bp(n1(N),80,900)]*2)*.0018; X+=room
for nm,b in (('music',mus),('sfx',X)):
    print(nm,'peak',round(float(np.abs(b).max()),3),'rms',round(float(np.sqrt((b**2).mean())),4)); wavfile.write(nm+'.wav',SR,b.T.astype(np.float32))
