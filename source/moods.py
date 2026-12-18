"""Mood set in the clean cel style: a pose description drives the traced rig."""
from contextlib import contextmanager
import faithful as B
from faithful import *
S=Style(4.2); P=S.pal; k=Z
zero=lambda t:0
def track(*keys):
    """Smooth value track through (time, value) keys; values are numbers or tuples."""
    def at(t):
        for (a,u),(b,v) in zip(keys,keys[1:]):
            if t<=b:
                e=sst(a,b,t) if b>a else 1
                return tuple(x+(y-x)*e for x,y in zip(u,v)) if isinstance(u,tuple) else u+(v-u)*e
        return keys[-1][1]
    return at
def blinks(*ts): return lambda t:max([0]+[min(sst(a-3,a,t),1-sst(a+3,a+8,t)) for a in ts])
def add(*f): return lambda t:sum(g(t) for g in f)
def mirror(n): return G(n,s=(-100,100))
class Act:
    """Every attribute is a function of the frame number."""
    yaw=pitch=lid=slant=brow=browo=talk=headr=sit=staticmethod(zero)
    gaze=headp=root=staticmethod(lambda t:(0,0)); squash=staticmethod(lambda t:1.5*osc(90)(t)); rootr=footr=footy=staticmethod(zero)
    size=1; left=right=tap=joy=None; over=drawn=(); feet_front=False
    def __init__(s,**kw): s.__dict__.update(kw)
    def turn(s,d,goggles=False):
        g=1.7 if goggles else 1
        return F(lambda t:(d*s.yaw(t),d*g*s.pitch(t)),4)
    def eye(s,S,x,y,rx,side):
        ry=53*k; u=[-1,-.62,0,.62,1]
        def line(t):
            l=min(1,max(0,s.lid(t))); a=s.slant(t)
            return [(rx*i,o+(c-o)*l-side*a*i) for i,o,c in zip(u,(-2,-44*k,-56*k,-44*k,-2),(3,8,10,8,3))]
        def cover(t): return [(rx*1.02*i,o) for i,o in zip(u,(-3,-46*k,-58*k,-46*k,-3))]+line(t)[::-1]
        def pup(t): gx,gy=s.gaze(t); return (1.5*min(1,rx/20)+gx*min(1,rx/20),2+gy)
        ball=G(D(el(0,0,rx,ry),"#ffffff",mix(P["white"][1],S.line,.35),1.6),
            G(D(el(0,0,rx*.73,42*k),"#0b0a0c"),D(el(0,9,rx*.5,18*k),"#3b4249"),D(el(0,5,rx*.47,19*k),"#0b0a0c"),D(rc(2.2,-8,max(3,rx*.28),27*k,2),"#ffffff"),p=A_(pup,.2)),
            s=A_(lambda t:(100,100-52*sst(.5,1,s.lid(t))),1.5),o=A_(lambda t:0 if s.lid(t)>.95 else 100,2))
        br=G(D([(-rx*.62,2),(0,-3),(rx*.62,1)],None,S.line,3.2,closed=False),p=(0,-ry-8),r=F(lambda t:side*s.brow(t),5),o=F(lambda t:100*s.browo(t),5))
        e=G(ball,D(A_(cover,.25),P["white"][0]),D(A_(line,.25),None,S.line,3.1,closed=False),br,p=(x,y))
        if not s.joy: return e
        # Between the two `joy` frames the eyes are closed in a happy arc.
        a,b=s.joy; arc=D([(-rx,5),(-rx*.55,-7),(0,-11),(rx*.55,-7),(rx,5)],None,S.line,5,closed=False)
        return G(G(e,o=K([(0,100),(a,0),(b,100),(T,100)],hold=True)),G(arc,p=(x,y),o=K([(0,0),(a,100),(b,0),(T,0)],hold=True)))
# --- bendable arm: rest positions are for the viewer's left side ---------------
SH=(-100,262); REST=(-127,300,-136,330,10)
def glove():
    return (S.paint([(12,2),(27,6),(33,18),(25,25),(13,20)],"feather"),S.paint([(-17,-12),(17,-12),(21,12),(15,35),(3,44),(-11,39),(-20,18)],"feather",hi=[[(-14,6),(-10,6),(-8,28),(-12,24)]]),
        D([(0,22),(1,37)],None,P["feather"][2],2,closed=False),D([(9,20),(9,33)],None,P["feather"][2],2,closed=False))
def limb(pose,side):
    """Pose is (elbow x,y, wrist x,y, hand angle); angle 0 points down, positive turns outward."""
    def mid(t,u):
        ex,ey,wx,wy,_=pose(t); cx,cy=2*ex-(SH[0]+wx)/2,2*ey-(SH[1]+wy)/2
        f=lambda a,b,c:(1-u)**2*a+2*u*(1-u)*b+u*u*c; g=lambda a,b,c:2*(1-u)*(b-a)+2*u*(c-b)
        dx,dy=g(SH[0],cx,wx),g(SH[1],cy,wy); d=math.hypot(dx,dy) or 1
        return f(SH[0],cx,wx),f(SH[1],cy,wy),dx/d,dy/d
    def outline(st,corner=()):
        def at(t):
            a,b=[],[]
            for u,w in st:
                x,y,dx,dy=mid(t,u); a.append((x-dy*w,y+dx*w,*corner)); b.append((x+dy*w,y-dx*w,*corner))
            return a+b[::-1]
        return F(at,5)
    sleeve=outline([(-.04,11),(.12,19),(.4,23),(.72,22),(.95,21)]); cuff=outline([(.80,23.5),(1.0,24.5)],(1,))
    def shade_at(t):
        o,i=[],[]
        for u,w in ((.08,15),(.35,21),(.6,21),(.78,20)):
            x,y,dx,dy=mid(t,u); o.append((x+dy*w,y-dx*w)); i.append((x+dy*w*.45,y-dx*w*.45))
        return o+i[::-1]
    pipe=F(lambda t:[(lambda m:(m[0]+m[3]*v,m[1]-m[2]*v))(mid(t,.85)) for v in (-19,0,19)],5)
    hand=G(*glove(),
        p=F(lambda t:(lambda m:(m[0],m[1]))(mid(t,1.0)),5),r=F(lambda t:pose(t)[4],5))
    g=G(hand,S.paint(sleeve,"leather",sh=[F(shade_at,5)]),S.paint(cuff,"leather"),D(pipe,None,P["leather"][2],2.4,closed=False))
    return G(g,s=(-100,100),p=(-4,0)) if side>0 else g
def arms(A):
    out=[]
    for pose,side in ((A.left,-1),(A.right,1)):
        if A.drawn: out.append(None)
        elif pose is None: out.append(B.arm(S,side>0,F(lambda t,side=side:-side*2.2*osc(90,.1)(t))))
        elif isinstance(pose,tuple): out.append(B.arm(S,side>0,F(pose[0],3)))
        else: out.append(None)
    return out
def perform(A,head_node=None,held=(),front=()):
    """Pose the whole figure; held props sit between the head and the arms listed in A.over, front props on top of both."""
    ab=(0,465); n=(0,Y(505)); al,ar=arms(A)
    limbs={s:limb(p,s) for p,s in ((A.left,-1),(A.right,1)) if callable(p)}
    under=[v for s,v in limbs.items() if s not in A.over]; above=[v for s,v in limbs.items() if s in A.over]
    fl=G(B.foot(S),a=(X(240),Y(930)),r=F(A.footr,4),p=F(lambda t:(X(240),Y(930)+A.footy(t)),4)); heel=(X(300),Y(1000))
    tapping=G(B.foot(S),a=heel,p=(heel[0]-4,heel[1]),r=A_(lambda t:20*A.tap(t),.4)) if A.tap else fl
    feet=G(tapping,G(fl,s=(-100,100),a=(X(372.5),0)))
    def hp(t): x,y=A.headp(t); return n[0]+x,n[1]+y+2.2*osc(90,.12)(t)
    hd=head_node or B.head(S,A)
    sitting=lambda g:G(g,p=F(lambda t:(0,A.sit(t)),4))
    H=lambda c:G(c,a=n,p=F(hp,3),r=F(A.headr,3))
    upper=sitting(G(B.body(S,al,ar,feet=False),*under,*A.drawn,H(hd),*held,*above,*front))
    root=G(*((upper,feet) if A.feet_front else (feet,upper)),a=ab,s=F(lambda t:(A.size*(100-A.squash(t)*.8),A.size*(100+A.squash(t))),3),
        p=F(lambda t:(A.root(t)[0],480+A.root(t)[1]),3),r=F(A.rootr,4))
    return root
# --- front-facing moods ---------------------------------------------------------
def idle():
    return perform(Act(lid=blinks(34,128,139),yaw=track((0,0),(50,0),(64,1.1),(100,1.1),(114,0),(180,0)),gaze=track((0,(0,0)),(46,(0,0)),(54,(4,0)),(100,(4,0)),(108,(0,0)),(180,(0,0))),
        headr=lambda t:-1.5*osc(180)(t)))
def jumping():
    c=lambda t:t%90
    air=lambda t:math.sin(math.pi*max(0,min(1,(c(t)-20)/40)))
    sq=track((0,0),(12,-11),(19,-12),(25,9),(38,2),(54,6),(62,-12),(72,4),(80,0),(90,0))
    up=track((0,0),(14,-10),(27,124),(50,118),(64,20),(76,0),(90,0))
    return perform(Act(size=.8,squash=lambda t:sq(c(t)),root=lambda t:(0,-84*air(t)),left=(lambda t:up(c(t)),),right=(lambda t:-up(c(t)),),talk=lambda t:.95*sst(18,28,c(t))*(1-sst(58,74,c(t))),
        footr=lambda t:30*air(t),footy=lambda t:7*air(t),lid=lambda t:max(blinks(16)(c(t)),0),pitch=lambda t:-1.3*air(t)+1.2*(sst(0,12,c(t))-sst(18,26,c(t))),
        headp=lambda t:(0,6*(sst(0,14,c(t))-sst(18,26,c(t)))+7*(sst(56,62,c(t))-sst(64,76,c(t)))),yaw=zero))
def failed():
    dn=lambda t:sst(34,52,t)-sst(146,164,t); sad=lambda t:sst(4,24,t)-sst(160,176,t)
    sigh=lambda t:sst(78,94,t)-sst(98,122,t)
    return perform(Act(feet_front=True,sit=lambda t:34*dn(t),footr=lambda t:128*(sst(38,52,t)-sst(146,160,t)),footy=lambda t:27*dn(t),brow=lambda t:20*sad(t),browo=sad,slant=lambda t:-3.2*sad(t),
        lid=lambda t:max(.42*sad(t)+.58*(sst(56,66,t)-sst(138,146,t)),blinks(30)(t)),pitch=lambda t:3.2*sad(t)+1.6*dn(t),headp=lambda t:(0,12*sad(t)+20*dn(t)-6*sigh(t)),headr=lambda t:4*sad(t)+3*dn(t)*osc(90)(t),
        squash=lambda t:1.2*osc(90)(t)*(1-dn(t))-5*dn(t)+4*sigh(t)-5*(sst(46,52,t)-sst(54,66,t)),gaze=lambda t:(0,5*sad(t)),talk=lambda t:.5*(sst(96,104,t)-sst(112,124,t)),
        left=(lambda t:-9*sad(t)-6*dn(t),),right=(lambda t:9*sad(t)+6*dn(t),)))
CL=(-112,318,-46,312,222); SG=(-134,322,-166,276,132)
def waiting():
    s=lambda t:sst(62,80,t)-sst(124,142,t)
    def pose(t):
        e=s(t); a=tuple(x+(y-x)*e for x,y in zip(CL,SG)); w=2.5*osc(30)(t)*(1-e); b=6*e*osc(36)(t)
        return a[0],a[1]-5*math.sin(math.pi*e),a[2]+w,a[3]-b*.5-22*math.sin(math.pi*e),a[4]+b
    return perform(Act(left=pose,right=pose,yaw=track((0,0),(14,1.6),(36,1.6),(52,0),(80,0),(124,0),(136,-1.4),(160,-1.4),(180,0)),gaze=track((0,(0,0)),(10,(4,-1)),(36,(4,-1)),(50,(0,0)),(126,(0,0)),(136,(-4,0)),(160,(-4,0)),(172,(0,0)),(180,(0,0))),
        brow=lambda t:18*s(t),browo=s,slant=lambda t:-1.5*s(t),talk=lambda t:s(t)*(.65+.35*osc(36)(t)),headr=lambda t:4*(sst(2,18,t)-sst(40,56,t))-5*s(t),lid=blinks(58,150),headp=lambda t:(0,-3*s(t))))
WK=(-118,322,-50,318,-112)
def running():
    th=lambda t:1-sst(74,92,t)+sst(160,180,t); wk=lambda t:1-th(t)
    def blend(a,b,e): return tuple(x+(y-x)*e for x,y in zip(a,b))
    def R(t):
        p=blend((-128,312,-70,270,-140),WK,wk(t)); tap=3.5*max(0,osc(24)(t))*th(t)
        return p[0],p[1],p[2]+5*wk(t)*osc(20)(t),p[3]-tap+9*wk(t)*osc(20)(t),p[4]
    def Lf(t):
        p=blend(REST,WK,wk(t)); return p[0],p[1],p[2]+5*wk(t)*osc(20,.5)(t),p[3]+9*wk(t)*osc(20,.5)(t),p[4]
    return perform(Act(left=Lf,right=R,over=(1,),gaze=lambda t:(4*th(t),-6*th(t)+6*wk(t)),pitch=lambda t:-1.4*th(t)+3.0*wk(t),yaw=lambda t:1.2*th(t)+.8*wk(t)*osc(45)(t),
        slant=lambda t:4.5*wk(t),lid=lambda t:max(.3*wk(t),blinks(40,78,166)(t)),headr=lambda t:5*th(t)-1.5*wk(t)+wk(t)*1.5*osc(30)(t),headp=lambda t:(0,9*wk(t)),squash=lambda t:1.4*osc(90)(t)*th(t)+1.2*wk(t)*osc(30)(t)))
def review():
    lean=lambda t:sst(4,22,t)-sst(84,102,t); judge=lambda t:sst(98,112,t)-sst(140,150,t); ch=lambda t:sst(88,106,t)-sst(152,174,t)
    def Lf(t): e=ch(t); a=tuple(x+(y-x)*e for x,y in zip(REST,(-128,312,-68,268,-138))); return a[0],a[1],a[2],a[3]-3*max(0,osc(20)(t))*e,a[4]
    scan=track((0,(0,0)),(16,(-6,6)),(34,(6,6)),(38,(-6,7)),(56,(6,7)),(60,(-6,8)),(80,(6,8)),(94,(0,0)),(180,(0,0)))
    nod=lambda t:(sst(146,151,t)-sst(151,158,t))+(sst(159,164,t)-sst(164,172,t))
    return perform(Act(left=Lf,over=(-1,),gaze=scan,pitch=lambda t:3.4*lean(t)+3*nod(t),yaw=lambda t:.25*scan(t)[0]*lean(t),lid=lambda t:max(.46*judge(t),blinks(92,144)(t)),slant=lambda t:1.6*judge(t),
        headp=lambda t:(0,12*lean(t)+6*nod(t)),headr=lambda t:4*lean(t)-5*judge(t),rootr=lambda t:1.5*lean(t),talk=lambda t:.55*nod(t)))
# --- three-quarter drawing, traced from the running sprites ---------------------
def X3(x): return (x-485.6)*.465
def Y3(y): return y*.465+17.3
def q3(p): return [(X3(a[0]),Y3(a[1]),*a[2:]) for a in p]
def E3(x,y,rx,ry): return el(X3(x),Y3(y),rx*.465,ry*.465)
def pipe3(p,role="leather",tone=2,w=2.6): return D(q3(p),None,P[role][tone],w,closed=False)
def head34(A):
    shell=q3([(540,50),(640,60),(712,105),(740,165),(736,240),(700,330),(560,430),(440,420),(395,446),(320,448),(262,433),(251,406),(286,382),(298,320),(318,245),(317,185),(345,125),(405,78),(470,55)])
    face=q3([(620,213),(722,225),(734,300),(746,360),(753,410),(725,466),(650,499),(560,492),(480,457),(422,420),(430,370),(455,300),(490,250),(550,222)])
    mask=q3([(652,372),(636,310),(624,265),(590,238),(540,246),(502,285),(490,335),(468,385),(478,435),(530,474),(610,495),(690,484),(736,440),(751,395),(741,350),(730,300),(722,262),(706,243),(689,262),(684,310),(684,350)])
    up=q3([(603,398),(636,366),(668,343),(702,362),(730,402),(692,416),(650,412)]); lo=q3([(610,400),(655,417),(724,404),(702,430),(680,439),(645,431)])
    def gog(x,y,rx,ry,r):
        rx*=.465; ry*=.465
        return G(S.paint(el(0,0,rx,ry),"brass",sh=[[(-rx*.98,2),(-rx*.7,ry*.62),(0,ry*.82),(rx*.7,ry*.62),(rx*.98,2),(rx*.72,ry*.78),(0,ry*.99),(-rx*.72,ry*.78)]],hi=[[(-rx*.9,-4),(-rx*.6,-ry*.72),(0,-ry*.93),(rx*.5,-ry*.8),(0,-ry*.84),(-rx*.56,-ry*.62)]]),
            S.paint(el(0,-2,rx*.76,ry*.7),"lens",sh=[[(-rx*.7,2),(0,8),(rx*.7,2),(rx*.42,ry*.52),(0,ry*.62),(-rx*.42,ry*.52)]],w=2.5),
            G(D([(-17,9,1),(3,-20,1),(13,-18,1),(-8,12,1)],P["lens"][2],o=75),D([(0,12,1),(18,-13,1),(21,-9,1),(5,12,1)],P["lens"][2],o=50),s=(rx*2.7,ry*2.5)),p=(X3(x),Y3(y)),r=r)
    trim=q3([(740,236),(692,212),(620,207),(540,221),(482,262),(455,325),(440,385),(405,430),(345,447)])
    return G(S.paint(q3([(716,440),(742,462),(734,500),(708,494)]),"leather"),
        S.paint(shell,"leather",sh=[q3([(262,433),(251,406),(286,382),(330,410),(400,404),(440,380),(440,420),(395,446),(320,448)]),q3([(298,320),(318,245),(317,185),(345,125),(350,200),(336,300),(320,360)])],hi=[q3([(380,125),(430,85),(480,72),(440,105),(400,150)])]),
        S.crease(un3([(452,60),(430,100),(424,150)]),3),S.crease(un3([(470,212),(458,262)]),2.6),S.crease(un3([(660,200),(664,185)]),2.4),
        S.paint(q3([(319,192),(440,150),(450,197),(322,240)]),"vest"),pipe3([(326,200),(436,162)],w=2),S.paint(E3(370,315,50,54),"leather"),D(E3(370,315,35,39),P["leather"][1]),D(E3(367,311,29,33),P["leather"][0]),D(E3(360,297,14,8),P["leather"][2],o=70),
        S.paint(face,"feather"),D(mask,P["white"][0]),D(q3([(478,435),(530,474),(610,495),(690,484),(736,440),(751,395),(715,435),(670,462),(600,468),(530,448),(480,412)]),P["white"][1],o=75),
        A.eye(S,X3(584),Y3(318),21.5,-1),A.eye(S,X3(706),Y3(312),9.5,1),
        G(D(q3([(616,400),(660,396),(722,402),(706,442),(680,452),(640,440)]),P["mouth"][0],S.line,3.3),a=(X3(668),Y3(400)),s=F(lambda t:(100,60+60*A.talk(t)),3)),
        G(S.paint(lo,"beak",sh=[lo],w=3.5),p=F(lambda t:(0,10*A.talk(t)),3)),S.paint(up,"beak",sh=[q3([(603,398),(650,412),(692,416),(730,402),(708,396),(655,398)])],hi=[q3([(645,374),(668,354),(690,366),(672,378)])]),
        D(trim,None,S.line,17.2,closed=False),D(trim,None,P["leather"][0],12,closed=False),D([(a,b-3) for a,b in trim],None,P["leather"][2],2.4,o=90,closed=False),
        S.paint(q3([(428,150),(458,144),(466,198),(436,203)]),"brass",w=3.4),S.paint(q3([(612,110),(650,108),(652,134),(614,136)]),"brass",w=3.4),gog(696,134,47,66,-26),gog(540,136,79,67,-4))
def un3(p): return [((X3(a)/Z)+390,(Y3(b)-24)/Z) for a,b in p]
def run_right():
    """Penguin run: short hidden legs, flat webbed feet, quick steps and a side-to-side waddle."""
    N=36; ph=lambda t,o:(t/N+o)%1; roll=lambda t:5.5*math.sin(TAU*(t/N-.02)); bob=lambda t:-7*abs(math.sin(TAU*(t/N+.02)))
    A=Act(lid=blinks(60,150),gaze=lambda t:(2,0),talk=lambda t:.3+.15*osc(36)(t))
    STRIDE=27
    def gait(o):
        """Ankle offset, lift and pitch: flat on the ground for the first half, then a quick low swing."""
        def at(t):
            p=ph(t,o)
            if p<.5: return STRIDE*(1-4*p),0,16*sst(.38,.5,p)
            u=(p-.5)*2; e=u*u*(3-2*u); return -STRIDE+2*STRIDE*e,15*math.sin(math.pi*u),16-40*sst(0,.55,u)+24*sst(.6,1,u)
        return at
    web=[(-22,-10),(6,-14),(30,4),(62,18),(66,28),(54,29),(47,27,1),(40,37),(28,36),(23,30,1),(14,38),(1,33),(-12,18),(-23,4)]
    def leg(o,hx,gy,sc):
        g=gait(o)
        return G(S.paint(web,"beak",sh=[[(-23,4),(-4,16),(24,20),(64,25),(54,29),(47,27,1),(40,37),(28,36),(23,30,1),(14,38),(1,33),(-12,18)]],hi=[[(4,-6),(16,0),(34,11),(22,9)]]),
            D([(20,10),(31,24)],None,P["beak"][1],2.4,closed=False),D([(4,12),(9,26)],None,P["beak"][1],2.4,closed=False),
            p=A_(lambda t:(hx+g(t)[0],gy-g(t)[1]-.32*abs(g(t)[2]))),r=A_(lambda t:g(t)[2],.5),s=(sc*100,sc*100))
    def swing(node,x,y,sc=.96):
        piv=(X(150),Y(545)) if node is nearA else (X(612),Y(545))
        return G(node,a=piv,p=(X3(x),Y3(y)),s=(sc*100,sc*100))
    nearA=B.arm(S,False,F(lambda t:34+11*math.sin(TAU*(t/N+.1)),3)); farA=B.arm(S,True,F(lambda t:-34+11*math.sin(TAU*(t/N+.1)),3))
    trunk=q3([(400,560),(560,560),(650,700),(652,800),(606,868),(505,896),(390,890),(290,868),(232,812),(206,724),(250,650)])
    near=q3([(372,438),(440,490),(512,540),(532,620),(516,700),(466,798),(380,776),(300,732),(255,686),(262,600),(262,520),(300,456)])
    far=q3([(690,480),(718,530),(728,640),(694,700),(692,782),(660,786),(664,700),(676,600)])
    tail,folds=fringed(0,0,82,34,46,7,.1,5); back,bf=fringed(0,0,124,26,46,18,.45,5)
    flow=G(S.paint(back,"scarf",sh=[]),*[D(f,None,P["scarf"][1],2.4,closed=False) for f in bf],p=(X3(345),Y3(452)),r=F(lambda t:97+5*osc(36)(t),3))
    rump=q3([(212,690),(176,668),(150,672),(166,724),(214,790),(250,800)])
    body=G(G(S.paint(rump,"feather"),a=(X3(225),Y3(760)),r=F(lambda t:9*math.sin(TAU*(t/18)),3)),S.paint(trunk,"feather"),D(q3([(402,790),(520,776),(632,780),(626,830),(572,876),(500,886),(430,871),(404,835)]),P["white"][0]),D(q3([(626,830),(572,876),(500,886),(430,871),(404,835),(470,858),(560,848)]),P["white"][1],o=70),D(q3([(402,790),(520,776),(632,780),(628,804),(520,800),(404,816)]),P["white"][1],o=80),
        S.paint(q3([(470,490),(705,490),(694,640),(676,782),(560,774),(470,748)]),"vest",sh=[q3([(500,560),(540,600),(530,700),(490,764),(470,748)])]),D(q3([(556,556,1),(612,560,1),(597,628,1)]),P["white"][0],S.line,3.3),
        S.paint(rc(X3(586),Y3(768),9,14,2),"brass",w=2.6),S.paint(far,"leather"),pipe3([(684,540),(674,640),(672,740)],w=2.2),
        S.paint(near,"leather",sh=[q3([(440,490),(512,540),(532,620),(516,700),(466,798),(436,790),(480,700),(494,610)]),q3([(262,600),(255,686),(300,732),(340,740),(296,680)])]),
        S.paint(q3([(252,680),(330,730),(415,756),(492,762),(466,800),(380,778),(292,734)]),"leather"),pipe3([(266,694),(334,738),(415,764),(480,770)]),pipe3([(518,590),(518,660),(498,740)],w=2.2),
        S.paint(q3([(358,670),(376,641),(450,621),(467,640),(456,665),(382,697)]),"leather"),pipe3([(372,664),(386,650),(446,634)],w=1.8),S.paint(E3(400,666,11,11),"brass",w=2.5),
        S.paint(q3([(484,470),(590,505),(700,484),(712,520),(664,570),(592,582),(534,548)]),"scarf",sh=[q3([(534,548),(592,582),(664,570),(712,520),(660,548),(596,556),(544,530)])]),S.crease(un3([(510,500),(590,536),(690,512)]),2.4,"scarf"),
        G(S.paint(tail,"scarf"),*[D(f,None,P["scarf"][1],2.4,closed=False) for f in folds],p=(X3(634),Y3(568)),r=F(lambda t:10+5*osc(45,.2)(t),4)),
        S.paint(q3([(350,412),(418,416),(482,474),(518,530),(534,586),(506,540),(462,534),(430,502),(392,470)]),"fur",sh=[q3([(392,470),(430,502),(462,534),(506,540),(534,586),(512,532),(468,516),(436,486)])]))
    neck=(X3(590),Y3(480))
    hd=G(head34(A),a=neck,p=F(lambda t:(neck[0],neck[1]+1.8*math.sin(TAU*(t/18-.15))),3),r=F(lambda t:-.75*roll(t-2),3))
    up=G(flow,swing(farA,690,548,.9),body,hd,swing(nearA,322,500),a=(0,440),p=F(lambda t:(.55*roll(t),440+bob(t)),3),r=F(lambda t:2+roll(t),3))
    return G(leg(.5,34,431,.92),leg(0,-22,437,1),up,a=(0,465),p=(16,476))
def double_stroke(g,c1,w1,c2,w2):
    """Outlined line from a single path: the narrow stroke sits on the wide one."""
    n=D(g,None,c1,w1,closed=False); n["it"].insert(1,st(c2,w2)); return n
# --- continuous head turn -------------------------------------------------------
CX=365
def half_width(y):
    tab=[(10,40),(30,110),(60,165),(100,200),(170,238),(260,248),(340,254),(400,264),(500,290)]
    for (a,u),(b,v) in zip(tab,tab[1:]):
        if y<=b: return u+(v-u)*max(0,(y-a)/(b-a))
    return tab[-1][1]
def face_width(y):
    """The face narrows towards the chin, unlike the helmet with its flared flaps."""
    return half_width(y) if y<=340 else 254-74*sst(340,530,y)
def turned_head(A,yaw,pitch):
    """Front drawing wrapped on a rounded head; yaw in degrees (+ is viewer's right), pitch in sprite pixels (- is up)."""
    def ang(p,t):
        R=half_width(p[1]); u=max(-1,min(1,(p[0]-CX)/R)); return R,max(-90,min(90,math.degrees(math.asin(u))+yaw(t)))
    def wrap(p,t,rise=1):
        R,f=ang(p,t); f=math.radians(f); return (X(CX+R*math.sin(f)),Y(p[1]+rise*pitch(t)*math.cos(f)),*p[2:])
    def face(pts):
        """Face outline: the jaw tucks up and in as the head turns."""
        def one(p,t):
            R=face_width(p[1]); f=math.radians(max(-90,min(90,math.degrees(math.asin(max(-1,min(1,(p[0]-CX)/R))))+yaw(t))))
            return X(CX+R*math.sin(f)),Y(p[1]+pitch(t)*math.cos(f)-26*min(1,abs(yaw(t))/23)*sst(400,516,p[1]))
        return A_(lambda t:[one(p,t) for p in pts],.6)
    def W(pts,rise=1): return A_(lambda t:[wrap(p,t,rise) for p in pts],.6)
    INNER={(135,494),(215,440),(612,492),(560,440)}
    def bulk(p,t):
        s=1 if p[0]>CX else -1; n=yaw(t)/32; w=max(0,min(1,(p[1]-380)/100)); k_=min(1,abs(p[0]-CX)/200); far=s*n>0; n=abs(n)
        if not far and p in INNER: return wrap(p,t,.5)
        return (X(p[0]-s*k_*n*((10+62*w) if far else (6+24*w))),Y(p[1]-n*w*(78 if far else 24)),*p[2:])
    def H(pts): return A_(lambda t:[bulk(p,t) for p in pts],.6)
    shell=[(385,18),(470,32),(560,88),(604,165),(612,260),(618,340),(622,405),(664,474),(650,498),(612,492),(560,440),(390,470),(215,440),(135,494),(95,502),(76,480),(112,405),(112,330),(120,250),(120,190),(142,128),(205,68),(300,24)]
    dark=[(560,88),(604,165),(612,260),(618,340),(622,405),(664,474),(650,498),(618,470),(594,400),(588,290),(578,190),(535,105)]
    L2=P["leather"]
    def line(pts,c,w,rise=1): return D(W(pts,rise),None,c,w,closed=False)
    def cup(f0,thick):
        f=lambda t:f0+yaw(t)
        def rx(t): return max(0,54*math.cos(math.radians(min(90,abs(f(t)))))+thick*max(0,1-max(0,abs(f(t))-90)/8))
        x=lambda t:CX+254*math.sin(math.radians(max(-90,min(90,f(t)))))
        return G(G(S.paint(el(0,0,54*k,58*k),"leather"),D(el(0,0,38*k,42*k),L2[1]),D(el(-1,-1.5,31*k,35*k),L2[0]),D(el(-4,-9,12*k,8*k),L2[2],o=70),
            s=A_(lambda t:(100*rx(t)/54,100),1)),p=A_(lambda t:(X(x(t)),Y(334+pitch(t)*.3))),o=A_(lambda t:100*min(1,rx(t)/5),8))
    opening=[(395,200),(495,210),(555,255),(585,335),(592,430),(545,490),(470,516),(390,524),(300,514),(225,486),(182,430),(188,335),(228,255),(300,210)]
    mask=[(404,362),(384,312),(358,258),(310,236),(258,260),(228,325),(212,395),(228,452),(285,496),(390,516),(495,498),(553,452),(572,392),(560,322),(532,262),(492,236),(452,256),(432,305)]
    chin=[(228,452),(285,496),(390,516),(495,498),(553,452),(572,392),(540,440),(480,474),(390,488),(300,476),(240,436)]
    rim=[(112,486),(160,424),(184,330),(226,250),(305,204),(395,194),(490,203),(552,250),(586,328),(603,412),(642,482)]
    
    def edge(p,t):
        """Trim along the face opening; the far flap slips behind the cheek."""
        x,y=wrap(p,t,.5)[:2]; s=1 if p[0]>CX else -1; n=max(0,s*yaw(t)/32); w=max(0,min(1,(p[1]-395)/88))
        return x-s*30*k*n*w,y-96*k*n*w
    RIM=A_(lambda t:[edge(p,t) for p in rim],.5); RIMHI=K([(t,[(a-.5,b-3) for a,b in v]) for t,v in RIM.keys],ease=False)
    def placed(node,x,y,rise,bump,sx=None):
        """Rigid feature riding the surface, pushed outward by bump."""
        o=(X(x),Y(y))
        def at(t): a=wrap((x,y),t,rise); return a[0]+bump*k*math.sin(math.radians(yaw(t))),a[1]
        return G(node,a=o,p=A_(at,.2),s=A_(sx,.6) if sx else (100,100))
    def eye(x,rx,side):
        def sq(t):
            f0=math.degrees(math.asin((x-CX)/half_width(326))); return 100*math.cos(math.radians(f0+yaw(t)))/math.cos(math.radians(f0)),100
        return placed(G(A.eye(S,0,0,rx*k,side),p=(X(x),Y(326))),x,326,1,0,sq)
    def goggle(x,y,rx,ry,r,side):
        def sq(t): n=side*yaw(t)/32; return (100-34*max(0,n)+2*max(0,-n),100-3*max(0,n))
        node=G(B.gog(S,x,y,rx,ry,r),a=(X(x),Y(y)),r=A_(lambda t:-side*20*max(0,side*yaw(t)/32),.5))
        return placed(node,x,y,.8,48,sq)
    def band(side):
        """Strap is laid out by angle so its hidden end comes into view on the near side."""
        st_=[(62,150,206),(90,184,242),(125,214,268)]
        def at(t):
            q_=lambda a,y:(X(CX+half_width(y)*math.sin(math.radians(max(-90,min(90,side*a+yaw(t)))))),Y(y+.6*pitch(t)*max(0,math.cos(math.radians(side*a+yaw(t))))))
            return [q_(a,u) for a,u,_ in st_]+[q_(a,d) for a,_,d in st_[::-1]]
        return S.paint(A_(at),"vest")
    bridge=A_(lambda t:[(lambda a:(a[0]+48*k*math.sin(math.radians(yaw(t))),a[1],1))(wrap(p,t,.8)) for p in [(344,98),(436,98),(436,127),(344,127)]])
    def clip(side):
        def at(t):
            def c(a,y): f=math.radians(max(-90,min(90,side*a+yaw(t)))); return X(CX+half_width(y)*1.02*math.sin(f)),Y(y+.8*pitch(t)*math.cos(f)),1
            return [c(58,144),c(69,150),c(69,200),c(58,194)]
        return S.paint(A_(at),"brass",w=S.w*.8)
    return G(D(E(384,460,184,50),P["feather"][1]),S.paint(H(shell),"leather",sh=[H(dark)]),line([(368,27),(392,55),(404,95)],L2[1],3,0),line([(404,128),(410,192)],L2[1],3),line([(135,215),(240,180),(405,172),(540,178),(596,205)],L2[1],2.4),
        band(-1),band(1),cup(-65,12),cup(78,4),S.paint(face(opening),"feather"),D(face(mask),P["white"][0]),D(face(chin),P["white"][1],o=75),
        eye(319,47,-1),eye(490,42,1),
        double_stroke(RIM,S.line,17.2,L2[0],12),D(RIMHI,None,L2[2],2.4,o=90,closed=False),placed(B.beak_part(S,A.talk),410,400,1.7,44,lambda t:(100-8*abs(yaw(t))/32,100)),
        clip(-1),clip(1),
        S.paint(bridge,"brass"),goggle(268,120,82,74,-10,-1),goggle(510,122,80,73,14,1))
def look_around():
    def ease(a,b,t): x=max(0,min(1,(t-a)/(b-a))); return x*x*x*(x*(6*x-15)+10)
    path=lambda t:ease(14,44,t)-2*ease(64,106,t)+ease(124,152,t)
    up=lambda t:ease(126,150,t)-ease(156,178,t)
    dip=lambda t:math.sin(math.pi*ease(64,106,t))
    yaw=lambda t:(23 if path(t)>0 else 33)*path(t); pitch=lambda t:9*dip(t)-24*up(t)
    lead=lambda t:ease(6,18,t)-ease(40,58,t)*.45-ease(56,70,t)*1.55-ease(84,104,t)*0+ease(100,116,t)*.45+ease(118,132,t)*.55
    A=Act(lid=blinks(82,170),gaze=lambda t:(5*lead(t),-5*(ease(120,134,t)-ease(156,172,t))),headp=lambda t:(3.5*path(t),2.5*dip(t)-3*up(t)),headr=lambda t:2.2*path(t),
        rootr=lambda t:.9*path(t-3),talk=lambda t:.35*up(t))
    return perform(A,turned_head(A,yaw,pitch))
# --- ice and snow ---------------------------------------------------------------
P["plane"]=("#d8443a","#98261f","#ff8a70")
DEEP,MID="#1d3d59","#5aa5d8"
I=Style(4.2,line=DEEP,pal=dict(ice=("#b5e0f7","#74b7e0","#f2fbff"),snow=("#eef6fd","#b3d2ea","#ffffff"),block=("#9bd3f2","#5fa8d6","#d9f2ff")))
COLD=("#b9ddf3","#83b7dc","#ffffff")
def gate(on):
    """Opacity that switches between 0 and 100 without fading."""
    ks=[(0,100 if on(0) else 0)]
    for t in range(1,T+1):
        v=100 if on(t) else 0
        if v!=ks[-1][1] or t==T: ks.append((t,v))
    return K(ks,hold=True)
@contextmanager
def drawn_with(**parts):
    """Replace parts of the traced front-facing drawing while a sticker is drawn."""
    saved={n:getattr(B,n) for n in parts}
    for n,v in parts.items(): setattr(B,n,v)
    try: yield
    finally:
        for n,v in saved.items(): setattr(B,n,v)
def cold_head(A,white=COLD):
    """Head with a blue face, without changing the palette of the body."""
    old=P["white"]; P["white"]=white
    try: return B.head(S,A)
    finally: P["white"]=old
class Live(dict):
    """Node that keeps its animation inside a frozen drawing."""
def freeze(n,at):
    """Copy of a drawing that holds the pose it has at the given frame."""
    if isinstance(n,Live): return n
    if isinstance(n,list): return [freeze(x,at) for x in n]
    if not isinstance(n,dict): return n
    if n.get("a")==1:
        k=min(n["k"],key=lambda k:abs(k["t"]-at))["s"]
        return dict(a=0,k=k[0] if len(k)==1 else k)
    return {k:freeze(v,at) for k,v in n.items()}
# --- effects ---------------------------------------------------------------------
def tremble(amp,ph=0,per=12):
    """Shiver that stays slow enough to read as a motion at 25 and 30 fps."""
    return lambda t:amp(t)*math.sin(TAU*(t/per-ph))
def shiver_marks(x,y,amp,n=2):
    """Curved lines next to the body that show up while it shivers."""
    one=lambda i:D([(x+15*i,y-30+6*i),(x+8+15*i,y),(x+15*i,y+30-6*i)],None,MID,6.5,closed=False)
    return G(*[G(one(i),o=A_(lambda t,i=i:100*sst(.35,.8,amp(t-4*i)),4)) for i in range(n)],p=A_(lambda t:(2.5*tremble(amp,.5)(t),0),.5))
def flying(node,t0,life,p0,p1,drop=0,spin=0,grow=.15,fade=.75):
    """Node that travels from p0 to p1 and appears and vanishes by scaling. It may cross the loop seam."""
    u=lambda t:min(1,((t-t0)%T)/life)
    size=lambda t:100*sst(0,grow,u(t))*(1-sst(fade,1,u(t)))
    return G(node,p=A_(lambda t:(p0[0]+(p1[0]-p0[0])*u(t),p0[1]+(p1[1]-p0[1])*u(t)+drop*u(t)*(u(t)-1)*4),.8),r=A_(lambda t:spin*u(t),1) if spin else 0,
        s=A_(lambda t:(size(t),)*2,3),o=gate(lambda t:0<(t-t0)%T<life))
def flake(r): return D(el(0,0,r),"#d3eafa",MID,max(2.4,r*.42))
def cloud(r):
    pts=[(-1,.15),(-.75,-.38),(-.25,-.6),(.3,-.72),(.75,-.35),(1,.1),(.7,.5),(.15,.55),(-.4,.6),(-.8,.5)]
    return G(D([(x*r,y*r) for x,y in pts],"#f3faff",MID,3.4),D([(-.35*r,.2*r),(0,.32*r),(.3*r,.12*r)],None,"#a9d1ec",2.6,closed=False))
def icicle(w,ln,line=3):
    """Icicle that hangs down from the origin."""
    return I.paint([(-w,-2),(w,-2),(w*.62,ln*.45),(0,ln,1),(-w*.6,ln*.5)],"ice",sh=[[(w*.2,0),(w,-2),(w*.62,ln*.45),(0,ln,1),(w*.2,ln*.5)]],hi=[[(-w*.6,3),(-w*.25,3),(-w*.2,ln*.45),(-w*.42,ln*.4)]],w=line)
def snow_cap(h):
    """Snow on top of the helmet; h is its thickness over time."""
    top=[(-96,70,0),(-88,46,.45),(-52,30,.85),(-8,24,1),(38,29,.9),(72,45,.5),(84,66,0)]; low=[(62,58),(42,66),(18,54),(-6,60),(-32,53),(-56,64),(-76,62)]
    edge=lambda t,dy:[(x*(1+.04*f*h(t)/20),y-f*h(t)+dy) for x,y,f in top]
    return I.paint(A_(lambda t:edge(t,0)+low,.5),"snow",sh=[A_(lambda t:[(84,66),(72,48-.4*h(t)),(52,46-.4*h(t)),(20,44),(-40,44),(-90,60),(-96,70)]+low[::-1],.5)],w=4)
def frost(x,y,rx,ry,r):
    """Crust of frost in the lower part of a goggle lens on the forehead."""
    return G(D([(-rx,-2),(-rx*.5,3),(-rx*.2,-5),(rx*.2,4),(rx*.55,-4),(rx,0),(rx*.72,ry*.72),(0,ry),(-rx*.72,ry*.72)],"#e4f4fd",o=92),p=(x,y),r=r)
def frosty_goggles(): return G(frost(X(268),Y(117),26,21,-10),frost(X(510),Y(119),25,21,14))
# --- flash-frozen in a block of ice -------------------------------------------
def frozen():
    strain=lambda t:sst(84,92,t)-sst(126,134,t); glum=lambda t:sst(136,146,t)-sst(168,178,t)
    class Frozen(Act):
        def eye(s,*a): return Live(Act.eye(s,*a))
    A=Frozen(size=.78,root=lambda t:(13,-27),rootr=lambda t:-4,left=(lambda t:116,),right=(lambda t:-96,),talk=lambda t:1.7,headr=lambda t:6,footr=lambda t:14,browo=lambda t:1,brow=lambda t:14,
        gaze=track((0,(0,0)),(10,(0,0)),(15,(-7,0)),(36,(-7,0)),(42,(7,0)),(62,(7,0)),(68,(0,-8)),(82,(0,-8)),(90,(0,0)),(180,(0,0))),
        lid=lambda t:max(strain(t),.42*glum(t),blinks(39,158)(t)))
    inside=freeze(perform(A),75)
    front=[(-186,112),(-168,92),(-60,96),(60,90),(150,94),(168,114),(164,250),(170,440),(152,468),(0,472),(-170,470),(-190,448),(-182,270)]
    front=[(*p,1) for p in front]
    top=[(-168,92,1),(-118,56,1),(186,52,1),(206,66,1),(168,114,1),(150,94,1)]; side=[(168,114,1),(206,66,1),(212,250,1),(208,398,1),(170,440,1),(164,250,1)]
    cap=[(-176,94),(-150,66),(-112,42),(-40,36),(60,38),(150,34),(200,44),(218,66),(204,88),(186,82),(172,106),(150,132),(134,108),(96,100),(70,122),(48,102),(-20,100),(-62,112),(-84,148),(-104,108),(-140,102),(-166,114)]
    lump=[(172,106),(150,132),(134,108),(96,100),(70,122),(48,102),(-20,100),(-62,112),(-84,148),(-104,108),(-140,102),(-166,114),(-176,94),(-120,90),(40,86),(160,86),(204,88),(186,84)]
    sheen=lambda x,w,o:D([(x+110,118,1),(x+110+w,118,1),(x-60+w,452,1),(x-60,452,1)],"#ffffff",o=o)
    shake=tremble(strain,0)
    chips=[flying(G(I.paint([(-7,-5,1),(5,-8,1),(8,4,1),(-3,8,1)],"ice",w=2.6)),t0,34,p0,p1,drop=34,spin=s) for t0,p0,p1,s in [(92,(-182,230),(-226,330),-200),(100,(204,190),(232,300),220),(110,(-186,330),(-228,420),-160),(114,(206,310),(234,410),180)]]
    block=G(D(front,I.pal["block"][0]),D([(-150,130),(-40,112),(120,130),(140,300),(110,440),(-120,446),(-160,300)],"#b9e3f8"),D(side,I.pal["block"][1],DEEP,4.2),D(top,I.pal["block"][2],DEEP,4.2),
        inside,D(front,"#6fbdea",o=13),sheen(-116,26,34),sheen(66,26,30),
        D([(-172,366,1),(-142,380,1),(-150,410,1),(-120,426,1)],None,"#ffffff",4,o=90,closed=False),D([(-142,380,1),(-118,366,1)],None,"#ffffff",3.4,o=90,closed=False),D([(152,390,1),(124,404,1),(128,434,1)],None,"#ffffff",4,o=90,closed=False),
        D([(p[0]+(8 if p[0]<0 else -8),p[1]+(8 if p[1]<250 else -8),1) for p in front],None,"#e6f7ff",4,o=85),D(front,None,DEEP,5),I.paint(cap,"snow",sh=[lump]),
        a=(0,470),p=A_(lambda t:(3.2*shake(t),472-3*abs(shake(t))),.4),r=A_(lambda t:1.3*tremble(strain,.2)(t),.1))
    return G(block,*chips)
# --- the icicle on the beak ends in a sneeze ----------------------------------
def sneezing():
    """The sneeze starts at frame `go` and Skipper stays bent forward until frame `end`."""
    go,end,back=85,124,142; off=go+4; tense=go-35
    inhale=lambda t:sst(go-27,go-1,t)-sst(go,go+5,t); blow=lambda t:sst(go,go+5,t)-sst(end,back,t); calm=lambda t:1-sst(tense,tense+12,t)+sst(back,back+20,t)
    full=52; new=140
    hang=lambda t:0 if off<=t<new else sst(new,new+22,t)*(.18+.82*sst(-34,full,t-180)) if t>=new else .18+.82*sst(-34,full,t)
    amp=lambda t:.8*calm(t)
    def hug(side):
        def at(t):
            rub=4*osc(30,0 if side<0 else .5)(t)*calm(t); e=blow(t); a=(-130,322,6,322 if side<0 else 300,262); b=(-146,300,-168,338,40)
            q_=tuple(x+(y-x)*e for x,y in zip(a,b)); return q_[0],q_[1]-5*inhale(t),q_[2]+rub,q_[3]+rub-8*inhale(t),q_[4]
        return at
    A=Act(left=hug(-1),right=hug(1),root=lambda t:(tremble(amp)(t)*1.8,0),headp=lambda t:(tremble(amp,.3)(t)*1.8,2-9*inhale(t)+20*blow(t)),headr=lambda t:tremble(amp,.2)(t)-5*inhale(t)+4*blow(t),
        pitch=lambda t:-4.5*inhale(t)+5.5*blow(t),squash=lambda t:5*inhale(t)-7*blow(t)+.8*osc(90)(t)*calm(t),talk=lambda t:1.0*inhale(t)+1.25*blow(t)+.22*calm(t)*(.5+.5*osc(12)(t)),
        lid=lambda t:max(.75*inhale(t),blow(t),.35*(sst(back-2,back+6,t)-sst(160,176,t)),blinks(156)(t)),slant=lambda t:-2.5*(inhale(t)+calm(t))+4*blow(t),brow=lambda t:20,browo=lambda t:1)
    cross=lambda t:sst(6,20,t)-sst(tense-2,tense+12,t)
    class Crossed(Act):
        def eye(s,S,x,y,rx,side):
            own=s.gaze; s.gaze=lambda t:(-side*7*cross(t),9*cross(t)); n=Act.eye(s,S,x,y,rx,side); s.gaze=own; return n
    A=Crossed(**A.__dict__)
    hanging=lambda x,y,w,ln,f:G(icicle(w,ln),p=(x,y),s=A_(lambda t:(100*min(1,f(t)*1.6),100*f(t)),1.5),o=gate(lambda t:f(t)>.01))
    rim=lambda t:0 if off<=t<back else sst(back,back+38,t) if back<=t<T else 1
    head=G(cold_head(A),frosty_goggles(),G(hanging(10,209,10,72,hang),p=A_(lambda t:(A.yaw(t)*5,5*A.pitch(t)+9*A.talk(t)),.4)),
        *[hanging(x,y,w,ln,rim) for x,y,w,ln in [(-68,103,6,19),(-50,108,7,24),(52,107,7,24),(68,103,5.5,18),(-116,246,7,26),(102,244,7,28)]])
    k=perform(A,head)
    bits=[flying(icicle(w,ln),off-1,life,p0,p1,drop=d,spin=s,grow=.01,fade=.82) for w,ln,life,p0,p1,d,s in [(10,72,58,(10,262),(26,452),26,160),(7,32,58,(-58,166),(-206,330),60,-260),(7,30,58,(60,166),(208,320),64,250),(7,26,52,(-118,294),(-214,424),40,-200),(7,28,52,(108,290),(206,432),40,210)]]
    puffs=[flying(cloud(r),off-1+d,52,(x*.4,306),(x,y),drop=0,grow=.35,fade=.45) for r,x,y,d in [(39,-176,300,0),(39,178,296,0),(46.8,-96,352,2),(46.8,102,354,2)]]
    marks=lambda t:calm(t)
    return G(k,*puffs,*bits,shiver_marks(184,318,marks),G(shiver_marks(184,318,marks),s=(-100,100)),a=(0,480),p=(0,484),s=(97,97))
# --- open cockpit in a blizzard -----------------------------------------------
def blizzard():
    wipe=lambda t:sst(46,82,t); lift=lambda t:sst(24,44,t)-sst(84,104,t)
    def arm_(t):
        x=-72+150*wipe(t); b=(-132+22*wipe(t),238,x-34,186+7*osc(18)(t)*lift(t),236)
        e=lift(t); q_=tuple(u+(v-u)*e for u,v in zip(REST,b)); return q_
    buffet=tremble(lambda t:1,0,20)
    A=Act(size=.8,root=lambda t:(0,-66),squash=lambda t:0,left=arm_,over=(-1,),headp=lambda t:(tremble(lambda t:1.6,.2)(t),4),headr=lambda t:3+1.5*osc(60)(t)+3*lift(t),lid=lambda t:max(.15,blinks(92,112)(t)),brow=lambda t:20,
        gaze=track((0,(0,0)),(90,(0,0)),(98,(-6,2)),(110,(-6,2)),(118,(6,2)),(180,(0,0))),talk=lambda t:.3+.35*(.5+.5*osc(12)(t)),slant=lambda t:-3)
    head=cold_head(A); head["it"].pop(0); beak=head["it"].pop(1)
    def lens(x,rx,at):
        """Glass over the eye; the wing sweeps the frost off it."""
        ry=35; cut=lambda t:-1+2*sst(at,at+14,t)
        def crust(t):
            c=cut(t) if t<132 else -1; us=[c+(1-c)*i/5 for i in range(6)]; h=lambda u:math.sqrt(max(0,1-u*u))
            return [(rx*u,-ry*h(u)) for u in us]+[(rx*u,ry*h(u)) for u in us[::-1]]
        ice=G(D(A_(crust,.5),"#dff1fc"),G(D([(-20,6,1),(-2,-18,1)],None,"#ffffff",5,closed=False),D([(-6,14,1),(14,-12,1)],None,"#ffffff",4,closed=False),D([(-16,20,1),(6,20,1)],None,"#a5cfeb",3,closed=False),o=A_(lambda t:100*(1-sst(at-1,at+3,t)+sst(140,158,t)),3)),
            o=A_(lambda t:100 if t<at+15 else 100*sst(128,158,t),2))
        rim=D(el(0,0,rx,ry),None,S.line,15); rim["it"].insert(1,st(P["brass"][0],8))
        return G(D(el(0,0,rx,ry),"#8fd0f3",o=26),ice,rim,D([(-rx*.9,-ry*.4),(-rx*.5,-ry*.86),(0,-ry)],None,P["brass"][2],3,closed=False),p=(x,165))
    strap=G(S.paint([(-68,150,1),(-112,142,1),(-116,166,1),(-70,178,1)],"vest"),S.paint([(78,150,1),(99,144,1),(100,168,1),(78,178,1)],"vest"))
    cap=snow_cap(lambda t:15)
    head=G(head,strap,lens(-33,38,50),lens(45,35,64),beak,cap)
    k=perform(A,head)
    back,bf=fringed(0,0,150,30,52,20,.45,5)
    flow=G(S.paint(back,"scarf"),*[D(f,None,P["scarf"][1],2.6,closed=False) for f in bf],p=(-50,262),r=A_(lambda t:78+7*osc(36)(t),.5))
    wing=[(70,352),(150,346),(226,340),(244,350),(240,366),(224,374),(150,384),(70,392)]
    def half(m):
        w=G(S.paint(wing,"plane",sh=[[(70,374),(150,368),(240,358),(240,366),(224,374),(150,384),(70,392)]]),*[G(icicle(w_,l),p=(x,y)) for x,y,w_,l in [(112,386,8,34),(136,384,6,22),(164,380,8.5,42),(190,377,6,24),(214,373,7,32)]],
            I.paint([(92,352),(120,338),(170,330),(220,328),(240,338),(236,350),(214,345),(192,354),(170,347),(142,357),(120,350)],"snow",w=3.6))
        return G(w,s=(100*m,100))
    cowl=[(-112,322),(-70,304),(0,298),(70,304),(112,322),(116,378),(90,440),(40,470),(0,474),(-40,470),(-90,440),(-116,378)]
    engine=G(S.paint(cowl,"plane",sh=[[(112,322),(116,378),(90,440),(40,470),(0,474),(-40,470),(-90,440),(-40,452),(30,448),(76,410),(96,350)]],hi=[[(-98,336),(-84,328),(-92,376),(-102,372)]]),
        S.paint(el(0,392,58),"lens",w=4.2),*[G(D(rc(0,-38,13,28,5),P["lens"][2],S.line,3),p=(0,392),r=45*i) for i in range(8)],
        S.paint([(-118,322),(-74,300),(0,293),(74,300),(118,322),(104,332),(60,318),(0,312),(-60,318),(-104,332)],"vest"))
    blade=[(-6,-6),(-13,-44),(-11,-84),(0,-92),(11,-82),(11,-44),(6,-6)]
    prop=G(*[G(S.paint(blade,"fur",w=3.6),D([(-10,-70),(10,-70)],None,P["plane"][0],7,closed=False),r=a) for a in (0,180)],p=(0,392),r=K([(0,0),(180,360*5)],ease=False))
    plane=G(half(1),half(-1),engine,prop,S.paint(el(0,392,15),"brass"),G(icicle(7,30),p=(-72,452)),G(icicle(6,24),p=(70,455)))
    craft=G(flow,k,plane,a=(0,390),s=(96,96),p=A_(lambda t:(1.4*buffet(t),392+7*osc(90)(t)+1.5*osc(30,.2)(t)),.5),r=A_(lambda t:2.6*osc(180,.1)(t)+.5*osc(30)(t),.1))
    def streak(ln,w): g=D([(0,0),(ln*.8,-ln*.35)],None,MID,w+3.4,closed=False); g["it"].insert(1,st("#d3eafa",w)); return g
    snow=lambda rows:[flying(streak(ln,w) if ln else flake(w),(t0+60*n)%T,life,(x,y),(x-310*m,y+150*m),grow=.12,fade=.85) for t0,life,x,y,m,ln,w in rows for n in range(3)]
    return G(*snow([(0,40,222,64,.75,40,6),(24,44,60,50,.65,0,9),(40,40,212,170,.5,34,6),(12,44,140,44,.7,36,6),(50,44,-30,60,.55,0,8),(34,42,224,250,.5,36,6)]),craft,*snow([(12,36,226,190,.95,0,11),(30,34,150,70,1.1,44,7),(48,36,222,290,.95,40,7),(6,38,-70,130,.45,0,10),(36,34,40,300,.8,0,9),(20,38,228,120,.8,0,9),(54,36,20,40,.7,38,6)]))
# --- standing still until he is a snowman -------------------------------------
def snowman():
    pile=lambda t:8+40*sst(-10,118,t)-40*sst(124,134,t); shake=lambda t:sst(118,124,t)-sst(140,152,t); up=lambda t:sst(56,66,t)-sst(98,108,t)
    amp=lambda t:.3*(1-shake(t))
    A=Act(feet_front=True,footr=tremble(lambda t:4*amp(t)+3*shake(t)),headp=lambda t:(tremble(amp,.2)(t)*3+5*tremble(shake,.1)(t),2),headr=lambda t:tremble(amp)(t)*1.5+5*tremble(shake)(t)-3*up(t),root=lambda t:(tremble(amp,.4)(t)*2,0),
        lid=lambda t:max(.46*(1-up(t))*(1-shake(t)),shake(t),blinks(30,48,164)(t)),gaze=lambda t:(0,-8*up(t)),slant=lambda t:0,pitch=lambda t:-2*up(t),squash=lambda t:.8*osc(90)(t)+2*shake(t))
    def ball(S,l,r,feet):
        tail,folds=fringed(X(462),Y(598),80,32,44,6,.1,5); scarf=q([(262,478),(390,505),(538,474),(526,560),(474,606),(396,614),(328,594),(286,545)])
        wing=lambda: G(S.paint([(-20,10),(-16,-20),(8,-52),(22,-50),(26,-22),(16,12)],"feather",hi=[[(-4,-14),(8,-36),(12,-34),(2,-12)]]),D([(16,-46),(14,-26)],None,P["feather"][2],2.2,closed=False))
        flap=lambda: G(wing(),p=(106,300),r=A_(lambda t:62+tremble(amp,.3)(t)*8+16*tremble(shake,.2)(t),.6))
        mid=[(0,232),(64,240),(104,268),(112,304),(92,340),(0,356),(-92,340),(-112,304),(-104,268),(-64,240)]; low=[(0,304),(84,310),(136,338),(150,382),(128,436),(76,464),(0,470),(-76,464),(-128,436),(-150,382),(-136,338),(-84,310)]
        coal=lambda x,y,r:S.paint(el(x,y,r,r*.95),"feather",hi=[el(x-r*.3,y-r*.35,r*.3)],w=3)
        return G(flap(),G(flap(),s=(-100,100)),I.paint(low,"snow",sh=[[(136,338),(150,382),(128,436),(76,464),(0,470),(-76,464),(-128,436),(-60,446),(30,442),(96,410),(122,364)]],hi=[],w=4.6),I.paint(mid,"snow",sh=[[(104,268),(112,304),(92,340),(0,356),(-92,340),(-40,336),(40,328),(88,300)]],w=4.6),
            D([(-96,300),(-92,284),(-80,268)],None,"#ffffff",6,closed=False),
            D([(-130,380),(-126,360),(-112,344)],None,"#ffffff",7,closed=False),D([(-70,400),(-56,406),(-42,402)],None,I.pal["snow"][1],4,closed=False),D([(64,350),(78,356),(92,350)],None,I.pal["snow"][1],4,closed=False),D([(-84,352),(-74,356)],None,I.pal["snow"][1],4,closed=False),
            coal(-10,312,10),coal(-8,342,10),coal(-6,392,10),
            S.paint(scarf,"scarf",sh=[q([(286,545),(328,594),(396,614),(474,606),(526,560),(470,584),(396,592),(332,574)])]),S.crease([(276,520),(340,556),(400,564),(470,546),(530,506)],2.6,"scarf"),S.paint(tail,"scarf"),*[D(f,None,P["scarf"][1],2.4,closed=False) for f in folds])
    with drawn_with(body=ball): k=perform(A,G(cold_head(A),frosty_goggles(),snow_cap(pile)))
    clumps=[flying(I.paint([(-r,2),(-r*.6,-r*.7),(r*.2,-r*.9),(r,-r*.2),(r*.7,r*.6),(-r*.3,r*.7)],"snow",w=3.2),t0,36,(x,70),(x1,y1),drop=44,spin=s,grow=.1,fade=.8) for r,t0,x,x1,y1,s in [(19,123,-60,-196,300,-160),(17,125,60,192,280,170),(13,129,-40,-150,200,-90),(13,131,50,170,180,100),(10,127,0,-210,170,-90),(10,130,20,214,130,90)]]
    fall=[flying(flake(r),t0,150,(x,24),(x+d,y),grow=.08,fade=.9) for r,t0,x,d,y in [(10,0,-190,24,430),(8,40,-150,-40,400),(11,80,196,-24,440),(9,120,150,50,390),(10,150,-216,20,420),(8,20,214,-16,400)]]
    return G(*fall,k,*clumps,a=(0,480),p=(0,486),s=(94,94))
# --- goggles on -------------------------------------------------------------------
def lerp(a,b,e): return tuple(x+(y-x)*e for x,y in zip(a,b))
def reach(a,b,e,via=(-118,258,-240,252,100)):
    """Moves an arm between two poses on an arc that keeps the forearm extended."""
    return tuple((1-e)**2*x+2*e*(1-e)*v+e*e*y for x,v,y in zip(a,via,b))
def between(a,b,c,d): return lambda t:sst(a,b,t)-sst(c,d,t)
def bump(a,b): return lambda t:math.sin(math.pi*max(0,min(1,(t-a)/(b-a))))
def curve(pts,n=6):
    """Points along the smooth outline that bez() draws through pts."""
    b=bez(pts); v,i,o=b["v"],b["i"],b["o"]; out=[]
    for j in range(len(v)):
        m=(j+1)%len(v); p0,p3=v[j],v[m]; p1=[p0[0]+o[j][0],p0[1]+o[j][1]]; p2=[p3[0]+i[m][0],p3[1]+i[m][1]]
        for s in range(n):
            u=s/n; w=((1-u)**3,3*u*(1-u)**2,3*u*u*(1-u),u**3)
            out.append(tuple(sum(c*p[k] for c,p in zip(w,(p0,p1,p2,p3))) for k in (0,1)))
    return out
def band(shape,d0,d1,ang=-62):
    """Corners of a diagonal light band that stays inside a convex shape; d runs from -1 to 1 across it."""
    a=math.radians(ang); ux,uy=math.cos(a),math.sin(a); nx,ny=-uy,ux
    ds=[x*nx+y*ny for x,y in shape]; lo,hi=min(ds),max(ds)
    def chord(d):
        d=lo+(hi-lo)*(max(-.999,min(.999,d))+1)/2; hits=[]
        for (x0,y0),(x1,y1) in zip(shape,shape[1:]+shape[:1]):
            a0,a1=x0*nx+y0*ny-d,x1*nx+y1*ny-d
            if a0*a1<=0 and a0!=a1: u=a0/(a0-a1); hits.append((x0+(x1-x0)*u,y0+(y1-y0)*u))
        hits.sort(key=lambda p:p[0]*ux+p[1]*uy); return hits[0],hits[-1]
    (a0,b0),(a1,b1)=chord(d0),chord(d1); return [(*p,1) for p in (a0,b0,b1,a1)]
def shine(shape,t0):
    """Bright band that crosses a lens once."""
    inner=[(x*.94,y*.94) for x,y in shape]
    def at(t): c=-1.5+3*max(0,min(1,(t-t0)/26)); return band(inner,c-.28,c+.28)
    return G(D(A_(at,.4),"#ffffff"),o=K([(0,0),(t0,90),(t0+26,0),(180,0)],hold=True))
def star(x,y,r,t0,ln=34):
    """Four-pointed glint that pops, turns and vanishes."""
    c=r*.17; pts=[(0,-r,1),(c,-c,1),(r,0,1),(c,c,1),(0,r,1),(-c,c,1),(-r,0,1),(-c,-c,1)]
    e=bump(t0,t0+ln)
    return G(D(pts,"#ffffff",S.line,2.4),p=(x,y),s=A_(lambda t:(100*e(t),100*e(t)),2),r=A_(lambda t:-25+70*sst(t0,t0+ln,t),1))
def cool():
    """Skipper's own goggles: a wing pulls them down, they snap into place and catch the light."""
    down=lambda t:sst(40,50,t)-sst(138,152,t); land=lambda t:bump(48,60)(t); on=between(48,58,132,142)
    bounce=lambda t:4*math.sin(TAU*(t-50)/12)*math.exp(-(t-50)/8) if t>=50 else 0
    lift=lambda t:-5*bump(30,42)(t)
    HIP=(-164,312,-122,352,-58); UP=(-158,206,-124,132,205); EYES=(-164,250,-116,200,208); grab=between(12,32,62,82); again=between(112,134,154,174)
    def pull(t):
        e=max(grab(t),again(t)); d=down(t); hold=lerp(UP,EYES,d); rest=lerp(REST,HIP,between(56,80,112,130)(t)); a=reach(rest,hold,e)
        return a[0],a[1],a[2],a[3]+lift(t)*e,a[4]
    shift=lambda t:lift(t)+bounce(t)
    def lens(up,low,rx,ry,sweep):
        """Lens that moves from its forehead spot to the eye; both are (x, y, tilt, scale). A leather cushion seals it to the face."""
        rim=curve([(rx*.77*Z*math.cos(TAU*i/10),-3+ry*.68*Z*math.sin(TAU*i/10)) for i in range(10)])
        cushion=G(S.paint(el(0,1,rx*Z+4.5,ry*Z+4.5),"vest"),s=A_(lambda t:(86+14*down(t),)*2,1))
        return G(cushion,B.gog(S,390,-24/Z,rx,ry,0),shine(rim,sweep),p=A_(lambda t:(X(lerp(up,low,down(t))[0]),Y(lerp(up,low,down(t))[1])+shift(t)),.2),
            r=A_(lambda t:lerp(up,low,down(t))[2],.3),s=A_(lambda t:(lerp(up,low,down(t))[3]+6*bump(36,50)(t)+4*land(t),lerp(up,low,down(t))[3]+6*bump(36,50)(t)-7*land(t)),.5))
    def moving(up,low,role,w,inner=(0,1,2,3)):
        """Part between two outlines; only its inner corners follow the lenses, so the strap stretches."""
        return S.paint(A_(lambda t:[(X(x),Y(y)+(shift(t) if i in inner else 0),1) for i,(x,y) in enumerate(lerp(a,b,down(t)) for a,b in zip(up,low))],.3),role,w=w)
    g=G(moving([(172,150),(116,188),(118,246),(182,206)],[(228,284),(119,236),(114,290),(222,338)],"vest",S.w,(0,3)),moving([(592,150),(611,180),(614,232),(588,202)],[(570,284),(610,242),(615,294),(574,336)],"vest",S.w,(0,3)),
        moving([(164,146),(188,140),(198,192),(172,200)],[(188,262),(212,272),(206,338),(182,324)],"brass",S.w*.8),moving([(580,146),(602,146),(606,196),(586,192)],[(586,270),(602,258),(606,322),(590,334)],"brass",S.w*.8),
        moving([(330,97),(448,97),(448,127),(330,127)],[(360,284),(438,284),(438,312),(360,312)],"brass",S.w),
        lens((268,120,-10,100),(297,314,-3,109),82,74,64),lens((510,122,14,100),(501,314,4,108),80,73,70))
    top=G(g,star(X(556),Y(326)-27,40,74,40),star(X(232),Y(326)+24,17,88,28))
    A=Act(left=pull,right=lambda t:lerp(REST,HIP,between(54,78,142,166)(t)),over=(-1,),gaze=lambda t:(-1*grab(t),-5*grab(t)*(1-down(t))-4*again(t)),slant=lambda t:4*max(sst(8,24,t)-sst(150,172,t),0),
        lid=lambda t:max(.3*(sst(8,24,t)-sst(150,172,t)),blinks(168)(t)),headr=lambda t:-5*grab(t)*(1-down(t))+7*on(t)+1.5*on(t)*osc(60)(t),headp=lambda t:(0,7*land(t)-3*on(t)),
        pitch=lambda t:1.5*land(t),rootr=lambda t:-2.5*on(t),squash=lambda t:1.4*osc(90)(t)-5*land(t)+1.5*on(t))
    h=B.head(S,A); _,trim,beak=h["it"][:3]; corner=(X(410),Y(402))
    beak=G(beak,a=corner,p=corner,r=A_(lambda t:-9*on(t),.2))
    return perform(A,dict(h,it=[beak,top,trim]+h["it"][3:]))
# --- thanks ---------------------------------------------------------------------
def on_top(root,*nodes): root["it"][:0]=nodes[::-1]; return root
class Grateful(Act):
    """Adds blushing cheeks and large moist pupils to the pose."""
    blush=plead=staticmethod(zero)
    def eye(s,S,x,y,rx,side):
        f=rx/20
        cheek=D(el(side*9*f,30,12*f,6.5),"#f08a6c",o=80)
        shine=G(D(el(-4*f,-7,6*f,7.5),"#ffffff"),D(el(5*f,9,3.2*f,3.6),"#ffffff"),D(el(-5*f,11,1.8*f,2),"#ffffff"))
        def at(t): gx,gy=s.gaze(t); return gx*min(1,f),gy
        wide=lambda t:s.plead(t) if s.lid(t)<.2 else 0
        return G(G(cheek,o=F(lambda t:100*s.blush(t),5)),super().eye(S,0,0,rx,side),
            G(D(el(0,0,rx*.8,45*k),"#0b0a0c"),D(el(0,9,rx*.55,17*k),"#4a3527"),shine,p=A_(at,.2),o=A_(lambda t:100*wide(t),2)),p=(x,y))
def sparkle(x,y,size,a,b,turn=20):
    """Four-pointed glint that pops in at frame a and is gone at frame b."""
    star=[(0,-1,1),(.3,-.3),(1,0,1),(.3,.3),(0,1,1),(-.3,.3),(-1,0,1),(-.3,-.3)]
    u=lambda t:max(0,min(1,(t-a)/(b-a)))
    return G(D([(px*size,py*size,*c) for px,py,*c in star],"#ffd45e",S.line,3.2),p=(x,y),
        s=A_(lambda t:(100*math.sin(math.pi*u(t))**.6,)*2,2),r=A_(lambda t:turn*(u(t)-.5),1))
def thank_you():
    nod=lambda t:sst(56,74,t)-sst(116,136,t); dip=lambda t:nod(t)-.45*(sst(84,93,t)-sst(93,104,t))
    lift=lambda t:-7*nod(t)+1.5*osc(90)(t)
    pose=lambda t:(-118,334+lift(t)*.4,-26,334+lift(t),180)
    A=Grateful(left="pressed",right="pressed",pitch=lambda t:-.6+3.6*dip(t),headp=lambda t:(0,-2+13*dip(t)),headr=lambda t:-3.5*(1-nod(t))*osc(180,-.1)(t),
        brow=lambda t:17*(1-nod(t)),browo=lambda t:1-nod(t),plead=lambda t:1-nod(t),gaze=lambda t:(0,-2),lid=lambda t:max(sst(58,62,t)-sst(124,128,t),blinks(26)(t)),blush=lambda t:.55+.45*nod(t),
        talk=lambda t:.3*nod(t),squash=lambda t:1.2*osc(90)(t)-2.5*dip(t))
    palm=G(S.paint([(-25,10),(-28,-18),(-24,-52),(-13,-78),(-3,-88),(1,-70),(1,12)],"feather",hi=[[(-23,-6),(-16,-10),(-9,-66),(-18,-48)]]))
    hands=G(palm,mirror(palm),p=F(lambda t:(0,330+lift(t)),3),r=F(lambda t:1.5*osc(90,.2)(t)))
    arms_=[]
    for side in (-1,1):
        arm_=limb(pose,side); (arm_["it"][0] if side>0 else arm_)["it"].pop(-2); arms_.append(arm_)
    return on_top(perform(A),hands,*arms_,
        sparkle(-164,176,32,66,108),sparkle(166,148,38,74,122),sparkle(-190,258,22,82,118),sparkle(188,240,25,62,98))
# --- approval -------------------------------------------------------------------
def thumbs_up():
    """A marshalling paddle twirls from its star to a thumbs-up."""
    def overshoot(a,b,t): x=max(0,min(1,(t-a)/(b-a)))-1; return 1+1.9*x**3+.9*x*x
    turn=lambda t:math.cos(math.radians(180+540*overshoot(20,62,t)+180*sst(140,164,t)))
    on=lambda t:sst(44,62,t)-sst(138,156,t); watch=lambda t:sst(10,22,t)-sst(62,72,t); hop=lambda t:abs(math.sin(TAU*sst(84,120,t)))
    lift=lambda t:-14*(sst(8,22,t)-sst(54,62,t))-9*hop(t)
    flips=[0]+[t for t in range(1,T) if (turn(t)>0)!=(turn(t-1)>0)]+[T]
    def side(front): return K([(t,100 if (turn(t)>0)==front else 0) for t in flips],hold=True)
    I=Style(4.6,pal=dict(go=("#4f9a5b","#357443","#7cc184"))); C=P["scarf"]
    def disc(role): return G(I.paint(el(0,0,96),"brass"),I.paint(el(0,0,84),role,w=3))
    def finger(i): y=-12.25+17.5*i; x=(40,44,42,36)[i]; return G(D(rc((x-4)/2,y,x+4,18.5,8.4),C[0],S.line,3.2),D([(6,y-3.5),(x-12,y-3.5)],None,C[2],2.6,closed=False))
    sign=G(S.paint([(-36,-8),(-22,-24),(8,-26),(32,-18),(38,12),(30,42),(0,50),(-26,44),(-40,20)],"scarf",sh=[[(-40,20),(-26,44),(0,50),(30,42),(0,40),(-22,30)]],w=3.75),
        S.paint([(-31,6),(-32,-20),(-22,-42),(-22,-62),(-9,-77),(8,-70),(10,-50),(4,-32),(10,-14),(2,8)],"scarf",hi=[[(-18,-58),(-9,-69),(-5,-64),(-12,-52),(-17,-34),(-22,-28)]],w=3.75),
        D([(-32,4),(-29,-14),(-8,-18),(6,-14),(6,14),(-20,20)],C[0]),*[finger(i) for i in range(4)],p=(-2,13),s=(112,112))
    star=S.paint([(r*math.sin(math.pi*i/5),-r*math.cos(math.pi*i/5),1) for i in range(10) for r in ((56,24)[i%2],)],"brass")
    # Edge-on, only the rim is drawn, because the squeezed outlines of the faces would flicker.
    paddle=G(D(rc(0,0,12,186,5),P["brass"][1],S.line,4.6),G(G(disc("go"),sign,o=side(True)),G(disc("leather"),star,o=side(False)),
        s=A_(lambda t:(100*abs(turn(t)) if abs(turn(t))>.12 else 0,100),1.5)),p=(0,82))
    # The palm sits behind the pole while fingers and thumb close over it, and all of it sways around the grip.
    x0,grip=-222,312
    def held(*n): return G(*n,p=(0,grip))
    palm=S.paint([(-14,-19),(6,-24),(30,-20),(34,0),(30,20),(6,23),(-14,19)],"feather")
    fingers=[S.paint([(-16,-15),(4,-15),(16,-12),(18,-4),(16,1),(19,7),(15,13),(13,20),(2,24),(-14,23),(-22,16),(-20,10),(-25,4),(-21,-2),(-24,-9)],"feather"),
        *[D([(-17,y-1),(-2,y),(13,y)],None,P["feather"][2],2.2,closed=False) for y in (0,12)]]
    thumb=S.paint([(27,-10),(16,-9),(-6,-16),(-13,-23),(-7,-30),(6,-28),(24,-22)],"feather",hi=[[(-6,-25),(4,-24),(14,-20),(2,-21)]])
    held_paddle=G(held(palm),S.paint(rc(0,322,15,304,6),"fur"),paddle,held(*fingers,thumb),a=(0,grip),p=A_(lambda t:(x0,grip+lift(t))),r=A_(lambda t:-2+2.2*osc(90)(t)*on(t),.2))
    def hold(t): y=grip+lift(t); return -147,(y-2+(SH[1]+y)/2)/2,-196,y,90
    sleeve=limb(hold,-1); sleeve["it"].pop(3)
    def hip(t): return tuple(a+(b-a)*on(t) for a,b in zip(REST,(-160,306,-124,342,-62)))
    return perform(Act(size=.84,root=lambda t:(54,0),left=False,right=hip,joy=(88,130),lid=blinks(26,166),gaze=lambda t:(-5*watch(t),-3*watch(t)),yaw=lambda t:-1.8*watch(t),pitch=lambda t:-1.6*on(t),
        headr=lambda t:-4*(sst(10,22,t)-sst(60,72,t))+4*on(t),headp=lambda t:(0,6*hop(t)),talk=lambda t:.8*on(t),squash=lambda t:1.3*osc(90)(t)+2*on(t)),front=(held_paddle,sleeve))
# --- doubt ---------------------------------------------------------------------
def flip(pts): return [(744-p[0],*p[1:]) for p in pts]
def hands_on_hips():
    """Arms drawn for the pose: elbows well out, hands at the sides of the jacket."""
    sleeve=[(172,494),(108,520),(36,584),(-22,652),(-24,694),(24,732),(112,768),(134,690),(88,668),(86,644),(134,598),(190,548)]
    cuff=[(98,670),(146,678),(158,724),(148,776),(96,772),(86,720)]; hand=[(136,686),(182,684),(220,702),(238,728),(230,750),(204,760),(172,768),(136,766)]
    def arm(m): return G(S.paint(q(m(hand)),"feather",hi=[q(m([(164,694),(190,696),(200,706),(166,704)]))]),*[D(q(m(p)),None,P["feather"][2],2,closed=False) for p in ([(192,716),(224,730)],[(188,738),(214,746)])],
        S.paint(q(m(sleeve)),"leather",sh=[q(m([(-17,660),(-18,692),(26,726),(104,758),(112,728),(50,704),(10,672)]))],hi=[q(m([(52,592),(108,540),(140,524),(108,564),(70,604)]))]),S.crease(m([(86,656),(52,660),(26,650)]),2.4),
        S.paint(q(m(cuff)),"leather"),S.pipe(m([(108,680),(98,722),(108,764)]),w=2.4))
    return arm(lambda p:p),arm(flip)
class Skeptic(Act):
    """`doubt` raises the brow over one wide eye and narrows the other."""
    doubt=staticmethod(zero)
    def eye(s,S,x,y,rx,side):
        w=rx/18; up=side>0
        if up:
            own=Act(gaze=s.gaze,lid=lambda t:max(.3-.3*s.doubt(t),s.lid(t))); patch=G(D(el(0,0,rx*1.22,55*k),P["white"][0]),p=A_(lambda t:(x,y-21.16*s.doubt(t))))
            at=lambda t:(x+2*s.doubt(t),y-21-15.04*s.doubt(t)); tilt=lambda t:13-6*s.doubt(t); size=A_(lambda t:(100+7*s.doubt(t),)*2,.4)
        else:
            own=Act(gaze=s.gaze,lid=lambda t:max(.3+.3*s.doubt(t),s.lid(t)),slant=lambda t:-2.5*s.doubt(t)); patch=None
            at=lambda t:(x,y-20+6*s.doubt(t)); tilt=lambda t:-10-5*s.doubt(t); size=(100,100)
        arch=7 if up else 3
        brow=[(-side*17*w,4),(-side*7*w,-arch*.55),(side*6*w,-arch*.6),(side*17*w,3.5),(side*6*w,-arch*.6+5.5),(-side*7*w,-arch*.55+6)]
        return G(patch,G(Act.eye(own,S,0,0,rx,side),p=(x,y),s=size),G(D(brow,S.line),p=A_(at,.2),r=A_(tilt,.4)))
    def head(s):
        """The raised brow pushes up the helmet rim and tips the goggles; the beak is pulled to one side."""
        *shell,mask,beak,_,goggles=B.head(S,s)["it"][-2::-1]; mouth=(X(410),Y(395)); rise={5:2,6:12,7:9,8:1}
        def move(n,**tr): return G(*n["it"][-2::-1],**tr)
        rim=A_(lambda t:[(x,y-rise.get(i,0)*.92*s.doubt(t)) for i,(x,y) in enumerate(q([(112,486),(160,424),(184,330),(226,250),(305,204),(395,194),(490,203),(552,250),(586,328),(603,412),(642,482)]))],.3)
        shine=K([(t,[(x-.5,y-3) for x,y in v]) for t,v in rim.keys],ease=False)
        return G(*shell,G(D(el(0,0,24,56*k),P["feather"][0]),p=A_(lambda t:(X(490),Y(326)-5-21.16*s.doubt(t)))),mask,
            move(beak,a=mouth,p=A_(lambda t:(mouth[0]-4*s.doubt(t),mouth[1]),.2),r=A_(lambda t:-9*s.doubt(t),.3)),
            G(double_stroke(rim,S.line,17.2,P["leather"][0],12),D(shine,None,P["leather"][2],2.4,o=90,closed=False)),
            move(goggles,a=(0,70),p=A_(lambda t:(0,70-5*s.doubt(t)),.2),r=A_(lambda t:-6*s.doubt(t),.3)))
def skeptical():
    """An unbroken stare that creeps closer while one foot keeps tapping."""
    lean=track((0,.12),(10,.12),(112,1),(140,1),(166,.12),(180,.12)); hop=lambda t:sum(.22*math.sin(math.pi*max(0,min(1,(t-a)/12))) for a in (54,70))
    A=Skeptic(doubt=lambda t:.85+.15*lean(t)+hop(t),tap=lambda t:max(0,math.sin(TAU*t/30))**1.5 if t<150 else 0,lid=blinks(34,154),gaze=lambda t:(0,lean(t)),drawn=hands_on_hips(),
        headp=lambda t:(3*lean(t),17*lean(t)),headr=lambda t:3+5*lean(t),squash=lambda t:.8*osc(90)(t)-1.5*lean(t),rootr=lambda t:1,size=.95)
    neck=(0,Y(505))
    return perform(A,G(A.head(),a=neck,p=neck,s=A_(lambda t:(100+15*lean(t),)*2,.2)))
# --- crying ---------------------------------------------------------------------
WATER=("#7fcdf2","#4ba3d9","#e6f8ff"); INK="#1b4a6e"; FLOOR=466
SOCKET={-1:(X(319),Y(326)),1:(X(490),Y(326))}; GLASS={-1:(X(319)-8,Y(326)-4),1:(X(490)+7,Y(326)-4)}
def wet(g,w=3.4): return D(g,WATER[0],INK,w)
def on_canvas(A,x,y):
    """Follow a point of the head through the transforms that perform() applies."""
    def rot(x,y,r): c,s=math.cos(math.radians(r)),math.sin(math.radians(r)); return x*c-y*s,x*s+y*c
    def where(t):
        t%=T; n=Y(505); u,v=rot(x+3*A.yaw(t),y+3*A.pitch(t)-n,A.headr(t)); hx,hy=A.headp(t)
        u,v=u+hx,v+n+hy+2.2*osc(90,.12)(t)+A.sit(t)-465
        u,v=rot(u*A.size*(1-A.squash(t)*.008),v*A.size*(1+A.squash(t)*.01),A.rootr(t)); rx,ry=A.root(t)
        return u+rx,v+480+ry
    return where
class Sob(Act):
    """Adds eyes that squeeze shut."""
    shut=staticmethod(zero)
    def eye(s,S,x,y,rx,side):
        def line(t): z=1+.08*osc(15)(t); return [(side*14*z,-11*z),(side*-9,1,1),(side*13*z,11*z)]
        brow=D([(side*-13,-35),(side*2,-30),(side*17,-17)],None,S.line,4,closed=False)
        return G(G(super().eye(S,x,y,rx,side),D(el(x-rx*.3,y+13,3.4),"#ffffff",o=85),o=gate(lambda t:s.shut(t)<.5)),
            G(D(A_(line,.6),None,S.line,5,closed=False),brow,p=(x,y),o=gate(lambda t:s.shut(t)>=.5)))
def wailing_beak(A):
    """Beak with drooping corners and a trembling lower lip."""
    low=lambda t:7+15*A.talk(t)
    cavity=F(lambda t:(lambda h:[(-25,2),(0,-3),(25,2),(29,h),(0,h-5),(-29,h)])(low(t)),3)
    tongue=F(lambda t:(lambda h:[(-17,h+1),(-13,h*.66),(0,h*.5),(13,h*.66),(17,h+1)])(low(t)),3)
    lip=[(-33,3),(-19,-6),(0,-9),(19,-6),(33,3),(33,10),(19,7),(0,4),(-19,7),(-33,10)]
    upper=[(-34,9),(-22,-9),(0,-23),(22,-9),(34,9),(17,3),(0,1),(-17,3)]
    return G(D(cavity,P["mouth"][0],S.line,3.4),D(tongue,P["mouth"][2]),G(S.paint(lip,"beak",sh=[[(-33,10),(-19,7),(0,4),(19,7),(33,10),(19,2),(0,-1),(-19,2)]],w=3.6),p=F(lambda t:(0,low(t)),3)),
        S.paint(upper,"beak",sh=[[(-34,9),(-17,3),(0,1),(17,3),(34,9),(18,-1),(0,-4),(-18,-1)]],hi=[[(-10,-12),(1,-19),(9,-13),(0,-8)]]),p=F(lambda t:(8.6+5*A.yaw(t),193+5*A.pitch(t)),3))
def pool(rx,ry,level,slosh=2,ph=0):
    """Water standing inside an ellipse, filled to level 0..1."""
    def shape(t):
        l=max(.002,min(.998,level(t))); y0=ry*(1-2*l); a0=math.asin(y0/ry); w=rx*math.cos(a0); amp=slosh*min(1,w/rx*1.4)
        top=[(w*u,y0+amp*math.sin(TAU*(t/45-ph)+u*3.2)*(1 if abs(u)<1 else .3),*(() if abs(u)<1 else (1,))) for u in (-1,-.5,0,.5,1)]
        return top+[(rx*math.cos(a),ry*math.sin(a)) for a in (a0+(math.pi-2*a0)*i/8 for i in range(1,8))]
    return A_(shape,.5)
def filled_goggles(full,lift,shift):
    """Goggles that fill with tears; lift is 0 over the eyes and 1 on the forehead."""
    rx,ry=35,37
    def glass(side):
        lens=el(0,0,rx,ry)
        return G(D(lens,"#cfe6ee",o=26),D(lens,P["lens"][0],o=A_(lambda t:92*max(0,min(1,lift(t))),4)),D(pool(rx,ry,full,3.4,side*.12),WATER[0],WATER[2],3,o=70),D([(-28,4,1),(-13,-27,1),(-3,-31,1),(-23,14,1)],"#ffffff",o=34),
            D(lens,None,S.line,17.5),D(lens,None,P["brass"][0],10),D(el(0,1.6,rx+2.5,ry+1.5),None,P["brass"][1],2.6,o=80),D([(-rx,-9),(-rx*.62,-ry*.8),(0,-ry-1),(rx*.5,-ry*.88)],None,P["brass"][2],3,closed=False),p=GLASS[side])
    strap=G(S.paint([(-115,141),(-66,139),(-66,169),(-117,177)],"vest"),S.paint([(98,141),(80,139),(80,169),(99,176)],"vest"),S.paint(rc(-83,154,11,38,3),"brass",w=3),S.paint(rc(95,154,9,38,3),"brass",w=3),p=A_(lambda t:(0,44*lift(t))))
    return G(strap,S.paint(rc(6.5,148,12,12,3),"brass",w=3.4),glass(-1),glass(1),p=F(shift,3))
def teardrop(start,v,life,t0,period=T,size=1,g=.5,floor=FLOOR):
    """A drop thrown every period frames from a point that may move."""
    shape=[(0,-15,1),(8,0),(8,8),(0,14),(-8,8),(-8,0)]
    age=lambda t:(t-t0)%period
    def pos(t): a=min(age(t),life); x,y=start((t-a)%T); return x+v[0]*a,min(floor,y+v[1]*a+g*a*a/2)
    def grow(t): u=age(t)/life; z=0 if u>=1 else 100*size*min(1,5*u,6*(1-u)); return z,z
    def tilt(t): return math.degrees(math.atan2(-v[0],v[1]+g*min(age(t),life)+.01))
    return G(wet(shape,3.2),D([(-3,1),(-3,6),(0,9)],None,WATER[2],2.6,closed=False),p=A_(pos,1.2),r=A_(tilt,6),s=A_(grow,5),o=gate(lambda t:.04*life<age(t)<.95*life))
def splash(x,on,ph=0,size=1.15):
    """Foam and drops where a jet lands at x(t)."""
    foam=[G(D(el(0,0,9*size),WATER[2],INK,2.8),p=(dx*size,460+dy*size),s=A_(lambda t,i=i:(100*on(t)*(.8+.28*osc(20,i*.31+ph)(t)),)*2,4)) for i,(dx,dy) in enumerate([(-17,1),(16,1),(-6,-7),(7,-5),(0,4)])]
    out=[teardrop(lambda t:(0,456),(vx*size,vy*size),22,30*((f+ph)%1),30,.62*size,.55,460) for vx,vy,f in [(-2.1,-5,0),(1.9,-5.6,.4),(-.8,-6.6,.7)]]
    return G(G(*out,o=A_(lambda t:100*on(t),8)),*foam,p=F(lambda t:(x(t),0),5))
def puddle(x,y,rx,ry,size):
    def ring(m,amp):
        return A_(lambda t:[(rx*m*math.cos(a)*(1+amp*math.sin(3*a+TAU*t/90)),ry*m*math.sin(a)*(1+2.2*amp*math.sin(2*a-TAU*t/60))) for a in (TAU*i/12 for i in range(12))],1)
    return G(wet(ring(1,.02)),G(D(ring(.8,.03),WATER[1],o=38),p=(0,ry*.05)),D([(-rx*.68,-ry*.28),(-rx*.45,-ry*.6),(-rx*.2,-ry*.7)],None,WATER[2],ry*.18,closed=False),
        p=(x,y),s=A_(lambda t:(100*size(t),)*2,.8))
def jet(origin,v,start,stop,w0=6.5,w1=13,g=.4,n=6):
    """Arc of water that flows from start to stop, and its splash."""
    def parcel(b,a): x,y=origin(b); m=1+.05*osc(30)(b); return x+v[0]*m*a,y+v[1]*m*a+g*a*a
    def flight(b): return next(a/4 for a in range(20,400) if v[1]*a/4+g*a*a/8>0 and parcel(b,a/4)[1]>=FLOOR-6)
    land=flight((start+stop)//2); end=min(T-1,math.ceil(stop+land)); launched=lambda t:max(start,min(stop,t-land))
    def during(fn,a,b):
        keys=[(t,fn(t)) for t in sorted({*range(a,b,4),b})]
        return K([(0,keys[0][1])]+keys+[(T,keys[-1][1])],ease=False)
    def outline(t):
        lo,hi=max(0,t-stop),max(1,min(flight(launched(t)),t-start)); lo=min(lo,hi-1); ages=[lo+(hi-lo)*i/n for i in range(n+1)]
        pts=[parcel(max(start,min(stop,t-a)),a) for a in ages]; up,dn=[],[]
        for i,((x,y),age) in enumerate(zip(pts,ages)):
            a,b=pts[max(0,i-1)],pts[min(n,i+1)]; d=math.hypot(b[0]-a[0],b[1]-a[1]) or 1
            w=(w0+(w1-w0)*age/land)*(1+.12*math.sin(age*.6-t*.2)); nx,ny=-(b[1]-a[1])/d*w,(b[0]-a[0])/d*w
            up.append((x+nx,y+ny)); dn.append((x-nx,y-ny))
        return up+dn[::-1]
    def glint(b):
        e=min(end,round(b+land-3)); streak=during(lambda t:[parcel(b,max(0,t-b+d)) for d in (-2,0,2)],b+2,e)
        return G(D(streak,None,WATER[2],w0*.62,closed=False),o=gate(lambda t:b+2<t<e))
    hit=between(round(start+land)-4,round(start+land)+2,end-8,end)
    return G(wet(during(outline,start+1,end)),*[glint(b) for b in range(start+5,stop-3,15)],o=gate(lambda t:start<t<end)),splash(lambda t:parcel(launched(t),flight(launched(t)))[0],hit,.3*(v[0]>0))
def thin(node,tol=.4):
    """Drop linear keyframes that their neighbours reproduce within tol."""
    if isinstance(node,list):
        for n in node: thin(n,tol)
    if not isinstance(node,dict): return node
    for name,n in node.items():
        if not (isinstance(n,dict) and n.get("a")==1): thin(n,tol); continue
        keys=n["k"]
        if len(keys)<3 or "h" in keys[0] or keys[0]["i"]["x"]!=.833: continue
        flat=[[c for part in "vio" for q in k["s"][0][part] for c in q] if isinstance(k["s"][0],dict) else k["s"] for k in keys]
        keep={0,len(keys)-1}; todo=[(0,len(keys)-1)]
        while todo:
            a,b=todo.pop(); worst,at=.12 if name=="r" else tol,None
            for m in range(a+1,b):
                u=(keys[m]["t"]-keys[a]["t"])/(keys[b]["t"]-keys[a]["t"]); e=max(abs(x+(y-x)*u-z) for x,y,z in zip(flat[a],flat[b],flat[m]))
                if e>worst: worst,at=e,m
            if at: keep.add(at); todo+=[(a,at),(at,b)]
        n["k"]=[keys[i] for i in sorted(keep)]
        for k,after in zip(n["k"],n["k"][1:]): k["e"]=after["s"]
    return node
def crying():
    """Tears fill the goggles until the pressure blows them onto the forehead."""
    POP,STOP=40,143
    full=track((0,.3),(8,.34),(17,.5),(21,.52),(30,.86),(33,.88),(38,1),(41,1),(50,0),(166,0),(180,.3)); build=between(3,33,38,42); cry=between(39,46,144,164); jolt=between(37,44,46,66)
    lift=track((0,0),(39,0),(48,1.16),(55,.93),(62,1),(154,1),(165,-.07),(171,.03),(177,0),(180,0)); shake=tremble(build); sob=tremble(cry,0,30)
    flap=lambda ph:lambda t:6+4*shake(t)+cry(t)*(30+10*osc(22.5,ph)(t))+46*jolt(t)
    A=Sob(size=.84,shut=cry,brow=lambda t:22,slant=lambda t:-3.5,lid=lambda t:.12+.12*build(t),gaze=lambda t:(0,-4*full(t)),pitch=lambda t:-1.3*build(t)-4.4*cry(t)-.6*sob(t),
        headp=lambda t:(1.3*shake(t)+tremble(cry)(t),-6*build(t)-3*cry(t)-3*sob(t)+7*between(38,42,43,52)(t)),headr=lambda t:1.4*shake(t)+3*cry(t)*osc(90,.2)(t),
        squash=lambda t:1.2*osc(90)(t)+5*build(t)-8*between(37,42,43,54)(t)+2.6*sob(t)-5*between(160,166,167,177)(t),talk=lambda t:.12*(build(t)+shake(t))+1.85*cry(t)+.3*sob(t),
        left=(flap(0),),right=(lambda t:-flap(.5)(t),))
    goggles=filled_goggles(full,lift,lambda t:(3*A.yaw(t)-2*lift(t),3*A.pitch(t)-87*lift(t)+.7*shake(t)))
    h=B.head(S,A); _,trim,_,*rest=h["it"]
    jets,splashes=zip(*[jet(on_canvas(A,SOCKET[i][0]+i*8,SOCKET[i][1]+2),(i*3.6,-9.8),POP,STOP) for i in (-1,1)])
    drops=[teardrop(on_canvas(A,GLASS[i][0]+i*dx,GLASS[i][1]-30),(i*vx,vy),34,t0,size=z) for i in (-1,1) for dx,vx,vy,t0,z in [(34,2.4,-5,16+6*(i>0),.7),(34,3.2,-4,28,.8),(10,1.2,-8.5,POP,1),(30,4.6,-7,41,1),(34,5.4,-4.4,43,.85)]]
    return thin(G(puddle(0,468,238,27,track((0,.5),(74,.5),(104,1),(160,1),(180,.5))),perform(A,dict(h,it=[goggles,trim,wailing_beak(A)]+rest)),*drops,*jets,*splashes))
# --- affection ------------------------------------------------------------------
P["heart"]=("#e8394a","#a81d35","#ff9a9c")
BLUSH="#f58f84"
def beat(per,ph=0):
    """Heartbeat from 0 to 1: a strong thump followed by a weaker one."""
    def at(t):
        u=((t-ph)%per)/per; b=lambda c,w:max(0,1-abs(u-c)/w)
        return sst(0,1,b(.14,.14))+.6*sst(0,1,b(.42,.14))
    return at
HEART=sym([(0,.92,1),(-.66,.3),(-.95,-.22),(-.89,-.63),(-.56,-.86),(-.22,-.76),(0,-.46,1)])
def scaled(pts,r): return [(p[0]*r,p[1]*r,*p[2:]) for p in pts]
def heart(r,w=4.2):
    """Cel-shaded heart around the origin; r is half its width."""
    shade=scaled([(.89,-.63),(.95,-.22),(.66,.3),(0,.92,1),(-.36,.6),(.1,.5),(.52,.14),(.8,-.28)],r)
    shine=scaled([(-.72,-.3),(-.7,-.55),(-.5,-.68),(-.36,-.62),(-.54,-.48),(-.6,-.28)],r)
    return S.paint(scaled(HEART,r),"heart",sh=[shade],hi=[shine],w=w)
def floater(r,t0,life,x0,y0,x1,y1,sway=8,w=3.2):
    """Small heart that pops up at t0, drifts to the end point and shrinks away. It may run across the loop seam."""
    def u(t): return min(1,((t-t0)%T)/life)
    def pos(t): e=1-(1-u(t))**1.7; return x0+(x1-x0)*e+sway*math.sin(TAU*u(t)*1.1),y0+(y1-y0)*e
    def size(t): v=u(t); return 100*(sst(0,.14,v)*(1+.25*math.sin(math.pi*sst(.08,.3,v))))*(1-sst(.72,1,v))
    return G(heart(r,w),p=F(pos,4),s=F(lambda t:(size(t),)*2,3),r=F(lambda t:10*math.sin(TAU*u(t)*1.1+x0),6),o=gate(lambda t:0<u(t)<1))
class Smitten(Act):
    """Adds blushing cheeks and eyes that close in a happy arc. `beam` takes the frame and the side (-1 or 1)."""
    blush=staticmethod(zero); beam=staticmethod(lambda t,side:0); eyes=staticmethod(lambda t:True)
    def eye(s,S,x,y,rx,side):
        beam=lambda t:s.beam(t,side); own=s.lid
        s.lid=lambda t:max(own(t),min(1,2*beam(t)))
        ball=Act.eye(s,S,x,y,rx,side); s.lid=own
        def arc(t): b=2*beam(t)-1; return [(rx*.95*i,4-b*h) for i,h in ((-1,-3),(-.55,9),(0,14),(.55,9),(1,-3))]
        cheek=G(D(el(0,0,14.5,8.5),BLUSH),*[D([(i-1.5,3),(i+1.5,-3)],None,"#d95f5c",2,closed=False) for i in (-5,0,5)],p=(x+side*15,y+34),o=F(lambda t:88*s.blush(t),5))
        return G(cheek,G(ball,o=gate(lambda t:beam(t)<=.5 and s.eyes(t))),G(D(A_(arc,.25),None,S.line,4.6,closed=False),p=(x,y),o=gate(lambda t:beam(t)>.5 and s.eyes(t))))
def jointed_wing(pose):
    """Left wing with a round elbow, for poses that bend too sharply for limb(). Pose is the same as for limb()."""
    top=(-106,270)
    def bones(t): ex,ey,wx,wy,_=pose(t); return [top,(ex,ey),(wx,wy)]
    def lit(t): return [(x-2.5,y-4.5) for x,y in bones(t)]
    def forearm(t): (ex,ey),(wx,wy)=bones(t)[1:]; return math.degrees(math.atan2(wy-ey,wx-ex))-90
    turns=[forearm(t) for t in range(T+1)]
    for i in range(1,T+1): turns[i]-=360*round((turns[i]-turns[i-1])/360)
    def line(pts,c,w): return D(F(pts,3),None,c,w,closed=False)
    def fold(t):
        """Inner side of the elbow: direction of the crease, its outer end and the bend from 0 to 1."""
        (ax,ay),(ex,ey),(wx,wy)=bones(t); a,b=math.dist((ax,ay),(ex,ey)),math.dist((wx,wy),(ex,ey))
        x,y=(ax-ex)/a+(wx-ex)/b,(ay-ey)/a+(wy-ey)/b; h=math.hypot(x,y) or 1
        return x/h,y/h,min(36,19/max(.2,math.sqrt(max(0,1-h*h/4)))),sst(.7,1.3,h)
    def crease(t): (ex,ey),(x,y,l,_)=bones(t)[1],fold(t); return [(ex+x*l,ey+y*l),(ex+x*l*.6-y*1.5,ey+y*l*.6+x*1.5),(ex+x*l*.12,ey+y*l*.12)]
    hand=G(*glove(),r=F(lambda t:pose(t)[4]-turns[t],3))
    cuff=G(S.paint([(-23,-16,1),(23,-16,1),(24,4,1),(-24,4,1)],"leather"),D([(-19,-11),(0,-10),(19,-11)],None,P["leather"][2],2.4,closed=False))
    return G(line(bones,S.line,45),line(bones,P["leather"][1],36.6),line(lit,P["leather"][0],27),G(line(crease,S.line,3.6),o=F(lambda t:100*fold(t)[3],3)),G(hand,cuff,p=F(lambda t:bones(t)[2],3),r=F(lambda t:turns[t],3)))
def heart_eyes():
    """The goggles drop over the eyes and the lenses fill with hearts."""
    drop=track((0,0),(12,0),(22,1.05),(27,.95),(32,1),(146,1),(151,1.05),(162,-.07),(170,0),(180,0))
    on=lambda t:sst(25,36,t)-sst(140,149,t); up=lambda t:sst(18,38,t)-sst(146,168,t); awe=lambda t:sst(0,10,t)-sst(146,164,t)
    thump=beat(36,34); pulse=lambda t:thump(t)*on(t)
    class Wearer(Smitten):
        def turn(s,d,goggles=False):
            return F(lambda t:(d*1.7*s.yaw(t),d*1.7*s.pitch(t)+79*drop(t)),2) if goggles else Act.turn(s,d)
    original=B.gog
    def gog(S_,x,y,rx,ry,r):
        left=x<390; c=(X(x),Y(y)); dx=(36 if left else -9)*Z; side=-1 if left else 1
        lens=G(D(el(0,0,rx*.77*Z,ry*.69*Z),"#ffd9d6",S.line,2.5),G(heart(21,3.2),p=(0,1),s=F(lambda t:(96*on(t)+17*pulse(t),)*2,2)),p=(c[0],c[1]-3),o=F(lambda t:100*min(1,1.6*on(t)),3))
        strap=G(S.paint([(0,-11),(side*52,-9),(side*52,9),(0,11)],"vest"),p=c,s=F(lambda t:(100*max(0,min(1,drop(t))),100),2))
        return G(strap,original(S_,x,y,rx,ry,r),lens,a=c,p=F(lambda t:(c[0]+dx*drop(t),c[1]),2),s=F(lambda t:(100+17*min(1,drop(t))+5*pulse(t),)*2,2))
    def clasp(flip):
        hold=(-130,326,-36,304,-158); return lambda t:(lambda p:(p[0],p[1]+3*pulse(t),p[2],p[3]-2*pulse(t),p[4]+flip*4*osc(36)(t)*up(t)))(lerp(REST,hold,up(t)))
    A=Wearer(size=.9,over=(-1,1),left=clasp(1),right=clasp(-1),eyes=lambda t:drop(t)<.75,blush=up,talk=lambda t:.45*awe(t)+.45*up(t)+.12*pulse(t),brow=lambda t:8*awe(t),browo=lambda t:awe(t)*(1-sst(12,18,t)),
        lid=blinks(172),pitch=lambda t:-1*awe(t),headr=lambda t:5*up(t)*osc(72,.1)(t),headp=lambda t:(0,5*(sst(18,23,t)-sst(24,34,t))-2*up(t)),
        rootr=lambda t:2.4*up(t)*osc(72)(t),squash=lambda t:1.3*osc(90)(t)*(1-up(t))+3*awe(t)*(1-sst(14,20,t))-5*(sst(18,23,t)-sst(24,34,t))+2.4*pulse(t))
    with drawn_with(gog=gog): body=perform(A)
    return G(body,floater(19,38,54,-120,120,-196,52),floater(23,56,56,124,130,194,62),floater(17,76,52,-140,190,-214,128),floater(17,92,50,140,200,212,140),floater(19,102,52,-120,120,-196,52),floater(15,114,46,124,120,188,56))
def blown_kiss():
    """A kiss is thrown from the beak and grows on its way out."""
    raise_=lambda t:sst(0,20,t); throw=lambda t:sst(46,64,t); back=lambda t:sst(136,164,t)
    wink=lambda t:sst(16,26,t)-sst(140,150,t); smack=lambda t:sst(24,32,t)-sst(44,49,t); after=lambda t:sst(62,76,t)-sst(140,160,t)
    KISS=(-112,312,-46,252,-146); OUT=(-146,276,-178,216,-222)
    def wing(t):
        p=lerp(lerp(lerp(REST,KISS,raise_(t)),OUT,throw(t)),(*REST[:4],REST[4]-360),back(t))
        arc=math.sin(math.pi*throw(t)); return p[0]-6*arc,p[1]+6*arc,p[2]-14*arc,p[3]+12*arc,p[4]+7*after(t)*osc(28)(t)
    arm=B.arm; original=B.beak_part
    def beak_part(S_,talk):
        c=(X(410),Y(400)); return G(original(S_,talk),a=c,s=F(lambda t:(100-24*smack(t),100+10*smack(t)),2))
    A=Smitten(size=.86,root=lambda t:(62+5*smack(t)-9*(sst(46,56,t)-sst(84,130,t)),0),right=(lambda t:-5*after(t)-2*osc(90,.1)(t),),blush=lambda t:.95*(sst(8,28,t)-sst(150,174,t)),
        beam=lambda t,side:max(wink(t) if side<0 else 0,smack(t)),yaw=lambda t:-1.9*(sst(16,54,t)-sst(138,162,t)),gaze=lambda t:(-5*after(t),-3*after(t)),lid=blinks(168),
        talk=lambda t:.5*(sst(46,52,t)-sst(56,66,t))+.5*after(t),headr=lambda t:6*smack(t)-7*(sst(46,58,t)-sst(138,164,t)),headp=lambda t:(5*smack(t)-9*(sst(46,56,t)-sst(80,130,t)),4*smack(t)),
        rootr=lambda t:2.5*smack(t)-3*(sst(46,58,t)-sst(90,140,t)),squash=lambda t:1.3*osc(90)(t)*(1-wink(t))-3*smack(t)+4*(sst(46,52,t)-sst(54,70,t)))
    fly=lambda t:max(0,min(1,(t-47)/55))
    def pos(t): u=1-(1-fly(t))**2; return 80*(1-u)**2-2*118*u*(1-u)-150*u*u,246*(1-u)**2+2*262*u*(1-u)+114*u*u-5*math.sin(TAU*(t-102)/40)*sst(98,112,t)
    size=lambda t:(12+88*(1-(1-fly(t))**1.6))*sst(46,50,t)*(1+.09*beat(30,102)(t)*sst(98,104,t))*(1+.16*(sst(132,139,t)-sst(139,143,t)))
    kiss=G(heart(76,4.6),p=F(pos,3),s=F(lambda t:(size(t),)*2,3),r=F(lambda t:-14+8*math.sin(TAU*(t-47)/70),4),o=gate(lambda t:46<t<143))
    burst=[floater(r,141,32,-150+.4*x,112+.4*y,-150+x,112+y,0) for r,x,y in ((20,-64,-52),(16,8,-74),(21,62,-34),(15,-76,28),(19,-12,62),(14,52,40))]
    trail=[floater(15,70,36,-112,212,-176,262,4),floater(12,80,34,-150,190,-214,226,4)]
    with drawn_with(beak_part=beak_part,arm=lambda S_,right,r:arm(S_,right,r) if right else None): body=on_top(perform(A),jointed_wing(wing))
    return G(body,*trail,kiss,*burst)
def trim(a,b): return dict(ty="tm",s=val(a),e=val(b),o=val(0),m=1)
def travel(b):
    """Function from 0..1 to the point at that share of the length of a closed bezier, starting at its first vertex."""
    out=[]; n=len(b["v"])
    for i in range(n):
        j=(i+1)%n; p0,p3=b["v"][i],b["v"][j]; p1=[p0[c]+b["o"][i][c] for c in (0,1)]; p2=[p3[c]+b["i"][j][c] for c in (0,1)]
        for m in range(60):
            u=m/60; out.append(tuple((1-u)**3*p0[c]+3*u*(1-u)**2*p1[c]+3*u*u*(1-u)*p2[c]+u**3*p3[c] for c in (0,1)))
    out.append(tuple(b["v"][0])); ln=[0]
    for a,c in zip(out,out[1:]): ln.append(ln[-1]+math.dist(a,c))
    def at(f):
        d=max(0,min(1,f))*ln[-1]; i=next((i for i in range(1,len(ln)) if ln[i]>=d),len(ln)-1); u=(d-ln[i-1])/(ln[i]-ln[i-1] or 1)
        return lerp(out[i-1],out[i],u)
    return at
def skywriting():
    """A plane writes a heart into the sky around Skipper."""
    C=(0,243); pts=[(x+C[0],y+C[1],*c) for x,y,*c in scaled(HEART,198)]
    route=travel(bez(pts)); go=lambda t:max(0,min(1,(t-2)/72)); done=lambda t:sst(72,86,t)-sst(160,176,t); thump=beat(34,86)
    def heading(t):
        a,b=route(go(t)-.012),route(go(t)+.012); return math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))+90
    turns=[heading(t) for t in range(T+1)]
    for i in range(1,T+1):
        while turns[i]-turns[i-1]>180: turns[i]-=360
        while turns[i]-turns[i-1]<-180: turns[i]+=360
    smooth=lambda t:sum(turns[max(0,min(T,t+i))] for i in range(-3,4))/7
    def smoke(c,w): return G(dict(D(pts,None,c,w),it=[geo(pts),trim(F(lambda t:100*sst(152,177,t),2),F(lambda t:100*max(0,go(t)-.02),2)),st(c,w),D(pts)["it"][-1]]))
    sky=G(G(D(pts,"#ffc2c4"),o=F(lambda t:100*(sst(73,83,t)-sst(148,158,t)),4)),smoke(S.line,27),smoke("#ff7f8a",18.5),G(smoke("#ffd0d0",5),p=(-2,-3)),
        a=C,p=C,s=F(lambda t:(100+2.5*thump(t)*done(t),)*2,3))
    plane=G(S.paint([(-15,24),(15,24),(17,34),(-17,34)],"plane",w=3.4),S.paint([(-8,-26),(8,-26),(8,10),(4,36),(-4,36),(-8,10)],"plane",w=3.4),
        S.paint([(-42,-14),(42,-14),(45,-5),(40,5),(-40,5),(-45,-5)],"plane",sh=[[(-44,-2),(44,-2),(40,5),(-40,5)]],w=3.4),D([(-30,-13,1),(-22,-13,1),(-22,4,1),(-30,4,1)],P["scarf"][0]),D([(30,-13,1),(22,-13,1),(22,4,1),(30,4,1)],P["scarf"][0]),
        S.paint(el(0,-2,6.5,8),"lens",w=2.6),G(D(el(0,0,19,3.4),P["scarf"][0],S.line,2.2),p=(0,-31),s=F(lambda t:(100 if t//3%2 else 55,100),3)),S.paint(el(0,-30,5,5),"brass",w=2.4),
        p=F(lambda t:route(go(t)),2),r=F(smooth,2),o=gate(lambda t:2<=t<74))
    follow=lambda t:sst(3,12,t)-sst(70,80,t)
    def look(t): x,y=route(go(t)); dx,dy=x,y-340; d=math.hypot(dx,dy) or 1; return dx/d*follow(t),dy/d*follow(t)
    OPEN_=(-142,276,-186,226,150)
    def wing(t): return (lambda p:(*p[:4],p[4]+7*done(t)*osc(34)(t)))(lerp(REST,OPEN_,done(t)))
    A=Smitten(size=.72,over=(-1,1),left=wing,right=wing,blush=done,beam=lambda t,side:sst(74,80,t)-sst(164,170,t),gaze=lambda t:(5.5*look(t)[0],6*look(t)[1]),yaw=lambda t:2*look(t)[0],pitch=lambda t:1.8*look(t)[1]-.8*done(t),
        headr=lambda t:6*look(t)[0]+3*done(t)*osc(68)(t),headp=lambda t:(3*look(t)[0],0),talk=lambda t:.35*follow(t)+.7*done(t),lid=blinks(170),squash=lambda t:1.4*osc(90)(t)+2.5*done(t)*thump(t))
    return G(sky,plane,perform(A),floater(17,82,48,-112,200,-136,112),floater(17,92,48,112,200,136,112),floater(14,106,44,-78,170,-62,124,4),floater(14,114,40,78,170,62,124,4))
# --- laughing -------------------------------------------------------------------
class Laugh(Act):
    """Swaps the open eyes for smiling arcs while merry(t) is true and gives the beak a wide gape."""
    def eye(s,S,x,y,rx,side):
        def shown(on): return K([(t,100 if on(t) else 0) for t in range(T+1) if t in (0,T) or on(t)!=on(t-1)],hold=True)
        line=lambda pts,w:D(pts,None,S.line,w,closed=False)
        arc=G(line([(-16,5),(-10,-6),(0,-11),(10,-6),(16,5)],6.4),line([(-9,-28),(0,-32),(9,-29)],3.4))
        return G(G(super().eye(S,x,y,rx,side),o=shown(lambda t:not s.merry(t))),G(arc,p=(x,y),s=(100*rx/(47*k),100),o=shown(s.merry)))
def laughing_beak(A):
    """Beak around its hinge line; the gape runs from 0 (shut) to 1 (wide open)."""
    g=A.gape
    def lower(w,d,top): return A_(lambda t:[(-w,top),(-w*.8,top+d*.62*g(t)+5),(0,top+d*g(t)+9),(w*.8,top+d*.62*g(t)+5),(w,top)],.25)
    tongue=A_(lambda t:[(-14,30*g(t)),(-7,23*g(t)),(0,25*g(t)),(7,23*g(t)),(14,30*g(t)),(8,37*g(t)+1),(0,39*g(t)+2),(-8,37*g(t)+1)],.25)
    up=S.paint([(-34,-5),(-18,-19),(2,-29),(20,-20),(34,-6),(21,4),(1,8),(-20,4)],"beak",sh=[[(-34,-5),(-20,4),(1,8),(21,4),(34,-6),(22,-4),(1,0),(-21,-4)]],hi=[[(-10,-15),(3,-24),(11,-20),(4,-13),(-5,-9)]])
    return G(S.paint(lower(29,42,-2),"beak"),D(lower(23,33,-3),P["mouth"][0],S.line,2.6),G(D(tongue,"#e8685c"),o=A_(lambda t:100*sst(.25,.5,g(t)),3)),G(up,p=A_(lambda t:(0,-5*g(t)),.2)),
        p=A_(lambda t:(X(410)+5*A.yaw(t),Y(398)+5*A.pitch(t)),.2))
def laughing():
    """Uneven "ha" beats fade out, pause for a breath and return as a smaller chuckle."""
    beats=((28,1),(43,.95),(58,.85),(74,.7),(91,.5),(120,.6),(135,.5),(151,.32))
    ha=lambda t:sum(a*sst(b-6,b,t)*(1-sst(b+1,b+11,t)) for b,a in beats)
    mood=lambda t:sst(12,28,t)-sst(150,174,t); intake=lambda t:sst(8,17,t)-sst(19,26,t); breath=lambda t:sst(99,108,t)-sst(110,118,t)
    merry=lambda t:21<=t<164
    A=Laugh(merry=merry,lid=lambda t:0 if merry(t) else .35*(sst(16,21,t)-sst(164,170,t)),slant=lambda t:-3*(sst(14,20,t)-sst(166,174,t)),
        gape=lambda t:.16+.2*mood(t)+.4*ha(t)-.12*breath(t),pitch=lambda t:-1.1*mood(t)-.5*ha(t),yaw=lambda t:.35*mood(t)*osc(90)(t),
        headp=lambda t:(0,-3*intake(t)-3*breath(t)+4*ha(t)),headr=lambda t:-4.5*mood(t)+1.2*ha(t),
        squash=lambda t:1.2*osc(90)(t)*(1-mood(t))+2.2*intake(t)+2*breath(t)-2.6*ha(t),
        left=(lambda t:2*mood(t)+6*ha(t),),right=(lambda t:-2*mood(t)-6*ha(t),))
    head=B.head(S,A); head["it"][2]=laughing_beak(A)
    return perform(A,head)
# --- construction site -----------------------------------------------------------
P.update(hat=("#ffc81f","#e0930a","#fff0a0"),steel=("#93a0ab","#616e7a","#d0dae1"),red=("#d2402f","#99261c","#f0786a"),
    asphalt=("#6b7076","#474c52","#92989e"),orange=("#f4792b","#c24f10","#ffb070"),dark=("#39424b","#22292f","#66727d"))
def bar(x0,y0,x1,y1): return [(x0,y0,1),(x1,y0,1),(x1,y1,1),(x0,y1,1)]
def hard_hat(goggles=True):
    dome=q([(98,196),(96,120),(128,38),(200,-24),(290,-54),(374,-60),(460,-54),(550,-24),(622,38),(652,120),(652,196)])
    ridge=q([(336,40),(332,-40),(346,-76),(374,-82),(404,-76),(418,-40),(412,40)])
    brim=q([(60,206),(84,180),(200,162),(374,156),(550,162),(664,180),(690,206),(660,222),(560,212),(374,204),(190,212),(90,222)])
    strap=q([(95,104),(240,84),(374,78),(510,84),(653,104),(653,146),(510,126),(374,120),(240,126),(95,146)])
    return G(S.paint(dome,"hat",sh=[q([(644,190,1),(643,122),(612,44),(556,-8,1),(590,60),(604,130),(598,190,1)])],hi=[q([(140,66),(180,8),(250,-32),(212,16),(170,74)])]),
        S.paint(ridge,"hat",hi=[q([(350,30),(348,-40),(360,-66),(368,-40),(366,30)])]),
        *((S.paint(strap,"vest"),S.paint(rc(X(389),Y(90),82*k,28*k,3),"brass"),B.gog(S,268,96,82,74,-10),B.gog(S,510,98,80,73,14)) if goggles else ()),
        S.paint(brim,"hat",sh=[q([(90,222),(190,212),(374,204),(560,212),(660,222),(676,212),(560,198),(374,191),(190,198),(74,212)])],hi=[q([(110,184),(230,169),(340,165),(230,177)])]))
def worn_goggles():
    def ring(x,r): return G(D(el(X(x),Y(326),r*k,80*k),"#bfe6f2",o=12),D(el(X(x),Y(326),r*k,80*k),None,S.line,14),D(el(X(x),Y(326),r*k,80*k),None,P["brass"][0],7.5),
        D(q([(x-r*.62,290),(x-r*.3,262),(x+r*.1,254)]),None,"#ffffff",4,o=85,closed=False))
    return G(S.paint(q([(96,290),(228,300),(228,352),(100,344)]),"vest"),S.paint(q([(580,300),(624,290),(626,344),(580,352)]),"vest"),ring(312,90),ring(498,88))
def hatted_head(A,lift=zero,tilt=zero,goggles_down=False):
    """Flying helmet and face of the pack with the goggles replaced by the hard hat."""
    node=B.head(S,A); pin=(X(374),Y(190))
    hat=G(hard_hat(not goggles_down),a=pin,p=F(lambda t:(pin[0]+1.6*A.yaw(t),pin[1]+1.6*A.pitch(t)-lift(t)),3),r=F(tilt,3))
    _,trim,beak,*rest=node["it"]
    down=[G(worn_goggles(),p=A.turn(3))] if goggles_down else []
    return dict(node,it=[hat,beak,*down,trim,*rest])
def puff(x,y,t0,dx,dy,r,color="#efe6d6",edge="#b3a48d",dur=34):
    e=lambda t:max(0,min(1,(t-t0)/dur))
    cloud=[(x*r,y*r) for x,y in ((-1.25,.35),(-1.1,-.3),(-.6,-.45),(-.35,-.95),(.3,-1),(.6,-.5),(1.15,-.35),(1.3,.3),(.7,.7),(0,.6),(-.7,.75))]
    return G(D(cloud,color,edge,4),p=A_(lambda t:(x+dx*(1-(1-e(t))**2),y+dy*(1-(1-e(t))**2)),1),s=A_(lambda t:(25+95*sst(0,.7,e(t)),)*2,3),
        o=A_(lambda t:0 if t<t0 else 95*sst(0,.08,e(t))*(1-sst(.68,1,e(t))),4))
def jackhammer():
    on=lambda t:sst(16,40,t)-sst(124,132,t); rest=lambda t:sst(124,132,t)-sst(140,172,t)
    buzz=lambda t,ph=0:math.cos(math.pi*(t/3+ph)); v=lambda t:on(t)+.35*rest(t); sigh=lambda t:sst(138,150,t)-sst(160,176,t)
    ty=lambda t:5.5*buzz(t,1)*on(t)
    def hold(t): return -142,300,-74,304+ty(t),-46
    tool=G(S.paint(bar(-8,62,8,152),"steel",hi=[bar(-4,90,0,140)]),S.paint(bar(-27,10,27,84),"hat",sh=[bar(14,12,25,82)],hi=[bar(-21,16,-14,78)]),*[D([(-25,y),(25,y)],None,S.line,4,closed=False) for y in (30,44)],
        S.paint(bar(-17,78,17,100),"dark"),S.paint(rc(0,2,150,17,8),"dark"),S.paint(rc(-57,2,34,20,7),"red"),S.paint(rc(57,2,34,20,7),"red"),p=F(lambda t:(-2,318+ty(t)),3))
    A=Act(size=.83,left=hold,right=hold,over=(-1,1),root=lambda t:(5.5*buzz(t)*v(t),-3-3.5*on(t)*buzz(t,1)),headp=lambda t:(-6*buzz(t)*v(t),4*buzz(t)*on(t)+3*sigh(t)),headr=lambda t:3.4*buzz(t)*v(t),
        lid=lambda t:max(.3*on(t),sigh(t),blinks(8)(t)),slant=lambda t:6*on(t),gaze=lambda t:(2.5*buzz(t)*v(t),4*on(t)),talk=lambda t:on(t)*(.65+.35*buzz(t))+.55*sigh(t),footy=lambda t:-2*on(t)*(1+buzz(t)),squash=lambda t:-2*on(t)+1.2*osc(90)(t)-2*sigh(t))
    ground=G(S.paint([(-206,474,1),(-150,462),(-60,458),(0,464),(60,458),(150,462),(206,474,1),(196,491,1),(90,497),(-90,497),(-196,491,1)],"asphalt",hi=[[(-170,470),(-90,464),(-90,468),(-160,475)]],sh=[[(-193,489,1),(-90,495,1),(90,495,1),(193,489,1),(196,484,1),(-196,484,1)]]),
        *[D(p,None,S.line,4,closed=False) for p in ([(0,468,1),(-24,476,1),(-46,472,1),(-84,484,1)],[(0,468,1),(28,478,1),(60,471,1),(98,481,1)],[(0,468,1),(5,482,1),(-8,492,1)])])
    rubble=[S.paint([(x-w,y+w*.5,1),(x-w*.7,y-w*.5,1),(x+w*.2,y-w*.9,1),(x+w,y-w*.1,1),(x+w*.7,y+w*.6,1)],"asphalt") for x,y,w in ((-33,465,14),(32,466,16),(58,470,9),(-58,470,9))]
    def chip(x,vx,vy,ph,w):
        u=lambda t:(t/30+ph)%1
        def at(t): return x+vx*u(t),466-vy*4*u(t)*(1-u(t))
        return G(S.paint([(-w,w*.4,1),(-w*.4,-w,1),(w,-w*.4,1),(w*.5,w,1)],"asphalt",w=3.4),p=F(at,3),r=F(lambda t:360*u(t)*(1 if vx>0 else -1),3),o=F(lambda t:100*min(1,1.5*on(t))*sst(0,.06,u(t))*(1-sst(.86,.96,u(t))),3))
    chips=[chip(*c) for c in ((-60,-135,130,.05,12),(60,135,105,.35,13),(-70,-105,70,.6,10),(70,110,165,.8,10))]
    dust=[puff(sx*26,456,t0,sx*(118+14*(n%2)),-24-14*(n%3),25-3*(n%2),"#fff4df","#a8977c",36) for n,t0 in enumerate((26,44,62,80,98,114)) for sx in (-1,1)]
    def rattle(side,x,y,h,ph): return D([(side*x,y-h),(side*(x+h*.35),y),(side*x,y+h)],None,P["orange"][0],7,closed=False),ph
    lines=[G(n,p=F(lambda t,ph=ph:(0,5*buzz(t,ph)),3),o=F(lambda t,ph=ph:on(t)*(62+38*buzz(t,ph)),3)) for side in (-1,1) for n,ph in (rattle(side,150,250,24,0),rattle(side,174,250,38,1))]
    hat=lambda t:on(t)*(10+8*buzz(t,1))
    return G(G(*chips[2:]),perform(A,hatted_head(A,hat,lambda t:3.5*buzz(t,.5)*on(t)+2*osc(36)(t)*on(t),goggles_down=True),[tool]),ground,*rubble,*dust,*chips[:2],*lines)
def grip(pose):
    """Centre of the closed hand in body coordinates."""
    def at(t):
        _,_,x,y,r=pose(t); a=math.radians(r); return x-20*math.sin(a),y+20*math.cos(a)
    return at
def stripes(x0,x1,y0,y1,w):
    """Diagonal stripes cut off at the ends of the board."""
    h=y1-y0; out=[]
    for n in range(-2,int((x1-x0)/w/2)+2):
        a=x0+2*n*w; poly=[(a+h,y0),(a+h+w,y0),(a+w,y1),(a,y1)]
        for side,lim in ((1,x0),(-1,x1)):
            cut=[]
            for p_,r_ in zip(poly,poly[1:]+poly[:1]):
                i,j=side*(p_[0]-lim)>=0,side*(r_[0]-lim)>=0
                if i: cut.append(p_)
                if i!=j: u=(lim-p_[0])/(r_[0]-p_[0]); cut.append((lim,p_[1]+(r_[1]-p_[1])*u))
            poly=cut
            if not poly: break
        if len(poly)>2: out.append([(*p_,1) for p_ in poly])
    return out
def road_works():
    ox=88; size=.78; halt=lambda t:sst(22,38,t)-sst(138,160,t); push=lambda t:sum(sst(a,a+6,t)-sst(a+9,a+20,t) for a in (42,74,106))
    def left(t): return -140,281-3*push(t),-176,290-5*push(t),76
    def right(t):
        """Swing through an outstretched pose, since a straight blend folds the sleeve."""
        e=halt(t); up=(-156,280,-160+7*push(t),226-5*push(t),170+6*push(t)); out=(-134,280,-160,290,84)
        return tuple((1-e)**2*a+2*e*(1-e)*(2*b-(a+c)/2)+e*e*c for a,b,c in zip(REST,out,up))
    g=grip(left)
    A=Act(size=size,left=left,right=right,over=(-1,1),root=lambda t:(ox,0),slant=lambda t:4.2*halt(t),lid=lambda t:max(.3*halt(t),blinks(12,92,166)(t)),yaw=lambda t:1.1*halt(t)*osc(32)(t-6)*sst(38,44,t)*(1-sst(126,134,t)),headr=lambda t:-2*halt(t),pitch=lambda t:1.2*halt(t),
        talk=lambda t:.5*push(t),squash=lambda t:1.3*osc(90)(t)+1.5*push(t))
    ink="#1b2026"
    digger=G(D([(6,29,1),(14,15),(24,8),(34,16),(43,29,1)],ink),D([(-5,-16),(22,18)],None,ink,5.5,closed=False),D([(-13,-9),(2,-1),(12,4)],None,ink,9,closed=False),
        D([(-33,29,1),(-33,4),(-24,-16),(-10,-16),(-2,2),(-5,29,1)],ink),D([(-13,23),(-14,6),(-9,-2),(-6,7),(-8,23)],"#ffffff"),D(el(-13,-27,12.5),ink),
        D([(-3,-31,1),(12,-25,1),(-3,-19,1)],ink),D([(-31,-31,1),(-26,-42),(-14,-47),(-2,-42),(4,-32,1)],"#ffffff",ink,3))
    diamond=[(0,-88,1),(88,0,1),(0,88,1),(-88,0,1)]
    sign=G(S.paint(rc(0,-40,13,250,4),"steel"),G(S.paint(diamond,"orange",w=9),D([(0,-74,1),(74,0,1),(0,74,1),(-74,0,1)],None,ink,4.5),G(digger,p=(-2,5)),p=(0,-232),s=(110,110)),p=A_(g),r=F(lambda t:-16+1.5*osc(90)(t)+4*push(t),3),)
    y0=388; x0,x1=-214,222
    legs=G(*[S.paint([(x-9,y0-18,1),(x+9,y0-18,1),(x+9,482,1),(x+24,490,1),(x-24,490,1),(x-9,482,1)],"dark") for x in (-180,188)])
    board=G(D(bar(x0,y0,x1,y0+42),"#fffaf0"),*[D(p_,P["red"][0]) for p_ in stripes(x0,x1,y0,y0+42,36)],D(bar(x0+1,y0+33,x1-1,y0+41),"#5a1b12",o=22),D(bar(x0,y0,x1,y0+42),None,S.line,4.6))
    def lamp(x,ph):
        glow=A_(lambda t:100*(lambda u:sst(0,.1,u)-sst(.42,.58,u))((t/60+ph)%1),5)
        return G(S.paint(rc(x,y0-5,36,14,3),"dark"),S.paint(el(x,y0-28,19),"orange"),G(D(el(x,y0-28,30),"#ffd34d",o=45),D(el(x,y0-28,19),"#ffe680",S.line,4.2),D(el(x-5,y0-34,6),"#ffffff"),o=glow))
    return G(perform(A,hatted_head(A,lambda t:4*push(t)),[sign]),legs,board,lamp(-180,0),lamp(188,.5))
# --- nervous laugh ----------------------------------------------------------------
def span(a,b,c,d): return lambda t:sst(a,b,t)-sst(c,d,t)
class Nervous(Act):
    """`fright` shrinks the pupils and `grin` opens the smile."""
    fright=grin=staticmethod(zero)
    def eye(s,S,x,y,rx,side):
        ry=53*k; u=[-1,-.62,0,.62,1]
        def line(t):
            l=min(1,max(0,s.lid(t)))
            return [(rx*i,o+(c-o)*l) for i,o,c in zip(u,(-2,-44*k,-56*k,-44*k,-2),(3,8,10,8,3))]
        def cover(t): return [(rx*1.02*i,o) for i,o in zip(u,(-3,-46*k,-58*k,-46*k,-3))]+line(t)[::-1]
        def pup(t): gx,gy=s.gaze(t); return gx*min(1,rx/20)*(1+.5*s.fright(t))+1,2+gy
        ball=G(D(el(0,0,rx,ry),"#ffffff",mix(P["white"][1],S.line,.35),1.6),
            G(D(el(0,0,rx*.73,42*k),"#0b0a0c"),D(el(0,9,rx*.5,18*k),"#3b4249"),D(el(0,5,rx*.47,19*k),"#0b0a0c"),D(rc(2.2,-8,max(3,rx*.28),27*k,2),"#ffffff"),
              p=A_(pup,.2),s=A_(lambda t:(100-38*s.fright(t),)*2,1)),
            s=A_(lambda t:(100,100-52*sst(.5,1,s.lid(t))),1.5),o=A_(lambda t:0 if s.lid(t)>.95 else 100,2))
        brow=G(D([(-rx*.66,3),(0,-3),(rx*.66,1)],None,S.line,4.4,closed=False),p=(0,-ry-9),r=F(lambda t:side*s.brow(t),5),o=F(lambda t:100*s.browo(t),5))
        return G(ball,D(A_(cover,.25),P["white"][0]),D(A_(line,.25),None,S.line,4.2,closed=False),brow,p=(x,y))
def smile(A):
    """Wide open beak with raised corners."""
    d=lambda t:10+62*A.grin(t)
    def bowl(pad): return A_(lambda t:q([(330-pad,384),(352-pad*.6,402+d(t)*.45+pad*.6),(410,406+d(t)+pad),(470+pad*.6,402+d(t)*.45+pad*.6),(492+pad,384),(452,398),(410,404),(368,398)]),.3)
    tongue=A_(lambda t:q([(376,402+d(t)*.62),(410,402+d(t)*.5),(446,402+d(t)*.62),(430,403+d(t)*.9),(410,405+d(t)*.95),(390,403+d(t)*.9)]),.4)
    up=q([(318,378),(366,364),(416,338),(460,362),(504,378),(484,396),(450,408),(410,414),(370,408),(338,396)])
    return G(S.paint(bowl(13),"beak"),D(bowl(0),P["mouth"][0],S.line,3.2),D(tongue,P["mouth"][2]),
        S.paint(up,"beak",sh=[q([(318,378),(338,396),(370,408),(410,414),(450,408),(484,396),(504,378),(460,394),(410,400),(362,394)])],hi=[q([(384,372),(414,350),(434,359),(420,374),(398,385)])]),p=A.turn(5))
def smiling_head(A):
    hd=B.head(S,A); it=hd["it"]  # front to back: goggles, trim, beak, mask
    cheeks=G(*[D(E(x,424,w,27),"#ee7d62") for x,w in ((262,40),(534,32))],p=A.turn(4),o=55)
    it[2:3]=[smile(A),cheeks]
    return hd
def drop(w):
    o=[(0,-1.45*w,1),(.6*w,-.4*w),(.86*w,.3*w),(0,w),(-.86*w,.3*w),(-.6*w,-.4*w)]
    return G(D(o,"#8fd3f5"),D([(.6*w,-.4*w),(.86*w,.3*w),(0,w),(-.6*w,.72*w),(.3*w,.45*w)],"#58a9d8"),D(el(-.34*w,.16*w,.17*w,.34*w),"#e6f7ff"),D(o,None,S.line,3.4))
def steam_puff(w):
    def lobes(paint): return G(paint,*[el(a*w,b*w,c*w) for a,b,c in ((-.62,.22,.5),(-.12,-.3,.62),(.5,-.12,.56),(.62,.34,.4),(0,.36,.5))])
    return G(lobes(st(S.line,6.6)),lobes(fl("#e2d6c0")),G(lobes(fl("#fffaf0")),p=(-.04*w,-.14*w),s=(90,86)))
def emit(node,start,dur,pos,size):
    """Show a node for `dur` frames per loop, with position and scale driven by its progress from 0 to 1."""
    def u(t): return min(1,((t-start)%T)/dur)
    return G(node,p=A_(lambda t:pos(u(t)),.5),s=A_(lambda t:(size(u(t)),)*2,1),o=A_(lambda t:100 if size(u(t))>6 else 0))
def gripping_arm(A,tug):
    """Sharply bent arm: the forearm is drawn over the upper arm, which `limb` cannot fold this far."""
    shoulder=(-104,268)
    def elbow(t): return -166-18*tug(t),320+10*tug(t)
    def wrist(t): return -84-38*tug(t),286+17*tug(t)
    def along(a,b):
        dx,dy=b[0]-a[0],b[1]-a[1]; d=math.hypot(dx,dy); return dx/d,dy/d
    def tube(a,b,wa,wb):
        ux,uy=along(a,b)
        return [(a[0]+uy*wa,a[1]-ux*wa),(a[0]-ux*wa,a[1]-uy*wa),(a[0]-uy*wa,a[1]+ux*wa),(b[0]-uy*wb,b[1]+ux*wb),(b[0]+ux*wb,b[1]+uy*wb),(b[0]+uy*wb,b[1]-ux*wb)]
    def fore(t): p=tube(elbow(t),wrist(t),23,22); return p[:3]+[(*p[3],1),(*p[5],1)]
    def across(t,f,w):
        b,c=elbow(t),wrist(t); ux,uy=along(b,c); return b[0]+(c[0]-b[0])*f-uy*w,b[1]+(c[1]-b[1])*f+ux*w
    def strip(*pts,corner=()): return A_(lambda t:[(*across(t,f,w),*corner) for f,w in pts],.5)
    def angle(t): ux,uy=along(elbow(t),wrist(t)); return math.degrees(math.atan2(-ux,uy))
    hand=G(S.paint([(12,2),(27,6),(33,18),(25,25),(13,20)],"feather"),S.paint([(-17,-12),(17,-12),(21,12),(15,35),(3,44),(-11,39),(-20,18)],"feather"),
        D([(0,22),(1,37)],None,P["feather"][2],2,closed=False),D([(9,20),(9,33)],None,P["feather"][2],2,closed=False),p=A_(wrist),r=A_(angle))
    return G(S.paint(A_(lambda t:tube(shoulder,elbow(t),17,23),.5),"leather"),hand,S.paint(A_(fore,.5),"leather",sh=[strip((0,21),(.5,21),(.7,21),(.7,10),(.2,10))]),
        S.paint(strip((.72,-24),(1.02,-25),(1.02,25),(.72,24),corner=(1,)),"leather"),D(strip((.8,-20),(.8,20)),None,P["leather"][2],2.4,closed=False),
        a=(0,465),p=(0,480),s=F(lambda t:(100-A.squash(t)*.8,100+A.squash(t)),3))
def open_scarf(tug):
    """Scarf loop stretched by the wing, with the dark neck showing behind it."""
    def follow(at,tol=.4): return A_(lambda t:at(-44-40*tug(t),272+20*tug(t),tug(t)),tol)
    return G(S.paint(follow(lambda x,y,e:[(-58,226),(x-14,y-20),(x-6,y+10),(x+30,y+16),(26,292),(60,264),(56,230)]),"scarf"),
        D(follow(lambda x,y,e:[(-50,224),(x+4,y-16),(x+12,y-5),(x+36,y-5+3*e),(18,254+12*e),(48,228)]),P["feather"][1],S.line,3),
        D(follow(lambda x,y,e:[(x+2,y+3),(x+32,y+7),(20,274+8*e),(50,248)]),None,P["scarf"][1],2.6,closed=False))
def nervous_laugh():
    tug=add(span(12,24,52,64),span(114,126,152,166)); gulp=span(86,94,98,108)
    gaze=track((0,(-8,0)),(22,(-8,0)),(28,(8,0)),(52,(8,0)),(58,(-8,0)),(84,(-8,0)),(92,(0,-1)),(112,(0,-1)),(118,(8,-1)),(152,(8,-1)),(160,(-8,0)),(180,(-8,0)))
    A=Nervous(left=False,fright=lambda t:.8,gaze=gaze,grin=lambda t:.24+.4*tug(t)-.14*gulp(t),brow=lambda t:26,browo=lambda t:1,lid=blinks(92),yaw=lambda t:.22*gaze(t)[0],
        headr=lambda t:.35*gaze(t)[0]+5*tug(t),headp=lambda t:(8*tug(t),-9*tug(t)+12*gulp(t)),squash=lambda t:1.2*osc(90)(t)+2*tug(t)-4*gulp(t))
    slide=lambda u:100*(sst(0,.2,u)-sst(.75,1,u)); swell=lambda u:100*(sst(-.1,.4,u)-sst(.6,1,u))
    sweat=G(emit(drop(20),20,105,lambda u:(108+5*u,66+92*u),slide),emit(drop(18),95,95,lambda u:(-104-4*u,70+80*u),slide))
    steam=G(*[emit(steam_puff(w),start+lag,46,lambda u,dx=dx:(-78-dx*u,258-76*u),swell) for start in (18,42,120) for w,lag,dx in ((24,0,104),(16,6,60))])
    return G(perform(A,G(open_scarf(tug),smiling_head(A),sweat)),gripping_arm(A,tug),steam)
V=[("idle","Idle",idle),("waving","Waving",B.cel),("jumping","Jumping",jumping),("failed","Failed",failed),("waiting","Waiting",waiting),("running","Working",running),("review","Reviewing",review),
   ("running-right","Running right",run_right),("running-left","Running left",lambda:mirror(run_right())),("look-around","Looking around",look_around),
   ("frozen","Frozen",frozen),("sneezing","Sneezing",sneezing),("blizzard","Blizzard",blizzard),("snowman","Snowman",snowman),("cool","Cool",cool),
   ("thank-you","Thank you",thank_you),
   ("thumbs-up","Thumbs up",thumbs_up),("skeptical","Skeptical",skeptical),("crying","Crying",crying),
   ("heart-eyes","Heart eyes",heart_eyes),("blown-kiss","Blowing a kiss",blown_kiss),("skywriting","Skywriting",skywriting),("laughing","Laughing",laughing),
   ("jackhammer","Jackhammer",jackhammer),("road-works","Road works",road_works),("nervous-laugh","Nervous laugh",nervous_laugh)]
