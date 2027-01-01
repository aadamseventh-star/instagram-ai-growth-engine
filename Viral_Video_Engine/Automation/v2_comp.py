"""Video 2 - nostrils. Finishing pass over the Cycles frames in /opt/vve/work/v2f."""
from comp3d import *; from lib import *
N=2;TM=timing(N);WD=TM['words'];L=TM['lines'];DUR=28.0;B=[l[0] for l in L];E_=[l[1] for l in L];D='/opt/vve/work/v2f';RED='#FF3D57';TEAL='#19C7B5';YEL='#FFD83D'
def w(s,li): return next(x[1] for x in WD if x[3]==li and x[0].strip('.,?!').lower()==s)
def clock(c,x,y,r,t,a,b):
    if not a<=t<b: return
    k=back(seg(t,a,a+.25))*(1-seg(t,b-.12,b));c.save();c.translate(x,y);c.scale(k,k);c.drawCircle(0,0,r+12,P('#101426'));c.drawCircle(0,0,r,P('#FFFFFF'))
    for i in range(12): q=i*math.pi/6;line(c,[(math.sin(q)*r*.80,-math.cos(q)*r*.80),(math.sin(q)*r*.90,-math.cos(q)*r*.90)],'#101426',7)
    h=smooth(seg(t,a+.2,b-.25))*4*math.pi/6*1.0;m=h*12
    line(c,[(0,0),(math.sin(h)*r*.48,-math.cos(h)*r*.48)],'#101426',16);line(c,[(0,0),(math.sin(m)*r*.72,-math.cos(m)*r*.72)],RED,9);c.drawCircle(0,0,12,P('#101426'));c.restore()
def draw(c,t):
    frame(c,D,t,840)
    # opening: point at the closed side (viewer's left)
    tag(c,'HALF CLOSED',330,1180,t,w('half',0)-.05,B[1]-.05,60,RED);arrow(c,330,1120,345,1040,t,w('half',0),B[1]-.05,RED)
    tag(c,'1. BLOCK THIS SIDE',540,1330,t,w('block',1),B[2]-.3,58);tag(c,'2. NOW THIS ONE',540,1330,t,B[2]-.1,B[3]-.05,58)
    tag(c,'NO COLD',540,1330,t,w("don't",3),B[4]-.05,62,TEAL,'#101426')
    tag(c,'INSIDE YOUR NOSE',540,300,t,B[4]+.35,w('soft',4)-.05,60);tag(c,'FILLING WITH BLOOD',540,300,t,w('fill',4),E_[4],60,RED)
    tag(c,'SWELLS',285,300,t,w('swells',5)-.15,B[6]-.05,62,RED);tag(c,'OPENS',800,300,t,w('opens',5)-.15,B[6]-.05,62,TEAL,'#101426')
    clock(c,540,330,125,t,w('every',6)-.05,B[7]-.1)
    tag(c,'8 IN 10',835,1290,t,w('eight',7),B[8]-.05,74,TEAL,'#101426')
    tag(c,'THIS SIDE BLOCKS',560,1290,t,w('blocks',8)-.1,B[9]-.05,60,RED)
    tag(c,'LEFT?',260,300,t,w('which',9),w('check',9)-.1,70);tag(c,'RIGHT?',815,300,t,w('which',9)+.18,w('check',9)-.1,70)
    captions(c,t,WD,y=1560,key=('half','closed','cold','blood','swells','opens','swap','eight','lower'))
def audio():
    def fx(b):
        put(b,filt(noise(1.3),900,5200)*env(int(1.3*SR),.25,.6),.05,.30);put(b,boom(.9,55),0,.6);put(b,pop(420),w('half',0),.8)
        put(b,whoosh(.35,300,2600),B[1]+.1,.5);put(b,thud(.25,140),B[1]+.5,.7);put(b,pop(600),w('block',1),.5);put(b,filt(noise(1.5),900,6000)*env(int(1.5*SR),.3,.6),w('breathe',1),.34)
        put(b,whoosh(.35,300,2600),B[2]-.25,.5);put(b,thud(.25,150),B[2]+.1,.7);put(b,filt(noise(1.2),2200,5200)*env(int(1.2*SR),.3,.5)*(1+.5*np.sin(2*np.pi*23*T(1.2))),B[2]+.25,.15)
        put(b,ding(784,.7),w("don't",3),.3);put(b,whoosh(.7,200,2600),B[4],.9);put(b,boom(1.1,50),B[4]+.9,.7)
        put(b,sweep(110,175,2.0,.03),w('fill',4),.35);put(b,heart(),w('blood',4),.6);put(b,sweep(130,230,.8,.03),w('swells',5)-.1,.5);put(b,pop(460),w('swells',5)-.15,.6);put(b,pop(700),w('opens',5)-.15,.6);put(b,filt(noise(1.2),900,5000)*env(int(1.2*SR),.3,.6),w('opens',5),.22)
        for i in range(8): put(b,tick(1900 if i%2 else 1500),w('every',6)+i*.2,.5)
        put(b,sweep(300,520,.9,.02),w('quietly',6),.3);put(b,whoosh(.4),B[7]-.2,.6);put(b,pop(520),w('nasal',7),.6)
        for i in range(8): put(b,pop(420+55*i,.1),B[7]+1.0+1.5*(i+1)/8,.55)
        put(b,ding(988,.8),w('eight',7)+.55,.3);put(b,whoosh(.7,180,2000),B[8]+.1,.7);put(b,thud(.4,75),B[8]+.95,.8);put(b,sweep(240,120,.9,.03),w('blocks',8)-.2,.45)
        put(b,pop(560),w('which',9),.6);put(b,pop(680),w('which',9)+.18,.6);put(b,ding(660,.9),w('check',9),.3);put(b,sweep(160,300,1.1,.03),DUR-1.25,.35);put(b,filt(noise(1.0),900,5200)*env(int(1.0*SR),.4,.3),DUR-1.0,.24)
    return mix(N,DUR,fx,music(DUR,104,[[45,48,52,57],[41,45,48,53],[38,45,50,53],[43,47,50,55]],'pulse',2),.22)
if __name__=='__main__': cli(draw,N,DUR,audio)
