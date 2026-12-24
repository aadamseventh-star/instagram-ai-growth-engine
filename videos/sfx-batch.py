import sys,re,os
NAMES=dict(coin='coin-vs-train',jump='jump-in-train',getup='knight-get-up',lightning='knight-vs-lightning'); v=sys.argv[1]; os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),NAMES[v]))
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
for c in CUTS: add(out,c-.12,whoosh(.26),.22)
B=60/112/2; notes={'coin':[55,55,65.4,55,82.4,55,73.4,65.4],'jump':[65.4,65.4,98,65.4,87.3,65.4,98,110],'getup':[49,49,73.4,49,58.3,49,73.4,65.4],'lightning':[46.2,46.2,55,46.2,69.3,46.2,61.7,55]}[v]
for i in range(int(D/B)):
    x=i*B
    if any(a<x<b for a,b in gap): continue
    t=t_(.3); f=notes[i%8]; add(mus,x,np.tanh(2*np.sin(2*np.pi*f*t)+.6*np.sin(4*np.pi*f*t))*np.exp(-t*9),.13)
    if i%4==2: add(mus,x,bp(rng.standard_normal(2600),5000,12000)*np.exp(-np.arange(2600)/500),.12)
    if i%2==0: add(mus,x,pluck(notes[(i//2)%8]*8,.35),.035)
exec(("r=wave.open('audio/vo.wav')"+mix).replace('28.4',str(D)))
