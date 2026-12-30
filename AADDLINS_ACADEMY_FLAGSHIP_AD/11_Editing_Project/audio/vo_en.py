# English narration, Kokoro multi-lang v1.0 (Apache-2.0) through sherpa-onnx. usage: vo_en.py <kokoro_dir>
import json,sys,os,sherpa_onnx as so,soundfile as sf
d=sys.argv[1];h=os.path.dirname(os.path.abspath(__file__))
t=so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(kokoro=so.OfflineTtsKokoroModelConfig(model=d+'/model.onnx',voices=d+'/voices.bin',tokens=d+'/tokens.txt',data_dir=d+'/espeak-ng-data',dict_dir=d+'/dict',lexicon=d+'/lexicon-gb-en.txt,'+h+'/lexicon_brand.txt'),num_threads=1)))
V={'f':21,'m':26} # bf_emma, bm_george
import numpy as np
PH={'E2':(["For some, time is the obstacle.","For some, it is circumstance.","And some simply don't know where to begin."],[0,2.35,4.5]),
    'E4':(["Free mock tests.","Previous question papers.","Current affairs.","A study timetable made for you.","All in one place."],[0,2.2,4.2,5.75,8.0]),
    'E6':(["A small step forward, every day.","And every step takes you closer to your dream."],[0,2.4]),'E8':(["Learn with ease.","Win with confidence."],[0,1.3])}
def say(v,s):
    a=t.generate(s.replace("Aaddlin's",'aadlins'),sid=V[v],speed=.84);x=np.array(a.samples);w=np.where(np.abs(x)>.012)[0];return x[max(0,w[0]-1200):w[-1]+2400],a.sample_rate
for k,(v,s) in json.load(open(h+'/lines_en.json')).items():
    tx,off=PH.get(k,([s],[0]));P=[say(v,x) for x in tx];sr=P[0][1];o=np.zeros(max(int(f*sr)+len(p[0]) for p,f in zip(P,off)))
    for p,f in zip(P,off):i=int(f*sr);o[i:i+len(p[0])]+=p[0]
    sf.write(f'{h}/vo_en/{k}.wav',o,sr);print(k,round(len(o)/sr,2),[round(len(p[0])/sr,2) for p in P],flush=True)
