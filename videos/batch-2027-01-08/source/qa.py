# qa.py <film>: decode, probe, freeze/black/flicker, loudness, caption timing, loop frames, contact sheet
import sys,subprocess as sp,json,re,numpy as np,os
os.chdir('/tmp/claude-0/s/510326902615/scratchpad/b6'); f=sys.argv[1]; bad=[]
S=[float(x) for x in re.findall(r'start: ([\d.]+)',open(f'{f}/src/shots.js').read())]; D=float(re.search(r'DURATION = ([\d.]+)',open(f'{f}/src/shots.js').read())[1])
for k in('clean','youtube','instagram'):
    p=f'out/{f}-{k}.mp4'; j=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',p])); v,a=j['streams']
    ok=(v['width'],v['height'],v['r_frame_rate'],v['avg_frame_rate'],v['pix_fmt'],v['codec_name'],v.get('color_space'),v.get('color_transfer'),a['codec_name'],a['sample_rate'])==(1080,1920,'30/1','30/1','yuv420p','h264','bt709','bt709','aac','48000')
    e=sp.run(['ffmpeg','-v','error','-i',p,'-f','null','-'],capture_output=True,text=True).stderr
    top=open(p,'rb').read(2000000); fast=top.find(b'moov')<top.find(b'mdat') if b'mdat' in top else False
    print(k,'probe',ok,'decode errors',len(e),'faststart',fast,'frames',v['nb_frames'],'dur v/a %.2f/%.2f'%(float(v['duration']),float(a['duration'])),'%.1f MB'%(int(j['format']['size'])/1e6))
    if not ok or e or not fast or abs(int(v['nb_frames'])-int(D*30))>1: bad.append(k)
w=108; h=192; raw=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',f'out/{f}-clean.mp4','-vf',f'scale={w}:{h}','-pix_fmt','gray','-f','rawvideo','-']),np.uint8).reshape(-1,h,w).astype(float)
d=np.abs(np.diff(raw,axis=0)).mean((1,2)); m=raw.mean((1,2)); cuts=[i+1 for i in range(len(d)) if d[i]>9]; exp=[round(s*30) for s in S[1:]]
print('shots',len(S),'big changes away from planned cuts:',[round(c/30,2) for c in cuts if min(abs(c-e) for e in exp)>1]); print('planned cuts with small change:',[round(e/30,2) for e in exp if d[max(0,e-2):e+1].max()<4])
r=0; fr=[]
for i,x in enumerate(d):
    r=r+1 if x<.02 else 0
    if r==12: fr.append(round(i/30,2))
print('still for 0.4 s at',fr); print('dark frames',int((m<12).sum()),'flicker',[round(i/30,2) for i in range(1,len(m)-1) if abs(m[i]-m[i-1])>8 and abs(m[i]-m[i+1])>8 and abs(m[i+1]-m[i-1])<3]); print('last-to-first frame difference %.1f'%np.abs(raw[-1]-raw[0]).mean())
l=sp.run(['ffmpeg','-hide_banner','-i',f'out/{f}-youtube.mp4','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr.split('Summary')[-1]
I=float(re.search(r'I:\s+(-?[\d.]+)',l)[1]); P=float(re.search(r'Peak:\s+(-?[\d.]+)',l)[1]); print('loudness',I,'peak',P); bad+=['loud']*(abs(I+14)>1)+['peak']*(P>-1.5)
sp.run(['ffmpeg','-y','-v','error','-i',f'out/{f}-youtube.mp4','-vf','fps=2,scale=200:-1,tile=12x6','-frames:v','1','-q:v','3',f'{f}-qa.jpg']); print('RESULT',f,bad or 'pass')
