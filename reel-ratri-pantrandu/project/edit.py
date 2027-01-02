# assemble the clean picture: 1080x1920 @24. usage edit.py out.mp4 [t0 t1]
import numpy as np,subprocess,sys,cv2,os
FPS=24; DUR=68.208; W,H=1080,1920; V='../gen/vid/'
# name, src, source in, source out, film in, film out, zoom a->b, focus x,y
OPEN=21.70; REV=53.52
E=[('go',V+'n_gob_43.mp4',.0,3.0,0,5.1,1.0,1.10,.45,.30),
('cor',V+'n_cor_43.mp4',.0,2.0,5.1,8.15,1.0,1.06,.5,.5),
('ear',V+'n_ear_43.mp4',.0,3.0,8.15,13.35,1.0,1.14,.5,.32),
('msg',V+'msg.mp4',.0,4.75,13.35,18.1,1.0,1.16,.45,.46),
('ear2',V+'n_ear_43.mp4',1.6,3.3,18.1,20.15,1.5,1.72,.5,.27),
('push',V+'n_push_43.mp4',.0,1.15,20.15,22.95,1.0,1.18,.62,.42),
('sleep',V+'n_sleepb_43.mp4',.0,2.65,22.95,31.3,0,0,0,0),
('face',V+'n_sleepb_43.mp4',.3,2.3,31.3,34.55,1.55,1.75,.34,.55),
('soft',V+'n_softb_43.mp4',.0,2.3,34.55,40.85,1.10,1.20,.45,.35),
('tea',V+'n_tea_43.mp4',.0,2.0,40.85,44.2,1.55,1.66,.48,1.0),
('wake',V+'n_wake_43.mp4',.0,2.0,44.2,46.6,1.0,1.05,.5,.35),
('jeep',V+'n_jeep_43.mp4',.0,1.0,46.6,50.6,1.0,1.16,.4,.8),
('sal',V+'n_salb_43.mp4',.0,2.0,50.6,REV,1.0,1.10,.5,.33),
('off',V+'n_off_43.mp4',.0,2.3,REV,56.7,1.0,1.08,.5,.35),
('two',V+'n_two_43.mp4',.0,2.65,56.7,61.35,1.0,1.05,.75,.33),
('end',V+'n_end_43.mp4',.0,3.3,61.35,DUR,1.08,1.0,.5,.42)]
CAM=dict(sleep=[(0,2.6,.90,.70),(2.2,2.75,.90,.70),(4.6,1.5,.42,.58),(8.35,1.0,.5,.55)])   # time, zoom, centre x, centre y
CK=cv2.imread('clock.png',-1).astype(np.float32)
E=eval(os.environ['EDL']) if 'EDL' in os.environ else E
def load(f):
    w,h=map(int,subprocess.run(f'ffprobe -v error -select_streams v -show_entries stream=width,height -of csv=p=0:s=x {f}',shell=True,capture_output=True,text=True).stdout.strip().split('x'))
    return np.frombuffer(subprocess.run(f'ffmpeg -v error -i {f} -f rawvideo -pix_fmt bgr24 -',shell=True,capture_output=True).stdout,np.uint8).reshape(-1,h,w,3)
T0,T1=(float(sys.argv[2]),float(sys.argv[3])) if len(sys.argv)>3 else (0,DUR)
ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','medium','-crf','14','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',sys.argv[1]],stdin=subprocess.PIPE)
R=np.random.default_rng(7); M=R.random((46,6)); cache={}; n_fix=''; grain=[cv2.GaussianBlur(R.standard_normal((H//2,W//2)).astype(np.float32),(0,0),.8) for _ in range(6)]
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
    if 'n_softb' in src and n_fix!=src:   # hands drift into the bottom of this clip: keep the quiet shirt of the first frame there
        n_fix=src; a=cache[src].astype(np.float32); m=np.clip((np.arange(a.shape[1])/a.shape[1]-.625)/.05,0,1)[:,None,None]; cache[src]=np.stack([x*(1-m)+a[0]*m for x in a]).astype(np.uint8)
    a=cache[src]; k=(t-t0)/(t1-t0); im=at(a,(a0+(a1-a0)*k)*24-(1 if a1<a0 else 0)); h,w=im.shape[:2]
    e=k*k*(3-2*k)*.5+k*.5; sc=max(W/w,H/h)*(z0+(z1-z0)*e)*1.003; ox=(w*sc-W)*fx; oy=(h*sc-H)*fy
    if nm in CAM:
        K=CAM[nm]; u=t-t0; j=max(i for i,q in enumerate(K) if q[0]<=u+1e-6); p,q=K[j],K[min(j+1,len(K)-1)]; r=0 if q is p else (u-p[0])/(q[0]-p[0]); r=r*r*(3-2*r); z,cx,cy=[p[i]+(q[i]-p[i])*r for i in(1,2,3)]
        sc=max(W/w,H/h)*z*1.003; ox=min(max(cx*w*sc-W/2,0),w*sc-W); oy=min(max(cy*h*sc-H/2,0),h*sc-H)
    if nm in('go','cor','ear','msg','ear2','push'):  # unsteady hand, heartbeat
        am=1.5+2.5*min(1,t/OPEN); sc*=1.008; ox+=am*(np.sin(t*2.1)+.6*np.sin(t*3.7+1))+w*sc*.003; oy+=am*(np.sin(t*1.7+2)+.6*np.sin(t*4.3))+h*sc*.003
    im=cv2.warpAffine(im,np.float32([[sc,0,-ox],[0,sc,-oy]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=1).astype(np.float32)
    im+=.35*(im-cv2.GaussianBlur(im,(0,0),1.6))
    if nm!='msg':  # dust in the light
        ov=np.zeros((H//4,W//4),np.float32); night=nm not in('jeep','sal','off','two')
        for m in M[:18 if night else 46]:
            x=(m[0]*1.2-.1+.02*np.sin(t*.5+m[2]*9)+t*.008*(m[3]-.3))%1.1*W/4; y=(m[1]-t*.012*(m[4]+.3))%1*H/4*.8; cv2.circle(ov,(int(x*16),int(y*16)),int((.5+m[5]*1.0)*16),float((.5+.5*np.sin(t*1.3+m[2]*20))*(.25+m[3]*.4)),-1,cv2.LINE_AA,4)
        ov=cv2.resize(cv2.GaussianBlur(ov,(0,0),1.1),(W,H),interpolation=cv2.INTER_LINEAR); im+=ov[...,None]*np.float32([95,165,225])*(.5 if night else .8)
    gr=cv2.resize(grain[n%6],(W,H),interpolation=cv2.INTER_LINEAR); im+=gr[...,None]*3.2
    if n==0: yy,xx=np.mgrid[0:H,0:W]; 
    if 'vg' not in globals(): yy,xx=np.mgrid[0:H,0:W].astype(np.float32); vg=1-.20*np.clip(((xx/W-.5)**2*2.2+(yy/H-.47)**2*1.7)*1.35,0,1)[...,None]
    if OPEN-.05<t<23.6: f=np.interp(t,[OPEN-.05,22.75,22.95,23.6],[0,.55,.92,0]); im=im*(1-f)+np.float32([170,222,255])*f     # door light floods the lens
    if REV<=t<REV+.5: f=.75*(1-(t-REV)/.5)**2; im=im*(1-f)+np.float32([205,238,255])*f
    if t<4.9 or t>DUR-2.3: f=np.clip(min(t/.01+1,(4.9-t)/.5) if t<4.9 else (t-DUR+2.3)/.5,0,1)*(.94+.06*np.sign(np.sin(t*6.28))); k4=CK[...,3:]/255*f; im[190:410]=im[190:410]*(1-k4)+CK[...,:3]*k4
    im*=vg; d=min(1,(DUR-t)/.35) if t>DUR-.35 else 1; im*=.55+.45*d
    ff.stdin.write(np.clip(im,0,255).astype(np.uint8).tobytes())
ff.stdin.close(); ff.wait()
