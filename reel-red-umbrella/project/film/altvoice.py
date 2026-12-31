# alternative voices, each phrase fitted to the timing of the finished film
import certifi; certifi.where=lambda:"/root/.ccr/ca-bundle.crt"
import asyncio,edge_tts,json,sys,re,os,subprocess,numpy as np
sys.path.insert(0,'film'); from script import L
src=open('film/tts.py').read(); ns={}; exec(src[src.index('def dir_'):src.index('async def one')],ns); dir_=ns['dir_']
from voice import load,chain,SR; from scipy.io import wavfile
name,vid=sys.argv[1],sys.argv[2]; os.makedirs(f'alt/{name}',exist_ok=True)
v2=open('film/voice2.py').read(); exec(v2[v2.index('def phrases'):v2.index('async def one(i')])
tl={x['id']:x for x in json.load(open('film/tl_C.json'))}; S=[]
for i,t,_ in L:
    k=0
    for j,p in enumerate(phrases(t)):
        n=len(p.split()); w=tl[i]['words'][k:k+n]; k+=n; S.append([i,j,p,w[0][0],w[-1][1]])
END=tl[L[-1][0]]['end']+.6
for a,b in zip(S,S[1:]+[[0,0,0,END,0]]): a.append(b[3]-.14)
def trim(f):
    x=load(f); e=np.sqrt(np.convolve(x**2,np.ones(960)/960,'same')); on=np.where(e>.006*max(1e-3,abs(x).max())/.3)[0]
    return x[max(0,on[0]-700):on[-1]+2400].copy()
P={}
if vid=='piper':
    import glob; from piper import PiperVoice,SynthesisConfig; m=glob.glob('alt/dl/vits*/*.onnx')[0]; T=PiperVoice.load(m)
    def syn(f,say,r,h):
        c=list(T.synthesize(say,SynthesisConfig(length_scale=100/(100+r),noise_scale=.75,noise_w_scale=.9))); wavfile.write(f,c[0].sample_rate,np.concatenate([q.audio_float_array for q in c]).astype(np.float32))
    async def go(jobs):
        for j in jobs: syn(*j)
    ext='wav'
else:
    ext='mp3'
    async def one(f,say,r,h,s):
        async with s:
            for a in range(5):
                try: await edge_tts.Communicate(say,vid,rate=f'{r:+d}%',pitch=f'{h:+d}Hz').save(f); return
                except Exception as e: await asyncio.sleep(1+a); err=e
            raise err
    async def go(jobs):
        s=asyncio.Semaphore(6); await asyncio.gather(*[one(*j,s) for j in jobs])
def job(q,r): i,j,p,*_=q; say=p.replace('വാ… ','വാ, ').replace('…',','); return (f'alt/{name}/{i}_{j}.{ext}',say,int(r),dir_('C',i)[1])
R=[dir_('C',q[0])[0] for q in S]; asyncio.run(go([job(q,r) for q,r in zip(S,R)]))
redo=[]
for n,q in enumerate(S):
    d=len(trim(job(q,0)[0]))/SR; want=q[4]-q[3]; room=q[5]-q[3]; tgt=min(max(d,want*.9),max(want*1.08,min(room,want*1.2)),room); r=(1+R[n]/100)*d/tgt; r=max(.72,min(1.45,r))
    if abs(d/tgt-1)>.04: redo.append(job(q,round((r-1)*100)))
asyncio.run(go(redo))
out=np.zeros(int((END+3)*SR)); worst=1
for q in S:
    f=job(q,0)[0]; x=trim(f); room=q[5]-q[3]; k=len(x)/SR/room
    if k>1:
        worst=max(worst,k); subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-af',f'atempo={k*1.01:.3f}','-ar',str(SR),f+'.f.wav'],check=True); x=trim(f+'.f.wav')
    n=500; x[:n]*=np.linspace(0,1,n); x[-1500:]*=np.linspace(1,0,1500); a=int(q[3]*SR); x=x[:len(out)-a]; x*=.09/max(1e-4,np.sqrt(np.mean(x**2))); out[a:a+len(x)]+=x
v=chain(out); wavfile.write(f'film/voice_{name}.wav',SR,(v*32767).astype(np.int16)); print(name,len(v)/SR,'phrases',len(S),'retimed',len(redo),'max squeeze',round(worst,2))
