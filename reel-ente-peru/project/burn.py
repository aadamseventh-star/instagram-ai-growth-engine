# overlay timed caption PNGs on the clean picture; usage burn.py out.mp4 [clean]
import numpy as np, json, subprocess, sys
from PIL import Image
CY,HB=1400,340; caps=json.load(open('caps.json')); im=[np.asarray(Image.open(f'cp/{i:02d}.png').convert('RGBA')) for i in range(len(caps))]; im=[np.pad(p,((165,55) if c['id']=='14' else (0,220),(0,0),(0,0))) for p,c in zip(im,caps)]; HB=560 # dance captions sit below her feet
nf=int(subprocess.run('ffprobe -v error -count_packets -show_entries stream=nb_read_packets -of csv=p=0 clean_v.mp4',shell=True,capture_output=True,text=True).stdout)
ff=subprocess.Popen(['ffmpeg','-v','error','-y','-i','clean_v.mp4','-f','rawvideo','-pix_fmt','rgba','-s',f'1080x{HB}','-r','30','-i','-','-i','mix.wav','-filter_complex',f'[0:v][1:v]overlay=0:1230:format=auto:shortest=0,format=yuv420p[v]','-map','[v]','-map','2:a','-frames:v',str(nf),'-c:v','libx264','-preset','medium','-crf','18','-maxrate','14M','-bufsize','20M','-profile:v','high','-level','4.2','-g','60','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart',sys.argv[1]],stdin=subprocess.PIPE)
blank=np.zeros((HB,1080,4),np.uint8).tobytes()
for f in range(nf):
    t=f/30; o=blank
    for c,p in zip(caps,im):
        if c['a']<=t<c['b']:
            a=min(1,(t-c['a'])/.16+.25 if t>.05 and c['a']>.4 else 1,(c['b']-t)/.12); dy=int(round(12*(1-min(1,(t-c['a'])/.22))**2)); q=np.roll(p,dy,0).copy(); q[...,3]=(q[...,3]*max(0,a)).astype(np.uint8); o=q.tobytes(); break
    ff.stdin.write(o)
ff.stdin.close(); ff.wait()
