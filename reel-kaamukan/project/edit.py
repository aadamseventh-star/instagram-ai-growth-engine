# assemble the clean picture: 1080x1920 @24. usage edit.py out.mp4 [t0 t1]
import numpy as np,subprocess,sys,cv2,os
FPS=24; DUR=61.8; W,H=1080,1920; V='../gen/vid/'
# name, src, source in, source out, film in, film out, zoom a->b, focus x,y
E=[('mir','clips/A.mp4',.0,3.0,0,4.7,1.0,1.0,.5,.4),
('gate','clips/A.mp4',3.08,8.28,4.7,9.9,1.0,1.0,.5,.5),
('meet','clips/A.mp4',9.35,12.9,9.9,13.45,1.0,1.0,.5,.5),
('him',V+'him_43.mp4',.05,1.95,13.45,15.35,1.0,1.02,.5,.35),
('her',V+'her_43.mp4',.0,3.0,15.35,20.1,1.0,1.03,.45,.35),
('jas',V+'jas_43.mp4',.0,3.0,20.1,25.45,1.0,1.06,.5,.25),
('rew','clips/A.mp4',8.65,3.1,25.45,27.35,1.0,1.0,.5,.5),
('side',V+'side_43.mp4',1.85,.0,27.35,29.5,1.0,1.0,.5,.5),
('back',V+'backw.mp4',.0,3.8,29.5,34.2,1.0,1.02,.5,.5),
('photo','../gen/still/photo_f.png',.0,0.01,34.2,38.55,1.0,1.16,.5,.38),
('forgot',V+'forgot_43.mp4',.0,3.0,38.55,45.35,1.0,1.10,.45,.42),
('rings',V+'rings_43.mp4',.0,1.65,45.35,47.7,1.0,1.05,.5,.5),
('prom',V+'promb_7.mp4',.0,2.3,47.7,50.95,1.0,1.04,.5,.3),
('rain',V+'rain_43.mp4',.0,2.5,50.95,53.65,1.0,1.0,.5,.5),
('mir2','clips/A.mp4',1.3,3.0,53.65,56.6,1.05,1.10,.5,.33),
('end',V+'end_43.mp4',.0,3.0,56.6,DUR,1.06,1.0,.5,.45)]
E=eval(os.environ['EDL']) if 'EDL' in os.environ else E
def load(f):
    w,h=map(int,subprocess.run(f'ffprobe -v error -select_streams v -show_entries stream=width,height -of csv=p=0:s=x {f}',shell=True,capture_output=True,text=True).stdout.strip().split('x'))
    return np.frombuffer(subprocess.run(f'ffmpeg -v error -i {f} -f rawvideo -pix_fmt bgr24 -',shell=True,capture_output=True).stdout,np.uint8).reshape(-1,h,w,3)
T0,T1=(float(sys.argv[2]),float(sys.argv[3])) if len(sys.argv)>3 else (0,DUR)
ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','medium','-crf','14','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',sys.argv[1]],stdin=subprocess.PIPE)
R=np.random.default_rng(7); M=R.random((46,6)); cache={}; grain=[cv2.GaussianBlur(R.standard_normal((H//2,W//2)).astype(np.float32),(0,0),.8) for _ in range(6)]
dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
def at(a,x):            # motion-compensated frame at fractional position
    x=min(max(x,0),len(a)-1); i=int(x); f=x-i
    if f<.04 or i+1>=len(a): return a[i]
    if f>.96: return a[i+1]
    p,q=a[i],a[i+1]; gp,gq=[cv2.cvtColor(z,cv2.COLOR_BGR2GRAY) for z in(p,q)]; F=dis.calc(gp,gq,None); B=dis.calc(gq,gp,None); h,w=gp.shape; X,Y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32))
    u=cv2.remap(p,X-f*F[...,0],Y-f*F[...,1],cv2.INTER_LINEAR,borderMode=1); v=cv2.remap(q,X-(1-f)*B[...,0],Y-(1-f)*B[...,1],cv2.INTER_LINEAR,borderMode=1); return cv2.addWeighted(u,1-f,v,f,0)
for n in range(int(round(T0*FPS)),int(round(T1*FPS))):
    t=n/FPS; s=[e for e in E if e[4]<=t+1e-6][-1]; nm,src,a0,a1,t0,t1,z0,z1,fx,fy=s
    if src not in cache: cache.clear(); cache[src]=load(src)
    a=cache[src]; k=(t-t0)/(t1-t0); im=at(a,(a0+(a1-a0)*k)*24-(1 if a1<a0 else 0)); h,w=im.shape[:2]
    e=k*k*(3-2*k)*.5+k*.5; sc=max(W/w,H/h)*(z0+(z1-z0)*e)*1.003; ox=(w*sc-W)*fx; oy=(h*sc-H)*fy
    im=cv2.warpAffine(im,np.float32([[sc,0,-ox],[0,sc,-oy]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=1).astype(np.float32)
    if nm=='photo': im*=1+.05*np.sin(t*1.1)+.03*np.sin(t*2.3)
    im+=.35*(im-cv2.GaussianBlur(im,(0,0),1.6))
    if nm in('rew','side'):   # rewinding tape
        im[...,2]=np.roll(im[...,2],9,1); im[...,0]=np.roll(im[...,0],-9,1); g=im.mean(2,keepdims=True); im=im*.72+g*.24+6
        for j in range(3):
            y=int((n*(97+61*j)+j*700)%H); hh=26+20*j; b=im[y:y+hh]; im[y:y+hh]=np.roll(b,(18,-26,40)[j],1)*.85+38
        im[::4]*=.90
        if (t-t0)<.09: im=im*.6+90
    elif nm=='photo' and 0: pass
    elif nm not in('rain','rings'):  # dust in the light
        ov=np.zeros((H//4,W//4),np.float32); night=nm in('forgot','prom')
        for m in M[:18 if night else 46]:
            x=(m[0]*1.2-.1+.02*np.sin(t*.5+m[2]*9)+t*.008*(m[3]-.3))%1.1*W/4; y=(m[1]-t*.012*(m[4]+.3))%1*H/4*.8; cv2.circle(ov,(int(x*16),int(y*16)),int((.5+m[5]*1.0)*16),float((.5+.5*np.sin(t*1.3+m[2]*20))*(.25+m[3]*.4)),-1,cv2.LINE_AA,4)
        ov=cv2.resize(cv2.GaussianBlur(ov,(0,0),1.1),(W,H),interpolation=cv2.INTER_LINEAR); im+=ov[...,None]*np.float32([95,165,225])*(.5 if night else .8)
    gr=cv2.resize(grain[n%6],(W,H),interpolation=cv2.INTER_LINEAR); im+=gr[...,None]*3.2
    if n==0: yy,xx=np.mgrid[0:H,0:W]; 
    if 'vg' not in globals(): yy,xx=np.mgrid[0:H,0:W].astype(np.float32); vg=1-.20*np.clip(((xx/W-.5)**2*2.2+(yy/H-.47)**2*1.7)*1.35,0,1)[...,None]
    im*=vg; d=min(1,(DUR-t)/.35) if t>DUR-.35 else 1; im*=.55+.45*d
    ff.stdin.write(np.clip(im,0,255).astype(np.uint8).tobytes())
ff.stdin.close(); ff.wait()
