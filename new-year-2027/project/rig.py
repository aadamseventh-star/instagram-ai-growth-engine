"""Drawing + character rig: IK limbs, planted-foot gait, verlet scarf, rain, umbrella, text."""
import skia, numpy as np, math, os
W,H=1080,1920; FPS=60
HERE=os.path.dirname(os.path.abspath(__file__))
V=lambda *a:np.array(a,float)
def clamp(x,a=0.,b=1.): return max(a,min(b,x))
def lerp(a,b,u): return a+(b-a)*u
def io(u): u=clamp(u); return u*u*(3-2*u)
def io5(u): u=clamp(u); return u*u*u*(u*(6*u-15)+10)
def out(u): u=clamp(u); return 1-(1-u)**3
def inn(u): u=clamp(u); return u**3
def lin(u): return clamp(u)
def back(u,k=1.70158): u=clamp(u)-1; return u*u*((k+1)*u+k)+1
def elastic(u):
    u=clamp(u); return 1 if u>=1 else (0 if u<=0 else 1-math.exp(-6*u)*math.cos(u*13))
def seg(t,a,b,e=io): return e((t-a)/(b-a))
def kf(t,*ks):
    if t<=ks[0][0]: return ks[0][1]
    for i in range(1,len(ks)):
        if t<=ks[i][0]:
            e=ks[i][2] if len(ks[i])>2 else io
            return lerp(ks[i-1][1],ks[i][1],e((t-ks[i-1][0])/(ks[i][0]-ks[i-1][0])))
    return ks[-1][1]
def n1(x,seed=0):
    def h(i): v=math.sin(i*127.1+seed*311.7)*43758.5453; return 2*(v-math.floor(v))-1
    i=math.floor(x); f=x-i; f=f*f*(3-2*f); return lerp(h(i),h(i+1),f)
def rgb(h,a=1.):
    if not isinstance(h,str): return skia.Color4f(h.fR,h.fG,h.fB,clamp(h.fA*a))
    h=h.lstrip('#'); return skia.Color4f(int(h[:2],16)/255,int(h[2:4],16)/255,int(h[4:],16)/255,clamp(a))
def mixc(a,b,u,al=1.):
    a,b=rgb(a),rgb(b); u=clamp(u)
    return skia.Color4f(lerp(a.fR,b.fR,u),lerp(a.fG,b.fG,u),lerp(a.fB,b.fB,u),clamp(al))
def fill(col,a=1.,**k):
    return skia.Paint(Color4f=rgb(col,a),AntiAlias=True,**k)
def stroke(col,w,a=1.,**k):
    return skia.Paint(Color4f=rgb(col,a),AntiAlias=True,Style=skia.Paint.kStroke_Style,
        StrokeWidth=w,StrokeCap=skia.Paint.kRound_Cap,StrokeJoin=skia.Paint.kRound_Join,**k)
def blur(s): return skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,s)
def ci(c): return c.toColor()
def lgrad(p0,p1,cols,pos=None): return skia.GradientShader.MakeLinear([skia.Point(*p0),skia.Point(*p1)],[ci(c) for c in cols],pos)
def glow(c,x,y,r,col,a,plus=True):
    if a<=0.003 or r<=1: return
    k=rgb(col) if isinstance(col,str) else col
    cs=[ci(skia.Color4f(k.fR,k.fG,k.fB,clamp(a*m))) for m in (1,.42,.12,0)]
    c.drawCircle(x,y,r,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeRadial(skia.Point(x,y),r,cs,[0,.3,.62,1]),
        BlendMode=skia.BlendMode.kPlus if plus else skia.BlendMode.kSrcOver))
def poly(pts,close=False):
    p=skia.Path(); p.moveTo(*map(float,pts[0]))
    for q in pts[1:]: p.lineTo(*map(float,q))
    if close: p.close()
    return p
def smooth(pts):
    p=skia.Path(); p.moveTo(*map(float,pts[0]))
    for i in range(1,len(pts)-1):
        m=(pts[i]+pts[i+1])/2; p.quadTo(float(pts[i][0]),float(pts[i][1]),float(m[0]),float(m[1]))
    p.lineTo(*map(float,pts[-1])); return p

# ---------- textures ----------
def _fractal(w,h,seed,octs=5,base=3):
    r=np.random.default_rng(seed); o=np.zeros((h,w))
    for k in range(octs):
        n=base*2**k; g=r.random((n+3,n+3))
        ys=np.linspace(0,n,h,endpoint=False); xs=np.linspace(0,n,w,endpoint=False)
        yi=ys.astype(int);xi=xs.astype(int);fy=(ys-yi)[:,None];fx=(xs-xi)[None]
        fy=fy*fy*(3-2*fy);fx=fx*fx*(3-2*fx)
        a=g[yi][:,xi];b=g[yi][:,xi+1];c=g[yi+1][:,xi];d=g[yi+1][:,xi+1]
        o+=((a*(1-fx)+b*fx)*(1-fy)+(c*(1-fx)+d*fx)*fy)/2**k
    o-=o.min(); return o/o.max()
def _alpha_img(a,col=(255,255,255)):
    h,w=a.shape; im=np.zeros((h,w,4),np.uint8); im[...,3]=np.clip(a*255,0,255)
    for i in range(3): im[...,i]=(col[i]*np.clip(a,0,1)).astype(np.uint8)
    return skia.Image.fromarray(im,colorType=skia.kRGBA_8888_ColorType).withDefaultMipmaps() if False else skia.Image.fromarray(im,colorType=skia.kRGBA_8888_ColorType)
_T={}
def tex(k):
    if k not in _T:
        if k=='cloud':
            n=_fractal(640,420,5); fy=np.sin(np.linspace(0,np.pi,420))[:,None]**.8
            _T[k]=_alpha_img(np.clip((n-.42)*2.0,0,1)*fy)
        elif k.startswith('grain'):
            r=np.random.default_rng(int(k[5:])); g=r.normal(0,1,(480,270))
            im=np.zeros((480,270,4),np.uint8); al=np.clip(np.abs(g)*13,0,46).astype(np.uint8)
            im[...,3]=al; im[...,:3]=np.where(g[...,None]>0,al[...,None],0)
            _T[k]=skia.Image.fromarray(im,colorType=skia.kRGBA_8888_ColorType)
        elif k=='paper':
            n=_fractal(540,960,9,7,6); _T[k]=_alpha_img(np.clip((n-.45)*.9,0,1))
    return _T[k]
LIN=skia.SamplingOptions(skia.FilterMode.kLinear)
def img(c,k,x,y,w,h,a,bm=skia.BlendMode.kSrcOver):
    c.drawImageRect(tex(k),skia.Rect.MakeXYWH(x,y,w,h),LIN,skia.Paint(Alphaf=clamp(a),BlendMode=bm))

# ---------- type ----------
_F={}
def font(sz,name='Caveat-Bold'):
    k=(name,round(sz,1))
    if k not in _F:
        _F[k]=skia.Font(skia.Typeface.MakeFromFile(f'{HERE}/fonts/{name}.ttf'),sz); _F[k].setSubpixel(True)
    return _F[k]
def words(c,t,y,size,ws,tout=None,cx=540,name='Caveat-Bold',tilt=-1.2,grow=.03):
    """ws=[(text,t_in,colour)]. Hand-written word reveal; each word wipes on then breathes."""
    if t<ws[0][1]: return
    oa=1 if tout is None else 1-seg(t,tout,tout+.22)
    if oa<=0: return
    f=font(size,name); sp=f.measureText(' ')*1.05
    wd=[f.measureText(w[0]) for w in ws]; tot=sum(wd)+sp*(len(ws)-1)
    c.save(); c.translate(cx,y); c.rotate(tilt); z=1+grow*clamp((t-ws[0][1])/2.5); c.scale(z,z)
    x=-tot/2; fr=math.floor(t*8)
    for i,(w,ti,col) in enumerate(ws):
        u=(t-ti)/.30
        if u>0:
            e=out(u); a=e*oa; dy=(1-back(u,1.2))*26+n1(fr*.9,i)*1.1; dx=n1(fr*.7,i+9)*.9
            c.save(); c.clipRect(skia.Rect.MakeLTRB(x-30,-size*1.1,x-30+(wd[i]+60)*clamp(u*1.15),size*.6))
            c.drawString(w,x+dx,dy,f,skia.Paint(Color4f=rgb('#05070b',.85*a),AntiAlias=True,MaskFilter=blur(12)))
            c.drawString(w,x+dx+3,dy+4,f,fill('#05070b',.7*a))
            c.drawString(w,x+dx,dy,f,fill(col,a)); c.restore()
        x+=wd[i]+sp
    c.restore()
SEG={'0':'abcdef','1':'bc','2':'abged','3':'abgcd','4':'fgbc','5':'afgcd','6':'afgedc','7':'abc','8':'abcdefg','9':'abcdfg'}
def digits(c,s,cx,cy,h,col,a=1.):
    w=h*.52; gap=h*.2; tw=sum(w if ch!=':' else h*.12 for ch in s)+gap*(len(s)-1); x=cx-tw/2; th=h*.115
    for ch in s:
        if ch==':':
            for yy in (-.2,.2): c.drawCircle(x+h*.06,cy+yy*h,th*.62,fill(col,a))
            x+=h*.12+gap; continue
        g={'a':(0,-.5,1,-.5),'b':(1,-.5,1,0),'c':(1,0,1,.5),'d':(0,.5,1,.5),'e':(0,0,0,.5),'f':(0,-.5,0,0),'g':(0,0,1,0)}
        for k,(x0,y0,x1,y1) in g.items():
            on=k in SEG[ch]; X0,Y0,X1,Y1=x+x0*w,cy+y0*h,x+x1*w,cy+y1*h
            L=math.hypot(X1-X0,Y1-Y0); ux,uy=(X1-X0)/L*th*.68,(Y1-Y0)/L*th*.68
            if on: c.drawLine(X0+ux,Y0+uy,X1-ux,Y1-uy,skia.Paint(Color4f=rgb(col,.5*a),AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=th*1.5,StrokeCap=skia.Paint.kRound_Cap,MaskFilter=blur(h*.09)))
            c.drawLine(X0+ux,Y0+uy,X1-ux,Y1-uy,stroke(col,th,a if on else .07*a))
        x+=w+gap

# ---------- character ----------
HEAD,TORSO,UL,LL,UA,FA=47,112,74,76,60,62
def ik(a,b,l1,l2,k):
    d=b-a; L=max(1e-3,math.hypot(*d)); u=d/L; L=min(L,(l1+l2)*.998)
    x=(l1*l1-l2*l2+L*L)/(2*L); h=math.sqrt(max(0,l1*l1-x*x))
    return a+u*x+V(u[1],-u[0])*h*k, a+u*L
def mix(a,b,u): return {k:lerp(a[k],b[k],u) for k in a}
def stand(x,gy,s,d=1,t=0,wide=17):
    br=math.sin(t*2.6)*2.0*s
    hip=V(x,gy-(UL+LL)*.985*s)
    sh=hip+V(0,-TORSO*s*.9)
    return dict(hip=hip,lean=0.02*d,bend=0.,head=0.,fl=V(x-wide*s*.8,gy),fr=V(x+wide*s,gy),fal=0.,far=0.,
        hl=sh+V(-20*s+6*d*s,112*s+br),hr=sh+V(22*s+6*d*s,112*s+br),d=float(d),look=V(0.,0.),blink=0.,brow=0.,mouth=.15,kn=float(d),el=-float(d),br=br)
def gait(x,gy,s,d,ph,run,stride,lift=1.):
    """distance-driven cycle -> stance foot is locked to the ground"""
    f=lerp(.60,.36,run); L=min(stride*f,128*s)
    def foot(p):
        p%=1
        if p<f:
            u=p/f; return V(d*(L*(.5-u)+6*s),0), lerp(-.25,.55,u**2)
        u=(p-f)/(1-f); e=io(u)
        return V(d*(L*(-.5+e*1.0)+6*s+math.sin(math.pi*u)*8*s),-lerp(34,78,run)*s*lift*math.sin(math.pi*u**.75)), lerp(.9,-.3,u)
    (a,aa),(b,ab)=foot(ph),foot(ph+.5)
    bob=lerp(5,15,run)*s*math.cos(4*math.pi*(ph-f/2)); drop=lerp(.965,.90,run)
    hip=V(x,gy-(UL+LL)*drop*s-lerp(0,10,run)*s+bob)
    P=stand(x,gy,s,d); lean=d*lerp(.06,.26,run); P['hip']=hip; P['lean']=lean; P['bend']=d*.05
    P['fl'],P['fal'],P['fr'],P['far']=V(x,gy)+a,aa,V(x,gy)+b,ab
    sh=hip+V(math.sin(lean),-math.cos(lean))*TORSO*s*.9
    sw=math.sin(2*math.pi*(ph-.05)); amp=lerp(34,58,run)*s
    def hand(q): 
        r=q*amp*d; return sh+V(r+d*lerp(4,16,run)*s, (lerp(106,58,run)-lerp(6,30,run)*q)*s)
    P['hl'],P['hr']=hand(-sw),hand(sw); P['head']=d*lerp(.02,.06,run); return P
def spine(P,s):
    h=P['hip']; l=P['lean']; n=h+V(math.sin(l+P['bend']),-math.cos(l+P['bend']))*TORSO*s+V(0,P['br']*.4)
    m=h+V(math.sin(l*.6),-math.cos(l*.6))*TORSO*.55*s; return h,m,n
def headc(P,s):
    n=spine(P,s)[2]; a=P['lean']*.5+P['bend']*.5+P['head']; return n+V(math.sin(a),-math.cos(a))*(HEAD+9)*s,a
def limb(a,j,b):
    p=skia.Path(); p.moveTo(*map(float,a)); q=lerp(a,j,.72); r=lerp(j,b,.28)
    p.lineTo(*map(float,q)); p.quadTo(float(j[0]),float(j[1]),float(r[0]),float(r[1])); p.lineTo(*map(float,b)); return p
INK='#0a0d13'
class Ch:
    def __init__(s,sz,body,scarf=None,hair=0): s.s=sz;s.body=body;s.scarf=scarf;s.hair=hair
def draw_char(c,P,ch,t,tail=None,alpha=1.,wet=0.,rim=None,sil=None):
    s=ch.s; al=alpha; body=ch.body; far=mixc(body,'#7e8796',.38)
    if sil: body=far=rgb(sil)
    if al<.999: c.saveLayerAlpha(None,int(255*clamp(al)))
    b8=math.floor(t*10); J=lambda i:V(n1(b8*1.7,i),n1(b8*1.3,i+40))*1.0*s
    h,m,n=spine(P,s); sh=lerp(h,n,.90)+J(1)*.5; w=17*s
    kl,fl=ik(h,P['fl']+V(0,-7*s),UL*s,LL*s,P['kn']); kr,fr=ik(h,P['fr']+V(0,-7*s),UL*s,LL*s,P['kn'])
    el,hl=ik(sh,P['hl'],UA*s,FA*s,P['el']); er,hr=ik(sh,P['hr'],UA*s,FA*s,P['el'])
    def ft(f,a):
        d=P['kn']; return f+V(math.cos(a)*21*s*d,math.sin(a)*21*s)
    L=[(limb(sh,el+J(2),hl),far,.86),(limb(h,kl+J(3),fl),far,1),(poly([fl,ft(fl,P['fal'])]),far,.95),
       (smooth([h,m+J(4)*.6,n]),body,1.12),(limb(h,kr+J(5),fr),body,1),(poly([fr,ft(fr,P['far'])]),body,.95)]
    for p,col,k in L: c.drawPath(p,stroke(INK,w*k+9*s,.9))
    for p,col,k in L[:3]: c.drawPath(p,stroke(col,w*k))
    for p,col,k in L[3:]: c.drawPath(p,stroke(col,w*k))
    if rim:
        c.save(); c.translate(-rim[1]*4*s,-3*s)
        for p,col,k in L[3:5]: c.drawPath(p,stroke(rim[0],w*.28,rim[2]))
        c.restore()
    hc,a=headc(P,s); d=P['d']
    # scarf tail behind head, wrap over neck
    if ch.scarf and tail is not None: ribbon(c,tail,s,ch.scarf)
    c.save(); c.translate(*map(float,hc+J(6)*.5)); c.rotate(math.degrees(a)); R=HEAD*s
    c.drawCircle(0,0,R+5*s,fill(INK,.9)); c.drawCircle(0,0,R,fill(body))
    if not sil:
        c.save(); pc=skia.Path(); pc.addCircle(0,0,R); c.clipPath(pc,True)
        c.drawCircle(-d*16*s,-14*s,R*1.12,stroke('#a9b2c0',16*s,.35))
        c.restore()
        if rim: c.drawArc(skia.Rect.MakeLTRB(-R+3*s,-R+3*s,R-3*s,R-3*s),(-70 if rim[1]>0 else 170),80,False,stroke(rim[0],5*s,rim[2]))
        lx,ly=P['look']; ex=(d*15+lx*9)*s; ey=(2+ly*10)*s; op=1-P['blink']; bl=(math.sin(t*1.3+ch.s*9)>.992); 
        if bl: op=.1
        for q in (-1,1):
            X=ex+q*13*s*(1-.22*abs(d)); c.drawOval(skia.Rect.MakeLTRB(X-4.9*s,ey-8.5*s*op-1.2*s,X+4.9*s,ey+8.5*s*op+1.2*s),fill(INK))
            if op>.5: c.drawCircle(X+1.4*s,ey-3.6*s,1.7*s,fill('#ffffff'))
            br=P['brow']; c.drawLine(X-q*6*s,ey-(24+4*br)*s,X+q*6.5*s,ey-(23-3*br)*s,stroke(INK,3*s,.75))
        mo=P['mouth']; my=ey+21*s; mw=lerp(8,12,abs(mo))*s; p=skia.Path(); p.moveTo(ex-mw,my-mo*4*s); p.quadTo(ex,my+mo*9*s,ex+mw,my-mo*4*s)
        c.drawPath(p,stroke(INK,3.6*s))
    if ch.hair:   # small tuft that keeps the two silhouettes distinct
        for i in range(3):
            o=(i-1)*10*s; sw=n1(t*1.6,i+3)*4*s; p=skia.Path(); p.moveTo(o,-R+2*s); p.quadTo(o+(-6 if ch.hair<0 else 6)*s,-R-16*s+wet*10*s,o+(10 if ch.hair>0 else -14)*s+sw,-R-(24-i*3)*s+wet*20*s)
            c.drawPath(p,stroke(body,6*s))
    c.restore()
    if ch.scarf:
        ax=n-V(0,1*s); q=V(math.cos(P['lean']+P['head']*.4),math.sin(P['lean']+P['head']*.4))
        dk=mixc(ch.scarf,'#000000',.45)
        c.drawPath(smooth([ax-q*22*s-V(0,5*s),ax+V(0,7*s),ax+q*22*s-V(0,5*s)]),stroke(INK,32*s))
        c.drawPath(smooth([ax-q*22*s-V(0,5*s),ax+V(0,7*s),ax+q*22*s-V(0,5*s)]),stroke(ch.scarf,24*s))
        c.drawPath(smooth([ax-q*20*s+V(0,1*s),ax+V(0,13*s),ax+q*20*s+V(0,1*s)]),stroke(dk,3*s))
    c.drawPath(limb(sh,er+J(7),hr),stroke(INK,w*.86+9*s,.9)); c.drawPath(limb(sh,er+J(7),hr),stroke(body,w*.86))
    c.drawCircle(*map(float,hr),9.5*s,fill(body)); c.drawCircle(*map(float,hl),8.5*s,fill(far))
    if al<.999: c.restore()
    return hl,hr,hc
def ribbon(c,pts,s,col):
    p=np.asarray(pts,float); d=np.gradient(p,axis=0); L=np.maximum(1e-3,np.hypot(d[:,0],d[:,1]))[:,None]; nrm=np.stack([-d[:,1],d[:,0]],1)/L
    w=np.linspace(9,13,len(p))[:,None]*s; A=p+nrm*w; B=(p-nrm*w)[::-1]
    path=skia.Path(); path.moveTo(*map(float,A[0]))
    for Q in (A,B):
        for i in range(len(Q)-1): mm=(Q[i]+Q[i+1])/2; path.quadTo(float(Q[i][0]),float(Q[i][1]),float(mm[0]),float(mm[1]))
        path.lineTo(*map(float,Q[-1]))
    path.close(); c.drawPath(path,stroke(INK,9*s,.9)); c.drawPath(path,fill(col))
    dk=mixc(col,'#000000',.4)
    c.drawPath(smooth(p[1:]+nrm[1:]*w[1:]*.35),stroke(dk,3*s,.55))
    for k in (-3,-2): c.drawLine(*map(float,A[k]),*map(float,(p-nrm*w)[k]),stroke(mixc(col,'#ffffff',.55),4*s))
def simulate(posef,t0,t1,s,wind,seed=0):
    """verlet cloth-strip per frame, pinned to the neck"""
    N=8; rest=17*s; n0=int(t0*FPS); n1_=int(round(t1*FPS))+2; o=np.zeros((n1_-n0,N,2)); P=posef(t0)
    a=spine(P,s)[2]; q=np.stack([a+V(-P['d']*8*s,i*rest) for i in range(N)]); pv=q.copy()
    for f in range(-50,n1_-n0):
        t=t0+max(0,f)/FPS; P=posef(t); a=spine(P,s)[2]+V(-P['d']*16*s,3*s)
        w=wind(t0+f/FPS); g=V(w[0],w[1]+1500*s)
        for sub in range(2):
            dt=1/FPS/2; tn=t0+f/FPS
            tb=np.stack([[n1(tn*3.1-i*.45,seed)*520*s*(abs(w[0])/900+.18),n1(tn*3.7-i*.5,seed+7)*650*s*(abs(w[0])/900+.1)] for i in range(N)])
            v=(q-pv)*.972; pv=q.copy(); q=q+v+(g+tb)*dt*dt
            for _ in range(8):
                q[0]=a; q[1]=q[1]*.75+(a+V(-P['d']*.7,.7)*rest)*.25
                for i in range(N-1):
                    e=q[i+1]-q[i]; L=max(1e-3,math.hypot(*e)); k=(L-rest)/L
                    if i==0: q[1]-=e*k
                    else: q[i]+=e*k*.5; q[i+1]-=e*k*.5
        if f>=0: o[f]=q
    return o

# ---------- props / weather ----------
_r=np.random.default_rng(3); RN=900; RD=_r.random((RN,5))
def rain(c,t,a,gy,ang=.10,x0=-200,x1=1280,y0=-100,shield=None,density=1.,col='#c9d6e8',speed=1900):
    if a<=0.01: return
    n=int(RN*density)
    for lay,(ln,wd,sp,al) in enumerate(((34,1.5,.72,.30),(62,2.5,1.,.46),(98,4,1.35,.26))):
        pts=[]
        for i in range(lay,n,3):
            rx,ry,rz,_,_2=RD[i]; h=gy-y0+260*rz; y=y0+((ry*h+t*speed*sp*(0.9+.2*rz))%h); x=x0+rx*(x1-x0)+ang*(y-900)
            if shield and shield(x,y): continue
            L=ln*(.7+.6*rz); pts+= [skia.Point(x-ang*L,y-L),skia.Point(x,y)]
        if pts: c.drawPoints(skia.Canvas.PointMode.kLines_PointMode,pts,stroke(col,wd,al*a))
def splashes(c,t,a,gy,x0=-100,x1=1180,shield=None,n=70):
    for i in range(n):
        r=RD[i]; T=.34+.2*r[2]; k=(t/T+r[3]*7); u=k%1; j=math.floor(k)
        x=x0+((r[0]+j*.618)%1)*(x1-x0); y=gy+((r[1]+j*.37)%1)*150-6
        if shield and shield(x,gy-60): continue
        w=(6+30*u)*(.6+(y-gy)/150*.7); c.drawOval(skia.Rect.MakeLTRB(x-w,y-w*.26,x+w,y+w*.26),stroke('#cfdbea',1.8,a*(1-u)*.5))
        if u<.5:
            for q in (-1,1): c.drawCircle(x+q*w*.5,y-math.sin(u*2*math.pi)*13,1.8,fill('#dfe8f4',a*.6))
def umbrella(c,hx,hy,tilt,s,opn=1.,col='#f2b13c',lit=1.):
    """hook handle + 6-rib canopy; tilt in degrees, origin = gripping hand"""
    c.save(); c.translate(hx,hy); c.rotate(tilt); c.scale(s,s); top=-205
    c.drawLine(0,34,0,top-16,stroke(INK,13)); c.drawLine(0,34,0,top-16,stroke('#d8dde6',6))
    p=skia.Path(); p.moveTo(0,30); p.cubicTo(0,66,32,66,30,40); c.drawPath(p,stroke(INK,16)); c.drawPath(p,stroke('#a8703a',9))
    wd=lerp(16,182,opn); ht=lerp(150,104,opn); y0=top+lerp(150,74,opn); dk=mixc(col,'#5a2a10',.35)
    p=skia.Path(); p.moveTo(-wd,y0); p.cubicTo(-wd*.92,y0-ht*.95,-wd*.4,top-14,0,top-14); p.cubicTo(wd*.4,top-14,wd*.92,y0-ht*.95,wd,y0)
    k=6
    for i in range(k):
        xa=wd-2*wd*i/k; xb=wd-2*wd*(i+1)/k; p.quadTo((xa+xb)/2,y0-22*opn,xb,y0)
    p.close(); c.drawPath(p,stroke(INK,12)); 
    g=lgrad((-wd,top),(wd,y0),[mixc(col,'#ffffff',.28*lit),mixc(col,'#ffffff',.0),mixc(col,'#7a3a10',.35)])
    c.drawPath(p,skia.Paint(AntiAlias=True,Shader=g))
    for i in range(1,k):
        x=wd-2*wd*i/k; q=skia.Path(); q.moveTo(x,y0); q.quadTo(x*.92,top+18,0,top-14); c.drawPath(q,stroke(dk,3,.8))
    c.restore()
def canopy(hx,hy,tilt,s):
    a=math.radians(tilt); f=lambda x,y:(hx+(x*math.cos(a)-y*math.sin(a))*s,hy+(x*math.sin(a)+y*math.cos(a))*s)
    return f(-182,-131),f(0,-219),f(182,-131)
def shield_of(hx,hy,tilt,s):
    A,B,C=canopy(hx,hy,tilt,s)
    def f(x,y):
        if x<A[0]+4 or x>C[0]-4: return False
        yy=np.interp(x,[A[0],B[0],C[0]],[A[1],B[1],C[1]]); return y>yy-6
    return f
def star(c,x,y,r,rot,col,a=1.,crack=0):
    pts=[V(x+math.cos(rot+i*math.pi/5-math.pi/2)*(r if i%2==0 else r*.46),y+math.sin(rot+i*math.pi/5-math.pi/2)*(r if i%2==0 else r*.46)) for i in range(10)]
    p=poly(pts,True); c.drawPath(p,stroke(INK,r*.32,a*.8)); c.drawPath(p,fill(col,a)); c.drawPath(p,stroke(col,r*.14,a))
    if crack: c.drawPath(poly([V(x-r*.5,y-r*.5),V(x,y-r*.05),V(x-r*.12,y+r*.2),V(x+r*.35,y+r*.6)]),stroke(INK,r*.1,a))
def heart(c,x,y,r,col,a=1.):
    p=skia.Path(); p.moveTo(x,y+r*.9); p.cubicTo(x-r*1.7,y-r*.25,x-r*.75,y-r*1.25,x,y-r*.42); p.cubicTo(x+r*.75,y-r*1.25,x+r*1.7,y-r*.25,x,y+r*.9); c.drawPath(p,fill(col,a))
def finish(c,t,g=1.,vig=.62):
    c.drawRect(skia.Rect.MakeWH(W,H),skia.Paint(Shader=skia.GradientShader.MakeRadial(skia.Point(540,880),1250,[ci(rgb('#000000',0)),ci(rgb('#000000',0)),ci(rgb('#000000',vig))],[0,.5,1])))
    img(c,'grain%d'%(int(t*24)%6),0,0,W,H,.55*g)
