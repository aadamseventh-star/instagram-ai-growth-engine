"""python render.py bake | sheet t0 t1 n out.png | full out.mp4 [ss]"""
import sys,subprocess,os; from film import *
def surf(ss): return skia.Surface(int(W*ss),int(H*ss))
def shot(S,ss,t):
    c=S.getCanvas(); c.save(); c.clear(skia.ColorBLACK); c.scale(ss,ss); frame(c,t); c.restore(); return S.toarray(colorType=skia.kRGBA_8888_ColorType)
def part(a):
    i0,i1,ss,out=a; S=surf(ss); w,h=int(W*ss),int(H*ss)
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',f'{w}x{h}','-r','60','-i','-','-vf','scale=1080:1920:flags=lanczos','-c:v','libx264','-preset','veryfast','-qp','8','-pix_fmt','yuv444p',out],stdin=subprocess.PIPE)
    for i in range(i0,i1): p.stdin.write(shot(S,ss,i/FPS).tobytes())
    p.stdin.close(); assert p.wait()==0; return out
if __name__=='__main__':
    m=sys.argv[1]
    if m=='bake': bake()
    if m=='sheet':
        ts=[float(x) for x in sys.argv[2].split(',')]; ss=float(sys.argv[4]) if len(sys.argv)>4 else 1/3; S=surf(ss); from PIL import Image
        ims=[shot(S,ss,t).copy()[...,:3] for t in ts]; n=min(6,len(ims)); rows=[np.concatenate(ims[i:i+n]+[ims[0]*0]*(n-len(ims[i:i+n])),1) for i in range(0,len(ims),n)]; Image.fromarray(np.concatenate(rows,0)).save(sys.argv[3])
    if m=='full':
        from multiprocessing import Pool
        ss=float(sys.argv[3]) if len(sys.argv)>3 else 4/3; N=int(DUR*FPS); K=30; d=f'{HERE}/.cache/parts'; os.makedirs(d,exist_ok=True)
        J=[(k*N//K,(k+1)*N//K,ss,f'{d}/{k:02d}.mkv') for k in range(K)]
        with Pool(4) as p:
            for r in p.imap_unordered(part,J): print(r[-6:],end=' ',flush=True)
        open(f'{d}/l.txt','w').write(''.join(f"file '{j[3]}'\n" for j in J))
        subprocess.check_call(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',f'{d}/l.txt','-c','copy',sys.argv[2]])
