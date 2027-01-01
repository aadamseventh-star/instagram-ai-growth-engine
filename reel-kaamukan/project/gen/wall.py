# remove the malformed wall shadow: track a clean wall plate (later frame of same shot) onto earlier frames
import cv2,numpy as np,subprocess
c=cv2.VideoCapture('gen/vid/back_43.mp4'); F=[]
while True:
    k,f=c.read()
    if not k: break
    F.append(f)
R=66; ref=F[R]; g=lambda f:cv2.cvtColor(f,cv2.COLOR_BGR2GRAY)
bg=np.zeros(ref.shape[:2],np.uint8); bg[0:330,:]=255; bg[330:900,630:]=255; bg[330:760,0:190]=255   # roof, window, left wall
orb=cv2.SIFT_create(3000); kr,dr=orb.detectAndCompute(g(F[R]),bg); m=cv2.BFMatcher()
# wall polygon in the reference frame: between door frame and window frame
P=np.int32([(486,330),(612,330),(612,668),(704,690),(704,905),(486,905)])
W=np.zeros(ref.shape[:2],np.float32); cv2.fillPoly(W,[P],1.)
Y0,Y1,X0,X1=545,822,470,552; h=84; src=ref[462:462+h,X0:X1]; t=np.concatenate([src[::-1],src]*3)[:Y1-Y0]   # mirrored clean plaster just above
mk=np.zeros(ref.shape[:2],np.float32)
cv2.fillPoly(mk,[np.int32([(470,545),(494,560),(498,640),(548,652),(548,690),(530,690),(524,735),(500,742),(504,815),(470,822)])],1.); mk=cv2.GaussianBlur(mk,(0,0),2.5); mk[:, :472]=np.maximum(mk[:, :472],0)
pad=ref.copy(); pad[Y0:Y1,X0:X1]=t; ref=(ref*(1-mk[...,None])+pad*mk[...,None]).astype(np.uint8)
ref0=F[R]; out=[]; Hs=[]
for i,f in enumerate(F):
    if i>=R: out.append(f); continue
    k,d=orb.detectAndCompute(g(f),cv2.dilate(bg,np.ones((31,31)))); mm=[a for a,b in m.knnMatch(dr,d,k=2) if a.distance<.75*b.distance]
    H,inl=cv2.estimateAffinePartial2D(np.float32([kr[a.queryIdx].pt for a in mm]),np.float32([k[a.trainIdx].pt for a in mm]),ransacReprojThreshold=1.5); Hs.append(H)
Hs=np.array(Hs); K=np.hanning(9); K/=K.sum(); Hp=np.pad(Hs,((4,4),(0,0),(0,0)),mode='edge'); S=np.stack([(Hp[i:i+9]*K[:,None,None]).sum(0) for i in range(len(Hs))])
for i in range(R):
    f=F[i]; pl=cv2.warpAffine(ref,S[i],(704,1280),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); w=cv2.warpAffine(W,S[i],(704,1280))
    b,gr,r=[f[...,j].astype(int) for j in range(3)]
    occ=((gr>=r-4)&(gr>b+12))|((b>r+25)&(gr>r+5))            # leaves, blue shirt
    occ[:, :]&=True; occ=cv2.dilate(cv2.morphologyEx(occ.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3))),np.ones((5,5))).astype(np.float32)
    w=w*(1-occ); w=cv2.GaussianBlur(cv2.erode(w,np.ones((3,3))),(0,0),1.6)*np.clip((R-i)/8,0,1); w=w[...,None]
    out.append(0) if 0 else None; F[i]=(f*(1-w)+pl*w).round().astype(np.uint8)
print(S[0],S[40]); p=subprocess.Popen('ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 704x1280 -r 24 -i - -c:v libx264 -crf 8 -pix_fmt yuv444p -vf scale=out_color_matrix=bt709 -colorspace bt709 -color_primaries bt709 -color_trc bt709 gen/vid/backw.mp4'.split(),stdin=subprocess.PIPE); p.communicate(np.stack(F).tobytes())
