# cut the dialogue into phrases, place them on the film timeline, write voice_C.wav + tl_C.json
import sys,json,subprocess; sys.path.insert(0,'film')
from voice import *
from scipy.io import wavfile
# start, dur, [phrases], internal gaps, pause after, extra inside gaps
A='amma'; D='dau'
X=[(0,3.52,D,["എന്റെ അമ്മയ്ക്ക്","എന്നും ഒരേയൊരു ചോദ്യമേ ഉണ്ടായിരുന്നുള്ളൂ."],[(.97,1.27)],.55,[0]),
(3.975,1.36,A,["മോളേ…","കഴിച്ചോ?"],[(.46,.88)],.95,[0]),
(5.631,2.77,D,["ജോലിത്തിരക്കിൽ ഞാൻ പറയും…","അമ്മേ, പിന്നെ വിളിക്കാം."],[(1.51,1.87)],.75,[.05]),
(8.843,2.84,D,["മഴയത്തും…","രാത്രിയിലും…","ആ ഫോൺ വരും."],[(.73,1.01),(1.75,2.09)],.6,[.45,.35]),
(12.062,1.35,A,["മോളേ…","കഴിച്ചോ?"],[(.42,.88)],1.1,[0]),
(13.71,3.47,D,["ചിലപ്പോൾ ഞാൻ എടുത്തില്ല.","ചിലപ്പോൾ…","ദേഷ്യപ്പെട്ടു."],[(1.53,1.95),(2.49,2.78)],1.1,[.45,.1]),
(17.666,3.38,D,["ഒരു ദിവസം…","ആ ഫോൺ വന്നില്ല.","പിറ്റേന്നും വന്നില്ല."],[(.71,1.02),(2.04,2.47)],1.1,[.15,.5]),
(21.475,3.34,D,["ഞാൻ ഓടി വീട്ടിലെത്തി.","അമ്മ ഉമ്മറത്ത് ഇരിപ്പുണ്ടായിരുന്നു."],[(1.32,1.7)],1.3,[.5]),
(25.135,1.83,A,["ആരാ?","മനസ്സിലായില്ലല്ലോ."],[(.49,.87)],1.5,[.35]),
(27.314,1.99,D,["അമ്മ…","എന്റെ പേര് മറന്നു."],[(.51,.93)],1.8,[.25]),
(29.739,3.4,A,["അയ്യോ…","കരയല്ലേ.","മോള്…","വല്ലതും കഴിച്ചോ?"],[(.51,.78),(1.43,1.78),(2.31,2.54)],2.5,[.15,.5,.4]),
(33.471,3.24,D,["അമ്മ എന്നെ മറന്നു.","ആ ചോദ്യം…","മറന്നില്ല."],[(1.1,1.62),(2.32,2.7)],1.4,[.3,.25]),
(37.113,2.08,D,["ഇന്ന് ആദ്യം ചോദിക്കുന്നത്","ഞാനാണ്."],[(1.34,1.56)],1.3,[.15]),
(39.622,1.11,D,["അമ്മേ…","കഴിച്ചോ?"],[(.33,.68)],0,[.1])]
raw=load('am/raw.mp3')
def shift(y,semi):   # slightly lower = slightly older; keeps the length
    k=2**(-semi/12); r=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af',f'asetrate={int(SR/k)},aresample={SR},atempo={k}','-f','f32le','-'],input=y.astype(np.float32).tobytes(),capture_output=True).stdout; return np.frombuffer(r,np.float32).astype(float)
def bp(x,lo,hi): return sosfiltfilt(butter(3,[lo,hi],'bp',fs=SR,output='sos'),x)
t=.45; out=[]; tl=[]
for i,(a,off,who,ph,gaps,pause,ext) in enumerate(X):
    seg=raw[int(a*SR):int((a+off+.14)*SR)].copy(); e=np.abs(seg)>.02; rms=20*np.log10(np.sqrt((seg[e]**2).mean())); seg*=10**(.72*(-14-rms)/20)
    b=[0]+[ (g0+g1)/2 for g0,g1 in gaps]+[len(seg)/SR]; on=[.02]+[g1 for _,g1 in gaps]; of=[g0 for g0,_ in gaps]+[off]
    if i==0: on[0]=.14
    words=[]; st=None
    for k,p in enumerate(ph):
        y=seg[int(b[k]*SR):int(b[k+1]*SR)].copy(); 
        if who==A: y=shift(y,1.7)
        if i==4: y=np.tanh(bp(y,330,3300)*2.2)*.55
        f=int(.006*SR); y[:f]*=np.linspace(0,1,f); y[-f:]*=np.linspace(1,0,f); out.append((t,y)); s0=t+on[k]-b[k]; s1=t+of[k]-b[k]; st=s0 if st is None else st
        ws=p.split(); L=[len(w)+1.5 for w in ws]; c=s0
        for w,l in zip(ws,L): d=(s1-s0)*l/sum(L); words.append([round(c,3),round(c+d*.96,3),w]); c+=d
        t+=b[k+1]-b[k]+(ext[k] if k<len(ext) and k<len(ph)-1 else 0)
    tl.append(dict(id='%02d'%(i+1),who=who,text=' '.join(ph),start=round(st,3),end=round(s1,3),words=words)); t=s1+pause
DUR=tl[-1]['end']+5.2; v=np.zeros(int(DUR*SR))
for a,y in out: k=int(a*SR); v[k:k+len(y)]+=y
v=sosfilt(butter(2,70,'hp',fs=SR,output='sos'),v)
ir=np.random.default_rng(1).standard_normal(int(.5*SR))*np.exp(-np.arange(int(.5*SR))/SR*13); ir=bp(ir,250,5000); ir/=np.sqrt((ir**2).sum())
from scipy.signal import fftconvolve
v=v+.07*fftconvolve(v,ir)[:len(v)]; v*=.89/np.abs(v).max()
wavfile.write('am/voice_C.wav',SR,(v*32767).astype(np.int16)); json.dump(tl,open('am/tl_C.json','w'),ensure_ascii=False)
for q in tl: print(q['id'],q['who'],q['start'],q['end'],q['text'])
print('DUR',DUR)
