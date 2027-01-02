"""Building blocks for Video 6: posable 3D figures, stone wall, trees, water, huts. All geometry and materials are made here."""
from g3 import *
import bmesh, random
V=Vector
def link(o): bpy.context.scene.collection.objects.link(o); return o
def empty(name='e',parent=None): o=link(bpy.data.objects.new(name,None)); o.parent=parent; return o
def me_from(name,v,f,m,smooth=True,cols=None):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(x) for x in v],[],f); me.polygons.foreach_set('use_smooth',[smooth]*len(me.polygons)); me.materials.append(m)
    if cols is not None: a=me.color_attributes.new('c','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.asarray(cols,np.float32).ravel())
    return me
def obj(name,me,parent=None,loc=(0,0,0),sc=1.,rot=(0,0,0)):
    o=link(bpy.data.objects.new(name,me)); o.parent=parent; o.location=loc; o.scale=(sc,)*3 if not isinstance(sc,(tuple,list)) else sc; o.rotation_euler=rot; return o
def tube(pts,rs,seg=12,cap_=True):
    v=[];f=[]; n=len(pts); pts=[V(p) for p in pts]; prev=None
    for i,p in enumerate(pts):
        d=(pts[min(i+1,n-1)]-pts[max(i-1,0)]).normalized(); u=(prev-d*prev.dot(d)).normalized() if prev else d.orthogonal().normalized(); prev=u; w=d.cross(u)
        for k in range(seg): a=2*math.pi*k/seg; v.append(p+(u*math.cos(a)+w*math.sin(a))*rs[i])
    for i in range(n-1):
        for k in range(seg): a,b=i*seg+k,i*seg+(k+1)%seg; f.append((a,b,b+seg,a+seg))
    if cap_: f.append(tuple(range(seg))[::-1]); f.append(tuple((n-1)*seg+k for k in range(seg)))
    return v,f
def capsule(L,r0,r1,m,seg=14):
    pts=[];rs=[]
    for i in range(6): a=math.pi/2*(1-i/5); pts.append((0,0,-r0*math.sin(a)*.999)); rs.append(max(1e-3,r0*math.cos(a)))
    for i in range(6): a=math.pi/2*i/5; pts.append((0,0,L+r1*math.sin(a))); rs.append(max(1e-3,r1*math.cos(a)))
    v,f=tube(pts,rs,seg); return me_from('cap',v,f,m)
def along(a,b): d=V(b)-V(a); return Matrix.Translation(V(a))@d.to_track_quat('Z','Y').to_matrix().to_4x4()
def ik3(a,b,l1,l2,pole):
    a,b=V(a),V(b); d=b-a; D=max(.02,min(d.length,(l1+l2)*.999)); u=d.normalized(); b=a+u*D; x=(l1*l1-l2*l2+D*D)/(2*D); h=math.sqrt(max(0,l1*l1-x*x)); p=V(pole); p=p-u*p.dot(u)
    p=p.normalized() if p.length>1e-4 else V((0,-1,0)); return a+u*x+p*h,b
# ---------- node materials
def nodes(name): m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; return m,nt,nt.nodes['Principled BSDF']
def N_(nt,t,**k):
    n=nt.nodes.new(t)
    for a,b in k.items():
        if a.startswith('i_'): n.inputs[a[2:].replace('_',' ')].default_value=b
        else: setattr(n,a,b)
    return n
def ramp(nt,src,stops):
    r=nt.nodes.new('ShaderNodeValToRGB'); e=r.color_ramp.elements
    while len(e)<len(stops): e.new(.5)
    for x,(p,c) in zip(e,stops): x.position=p; x.color=rgb(c) if isinstance(c,str) else (c,c,c,1)
    nt.links.new(src,r.inputs[0]); return r.outputs[0]
def mixc(nt,f,a,b,mode='MIX'):
    m=nt.nodes.new('ShaderNodeMix'); m.data_type='RGBA'; m.blend_type=mode
    for i,x in((0,f),(6,a),(7,b)):
        if hasattr(x,'links'): nt.links.new(x,m.inputs[i])
        else: m.inputs[i].default_value=x if not isinstance(x,str) else rgb(x)
    return m.outputs[2]
def math_(nt,op,a,b): 
    m=nt.nodes.new('ShaderNodeMath'); m.operation=op
    for i,x in enumerate((a,b)):
        if hasattr(x,'links'): nt.links.new(x,m.inputs[i])
        else: m.inputs[i].default_value=x
    return m.outputs[0]
def stone_mat(name,moss=1.,base=('#8C8A80','#5F5E58')):
    m,nt,b=nodes(name); L=nt.links; tc=nt.nodes.new('ShaderNodeTexCoord').outputs['Object']; geo=nt.nodes.new('ShaderNodeNewGeometry'); pos=geo.outputs['Position']
    at=N_(nt,'ShaderNodeVertexColor',layer_name='c').outputs[0]; n1=N_(nt,'ShaderNodeTexNoise',i_Scale=2.2,i_Detail=8.,i_Roughness=.65); n2=N_(nt,'ShaderNodeTexNoise',i_Scale=.33,i_Detail=5.,i_Roughness=.6); n3=N_(nt,'ShaderNodeTexNoise',i_Scale=14.,i_Detail=4.)
    for n in(n1,n2,n3): L.new(tc,n.inputs['Vector'])
    st=ramp(nt,n1.outputs[0],[(.3,base[1]),(.7,base[0])]); st=mixc(nt,.75,st,at,'MULTIPLY')
    sep=nt.nodes.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Normal'],sep.inputs[0]); up=math_(nt,'MULTIPLY',sep.outputs[2],.16); k=math_(nt,'ADD',math_(nt,'ADD',n2.outputs[0],up),math_(nt,'MULTIPLY',n1.outputs[0],.22))
    mk=ramp(nt,k,[(.60+.5*(1-moss),0.),(.68+.5*(1-moss),1.)]); mc=ramp(nt,n3.outputs[0],[(.3,'#334822'),(.55,'#5B7434'),(.75,'#8C9A4E')]); L.new(mixc(nt,mk,st,mc),b.inputs['Base Color']); b.inputs['Roughness'].default_value=.92
    bp=N_(nt,'ShaderNodeBump',i_Strength=.75,i_Distance=.06); h=math_(nt,'ADD',n1.outputs[0],math_(nt,'MULTIPLY',n3.outputs[0],math_(nt,'ADD',math_(nt,'MULTIPLY',mk,.9),.25))); L.new(h,bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal']); return m
def earth_mat():
    m,nt,b=nodes('earth'); L=nt.links; tc=nt.nodes.new('ShaderNodeTexCoord').outputs['Object']; nz=N_(nt,'ShaderNodeTexNoise',i_Scale=1.1,i_Detail=8.); L.new(tc,nz.inputs['Vector'])
    wr=nt.nodes.new('ShaderNodeVectorMath'); wr.operation='ADD'; sc=nt.nodes.new('ShaderNodeVectorMath'); sc.operation='SCALE'; sc.inputs[3].default_value=.5; L.new(nz.outputs[1],sc.inputs[0]); L.new(tc,wr.inputs[0]); L.new(sc.outputs[0],wr.inputs[1])
    vo=N_(nt,'ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE',i_Scale=1.5); L.new(wr.outputs[0],vo.inputs['Vector']); cr=ramp(nt,vo.outputs[0],[(.0,0.),(.055,1.)]); c=ramp(nt,nz.outputs[0],[(.3,'#A98D69'),(.7,'#D2BD99')]); L.new(mixc(nt,cr,'#4E3D2C',c),b.inputs['Base Color']); b.inputs['Roughness'].default_value=.95
    bp=N_(nt,'ShaderNodeBump',i_Strength=.9,i_Distance=.10); L.new(math_(nt,'ADD',cr,math_(nt,'MULTIPLY',nz.outputs[0],.8)),bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal']); return m
def wood_mat(name,a='#7A4E2B',c='#B07B47',sc=(9,9,1.2)):
    m,nt,b=nodes(name); L=nt.links; tc=nt.nodes.new('ShaderNodeTexCoord').outputs['Object']; mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=sc; L.new(tc,mp.inputs[0]); n=N_(nt,'ShaderNodeTexNoise',i_Scale=3.,i_Detail=7.); L.new(mp.outputs[0],n.inputs['Vector']); L.new(ramp(nt,n.outputs[0],[(.3,a),(.7,c)]),b.inputs['Base Color']); b.inputs['Roughness'].default_value=.7
    bp=N_(nt,'ShaderNodeBump',i_Strength=.5,i_Distance=.02); L.new(n.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal']); return m
def water_mat(name,deep='#1B7FA8',foam=True):
    m,nt,b=nodes(name); L=nt.links; b.inputs['Roughness'].default_value=.12; b.inputs['Coat Weight'].default_value=.6
    if foam: at=N_(nt,'ShaderNodeVertexColor',layer_name='c').outputs[0]; n=N_(nt,'ShaderNodeTexNoise',i_Scale=3.,i_Detail=6.); tc=nt.nodes.new('ShaderNodeTexCoord').outputs['Object']; L.new(tc,n.inputs['Vector']); k=ramp(nt,math_(nt,'ADD',at,math_(nt,'MULTIPLY',n.outputs[0],.9)),[(.72,0.),(.95,1.)]); L.new(mixc(nt,k,deep,'#F4FBFF'),b.inputs['Base Color']); bp=N_(nt,'ShaderNodeBump',i_Strength=.5,i_Distance=.08); L.new(n.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
    else: b.inputs['Base Color'].default_value=rgb(deep)
    return m
def leaf_mat():
    m,nt,b=nodes('leaf'); L=nt.links; at=N_(nt,'ShaderNodeVertexColor',layer_name='c').outputs[0]; L.new(at,b.inputs['Base Color']); b.inputs['Roughness'].default_value=.55; b.inputs['Emission Strength'].default_value=.10; L.new(at,b.inputs['Emission Color']); return m
def sky(world,top='#3E8FDB',hor='#CFE6F2',cloud=.9,strength=.8):
    nt=world.node_tree; b=nt.nodes['Background']
    for n in list(nt.nodes):
        if n.name not in('Background','World Output'): nt.nodes.remove(n)
    tc=nt.nodes.new('ShaderNodeTexCoord').outputs['Generated']; sp=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc,sp.inputs[0]); g=ramp(nt,sp.outputs[2],[(0.,hor),(.55,top)])
    mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,2.6); nt.links.new(tc,mp.inputs[0]); n=N_(nt,'ShaderNodeTexNoise',i_Scale=2.4,i_Detail=8.,i_Roughness=.58); nt.links.new(mp.outputs[0],n.inputs['Vector']); k=ramp(nt,n.outputs[0],[(.52,0.),(.68,cloud)]); nt.links.new(mixc(nt,k,g,'#FFFFFF'),b.inputs[0]); b.inputs[1].default_value=strength; return nt
# ---------- wall
def block_geo(w,d,h,bev=.07):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1.); [setattr(v,'co',V((v.co.x*w,v.co.y*d,v.co.z*h))) for v in bm.verts]; bmesh.ops.bevel(bm,geom=list(bm.edges),offset=bev,segments=2,affect='EDGES',profile=.6); bm.verts.index_update(); v=[x.co.copy() for x in bm.verts]; f=[tuple(q.index for q in p.verts) for p in bm.faces]; bm.free(); return v,f
def layout(x0,x1,z1,rh=.95,seed=4):
    r=random.Random(seed); out=[]; z=0
    while z<z1:
        h=rh*r.uniform(.85,1.15); x=x0-r.random()*1.5
        while x<x1: w=r.uniform(1.0,2.3); out.append((x+w/2,z+h/2,w-.05,h-.05,r.uniform(-.10,.10),r.uniform(.72,1.1),r.uniform(-.012,.012))); x+=w
        z+=h
    return out
def wall(name,blocks,m,depth=1.4):
    v=[];f=[];c=[]
    for(x,z,w,h,dy,sh,rt) in blocks:
        bv,bf=block_geo(w,depth,h,.06); k=len(v); R=Matrix.Rotation(rt,3,'Y')
        for q in bv: p=R@q; v.append((p.x+x,p.y+dy,p.z+z)); c.append((sh,sh*.99,sh*.96,1))
        f+=[tuple(i+k for i in q) for q in bf]
    return obj(name,me_from(name,v,f,m,False,c))
# ---------- vegetation
def leaves(n,cent,rad,size,seed,cols):
    r=random.Random(seed); v=[];f=[];c=[]
    for i in range(n):
        q=r.choices(range(len(cent)),weights=[x**2 for x in rad])[0]; d=V((r.gauss(0,1),r.gauss(0,1),r.gauss(0,1))).normalized(); p=V(cent[q])+d*rad[q]*(r.random()**.35); nrm=(d+V((r.gauss(0,.5),r.gauss(0,.5),.5))).normalized(); u=nrm.orthogonal().normalized(); u=Matrix.Rotation(r.random()*6.28,3,nrm)@u; w=nrm.cross(u); s=size*r.uniform(.7,1.3); k=len(v)
        v+=[p-u*s,p-w*s*.42+nrm*s*.1,p+u*s,p+w*s*.42+nrm*s*.1]; f.append((k,k+1,k+2,k+3)); cc=rgb(r.choice(cols)); sh=.55+.55*max(0,min(1,.5+.5*d.z)); c+=[(cc[0]*sh,cc[1]*sh,cc[2]*sh,1)]*4
    return v,f,c
def tree_mesh(seed,wood,leaf,cols=('#4F9A2E','#6DB53A','#8CCB4A','#3B7F2A')):
    r=random.Random(seed); lean=r.uniform(-.25,.25); tp=[(lean*math.sin(z*.6)+.08*math.sin(z*2+seed),.08*math.cos(z*1.7+seed),z) for z in np.linspace(0,4.2,12)]; v,f=tube(tp,list(np.linspace(.24,.07,12)),10)
    v=list(v); nb=[]
    for i in range(7):
        z=r.uniform(1.9,4.1); a=i*2.4+r.random(); b0=V(tp[min(11,int(z/4.2*11))]); L=r.uniform(.9,1.5)*(1.25-.15*z); e=b0+V((math.cos(a)*L,math.sin(a)*L,.55*L)); bv,bf=tube([b0,(b0+e)/2+V((0,0,.12)),e],[.07,.05,.025],6); k=len(v); v+=bv; f+=[tuple(j+k for j in q) for q in bf]; nb.append(tuple(e))
    t=me_from('trunk',v,f,wood); cen=nb+[(tp[-1][0],tp[-1][1],4.6),(tp[-1][0]+.3,0,4.0)]; lv,lf,lc=leaves(2600,cen,[.72]*7+[1.0,.95],.115,seed,cols); return t,me_from('leaves',lv,lf,leaf,False,lc)
def grass_mesh(n,rx,ry,h,seed,m,cols=('#5E9A33','#7FB53F','#4A7F2B')):
    r=random.Random(seed); v=[];f=[];c=[]
    for i in range(n):
        x,y=r.uniform(-rx,rx),r.uniform(-ry,ry); a=r.random()*6.28; H=h*r.uniform(.5,1.2); w=.018; d=V((math.cos(a),math.sin(a),0)); b=V((r.gauss(0,.3),r.gauss(0,.3),0))*H; k=len(v); p=V((x,y,0)); v+=[p-d*w,p+d*w,p+b*.4+d*w*.7+V((0,0,H*.6)),p+b*.4-d*w*.7+V((0,0,H*.6)),p+b+V((0,0,H))]; f+=[(k,k+1,k+2,k+3),(k+3,k+2,k+4)]; cc=rgb(r.choice(cols)); c+=[(cc[0]*.45,cc[1]*.45,cc[2]*.45,1)]*2+[cc]*3
    return me_from('grass',v,f,m,False,c)
# ---------- figure (faces -y, feet on z=0, about 1.8 tall)
LM={}
def parts(m,key):
    if key in LM: return LM[key]
    b=bmesh.new(); bmesh.ops.create_uvsphere(b,u_segments=28,v_segments=18,radius=1.); me=bpy.data.meshes.new('s'); b.to_mesh(me); b.free(); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.materials.append(m)
    LM[key]=dict(ball=me,th=capsule(.42,.078,.058,m),sh=capsule(.42,.058,.045,m),ua=capsule(.30,.055,.045,m),fa=capsule(.30,.045,.038,m),to=capsule(.46,.115,.125,m),nk=capsule(.12,.05,.05,m)); return LM[key]
class Fig:
    def __init__(s,M,kind='plain',sc=1.,eyes=True):
        P=parts(M['skin'],'skin'); s.root=empty('fig'); s.sc=sc; s.o={}; s.kind=kind; s.all=[]
        for k,n in(('thL','th'),('thR','th'),('shL','sh'),('shR','sh'),('uaL','ua'),('uaR','ua'),('faL','fa'),('faR','fa'),('to','to'),('nk','nk'),('hd','ball'),('haL','ball'),('haR','ball'),('ftL','ball'),('ftR','ball')): s.o[k]=s.add(obj(k,P[n],s.root))
        s.hd=empty('head',s.root); s.body=empty('body',s.root)
        if eyes:
            B=parts(M['ink'],'ink')['ball']; s.eye=[s.add(obj('eye',B,s.hd)) for _ in(0,1)]; s.brow=[s.add(obj('brow',capmesh(M['ink']),s.hd)) for _ in(0,1)] if kind!='guard' else []
        else: s.eye=s.brow=[]
        s.mouth=s.add(obj('mouth',mouthmesh(M['ink']),s.hd)) if eyes else None
        if kind in('hero','small'):
            s.add(obj('scarf',M['scarf_me'],s.body,(0,0,.53))); s.tail=s.add(obj('tail',M['tail_me'],s.body,(.06,.12,.52))); s.add(obj('bun',parts(M['hair'],'hair')['ball'],s.hd,(0,.10,.25),.10))
        if kind=='guard': s.add(obj('tunic',M['tunic_me'],s.body)); s.add(obj('helm',M['helm_me'],s.hd)); s.add(obj('plume',M['plume_me'],s.hd,(0,.0,.20)))
        if kind=='king': s.add(obj('robe',M['robe_me'],s.body)); s.add(obj('crown',M['crown_me'],s.hd,(0,0,.14)))
        if kind=='villager': s.add(obj('cloth',M['cloth_me'],s.body))
    def add(s,o): s.all.append(o); return o
    def vis(s,v):
        for o in s.all: o.hide_render=not v
    def pose(s,loc=(0,0,0),rz=0,hip=.84,lean=0,side=0,hl=(.34,-.05,.86),hr=(-.34,-.05,.86),fl=(.12,0,.05),fr=(-.12,0,.05),yaw=0,nod=0,eye=1.,mood=0,hipx=0,elb=(0,1,-.4),tilt=0,smile=None):
        """hl/hr/fl/fr in body space; L is +x. mood -1 sad .. 1 angry"""
        s.root.location=loc; s.root.rotation_euler=(0,0,rz); s.root.scale=(s.sc,)*3
        pv=V((hipx,0,hip)); R=Matrix.Rotation(lean,4,'X')@Matrix.Rotation(side,4,'Y'); up=R@V((0,0,1)); ch=pv+up*.50; S=lambda k,a,b:setattr(s.o[k],'matrix_basis',along(a,b))
        S('to',pv+up*.03,ch); S('nk',ch+up*.04,ch+up*.3); hc=ch+up*.06+V((0,0,.27))+V((0,-.02,0)); H=Matrix.Translation(hc)@Matrix.Rotation(yaw,4,'Z')@Matrix.Rotation(nod+lean*.35,4,'X')@Matrix.Rotation(tilt,4,'Y'); s.hd.matrix_basis=H; s.o['hd'].matrix_basis=H@Matrix.Diagonal((.215,.205,.225,1)); s.body.matrix_basis=Matrix.Translation(pv)@R
        for sd,k,f in((1,'L',fl),(-1,'R',fr)):
            a=pv+V((sd*.085,0,0)); j,b=ik3(a,f,.42,.42,(sd*.15,-1,0)); S('th'+k,a,j); S('sh'+k,j,b); s.o['ft'+k].matrix_basis=Matrix.Translation(b+V((0,-.05,-.005)))@Matrix.Diagonal((.062,.12,.05,1))
        for sd,k,h in((1,'L',hl),(-1,'R',hr)):
            a=ch+(R@V((sd*.15,0,-.01))); j,b=ik3(a,h,.30,.30,(sd*.6+elb[0],elb[1],elb[2])); S('ua'+k,a,j); S('fa'+k,j,b); s.o['ha'+k].matrix_basis=Matrix.Translation(b)@Matrix.Diagonal((.062,.062,.062,1))
        for i,e in enumerate(s.eye):
            sd=1 if i==0 else -1; e.location=(sd*.078,-.187,.015); e.scale=(.027,.017,.050*max(.08,eye)); 
            if not s.brow: continue
            b=s.brow[i]; b.matrix_basis=Matrix.Translation(V((sd*.078,-.196,.105+.012*abs(mood)+.02*max(0,eye-1))))@Matrix.Rotation(sd*(-.45*mood),4,'Y')@Matrix.Rotation(math.pi/2,4,'Y')@Matrix.Translation(V((0,0,-.035)))
        if s.mouth:
            q=smile if smile is not None else (-.9 if mood<-.3 else -.45 if mood>.6 else .5 if mood>.2 else .1); s.mouth.location=(0,-.190,-.070-.012*abs(q)); s.mouth.scale=(1,1,q if abs(q)>.08 else .08)
        return ch
    def walk(s,loc,rz,ph,stride=.34,lift=.13,lean=.10,arms=True,**k):
        a=math.sin(ph); q=lambda p:(0,-stride*math.sin(p),.05+lift*max(0,math.cos(p))); l,r=q(ph),q(ph+math.pi); k.setdefault('hip',.82+.025*math.cos(2*ph))
        if arms: k.setdefault('hl',(.24,.26*a-.04,.90+.05*abs(a))); k.setdefault('hr',(-.24,-.26*a-.04,.90+.05*abs(a)))
        return s.pose(loc,rz,lean=lean,fl=(.10,l[1],l[2]),fr=(-.10,r[1],r[2]),**k)
def mouthmesh(m):
    if 'mouth' not in _cm: v,f=tube([(x,.25*x*x*6,(x*x/.0025-.45)*.030) for x in np.linspace(-.05,.05,9)],[.007]+[.0095]*7+[.007],8); _cm['mouth']=me_from('mouth',v,f,m)
    return _cm['mouth']
_cm={}
def capmesh(m):
    if m.name not in _cm: _cm[m.name]=capsule(.07,.013,.013,m,8)
    return _cm[m.name]
def lathe(prof,m,seg=32,cols=None,close=False):
    v=[];f=[]; n=len(prof)
    for r,z in prof:
        for k in range(seg): a=2*math.pi*k/seg; v.append((r*math.cos(a),r*math.sin(a),z))
    for i in range(n-1):
        for k in range(seg): a,b=i*seg+k,i*seg+(k+1)%seg; f.append((a,b,b+seg,a+seg))
    return me_from('lathe',v,f,m,True)
