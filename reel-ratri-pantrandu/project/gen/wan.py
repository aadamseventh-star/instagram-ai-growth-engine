# image -> video on CPU. usage wan.py name:still.png:frames[:seed] ...
import torch,sys,time,gc,os,subprocess; from PIL import Image; sys.path.insert(0,'gen'); from motions import MO
from diffusers import WanImageToVideoPipeline,UniPCMultistepScheduler
import numpy as np
torch.set_num_threads(4); BF=torch.bfloat16; D='gen/wan'; W,H=int(os.getenv('W',704)),int(os.getenv('H',1280)); t=time.time()
jobs=[a.split(':') for a in sys.argv[1:]]; pf='gen/vid/emb.pt'; os.makedirs('gen/vid',exist_ok=True); E=torch.load(pf) if os.path.exists(pf) else {}
need=[j[0] for j in jobs if E.get(j[0],(None,))[0]!=MO[j[0]]]
if need:
    from transformers import UMT5EncoderModel,AutoTokenizer
    tk=AutoTokenizer.from_pretrained(D+'/tokenizer'); te=UMT5EncoderModel.from_pretrained(D+'/text_encoder',torch_dtype=BF)
    for n in need:
        k=tk([MO[n]],padding='max_length',max_length=512,truncation=True,return_tensors='pt'); L=int(k.attention_mask.sum())
        with torch.inference_mode(): e=te(k.input_ids,k.attention_mask).last_hidden_state
        e=e.clone(); e[:,L:]=0; E[n]=(MO[n],e)
    torch.save(E,pf); del te; gc.collect(); print('encoded',round(time.time()-t),flush=True)
if not any(j[1]!='-' for j in jobs): raise SystemExit
p=WanImageToVideoPipeline.from_pretrained(D,text_encoder=None,tokenizer=None,image_encoder=None,image_processor=None,transformer_2=None,torch_dtype=BF)
p.scheduler=UniPCMultistepScheduler.from_config(p.scheduler.config,flow_shift=5.0); p.vae.enable_tiling(); p.enable_attention_slicing() if 0 else None
print('loaded',round(time.time()-t),flush=True)
for j in jobs:
    if j[1]=='-': continue
    n,f,nf=j[0],j[1],int(j[2]); sd=int(j[3]) if len(j)>3 else 43; o=f'gen/vid/{n}_{sd}'; t=time.time()
    im=Image.open(f).convert('RGB').resize((W,H),3)
    with torch.inference_mode(): L=p(image=im,prompt_embeds=E[n][1],guidance_scale=1.0,num_inference_steps=4,width=W,height=H,num_frames=nf,generator=torch.Generator().manual_seed(sd),output_type='latent').frames
    torch.save(L,o+'.pt'); print(n,'latent',tuple(L.shape),round(time.time()-t),flush=True)
open('gen/vid/done.flag','a').write(' '.join(sys.argv[1:])+'\n')
