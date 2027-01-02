# Original score + synthesized sound for "Ratri Pantrandinu": no samples, no library music
import json,numpy as np
src=open('../film/score.py').read(); exec(src.split('# --- 1 hook')[0].replace("E('30')+3.0","E('14')+2.6"))
W=lambda i,k:TL[i]['words'][k][0]
OPEN=W('06',5)+.05; REV=W('12',2)-.15
CUT=dict(cor=5.1,ear=8.15,msg=13.35,ear2=18.1,push=20.15,phone=OPEN+1.3,wide=25.35,face=31.2,soft=34.6,tea=40.9,wake=44.2,jeep=46.6,sal=50.6,off=REV,two=56.7,end=61.35)
X=np.zeros((2,N)); n1=lambda m:R.standard_normal(m)
# --- suspense: low pulse, tightening strings, a three-note question that is never answered
for t,n in((.05,'D1 D2'),(5.1,'D1 D2'),(8.15,'Bb0 Bb1'),(13.35,'A0 A1'),(18.1,'D1 D2')): p(t,n,.34,.03)
s(.05,'D2',5.2,.34,-.2,bright=420); s(2.3,'A3',2.9,.16,.3,bright=1000); s(5.1,'D2',3.2,.36,-.2,bright=420); s(5.1,'Bb3',3.1,.18,.3,bright=1000)
s(8.15,'Bb1',5.3,.42,-.2,bright=420); s(10.6,'E4',2.9,.2,.3,bright=1400); s(13.35,'A1',4.9,.42,-.2,bright=460); s(13.35,'F4',2.5,.16,.3,bright=1500); s(15.3,'Gb4',2.9,.2,.3,bright=1700)
for t0 in(.9,6.0,11.0,16.0):
    for k,n in enumerate('D4 F4 E4'.split()): p(t0+k*.42,n,.16)
for k,n in enumerate('D3 Eb3 E3 F3 Gb3 G3 Ab3'.split()): s(18.1+k*.5,n,OPEN-18.1-k*.5,.13+.03*k,(-1)**k*.4,att=.5,bright=900+260*k)
# --- the door opens: nothing. Then she is asleep, and the key changes to D major
p(W('08',0)-.1,'D2 A2 Gb3',.24,.06)
t=W('08',1)-.1; p(t,'D2 A2 Gb3 A3',.34,.07); pd(t,'D3 Gb3 A3',3.4,.3); s(t,'A3',3.2,.26,.2,bright=1400)
t=W('08',4)-.1; p(t,'B1 Gb2 D3',.32,.06); pd(t,'B2 D3 Gb3',3.4,.36)
for k,n in enumerate('Gb4 A4 B4 A4 - Gb4 E4 D4'.split()):
    if n!='-': p(30.3+k*.52,n,.24)
t=S('09')-.15; p(t,'G1 D3 B3',.36,.06); pd(t,'G2 B2 D3',3.1,.42); s(t,'B3',2.8,.36,.2,bright=1500); p(W('09',4)-.05,'A1 E3 Db4 A4',.36,.06); pd(W('09',4),'A2 Db3 E3',1.8,.42); p(E('09')+.45,'D5',.26); p(E('09')+.85,'B4',.24)
# tea theme
q=.38; t0=S('10')-.1; prog=[('D2','A3 D4'),('B1','Gb3 B3'),('G2','B3 D4'),('A1','E3 A3'),('D2','A3 D4'),('G2','B3 D4')]
for i,(b,c) in enumerate(prog):
    u=t0+i*3*q; p(u,b,.28); p(u+q,c,.14); p(u+2*q,c,.12)
for k,n in enumerate('Gb4 - A4 D5 - Db5 B4 - A4 - - Gb4 A4 - B4 A4 - -'.split()):
    if n!='-': p(t0+k*q,n,.3)
pd(t0,'D3 Gb3 A3',3.3,.32); pd(t0+3.4,'G2 B2 D3',3.3,.36); s(t0+3.4,'D4',3.4,.34,.2,bright=1600)
# three years later: timpani steps, strings climb, stop, then the full chord on her face
def drum(t,g,f=72):
    m=int(.9*SR); z=np.arange(m)/SR; add(X,np.sin(2*np.pi*(f*z+5*(1-np.exp(-z*16))))*np.exp(-z*5)+bp(n1(m),60,420)*np.exp(-z*22)*.4,t,g)
t=CUT['jeep']
for k in range(4): drum(t+.05+k*1.0,.2+.03*k)
s(t,'D2',4.0,.44,-.2,bright=700); s(t,'D3',4.0,.34,.2,bright=1100); s(t+1,'Gb3',3.0,.3,-.3,bright=1300); s(t+2,'A3',2.0,.34,.3,bright=1500)
t=CUT['sal']; s(t,'A2',REV-t-.1,.4,-.2,bright=800); s(t,'E4',REV-t-.1,.3,.3,att=1.2,bright=1900)
for k in range(5): drum(t+.3+k*.5,.11+.025*k,64)
t=REV; drum(t,.5,68); p(t,'D1 D2 A2 Gb3 D4',.6,.02); pd(t,'D3 Gb3 A3 D4',3.3,.62); s(t,'D2',3.2,.56,-.2,bright=900); s(t,'Gb4',3.1,.48,.25,bright=2400); s(t,'A4',3.1,.4,-.3,bright=2500); s(t,'D5',3.0,.3,.1,bright=2600)
for k,n in enumerate('A4 D5 Gb5 E5 D5'.split()): p(t+1.35+k*.38,n,.34)
t=CUT['two']; p(t,'G1 D3 B3',.34,.06); pd(t,'G2 B2 D3',3.9,.42); s(t,'D4',3.0,.36,.2,bright=1500)
t=W('13',2)-.1; p(t,'Gb4',.26); p(t+.4,'A4',.26); p(E('13')+.1,'A1 E3 Db4',.34,.05); p(E('13')+.35,'B4',.3); p(E('13')+.75,'A4',.3)
t0=S('14')-.15
for i,(b,c) in enumerate(prog[:4]):
    u=t0+i*3*q; p(u,b,.32); p(u+q,c,.17); p(u+2*q,c,.15)
for k,n in enumerate('Gb4 - A4 D5 - Db5 B4 - A4 Gb4 - E4'.split()):
    if n!='-': p(t0+k*q,n,.36)
pd(t0,'D3 Gb3 A3',4.6,.42); s(t0,'A3',4.4,.4,.2,bright=1700); t=t0+12*q; p(t,'D2 A2 Gb3 D4',.42,.07); pd(t,'D3 Gb3 A3',2.0,.48); p(t+.5,'A4',.28); p(t+.95,'D5',.26)
mus=rev(P,2.8,.3)+rev(C,2.6,.22)+rev(D_,3.2,.3)
mus*=env([(0,1),(OPEN-.05,1.15),(OPEN+.06,.0),(W('08',0)-.2,.0),(W('08',0)-.12,1),(REV-.5,1),(REV-.12,.06),(REV-.02,1),(DUR-.6,1),(DUR,0)])
# ================= sound
def tick(t,g,hi): m=int(.06*SR); z=np.arange(m)/SR; add(X,(np.sin(2*np.pi*(2300 if hi else 1750)*z)*np.exp(-z*150)+bp(n1(m),1800,7000)*np.exp(-z*230)*.7),t,g,.25)
def beat(t,g):
    for d,k in((0,1),(.2,.62)): m=int(.3*SR); z=np.arange(m)/SR; add(X,np.sin(2*np.pi*(52*z+2.2*(1-np.exp(-z*30))))*np.exp(-z*16)*np.clip(z/.004,0,1),t+d,g*k)
def step(t,g,pan=0,hard=0): m=int(.16*SR); z=np.arange(m)/SR; add(X,bp(n1(m),110,1500)*np.exp(-z*36)+bp(n1(m),1500,6500)*np.exp(-z*60)*(.25+.5*hard),t,g,pan)
def creak(t,d,g,f=420):
    m=int(d*SR); z=np.arange(m)/SR; ph=np.cumsum(f*(1+.25*np.sin(2*np.pi*.9*z)+.05*np.sin(2*np.pi*7*z)))/SR; gr=(np.sin(2*np.pi*np.cumsum(38+14*np.sin(5*z))/SR)>.55); add(X,bp((np.sin(2*np.pi*ph)+.6*np.sin(4.1*np.pi*ph))*gr,250,3800)*np.sin(np.pi*z/d)**1.2,t,g,-.1)
def thud(t,g,f=95): m=int(.35*SR); z=np.arange(m)/SR; add(X,np.sin(2*np.pi*f*z)*np.exp(-z*20)+bp(n1(m),150,1400)*np.exp(-z*42),t,g)
def bed(a,b,lo,hi,g,fi=.3):
    m=int((b-a)*SR); z=np.arange(m)/SR; e=np.clip(np.minimum(z/fi,(b-a-z)/fi),0,1)
    for c in(-.8,.8): add(X,bp(n1(m),lo,hi)*e*(1+.25*np.sin(2*np.pi*.23*z+c)),a,g,c)
def cricket(a,b,g):
    t=a
    while t<b: m=int(.34*SR); z=np.arange(m)/SR; add(X,np.sin(2*np.pi*4300*z)*(np.sin(2*np.pi*34*z)>0)*np.sin(np.pi*z/.34),t,g,R.uniform(-.7,.7)); t+=R.uniform(.45,.9)
def bird(t,g,pan,f0=2600,k=3):
    for i in range(k): m=int(.16*SR); z=np.arange(m)/SR; f=f0*(1+.22*np.sin(np.pi*z/.16)); add(X,np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*z/.16)**2,t+i*.21,g,pan)
def clink(t,g):
    m=int(.5*SR); z=np.arange(m)/SR; add(X,(np.sin(2*np.pi*3150*z)+.6*np.sin(2*np.pi*5220*z))*np.exp(-z*26),t,g,.1); thud(t,g*1.2,140)
# the clock: even at first, then faster as he loses patience
t=.05;k=0
while t<OPEN-.1: tick(t,.10 if t<13 else .12,k%2==0); t+=.5 if t<18 else max(.24,.5-(t-18)*.075); k+=1
m=int(3.5*SR); z=np.arange(m)/SR; add(X,sum(a*np.sin(2*np.pi*f*z) for f,a in((392,1),(786,.5),(1180,.35),(2110,.15)))*np.exp(-z*1.5),.0,.06,-.3)   # midnight chime
t=8.3
while t<OPEN-.05: beat(t,.16+.012*(t-8)); t+=max(.5,1.0-(t-8.3)*.036)
cricket(.2,OPEN,.011); bed(0,CUT['jeep'],150,900,.005); cricket(28,CUT['jeep']-.4,.009)
for k in range(3): step(3.3+k*.62,.07,.2)
creak(5.9,1.3,.11,300); thud(7.72,.3); 
for d in(0,.34): # phone buzz
    m=int(.24*SR); z=np.arange(m)/SR; add(X,(np.sign(np.sin(2*np.pi*165*z))*.4+np.sin(2*np.pi*165*z))*np.sin(np.pi*z/.24)**.5,14.65+d,.10)
m=int(.5*SR); z=np.arange(m)/SR; add(X,(np.sin(2*np.pi*1318*z)+.5*np.sin(2*np.pi*1976*z))*np.exp(-z*11),14.65,.07)
m=int((OPEN-18.4)*SR); z=np.linspace(0,1,m); add(X,bp(n1(m),500,7500)*z**3,18.4,.085)                                                                   # riser
creak(OPEN-.25,.9,.24,360); thud(OPEN+.02,.34,70); m=int(1.6*SR); z=np.arange(m)/SR; add(X,bp(n1(m),300,5000)*np.exp(-z*4),OPEN,.05)
bed(CUT['phone'],W('08',0),400,3200,.006,.1)
clink(43.5,.11); creak(44.2,.7,.07,380)
for t,pn in((46.9,.6),(49.6,-.5),(51.7,.4),(57.0,-.5),(60.2,.5)): bird(t,.04,pn,R.uniform(2300,3200),R.integers(2,5))
m=int(1.6*SR); z=np.arange(m)/SR; add(X,(np.sin(2*np.pi*46*z)+.5*np.sin(2*np.pi*92*z)+.3*bp(n1(m),80,700))*np.clip(z/.1,0,1)*np.exp(-np.maximum(z-.6,0)*5),45.9,.12)   # engine stops
for t in(47.55,48.45,49.35,50.1): step(t,.3,0,1)
thud(50.72,.3,120); step(50.72,.34,0,1); m=int(.25*SR); z=np.linspace(0,1,m); add(X,bp(n1(m),900,6000)*np.sin(np.pi*z)**2,50.5,.05)            # heels together, salute
m=int(.9*SR); z=np.linspace(0,1,m); add(X,bp(n1(m),700,9000)*z**2.5,REV-.92,.07)
bed(CUT['jeep'],CUT['end'],300,2400,.006); cricket(CUT['end']+.2,DUR-.5,.011); bed(CUT['end'],DUR,150,900,.005); clink(W('14',4)+.35,.07)
for k in range(3): tick(DUR-1.5+k*.5,.1,k%2==0)
X+=np.stack([bp(n1(N),80,900)]*2)*.0012
for nm,b in (('music',mus),('sfx',X)): print(nm,round(float(np.abs(b).max()),3),round(float(np.sqrt((b**2).mean())),4)); wavfile.write(nm+'.wav',SR,b.T.astype(np.float32))
