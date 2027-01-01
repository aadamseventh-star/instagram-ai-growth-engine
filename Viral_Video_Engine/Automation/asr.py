"""Blind intelligibility check: transcribes the FINAL mix and compares with the script."""
import sys,difflib,re,subprocess,numpy as np
from faster_whisper import WhisperModel
from lib import ROOT,timing
m=WhisperModel('/opt/vve/wh',compute_type='int8',cpu_threads=4)
for n in map(int,sys.argv[1:]):
    s,_=m.transcribe(np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{ROOT}/Final_Videos/{n:02d}_Viral_Video.mp4','-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32),word_timestamps=True,condition_on_previous_text=False);w=[x for q in s for x in q.words]
    f=lambda x:re.sub(r'[^a-z0-9 ]','',x.lower().replace('-',' ')).split();a=f(' '.join(x[0] for x in timing(n)['words']));b=f(' '.join(x.word for x in w))
    print(n,'match %.2f'%difflib.SequenceMatcher(None,a,b).ratio());print('  heard:',' '.join(b))
    T=timing(n)['words'];g={};off=[]
    sm=difflib.SequenceMatcher(None,[f(x[0])[0] if f(x[0]) else '' for x in T],[f(x.word)[0] if f(x.word) else '' for x in w])
    for i,j,k in sm.get_matching_blocks():
        for q in range(k): off.append(w[j+q].start-T[i+q][1])
    off.sort();print('  caption sync median %.3fs, p95 abs %.3fs'%(off[len(off)//2],sorted(map(abs,off))[int(len(off)*.95)]))
