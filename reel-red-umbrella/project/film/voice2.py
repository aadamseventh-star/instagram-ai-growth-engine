# final voice: phrase-by-phrase takes (no "…" is ever sent to the engine), assembled with directed pauses
import certifi; certifi.where=lambda:"/root/.ccr/ca-bundle.crt"
import asyncio,edge_tts,json,sys,re,os,numpy as np
sys.path.insert(0,'film'); from script import L
import importlib.util
src=open('film/tts.py').read(); ns={}; exec(src[src.index('def dir_'):src.index('async def one')],ns); dir_=ns['dir_']
from voice import load,chain,SR; from scipy.io import wavfile
def phrases(t):
    p=[x for x in re.findall(r'[^.…?]+[.…?]',t)]; p=[x.strip() for x in p]
    if 'വാ…' in p: k=p.index('വാ…'); p[k:k+2]=[p[k]+' '+p[k+1]]
    return p
async def one(i,k,t,sem):
    r,h=dir_('C',i); say=t.replace('വാ… ','വാ, ').replace('…',','); f=f'film/vo/N{i}_{k}'
    if os.path.exists(f+'.json') and json.load(open(f+'.json'))[0]==say: return
    async with sem:
        for a in range(4):
            try:
                c=edge_tts.Communicate(say,'ml-IN-SobhanaNeural',rate=f'{r:+d}%',pitch=f'{h:+d}Hz',boundary='WordBoundary'); w=[];b=b''
                async for m in c.stream():
                    if m['type']=='audio': b+=m['data']
                    elif m['type']=='WordBoundary': w.append([m['offset']/1e7,m['duration']/1e7,m['text']])
                open(f+'.mp3','wb').write(b); json.dump([say,w],open(f+'.json','w'),ensure_ascii=False); return
            except Exception as e: await asyncio.sleep(1+a); err=e
        print('FAIL',i,k,repr(err)[:120])
async def main():
    s=asyncio.Semaphore(8); await asyncio.gather(*[one(i,k,t,s) for i,x,_ in L for k,t in enumerate(phrases(x))])
asyncio.run(main())
t=.35; out=[np.zeros(int(.35*SR))]; tl=[]
for i,txt,pause in L:
    P=phrases(txt); st=t; words=[]
    for k,p in enumerate(P):
        x=load(f'film/vo/N{i}_{k}.mp3'); say,W=json.load(open(f'film/vo/N{i}_{k}.json')); env=np.sqrt(np.convolve(x**2,np.ones(960)/960,'same')); on=np.where(env>.006)[0]; a,b=max(0,on[0]-1400),min(len(x),on[-1]+4800)
        y=x[a:b].copy(); n=720; y[:n]*=np.linspace(0,1,n); y[-4*n:]*=np.linspace(1,0,4*n)
        toks=p.split(); assert len(toks)==len(W),(i,p,W)
        words+=[[round(t+max(0,o-a/SR),3),round(t+o+d-a/SR,3),q] for (o,d,_),q in zip(W,toks)]
        gap=0 if k==len(P)-1 else (.5 if p[-1]=='…' else .4); out+=[y,np.zeros(int(gap*SR))]; t+=len(y)/SR+gap
    tl.append(dict(id=i,text=txt,start=round(st,3),end=round(t,3),words=words)); out.append(np.zeros(int(pause*SR))); t+=pause
v=chain(np.concatenate(out)); wavfile.write('film/voice_C.wav',SR,(v*32767).astype(np.int16)); json.dump(tl,open('film/tl_C.json','w'),ensure_ascii=False,indent=0); print(len(v)/SR,[ (x['id'],x['start'],x['end']) for x in tl])
