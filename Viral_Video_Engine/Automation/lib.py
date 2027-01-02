import numpy as np, os, json, re, subprocess, math, sys
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); MD='/opt/vve/models'; SR=48000; FPS=30; W,H=1080,1920
# ---------- voice ----------
def _model():
    p=f'{MD}/k_dur.onnx'
    if not os.path.exists(p):
        import onnx
        m=onnx.load(f'{MD}/k.onnx'); o=onnx.helper.make_tensor_value_info('/encoder/Round_output_0',onnx.TensorProto.FLOAT,None)
        # expose the rounded per-phoneme duration under the name "duration"
        m.graph.node.append(onnx.helper.make_node('Identity',['/encoder/Round_output_0'],['duration']))
        m.graph.output.append(onnx.helper.make_tensor_value_info('duration',onnx.TensorProto.FLOAT,None)); onnx.save(m,p)
    from kokoro_onnx import Kokoro
    return Kokoro(p,f'{MD}/voices.npz')
def narrate(n,voice=None,tag=''):
    from scripts_vo import S
    from scipy.signal import resample_poly
    K=_model(); s=S[n]; v=K.get_voice_style(voice or s['voice']); out=[]; words=[]; lines=[]; t=0.0
    for text,pause,sp in s['lines']:
        spoken=[w for w in text.split()]
        ph=K.tokenizer.phonemize(text,'en-us'); toks=K._tokenize(ph)
        a,d=K._infer(toks,K._style_for(v,len(toks)),sp); d=np.maximum(d,1)*600/24000.
        vocab=K.tokenizer.vocab; chars=[c for c in ph if c in vocab]; assert len(chars)+2==len(d),(len(chars),len(d))
        e=np.cumsum(d); st=e-d; groups=[];cur=None
        for i,c in enumerate(chars):
            if c==' ': cur=None; continue
            if cur is None: cur=[i,i]; groups.append(cur)
            cur[1]=i
        if len(groups)!=len(spoken): # espeak merged words ("in the" -> one group): match by phoneme length, then split the group
            iso=[max(1,len([c for c in K.tokenizer.phonemize(w.strip('.,?!'),'en-us') if c in vocab and c!=' '])) for w in spoken]; G=[g[1]-g[0]+1 for g in groups]; nw,ng=len(iso),len(G)
            D=np.full((nw+1,ng+1),1e9);D[0,0]=0;bt={}
            for x in range(1,nw+1):
                for y in range(1,ng+1):
                    for m in(1,2,3):
                        if x-m>=0:
                            q=D[x-m,y-1]+(sum(iso[x-m:x])-G[y-1])**2+.3*(m-1)
                            if q<D[x,y]: D[x,y]=q;bt[x,y]=m
            assert D[nw,ng]<1e8,text
            tm=[];x,y=nw,ng
            while x>0:
                m=bt[x,y];a0,a1=st[groups[y-1][0]+1],e[groups[y-1][1]+1];c=np.concatenate([[0],np.cumsum(iso[x-m:x])/sum(iso[x-m:x])]);tm=[(a0+(a1-a0)*c[k],a0+(a1-a0)*c[k+1]) for k in range(m)]+tm;x-=m;y-=1
        else: tm=[(st[g[0]+1],e[g[1]+1]) for g in groups]
        # trim model padding
        x=np.abs(a); idx=np.where(x>.01)[0]; c0=max(0,idx[0]-360); c1=min(len(a),idx[-1]+1400); a=a[c0:c1].copy(); off=c0/24000
        f=200; a[:f]*=np.linspace(0,1,f); a[-1200:]*=np.linspace(1,0,1200)
        L0=t
        for w,(q,r) in zip(spoken,tm): words.append([w,round(max(t,t+q-off),3),round(t+r-off,3),len(lines)])
        t+=len(a)/24000; lines.append([round(L0,3),round(t,3),text]); out.append(a); out.append(np.zeros(int(pause*24000))); t=sum(map(len,out))/24000
    a=np.concatenate(out); a48=resample_poly(a,2,1).astype(np.float32)
    import soundfile as sf
    sf.write(f'{ROOT}/Voiceovers/{n:02d}_voice{tag}.wav',a48,SR); json.dump(dict(words=words,lines=lines,dur=len(a48)/SR),open(f'{ROOT}/Voiceovers/{n:02d}_timing{tag}.json','w'),indent=0)
    return len(a48)/SR
def timing(n): return json.load(open(f'{ROOT}/Voiceovers/{n:02d}_timing.json'))
def chunks(words,maxw=4,maxc=20):
    out=[];cur=[]
    for w in words:
        if cur and (len(cur)>=maxw or sum(len(x[0])+1 for x in cur)+len(w[0])>maxc or w[3]!=cur[-1][3] or cur[-1][0][-1] in '.?!,'): out.append(cur);cur=[]
        cur.append(w)
    if cur: out.append(cur)
    return out
def srt(n):
    ch=chunks(timing(n)['words'],6,34)
    f=lambda t:'%02d:%02d:%02d,%03d'%(t//3600,t//60%60,t%60,(t%1)*1000)
    with open(f'{ROOT}/Subtitles/{n:02d}_Viral_Video.srt','w') as o:
        for i,c in enumerate(ch):
            end=max(c[-1][2],c[0][1]+.5)
            if i+1<len(ch): end=min(end+.15,ch[i+1][0][1])
            o.write(f"{i+1}\n{f(c[0][1])} --> {f(end)}\n{' '.join(w[0] for w in c)}\n\n")
# ---------- audio synthesis (all original) ----------
rng=np.random.default_rng(7)
def T(d): return np.arange(int(d*SR))/SR
def env(n,a=.005,r=.1):
    e=np.ones(n);A=max(1,int(a*SR));R=max(1,int(r*SR));A=min(A,n);R=min(R,n);e[:A]*=np.linspace(0,1,A);e[-R:]*=np.linspace(1,0,R)**1.5;return e
def filt(x,lo=None,hi=None):
    from scipy.signal import butter,sosfilt
    if lo and hi: s=butter(2,[lo,hi],'band',fs=SR,output='sos')
    elif lo: s=butter(2,lo,'high',fs=SR,output='sos')
    else: s=butter(2,hi,'low',fs=SR,output='sos')
    return sosfilt(s,x)
def noise(d): return rng.standard_normal(int(d*SR))
def whoosh(d=.45,lo=300,hi=4000):
    t=T(d);x=noise(d)[:len(t)];a=filt(x,lo,lo*3);b=filt(x,hi/3,hi);k=t/d;return (a*(1-k)+b*k)*np.sin(np.pi*k)**2*.5
def thud(d=.5,f=90): t=T(d);return np.sin(2*np.pi*(f*t-f*.9*t*t/2*1.2))*np.exp(-t*11)+filt(noise(d)[:len(t)],None,900)*np.exp(-t*45)*.9
def boom(d=1.4,f=48): t=T(d);return np.sin(2*np.pi*(f*t+22*(1-np.exp(-t*12))/12))*np.exp(-t*3.2)+filt(noise(d)[:len(t)],None,220)*np.exp(-t*5)*.7
def pop(f=520,d=.11): t=T(d);return np.sin(2*np.pi*(f*t+f*2.2*t*t))*np.exp(-t*34)
def tick(f=2100): t=T(.05);return (np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*1.51*t))*np.exp(-t*120)
def ding(f=880,d=1.2): t=T(d);return sum(a*np.sin(2*np.pi*f*m*t)*np.exp(-t*k) for m,a,k in[(1,1,3.5),(2.01,.45,5),(3.02,.22,8),(4.2,.1,12)])*.6
def step(i=0): t=T(.14);return np.sin(2*np.pi*(95+12*(i%2))*t)*np.exp(-t*32)+filt(noise(.14)[:len(t)],500,2600)*np.exp(-t*70)*.35
def engine(d=.9,f0=70,f1=240):
    t=T(d);f=f0+(f1-f0)*(t/d)**.6;p=2*np.pi*np.cumsum(f)/SR;x=sum(np.sin(p*k)/k for k in range(1,9));return filt(x,None,2600)*np.sin(np.pi*np.clip(t/d,0,1))**.7*.35
def putt(d=1.,f=27):
    t=T(d);p=(t*f)%1;return (np.exp(-p*7)*filt(noise(d)[:len(t)],120,900)*1.6+np.sin(2*np.pi*95*t)*np.exp(-p*5)*.4)*env(len(t),.05,.25)*.7
def honk(d=.22,f=392): t=T(d);return filt(sum(np.sign(np.sin(2*np.pi*f*m*t)) for m in(1,1.26)),300,2600)*env(len(t),.01,.04)*.22
def sweep(f0,f1,d,vib=0): t=T(d);f=f0*(f1/f0)**(t/d)*(1+vib*np.sin(2*np.pi*7*t));return np.sin(2*np.pi*np.cumsum(f)/SR)*env(len(t),.02,.12)
def splash(d=.5): t=T(d);return filt(noise(d)[:len(t)],700,6000)*np.exp(-t*13)*.5+sum(pop(f,.12)[:1]*0 if 0 else 0 for f in())
def heart(): 
    x=np.zeros(int(.6*SR)); 
    for o,g in((0,1),(.2,.7)): y=thud(.3,58)*g; i=int(o*SR); x[i:i+len(y)]+=y
    return filt(x,None,300)
def air(d,lo=500,hi=3000): t=T(d);return filt(noise(d)[:len(t)],lo,hi)*np.sin(np.pi*t/d)**1.3*.4
NOTE=lambda m:440*2**((m-69)/12)
def pluck(m,d=.9,b=5): t=T(d);f=NOTE(m);return sum(np.sin(2*np.pi*f*k*t)*np.exp(-t*(b+k*2.4))/k**1.3 for k in range(1,7))*env(len(t),.003,.05)
def pad(ms,d):
    t=T(d);x=np.zeros(len(t))
    for m in ms:
        for dt in(-.05,.04): 
            f=NOTE(m+dt); x+=np.sin(2*np.pi*f*t+rng.random()*6)+.35*np.sin(4*np.pi*f*t)+.12*np.sin(6*np.pi*f*t)
    return x*env(len(t),min(.5,d/3),min(.7,d/3))/len(ms)*.5
def put(buf,x,t,g=1.):
    i=int(t*SR)
    if i>=len(buf) or i<0: return
    n=min(len(x),len(buf)-i); buf[i:i+n]+=x[:n]*g
def music(dur,bpm,chords,style='pizz',seed=1):
    """chords: list of midi lists, one bar each, looped."""
    buf=np.zeros(int(dur*SR)+SR*3); beat=60/bpm; r=np.random.default_rng(seed); bar=0;t=0
    while t<dur:
        c=chords[bar%len(chords)]; 
        if style=='pizz':
            pat=[0,2,1,2,0,2,3%len(c),1]
            for i,p in enumerate(pat): put(buf,pluck(c[p%len(c)]+12,.5,9),t+i*beat/2,.30*(1 if i%2==0 else .7))
            put(buf,pluck(c[0]-12,.7,5),t,.55); put(buf,pluck(c[0]-5,.6,6),t+2*beat,.4)
            for i in range(4): put(buf,tick(5200)*.6,t+(i+.5)*beat,.10)
        elif style=='pulse':
            put(buf,pad(c,4*beat+.4),t,.30)
            for i in range(8): put(buf,pluck(c[i%len(c)],.45,8),t+i*beat/2,.26)
            for i in(0,2): put(buf,thud(.4,62),t+i*beat,.32)
            for i in range(4): put(buf,tick(4300),t+(i+.5)*beat,.07)
        elif style=='warm':
            put(buf,pad([x-12 for x in c]+c,4*beat+1),t,.34)
            for i,p in enumerate([0,1,2,1,3%len(c),2]): put(buf,pluck(c[p%len(c)]+12,1.6,2.4),t+i*beat*4/6,.20+.03*r.random())
        t+=4*beat;bar+=1
    return buf[:int(dur*SR)]
def mix(n,dur,sfx,mus,mus_g=.16,out=None):
    """sfx: callable(buf) that places effects. Music ducks under narration."""
    import soundfile as sf
    vo,_=sf.read(f'{ROOT}/Voiceovers/{n:02d}_voice.wav'); N=int(dur*SR); v=np.zeros(N); v[:min(N,len(vo))]=vo[:N]; v=filt(v,75,None)
    e=np.sqrt(np.convolve(v**2,np.ones(2400)/2400,'same')); e=np.clip(e/.05,0,1); k=int(.18*SR); e=np.convolve(e,np.ones(k)/k,'same')
    fx=np.zeros(N); sfx(fx); m=mus[:N]/max(1e-6,np.abs(mus).max()); 
    F=int(.15*SR)
    sf.write(f'{ROOT}/Music/{n:02d}_music.wav',(m*.7).astype(np.float32),SR); sf.write(f'{ROOT}/Sound_Effects/{n:02d}_sfx.wav',np.clip(fx*.6,-1,1).astype(np.float32),SR)
    v=v/np.abs(v).max()*.82
    x=v+fx*.5*(1-.45*e)+m*mus_g*(1-.55*e); x[:200]*=np.linspace(0,1,200); x[-F//3:]*=np.linspace(1,0,F//3)
    # slight stereo width on bed only
    d=int(.011*SR); bed=x-v; L=v+bed; R=v+np.concatenate([bed[:d]*.9,bed[:-d]])*.95
    p=f'/opt/vve/work/{n:02d}_mix.wav'; os.makedirs('/opt/vve/work',exist_ok=True); sf.write(p,np.tanh(np.stack([L,R],1)*.9).astype(np.float32),SR)
    return p
# ---------- encode ----------
def finish(n,video,audio,dur):
    o=f'{ROOT}/Final_Videos/{n:02d}_Viral_Video.mp4'
    r=subprocess.run(['ffmpeg','-hide_banner','-i',audio,'-af','loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json','-f','null','-'],capture_output=True,text=True).stderr
    j=json.loads(r[r.rindex('{'):]); af=f"loudnorm=I=-14:TP=-1.5:LRA=9:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,aresample=192000,alimiter=limit=0.78:attack=3:release=60:level=disabled"
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',video,'-i',audio,'-map','0:v','-map','1:a','-c:v','copy','-af',af,'-ar','48000','-c:a','aac','-b:a','192k','-t',f'{dur:.3f}','-movflags','+faststart',o],check=True); return o
def render_parallel(script,n,frames,procs=4):
    """Runs `python script --part a b out` in parallel and concatenates."""
    os.makedirs('/opt/vve/work',exist_ok=True); cut=np.linspace(0,frames,procs+1).astype(int); ps=[];fs=[]
    for i in range(procs):
        f=f'/opt/vve/work/{n:02d}_{i}.mp4'; fs.append(f); ps.append(subprocess.Popen([sys.executable,script,'--part',str(cut[i]),str(cut[i+1]),f]))
    assert all(p.wait()==0 for p in ps),'render part failed'
    open(f'/opt/vve/work/{n}.txt','w').write(''.join(f"file '{f}'\n" for f in fs)); v=f'/opt/vve/work/{n:02d}_v.mp4'
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',f'/opt/vve/work/{n}.txt','-c','copy',v],check=True); return v
def pipe(out,w=W,h=H,crf=17):
    return subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgba','-s',f'{w}x{h}','-r',str(FPS),'-i','-','-vf','format=yuv420p','-c:v','libx264','-preset','medium','-crf',str(crf),'-g','30','-threads','1','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',out],stdin=subprocess.PIPE)
