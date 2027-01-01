"""3D helpers: signed-distance-field sculpting -> mesh -> Blender Cycles (CPU)."""
import numpy as np, os, math, bpy, hashlib
from mathutils import Vector, Matrix
CACHE='/opt/vve/work/mesh'; os.makedirs(CACHE,exist_ok=True)
A=lambda *v:np.array(v,np.float32)
def ell(p,c,r): # approximate ellipsoid SDF
    q=(p-A(*c)); r=A(*r); k0=np.linalg.norm(q/r,axis=-1); k1=np.linalg.norm(q/(r*r),axis=-1)+1e-6; return k0*(k0-1)/k1
def sph(p,c,r): return np.linalg.norm(p-A(*c),axis=-1)-r
def cap(p,a,b,ra,rb=None):
    rb=ra if rb is None else rb; a=A(*a);b=A(*b);ab=b-a;h=np.clip(((p-a)@ab)/(ab@ab),0,1); return np.linalg.norm(p-a-h[...,None]*ab,axis=-1)-(ra+(rb-ra)*h)
def chain(p,pts,rs,k=.05):
    d=None
    for i in range(len(pts)-1):
        e=cap(p,pts[i],pts[i+1],rs[i],rs[i+1]); d=e if d is None else su(d,e,k)
    return d
def box(p,c,h,r=.0): q=np.abs(p-A(*c))-A(*h)+r; return np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(q.max(-1),0)-r
def su(a,b,k=.1): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def ss(a,b,k=.05): h=np.clip(.5-.5*(b+a)/k,0,1); return a*(1-h)-b*h+k*h*(1-h)   # a minus b
def sym(p): q=p.copy(); q[...,0]=np.abs(q[...,0]); return q
def mesh(name,fn,lo,hi,step,mat=None,key='',smooth=True):
    import inspect
    from skimage.measure import marching_cubes
    h=hashlib.md5((inspect.getsource(fn)+str((lo,hi,step,key))).encode()).hexdigest()[:14]; f=f'{CACHE}/{name}_{h}.npz'
    if not os.path.exists(f):
        ax=[np.arange(a,b+step,step,dtype=np.float32) for a,b in zip(lo,hi)]; vol=np.empty([len(a) for a in ax],np.float32)
        Y,Z=np.meshgrid(ax[1],ax[2],indexing='ij')
        for i in range(0,len(ax[0]),16):
            xs=ax[0][i:i+16]; p=np.empty((len(xs),)+Y.shape+(3,),np.float32); p[...,0]=xs[:,None,None]; p[...,1]=Y; p[...,2]=Z; vol[i:i+16]=fn(p)
        v,t,n,_=marching_cubes(vol,0.0,spacing=(step,)*3); v=v+np.array([a[0] for a in ax]); np.savez(f,v=v.astype(np.float32),t=t.astype(np.int32))
    z=np.load(f); v,t=z['v'],z['t'][:,::-1]
    m=bpy.data.meshes.new(name); m.vertices.add(len(v)); m.vertices.foreach_set('co',v.ravel()); m.loops.add(t.size); m.loops.foreach_set('vertex_index',t.ravel().astype(np.int32)); m.polygons.add(len(t)); m.polygons.foreach_set('loop_start',np.arange(0,t.size,3,dtype=np.int32)); m.polygons.foreach_set('loop_total',np.full(len(t),3,np.int32)); m.update(calc_edges=True); m.validate()
    m.polygons.foreach_set('use_smooth',np.full(len(m.polygons),smooth))
    o=bpy.data.objects.new(name,m); bpy.context.scene.collection.objects.link(o)
    if mat: m.materials.append(mat)
    return o
def rgb(h): h=h.lstrip('#'); return tuple(((int(h[i:i+2],16)/255)**2.2) for i in(0,2,4))+(1,)
def mat(name,color,rough=.5,sss=0,coat=0,metal=0,emit=0,alpha=1,bump=0,bscale=40,trans=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; s=lambda k,v:b.inputs[k].__setattr__('default_value',v)
    s('Base Color',rgb(color)); s('Roughness',rough); s('Metallic',metal); s('Coat Weight',coat); s('Coat Roughness',.12); s('Alpha',alpha)
    if sss: s('Subsurface Weight',sss); s('Subsurface Radius',(.12,.05,.03)); s('Subsurface Scale',.6)
    if emit: s('Emission Color',rgb(color)); s('Emission Strength',emit)
    if trans: s('Transmission Weight',trans); s('IOR',1.33)
    if bump:
        nt=m.node_tree; n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=bscale; n.inputs['Detail'].default_value=6; bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.02; tc=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'],n.inputs['Vector']); nt.links.new(n.outputs['Fac'],bp.inputs['Height']); nt.links.new(bp.outputs['Normal'],b.inputs['Normal'])
    return m
def ball(name,r,m,seg=32,loc=(0,0,0)):
    import bmesh
    me=bpy.data.meshes.new(name); b=bmesh.new(); bmesh.ops.create_uvsphere(b,u_segments=seg,v_segments=seg//2,radius=r); b.to_mesh(me); b.free(); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.materials.append(m); o=bpy.data.objects.new(name,me); o.location=loc; bpy.context.scene.collection.objects.link(o); return o
def quad(name,c,sx,sy,m,rot=(0,0,0)):
    me=bpy.data.meshes.new(name); me.from_pydata([(-sx,-sy,0),(sx,-sy,0),(sx,sy,0),(-sx,sy,0)],[],[(0,1,2,3)]); me.materials.append(m); o=bpy.data.objects.new(name,me); o.location=c; o.rotation_euler=rot; bpy.context.scene.collection.objects.link(o); return o
def area(name,loc,target,power,size,color='#FFFFFF'):
    l=bpy.data.lights.new(name,'AREA'); l.energy=power; l.size=size; l.color=rgb(color)[:3]; o=bpy.data.objects.new(name,l); o.location=loc; o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.collection.objects.link(o); return o
def reset(bg='#7FB6C4',strength=.7):
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; n=w.node_tree.nodes['Background']; n.inputs[0].default_value=rgb(bg); n.inputs[1].default_value=strength
    c=bpy.data.cameras.new('cam'); o=bpy.data.objects.new('cam',c); s.collection.objects.link(o); s.camera=o; c.sensor_fit='VERTICAL'; c.sensor_height=24; c.clip_start=.01; c.clip_end=5000; return s,o,n
def look(cam,loc,tgt,lens=50,roll=0,dof=None,fstop=2.8):
    cam.location=loc; q=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y'); m=q.to_matrix().to_4x4(); cam.rotation_euler=(m@Matrix.Rotation(roll,4,'Z')).to_euler(); cam.data.lens=lens; cam.data.dof.use_dof=dof is not None
    if dof is not None: cam.data.dof.focus_distance=dof; cam.data.dof.aperture_fstop=fstop
def setup(s,spp=12,pct=100):
    s.render.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.06; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.denoising_prefilter='FAST'; c.max_bounces=5; c.diffuse_bounces=2; c.glossy_bounces=2; c.transmission_bounces=4; c.transparent_max_bounces=6; c.caustics_reflective=c.caustics_refractive=False; c.sample_clamp_indirect=4; c.seed=3
    s.render.resolution_x=1080; s.render.resolution_y=1920; s.render.resolution_percentage=pct; s.render.use_persistent_data=True; s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; s.render.image_settings.file_format='JPEG'; s.render.image_settings.quality=96; s.render.threads_mode='AUTO'
def show(o,v): o.hide_render=not v
def run(s,setframe,n,fps,out):
    """python script --frames a b [step] | --still dir t1,t2 pct spp"""
    import sys,time
    a=sys.argv
    if '--still' in a:
        i=a.index('--still'); d=a[i+1]; os.makedirs(d,exist_ok=True); setup(s,int(a[i+4]) if len(a)>i+4 else 8,int(a[i+3]) if len(a)>i+3 else 35)
        for t in a[i+2].split(','):
            t0=time.time(); setframe(float(t)); s.render.filepath=f'{d}/{float(t):06.2f}.jpg'; bpy.ops.render.render(write_still=True); print('STILL',t,round(time.time()-t0,1),flush=True)
    else:
        i=a.index('--frames'); f0,f1=int(a[i+1]),int(a[i+2]); os.makedirs(out,exist_ok=True); setup(s,int(a[i+3]) if len(a)>i+3 else 12); t0=time.time(); k=0
        for f in range(f0,min(f1,n)):
            p=f'{out}/{f:05d}.jpg'
            if os.path.exists(p): continue
            setframe(f/fps); s.render.filepath=p+'.tmp.jpg'; bpy.ops.render.render(write_still=True); os.rename(p+'.tmp.jpg',p); k+=1
            if k%20==0: print('F',f,round((time.time()-t0)/k,2),'s/f',flush=True)
