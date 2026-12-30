"""Paired front and reverse cuts. One motif links a waystation to its jewel."""
from __future__ import annotations

from dataclasses import dataclass
from math import cos, sin, tau

from bench import SIDES, dot
from fittings import rim
from geo import FRONT, block, face, outline, pivot, place, rod
from pigment import BRASS, BRONZE, GILT, HEART


@dataclass(frozen=True)
class Element:
    lobes: int
    base: str
    enamel: str
    glass: str
    foil: str
    energy: str
    skin: tuple[tuple[float,float],...]
    glint: tuple[tuple[float,float],...]


# Profile points are in millimetres in the common radial frame.
TIDE = Element(3,"Metal_163a55","Ceramic_1669a8","Glass_0d9bc0","Ceramic_b2e8e1","Glow_63eaff",
               ((-23,23),(-25,31),(-21,42),(-13,49),(-1,52),(10,49),(17,42),(18,35),(13,32),
                (9,39),(3,41),(-5,39),(-7,34),(0,27)),
               ((-16,35),(-13,44),(-4,49),(7,47),(-5,45),(-12,40)))
EMBER = Element(4,"Metal_412131","Paint_b82f18","Glass_e05518","Brass_ffb33f","Glow_ff9335",
                ((-14,24),(-16,39),(-9,36),(-5,45),(-1,53),(7,47),(13,32),(8,26),(8,38),
                 (2,32),(0,24),(-6,32),(-8,26)),
                ((-6,37),(0,49),(4,45),(8,37),(1,41),(-1,36)))
GALE = Element(3,"Metal_242952","Paint_3249ac","Glass_5583ef","Metal_baebff","Glow_9dccff",
               ((-26,17),(-24,28),(-9,48),(3,53),(0,43),(13,43),(27,25),(7,30),
                (10,23),(-1,26),(-6,38),(-4,29)),
               ((-12,33),(-3,45),(0,49),(-2,41),(11,41),(20,30),(7,37),(-4,37)))
GLIMMER = Element(6,"Metal_322151","Paint_633593","Glass_bd6aed","Metal_ecceff","Glow_f0a9ff",
                  ((-15,25),(-8,35),(-4,39),(0,54),(5,40),(8,35),(15,25),(0,30)),
                  ((-4,35),(0,48),(4,35),(0,31)))
GROVE = Element(5,"Metal_134543","Paint_3b7638","Glass_70a741","Leaf_afd968","Glow_b7ff66",
                ((-14,25),(-15,35),(-9,45),(4,51),(13,51),(12,41),(6,29),(0,25)),
                ((-10,35),(-6,42),(8,49),(1,41),(0,31),(-3,37)))
ELEMENTS = {"Tide":TIDE,"Ember":EMBER,"Gale":GALE,"Glimmer":GLIMMER,"Grove":GROVE}
MM = .001


def _band(points,y,d,c):
    outline([(x*MM,z*MM) for x,z in points],y*MM,d*MM,c)


def _cut(element,s):
    # Faceted apices and alternating tones remain visible in profile.
    n = element.lobes*(3 if element.lobes<4 else 2)
    def loop(h,r,phase):
        return [(r*MM*cos(tau*i/n+phase),-s*h*MM,r*MM*sin(tau*i/n+phase)) for i in range(n)]
    rows = [loop(0,22.6,0),loop(7.3,21.3,0),loop(12.5,14.1,tau*.5/n),loop(14.4,9.6,tau*.5/n)]
    for i in range(n):
        a,b,c,d = (row[i] for row in rows)
        e,f,g,h = (row[(i+1)%n] for row in rows)
        for poly,tone in (([a,e,f,b],element.base),([b,f,c],element.enamel if i%2 else element.glass),
                          ([f,g,c],element.glass if i%3 else element.foil),([c,g,h,d],element.enamel),
                          ([d,h,(0,-s*.019,0)],element.energy if i%3 else element.foil)):
            face(poly if s>0 else poly[::-1],tone)
    rim((0,-s*.0142,0),.0111,.0014,.0017,GILT,FRONT,n)


def _boss(e,s):
    _band(e.glint,-s*6.7,2.4,e.foil)
    for x,z,r in ((0,29,3.05),(-6.1,28.3,.99),(6.1,28.3,.99)):
        dot((x*MM,-s*.0084,z*MM),r*MM,BRONZE if r>2 else GILT,s*FRONT,.0026)
    dot((0,-s*.011,.029),.0019,e.glass,s*FRONT,.0012)
    # A short polished arris divides each radial engraving.
    p,q = e.skin[1],e.skin[3]
    if e is GROVE:
        p,q = (-7,30),(7,47)
    elif e is GLIMMER:
        p,q = (0,35),(0,47)
    elif e is EMBER:
        p,q = (-6,35),(-2,45)
    elif e is GALE:
        p,q = (-11,33),(-2,45)
    else:
        p,q = (-16,35),(-11,44)
    rod((p[0]*MM,-s*.008,p[1]*MM),(q[0]*MM,-s*.008,q[1]*MM),.00115,GILT,5,tip=.0005)


def wreath(e,both=True):
    rim((0,0,0),.032,.0085,.0113,e.base,FRONT,24)
    for s in SIDES if both else (1,):
        rim((0,-s*.0065,0),.0334,.00195,.0037,HEART,FRONT,24)
        rim((0,-s*.007,0),.0251,.0016,.003,GILT,FRONT,24)
    for i in range(e.lobes):
        with place(rot=(0,i*tau/e.lobes,0)):
            _band(e.skin,0,8.4,BRASS)
            # A recessed enamel island bounded by a polished rim.
            inset = [(x*.854,35+(z-35)*.875) for x,z in e.skin]
            _band(inset,0,11.2,e.enamel)
            for s in SIDES if both else (1,):
                _boss(e,s)


def jewel(e):
    with pivot("Rim",(0,0,0)),block("Carved bronze and glaze"):
        wreath(e)
    with pivot("Core",(0,0,0)),block("Star-cut mineral"):
        for s in SIDES:
            _cut(e,s)
    return {}
