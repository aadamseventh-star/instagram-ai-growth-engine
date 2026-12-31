"""re-render selected parts only: python3 patch.py out.mp4 25 26 ..."""
from render import *; from multiprocessing import Pool
if __name__=='__main__':
    N=int(DUR*FPS); K=30; d=f'{HERE}/.cache/parts'
    with Pool(4) as p: p.map(part,[(k*N//K,(k+1)*N//K,4/3,f'{d}/{k:02d}.mkv') for k in map(int,sys.argv[2:])],1)
    subprocess.check_call(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',f'{d}/l.txt','-c','copy',sys.argv[1]])
