# Original score + synthesized sound for "Ente Peru": no samples, no library music
import json,numpy as np
src=open('../film/score.py').read(); exec(src.split('# --- 1 hook')[0].replace("E('30')+3.0","E('15')+3.3"))
W=lambda i,k:TL[i]['words'][k][0]
BT=.46; D0=E('13')+1.55; TAP=W('10',0); TP=W('10',2)
# her name as two notes: Mee-ra = A4 -> D5, unfinished (A4 only) until somebody says it
p(.05,'D2 A2 F4',.4); pd(.05,'D3 A3',5,.3); p(1.9,'A4',.3); p(2.7,'A4',.22)
t=S('02')-.1; p(t,'Bb1 F3 D4',.3,.05); pd(t,'Bb2 D4 F4',2.4,.26); p(E('02')-.35,'A4',.24)
t=S('03')-.15                                               # everyone calls: nervous pulse that piles up
for i in range(13): add(P,piano(['D3','A3','D4','F4'][min(3,i//4)] if i%2==0 else 'A3',.2+.012*i),t+i*.33,1,-.2+.03*i)
p(S('06')-.05,'Bb1 F2 D3',.34); s(S('06'),'D3',4.6,.36,.2,bright=800); pd(S('06'),'Bb2 D3 F3',4.5,.3); p(W('06',4),'G1 D3 Bb3',.3); p(E('06')+.15,'A4',.3); p(E('06')+.6,'A4',.16)
# the stage remembered: D major lifts
t=S('07')-.5; pd(t,'D3 Gb3 A3 D4',4.6,.55); arp(t,.23,'D2 A2 D3 Gb3 A3 D4 Gb4 A4 D5 A4 Gb4 D4 G2 D3 G3 B3 D4 G4 B4 D5 A4 E4',.34); s(t,'D4',4.4,.34,.2,bright=2000)
t=S('08')-.35; p(t,'D2 F3 A3',.34); s(t,'F3',2.6,.44); s(t+2.6,'E3',2.0,.44); p(t+2.4,'C2 G3 E4',.3); p(W('08',5),'Bb1 F3 D4',.32); s(W('08',5),'D3',3.1,.45); pd(t,'D3 F3 A3',5,.3)
p(S('09')-.1,'G1 D2 Bb2',.32); s(S('09')-.6,'G2',3.0,.38,-.1,bright=700); p(E('09')+.25,'A1 E3',.24)
# tapping foot : a tune trying to start
def drum(t,f,g,d=9,pan=0):
    m=int(.5*SR); q=np.arange(m)/SR; x=np.sin(2*np.pi*np.cumsum(f*(1+.35*np.exp(-q*38)))/SR)*np.exp(-q*d)+.25*np.sin(2*np.pi*f*2.02*q)*np.exp(-q*d*1.9)+bp(R.standard_normal(m),700,3800)*np.exp(-q*90)*.3; add(C,bp(x,50,4200),t,g,pan)
i=0
while TAP+i*BT<E('10')-1.5:
    t=TAP+i*BT; add(P,piano(['D3','A3','D4','A3'][i%4],.2),t,1,-.2); i%2==0 and i>2 and add(P,piano(['F4','E4','D4','A4'][(i//2)%4],.16),t,1,.2); i+=1
t=S('11')-.1; p(t,'Bb1 F3 D4',.3,.05); pd(t,'Bb2 D4 F4',4.2,.34); p(W('11',1),'C5',.22); p(E('11')+.2,'A4',.2)
t=S('12')-.1; p(t,'F2 C4 A4',.28,.05); pd(t,'F3 A3 C4',4.4,.32); s(E('12')+.25,'A3',2.0,.42,.2); s(E('12')+1.9,'Bb3',1.6,.42,.2); s(E('12')+3.2,'C4',1.1,.4,.2); p(E('12')+.3,'D2 A2 F3',.26); p(E('12')+2.0,'G2 D3 Bb3',.26); pd(E('12')+.3,'D3 F3 A3',3.2,.26)
# 13: "Next on stage..." : no music at all. Her name lands alone, then the finished two notes
n=W('13',2); p(n+.62,'A4',.34); p(n+.98,'D5',.46); pd(n+.98,'D3 Gb3 A3',1.0,.22)
# dance: D major, mridangam-style drum in adi-like eights
prog=[('D2 A2 D3','Gb3 A3 D4'),('G2 D3 G3','G3 B3 D4'),('A2 E3 A3','A3 Db4 E4'),('D2 A2 D3','Gb3 A3 D4')]
mel='A4 D5 - E5 Gb5 E5 D5 A4 B4 D5 - B4 A4 - Gb4 A4 A4 D5 E5 Gb5 G5 Gb5 E5 D5 E5 - Db5 E5 D5 - - -'.split(); MM=32
end=S('15')-.5; i=0
while D0+i*BT/2<end-.1 and i<36:
    t=D0+i*BT/2; k=i%8; full=i>=4
    drum(t,*(dict([(0,(98,.5,7)),(1,(310,.10,22)),(2,(240,.2,16)),(3,(310,.13,22)),(4,(120,.36,9)),(5,(310,.10,22)),(6,(240,.24,16)),(7,(330,.17,24))])[k]),pan=-.15 if k%2 else .1)
    if full:
        b,c=prog[(i//8)%4]
        if k==0: p(t,b,.46); pd(t,c,1.5,.5); s(t,c.split()[0],1.75,.5,-.2,att=.25,bright=1600)
        if k in(3,6): p(t,c,.24)
        j=i-4
        if j<MM and mel[j]!='-': add(P,piano(mel[j],.46),t,1,.2); add(C,bow(mel[j],.34,.34,att=.06,rel=.3,bright=3200),t,1,.25)
    i+=1
t=end+.1; p(t,'D2 A2 Gb3 D4',.42,.05); pd(t,'D3 Gb3 A3',6,.42); p(W('15',2)+.1,'A4',.36); p(W('15',2)+.48,'D5',.44); p(W('15',3)-.15,'G2 D3 B3',.3,.05); pd(W('15',3)-.1,'G3 B3 D4',3,.34); p(E('15')+.35,'A4',.34); p(E('15')+1.1,'A4',.2); p(E('15')+1.05,'D2 A2',.26)   # question left open -> loops to bar 1
mus=rev(P,2.8,.3)+rev(C,2.6,.22)+rev(D_,3.2,.3)
n13=S('13'); mus*=env([(0,1),(n13-.9,1),(n13-.25,0),(n+.5,0),(n+.6,1),(DUR-.7,1),(DUR,.0)])
# ================= sound
X=np.zeros((2,N)); n1=lambda m:R.standard_normal(m)
def swish(t,d,lo,hi,g,pan=0,up=True):
    m=int(d*SR); q=np.linspace(0,1,m); add(X,bp(n1(m),lo,hi)*np.sin(np.pi*(q**(1.6 if up else .6)))**2,t,g,pan)
def click(t,g,f=1900): m=int(.05*SR); q=np.arange(m)/SR; add(X,np.sin(2*np.pi*f*q)*np.exp(-q*130)+bp(n1(m),900,6000)*np.exp(-q*170)*.8,t,g)
def steel(t,g,f=700,d=5):
    m=int(1.1*SR); q=np.arange(m)/SR; add(X,bp(sum(a*np.sin(2*np.pi*f*r*q+r)*np.exp(-q*d*r**.6) for r,a in ((1,1),(2.76,.6),(5.4,.35),(8.9,.2))),300,9000),t,g,.1)
JB=[]                                                       # one anklet shake = ~26 tiny brass bells
for _ in range(8):
    m=int(.42*SR); z=np.zeros(m)
    for _ in range(26):
        a=int(abs(R.normal(0,.022))*SR); L=m-a; q=np.arange(L)/SR; f=R.uniform(3100,7600); z[a:]+=R.uniform(.3,1)*(np.sin(2*np.pi*f*q)+.5*np.sin(2*np.pi*f*1.52*q))*np.exp(-q*R.uniform(16,34))
    JB.append(bp(z,1800,11000)/np.abs(z).max())
def jingle(t,g,pan=0): add(X,JB[R.integers(8)],t,g,pan)
def thump(t,g): m=int(.22*SR); q=np.arange(m)/SR; add(X,np.sin(2*np.pi*(88-120*q)*q)*np.exp(-q*24)+bp(n1(m),120,900)*np.exp(-q*55)*.9,t,g)
# pencil scratches on paper, rain-free quiet kitchen
for a,k in ((.15,4),(W('15',2)+.0,7)):
    for i in range(k): swish(a+i*.135,.12,2200,7000,.05,.2,i%2)
swish(0,S('07')-.6,300,2500,.006); 
# crackling oil + popping mustard
def fry(a,b,g):
    swish_n=int((b-a)*SR); x=bp(n1(swish_n),2500,11000)*.35; e=np.clip(np.minimum(np.arange(swish_n)/SR/.25,(b-a-np.arange(swish_n)/SR)/.5),0,1); add(X,x*e,a,g*.5)
    for _ in range(int((b-a)*26)): 
        m=int(.02*SR); q=np.arange(m)/SR; add(X,np.sin(2*np.pi*R.uniform(1200,4200)*q)*np.exp(-q*320)+n1(m)*np.exp(-q*420)*.5,R.uniform(a,b-.15),g*R.uniform(.4,2.6),R.uniform(-.6,.6))
fry(3.0,6.6,.012); fry(W('10',0)-.6,W('10',2)-.2,.075); fry(W('10',2)-.2,E('10'),.02)
for i in range(40):
    t=TAP+i*BT
    if W('10',2)-.3<t<W('10',5)-.3: thump(t,.2)
for k in ('03','04','05'): swish(S(k)-.15,.28,500,4500,.11,{'03':-.5,'04':.6,'05':-.6}[k])
steel(S('05')-.1,.03,900,8)
def crowd(a,b,g):
    m=int((b-a)*SR); x=np.zeros((2,m))
    for _ in range(int((b-a)*190)):
        j=int(R.uniform(0,m-900)); q=np.arange(800)/SR; c=R.integers(2); x[c,j:j+800]+=bp(n1(800),700,4200)*np.exp(-q*210)*R.uniform(.3,1)
    e=np.clip(np.minimum(np.arange(m)/SR/.5,(b-a-np.arange(m)/SR)/.9),0,1); o=np.zeros((2,N)); i=int(a*SR); q=min(m,N-i); o[:,i:i+q]=(x*e)[:,:q]; return rev(o,1.8,.6)*g
X+=crowd(S('07')-.5,S('08')-.3,.16)
for i in range(8): jingle(S('07')-.5+i*BT,.10)
jingle(S('08')+.15,.17); jingle(S('08')+1.0,.1); jingle(S('08')+1.8,.13); L=W('08',5)-.5; steel(W('08',2)+1.2,.16,420,3.2); click(W('08',2)+1.2,.25,900)
for i in range(5): swish(S('09')-.6+i*.48,.5,200,1500,.045,.3-.15*i)
jingle(S('12')-.35,.16); jingle(S('12')+.15,.09); jingle(E('12')+.1,.08)
for i in range(6): jingle(E('12')+2.05+i*.24,.06+.015*i,.3)
swish(E('12')+2.9,.3,900,5000,.05,.2)
steel(S('13')-.35,.05,1500,9)
i=0
while D0+i*BT<S('15')-.55 and i<18:
    t=D0+i*BT; thump(t,.5 if i<2 else .34); jingle(t,.34 if i<2 else .24,-.3 if i%2 else .3); i>1 and jingle(t+BT/2,.11); i>7 and i%4==3 and jingle(t+BT*.75,.1); i+=1
g0=W('14',3)-.25; swish(g0,1.9,300,6000,.10); X+=crowd(g0+.8,S('15')+.6,.3)
for t in (S('02')-.45,S('06')-.35,n+.15): swish(t,.7,500,2600,.035)
X+=np.stack([bp(n1(N),80,900)]*2)*.0016
for nm,b in (('music',mus),('sfx',X)): print(nm,round(float(np.abs(b).max()),3),round(float(np.sqrt((b**2).mean())),4)); wavfile.write(nm+'.wav',SR,b.T.astype(np.float32))
