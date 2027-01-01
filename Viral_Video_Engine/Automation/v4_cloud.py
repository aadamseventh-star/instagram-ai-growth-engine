"""Video 4 - a cloud weighs as much as 100 elephants (3D). Real geometry, Cycles path tracing."""
import json
from g3 import *; from head3d import head,hair,brow,LO,HI
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); TM=json.load(open(f'{ROOT}/Voiceovers/04_timing.json')); L=TM['lines']; B=[l[0] for l in L]; E_=[l[1] for l in L]
DUR=31.8; FPS=30; NF=int(DUR*FPS)
cl=lambda x,a=0.,b=1.:max(a,min(b,x)); sg=lambda t,a,b:cl((t-a)/(b-a)); sm=lambda x:x*x*(3-2*x); lp=lambda a,b,k:a+(b-a)*k; lv=lambda a,b,k:tuple(lp(x,y,k) for x,y in zip(a,b)); eo=lambda x:1-(1-x)**3
def wt(s,li): return next(w[1] for w in TM['words'] if w[3]==li and w[0].strip('.,?!').lower()==s)
def rnd(i,k): return (math.sin(i*127.1+k*311.7)*43758.5453)%1
s,cam,bg=reset('#6FB4EA',.95); SKY=rgb('#6FB4EA')
CLD=mat('cloud','#FFFFFF',1.,bump=.15,bscale=14); EL=mat('ele','#B4BBCD',.6,bump=.25,bscale=22); TK=mat('tusk','#FFF6E0',.3,coat=.5); BK=mat('black','#0B0D18',.2,coat=1); WH=mat('white','#FAFAF7',.15,coat=1)
WAT=mat('water','#2F8FF0',.08,coat=1); WTR=mat('watert','#58B4FF',.04,coat=1,alpha=.17); RED=mat('red','#E0483E',.35,coat=.6); STL=mat('steel','#E9EDF4',.35,metal=.0,coat=.5); GRD=mat('grass','#63B36B',.95); SK=mat('skin','#CF8560',.42,coat=.12); HR=mat('hair','#2B2438',.5,coat=.3); IR=mat('iris','#1E6E78',.3); SCF=mat('scarf','#12B5A6',.75); WIND=mat('wind','#FFFFFF',.5,emit=.9); HAIR=mat('strand','#5A3626',.45,coat=.5,bump=.5,bscale=7); PNK=mat('pink','#F48FA0',.6)
# ---- elephant (faces -y, feet at z=0, about 1.1 tall)
def ele(p):
    q=sym(p); d=ell(p,(0,.18,.62),(.34,.50,.34)); d=su(d,ell(p,(0,-.40,.80),(.235,.24,.25)),.12)
    for y in(-.12,.46): d=su(d,cap(q,(.19,y,.45),(.19,y,.07),.115,.125),.07)
    tr=chain(p,[(0,-.58,.76),(0,-.72,.56),(0,-.76,.32),(0,-.86,.16),(0,-.98,.20)],[.105,.088,.07,.055,.046],.06); d=su(d,tr,.07)
    e=ell(q,(.345,-.30,.80),(.215,.055,.25)); d=su(d,e,.05); d=su(d,cap(p,(0,.66,.66),(0,.76,.34),.025,.02),.04)
    return np.maximum(d,-p[...,2])
def tusk(p): q=sym(p); return chain(q,[(.10,-.56,.66),(.115,-.70,.55),(.105,-.80,.58)],[.032,.026,.012],.02)
em=mesh('ele',ele,(-.62,-1.1,-.03),(.62,.84,1.14),.0165,EL); tu=mesh('tusk',tusk,(-.2,-.9,.45),(.2,-.45,.75),.01,TK); eyeL=ball('eeye',.032,BK,16)
for o in(em,tu,eyeL): o.hide_render=True
GROUPS={}
def grp(name): g=bpy.data.objects.new(name,None); s.collection.objects.link(g); GROUPS[name]=[g,[]]; return g
def add(o,name): o.parent=GROUPS[name][0]; GROUPS[name][1].append(o); return o
def inst(src,name,par=None,loc=(0,0,0),sc=1.,rot=(0,0,0)):
    o=src.copy(); s.collection.objects.link(o); o.parent=par or GROUPS[name][0]; o.location=loc; o.scale=(sc,)*3 if not isinstance(sc,tuple) else sc; o.rotation_euler=rot; GROUPS[name][1].append(o); return o
def elephant(name,loc,sc,rz,eyes=True,rx=0):
    e=bpy.data.objects.new('E',None); s.collection.objects.link(e); e.parent=GROUPS[name][0]; e.location=loc; e.scale=(sc,)*3; e.rotation_euler=(rx,0,rz); inst(em,name,e); inst(tu,name,e)
    if eyes: [inst(eyeL,name,e,(sd*.165,-.565,.865)) for sd in(-1,1)]
    return e
# ---- clouds
PUFF=[]
_core=[(-1.25,0,0,.50),(-.65,-.1,.28,.62),(.05,0,.52,.78),(.78,-.1,.25,.64),(1.35,.05,0,.46)]
for ci,(x,y,z,r) in enumerate(_core):
    for m in range(15):
        zz=1-1.15*(m+.5)/15; rr=math.sqrt(max(0,1-zz*zz)); ph=m*2.39996+ci; q=r*(.30+.22*rnd(m+ci*20,7)); PUFF.append((x+rr*math.cos(ph)*r*.92,y+rr*math.sin(ph)*r*.92,z+zz*r*.92,q))
def cloudf(p):
    d=ell(p,(0,0,-.12),(1.72,.68,.34))
    for x,y,z,q in _core: d=su(d,sph(p,(x,y,z),q),.12)
    e=None
    for x,y,z,q in PUFF:
        f=sph(p,(x,y,z),q); e=f if e is None else su(e,f,.035)
    d=su(d,e,.045)
    return np.maximum(d,-.36-p[...,2]+.03*np.sin(p[...,0]*7))
cm=mesh('cloud',cloudf,(-2.25,-1.25,-.6),(2.25,1.2,1.65),.024,CLD); cm.hide_render=True
# ---- set 1: balance scale
grp('scale'); grp('beam'); grp('panL'); grp('panR'); [setattr(GROUPS[k][0],'parent',GROUPS['scale'][0]) for k in('beam','panL','panR')]
def post(p): d=cap(p,(0,0,-3.6),(0,0,2.9),.13,.085); d=su(d,ell(p,(0,0,-3.75),(1.0,.8,.24)),.15); return np.minimum(d,sph(p,(0,0,2.98),.2))
def beamf(p): return np.minimum(cap(p,(-1.78,0,0),(1.78,0,0),.075),np.minimum(sph(p,(-1.78,0,0),.13),sph(p,(1.78,0,0),.13)))
def pan(p): r=np.hypot(p[...,0],p[...,1]); return np.maximum(np.abs(np.sqrt(r*r+(p[...,2]-3.0)**2)-3.15)-.035,np.maximum(r-1.45,p[...,2]-.5))
def strings(p):
    d=1e9
    for a in(0.5,2.6,4.7): d=np.minimum(d,cap(p,(1.36*math.cos(a),1.36*math.sin(a),.2),(0,0,4.45),.016))
    return d
add(mesh('post',post,(-1.1,-.9,-4.05),(1.1,.9,3.3),.035,RED),'scale'); add(mesh('beam',beamf,(-2.3,-.2,-.2),(2.3,.2,.2),.025,RED),'beam')
pm=mesh('pan',pan,(-1.55,-1.55,-.3),(1.55,1.55,.6),.03,STL); st=mesh('str',strings,(-1.5,-1.5,0),(1.5,1.5,4.55),.014,STL)
add(pm,'panL'); add(st,'panL'); inst(pm,'panR'); inst(st,'panR'); cS=inst(cm,'panL',None,(0,0,.42),.80)
k=0
for lay in range(5):  # 5 layers of 4 x 5 = exactly 100
    for i in range(4):
        for j in range(5): elephant('panR',((i-1.5)*.60+.04*(rnd(k,1)-.5)+.08*(lay%2-.5),(j-2)*.44+.04*(rnd(k,2)-.5),.02+lay*.60),.555,(rnd(k,3)-.5)*.5,eyes=j==0); k+=1
assert k==100
# ---- person (shared head)
grp('man'); H=add(mesh('head',head,LO,HI,.0135,SK),'man'); add(mesh('hair',hair,(-1.05,-1.1,-.9),(1.05,1.35,1.6),.0165,HR),'man'); add(mesh('brow',brow,(-.55,-.95,.25),(.55,-.6,.58),.01,HR),'man')
def scarf(p): r=np.hypot(p[...,0],(p[...,1]-.28)); d=np.hypot(r-.56,(p[...,2]+1.62+.05*np.sin(p[...,0]*4))*.8)-.19; return d+.012*np.sin(np.arctan2(p[...,1]-.28,p[...,0])*18+p[...,2]*9)
add(mesh('scarf',scarf,(-1,-.75,-2.0),(1,1.2,-1.25),.022,SCF),'man')
def body(p): d=ell(p,(0,.3,-2.9),(1.25,.62,1.35)); return np.maximum(d,-3.6-p[...,2])
add(mesh('body',body,(-1.4,-.5,-3.7),(1.4,1.1,-1.4),.045,mat('shirt','#3E4FA3',.8)),'man')
EYS=[]
for sd in(-1,1):
    e=add(ball('eye',.155,WH,48,(sd*.295,-.605,.16)),'man'); i=ball('ir',.077,IR,32,(0,-.142,0)); p_=ball('pu',.038,BK,24,(0,-.160,0)); i.scale=p_.scale=(1,.35,1)
    for o in(i,p_): o.parent=e; GROUPS['man'][1].append(o)
    EYS.append(e)
# ---- set 2: cloud overhead with elephants poking out
grp('over'); cO=inst(cm,'over',None,(0,0,0),1.9)
for i,(x,y,z,rz,rx) in enumerate([(-2.3,-1.35,-.45,.35,.25),(-.9,-1.75,-.6,.1,.45),(.75,-1.75,-.55,-.15,.4),(2.2,-1.3,-.35,-.4,.25),(-1.5,-1.5,.75,.2,.1),(1.35,-1.55,.9,-.2,.1),(0,-1.5,1.4,0,.05)]): elephant('over',(x,y,z),1.15,rz,rx=rx)
# ---- set 3: town
grp('town'); grd=quad('ground',(0,0,0),60,60,GRD); GROUPS['town'][1].append(grd); grd.parent=GROUPS['town'][0]
def house(p): return np.minimum(box(p,(0,0,.5),(.5,.5,.5),.04),1e9)
def roof(p): return np.maximum(np.maximum(np.abs(p[...,0])*.75+(p[...,2]-1.45)*.66,np.abs(p[...,1])-.58),.95-p[...,2])
hm=mesh('house',house,(-.6,-.6,-.05),(.6,.6,1.1),.03,WH,smooth=False); rf=mesh('roof',roof,(-.8,-.7,.9),(.8,.7,1.6),.03,RED,smooth=False); [show(o,False) for o in(hm,rf)]
def tree(p): return np.minimum(cap(p,(0,0,0),(0,0,.5),.06),sph(p,(0,0,.85),.4)+.03*np.sin(p[...,0]*20)*np.sin(p[...,2]*20))
trm=mesh('tree',tree,(-.5,-.5,-.05),(.5,.5,1.35),.03,mat('leaf','#2F8F57',.9)); show(trm,False)
for i in range(46):
    x,y=(rnd(i,1)-.5)*7,(rnd(i,2)-.5)*9-.3; q=.20+.12*rnd(i,3)
    if i%3: inst(hm,'town',None,(x,y,0),(q,q,q*lp(.8,1.7,rnd(i,4))),(0,0,int(rnd(i,5)*4)*.3)); o=GROUPS['town'][1][-1]; inst(rf,'town',None,(x,y,0),o.scale[:],o.rotation_euler[:])
    else: inst(trm,'town',None,(x,y,0),.35)
cT=inst(cm,'town',None,(0,0,3.9),1.28)
# ---- droplets with faces
def smile(p): a=np.arctan2(p[...,0],-(p[...,2])); th=np.clip(a,-.85,.85); q=np.stack([np.sin(th)*.30,np.zeros_like(th),-np.cos(th)*.30],-1); return np.linalg.norm(p-q,axis=-1)-.034
smm=mesh('smile',smile,(-.4,-.1,-.4),(.4,.1,0),.012,BK); show(smm,False)
dr=ball('dr',.5,WAT,64); hi_=ball('hi',.07,WH,24); show(dr,False); show(hi_,False)
def rdrop(p): # raindrops are flattened balls, not teardrops
    return ell(p,(0,0,0),(.56,.56,.47))
DROPS=[]; grp('drops')
def droplet(eyes=True):
    g=bpy.data.objects.new('D',None); s.collection.objects.link(g); g.parent=GROUPS['drops'][0]; ob=[inst(dr,'drops',g)]
    if eyes:
        for sd in(-1,1):
            w=ball('w',.13,WH,32,(sd*.17,-.40,.10)); w.parent=g; ob.append(w); GROUPS['drops'][1].append(w); u=ball('u',.066,BK,24,(sd*.155,-.505,.09)); u.parent=g; ob.append(u); GROUPS['drops'][1].append(u)
        ob.append(inst(smm,'drops',g,(0,-.475,.02),.55))
    DROPS.append((g,ob)); return g
for i in range(60): droplet(i<9)
SM=[inst(dr,'drops',None) for _ in range(420)]
# hair strand, wind, raindrops carrying elephants
strand=mesh('strand',lambda p: np.hypot(p[...,0]-.12*np.sin(p[...,2]*.35),p[...,1])-1.75,(-2.2,-1.9,-9),(2.2,1.9,9),.09,HAIR)
WN=[ball('wn',.03,WIND,12) for _ in range(70)]
RD=[]; grp('rain')
rb=mesh('rb',rdrop,(-.62,-.62,-.55),(.62,.62,.55),.03,WTR); show(rb,False)
for i in range(16):
    g=bpy.data.objects.new('R',None); s.collection.objects.link(g); g.parent=GROUPS['rain'][0]; inst(rb,'rain',g,sc=1.); e=elephant('rain',(0,0,0),1,0); e.parent=g; e.location=(0,0,-.30); e.scale=(.52,)*3; RD.append((g,e))
BIG=mesh('big',lambda p: sph(p,(0,0,0),1.)+.015*np.sin(p[...,0]*5)*np.sin(p[...,2]*6),(-1.1,)*3,(1.1,)*3,.03,WAT)
key=area('key',(-6,-9,9),(0,0,1),1900,5); fill=area('fill',(7,-7,1),(0,0,0),500,7,'#DDF1FF'); rim=area('rim',(4,7,7),(0,0,1),1200,4)
ALLG=['scale','beam','panL','panR','man','over','town','drops','rain']
def vis(names):
    for n in ALLG:
        on=n in names
        for o in GROUPS[n][1]: show(o,on)
    for o in(strand,BIG): show(o,False)
    for o in WN: show(o,False)
def wind(t,n,w=3.,h=9.,y=-.2,v=1.4,sc=1.,cz=0):
    for i,o in enumerate(WN[:n]): u=(t*v*(.7+.6*rnd(i,4))/h*2+rnd(i,1))%1; o.location=((rnd(i,2)-.5)*2*w,y+(rnd(i,3)-.5)*3,cz+(u-.5)*h); f=min(1,u*5,(1-u)*5)*sc; o.scale=(f*.55,f*.55,f*11); show(o,f>.03)
def lights(scale=1.,c=(0,0,0),p=1.):
    for o,l,e in((key,(-6,-9,9),1900),(fill,(7,-7,1),500),(rim,(4,7,7),1200)): o.location=tuple(c[i]+l[i]*scale for i in range(3)); o.scale=(scale,)*3; o.data.energy=e*scale*scale*p
def place(g,loc,sc): g.location=loc; g.scale=(sc,)*3
def gaze(ax,az):
    for e in EYS: e.rotation_euler=(ax,0,az)
def dropset(n): # hide unused droplets
    for i,(g,ob) in enumerate(DROPS): [show(o,i<n) for o in ob]
def scaleshot(t,k,dist):
    vis(['scale','beam','panL','panR']); lights(); a=.055*math.sin(t*1.9)*math.exp(-max(0,t)*.25); GROUPS['beam'][0].location=(0,0,2.55); GROUPS['beam'][0].rotation_euler=(0,a,0)
    for n,sd in(('panL',-1),('panR',1)): GROUPS[n][0].location=(sd*1.78*math.cos(a),0,2.55-sd*1.78*math.sin(a)-4.45*.88); GROUPS[n][0].scale=(.88,)*3
    az=lp(-.10,.12,k); look(cam,(dist*math.sin(az),-dist*math.cos(az),.9),(0,0,-.15),38)
def setframe(t):
    bg.inputs[0].default_value=SKY; bg.inputs[1].default_value=.95; GROUPS['man'][0].location=(0,0,0); GROUPS['man'][0].rotation_euler=(0,0,0); GROUPS['man'][0].scale=(1,)*3; cam.data.dof.use_dof=False
    if t<B[1]-.1: scaleshot(t,sm(sg(t,0,2.4)),lp(19.6,17.6,eo(sg(t,0,2.4))))
    elif t<B[2]-.1: # under it
        vis(['man','over']); k=sm(sg(t,B[1]-.1,B[2])); lights(1,(0,0,2)); drop=.12*math.sin(t*3); GROUPS['over'][0].location=(0,.5,lp(5.3,4.6,k)+drop); GROUPS['over'][0].scale=(1,)*3; GROUPS['man'][0].rotation_euler=(-.30,0,0); gaze(-.42,0); look(cam,(lp(-.8,.3,k),-10.2,-1.2),(0,0,2.25),33)
    elif t<B[3]-.1: # one kilometre, five hundred tonnes
        vis(['town']); u=t-B[2]; lights(1.2,(0,0,2)); a=lp(-.42,.30,sm(u/4.9)); d=lp(15.5,13.5,sm(u/4.9)); GROUPS['town'][0].scale=(1,)*3; look(cam,(d*math.sin(a),-d*math.cos(a),lp(3.3,5.2,sm(u/4.9))),(0,0,2.75),34)
    elif t<B[4]-.1: # one lump? no.
        vis(['drops']); dropset(0); lights(); pop=wt('lump',3)-.22; show(BIG,t<pop); q=1+.04*math.sin(t*9); BIG.scale=(1.85*q,1.85*q,1.85/q); BIG.location=(0,0,.2); k=eo(sg(t,pop,pop+.75))
        for i,o in enumerate(SM):
            if t<pop: show(o,False); continue
            z=1-2*(i+.5)/len(SM); r=math.sqrt(1-z*z); ph=i*2.39996; R=lp(1.0,2.2+5.2*rnd(i,1),k); o.location=(r*math.cos(ph)*R,r*math.sin(ph)*R,.2+z*R*1.25); f=lp(.42,.10+.22*rnd(i,2),k); o.scale=(f,)*3; show(o,o.location.y>-7.5)
        look(cam,(0,-11,.5),(0,0,.2),36)
    elif t<B[5]-.1: # thinner than a hair
        vis(['drops']); u=t-B[4]; lights(1.4,(0,0,0)); k=sm(sg(t,wt('each',4)-.45,wt('each',4)+.35)); dropset(7); show(strand,k>.001); strand.location=(lp(7.5,1.55,k),1.2,0); strand.rotation_euler=(0,.10,0)
        for i,o in enumerate(SM): d=2+rnd(i,3)*16; x=(rnd(i,1)-.5)*(7+d*.9); z=((rnd(i,2)*(14+d)+u*(.2+.3*rnd(i,4)))%(14+d))-(7+d/2); o.location=(x,d,z); o.scale=(1.,)*3; show(o,True)
        for i,(g,ob) in enumerate(DROPS[:7]): p=[(-1.9,-1,1.5),(-.6,-1.6,-.9),(-2.1,-.8,-2.0),(-.9,-.6,3.3),(-.35,-1.2,1.0),(-1.3,-1.,.2),(-.5,-.8,-2.9)][i]; place(g,(p[0]+.08*math.sin(t*2+i),p[1],p[2]+.12*math.sin(t*1.7+i*2)),1.); g.rotation_euler=(0,.1*math.sin(t*2+i),.25*math.sin(t+i))
        look(cam,(lp(-1.2,0,k),lp(-9,-11.5,k),.2),(lp(-.9,0,k),0,.1),37)
    elif t<B[7]-.1: # held up by the air
        vis(['drops']); lights(); dropset(9); u=t-B[5]; push=sm(sg(t,wt('rising',6),wt('pushes',6)+.5)); sink=sg(t,B[5],wt('rising',6))
        z0=lp(.9,-.55,sink)+lp(0,1.9,push); g=DROPS[0][0]; place(g,(.0+.1*math.sin(t*1.8),-.6,z0+.07*math.sin(t*3)),lp(2.0,2.15,push)); g.rotation_euler=(0,.10*math.sin(t*2.2),.15*math.sin(t*1.3)); q=1+.07*push*math.sin(t*14); DROPS[0][1][0].scale=(1/q,1/q,q)
        for i in range(1,9): p=[(-1.9,1,2.9),(1.9,1.2,2.1),(-2.0,1.4,-1.6),(2.0,1,-2.4),(-1.5,2.5,.6),(1.7,2.6,.0),(-.7,3,4.1),(.9,3,-3.9)][i-1]; h,ob=DROPS[i]; place(h,(p[0]+.1*math.sin(t*1.6+i),p[1],p[2]-.8*sink+2.0*push+.1*math.sin(t*2.6+i)),.8); h.rotation_euler=(0,0,.2*math.sin(t+i))
        for o in SM: show(o,False)
        if t>wt('rising',6)-.5: wind(t,70,3.2,11,0,3.2,sm(sg(t,wt('rising',6)-.5,wt('rising',6)+.2)))
        else: wind(t,16,3,11,.5,.5,.5)
        look(cam,(0,-11,.2),(0,0,.35),37)
    elif t<B[8]-.1: # crash together, grow
        vis(['drops']); lights(); dropset(9); hit=wt('crash',7)+.12; a=ei_(sg(t,B[7]-.1,hit)); rest=[show(o,False) for o in SM]; m=t>hit
        for sd,i in((-1,0),(1,1)): g,ob=DROPS[i]; place(g,(sd*lp(2.3,.62,a),-.6,.3),1.35); g.rotation_euler=(0,0,-sd*.35); [show(o,not m) for o in ob]; ob[0].scale=(1,)*3
        g,ob=DROPS[2]; [show(o,m) for o in ob]; w=math.exp(-max(0,t-hit)*4)*math.sin((t-hit)*26)*.20; grow=1.70; n=0
        for j in range(3,9): # more drops join
            tj=hit+.22+(j-3)*.14; h,ob2=DROPS[j]; an=j*1.9; k=sg(t,tj-.3,tj); r=lp(4.2,1.0,k*k); place(h,(r*math.cos(an),-.4,.3+r*math.sin(an)*1.3),.85); h.rotation_euler=(0,0,0); [show(o,k<1) for o in ob2]; grow+=.16*eo(sg(t,tj,tj+.12))
        place(g,(0,-.6,.3),grow); g.rotation_euler=(0,0,0); ob[0].scale=(1+w,1+w,1-w); look(cam,(0,-11,.4),(0,0,.3),37)
    elif t<B[9]-.1: # a million of them
        vis(['drops']); lights(); dropset(1); u=t-B[8]; hv=wt('heavy',8); gk=sg(t,B[8]-.1,wt('raindrop',8)+.3); fall=sg(t,hv-.12,B[9]-.1); R=lp(1.0,4.6,gk**.8); g,ob=DROPS[0]; zz=-ei_(fall)*11; sag=.05*math.sin(t*12)+.08*sg(t,wt('now',8),hv); place(g,(0,0,.3+zz-.25*sg(t,wt('now',8),hv)),R); g.rotation_euler=(0,0,0); ob[0].scale=(1+sag,1+sag,1-sag)
        for i,o in enumerate(SM):
            q=(u*(.55+.35*rnd(i,4))+rnd(i,5))%1; z=1-2*((i*7%len(SM))+.5)/len(SM); rr_=math.sqrt(1-z*z); ph=i*2.39996; r=lp(8.5,R*.5,q**1.6); f=.16*(1-.3*q); x,y,zc=rr_*math.cos(ph)*r,rr_*math.sin(ph)*r,z*r*1.2; o.location=(x,y,.3+zc); o.scale=(f,)*3; show(o,gk<1 and y>-6.5 and q<.97)
        if fall>0: wind(-t,50,3.4,12,0,9,1)
        look(cam,(0,-11.5,.4),(0,0,.3),37)
    elif t<B[10]-.1: # raining elephants
        vis(['rain','man']); lights(1,(0,0,1)); u=t-B[9]; GROUPS['man'][0].rotation_euler=(-.28,0,0); gaze(-.40,.2*math.sin(t*2)); GROUPS['man'][0].location=(0,.6,-2.1); bg.inputs[0].default_value=rgb('#5C93BF')
        for i,(g,e) in enumerate(RD): q=(u*(.34+.10*rnd(i,1))+rnd(i,2)+i/16)%1; z=lp(6.6,-5.4,q); x=(((i*5)%16)/15-.5)*6.0; y=-1.9+3.2*rnd(i,4)-(0 if abs(x)>1.2 else -3.2); place(g,(x,y,z),lp(.95,1.5,rnd(i,5))); g.rotation_euler=(0,.25*math.sin(t*3+i),.5*math.sin(t*1.6+i))
        look(cam,(.5,-11,-.6),(0,0,.55),36)
    elif t<E_[10]+.12: # one drop on the head
        vis(['rain','man']); lights(1,(0,0,1)); GROUPS['man'][0].location=(0,0,-.9); ht=wt('time',10); bl=sg(t,ht,ht+.12); bg.inputs[0].default_value=rgb('#5C93BF')
        for i,(g,e) in enumerate(RD): place(g,(99,0,0),1)
        g,e=RD[0]; z=lp(6.2,1.28,ei_(sg(t,B[10]-.05,ht))); sq=bl*.55; g.location=(0,-.15,z-.25*sq); g.scale=(1.35*(1+.5*sq),1.35*(1+.5*sq),1.35*(1-sq)); g.rotation_euler=(0,0,0); gaze(-.5*(1-bl)-.15,0); GROUPS['man'][0].rotation_euler=(-.20*(1-bl)+.08*bl,0,0); look(cam,(0,-10.5,.2),(0,0,.95),40)
    else: scaleshot(t-DUR,0,lp(34,19.6,eo(sg(t,E_[10]+.12,DUR-.02)))) # fly back to the opening picture
ei_=lambda x:x*x
if __name__=='__main__': run(s,setframe,NF,FPS,'/opt/vve/work/v4f')
