"""Signal pan. The wick, oil and ash remain visible in the unlit state."""
from math import cos, sin, tau

from bench import (BLUE, BRASS, BRONZE, GOLD, IRON, JADE, OAK, OLD, PINE, RED, SHALE, SIDES, TAR, dot,
                   rhombus)
from fittings import HEMP, ROPE, rim
from geo import (UP, V, X, U, beam, block, box, locator, outline, pick, pipe, pivot, place, ring, rod,
                 sweep, turned)

HUE = ("Glow_ff6c20","Glow_ff8b26","Glow_ffe77b","Glow_ffac42")


def _base():
    with block("Cistern and feed"):
        turned((0,0,0),[(0,.361),(.074,.361),(.096,.337),(.152,.315),(.178,.284)],
               SHALE[3],10,smooth=False)
        turned((0,0,0),[(.17,.264),(.199,.259),(.279,.173),(.584,.149),(.652,.249)],
               JADE,10,smooth=False)
        for z,r,h,col in ((.091,.347,.032,BRONZE),(.18,.276,.036,OLD),(.261,.197,.025,BRASS),
                          (.522,.177,.046,OLD),(.574,.21,.023,GOLD)):
            rod((0,0,z),(0,0,z+h),r,col,12)
        for i in range(5):
            with place(rot=tau*i/5):
                outline([(-.068,.571),(-.041,.289),(0,.233),(.041,.289),(.068,.571),(0,.63)],
                        -.166,.044,BLUE)
                rhombus(0,-.192,.444,.033,.084,BRASS)
                dot((0,-.199,.546),.019,GOLD)
                pipe([(0,-.252,.164),(0,-.314,.223),(0,-.333,.604),(0,-.397,.719)],.037,BRONZE,6)
                pipe([(0,-.21,.151),(0,-.287,.258),(0,-.289,.344),(0,-.232,.392),(0,-.158,.393)],
                     .019,BRASS,6)
                box((0,-.316,.656),(.11,.079,.066),BRASS)
    with block("Refill plug"):
        rod((.103,0,.335),(.273,0,.335),.062,OLD,10)
        rod((.263,0,.335),(.296,0,.335),.071,IRON,8)
        ring((.288,0,.335),.066,.012,GOLD,X,12,5)
        beam((.306,-.059,.335),(.306,.059,.335),.018,RED)


def _basin():
    with block("Bronze fire basket"):
        turned((0,0,0),[(.584,.208),(.667,.351),(.756,.424),(.839,.443),(.89,.461),
                        (.902,.395),(.819,.36),(.712,.318),(.655,.187)],IRON,18)
        rim((0,0,.737),.423,.032,.051,OLD,UP,18)
        rim((0,0,.875),.463,.046,.055,BRASS,UP,18)
        rim((0,0,.886),.473,.026,.017,GOLD,UP,18)
        for i in range(18):
            with place(rot=(i+.5)*tau/18):
                outline([(-.078,.844),(.078,.844),(.061,.732),(0,.673),(-.061,.732)],
                        -.414,.046,JADE if i%2 else BRONZE)
                dot((0,-.437,.798),.019,GOLD)
        for s in SIDES:
            rod((s*.412,0,.789),(s*.497,0,.789),.043,OLD)
            ring((s*.503,0,.726),.096,.018,BRASS,X,16,6)
        # Seven brass notches reflect firelight without using a glow material.
        for i in range(-3,4):
            with place(rot=i*.201):
                rhombus(0,-.467,.87,.034,.053,BLUE,.021)
                rhombus(0,-.481,.87,.019,.029,GOLD,.018)
    with block("Black oil and rush wicks"):
        rod((0,0,.788),(0,0,.844),.377,"Glass_753413",18)
        rim((0,0,.856),.296,.023,.077,OLD,UP,16)
        for i in range(12):
            with place(rot=tau*(i+.24)/12):
                rod((0,-.334,.839),(0,-.319,.907),.025,HEMP,6,tip=.014)
                rod((0,-.319,.902),(0,-.321,.922),.015,TAR,6,tip=.009)
        for i in range(6):
            with place(rot=tau*i/6):
                rod((-.155,-.171,.863),(.169,-.108,.938),.048,pick(OAK),8,tip=.037)
                pipe([(-.157,-.169,.867),(-.095,-.178,.929),(.082,-.092,1.003),
                      (.141,-.153,.998)],(.021,.019,.018,.01),ROPE,5)
        for i in range(23):
            a,r,h = U(0,tau),U(.03,.15),U(.946,1.07)
            rod((r*cos(a),r*sin(a),.851),(.047*cos(a),.045*sin(a),h),.014,
                pick((PINE,HEMP,ROPE,ROPE)),5,tip=.005)


def _tongue(x,y,z,h,r,shade):
    phases = ((0,.73,0,0),(.246,1,.12,.11),(.545,.763,-.286,.11),(.751,.383,.105,.16),
              (1,.047,.553,.311))
    n = 7
    sweep([[(x+r*(cos(i*tau/n)*w+dx),y+r*(sin(i*tau/n)*w+dy),z+t*h)
            for i in range(n)] for t,w,dx,dy in phases],shade,smooth=False)


def ember_pan():
    _base()
    _basin()
    with pivot("Flame",(0,0,.858)), block("Exposed flame and embers"):
        _tongue(0,.011,.886,.653,.156,HUE[1])
        for j in range(9):
            with place(rot=tau*j/9):
                _tongue(0,-.158,.889,U(.237,.484),U(.063,.092),HUE[2 if j%3==0 else j%2])
                _tongue(0,-.209,.908,U(.143,.343),.048,HUE[3])
        for i in range(12):
            with place(rot=tau*(i+.24)/12):
                _tongue(0,-.321,.907,U(.091,.152),.036,HUE[(i+1)%4])
        for i in range(13):
            a = U(0,tau)
            p = V((.216*cos(a),.216*sin(a),U(1.168,1.58)))
            rod(p,p+V((.008,-.006,.027)),.011,HUE[2],4,tip=.003)
    locator("Ignite",(0,-.324,.928))
    return {}
