"""Automated technical QC: python qc.py N"""
import sys,subprocess,json,re
from lib import ROOT,timing
def sh(*a): r=subprocess.run(a,capture_output=True,text=True);return r.stdout+r.stderr
n=int(sys.argv[1]);f=f'{ROOT}/Final_Videos/{n:02d}_Viral_Video.mp4'
j=json.loads(subprocess.run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',f],capture_output=True,text=True).stdout);v=[s for s in j['streams'] if s['codec_type']=='video'][0];a=[s for s in j['streams'] if s['codec_type']=='audio'][0]
o=sh('ffmpeg','-hide_banner','-i',f,'-vf','blackdetect=d=0.04:pix_th=0.06,freezedetect=n=0.0006:d=1.0','-af','ebur128=peak=true,silencedetect=n=-50dB:d=0.6','-f','null','-')
S=o[o.rindex('Summary:'):]
r=dict(size=f"{v['width']}x{v['height']}",codec=v['codec_name'],pix=v['pix_fmt'],fps=v['r_frame_rate'],audio=f"{a['codec_name']} {a['sample_rate']} {a['channels']}ch",dur=float(j['format']['duration']),MB=round(int(j['format']['size'])/1e6,1),LUFS=float(re.search(r'I:\s+(-?[\d.]+)',S)[1]),peak=float(re.search(r'Peak:\s+(-?[\d.]+)',S)[1]),black=re.findall(r'black_start:\S+ black_end:\S+',o),freeze=re.findall(r'freeze_start: \S+|freeze_duration: \S+',o),silence=re.findall(r'silence_start: \S+|silence_duration: \S+',o))
t=timing(n);r['vo_end']=round(t['dur'],2);r['wpm']=round(len(t['words'])/t['dur']*60)
ok=r['size']=='1080x1920' and r['codec']=='h264' and a['codec_name']=='aac' and a['sample_rate']=='48000' and not r['black'] and -15.5<r['LUFS']<-12.5 and r['peak']<=-.5 and r['vo_end']<=r['dur']+.35
r['PASS']=ok;print(json.dumps(r,indent=1));json.dump(r,open(f'{ROOT}/Analytics/qc_{n:02d}.json','w'),indent=1)
