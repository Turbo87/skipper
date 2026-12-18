"""Skipper traced from the original idle sprite. Points are in pixels of a 5.2x sprite enlargement."""
from rig import *
Z=.43
def X(x): return (x-390)*Z
def Y(y): return y*Z+24
def q(pts): return [(X(p[0]),Y(p[1]),*p[2:]) for p in pts]
def E(x,y,rx,ry): return el(X(x),Y(y),rx*Z,ry*Z)
PAL=dict(leather=("#7c4620","#552b11","#a5662f"),vest=("#63351a","#44210e","#8a5028"),feather=("#272c30","#15191c","#434b50"),
 white=("#fbf2e2","#e2cba6","#ffffff"),beak=("#f68b14","#c95d0b","#ffb84d"),brass=("#e6a932","#9c6112","#ffe28a"),lens=("#38424d","#232b34","#929ca8"),
 fur=("#d5a868","#a97a41","#efcd9a"),scarf=("#f6e5b9","#d3b47f","#fff7dd"),mouth=("#7d1f1c","#541010","#c9584a"))
class Style:
    def __init__(s,w,line="#1c0f09",pal=None,soft=False,rich=False,simple=False,head=1.0): 
        s.w,s.line,s.pal,s.soft,s.rich,s.simple,s.head=w,line,{**PAL,**(pal or {})},soft,rich,simple,head
    def paint(s,g,role,sh=(),hi=(),w=None):
        b,d,h=s.pal[role]
        base=D(g,grad(g,[mix(b,h,.8),b,d],True) if s.soft else b)
        line=mix(d,s.line,.6) if s.soft else s.line
        if not (sh or hi or s.soft): return D(g,b,line,w or s.w)
        return G(base,*[D(x,d,o=55 if s.soft else 100) for x in sh],*[D(x,h,o=55 if s.soft else 100) for x in hi],D(g,None,line,w or s.w))
    def pipe(s,pts,role="leather",tone=2,w=2.6,o=100): return D(q(pts),None,s.pal[role][tone],w*(1.35 if s.simple else 1),o=o,closed=False)
    def crease(s,pts,w=2,role="leather"): return D(q(pts),None,s.pal[role][1],w,closed=False)
def fringed(x,y,ln,w0,w1,amp,ph,teeth):
    """Hanging scarf end with cut fringe and its fold lines, all riding one wave."""
    def frame(t,f):
        d=amp*f*f*math.sin(TAU*(t/90-f*.5-ph)); return x+ln*f*.1+d, y+ln*f, (w0+(w1-w0)*f)/2
    def outline(t):
        L_,R_=[],[]
        for f in (0,.28,.55,.8):
            cx,cy,w=frame(t,f); L_.append((cx-w,cy)); R_.append((cx+w,cy))
        end=[]
        for i in range(teeth):
            for u,f in ((i+.08,1),(i+.86,1.01),(i+1,.84)):
                if i==teeth-1 and f==.84: continue
                cx,cy,w=frame(t,f); end.append((cx-w+2*w*u/teeth,cy,1))
        return L_+end+R_[::-1]
    def fold(u,a,b): return F(lambda t:[(lambda c:(c[0]+c[2]*u,c[1]))(frame(t,a+(b-a)*i/3)) for i in range(4)],6)
    return F(outline,6),[fold(-.35,.1,.5),fold(.3,.04,.62)]
BL=[(0,0),(22,1),(27,0),(92,1),(97,0),(150,1),(155,0),(180,0)]
LID=K([(0,0),(22,100),(27,0),(92,100),(97,0),(150,100),(155,0),(180,0)],hold=True)
LIDO=K([(t,100-100*v) for t,v in BL],hold=True)
def lids():
    ks=[(0,(100,100))]
    for a in (22,92,150): ks+=[(a-3,(100,100)),(a,(100,14)),(a+5,(100,14)),(a+9,(100,100))]
    return K(ks+[(180,(100,100))])
def eye(S,x,rx):
    c=(X(x),Y(326)); k=Z
    ball=G(D(el(0,0,rx*k,53*k),"#ffffff",mix(S.pal["white"][1],S.line,.35),1.6),
        D(el(1.5,2,(rx-13)*k,43*k),"#0b0a0c"),D(el(1.5,11,(rx-22)*k,20*k),"#3b4249"),D(el(1.5,7,(rx-24)*k,20*k),"#0b0a0c"),
        D(rc(3.5,-6,13*k,27*k,5*k),"#ffffff"),*([D(el(-3,11,2),"#ffffff",o=80)] if S.simple else []),
        D([(-rx*k,-2),(-rx*k*.62,-44*k),(0,-56*k),(rx*k*.62,-44*k),(rx*k,-2)],None,S.line,2.8 if not S.simple else 4.5,closed=False))
    shut=D([(-rx*k,-1),(-rx*k*.5,6),(rx*k*.5,6),(rx*k,-1)],None,S.line,4 if not S.simple else 6,closed=False)
    return G(G(ball,s=lids(),o=LIDO),G(shut,o=LID),p=c)
def turn(d,goggles=False): return F(lambda t:(d*(.5*osc(180,.05)(t)-.9*env(t)),0),6)
def beak_part(S,talk):
    P=S.pal
    up=q([(343,401),(372,366),(416,341),(452,360),(476,399),(445,417),(410,423),(374,416)])
    lo=q([(350,400),(410,421),(470,399),(448,434),(411,448),(374,434)])
    opn=lambda a:F(lambda t:a*env(t)*(.75+.25*osc(30,.1)(t)),3)
    jaw=G(D(q([(356,398),(410,400),(464,398),(444,440),(411,452),(378,440)]),P["mouth"][0],S.line,S.w*.8),s=F(lambda t:(100,60+62*talk(t)),3),a=(X(410),Y(398)))
    lower=G(S.paint(lo,"beak",sh=[lo],w=S.w*.85),p=F(lambda t:(0,11*talk(t)),3))
    return G(D(q([(350,425),(410,456),(475,420),(462,452),(412,470),(368,452)]),P["white"][1],o=70),jaw,lower,
        S.paint(up,"beak",sh=[q([(343,401),(374,416),(410,423),(445,417),(476,399),(456,395),(410,405),(364,397)])],hi=[q([(384,374),(414,352),(432,360),(418,376),(396,388)])]))
def gog(S,x,y,rx,ry,r):
    P=S.pal
    lens=el(0,-3,rx*.77*Z,ry*.68*Z)
    return G(S.paint(el(0,0,rx*Z,ry*Z),"brass",sh=[[(-rx*Z*.98,2),(-rx*Z*.7,ry*Z*.62),(0,ry*Z*.82),(rx*Z*.7,ry*Z*.62),(rx*Z*.98,2),(rx*Z*.72,ry*Z*.78),(0,ry*Z*.99),(-rx*Z*.72,ry*Z*.78)]],
        hi=[[(-rx*Z*.9,-4),(-rx*Z*.6,-ry*Z*.72),(0,-ry*Z*.93),(rx*Z*.5,-ry*Z*.8),(0,-ry*Z*.84),(-rx*Z*.56,-ry*Z*.62)]]),
        S.paint(lens,"lens",sh=[[(-rx*Z*.74,2),(0,8),(rx*Z*.74,2),(rx*Z*.45,ry*Z*.55),(0,ry*Z*.64),(-rx*Z*.45,ry*Z*.55)]],w=S.w*.6),
        G(D([(-17,9,1),(3,-20,1),(13,-18,1),(-8,12,1)],P["lens"][2],o=75),D([(0,12,1),(18,-13,1),(21,-9,1),(5,12,1)],P["lens"][2],o=50),s=(rx*1.28,ry*1.2),p=F(lambda t:(3*osc(180,.1)(t)-2*env(t),0),6)),
        p=(X(x),Y(y)),r=r)
def head(S,A=None):
    P=S.pal; turn=A.turn if A else globals()["turn"]; talk=A.talk if A else (lambda t:env(t)*(.75+.25*osc(30,.1)(t)))
    shell=q([(385,18),(470,32),(560,88),(604,165),(612,260),(618,340),(622,405),(664,474),(650,498),(612,492),(560,440),(390,470),(215,440),(135,494),(95,502),(76,480),(112,405),(112,330),(120,250),(120,190),(142,128),(205,68),(300,24)])
    dome=G(S.paint(shell,"leather",sh=[q([(560,88),(604,165),(612,260),(618,340),(622,405),(664,474),(650,498),(618,470),(590,400),(580,290),(570,190),(530,110)]),q([(112,405),(76,480),(95,502),(135,494),(165,450),(130,462),(112,455)])],
        hi=[q([(150,135),(205,78),(260,48),(225,82),(175,140)])] if not S.simple else [q([(165,125),(225,62),(310,34),(240,78),(185,138)])]),
        S.crease([(368,24),(392,55),(404,95)],3),S.pipe([(376,24),(400,55),(412,92)],w=1.6),S.crease([(404,128),(410,192)],3),
        S.crease([(135,215),(240,180),(405,172),(540,178),(604,205)],2.4))
    cup=lambda x,rx,ry:G(S.paint(E(x,335,rx,ry),"leather"),D(E(x,335,rx*.66,ry*.7),P["leather"][1]),D(E(x-rx*.06,331,rx*.5,ry*.56),P["leather"][0]),*([D(E(x-rx*.15,312,rx*.25,ry*.16),P["leather"][2],o=70)]))
    rim=q([(112,486),(160,424),(184,330),(226,250),(305,204),(395,194),(490,203),(552,250),(586,328),(603,412),(642,482)])
    opening=q([(395,200),(495,210),(555,255),(585,335),(592,430),(545,490),(470,516),(390,524),(300,514),(225,486),(182,430),(188,335),(228,255),(300,210)])
    face=S.paint(opening,"feather",hi=[] if S.simple else [q([(330,222),(395,214),(450,222),(420,236),(370,236)])])
    mask=q([(404,362),(384,312),(358,258),(310,236),(258,260),(228,325),(212,395),(228,452),(285,496),(390,516),(495,498),(553,452),(572,392),(560,322),(532,262),(492,236),(452,256),(432,305)])
    m=G(D(mask,P["white"][0]),
        D(q([(228,452),(285,496),(390,516),(495,498),(553,452),(572,392),(540,440),(480,474),(390,488),(300,476),(240,436)]),P["white"][1],o=45 if S.soft else 75),D(q([(250,478),(300,502),(390,516),(495,498),(548,460),(520,482),(470,498),(390,505),(310,496)]),P["white"][1],o=60) if S.soft else None)
    beak=G(beak_part(S,talk),p=turn(5))
    strap=G(S.paint(q([(116,188),(172,150),(182,206),(118,246)]),"vest"),S.paint(q([(592,150),(611,180),(614,232),(588,202)]),"vest"),
        S.paint(q([(164,146),(188,140),(198,192),(172,200)]),"brass",w=S.w*.8),S.paint(q([(580,146),(602,146),(606,196),(586,192)]),"brass",w=S.w*.8))
    gg=G(strap,S.paint(rc(X(389),Y(112),82*Z,30*Z,3),"brass",sh=[rc(X(389),Y(121),78*Z,10*Z,2)]),gog(S,268,120,82,74,-10),gog(S,510,122,80,73,14),p=turn(2,True))
    trim=G(D(rim,None,S.line,13*1.0+S.w,closed=False),D(rim,None,P["leather"][0],12,closed=False),D([(x-.5,y-3) for x,y in rim],None,P["leather"][2],2.4,o=90,closed=False))
    stitches=G(*[S.pipe([(a,b),(a+c,b+d)],w=1.8,o=85) for a,b,c,d in [(150,232,14,-5),(180,222,14,-4),(212,214,14,-3),(570,212,12,4),(592,220,9,4)]]) if S.rich else None
    tex=G(*[D(q(p),None,P["leather"][2],5,o=16,closed=False) for p in [[(330,40),(350,62),(345,84)],[(450,48),(478,60)],[(150,270),(160,300)],[(205,205),(260,192)],[(570,235),(590,270)]]]) if S.rich else None
    return G(dome,tex,stitches,cup(129,35,60),cup(617,17,48),face,G(m,*((A.eye(S,X(319),Y(326),47*Z,-1),A.eye(S,X(490),Y(326),42*Z,1)) if A else (eye(S,319,47),eye(S,490,42))),p=turn(3)),beak,trim,gg)
def arm(S,right,r):
    P=S.pal
    if not right:
        sl=[(112,512),(150,496),(188,530),(190,610),(170,700),(142,752),(80,742),(18,712),(24,672),(62,590)]
        cf=[(24,668),(76,692),(143,702),(144,752),(78,744),(16,714)]; hd=[(20,722),(64,738),(112,746),(98,800),(64,836),(34,824),(12,772)]
        sh=[[(160,502),(188,530),(190,610),(170,700),(142,752),(120,746),(140,660),(155,580)]]; hi=[[(58,630),(84,572),(112,530),(96,590),(72,640)]]; pipe=[(30,676),(78,697),(138,707)]; piv=(150,545)
    else:
        sl=[(630,512),(596,498),(572,530),(572,610),(592,700),(616,752),(660,740),(706,712),(700,672),(668,590)]
        cf=[(700,668),(660,690),(614,702),(614,752),(662,742),(709,714)]; hd=[(708,722),(676,734),(626,746),(640,800),(672,832),(698,822),(712,772)]
        sh=[[(668,590),(700,672),(706,712),(672,734),(676,670),(650,590),(630,530)]]; hi=[[(612,560),(628,590),(640,650),(622,610)]]; pipe=[(695,676),(658,696),(620,707)]; piv=(612,545)
    a=(X(piv[0]),Y(piv[1]))
    return G(S.paint(q(hd),"feather",hi=[q([(34,760),(46,758),(50,806),(40,800)])] if not right else [q([(650,762),(660,760),(668,806),(658,800)])]),
        S.paint(q(sl),"leather",sh=[q(x) for x in sh],hi=[] if S.simple else [q(x) for x in hi]),S.paint(q(cf),"leather"),S.pipe(pipe),a=a,r=r,p=a if right else F(lambda t:(a[0]-(19 if S.simple else 11)*env(t),a[1]-3*env(t))))
def foot(S):
    f=q([(205,918),(292,925),(307,975),(290,1000),(268,994,1),(242,1026),(205,1018),(194,996,1),(166,1012),(150,990,1),(124,990),(118,966),(160,940)])
    return G(S.paint(f,"beak",sh=[q([(292,925),(307,975),(290,1000),(268,994,1),(242,1026),(205,1018),(225,1004),(262,975),(280,945)])],hi=[q([(170,955),(205,938),(225,944),(190,968)])]),S.crease([(222,960),(232,992)],2.4,"beak"),S.crease([(180,966),(176,990)],2.4,"beak"))
def body(S,wave_arm,rest_arm,feet=True):
    P=S.pal; ft=foot(S)
    rf=G(ft,s=(-100,100),a=(X(372.5),0))
    trunk=q([(390,560),(560,640),(612,780),(606,856),(565,918),(480,946),(390,950),(290,946),(190,918),(138,856),(132,780),(200,640)])
    belly=q([(236,815),(390,805),(545,815),(526,885),(465,934),(390,942),(318,934),(262,888)])
    L_=q([(160,470),(255,515),(306,600),(320,700),(308,838),(215,832),(110,794),(104,748),(138,650),(140,540)])
    R_=q([(604,470),(530,520),(500,610),(494,720),(492,838),(560,832),(614,800),(624,745),(606,650),(618,540)])
    vest=q([(290,540),(490,540),(505,700),(500,822),(392,828),(290,822)])
    tail,folds=fringed(X(462),Y(598),80,32,44,6,.1,5 if not S.simple else 4)
    tex=G(*[D(q(p),None,P["leather"][2],7,o=15,closed=False) for p in [[(170,600),(200,640),(195,670)],[(240,610),(262,650)],[(215,750),(270,755)],[(560,610),(575,640)],[(530,745),(580,740)]]]) if S.rich else None
    fuzz=G(*[D(E(x,y,r,r),P["fur"][k],o=60) for x,y,r,k in [(185,475,7,1),(210,505,6,1),(240,498,7,2),(198,530,6,2),(255,525,6,1),(222,545,5,1),(175,500,5,2),(590,475,6,1),(565,500,6,2),(540,515,6,1),(580,525,5,1),(550,480,5,2)]]) if S.rich else None
    stitch=G(*[S.pipe([(x,y),(x+9,y+3 if x<390 else y-3)],w=1.5,o=90) for x,y in [(130,776),(152,783),(174,789),(196,794),(218,797),(240,799),(262,800),(284,801),(505,800),(527,799),(549,796),(571,790),(593,780)]]) if S.rich else None
    return G(*((ft,rf) if feet else ()),S.paint(trunk,"feather",hi=[] if S.simple else [q([(158,850),(172,842),(205,900),(190,900)])]),
        D(belly,P["white"][0]),
        D(q([(526,885),(465,934),(390,942),(318,934),(262,888),(330,914),(390,920),(460,908)]),P["white"][1],o=70),D(q([(236,815),(390,805),(545,815),(538,846),(390,842),(244,846)]),P["white"][1],o=80),
        wave_arm,rest_arm,
        S.paint(vest,"vest",sh=[q([(290,640),(330,640),(336,740),(328,822),(290,822)]),q([(470,740),(505,740),(500,822),(466,826)])]),
        D(q([(340,590,1),(432,590,1),(390,668,1)]),P["white"][0],S.line,S.w*.8),
        S.pipe([(332,600),(384,676),(436,600)],w=3),D(q([(386,676),(380,822)]),None,S.line,7,closed=False),D(q([(386,676),(380,820)]),None,P["brass"][0],3.4,closed=False),
        S.paint(rc(X(386),Y(700),24*Z,44*Z,2.5),"brass",w=S.w*.7),S.paint(rc(X(381),Y(808),20*Z,28*Z,2),"brass",w=S.w*.6),
        S.paint(L_,"leather",sh=[q([(255,515),(306,600),(320,700),(308,838),(270,836),(284,720),(278,620)]),q([(104,748),(138,650),(140,540),(160,640),(146,740),(150,780),(110,790)])],hi=[] if S.simple else [q([(172,600),(190,570),(212,590),(196,640),(176,650)])]),
        S.paint(R_,"leather",sh=[q([(624,745),(606,650),(618,540),(590,620),(596,740),(560,790),(614,800)])]),tex,
        S.paint(q([(104,750),(160,776),(230,788),(311,790),(307,840),(215,834),(108,796)]),"leather"),S.paint(q([(493,790),(560,785),(625,750),(616,800),(560,834),(492,840)]),"leather"),
        S.pipe([(112,760),(165,784),(232,796),(304,798)]),S.pipe([(499,798),(560,793),(616,764)]),stitch,
        S.pipe([(306,610),(312,700),(301,780)],w=2.4),S.pipe([(506,620),(502,700),(501,780)],w=2.4),
        S.paint(q([(160,728),(178,690),(234,663),(258,682),(242,716),(186,748)]),"leather",hi=[]),S.pipe([(176,722),(188,698),(232,676)],w=1.8),S.paint(E(194,712,12,12),"brass",w=S.w*.6),
        S.paint(q([(538,690),(558,664),(600,688),(615,716),(600,732),(558,714)]),"leather"),S.pipe([(552,688),(562,676),(594,694)],w=1.8),S.paint(E(592,710,10,12),"brass",w=S.w*.6),
        S.paint(q([(262,478),(390,505),(538,474),(526,560),(474,606),(396,614),(328,594),(286,545)]),"scarf",sh=[q([(286,545),(328,594),(396,614),(474,606),(526,560),(470,584),(396,592),(332,574)])]),
        S.crease([(276,520),(340,556),(400,564),(470,546),(530,506)],2.6,"scarf"),S.crease([(300,556),(350,582),(400,586)],2.2,"scarf"),
        S.paint(tail,"scarf"),*[D(f,None,P["scarf"][1],2.4,closed=False) for f in folds],
        S.crease([(424,604),(470,600),(506,586)],3,"scarf"),
        S.paint(q([(146,452),(188,430),(240,462),(290,506),(314,590),(286,560),(250,548),(214,576),(190,552),(160,528)]),"fur",sh=[q([(160,528),(190,552),(214,576),(250,548),(286,560),(314,590),(298,545),(250,528),(212,548),(184,528)])],hi=[q([(184,452),(215,458),(248,488),(220,480)])]),
        S.paint(q([(612,434),(560,452),(514,498),(494,585),(522,562),(552,546),(574,566),(598,538),(612,486)]),"fur",sh=[q([(494,585),(522,562),(552,546),(574,566),(598,538),(574,544),(552,526),(518,542)])]),fuzz)
def skipper(S):
    ab=(0,465); n=(0,Y(505)); sq=lambda t:1.7*osc(90)(t)
    b=body(S,arm(S,False,F(lambda t:118*env(t)+12*env(t)*math.sin(TAU*(t-36)/30)+2.5*(1-env(t))*osc(90,.1)(t),3)),arm(S,True,F(lambda t:-2.5*osc(90,.1)(t)-7*env(t))))
    h=G(head(S),a=n,p=F(lambda t:(n[0],n[1]+2.6*osc(90,.12)(t))),r=F(lambda t:-1.5*osc(180)(t)-4*env(t)+1.5*env(t)*osc(30,.2)(t)),s=(100*S.head,100*S.head))
    return G(G(b,s=(100/S.head**.5,)*2 ,a=ab) if S.head!=1 else b,h,a=ab,p=(0,480),s=F(lambda t:(100-sq(t)*.8,100+sq(t))))
def whiten(n,extra,least):
    if not isinstance(n,dict) or n["ty"]!="gr": return None
    sh=[x for x in n["it"] if x["ty"] in("sh","el","rc")]
    if sh:
        w=max([x["w"]["k"] for x in n["it"] if x["ty"]=="st"]+[0])
        it=sh+[st("#ffffff",w+extra)] if w>=least else None
    else: it=[y for y in (whiten(x,extra,least) for x in n["it"][:-1]) if y]
    return dict(n,it=it+[n["it"][-1]]) if it else None
def cel(): return skipper(Style(4.2))
def rich(): return skipper(Style(3,line="#170b06",soft=True,rich=True))
def bold():
    r=skipper(Style(6,simple=True,head=1.09,pal=dict(leather=("#8a4d22","#633314","#b87436"),vest=("#6c3a1b","#4a240f","#935629"),beak=("#ff9016","#d9680c","#ffc05c"))))
    return G(whiten(r,24,6),r,a=(0,480),p=(8,484),s=(93,93))
V=[("6-traced-cel","Traced, clean cel shading",cel),("7-traced-painted","Traced, painted leather",rich),("8-traced-bold","Traced, bold die-cut",bold)]
