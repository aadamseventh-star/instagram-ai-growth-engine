# Original score + synthesized sound for "Kazhicho?" : instruments shared with the first film, new music
import json,numpy as np
src=open('../film/score.py').read(); exec(src.split('# --- 1 hook')[0].replace("E('30')+3.0","E('14')+5.0").replace('seed=7','seed=7'))
W=lambda i,k:next(w[0] for w in [TL[i]['words'][k]])
# theme: her question, two notes then a rise (Mo-le ... ka-zhi-cho)  A4 F4 | G4 A4 C5
def ask(t,v=.34,o=0): 
    for q,n in zip((0,.34,1.05,1.3,1.6),('A4','F4','G4','A4','C5')): add(P,piano(n,v),t+q,1,.1)
t=.05; st=.36
arp(t,st,'F2 C3 A3 C4 F4 C4 A3 C4 D2 A2 F3 A3 D4 -',.34); pd(t,'F3 A3 C4',4.4,.34)
t=S('02')-.1; p(t,'Bb1 F3 D4',.3,.05); pd(t,'Bb2 D4 F4',2.5,.3); ask(E('02')-.1,.2)
t=S('03')-.35
for i in range(9): add(P,piano('D3' if i%2==0 else 'A3',.2),t+i*.36,1,-.2)
s(t,'D3',3.2,.34,.2,bright=800)
t=S('04')-.3; p(t,'Bb1 F2 D3',.4); s(t,'Bb2',2.2,.4); p(S('04')+1.3,'G1 D2 Bb2',.38); s(S('04')+1.3,'G2',2.6,.42); s(S('04')+1.4,'D4',2.6,.2,.3)
t=S('05')-.45; p(t,'F2 C3 A3',.3,.05); pd(t,'F3 A3 C4',2.8,.3)
t=S('06')-.4; s(t,'D2',5,.48,bright=520); s(t+.8,'F3',2.4,.34,.2); s(W('06',3)-.1,'E3',2.6,.36,.2); p(E('06')+.15,'A1 E2 C3',.32); s(W('06',3),'Eb4',2.0,.12,.4,vib=.007)
# the phone stays quiet: single notes, far apart
t=S('07')-.4
for q,n in [(0,'D3'),(1.5,'A3'),(3.0,'F3')]: add(P,piano(n,.3),t+q)
s(W('07',5)-.1,'Bb2',3.0,.36,bright=700)
# running home
t=S('08')-.35
for i in range(10): add(P,piano(['D3','A3','F3','A3'][i%4],.24+.02*i),t+i*.19,1,-.2); 
s(t,'D2',2.2,.5,bright=600,att=.3); s(t,'A2',2.2,.4,.2,att=.3)
t=W('08',3)-.25; p(t,'Bb1 F2 D3 F3',.42,.06); s(t,'D4',3.0,.3,.2); pd(t,'Bb2 D3 F3',3.4,.34)
s(S('09')-.3,'E4',3.2,.09,.3,vib=.006)
p(E('09')+.35,'D2 A2 Eb3',.42,.05); s(E('09')+.3,'D2',4.5,.5,bright=420); s(S('10'),'A3',3.3,.26,.2); s(W('10',1),'F4',2.6,.15,-.2)
# her hand, her question: music almost gone, then the theme in full
add(P,piano('A3',.2),S('11')-.1); pd(S('11'),'D3 F3 A3',3.6,.16)
U=E('11')+.45; ask(U,.42); p(U,'F2 C3 A3',.42,.05); pd(U,'F3 A3 C4 E4',5,.42); s(U+1.6,'C5',2.6,.22,.2,bright=1900)
def mel(t,seq,v):
    for n,d in seq: s(t,n,d,v,.18,att=.3,rel=.8,bright=2000); t+=d
V=S('12')-.2
mel(V,[('A4',1.5),('G4',.9),('F4',1.6),('D4',1.4),('F4',1.2),('G4',1.4),('A4',2.2)],.26)
for q,ns in enumerate(['D2 A2 F3 A3 D4 A3 F3 A3','Bb1 F2 D3 F3 Bb3 F3 D3 F3','C2 G2 E3 G3 C4 G3 E3 G3']):
    arp(V+q*2.72,.34,ns,.3)
    for i,n in enumerate(ns.split()[:3]): s(V+q*2.72,n if n!='Bb1' else 'Bb2',2.5,.3,-.3+.3*i,att=.6,rel=.9)
t=S('14')-.3; p(t,'F2 C3 A3',.3,.05); pd(t,'F3 A3 C4',6,.38)
ask(E('14')+.35,.46); t=E('14')+1.9; arp(t,.36,'F2 C3 A3 C4 F4 A4 C5 -',.34); s(t,'F3',2.4,.34); s(t,'A4',2.3,.26,.2,bright=1900)
mus=rev(P,3.0,.34)+rev(C,3.6,.42,seed=5)*.95+rev(D_,3,.2,seed=9)*.8
mus*=env([(0,1),(S('05')-.1,1),(E('10')+.3,1),(S('11')-.2,.5),(W('11',2)-.3,.45),(W('11',2)-.1,.0),(E('11')+.3,0),(U-.02,1),(DUR-.5,1),(DUR,.0)])
# sound design: reuse the rain / step / click generators
X=np.zeros((2,N)); n1=lambda n:R.standard_normal(n)
ex=src.split('# ================= sound design')[1]; ex=ex[ex.index('rain=np.stack'):]
exec(ex[:ex.index('G=env(')]); i0=ex.index('def step('); exec(ex[i0:ex.index('def walk(')]); i0=ex.index('def swish('); exec(ex[i0:ex.index("breath(S('03')")]); i0=ex.index('def thunder('); exec(ex[i0:ex.index('thunder(.0,1.0)')])
n4=W('04',1); n7=W('07',5); n8=W('08',3)
G=env([(0,.6),(S('03')-.5,.55),(S('03')-.3,.08),(S('04')-.5,.08),(S('04')-.3,1),(n4-.2,1),(n4,.4),(S('05')-.5,.4),(S('06')-.5,.3),(S('06')-.3,.04),(S('07')-.5,.04),(n7-.2,.0),(n7,.35),(S('08')-.5,.4),(S('08')-.35,1.1),(n8-.3,1.0),(n8,.62),(S('09'),.3),(S('10')-.9,.5),(S('11')-.4,.25),(W('11',2)-.2,.12),(E('11')+.6,.12),(U+1,.3),(S('13')-.6,.25),(S('13')-.4,.12),(S('14')-.5,.3),(E('14')+2.4,.4),(E('14')+2.8,.6),(DUR,.6)])
X+=(rain*.05*lfo+drops*.16)*G; thunder(S('08')-.3,.55)
def ring(t,d,g,muf=False):   # soft two-note ringtone plus table buzz
    k=t
    while k<t+d-.05:
        for j,f in enumerate((1318.5,1046.5,1174.7)):
            m=int(.5*SR); q=np.arange(m)/SR; x=(np.sin(2*np.pi*f*q)+.3*np.sin(4*np.pi*f*q))*np.exp(-q*9); add(X,bp(x,None,1200 if muf else 6000),k+j*.15,g,.1)
        m=int(.55*SR); q=np.arange(m)/SR; add(X,bp(np.sign(np.sin(2*np.pi*78*q))*np.sin(np.pi*q/q[-1]),60,900),k,g*.7); k+=1.15
ring(S('04')-.2,1.2,.035); ring(n4+.05,2.6,.06); ring(S('06')-.4,1.55,.07); click(S('06')+1.1,.12,1400)
for i in range(3): click(S('02')-.5+i*.0,.0)
for i in range(int((n7-S('07')+.1)/.5)): click(S('07')-.4+i*.5,.035*(1 if i%2 else .7),2300 if i%2 else 1800)   # clock
k=S('08')-.35
while k<n8-.35: step(k,.2); k+=.285
step(n8-.2,.14); step(n8+.25,.1); breath(S('08')+.2,.05); breath(S('10')-.55,.03); breath(E('10')+.7,.03); breath(S('12')-.5,.035)
for i in range(7): swish(S('13')-.4+i*.33,.3,1200,5200,.018,.1); 
for i in range(3): m=int(.5*SR); q=np.arange(m)/SR; add(X,bp(sum(np.sin(2*np.pi*f*q)*np.exp(-q*12) for f in (2100,3350,4800)),900,9000),S('13')-.2+i*.9,.008,.2)
swish(S('11')+.35,.6,300,1800,.04)
X+=np.stack([bp(n1(N),80,900)]*2)*.0016
for nm,b in (('music',mus),('sfx',X)): print(nm,round(float(np.abs(b).max()),3),round(float(np.sqrt((b**2).mean())),4)); wavfile.write(nm+'.wav',SR,b.T.astype(np.float32))
