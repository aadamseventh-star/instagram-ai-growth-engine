"""Video 6 - The leaking bucket. Finishing pass over the Cycles frames in /opt/vve/work/v6f."""
from comp3d import *; from lib import *
N=6;TM=timing(N);WD=TM['words'];L=TM['lines'];DUR=36.0;B=[l[0] for l in L];E_=[l[1] for l in L];D='/opt/vve/work/v6f';RED='#FF3D57'
def w(s,li,k=0): return [x[1] for x in WD if x[3]==li and x[0].strip('.,?!').lower()==s][k]
def draw(c,t):
    frame(c,D,t,1080)
    h=[w('hundred',7,k) for k in range(3)]
    for k,(a,b) in enumerate(zip(h,h[1:]+[B[8]-.15])): tag(c,f'DAY {100*(k+1)}',540,330,t,a-.12,b-.13,92)
    li=sum(t>=b-.06 for b in B)-1;captions(c,t,WD,y={0:1560,2:1560,5:1560}.get(li,1500),key=('hole','water','king','empty','laughed','growing','seeds','axes','every','roots','river','home'))
def audio():
    fl=lambda x,lo,hi:filt(x,lo,hi)
    def rumble(d): t=T(d);return fl(noise(d)[:len(t)],28,140)*(t/d)**1.6*2.2
    def water(d,lo=500,hi=5200): return fl(noise(d),lo,hi)*env(int(d*SR),.08,.25)
    def chop(): return thud(.22,150)*.9+fl(noise(.22),900,5000)*np.exp(-T(.22)*55)*.9
    def fx(b):
        for i in range(8): put(b,fl(noise(.05),500,3500)*env(int(.05*SR),.004,.02),i*.045,.7)
        put(b,thud(.3,140),.27,1.);put(b,whoosh(.3,600,5000),.25,.8);put(b,water(2.6),.34,.33);put(b,whoosh(1.6,120,900),1.3,.8)
        put(b,whoosh(.4),B[1]-.3,.6);put(b,boom(1.4,44),w('walled',1),.9);put(b,whoosh(2.,90,700),B[1]+.2,.6);put(b,boom(1.,55),w('one',1)-.1,.9);[put(b,ding(f,1.2),w('one',1)-.05,.14) for f in(392,466)]
        cut=w('carried',2)-.15;put(b,water(cut-B[2]+.1,400,3600),B[2]-.1,.40);[put(b,step(i),cut+.05+i*.43,.8) for i in range(4)]
        put(b,sweep(520,300,.7),B[3]+.3,.16);put(b,pop(900,.1),w('empty',3)+.48,.9);put(b,ding(330,1.4),w('empty',3)+.48,.14)
        for i in range(18): put(b,sweep(300+60*(i%5),220+40*(i%4),.10)*.7+fl(noise(.09),400,1800)[:1]*0,w('laughed',4)-.1+i*.095,.20*(1-i/24))
        for i in range(8): put(b,step(i),B[4]+i*.41,.55)
        for i in range(5): put(b,pop(760+60*(i%2),.09),B[5]+.25+i*.52,.45)
        g=w('growing',5);put(b,sweep(300,980,.8),g-.72,.38);put(b,ding(1046,1.4),g+.02,.28);put(b,ding(1318,1.2),g+.14,.2)
        for i in range(6): put(b,step(i),B[6]+i*.52,.55);put(b,tick(1500+120*i),B[6]+.1+i*.38,.45)
        for k in range(3): a=w('hundred',7,k);put(b,whoosh(.55,160,2200),a-.38,.8);put(b,fl(noise(.5),1500,6000)*env(int(.5*SR),.1,.3),a-.2,.16);put(b,ding((523,659,784)[k],1.1),a,.24)
        put(b,sweep(700,300,.35),B[8]+.35,.3);put(b,boom(.8,60),B[8]+.5,.6);r=w('ran',8)-.12;[put(b,step(i),r+i*.115,.8) for i in range(14)];put(b,honk(.4,330),r,.35)
        for i in range(13): put(b,chop(),B[9]-.05+i*.13,.75);put(b,whoosh(.5,200,2500),B[9]+.15+i*.13,.16);put(b,thud(.35,70),B[9]+.65+i*.13,.55)
        k0=E_[10];br=k0+.55
        for i in range(14): put(b,sweep(90+14*i,140+20*i,.16,.06)+fl(noise(.16),300,1600)*.25,B[10]+.1+i*.12,.16)
        put(b,rumble(br-B[10]+.1),B[10],1.1)
        for i in range(9): put(b,fl(noise(.10),800,6000)*np.exp(-T(.10)*60),k0-.15+i*.075,.9);put(b,thud(.2,120),k0-.15+i*.075,.5)
        put(b,boom(2.2,36),br,2.2);put(b,thud(.8,60),br,1.6);put(b,fl(noise(2.4),60,3800)*np.exp(-T(2.4)*1.2),br,1.3)
        for i in range(7): put(b,thud(.4,55+6*i),br+.35+i*.13,.7)
        t0=E_[10]+1.42;put(b,water(DUR-t0,250,2600),t0,.30)
        for i in range(16): put(b,sweep(360+50*(i%6),470+70*(i%5),.28,.03),t0+.1+(i%8)*.33,.06)
        for i,f in enumerate((523,659,784,1046)): put(b,ding(f,1.8),w('home',11)+i*.10,.20)
    a=music(E_[10]-.05,92,[[45,48,52,57],[41,45,48,53],[43,47,50,55],[40,45,48,52]],'pulse',6);z=int(.35*SR);a[-z:]*=np.linspace(1,0,z)
    m=np.zeros(int(DUR*SR));m[:len(a)]=a/np.abs(a).max();c=music(DUR-E_[10]-1.3,92,[[48,52,55,60],[53,57,60,65]],'warm',3);i=int((E_[10]+1.3)*SR);c=c[:len(m)-i];m[i:i+len(c)]=c/np.abs(c).max()
    return mix(N,DUR,fx,m,.24)
if __name__=='__main__': cli(draw,N,DUR,audio)
