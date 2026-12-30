"""Original score, sound effects, sonic logo and final mix for every cut. Everything here is synthesised from scratch.
usage: score.py <cut> [ml|en]   ->  stems/<cut>_{VO,MUSIC,SFX,MIX}.wav"""
import sys,os,json,subprocess,numpy as np,soundfile as sf
from scipy.signal import fftconvolve,butter,sosfilt,resample_poly
import pyloudnorm as pyln
H=os.path.dirname(os.path.abspath(__file__));SR=48000;cut=sys.argv[1]
C=json.loads(subprocess.check_output(['node','--input-type=module','-e',f"import('{H}/../film/cuts.js').then(m=>console.log(JSON.stringify(m.CUTS['{cut}'])))"]))
LANG='en' if C.get('lang')=='en' else 'ml';RG=np.random.default_rng(2027)
st=[];a=0
for s in C['scenes']:st.append(('hook' if s['s']=='open' else s['s'],a,s['d'],s.get('o',0),s.get('k',1)));a+=s['d']
DUR=a;N=int(round(DUR*SR))
hz=lambda m:440*2**((m-69)/12)
T=lambda d:np.arange(int(d*SR))/SR
def filt(x,f,kind='low',o=2):return sosfilt(butter(o,np.array(f)/(SR/2),kind,output='sos'),x)
class Bus:
    def __init__(s):s.d=np.zeros((N+SR*8,2));s.w=np.zeros((N+SR*8,2))
    def add(s,x,t,g=1,pan=0,wet=.25):
        i=int(t*SR)
        if i<0:x=x[-i:];i=0
        if i>=N:return
        x=x[:len(s.d)-i];l,r=np.cos((pan+1)*np.pi/4),np.sin((pan+1)*np.pi/4)
        y=np.stack([x*l,x*r],1)*g*1.414;s.d[i:i+len(x)]+=y;s.w[i:i+len(x)]+=y*wet
    def out(s,ir):return (s.d+np.stack([fftconvolve(s.w[:,c],ir[:,c])[:len(s.d)] for c in(0,1)],1))[:N]
def IR(d=2.8):
    n=int(d*SR);x=RG.standard_normal((n,2))*np.exp(-np.arange(n)/SR*6.9/d)[:,None]
    x=np.stack([filt(filt(x[:,c],5200),180,'high') for c in(0,1)],1);p=int(.018*SR);x=np.vstack([np.zeros((p,2)),x]);return x/np.sqrt((x**2).sum(0))*.9
# ---- instruments
def piano(m,d=3.2,v=.5):
    t=T(d);f=hz(m);x=0
    for k in range(1,9):
        fk=f*k*np.sqrt(1+.0004*k*k)
        if fk<9000:x=x+np.sin(2*np.pi*fk*t+k)*np.exp(-t*(.9+.55*k)*(f/260)**.35)*v**(.45*(k-1))/k**1.05
    x*=1-np.exp(-t*260);x+=filt(RG.standard_normal(len(t)),900)*np.exp(-t*70)*.05;e=np.minimum(1,(d-t)/.25);return x*e*.32*v**.4
def pad(m,d,att=1.2,rel=1.4,bright=900):
    t=T(d+rel);x=0
    for det,ph in((-.055,.3),(.0,1.9),(.06,4.1),(12.02,2.2)):
        f=hz(m+det)*(1+.0022*np.sin(2*np.pi*4.7*t+ph));p=np.cumsum(f)/SR+ph;x=x+(2*(p%1)-1)*(.35 if det>1 else 1)
    x=filt(x,bright,o=3);e=np.minimum(1,t/att)*np.clip((d+rel-t)/rel,0,1)**1.4;return x*e*.11
def flute(notes,beat,v=1):
    d=sum(n[1] for n in notes)*beat+.6;t=T(d);f=np.zeros(len(t));e=np.zeros(len(t));p=0;last=None
    for m,b in notes:
        i,j=int(p*SR),int((p+b*beat)*SR);q=np.arange(j-i)/SR
        if m:
            tg=hz(m);s=last or tg*.97;f[i:j]=tg+(s-tg)*np.exp(-q*26);e[i:j]=np.minimum(1,q/.07)*(.82+.18*np.sin(np.pi*np.clip(q/(b*beat),0,1)));last=tg
        else:f[i:j]=last or 440;last=None
        p+=b*beat
    f[int(p*SR):]=last or 440;e=filt(e,14,o=1);vib=1+.006*np.sin(2*np.pi*5.1*t)*np.clip(t*1.2,0,1);ph=2*np.pi*np.cumsum(f*vib)/SR
    x=np.sin(ph)+.28*np.sin(2*ph+.4)+.09*np.sin(3*ph);br=filt(RG.standard_normal(len(t)),[1800,6000],'band')*.10;return (x+br)*e*.17*v
def pluck(m,d=1.6,v=.6):
    n=int(SR/hz(m));b=filt(RG.standard_normal(n),2600+4200*v,o=1);t=int(d*SR);reps=t//n+1;x=np.empty(reps*n);y=b
    for k in range(reps):
        x[k*n:(k+1)*n]=y;y=.996*(.5*y+.5*np.roll(y,1))
    x=x[:t]*np.minimum(1,(d-T(d)[:t])/.08);return x*.34*v
def bell(m,d=3,v=.5):
    t=T(d);f=hz(m);return sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t*k) for r,a,k in((1,1,1.5),(2.0,.45,2.4),(3.01,.22,4),(4.2,.10,7)))*(1-np.exp(-t*500))*.20*v
def drum(f=95,d=.5,v=.7,sl=60):t=T(d);return (np.sin(2*np.pi*(f*t+sl/40*(1-np.exp(-t*40))))*np.exp(-t*9)+filt(RG.standard_normal(len(t)),3000)*np.exp(-t*120)*.35)*.55*v
def tabla(f=310,v=.5):t=T(.3);return (np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*1.98*t))*np.exp(-t*17)*(1-np.exp(-t*900))*.24*v
def shaker(v=.3):t=T(.09);return filt(RG.standard_normal(len(t)),6500,'high')*np.exp(-t*55)*np.minimum(1,t*160)*.16*v
def noise(d,lo,hi):return filt(RG.standard_normal(int(d*SR)),[lo,hi],'band')
def swell(d,lo=300,hi=3500,peak=.7):
    t=T(d);e=np.where(t<peak*d,(t/(peak*d))**2.2,np.clip((d-t)/((1-peak)*d),0,1)**1.6);return noise(d,lo,hi)*e
M,F=Bus(),Bus();MOT=[69,74,76,78,81] # Pa Sa Ri Ga Pa in D: the five lit windows and the sonic logo share this phrase
Dn,Bm,G,A,Em,Fm=[38,57,62,66,69],[35,54,62,66,71],[31,55,62,67,71],[33,57,61,64,69],[40,55,59,64,67],[42,57,61,66,69]
def chord(ch,t,d,g=.8,att=.9,br=900):
    for i,m in enumerate(ch):M.add(pad(m,d,att,1.3,br*(1 if i else .45)),t,g*(1.15 if i==0 else .62),[0,-.55,.55,-.25,.3][i],.4)
def logo(t,g=1,hold=6):
    b=.16
    for i,m in enumerate(MOT):M.add(bell(m,3.4,.9),t+i*b,g,-.4+.2*i,.5);M.add(piano(m,3,.55),t+i*b,.8*g,-.3+.15*i,.35)
    M.add(piano(50,4,.7),t+4*b,.9*g);M.add(drum(62,.9,.8,40),t+4*b,.8*g,0,.3);chord([38,57,62,66,69],t+4*b,hold,.85*g,.15,1300)
names=[s[0] for s in st]
for i,(s,t,d,o,k) in enumerate(st):
    L=lambda u:t+(u-o)/k                     # scene time -> film time
    inn=lambda u:o<=u<o+d*k
    nb=max(1,round(d/.667));b=d/nb
    if s in('hook','lone','bus','kitchen','papers','windows','time'):
        F.add(noise(d+.8,500,7500)*np.minimum(1,T(d+.8)/.4)*np.clip((d+.8-T(d+.8))/.8,0,1),t,{'hook':.020,'lone':.05,'bus':.026,'kitchen':.034,'papers':.018,'windows':.034,'time':.02}[s],-.2,.1)
        F.add(noise(d+.8,150,900)*np.minimum(1,T(d+.8)/.4)*np.clip((d+.8-T(d+.8))/.8,0,1),t,{'lone':.055}.get(s,.03),.25,.1)
        for j in range(int(d*(16 if s in('lone','kitchen','windows') else 7))):
            q=T(.05);F.add(np.sin(2*np.pi*(1500+2600*RG.random())*q)*np.exp(-q*130),t+RG.random()*d,.012*RG.random()+.004,RG.random()*2-1,.5)
    if s in('hook','papers'):
        for j in range(int(o),int(o+d*k)+1):
            if inn(j+.8 if s=='hook' else j):
                q=T(.06);F.add((np.sin(2*np.pi*(2350 if j%2 else 1900)*q)*np.exp(-q*150)+noise(.06,2500,9000)*np.exp(-q*300)*.7),L(j+.8 if s=='hook' else j),.16 if s=='hook' and 1.6<j+.8<3.4 else .075,.45,.22)
    if s=='hook':
        for u,g in((.50,.5),(.67,.24),(.77,.12)):
            if inn(u) and not C.get('fx'):q=T(.12);F.add((np.sin(2*np.pi*820*q)+.6*np.sin(2*np.pi*1730*q))*np.exp(-q*55)+noise(.12,900,5000)*np.exp(-q*160)*.6,L(u),g*.62,.1,.25)
        q=T(1);r=noise(1,700,3000)*(.5+.5*np.sign(np.sin(2*np.pi*13*q*(1-.35*q))))*np.exp(-q*3)
        if inn(.8):F.add(r,L(.8),.05,.05,.2)
        if i and names[i-1]=='hook':continue
        for n_ in st[i+1:]:
            if n_[0]!='hook':break
            d+=n_[2]
        chord([38,50,57,62,65] if d>4 else [35,54,59,62,66],t+(0 if C.get('fx') else .2),d-.2,.42,.5 if C.get('fx') else 2)
        if d>4:
            for u,m in((.95,69),(2.0,65),(3.0,64),(4.1,62)):M.add(piano(m,4,.42),t+u*d/5.6,.8,-.1,.5)
    if s=='time':
        for j in range(int(d/.12)):
            q=T(.05);F.add((np.sin(2*np.pi*(2350 if j%2 else 1900)*q)*np.exp(-q*150)+noise(.05,2500,9000)*np.exp(-q*300)*.7),t+j*.12,.07+.05*j/(d/.12),.3*(-1)**j,.2)
    if s in('lone','bus','kitchen','windows','papers','time'):
        ch={'time':Fm,'lone':[35,54,59,62,66],'bus':G,'kitchen':Em,'windows':Bm,'papers':[33,57,62,64,69]}[s];chord(ch,t,d,.62,.6)
        for j in range(nb):M.add(piano([ch[2],ch[4],ch[3],ch[4]][j%4]+(12 if j%4==3 else 0),3,.38),t+j*b,.62,.25*(-1)**j,.45)
    if s=='lone' and d>1.8:M.add(flute([(66,1.2),(69,.8),(71,1.6)],.62,.7),t+.25,.62,.2,.6)
    if s=='windows':M.add(flute([(74,1.5),(73,.5),(71,1),(69,2)],.7,.8),t+.3,.6,.2,.6)
    if s=='bus':
        q=T(d+.7);e=np.minimum(1,q/.35)*np.clip((d+.7-q)/.7,0,1);F.add((filt(2*((58*q+.25*np.sin(2*np.pi*.8*q))%1)-1,230)*.6+noise(d+.7,60,420)*.5)*e*(1+.15*np.sin(2*np.pi*9*q)),t-.1,.17,np.clip(0,-1,1),.12)
    if s=='kitchen':
        for u in(.3,1.35):q=T(.5);F.add(sum(np.sin(2*np.pi*f*q)*np.exp(-q*r) for f,r in((2100,11),(3370,15),(5210,22))),t+u,.022,-.5,.4)
    if s=='papers':
        for j in range(18):
            u=.35+j*.085*1.15
            if u<d*k+.2:q=T(.26);F.add(noise(.26,900,6500)*np.sin(np.pi*q/.26)**2*(1+.8*np.sin(2*np.pi*(24+j)*q)),L(o+u),.085+.004*j,(RG.random()*1.6-.8),.2)
        M.add(filt(swell(d,120,900,.96),900),t,.22,0,.4)
    if s=='turn':
        if i:M.add(drum(48,1.6,.8,30),t+.02,.7,0,.5)
        h=d/2;chord([31,55,62,66,71],t,h,.7,.5,1000);chord([38,57,62,66,69],t+h,d-h,.95,.4,1500)
        for j in range(int(d/.17)):
            u=t+.25+j*.17
            if u<t+d-.25:M.add(bell([74,76,78,81,83,86,88,90][(j*5)%8],2.2,.16+.24*j/(d/.17)),u,.8,((j*37)%20-10)/12,.6)
        M.add(flute([(69,1),(74,1),(76,.5),(78,2.6)],d/5.6,.9),t+.2,.62,-.1,.6);M.add(swell(d,500,5200,.97),t,.045,0,.5)
        for j in range(16):q=T(.04);F.add(np.sin(2*np.pi*(900+40*j)*q)*np.exp(-q*160),t+.4+3.4/k*(j/16)**.62*min(1,d/4.5),.05,RG.random()*1.6-.8,.5)
    if s=='wake':
        F.add(sum(np.sin(2*np.pi*f*T(.9))*np.exp(-T(.9)*6) for f in(hz(81),hz(86)))*.5,L(.32),.16,.3,.5);q=T(.28);F.add(filt(np.sign(np.sin(2*np.pi*165*q)),600)*np.minimum(1,(.28-q)*30),L(.26),.05,.3,.1)
        chord([31,55,62,67,69],t,d,.7,.4,1300)
        for j in range(nb*2):M.add(pluck([62,69,74,76][j%4],1.4,.4+.4*j/nb/2),t+j*b/2,.75,.3*(-1)**j,.3)
        F.add(swell(.9,400,4500,.8),t+d-.75,.10,0,.3)
    if s in('demo','ui'):
        n=max(8,round(d/.6));b=d/n;cs=[Dn,G,Bm,A];seg=n//4
        for j in range(4):chord(cs[j],t+j*seg*b,(seg if j<3 else n-3*seg)*b,.55,.25,1500)
        for j in range(n*2):
            c=cs[min(3,j//2//seg)];u=t+j*b/2;M.add(pluck([c[1],c[3],c[4],c[2]+12,c[4],c[3]+12,c[2]+12,c[4]][j%8]+0,1.3,.55+.2*(j%4==0)),u,.80,.35*(-1)**j,.28);M.add(shaker(.9 if j%2 else .5),u,.8,.3,.1)
            if j%2==0:M.add(drum(70,.4,.8,45) if j%4==0 else tabla(294,.8),u,.72,0 if j%4==0 else -.2,.15)
            elif j%8 in(3,7):M.add(tabla(392,.6),u,.7,.25,.2)
            if j%4==0:M.add(filt(pluck(c[0]+(12 if c[0]<34 else 0),1.2,.9),420),u,1.6,0,.05)
        M.add(flute([(74,1.5),(76,.5),(78,2),(76,1),(74,1),(71,2),(0,1),(73,1),(76,1),(69,2)],b,.7),t+2*b,.42,.15,.5)
        if s=='ui':continue
        for u in(2.3,4.3,5.9,8.2):F.add(swell(.42,700,7000,.55),L(u)-.2,.17,.2,.25)
        q=T(.09);F.add((np.sin(2*np.pi*620*q)*np.exp(-q*60)+noise(.09,1500,8000)*np.exp(-q*220)*.5),L(.80),.30,.5,.12)
    if s=='relay':
        chord(G,t,d*.42,.55,.3,1100);chord([33,57,62,64,69],t+d*.42,d*.58,.62,.3,1400)
        if C.get('fx'):F.add(filt(np.sin(2*np.pi*196*T(.4))*np.exp(-T(.4)*11),900),L(.62),.13,.2,.3)
        else:q=T(.09);F.add((np.sin(2*np.pi*620*q)*np.exp(-q*60)+noise(.09,1500,8000)*np.exp(-q*220)*.5),L(.44),.30,.5,.12)
        q=T(.4);F.add(np.sin(2*np.pi*196*q)*np.exp(-q*11)+.5*np.sin(2*np.pi*185*q)*np.exp(-q*11),L(.62),.13,.4,.3);F.add(swell(.4,700,6000,.55),L(1.25)-.18,.13,.4,.2)
        for j,m in enumerate(MOT):M.add(bell(m,3,1),L(1.55+j*.42),1,-.5+.2*j,.5);M.add(piano(m,2.6,.6),L(1.55+j*.42),.9,-.4+.15*j,.4);M.add(drum(66,.4,.55,40),L(1.55+j*.42),.6)
    if s in('morning','dawn'):
        for j in range(int(d*2.1)):
            u=t+RG.random()*d;f=2300+RG.random()*2600
            for r in range(RG.integers(2,5)):q=T(.075);F.add(np.sin(2*np.pi*(f*q+(900*RG.random()-300)*q*q*4))*np.sin(np.pi*q/.075)**2,u+r*.115,.022+.02*RG.random(),RG.random()*1.8-.9,.5)
    if s=='morning':
        q=T(1.05);F.add(noise(1.05,500,3800)*np.exp(-q*3.4)*np.minimum(1,q*30),t+.02,.055,.5,.15);q=T(.5);F.add(sum(np.sin(2*np.pi*f*q)*np.exp(-q*r) for f,r in((1480,13),(2630,17),(4120,25))),t+.95,.06,.4,.3)
        q=T(.05);F.add(noise(.05,1200,7000)*np.exp(-q*170),L(1.75),.32,-.4,.2);chord(G,t,d/2,.5,.6,900);chord(A,t+d/2,d/2,.6,.5,1100)
        for j in range(nb):M.add(piano([67,71,74,71,69,73,76,73][j*8//nb%8],3,.45),t+j*b,.75,.25*(-1)**j,.45)
    if s=='dawn':
        cs=[Dn,Bm,G,[33,57,62,64,69]];h=d/4
        for j,c in enumerate(cs):chord(c,t+j*h,h,1.0,.3,1700);M.add(filt(pluck(c[0]+(12 if c[0]<34 else 0),2,.9),400),t+j*h,1.7);M.add(drum(58,.8,.9,40),t+j*h,.85,0,.3)
        n=round(d/.33);bb=d/n
        for j in range(n):c=cs[min(3,int(j/n*4))];M.add(pluck([c[1],c[3],c[4],c[2]+12][j%4],1.3,.6),t+j*bb,.62,.4*(-1)**j,.3);M.add(shaker(.6),t+j*bb,.6,-.3,.1)
        M.add(flute([(69,1),(74,1),(76,1),(78,1.5),(81,.5),(83,1),(81,1),(78,1),(76,2)],d/10.5,1.1),t,.75,.05,.6);M.add(swell(1.2,600,6500,.95),t+d-1.2,.10,0,.4)
    if s=='logo':
        lt=max(t+.02,L(.72));logo(lt,1.0,max(1.2,t+d-lt-2.2));F.add(swell(.7,900,9000,.5),t-.1,.10,0,.4)
        if d>8:
            for j,u in enumerate(np.arange(3.0,d-2.4,1.35)):M.add(piano([62,69,74,78,76,74][j%6],4,.4),t+u,.62,.25*(-1)**j,.5)
            M.add(bell(86,4,.5),t+d-3.0,.8,.2,.6);chord([43,55,62,66,71],t+d*.42,d*.2,.35,1.2,900);chord([38,57,62,66,69],t+d*.62,d*.30,.55,1.2,900)
for k_,t_,g_ in C.get('fx',[]):   # hand-placed effects, one per visible action
    q=T(.12)
    if k_=='drop':F.add((np.sin(2*np.pi*820*q)+.6*np.sin(2*np.pi*1730*q))*np.exp(-q*55)+noise(.12,900,5000)*np.exp(-q*160)*.6,t_,g_*.62,.1,.25)
    if k_=='tap':q=T(.09);F.add((np.sin(2*np.pi*620*q)*np.exp(-q*60)+noise(.09,1500,8000)*np.exp(-q*220)*.5),t_,.34*g_,0,.12)
    if k_=='pop':q=T(.16);F.add(np.sin(2*np.pi*(520*q+900*q*q))*np.exp(-q*28)*np.minimum(1,q*400),t_,.2*g_,.1,.3)
    if k_=='card':q=T(.14);F.add(noise(.14,500,4200)*np.exp(-q*42)+np.sin(2*np.pi*140*q)*np.exp(-q*38)*.9,t_,.2*g_,.35*(-1)**int(t_*10),.15)
    if k_=='whoosh':F.add(swell(.5,500,6500,.6),t_-.3,.17*g_,-.2,.25)
    if k_=='stamp':F.add(filt(noise(.5,60,900)*np.exp(-T(.5)*12)+np.sin(2*np.pi*62*T(.5))*np.exp(-T(.5)*9),1200),t_,.5*g_,0,.4)
ir=IR();mus,fx=M.out(ir),F.out(ir);fade=np.ones(N);n=int(min(1.6,DUR*.12)*SR);fade[-n:]=np.cos(np.linspace(0,np.pi/2,n))**1.5;mus*=fade[:,None];fx*=fade[:,None]
# ---- narration
V=Bus();miss=[];ends=[]
for id_,t in C['vo']:
    p=f'{H}/vo_{LANG}/{id_}.wav'
    if not os.path.exists(p):miss.append(id_);continue
    x,sr=sf.read(p);x=x if x.ndim==1 else x.mean(1);x=resample_poly(x,SR,sr) if sr!=SR else x;x=filt(x,75,'high')
    c=filt(x,[2500,6000],'band',1);x=x+.22*c;env=np.sqrt(filt(np.maximum(x**2,0),12,o=1).clip(1e-9));thr=.12;x=x*np.where(env>thr,(env/thr)**-.35,1)
    V.add(x,t,1,0,.045);ends.append((id_,round(t+len(x)/SR,2)))
vo=V.out(IR(.9));m=pyln.Meter(SR)
def norm(x,l):
    v=m.integrated_loudness(x);return x*10**((l-v)/20) if np.isfinite(v) else x
if ends:vo=norm(vo,-15.5)
mus=norm(mus,-19.5);fx=norm(fx,-29.5 if DUR>20 else -30)
e=np.abs(vo).max(1);w=int(.03*SR);e=np.sqrt(fftconvolve(e**2,np.ones(w)/w,'same').clip(0));k=(e>.012).astype(float);w=int(.42*SR);k=fftconvolve(k,np.hanning(w)/np.hanning(w).sum(),'same');duck=10**(-7.0*np.clip(k*1.25,0,1)/20);mus=mus*duck[:,None];fx=fx*(10**(-3*k/20))[:,None]
def limit(x,ceil):
    up=np.abs(resample_poly(x,4,1,axis=0)).max(1);pk=up[:len(x)*4].reshape(-1,4).max(1);g=np.minimum(1,ceil/np.maximum(pk,1e-9));w=int(.004*SR);from scipy.ndimage import minimum_filter1d as mf
    g=mf(g,2*w+1);g=fftconvolve(np.pad(g,w,'edge'),np.hanning(2*w+1)/np.hanning(2*w+1).sum(),'valid');return x*g[:,None],g
mix=vo+mus+fx;g=1
for _ in range(4):
    y,gr=limit(mix*g,10**(-3.2/20));g*=10**((-14-m.integrated_loudness(y))/20)
y,gr=limit(mix*g,10**(-3.2/20));os.makedirs(H+'/stems',exist_ok=True)
for n_,x in(('VO',vo*g),('MUSIC',mus*g),('SFX',fx*g),('MIX',y)):sf.write(f'{H}/stems/{cut}_{n_}.wav',np.clip(x,-1,1),SR,subtype='PCM_24')
tp=20*np.log10(np.abs(resample_poly(y,4,1,axis=0)).max());print(cut,LANG,f'{DUR:.1f}s LUFS {m.integrated_loudness(y):.2f} TP {tp:.2f} max limiter GR {20*np.log10(gr.min()):.1f}dB missing VO {miss}');print(' ends',ends)
