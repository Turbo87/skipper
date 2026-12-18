"""Mood set in the clean cel style: a pose description drives the traced rig."""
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
    size=1; left=right=None; over=(); feet_front=False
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
        return G(ball,D(A_(cover,.25),P["white"][0]),D(A_(line,.25),None,S.line,3.1,closed=False),br,p=(x,y))
# --- bendable arm: rest positions are for the viewer's left side ---------------
SH=(-100,262); REST=(-127,300,-136,330,10)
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
    hand=G(S.paint([(12,2),(27,6),(33,18),(25,25),(13,20)],"feather"),S.paint([(-17,-12),(17,-12),(21,12),(15,35),(3,44),(-11,39),(-20,18)],"feather",hi=[[(-14,6),(-10,6),(-8,28),(-12,24)]]),
        D([(0,22),(1,37)],None,P["feather"][2],2,closed=False),D([(9,20),(9,33)],None,P["feather"][2],2,closed=False),
        p=F(lambda t:(lambda m:(m[0],m[1]))(mid(t,1.0)),5),r=F(lambda t:pose(t)[4],5))
    g=G(hand,S.paint(sleeve,"leather",sh=[F(shade_at,5)]),S.paint(cuff,"leather"),D(pipe,None,P["leather"][2],2.4,closed=False))
    return G(g,s=(-100,100),p=(-4,0)) if side>0 else g
def arms(A):
    out=[]
    for pose,side in ((A.left,-1),(A.right,1)):
        if pose is None: out.append(B.arm(S,side>0,F(lambda t,side=side:-side*2.2*osc(90,.1)(t))))
        elif isinstance(pose,tuple): out.append(B.arm(S,side>0,F(pose[0],3)))
        else: out.append(None)
    return out
def perform(A,head_node=None):
    ab=(0,465); n=(0,Y(505)); al,ar=arms(A)
    limbs={s:limb(p,s) for p,s in ((A.left,-1),(A.right,1)) if callable(p)}
    under=[v for s,v in limbs.items() if s not in A.over]; above=[v for s,v in limbs.items() if s in A.over]
    fl=G(B.foot(S),a=(X(240),Y(930)),r=F(A.footr,4),p=F(lambda t:(X(240),Y(930)+A.footy(t)),4)); feet=G(fl,G(fl,s=(-100,100),a=(X(372.5),0)))
    def hp(t): x,y=A.headp(t); return n[0]+x,n[1]+y+2.2*osc(90,.12)(t)
    hd=head_node or B.head(S,A)
    sitting=lambda g:G(g,p=F(lambda t:(0,A.sit(t)),4))
    H=lambda c:G(c,a=n,p=F(hp,3),r=F(A.headr,3))
    upper=sitting(G(B.body(S,al,ar,feet=False),*under,H(hd),*above))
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
V=[("idle","Idle",idle),("waving","Waving",B.cel),("jumping","Jumping",jumping),("failed","Failed",failed),("waiting","Waiting",waiting),("running","Working",running),("review","Reviewing",review),
   ("running-right","Running right",run_right),("running-left","Running left",lambda:mirror(run_right())),("look-around","Looking around",look_around)]
