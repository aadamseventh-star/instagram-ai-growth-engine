# tight.py <film>: shorter cut from the clean master. Cuts sit on shot changes, between spoken lines; captions re-timed.
import sys,json,os,subprocess as sp,re
K={'f3-nozzle':[(0,2.52),(6.40,12.60),(14.82,99)],
'f4-golf':[(0,3.25),(4.80,9.50),(11.45,99)],
'f5-space':[(0,12.66),(15.48,24.86),(31.05,99)],
'f6-bearing':[(0,3.0),(5.80,19.60),(22.85,99)]}
f=sys.argv[1]; T=f+'-tight'; W=json.load(open(f'{f}/audio/vo.words.json'))
D=float(sp.check_output(['ffprobe','-v','error','-show_entries','stream=duration','-select_streams','v','-of','csv=p=0',f'out/{f}-clean.mp4']))
R=[(round(a*30)/30,min(round(b*30)/30,D)) for a,b in K[f]]
os.makedirs(T+'/audio',exist_ok=True); os.makedirs(T+'/src',exist_ok=True); N=[];o=0
for a,b in R:
    for w in W:
        if a<=(w['s']+w['e'])/2<b:
            if w['s']<a-.02 or w['e']>b+.02: print('CLIPPED WORD',w,a,b)
            N.append({**w,'s':max(w['s'],a)-a+o,'e':min(w['e'],b)-a+o})
    o+=b-a
json.dump(N,open(T+'/audio/vo.words.json','w')); open(T+'/src/shots.js','w').write(f'export const DURATION = {o:.3f};')
print(T,round(o,2),' '.join(w['w'] for w in N))
sp.run(['python3','caps.py',T],check=True)
g=''.join(f'[0:v]trim=start_frame={round(a*30)}:end_frame={round(b*30)},setpts=PTS-STARTPTS[v{i}];[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={b-a-.012}:d=0.012[a{i}];' for i,(a,b) in enumerate(R))
g+=''.join(f'[v{i}][a{i}]' for i in range(len(R)))+f'concat=n={len(R)}:v=1:a=1[v][a];[v]fps=30,ass={T}/captions.ass:fontsdir=fonts[o]'
q=[x for x in '-color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -pix_fmt yuv420p'.split()]
sp.run(['ffmpeg','-y','-v','error','-i',f'out/{f}-clean.mp4','-filter_complex',g,'-map','[o]','-map','[a]','-c:v','libx264','-preset','fast','-crf','17','-maxrate','16M','-bufsize','24M','-profile:v','high','-g','30',*q,'-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart',f'out/{T}.mp4'],check=True)
