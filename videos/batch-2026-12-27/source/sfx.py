# Original synthesised sound for one film + narration -> <film>/audio/mix.wav. No samples, no music. Usage: sfx.py <film>
import sys,re,os,wave,numpy as np
v=sys.argv[1]; B='/tmp/claude-0/s/510326902615/scratchpad/b6'; os.chdir(f'{B}/{v}')
S='/tmp/claude-0/s/510326902615/scratchpad'
D=float(re.search(r'DURATION = ([\d.]+)',open('src/shots.js').read())[1])
exec(open(S+'/train/sfx.py').read().split('# train bed')[0].replace('28.4',str(D)))
L=open(S+'/v2/sfx.py').read().split('\n')
exec('\n'.join(l+('\n'+L[i+1] if l.rstrip().endswith(':') else '') for i,l in enumerate(L) if re.match(r'def (knock|bed|pop|thud|tick|riser|hit|wind|splash)\b',l)))
n=lambda d:rng.standard_normal(int(d*SR))
def click(x,g=.5): add(out,x,clang(1700,.12,3),g); add(out,x,knock(240,.09),g*.9); add(out,x+.045,clang(1100,.1,6),g*.5)
def snap(x,g=.8): add(out,x,bp(n(.12),1200,9000)*np.exp(-t_(.12)*50),g*1.6); add(out,x,clang(780,.9,2),g*.55); add(out,x,boom(.5,120,45),g*.5)
def ratchet(a,b,p,g,f=1500):
    while a<b: add(out,a,clang(f,.05,int(a*97)),g); a+=p
def flow(a,b,g,lo=250,hi=1400,w=6): t=t_(b-a); d=b-a; add(out,a,bp(rng.standard_normal(len(t)),lo,hi)*(1+.35*np.sin(2*np.pi*w*t+2*np.sin(3*t)))*np.minimum(1,t/.12)*np.minimum(1,(d-t)/.12),g)
def hiss(a,b,g): flow(a,b,g,2500,8000,2)
def bub(a,b,p,g):
    while a<b: t=t_(.09); f=350+500*rng.random(); add(out,a,np.sin(2*np.pi*(f*t+f*3*t*t))*np.exp(-t*30),g); a+=p*(.6+.8*rng.random())
def tone(a,b,f,g): t=t_(b-a); d=b-a; add(out,a,(np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*f*1.5*t))*np.sin(np.pi*t/d),g)
def ting(x,f,g): add(out,x,clang(f,.5,int(f)),g)
gap=[]
if v=='f1-bolt':
    wind(0,D,.05); snap(.24,.8); ting(.75,2300,.12); ting(1.0,2900,.07); pop(1.5,784,.14); add(out,2.55,whoosh(.5),.25); bed([(0,0),(2.55,0),(2.9,.5),(4.7,.5),(4.85,0),(D,0)],.28)
    add(out,4.85,whoosh(.35),.18); thud(5.1,.18)
    for x in (6.75,7.15,7.55,7.95): add(out,x,clang(230,.35,3),.22); add(out,x,knock(90,.2),.2)
    ratchet(8.6,9.5,.09,.1); add(out,9.55,bp(n(.35),180,900)*np.linspace(0,1,int(.35*SR)),.35); snap(9.9,.55); thud(10.4,.25)
    pop(10.95,440,.14); pop(11.2,392,.14); add(out,12.3,whoosh(.4),.15); pop(13.4,660,.13); add(out,15.28,whoosh(.35),.15); click(15.9,.3); bed([(0,0),(16.3,0),(16.5,.6),(18.2,.6),(19.3,1.1),(19.42,0),(D,0)],.3,220)
    ratchet(16.4,18.2,.16,.09); ratchet(18.22,19.35,.075,.12); riser(18.2,19.4,.3); snap(19.62,1.0); ting(20.1,2300,.13); add(out,20.6,bp(n(.25),150,700)*np.exp(-t_(.25)*9),.3); tone(21.1,22.7,330,.05)
    for x,f in ((23.15,523),(23.6,523),(24.05,523)): pop(x,f,.12)
    pop(24.55,300,.18); add(out,25.15,whoosh(.6),.2); pop(27.2,784,.12); gap=[(19.42,19.62)]
elif v=='f2-snail':
    flow(0,24.6,.035,120,500,.4); bub(.2,24.5,.55,.06); riser(0,.28,.2); add(out,.3,whoosh(.4),.7); snap(.31,.35); bub(.35,1.2,.05,.12); pop(1.45,330,.14); pop(2.6,523,.13); pop(3.0,659,.1)
    for x in (4.4,5.0,5.6): add(out,x,whoosh(.45),.2)
    flow(6.3,7.9,.06,200,700,3); tone(6.4,7.9,196,.05); add(out,8.0,whoosh(.3),.15); add(out,8.7,knock(300,.15),.2); flow(9.8,15.9,.05,150,600,5); riser(10,15.85,.22); t=t_(2.6); add(out,10.2,np.sin(2*np.pi*(55*t+12*t*t))*(t/2.6),.12); click(13.9,.35)
    for i in range(8): add(out,13.2+i*.34,knock(62,.2),.22)
    snap(16.12,.7); add(out,16.1,whoosh(.35),1.0); thud(16.35,.3); bub(16.2,17.0,.06,.1); add(out,17.2,whoosh(.3),.2); flow(18.1,19.5,.13,600,2600,7); bub(18.1,19.5,.08,.09)
    ting(20.2,1900,.1); ting(20.45,2500,.08); tone(20.2,21.7,880,.025); boom_=boom(1.6,70,34); add(out,21.9,boom_,.4); tone(22,24.5,98,.1); 
    for x,f in ((24.9,523),(25.3,587),(25.7,659)): pop(x,f,.1)
    ting(26.0,2200,.08); flow(28.4,D,.12,250,1500,.5); add(out,29.0,whoosh(.4),.14); add(out,30.0,whoosh(.25),.22); pop(30.3,523,.14); gap=[(15.9,16.08)]
elif v=='f3-nozzle':
    flow(0,.14,.25); click(.15,.9); thud(.16,.2); wind(0,5.2,.04); pop(1.6,392,.14); pop(1.9,523,.1); add(out,2.52,whoosh(.3),.15)
    for x in (2.95,4.0): pop(x,440,.12)
    for x in (3.35,4.4): add(out,x,knock(150,.2),.35)
    add(out,5.2,whoosh(.5),.2); pop(7.0,784,.13); flow(8.42,14.8,.13,250,1300,6); hiss(10.2,14.8,.05); bub(10.2,14.8,.13,.05); flow(14.82,17.4,.16,300,1500,5); t=t_(2.0); add(out,14.9,np.sin(2*np.pi*(150*t+55*t*t))*(t/2),.05)
    tone(16.7,17.4,220,.1); add(out,16.6,bp(n(.2),300,1500)*np.exp(-t_(.2)*14),.3); flow(17.42,20.7,.13,250,1300,6); hiss(17.42,17.9,.05); riser(17.9,19.4,.3); add(out,19.35,knock(95,.35),.45); click(20.35,.5); ting(20.4,650,.2); thud(20.95,.4)
    click(21.75,1.0); thud(21.76,.25); add(out,22.55,whoosh(.3),.12); pop(23.0,392,.12); pop(24.6,523,.1); wind(22.5,D,.04); flow(25.0,D,.12); gap=[(21.3,21.7)]
elif v=='f4-golf':
    wind(0,5.7,.05); add(out,0,whoosh(.26),.7); click(.2,.9); add(out,.21,knock(320,.12),.8); add(out,.3,whoosh(.8),.35); thud(1.75,.2); thud(2.45,.18); pop(2.6,784,.14); pop(1.8,330,.12)
    add(out,3.25,whoosh(.4),.15); flow(5.75,11.4,.13,250,1600,2); flow(7.4,11.4,.14,90,420,7); riser(9.4,10.0,.15); tone(9.6,11.3,82,.16); add(out,11.45,whoosh(.35),.25); pop(11.6,659,.14)
    flow(12.6,16.9,.12,600,3000,8); 
    for i in range(9): pop(13.6+i*.36,600+60*(i%4),.05)
    flow(17,19.7,.1,400,2000,2); tone(17.1,18.4,392,.06); pop(18.7,330,.12); pop(19.05,784,.13); wind(19.8,D,.05); add(out,20.4,bp(n(.4),900,5000)*np.exp(-t_(.4)*8),.12); add(out,21.75,whoosh(.5),.5); add(out,21.78,knock(300,.12),.5); thud(23.0,.2); pop(23.7,784,.12); add(out,24.55,whoosh(.4),.15)
    for i in range(7): tick(25.0+i*.17,.05)
    riser(D-.5,D,.25); gap=[(24.3,24.55)]
elif v=='f5-space':
    tone(0,5.6,55,.12); riser(0,.35,.12); thud(.42,.6); ting(.43,420,.28); add(out,1.0,whoosh(.6),.12); tone(1.6,3.6,110,.05)
    for x in (4.05,4.6,5.15): pop(x-.2,440,.1); add(out,x,knock(150,.2),.3)
    wind(5.6,7.4,.04)
    for x in (6.1,6.65,7.05): ting(x,2100+300*rng.random(),.22)
    flow(7.45,12.6,.05,300,1500,1)
    for i in range(22): pop(8.8+i*.12+.05*rng.random(),380+22*i,.045)
    hiss(11.0,12.4,.03); thud(13.15,.4); add(out,14.2,knock(140,.2),.25); tone(15.48,24.8,55,.13)
    for x in (15.9,16.35,16.8): add(out,x,bp(n(.4),400,3000)*np.sin(np.pi*t_(.4)/.4),.3)
    for i in range(8): ting(17.0+i*.12,2600+180*i,.025)
    riser(19.1,20.6,.16); thud(20.75,.55); tone(20.8,24.6,165,.06); tone(20.9,24.6,247,.045); ting(23.6,900,.1); click(23.75,.25)
    bed([(0,0),(24.86,0),(25.3,.35),(27.2,.45),(27.3,0),(D,0)],.25,300); ratchet(25.4,27.0,.13,.05,900); add(out,27.15,clang(170,.9,5),.35); thud(27.15,.35); tone(27.3,31,73,.13); pop(28.3,294,.12)
    for x in (31.45,32.0,32.55,33.05): ting(x,2100+250*rng.random(),.2)
    riser(D-.5,D,.12); gap=[(20.4,20.75)]
elif v=='f6-bearing':
    ting(.18,1500,.3); ting(.42,1900,.2); ting(.62,2200,.13); pop(1.55,523,.13); pop(1.9,392,.13); add(out,3.0,whoosh(.35),.15); add(out,3.7,whoosh(1.3),.13)
    for x in (3.6,4.4,5.0): add(out,x,knock(150,.2),.22)
    flow(5.8,6.5,.14,200,1200,11); hiss(5.8,6.5,.05); add(out,6.8,clang(420,.7,2),.5); thud(6.8,.4); ting(7.1,2100,.15); add(out,7.9,bp(n(.5),250,1500)*np.sin(np.pi*t_(.5)/.5),.25); click(8.6,.3)
    pop(9.6,330,.1); pop(10.35,659,.14); ting(11.3,1700,.12)
    for i in range(7): ting(12.3+i*.26,1500+110*i,.2)
    ting(14.75,1900,.2); ting(14.95,1500,.12); thud(14.55,.12)
    for i in range(14): ting(15.8+i*.11,1300+40*i,.05)
    click(17.5,.5); tone(17.55,18.6,392,.05); add(out,19.6,clang(520,.5,4),.25); click(19.7,.4); t=t_(3.0); add(out,19.8,bp(n(3.0),500,2600)*(.3+.7*(t/3))*np.minimum(1,(3-t)/.2),.09); tone(20,22.8,330,.035)
    wind(22.85,24.1,.2); ratchet(24.1,24.75,.06,.07,2200); flow(24.75,26.2,.17,150,900,3); bed([(0,0),(24.75,0),(24.8,.5),(26.1,.5),(26.2,0),(D,0)],.2)
    add(out,26.4,bp(n(.4),300,1800)*np.sin(np.pi*t_(.4)/.4),.18); pop(27.6,523,.1); ting(28.55,1500,.3); ting(28.8,1900,.18); gap=[(17.15,17.45)]
m=np.ones(N)
for a,b in gap: m*=1-np.clip(np.minimum((T-a)/.05+.5,(b-T)/.03+.5),0,1)*.92
r=wave.open('audio/vo.wav'); vo=np.frombuffer(r.readframes(r.getnframes()),np.int16)/32768; sr=r.getframerate(); vo=vo.reshape(-1,r.getnchannels()).mean(1)
if sr!=SR: vo=np.interp(np.arange(int(len(vo)*SR/sr))*sr/SR,np.arange(len(vo)),vo)
V=np.zeros(N); k=min(N,len(vo)); V[:k]=vo[:k]
sp=np.sqrt(np.convolve(V**2,np.ones(2205)/2205,'same')); act=sp>.02; vr=np.sqrt(np.mean(V[act]**2)); V*=.16/vr
duck=lp(np.clip(sp/.05,0,1),6); out=np.tanh(out*m*(1-.42*np.clip(duck,0,1))*.42/.9)*.9
sr_=np.sqrt(np.mean(out[act]**2)); out=np.tanh(out*np.clip(.027/sr_,.7,1.8)/.9)*.9
f=np.ones(N); f[:200]=np.linspace(0,1,200); f[-900:]=np.linspace(1,0,900); mix=(V+out)*f
print(v,'voice rms %.3f sfx rms %.3f ratio %.1f dB peak %.2f'%(np.sqrt(np.mean(V[act]**2)),np.sqrt(np.mean(out[act]**2)),20*np.log10(np.sqrt(np.mean(V[act]**2))/np.sqrt(np.mean(out[act]**2))),np.abs(mix).max()))
pk=np.abs(mix); mix=np.where(pk>.7,np.sign(mix)*(.7+.27*np.tanh((pk-.7)/.27)),mix); w=wave.open('audio/mix.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32767).astype(np.int16).tobytes()); w.close()
