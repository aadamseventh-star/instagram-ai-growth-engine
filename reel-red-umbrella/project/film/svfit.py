# picks the best svara take per phrase and fits it to the finished film's timing
import json,sys,os,glob,subprocess,re,numpy as np
sys.path.insert(0,'film'); from script import L; from voice import load,chain,f0,SR; from scipy.io import wavfile
v2=open('film/voice2.py').read(); exec(v2[v2.index('def phrases'):v2.index('async def one(i')])
SEMI=float(os.environ.get('SEMI','-1.4')); force=json.loads(os.environ.get('PICK','{}'))
tl={x['id']:x for x in json.load(open('film/tl_C.json'))}; S=[]
for i,t,_ in L:
    k=0
    for j,p in enumerate(phrases(t)):
        n=len(p.split()); w=tl[i]['words'][k:k+n]; k+=n; S.append([i,j,p,w[0][0],w[-1][1]])
for a,b in zip(S,S[1:]+[[0,0,0,tl[L[-1][0]]['end']+.7,0]]): a.append(b[3]-.14)
def trim(x):
    e=np.sqrt(np.convolve(x**2,np.ones(960)/960,'same')); on=np.where(e>.03*e.max())[0]; return x[max(0,on[0]-700):on[-1]+2400].copy()
def med(x):
    p=np.array([q if np.isscalar(q) else q[-1] for q in f0(x)]); p=p[p>60]; return np.median(p) if len(p) else 0
T={}
for f in glob.glob('sv/takes/*.wav'):
    i,j,k=os.path.basename(f)[:-4].split('_'); x=trim(load(f)); T.setdefault((i,int(j)),[]).append((int(k),x,med(x)))
F=np.median([q[2] for v in T.values() for q in v]); rate=np.median([len(q[1])/SR/len(p) for i,j,p,*_ in S for q in T.get((i,j),[])])
out=np.zeros(int((S[-1][5]+3)*SR)); rep=[]
for i,j,p,a,b,lim in S:
    c=T.get((i,j)); 
    if not c: print('MISSING',i,j); continue
    key=f'{i}_{j}'
    sc=lambda q: abs(12*np.log2(max(q[2],50)/F))/2+abs(np.log((len(q[1])/SR)/(len(p)*rate+.15)))*3
    k,x,ff=[q for q in c if q[0]==force[key]][0] if key in force else min(c,key=sc)
    r=2**(SEMI/12); d=len(x)/SR/r; room=lim-a; tgt=min(max(d,min(b-a,d*1.14)),room); tempo=d/tgt
    wavfile.write('sv/_in.wav',SR,x.astype(np.float32)); subprocess.run(['ffmpeg','-v','error','-y','-i','sv/_in.wav','-af',f'asetrate={int(SR*r)},aresample={SR},atempo={tempo:.4f}','sv/_out.wav'],check=True); x=load('sv/_out.wav')
    n=500; x[:n]*=np.linspace(0,1,n); x[-1500:]*=np.linspace(1,0,1500); x*=.09/np.sqrt(np.mean(x**2)); s=int(a*SR); x=x[:len(out)-s]; out[s:s+len(x)]+=x; rep.append((key,k,round(ff),round(tempo,2),round(len(x)/SR-(b-a),2)))
v=chain(out); wavfile.write('film/voice_Svara.wav',SR,(v*32767).astype(np.int16)); print('median f0',F,'len',len(v)/SR); print(rep)
