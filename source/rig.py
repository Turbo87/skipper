"""Tiny Lottie shape-rig toolkit. Children are authored back-to-front."""
import math
T=180
def rgb(h): return [round(int(h[i:i+2],16)/255,3) for i in (1,3,5)]
def mix(a,b,t):
    A,B=rgb(a),rgb(b); return "#"+"".join(f"{round((x+(y-x)*t)*255):02x}" for x,y in zip(A,B))
class K:
    """Explicit keys [(t,v)], eased or held."""
    def __init__(s,keys,hold=False,ease=True): s.keys,s.hold,s.ease=keys,hold,ease
def F(fn,step=5): return K([(t,fn(t)) for t in range(0,T+1,step)],ease=False)
def A_(fn,tol=.3):
    """Adaptive keys: sample every frame, keep only those linear motion cannot reproduce within tol."""
    val_=[fn(t) for t in range(T+1)]
    def flat(v): return [c for p in v for c in (p[:2] if isinstance(p,tuple) else (p,))] if isinstance(v,(list,tuple)) else [v]
    f=[flat(v) for v in val_]; keep={0,T}; todo=[(0,T)]
    while todo:
        a,b=todo.pop(); worst,at=tol,None
        for t in range(a+1,b):
            u=(t-a)/(b-a); e=max(abs(x+(y-x)*u-z) for x,y,z in zip(f[a],f[b],f[t]))
            if e>worst: worst,at=e,t
        if at: keep.add(at); todo+=[(a,at),(at,b)]
    return K([(t,val_[t]) for t in sorted(keep)],ease=False)
def L(v): return [round(x,2) for x in v] if isinstance(v,(list,tuple)) else [round(v,2)]
def keyed(keys,hold,ease,conv):
    out=[]
    for n,(t,v) in enumerate(keys):
        k=dict(t=t,s=conv(v))
        if n<len(keys)-1:
            if hold: k["h"]=1
            else:
                k["e"]=conv(keys[n+1][1])
                a,b,c,d=(.6,1,.4,0) if ease else (.833,.833,.167,.167)
                k["i"]=dict(x=a,y=b); k["o"]=dict(x=c,y=d)
        out.append(k)
    return dict(a=1,k=out)
def val(v):
    if isinstance(v,K): return keyed(v.keys,v.hold,v.ease,L)
    l=L(v); return dict(a=0,k=l if isinstance(v,(list,tuple)) else l[0])
def G(*ch,p=None,a=(0,0),r=0,s=(100,100),o=100):
    it=[c for c in ch if c][::-1]
    it.append(dict(ty="tr",p=val(a if p is None else p),a=val(a),s=val(s),r=val(r),o=val(o),sk=val(0),sa=val(0)))
    return dict(ty="gr",it=it)
def bez(pts,closed=True,q=.36):
    """Smooth curve through points; a third element marks a corner."""
    n=len(pts); V,I,O=[],[],[]
    for i,p in enumerate(pts):
        a=pts[i-1] if closed or i else p; b=pts[(i+1)%n] if closed or i<n-1 else p
        dx,dy=b[0]-a[0],b[1]-a[1]; d=math.hypot(dx,dy) or 1
        la=math.hypot(p[0]-a[0],p[1]-a[1])*q; lb=math.hypot(p[0]-b[0],p[1]-b[1])*q
        if len(p)>2: la=lb=0
        V.append(L(p[:2])); I.append(L((-dx/d*la,-dy/d*la))); O.append(L((dx/d*lb,dy/d*lb)))
    return dict(c=closed,v=V,i=I,o=O)
def light(b):
    return {n:v if n=="c" else [[round(c,1) if n=="v" else (lambda h:int(h) if h==int(h) else h)(round(c*2)/2) for c in p] for p in v] for n,v in b.items()}
def path(pts,closed=True):
    if isinstance(pts,K): return dict(ty="sh",ks=keyed(pts.keys,False,False,lambda v:[light(bez(v,closed))]))
    return dict(ty="sh",ks=dict(a=0,k=bez(pts,closed)))
def el(x,y,rx,ry=None): return dict(ty="el",p=val((x,y)),s=val((2*rx,2*(ry or rx))))
def rc(x,y,w,h,r=0): return dict(ty="rc",p=val((x,y)),s=val((w,h)),r=val(r))
def sym(half): return half+[(-p[0],*p[1:]) for p in half[::-1] if abs(p[0])>.01]
def geo(g,closed=True): return g if isinstance(g,dict) else path(g,closed)
def bbox(g):
    if isinstance(g,dict):
        if g["ty"]=="sh": v=g["ks"]["k"]["v"]; xs,ys=zip(*v); return min(xs),min(ys),max(xs),max(ys)
        (x,y),(w,h)=g["p"]["k"],g["s"]["k"]; return x-w/2,y-h/2,x+w/2,y+h/2
    if isinstance(g,K): g=g.keys[0][1]
    xs=[p[0] for p in g]; ys=[p[1] for p in g]; return min(xs),min(ys),max(xs),max(ys)
def fl(c,o=100): return dict(ty="fl",c=dict(a=0,k=rgb(c)+[1]),o=val(o),r=1)
def grad(g,cols,radial=False):
    x0,y0,x1,y1=bbox(g); st=[]
    for i,c in enumerate(cols): st+=[round(i/(len(cols)-1),3)]+rgb(c)
    s,e=((x0+(x1-x0)*.36,y0+(y1-y0)*.26),(x0+(x1-x0)*1.0,y0+(y1-y0)*1.0)) if radial else (((x0+x1)/2,y0),((x0+x1)/2,y1))
    return dict(ty="gf",o=val(100),r=1,g=dict(p=len(cols),k=dict(a=0,k=st)),s=val(s),e=val(e),t=2 if radial else 1)
def st(c,w,o=100): return dict(ty="st",c=dict(a=0,k=rgb(c)+[1]),o=val(o),w=val(w),lc=2,lj=2)
def D(g,fill=None,line=None,w=0,o=100,closed=True):
    """One drawn shape; fill is a colour or a gradient item."""
    it=[geo(g,closed)]
    if line: it.append(st(line,w,o))
    if fill: it.append(fl(fill,o) if isinstance(fill,str) else fill)
    it.append(dict(ty="tr",p=val((0,0)),a=val((0,0)),s=val((100,100)),r=val(0),o=val(100),sk=val(0),sa=val(0)))
    return dict(ty="gr",it=it)
def doc(name,root):
    tr=dict(o=val(100),r=val(0),p=val([256,0,0]),a=val([0,0,0]),s=val([100,100,100]))
    return dict(tgs=1,v="5.5.2",fr=60,ip=0,op=T,w=512,h=512,nm=name,ddd=0,assets=[],
        layers=[dict(ddd=0,ind=1,ty=4,nm=name,sr=1,ks=tr,ao=0,shapes=[root],ip=0,op=T,st=0,bm=0)])
# shared performance
TAU=2*math.pi
def sst(a,b,t): x=max(0,min(1,(t-a)/(b-a))); return x*x*(3-2*x)
def env(t): return sst(14,36,t)-sst(128,156,t)
def osc(per,ph=0): return lambda t: math.sin(TAU*(t/per-ph))
def wave(rest,up,amp=17): return F(lambda t: rest+(up-rest)*env(t)+amp*env(t)*math.sin(TAU*(t-36)/30)+7*math.sin(math.pi*sst(0,14,t))*-1*(t<14),3)
BLINK=lambda x=100:K([(0,(x,100)),(36,(x,100)),(40,(x,10)),(122,(x,10)),(126,(x,100)),(156,(x,100)),(160,(x,8)),(164,(x,100)),(180,(x,100))])
OPEN=K([(0,100),(40,0),(122,100),(180,100)],hold=True)
HAPPY=K([(0,0),(40,100),(122,0),(180,0)],hold=True)
TALK=K([(0,(60,25)),(34,(60,25)),(44,(100,100)),(62,(92,70)),(80,(100,100)),(98,(92,70)),(116,(100,100)),(130,(60,25)),(180,(60,25))])
def eye(x,y,op,hp): return G(G(op,s=BLINK(),o=OPEN),G(hp,o=HAPPY),p=(x,y))
def ribbon(x,y,ln,w0,w1,ang,amp,ph=0,n=5,fringe=0):
    """Scarf tail as a travelling wave: animated closed outline."""
    def at(t):
        a=math.radians(ang); ux,uy=math.cos(a),math.sin(a); up,dn=[],[]
        for i in range(n+1):
            f=i/n; d=amp*f*math.sin(TAU*(t/60-f*.75-ph)); w=(w0+(w1-w0)*f)/2
            cx,cy=x+ux*ln*f-uy*d,y+uy*ln*f+ux*d
            m=("c",) if i==n else ()
            up.append((cx-uy*w,cy+ux*w,*m)); dn.append((cx+uy*w,cy-ux*w,*m))
        return up+dn[::-1]
    return F(at,6)
