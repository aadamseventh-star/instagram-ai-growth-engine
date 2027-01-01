# fast decoder (taew2_2, MIT). tdec.py name ...
import torch,sys,time,subprocess,torch.nn.functional as F; from safetensors.torch import load_file
torch.set_num_threads(4); S={k[8:]:v.float() for k,v in load_file('gen/tae/diffusion_pytorch_model.safetensors').items() if k.startswith('decoder.')}
def cv(x,n): w=S[n+'.weight']; return F.conv2d(x,w,S.get(n+'.bias'),padding=w.shape[-1]//2)
def dec(L):   # streaming: one latent frame at a time, memory of the previous frame kept per block
    M={}; out=[]
    def run(x,b):
        if b==3: out.append((F.pixel_shuffle(cv(F.relu(x),'conv_out'),2).clamp(0,1)*255).round().byte()); return
        for m in range(3):
            n=f'blocks.{b}.mem_blocks.{m}.'; p=M.get(n,torch.zeros_like(x)); M[n]=x; y=cv(torch.cat([x,p],1),n+'conv1'); y=cv(F.relu(y),n+'conv2'); y=cv(F.relu(y),n+'conv3'); x=F.relu(x+y)
        x=F.interpolate(x,scale_factor=2); _,C,H,W=x.shape; x=cv(x,f'blocks.{b}.time_grow').reshape(-1,C,H,W)
        for z in x.split(1): run(cv(z,f'blocks.{b}.conv_out'),b+1)
    for z in L[0].permute(1,0,2,3).split(1): run(F.relu(cv(torch.tanh(z/3)*3,'conv_in')),0)
    return torch.cat(out)[3:]
for n in sys.argv[1:]:
    t=time.time()
    with torch.inference_mode(): x=dec(torch.load(f'gen/vid/{n}.pt').float())
    x=x.permute(0,2,3,1).contiguous().numpy(); N,H,W,_=x.shape
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-crf','8','-pix_fmt','yuv444p','-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',f'gen/vid/{n}.mp4'],stdin=subprocess.PIPE); p.communicate(x.tobytes()); print(n,x.shape,round(time.time()-t),'s',flush=True)
