import sys,json,subprocess; sys.path.insert(0,'film')
from voice import *
from scipy.signal import fftconvolve
H,T_,W_='nar','sir','wife'
T=[(0,4.967),(4.967,2.334),(7.301,1.896),(9.197,2.41),(11.607,4.103),(15.71,3.137),(18.847,4.385),(23.232,5.486),(28.718,3.313),(32.031,4.98),(37.011,3.51),(40.521,3.163),(43.684,3.062),(46.746,3.96)]
# who, phrases, gaps, off, pause after, extra inside gaps
X=[(H,["എന്നും രാത്രി പന്ത്രണ്ടിന്…","എന്റെ ഭാര്യ","ആരുമറിയാതെ എഴുന്നേറ്റു പോകും."],[(1.65,2.16),(2.95,3.1)],4.45,.8,[-.1,0]),
(H,["അടുക്കളയിൽ കയറി…","വാതിലടയ്ക്കും."],[(.9,1.26)],1.85,1.0,[0]),
(T_,["വന്നോ?","എങ്കിൽ തുടങ്ങാം."],[(.5,.87)],1.56,.6,[.1]),
(H,["അകത്ത്…","ഒരു പുരുഷന്റെ ശബ്ദം."],[(.58,.91)],1.91,1.0,[.3]),
(H,["ഇന്ന്,","അവളുടെ ഫോണിൽ ഒരു മെസേജ്.","‘പന്ത്രണ്ടിന് കാത്തിരിക്കും.’"],[(.44,.68),(1.96,2.53)],3.56,1.0,[0,.15]),
(H,["എനിക്ക് സഹിച്ചില്ല.","ഞാൻ…","ആ വാതിൽ തുറന്നു."],[(.88,1.24),(1.59,1.91)],2.76,1.7,[.5,.3]),
(T_,["അടുത്ത ചോദ്യം.","കേരളത്തിലെ ആദ്യ വനിതാ ഡി.ജി.പി.","ആര്?"],[(.68,1.08),(3.27,3.63)],3.95,1.1,[0,-.1]),
(H,["അത്…","ഒരു പി.എസ്.സി. ക്ലാസ്സായിരുന്നു.","പുസ്തകത്തിൽ തലവെച്ച്…","അവൾ ഉറങ്ങിപ്പോയിരുന്നു."],[(.39,.69),(1.84,2.48),(3.69,4.09)],5.0,1.2,[.2,0,0]),
(H,["സംശയിച്ചത് ഞാൻ.","സ്വപ്നം കണ്ടത്…","അവൾ."],[(.95,1.4),(2.26,2.57)],2.81,1.3,[.1,.25]),
(H,["ഞാൻ ഒന്നും പറഞ്ഞില്ല.","പിന്നെ എന്നും ആ വാതിൽക്കൽ…","ഒരു ഗ്ലാസ് ചായ വെച്ചു."],[(.91,1.41),(3.07,3.49)],4.46,2.8,[0,0]),
(H,["മൂന്ന് വർഷം കഴിഞ്ഞ്…","സ്റ്റേഷനിൽ പുതിയ എസ്.ഐ. വന്നിറങ്ങി."],[(1.08,1.28)],3.06,.9,[.25]),
(H,["കോൺസ്റ്റബിളായ ഞാൻ…","എന്റെ ഭാര്യയെ സല്യൂട്ട് ചെയ്തു."],[(1.07,1.3)],2.76,2.1,[1.3]),
(W_,["ആ ചായ…","നിങ്ങളായിരുന്നു,","അല്ലേ?"],[(.93,1.28),(2.05,2.38)],2.67,1.5,[.3,0]),
(H,["ഇന്നും രാത്രി പന്ത്രണ്ടിന്…","ആ ചായയുമായി,","ഞാൻ കാത്തിരിക്കും."],[(1.36,1.7),(2.69,2.94)],3.76,0,[.1,.05])]
raw=load('ratri/raw.mp3')
def shift(y,semi):
    k=2**(-semi/12); r=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af',f'asetrate={int(SR/k)},aresample={SR},atempo={k}','-f','f32le','-'],input=y.astype(np.float32).tobytes(),capture_output=True).stdout; return np.frombuffer(r,np.float32).astype(float)
def bp(x,lo,hi): return sosfiltfilt(butter(3,[lo,hi],'bp',fs=SR,output='sos'),x)
TAIL=2.6; t=.35; out=[]; tl=[]
for i,((a,d),(who,ph,gaps,off,pause,ext)) in enumerate(zip(T,X)):
    seg=raw[int(a*SR):int((a+min(d,off+.16))*SR)].copy(); e=np.abs(seg)>.02; rms=20*np.log10(np.sqrt((seg[e]**2).mean())); seg*=10**(.72*(-14-rms)/20)
    
    b=[0]+[(x+y)/2 for x,y in gaps]+[len(seg)/SR]; on=[.02]+[y for _,y in gaps]; of=[x for x,_ in gaps]+[off]
    if i==0: on[0]=.06
    words=[]; st=None
    for k,p in enumerate(ph):
        y=seg[int(b[k]*SR):int(b[k+1]*SR)].copy()
        if i==2: y=sosfilt(butter(2,[120,780],'bp',fs=SR,output='sos'),y)*1.5; y=y+.35*fftconvolve(y,np.random.default_rng(2).standard_normal(int(.35*SR))*np.exp(-np.arange(int(.35*SR))/SR*16)/60)[:len(y)]
        if i==6: y=np.tanh(sosfilt(butter(3,[330,3600],'bp',fs=SR,output='sos'),y)*2.2)*.42
        f=int(.006*SR); y[:f]*=np.linspace(0,1,f); y[-f:]*=np.linspace(1,0,f); out.append((t,y)); s0=t+on[k]-b[k]; s1=t+of[k]-b[k]; st=s0 if st is None else st
        ws=p.split(); L=[len(w)+1.5 for w in ws]; c=s0
        for w,l in zip(ws,L): q=(s1-s0)*l/sum(L); words.append([round(c,3),round(c+q*.96,3),w]); c+=q
        t+=b[k+1]-b[k]+(ext[k] if k<len(ph)-1 else 0)
    tl.append(dict(id='%02d'%(i+1),who=who,text=' '.join(ph),start=round(st,3),end=round(s1,3),words=words)); t=s1+max(pause,.02)
DUR=tl[-1]['end']+TAIL; v=np.zeros(int(DUR*SR)+SR)
for a,y in out: k=int(a*SR); v[k:k+len(y)]+=y
v=v[:int(DUR*SR)]; v=sosfilt(butter(2,70,'hp',fs=SR,output='sos'),v)
n=int(.5*SR); ir=np.random.default_rng(1).standard_normal(n)*np.exp(-np.arange(n)/SR*13); ir=bp(ir,250,5000); ir/=np.sqrt((ir**2).sum()); v=v+.07*fftconvolve(v,ir)[:len(v)]; v*=.89/np.abs(v).max()
wavfile.write('ratri/voice_C.wav',SR,(v*32767).astype(np.int16)); json.dump(tl,open('ratri/tl_C.json','w'),ensure_ascii=False)
for q in tl: print(q['id'],q['who'],q['start'],q['end'],q['text'])
print('DUR',DUR)
