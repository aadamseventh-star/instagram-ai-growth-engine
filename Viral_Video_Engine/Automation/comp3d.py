"""Shared 2D finishing layer for the 3D videos: colour lift, labels, arrows."""
import os
from gfx import *
def satm(s,k,o):
    r,g,b=.2126*(1-s),.7152*(1-s),.0722*(1-s);return skia.ColorFilters.Matrix([k*(r+s),k*g,k*b,0,o, k*r,k*(g+s),k*b,0,o, k*r,k*g,k*(b+s),0,o, 0,0,0,1,0])
GR=satm(1.28,1.07,-.03)
def frame(c,d,t,nf,pct=100):
    i=min(nf-1,max(0,int(round(t*FPS))));p=f'{d}/{i:05d}.jpg'
    if not os.path.exists(p) and i: p=f'{d}/{i-1:05d}.jpg'
    if not os.path.exists(p): c.clear(col('#7FA9BF'));return
    im=skia.Image.MakeFromEncoded(skia.Data.MakeFromFileName(p));q=skia.Paint(ColorFilter=GR);c.drawImageRect(im,skia.Rect.MakeWH(W,H),skia.SamplingOptions(skia.CubicResampler.Mitchell()),q)
def tag(c,s,x,y,t,a,b,size=62,bg='#101426',fg='#FFFFFF',rot=0):
    """label chip that pops in at a and leaves at b"""
    if not a<=t<b: return
    k=back(seg(t,a,a+.22))*(1-seg(t,b-.12,b));f=font(size);w=f.measureText(s)+size*1.0;h=size*1.55
    c.save();c.translate(x,y);c.rotate(rot);c.scale(k,k);rr(c,-w/2,-h/2,w,h,h*.32,P(bg));c.drawString(s,-f.measureText(s)/2,size*.36,f,P(fg));c.restore()
def arrow(c,x0,y0,x1,y1,t,a,b,color='#FFD83D',w=16):
    if not a<=t<b: return
    k=eo(seg(t,a,a+.3));x=x0+(x1-x0)*k;y=y0+(y1-y0)*k;n=math.hypot(x1-x0,y1-y0);ux,uy=(x1-x0)/n,(y1-y0)/n;h=w*2.6
    for cc,e in(('#101426',12),(color,0)):
        line(c,[(x0,y0),(x-ux*h*.6,y-uy*h*.6)],cc,w+e);p=poly([(x,y),(x-ux*h-uy*h*.75,y-uy*h+ux*h*.75),(x-ux*h+uy*h*.75,y-uy*h-ux*h*.75)]);c.drawPath(p,P(cc,stroke=e) if e else P(cc))
        if e: c.drawPath(p,P(cc))
