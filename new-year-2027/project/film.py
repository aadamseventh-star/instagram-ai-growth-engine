"""THE ONE WHO STAYED - 2026 -> 2027. 31.5 s, 60 fps, 80 bpm (beat = .75 s). Seamless loop."""
from rig import *
DUR=31.5
CREAM='#f3efe6'; AMBER='#ffc14d'; RED='#e0453e'; BLUE='#3f8be0'; GREY='#5d6675'
ME=Ch(1.12,rgb('#f4f1ea'),rgb(RED),1); YOU=Ch(1.04,rgb('#f4f1ea'),rgb(BLUE),-1)
GY=1330
def cam(c,x,y,z): c.translate(540,960); c.scale(z,z); c.translate(-x,-y)
def breathe(P,t,k=1): P['br']=math.sin(t*2.7)*2.4*k; return P

# ============================================================ DOOR (0-3, 20.25-23.25, loop tail)
DX,DW,DT=540,315,665
def door_gap(t):
    if t<10: return kf(t,(-1,.50,lin),(0,.40,lin),(3,.24,lin))
    return kf(t,(20.25,.22,lin),(22.62,.07,lin),(22.72,.07),(23.05,1.0,out))
def arch(m=0):
    p=skia.Path(); l,r,top=DX-DW-m,DX+DW+m,DT-m; p.moveTo(l,GY); p.lineTo(l,top+210); p.cubicTo(l,top+60,DX-150,top,DX,top); p.cubicTo(DX+150,top,r,top+60,r,top+210); p.lineTo(r,GY); p.close(); return p
def leaf(c,side,off,t,num):
    x=DX+off if side>0 else DX-DW-off; R=skia.Rect.MakeXYWH(x,DT-10,DW,GY-DT+10)
    c.drawRect(R,skia.Paint(Shader=lgrad((x,0),(x+DW,0),[rgb('#20252f'),rgb('#343b49')] if side<0 else [rgb('#343b49'),rgb('#20252f')])))
    for i in range(1,5): c.drawLine(x+DW*i/5,DT,x+DW*i/5,GY,stroke('#12161d',3,.8))
    for yy in (DT+250,GY-90):
        c.drawRect(skia.Rect.MakeXYWH(x,yy,DW,26),fill('#171b23'))
        for i in range(6): c.drawCircle(x+26+i*(DW-52)/5,yy+13,5,fill('#4a5364'))
    f=font(212); w=f.measureText(num); tx=(x+DW-w-10) if side<0 else x+4
    pu=.8+.2*math.sin(t*4.2)
    c.drawString(num,tx,DT+430,f,skia.Paint(Color4f=rgb('#ffe9c2',.55*pu),AntiAlias=True,MaskFilter=blur(20)))
    c.drawString(num,tx,DT+430,f,fill('#fff6e6'))
    e=DX+off if side>0 else DX-off
    c.drawLine(e,DT,e,GY,stroke('#fff3dc',5,.9))
def door_bg(c,t,warm=.35):
    c.drawRect(skia.Rect.MakeLTRB(-600,-600,1700,2600),skia.Paint(Shader=lgrad((0,100),(0,GY),[rgb('#0a0d14'),rgb('#1a202b'),rgb('#313a49')],[0,.55,1])))
    img(c,'cloud',-500+(t*22)%60,80,2000,900,.10); img(c,'cloud',-300-(t*14)%60,300,1700,760,.12)
    for i in range(9):   # distant skyline
        x=-120+i*165; h=90+70*abs(n1(i*1.7,4)); 
        c.drawRect(skia.Rect.MakeXYWH(x,GY-h-20,120,h+30),fill('#1c222d'))
def door(c,t,inside=None):
    g=door_gap(t); o=g*DW
    glow(c,DX,DT+330,760,'#ffe7bd',.20+.25*g)
    c.drawPath(arch(34),fill('#11151c')); c.drawPath(arch(34),stroke('#4b5566',5)); c.drawPath(arch(16),stroke('#262d39',10))
    c.save(); c.clipPath(arch(),True)
    c.drawRect(skia.Rect.MakeLTRB(DX-DW,DT-20,DX+DW,GY),skia.Paint(Shader=lgrad((0,DT),(0,GY),[rgb('#fff9ec'),rgb('#ffeccb'),rgb('#ffd796')])))
    if inside: inside(c)
    leaf(c,-1,o,t,'20'); leaf(c,1,o,t,'27'); c.restore()
    return o
def door_floor(c,t,o):
    c.drawRect(skia.Rect.MakeLTRB(-600,GY-4,1700,2600),skia.Paint(Shader=lgrad((0,GY),(0,1920),[rgb('#2b323f'),rgb('#12161e'),rgb('#0a0c11')],[0,.4,1])))
    p=poly([V(DX-o,GY-3),V(DX+o,GY-3),V(DX+o*2.6+120,1920),V(DX-o*2.6-120,1920)],True)
    c.drawPath(p,skia.Paint(AntiAlias=True,MaskFilter=blur(26),Shader=lgrad((0,GY),(0,1850),[rgb('#ffe9c4',.85),rgb('#ffdf9f',.0)])))
    for i in range(24): 
        r=RD[i]; x=r[0]*1300-100; y=GY+12+r[1]**1.5*420; c.drawLine(x,y,x+60+90*r[2],y,stroke('#dfe8f5',2,.07))
def reflect(c,f,a=.20):
    c.save(); c.translate(0,2*GY+4); c.scale(1,-1); c.saveLayerAlpha(None,int(255*a)); f(); c.restore(); c.restore()
def me1(t):
    s=ME.s; x=kf(t,(-1,-300,lin),(.72,430,lin),(1.12,520,out)); 
    ph=(x+300)/330
    R=gait(x,GY,s,1,ph,1,330)
    sk=stand(x,GY,s,1,t); sk['lean']=-.24; sk['bend']=.06; sk['hip']=V(x-34*s,GY-124*s); sk['fr']=V(x+46*s,GY); sk['fl']=V(x+2*s,GY); sk['far']=-.35
    sk['hl']=sk['hip']+V(-92*s,-120*s); sk['hr']=sk['hip']+V(78*s,-128*s); sk['mouth']=-.3
    d=kf(t,(1.62,1.,io),(1.95,-1.,io)); st=breathe(stand(x,GY,s,d,t),t*2.2,2.6); st['head']=kf(t,(1.35,.05),(1.62,-.16),(2.1,-.06)); st['look']=V(kf(t,(1.4,0.),(1.6,-.6),(2,-.4)),0.); st['brow']=1.;st['mouth']=-.6
    if t>2.3: st['lean']=-.05*seg(t,2.3,2.8); st['hr']=lerp(st['hr'],st['hip']+V(-14*s,-92*s),seg(t,2.25,2.75))
    P=mix(R,sk,seg(t,.72,.92)); P=mix(P,st,seg(t,1.18,1.5)); return P
def crowd(c,t):
    for i,(x0,t0,sp,d) in enumerate(((-120,-.75,560,1),(1230,-.55,600,-1),(-330,.05,640,1),(1330,.3,650,-1),(-420,.75,680,1))):
        x=x0+d*sp*(t-t0); k=clamp((x-DX)*d/90+1)     # reaches the light, then melts into it
        if k>=1 or x*d<x0*d: continue
        s=.72*(1-.22*k); ch=Ch(s,rgb('#3d4554')); draw_char(c,gait(x,GY-14-10*k,s,d,x/250*d+i*.3,1,250),ch,t,alpha=1-k**2)
def scene_door1(c,t,cut=None):
    z=kf(t,(0,1.0,lin),(1.1,1.02),(3,1.09)); c.save(); cam(c,540,960+62*seg(t,1.0,3),z)
    shake=(1-seg(t,1.0,1.3))*seg(t,.95,1.0,lin)*5; c.translate(n1(t*30)*shake,n1(t*30,3)*shake)
    door_bg(c,t); o=door(c,t); door_floor(c,t,o); crowd(c,t)
    P=me1(t); tl=tail('d1',t)
    reflect(c,lambda:draw_char(c,P,ME,t,tl),.22)
    c.drawOval(skia.Rect.MakeLTRB(P['hip'][0]-70,GY-8,P['hip'][0]+70,GY+12),skia.Paint(Color4f=rgb('#000000',.55),MaskFilter=blur(8)))
    draw_char(c,P,ME,t,tl,rim=('#fff1d0',1,.8))
    for i in range(14):   # skid dust
        u=(t-.86-i*.012)/.7
        if 0<u<1: c.drawCircle(500+i*9+120*u*RD[i][0],GY-6-70*u*RD[i][1],(5+20*u)*(.5+RD[i][2]),fill('#cdd5e2',.28*(1-u)))
    motes(c,t,'#ffe9c4',.5); c.restore()
    if t>=-.2:
        a=seg(t,-.2,0,lin); n=10-int(max(0,t)/.75); p=((t%.75)/.75); digits(c,'00:%02d'%n,540,292,122+6*(1-out(p*3)),'#fff3e2' if n>9 else '#ffe0d6',a)
    words(c,t,505,136,[('Wait…',.92,CREAM)],1.70); words(c,t,505,122,[('I',1.86,CREAM),("can’t",1.93,CREAM),('go',2.05,CREAM),('yet.',2.15,CREAM)])
def motes(c,t,col,a,n=34):
    for i in range(n):
        r=RD[i+100]; x=(r[0]*1180+math.sin(t*.8+i)*24+t*18*r[3])%1180-50; y=GY+60-((r[1]*1000+t*(26+40*r[2]))%1000)
        c.drawCircle(x,y,1.5+3*r[2],fill(col,a*(.3+.7*abs(math.sin(t*1.6+i*2)))*.7))

# ============================================================ ROAD OF 2026 (3-5.25)
def me2(t):
    s=.74; x=842+0*t; P=breathe(stand(x,GY,s,-1,t),t,1.8); P['brow']=1.;P['mouth']=-.5; P['head']=-.06+.14*seg(t,4.3,5)*-1; P['bend']=-.05-.06*seg(t,4,5); P['look']=V(0,.5*seg(t,4.1,4.7))
    P['hr']=lerp(P['hr'],P['hip']+V(-14*s,-88*s),seg(t,3.5,4.1)); return P
def scene_road(c,t):
    u=(t-3)/2.25; dx=-46*u
    c.drawRect(skia.Rect.MakeWH(W,H),skia.Paint(Shader=lgrad((0,0),(0,GY),[rgb('#080a10'),rgb('#171c26'),rgb('#3a4352')],[0,.55,1])))
    img(c,'cloud',-200+dx*.5,240,1700,800,.20); glow(c,300,GY-160,620,'#9fb2cf',.16)
    for lay,(col,k,amp) in enumerate((('#222936',.3,120),('#1a202b',.55,80))):
        p=skia.Path(); p.moveTo(-50,GY+20)
        for i in range(24): p.lineTo(-50+i*54,GY-70-amp*(.5+.5*n1(i*.55-dx*k*.01,lay+3)))
        p.lineTo(1200,GY+20); p.close(); c.drawPath(p,fill(col))
    c.save(); c.translate(405+dx*1.1,GY+34); c.rotate(-6)     # ruined 2026 monument
    f=font(415); wd=f.measureText('2026'); c.drawString('2026',-wd/2+9,9,f,fill('#0b0e14')); c.drawString('2026',-wd/2,0,f,fill('#6b7688')); 
    c.save(); c.clipRect(skia.Rect.MakeLTRB(-wd/2-20,-500,wd/2+20,-150)); c.drawString('2026',-wd/2-3,-4,f,fill('#8c98ab')); c.restore()
    for q in ((-250,-250,-205,-170,-240,-90,-190,0),(40,-300,75,-210,50,-120,95,-20),(260,-260,300,-190,268,-100,310,-20)): c.drawPath(poly([V(q[i],q[i+1]) for i in range(0,8,2)]),stroke('#10141b',6))
    c.restore()
    c.drawRect(skia.Rect.MakeLTRB(-10,GY-6,W+10,H),skia.Paint(Shader=lgrad((0,GY),(0,1920),[rgb('#39414f'),rgb('#181d26'),rgb('#0b0e13')],[0,.45,1])))
    for i in range(12):    # footprints dissolve from the oldest
        x=790-i*66+dx; a=clamp(1.25-i*.09-u*.55); c.save(); c.translate(x,GY+22+(i%2)*13); c.rotate(-6); c.drawOval(skia.Rect.MakeLTRB(-15,-5,15,5),fill('#05070a',.75*a)); c.restore()
    for i,(x,y,r,ro) in enumerate(((150,40,30,.5),(420,74,23,1.1),(585,30,18,.2),(300,120,36,2.2),(690,110,20,.9))):   # fallen stars
        fl=.35+.35*abs(n1(t*7,i)); glow(c,x+dx*1.3,GY+y,r*3.2,'#ffe2a0',.22*fl*(1-u*.7)); star(c,x+dx*1.3,GY+y,r,ro,mixc('#8b8f98','#e9d9a8',fl*(1-u*.8)),crack=1)
    for i in range(9):     # torn photos blowing past
        r=RD[i+30]; q=((t-3)*(.42+.3*r[2])+r[0])%1.15; x=1150-q*1350; y=GY-60-430*r[1]-90*math.sin(q*6+i); c.save(); c.translate(x,y); c.rotate(t*150*(r[3]-.5)+i*50); c.scale(1,abs(math.cos(t*3+i))*.8+.2)
        c.drawRect(skia.Rect.MakeXYWH(-24,-29,48,58),fill('#c3c9d3',.85)); c.drawRect(skia.Rect.MakeXYWH(-19,-24,38,36),fill('#454e5d')); c.restore()
    P=me2(t); tl=tail('d2',t); m2=Ch(.74,ME.body,ME.scarf,1)
    reflect(c,lambda:draw_char(c,P,m2,t,tl),.2); draw_char(c,P,m2,t,tl,rim=('#ffe9c4',-1,.5))
    glow(c,1130,GY-150,420,'#ffe4b5',.30)
    rain(c,t,.75*seg(t,4.1,5.25),GY+60)
    words(c,t,440,122,[('2026',3.12,CREAM),('took',3.32,CREAM),('a',3.46,CREAM),('lot',3.52,CREAM)]); words(c,t,565,122,[('from',3.72,CREAM),('me.',3.86,CREAM)])

# ============================================================ ONE LONG TAKE: loss -> umbrella -> hand (5.25-18)
MX=470; FX=708
def sitp(x,s,t,d=1):
    P=stand(x,GY,s,d,t); hip=V(x-d*64*s,GY-17*s); P.update(hip=hip,lean=.30*d,bend=.34*d,head=.42*d,fl=V(x-6*s,GY),fr=V(x+18*s,GY),hl=V(x+d*4*s,GY-74*s),hr=V(x+d*22*s,GY-62*s),brow=1.,mouth=-.8,look=V(.2,.8)); return breathe(P,t,1.5)
def me3(t):
    s=ME.s; P=breathe(stand(MX,GY,s,1,t),t); P['mouth']=kf(t,(5.6,.8),(6.1,-.2),(6.6,-.6)); P['brow']=seg(t,5.8,6.3); P['head']=kf(t,(5.6,0.),(6.0,.06),(7.2,.1),(7.45,-.22),(7.9,-.1),(8.2,.3)); P['look']=V(.4,kf(t,(7.2,0.),(7.45,-.9),(8.,.6)))
    r=seg(t,6.15,6.6)*(1-seg(t,6.95,7.35)); P['lean']+=.13*r; P['hr']=lerp(P['hr'],P['hip']+V(118*s,-150*s),r); 
    fl=math.exp(-abs(t-7.86)*9); P['hip'][1]+=16*s*fl; P['bend']+=.1*fl
    S=sitp(MX,s,t); u=seg(t,8.3,9.15,io5)
    if t>9.15: 
        S['hip'][1]+=0; sh=math.exp(-(t-9.15)*6)*math.sin((t-9.15)*18)*.05; S['lean']+=sh
    # hears silence, uncurls, looks up
    w=seg(t,11.55,12.05); S['head']=lerp(S['head'],-.34,w); S['bend']=lerp(S['bend'],.05,w); S['lean']=lerp(S['lean'],.10,w); S['look']=lerp(S['look'],V(.55,-.9),w); S['mouth']=kf(t,(11.5,-.8),(12.6,-.1),(13.2,.55),(14.7,.5),(15.1,-.2),(16.3,.4)); S['brow']=kf(t,(12.2,1.),(13,.3),(14.6,.2),(15,1.))
    P=mix(P,S,u)
    if t>16.45:         # accepts the hand and is pulled up
        g=seg(t,16.5,16.85); hand=hand_you(t); P['hr']=lerp(P['hr'],hand,g); P['lean']+=.24*seg(t,16.5,16.9)
        q=seg(t,16.9,17.5,io5); st=stand(MX+6,GY,s,1,t); st['hr']=hand; st['lean']=.10*(1-seg(t,17.3,17.7)); st['mouth']=.9; st['look']=V(.5,-.1); st['hl']=st['hip']+V(-26*s,-10*s); P=mix(P,st,q)
        P['mouth']=max(P['mouth'],seg(t,16.6,17.1))
    return P
def hand_you(t):
    u=seg(t,16.9,17.45); return V(lerp(566,596,u),GY-lerp(158,196,u))
def umb(t):
    """hand + tilt of the umbrella: arrives covering the friend, then given away"""
    x=you_x(t); s=YOU.s; g=seg(t,11.0,11.6); sway=math.sin(t*2.1)*1.4
    hx=x-lerp(34,112,g)*s; hy=GY-lerp(262,276,g)*s+math.sin(t*2.7)*2; tl=lerp(-3,-35,back(clamp((t-11.0)/.6),1.1))+sway
    return hx,hy,tl,1.16
def you_x(t): return kf(t,(9.75,1260,lin),(11.15,FX+10,out))
def you3(t):
    s=YOU.s; x=you_x(t); W_=gait(x,GY,s,-1,-(x-1260)/215,.12,215); S=breathe(stand(x,GY,s,-1,t),t)
    P=mix(W_,S,seg(t,10.85,11.2)); hx,hy,_,_2=umb(t); P['hr']=V(hx,hy); P['mouth']=kf(t,(11.2,.1),(12,.6)); P['head']=-.10*seg(t,11.4,12); P['look']=V(-.4,.6*seg(t,11.4,11.9)); P['lean']=kf(t,(11.,-.02),(11.6,-.07))
    sv=seg(t,13.6,14.1)*(1-seg(t,16.2,16.5)); P['hip']=P['hip']+V(math.sin(t*46)*1.6*sv,3*sv); P['hl']=lerp(P['hl'],P['hip']+V(-26*s,-84*s),sv); P['bend']-=.07*sv; P['brow']=.5*sv
    if t>14.9: P['mouth']=lerp(P['mouth'],1.,seg(t,14.9,15.3)); P['head']+=.10*seg(t,15.,15.4)*(1-seg(t,16,16.4)); P['blink']=seg(t,15.05,15.2)*(1-seg(t,15.7,15.85))*.92
    if t>16.1:
        g=seg(t,16.15,16.6); P['hl']=lerp(P['hl'],hand_you(t),g); P['lean']+=kf(t,(16.2,0.),(16.65,-.26),(16.95,-.24),(17.45,.02)); P['bend']-=.12*g*(1-seg(t,16.95,17.45)); P['hip']=P['hip']+V(18*s*seg(t,16.95,17.4),8*s*seg(t,16.8,17.0)*(1-seg(t,17.2,17.5)))
    return P
def gone(t,i):
    d=(-1,1)[i]; x0=(258,672)[i]; t0=(5.72,5.98)[i]; s=(1.06,1.12)[i]
    v=150; dist=v*max(0,t-t0)+ (0 if t<t0 else 0); x=x0+d*dist; st=breathe(stand(x0,GY,s,-d,t),t+i); st['mouth']=.8; st['hr' if d<0 else 'hl']=V(MX+(-30 if d<0 else 34),GY-255*s)
    g=gait(x,GY,s,d,dist/200,.05,200); g['mouth']=0.; g['d']=lerp(-d,d,seg(t,t0-.25,t0+.1)); return mix(st,g,seg(t,t0-.22,t0+.16)),s
HANG=((250,700,7.42,34),(560,610,7.66,42),(800,720,7.98,30))
def scene_take(c,t):
    warm=seg(t,11.0,12.4)
    cx=kf(t,(5.25,480),(7.4,500),(9.6,470),(11.0,540),(13.4,560),(14.3,650),(16.2,640),(17.4,600)); cy=kf(t,(5.25,960),(8.4,1000),(10,1085),(13.4,1045),(14.4,1035),(16.4,1000),(18,975)); z=kf(t,(5.25,1.0),(8.2,1.06),(9.9,1.38),(11.2,1.26),(13.4,1.30),(14.5,1.36),(16.4,1.17),(18,1.12))
    c.save(); cam(c,cx,cy,z)
    top=mixc('#090b11','#10152a',warm); hor=mixc('#343c4a','#3a3f62',warm)
    c.drawRect(skia.Rect.MakeLTRB(-700,-700,1900,2700),skia.Paint(Shader=lgrad((0,150),(0,GY),[top,mixc('#181d27','#1d2340',warm),hor],[0,.5,1])))
    px=(cx-540); img(c,'cloud',-500+px*.7+t*9,180,2000,760,.16); img(c,'cloud',-700+px*.5-t*12,420,2300,700,.12)
    for i in range(7):    # lamp posts / trees, soft parallax
        x=-240+i*270+px*.45; c.drawLine(x,GY-10,x,GY-330-40*(i%2),stroke('#1a1f2a',9)); c.drawLine(x,GY-330-40*(i%2),x+40,GY-350-40*(i%2),stroke('#1a1f2a',7)); 
        lf=(1-seg(t,6.4+i*.13,6.5+i*.13)); fl=.6+.4*n1(t*9,i); glow(c,x+44,GY-340-40*(i%2),120,'#dfe6f2',.30*lf*fl)
    c.drawRect(skia.Rect.MakeLTRB(-700,GY-5,1900,2700),skia.Paint(Shader=lgrad((0,GY),(0,1900),[mixc('#3c4453','#454a6b',warm),rgb('#1a1f29'),rgb('#0b0e13')],[0,.42,1])))
    hx,hy,tl,us=umb(t); sh=shield_of(hx,hy,tl,us) if t>9.8 else None
    glow(c,470,GY-120,520,'#ffb84a',.30*warm); c.save(); c.translate(490,GY+22); c.scale(1,.2); glow(c,0,0,420,'#ffc562',.55*warm); c.restore()
    ra=kf(t,(5.25,0.),(6.6,.25),(8.4,.9),(9.4,1.),(15.8,.95),(17.7,.12))
    rain(c,t,ra*.55,GY-30,shield=None,density=.5,x0=-400,x1=1500)
    P=me3(t); tm=tail('m3',t); F=you3(t) if t>9.75 else None; tf=tail('y3',t) if F is not None else None
    def cast():
        if t<8.6:
            for i in (0,1):
                G,s=gone(t,i); draw_char(c,G,Ch(s,rgb('#747e8e')),t,alpha=1-seg(t,7.0,8.5))
        if F is not None:
            draw_char(c,F,YOU,t,tf,wet=seg(t,11.6,14)*(1-0),rim=('#ffd489',-1,.7*warm)); umbrella(c,hx,hy,tl,us,lit=.6+.4*warm)
        draw_char(c,P,ME,t,tm,rim=('#ffd489',1,.75*warm))
        if F is not None: c.drawCircle(hx,hy,10*YOU.s,fill(YOU.body)); 
    reflect(c,cast,.20)
    for X in ([P['hip'][0]+10]+([F['hip'][0]] if F is not None else [])): c.drawOval(skia.Rect.MakeLTRB(X-78,GY-7,X+78,GY+13),skia.Paint(Color4f=rgb('#000000',.55),MaskFilter=blur(8)))
    cast()
    for i,(x,y,t0,r) in enumerate(HANG):   # the dreams: hung stars that fall and go out
        fall=(t-t0); yy=y+ (0 if fall<0 else .5*5200*fall*fall); Yg=GY+30+i*26; land=t0+math.sqrt(2*(Yg-y)/5200)
        if t<land:
            sw=math.sin(t*2+i)*5; w=1-.5*seg(t,t0-.35,t0)*abs(n1(t*22,i)); glow(c,x+sw,yy,r*4.6,'#ffe3a2',.55*w); star(c,x+sw,yy,r,.2*math.sin(t*1.7+i)+(fall*5 if fall>0 else 0),mixc('#9aa0aa','#ffe9b8',w))
            if fall<0: c.drawLine(x+sw*.6,-300,x+sw,y-r,stroke('#aab4c4',2,.35))
        else:
            k=t-land; al=1-seg(t,10.2,11.2); gl=math.exp(-k*4); glow(c,x,Yg,r*5,'#fff0c8',.8*gl); star(c,x,Yg-6,r,.9+i,mixc('#59616e','#ffe9b8',gl),al,crack=1)
            for j in range(12):
                a=RD[j+i*12][0]*math.pi; v=(120+260*RD[j+i*12][1]); X=x+math.cos(a)*v*k; Y=Yg-math.sin(a)*v*1.5*k+900*k*k
                if Y<Yg+6 and k<.8: c.drawCircle(X,Y,4*(1-k),fill('#ffe9b8',1-k))
    fsh=(lambda x,y: sh(x,y) if sh else False)
    rain(c,t+.3,ra,GY+130,shield=fsh,x0=-400,x1=1500); splashes(c,t,ra*(.9),GY,x0=-300,x1=1400,shield=fsh)
    if F is not None:       # water beads: friend soaked, umbrella drips
        hc,_=headc(F,YOU.s); wet=seg(t,11.6,12.4)*ra
        for i in range(26):
            r=RD[i+200]; k=(t/.30+r[0]*5); u=k%1; ang=-2.6+r[1]*2.1; b=hc+V(math.cos(ang),math.sin(ang))*HEAD*YOU.s if i%3 else spine(F,YOU.s)[2]+V((r[2]-.2)*46,6)
            q=b+V(math.cos(ang)*34*u,-26*u+46*u*u); c.drawCircle(float(q[0]),float(q[1]),4.2*(1-u*.5),fill('#cfe3ff',wet*(1-u)))
        A,B,C=canopy(hx,hy,tl,us)
        for i in range(7):
            q=lerp(V(*A),V(*C),(i+.0)/6); u=((t*1.5+i*.37)%1); 
            if q[1]+u*u*420<GY: c.drawLine(q[0],q[1]+u*u*420,q[0],q[1]+u*u*420+14,stroke('#e6eefb',3,.7*ra*(1-u*.6)))
        rain(c,t+.7,ra*.9,GY+20,x0=FX-60,x1=FX+150,density=.12,shield=fsh,col='#e4efff')
        for i in range(3):   # drip from chin / scarf
            u=(t*1.25+i*.33)%1; q=spine(F,YOU.s)[2]+V(-20+i*24,20); c.drawCircle(q[0],q[1]+u*u*250,5,fill('#e6eefb',.8*wet*(1-u)))
        if warm>0:
            for i in range(20):
                r=RD[i+300]; y=(r[1]*330+t*30)%330; c.drawCircle(350+r[0]*270+math.sin(t+i)*12,GY-20-y,2+2*r[2],fill('#ffd27a',.55*warm*math.sin(math.pi*y/330)))
    c.restore()
    words(c,t,430,136,[('People',5.95,CREAM),('left.',6.2,CREAM)],7.35); words(c,t,430,136,[('Dreams',7.82,CREAM),('did',8.12,CREAM),('too.',8.28,CREAM)],9.55)
    words(c,t,330,120,[('And',11.75,CREAM),('then…',11.95,CREAM)],13.35); words(c,t,475,190,[('you.',12.6,AMBER)],13.35)
    words(c,t,330,116,[('You',13.7,CREAM),('kept',13.85,CREAM),('me',14.0,CREAM),('dry',14.12,AMBER)],16.2); words(c,t,450,116,[('while',14.55,CREAM),('you',14.72,CREAM),('got',14.87,CREAM),('soaked.',15.0,'#8fc1ff')],16.2)
    words(c,t,330,116,[('You',16.5,CREAM),('didn’t',16.64,CREAM),('fix',16.8,CREAM)]); words(c,t,450,116,[('my',16.96,CREAM),('year.',17.08,CREAM)])

# ============================================================ BACK TO BACK (18-20.25)
def star_pose(t,who):
    s=(ME if who==0 else YOU).s; d=(-1,1)[who]; hx=(540-66,540+66)[who]; x=hx+d*66*s; P=stand(x,GY,s,d,t)
    la=.035*math.sin(t*9)*math.exp(-abs(t-18.45)*2.2)
    P.update(hip=V(hx,GY-17*s),lean=-d*(.05)+la,bend=-d*.05,head=-d*.20,fl=V(x-6*s,GY),fr=V(x+14*s,GY),hl=V(x+d*4*s,GY-80*s),hr=V(x+d*16*s,GY-66*s),look=V(.3*d,-.9),mouth=.9)
    if who==1: q=seg(t,18.95,19.5); P['head']-=.16*q; P['blink']=.9*seg(t,19.45,19.6)
    else: q=seg(t,19.1,19.65); P['head']+=.05*q; P['look']=lerp(P['look'],V(.1,-.2),q)
    return breathe(P,t,2)
def night(c,t,a=1.,par=0):
    for i in range(150):
        r=RD[i+400]; x=r[0]*1300-110+par; y=r[1]**1.15*1050-60; tw=.45+.55*abs(math.sin(t*(1+2*r[3])+i)); c.drawCircle(x,y,.9+2.3*r[2]**3,fill('#eef3ff',a*tw))
        if r[2]>.93: glow(c,x,y,26,'#bcd2ff',.5*a*tw)
def scene_stars(c,t):
    u=(t-18)/2.25; z=lerp(1.26,1.38,io(u)); c.save(); cam(c,540,lerp(1035,1055,u),z)
    c.drawRect(skia.Rect.MakeLTRB(-300,-400,1400,2400),skia.Paint(Shader=lgrad((0,0),(0,GY),[rgb('#080b20'),rgb('#141c46'),rgb('#2c3f7c'),rgb('#5b6fae')],[0,.4,.8,1])))
    c.save(); c.rotate(-24,540,600); img(c,'cloud',-300,380,1700,420,.24); img(c,'cloud',-420,460,1900,240,.22); c.restore(); night(c,t)
    k=(t-18.75)/.6
    if 0<k<1:
        X,Y=lerp(980,300,k),lerp(500,780,k); c.drawLine(X,Y,X+190*math.sin(math.pi*k),Y-78*math.sin(math.pi*k),stroke('#ffffff',5,.85*math.sin(math.pi*k))); glow(c,X,Y,60,'#dfeaff',.9*math.sin(math.pi*k))
    for lay,(col,am) in enumerate((('#1c2858',110),('#131b3e',55))):
        p=skia.Path(); p.moveTo(-300,GY+30)
        for i in range(34): p.lineTo(-300+i*52,GY-26-am*(.5+.5*n1(i*.42,lay+11)))
        p.lineTo(1500,GY+30); p.close(); c.drawPath(p,fill(col))
    c.drawRect(skia.Rect.MakeLTRB(-300,GY-6,1400,2400),skia.Paint(Shader=lgrad((0,GY),(0,1900),[rgb('#26346a'),rgb('#101736'),rgb('#090c1c')],[0,.4,1])))
    glow(c,540,GY-120,430,'#ffc56a',.20)
    A,B=star_pose(t,0),star_pose(t,1); ta,tb=tail('s0',t),tail('s1',t)
    def cast():
        draw_char(c,B,YOU,t,tb,rim=('#b9ccff',1,.7)); draw_char(c,A,ME,t,ta,rim=('#b9ccff',-1,.7))
    reflect(c,cast,.26); c.save(); c.translate(262,GY+30); c.rotate(82); umbrella(c,0,0,0,.8,opn=.05); c.restore()
    g=.5+.5*seg(t,18.6,19.6); glow(c,820,GY+34,130,'#ffe3a2',.6*g); star(c,820,GY+34,28,.6,mixc('#6b7280','#ffe9b8',g),crack=1)
    cast(); c.restore(); words(c,t,400,150,[('You',18.12,CREAM),('just',18.34,CREAM)]); words(c,t,555,176,[('stayed.',18.64,AMBER)])

# ============================================================ GO BACK (20.25-23.25)
def pair6(t):
    s=ME.s; fx0=196
    x=kf(t,(20.72,560,io),(21.42,316,io)); 
    if t<21.5:
        d=kf(t,(20.4,1.),(20.68,-1.)); st=breathe(stand(560,GY,s,d,t),t*2,2); st['brow']=.6; st['mouth']=lerp(-.3,.8,seg(t,20.5,20.8)); st['head']=.12*(d if d<0 else -.6); r=gait(x,GY,s,-1,(560-x)/320,1,320); M=mix(st,r,seg(t,20.68,20.85))
        re=breathe(stand(316,GY,s,-1,t),t); re['lean']=-.14; re['hr']=V(fx0+66,GY-172); re['hl']=re['hip']+V(-60*s,-86*s); re['mouth']=1.; M=mix(M,re,seg(t,21.26,21.46))
    else:
        re=breathe(stand(316,GY,s,-1,t),t); re['lean']=-.14; re['hr']=V(fx0+66,GY-172); re['hl']=re['hip']+V(-60*s,-86*s); re['mouth']=1.
        x=kf(t,(21.66,316,lin),(21.95,350,inn),(22.95,650,lin),(23.3,760,lin)); r=gait(x,GY,s,1,(x-316)/300,1,300); r['mouth']=1.; r['hl']=lerp(r['hl'],V(x-92*s,GY-168*s),1); M=mix(re,r,seg(t,21.58,21.86)); M['d']=kf(t,(21.52,-1.),(21.78,1.))
    fs=YOU.s; xf=kf(t,(21.72,fx0,lin),(22.05,216,inn),(23.05,490,lin),(23.3,560,lin)); F=breathe(stand(fx0,GY,fs,1,t),t,1.5); F['mouth']=.3; F['brow']=.4; F['head']=-.03
    wv=seg(t,20.3,20.5)*(1-seg(t,21.1,21.35)); F['hr']=lerp(F['hr'],F['hip']+V((70+16*math.sin(t*13))*fs,-205*fs),wv)
    g=gait(xf,GY,fs,1,(xf-fx0)/290+.35,1,290); g['mouth']=1.; hold=seg(t,21.3,21.5); hand=M['hr'] if t<21.6 else lerp(M['hr'],M['hl'],seg(t,21.6,21.84)); F['mouth']=lerp(.3,1.,hold)
    P=mix(F,g,seg(t,21.72,21.95)); P['hr']=lerp(P['hr'],hand,hold)
    if t>=21.6: M['hl']=lerp(M['hl'],hand,seg(t,21.6,21.84))
    return M,P
def scene_door2(c,t):
    z=kf(t,(20.25,1.08),(21.3,1.02),(22.5,1.05),(23.2,1.45,inn)); hit=math.exp(-max(0,t-22.72)*7) if t>22.72 else 0
    c.save(); cam(c,kf(t,(20.25,560),(21.3,490),(22.6,540)),kf(t,(20.25,1000),(21.3,968),(22.5,985),(23.2,1010)),z); c.translate(n1(t*35)*12*hit,n1(t*35,5)*12*hit)
    door_bg(c,t); o=door(c,t); door_floor(c,t,o); rain(c,t,.55*(1-seg(t,22.7,22.9)),GY+90,ang=.16); 
    M,F=pair6(t); tm,tf=tail('p0',t),tail('p1',t); fade=1
    def cast(): draw_char(c,F,YOU,t,tf,rim=('#fff1d0',1,.8)); draw_char(c,M,ME,t,tm,rim=('#fff1d0',1,.8))
    reflect(c,cast,.22); cast(); motes(c,t,'#ffe9c4',.5)
    if t>22.72:
        q=(t-22.72)/.5
        for i in range(16): a=i/16*2*math.pi+.1+.2*RD[i][0]; L=1500*out(q); w=.05+.06*RD[i][1]; c.drawPath(poly([V(DX,1000),V(DX+math.cos(a-w)*L,1000+math.sin(a-w)*L),V(DX+math.cos(a+w)*L,1000+math.sin(a+w)*L)],True),skia.Paint(Color4f=rgb('#fff3d6',.34*(1-clamp(q*.6))),AntiAlias=True,MaskFilter=blur(22)))
        glow(c,DX,1000,1500,'#fff3d6',.9*seg(t,22.72,23.15))
    c.restore()
    for k,n in enumerate('321'):
        tk=21.0+.75*k; u=(t-tk)/.75
        if 0<=u<1: 
            h=205*(1.22-.22*out(u*3)); digits(c,n,540,318,h,'#fff3e2' if k<2 else '#ffd7c8',1-inn(u)*.55)
    if t<21: digits(c,'00:04',540,292,122,'#ffe0d6',1-seg(t,20.9,21,lin))
    words(c,t,552,142,[('Not',21.55,CREAM),('without',21.78,CREAM),('you.',22.05,AMBER)],22.62)
    if t>22.95: c.drawRect(skia.Rect.MakeWH(W,H),fill('#fffaf0',seg(t,22.95,23.2,inn)))

# ============================================================ 2026 -> 2027 (23.25-31.5)
def _curve(h,n=90):
    p=skia.Path()
    if h=='2': p.moveTo(-.29,-.27); p.cubicTo(-.27,-.6,.32,-.6,.29,-.22); p.cubicTo(.27,.05,-.12,.2,-.31,.5); p.lineTo(.33,.5)
    elif h=='0': p.addOval(skia.Rect.MakeLTRB(-.30,-.5,.30,.5))
    elif h=='6': p.moveTo(.22,-.5); p.cubicTo(-.1,-.42,-.31,-.1,-.31,.18); p.cubicTo(-.31,.39,-.17,.5,.0,.5); p.cubicTo(.18,.5,.31,.38,.31,.2); p.cubicTo(.31,.02,.18,-.09,.0,-.09); p.cubicTo(-.16,-.09,-.28,.0,-.305,.13)
    m=skia.PathMeasure(p,False); L=m.getLength(); o=[]
    for i in range(n): q,_=m.getPosTan(L*i/(n-1)) if True else (None,None); o.append((q.fX,q.fY))
    return np.array(o),L
C2,_=_curve('2'); C0,_=_curve('0'); C6,L6=_curve('6')
_d=np.diff(C6,axis=0); TH6=np.unwrap(np.arctan2(_d[:,1],_d[:,0])); 
if TH6[0]<0: TH6=TH6+2*np.pi
_s=(np.arange(89)+.5)/89; L7=.60+1.08
TH7=np.where(_s<.60/L7,0.,1.93); TH7=np.convolve(np.pad(TH7,2,mode='edge'),np.ones(5)/5,'valid')
def six_seven(u):
    """interpolate tangent angle along arc length -> the 6 literally unrolls into a 7"""
    s=np.clip(u*1.35-.35*_s,0,1)+max(0,u-1)+min(0,u)*.8; th=TH6*(1-s)+TH7*s; L=lerp(L6,L7,min(u,1)); st=np.stack([np.cos(th),np.sin(th)],1)*L/89
    p=np.concatenate([[[0,0]],np.cumsum(st,0)]); b=(p.min(0)+p.max(0))/2; return p-b
HIT=24.75
def year(c,t,cx,cy,h,a,colr):
    u=kf(t,(23.65,0.,lin),(23.95,-.045),(HIT,1.0,inn)); 
    if t>HIT: u=1+.10*math.exp(-(t-HIT)*5)*math.sin((t-HIT)*20)
    wob=math.sin(t*42)*.012*seg(t,23.5,23.9)*(1-seg(t,24.3,24.6))
    gl=[C2,C0,C2,six_seven(u)]; sp=.80*h; w=h*.118; fr=math.floor(t*10)
    for i,g in enumerate(gl):
        jx=wob*h if i==3 else 0; p=g*h*(1-.24*math.sin(math.pi*clamp(u)) if i==3 else 1)+V(cx+(i-1.5)*sp+jx,cy); pa=smooth(p) if i!=3 else poly(p)
        col=mixc('#dfe6f2',('#ff6f91','#ffc14d','#5fe0c0','#8fb4ff')[i],colr)
        c.drawPath(pa,skia.Paint(Color4f=skia.Color4f(col.fR,col.fG,col.fB,.6*a),AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=w*1.7,StrokeCap=skia.Paint.kRound_Cap,StrokeJoin=skia.Paint.kRound_Join,MaskFilter=blur(h*.09)))
        c.drawPath(pa,stroke(skia.Color4f(col.fR,col.fG,col.fB,a),w)); c.drawPath(pa,stroke('#ffffff',w*.34,.85*a))
        if i==3 and 23.9<t<HIT+.4:
            e=p[-1]; glow(c,float(e[0]),float(e[1]),h*.4,'#fff3d0',.9*a)
            for k in range(24):
                r=RD[k+60]; q=((t*2.4+r[0])%1); idx=int((1-q*.35*r[1])*88); b=p[max(0,idx)]; c.drawCircle(float(b[0]+(r[2]-.5)*120*q),float(b[1]+(r[3]-.2)*150*q),4*(1-q),fill('#fff0c4',a*(1-q)))
FW=[(24.75,540,560,'#fff1c9',620,90),(24.95,215,430,'#ff6f91',330,54),(25.1,870,380,'#6fd9ff',350,54),(25.5,330,250,'#ffc14d',300,48),(25.75,800,640,'#b18cff',290,46),(26.25,160,650,'#5fe0c0',260,44),(26.5,910,300,'#ff8fb1',300,46),(27.0,240,330,'#8fb4ff',250,42),(27.75,880,560,'#ffc14d',270,42),(28.5,170,520,'#ff6f91',260,42),(29.25,890,360,'#5fe0c0',270,42),(30.0,220,380,'#b18cff',260,42),(30.6,840,480,'#ffc14d',260,42)]
def fireworks(c,t):
    for j,(t0,x,y,col,R,n) in enumerate(FW):
        k=t-t0
        if j and -.5<k<0: q=1+k/.5; Y=lerp(GY-100,y,out(q)); c.drawLine(x,Y,x,Y+70*(1-q)+8,stroke(col,4,.7))
        if not 0<=k<2.0: continue
        glow(c,x,y,R*1.5,col,.5*math.exp(-k*3.5)); f=(1-k/2.0)**1.4; r=np.random.default_rng(j); an=np.arange(n)*2*math.pi/n+r.random(n)*.12; m=.72+.28*r.random(n); m[::3]*=.55
        def pos(kk): e=1-math.exp(-3.2*max(0,kk)); return x+np.cos(an)*R*m*e, y+np.sin(an)*R*m*e+70*kk*kk
        x1,y1=pos(k); x0,y0=pos(k-.10-.08*k); pts=[]
        for i in range(n): pts+=[skia.Point(float(x0[i]),float(y0[i])),skia.Point(float(x1[i]),float(y1[i]))]
        c.drawPoints(skia.Canvas.PointMode.kLines_PointMode,pts,stroke(col,5,f)); 
        c.drawPoints(skia.Canvas.PointMode.kPoints_PointMode,[skia.Point(float(a),float(b)) for a,b in zip(x1,y1)],stroke('#ffffff',5.5,f*(.6+.4*math.sin(t*50+j))))
def newworld(c,t):
    c.drawRect(skia.Rect.MakeLTRB(-400,-700,1500,2600),skia.Paint(Shader=lgrad((0,-50),(0,GY),[rgb('#0d1246'),rgb('#2b2a86'),rgb('#7441a8'),rgb('#d766a2'),rgb('#ff9fb0')],[0,.36,.66,.9,1])))
    night(c,t,.9)
    for k,(col,yy,am) in enumerate((('#46f0c4',330,70),('#5fb7ff',430,90),('#c784ff',250,60))):   # aurora
        top=[];bot=[]
        for i in range(25):
            x=-100+i*54; y=yy+am*n1(i*.23+t*.22,k)+46*math.sin(i*.35+t*.5+k); top.append(V(x,y-190-60*n1(i*.4-t*.3,k+5))); bot.append(V(x,y))
        c.drawPath(poly(top+bot[::-1],True),skia.Paint(AntiAlias=True,MaskFilter=blur(34),BlendMode=skia.BlendMode.kPlus,Shader=lgrad((0,yy-230),(0,yy+90),[rgb(col,0),rgb(col,.30),rgb(col,0)],[0,.75,1])))
    fireworks(c,t)
    for i in range(12):    # floating lanterns
        r=RD[i+500]; s=.4+.7*r[2]; x=r[0]*1160-40+20*math.sin(t*.6+i); y=GY-60-((r[1]*1050+(t-24)*44*s)%1050); a=clamp((GY-60-y)/120)*clamp((y-150)/160); glow(c,x,y,70*s,'#ffb64d',.55*a); R=skia.Rect.MakeXYWH(x-15*s,y-20*s,30*s,38*s); c.drawRoundRect(R,9*s,9*s,fill('#ffcf7a',a)); c.drawRoundRect(skia.Rect.MakeXYWH(x-15*s,y+4*s,30*s,14*s),7*s,7*s,fill('#ff8d4a',a*.7))
    for lay,(col,am,b) in enumerate((('#5a3f9e',150,40),('#2f4a93',90,14))):
        p=skia.Path(); p.moveTo(-300,GY+60)
        for i in range(34): p.lineTo(-300+i*56,GY-b-am*(.5+.5*n1(i*.36,lay+21)))
        p.lineTo(1600,GY+60); p.close(); c.drawPath(p,fill(col))
    p=skia.Path(); p.moveTo(-400,GY+40); p.quadTo(540,GY-46,1500,GY+40); p.lineTo(1500,2600); p.lineTo(-400,2600); p.close()
    c.drawPath(p,skia.Paint(AntiAlias=True,Shader=lgrad((0,GY-10),(0,1900),[rgb('#2ea58c'),rgb('#146a6c'),rgb('#0b2f4a')],[0,.4,1])))
def hill(x): u=(x+400)/1900; return (1-u)**2*(GY+40)+2*u*(1-u)*(GY-46)+u*u*(GY+40)
def meadow(c,t,front):
    for i in range(110):
        r=RD[i+600]; x=r[0]*1300-110; y=hill(x)+10+(r[1]**1.4)*(520 if front else 40); 
        if front!=(r[1]>.22): continue
        s=.5+(y-GY)/420; sw=math.sin(t*1.7+x*.012)*8*s; h=34*s*(.7+.6*r[2]); g=seg(t,25.0+abs(x-600)/900,25.5+abs(x-600)/900,out); h*=g
        c.drawLine(x,y,x+sw,y-h,stroke('#53d1a0',3.4*s,.8))
        if r[3]>.42 and g>.3:
            col=('#ff6f91','#ffc14d','#ffffff','#b18cff','#6fd9ff')[int(r[4]*5)]
            for k in range(5): a=k*2*math.pi/5+r[0]*6; c.drawCircle(x+sw+math.cos(a)*6.5*s,y-h+math.sin(a)*6.5*s,5*s*g,fill(col,.95))
            c.drawCircle(x+sw,y-h,4*s*g,fill('#ffe27a'))
def leap(x,hy,s,u,lead):
    P=stand(x,GY,s,1,0); hip=V(x,hy); P['hip']=hip; k=math.sin(u*math.pi*1.1); P['lean']=.16; P['bend']=-.05
    P['fr']=hip+V((126-46*u)*s,(44+66*u)*s); P['fl']=hip+V((-132+80*u)*s,(38+72*u)*s); P['fal']=1.0-.7*u; P['far']=-.2
    P['mouth']=1.; P['look']=V(.4,-.6); P['head']=-.08; sh=hip+V(16*s,-100*s); P['hr']=sh+V(74*s,(-78-10*k)*s) if lead else sh+V(96*s,-26*s); P['hl']=sh+V(-94*s,8*s) if lead else sh+V(-70*s,(-66)*s); return P
def pair7(t):
    u=kf(t,(23.25,.02,lin),(HIT,.42,lin),(26.35,1.,io)); xm=lerp(420,652,u); xf=lerp(196,424,u); s=ME.s; fs=YOU.s
    hy=lambda x,sc: lerp(1190,hill(x)-(UL+LL)*.80*sc,u)-4*150*u*(1-u)
    LM,LF=leap(xm,hy(xm,s),s,u,True),leap(xf,hy(xf,fs)+8,fs,u,False)
    d=kf(t,(26.7,1.),(27.0,-1.)); g=hill(652); M=breathe(stand(652,g,s,d,t),t); gf=hill(424); F=breathe(stand(424,gf,fs,1,t),t)
    sq=math.exp(-max(0,t-26.35)*7)*math.cos(max(0,t-26.35)*13); 
    for P,sc in ((M,s),(F,fs)): P['hip'][1]+=44*sc*sq; P['mouth']=1.; P['lean']+=.12*sq
    hop=math.sin(math.pi*clamp((t-26.82)/.34)); 
    F['hip'][1]-=30*hop; F['fl'][1]-=30*hop; F['fr'][1]-=30*hop; F['hl']=lerp(F['hl'],F['hip']+V(-70*fs,-215*fs),seg(t,26.7,26.95)*(1-seg(t,27.3,27.6))); F['hr']=lerp(F['hr'],F['hip']+V(72*fs,-215*fs),seg(t,26.7,26.95)*(1-seg(t,27.3,27.6)))
    hx,hy_,_,_2=umb8(t); q=seg(t,27.02,27.2); M['hr']=lerp(M['hr'],V(hx,hy_),q); M['lean']+=-.05*q; M['head']=-.06*q; M['look']=V(-.3,.1)
    F['look']=V(.3,kf(t,(27.6,-.1),(27.8,-1.),(28.4,-1.),(28.7,-.1))); F['head']=kf(t,(27.6,0.),(27.85,-.16),(28.4,-.14),(28.9,.10),(29.5,.24)); F['lean']+=.09*seg(t,28.7,29.5); F['blink']=.92*seg(t,29.35,29.5); F['hip']=F['hip']+V(24*fs*seg(t,28.7,29.5),0); F['br']=F['br']
    M['blink']=.92*seg(t,29.8,29.95)
    hug=seg(t,28.8,29.5); F['hr']=lerp(F['hr'],M['hip']+V(-22*s,-58*s),hug); M['hl']=lerp(M['hl'],F['hip']+V(30*fs,-92*fs),hug)
    k=seg(t,26.3,26.5); return mix(LM,M,k),mix(LF,F,k)
def umb8(t): 
    g=hill(652); op=back(clamp((t-27.6)/.32),2.2); tl=kf(t,(27.2,10),(27.6,-3),(28.2,-31)) +math.sin(t*2)*1.3
    return 652-84*ME.s,g-lerp(120,268,seg(t,27.2,27.55,out))*ME.s,tl,max(.03,op)
def scene_new(c,t,full=True):
    rev=(t-HIT)/1.0; c.save(); z=kf(t,(23.25,1.10,lin),(HIT,1.0,lin),(HIT+.12,1.05,out),(26.4,1.0),(30.6,1.07)); cam(c,540,kf(t,(23.25,930),(26.4,960),(30,985)),z)
    if t>HIT: k=math.exp(-(t-HIT)*6)*14; c.translate(n1(t*40)*k,n1(t*40,8)*k)
    if rev<1:
        c.drawRect(skia.Rect.MakeLTRB(-400,-700,1500,2600),skia.Paint(Shader=lgrad((0,0),(0,1700),[rgb('#07090f'),rgb('#151a26'),rgb('#2a3140')]))); img(c,'cloud',-300,200,1700,900,.14); night(c,t,.35)
        c.drawCircle(540,2350,1080,fill('#0d1119'))
    if rev>0:
        c.save()
        if rev<1:
            R=2300*io(rev*.75+.05) if rev<1 else 9999; pc=skia.Path(); pts=[V(860+math.cos(a)*R*(1+.05*n1(a*5+t*6,2)),640+math.sin(a)*R*(1+.05*n1(a*5+t*6,2))) for a in np.linspace(0,2*math.pi,90)]; pc=poly(pts,True); c.clipPath(pc,True)
        newworld(c,t); meadow(c,t,False); c.restore()
        if rev<1: c.drawPath(pc,stroke('#ffffff',26*(1-rev),.8)); c.drawPath(pc,skia.Paint(Color4f=rgb('#ffe9b0',.6*(1-rev)),AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=90,MaskFilter=blur(40)))
    colr=seg(t,HIT,HIT+.35); q=seg(t,26.2,26.95,io5); year(c,t,540,lerp(590,262,q),lerp(262,104,q),1.,colr)
    M,F=pair7(t); tm,tf=tail('n0',t),tail('n1',t); 
    for P in (M,F):
        X=P['hip'][0]; ga=seg(t,25.6,26.4); c.drawOval(skia.Rect.MakeLTRB(X-74,hill(X)-6,X+74,hill(X)+14),skia.Paint(Color4f=rgb('#04222c',.55*ga),MaskFilter=blur(8)))
    hx,hy,tl,op=umb8(t); rim=lambda d:('#ffd0e4',d,.55*colr) 
    draw_char(c,F,YOU,t,tf,rim=rim(-1))
    if t>27.2: umbrella(c,hx,hy,tl,1.16*(.25+.75*seg(t,27.2,27.34,out)),opn=min(op,1.06),lit=1.)
    draw_char(c,M,ME,t,tm,rim=rim(1))
    if t>27.2: c.drawCircle(hx,hy,10*ME.s,fill(ME.body))
    glow(c,520,GY-150,430,'#ffca70',.22*seg(t,27.6,28))
    if rev>.6:
        meadow(c,t,True); sh=shield_of(hx,hy,tl,1.16) if t>27.75 else (lambda x,y:False)
        for i in range(90):     # petals & confetti fall where the rain used to
            r=RD[i+720 if i+720<RN else i]; sp=120+110*r[2]; y=-80+((r[1]*1500+(t-24)*sp)%1500); x=r[0]*1200-60+34*math.sin(t*1.3+i); 
            if y>GY+80 or sh(x,y): continue
            a=seg(t,25.3,26.2); c.save(); c.translate(x,y); c.rotate(t*120*(r[3]-.5)*2+i*40); c.scale(1,.35+.65*abs(math.cos(t*2.6+i))); s=.7+.8*r[2]; c.drawOval(skia.Rect.MakeLTRB(-9*s,-5.5*s,9*s,5.5*s),fill(('#ff9fc0','#ffd36b','#ffffff','#a9e8ff','#c9a6ff')[i%5],.95*a)); c.restore()
        hc,_=headc(M,ME.s)   # he is the one getting covered now
        for i in range(9):
            t0=28.1+i*.2; a=seg(t,t0,t0+.15); an=-2.35+i*.21; b=hc+V(math.cos(an),math.sin(an))*(HEAD*ME.s+2)-V(0,(1-a)*90); c.drawOval(skia.Rect.MakeLTRB(b[0]-9,b[1]-5,b[0]+9,b[1]+5),fill(('#ff9fc0','#ffd36b','#ffffff')[i%3],a))
        for i in range(3):
            u=(t-29.45-i*.35)/1.5
            if 0<u<1: heart(c,548+math.sin(u*5+i)*26,GY-430-170*u,(15+4*i)*back(u*4),'#ff5f7e',1-inn(u))
    c.restore()
    if full: 
        words(c,t,424,138,[('Happy',27.0,'#ffffff'),('New',27.16,'#ffffff'),('Year,',27.3,'#ffffff')],30.55); words(c,t,545,138,[('my',27.5,'#ffffff'),('person.',27.64,AMBER)],30.55)
        words(c,t,648,94,[('Thank',28.35,'#ffffff'),('you',28.5,'#ffffff'),('for',28.62,'#ffffff'),('staying.',28.74,'#ffffff')],30.55,tilt=-.8)
        if t>29.2:
            a=seg(t,29.25,29.6)*(1-seg(t,30.5,30.7)); f=font(58); tx='send this to yours'; w=f.measureText(tx); 
            R=skia.Rect.MakeXYWH(540-w/2-62,1462,w+118,84); c.drawRoundRect(R,42,42,fill('#0b2140',.62*a)); c.drawRoundRect(R,42,42,stroke('#ffffff',2.5,.5*a)); c.drawString(tx,540-w/2-30,1521,f,fill('#ffffff',a)); heart(c,540+w/2+18,1506,15*(1+.12*math.sin(t*9)),'#ff5f7e',a)
    if t<23.6: c.drawRect(skia.Rect.MakeWH(W,H),fill('#fffaf0',1-seg(t,23.25,23.55)))
    if HIT<t<HIT+.3: c.drawRect(skia.Rect.MakeWH(W,H),fill('#ffffff',.8*(1-(t-HIT)/.3)))
def scene_loop(c,t):
    """pull back out through the 2027 door until the frame IS frame 0"""
    u=io5((t-30.55)/.95); tt=t-DUR; z=math.exp(lerp(math.log(4.0),0,u)); fy=lerp(1010,960,u)
    c.save(); cam(c,540,fy,z); door_bg(c,tt)
    def inside(cc):
        cc.save(); cc.translate(540,1010); cc.scale(.25,.25); cc.translate(-540,-960); scene_new(cc,t,False); cc.restore()
        cc.drawRect(skia.Rect.MakeLTRB(DX-DW,DT-20,DX+DW,GY),skia.Paint(Alphaf=seg(u,.45,.98),Shader=lgrad((0,DT),(0,GY),[rgb('#fff9ec'),rgb('#ffeccb'),rgb('#ffd796')])))
    o=door(c,tt,inside if u<.999 else None); door_floor(c,tt,o); crowd(c,tt); P=me1(tt); tl=tail('d1',max(tt,-.95))
    reflect(c,lambda:draw_char(c,P,ME,tt,tl),.22); c.drawOval(skia.Rect.MakeLTRB(P['hip'][0]-70,GY-8,P['hip'][0]+70,GY+12),skia.Paint(Color4f=rgb('#000000',.55),MaskFilter=blur(8)))
    draw_char(c,P,ME,tt,tl,rim=('#fff1d0',1,.8)); motes(c,tt,'#ffe9c4',.5); c.restore()
    if tt>-.2: digits(c,'00:10',540,292,122,'#fff3e2',seg(tt,-.2,0,lin))

# ---------- scarf bakes ----------
W1=lambda a,b=0:(lambda t:(a+140*n1(t*1.4,2),b))
TR={'d1':(me1,-.95,3,1.12,W1(-420)),'d2':(me2,3,5.25,.74,W1(1500,-250)),'m3':(me3,5.25,18,1.12,lambda t:(lerp(-520,-160,seg(t,10.8,11.6))+120*n1(t*1.5),0)),
 'y3':(you3,9.75,18,1.04,W1(420)),'s0':(lambda t:star_pose(t,0),18,20.25,1.12,W1(260)),'s1':(lambda t:star_pose(t,1),18,20.25,1.04,W1(260)),
 'p0':(lambda t:pair6(t)[0],20.25,23.3,1.12,W1(-380)),'p1':(lambda t:pair6(t)[1],20.25,23.3,1.04,W1(-380)),
 'n0':(lambda t:pair7(t)[0],23.25,31.5,1.12,lambda t:(lerp(-1500,420,seg(t,25.6,26.8)),lerp(-900,0,seg(t,25.8,26.5)))),'n1':(lambda t:pair7(t)[1],23.25,31.5,1.04,lambda t:(lerp(-1500,-380,seg(t,25.6,26.8)),lerp(-900,0,seg(t,25.8,26.5))))}
BK={}
def tail(k,t):
    if k not in BK: 
        f=f'{HERE}/.cache/{k}.npy'
        BK[k]=np.load(f)
    a=BK[k]; i=(t-int(TR[k][1]*FPS)/FPS)*FPS; i=max(0,min(len(a)-1.001,i)); j=int(i); return lerp(a[j],a[j+1],i-j)
def bake():
    os.makedirs(f'{HERE}/.cache',exist_ok=True)
    from multiprocessing import Pool
    with Pool(4) as p: p.map(_b,range(len(TR)))
def _b(i): k=list(TR)[i]; f,a,b,s,w=TR[k]; np.save(f'{HERE}/.cache/{k}.npy',simulate(f,a,b,s,w,i))
def frame(c,t):
    if t<3: scene_door1(c,t)
    elif t<5.25: scene_road(c,t)
    elif t<18: scene_take(c,t)
    elif t<20.25: scene_stars(c,t)
    elif t<23.25: scene_door2(c,t)
    elif t<30.55: scene_new(c,t)
    else: scene_loop(c,t)
    finish(c,t,vig=kf(t,(HIT,.5),(25.5,.36),(30.6,.36),(31.4,.5)))
