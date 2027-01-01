import numpy as np, json, subprocess
from scipy.io import wavfile
from scipy.ndimage import uniform_filter1d
SR=48000; _,mu=wavfile.read('music.wav'); _,sx=wavfile.read('sfx.wav'); _,v=wavfile.read('voice_C.wav'); v=v.astype(np.float32)/32768
N=len(mu); v=np.pad(v,(0,max(0,N-len(v))))[:N]; act=np.sqrt(uniform_filter1d(v**2,int(.05*SR))); vr=np.sqrt((v[act>.02]**2).mean())
g=(act>.012).astype(np.float32); g=uniform_filter1d(g,int(.35*SR)); duck=1-.42*np.clip(g*1.3,0,1)
mr=np.sqrt((mu**2).mean()); mu=mu*(vr*10**(-11/20)/mr); sx=sx*(vr*10**(-16/20)/np.sqrt((sx**2).mean())) 
# gentle peak control on music
mu=np.tanh(mu*2.2)/2.2
TL={x['id']:x for x in json.load(open('tl_C.json'))}; D0=TL['13']['end']+1.55; t=np.arange(N)/SR
ps=[(0,1),(TL['12']['end'],1),(TL['12']['end']+.5,1.5),(TL['13']['start']-.9,1.5),(D0-.3,1.2),(D0-.1,2.2),(TL['14']['start']-.15,2.2),(TL['14']['start'],1.5),(TL['14']['end'],1.5),(TL['14']['end']+.3,2.2),(TL['15']['start']-.8,2.1),(TL['15']['start']-.2,1),(TL['15']['end'],1),(TL['15']['end']+.4,1.6),(N/SR,1.6)]
lift=np.interp(t,*zip(*ps))[:,None]; mu=mu*lift; sx=sx*np.where((t>D0-.1)&(t<TL['15']['start']-.5),1.5,1)[:,None]
wavfile.write('score_only.wav',SR,(np.clip(mu/np.abs(mu).max()*.8,-1,1)*32767).astype(np.int16)); wavfile.write('sfx_only.wav',SR,(np.clip(sx/np.abs(sx).max()*.8,-1,1)*32767).astype(np.int16))
m=v[:,None]+mu*duck[:,None]+sx*(1-.18*np.clip(g*1.3,0,1))[:,None]; f=int(.012*SR); m[:f]*=np.linspace(0,1,f)[:,None]; m[-f:]*=np.linspace(1,0,f)[:,None]
for nm,b in (('voice',v),('music under',(mu*duck[:,None]).mean(1)),('sfx',sx.mean(1))):
    k=act>.02; print(nm,'dB while speaking',round(20*np.log10(np.sqrt((b[k]**2).mean())+1e-9),1))
m/=max(1,np.abs(m).max()/.98); wavfile.write('mix_raw.wav',SR,m.astype(np.float32))
q=subprocess.run('ffmpeg -hide_banner -i mix_raw.wav -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null -',shell=True,capture_output=True,text=True).stderr; j=json.loads(q[q.rindex('{'):]); gain=-14-float(j['input_i'])
subprocess.run(f'ffmpeg -v error -y -i mix_raw.wav -af "volume={gain}dB,aresample=192000,alimiter=limit=0.80:attack=4:release=90:level=false,aresample=48000" -c:a pcm_s16le mix.wav',shell=True)
print(j['input_i'],'gain',round(gain,2)); print(subprocess.run('ffmpeg -hide_banner -i mix.wav -af ebur128=peak=true -f null - 2>&1 | tail -14',shell=True,capture_output=True,text=True).stdout)
