from g3 import *
def head(p,cavity=False):
    q=sym(p)
    d=ell(p,(0,.16,.5),(.78,.93,.86)); d=su(d,ell(p,(0,-.12,-.22),(.60,.68,.84)),.3); d=su(d,ell(p,(0,-.5,-.88),(.26,.22,.18)),.2)
    d=su(d,ell(q,(.36,-.47,-.16),(.25,.26,.24)),.18); d=su(d,ell(q,(.27,-.70,.40),(.27,.12,.09)),.14)
    d=ss(d,ell(q,(.30,-.93,.16),(.19,.2,.13)),.16)
    d=su(d,sph(q,(.30,-.60,.16),.185),.05)
    d=su(d,cap(p,(0,-.72,.26),(0,-1.0,-.14),.07,.12),.12); d=su(d,ell(p,(0,-1.03,-.2),(.155,.165,.135)),.07); d=su(d,ell(q,(.155,-.90,-.235),(.105,.145,.105)),.06)
    d=ss(d,cap(q,(.083,-.985,-.42),(.075,-.84,-.12),.062,.05),.025)
    d=su(d,ell(p,(0,-.80,-.50),(.24,.1,.055)),.06); d=su(d,ell(p,(0,-.79,-.605),(.2,.1,.065)),.05)
    d=ss(d,ell(p,(0,-.93,-.553),(.25,.13,.012)),.03)
    d=ss(d,ell(q,(.285,-.83,.155),(.135,.16,.066)),.02)
    e=ell(q,(.80,.13,.08),(.07,.17,.24)); e=ss(e,ell(q,(.88,.09,.09),(.07,.1,.16)),.05); d=su(d,e,.06)
    d=su(d,cap(p,(0,.18,-.5),(0,.3,-1.9),.40,.46),.2)
    return d
def hair(p):
    d=ell(p,(0,.2,.56),(.86,1.0,.90)); f=p[...,2]-(.62+.0*p[...,0])+np.clip((p[...,1]+.15)*-.0,0,9)
    # hairline: keep above a tilted plane, sweep behind the ears
    cut=-(p[...,2]-.78 +np.clip(p[...,1]+.55,0,2)*1.05); d=np.maximum(d,cut*.7)
    w=.022*np.sin(p[...,0]*16+p[...,1]*5+2*np.sin(p[...,2]*3)); d=d+w
    return su(d,ell(p,(.18,-.62,1.14),(.5,.3,.24)),.16)
def brow(p): q=sym(p); return su(cap(q,(.13,-.835,.455),(.30,-.80,.475),.036,.034),cap(q,(.30,-.80,.475),(.47,-.69,.41),.034,.014),.03)
CUT=-.60
def cav(p):
    """two nasal passages either side of a thin septum (coronal profile, extruded front-back)"""
    q=sym(p); x,z=q[...,0],q[...,2]
    c=ell(q*A(1,0,1),(.15,0,-.14),(.135,1,.20)); up=ell(q*A(1,0,1),(.07,0,.10),(.05,1,.24)); c=su(c,up,.06); c=np.maximum(c,.022-x)
    return np.maximum(c,p[...,1]+.02)
def back(p): d=head(p); d=np.maximum(d,CUT-p[...,1]); return np.maximum(d,-cav(p))
def front(p): d=head(p); d=np.maximum(d,p[...,1]-CUT); return np.maximum(d,-np.maximum(cav(p),-.86-p[...,1]))
def turb(p): # origin on the outer wall, curls towards the septum (at -x)
    a=chain(p,[(.04,0,.02),(-.045,0,.028),(-.088,0,-.03),(-.05,0,-.065)],[.032,.044,.046,.030],.03)
    b=p[...,1]; return np.maximum(a,np.abs(b)-.42)*.9
def finger(p): # fingertip at origin pointing +x
    d=chain(p,[(-.09,0,0),(-.38,0,.03),(-.75,0,.0),(-1.3,0,-.12)],[.098,.108,.118,.135],.05); d=su(d,ell(p,(-1.75,0,-.2),(.55,.27,.40)),.2)
    d=su(d,cap(p,(-1.35,.05,-.38),(-1.02,.02,-.46),.11),.06); d=su(d,cap(p,(-1.35,.05,-.60),(-1.1,.02,-.66),.10),.05); d=su(d,cap(p,(-2.0,0,-.25),(-4,.0,-.8),.22,.27),.15); return d
def nail(p): return np.maximum(ell(p,(-.10,-.065,.0),(.085,.055,.065)),-9)
LO=(-1.02,-1.28,-1.95);HI=(1.02,1.28,1.55)
