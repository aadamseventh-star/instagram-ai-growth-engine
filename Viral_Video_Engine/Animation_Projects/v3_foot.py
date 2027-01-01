"""Video 3 - your right foot is about to disobey you (interactive, 2D)."""
from gfx import *; import lib; from lib import *; import v1_toe as v1
N=3;TM=timing(N);WD=TM['words'];L=TM['lines'];DUR=27.2
B=[l[0] for l in L];E_=[l[1] for l in L]
T6=B[3]+1.15   # hand starts drawing
FLIP=T6+1.15   # the foot gives in here
CW='#21C17A';CCW='#FF3D57';HAND='#FFD83D';SOCK='#12B5A6'
TAU=6.28318;RATE=1.05
def ph(t):
    """foot phase: + = clockwise on screen"""
    if t<FLIP: return TAU*RATE*(t-B[1])
    a=TAU*RATE*(FLIP-B[1]);u=t-FLIP
    return a-TAU*RATE*(max(0,u-.25)) 
def bg(c,a,b,t,dots='#FFFFFF'):
    c.drawRect(skia.Rect.MakeWH(W,H),P('#000',shader=lg(0,0,0,H,[a,b])))
    for i in range(70):
        x=(math.sin(i*12.9)*43758.5)%1*1180-50;y=((math.sin(i*78.2)*12345.6)%1*2000+t*26)%2000-40;c.drawCircle(x,y,5+(i%3)*3,P(dots,.10))
def foot(c,x,y,s=1.,rot=0.,mood='ok',t=0.,leg=900,look=(0,0),sock=SOCK):
    """a right foot seen by its owner: toes up, big toe on the left"""
    c.save();c.translate(x,y);c.scale(s,s);c.rotate(rot)
    lp=poly([(-84,160),(84,160),(120,leg),(-120,leg)]);c.drawPath(lp,P(INK,stroke=26));c.drawPath(lp,P(SKIN))
    sole=blob([(-95,190),(-122,40),(-128,-120),(-95,-205),(0,-225),(95,-190),(132,-90),(118,50),(95,190),(0,235)]);
    toes=[(-88,-250,54,64),(-22,-272,37,46),(34,-258,34,42),(80,-230,31,38),(120,-190,28,34)]
    w=[math.sin(t*9+i*.8)*5 for i in range(5)]
    for i,(tx,ty,rx,ry) in enumerate(toes): r=skia.Rect.MakeXYWH(tx-rx,ty-ry+w[i],rx*2,ry*2+20);c.drawOval(r,P(INK,stroke=26))
    c.drawPath(sole,P(INK,stroke=26))
    for i,(tx,ty,rx,ry) in enumerate(toes): r=skia.Rect.MakeXYWH(tx-rx,ty-ry+w[i],rx*2,ry*2+20);c.drawOval(r,P(SKIN));rr(c,tx-rx*.52,ty-ry*.78+w[i],rx*1.04,ry*.72,rx*.4,P('#FFD5C2'))
    c.drawPath(sole,P(SKIN));c.drawPath(blob([(60,-190),(118,-95),(106,50),(86,180),(60,190),(85,40),(88,-90)]),P('#F0D5B6',.8))
    sk=poly([(-100,128),(100,128),(112,300),(124,leg),(-124,leg),(-112,300)]);c.drawPath(sk,P(INK,stroke=24));c.drawPath(sk,P(sock));rr(c,-116,112,232,62,26,P(INK));rr(c,-106,122,212,42,20,P('#FFFFFF'))
    c.save();c.clipPath(sk,True);[c.drawRect(skia.Rect.MakeXYWH(-130,230+i*120,260,34),P('#FFFFFF',.35)) for i in range(7)];c.restore()
    f=dict(ok=dict(eye='open',mouth='smile',brow=-.3),evil=dict(eye='open',mouth='smile',brow=1.3),worried=dict(eye='wide',mouth='wobble',brow=-1),happy=dict(eye='happy',mouth='smile'),hyp=dict(eye='wide',mouth='o'))[mood]
    face(c,0,-50,112,look=look,t=t,**f);c.restore()
def arrowring(c,x,y,r,p,cl,d=1,w=34,a=1.):
    """rotating arrows that always show the direction of travel (d=1 clockwise)"""
    c.drawCircle(x,y,r,P(INK,.35*a,stroke=w+16));c.drawCircle(x,y,r,P('#FFFFFF',.20*a,stroke=w))
    for k in range(2):
        a0=p+k*math.pi;path=skia.Path();path.addArc(skia.Rect.MakeLTRB(x-r,y-r,x+r,y+r),math.degrees(a0),-d*118);c.drawPath(path,P(cl,a,stroke=w))
        hx,hy=x+r*math.cos(a0),y+r*math.sin(a0);tx,ty=-math.sin(a0)*d,math.cos(a0)*d;nx,ny=math.cos(a0),math.sin(a0)
        q=poly([(hx+tx*78,hy+ty*78),(hx+nx*58,hy+ny*58),(hx-nx*58,hy-ny*58)]);c.drawPath(q,P(INK,a,stroke=12));c.drawPath(q,P(cl,a))
def six(u):
    """point on a handwritten 6, drawn anticlockwise; u 0..1"""
    if u<.38:
        k=u/.38;q=[(95,-235),(-60,-190),(-105,-40),(-100,60)];m=1-k
        return tuple(m**3*q[0][i]+3*m*m*k*q[1][i]+3*m*k*k*q[2][i]+k**3*q[3][i] for i in(0,1))
    a=math.pi-(u-.38)/.62*TAU;return (100*math.cos(a),62+105*math.sin(a))
def hand(c,x,y,s=1.,left=False,cl=SKIN):
    c.save();c.translate(x,y);c.scale(-s if left else s,s);c.rotate(-34)
    arm=poly([(95,150),(200,90),(820,720),(670,830)]);palm=blob([(40,60),(110,10),(200,60),(215,150),(150,215),(60,190),(25,130)])
    for w,cc in((26,INK),(0,cl)):
        pt=(lambda: P(cc,stroke=w)) if w else (lambda: P(cc));c.drawPath(arm,pt());c.drawPath(palm,pt())
    limb(c,(85,95),(40,55),(0,0),42,cl)
    for i in range(3): line(c,[(112+i*26,108+i*30),(70+i*22,128+i*26)],INK,9)
    c.drawPath(poly([(250,140),(310,95),(840,720),(660,850)]),P('#12B5A6'));c.restore()
def drawsix(c,x,y,s,u,t,left=False,cl=HAND):
    c.save();c.translate(x,y);c.scale(s,s);n=60;pts=[six(i/n) for i in range(n+1)]
    line(c,pts,INK,64,.28);line(c,pts,'#FFFFFF',34,.28);m=max(1,int(u*n));line(c,pts[:m+1]+[six(u)],INK,70);line(c,pts[:m+1]+[six(u)],cl,44);c.restore()
    hx,hy=six(u);hand(c,x+hx*s,y+hy*s,s*.95,left)
def pill(c,s,y,cl,k=1.,size=66,ink=INK):
    if k<=0:return
    z=back(clamp(k));w=font(size).measureText(s)+90;w2=min(w,960);c.save();c.translate(540,y);c.scale(z*w2/w,z*w2/w);rr(c,-w/2,-62,w,124,40,P(cl));rr(c,-w/2,-62,w,124,40,P(INK,stroke=12));text(c,s,0,size*.35,size,ink,sw=0);c.restore()
def orbit(t,R): p=ph(t);return R*math.cos(p),R*math.sin(p)
def brain2(c,x,y,s,t,left=0.,right=0.):
    """top view of a brain, two halves; left/right = activity glow"""
    c.save();c.translate(x,y);c.scale(s,s)
    for sd,g,cl in((-1,left,'#FF8FB1'),(1,right,'#FFB3C8')):
        pts=[(sd*12,-235),(sd*105,-225),(sd*190,-140),(sd*215,-10),(sd*195,120),(sd*120,215),(sd*12,230)];b=blob(pts)
        if g: c.drawPath(b,P('#FFD83D',.75*g,blur=38))
        c.drawPath(b,P(INK,stroke=24));c.drawPath(b,P(cl if g else '#B79AB0'))
        for k in range(5):
            yy=-170+k*78;p=skia.Path();p.moveTo(sd*30,yy);p.cubicTo(sd*80,yy-46,sd*96,yy+52,sd*(172-abs(k-2)*16),yy-8);c.drawPath(p,P('#D95F87' if g else '#94799A',stroke=13))
    c.restore()
def cable(c,a,b,m1,m2,cl,t,d=1,w=30):
    p=skia.Path();p.moveTo(*a);p.cubicTo(*m1,*m2,*b);c.drawPath(p,P(INK,stroke=w+18));c.drawPath(p,P(cl,stroke=w))
    for i in range(7):
        u=(t*.9+i/7)%1;v=1-u;q=[v**3*a[k]+3*v*v*u*m1[k]+3*v*u*u*m2[k]+u**3*b[k] for k in(0,1)];c.drawCircle(*q,12,P('#FFFFFF'))
def driver(c,x,y,s,t,mood='ok',wl=0,wr=None,scarf=SCARF,lab=('HAND','FOOT')):
    """tiny operator with one or two steering wheels"""
    f=dict(ok=dict(eye='open',mouth='smile'),strain=dict(eye='shut',mouth='wobble',sweat=1,brow=0),happy=dict(eye='happy',mouth='smile'))[mood]
    c.save();c.translate(x,y);c.scale(s,s);wheels=[(-165,110,wl,HAND if lab[0]=='HAND' else CW,lab[0])]
    if wr is not None: wheels.append((165,110,wr,CW if mood!='strain' else CW,lab[1]))
    else: wheels=[(0,140,wl,HAND if lab[0]=='HAND' else CW,lab[0])]
    limb(c,(0,60),(0,110),(0,190),44);c.drawCircle(0,-60,118,P(SKIN));c.drawCircle(0,-60,118,P(INK,stroke=12));c.drawPath(blob([(-62,38),(0,62),(62,38),(66,76),(0,100),(-66,76)]),P(scarf));face(c,0,-60,118,t=t,**f)
    for (wx,wy,a,cl,lb) in wheels:
        c.save();c.translate(wx,wy);c.rotate(math.degrees(a));c.drawCircle(0,0,88,P(INK,stroke=44));c.drawCircle(0,0,88,P(cl,stroke=24))
        for k in range(3): an=k*TAU/3;line(c,[(0,0),(80*math.cos(an),80*math.sin(an))],INK,20)
        c.drawCircle(0,0,24,P(INK));c.restore()
        for h in((-1,1) if wr is None else ((-1,) if wx<0 else (1,))): hx,hy=wx+h*70,wy-40+6*math.sin(t*12);limb(c,(h*40,70),(h*(abs(hx)*.6+40),60),(hx,hy),26);c.drawCircle(hx,hy,24,P(SKIN));c.drawCircle(hx,hy,24,P(INK,stroke=8))
        text(c,lb,wx,wy+(215 if wr is not None else 168),50,'#FFFFFF')
    c.restore()
def room(c,t,a='#FFC46B',b='#FF9A5B'):
    c.drawRect(skia.Rect.MakeWH(W,H),P('#000',shader=lg(0,0,0,1400,['#7C6BE0','#A99BF2'])));[c.drawRect(skia.Rect.MakeXYWH(i*180-40,0,90,1360),P('#FFFFFF',.07)) for i in range(7)]
    c.drawRect(skia.Rect.MakeXYWH(0,1360,W,600),P('#000',shader=lg(0,1360,0,1920,['#3B2F80','#261E58'])));c.drawRect(skia.Rect.MakeXYWH(0,1344,W,22),P('#E9E4FF'))
def sitter(c,x,y,s,t,scarf=SCARF,eye='wide',mouth='tiny',look=(.4,.5),flip=1,footpos=None,fm='evil',hl=(-80,90),hr=(70,100),brow=0,sweat=0):
    c.save();c.translate(x,y);c.scale(s*flip,s)
    # sofa chair
    rr(c,-190,-330,120,330,50,P(INK));rr(c,-178,-318,96,306,40,P('#F2617A'));rr(c,-190,-150,330,150,46,P(INK));rr(c,-178,-138,306,126,38,P('#F2617A'));rr(c,-178,-138,306,30,16,P('#FFFFFF',.25))
    hp=(-40,-150);sh=(-60,-345);fx,fy=footpos or (250,-210)
    limb(c,hp,(70,-165),(85,-16),30);limb(c,hp,ik(hp,(fx,fy),165,165,-1),(fx,fy),30);limb(c,hp,(-50,-250),sh,36)
    for h,k in((hl,1),(hr,-1)): a=(sh[0],sh[1]+18);b=(a[0]+h[0],a[1]+h[1]);limb(c,a,ik(a,b,92,92,k),b,26);c.drawCircle(*b,20,P(SKIN));c.drawCircle(*b,20,P(INK,stroke=8))
    c.drawCircle(-50,-440,100,P(SKIN));c.drawCircle(-50,-440,100,P(INK,stroke=10));w=math.sin(t*5)*8;c.drawPath(blob([(-112,-362),(-58,-340),(-4,-362),(0,-326),(-58,-302),(-116,-326)]),P(scarf));c.drawPath(poly([(-96,-334),(-166,-300+w),(-152,-262+w),(-76,-314)]),P(scarf));face(c,-50,-440,100,t=t,eye=eye,mouth=mouth,look=look,brow=brow,sweat=sweat)
    c.restore();return x+flip*s*fx,y+s*fy
def scene(c,t):
    if t<B[1]-.05: # the foot has a mind of its own
        room(c,t);z=1+.05*eo(t/2.2);c.save();c.translate(560,900);c.scale(z,z);c.translate(-560,-900)
        a=math.sin(t*5.2);fx,fy=(330+26*math.sin(t*7),-330+30*math.cos(t*7));px,py=sitter(c,250,1350,1.25,t,eye='wide',mouth='wobble' if t>.7 else 'o',look=(.8,.1),footpos=(fx,fy),hl=(-95,-60),hr=(105,-95),sweat=1)
        foot(c,735,850,1.42,rot=8+13*a,mood='evil',t=t,leg=420,look=(-.5*abs(math.cos(t*2)),.1));c.restore()
        for i in range(3): k=(t*1.3+i/3)%1;c.drawCircle(740,760,390+k*170,P('#FFFFFF',.5*(1-k),stroke=12))
        pill(c,'DO THIS WHILE YOU WATCH',300,HAND,1,62)
    elif t<B[3]-.05: # clockwise
        bg(c,'#1F7A8C','#123C5A',t);p=ph(t);ox,oy=orbit(t,92);arrowring(c,540,840,395,p,CW,1,44);foot(c,540+ox,880+oy,1.0,rot=math.cos(p)*7,mood='ok',t=t,look=(.5*math.cos(p),.5*math.sin(p)))
        pill(c,'RIGHT FOOT: CLOCKWISE',300,CW,seg(t,B[1],B[1]+.25))
        if t>B[2]: pill(c,'KEEP GOING',1310,'#FFFFFF',seg(t,B[2],B[2]+.2)*(1+.06*math.sin(t*12)),54)
    elif t<B[4]-.05: # the six
        bg(c,'#1F7A8C','#123C5A',t);u=t-T6;loop=(u/1.35)%1 if u>0 else 0;d=-1 if t>FLIP+.25 else 1;p=ph(t);ox,oy=orbit(t,58);conf=FLIP-.35<t
        hit=seg(t,FLIP,FLIP+.25);jx=math.sin(t*60)*12*(FLIP-.3<t<FLIP+.3)
        arrowring(c,540+jx,1130,262,p,CCW if d<0 else CW,d,32);foot(c,540+ox+jx,1150+oy,.66,rot=math.cos(p)*7+(math.sin(t*50)*8 if FLIP-.3<t<FLIP+.3 else 0),mood='hyp' if conf and d>0 else ('evil' if d<0 else 'ok'),t=t,leg=620)
        drawsix(c,520,600,.98,clamp(loop*1.12),t) if u>0 else drawsix(c,520,600,.98,.001,t)
        pill(c,'RIGHT HAND: DRAW A 6',265,HAND,seg(t,B[3]+.1,B[3]+.35))
    elif t<B[6]-.05: # look at it
        u=t-B[4];flash=seg(t,B[5],B[5]+.15);bg(c,'#B3264A' if flash else '#1F7A8C','#5E1238' if flash else '#123C5A',t);p=ph(t);ox,oy=orbit(t,92);z=1+.10*eo(seg(t,B[4],B[4]+.5))+.08*math.exp(-max(0,t-B[5])*6)*(t>B[5])
        c.save();c.translate(540,860);c.scale(z,z);c.translate(-540,-860);arrowring(c,540,840,395,p,CCW,-1,44);foot(c,540+ox,880+oy,1.0,rot=math.cos(p)*7,mood='evil',t=t,look=(.6*math.sin(t*3),0));c.restore()
        if flash: pill(c,'WRONG WAY!',300,'#FFFFFF',flash,84,CCW)
        else: pill(c,'LOOK DOWN',300,HAND,seg(u,0,.2),76)
    elif t<B[7]-.03: # one side, two jobs
        bg(c,'#3A2670','#1A1038',t);k=eo(seg(t,B[6],B[6]+.4));k1=seg(t,B[6]+1.55,B[6]+1.9);k2=seg(t,B[6]+2.35,B[6]+2.7);kk=smooth(seg(t,B[6]+1.2,B[6]+1.6));brain2(c,540,lerp(860,600,kk),lerp(.7,lerp(1.75,1.18,kk),k),t,left=.7+.3*math.sin(t*6))
        if k1: cable(c,(400,790),(250,1180),(360,960),(240,1000),HAND,t)
        if k2: cable(c,(450,800),(800,1160),(480,1000),(780,980),CW,t)
        if k1: z=back(k1);c.save();c.translate(235,1180);c.scale(z,z);hand(c,-60,-40,.62);c.restore()
        if k2: z=back(k2);foot(c,815,1240,.62*z,mood='ok',t=t,leg=330)
        pill(c,'LEFT SIDE OF YOUR BRAIN',230,'#FF8FB1',seg(t,B[6]+.3,B[6]+.55),60)
        if k1:text(c,'RIGHT HAND',290,1400,46);
        if k2:text(c,'RIGHT FOOT',810,1400,46)
    elif t<B[8]-.05: # fight of the wheels
        sn=E_[7]-.95;st=seg(t,B[7]+.5,sn);broke=t>sn;bg(c,'#3A2670' if not broke else '#7A1B3E','#1A1038',t);j=math.sin(t*55)*7*st*(not broke);a=-TAU*.9*(t-B[7]);b=-a if not broke else TAU*.9*(sn-B[7])-TAU*.9*(t-sn)
        c.save();c.translate(j,0);driver(c,540,760,1.55,t,'strain' if not broke else 'happy',a,b);c.restore()
        for wx,d,cl in((285,-1,HAND),(795,1 if not broke else -1,CW if not broke else CCW)):
            pp=(-1 if d<0 else 1)*t*5;arrowring(c,wx,930,222,pp,cl,d,24)
        pill(c,'OPPOSITE WAYS?' if not broke else 'NOPE. SAME WAY.',290,'#FFFFFF' if not broke else CCW,seg(t,B[7]+.2,B[7]+.4) if not broke else seg(t,sn,sn+.18),72)
    elif t<B[9]-.05: # left hand
        bg(c,'#17806A','#0E3B46',t);q=TAU*RATE*(t-B[8]);ox,oy=58*math.cos(q),58*math.sin(q);arrowring(c,540,1130,262,q,CW,1,32);foot(c,540+ox,1150+oy,.66,rot=math.cos(q)*7,mood='happy',t=t,leg=620);u=max(0,t-B[8]-.55);drawsix(c,560,600,.98,clamp(((u/1.35)%1)*1.12) or .001,t,left=True);pill(c,'LEFT HAND: DRAW A 6',265,'#57C7FF',seg(t,B[8]+.1,B[8]+.35))
    elif t<B[10]-.05: # two drivers
        bg(c,'#17806A','#0E3B46',t);brain2(c,540,540,1.12,t,left=.8,right=.8);a=-t*5
        k=back(seg(t,B[9]+.02,B[9]+.25));k2=back(seg(t,B[9]+.55,B[9]+.8))
        if k>0.01: driver(c,290,1010,.98*k,t,'happy',-a,None,lab=('FOOT',''))
        if k2>0.01: driver(c,790,1010,.98*k2,t,'happy',a,None,scarf='#FF8A3D',lab=('HAND',''))
        pill(c,'TWO SIDES, TWO DRIVERS',230,'#FFFFFF',seg(t,B[9]+.85,B[9]+1.1),58)
    else: # pass it on -> loop back to frame one
        u=t-B[10];room(c,t);k=smooth(seg(t,B[10]+1.15,DUR-.05));z=lerp(1,1.0,k)
        # presenter slides away while the friend's foot takes over the opening pose
        c.save();c.translate(lerp(0,-620,smooth(seg(t,B[10]+1.1,B[10]+1.8))),0);man(c,190,1400,1.45,hl=(-60,-120),hr=(120,-60+10*math.sin(t*14)),t=t,eye='happy',mouth='smile',lean=.05);c.restore()
        a=math.sin(t*5.2);X=lerp(640,250,k);S=lerp(.95,1.25,k);fx,fy=(330+26*math.sin(t*7),-330+30*math.cos(t*7));px,py=sitter(c,X,1350,S,t,scarf='#FF8A3D',eye='wide',mouth='o',look=(.8,.1),footpos=(lerp(230,fx,k),lerp(-250,fy,k)),hl=(-95,-60),hr=(105,-95),sweat=1)
        foot(c,lerp(900,735,k),lerp(1010,850,k),lerp(.62,1.42,k),rot=8+13*a,mood='evil',t=t,leg=420,look=(-.4,.1),sock=SOCK)
        pill(c,"THEY WON'T SEE IT COMING" ,300,HAND,seg(t,B[10]+.3,B[10]+.55),56)
    captions(c,t,WD,y=1510,key=('disobey','clockwise','six','direction','left','easier'))
def draw(c,t): scene(c,t)
def audio():
    def fx(b):
        put(b,sweep(220,620,.35,.05),0,.7);put(b,pop(300),.02,1);put(b,boom(.8,60),0,.5)
        for i in range(2): put(b,whoosh(.35,300,2500),.55+i*.75,.5)
        put(b,pop(520),B[1],.6)
        k=0
        while B[1]+k/RATE<FLIP: put(b,whoosh(.5,250,1800),B[1]+k/RATE,.35);put(b,tick(1500),B[1]+k/RATE,.5);k+=1
        put(b,pop(640),B[3]+.1,.6)
        for i in range(2): put(b,filt(noise(.9),1500,5000)*env(int(.9*SR),.1,.3),T6+i*1.35,.10)
        put(b,sweep(700,260,.45,.04),FLIP-.05,.8);put(b,thud(.3,110),FLIP+.22,.8)
        for i in range(3): put(b,whoosh(.5,250,1800),FLIP+.3+i/RATE,.35)
        put(b,whoosh(.4),B[4]-.2,.7);put(b,boom(1.1,55),B[5],1.1);put(b,honk(.3,300),B[5]+.02,.6)
        put(b,ding(660,.8),B[6],.35);put(b,pop(500),B[6]+1.6,.6);put(b,pop(620),B[6]+2.4,.6)
        t=B[7]+.3
        while t<E_[7]-.95: put(b,tick(900+500*seg(t,B[7],E_[7]-.95)),t,.6);t+=.16
        put(b,sweep(200,520,1.3,.02),E_[7]-2.25,.3);put(b,thud(.4,90),E_[7]-.95,1.3);put(b,sweep(900,300,.3),E_[7]-.95,.5)
        put(b,ding(880,.9),B[8]+.1,.45)
        for i in range(3): put(b,whoosh(.5,300,2000),B[8]+.3+i/RATE,.3)
        put(b,pop(540),B[9]+.02,.6);put(b,pop(700),B[9]+.55,.6);put(b,ding(1046,.7),B[9]+1.5,.35)
        put(b,pop(600),B[10]+.3,.5);put(b,whoosh(.6,200,2600),DUR-.65,1.)
    C=[[45,52,57,60],[41,48,53,57],[48,55,60,64],[43,50,55,59]];m=music(DUR,118,C,'pizz',3);g=np.ones(len(m));x=np.arange(len(m))/SR;g[(x>FLIP-.05)&(x<B[5])]=.12;k=int(.05*SR);m=m*np.convolve(g,np.ones(k)/k,'same')
    return mix(N,DUR,fx,m,.20)
if __name__=='__main__': cli(draw,N,DUR,audio)
