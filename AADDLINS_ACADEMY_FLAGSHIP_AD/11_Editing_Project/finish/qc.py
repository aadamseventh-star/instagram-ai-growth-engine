"""Measure every deliverable: qc.py <project folder> -> 16_Quality_Control/Technical_Measurements.csv"""
import sys,glob,json,re,csv,subprocess as sp,os,concurrent.futures as cf
P=sys.argv[1]
def one(f):
    i=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',f]));v=[s for s in i['streams'] if s['codec_type']=='video'][0];a=[s for s in i['streams'] if s['codec_type']=='audio'][0]
    e=sp.run(['ffmpeg','-hide_banner','-nostats','-i',f,'-vf','scale=480:-2,blackdetect=d=0.1:pix_th=0.06:pic_th=0.98,freezedetect=n=-60dB:d=1','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
    s=e[e.rindex('Summary:'):];g=lambda r:re.search(r,s).group(1)
    return dict(file=os.path.basename(f),size_MB=round(os.path.getsize(f)/1e6,1),seconds=round(float(i['format']['duration']),2),video=v['codec_name'],width=v['width'],height=v['height'],fps=v['avg_frame_rate'],colour=v.get('color_space'),audio=a['codec_name'],rate=a['sample_rate'],channels=a['channels'],LUFS=g(r'I:\s+(-?[\d.]+)'),true_peak_dBTP=g(r'Peak:\s+(-?[\d.]+)'),black_sections=' '.join(re.findall(r'black_start:([\d.]+)',e)) or 'none',frozen_sections=' '.join(re.findall(r'freeze_start: ([\d.]+)',e)) or 'none')
fs=sorted(glob.glob(P+'/1[23]_*/*.mp4'));R=list(cf.ThreadPoolExecutor(4).map(one,fs));w=csv.DictWriter(open(P+'/16_Quality_Control/Technical_Measurements.csv','w'),R[0].keys());w.writeheader();w.writerows(R)
for r in R:print(*r.values(),sep=' | ')
