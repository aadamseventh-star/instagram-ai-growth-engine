"""Video 2 - one nostril is half closed (3D). Real 3D geometry, Cycles path tracing."""
import json
from g3 import *; from head3d import *; import head3d
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); TM=json.load(open(f'{ROOT}/Voiceovers/02_timing.json')); L=TM['lines']; B=[l[0] for l in L]; E_=[l[1] for l in L]
DUR=28.0; FPS=30; NF=int(DUR*FPS)
cl=lambda x,a=0.,b=1.:max(a,min(b,x)); sg=lambda t,a,b:cl((t-a)/(b-a)); sm=lambda x:x*x*(3-2*x); lp=lambda a,b,k:a+(b-a)*k; lv=lambda a,b,k:tuple(lp(x,y,k) for x,y in zip(a,b))
s,cam,bg=reset('#9CC9D6',.75)
SK=mat('skin','#CF8560',.42,coat=.12); HR=mat('hair','#2B2438',.5,coat=.3); FL=mat('flesh','#D9705F',.38,coat=.4,bump=0); PK=mat('tissue','#E8475C',.25,coat=.9,bump=0); EY=mat('eye','#F7F7F4',.12,coat=1); IR=mat('iris','#1E6E78',.3); PU=mat('pup','#0A0A12',.15,coat=1); AIR=mat('air','#A9E4FF',.4,emit=1.0); SC=mat('scarf','#12B5A6',.75,bump=.5,bscale=60); NL=mat('nail','#F2C5B4',.2,coat=.8); PW=mat('pillow','#F3F6FB',.85); OFF=mat('grey','#7C8796',.7)
H=mesh('head',head,LO,HI,.0135,SK); hr=mesh('hair',hair,(-1.05,-1.1,-.9),(1.05,1.35,1.6),.0165,HR); br=mesh('brow',brow,(-.55,-.95,.25),(.55,-.6,.55),.01,HR)
bk=mesh('back',back,(-1.02,-.68,-1.95),(1.02,1.28,1.55),.0135,FL,key=str(CUT)); ft=mesh('front',front,(-1.02,-1.28,-1.95),(1.02,-.52,1.55),.0135,FL,key=str(CUT))
for o in(bk,ft): # skin outside, flesh on cut/inner faces
    o.data.materials.append(SK); me=o.data; n=len(me.polygons); c=np.empty(n*3,np.float32); me.polygons.foreach_get('center',c); c=c.reshape(-1,3); ins=(head(c)<-.012); me.polygons.foreach_set('material_index',np.where(ins,0,1).astype(np.int32))
def eyes(side):
    e=ball('eye',.155,EY,48,(side*.295,-.605,.16)); i=ball('iris',.077,IR,32); i.scale=(1,.35,1); i.parent=e; p=ball('pup',.038,PU,24); p.scale=(1,.35,1); p.parent=e; i.location=(0,-.142,0); p.location=(0,-.160,0); return [e,i,p]
EYL=eyes(-1)+eyes(1)
def scarf(p): r=np.hypot(p[...,0],(p[...,1]-.28)*1.0); d=np.hypot(r-.56,(p[...,2]+1.62+.05*np.sin(p[...,0]*4))*.8)-.19; return d+.012*np.sin(np.arctan2(p[...,1]-.28,p[...,0])*18+p[...,2]*9)
sc=mesh('scarf',scarf,(-1,-.75,-2.0),(1,1.2,-1.25),.022,SC)
HEAD=bpy.data.objects.new('HEAD',None); s.collection.objects.link(HEAD)
for o in [H,hr,br,bk,sc]+EYL[0::3]: o.parent=HEAD
ft.parent=HEAD
# swelling tissue: 3 ridges per side; +1 = viewer's right
TB=[]
for sd in(-1,1):
    for k,(x,z,sz) in enumerate([(.262,-.20,1.),(.258,-.03,.72),(.122,.16,.5)]):
        o=mesh('turb',turb,(-.2,-.46,-.16),(.12,.46,.12),.0075,PK); o.location=(sd*x,CUT+.43,z); o.parent=HEAD; TB.append((o,sd,sz,k))
# tissue visible inside each nostril
NB={}
for sd in(-1,1): o=ball('nb',.060,PK,40); o.parent=HEAD; NB[sd]=o
fg=mesh('finger',finger,(-4.2,-.4,-1.1),(.05,.4,.35),.02,SK); nl=mesh('nail',nail,(-.22,-.15,-.1),(.0,.02,.1),.006,NL); nl.parent=fg
# air beads
AB=[ball('air',.0095,AIR,12) for _ in range(150)]
# eight-in-ten crowd: linked copies
CR=[]
for i in range(10):
    g=bpy.data.objects.new('g',None); s.collection.objects.link(g); ob=[]
    for src in(H,hr,br,sc): o=src.copy(); o.parent=g; s.collection.objects.link(o); ob.append(o)
    for sd in(-1,1):
        e=EYL[0 if sd<0 else 3].copy(); e.parent=g; s.collection.objects.link(e); ob.append(e)
        for src,y in((EYL[1],-.142),(EYL[2],-.160)): q=src.copy(); q.parent=e; s.collection.objects.link(q); ob.append(q)
    CR.append((g,ob)); g.location=((i%3-1)*2.35 if i<9 else 0,0,(1.5-(i//3))*3.1)
hl=mat('hl','#36C5B4',.45,coat=.3); gy=mat('gy','#8994A3',.6)
for i,(g,ob) in enumerate(CR):
    ob[0].data=ob[0].data.copy(); ob[0].material_slots[0].link='OBJECT'; ob[0].material_slots[0].material=SK
def pillow(p): return box(p,(0,0,0),(1.9,1.25,.34),.33)+.03*np.sin(p[...,0]*3)*np.sin(p[...,1]*3)
pl=mesh('pillow',pillow,(-2.1,-1.5,-.6),(2.1,1.5,.6),.035,PW)
area('key',(-3.2,-5,3.6),(0,-.6,0),430,2.6); area('fill',(4,-4,.5),(0,-.6,0),150,3.5,'#DDF1FF'); area('rim',(2.5,3.2,3.5),(0,0,.3),420,2); CL=area('cut',(0,-3.4,.4),(0,-.3,-.05),0,.7); area('under',(0,-3.2,-3.0),(0,-.9,-.3),95,1.6)
FULL=[H,hr,br,sc]+EYL
def rnd(i,k): return (math.sin(i*127.1+k*311.7)*43758.5453)%1
def swell(t): # -1: left side (viewer) closed ... +1: right side closed
    if t<B[4]-.05: return -1
    if t<B[5]: return -.25*sm(sg(t,B[4]+1.6,B[5]))
    if t<B[6]: return lp(-.25,-1,sm(sg(t,B[5]+.1,B[5]+1.3)))
    if t<B[7]: u=(t-B[6]-.3)/(B[7]-B[6]-.3); return -math.cos(math.pi*cl(u)*3) # swaps three times in a time-lapse
    return 1
def crowd(on):
    for g,ob in CR:
        for o in ob: show(o,on)
def air(n,path,flow,t,spread,size=1.):
    """path(u,i)->(x,y,z). flow = share of beads on viewer-right side"""
    for i,o in enumerate(AB):
        if i>=n: show(o,False); continue
        u=(t*flow[2]+rnd(i,1))%1; sd=1 if rnd(i,2)<flow[0] else -1; 
        pos=lambda u:(lambda q,k:Vector((q[0]+(rnd(i,3)-.5)*k,q[1]+(rnd(i,4)-.5)*k,q[2]+(rnd(i,5)-.5)*k)))(path(u,sd),spread*(1-u)**1.5+.05)
        a_,b_=pos(u),pos(min(1,u+.02)); o.location=a_; o.rotation_mode='QUATERNION'; o.rotation_quaternion=(b_-a_).to_track_quat('Z','Y'); f=min(1,u*6)*min(1,(1-u)*7)*size; o.scale=(f*.55,f*.55,f*9); show(o,f>.02)
def quadb(a,b,c,u): return tuple((1-u)**2*p+2*u*(1-u)*q+u*u*r for p,q,r in zip(a,b,c))
def inhale(u,sd): return quadb((sd*.13,-1.22,-1.15),(sd*.10,-1.0,-.70),(sd*.08,-.90,-.20),u)
def setframe(t):
    CL.data.energy=0; HEAD.rotation_euler=(0,0,0); HEAD.location=(0,0,0); ft.location=(0,0,0)
    for o in(bk,ft,fg,nl,pl): show(o,False)
    for o in FULL: show(o,True)
    crowd(False); [show(o,False) for o in AB]; bg.inputs[0].default_value=rgb('#9CC9D6')
    w=swell(t); blink=1
    for sd,o in NB.items(): # tissue bulb inside each nostril
        c=max(0,sd*w); o.location=(sd*.098,-.930,-.262); k=lp(.50,1.06,c); o.scale=(k,k*1.05,k); show(o,True)
    for o,sd,sz,k in TB:
        c=.5+.5*sd*w; j=1+.02*math.sin(t*5+k); f=sz*lp(.72,1.62 if k==0 else 1.45,c)*j; o.scale=(-f*1.0 if sd<0 else f,1,f*lp(.95,1.06,c)); show(o,False)
    gaze=(0,0)
    if t<B[1]-.05: # extreme close up from below
        k=sm(sg(t,0,2.3)); look(cam,lv((.12,-2.15,-1.35),(.0,-1.95,-1.22),k),lv((.0,-.94,-.30),(0,-.94,-.31),k),44,dof=1.35,fstop=7); air(110,inhale,(.90,0,1.25),t,.24,.7)
    elif t<B[3]-.05: # finger test
        n2=t>B[2]-.25; sd=-1 if not n2 else 1; k=sm(sg(t,B[1]+.1,B[1]+.55)) if not n2 else sm(sg(t,B[2]-.22,B[2]+.12)); off=sm(sg(t,B[2]-.55,B[2]-.25)) if not n2 else 0
        look(cam,(.0,-4.15,-1.05+.02*t),(0,-.55,-.22),37,dof=3.2,fstop=4)
        press=k*(1-off); fg.location=(sd*lp(1.3,.262,press),-.93,lp(-.9,-.27,press)); fg.scale=(1,1,1) if sd<0 else (-1,1,1); show(fg,True); show(nl,True)
        if press>.85: br_=sg(t,B[1]+.9,B[1]+1.1) if not n2 else 1; air(120 if not n2 else 26,inhale,(1.0 if not n2 else 0.,0,1.3 if not n2 else .45),t,.34,1.15*br_)
        gaze=(sd*.02,-.02)
    elif t<B[4]-.05: # both streams, unequal
        k=sm(sg(t,B[3],B[4])); look(cam,lv((-.75,-4.3,-1.15),(-.25,-3.6,-1.0),k),(0,-.55,-.22),38,dof=3.2,fstop=4); air(140,inhale,(.90,0,1.2),t,.40,1.15)
    elif t<B[7]-.05: # the face opens
        k=sm(sg(t,B[4]+.05,B[4]+1.15)); z=sm(sg(t,B[4]+.55,B[4]+2.0)); z2=sm(sg(t,B[5],B[7]))
        for o in FULL: show(o,False)
        show(sc,True);show(hr,True); show(bk,True); show(ft,k<.995); ft.location=(0,-2.6*k,3.3*k*k); ft.rotation_euler=(-.9*k,0,0)
        for o in NB.values(): show(o,False)
        for o,*_ in TB: show(o,True)
        look(cam,lv((0,-4.0,-.75),lv((0,-3.0,-.10),(0,-2.55,-.12),z2),z),lv((0,-.55,-.15),(0,-.6,-.16),z),lp(38,48,z)); CL.data.energy=50*z
        # breath runs straight back through whichever side is open
        r=lp(.97,.03,.5+.5*w); 
        if t>B[4]+1.5: air(120,lambda u,sd:(sd*lp(.11,.105,u),lp(-1.35,-.2,u),lp(-.46,-.20,u)),(r,0,1.1),t,.10,.95*sg(t,B[4]+1.5,B[4]+2))
    elif t<B[8]-.05: # eight in ten
        for o in FULL+list(NB.values()): show(o,False)
        crowd(True); u=t-B[7]; n=int(sg(t,B[7]+1.0,B[7]+2.5)*8+.001); k=sm(sg(u,0,3.2))
        for i,(g,ob) in enumerate(CR): 
            pos=[(-1.25,4.4),(1.25,4.4),(-1.25,1.5),(1.25,1.5)]; r_,c_=divmod(i,3) if i<9 else (3,1); g.location=((c_-1)*2.15,0,(1.5-r_)*3.0+.9); on=i<n; ob[0].material_slots[0].material=hl if on else (gy if n>=8 else SK); g.rotation_euler=(0,0,.25*math.sin(t*1.5+i)); b=max(0,1-abs(t-(B[7]+1.0+1.5*(i+1)/8))/.14) if i<8 else 0; g.scale=(1+.12*b,)*3
        look(cam,(0,lp(-35.5,-33.5,k),-.9),(0,0,-.75),52); bg.inputs[0].default_value=rgb('#9CC9D6')
    elif t<B[9]-.05: # lying on one side
        w=1; k=sm(sg(t,B[8]+.1,B[8]+1.0)); HEAD.rotation_euler=(0,lp(0,math.pi/2*.97,k),0); HEAD.location=(0,0,lp(0,-.1,k)); show(pl,True); pl.location=(.25,.1,lp(-3.2,-1.17,k)); 
        for sd,o in NB.items(): q=lp(.5,1.06,sm(sg(t,B[8]+1.3,B[8]+2.4))) if sd>0 else .42; o.scale=(q,)*3
        look(cam,(lp(0,-1.9,k),lp(-5.2,-3.6,sm(sg(t,B[8]+.6,B[9]))),lp(-.6,.25,k)),(lp(0,-.12,k),-.5,-.32),39)
        if t>B[8]+1.2: 
            M=HEAD.matrix_basis; R=Matrix.Rotation(HEAD.rotation_euler.y,4,'Y')
            air(110,lambda u,sd:tuple(Matrix.Translation(HEAD.location)@R@Vector(inhale(u,sd))),(.08,0,1.2),t,.3,1.1)
    else: # back to the opening angle, other side closed, then swaps to match frame one
        k=sm(sg(t,B[9],DUR-.5)); k2=sm(sg(t,DUR-1.25,DUR-.15)); w=lp(1,-1,k2)
        for sd,o in NB.items(): c=max(0,sd*w); q=lp(.5,1.06,c); o.scale=(q,q*1.05,q)
        look(cam,lv((.0,-3.6,-1.3),(.12,-2.15,-1.35),k),lv((0,-.7,-.22),(.0,-.94,-.30),k),lp(38,44,k),dof=lp(2.8,1.35,k),fstop=7); air(110,inhale,(lp(.10,.90,k2),0,1.25),t-DUR,.24,.7)
    for i,e in enumerate((EYL[0],EYL[3])): e.rotation_euler=(gaze[1]*4,0,gaze[0]*6)
    for o in EYL[0::3]: pass
if __name__=='__main__': run(s,setframe,NF,FPS,'/opt/vve/work/v2f')
