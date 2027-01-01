import sys,json,subprocess; sys.path.insert(0,'film')
from voice import *
from scipy.signal import fftconvolve
N_,G,A='nar','grandpa','grandma'
T=[(0,4.649),(4.649,3.552),(8.201,1.306),(9.507,.896),(10.403,.933),(11.336,3.12),(14.456,4.295),(18.751,3.129),(21.88,2.875),(24.755,2.195),(26.95,4.077),(31.027,1.184),(32.211,1.031),(33.242,5.75)]
# who, phrases, gaps, off, pause after, extra inside gaps
X=[(N_,["എന്റെ അമ്മൂമ്മയ്ക്ക്…","എഴുപത്തിരണ്ടാം വയസ്സിൽ ഒരു കാമുകനുണ്ട്."],[(1.32,1.77)],4.07,.9,[-.1]),
(N_,["എന്നും വൈകിട്ട് ആറിന്,","മുല്ലപ്പൂവുമായി അയാൾ വരും."],[(1.35,1.65)],3.23,1.7,[.1]),
(G,["ഞാനിവിടെ ഇരുന്നോട്ടെ?"],[],1.0,1.1,[]),
(A,["പേരെന്താ?"],[],.64,.8,[]),
(G,["മാധവൻ."],[],.61,1.3,[]),
(A,["ഈ മുഖം…","എവിടെയോ കണ്ടിട്ടുണ്ടല്ലോ."],[(1.02,1.39)],2.81,1.5,[.35]),
(N_,["എന്നും ആദ്യമായി കാണുന്നതുപോലെ…","അമ്മൂമ്മ നാണിക്കും."],[(2.31,2.75)],3.74,1.5,[.1]),
(N_,["ഇനി…","അയാൾ എവിടെ നിന്നാണ് വരുന്നതെന്ന് നോക്കൂ."],[(.45,.73)],2.63,1.2,[.2]),
(N_,["ഞങ്ങളുടെ വീടിന്റെ…","പിൻവാതിലിൽ നിന്ന്."],[(1.19,1.43)],2.41,2.0,[.35]),
(N_,["അത്…","എന്റെ അപ്പൂപ്പനാണ്."],[(.45,.7)],1.65,2.2,[.45]),
(N_,["മറവിരോഗം…","അപ്പൂപ്പനെ അമ്മൂമ്മയിൽ നിന്ന് മായ്ച്ചുകളഞ്ഞു."],[(.82,1.29)],3.75,3.2,[.3]),
(A,["നാളെയും വരുമോ?"],[],.89,1.2,[]),
(G,["എന്നും വരും."],[],.65,2.4,[]),
(N_,["അമ്മൂമ്മ എല്ലാം മറന്നു.","പക്ഷേ…","എന്നും അതേ ആളെ വീണ്ടും പ്രണയിച്ചു."],[(1.61,2.11),(2.56,2.9)],5.47,0,[.5,.45])]
raw=load('kam/raw.mp3')
def shift(y,semi):
    k=2**(-semi/12); r=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af',f'asetrate={int(SR/k)},aresample={SR},atempo={k}','-f','f32le','-'],input=y.astype(np.float32).tobytes(),capture_output=True).stdout; return np.frombuffer(r,np.float32).astype(float)
def bp(x,lo,hi): return sosfiltfilt(butter(3,[lo,hi],'bp',fs=SR,output='sos'),x)
TAIL=4.2; t=.35; out=[]; tl=[]
for i,((a,d),(who,ph,gaps,off,pause,ext)) in enumerate(zip(T,X)):
    seg=raw[int(a*SR):int((a+min(d,off+.16))*SR)].copy(); e=np.abs(seg)>.02; rms=20*np.log10(np.sqrt((seg[e]**2).mean())); seg*=10**(.72*(-14-rms)/20)
    
    b=[0]+[(x+y)/2 for x,y in gaps]+[len(seg)/SR]; on=[.02]+[y for _,y in gaps]; of=[x for x,_ in gaps]+[off]
    if i==0: on[0]=.06
    words=[]; st=None
    for k,p in enumerate(ph):
        y=seg[int(b[k]*SR):int(b[k+1]*SR)].copy()
        if who==A: y=shift(y,-2.4)
        if who==G: y=shift(y,-1.0)
        f=int(.006*SR); y[:f]*=np.linspace(0,1,f); y[-f:]*=np.linspace(1,0,f); out.append((t,y)); s0=t+on[k]-b[k]; s1=t+of[k]-b[k]; st=s0 if st is None else st
        ws=p.split(); L=[len(w)+1.5 for w in ws]; c=s0
        for w,l in zip(ws,L): q=(s1-s0)*l/sum(L); words.append([round(c,3),round(c+q*.96,3),w]); c+=q
        t+=b[k+1]-b[k]+(ext[k] if k<len(ph)-1 else 0)
    tl.append(dict(id='%02d'%(i+1),who=who,text=' '.join(ph),start=round(st,3),end=round(s1,3),words=words)); t=s1+max(pause,.02)
DUR=tl[-1]['end']+TAIL; v=np.zeros(int(DUR*SR)+SR)
for a,y in out: k=int(a*SR); v[k:k+len(y)]+=y
v=v[:int(DUR*SR)]; v=sosfilt(butter(2,70,'hp',fs=SR,output='sos'),v)
n=int(.5*SR); ir=np.random.default_rng(1).standard_normal(n)*np.exp(-np.arange(n)/SR*13); ir=bp(ir,250,5000); ir/=np.sqrt((ir**2).sum()); v=v+.07*fftconvolve(v,ir)[:len(v)]; v*=.89/np.abs(v).max()
wavfile.write('kam/voice_C.wav',SR,(v*32767).astype(np.int16)); json.dump(tl,open('kam/tl_C.json','w'),ensure_ascii=False)
for q in tl: print(q['id'],q['who'],q['start'],q['end'],q['text'])
print('DUR',DUR)
