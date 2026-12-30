# Original score + effects (synthesised) mixed under the narration. python3 audio.py <video> voice.wav out.wav
import sys,os,json,re;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from audiolib import *;import soundfile as sf
V,VO,OUT=sys.argv[1:4];B=json.loads(open(os.path.dirname(os.path.abspath(__file__))+f'/{V}.beats.js').read()[len('const BEATS='):].rstrip().rstrip(';'))
D=B[-1]['a']+B[-1]['d'];N=int(round(D*SR));sfx=np.zeros((N,2));mus=np.zeros((N,2))
def at(b,k=0,o=0):return max(0,B[b]['a']+B[b]['k'][k]+o)
def S(b,k,o,x,g=.5,p=0):add(sfx,at(b,k,o),x,g,p)
def rep(b,k,o,f,n,dt,g=.4):
    for i in range(n):S(b,k,o+i*dt,f(),g,.5*np.sin(i*1.7))
if V=='car':
    for s in range(int(D)):add(sfx,s,tickk(),.16)
    S(0,0,.22,splash(1.6),1.1);S(0,0,.2,drum(48,1.3),1);S(0,0,.5,bubble(1.0),.5);S(1,0,0,bubble(),.4);S(1,1,.15,pop(700),.4);S(1,1,.35,bell(1100,.5),.25);S(1,1,.6,bell(1100,.5),.25)
    S(2,0,.02,clang(.6,220),.45);S(2,1,.6,pop(300),.4);rep(3,0,.15,lambda:thud(.2,120),6,.27,.5);S(3,1,-.1,whoosh(.6),.45);S(3,1,.1,creak(.6),.6)
    S(4,0,0,rise(2.0),.4);S(4,1,-.1,drum(50,.9),.8);S(4,1,.1,creak(.5,160),.6);rep(4,1,.2,bubble,2,.3,.5)
    S(5,0,.45,clang(.4,240),.35);S(5,1,.35,clang(.4,260),.35);S(5,2,0,whoosh(.35),.45);S(5,2,.2,ding(),.35)
    S(6,1,-.05,snap(),.8);S(6,1,.02,whoosh(.25),.5);S(6,1,.1,ding(),.35);S(7,1,-.1,creak(.8,120),.55);S(7,1,.7,ding(),.35);S(8,1,.0,whoosh(.4),.4);S(8,1,.8,ding(),.35);S(8,2,-.1,whoosh(.4),.4);S(8,2,.55,ding(),.4)
    S(9,1,-.24,thud(),.9);S(9,1,-.1,boing(),.3);S(9,1,-.05,yelp(420,240,.3),.35);S(9,2,0,pop(900),.35);S(9,3,.12,whoosh(.25),.5);S(9,3,.35,glass(),.95);S(9,3,.35,thud(.2,200),.6)
    S(10,1,-.1,whoosh(.5),.4);S(10,2,-.05,pop(600),.5);
    for x in(.5,1,1.5):add(sfx,B[11]['a']+x,clang(.3,700),.45);add(sfx,B[11]['a']+x,thud(.2,180),.7)
    S(11,1,0,drum(55,.7),.6);S(12,0,.35,pop(700),.4);S(12,1,-.05,ding(),.4);[S(13,i,.02,ding(),.4) for i in range(4)];[S(13,i,0,drum(60+i*6,.5),.7) for i in range(4)]
    S(14,1,.1,pop(800),.3);S(14,2,.12,creak(.6,300),.7);S(14,2,.15,yelp(500,900,.5),.35);S(14,2,.2,whoosh(.7,300,3500,False),.6)
if V=='sand':
    S(0,0,.1,splash(.8),.6);S(0,0,.1,thud(),.8);S(0,0,.3,yelp(420,800,.4),.35);S(0,1,-.05,clang(.3,300),.3);rep(0,1,0,tickk,14,.11,.2);S(0,1,.4,bubble(.9),.6)
    S(1,1,0,sweep(420,140,1.0)*.5,.25);S(1,2,-.05,drum(55,1),1);S(1,2,.1,boing(),.35);S(2,0,.25,pop(500),.4);S(2,0,.55,pop(800),.4);S(2,1,0,whoosh(.5),.35);S(2,1,.4,ding(),.35)
    S(3,0,0,bell(990,.5),.25);[S(3,1,.2+i*.07,thud(.15,160+i*30),.5) for i in range(4)];rep(3,2,-.05,lambda:rustle(.12),12,.11,.5);S(3,3,0,ding(),.4)
    rep(4,0,.1,lambda:creak(.25),4,.35,.4);S(4,1,-.1,rise(.9),.4);S(4,1,.6,drum(50,.9),.9);S(5,0,0,creak(.7,150),.6);S(5,1,-.12,whoosh(.35),.6);S(5,1,.2,clang(.9,180),.7);S(5,1,.2,drum(45,1),1)
    rep(6,0,0,lambda:creak(.3,200),6,.3,.4);S(6,1,.02,clang(.5,220),.5);S(6,2,.02,snap(),.7);S(6,2,.05,boing(.7),.55);S(6,2,.15,yelp(500,950,.35),.4);S(6,3,.6,pop(400),.5)
    S(7,0,0,ding(),.4);rep(7,1,0,lambda:rustle(.3),5,.4,.35);S(8,0,0,bubble(1.4),.8);S(8,1,0,bubble(1.0),.7);S(8,2,0,pop(420,.15),.6);S(8,3,0,pop(560,.15),.6)
    S(9,0,0,drum(45,1.4),.9);S(9,1,-.2,roar(2.4),.35);S(10,0,0,roar(3.2),.5);S(10,1,0,horn(82,2),.6);S(10,1,0,drum(42,1.4),1);S(10,1,.3,splash(1.5),.6)
    S(11,0,0,ding(),.35);S(11,1,0,clang(.4,240),.4);S(11,2,.4,pop(420,.15),.5);S(11,2,.9,pop(520,.15),.5);S(11,2,1.5,pop(700,.15),.6);S(11,2,1.75,yelp(400,900,.4),.3)
    for i in range(9):add(sfx,B[12]['a']+.1+i*.33,step(),.5)
    add(sfx,D-.2,thud(.2),.8)
if V=='tilly':
    for i in range(int(D/4)+1):add(sfx,i*4,roar(4.2)*.5,.12,.4*(-1)**i)
    S(0,0,0,roar(2.6),.7);S(0,0,0,horn(82,2.2),.5);S(0,1,0,drum(50,1),.8);S(0,2,0,bell(880,.9),.3)
    rep(1,0,0,step,14,.33,.3);S(1,0,0,ding(),.25);S(2,0,.1,pop(500),.3);S(2,2,-.05,whoosh(.7),.5);S(2,3,.05,whoosh(.5),.55);S(2,3,.6,whoosh(.6),.65);S(2,3,.6,drum(48,.9),.7)
    for b in(3,):S(b,0,0,fade(hp(nz(B[b]['d']-.1),4500),.2,.3),.16);rep(b,0,0,lambda:pop(900+rng.random()*900,.04),26,.13,.22)
    S(3,1,-.05,clang(.5,1500),.2);rep(4,0,0,tickk,28,.14,.13);S(4,0,0,bell(1318,.6),.25);S(4,1,.4,roar(1.6),.2);S(5,0,0,pop(500),.5);S(5,0,.15,pop(700),.5);S(5,1,-.02,drum(48,1.1),1);S(5,1,0,ding(),.4)
    S(6,2,0,sweep(500,260,.5)*np.linspace(1,0,int(.5*SR)),.2);rep(7,0,.05,lambda:thud(.15,140),4,.35,.5);S(7,1,-.05,drum(50,1.2),.9);S(7,1,0,horn(98,1.6),.35)
    rep(8,0,0,step,6,.18,.5);S(8,2,1.2,bell(1568,.5),.35);rep(9,0,0,step,30,.11,.4);rep(9,1,0,lambda:thud(.12,170),18,.15,.4);S(9,0,0,bell(1760,.6),.3);S(9,0,.4,bell(1760,.6),.3)
    S(10,0,0,roar(2.2),1.3);S(10,0,.25,splash(1.8),1.1);S(10,0,0,drum(38,1.9),1.2);S(10,0,.9,drum(36,1.2),1.1)
    S(11,1,0,ding(),.4);S(12,1,-.1,drum(40,.9),.7);rep(12,1,0,lambda:thud(.12,60),9,.13,.6);S(12,2,-.1,whoosh(.9),.6);S(12,3,-.1,roar(1.5),.7);[S(12,i,-.1,pop(600+i*100),.4) for i in(1,2,3)]
    rep(13,0,0,step,26,.15,.45);S(13,1,0,drum(60,.6),.8);S(13,2,.02,clang(.5,240),.45);S(14,0,0,bell(1760,1.1),.35);S(14,0,.2,bell(2349,1.1),.25);S(14,1,.6,roar(2.2),.6)
if V=='crowd':
    mur=bp(nz(D),250,900)*(.7+.3*np.sin(2*np.pi*.4*np.arange(N)/SR))
    qt=np.ones(N);i0,i1=int(at(11)*SR),int(at(12)*SR);qt[i0:i1]=.0;qt=lp(qt,3);sfx+=(mur*qt*.05)[:,None]
    for t0 in list(np.arange(0,at(1),1.3))+list(np.arange(at(12),D-.5,.9)):add(sfx,t0+.2,whoosh(.4,600,4000),.12,.5);add(sfx,t0+.6,lp(nz(.7),1200)*np.exp(-T(.7)*7),.3,-.4)
    S(0,1,0,pop(700),.5);S(0,2,-.05,drum(45,1.3),1.1);rep(0,2,.3,heart,3,.6,.9);[S(1,0,x,pop(400+x*900),.45) for x in(0,.15,.3)];S(1,2,0,ding(),.4);S(2,0,0,pop(500),.5);rep(2,1,0,lambda:thud(.14,130),6,.24,.45);S(2,2,.1,whoosh(.5),.5);S(2,2,.2,bell(1568,.5),.3)
    S(3,0,0,drum(50,.9),1);S(3,1,-.05,roar(2.2),.8);S(3,1,-.05,drum(40,1.6),1.1);S(3,2,0,drum(38,1.5),1.2);S(3,2,0,horn(73,1.8),.5);S(4,0,.35,clang(.4,240),.4);rep(4,0,0,heart,7,.62,1.0)
    S(5,1,-.05,whoosh(.25),.6);S(5,1,.12,thud(),.8);S(5,2,0,ding(),.4);S(6,0,.3,clang(.4,240),.4);S(6,1,-.05,whoosh(1.0),.35);S(6,1,1.1,whoosh(1.0),.35);S(7,0,0,yelp(500,1000,.5),.3);S(7,1,0,whoosh(1.0,200,1200,False),.35)
    S(8,0,.3,thud(),.7);S(8,1,-.1,whoosh(.5),.5);S(8,1,.4,thud(.3,70),.8);S(9,0,0,bell(1318,.6),.3);rep(9,1,0,step,5,.2,.6);S(9,1,1.0,ding(),.4);S(10,0,.1,yelp(420,230,.4),.35);S(10,1,-.1,whoosh(.25),.5);S(10,1,.05,thud(),.8);rep(10,2,.1,lambda:thud(.25,90),9,.11,.7)
    S(11,0,0,bell(392,1.1),.5);S(11,1,0,bell(330,1.1),.5);rep(12,0,0,lambda:clang(.12,1900),4,.2,.12);S(12,1,0,pop(800),.4);S(12,1,.3,ding(),.3);S(13,0,0,drum(50,1),.8);S(13,1,0,pop(700),.5)
# score: pulse that grows, drops out for the quiet beats, ends on the opening chord so it loops
MODE={'car':([50,57,62,57,53,57,65,57],[38,45,50],138,{5:.5}),'sand':([48,55,60,55,51,55,63,60],[36,43,48],116,{9:.3,10:1.2}),'tilly':([52,59,64,59,55,59,67,64],[40,47,52],122,{4:.4,5:.5,11:.12}),'crowd':([50,57,62,57,53,57,65,63],[38,45,53],126,{11:0})}
seq,ch,bpm,lv=MODE[V];st=60/bpm/2;i=0;t0=0.
beat=lambda x:max(j for j,b in enumerate(B) if b['a']<=x+1e-6)
while t0<D-.05:
    b=beat(t0);g=lv.get(b,.75+.45*t0/D)
    if g>0:
        if g>.2:add(mus,t0,pluck(seq[i%8]+(12 if (i//32)%2 and i%2 else 0),.5),.26*g,.3*(-1)**i)
        if g>.35 and i%4==0:add(mus,t0,drum(56,.45,.35),.5*g)
        elif g>.35 and i%4==2:add(mus,t0,drum(95,.2,.6),.17*g)
        if g>.35:add(mus,t0,hp(nz(.05),6000)*np.exp(-T(.05)*80),.07*g)
    t0+=st;i+=1
x=0
while x<D:
    b=beat(x);add(mus,x,pad([m+(0 if int(x/4)%2==0 else [0,1,0][j] if V!='tilly' else [-2,0,-2][j]) for j,m in enumerate(ch)],4.6),.7 if b!=11 or V=='tilly' else .5);x+=4
v,r=sf.read(VO);v=resample_poly(v,SR//r,1) if 0 else __import__('scipy.signal',fromlist=['x']).resample_poly(v,2,1);v=np.pad(v,(0,max(0,N-len(v))))[:N];v=hp(v,75);e=np.sqrt(lp(v**2,9).clip(0))
# gentle compression, then duck music/effects under the voice
v=v/np.sqrt((v[np.abs(v)>.02]**2).mean())*.16;v=np.tanh(v*1.5)/1.35
duck=1-.55*np.clip(e/(np.percentile(e,70)+1e-9),0,1);sd=1-.32*np.clip(e/(np.percentile(e,70)+1e-9),0,1)
t=T(1.1);ir=nz(1.1)*np.exp(-t*5.5);ir[:int(.012*SR)]=0;ir=lp(ir,4200);ir/=np.sqrt((ir**2).sum());bed=sfx*.55*sd[:,None]+mus*.6*duck[:,None]
wet=np.stack([fftconvolve(bed[:,k],np.roll(ir,k*37))[:N] for k in(0,1)],1);bed=hp((bed+wet*.14).T,32).T;bed=np.tanh(bed*.9)/1.0
x=bed*.62+v[:,None]*1.0
bd=20*np.log10(np.sqrt((bed[e>np.percentile(e,60)]**2).mean())*.62);vd=20*np.log10(np.sqrt((v[e>np.percentile(e,60)]**2).mean()));print(V,'voice over bed: %.1f dB'%(vd-bd),round(D,2),'s')
x*=.9/np.abs(x).max();x[-int(.012*SR):]*=np.linspace(1,0,int(.012*SR))[:,None];sf.write(OUT,x,SR,subtype='PCM_24')
