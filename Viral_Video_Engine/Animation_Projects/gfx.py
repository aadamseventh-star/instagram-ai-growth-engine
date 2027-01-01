import skia, math, numpy as np
from lib import W,H,FPS,chunks
def col(h,a=1.): h=h.lstrip('#');return skia.Color4f(int(h[:2],16)/255,int(h[2:4],16)/255,int(h[4:6],16)/255,a)
def P(c,a=1.,stroke=0,blur=0,shader=None):
    p=skia.Paint(AntiAlias=True); 
    if shader is not None: p.setShader(shader)
    else: p.setColor4f(col(c,a) if isinstance(c,str) else c)
    if shader is not None: p.setAlphaf(a)
    if stroke: p.setStyle(skia.Paint.kStroke_Style);p.setStrokeWidth(stroke);p.setStrokeCap(skia.Paint.kRound_Cap);p.setStrokeJoin(skia.Paint.kRound_Join)
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,blur))
    return p
def lg(x0,y0,x1,y1,cs,pos=None): return skia.GradientShader.MakeLinear([skia.Point(x0,y0),skia.Point(x1,y1)],[col(c).toColor() if isinstance(c,str) else c.toColor() for c in cs],pos)
def rg(x,y,r,cs,pos=None): return skia.GradientShader.MakeRadial(skia.Point(x,y),r,[col(c).toColor() if isinstance(c,str) else c.toColor() for c in cs],pos)
clamp=lambda x,a=0.,b=1.:max(a,min(b,x))
def seg(t,a,b): return clamp((t-a)/(b-a)) if b>a else float(t>=a)
smooth=lambda x:x*x*(3-2*x)
eo=lambda x:1-(1-x)**3
ei=lambda x:x**3
def back(x,s=1.9): x=x-1; return x*x*((s+1)*x+s)+1
def elastic(x): return 0 if x<=0 else 1 if x>=1 else 2**(-9*x)*math.sin((x*8-.75)*2.094)+1
lerp=lambda a,b,k:a+(b-a)*k
def keys(t,ks,ease=smooth):
    if t<=ks[0][0]: return ks[0][1]
    for (a,va),(b,vb) in zip(ks,ks[1:]):
        if t<b:
            k=ease(seg(t,a,b)); return tuple(lerp(p,q,k) for p,q in zip(va,vb)) if isinstance(va,tuple) else lerp(va,vb,k)
    return ks[-1][1]
_F={}
def font(size,file='InterDisplay-Black.otf'):
    k=(round(size,1),file)
    if k not in _F: _F[k]=skia.Font(skia.Typeface.MakeFromFile('/usr/share/fonts/opentype/inter/'+file),size); _F[k].setSubpixel(True); _F[k].setEdging(skia.Font.Edging.kAntiAlias)
    return _F[k]
def text(c,s,x,y,size,color='#FFFFFF',stroke='#101426',sw=.17,align=.5,alpha=1.):
    f=font(size);w=f.measureText(s);x=x-w*align;b=skia.TextBlob.MakeFromString(s,f)
    if sw: c.drawTextBlob(b,x,y,P(stroke,alpha,stroke=size*sw))
    c.drawTextBlob(b,x,y,P(color,alpha)); return w
def line(c,pts,color,w,a=1.):
    p=skia.Path();p.moveTo(*pts[0]);[p.lineTo(*q) for q in pts[1:]];c.drawPath(p,P(color,a,stroke=w))
def poly(pts): p=skia.Path();p.moveTo(*pts[0]);[p.lineTo(*q) for q in pts[1:]];p.close();return p
def blob(pts): # closed smooth path through points
    n=len(pts);p=skia.Path();p.moveTo((pts[0][0]+pts[-1][0])/2,(pts[0][1]+pts[-1][1])/2)
    for i in range(n): a=pts[i];b=pts[(i+1)%n];p.quadTo(a[0],a[1],(a[0]+b[0])/2,(a[1]+b[1])/2)
    p.close();return p
def rr(c,x,y,w,h,r,paint): c.drawRoundRect(skia.Rect.MakeXYWH(x,y,w,h),r,r,paint)
INK='#151A33';SKIN='#FFF4E2';SCARF='#12B5A6'
def limb(c,a,j,b,w=26,fill=SKIN,ink=INK):
    for cl,ww in((ink,w+13),(fill,w)):
        p=skia.Path();p.moveTo(*a);p.quadTo(j[0]*1.0,j[1]*1.0,*b) if 0 else (p.lineTo(*j),p.lineTo(*b));pt=P(cl,stroke=ww);pt.setPathEffect(skia.CornerPathEffect.Make(ww*1.2));c.drawPath(p,pt)
def ik(a,b,l1,l2,bend=1):
    dx,dy=b[0]-a[0],b[1]-a[1];d=math.hypot(dx,dy) or 1e-3;d2=clamp(d,abs(l1-l2)+1,l1+l2-.5);k=clamp((l1*l1+d2*d2-l2*l2)/(2*l1*d2),-1,1);an=math.atan2(dy,dx)+bend*math.acos(k)
    return (a[0]+l1*math.cos(an),a[1]+l1*math.sin(an))
def face(c,x,y,r,look=(0,0),eye='open',mouth='flat',brow=0.,sweat=0.,t=0.,ink=INK):
    for s in(-1,1):
        ex,ey=x+s*r*.36+look[0]*r*.22,y-r*.05+look[1]*r*.2
        if eye=='open' or eye=='wide':
            R=r*(.27 if eye=='wide' else .2)
            c.drawCircle(ex,ey,R,P('#FFFFFF'));c.drawCircle(ex,ey,R,P(ink,stroke=r*.055))
            q=R*(.38 if eye=='wide' else .58);c.drawCircle(ex+look[0]*R*.45,ey+look[1]*R*.45,q,P(ink))
        elif eye=='shut': line(c,[(ex-r*.17,ey-r*.1*-s*0-r*.11),(ex+s*-.0*r+ (r*.13 if s<0 else -r*.13),ey),(ex-r*.17,ey+r*.11)] if s<0 else [(ex+r*.17,ey-r*.11),(ex-r*.13,ey),(ex+r*.17,ey+r*.11)],ink,r*.09)
        elif eye=='happy': p=skia.Path();p.addArc(skia.Rect.MakeXYWH(ex-r*.17,ey-r*.12,r*.34,r*.3),200,140);c.drawPath(p,P(ink,stroke=r*.085))
        if brow: line(c,[(ex-s*r*.2,ey-r*.42+brow*r*.14),(ex+s*r*.2,ey-r*.42-brow*r*.14)],ink,r*.085)
    mx,my=x+look[0]*r*.2,y+r*.47
    if mouth=='flat': line(c,[(mx-r*.16,my),(mx+r*.16,my)],ink,r*.08)
    elif mouth=='tiny': c.drawCircle(mx,my,r*.075,P(ink))
    elif mouth=='smile': p=skia.Path();p.addArc(skia.Rect.MakeXYWH(mx-r*.3,my-r*.3,r*.6,r*.42),25,130);c.drawPath(p,P(ink,stroke=r*.085))
    elif mouth=='wobble': p=skia.Path();p.moveTo(mx-r*.3,my);[p.lineTo(mx-r*.3+r*.6*i/16,my+math.sin(i*1.25+t*22)*r*.07) for i in range(17)];c.drawPath(p,P(ink,stroke=r*.08))
    elif mouth=='o': c.drawOval(skia.Rect.MakeXYWH(mx-r*.15,my-r*.16,r*.3,r*.36),P(ink))
    elif mouth=='scream':
        o=skia.Rect.MakeXYWH(mx-r*.38,my-r*.3,r*.76,r*.66+math.sin(t*50)*r*.05);c.drawRoundRect(o,r*.34,r*.34,P(ink));c.save();c.clipPath(skia.Path().addRoundRect(o,r*.34,r*.34),True);c.drawCircle(mx,my+r*.42,r*.3,P('#F0506E'));c.restore()
    if sweat:
        for i in range(3):
            k=(t*.9+i*.37)%1; sx=x+(-1 if i%2 else 1)*r*(.86+.1*k);sy=y-r*.5+k*r*1.1;c.drawPath(blob([(sx,sy-r*.18),(sx+r*.09,sy+r*.03),(sx,sy+r*.11),(sx-r*.09,sy+r*.03)]),P('#57C7FF',sweat*(1-k)))
def man(c,x,y,s=1.,lean=0.,hip=0.,hl=(-95,-10),hr=(95,-10),fl=(-55,0),fr=(55,0),head=(0,0),bl=1,br=-1,kl=-1,kr=1,t=0.,scarf=SCARF,foot=True,**f):
    """Feet origin at (x,y). Hand targets relative to shoulder, feet relative to ground origin."""
    c.save();c.translate(x,y);c.scale(s,s)
    hp=(hip,-205+f.pop('crouch',0));sh=(hp[0]+math.sin(lean)*200,hp[1]-math.cos(lean)*200)
    for ft,k in((fl,kl),(fr,kr)):
        j=ik(hp,(ft[0],ft[1]-14),108,108,k);limb(c,hp,j,(ft[0],ft[1]-14))
        if foot: c.drawOval(skia.Rect.MakeXYWH(ft[0]-26+(8 if k>0 else -14),ft[1]-32,66,34),P(SKIN));c.drawOval(skia.Rect.MakeXYWH(ft[0]-26+(8 if k>0 else -14),ft[1]-32,66,34),P(INK,stroke=7))
    limb(c,hp,((hp[0]+sh[0])/2,(hp[1]+sh[1])/2),sh,34)
    hx,hy=sh[0]+math.sin(lean)*88+head[0],sh[1]-95+head[1]
    for hd,k in((hl,bl),(hr,br)):
        a=(sh[0],sh[1]+18);b=(sh[0]+hd[0],sh[1]+18+hd[1]);limb(c,a,ik(a,b,92,92,k),b,24);c.drawCircle(*b,19,P(SKIN));c.drawCircle(*b,19,P(INK,stroke=7))
    c.drawCircle(hx,hy,92,P(SKIN));c.drawCircle(hx,hy,92,P(INK,stroke=9))
    # scarf identity
    w=math.sin(t*5)*9
    c.drawPath(blob([(sh[0]-46,sh[1]-20),(sh[0],sh[1]+2),(sh[0]+46,sh[1]-20),(sh[0]+50,sh[1]+12),(sh[0],sh[1]+36),(sh[0]-50,sh[1]+12)]),P(scarf));c.drawPath(poly([(sh[0]-36,sh[1]+8),(sh[0]-104,sh[1]+42+w),(sh[0]-92,sh[1]+78+w),(sh[0]-16,sh[1]+26)]),P(scarf))
    face(c,hx,hy,92,t=t,**f);c.restore();return
def captions(c,t,words,y=1385,hi='#FFD83D',size=82,hide=(),key=()):
    ch=chunks(words)
    for i,k in enumerate(ch):
        a=k[0][1]-.03 if i else -1;b=ch[i+1][0][1]-.03 if i+1<len(ch) else k[-1][2]+.35;b=min(b,k[-1][2]+.3)
        if not(a<=t<b) or any(p<=t<q for p,q in hide): continue
        f=font(size);sp=size*.27;ws=[f.measureText(w[0]) for w in k];tot=sum(ws)+sp*(len(k)-1);rows=[list(range(len(k)))]
        if tot>850:
            best=min(range(1,len(k)),key=lambda m:abs(sum(ws[:m])-sum(ws[m:]))) if len(k)>1 else 1;rows=[list(range(best)),list(range(best,len(k)))]
        z=.9+.1*eo(seg(t,a,a+.1));c.save();c.translate(W/2,y);c.scale(z,z)
        for ri,r in enumerate(rows):
            if not r: continue
            tw=sum(ws[j] for j in r)+sp*(len(r)-1);s2=min(1,900/tw);c.save();c.scale(s2,s2);x=-tw/2;yy=(ri-(len(rows)-1)/2)*size*1.14
            for j in r:
                on=k[j][1]-.03<=t<(k[j+1][1]-.03 if j+1<len(k) else 99);w=k[j][0];kk=w.strip('.,?!').lower() in key
                text(c,w,x,yy,size,hi if(on or kk) else '#FFFFFF',sw=.2,align=0);x+=ws[j]+sp
            c.restore()
        c.restore()
def render(draw,a,b,out):
    from lib import pipe
    s=skia.Surface(W,H);p=pipe(out);arr=np.zeros((H,W,4),np.uint8)
    for i in range(a,b):
        c=s.getCanvas();c.save();c.clear(skia.ColorBLACK);draw(c,i/FPS);c.restore();s.makeImageSnapshot().readPixels(skia.ImageInfo.Make(W,H,skia.kRGBA_8888_ColorType,skia.kPremul_AlphaType),arr,W*4,0,0);p.stdin.write(arr.tobytes())
    p.stdin.close();assert p.wait()==0
def still(draw,ts,out,cols=5,scale=.3):
    w,h=int(W*scale),int(H*scale);rows=-(-len(ts)//cols);S=skia.Surface(w*cols,h*rows);C=S.getCanvas()
    for i,t in enumerate(ts):
        s=skia.Surface(W,H);draw(s.getCanvas(),t);C.drawImageRect(s.makeImageSnapshot(),skia.Rect.MakeXYWH((i%cols)*w,(i//cols)*h,w,h),skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear))
    S.makeImageSnapshot().save(out,skia.kJPEG,88)
def cli(draw,n,dur,audio):
    import sys
    from lib import render_parallel,finish
    a=sys.argv
    if a[1:2]==['--part']: render(draw,int(a[2]),int(a[3]),a[4])
    elif a[1:2]==['--still']: still(draw,[float(x) for x in a[3].split(',')],a[2],scale=float(a[4]) if len(a)>4 else .3)
    else:
        mixp=audio();v=render_parallel(a[0],n,round(dur*FPS));print(finish(n,v,mixp,dur))
