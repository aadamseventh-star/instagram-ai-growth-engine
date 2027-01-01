"""Video 4 - cloud and elephants. Finishing pass over the Cycles frames in /opt/vve/work/v4f."""
from comp3d import *; from lib import *
N=4;TM=timing(N);WD=TM['words'];L=TM['lines'];DUR=31.8;B=[l[0] for l in L];E_=[l[1] for l in L];D='/opt/vve/work/v4f';RED='#FF3D57';TEAL='#19C7B5';YEL='#FFD83D';BLU='#2F7BFF'
def w(s,li): return next(x[1] for x in WD if x[3]==li and x[0].strip('.,?!').lower()==s)
def draw(c,t):
    frame(c,D,t,954)
    tag(c,'× 100',810,395,t,w('hundred',0)-.05,B[1]-.05,84,RED)
    a=w('kilometre',2)
    if a-.1<=t<w('five',2)-.1: # span of the cloud
        k=eo(seg(t,a-.1,a+.35))
        for cc,e in(('#101426',12),('#FFFFFF',0)): line(c,[(540-430*k,980),(540+430*k,980)],cc,14+e);[line(c,[(540+s*430*k,945),(540+s*430*k,1015)],cc,14+e) for s in(-1,1)]
        tag(c,'1 KM',540,1085,t,a,w('five',2)-.1,76)
    f=w('five',2)
    if f-.05<=t<B[3]-.1:
        n=int(round(500*eo(seg(t,f-.05,f+.9))));z=back(seg(t,f-.05,f+.2));c.save();c.translate(540,1120);c.scale(z,z);text(c,f'{n} TONNES',0,0,128,YEL);c.restore()
    tag(c,'ONE BIG LUMP?',540,330,t,w('one',3)-.05,w('lump',3)-.15,64);tag(c,'TRILLIONS',540,330,t,w('trillions',4)-.05,w('each',4)-.15,78,BLU)
    tag(c,'HUMAN HAIR',800,330,t,w('thinner',4),B[5]-.05,54);tag(c,'CLOUD DROPLETS',300,1330,t,w('thinner',4)+.25,B[5]-.05,50,BLU)
    tag(c,'1 CM PER SECOND ↓',540,330,t,w('about',6)-.05,w('rising',6)-.1,60);tag(c,'WARM AIR ↑',540,330,t,w('rising',6)-.05,B[7]-.1,68,RED)
    m=w('a',8)-.02
    if m<=t<w('now',8)-.1:
        k=seg(t,m,w('raindrop',8)+.35);n=int(10**(6*smooth(k)));text(c,f'{n:,}',540,360,132,YEL);text(c,'DROPLETS',540,450,56)
    tag(c,'TOO HEAVY',540,330,t,w('too',8)-.05,B[9]-.1,80,RED)
    li=sum(t>=b-.06 for b in B)-1;captions(c,t,WD,y={1:960,9:1120,10:330}.get(li,1560),key=('hundred','elephants','falling','tonnes','trillions','thinner','air','warm','million','heavy'))
def audio():
    def fx(b):
        put(b,boom(1.2,42),0,.9);put(b,filt(noise(.5),300,900)*env(int(.5*SR),.01,.3),0,.2)
        for i,s in enumerate((1.05,1.28)): put(b,filt(sweep(330,520,.34,.10)+.6*sweep(660,1040,.34,.10)+.35*sweep(990,1560,.34,.1),250,3200),w('elephants',0)+.0+i*.36,.20)
        put(b,pop(440),w('hundred',0),.7);put(b,whoosh(.45),B[1]-.25,.7);put(b,sweep(520,210,1.1,.04),w('falling',1)-.2,.32);put(b,whoosh(.45),B[2]-.25,.6)
        put(b,sweep(300,620,.4),w('kilometre',2)-.1,.3);put(b,pop(560),w('kilometre',2),.6)
        for i in range(9): put(b,tick(900+110*i),w('five',2)+i*.1,.55)
        put(b,boom(1.,50),w('five',2)+.95,.9);put(b,pop(380),B[3],.5);p=w('lump',3)-.22;put(b,splash(.6),p,1.1);put(b,pop(260,.2),p,1.)
        for i in range(16): put(b,pop(700+(i*137)%900,.08),p+.08+i*.07,.28)
        put(b,ding(988,.8),w('trillions',4),.25);put(b,whoosh(.8,160,1600),w('each',4)-.45,.8);put(b,thud(.4,70),w('each',4)+.3,.6)
        put(b,pop(620),B[5]+.45,.5);put(b,sweep(620,360,1.9,.03),w('sink',6),.20);put(b,filt(noise(1.9),300,2200)*env(int(1.9*SR),.5,.6),w('rising',6)-.3,.38);put(b,sweep(300,720,1.0,.04),w('pushes',6)-.3,.28)
        h=w('crash',7)+.12;put(b,splash(.5),h,1.3);put(b,thud(.4,95),h,1.1)
        for j in range(6): put(b,pop(560-45*j,.13),h+.22+j*.14,.6)
        k=0;t=w('a',8)
        while t<w('raindrop',8)+.3: put(b,pop(420+(k*53)%700,.06),t,.30);t+=max(.035,.14-.004*k);k+=1
        put(b,sweep(110,320,1.8,.02),w('million',8)-.2,.22);put(b,ding(784,.7),w('raindrop',8)+.35,.35);put(b,sweep(300,80,.5),w('heavy',8)-.15,.8);put(b,boom(1.2,40),w('heavy',8)+.05,1.1);put(b,whoosh(.5,300,3500),w('heavy',8),.8)
        r=filt(noise(3.2),1800,7000)*env(int(3.2*SR),.3,.5);put(b,r,B[9]-.1,.16)
        for i in range(7): put(b,splash(.3),B[9]+.3+i*.37,.35);put(b,pop(300+50*(i%3),.12),B[9]+.3+i*.37,.35)
        put(b,sweep(900,260,.6),w('time',10)-.6,.35);put(b,splash(.6),w('time',10)+.02,1.5);put(b,thud(.3,120),w('time',10)+.02,1.1);put(b,whoosh(.6,200,2600),DUR-.7,.9)
    return mix(N,DUR,fx,music(DUR,112,[[48,52,55,60],[45,52,57,60],[41,48,53,57],[43,50,55,59]],'pizz',4),.20)
if __name__=='__main__': cli(draw,N,DUR,audio)
