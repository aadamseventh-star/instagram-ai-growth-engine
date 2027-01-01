"""Video 1 - The silence before your toe hurts (stickman)."""
from gfx import *; import lib; from lib import *
N=1;TM=timing(N);WD=TM['words'];L=TM['lines'];DUR=27.0
B=[l[0] for l in L];E_=[l[1] for l in L]
HIT=.0; SCREAM=E_[6]+.35; RACE0=B[2]-.05; BRAIN1=B[3]+1.75; BACK=B[3]-.05
def room(c,t,dark=0):
    c.drawRect(skia.Rect.MakeWH(W,H),P('#000',shader=lg(0,0,0,1350,['#8ED3E8','#C9EEF2'])))
    for i in range(9): c.drawRect(skia.Rect.MakeXYWH(i*140-20,0,64,1330),P('#FFFFFF',.13))
    c.drawRect(skia.Rect.MakeXYWH(0,1330,W,600),P('#000',shader=lg(0,1330,0,1920,['#5B6EA8','#3C4A7E'])));c.drawRect(skia.Rect.MakeXYWH(0,1300,W,34),P('#F4FBFC'));c.drawRect(skia.Rect.MakeXYWH(0,1330,W,10),P(INK,.35))
    # window + picture
    rr(c,90,330,300,360,22,P('#F4FBFC'));rr(c,112,352,256,316,12,P('#000',shader=lg(0,352,0,668,['#2B3A78','#6C79C4'])));c.drawCircle(300,430,34,P('#FFF7D0'));[c.drawCircle(140+37*i%220,380+71*i%260,4,P('#FFFFFF',.8)) for i in range(9)];c.drawRect(skia.Rect.MakeXYWH(234,352,12,316),P('#F4FBFC'))
def table(c,x,y,s=1.,shake=0):
    c.save();c.translate(x+shake,y);c.scale(s,s)
    for lx in(-20,330): rr(c,lx,-430,60,430,14,P('#C4643B'));rr(c,lx,-430,60,430,14,P(INK,stroke=9));rr(c,lx+10,-410,12,380,6,P('#E58B58'))
    rr(c,-70,-480,520,64,20,P('#D9774A'));rr(c,-70,-480,520,64,20,P(INK,stroke=9));rr(c,-50,-468,470,12,6,P('#F2A273'))
    c.restore()
def burst(c,x,y,r,t,n=16,a=1.,cl='#FFD83D'):
    pts=[]
    for i in range(n*2): R=r*(1 if i%2==0 else .58)*(1+.08*math.sin(i*2.7+t*30));an=math.pi*i/n;pts.append((x+R*math.cos(an),y+R*math.sin(an)))
    c.drawPath(poly(pts),P(cl,a));c.drawPath(poly(pts),P(INK,a,stroke=12))
def closeup(c,t,k):
    """Giant foot slams into a table leg. k: impact 0..1 (1=max squash)."""
    c.drawRect(skia.Rect.MakeWH(W,H),P('#000',shader=lg(0,0,0,H,['#FF6B5E','#C2274F'])))
    c.save();c.translate(690,930)
    for i in range(26):
        a=i/26*6.283+.06;c.drawPath(poly([(0,0),(1700*math.cos(a),1700*math.sin(a)),(1700*math.cos(a+.12),1700*math.sin(a+.12))]),P('#FFFFFF',.13))
    c.restore()
    c.drawRect(skia.Rect.MakeXYWH(0,1250,W,700),P('#3C4A7E'));c.drawRect(skia.Rect.MakeXYWH(0,1250,W,16),P(INK))
    sh=math.sin(t*70)*16*k; 
    # table leg
    c.save();c.translate(sh*.6,0);p=poly([(770,-20),(1120,-20),(1120,1262),(810,1262)]);c.drawPath(p,P('#C4643B'));c.drawPath(poly([(800,-20),(850,-20),(870,1240),(838,1240)]),P('#EE9A68'));c.drawPath(p,P(INK,stroke=20));c.restore()
    burst(c,745+sh,1010,265+40*k,t);burst(c,745+sh,1010,165+30*k,t+1,cl='#FFFFFF')
    # foot (side view) + bent big toe
    d=-lerp(0,60,1-k)
    c.save();c.translate(d+sh*.25,0)
    leg=poly([(60,-40),(330,-40),(345,760),(90,820)])
    ft=blob([(40,820),(95,700),(330,660),(430,870),(585,985),(640,1060),(660,1180),(560,1256),(250,1258),(20,1256),(-30,1040)])
    for q,cl in((leg,SKIN),(ft,SKIN)): c.drawPath(q,P(INK,stroke=40)) 
    for q,cl in((leg,SKIN),(ft,SKIN)): c.drawPath(q,P(cl))
    c.drawPath(blob([(60,1120),(300,1190),(600,1180),(560,1250),(250,1254),(20,1250)]),P('#F2D3B4',.9))
    # toe crumpling upward, throbbing red
    a=-.75*k;c.save();c.translate(600,1130);c.rotate(math.degrees(a));tp=blob([(-50,-85),(70,-95),(165-45*k,-50),(170-45*k,45),(70,88),(-60,80)]);c.drawPath(tp,P(INK,stroke=40));c.drawPath(tp,P('#FF8D7A'));rr(c,70-20*k,-84,78-20*k,52,22,P('#FFE3DA'));c.restore()
    for i in range(3): an=-2.2+i*.34;r0=250+20*math.sin(t*40+i);line(c,[(600+r0*math.cos(an),1060+r0*math.sin(an)),(600+(r0+95)*math.cos(an),1060+(r0+95)*math.sin(an))],'#FFFFFF',20)
    c.restore()
# ---- race world: three stacked lanes (toe left, brain right)
LY=[330,790,1250];LEN=2600
def vehicle_x(i,t):
    u=t-RACE0
    if i==0: return 230+ei(seg(t,B[3]-.1,B[3]+1.55))*(LEN-230)
    if i==1: return 230+seg(t,B[4]-1.9,E_[4]+.35)*(LEN-230)
    base=230+max(0,t-RACE0-.5)*46; return base
def car(c,x,y,t,s=1.,v=1.,cl='#FF3D57'):
    c.save();c.translate(x,y+math.sin(t*40)*2*v);c.scale(s,s)
    if v>.3:
        for i in range(6): yy=-120+i*24;ln=(190+90*math.sin(i*3.1+t*30))*v;line(c,[(-190-ln,yy),(-200,yy)],'#FFFFFF',9,.65)
    b=blob([(-180,-20),(-170,-85),(-60,-95),(-20,-150),(80,-150),(120,-90),(205,-70),(215,-15),(150,-5),(-130,-5)]);c.drawPath(b,P(INK,stroke=18));c.drawPath(b,P(cl));c.drawPath(blob([(-28,-92),(0,-136),(72,-136),(96,-92)]),P('#BFF1FF'));rr(c,-165,-62,365,13,6,P('#FFFFFF',.9))
    for wx in(-98,122): c.drawCircle(wx,-4,38,P(INK));c.drawCircle(wx,-4,17,P('#DDE3F5'));line(c,[(wx+14*math.cos(t*50),-4+14*math.sin(t*50)),(wx-14*math.cos(t*50),-4-14*math.sin(t*50))],INK,5)
    c.restore()
def scooter(c,x,y,t,s=1.):
    c.save();c.translate(x,y+abs(math.sin(t*19))*-7);c.scale(s,s)
    for i in range(3): k=(t*2.2+i/3)%1;c.drawCircle(-120-k*120,-25-k*40,14+k*26,P('#FFFFFF',.5*(1-k)))
    b=blob([(-120,-40),(-110,-92),(-10,-92),(0,-45),(60,-45),(75,-140),(105,-140),(118,-20),(40,-8),(-90,-8)]);c.drawPath(b,P(INK,stroke=18));c.drawPath(b,P('#FFB020'));line(c,[(88,-140),(70,-178),(36,-176)],INK,15)
    for wx in(-82,104): c.drawCircle(wx,-2,32,P(INK));c.drawCircle(wx,-2,13,P('#DDE3F5'))
    # spiky rider = sharp pain
    pts=[]
    for i in range(18): R=(78 if i%2==0 else 48);a=i/18*6.283+t*.6;pts.append((-45+R*math.cos(a),-165+R*math.sin(a)))
    c.drawPath(poly(pts),P('#FFE14A'));c.drawPath(poly(pts),P(INK,stroke=10));face(c,-45,-165,46,eye='open',brow=1,mouth='flat',t=t);limb(c,(-20,-135),(10,-130),(40,-172),12,'#FFE14A');c.restore()
def ache(c,x,y,t,s=1.,walk=1.,mood='calm'):
    c.save();c.translate(x,y);c.scale(s,s);ph=t*3.2*walk
    for k in(0,1):
        a=ph+k*math.pi;fx=-10+math.sin(a)*48+(-28 if k else 28);fy=-max(0,math.cos(a))*26;limb(c,(-20+k*36,-70),(0+k*26,-35+fy*.3),(fx,fy-8),22,'#8E5BD6');c.drawOval(skia.Rect.MakeXYWH(fx-20,fy-22,58,28),P(INK))
    bob=abs(math.sin(ph))*-9;w=math.sin(ph)*5
    b=blob([(-125,-95+bob),(-130+w,-215+bob),(-70,-300+bob),(60,-300+bob),(128+w,-210+bob),(122,-90+bob),(60,-55+bob),(-60,-55+bob)]);c.drawPath(b,P(INK,stroke=20));c.drawPath(b,P('#000',shader=lg(0,-300,0,-50,['#B184F5','#7B45C9'])))
    c.drawPath(blob([(-95,-215+bob),(-62,-270+bob),(-20,-280+bob),(-55,-235+bob)]),P('#FFFFFF',.35))
    face(c,18,-205+bob,78,look=(.35,0),eye='open' if mood!='mad' else 'open',brow=1.1 if mood=='mad' else -.2,mouth={'calm':'smile','mad':'flat','evil':'smile'}[mood],t=t)
    # suitcase
    hx,hy=128,-95+bob+w;limb(c,(95,-165+bob),(135,-135+bob),(hx+10,hy),18,'#8E5BD6');rr(c,hx-62,hy+8,145,92,14,P('#E0544E'));rr(c,hx-62,hy+8,145,92,14,P(INK,stroke=10));text(c,'ACHE',hx+10,hy+67,38,sw=0)
    c.restore()
def toe_icon(c,x,y,t): 
    k=1+.08*math.sin(t*9);c.save();c.translate(x,y);c.scale(k,k);p=blob([(-90,60),(-90,-20),(-30,-75),(45,-70),(80,-15),(75,55)]);c.drawPath(p,P(INK,stroke=18));c.drawPath(p,P('#FF8D7A'));rr(c,-5,-62,66,46,20,P('#FFE3DA'));c.restore()
def brain_icon(c,x,y,s=1.,face_=None,t=0):
    c.save();c.translate(x,y);c.scale(s,s);pts=[(-120,30),(-135,-40),(-85,-95),(-20,-115),(55,-105),(115,-60),(130,10),(90,70),(10,80),(-70,80)];c.drawPath(blob(pts),P(INK,stroke=22));c.drawPath(blob(pts),P('#FF8FB1'))
    for q in([(-90,-30),(-50,-60),(-20,-30),(-55,-5)],[(10,-80),(50,-60),(40,-25),(80,-10)],[(-40,30),(0,10),(40,35),(85,20)]):
        p=skia.Path();p.moveTo(*q[0]);p.cubicTo(*q[1],*q[2],*q[3]);c.drawPath(p,P('#D95F87',stroke=11))
    if face_: face(c,0,0,90,t=t,**face_)
    c.restore()
def lane(c,y,cl,t,h=440):
    c.drawRect(skia.Rect.MakeXYWH(-400,y-h/2,LEN+1400,h),P('#000',shader=lg(0,y-h/2,0,y+h/2,['#2A1C52','#3A2670'])));c.drawRect(skia.Rect.MakeXYWH(-400,y+70,LEN+1400,76),P(cl,.9));c.drawRect(skia.Rect.MakeXYWH(-400,y+70,LEN+1400,8),P('#FFFFFF',.5))
    for i in range(36): rr(c,-380+i*110,y+103,56,9,4,P('#FFFFFF',.75))
    for i in range(24): x=-300+i*170+37*(i%3);c.drawCircle(x,y-95+30*math.sin(i*1.9),10+6*(i%3),P('#FF8FB1',.22))
def race(c,t,cam,only=None):
    cx,cy,z=cam;c.drawRect(skia.Rect.MakeWH(W,H),P('#1A1038'));c.save();c.translate(W/2,H*.45);c.scale(z,z);c.translate(-cx,-cy)
    for q in(-590,-130,1710,2170): lane(c,q,'#4A3A86',t)
    for i,y in enumerate(LY): lane(c,y,['#FF3D57','#FFB020','#8E5BD6'][i],t);toe_icon(c,40,y+30,t+i);brain_icon(c,LEN+210,y-10,1.,dict(look=(-1,0),eye='wide',mouth='tiny'),t)
    car(c,vehicle_x(0,t),LY[0]+100,t,1.2,clamp((t-B[3])*2));scooter(c,vehicle_x(1,t),LY[1]+103,t,1.25);ache(c,vehicle_x(2,t),LY[2]+112,t,1.02)
    c.restore()
def tag(c,s,sub,y,cl,k):
    if k<=0:return
    c.save();c.translate(W/2,y);z=back(clamp(k));c.scale(z,z);w=max(font(70).measureText(s),font(52).measureText(sub))+90;rr(c,-w/2,-78,w,176,34,P(cl));rr(c,-w/2,-78,w,176,34,P(INK,stroke=12));text(c,s,0,0,70,sw=0);text(c,sub,0,66,52,INK,sw=0);c.restore()
def control(c,t,alarm,mood,msg,mcol,glow=0):
    """Inside the brain: operator at the desk."""
    c.drawRect(skia.Rect.MakeWH(W,H),P('#000',shader=rg(540,760,1200,['#7A3A78','#2A1440'])))
    for i in range(7): p=skia.Path();p.moveTo(-50,120+i*190);p.cubicTo(300,40+i*190+40*math.sin(i),700,240+i*190,1130,110+i*190);c.drawPath(p,P('#FF8FB1',.16,stroke=46))
    if alarm: c.drawRect(skia.Rect.MakeWH(W,H),P('#FF2D4A',.16*alarm*(.6+.4*math.sin(t*6))))
    rr(c,130,330,820,430,40,P(INK));rr(c,158,358,764,374,26,P('#0B2A3D'));
    for i in range(12): c.drawRect(skia.Rect.MakeXYWH(158,366+i*31,764,3),P('#FFFFFF',.05))
    return
def operator(c,t,y=1150,**f):
    brain_icon(c,540,y,1.75,f,t)
    rr(c,90,y+130,900,420,46,P('#3E4B8C'));rr(c,90,y+130,900,420,46,P(INK,stroke=16));rr(c,90,y+130,900,46,24,P('#6678C9'))
    for i in range(7): c.drawCircle(190+i*117,y+250,26,P(['#FF3D57','#FFB020','#36D399','#57C7FF'][i%4],.55+.45*(math.sin(t*5+i*2)>0)));c.drawCircle(190+i*117,y+250,26,P(INK,stroke=8))
def scene(c,t):
    hide=[]
    if t<E_[0]+.12 : # impact
        k=eo(seg(t,-.12,.05))*(1-.15*seg(t,.3,1.));z=1+.09*eo(seg(t,0,.9));c.save();c.translate(700,1000);c.scale(z,z);c.translate(-700,-1000);s=math.exp(-t*7)*26;c.translate(s*math.sin(t*90),s*math.cos(t*77));closeup(c,t,k);c.restore()
    elif t<RACE0: # frozen man
        u=t-E_[0]-.12;room(c,t);z=1+.10*u/3;c.save();c.translate(480,900);c.scale(z,z);c.translate(-480,-900);table(c,660,1420)
        blink=.0;man(c,440,1420,1.55,hl=(-70,35),hr=(85,30),fl=(-58,0),fr=(112,0),t=0,eye='wide',mouth='tiny',look=(0,0) if t<B[1]+1.2 else (.5,.8),sweat=seg(t,B[1]+1.,B[1]+1.5),head=(0,0));c.restore()
        # stopwatch counting the silence
        k=back(seg(t,B[1]+.1,B[1]+.4));c.save();c.translate(800,510);c.scale(max(.001,k),max(.001,k));c.drawCircle(0,0,140,P('#FFFFFF'));c.drawCircle(0,0,140,P(INK,stroke=18));rr(c,-24,-186,48,40,10,P(INK));a=seg(t,B[1]+.2,RACE0)*6.283;pp=skia.Path();pp.moveTo(0,0);pp.arcTo(skia.Rect.MakeLTRB(-116,-116,116,116),-90,min(359.9,math.degrees(a)),False);pp.close();c.drawPath(pp,P('#FF3D57',.35));line(c,[(0,0),(100*math.sin(a),-100*math.cos(a))],'#FF3D57',16);c.drawCircle(0,0,16,P(INK));c.restore()
        k2=eo(seg(t,B[1]+.35,B[1]+.6));text(c,'WHY DOES IT',540,205,84*max(k2,.01),sw=.2);text(c,"GO SILENT FIRST?",540,296,84*max(k2,.01),'#FFD83D',sw=.2)
    elif t<BRAIN1:
        full=(1060,810,.44);cam=keys(t,[(RACE0,(330,850,1.2)),(RACE0+.55,(400,870,1.04)),(B[3]-.35,(450,870,1.02)),(B[3]+.05,(vehicle_x(0,B[3]),390,1.25))]);
        if t>B[3]+.05: cam=(vehicle_x(0,t)+lerp(0,120,seg(t,B[3],B[3]+1.5)),390,1.25)
        race(c,t,cam);k=seg(t,B[3]+.15,B[3]+.4)
        if t<B[3]: 
            pass
        tag(c,'TOUCH','about 200 km/h',300,'#FF3D57',k)
    elif t<B[4]-.05:
        a=seg(t,BRAIN1,BRAIN1+.1);control(c,t,0,0,'','');text(c,'TOUCH RECEIVED',540,500,76,'#36D399',sw=0);text(c,'we hit something',540,610,62,'#FFFFFF',sw=0);operator(c,t,look=(0,-.6),eye='open',mouth='o',brow=-.6)
    elif t<E_[4]+.02:
        x=vehicle_x(1,t);race(c,t,(x+60,790,1.2));tag(c,'SHARP PAIN','about 50 km/h',300,'#FFB020',seg(t,B[4]+.1,B[4]+.35))
    elif t<B[5]-.03: # ow
        room(c,t);table(c,660,1420);c.save();z=1.25;c.translate(440,900);c.scale(z,z);c.translate(-440,-900);man(c,440,1420,1.55,hl=(-60,50),hr=(78,45),fl=(-58,0),fr=(112,0),t=0,eye='open',mouth='o',look=(.5,.8),brow=-.9,sweat=.6);c.restore()
        k=back(seg(t,E_[4]+.05,E_[4]+.2));c.save();c.translate(800,420);c.scale(max(k,.01),max(k,.01));c.rotate(8);text(c,'ow.',0,0,170,'#FFD83D',sw=.2);c.restore()
    elif t<B[6]-.03:
        x=vehicle_x(2,t);race(c,t,(x+40,1190,keys(t,[(B[5],1.15),(B[6],1.45)])));tag(c,'DEEP ACHE','walking pace',300,'#8E5BD6',seg(t,B[5]+.25,B[5]+.5))
    elif t<SCREAM-.55:
        # operator watches the ache approach on the monitor
        control(c,t,seg(t,B[6],E_[6]),0,'','');k=seg(t,B[6],SCREAM-.5);c.save();c.clipRect(skia.Rect.MakeXYWH(158,358,764,374));c.drawRect(skia.Rect.MakeXYWH(158,358,764,374),P('#2A1C52'));c.drawRect(skia.Rect.MakeXYWH(158,640,764,92),P('#8E5BD6'));ache(c,540,690,t,lerp(.32,1.12,k**1.3),mood='evil' if k>.7 else 'calm');c.restore()
        text(c,'TOE CAM',190,410,34,'#36D399',sw=0,align=0);c.drawCircle(880,398,13,P('#FF3D57',1 if math.sin(t*8)>0 else .2))
        sh=math.sin(t*45)*5*k;c.save();c.translate(sh,0);operator(c,t,eye='wide',mouth='wobble',look=(0,-.8),sweat=1,brow=-1);c.restore()
    elif t<SCREAM:
        # ache pulls the lever
        control(c,t,1,0,'','');rr(c,90,1280,900,420,46,P('#3E4B8C'));rr(c,90,1280,900,420,46,P(INK,stroke=16));text(c,'PAIN',540,590,190,'#FF3D57',sw=0);k=ei(seg(t,SCREAM-.34,SCREAM-.08));an=lerp(-.75,.75,k);lx,ly=650+300*math.sin(an),1290-300*math.cos(an);line(c,[(650,1290),(lx,ly)],INK,44);line(c,[(650,1290),(lx,ly)],'#DDE3F5',24);c.drawCircle(lx,ly,48,P('#FF3D57'));c.drawCircle(lx,ly,48,P(INK,stroke=12));ache(c,300,1290,t,1.35,walk=0,mood='evil');limb(c,(430,1060),((430+lx)/2,1120),(lx-20,ly+20),30,'#8E5BD6')
    elif t<B[7]-.03:
        u=t-SCREAM;c.drawRect(skia.Rect.MakeWH(W,H),P('#FF3D57'));c.save();c.translate(540,760);c.rotate(t*60)
        for i in range(18): a=i/18*6.283;c.drawPath(poly([(0,0),(1900*math.cos(a),1900*math.sin(a)),(1900*math.cos(a+.17),1900*math.sin(a+.17))]),P('#FFD83D',.55))
        c.restore();s=14*math.exp(-u*1.2);c.save();c.translate(s*math.sin(t*80),s*math.cos(t*67));hop=abs(math.sin(u*9))*120;table(c,760,1500,.9,shake=0)
        man(c,440,1500-hop,1.75,hip=-20,lean=-.12,hl=(85,165),hr=(135,150),fl=(-20,0),fr=(118,-150),t=t,eye='shut',mouth='scream',head=(math.sin(t*40)*6,0),brow=0,bl=1,br=-1);c.restore()
        z=eo(seg(u,0,.18));st='AAAAAAAAH';f=150
        for i,ch in enumerate(st): text(c,ch,110+i*108,360+math.sin(t*26+i*.9)*30,f*z+1,'#FFFFFF',sw=.2)
    elif t<B[8]-.02: # rub
        room(c,t);c.save();c.translate(0,0);man(c,470,1420,1.75,hip=-40,lean=.28,crouch=95,hl=(125+math.sin(t*26)*26,225),hr=(150+math.sin(t*26)*26,215),fl=(-95,0),fr=(110,-18),t=t,eye='happy',mouth='wobble',head=(20,26),bl=1,br=1);c.restore()
        for i in range(3): k=(t*3+i/3)%1;c.drawCircle(700,1390,40+k*110,P('#FFD83D',1-k,stroke=12))
    elif t<B[9]-.05: # traffic jam
        u=t-B[8];c.drawRect(skia.Rect.MakeWH(W,H),P('#1A1038'));cols=['#FF3D57','#36D399','#57C7FF','#FFB020','#FF7AC6']
        for r in range(7):
            y=-65+r*275;lane(c,y,'#3E4B8C',t,272)
            stop=seg(t,B[8]+2.0,B[8]+2.5)
            for i in range(4):
                x=-900+i*360+(r%2)*130+eo(seg(u,0.05*r,1.5+.1*r))*1150+ (0)
                if r==5 and i==1: continue
                car(c,x,y+100,t,.82,(1-seg(u,1.1,1.6)),cols[(i+r)%5])
        ax=-900+1*360+0+eo(seg(u,.2,1.9))*1150;ache(c,ax,1412,t,.86,walk=0 if u>2.1 else 1.5,mood='mad')
        if u>2.2:
            for i in range(3): k=clamp((u-2.2)*2-i*.3);text(c,'!' ,ax-60+i*70,1060-10*math.sin(t*9+i),110*eo(k)+1,'#FF3D57')
    else: # safe... until next time
        u=t-B[9];zoom=keys(t,[(B[9],1.),(DUR-.75,1.06),(DUR-.1,2.2)],ease=ei);c.save();c.translate(760,1380);c.scale(zoom,zoom);c.translate(-760,-1380);room(c,t);stepk=smooth(seg(t,B[9]+1.0,DUR-.02));table(c,760,1420)
        man(c,lerp(300,500,stepk),1420,1.55,lean=lerp(-.05,.1,stepk),hl=(-90,20) if stepk<.1 else (-100,-20),hr=(100,15),fl=(-60,0),fr=(lerp(60,176,stepk),-abs(math.sin(stepk*3.14))*60),t=t,eye='happy' if t<DUR-.45 else 'happy',mouth='smile');c.restore()
    captions(c,t,WD,y=1510,key=('silence','walks','traffic'))
def draw(c,t): scene(c,t)
def audio():
    def fx(b):
        put(b,thud(.6,80),0,1.5);put(b,boom(1.1,52),0,.9);put(b,tick(900),0,.7)
        for i in range(6): put(b,tick(2100 if i%2 else 1700),B[1]+.25+i*.42,.55)
        put(b,whoosh(.5),RACE0-.25,.8);[put(b,pop(420+i*130),RACE0+.35+i*.16,.5) for i in range(3)]
        put(b,engine(1.7,70,330),B[3]-.1,.5);put(b,whoosh(.5,500,6000),B[3]+1.3,1.);put(b,ding(1046,.8),BRAIN1+.05,.5)
        put(b,putt(1.55),B[4]-.05,.5);put(b,sweep(700,420,.25),E_[4]+.05,.5)
        t=B[5];i=0
        while t<SCREAM-.5: put(b,step(i),t,.55+.9*seg(t,B[6],SCREAM));t+=.49;i+=1
        t=B[6]
        while t<SCREAM-.5: put(b,heart(),t,.8);t+=.75
        put(b,sweep(180,520,1.2,.02),SCREAM-1.5,.35);put(b,thud(.3,140),SCREAM-.08,1.2)
        put(b,boom(1.3,60),SCREAM,1.2);put(b,sweep(480,980,1.25,.05)+.5*sweep(484,1010,1.25,.09),SCREAM,.55)
        for i in range(3): put(b,thud(.2,120),SCREAM+.35*(i+1),.5)
        for i in range(8): put(b,filt(noise(.09),900,4000)*env(int(.09*SR),.02,.05),B[7]+i*.11,.35)
        for i in range(5): put(b,engine(.7,90,260),B[8]+i*.18,.25)
        for i,(q,f) in enumerate([(1.9,392),(2.15,440),(2.5,392),(2.8,349),(3.1,440),(3.3,392)]): put(b,honk(.2,f),B[8]+q,.55)
        put(b,whoosh(.55,200,2500),DUR-.5,1.1)
    C=[[48,52,55,60],[45,48,52,57],[41,45,48,53],[43,47,50,55]];m=music(DUR,112,C,'pizz')
    # drop the music out for the freeze and for the dread before the scream
    g=np.ones(len(m));x=np.arange(len(m))/SR;g[(x>0)&(x<RACE0)]=.0;g[(x>E_[6]-.2)&(x<B[8])]=.0;k=int(.05*SR);m=m*np.convolve(g,np.ones(k)/k,'same')
    return mix(N,DUR,fx,m,.20)
if __name__=='__main__': cli(draw,N,DUR,audio)
