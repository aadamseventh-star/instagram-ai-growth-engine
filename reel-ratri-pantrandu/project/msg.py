import cv2,numpy as np,subprocess
S=cv2.imread('../gen/still/msg2_7.png'); hsv=cv2.cvtColor(S,cv2.COLOR_BGR2HSV); w=((hsv[...,2]>232)&(hsv[...,1]<38)).astype(np.uint8); n,l,st,_=cv2.connectedComponentsWithStats(w); i=1+np.argmax(st[1:,4]); w=(l==i).astype(np.uint8); w=cv2.morphologyEx(w,cv2.MORPH_CLOSE,np.ones((5,5)))
# screen quad from straight sides: left, right, top, bottom edge line fits
ys,xs=np.where(w); P=np.stack([xs,ys],1).astype(np.float32); r=cv2.minAreaRect(P); q=cv2.boxPoints(r); q=q[np.argsort(q[:,1])]; t=sorted(q[:2].tolist()); b=sorted(q[2:].tolist()); Q=np.float32([t[0],t[1],b[1],b[0]]); print(Q,w.sum())
U=[cv2.imread(f'ui{k}.png') for k in(0,1)]; H=cv2.getPerspectiveTransform(np.float32([[0,0],[600,0],[600,1230],[0,1230]]),Q); m=cv2.GaussianBlur(w.astype(np.float32),(0,0),.9)[...,None]
L=[cv2.warpPerspective(u,H,(704,1280),flags=cv2.INTER_AREA).astype(np.float32)*m+S*(1-m) for u in U]
off=S.astype(np.float32)*np.float32([.50,.38,.33]); off=off*(1-m)+np.float32([26,17,13])*m; sheen=np.zeros(S.shape[:2],np.float32)
p=subprocess.Popen('ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 704x1280 -r 24 -i - -c:v libx264 -crf 8 -pix_fmt yuv444p -vf scale=out_color_matrix=bt709 -colorspace bt709 -color_primaries bt709 -color_trc bt709 ../gen/vid/msg.mp4'.split(),stdin=subprocess.PIPE)
for f in range(116):
    t=f/24; a=np.clip((t-1.3)/.10,0,1); k=np.clip((t-1.42)/.16,0,1); im=off*(1-a)+(L[0]*(1-k)+L[1]*k)*a
    if 1.3<t<2.0: dx=3*np.sin(t*165)*np.exp(-(t-1.3)*3); im=cv2.warpAffine(im,np.float32([[1,0,dx],[0,1,dx*.5]]),(704,1280),borderMode=1)
    p.stdin.write(im.clip(0,255).astype(np.uint8).tobytes())
    if f==90: cv2.imwrite('../gen/h.jpg',im)
p.stdin.close(); p.wait()
