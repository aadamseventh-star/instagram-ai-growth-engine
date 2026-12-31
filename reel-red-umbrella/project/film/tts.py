import certifi; certifi.where=lambda:"/root/.ccr/ca-bundle.crt"
import asyncio,edge_tts,json,sys,os
sys.path.insert(0,'film'); from script import L
V="ml-IN-SobhanaNeural"
def dir_(p,i):
    n=int(i)
    if p=='A': return -16,-10
    if p=='B': # restrained pain: slows & drops toward the climax
        r,h={1:(-14,-8),2:(-18,-12),3:(-20,-14)}.get(n,(-12,-6))
        if 10<=n<=13:r,h=-16,-10
        if 14<=n<=18:r,h=-19,-14
        if n in(19,20):r,h=-13,-8
        if n==21:r,h=-6,+10
        if 22<=n<=24:r,h=-24,-18
        if 25<=n<=28:r,h=-14,-8
        if n>=29:r,h=-14,-6
        return r,h
    r,h=(-20,-14) if n<=3 else (-15,-8)
    if 14<=n<=18:r,h=-17,-12
    if n==21:r,h=-6,+10
    if 22<=n<=24:r,h=-22,-16
    if n>=27:r,h=-10,0
    if n==30:r,h=-14,+2
    return r,h
async def one(p,i,t):
    r,h=dir_(p,i); f=f'film/vo/{p}{i}'
    for k in range(2):
        try:
            c=edge_tts.Communicate(t,V,rate=f'{r:+d}%',pitch=f'{h:+d}Hz',boundary='WordBoundary'); w=[];b=b''
            async for m in c.stream():
                if m['type']=='audio': b+=m['data']
                elif m['type']=='WordBoundary': w.append([m['offset']/1e7,m['duration']/1e7,m['text']])
            open(f+'.mp3','wb').write(b); json.dump(w,open(f+'.json','w'),ensure_ascii=False); return
        except Exception as e: err=e; await asyncio.sleep(1+k)
    print(p,i,repr(err)[:150])
async def main():
    s=asyncio.Semaphore(8)
    async def g(*a):
        async with s: await one(*a)
    await asyncio.gather(*[g(p,i,t) for p in 'ABC' for i,t,_ in L])
asyncio.run(main())
