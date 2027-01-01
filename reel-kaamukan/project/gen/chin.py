import cv2,numpy as np
d=cv2.imread('gen/still/shave_src.png'); k=704/528
P=np.int32(np.array([(372,464),(398,458),(424,458),(440,446),(458,436),(478,436),(492,458),(488,498),(462,520),(420,528),(392,520),(372,492)])*k)
m=np.zeros(d.shape[:2],np.uint8); cv2.fillPoly(m,[P],255)
hsv=cv2.cvtColor(d,cv2.COLOR_BGR2HSV); b,g,r=[d[...,i].astype(int) for i in range(3)]
red=(r-g>95)&(g<85)                           # keep the lips
m[red]=0; m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3)))
# smooth skin field: shade from jaw underside to lit front, sampled from nearby skin
yy,xx=np.mgrid[0:1280,0:704].astype(np.float32); u=np.clip((yy/k-462)/62,0,1); v=np.clip((xx/k-372)/112,0,1)
def smp(x,y): x,y=int(x*k),int(y*k); return np.median(d[y-5:y+6,x-5:x+6].reshape(-1,3),0)
pts={n:smp(*p) for n,p in dict(nose=(352,395),cheek=(470,400),jaw=(498,470),cheek2=(440,395)).items()}; print(pts)
lit=pts['cheek']*.95; mid=pts['jaw']; dark=np.array([22,38,80.])
f=lit*(1-u[...,None])+mid*u[...,None]; e=np.clip((u-.62)/.38,0,1)[...,None]; f=f*(1-e)+dark*e
hl=np.exp(-(((xx/k-400)/24)**2+((yy/k-487)/13)**2)); f=f+hl[...,None]*np.array([22,50,75]); cr=np.exp(-(((yy/k-470-(xx/k-400)**2/900)/3.2)**2+((xx/k-400)/26)**2)); f=f*(1-.38*cr[...,None])
g0=cv2.cvtColor(d,cv2.COLOR_BGR2GRAY).astype(np.float32); det=g0-cv2.GaussianBlur(g0,(0,0),4); R=np.random.default_rng(1); n=cv2.GaussianBlur(R.standard_normal(g0.shape).astype(np.float32),(0,0),1.6)*9
f=f+(np.clip(det,-14,14)*.18+n*.5)[...,None]
M=cv2.GaussianBlur(cv2.dilate(m,np.ones((3,3))).astype(np.float32)/255,(0,0),3.2)[...,None]; M=M*(1-cv2.GaussianBlur(cv2.dilate(red.astype(np.float32),np.ones((3,3))),(0,0),1)[...,None]*(yy[...,None]<475*k))
o=(d*(1-M)+f*M).clip(0,255).astype(np.uint8); cv2.imwrite('gen/still/shave2_3.png',o)
cv2.imwrite('gen/h.jpg',np.hstack([cv2.resize(z[440:760,340:704],None,fx=2.4,fy=2.4,interpolation=cv2.INTER_CUBIC) for z in(d,o)]))
