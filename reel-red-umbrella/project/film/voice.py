import sys,json,subprocess,numpy as np
from scipy.signal import butter,sosfilt,sosfiltfilt
from scipy.io import wavfile
sys.path.insert(0,'film'); from script import L
SR=48000
def load(f):
    r=subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(r,np.float32).astype(float)
def f0(x):
    # autocorrelation pitch track (16k)
    y=x[::3]; o=[]
    for i in range(0,len(y)-640,320):
        w=y[i:i+640]*np.hanning(640)
        if np.sqrt((w**2).mean())<.02: continue
        a=np.correlate(w,w,'full')[639:]; k=40+np.argmax(a[40:110])
        if a[k]>.4*a[0]: o.append(16000/k)
    return np.array(o)
def process(p,intimate=True):
    out=[np.zeros(int(.35*SR))]; t=.35; tl=[]; st=[]
    for i,txt,pause in L:
        x=load(f'film/vo/{p}{i}.mp3'); W=json.load(open(f'film/vo/{p}{i}.json'))
        env=np.sqrt(np.convolve(x**2,np.ones(960)/960,'same')); on=np.where(env>.006)[0]
        a,b=max(0,on[0]-int(.03*SR)),min(len(x),on[-1]+int(.12*SR))
        # compress internal gaps >0.75s to .75
        quiet=env<.004; segs=[];k=a; cuts=[]
        while k<b:
            if quiet[k]:
                e=k
                while e<b and quiet[e]: e+=1
                g=(e-k)/SR
                if g>.72: cuts.append((k+int(.36*SR),e-int(.36*SR)))
                k=e
            else:k+=1
        def mapt(s):
            n=s*SR; r=n-a
            for c0,c1 in cuts:
                if n>=c1:r-=c1-c0
                elif n>c0:r-=n-c0
            return max(0,r/SR)
        prev=a
        for c0,c1 in cuts: segs.append(x[prev:c0]);prev=c1
        segs.append(x[prev:b]); y=np.concatenate(segs)
        n=int(.015*SR); y[:n]*=np.linspace(0,1,n); y[-n*4:]*=np.linspace(1,0,n*4)
        words=[[round(t+mapt(o),3),round(t+mapt(o+d),3),w] for o,d,w in W]
        tl.append(dict(id=i,text=txt,start=round(t,3),end=round(t+len(y)/SR,3),words=words))
        ff=f0(x); st.append((np.median(ff),ff.std()))
        out+= [y,np.zeros(int(pause*SR))]; t+=len(y)/SR+pause
    v=np.concatenate(out); return v,tl,st
def chain(v):
    # gentle broadcast chain: HPF, warmth, de-harsh, soft compression, tiny room
    v=sosfiltfilt(butter(2,75,'high',fs=SR,output='sos'),v)
    low=sosfilt(butter(1,[140,320],'band',fs=SR,output='sos'),v); hi=sosfilt(butter(2,[5200,9000],'band',fs=SR,output='sos'),v)
    v=v+.28*low-.25*hi
    e=np.sqrt(np.convolve(v**2,np.ones(1440)/1440,'same'))+1e-6
    g=np.minimum(1,(np.maximum(e,.06)/.06)**-.38); g=np.convolve(g,np.ones(960)/960,'same'); v=v*g
    rng=np.random.default_rng(3); n=int(.32*SR); ir=rng.normal(size=n)*np.exp(-np.arange(n)/(.06*SR)); ir=sosfilt(butter(2,[250,3800],'band',fs=SR,output='sos'),ir); ir/=np.sqrt((ir**2).sum())
    wet=np.convolve if 0 else None
    from scipy.signal import fftconvolve
    v=v+.07*fftconvolve(v,ir)[:len(v)]
    return v/np.abs(v).max()*.8
if __name__=='__main__':
    for p in 'ABC':
        v,tl,st=process(p); v=chain(v); wavfile.write(f'film/voice_{p}.wav',SR,(v*32767).astype(np.int16)); json.dump(tl,open(f'film/tl_{p}.json','w'),ensure_ascii=False,indent=0)
        s=np.array(st); print(p,'dur',round(len(v)/SR,1),'f0 hook/early/mid/climax/end',[round(s[a:b,0].mean()) for a,b in((0,3),(3,11),(11,18),(21,24),(24,30))],'intonation sd',round(s[:,1].mean(),1),'speech',round(sum(x['end']-x['start'] for x in tl),1))
