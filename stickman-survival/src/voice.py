# Narration (Kokoro, Apache-2.0, runs offline) + caption timing from speech recognition.
# python3 voice.py <model_dir> <work_dir>   -> work/<v>_voice.wav and src/<v>.beats.js
import json,sys,re,glob,difflib,os,numpy as np,soundfile as sf,sherpa_onnx
from kokoro_onnx import Kokoro
from scipy.signal import resample_poly
M,W=sys.argv[1:3];H=os.path.dirname(os.path.abspath(__file__));S=json.load(open(H+'/scripts.json'));os.makedirs(W,exist_ok=True)
VOICE={'car':('am_michael',1.12),'sand':('am_michael',1.1),'tilly':('af_heart',1.04),'crowd':('am_michael',1.1)}
k=Kokoro(M+'/kokoro-v1.0.onnx',M+'/voices-v1.0.bin');g=lambda p:[f for f in glob.glob(M+'/asr/*/'+p) if 'int8' not in f][0]
asr=sherpa_onnx.OfflineRecognizer.from_transducer(encoder=g('encoder*'),decoder=g('decoder*'),joiner=g('joiner*'),tokens=g('tokens.txt'),num_threads=4)
cap=lambda c:c.split('~')[0]
say=lambda c:c.split('~')[-1].replace('|',' ')
norm=lambda s:re.sub(r"[^A-Z' ]",' ',s.upper().replace('-',' ')).split()
for v in (sys.argv[3].split(',') if len(sys.argv)>3 else S):
    out=[];beats=[];T=0
    for bi,chs in enumerate(S[v]):
        txt=' '.join(say(c) for c in chs);a,sr=k.create(txt,voice=VOICE[v][0],speed=VOICE[v][1],lang='en-us')
        nz=np.where(np.abs(a)>.01)[0];a=a[max(0,nz[0]-480):nz[-1]+1900]
        st=asr.create_stream();st.accept_waveform(16000,np.pad(resample_poly(a,2,3),(3200,6400)));asr.decode_stream(st);r=st.result
        words=[];
        for tk,ts in zip(r.tokens,r.timestamps):
            if tk.startswith((' ','▁')) or not words:words.append([tk.strip(' ▁'),max(0,ts-.2)])
            else:words[-1][1:]=[words[-1][1]];words[-1][0]+=tk
        ref=[(w,i) for i,c in enumerate(chs) for w in norm(say(c))];sm=difflib.SequenceMatcher(None,[w for w,_ in ref],[w[0] for w in words],False)
        mp={}
        for x,y,n in sm.get_matching_blocks():
            for q in range(n):mp[x+q]=words[y+q][1]
        d=len(a)/sr;L=len(ref);starts=[]
        for i in range(len(chs)):
            f=next(j for j,(w,c) in enumerate(ref) if c==i);
            if f in mp:starts.append(mp[f]);continue
            p=[j for j in mp if j<f];q=[j for j in mp if j>f];x0=(p[-1],mp[p[-1]]) if p else (0,0);x1=(q[0],mp[q[0]]) if q else (L,d)
            starts.append(x0[1]+(x1[1]-x0[1])*(f-x0[0])/max(1,x1[0]-x0[0]))
        starts[0]=0;gap=.22;D=round((d+gap)*60)/60
        beats.append(dict(a=round(T,4),d=round(D,4),k=[round(max(0,s-.06),3) for s in starts],c=[cap(c) for c in chs]))
        out.append(np.pad(a,(0,max(0,int(D*sr)-len(a))))[:int(round(D*sr))]);T+=D
        hyp=' '.join(w[0] for w in words)
        if ' '.join(w for w,_ in ref)!=hyp:print(v,bi,'| REF',' '.join(w for w,_ in ref),'| HEARD',hyp)
    sf.write(f'{W}/{v}_voice.wav',np.concatenate(out),24000);open(f'{H}/{v}.beats.js','w').write('const BEATS='+json.dumps(beats,ensure_ascii=False)+';\n');print(v,round(T,2),'s',len(beats),'beats')
