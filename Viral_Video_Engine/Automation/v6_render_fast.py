import sys,time,os
sys.path.insert(0,os.getcwd()); sys.argv=['x']
import v6_bucket as v, bpy
from g3 import setup
setup(v.s,2,75); c=v.s.cycles; c.max_bounces=3; c.diffuse_bounces=1; c.glossy_bounces=1
k=0;t0=time.time();D='/opt/vve/work/v6f'
for f in [*range(0,1080,2),*range(1,1080,2)]:
    p=f'{D}/{f:05d}.jpg'
    if os.path.exists(p): continue
    v.setframe(f/30); v.s.render.filepath=p+'.tmp.jpg'; bpy.ops.render.render(write_still=True); os.rename(p+'.tmp.jpg',p); k+=1
    if k%40==0: print('F',f,round((time.time()-t0)/k,2),flush=True)
