import sys,json,subprocess; sys.path.insert(0,'film')
from voice import *
from scipy.signal import fftconvolve
M,C,H,O='meera','child','man','elder'
T=[(0,2.656),(2.656,2.939),(5.595,1.832),(7.427,1.879),(9.306,1.584),(10.89,4.901),(15.791,4.072),(19.863,4.779),(24.642,2.426),(27.068,5.587),(32.655,2.609),(35.264,2.594),(37.858,2.507),(40.365,2.957),(43.322,3.045)]
# who, phrases, gaps, off, pause after, extra inside gaps
X=[(C,["അമ്മേ…","അമ്മയുടെ പേരെന്താ?"],[(.53,.99)],2.25,1.05,[-.12]),
(M,["ഒരു നിമിഷം…","ഞാനും ഓർത്തു നിന്നുപോയി."],[(.85,1.25)],2.51,.62,[.1]),
(C,["അമ്മേ,","എന്റെ സോക്സ്!"],[(.55,.76)],1.56,.0,[-.06]),
(O,["മോളേ,","എന്റെ മരുന്ന്!"],[(.48,.82)],1.61,.0,[-.14]),
(H,["എടീ,","ചായ!"],[(.43,.66)],1.29,.62,[-.05]),
(M,["എല്ലാവരും എന്നെ വിളിക്കും.","പക്ഷേ…","ആരും എന്റെ പേര് വിളിക്കാറില്ല."],[(1.27,1.81),(2.45,2.73)],4.38,1.0,[0,.15]),
(M,["പണ്ട്…","ആ പേര് സ്റ്റേജിലെ മൈക്കിലൂടെ മുഴങ്ങിയിരുന്നു."],[(.53,.85)],3.56,1.35,[.2]),
(M,["കല്യാണം കഴിഞ്ഞപ്പോൾ","ചിലങ്ക അഴിച്ചു വെച്ചു.","കുറച്ചു നാളത്തേക്ക് മാത്രം."],[(1.1,1.3),(2.36,2.82)],4.22,1.25,[0,.35]),
(M,["പതിനാല് വർഷം."],[],1.88,1.35,[]),
(M,["കടുക് പൊട്ടുമ്പോൾ…","ഇന്നും എന്റെ കാലുകൾ താളം പിടിക്കും.","ആരും കണ്ടില്ലെന്ന് കരുതി."],[(1.01,1.34),(3.21,3.72)],5.07,.95,[.35,.75]),
(M,["പക്ഷേ…","എന്റെ മോൾ കണ്ടിരുന്നു."],[(.58,.92)],2.19,1.0,[.25]),
(C,["അമ്മേ…","ഇത് കെട്ടിത്തരട്ടെ?"],[(.4,.88)],2.1,4.6,[.05]),
(C,["അടുത്തതായി വേദിയിൽ…","മീര!"],[(1.16,1.38)],2.13,2.9,[.3]),
(M,["ആ ഒരൊറ്റ വിളിയിൽ…","ഞാൻ തിരിച്ചുവന്നു."],[(1.27,1.58)],2.53,4.0,[.45]),
(M,["എന്റെ പേര്… മീര.","നിങ്ങളുടെ പേരോ?"],[(1.44,1.89)],2.73,0,[.9])]
raw=load('mee/raw.mp3')
def shift(y,semi):
    k=2**(-semi/12); r=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af',f'asetrate={int(SR/k)},aresample={SR},atempo={k}','-f','f32le','-'],input=y.astype(np.float32).tobytes(),capture_output=True).stdout; return np.frombuffer(r,np.float32).astype(float)
def bp(x,lo,hi): return sosfiltfilt(butter(3,[lo,hi],'bp',fs=SR,output='sos'),x)
TAIL=3.3; t=.3; out=[]; tl=[]
for i,((a,d),(who,ph,gaps,off,pause,ext)) in enumerate(zip(T,X)):
    seg=raw[int(a*SR):int((a+min(d,off+.16))*SR)].copy(); e=np.abs(seg)>.02; rms=20*np.log10(np.sqrt((seg[e]**2).mean())); seg*=10**(.72*(-14-rms)/20)
    if who in(H,O) or i==2: seg*=.86
    b=[0]+[(x+y)/2 for x,y in gaps]+[len(seg)/SR]; on=[.02]+[y for _,y in gaps]; of=[x for x,_ in gaps]+[off]
    if i==0: on[0]=.09
    words=[]; st=None
    for k,p in enumerate(ph):
        y=seg[int(b[k]*SR):int(b[k+1]*SR)].copy()
        if who==C: y=shift(y,3.4 if i!=11 else 4.2)
        if who==O: y=shift(y,-1.2)
        f=int(.006*SR); y[:f]*=np.linspace(0,1,f); y[-f:]*=np.linspace(1,0,f); out.append((t,y)); s0=t+on[k]-b[k]; s1=t+of[k]-b[k]; st=s0 if st is None else st
        ws=p.split(); L=[len(w)+1.5 for w in ws]; c=s0
        for w,l in zip(ws,L): q=(s1-s0)*l/sum(L); words.append([round(c,3),round(c+q*.96,3),w]); c+=q
        t+=b[k+1]-b[k]+(ext[k] if k<len(ph)-1 else 0)
    tl.append(dict(id='%02d'%(i+1),who=who,text=' '.join(ph),start=round(st,3),end=round(s1,3),words=words)); t=s1+max(pause,.02)
DUR=tl[-1]['end']+TAIL; v=np.zeros(int(DUR*SR)+SR)
for a,y in out: k=int(a*SR); v[k:k+len(y)]+=y
v=v[:int(DUR*SR)]; v=sosfilt(butter(2,70,'hp',fs=SR,output='sos'),v)
n=int(.5*SR); ir=np.random.default_rng(1).standard_normal(n)*np.exp(-np.arange(n)/SR*13); ir=bp(ir,250,5000); ir/=np.sqrt((ir**2).sum()); v=v+.07*fftconvolve(v,ir)[:len(v)]; v*=.89/np.abs(v).max()
wavfile.write('mee/voice_C.wav',SR,(v*32767).astype(np.int16)); json.dump(tl,open('mee/tl_C.json','w'),ensure_ascii=False)
for q in tl: print(q['id'],q['who'],q['start'],q['end'],q['text'])
print('DUR',DUR)
