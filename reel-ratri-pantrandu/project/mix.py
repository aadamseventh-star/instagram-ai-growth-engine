import numpy as np, json, subprocess
from scipy.io import wavfile
from scipy.ndimage import uniform_filter1d
SR=48000; _,mu=wavfile.read('music.wav'); _,sx=wavfile.read('sfx.wav'); _,v=wavfile.read('voice_C.wav'); v=v.astype(np.float32)/32768
N=len(mu); v=np.pad(v,(0,max(0,N-len(v))))[:N]; act=np.sqrt(uniform_filter1d(v**2,int(.05*SR))); vr=np.sqrt((v[act>.02]**2).mean())
g=(act>.012).astype(np.float32); g=uniform_filter1d(g,int(.35*SR)); duck=1-.42*np.clip(g*1.3,0,1)
mr=np.sqrt((mu**2).mean()); mu=mu*(vr*10**(-11/20)/mr); sx=sx*(vr*10**(-16/20)/np.sqrt((sx**2).mean())) 
# gentle peak control on music
mu=np.tanh(mu*2.2)/2.2
TL={x['id']:x for x in json.load(open('tl_C.json'))}; t=np.arange(N)/SR; e=lambda i:TL[i]['end']; st=lambda i:TL[i]['start']
ps=[(0,1.15),(st('06'),1.15),(st('06')+.2,1),(e('06'),1.3),(st('08'),1),(e('08'),1),(e('09')+.2,1.25),(st('10')-.2,1),(e('10'),1),(e('10')+.3,1.5),(st('11')-.1,1.1),(e('11'),1.1),(st('12')+1.0,1.3),(st('12')+2.4,1.5),(e('12'),1.1),(e('12')+.3,1.9),(st('13')-.5,1.1),(e('13'),1),(e('13')+.3,1.4),(st('14')-.2,1.05),(e('14'),1.05),(e('14')+.3,1.7),(N/SR,1.7)]
lift=np.interp(t,*zip(*ps))[:,None]; mu=mu*lift
wavfile.write('score_only.wav',SR,(np.clip(mu/np.abs(mu).max()*.8,-1,1)*32767).astype(np.int16)); wavfile.write('sfx_only.wav',SR,(np.clip(sx/np.abs(sx).max()*.8,-1,1)*32767).astype(np.int16))
m=v[:,None]+mu*duck[:,None]+sx*(1-.18*np.clip(g*1.3,0,1))[:,None]; f=int(.012*SR); m[:f]*=np.linspace(0,1,f)[:,None]; m[-f:]*=np.linspace(1,0,f)[:,None]
for nm,b in (('voice',v),('music under',(mu*duck[:,None]).mean(1)),('sfx',sx.mean(1))):
    k=act>.02; print(nm,'dB while speaking',round(20*np.log10(np.sqrt((b[k]**2).mean())+1e-9),1))
m/=max(1,np.abs(m).max()/.98); wavfile.write('mix_raw.wav',SR,m.astype(np.float32))
q=subprocess.run('ffmpeg -hide_banner -i mix_raw.wav -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null -',shell=True,capture_output=True,text=True).stderr; j=json.loads(q[q.rindex('{'):]); gain=-14-float(j['input_i'])
subprocess.run(f'ffmpeg -v error -y -i mix_raw.wav -af "volume={gain}dB,aresample=192000,alimiter=limit=0.80:attack=4:release=90:level=false,aresample=48000" -c:a pcm_s16le mix.wav',shell=True)
print(j['input_i'],'gain',round(gain,2)); print(subprocess.run('ffmpeg -hide_banner -i mix.wav -af ebur128=peak=true -f null - 2>&1 | tail -14',shell=True,capture_output=True,text=True).stdout)
