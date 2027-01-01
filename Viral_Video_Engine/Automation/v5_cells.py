"""Video 5 - your mother may still be carrying you (glowing silhouettes, 2D)."""
from gfx import *; import lib; from lib import *
N=5;TM=timing(N);WD=TM['words'];L=TM['lines'];DUR=32.7
B=[l[0] for l in L];E_=[l[1] for l in L]
DK='#1A1242';TEAL='#4DF3E0';ROSE='#FF8FA8';TAU=6.28318
def wt(s,li): return next(w[1] for w in WD if w[3]==li and w[0].strip('.,?!').lower()==s)
def h(i,k=0): return (math.sin(i*127.1+k*311.7)*43758.5453)%1
def cr(pts,closed=True):
    n=len(pts);p=skia.Path();p.moveTo(*pts[0])
    for i in range(n if closed else n-1):
        a,b,d,e=pts[i-1] if closed or i else pts[0],pts[i],pts[(i+1)%n],pts[(i+2)%n] if closed or i+2<n else pts[-1]
        p.cubicTo(b[0]+(d[0]-a[0])/6,b[1]+(d[1]-a[1])/6,d[0]-(e[0]-b[0])/6,d[1]-(e[1]-b[1])/6,*d)
    if closed: p.close()
    return p
def bg(c,t,a='#C7B6FF',b='#5B47A8',m=None):
    c.drawRect(skia.Rect.MakeWH(W,H),P('#000',shader=rg(540,760,1350,[a,b] if not m else [a,m,b])))
    for i in range(34): x=h(i)*1180-50+18*math.sin(t*.4+i);y=(h(i,1)*2050-t*(14+20*h(i,2)))%2050-60;r=8+34*h(i,3);c.drawCircle(x,y,r,P('#FFFFFF',.05+.06*h(i,4),blur=r*.25))
def cell(c,x,y,r,a=1.,t=0,i=0):
    if a<=0 or r<=0:return
    q=1+.12*math.sin(t*3+i*1.7);c.drawCircle(x,y,r*2.7*q,P(TEAL,.42*a,blur=r*1.3));c.drawCircle(x,y,r,P(TEAL,a));c.drawCircle(x-r*.15,y-r*.15,r*.48,P('#FFFFFF',.95*a))
def woman(belly=0.,age=0.,bre=0.):
    b=belly;y0=0
    return cr([(20,-480),(85,-448),(110,-392),(106,-358),(145,-318),(121,-299),(133,-283),(118,-270),(127,-254),(108,-238),(112,-208),(74,-186),(36,-176),(34,-118),(78,-62),(140+bre,40),(132+bre,128),(118+b*60,190),(128+b*205,330),(120+b*190,450),(120+b*40,580),(150,1500),(-180,1500),(-165,520),(-130,260),(-168,110),(-172,0),(-128,-76),(-66,-120),(-64,-182),(-112,-250),(-128,-350),(-90,-440)])
def mum(c,t,belly=0.,hair='#0F0A2C',body=None,rim=.9,grey=0,glow=0):
    br=3*math.sin(t*1.6);p=woman(belly,bre=br)
    c.drawPath(p,P('#FFFFFF',.35*rim,blur=26));c.drawCircle(-118,-432,62,P('#FFFFFF',.3*rim,blur=20))
    c.drawCircle(-118,-432,60,P(hair));c.drawPath(p,P('#000',shader=lg(0,-480,0,800,['#35246F','#1A1242'] if not body else body)))
    hp=cr([(22,-486),(92,-448),(70,-415),(10,-395),(-22,-330),(-46,-262),(-100,-226),(-132,-270),(-136,-360),(-92,-448)]);c.drawPath(hp,P(hair))
    c.drawPath(p,P('#E9DFFF',.55*rim,stroke=5));
    for k in range(3): line(c,[(-88+k*26,-438+k*3),(-120+k*10,-350+k*18),(-110+k*18,-270+k*12)],'#FFFFFF',4,.10+.25*grey)
    line(c,[(72,-368),(98,-362)],'#0F0A2C',7);
def fetus(c,x,y,s,t,cl=TEAL,a=1.):
    c.save();c.translate(x,y);c.scale(s,s);c.rotate(4*math.sin(t*1.4))
    body=cr([(-40,-62),(30,-50),(74,0),(70,62),(20,104),(-44,96),(-78,60),(-40,42),(-10,30),(-22,-4),(-62,-14)])
    for bl,aa in((26,.55),(0,1)): 
        pt=lambda:P(cl,aa*a,blur=bl) if bl else P('#D8FFF8',a)
        c.drawPath(body,pt());c.drawCircle(-34,-78,56,pt())
    limb2=[(28,-10),(-10,8),(-52,-22)];line(c,limb2,'#8FE9DC',20,a);line(c,[(54,64),(-6,70),(-50,30)],'#8FE9DC',24,a);c.drawCircle(-66,-74,4,P('#2A9F92',a));c.restore()
def child(c,x,y,s,t,a=1.,glow=1.):
    """small child sitting, hugging knees"""
    c.save();c.translate(x,y);c.scale(s,s)
    b=cr([(-46,-52),(6,-60),(30,-20),(64,-46),(86,-18),(70,58),(92,66),(88,80),(28,80),(-56,80),(-70,20)])
    for bl,aa in((34,.75*glow),(0,1)):
        pt=lambda:P(TEAL,aa*a,blur=bl) if bl else P('#DFFFFA',a)
        c.drawPath(b,pt());c.drawCircle(6,-104+2*math.sin(t*1.6),54,pt())
    line(c,[(-24,-26),(18,18),(66,10)],'#8FE9DC',20,a);c.drawCircle(30,-104,5,P('#1E7F76',a));p=skia.Path();p.addArc(skia.Rect.MakeXYWH(22,-96,26,18),30,110);c.drawPath(p,P('#1E7F76',a,stroke=5));c.drawPath(cr([(-44,-128),(-10,-162),(40,-152),(54,-122),(20,-134),(-20,-120)]),P('#7FE0D3',a));c.restore()
def person(c,x,y,s,ph=0.,kind='adult',cl=DK,carry=None,arm=None,glow=0,face_r=1,still=False,hair=None):
    """walking silhouette, feet on (x,y)"""
    K=dict(baby=(.34,1.9),toddler=(.48,1.55),kid=(.68,1.25),teen=(.88,1.05),adult=(1.,.95),mum=(.95,.97))[kind];k,hd=K
    c.save();c.translate(x,y);c.scale(s*k*face_r,s*k);sw=0 if still else .55;hip=(0,-250);bob=0 if still else -abs(math.sin(ph))*8;c.translate(0,bob)
    for o in(0,math.pi):
        a=math.sin(ph+o)*sw;kn=(hip[0]+math.sin(a)*125,hip[1]+math.cos(a)*125);b=a-max(0,math.sin(ph+o+1.9))*.8*(0 if still else 1);f=(kn[0]+math.sin(b)*125,kn[1]+math.cos(b)*125);off=(-16 if o==0 else 16) if still else 0
        if kind=='mum': continue
        line(c,[(hip[0]+off*.6,hip[1]),(kn[0]+off,kn[1]),(f[0]+off,f[1])],cl,46);line(c,[(f[0]+off-6,f[1]+8),(f[0]+off+28,f[1]+10)],cl,30)
    if kind=='mum':
        c.drawPath(cr([(-50,-420),(50,-420),(62,-260),(105,-90),(-105,-90),(-62,-260)]),P(cl));[line(c,[(q,-100),(q,-4),(q+22,0)],cl,30) for q in(-26,26)]
    c.drawPath(cr([(-58,-470),(0,-486),(58,-470),(52,-350),(46,-225),(-46,-225),(-52,-350)]),P(cl))
    c.drawRect(skia.Rect.MakeXYWH(-17,-520,34,50),P(cl));R=62*hd;c.drawCircle(6,-500-R*.78,R,P(cl))
    if kind=='mum': c.drawCircle(-R*.9,-500-R*1.25,R*.5,P(cl))
    sh=(0,-445)
    for o in(0,math.pi):
        if arm and o==0: q=arm
        else: a=-math.sin(ph+o)*sw*1.1;q=(sh[0]+math.sin(a)*(170),sh[1]+math.cos(a)*170)
        m=((sh[0]+q[0])/2-10,(sh[1]+q[1])/2+8);line(c,[(sh[0]+(-44 if o else 44)*(1 if still else .3),sh[1]),m,q],cl,34)
        if carry and o: rr(c,q[0]-52,q[1]+14,104,120,16,P(carry));rr(c,q[0]-16,q[1]-4,32,26,8,P(carry))
    c.restore()
def heart(c,x,y,s,t,cl='#E8475C',a=1.):
    """anatomical-style heart"""
    q=1+.05*max(0,math.sin(t*7))**3;c.save();c.translate(x,y);c.scale(s*q,s*q)
    for p,w,cc in(([(-18,-96),(-30,-170),(8,-196),(60,-172),(66,-128)],46,'#F2788A'),([(-62,-86),(-74,-160)],32,'#7C8BFF'),([(34,-92),(70,-118),(112,-116)],30,'#7C8BFF')): line(c,p,DK,w+14,a);line(c,p,cc,w,a)
    b=cr([(-20,-104),(52,-96),(104,-40),(96,40),(44,112),(8,146),(-52,104),(-98,40),(-104,-36),(-72,-92)]);c.drawPath(b,P(DK,a,stroke=16));c.drawPath(b,P('#000',shader=lg(-90,-100,90,140,['#FF7C8C','#B92848']),a=a))
    for v in([(20,-88),(10,-20),(30,50),(18,110)],[(10,-20),(-40,20),(-58,62)],[(26,30),(62,40),(76,12)]): line(c,v,'#FFC0C8',7,.7*a)
    c.restore()
def brain(c,x,y,s,a=1.):
    c.save();c.translate(x,y);c.scale(s,s);p=cr([(-118,20),(-122,-50),(-70,-104),(10,-116),(84,-92),(122,-34),(112,30),(60,52),(20,74),(-20,64),(-70,66)]);c.drawPath(p,P(DK,a,stroke=16));c.drawPath(p,P('#F59AB5',a))
    for v in([(-90,-30),(-50,-62),(-20,-30),(-52,2)],[(0,-90),(30,-50),(4,-20)],[(50,-76),(70,-36),(36,-6),(70,18)],[(-30,20),(6,36),(40,22)]): c.drawPath(cr(v,False),P('#D0628A',a,stroke=10))
    c.restore()
def lab(c,s,x,y,sz=56,cl='#FFFFFF',k=1.):
    if k<=0:return
    z=back(clamp(k));c.save();c.translate(x,y);c.scale(z,z);text(c,s,0,0,sz,cl,stroke=DK,sw=.2);c.restore()
def inside(c,t,n,f,a=1.,r=(7,15)):
    for i in range(n):
        x,y=f(i);cell(c,x,y,r[0]+(r[1]-r[0])*h(i,7),a,t,i)
def scene(c,t):
    if t<B[1]-.1: # the child inside her chest
        bg(c,t);z=lerp(1.32,1.5,eo(seg(t,0,2)));c.save();c.translate(560,900);c.scale(z,z);mum(c,t);p=woman();c.save();c.clipPath(p,True);c.drawCircle(0,100,210,P(TEAL,.30+.06*math.sin(t*3),blur=50));c.restore()
        child(c,-18,120,.92,t);inside(c,t,12,lambda i:(-18+125*math.cos(i*.7+t*.5)*(.6+.4*h(i)),100+230*math.sin(i*.9+t*.4)*(.5+.5*h(i,1))),.9,(4,8));c.restore()
    elif t<B[2]-.1: # cells cross over
        u=t-B[1];bg(c,t,'#FFC3CF','#7A4A9C');z=lerp(1.15,1.3,smooth(u/3));c.save();c.translate(430,820);c.scale(z,z);mum(c,t,1.);c.drawCircle(150,335,165,P('#FF8FA8',.55,blur=14));c.drawCircle(150,335,150,P('#FFB9C6',.55));cord=cr([(110,380),(60,420),(20,350),(-40,300)],False);c.drawPath(cord,P('#FFD9E0',stroke=14));fetus(c,160,335,1.05,t)
        for i in range(46):
            s0=.25+i*.055;q=seg(u,s0,s0+1.5)
            if q<=0: continue
            pts=[(110,380),(20,350),(-50,250),(-40+150*(h(i)-.5),40-330*h(i,1))];v=1-q;q2=smooth(q);v=1-q2;pos=[v**3*pts[0][k]+3*v*v*q2*pts[1][k]+3*v*q2*q2*pts[2][k]+q2**3*pts[3][k] for k in(0,1)];cell(c,pos[0]+6*math.sin(t*2+i),pos[1],6+5*h(i,3),min(1,q*6),t,i)
        c.restore();lab(c,'YOUR CELLS',735,520,62,TEAL,seg(t,B[1]+1.0,B[1]+1.25))
    elif t<B[3]-.1: # you left
        u=t-B[2];bg(c,t,'#C7B6FF','#5B47A8');c.drawRect(skia.Rect.MakeXYWH(0,1330,W,600),P('#3A2B82'));lv=wt('you',2) if 0 else B[2]+.85;x0=250;person(c,x0,1335,1.45,0,'mum',still=True,arm=(150,-330) if t<lv+.2 else (165,-420))
        # baby grows while walking away
        k=seg(t,B[2]+.35,B[3]);kind=['baby','toddler','kid','teen','adult'][min(4,int(k*5))];x=lerp(430,1010,k);person(c,x,1335,1.35,t*9,kind,cl='#123F5C');c.drawCircle(x,1335-420,10,P(TEAL,0))
    elif t<B[4]-.15: # some stayed
        u=t-B[3];bg(c,t,'#8F7BE0','#2A1C66');z=lerp(1.35,1.2,eo(u/1.2));c.save();c.translate(540,850);c.scale(z,z);mum(c,t);k=eo(seg(u,.15,.7));inside(c,t,30,lambda i:(-20+(h(i)-.5)*190+6*math.sin(t+i),-40+(h(i,1))*560),k);c.restore()
    elif t<B[5]-.05: # 1996
        u=t-B[4];bg(c,t,'#FFB6C2','#8C2F57');ym=B[4]+1.15
        if t<B[4]+1.35:
            lab(c,'1996',540,640,300,'#FFFFFF',seg(t,B[4]+.05,B[4]+.35));dy=ei(seg(u,.5,1.3));d=lambda y,s:cr([(540,y-130*s),(540+62*s,y-10*s),(540+70*s,y+50*s),(540,y+112*s),(540-70*s,y+50*s),(540-62*s,y-10*s)]);p=d(960+dy*260,1.5);c.drawPath(p,P(DK,stroke=18));c.drawPath(p,P('#D81E45'));c.drawCircle(505,1000+dy*260,20,P('#FFFFFF',.7))
        else:
            R=430;c.drawCircle(540,830,R+42,P(DK));c.drawCircle(540,830,R+20,P('#4B3A8C'));c.save();cp=skia.Path();cp.addCircle(540,830,R);c.clipPath(cp,True);c.drawCircle(540,830,R,P('#000',shader=rg(540,830,R,['#FFE3E6','#F5A3B0'])));v=t-B[4]-1.35;f=seg(t,wt('found',4)-.2,wt('found',4)+.5);z=lerp(1,1.9,smooth(f));c.translate(540,830);c.scale(z,z);c.translate(-540-60*smooth(f),-830+40*smooth(f))
            for i in range(60):
                x=100+(h(i)*900+v*70*(1+h(i,2)))%900;y=390+h(i,1)*880;r=44+14*h(i,5)
                if abs(x-600)<90 and abs(y-790)<90: continue
                c.save();c.translate(x,y);c.rotate(i*40+v*25);c.scale(1,.72+.25*h(i,6));c.drawCircle(0,0,r,P('#D93A54'));c.drawCircle(0,0,r*.5,P('#B82541',.8));c.restore()
            cell(c,600,790,46,1,t);c.restore();c.drawCircle(540,830,R,P('#FFFFFF',.25,stroke=8))
            if f>0: lab(c,'A CELL FROM HER SON',540,1370,72,TEAL,f*1.3)
            else: lab(c,"A MOTHER'S BLOOD",540,1370,72,'#FFFFFF',seg(t,B[4]+1.5,B[4]+1.75))
    elif t<B[6]-.15: # 27 years
        u=t-B[5];bg(c,t,'#A9D8F5','#31408F');c.drawRect(skia.Rect.MakeXYWH(0,1330,W,600),P('#26306F'));k=eo(seg(t,B[5]+.25,B[5]+2.2));yr=int(round(27*k));kind='baby' if yr<2 else 'toddler' if yr<5 else 'kid' if yr<12 else 'teen' if yr<18 else 'adult';gx=lerp(0,900,k)
        for i in range(14): x=(i*150-gx*1.6)%2100-200;line(c,[(x,1330),(x,1250-90*h(i))],'#1B2359',14);c.drawCircle(x,1220-90*h(i),52+20*h(i,2),P('#3E55B5'))
        person(c,540,1338,1.12,t*8.5,kind,cl=DK);lab(c,str(yr),540,480,300,'#FFFFFF');lab(c,'YEARS LATER',540,580,70,'#BFE6FF');cell(c,540,1338-1.25*400*dict(baby=.34,toddler=.48,kid=.68,teen=.88,adult=1)[kind],0,0)
    elif t<B[7]-.1: # hearts and brains
        ha=wt('hearts',6);br=wt('brains',6);bg(c,t,'#C7B6FF','#43308F');k=smooth(seg(t,br-.55,br-.05));z=lerp(1.3,1.62,k);c.save();c.translate(540,lerp(880,1330,k));c.scale(z,z);mum(c,t);a=seg(t,ha-1.3,ha-.9)
        if k<1:
            for i in range(38): # cells drift up through her, then gather in the heart
                q=((t-B[6])*.55+h(i,8))%1;x0,y0=-25+170*(h(i)-.5),lerp(560,-140,q);g=smooth(seg(t,ha-1.2+h(i,2)*.5,ha-.3+h(i,2)*.4));cell(c,lerp(x0,8+140*(h(i,5)-.5),g)+7*math.sin(t*2+i),lerp(y0,75+180*(h(i,6)-.5),g),6+6*h(i,3),min(1,(t-B[6]+.2)*3)*min(1,q*6,(1-q)*6) *(1-g),t,i)
        heart(c,8,70,.95*max(.01,back(a)),t);inside(c,t,16,lambda i:(8+150*(h(i)-.5),70+210*(h(i,1)-.45)),seg(t,ha-.5,ha),(6,11));
        ab=seg(t,br-.5,br-.15);brain(c,-10,-378,.80*max(.01,back(ab)),1 if ab else 0);inside(c,t,13,lambda i:(-10+150*(h(i,3)-.5),-378+110*(h(i,4)-.5)),seg(t,br-.1,br+.25),(5,9));c.restore()
        if k<.5: lab(c,'HEART',830,760,64,ROSE,seg(t,ha,ha+.2))
        else: lab(c,'BRAIN',845,560,64,ROSE,seg(t,br,br+.2))
    elif t<B[8]-.15: # mice
        u=t-B[7];bg(c,t,'#BFF0E4','#2B6A7E');hurt=wt('hurt',7);tr=wt('travelled',7);c.save();c.translate(540,900);z=lerp(1,1.12,smooth(u/4));c.scale(z,z);w=math.sin(t*3)*14
        tail=cr([(-330,180),(-430,150),(-470,40+w),(-400,-60+w),(-450,-170+w)],False);c.drawPath(tail,P(DK,stroke=26))
        bod=cr([(-350,160),(-330,-20),(-200,-150),(0,-170),(150,-130),(250,-60),(400,70),(425,105),(390,135),(270,165),(200,215),(-250,225)]);c.drawPath(bod,P('#FFFFFF',.4,blur=24));c.drawPath(bod,P('#000',shader=lg(0,-170,0,220,['#4A3A96','#1F1650'])));c.drawCircle(150,-150,92,P('#1F1650'));c.drawCircle(150,-150,92,P('#E9DFFF',.5,stroke=5));c.drawCircle(155,-146,58,P(ROSE,.8));c.drawCircle(300,40,16,P('#FFFFFF'));c.drawCircle(304,40,9,P(DK));c.drawCircle(425,100,16,P(ROSE))
        for s in(-1,0,1): line(c,[(385,115),(480,105+s*38)],'#E9DFFF',5,.8)
        for q in(-210,-130,150,215): line(c,[(q,205),(q+8,250),(q+36,254)],DK,26)
        heart(c,20,40,.78,t,);k=seg(t,hurt,hurt+.2);heal=seg(t,tr+1.0,tr+1.6)
        if k: 
            line(c,[(8,-4),(36,26),(6,52),(40,84)],'#FFFFFF',16*(1-heal*.6),k*(1-heal*.5));line(c,[(8,-4),(36,26),(6,52),(40,84)],'#5A0F2A',9,k*(1-heal))
        for i in range(34):
            x0,y0=-260+460*h(i),-90+250*h(i,1);q=smooth(seg(t,tr-.3+h(i,2)*.7,tr+.6+h(i,2)*.8));tx,ty=22+26*math.sin(i*2.1),40+(h(i,3)-.5)*110;cell(c,lerp(x0,tx,q)+6*math.sin(t*2+i)*(1-q),lerp(y0,ty,q)-60*math.sin(q*math.pi)*(h(i,4)-.5),8+5*h(i,5),1,t,i)
        if heal: c.drawCircle(22,40,130,P(TEAL,.35*heal,blur=40))
        c.restore();lab(c,'SEEN IN MICE',540,420,78,'#FFFFFF',seg(t,B[7]+.1,B[7]+.35));lab(c,'not yet proven in humans',540,492,46,'#D9FFF6',seg(t,B[7]+.5,B[7]+.7))
    elif t<B[9]-.2: # you grew up
        m=wt('moved',8)-.12;f=wt('forgot',8)-.22
        if t<m: 
            bg(c,t,'#FFD3DA','#8E5AA8');c.drawRect(skia.Rect.MakeXYWH(0,1330,W,600),P('#56357E'));person(c,290,1338,1.5,0,'mum',still=True,arm=(175,-360));k=seg(t,B[8],m);person(c,lerp(640,800,k),1338,1.75,t*9,'toddler',cl='#123F5C',arm=(150,-560))
            for i in range(3): kk=(t*1.6+i/3)%1;c.drawCircle(lerp(640,800,k)-60-30*i,1330-20*kk,10*(1-kk),P('#FFFFFF',.7))
        elif t<f:
            bg(c,t,'#A9D8F5','#31408F');c.drawRect(skia.Rect.MakeXYWH(0,1330,W,600),P('#26306F'));rr(c,120,560,400,780,20,P('#1B2359'));rr(c,150,590,340,750,12,P('#FFE9B8'));person(c,320,1338,1.3,0,'mum',still=True);k=seg(t,m,f);person(c,lerp(600,930,k),1338,1.35,t*8.5,'adult',cl='#123F5C',carry='#E0544E')
        else:
            bg(c,t,'#7C6AD0','#1D1450');k=back(seg(t,f,f+.25));c.save();c.translate(540,860);c.scale(k,k);c.rotate(-5+2.5*math.sin(t*50)*(math.sin(t*6)>0));rr(c,-235,-440,470,880,70,P('#0B0724'));rr(c,-212,-416,424,832,50,P('#000',shader=lg(0,-416,0,416,['#38308A','#6E5BD0'])));c.drawCircle(0,-170,104,P('#C7B6FF'));c.save();cp=skia.Path();cp.addCircle(0,-170,104);c.clipPath(cp,True);c.translate(0,-70);c.scale(.33,.33);mum(c,t,rim=0);c.restore();text(c,'Mum',0,20,92,sw=0);text(c,'3 missed calls',0,92,48,'#FFC3CF',sw=0)
            for q,cl2 in((-105,'#FF4D67'),(105,'#36D399')): c.drawCircle(q,270,66,P(cl2));c.save();c.translate(q,270);c.rotate(135 if q<0 else 0);c.drawPath(cr([(-30,-30),(-10,-38),(0,-12),(-10,0),(4,14),(16,6),(38,14),(28,34),(-4,26),(-28,0)]),P('#FFFFFF'));c.restore()
            c.restore()
    else: # a part of you never left -> first frame
        u=t-B[9];k=smooth(seg(t,B[9]+.25,DUR-.35));bg(c,t,'#C7B6FF','#5B47A8');z=lerp(.78,1.32,k);c.save();c.translate(lerp(540,560,k),lerp(960,900,k));c.scale(z,z);mum(c,t);p=woman();g=seg(t,B[9]+.7,B[9]+1.9);c.save();c.clipPath(p,True);c.drawCircle(0,100,210,P(TEAL,(.30+.06*math.sin((t-DUR)*3))*g,blur=50));c.restore()
        child(c,-18,120,.92*max(.02,back(g)),t-DUR,a=g);
        for i in range(12): q=eo(seg(t,B[9]+.1+i*.03,B[9]+1.3+i*.06));T=t-DUR;x,y=(-18+125*math.cos(i*.7+T*.5)*(.6+.4*h(i)),100+230*math.sin(i*.9+T*.4)*(.5+.5*h(i,1)));cell(c,lerp(-18+(h(i,8)-.5)*220,x,q),lerp(620,y,q),4+4*h(i,7),.9*min(1,q*4),T,i)
        c.restore()
    captions(c,t,WD,y=1510,key=('mother','you','stayed','son','twenty-seven','mice','home'),hi=TEAL)
def draw(c,t): scene(c,t)
def audio():
    def fx(b):
        put(b,lib.heart(),.05,1.2);put(b,lib.heart(),.95,1.0);put(b,air(1.6,300,1800),.0,.25)
        for i in range(12): put(b,pluck([72,76,79,84][i%4],.9,6),B[1]+.5+i*.17,.10)
        put(b,lib.heart(),B[1]+.2,.7);put(b,lib.heart(),B[1]+1.3,.7)
        for i in range(5): put(b,step(i),B[2]+.5+i*.2,.35)
        put(b,ding(784,1.4),B[3]+.15,.28);put(b,ding(1174,1.2),B[3]+.45,.2)
        put(b,thud(.5,70),B[4]+.05,.7);put(b,pop(260,.2),B[4]+1.28,.9);put(b,whoosh(.4,300,2500),B[4]+1.2,.4);put(b,ding(988,1.5),wt('found',4)+.2,.35)
        for i in range(14): put(b,tick(1300+i*45),B[5]+.25+1.9*(1-(1-i/14)**.5),.35)
        for i in range(8): put(b,step(i),B[5]+.1+i*.36,.3)
        for w in('hearts','brains'): put(b,ding(880 if w=='hearts' else 1046,1.1),wt(w,6),.25)
        for i in range(5): put(b,lib.heart(),B[6]+1.6+i*.55,.6)
        put(b,thud(.4,80),wt('hurt',7),.7)
        for i in range(14): put(b,pluck([69,72,76,81][i%4],.8,7),wt('travelled',7)-.2+i*.09,.11)
        put(b,ding(660,1.5),wt('travelled',7)+1.2,.3)
        for i in range(6): put(b,step(i),B[8]+.1+i*.2,.3)
        f=wt('forgot',8)-.35
        for q in(0,.32,.64): put(b,filt(np.sign(np.sin(2*np.pi*150*T(.24))),80,700)*env(int(.24*SR),.01,.03),f+.05+q,.18)
        for i in range(5): put(b,lib.heart(),B[9]+.1+i*.85,.8+.1*i)
        put(b,ding(1174,2.),B[9]+1.5,.25)
    C=[[60,64,67,71],[57,60,64,67],[53,57,60,64],[55,59,62,67]];m=music(DUR,66,C,'warm',5)
    return mix(N,DUR,fx,m,.34)
if __name__=='__main__': cli(draw,N,DUR,audio)
