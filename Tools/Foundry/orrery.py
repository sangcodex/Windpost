"""A suspended star crown and a counter-rotating tide almanac."""
from math import cos, sin, tau

from bench import FLAG, SHALE, SIDES, dot, rhombus
from coast import apron, rock
from fittings import rim
from geo import pick, FRONT, UP, X, Y, block, box, locator, outline, pipe, pivot, place, rod, turned
from jewels import GLIMMER
from pigment import BRASS, BRONZE, GILT, OXIDE, SILVER

CENTER = (0,.53,.773)


def _calendar():
    e = GLIMMER
    with pivot("Drive",CENTER),place(CENTER),block("Ecliptic rim"):
        rim((0,0,0),.436,.059,.043,e.base,FRONT,36)
        rim((0,0,0),.441,.016,.058,BRASS,FRONT,36)
        rim((0,0,0),.387,.013,.057,GILT,FRONT,36)
        for i in range(36):
            with place(rot=(0,i*tau/36,0)):
                if i%3:
                    box((0,-.024,.408),(.008,.011,.023),GILT if i%2 else SILVER)
                    continue
                rhombus(0,-.031,.406,.025,.041,BRONZE)
                rhombus(0,-.04,.406,.014,.027,e.glass if i%6 else e.energy)
                dot((0,.024,.406),.012,SILVER,Y)
    with pivot("Meridian",CENTER),place(CENTER),block("Altitude quadrant"):
        rim((0,0,0),.348,.018,.027,SILVER,FRONT,36)
        rim((0,0,0),.329,.011,.046,BRONZE,FRONT,36)
        for sign in SIDES:
            rod((0,0,.312*sign),(0,0,.368*sign),.021,BRASS)
            rhombus(.334*sign,0,0,.037,.047,GILT,.043)
            rhombus(.334*sign,-.025,0,.024,.031,e.enamel,.018)
            dot((.334*sign,-.04,0),.012,e.energy)
        for i in range(12):
            a = (i+.5)*tau/12
            pipe([(.339*sin(a+t),-.019,.339*cos(a+t)) for t in (-.14,0,.14)],
                 .005,e.enamel if i%2 else GILT,5)
    with pivot("Orbit",CENTER),place(CENTER),block("Six-point mount"):
        for i in range(6):
            with place(rot=(0,i*tau/6,0)):
                outline([(x*.0054,z*.0054) for x,z in e.skin],0,.034,BRASS)
                for s in SIDES:
                    outline([(x*.0054,z*.0054) for x,z in e.glint],s*.019,.012,e.energy)
                rod((0,0,.091),(0,0,.212),.014,GILT,6)
                dot((0,-.016,.169),.017,e.enamel)
        rim((0,0,0),.167,.021,.045,e.base,FRONT,24)
        rim((0,0,0),.128,.009,.037,GILT,FRONT,24)
        turned((0,0,0),[(-.118,.019),(-.06,.089),(0,.129),(.073,.074),(.108,.021)],
               e.glass,8,FRONT,smooth=False)
        for s in SIDES:
            turned((0,0,0),[(.064,.079),(.084,.067),(.121,.006)],e.energy,6,FRONT*s,smooth=False)
    locator("North",(0,.53,1.211))


def glimmer():
    e = GLIMMER
    apron(e)
    with block("Sextant frame"):
        for s in SIDES:
            x = s*.539
            rock((x,.39,.03),.13,.269,pick(SHALE))
            rock((x,.23,.03),.105,.233,pick(FLAG))
            pipe([(x,.358,.108),(x,.455,.236),(s*.487,.518,.427),(s*.5,.526,.667),
                  (s*.544,.53,.867)],(.068,.092,.053,.051,.026),e.enamel,8)
            rod((s*.449,.53,.773),(s*.57,.53,.773),.031,BRASS)
            rim((.468*s,.53,.773),.053,.025,.033,OXIDE,X,10)
            for j in range(3):
                dot((s*.505,.47,.555+.039*j),.009,SILVER)
            for z in (.377,.457,.717):
                box((s*.516,.516,z),(.109,.119,.046),BRONZE)
                dot((s*.516,.454,z),.017,GILT)
            turned((s*.544,.53,.83),[(0,.044),(.087,.038),(.17,.002)],e.glass,6,smooth=False)
            rhombus(s*.544,.498,.921,.024,.078,e.energy,.017)
        turned((0,.497,0),[(.011,.178),(.13,.172),(.22,.118),(.266,.199)],e.base,12,smooth=False)
        rim((0,.497,.252),.21,.021,.043,BRASS,UP,16)
        rim((0,.497,.154),.164,.023,.023,GILT,UP,16)
        # The back spindle and flanged stop carry the moving dial.
        pipe([(0,.547,.245),(0,.618,.312),(0,.671,.478),(0,.671,.773),(0,.593,.773)],.028,BRONZE)
        rod((0,.64,.773),(0,.549,.773),.014,GILT,10)
        for s in SIDES:
            pipe([(0,.551,.212),(s*.269,.562,.31),(s*.464,.57,.506)],
                 (.058,.034,.02),e.base,8)
        for s in SIDES:
            # Two rear studs carry the altitude ring without obstructing the dial.
            h = .773+.358*s
            rod((0,.532,h),(0,.682,h),.012,BRASS,8)
            pipe([(0,.682,h),(.193*s,.682,.773+.226*s),(.358*s,.682,.773+.138*s),
                  (.506*s,.577,.773)],(.019,.013,.012,.017),OXIDE,6)
        for i in range(7):
            a = (i-3)*.363
            p = (.185*sin(a),.497-.185*cos(a),.259)
            dot(p,.012,e.energy if not i else SILVER,UP,.022)
    _calendar()
    return {"North":"Drive"}
