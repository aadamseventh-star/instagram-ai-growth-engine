import torch,sys,time,gc,os; from PIL import Image; sys.path.insert(0,'gen'); from shots import *
from diffusers import Flux2KleinPipeline
torch.set_num_threads(4); W,H=int(os.getenv('W',704)),int(os.getenv('H',1280)); D='gen/klein'; BF=torch.bfloat16
names=[n.split(':') for n in sys.argv[1:]] # name[:seed]
t=time.time(); pf='gen/still/emb.pt'; E=torch.load(pf) if os.path.exists(pf) else {}
need=[n[0] for n in names if E.get(n[0],(None,))[0]!=SH[n[0]][2]]
if need:
    p=Flux2KleinPipeline.from_pretrained(D,transformer=None,vae=None,torch_dtype=BF)
    with torch.inference_mode():
        for n in need: e=p.encode_prompt(SH[n][2]+('' if n[-1]=='2' else ST),device='cpu'); E[n]=(SH[n][2],e[0].clone())
    torch.save(E,pf); del p; gc.collect(); print('encoded',time.time()-t,flush=True)
p=Flux2KleinPipeline.from_pretrained(D,text_encoder=None,tokenizer=None,torch_dtype=BF); print('loaded',time.time()-t,flush=True)
for n,*s in names:
    s=int(s[0]) if s else SH[n][1]; t=time.time(); im=p(prompt_embeds=E[n][1],image=[Image.open(f'gen/ref/{r}_s.png').convert('RGB') for r in SH[n][0]] or None,width=W,height=H,num_inference_steps=4,generator=torch.Generator().manual_seed(s)).images[0]
    im.save(f'gen/still/{n}_{s}.png'); print(n,s,round(time.time()-t),'s',flush=True)
open('gen/still/done.flag','a').write(' '.join(sys.argv[1:])+'\n')
