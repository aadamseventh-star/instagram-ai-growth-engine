# vo.py <film>: narration with directed pauses (seconds of air AFTER each line)
import sys,os,json; film=sys.argv[1]; os.chdir('/tmp/claude-0/s/510326902615/scratchpad/b6/'+film); sys.argv=['x','af_heart','1.1']
src=open('../tts_src.py').read().split('os.makedirs("audio"')[0]; exec(src)
G={'f1-bolt':[.18,.3,.15,.2,.12,.12,.25,.45,.15,.15,.1],'f2-snail':[.2,.3,.15,.15,.12,.3,.45,.15,.12,.18,.1],'f3-nozzle':[.2,.1,.3,.15,.15,.15,.3,.2,.45,.12,.1],'f4-golf':[.2,.25,.15,.12,.2,.15,.15,.2,.15,.1],'f5-space':[.2,.15,.3,.12,.15,.15,.15,.4,.15,.1],'f6-bearing':[.3,.15,.2,.15,.15,.2,.25,.12,.12,.12,.1]}[film]
L=json.load(open('script.json')); out=[];t=0;meta=[]; SP=speed
for i,(l,g) in enumerate(zip(L,G)):
    a,sr=k.create(l,voice=voice,speed=SP*(1.0 if len(l)>12 else .92),lang='en-us'); x=np.where(np.abs(a)>.01)[0]; a=a[max(0,x[0]-int(.02*sr)):x[-1]+int(.06*sr)].copy()
    n=int(.008*sr); a[:n]*=np.linspace(0,1,n); a[-n:]*=np.linspace(1,0,n)
    meta.append(dict(i=i,text=l,start=round(t,3),dur=round(len(a)/sr,3))); out+=[a,np.zeros(int(g*sr),a.dtype)]; t+=len(a)/sr+g
sf.write('audio/vo.wav',np.concatenate(out),sr); json.dump(meta,open('audio/lines.json','w'),indent=1); print(film,round(t,2)); 
for m in meta: print(' ',m['start'],m['dur'],m['text'][:60])
