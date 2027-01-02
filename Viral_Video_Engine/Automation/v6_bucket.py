"""Video 6 - The leaking bucket. Original fable, 3D, Cycles path tracing."""
import json, sys
from world6 import *
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); TM=json.load(open(f'{ROOT}/Voiceovers/06_timing.json')); L=TM['lines']; B=[l[0] for l in L]; E_=[l[1] for l in L]
FPS=30; DUR=36.0; NF=int(DUR*FPS); PI=math.pi
cl=lambda x,a=0.,b=1.:max(a,min(b,x)); sg=lambda t,a,b:cl((t-a)/(b-a)); sm=lambda x:x*x*(3-2*x); lp=lambda a,b,k:a+(b-a)*k; lv=lambda a,b,k:tuple(lp(x,y,k) for x,y in zip(a,b)); eo=lambda x:1-(1-x)**3; ei=lambda x:x*x
def wt(s,li): return next(w[1] for w in TM['words'] if w[3]==li and w[0].strip('.,?!').lower()==s)
def rnd(i,k): return (math.sin(i*127.1+k*311.7)*43758.5453)%1
s,cam,bg=reset('#9CC7E8',.8); W_=s.world; sky(W_)
M=dict(skin=mat('skin','#F3F1EC',.42,coat=.15),ink=mat('ink','#10131C',.25,coat=1),hair=mat('hair','#3A2A22',.6)); TEAL=mat('teal','#0FB5A4',.8,bump=.3,bscale=30); CRIM=mat('crim','#B3202B',.7,bump=.25,bscale=26); BRZ=mat('brz','#C99A4B',.32,metal=.85); GOLD=mat('gold','#F2B93B',.2,metal=1.); PUR=mat('pur','#5B2A86',.75,bump=.2,bscale=18); STEEL=mat('steel','#D5DBE3',.25,metal=.9); LINEN=[mat(f'l{i}',c,.85,bump=.3,bscale=30) for i,c in enumerate(('#9A7B56','#7D8A72','#A8937A','#6F7F92'))]; DARK=mat('dark','#07080B',1.); SEED=mat('seed','#E9C46A',.4)
WOOD=wood_mat('wood'); BARK=wood_mat('bark','#4A3826','#7A6044',(5,5,1.5)); CUTW=mat('cutw','#E8C78E',.7); STONE=stone_mat('stone',1.); STDRY=stone_mat('stdry',.25,('#A9A294','#77705F')); EARTH=earth_mat(); WAT=water_mat('wat'); DRP=mat('drp','#55B9EC',.05,coat=1,emit=.25); FOAM=mat('foam','#FFFFFF',.6,emit=.35); LEAF=leaf_mat(); STRAW=mat('straw','#C9A459',.95,bump=.8,bscale=30); MUD=mat('mud','#B58C63',.95,bump=.5,bscale=8); ROOT_=wood_mat('root','#6A4A2C','#A9804F',(4,4,2)); CRK=mat('crk','#050608',1.)
# clothes
def scarf(p): r=np.hypot(p[...,0],p[...,1]*1.0); return np.sqrt((r-.105)**2+(p[...,2]*.75)**2)-.055-.008*np.sin(np.arctan2(p[...,1],p[...,0])*9+p[...,2]*40)
so=mesh('scarf',scarf,(-.2,-.2,-.12),(.2,.2,.12),.008,TEAL); M['scarf_me']=so.data
v,f=tube([(0,0,0),(.03,.06,-.10),(.02,.10,-.26),(.06,.15,-.42)],[.045,.055,.06,.05],10); M['tail_me']=me_from('tail',[(x[0]*1.2,x[1]*.6,x[2]) for x in v],f,TEAL)
M['tunic_me']=lathe([(.02,.56),(.10,.55),(.155,.48),(.165,.30),(.16,.06),(.24,-.26),(.225,-.27),(.14,.0)],CRIM); M['cloth_me']=lathe([(.05,.55),(.155,.48),(.16,.25),(.165,.05),(.23,-.20),(.21,-.21),(.14,.0)],LINEN[0]); M['robe_me']=lathe([(.06,.60),(.19,.54),(.20,.30),(.24,0),(.42,-.78),(.38,-.78),(.2,-.1)],PUR)
M['helm_me']=lathe([(.005,.262),(.10,.245),(.18,.18),(.226,.09),(.236,.065),(.29,.05),(.29,.035),(.222,.045)],BRZ); M['plume_me']=capsule(.16,.05,.02,CRIM,10)
def crown(r0=.20,h=.16):
    vv=[];ff=[]; n=40
    for k in range(n): a=2*PI*k/n; z=h*(1. if (k%8)==0 else .55+.0*k if (k%8) in(1,7) else .42); vv+=[(r0*math.cos(a),r0*math.sin(a),0),(r0*1.12*math.cos(a),r0*1.12*math.sin(a),z),(r0*.93*math.cos(a),r0*.93*math.sin(a),0),(r0*1.05*math.cos(a),r0*1.05*math.sin(a),z)]
    for k in range(n): i,j=k*4,((k+1)%n)*4; ff+=[(i,j,j+1,i+1),(i+2,i+3,j+3,j+2),(i+1,j+1,j+3,i+3)]
    return me_from('crown',vv,ff,GOLD,False)
M['crown_me']=crown()
# sets
GR={}
def grp(n,objs): GR.setdefault(n,[]).extend(objs); return objs
def vis(*names):
    for n,l in GR.items():
        for o in l: o.hide_render=n not in names
BL=layout(-46,46,22,1.0,4); HX=3.0
ww=wall('wall',BL,STONE); ww.location.y=.7; grp('wall',[ww])
inh=lambda b:abs(b[0]-HX)+.0<4.6-.32*b[1]+.9*math.sin(b[1]*1.3) and b[1]<11.5
wb=wall('wallB',[b for b in BL if not inh(b)],STONE); wb.location.y=.7; grp('wallB',[wb]); LOOSE=[b for b in BL if inh(b)]; LO=grp('loose',[wall(f'lb{i}',[(0,0,b[2],b[3],0,b[5],0)],STONE) for i,b in enumerate(LOOSE)])
back_=obj('back',me_from('back',[(-60,1.35,-1),(60,1.35,-1),(60,1.35,21.5),(-60,1.35,21.5)],[(0,1,2,3)],DARK,False)); grp('wall',[back_])
walk_=wall('top',[(x,0,2.4,.5,0,rnd(int(x),3)*.3+.8,0) for x in range(-46,46,2)],STONE,2.6); walk_.location=(0,1.3,22.1); grp('top',[walk_])
mer=wall('mer',[(x+.5,0,1.3,1.1,0,rnd(x,5)*.3+.8,0) for x in range(-46,46,3)],STONE,.5); mer.location=(0,.25,22.7); grp('top',[mer])
gr=quad('ground',(0,-30,0),160,60,EARTH); grp('ground',[gr])
GM=[grass_mesh(260,1.5,.28,.34,i,LEAF) for i in range(3)]; grp('grass',[obj('g',GM[i%3],None,(-27+i*2.0,-.22,0)) for i in range(28)]); TG=[grass_mesh(420,1.3,1.0,.30,10+i,LEAF) for i in range(2)]
# moss cushions on the ledges
ms=leaves(5200,[(rnd(i,1)*50-25,-.02-.05*rnd(i,4),rnd(i,2)*20) for i in range(150)],[.22+.35*rnd(i,3) for i in range(150)],.055,3,('#52692E','#74873F','#3C5226')); mv=[(x[0],min(x[1],.05) if x[1]>-.16 else -.16,x[2]) for x in ms[0]]; grp('moss',[obj('moss',me_from('moss',mv,ms[1],LEAF,False,ms[2]))])
# trees
TV=[tree_mesh(i,BARK,LEAF) for i in range(4)]; NT=13; TX=[-9+1.95*i+.5*(rnd(i,8)-.5) for i in range(NT)]; TR=[]
for i,x in enumerate(TX):
    e=empty('tree'); e.location=(x,-1.5-.5*rnd(i,9),0); tm,lm=TV[i%4]; a=obj('t',tm,e); b=obj('l',lm,e); st=obj('st',lathe([(.30,-.1),(.25,.1),(.235,.42),(.0,.43)],BARK),None,e.location); tp=obj('sttop',lathe([(.215,.432),(.0,.436)],CUTW),None,e.location); tg=obj('tg',TG[i%2],None,(e.location.x,e.location.y-.2,0)); grp('trees',[a,b]); grp('stumps',[st,tp]); grp('tgrass',[tg]); TR.append((e,[a,b],tg,1.25+.35*rnd(i,2)))
# spout and trough
sp=wall('spout',[(0,0,1.0,.55,0,1.,0)],STONE,1.3); sp.location=(-11,-.35,2.1); TROUGH=lathe([(.9,0),(.95,.55),(.78,.55),(.72,.2),(0,.2)],STDRY); tro=obj('tro',TROUGH,None,(-11,-1.15,0)); tw=obj('tw',lathe([(.78,.46),(0,.46)],WAT),None,(-11,-1.15,0)); sv,sf=tube([(-11,-1.0,2.05),(-11,-1.12,1.9),(-11,-1.17,1.3),(-11,-1.18,.45)],[.10,.09,.085,.10],12); stream=obj('stream',me_from('str',sv,sf,DRP)); grp('spout',[sp,tro,tw,stream])
# huts
HUTS=[(18+6*i+2*rnd(i,1),-7-5*rnd(i,2)-6*(i%2)) for i in range(5)]
HB=lathe([(1.5,0),(1.45,1.7),(0,1.7)],MUD,24); HR_=lathe([(2.05,1.45),(1.1,2.5),(0,3.3)],STRAW,24); HD=me_from('door',[(-.4,0,0),(.4,0,0),(.4,0,1.25),(-.4,0,1.25)],[(0,1,2,3)],DARK,False)
for(x,y) in HUTS: grp('huts',[obj('hb',HB,None,(x,y,0)),obj('hr',HR_,None,(x,y,0)),obj('hd',HD,None,(x,y-1.53,0))])
# hills far behind the village side
hv=[];hf=[]
for i in range(41):
    for j in range(7): hv.append((-120+6*i,30+10*j-60*0,(-2+math.sin(j/6*PI)*(7+5*rnd(i,1)+5*math.sin(i*.5)))))
# bucket
HD_={}
def bucket(name):
    e=empty(name); P=[(.0,.0),(.175,.0),(.235,.40),(.215,.40),(.16,.03),(0,.03)]; a=obj('bk',lathe(P,WOOD,36),e); bb=[obj('band',lathe([(r,z),(r+.012,z),(r+.014,z+.045),(r+.002,z+.045)],BRZ,36),e) for r,z in((.186,.055),(.222,.30))]
    hv_,hf_=tube([(.235*math.cos(k),0,.37+.30*math.sin(k)) for k in np.linspace(0,PI,15)],[.011]*15,8); h=obj('hdl',me_from('hdl',[(x[0],x[1],x[2]-.37) for x in hv_],hf_,BRZ),e,(0,0,.37)); HD_[name]=h; w=obj('bw',lathe([(.205,.33),(0,.335)],WAT,28),e); ho=obj('hole',parts(DARK,'darkb')['ball'],e,(0,-.198,.175),(.036,.012,.034)); rim=[]
    for k in range(9): a_=k/9*2*PI+.3; q=obj('spl',me_from('spl',[(-.006,0,0),(.006,0,0),(0,-.012-.008*rnd(k,1),.022+.02*rnd(k,2))],[(0,1,2)],CUTW,False),e,(.034*math.cos(a_),-.207,.175+.032*math.sin(a_)),1.,(0,-(a_-PI/2),0)); rim.append(q)
    o=[a,*bb,h,w,ho,*rim]; return e,o,w,[ho,*rim]
BK,BKo,BKw,BKh=bucket('bucket'); grp('bucket',[o for o in BKo if o!=BKw]); grp('bw',[BKw]); BK2,BK2o,BK2w,BK2h=bucket('bucket2'); grp('bucket2',BK2o)
# tools
def spear():
    e=empty('spear'); v,f=tube([(0,0,0),(0,0,2.1)],[.018,.018],8); a=obj('shaft',me_from('sh',v,f,WOOD),e); b=obj('tip',lathe([(0,2.42),(.045,2.14),(.03,2.08),(0,2.08)],STEEL,8),e); return e,[a,b]
def axe():
    e=empty('axe'); v,f=tube([(0,0,-.1),(0,0,.75)],[.022,.022],8); a=obj('sh',me_from('sh',v,f,WOOD),e); bv=[(-.03,-.05,.60),(.03,-.05,.60),(.03,-.05,.72),(-.03,-.05,.72),(-.006,-.27,.52),(.006,-.27,.52),(.006,-.27,.80),(-.006,-.27,.80),(-.03,.06,.62),(.03,.06,.62),(.03,.06,.70),(-.03,.06,.70)]; b=obj('hd',me_from('axh',bv,[(4,5,6,7),(0,4,7,3),(1,2,6,5),(3,7,6,2),(0,1,5,4),(8,0,3,11),(9,10,2,1),(8,11,10,9),(3,2,10,11),(0,8,9,1)],STEEL,False),e); return e,[a,b]
SPR,SPo=spear(); grp('spear',SPo)
# cast
HERO=Fig(M,'hero'); grp('hero',HERO.all); KING=Fig(M,'king',1.15); grp('king',KING.all)
GU=[Fig(M,'guard',1.08,eyes=True) for i in range(8)]; AX=[axe() for _ in range(6)]
for i,g in enumerate(GU): grp(f'g{i}',g.all)
for i,a in enumerate(AX): grp(f'ax{i}',a[1])
VI=[]
for i in range(16):
    M['cloth_me']=lathe([(.05,.55),(.155,.48),(.16,.25),(.165,.05),(.23,-.20),(.21,-.21),(.14,.0)],LINEN[i%4]); q=Fig(M,'villager',(.95+.12*rnd(i,1)) if i%5 else .68); VI.append(q); grp(f'v{i}',q.all)
ALLV=[f'v{i}' for i in range(16)]; BROS=VI[0]
# drips, jet, sprout, seeds, spray
DB=parts(DRP,'drop')['ball']; FB=parts(FOAM,'foamb')['ball']; DR=grp('drips',[obj('d',DB) for _ in range(90)]); FO=grp('foam',[obj('f',FB) for _ in range(1100)]); SE=grp('seeds',[obj('sd',parts(SEED,'sd')['ball']) for _ in range(14)])
SPv,SPf=tube([(0,0,0),(.01,0,.05),(0,0,.12)],[.007,.006,.005],8); SPRO=empty('sprout'); spm=mat('spr','#7CC63F',.4,emit=.15); lfv=[(0,0,0),(.03,-.012,.02),(.075,0,.035),(.03,.012,.02)]; grp('sprout',[obj('s1',me_from('s1',SPv,SPf,spm),SPRO),*[obj('s2',me_from('s2',lfv,[(0,1,2,3)],spm,False),SPRO,(0,0,z),sc,(0,0,a)) for z,a,sc in((.115,.3,1),(.115,3.4,.9),(.08,1.7,.7),(.07,4.9,.6))]])
wet=mat('wet','#5E452F',.35,bump=.5,bscale=20); WET=obj('wet',lathe([(1,0),(.7,.004),(0,.005)],wet,40)); grp('sprout',[WET])
JV,JF=tube([(0,0,i*.01) for i in range(26)],[.01]*26,10); JT=obj('jet',me_from('jet',JV,JF,DRP)); JT.hide_render=True
# roots and cracks on the wall
def rootset():
    out=[];r=random.Random(5)
    for i in range(11):
        x=HX-4.2+.85*i+r.uniform(-.2,.2); pts=[V((x,-1.5,.05))]; d=V((r.uniform(-.1,.1),.42,.02)); n=34; y=0
        for k in range(n):
            p=pts[-1]; 
            if p.y<-.16: st=V((r.uniform(-.06,.06),.20,.015))
            else: st=V((r.uniform(-.15,.15)+.05*math.sin(k*.7+i),0,r.uniform(.10,.23)))
            q=p+st; q.y=min(q.y,-.10-.03*math.sin(k)); pts.append(q)
        out.append((pts,[.085*(1-k/(n+1))**.8+.008 for k in range(n+1)]))
    return out
RO=[]
for pts,rs in rootset(): v,f=tube(pts,rs,8); me=me_from('root',v,f,ROOT_); o=obj('root',me); RO.append((o,np.array([tuple(x) for x in v],np.float32),np.array([tuple(p) for p in pts],np.float32),len(pts)))
grp('roots',[r[0] for r in RO])
def growroots(k):
    for o,v,p,n in RO:
        q=k*(n-1); i0=int(q); a=v.copy(); tip=p[min(n-1,i0)]+(p[min(n-1,i0+1)]-p[min(n-1,i0)])*(q-i0)
        for j in range(n):
            if j>q: a[j*8:j*8+8]=tip
            else: w=min(1,(q-j)/6+.12); a[j*8:j*8+8]=p[j]+(v[j*8:j*8+8]-p[j])*w
        a=np.vstack([a[:n*8],a[n*8:]]); o.data.vertices.foreach_set('co',a.ravel()); o.data.update()
def crackset():
    out=[];r=random.Random(9)
    for i in range(9):
        x=HX-3+.75*i; pts=[(x,.3)]
        for k in range(26): px,pz=pts[-1]; pts.append((px+r.uniform(-.30,.30),pz+r.uniform(.12,.48)))
        out.append(pts)
    return out
CR=[]
for pts in crackset():
    v=[];f=[]
    for k,(x,z) in enumerate(pts): w=.085*(1-k/27)+.012; v+=[(x-w,-.135,z),(x+w,-.135,z)]; 
    for k in range(len(pts)-1): f.append((2*k,2*k+1,2*k+3,2*k+2))
    o=obj('crack',me_from('cr',v,f,CRK,False)); CR.append((o,np.array(v,np.float32)))
grp('cracks',[c[0] for c in CR])
def growcr(k):
    for i,(o,v) in enumerate(CR):
        q=cl(k*1.25-.03*i)*26; a=v.copy(); j=int(q); a[2*j+2:]=v[2*j]; o.data.vertices.foreach_set('co',a.ravel()); o.data.update()
# water sheet: height field
def sheet(name,nx,ny):
    f=[(i*ny+j,(i+1)*ny+j,(i+1)*ny+j+1,i*ny+j+1) for i in range(nx-1) for j in range(ny-1)]; me=me_from(name,np.zeros((nx*ny,3)),f,WAT,True,np.ones((nx*ny,4))); return obj(name,me)
SH=sheet('sheet',150,110); grp('sheet',[SH])
def setsheet(X,Y,Z,F):
    me=SH.data; me.vertices.foreach_set('co',np.stack([X,Y,Z],-1).astype(np.float32).ravel()); F=np.clip(F,0,1); c=np.stack([F,F,F,np.ones_like(F)],-1).astype(np.float32); me.color_attributes['c'].data.foreach_set('color',c.ravel()); me.update()
# lights
SUN=bpy.data.lights.new('sun','SUN'); SUN.energy=4.2; SUN.angle=.03; SUNo=link(bpy.data.objects.new('sun',SUN)); SUN.color=(1.,.95,.87)
FILL=area('fill',(0,-9,5),(0,0,1),0,6)
def sun(az=-35,el=48,e=4.2,c=(1,.95,.87)): a,b=math.radians(az),math.radians(el); d=V((math.sin(a)*math.cos(b),-math.cos(a)*math.cos(b),math.sin(b))); SUNo.rotation_euler=d.to_track_quat('Z','Y').to_euler(); SUN.energy=e; SUN.color=c
def fill(loc,tgt,p,size=4): FILL.location=loc; FILL.rotation_euler=(V(tgt)-V(loc)).to_track_quat('-Z','Y').to_euler(); FILL.data.energy=p; FILL.data.size=size
_mood=[None]
def mood(k):
    if k==_mood[0]: return
    _mood[0]=k
    if k=='day': sky(W_,'#3484D6','#CFE4F0',.9,.75)
    elif k=='night': sky(W_,'#12296A','#5B84C8',.35,.8)
BASE=('wall','top','ground','grass')
def drips(x0fn,t,y,z0,rate=7,n=60,life=.42,size=.022): # drops leaving a moving bucket and falling
    for i,o in enumerate(DR):
        if i>=n: o.hide_render=True; continue
        k=math.floor(t*rate)-i; tb=k/rate; a=t-tb
        if a>life+.12 or a<0: o.hide_render=True; continue
        x=x0fn(tb); z=z0-4.9*a*a
        if z<.02: o.location=(x+.1*(rnd(k,2)-.5),y-.05*rnd(k,3),.02); o.scale=(size*1.8,size*1.8,size*.3)
        else: o.location=(x,y-.30*a,z); o.scale=(size,size,size*1.7)
def stream_(org,d,t,r=.022,sp_=2.4,g=6.,T=.62,zmin=.01):
    vv=[];N=26
    for j in range(N):
        a=T*j/(N-1); p=V(org)+V(d)*sp_*a+V((0,0,-.5*g*a*a)); d2=(V(d)*sp_+V((0,0,-g*a))).normalized(); u=d2.cross(V((1,0,0))).normalized(); w=d2.cross(u); rr=r*(1+.35*math.sin(j*1.3-t*38)*min(1,j/8))*(1-.25*j/N)
        if p.z<zmin: p.z=zmin
        vv+=[p+(u*math.cos(2*PI*k/10)+w*math.sin(2*PI*k/10))*rr for k in range(10)]
    JT.data.vertices.foreach_set('co',np.array([tuple(x) for x in vv],np.float32).ravel()); JT.data.update(); JT.hide_render=False
def jet(org,d,t,n=90,sp_=3.2,size=.02,g=6.,spread=.10):
    for i,o in enumerate(DR):
        if i>=n: o.hide_render=True; continue
        ph=(t*2.6+rnd(i,1))%1; a=ph*.55; v=V(d)*sp_*(.85+.3*rnd(i,2))+V(((rnd(i,3)-.5),(rnd(i,4)-.5),(rnd(i,5)-.5)))*spread*sp_; p=V(org)+v*a+V((0,0,-.5*g*a*a)); o.location=p; q=size*(.6+.9*rnd(i,6)); o.scale=(q,q*1.5,q); o.hide_render=p.z<.0
def setframe(t):
    HD_['bucket'].rotation_euler=(0,0,0); JT.hide_render=True
    fill((0,-9,5),(0,0,1),0); mood('day'); cam.data.dof.use_dof=False
    if t<B[1]-.12: # 1. the drill
        k=sg(t,.25,.55); pull=eo(k); wide=sm(sg(t,1.25,3.1)); vis(*BASE,'hero','bucket','spear','drips','g0','g1','g2','g3','spout','trees' if 0 else 'ground'); sun(-38,46)
        hz=.92; BK.location=(0,-4.55,hz); BK.rotation_euler=(.10,.04*math.sin(t*20)*(1-k),0); shake=.012*math.sin(t*46)*(1-k)
        jmp=sm(sg(t,.3,.55)); HD_['bucket'].rotation_euler=(1.75,0,0); HERO.pose((0,-4.0,0),0,smile=-1.1,hip=.83-.03*jmp,lean=.10-.14*jmp,hl=(.245,-.52,1.10),hr=(-.245,-.52,1.10),fl=(.20,.0,.05),fr=(-.20,.05,.05),eye=1.35 if t>.28 else 1.1,mood=-.9,nod=.16-.10*jmp,yaw=.05*math.sin(t*5),elb=(0,.6,-.6))
        tip=V((0+shake,-4.79,hz+.175)); base=V((.86,-6.6,.72)); d=(tip-base).normalized(); off=-pull*.55; L_=2.42; SPR.matrix_world=along(tip-d*L_+d*(.03+off),tip+d); SPR.scale=(1,1,1)
        g=GU[0]; hp=tip-d*(1.15-off); hp2=tip-d*(1.75-off); g.pose((1.15,-6.15,0),PI*.86,hip=.74,lean=.25,hl=(.1,-.45,.95),hr=(-.25,-.42,1.0),fl=(.25,.25,.05),fr=(-.2,-.25,.05),mood=.9)
        for i in range(1,4): GU[i].pose((-2.6+2.2*i+(1.0 if i>1 else 0),-2.0-.5*(i%2),0),.15*(i-2),hip=.82-.03*abs(math.sin(t*9+i)),lean=.05+.10*math.sin(t*9+i),mood=.6,eye=.25,nod=-.15*abs(math.sin(t*9+i)),hl=(.16,-.22,1.1),hr=(-.16,-.22,1.1))
        jet((0,-4.77,hz+.175),(-.10,-1,.12) if t>.3 else (-.3,-.8,.4),t,int(lp(26,46,k)),2.3,.009,6.,.22)
        if t>.34: stream_((0,-4.76,hz+.175),(-.10,-1,.10),t,.021*sg(t,.34,.5))
        look(cam,lv((.10,-6.25,1.22),(1.6,-15.5,1.5),wide),lv((.03,-4.4,1.26),(0,-1,4.9),wide),lp(33,24,wide)); fill((-1.5,-7.5,3),(0,-4.5,1.1),60*(1-wide),2)
    elif t<B[2]-.12: # 2. the wall and the king
        u=sg(t,B[1]-.12,B[2]-.12); one=wt('one',1); vis(*BASE,'spout','bw','king','g4','g5','g6','hero',*ALLV[1:14],'bucket'); sun(-40,50)
        for i in range(1,13): VI[i].pose((-11+1.15+1.0*i+.0,-2.3-.35*(i%2)-.12*i,0),-PI/2+.25*(rnd(i,3)-.5),hip=.81,lean=.14,nod=.22,mood=-.8,hl=(.12,-.20,.72),hr=(-.12,-.2,.72))
        HERO.pose((-10.2,-2.2,0),-.9,lean=.1,nod=-.35,eye=1.2,mood=-.5); BK.location=(-9.95,-2.5,.02); BK.rotation_euler=(0,0,0)
        for i,x in((4,-3.2),(5,3.4),(6,6.2)): GU[i].pose((x,1.0,22.35),0,mood=.5,hl=(.25,-.1,1.05))
        pt=sm(sg(t,one-.15,one+.15))*(1-sm(sg(t,wt('that',1)+.1,wt('that',1)+.5))); KING.pose((0,.95,22.9),0,hl=(.34,-.30,1.0),hr=lv((-.30,-.25,1.0),(-.34,-.36,1.72),pt),mood=.8,nod=.28,lean=.08)
        if t<one-.15: a=sm(sg(t,B[1]-.12,one-.1)); look(cam,lv((-7.6,-10.5,.9),(-2.2,-31,1.6),a),lv((-9.3,-1,2.0),(-2.6,0,11.6),a),lp(28,22.5,a))
        else: a=sg(t,one-.15,B[2]); look(cam,(lp(-1.1,-.6,a),-4.4,22.9),(0,.9,24.35),lp(40,46,a))
    elif t<B[3]-.1: # 3. fills and carries
        cut=wt('carried',2)-.15; sun(-52,26,4.4,(1,.86,.68))
        if t<cut: u=sg(t,B[2]-.12,cut); vis(*BASE,'spout','hero','bucket','bw','drips'); HERO.pose((-10.35,-2.1,0),-PI*.78,hip=.72,lean=.45,hl=(.20,-.66,1.0),hr=(-.20,-.66,1.0),mood=.1,eye=1.,nod=-.2); BK.location=(-11,-1.5,.56); BK.rotation_euler=(0,0,0); jet((-11,-1.4,.95),(0,-.3,.5),t,40,1.3,.016,6,.8); look(cam,(lp(-13.4,-13.1,u),-4.2,1.7),(-10.75,-1.6,1.1),40)
        else: u=t-cut; X=lambda q:-6.5+1.75*(q-cut); x=X(t); vis(*BASE,'hero','bucket','bw','drips'); ph=(t-cut)*7.2; HERO.walk((x,-2.2,0),PI/2,ph,hr=(-.27,-.05,.80),hl=(.30,.20*math.sin(ph),.98),side=-.10,mood=.35,lean=.08); BK.location=(x+.06,-2.50,.80*1-.66+.02*abs(math.sin(ph))); BK.rotation_euler=(0,.08*math.sin(ph),0); drips(lambda q:X(q)+.03,t,-2.72,.30); look(cam,(x+1.1,-7.4,1.15),(x+.35,-1.8,1.55),33)
    elif t<B[4]-.15: # 4. empty
        u=t-B[3]; vis('ground','huts','hero','bucket','drips','v0','v1','v2','v3','wall','top'); sun(-60,18,3.9,(1,.72,.48)); O=(17.5,-15.0); e=wt('empty',3); tp_=sm(sg(t,B[3]+.25,e+.1)); HD_['bucket'].rotation_euler=(-1.6,0,0); HERO.pose((O[0],O[1],0),-.25,smile=-1.1,hip=.80,lean=.18,hl=(.20,-.45,1.16),hr=(-.20,-.45,1.16),mood=-1,eye=.9,nod=.38,tilt=.08); r=-.35-2.0*tp_; BK.rotation_euler=(-r*1.0,0,-.25); BK.location=(O[0]-.06,O[1]-.52-.18*math.sin(tp_*1.5),1.02+.36*tp_)
        for i,(dx,dy,rz) in enumerate(((-.95,-.55,1.1),(1.1,-.1,-.9),(1.9,1.6,-.5),(-1.9,1.7,.5))): VI[i].pose((O[0]+dx,O[1]+dy,0),rz,hip=.81,lean=.12,nod=.15+.25*sg(t,e,e+.4),mood=-.9)
        for i,o in enumerate(DR):
            o.hide_render=i>0
            if i==0: a=max(0,t-e); z=1.16-4.9*a*a; o.location=(O[0]-.18,O[1]-.98,max(.03,z)); q=.032*sm(sg(t,e-.35,e)); o.scale=(q,q,q*1.5) if z>.03 else (.07,.07,.008)
        look(cam,(O[0]-.5,O[1]-4.7+.5*sg(t,B[3],B[4]),1.25),(O[0]-.05,O[1],1.08),38); fill((O[0]-2,O[1]-5,3),(O[0],O[1],1),90,3)
    elif t<B[5]-.15: # 5. laughed at
        u=t-B[4]; gv=wt('told',4)-.25; vis(*BASE,'hero','bucket','drips','g0','g1','g2','g3','g4','g5',*ALLV[5:12]); sun(-35,50); X=lambda q:-3.9+2.0*(q-B[4]); x=X(t); ph=u*7.6; HERO.walk((x,-4.0,0),PI/2,ph,stride=.30,hr=(-.27,-.05,.80),side=-.08,mood=-.8,nod=.35,lean=.16); BK.location=(x+.08,-4.30,.14); BK.rotation_euler=(0,.05*math.sin(ph),0); drips(lambda q:X(q)+.03,t,-4.52,.30)
        for i in range(6): w=math.sin(t*11+i*1.7); pnt=i%2==0; GU[i].pose((-5.2+1.0*i,-2.45-.5*(i%2),0),.1*(2-i)-.1,smile=1.5,hip=.80-.03*w,lean=.12+.16*w*(1 if i%2 else .5),eye=.22,mood=.3,nod=-.25*abs(w),hl=(.15,-.20,1.02) if not pnt else (.15,-.7,1.35),hr=(-.18,-.22,1.0))
        for i in range(5,12): VI[i].pose((1.3+.85*(i-5),-2.5-.5*(i%2),0),-.35+.2*(rnd(i,3)-.5),hip=.82,nod=.12,yaw=.35*math.sin(t*9+i),hl=(.35,-.35,1.15+.1*math.sin(t*9+i)),hr=(-.3,-.15,.9),mood=-.5)
        look(cam,(x+.6+.5*sg(t,B[4],B[5]),-9.3,2.55),(x+.1,-3.4,1.15),36)
    elif t<B[6]-.15: # 6. something is growing
        g=wt('growing',5); sun(-50,38,4.4,(1,.9,.76)); O=V((1.0,-2.6,0)); vis('ground','wall','grass','moss','sprout','hero','drips','bucket'); k=eo(sg(t,g-.75,g+.25)); SPRO.location=O; SPRO.scale=(k*2.9+.001,)*3; SPRO.rotation_euler=(.1*math.sin(t*3),.1*math.sin(t*2.3),t*.25); WET.location=(O.x,O.y,.002); w=.10+.16*sm(sg(t,B[5],g)); WET.scale=(w*2.6,w*1.7,1); WET.location.x=O.x-.22; WET.location.y=O.y+.1
        n=wt('dripped',5); bn=sm(sg(t,B[5]-.15,n-.3)); HD_['bucket'].rotation_euler=(1.75*bn,0,0); sl=sm(sg(t,g-.4,g+.1)); HERO.pose((O.x+.22,O.y+1.25,0),.10,smile=lp(-.3,1.3,sl),hip=lp(.8,.40,bn),lean=lp(.1,.42,bn),hl=(.24,-.50,lp(.8,.46,bn)),hr=lv((-.30,-.30,.80),(-.22,-.50,.46),bn),fl=(.2,.1,.05),fr=(-.2,.15,.05),eye=1.3,mood=-.1,nod=-.05,elb=(0,.2,.3)); BK.location=lv((O.x-.10,O.y+.95,.14),(O.x-.52,O.y+.42,.02),bn); BK.rotation_euler=(0,0,.35*bn)
        for i,o in enumerate(DR):
            k2=(t*1.9+i*.5)%1; o.hide_render=i>1; a=k2*.42; z=BK.location.z+.17-4.9*a*a; o.location=(BK.location.x+.07*bn+.015*i,BK.location.y-.22-.1*a,max(.01,z)); o.scale=(.014,.014,.022) if z>.01 else (.035,.035,.004)
        a=sm(sg(t,B[5]-.15,g+.2)); look(cam,lv((O.x+.35,O.y-2.9,.85),(O.x-.12,O.y-1.75,.30),a),lv((O.x+.1,O.y+.8,.82),(O.x+.02,O.y+.5,.55),a),lp(38,35,a)); fill((O.x-1.5,O.y-2,1.6),O,25,1.5)
    elif t<B[7]-.15: # 7. seeds
        u=t-B[6]; vis(*BASE,'hero','bucket','drips','seeds','tgrass'); sun(-48,36,4.4,(1,.9,.76)); X=lambda q:-3.2+1.35*(q-B[6]); x=X(t); ph=u*6; HERO.walk((x,-2.1,0),PI/2,ph,hl=(.36,-.24+.1*math.sin(t*8),.98),hr=(-.27,-.05,.80),side=-.08,mood=.55,eye=1.1,lean=.10,nod=.12); BK.location=(x+.06,-2.40,.14); BK.rotation_euler=(0,.06*math.sin(ph),0); drips(lambda q:X(q)+.03,t,-2.62,.30)
        for i,tr in enumerate(TR): kx=cl((x-TX[i]-.9)/2.2); tr[2].scale=(.5*kx+.001,.35*kx+.001,.45*kx+.001); tr[2].location.y=-1.75
        for i,o in enumerate(SE): tb=B[6]-.3+i*.19; a=t-tb; o.hide_render=a<0; xx=X(tb)+.30; z=1.02-4.9*a*a; o.location=(xx+.12*a,-1.78,max(.025,z)); o.scale=(.030,.022,.022)
        look(cam,(x+1.9,-5.6,.72),(x+.1,-1.7,.95),30)
    elif t<B[8]-.15: # 8. three hundred days
        u=sg(t,B[7]-.15,B[8]-.15); T=u*3; vis(*BASE,'hero','bucket','trees','tgrass'); day=(t-B[7])*2.3; az=lp(-75,70,(day%1)); sun(az,14+44*math.sin((day%1)*PI),4.6,(1,.90,.78)); 
        h1,h2,h3=wt('hundred',7),[w[1] for w in TM['words'] if w[3]==7 and w[0].startswith('hundred')][1],[w[1] for w in TM['words'] if w[3]==7 and w[0].startswith('hundred')][2]; gk=.16*eo(sg(t,h1-.35,h1+.2))+.34*eo(sg(t,h2-.35,h2+.2))+.50*eo(sg(t,h3-.35,h3+.3))
        for i,(e,ob,tg,sc) in enumerate(TR): k=cl(gk*(1+.3*rnd(i,4)))*sc; e.scale=(k+.001,k+.001,k+.001); e.rotation_euler=(0,.03*math.sin(t*5+i),i*1.3); tg.scale=(.4+gk*.9,)*3; tg.location.y=e.location.y-.2
        x=-3.4+((t-B[7]+.15)*6.)%9.6; ph=t*17; HERO.walk((x,-3.6,0),PI/2,ph,stride=.40,hr=(-.27,-.05,.80),mood=.4); BK.location=(x+.06,-3.9,.14); BK.rotation_euler=(0,.1*math.sin(ph),0); look(cam,(lp(-1.5,2.5,sm(u)),-17.5,lp(1.6,3.2,u)),(lp(1.,2.6,sm(u)),-1,lp(3.2,4.6,u)),30)
    elif t<B[9]-.15: # 9. guards notice
        r=wt('ran',8)-.12
        for i,(e,ob,tg,sc) in enumerate(TR): e.scale=(sc*1.15,)*3; e.rotation_euler=(0,.02*math.sin(t*2+i),i*1.3); tg.scale=(1.3,)*3
        if t<r: vis(*BASE,'g0','g1','g2','trees','tgrass','king'); sun(-35,52); dn=sm(sg(t,B[8],B[8]+.6)); up=lambda i:.05*abs(math.sin(t*10+i))
            
        if t<r:
            for i,x in((0,1.15),(1,2.15),(2,3.6)): GU[i].pose((x,.75,22.9),0,smile=-1,hip=.80+up(i),lean=lp(.05,.50,dn),nod=lp(0,.45,dn),eye=lp(1,1.6,dn),mood=-.3,hl=(.38,-.42,1.02),hr=(-.38,-.42,1.02))
            KING.pose((.05,.9,22.9),0,lean=.3*dn,nod=.4*dn,eye=1.4,mood=.9,hl=(.35,-.4,1.1),hr=(-.35,-.4,1.1)); look(cam,lv((1.6,-8.6,21.6),(1.5,-7.4,20.9),dn),(1.35,.6,23.9),lp(33,37,dn))
        else:
            vis(*BASE,'trees','tgrass',*[f'g{i}' for i in range(6)],*[f'ax{i}' for i in range(6)]); sun(-35,46); u=t-r
            for i in range(6):
                x=-9+5.2*u-1.05*i+.3; y=-4.4-1.1*(i%3); ph=t*13+i*1.9; GU[i].walk((x,y,.10*abs(math.sin(ph))),PI/2,ph,stride=.46,lift=.26,lean=.32,mood=1,eye=1.2,hr=(-.28,-.30,1.45+.08*math.sin(ph)),hl=(.25,.3*math.sin(ph),1.0)); hw=GU[i].root.matrix_basis@V((-.28,-.30,1.45+.08*math.sin(ph))); AX[i][0].location=(x+.32,y-.30,1.56+.08*math.sin(ph)); AX[i][0].rotation_euler=(0,.35,PI/2); AX[i][0].scale=(1.15,)*3
            xl=-9+5.2*u; look(cam,(xl+1.6,-12.6,.7),(xl-1.5,-4.4,1.75),29)
    elif t<B[10]-.15: # 10. chopped down
        u=t-B[9]; vis(*BASE,'trees','tgrass','stumps','hero',*[f'g{i}' for i in range(6)],*[f'ax{i}' for i in range(6)]); sun(-42,34,4.3,(1,.86,.70))
        for i,(e,ob,tg,sc) in enumerate(TR):
            tf=B[9]-.05+.13*((i*5)%NT); k=sg(t,tf,tf+.75); a=ei(k)*1.50; bn=.05*math.exp(-max(0,t-tf-.75)*7)*math.sin(max(0,t-tf-.75)*22); dr=.5*(rnd(i,6)-.5); e.scale=(sc*1.15,)*3; e.location.z=.43*(1-k*.6); e.rotation_euler=(.30*k,a*1.0+bn,dr*.3); tg.scale=(1.3,)*3
        for i in range(6): x=TX[2+i*2 if i<5 else 1]+.75; w=max(0,math.sin(t*10+i*1.1)); GU[i].pose((x,-2.3,0),PI-.9,hip=.76,lean=.1+.35*w,hl=(.05,-.45,lp(1.75,.85,w)),hr=(-.05,-.42,lp(1.68,.80,w)),fl=(.25,.1,.05),fr=(-.2,-.2,.05),mood=1); q=GU[i].root; AX[i][0].matrix_world=Matrix.Translation((x,-2.3,0))@Matrix.Rotation(PI-.9,4,'Z')@Matrix.Scale(1.08,4)@Matrix.Translation(V((0,-.44,lp(1.72,.82,w))))@Matrix.Rotation(lp(-.5,1.35,w),4,'X')
        HERO.pose((-1.2,-9.6,0),PI-.25,hip=.82,lean=.06,nod=.2,mood=-1,hl=(.18,-.12,.95),hr=(-.18,-.12,.95)); look(cam,(lp(-2.1,-1.8,sg(t,B[9],B[10])),-13.6,2.0),(1.4,-2,2.55),29)
    elif t<E_[10]+1.42: # 11. roots, crack, burst
        k0=E_[10]; br=k0+.55; u=t-br
        for i,(e,ob,tg,sc) in enumerate(TR): tg.scale=(1.,)*3
        if t<br:
            vis('wall','top','ground','moss','roots','cracks','stumps','tgrass','foam','drips'); sun(-55,20,3.0,(1,.70,.48)); g=sm(sg(t,B[10]-.15,wt('roots',10)+.35)); growroots(.10+.90*g); growcr(sg(t,wt('roots',10)+.05,br)**1.4); [setattr(o,'hide_render',True) for o in FO]
            jk=sg(t,k0,br); n=int(90*jk)
            for i,o in enumerate(DR): a=((t*2.2+rnd(i,1))%1)*.6; c=CR[i%9][1]; j=2*int(rnd(i,2)*14*jk); p=V(c[j])+V((.4*(rnd(i,3)-.5),-2.6,.5))*a+V((0,0,-4.9*a*a)); o.location=p; o.scale=(.035,.05,.035); o.hide_render=i>=n or p.z<0
            sh=.05*jk*math.sin(t*61); look(cam,lv((HX-1.6,-4.6,.75),(HX-.4,-11.5,1.4),sm(sg(t,B[10],br))),(HX+.2+sh,0,lp(.95,4.3,sm(sg(t,B[10]+.4,br)))+sh),lp(28,26,sg(t,B[10],br)))
        else:
            vis('wallB','top','ground','moss','loose','sheet','foam','stumps','g0','g1','g2'); sun(-55,20,3.0,(1,.70,.48))
            for i,(o,b) in enumerate(zip(LO,LOOSE)):
                dl=.03*b[1]*.5+.05*rnd(i,1); a=max(0,u-dl); vy=-(7+7*rnd(i,2))*(1.15-b[1]/16); vx=(b[0]-HX)*1.1+2*(rnd(i,3)-.5); vz=2.5+4.5*rnd(i,4); z=b[1]+vz*a-4.9*a*a*1.1; z=max(.35,z); o.location=(b[0]+vx*a,.7+vy*a*(1 if z>.35 else .9),z); o.rotation_euler=(a*5*(rnd(i,5)-.5)*2,a*5*(rnd(i,6)-.5),a*4*(rnd(i,7)-.5))
            flood(u,t)
            for i in range(3): a=max(0,u-.12*i); GU[i].walk((HX-3.2+3*i+(i-1)*1.8*a,-6.2-4.5*a,0),.25*(i-1),t*15+i,stride=.45,lift=.25,lean=.3,mood=-.9,eye=1.7,hl=(.45,-.1,1.75),hr=(-.45,-.1,1.75))
            q=.10*math.exp(-u*2.5); look(cam,(HX-.6+q*math.sin(t*70),-19+1.2*u,2.3+q*math.cos(t*57)),(HX,0,5.0+q*math.sin(t*49)),25)
    else: # 12. the river follows her home
        t0=E_[10]+1.42; u=t-t0; f=sg(t,E_[11]+.05,DUR-.05); mood('night'); sun(-50,40,3.4,(.66,.80,1.)); O=(16.5,-17.0); vis('ground','huts','hero','sheet','foam','wallB','top','bucket','drips',*ALLV[:14]); river(t,u)
        X=O[0]-1.2+.42*u; ph=u*4.2; st=sm(sg(t,E_[11]-.35,E_[11]+.1)); 
        if st<.5: HERO.walk((O[0],O[1]-2.2*u*.55,0),0,ph,stride=.26,hr=(-.27,-.05,.80),hl=(.30,-.1,.95),mood=-.1,smile=1.,eye=1.1,lean=.06); BK.location=(O[0]-.29,O[1]-1.21*u-.06,.14); BK.rotation_euler=(0,.05*math.sin(ph),0); jet((BK.location.x,BK.location.y-.2,.31),(0,-1,0),t,14,.5,.012)
        yy=O[1]-1.21*(E_[11]-.35-t0+.17)
        if st>=.5: HD_['bucket'].rotation_euler=(1.75,0,0); HERO.pose((O[0],yy,0),0,smile=1.3,hl=(.245,-.50,1.12),hr=(-.245,-.50,1.12),mood=-.25,eye=1.1,nod=.12,elb=(0,.6,-.6)); BK.location=(O[0],yy-.55,.92); BK.rotation_euler=(.10,0,0); stream_((O[0],yy-.76,.92+.175),(-.1,-1,.10),t,.021); jet((O[0],yy-.77,.92+.175),(-.1,-1,.12),t,46,2.3,.009,6.,.22)
        for i in range(14): sd=1 if i%2 else -1; jm=abs(math.sin(t*7+i*1.3)); VI[i].pose((O[0]+sd*(1.15+.5*((i//2)%4)+.2*rnd(i,2)),O[1]-1.6+.95*((i//2)%4)+.5*rnd(i,5),.16*jm),-sd*.8,hip=.84,hl=(.36,-.1,1.72+.12*jm),hr=(-.36,-.1,1.72+.12*jm),mood=.0,smile=1.4,eye=1.2,nod=-.15)
        a=sm(sg(t,E_[11]-.1,DUR-.12)); look(cam,lv((O[0]+.3,O[1]-8.8,1.75),(O[0]+.10,yy-2.25,1.22),a),lv((O[0],O[1],1.75),(O[0]+.03,yy-.4,1.26),a),lp(27,33,a)); fill((O[0]-2.5,O[1]-7.5,3.2),(O[0],O[1]-2,1.1),170,3)
GX,GY=np.meshgrid(np.linspace(0,1,150),np.linspace(0,1,110),indexing='ij')
def nz(x,y,t): return .5*np.sin(x*2.1+t*3)*np.sin(y*1.7-t*9)+.3*np.sin(x*4.7-y*3.1-t*13)+.11*np.sin(x*9.1+y*6.3+t*17)+.05*np.sin(x*15.3-y*11+t*21)
def flood(u,t):
    reach=2+16*eo(cl(u/.9)); w=(4.2+1.2*np.sin(GY*3))*(1+1.3*GY*cl(u/.8)); x=HX+(GX-.5)*2*w; y=1.2-GY*(reach+1.2); d=(1.2-y); top=lp(6.5,10.5,cl(u/.35)); prof=top*np.exp(-(d/3.4)**2)*(1-.55*np.abs(GX-.5)*2)+1.0*np.exp(-((GY-.90)/.12)**2)+.55
    edge=np.clip((1-np.abs(GX-.5)*2)*6,0,1)*np.clip((1-GY)*14,0,1); z=(prof+nz(x,y,t)*(.5+.25*prof/5))*edge-.06; F=.10+.22*np.exp(-d/3)+.26*np.exp(-((GY-.96)/.05)**2)+.26*(1-edge)+.34*np.maximum(0,nz(x,y,t))+.10*np.sin(x*5+np.sin(y*.8-t*10)*1.5); setsheet(x,y,z,F)
    for i,o in enumerate(FO):
        ph=(u*(1.1+.5*rnd(i,1))+rnd(i,2)); a=(ph%1)*.95; n=i%3; s_=rnd(i,3)-.5
        if n: px=HX+s_*6; p=(px+s_*7*a,-.5-(8+7*rnd(i,4))*a,3+6*rnd(i,5)+(3.5*rnd(i,6))*a-5.5*a*a)
        else: p=(HX+s_*2*(5+8*cl(u/.8)),1.2-(reach+1.2)*(.90+.1*rnd(i,7)),.4+1.7*rnd(i,6)*math.sin(PI*(ph%1)))
        q=.018+.075*rnd(i,8)**3; o.location=p; o.scale=(q,q*1.9,q); o.hide_render=p[2]<0 or u<.03
def river(t,u):
    x=16.5+(GX-.5)*2*(1.9+.45*np.sin(GY*9+1))+.5*np.sin(GY*7); y=-2-GY*(15.6+1.5*u); edge=np.clip((1-np.abs(GX-.5)*2)*4,0,1)*np.clip((1-GY)*25,0,1); n=nz(x*2.2,y*1.5,t*.35); z=(.10+.045*n)*edge-.02; setsheet(x,y,z,.02+.33*(1-edge)+.22*np.maximum(0,n))
    for i,o in enumerate(FO):
        if i>=90: o.hide_render=True; continue
        k=(t*.5+rnd(i,1))%1; yy=-2-(15.6+1.5*u)*(.3+.69*rnd(i,2)); o.location=(16.5+.5*math.sin((-2-yy)/(15.6+1.5*u)*7)+(rnd(i,3)-.5)*3.6,yy,.10); q=.018+.02*rnd(i,4); o.scale=(q,q,q*.5); o.hide_render=False
if __name__=='__main__': run(s,setframe,NF,FPS,'/opt/vve/work/v6f')
