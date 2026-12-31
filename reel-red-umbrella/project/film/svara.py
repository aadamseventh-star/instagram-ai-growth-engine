# svara-tts (open Malayalam voice): python svara.py worker nworkers outdir takes [only ids]
import sys,re,os,json,time,numpy as np
sys.path.insert(0,'film'); from script import L
v2=open('film/voice2.py').read(); exec(v2[v2.index('def phrases'):v2.index('async def one(i')])
import torch; torch.jit.script=getattr(torch.jit,"script",lambda f:f); torch.set_num_threads(2)
from snac import SNAC; from llama_cpp import Llama; from scipy.io import wavfile
w,n,out,takes=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],int(sys.argv[4]); only=sys.argv[5].split(',') if len(sys.argv)>5 else None
os.makedirs(out,exist_ok=True); sn=SNAC.from_pretrained('sv/snac').eval(); m=Llama('sv/m.gguf',n_ctx=1536,n_threads=2,verbose=False)
def style(i): i=int(i); return '<sad>' if (i<=3 or 11<=i<=18 or 22<=i<=24) else '<happy>' if i==21 else ''
def dec(c):
    c=[t-128266 for t in c if 128266<=t<128266+7*4096]; c=c[:len(c)//7*7]; a,b,d=[],[],[]
    for k in range(0,len(c),7):
        q=[(c[k+j]-j*4096)%4096 for j in range(7)]; a.append(q[0]); b+=[q[1],q[4]]; d+=[q[2],q[3],q[5],q[6]]
    with torch.inference_mode(): return sn.decode([torch.tensor([x]) for x in (a,b,d)]).squeeze().numpy()
J=[(i,j,p,k) for k in range(takes) for i,t,_ in L for j,p in enumerate(phrases(t)) if not only or i in only]
for i,j,p,k in J[w::n]:
    f=f'{out}/{i}_{j}_{k}.wav'
    if os.path.exists(f): continue
    pr=[128259]+m.tokenize(f'Malayalam (Female): {p} {style(i)}'.strip().encode(),add_bos=True,special=False)+[128009,128260]
    m.reset(); g=[]; t0=time.time(); cap=int(84*(1.6+.16*len(p)))
    for t in m.generate(pr,temp=.6,top_p=.9,top_k=0,repeat_penalty=1.1):
        if t==128258 or len(g)>cap: break
        g.append(t)
    if len(g)<30: print('short',i,j,len(g)); continue
    x=dec(g[g.index(128257)+1:] if 128257 in g else g); wavfile.write(f,24000,x.astype(np.float32)); print(i,j,k,'tok',len(g),'cap' if len(g)>cap else '',round(len(g)/(time.time()-t0),1),'tok/s',round(len(x)/24000,2),'s',flush=True)
