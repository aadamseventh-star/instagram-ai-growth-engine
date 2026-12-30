"""Mux, subtitle and encode deliverables.  finish.py <rendered_dir> <out_dir> [name-filter]"""
import json,sys,os,subprocess as sp,soundfile as sf,concurrent.futures as cf
H=os.path.dirname(os.path.abspath(__file__));P=H+'/..';RD,OUT=sys.argv[1:3];FLT=sys.argv[3] if len(sys.argv)>3 else ''
CUTS=json.loads(sp.check_output(['node','--input-type=module','-e',f"import('{P}/film/cuts.js').then(m=>console.log(JSON.stringify(m.CUTS)))"]))
ML=json.load(open(P+'/audio/lines.json'));EN=json.load(open(P+'/audio/lines_en.json'));SPL=json.load(open(P+'/audio/splits.json')) if os.path.exists(P+'/audio/splits.json') else {}
ENC={'E2':["For some, time is the obstacle.","For some, it is circumstance.","And some simply don't know where to begin."],'E4':["Free mock tests.","Previous question papers.","Current affairs.","A study timetable made for you.","All in one place."],'E6':["A small step forward, every day.","And every step takes you closer to your dream."],'E8':["Learn with ease.","Win with confidence."],'E5':["The questions you got wrong come back,","for you to practise again."]}
def caps(cut,lang):
    c=CUTS[cut];en=c.get('lang')=='en';r=[]
    for i,t in c['vo']:
        f=f"{P}/audio/vo_{'en' if en else 'ml'}/{i}.wav";d=sf.info(f).duration
        tx=ENC.get(i,[EN[i][1]]) if en else ML[i][1 if lang=='ml' else 2]
        if not en and lang=='ml' and i=='L1':tx=[' '.join(tx)]
        w=[len(x)+4 for x in tx];b=[0]
        if i in SPL and len(SPL[i])==len(tx)-1:b+=[x/d for x in SPL[i]]
        else:
            for x in w[:-1]:b.append(b[-1]+x/sum(w))
        b.append(1)
        for x,a,z in zip(tx,b,b[1:]):r.append([t+a*d,t+z*d,x,i])
    for a,b in zip(r,r[1:]):a[1]=min(a[1]+.15,b[0]) if b[0]>=a[1]-.01 else b[0]
    return r
ts=lambda t:'%02d:%02d:%02d,%03d'%(t//3600,t//60%60,t%60,round(t%1*1000)%1000)
def srt(cut,lang,f):open(f,'w',encoding='utf-8').write('\n'.join(f'{n}\n{ts(a)} --> {ts(b)}\n{x}\n' for n,(a,b,x,_) in enumerate(caps(cut,lang),1)))
A,B='12_Final_Advertisements','13_Social_Media_Versions'
# name, folder, cut, aspect, scale, subtitle, crf, maxrate(M)
J=[]
def add(n,fo,c,a,s=1,subs=('',),crf=18,mr=9):
    for x in subs:J.append((n+({'':'_CleanMaster','ml':'_Malayalam-Subtitles','en':'_English-Subtitles'}[x]),fo,c,a,s,x,crf+(1 if x else 0),6.5 if x else mr))
add('Aaddlins_A_Flagship_60s_Malayalam_16x9_4K',A,'A60','16x9',2,('',),20,11)
add('Aaddlins_A_Flagship_60s_Malayalam_16x9_1080p',A,'A60','16x9',1,('','ml','en'))
add('Aaddlins_B_InstagramReel_60s_Malayalam_9x16',B,'A60','9x16',1,('','ml','en'))
add('Aaddlins_C_PerformanceAd_30s_Malayalam_9x16',B,'C30','9x16',1,('','ml','en'))
add('Aaddlins_D_ExtendedCut_80s_Malayalam_16x9',A,'D80','16x9',1,('','ml','en'))
add('Aaddlins_E_English_56s_16x9',A,'E60','16x9',1,('','en'))
add('Aaddlins_E_English_56s_9x16',B,'E60','9x16',1,('','en'))
add('Aaddlins_F_Cutdown_15s_Malayalam_9x16',B,'P15','9x16',1,('','ml'));add('Aaddlins_F_Cutdown_15s_Malayalam_16x9',B,'P15','16x9')
add('Aaddlins_F_Bumper_6s_Malayalam_9x16',B,'P6','9x16');add('Aaddlins_F_Bumper_6s_Malayalam_16x9',B,'P6','16x9')
J.append(('Aaddlins_G_WhatsApp_30s_Malayalam_9x16_SmallFile',B,'C30','9x16',.667,'ml',23,3))
J=[j for j in J if FLT in j[0]]
TMP=RD+'/caps';os.makedirs(TMP,exist_ok=True);cards=[]
for n,fo,c,a,s,x,crf,mr in J:
    if x:
        w,h=(1920,1080) if a=='16x9' else (1080,1920)
        for k,(t0,t1,tx,i) in enumerate(caps(c,x)):
            if (x=='ml' and i in('L4','L4a','L5','L7','L8','L9','L10')) or i in('E4','E5','E7','E9'):continue   # already on screen as large type
            cards.append(dict(id=f'{c}_{a}_{x}_{k}',w=w,h=h,text=tx,end=i in('L7','L8','L9','L10','E8'),t=(t0,t1)))
json.dump(cards,open(TMP+'/jobs.json','w'));
if cards:sp.check_call(['node',H+'/captions.cjs',TMP+'/jobs.json',TMP])
def go(j):
    n,fo,c,a,s,x,crf,mr=j;src=f"{RD}/{c}_{a}_{max(1,int(s))}.mp4";o=f'{OUT}/{fo}/{n}.mp4';os.makedirs(os.path.dirname(o),exist_ok=True)
    cs=[k for k in {q['id']:q for q in cards}.values() if k['id'].startswith(f'{c}_{a}_{x}_')] if x else [];cmd=['ffmpeg','-y','-v','error','-i',src,'-i',f'{P}/audio/stems/{c}_MIX.wav'];fg='[0:v]null[v0]'
    for k,q in enumerate(cs):
        cmd+=['-i',f"{TMP}/{q['id']}.png"];fg+=f";[v{k}][{k+2}:v]overlay=enable='between(t,{q['t'][0]:.3f},{q['t'][1]-.001:.3f})'[v{k+1}]"
    fg+=f";[v{len(cs)}]"+('scale=720:1280:flags=lanczos,' if s<1 else '')+'format=yuv420p[o]'
    cmd+=['-filter_complex',fg,'-map','[o]','-map','1:a','-r','24','-fps_mode','cfr','-c:v','libx264','-profile:v','high','-preset','fast','-threads','2','-crf',str(crf),'-maxrate',f'{mr}M','-bufsize',f'{int(mr*2000)}k','-g','48','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv','-c:a','aac','-aac_coder','fast','-b:a','128k' if s<1 else '256k','-ar','48000','-ac','2','-movflags','+faststart','-metadata',"title=Aaddlin's Academy",o]
    sp.check_call(cmd);return f'{n} {os.path.getsize(o)/1e6:.1f} MB'
with cf.ThreadPoolExecutor(2) as ex:
    for r in ex.map(go,J):print(r,flush=True)
if not FLT:
    os.makedirs(OUT+'/03_Scripts/subtitles',exist_ok=True)
    for c,nm in(('A60','A-B_Flagship_60s'),('C30','C-G_Performance_30s'),('D80','D_Extended_80s'),('P15','F_Cutdown_15s'),('P6','F_Bumper_6s')):
        for l in('ml','en'):srt(c,l,f'{OUT}/03_Scripts/subtitles/{nm}_{l}.srt')
    srt('E60','en',f'{OUT}/03_Scripts/subtitles/E_English_56s_en.srt')
