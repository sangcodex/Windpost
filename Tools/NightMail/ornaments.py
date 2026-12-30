"""Cast lettering, enamel relief and turned lamp fittings, facing -Y."""
from math import cos, sin, pi, tau

from geo import (UP, FRONT, V, ring, rod, turned, box, pipe, bezier, ball, block, place, outline,
                 prism)
from palette import (BRASS, GOLD, BRONZE, DARK_GOLD, ENAMEL, OXBLOOD, GLOW, SIGN, CHALK, HONEY,
                     LACE)

TEAL = 'Paint_236967'
JUNIPER = 'Paint_164a4b'
DEEP = 'Paint_15333d'
SEAFOAM = 'Paint_4c9290'
CREAM = 'Paint_ffe5ae'
CARMINE = 'Paint_b93628'
VARNISH = 'Paint_842e20'
RUBBER = 'Leather_382427'
CUIR = 'Leather_874722'
TOBACCO = 'Leather_b36a3f'
TAR = 'Metal_292735'
STEEL = 'Metal_77776f'
CLEAN = 'Metal_baa889'
COPPER = 'Metal_bd7040'
FIRE = 'Glow_ffecaa'
TAIL = 'Glow_ff5838'
MINT = 'Glow_84ebc9'


def rounded(width, height, r, steps=4):
    a, b = width*.5-r, height*.5-r
    assert a > 0 and b > 0 and r > 0
    return [(x + r*cos(t), z + r*sin(t))
            for i, (x,z) in enumerate(((a,b),(-a,b),(-a,-b),(a,-b)))
            for t in [(i+j/steps)*pi*.5 for j in range(steps+1)]]


def cap(center, size, r, color, steps=4):
    x,y,z = center
    w,d,h = size
    prism([(x+a, y+b, z-h*.5) for a,b in rounded(w,d,r,steps)], (0,0,h), color)


def trim(width, height, r, y, thickness, color, z=0):
    pipe([(a,y,b+z) for a,b in rounded(width,height,r)], thickness, color, 6, True)


def stud(p, axis=FRONT, size=.015, color=BRASS):
    a = V(axis).normalized()
    rod(V(p)-a*size*.23, V(p)+a*size*.38, size, color, 7, size*.85)


def star(x, y, z, r, color, depth=.005, rays=4, inset=.34):
    points = []
    for i in range(rays*2):
        a = pi*i/rays
        d = r*(1 if i%2 == 0 else inset)
        points.append((x+sin(a)*d,z+cos(a)*d))
    outline(points, y, depth, color)


def wings(p, width, opening=0.26, height=.28, depth=.022, feather_count=4):
    """An asymmetric flight feather with a chased spine, repeated in a fan."""
    with place(p):
        span = width*.5-opening*.5
        with block('Burnished flight feathers'):
            for s in (-1,1):
                for i in range(feather_count):
                    u = i / (feather_count-1)
                    x = opening*.5
                    h = height
                    y = depth*u*.53
                    root = V((s*(x+.05*span*u), y, h*(.055-.33*u)))
                    tip = V((s*(x+span*(1.-.32*u)), y, h*(.67-.96*u)))
                    crest = bezier(root+UP*h*.19, root+V((s*.45*span,0,.19*h)),
                                   tip+V((-s*.14*span,0,-.055*h)),tip,6)
                    heel = bezier(tip, tip+V((-s*.11*span,0,-.36*h)),
                                  root+V((s*.63*span,0,-.14*h)),root-UP*h*.15,7)
                    outline([(a,c) for a,_,c in crest+heel[1:]], y, depth,
                            [BRASS,DARK_GOLD,BRASS,COPPER][i%4])
                    spine = [(a,b-depth*.55,c) for a,b,c in bezier(
                        root,root+V((s*.58*span,0,.028*h)),
                        tip+V((-s*.18*span,0,-.17*h)),tip+V((-s*.074*span,0,-.062*h)),8)]
                    pipe(spine, [depth*k for k in (.29,.27,.27,.24,.21,.18,.16,.12,.055)], GOLD, 5)
                    off = UP*h*.032 - FRONT*depth*.51
                    pipe([v-off for v in crest[1:-1]],depth*.10,CREAM,4)
                stud((s*(opening*.5+span*.1),-.58*depth,.03*height), FRONT, .105*height, GOLD)


def four(p, height, color=CREAM, width=.034):
    """The route mark, readable from either end by orienting the whole sign."""
    with place(p,scale=height):
        with block('Route zero four'):
            path = rounded(.535,.94,.239,6)
            pipe([(x-.365,0,z) for x,z in path], width, color, 8, True)
            for a,b in [((.492,0,.46),(.492,0,-.46)), ((.429,0,.455),(.087,0,-.102)),
                        ((.083,0,-.115),(.659,0,-.115))]:
                rod(a,b,width,color,8)
            for a in [(.492,0,.46),(.492,0,-.46),(.429,0,.455),(.083,0,-.115),(.659,0,-.115)]:
                ball(a,width,color,8,4)


def route_plate(p, scale=1):
    with place(p,scale=scale):
        with block('Blue vitreous route panel',.003):
            outline(rounded(.481,.307,.079),0,.036,DARK_GOLD)
            outline(rounded(.457,.283,.067),-.019,.017,DEEP)
        with block('Beaded rim and corner fixings'):
            trim(.443,.268,.062,-.028,.0062,GOLD)
            trim(.425,.25,.052,-.03,.0026,BRASS)
            for s in (-1,1):
                for t in (-1,1):
                    stud((.17*s,-.028,.090*t),FRONT,.009,CLEAN)
                star(s*.173,-.029,0,.026,GOLD)
        four((0,-.034,0),.179,CREAM,.058)


def letter(p, size=1., color=CREAM, stamp=False):
    with place(p,scale=size):
        with block('Folded letter'):
            outline([(-.192,-.118),(.192,-.118),(.192,.118),(-.192,.118)],0,.013,color)
            outline([(-.192,-.118),(0,.023),(.192,-.118)],-.0085,.005,SIGN)
            outline([(-.192,.118),(0,-.036),(.192,.118)],-.012,.009,LACE)
            for s in (-1,1):
                rod((s*.189,-.013,-.117),(s*.046,-.014,-.006),.0029,HONEY[1],5)
                rod((s*.19,-.017,.117),(0,-.017,-.036),.0038,BRONZE,5)
            turned((0,-.016,-.028),[(0,.033),(.003,.041),(.013,.042),(.017,.035)],
                   CARMINE,15,FRONT)
            ring((0,-.034,-.028),.027,.0039,OXBLOOD,FRONT,14,5)
            star(0,-.034,-.028,.021,GOLD,.002)
            if stamp:
                box((.138,-.017,.069),(.054,.005,.067),TEAL)
                box((.138,-.02,.069),(.042,.003,.056),SEAFOAM)
                star(.138,-.022,.069,.019,CREAM,.002)
                for n in range(3):
                    box((-.128,-.0185,.078-n*.012),(.064-n*.008,.002,.004),BRONZE)


def lens(p, size, glass=GLOW, hood=JUNIPER, sides=20):
    """The location is the illuminated face, not the rear of the housing."""
    with place(p,scale=size):
        with block('Fresnel lens and lamp collar'):
            turned((0,0,0),[(-.82,.52),(-.69,.79),(-.61,.83),(-.26,.95),(-.12,1.0),
                             (-.026,.991),(.035,.918)],hood,sides,FRONT)
            turned((0,0,0),[(-.24,.96),(-.16,1.032),(-.015,1.034),(.102,.923),(.115,.871)],
                   BRASS,sides,FRONT)
            turned((0,0,0),[(.093,.891),(.137,.882),(.158,.836)],TAR,sides,FRONT)
            turned((0,0,0),[(.129,.826),(.18,.825),(.246,.7),(.29,.42),(.316,.12)],
                   glass,sides,FRONT)
            ring((0,-.053,0),.963,.041,GOLD,FRONT,sides,5)
            ring((0,-.279,0),.483,.019,CREAM,FRONT,sides,5)
            for i in range(4):
                a = i*pi*.5+pi*.25
                stud((.936*cos(a),-.088,.936*sin(a)),FRONT,.07,CLEAN)


def bell(center, size):
    with place(center,scale=size):
        with block('Spun bell and clapper'):
            turned((0,0,0),[(-.151,.148),(-.132,.153),(-.118,.145),(-.107,.116),
                             (-.071,.091),(.012,.076),(.048,.068),(.074,.035),(.077,.012)],
                   BRASS,18,caps=False)
            ring((0,0,-.13),.148,.009,GOLD,UP,18,5)
            ring((0,0,-.065),.087,.006,BRONZE,UP,18,5)
            ring((0,0,.106),.042,.012,DARK_GOLD,FRONT,12,5)
            rod((0,0,.077),(0,0,-.164),.013,TAR,8)
            ball((0,0,-.163),.033,BRONZE,10,5)


def dial(center, size, hand_a=pi*.77, hand_b=pi*.32):
    with place(center,scale=size):
        with block('Porcelain dial and stamped bezel'):
            turned((0,0,0),[(-.21,.88),(-.18,.977),(-.08,1.04),(.004,.995),(.028,.93)],
                   BRONZE,32,FRONT)
            rod((0,0,0),(0,-.055,0),.925,CHALK,32)
            ring((0,-.049,0),.938,.055,GOLD,FRONT,32,6)
            ring((0,-.056,0),.711,.012,DARK_GOLD,FRONT,32,4)
            for i in range(24):
                with place(rot=(0,i*tau/24,0)):
                    box((0,-.062,.798),(.052 if i%6==0 else .03,.018,.161 if i%2==0 else .073),
                        ENAMEL if i%6==0 else JUNIPER)
            star(0,-.066,0,.416,DARK_GOLD,.008,8,.22)
            for i, (a,h) in enumerate(((hand_a,.53),(hand_b,.714))):
                with place(rot=(0,a,0)):
                    outline([(-.058,-.128),(-.038,.18),(-.082,h*.71),(0,h),(.082,h*.71),
                             (.038,.18),(.058,-.128)],-.09-.028*i,.028,DEEP)
            stud((0,-.139,0),FRONT,.103,ENAMEL)
