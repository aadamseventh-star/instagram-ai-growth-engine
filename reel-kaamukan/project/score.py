# Original score + synthesized sound for "Kaamukan": no samples, no library music
import json,numpy as np
src=open('../film/score.py').read(); exec(src.split('# --- 1 hook')[0].replace("E('30')+3.0","E('14')+4.2"))
W=lambda i,k:TL[i]['words'][k][0]
CUT=dict(gate=4.7,meet=9.9,him=13.45,her=15.35,jas=20.1,rew=25.45,side=27.35,back=29.5,photo=34.2,forgot=38.55,rings=45.35,prom=47.7,rain=50.95,mir=53.65,end=58.0)
# a shy little waltz in F: her heart at seventy-two. The tune stops one note short until the end
def waltz(t0,bars,q=.36,g=.26,mel=None,gm=.3):
    for i,(b,c) in enumerate(bars):
        t=t0+i*3*q; p(t,b,g); p(t+q,c,g*.5); p(t+2*q,c,g*.42)
    if mel:
        for k,n in enumerate(mel.split()):
            if n!='-': add(P,piano(n,gm),t0+k*q,1,.2)
F_=('F2','A3 C4'); C_=('E2','G3 C4'); D_m=('D2','A3 D4'); B_=('Bb1','F3 Bb3'); G_=('G2','Bb3 D4'); A_=('A1','E3 Db4')
q=.36
waltz(.05,[F_,C_,D_m,B_],q,.24,'- - - C5 A4 F4 G4 - - F4 - -',.26)
waltz(CUT['gate']-.1,[F_,C_,D_m,G_],q,.27,'C5 - A4 F4 - G4 A4 - F4 D4 - -',.32); s(CUT['gate'],'A3',4.4,.3,.2,bright=1500); pd(CUT['gate'],'F3 A3 C4',4.6,.26)
waltz(CUT['meet'],[B_,F_,C_],q,.2,'D5 - - C5 - - - - -',.24); p(S('05')-.1,'D2 A3 F4',.26); p(E('05')+.15,'A4',.26)
# she almost remembers: the tune tries twice and loses its way
t=S('06')-.25; pd(t,'D3 F3 A3',4.8,.36); s(t,'D4',2.1,.34,.2,bright=1400); p(W('06',0)+.1,'C5',.2); p(W('06',1)+.55,'A4',.22); p(W('06',1)+.95,'F4',.22); s(W('06',2),'Db4',1.9,.36,.2,bright=1200); p(E('06')+.25,'E4',.18); p(E('06')+.2,'A1 E3',.2)
waltz(CUT['jas'],[F_,C_,D_m,B_],q,.28,'C5 - A4 F4 - G4 A4 - F4 D4 - -',.34); pd(CUT['jas'],'F3 A3 C4',4.9,.36); s(CUT['jas'],'C4',4.6,.36,.2,bright=1800)
# rewind: everything stops but a held breath
r0=CUT['rew']; s(r0,'A4',4.0,.16,.3,att=1.2,bright=2600); s(r0+.2,'D3',3.9,.3,-.2,att=1.0,bright=700)
t=CUT['back']; p(t+.05,'D2 A2 F3',.34); pd(t,'D3 F3 A3',4.6,.36); p(W('09',2)-.05,'Bb1 F3 D4',.3)
for k,n in enumerate('A4 F4 E4 D4'.split()): p(E('09')+.2+k*.34,n,.2)
# "that... is my grandfather": silence, then the warmth
t=W('10',2)-.1; p(t,'Bb1 F2 D3 Bb3',.42,.06); pd(t,'Bb2 D3 F3 Bb3',4.2,.52); s(t,'D4',3.4,.5,.2,bright=1900); s(t,'Bb2',3.4,.46,-.2,bright=800); p(E('10')+.35,'C5',.34); p(E('10')+.8,'A4',.32); p(E('10')+1.25,'F4',.32); p(E('10')+1.7,'G4',.3)
t=S('11')-.1; p(t,'D2 A2 F3',.34); pd(t,'D3 F3 A3',3.1,.34); s(t,'D3',3.0,.44,-.1,bright=800); t=W('11',3); p(t,'G1 D3 Bb3',.32); pd(t,'G2 Bb2 D3',4.0,.38); s(t,'Bb3',2.6,.5,.2,bright=1300); s(t+2.3,'A3',2.2,.5,.2,bright=1300)
for k,n in enumerate('C5 A4 F4 -'.split()):
    if n!='-': p(E('11')+.45+k*.62,n,.3-.05*k)
t=CUT['rings']; p(t,'F2 C3 A3',.28,.06); pd(t,'F3 A3 C4',2.6,.34)
t=S('13')-.15; p(t,'Bb1 F3 D4',.34,.05); pd(t,'Bb2 D3 F3',3.2,.44); s(t,'F4',2.9,.36,.2,bright=1700); p(E('13')+.3,'C5',.3); p(E('13')+.72,'A4',.3); p(E('13')+1.14,'F4',.3); p(E('13')+1.62,'G4',.28)
t=CUT['rain']; p(t,'D2 A2 F3',.34); pd(t,'D3 F3 A3',2.9,.42); s(t,'D3',2.9,.42,-.2,bright=900)
p(W('14',3)-.05,'Bb1 F3 D4',.3); pd(W('14',3),'Bb2 D3 F3',1.6,.34)
t=W('14',4)-.1; waltz(t,[F_,C_,D_m],q,.34,'C5 - A4 F4 - G4 A4 - C5',.42); pd(t,'F3 A3 C4',3.2,.5); s(t,'C4',3.2,.5,.2,bright=2000); s(t,'F2',3.2,.42,-.2,bright=800)
t=CUT['end']+.15; p(t,'Bb1 F2 D3 Bb3',.44,.06); pd(t,'Bb2 D3 F3',2.0,.5); p(t+.5,'C5',.4); p(t+.86,'A4',.38); p(t+1.3,'F4',.38); p(t+1.8,'G4',.38); pd(t+1.8,'C3 E3 G3',1.1,.42); p(t+2.55,'F2 C3 A3 F4',.42,.07); pd(t+2.5,'F2 C3 A3',1.9,.5) # the missing note, at last
mus=rev(P,2.8,.3)+rev(C,2.6,.22)+rev(D_,3.2,.3)
m1=W('10',0); mus*=env([(0,1),(r0-.25,1),(r0+.05,.35),(CUT['back']-.1,.5),(CUT['back'],1),(CUT['photo']-.1,1),(m1-.05,.12),(W('10',2)-.16,.05),(W('10',2)-.1,1),(DUR-.8,1),(DUR,0)])
# ================= sound
X=np.zeros((2,N)); n1=lambda m:R.standard_normal(m)
def swish(t,d,lo,hi,g,pan=0,up=True):
    m=int(d*SR); z=np.linspace(0,1,m); add(X,bp(n1(m),lo,hi)*np.sin(np.pi*(z**(1.6 if up else .6)))**2,t,g,pan)
def step(t,g,pan=0): m=int(.14*SR); z=np.arange(m)/SR; add(X,bp(n1(m),150,1600)*np.exp(-z*38)+bp(n1(m),1500,6000)*np.exp(-z*70)*.25,t,g,pan)
def creak(t,d,g,f=420):
    m=int(d*SR); z=np.arange(m)/SR; ph=np.cumsum(f*(1+.25*np.sin(2*np.pi*.9*z)+.05*np.sin(2*np.pi*7*z)))/SR; gr=(np.sin(2*np.pi*np.cumsum(38+14*np.sin(5*z))/SR)>.55); add(X,bp((np.sin(2*np.pi*ph)+.6*np.sin(4.1*np.pi*ph))*gr,250,3800)*np.sin(np.pi*z/d)**1.2,t,g,-.2)
def bird(t,g,pan,f0=2600,k=3):
    for i in range(k):
        m=int(.16*SR); z=np.arange(m)/SR; f=f0*(1+.22*np.sin(np.pi*z/.16)); add(X,np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*z/.16)**2,t+i*.21,g,pan)
def bed(a,b,lo,hi,g,fi=.3):
    m=int((b-a)*SR); z=np.arange(m)/SR; e=np.clip(np.minimum(z/fi,(b-a-z)/fi),0,1)
    for c in(-.8,.8): add(X,bp(n1(m),lo,hi)*e*(1+.25*np.sin(2*np.pi*.23*z+c)),a,g,c)
bed(0,CUT['rew'],300,2400,.006); bed(CUT['back'],CUT['forgot'],300,2400,.006)
for t,pn in((.9,.6),(3.1,-.5),(6.1,.4),(8.9,-.6),(12.2,.5),(17.3,-.5),(22.4,.6),(31.9,.5),(36.6,-.5),(56.4,.5),(59.3,-.4)): bird(t,.045,pn,R.uniform(2300,3200),R.integers(2,5))
creak(5.5,.75,.16,470)                                   # gate
for i in range(6): step(6.9+i*.52,.16+.02*i,.1*(-1)**i)
for i in range(3): step(9.95+i*.42,.2,-.4)
swish(20.9,.5,1500,7000,.035,.2); swish(22.3,.5,1500,7000,.03,.2)
# rewind: tape whirr + steps and gate creak sucked backwards
A0=int(5.4*SR);B0=int(9.7*SR); rv=X[:,A0:B0][:,::-1]; L=int((CUT['side']-r0)*SR); idx=np.linspace(0,rv.shape[1]-1,L); a=int(r0*SR)
for c in(0,1): X[c,a:a+L]+=np.interp(idx,np.arange(rv.shape[1]),rv[c])*1.5
m=int((CUT['back']-r0)*SR); z=np.arange(m)/SR; wob=np.sin(2*np.pi*np.cumsum(900+700*np.sin(2*np.pi*3.1*z)+900*z/z[-1])/SR)*bp(n1(m),20,90)*6; add(X,(bp(wob,400,5200)*.5+bp(n1(m),900,4200)*.5)*np.sin(np.pi*np.clip(z/z[-1],0,1))**.6,r0,.045)
for t in(r0-.02,CUT['side'],CUT['back']-.03):
    m=int(.09*SR); z=np.arange(m)/SR; add(X,np.sin(2*np.pi*150*z)*np.exp(-z*45)+bp(n1(m),800,5000)*np.exp(-z*90),t,.22)
creak(CUT['back']+.25,1.1,.2,300); 
for i in range(3): step(31.3+i*.6,.15)
m=int(.3*SR); z=np.arange(m)/SR; add(X,np.sin(2*np.pi*95*z)*np.exp(-z*22)+bp(n1(m),150,900)*np.exp(-z*40),33.7,.16)
swish(36.9,.9,1800,7000,.03,.2)
def cricket(a,b,g):
    t=a
    while t<b:
        m=int(.34*SR); z=np.arange(m)/SR; add(X,np.sin(2*np.pi*4300*z)*(np.sin(2*np.pi*34*z)>0)*np.sin(np.pi*z/.34),t,g,R.uniform(-.7,.7)); t+=R.uniform(.45,.9)
cricket(CUT['forgot']+.3,CUT['rain']-.3,.014); bed(CUT['forgot'],CUT['rain'],150,900,.005)
# monsoon
a,b=CUT['rain']-.15,CUT['mir']+.15; bed(a,b,700,9000,.055,.18); bed(a,b,120,700,.03,.18)
for _ in range(160):
    m=int(.03*SR); z=np.arange(m)/SR; add(X,np.sin(2*np.pi*R.uniform(700,2200)*z)*np.exp(-z*180),R.uniform(a,b-.1),R.uniform(.01,.05),R.uniform(-.8,.8))
for i in range(5): step(CUT['rain']+.2+i*.5,.14)
bed(CUT['mir'],DUR,300,2400,.006)
X+=np.stack([bp(n1(N),80,900)]*2)*.0012
for nm,b in (('music',mus),('sfx',X)): print(nm,round(float(np.abs(b).max()),3),round(float(np.sqrt((b**2).mean())),4)); wavfile.write(nm+'.wav',SR,b.T.astype(np.float32))
