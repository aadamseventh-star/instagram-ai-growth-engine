import sys,re,os
NAMES=dict(coin='coin-vs-train',jump='jump-in-train',getup='knight-get-up',lightning='knight-vs-lightning',trex='trex-chase',hole='hole-through-earth',fart='hold-a-fart',stop='earth-stops-spinning'); v=sys.argv[1]; os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),NAMES[v]))
src=open('../knight-vs-train/sfx.py').read()
D=float(re.search(r'DURATION = ([\d.]+)',open('src/shots.js').read())[1]); head,rest=src.split('# train bed'); _,mix=rest.split("r=wave.open('audio/vo.wav')")
exec(head.replace('28.4',str(D)))
def knock(f=180,d=.25): t=t_(d); return np.sin(2*np.pi*f*t*(1-.3*t/d))*np.exp(-t*22)+bp(rng.standard_normal(len(t)),300,2500)*np.exp(-t*60)
def bed(pts,g=.5,lo=130): global out; out+=(lp(rng.standard_normal(N),lo)*6+bp(rng.standard_normal(N),200,900)*.5)*env(pts)*g
def clack(a,b,p,g):
    x=a
    while x<b:
        for o in (0,.085): add(out,x+o,bp(rng.standard_normal(3000),300,2200)*np.exp(-np.arange(3000)/500),g*2)
        x+=p
def step(x,g=.3): add(out,x,knock(110,.18),g); add(out,x,clang(900,.25,int(x*100)),g*.35)
def thunder(x,g=.8): 
    add(out,x,bp(rng.standard_normal(int(.35*SR)),800,9000)*np.exp(-t_(.35)*14),g*1.3); add(out,x+.03,boom(2.0,80,30),g*.7)
    t=t_(2.4); add(out,x+.1,lp(rng.standard_normal(len(t)),220)*5*np.exp(-t*1.6)*(1+.5*np.sin(9*t)),g*.35)
def zap(a,b,g): 
    n=int((b-a)*SR); t=np.arange(n)/SR; r=rng.random(int((b-a)*40)+3); e=np.repeat(r,SR//40)[:n]; add(out,a,(bp(rng.standard_normal(n),1800,8000)*(e>.45)+.4*np.sign(np.sin(2*np.pi*100*t))*lp(np.ones(n),50))*.6,g)
def pop(x,f=500,g=.2): add(out,x,pluck(f,.25)+pluck(f*1.5,.25),g)
def screech(a,d,g): t=t_(d); add(out,a,(sum(np.sin(2*np.pi*f*t+2*np.sin(2*np.pi*7*t)) for f in (2100,2930,3710))/3+bp(rng.standard_normal(len(t)),2500,7000))*np.minimum(1,t/.05)*np.minimum(1,(d-t)/.3),g)
CUTS=[float(a) for a in re.findall(r'start: ([\d.]+)',open('src/shots.js').read())][1:]
gap=[]
if v=='coin':
    bed([(0,.15),(2,.8),(2.12,0),(4.28,0),(4.3,.8),(7.6,1),(7.72,.25),(16.5,.25),(18,.5),(19,.15),(20.36,.15),(24.2,1.1),(27.3,.9)]); clack(4.4,7.6,.55,.22); clack(24.5,27.2,.28,.16)
    add(out,1.0,horn(.6),.14); add(out,2.5,clang(1900,.7,3),.18); add(out,18.07,boom(.9,90,40),.4); add(out,18.07,clang(520,1.0,5),.5); add(out,19.4,clang(2100,.8,6),.14)
    pop(10.75,392,.15); pop(13.9,523,.16); pop(15.1,784,.16); add(out,22.1,horn(1.2),.26); add(out,24.35,whoosh(.4),.6); add(out,24.92,knock(120,.3),.6); gap=[(7.4,7.9),(24.2,24.6)]
if v=='jump':
    bed([(0,.4),(3.1,.4),(3.13,1.0),(5.9,1.0),(5.95,.35),(17.9,.4),(17.96,.8),(19.9,.7),(20,.45),(22.1,.1),(22.2,.2),(28.3,.2)]); clack(.2,3,.42,.07); clack(3.2,5.9,.21,.2); clack(8.3,17.9,.42,.06)
    for x in (.55,8.24,14.95,27.18): add(out,x,whoosh(.35),.45); 
    for x in (2.15,9.09,17.45): add(out,x,knock(120,.25),.5)
    add(out,3.3,horn(.5),.1); add(out,6.3,whoosh(1.1),.5); add(out,7.44,boom(.7,110,45),.6); add(out,7.44,knock(150,.3),.6); pop(10.75,523,.15); pop(12.5,784,.15); screech(18.45,2.2,.11); add(out,20.1,whoosh(.9),.5); add(out,21.16,boom(.7,110,45),.6); add(out,21.16,crash(.5),.25)
    for i,f in enumerate([523,659,784,988,1175]): add(out,22.4+i*.1,pluck(f,.6),.09)
    gap=[(7.95,8.3),(18.3,18.9)]
if v=='getup':
    for x in np.arange(.1,4.2,.21): add(out,x,clang(700+250*rng.random(),.22,int(x*50)),.1)
    add(out,4.35,bp(rng.standard_normal(int(2.1*SR)),300,900)*(np.sin(2*np.pi*6*t_(2.1)).clip(0)**3),.35); add(out,5.0,clang(400,.5,2),.12)
    add(out,7.1,clang(430,1.1,8),.5); add(out,7.1,boom(.6,90,45),.35); pop(8.45,784,.15); add(out,9.9,whoosh(.5),.4); add(out,10.42,knock(130,.3),.5)
    for i in range(11): add(out,11.95+i*.1,pluck(392*2**(i/12),.2),.13)
    add(out,14.0,boom(.5,75,45),.35)
    for i in range(5): step(15.75+i*.19,.4)
    for i in range(3): add(out,16.75+i*.15,clang(600+90*i,.3,i+4),.2)
    add(out,17.2,whoosh(.45),.6); step(17.82,.7); add(out,17.82,clang(380,.8,9),.3)
    for i in range(10): step(18.9+i/1.7,.22)
    add(out,26.1,whoosh(.6),.6); pop(26.45,300,.2); gap=[(6.4,6.9),(26,26.9)]
if v=='lightning':
    t=np.arange(N)/SR; out+=bp(rng.standard_normal(N),1500,7000)*env([(0,.3),(18.5,.3),(18.6,.05),(22.5,.05),(22.6,.3),(D,.3)])*.16
    for x,g in ((.12,.3),(1.12,.95),(2.62,.35),(4.02,.4),(5.67,.8),(11.71,.8),(12.91,.55),(18.55,.8),(22.87,.95),(27.55,.95)): thunder(x,g)
    zap(1.15,2.1,.25); zap(5.7,11.1,.17); zap(16.3,18.5,.24); zap(18.6,22.4,.1); zap(22.9,23.6,.25)
    for i in range(8): pop(14.42+i*.09,440+40*i,.1)
    for i in range(3): add(out,16.3+i*.6,bp(rng.standard_normal(9000),1500,9000)*np.exp(-np.arange(9000)/1500),.5)
    for i in range(5): pop(19.9+i*.27,392*2**(i*2/12),.17)
    add(out,24.55,clang(300,1.2,4),.5); add(out,24.55,boom(.8,80,40),.5); add(out,27.6,clang(1300,1.0,5),.25); gap=[(5.0,5.5),(22.7,23.2)]
def toot(x,d,f=95,g=.4,seed=1):
    t=t_(d); r=np.random.default_rng(seed); w=np.repeat(r.random(int(d*28)+3),SR//28+1)[:len(t)]; ph=2*np.pi*np.cumsum(f*(1+.5*w)*(1-.25*t/d))/SR
    add(out,x,lp(np.tanh(3*np.sin(ph)+1.5*np.sin(2*ph))*(.55+.45*np.sign(np.sin(ph/2))),1400)*np.minimum(1,t/.02)*np.minimum(1,(d-t)/.08),g)
def roar(x,d,g):
    t=t_(d); e=np.minimum(1,t/.12)*np.minimum(1,(d-t)/.4); f=95+45*np.sin(np.pi*t/d); ph=2*np.pi*np.cumsum(f*(1+.06*np.sin(2*np.pi*27*t)))/SR
    add(out,x,(lp(np.tanh(4*np.sin(ph)+2*np.sin(1.5*ph)),900)+.8*bp(rng.standard_normal(len(t)),150,1800)*(1+.6*np.sin(2*np.pi*31*t)))*e,g)
def thud(x,g): add(out,x,boom(.55,75,38),g); add(out,x,knock(70,.25),g*.7)
def tick(x,g=.1): add(out,x,clang(2400,.06,4),g)
if v=='trex':
    bed([(0,.25),(5,.25),(5.15,.08),(D,.12)])
    for x in np.arange(.15,2.7,.42): thud(x,.55)
    roar(.55,1.7,.42)
    for x in np.arange(2.9,5,.36): thud(x,.4)
    roar(3.9,1.0,.28); thud(5.35,.6); add(out,5.4,clang(300,.7,3),.2)
    for i in range(12): tick(5.6+i*.11,.09)
    for x in np.arange(8.2,10.2,.3): thud(x,.22); pop(x,880,.05)
    for i in range(6): pop(10.4+i*.3,300-12*i,.1)
    add(out,12.05,clang(700,.4,6),.25)
    for x in np.arange(12.5,17.2,.6): thud(x,.4)
    pop(15.9,784,.15); add(out,17.3,whoosh(.6),.5); add(out,17.95,whoosh(.5),.4); thud(18.95,.35); roar(19.6,.9,.14); add(out,21.05,boom(.6,60,38),.4)
    for x in (22.45,23.15): add(out,x,bp(rng.standard_normal(int(.4*SR)),400,2600)*np.sin(np.pi*t_(.4)/.4)**2,.4)
    for x in (24.2,24.5,24.8): thud(x,.45)
    add(out,25.05,whoosh(.4),.5); add(out,25.45,knock(110,.35),.7); roar(25.5,1.0,.36); gap=[(4.9,5.4),(18.85,19.4)]
if v=='hole':
    bed([(0,.05),(1.3,.05),(1.4,.4),(3,.4),(3.2,.1),(8.9,.1),(9,.5),(13,1.3),(13.15,.05),(17.1,.08),(17.25,1.2),(20.7,.6),(20.9,.08),(24.6,.1),(25.3,.6),(D,.6)])
    add(out,.4,whoosh(.45),.55); add(out,1.4,whoosh(1.5),.5); add(out,3.6,whoosh(.8),.6); pop(3.62,300,.25); pop(4.1,900,.1)
    pop(7.3,659,.16); pop(8.05,440,.16); add(out,8.02,boom(.8,90,30),.4); add(out,9.0,whoosh(1.6),.45)
    for i in range(14): pop(11+i*.07,330*2**(i/12),.06)
    for i in range(8): pop(14.05+i*.07,392*2**([0,2,4,7,9,12,14,16][i]/12),.11)
    pop(16.25,784,.16); add(out,17.2,whoosh(1.7),.55)
    for i in range(12): tick(19.1+i*.14,.12)
    add(out,21.0,whoosh(.7),.6); pop(21.3,300,.25)
    for x in (21.6,21.75,22.9): pop(x,1175,.07)
    for x in (24.4,24.5,24.62): add(out,x,bp(rng.standard_normal(int(.09*SR)),1500,6000)*np.exp(-t_(.09)*25),.4)
    add(out,24.7,whoosh(.9),.6); add(out,25.5,whoosh(.8),.4); add(out,26.5,whoosh(.8),.45); gap=[(5.05,5.5),(13.1,13.5),(23.9,24.3)]
if v=='fart':
    bed([(0,.12),(1.9,.12),(2,.05),(D,.05)])
    toot(.75,.16,150,.16,3); toot(1.3,.12,170,.13,5); add(out,2.5,bp(rng.standard_normal(int(.6*SR)),500,3000)*t_(.6),.5); pop(3.15,200,.25)
    for i in range(6): add(out,3.2+i*.17,clang(500+60*i,.12,i+2),.05)
    pop(5.15,659,.16); pop(5.3,880,.12)
    for i in range(12): pop(6.6+i*.2,180+rng.random()*160,.12)
    toot(8.0,.5,70,.16,8)
    for i in range(12): pop(9.45+i*.24,420+rng.random()*300,.1)
    for i in range(12): pop(12.8+i*.12,392*2**(i/12),.09)
    for x in (12.9,13.6,14.2): add(out,x,boom(.18,70,45),.4)
    add(out,15.25,bp(rng.standard_normal(int(.9*SR)),500,3500)*np.sin(np.pi*t_(.9)/.9),.45); toot(16.35,.8,105,.3,11)
    for i in range(10): pop(17.7+i*.27,140+rng.random()*60,.2)
    for x in (20.6,21.5): add(out,x,bp(rng.standard_normal(int(.7*SR)),90,420)*np.sin(np.pi*t_(.7)/.7)*(1+.7*np.sin(2*np.pi*24*t_(.7))),.6)
    toot(22.41,1.05,88,.62,21); gap=[(4.2,4.6),(20.3,D)]
if v=='stop':
    bed([(0,.5),(.95,.5),(1.05,0),(2.1,0),(2.2,.05),(9.3,.1),(9.7,.9),(13.3,1),(13.6,1.8),(17,1.8),(18.4,2),(18.55,.05),(D,.08)])
    add(out,.1,whoosh(.9),.4); screech(.98,.5,.12); thud(1.0,.7); add(out,1.0,clang(220,1.2,3),.3); add(out,2.65,knock(120,.25),.4); pop(2.7,300,.12)
    add(out,4.1,whoosh(.6),.3)
    for i in range(10): pop(5.45+i*.08,330*2**(i/12),.08)
    pop(6.35,784,.16); pop(7.8,659,.14); screech(9.35,.4,.1); thud(9.37,.7); add(out,9.55,whoosh(1.0),.65); add(out,10.6,whoosh(.6),.5); add(out,11.1,horn(.5),.14); add(out,11.75,crash(.6),.3); add(out,12.2,whoosh(1.0),.5)
    t=t_(3.6); add(out,13.5,bp(rng.standard_normal(len(t)),300,1400)*(1+.6*np.sin(2*np.pi*1.7*t))*np.minimum(1,t/.4),.4)
    for i in range(6): add(out,14.2+i*.45,knock(200+70*rng.random(),.15),.25)
    t=t_(1.6); add(out,17.0,lp(rng.standard_normal(len(t)),500)*4*(t/1.6)**1.5*np.minimum(1,(1.6-t)/.12),.55)
    pop(18.9,523,.14); add(out,19.3,whoosh(.9),.3); pop(22.0,784,.14); thud(24.15,.35); add(out,24.18,bp(rng.standard_normal(int(.35*SR)),700,5000)*np.exp(-t_(.35)*9),.5); add(out,24.2,clang(1500,.5,5),.14); gap=[(1.0,1.6),(3.6,4.0),(9.3,9.7),(24.05,24.7)]
for c in CUTS: add(out,c-.12,whoosh(.26),.22)
B=60/112/2; notes={'coin':[55,55,65.4,55,82.4,55,73.4,65.4],'jump':[65.4,65.4,98,65.4,87.3,65.4,98,110],'getup':[49,49,73.4,49,58.3,49,73.4,65.4],'trex':[49,49,58.3,49,46.2,49,65.4,58.3],'hole':[55,55,82.4,55,65.4,55,73.4,49],'fart':[65.4,98,65.4,98,87.3,65.4,98,77.8],'stop':[46.2,46.2,69.3,46.2,55,46.2,61.7,51.9],'lightning':[46.2,46.2,55,46.2,69.3,46.2,61.7,55]}[v]
for i in range(int(D/B)):
    x=i*B
    if any(a<x<b for a,b in gap): continue
    t=t_(.3); f=notes[i%8]; add(mus,x,np.tanh(2*np.sin(2*np.pi*f*t)+.6*np.sin(4*np.pi*f*t))*np.exp(-t*9),.13)
    if i%4==2: add(mus,x,bp(rng.standard_normal(2600),5000,12000)*np.exp(-np.arange(2600)/500),.12)
    if i%2==0: add(mus,x,pluck(notes[(i//2)%8]*8,.35),.035)
exec(("r=wave.open('audio/vo.wav')"+mix).replace('28.4',str(D)))
