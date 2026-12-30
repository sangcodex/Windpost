"""Stepping stones, worn strata, runic paving and removable stamp seat."""
from __future__ import annotations

from math import cos, pi, sin, tau

from bench import DARK, SALT, SHALE, dot
from fittings import rim
from geo import FRONT, UP, U, block, face, locator, outline, pick, place, rod, sweep, turned
from pigment import BRASS, BRONZE, GILT

STEP = .088
NEST = (-.509,-.331,.351)
CLAY = "Ceramic_e9d8b3"
COAL = "Stone_342d37"
FIR = "Bark_55311f"


def fan(x,y,z,r,mat):
    for i in range(5):
        with place((x,y,z),(0,(i-2)*.425,0)):
            rod((0,0,0),(0,0,r),r*.07,mat,6,tip=r*.17)


def shells(x,y,z):
    for dx,dz,r in ((-.033,0,.021),(.012,-.004,.03),(.016,.037,.016)):
        a = (x+dx,y,z+dz)
        rod(a,(a[0],y-.024,a[2]),r,SALT,6,tip=r*.644)
        dot((a[0],y-.025,a[2]),r*.29,DARK,FRONT,.003)


def rock(p,r,h,tone,n=7,lean=0):
    with place(p):
        shape = [U(.83,1.012)*r for _ in range(n)]
        path = [(cos(tau*i/n),sin(tau*i/n)) for i in range(n)]
        rings = []
        for u,lift in ((0,.89),(.134,1),(.751,.872),(.928,.677)):
            rings.append([(a*shape[i]*lift+lean*u,b*shape[i]*lift,h*u+.037*h*a)
                          for i,(a,b) in enumerate(path)])
        sweep(rings,tone,smooth=False)


def _plate(e):
    with block("Tide steps"):
        turned((0,0,0),[(0,.641),(.026,.677),(.052,.625),(.078,.545)],DARK,24,smooth=False)
        turned((0,0,.075),[(0,.573),(.011,.512)],e.base,24,smooth=False)
        rim((0,0,.08),.496,.015,.0141,BRASS,UP,24)
        rim((0,0,.082),.282,.008,.01,BRONZE,UP,24)
        # Individual radial tiles leave the middle flat and the apron clear for entry.
        for j in range(18):
            a = tau*j/18
            lo,hi = a+.012,a+tau/18-.012
            outline2 = ((lo,.298),(lo,.464),(hi,.464),(hi,.298))
            loop = [(cos(t)*r,sin(t)*r) for t,r in outline2]
            sweep([[(x,y,z) for x,y in loop] for z in (.078,.0867)],pick(SHALE),smooth=False)
            if j in (1,8,12,15):
                # Hairline repairs filled with bronze and worn through at the tips.
                with place((0,0,.08688),a+tau/36):
                    face([(.298,-.021,0),(.365,.021,0),(.358,.027,0),(.332,.006,0)],BRASS)
                    face([(.358,.027,0),(.403,-.026,0),(.365,.021,0)],BRONZE)
                    face([(.358,.027,0),(.381,.06,0),(.351,.02,0)],e.base)
            if j%3==0:
                with place((0,0,.0869),a+tau/36):
                    face([(.323,0,0),(.356,-.013,0),(.445,0,0),(.356,.013,0)],e.foil)
        with place((0,0,.0863),(-pi/2,0,0)):
            # Set flush in the stone, the same radial strokes as the wearable.
            for j in range(e.lobes):
                with place(rot=(0,tau*j/e.lobes,0)):
                    outline([(x*.0046,z*.0046) for x,z in e.skin],0,.00136,e.enamel)
                    outline([(x*.0046,z*.0046) for x,z in e.glint],-.0009,.00067,e.foil)
        rim((0,0,.0857),.143,.011,.002,BRONZE,UP,24)
        rim((0,0,.0857),.116,.004,.0022,e.foil,UP,24)
        rod((0,0,.082),(0,0,.0865),.091,e.base,8)
        # Salt scallops on the sloping face. Seven enamel plugs read from above.
        for j in range(24):
            a = tau*(j+.5)/24
            with place(rot=a):
                length = .058+.021*sin(14*a)
                face([(.671,-.077,.0267),(.653,-.074,.036),(.613,-.073,.0537),
                      (.62,-.079,.0532)],e.base)
                if j%3==0:
                    face([(.648,.014,.039),(.625,length,.051),(.635,.032,.046)],SALT)
        for j in range(7):
            a = (j-3)*.207-pi/2
            with place(rot=a):
                rod((.545,0,.072),(.545,0,.0853),.019,BRONZE,7,tip=.014)
                dot((.545,0,.0852),.010,e.glass if j!=3 else GILT,UP,.002)


def _nest(e):
    x,y,z = NEST
    with block("Receiver stone"):
        rock((x,-.208,.036),.119,.162,pick(SHALE))
        turned((x,-.229,0),[(.061,.103),(.138,.107),(.18,.081),(.326,.069),(.401,.055)],
               e.base,8,smooth=False)
        for h,r in ((.141,.103),(.235,.081),(.253,.077)):
            rod((x,-.229,h),(x,-.229,h+.014),r,BRONZE if h!=.253 else BRASS,10)
        turned((x,-.231,z),[(0,.079),(.028,.089),(.042,.081),(.062,.079),(.08,.071)],
               e.enamel,12,FRONT,smooth=False)
        rim((x,-.304,z),.076,.009,.016,BRASS,FRONT,16)
        # Annular seat surrounds a 0.112 m stamp. The recess behind the crown is open.
        rim((x,-.319,z),.071,.012,.021,BRONZE,FRONT,20)
        rim((x,-.328,z),.069,.008,.009,GILT,FRONT,20)
        for i in range(5):
            a = i*tau/5
            dot((x+.064*sin(a),-.333,z+.064*cos(a)),.0045,e.glass)
    locator("Mount",NEST)


def apron(e):
    _plate(e)
    _nest(e)
    locator("Seat",(0,0,STEP))
