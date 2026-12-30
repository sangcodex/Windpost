"""Street joinery, wind-swollen canvas and cast fittings for six small sites."""
import sys
from pathlib import Path

sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path[:0]=[str(HERE),str(HERE.parent/"Architecture"),str(HERE.parent/"Rooms")]
from geo import *
from palette import *
from decor import rose,scroll,panel,lathe_post,lantern_shade,footed_vase,candle
from details import cask,seal,leaf,bloom,bouquet,parcel,apple_basket
from math import sqrt, atan2

WINE="Fabric_9c2e31"
CREAM="Fabric_fbe6b5"
CORD="Fabric_cb9151"
VELVET="Fabric_145769"
JADE="Paint_24605B"
BUTTER="Paint_f4d08a"
MARBLE="Stone_e3c699"
DARK="Metal_25313b"
SEAFOAM="Fabric_568e84"
INK="Paint_263a4b"
VERDIGRIS="Metal_2c6469"
APRICOT="Fabric_e0a04b"


def rivet(p,axis=FRONT,r=.013,mat=BRASS,n=7):
    p=V(p)
    d=V(axis).normalized()
    turned(p,[(0,r),(.007,r*1.09),(.013,r*.677)],mat,n,d)


def rope(p1,p2,sag=.128,width=.012,mat=CORD,n=15):
    a,b=V(p1),V(p2)
    q=[a.lerp(b,t)-UP*(sag*4*t*(1.-t)) for t in [i/n for i in range(n+1)]]
    pipe(q,width,mat,6)
    return q


def wrap(p,d=UP,r=.069,rows=4):
    p=V(p)
    for j in range(rows):
        ring(p+d*(j*.017),r+.003*cos(3*j),.0097,CORD,d,13,5)


def counter(top=.88,w=1.964,d=.788,shade=SEA,plinth=False):
    with block("Joiner's bench - distressed edges",.007):
        for i in range(6):
            y=(i-2.5)*d/6.
            box((0,y,top-.032),(w+U(-.012,.012),d/6.-.004,.064),pick(HONEY))
        for s in [-1.,1.]:
            box((0,s*(d*.5-.064),top-.134),(w-.088,.1,.137),shade)
            box((0,s*(d*.5-.076),.213),(w-.137,.078,.081),CEDAR)
            for k in [-1.,1.]:
                x=s*(w*.5-.139)
                y=k*(d*.5-.099)
                box((x,y,top*.5-.031),(.104,.101,top-.063),pick(GRAIN))
                box((x,y,.052),(.129,.124,.104),DARK)
                beam((x,y,top-.437),(x-.314*s,y,top-.144),.061,BRONZE)
            box((x,0,top-.117),(.126,d-.085,.108),BARK)
        if plinth:
            for i in range(16):
                x=(i-7.5)*(w-.29)/16.
                box((x,-d*.5+.098,.425),((w-.29)/16-.004,.038,.631),shade)
            for h in [.111,.694]:
                box((0,-d*.5+.072,h),(w-.23,.097,.071),BARK)
            for s in [-1.,1.]:
                box((s*(w*.5-.145),.0,.442),(.085,d-.185,.627),OAK)
        else:
            for i in range(5):
                box((0,(i-2)*(d-.15)/5.,.253),(w-.235,(d-.15)/5.-.007,.046),pick(GRAIN))
    with block("Joiner's bench - visible tenons"):
        for side in [-1,1]:
            for h in [.824,.151]:
                rivet(((w*.5-.132)*side,-d*.5+.021,h*top))
            for y in [-.224,0,.224]:
                rivet(((w*.5-.153)*side,y,top),UP,.007,BRONZE)


def posts(h=2.31,shade=SEA):
    with block("Vendors - bent braces",.007):
        for s in [-1.,1.]:
            x=.919*s
            box((x,.313,(h-.14)*.5),(.096,.122,h-.14),OAK)
            box((x,.313,.171),(.139,.153,.342),shade)
            box((x,.313,h-.21),(.132,.14,.134),shade)
            beam((x,.289,h-.612),(x,-.27,h-.479),.063,BARK,.082,X)
            beam((x,.31,h-.541),(s*.491,.31,h-.166),.063,CEDAR,.067,Y)
            beam((x,.486,h-.161),(x,-.481,h-.456),.071,CEDAR,.086,X)
        box((0,.351,h-.229),(2.048,.136,.113),BARK)
        box((0,-.463,h-.412),(2.103,.058,.076),shade)
    with block("Vendors - ferrules and support pegs"):
        for s in [-1.,1.]:
            wrap((s*.919,.313,h-.253))
            wrap((s*.919,.313,.296),rows=3)
            rivet((s*.978,.303,h-.45),X*s,.021)
            rivet((s*.923,-.489,h-.413),FRONT,.024)


def awning(h,palette,sections=12,peaked=False):
    def spot(x,t):
        z=h-.324*t-.089*sin(pi*t)+.014*cos(x*7.2+t)
        if peaked:
            z+=.225*(1.-x*x*.84)
        return V((x,.502-1.045*t,z))
    with block("Canvas - cut panels and brass eyelets"):
        for i in range(sections):
            x1=2.15*i/sections-1.075
            x2=x1+2.15/sections
            dye=palette[i%len(palette)]
            rows=[]
            for j in range(13):
                t=j/12.
                a,b=spot(x1,t),spot(x2,t)
                mid=spot((x1+x2)*.5,t)+UP*(.012*sin(pi*t))
                rows.append((a,mid,b))
            for a,b in zip(rows,rows[1:]):
                for k in [0,1]:
                    face([a[k],b[k],b[k+1],a[k+1]],dye,True)
            if i%2==0 or i==sections-1:
                pipe([row[0] for row in rows],.0044,CREAM,5)
            points=[spot(x1+(x2-x1)*j/8,1) for j in range(9)]
            lip=[p-UP*(.069+.077*sin(j*pi/8)**.66) for j,p in enumerate(points)]
            for j in range(8):
                face([lip[j],lip[j+1],points[j+1],points[j]],dye,True)
            pipe(lip,.0061,CREAM,5)
            if i%2:
                rivet(lip[4]+UP*.031,FRONT,.009,GOLD)
        for s in [-1,1]:
            edge=[spot(s*1.075,t/12.) for t in range(13)]
            pipe(edge,.0117,CORD,6)
            ball(edge[-1],.017,GOLD,8,4)
            rod(edge[0],edge[0]+UP*.054,.017,BRONZE,7)
            ball(edge[0]+UP*.05,.027,GOLD)
        for side in [-1.,1.]:
            points=[spot(.921*side,j/12)-UP*.036 for j in range(13)]
            pipe(points,.023,OAK,7)
            for t in [.1,.92]:
                p=spot(.92*side,t)
                rod(p-UP*.048,p-UP*.151,.023,BRONZE,8)
        if peaked:
            for t in [0.,1.]:
                for s in [-1.,1.]:
                    q=spot(.953*s,t)
                    v=spot(0.,t)
                    beam(q-UP*.077,v-UP*.082,.037,CEDAR)
                pipe([spot(2.1*j/22-1.05,t)-UP*.016 for j in range(23)],.017,OAK,7)


def brass_bowl(p,r,h,mat=BRASS):
    turned(p,[(0,r*.441),(.014,r*.5),(.47*h,r*.871),(.94*h,r),
                (h,r*1.017),(h+.006,r*.954),(.51*h,r*.841),(.114*h,r*.394)],mat,19)
    ring(V(p)+UP*h,r,.0056,GOLD,UP,19,4)


def flask(p,h,tone):
    with place(p,scale=h):
        turned((0,0,0),[(0,.138),(.051,.155),(.494,.164),(.612,.138),
                         (.674,.076),(.696,.057),(.866,.053),(.89,.072),(.942,.068)],tone,12)
        turned((0,0,.924),[(0,.053),(.058,.046),(.076,.036)],PINE,9)
        turned((0,0,.22),[(.0,.165),(.237,.169)],CREAM,12)
        ball((0,-.168,.337),(.071,.014),ENAMEL,8,4,FRONT)


def lantern(p,s=1.):
    q=V(p)
    with block("Marker - suspended lantern"):
        ring(q, .046*s,.009,BRASS,X,13,5)
        lantern_shade(q-UP*.327*s,s)
        rod(q+UP*.04*s,q+UP*.099*s,.009,IRON,7)
