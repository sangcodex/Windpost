"""Lake hardware and cordage shared by the pier, skiff and packet cutter."""
from math import cos, sin, pi, tau
import geo
from geo import X, Y, UP, V, U, pick, ring, rod, turned, box, pipe, frame, ball, block, place, face, sweep, bezier, beam
from palette import IRON, OXIDE, BRASS, DARK_GOLD, PINE, OAK, BRONZE, CEDAR, ESPRESSO

HEMP = 'Fabric_a97943'
TWINE = 'Fabric_d9ac69'
CORD = 'Fabric_816346'
NET = 'Fabric_a89166'
SALT = 'Paint_f2dfb9'
COPPER = 'Metal_b66e38'
SEAL = 'Paint_a52824'
BLUE = 'Paint_285761'
DEEP = 'Paint_1f3b47'
RED = 'Paint_b83829'
SAND = 'Wood_c29563'
WICKER = geo.colors("Wood", "a46d37 bf8a4a c08740 d5a161 a46534")
TAR = 'Metal_36302b'


def disk(center, axis, r, height, color, sides=10):
    p = V(center)
    half = V(axis).normalized() * (height*.5)
    rod(p - half, p + half, r, color, sides)


def rivet(p, axis=UP, r=.016, color=DARK_GOLD):
    tip = V(p)
    axis = V(axis).normalized()
    turned(tip, [(-r*.24, r), (r*.12, r), (r*.35, r*.74), (r*.42, r*.36)],
           color, 7, axis)


def clamp(value, low=0., high=1.):
    return max(low, min(value, high))


def lantern(p, scale=1., flame='Glow_ffce7d'):
    """Hexagonal marine signal lamp with glazed panels, rods and vented roof."""
    with place(p, scale=scale):
        with block("Brass lantern"):
            turned((0,0,0), [(-.262,.097),(-.241,.133),(-.222,.126),(-.179,.093),(-.168,.162),
                              (-.141,.162),(-.122,.137)], OXIDE, 12)
            turned((0,0,0), [(-.167,.165),(-.148,.166),(-.139,.155)], DARK_GOLD, 12)
            turned((0,0,0), [(-.126,.127),(.132,.158)], flame, 6, smooth=False)
            for j in range(6):
                a = j*tau/6
                d = X*cos(a)+Y*sin(a)
                rod(d*.138 - UP*.142, d*.17 + UP*.139,.012,BRONZE,6)
                rivet(d*.142-UP*.149,d,.018)
            turned((0,0,0),[(.112,.164),(.13,.193),(.16,.183),(.226,.079),(.24,.075),(.262,.061),
                             (.298,.061),(.309,.083),(.33,.062),(.35,.014)], OXIDE, 12)
            turned((0,0,0),[(.127,.191),(.143,.198),(.151,.191)], COPPER, 12)
            for j in range(9):
                d = X*cos(j*tau/9)+Y*sin(j*tau/9)
                rod(d*.062+UP*.268, d*.062+UP*.292, .009,TAR,5)
            ring((0.,0.,.377),.048,.009,BRASS, Y, 11,5)
            ring((0.,0.,-.034),.155,.008,BRONZE, UP, 12,4)


def coil(center, r, turns, color=TWINE, thickness=.016, stretch=1.26, opening=.32, loosen=.1):
    """Coil laid flat, unwinding around an open eye."""
    points = []
    c = V(center)
    steps = int(23 * turns)
    for i in range(steps+1):
        t = i/steps
        a = (t * turns + .147)*tau
        radius = r * (opening + t * (1.-opening))
        variation = .008 * sin(3.*a+.32) + t ** 15 * loosen
        p = c + V((cos(a)*(radius + variation), sin(a)*(radius * stretch + variation), thickness*(1. + .1*cos(a))))
        points.append(p)
    pipe(points, thickness, color, 6)


def wrap(p, axis, radius, turns, length, thickness, color=TWINE):
    p = V(p)
    a,b,d = frame(axis)
    n = int(turns * 12)
    points = []
    for i in range(n+1):
        t = i/n
        phi = tau * turns * t
        points.append(p + (a*cos(phi)+b*sin(phi))*radius + d*length*(t-.5))
    pipe(points, thickness, color, 6)


def hawser(a, b, sag, radius=.023, spun=False):
    start, end = V(a), V(b)
    weight = -UP*sag
    points = [start.lerp(end, t) + weight * (4*t*(1-t)) for t in (i/17. for i in range(18))]
    pipe(points, radius, HEMP, 7)
    if spun:
        turns = max(5., (start-end).length / .127)
        n = int(8 * turns)
        for k in range(2):
            strand = []
            for i in range(n+1):
                t = i/n
                center = start.lerp(end,t) + weight * (4*t*(1-t))
                tangent = end-start + weight * (4-8*t)
                x,y,z = frame(tangent,UP)
                phi = tau * t * turns + k * pi
                strand.append(center + (x*cos(phi)+y*sin(phi)) * radius * .88)
            pipe(strand, radius*.238, TWINE if k else CORD, 4, caps=False)


def cleat(center, angle, scale=1.):
    with place(center, rot=angle, scale=scale):
        with block("Cleat feet",.008):
            box((0,0,.024),(.298,.131,.043),IRON)
            for s in [-1,1]:
                beam((s*.064,0,.032),(s*.109,0,.119),.051,BRONZE,.063)
        with block("Cleat horns"):
            pipe([(-.217,0,.175),(-.179,0,.139),(-.097,0,.114),(0,0,.113),(.097,0,.114),(.179,0,.139),(.217,0,.175)],
                 [.014,.022,.028,.031,.028,.022,.014], OXIDE, 10)
            for s in [-1,1]:
                for t in [-1,1]:
                    rivet((s*.114,t*.034,.046),UP,.012,BRASS)


def bucket(p, radius=.199, height=.392):
    """Quarter-sawn staves, two hoops, blackened iron handle and two bail lugs."""
    with place(p):
        with block("Bucket staves"):
            n = 15
            for j in range(n):
                a = (j + .017) * tau / n
                b = (j + .983) * tau / n
                d0 = X*cos(a) + Y*sin(a)
                d1 = X*cos(b) + Y*sin(b)
                rings = []
                for z,r in [(0,radius*.76),(.84*height,radius*.967),(height+U(-.004,.006),radius)]:
                    rings.append([v + UP*z for v in [d0*r,d1*r,d1*(r-.017),d0*(r-.017)]])
                sweep(rings, pick([OAK,SAND,CEDAR,PINE]),smooth=False)
            disk((0,0,.034),UP,radius*.749,.021,ESPRESSO,15)
            for t in (.175,.765):
                r = radius*(.764+.24*t)
                z = t*height
                turned((0,0,z),[(-.021,r),(-.015,r+.004),(.013,r+.008),(.021,r+.004)],IRON,n,smooth=False,caps=False)
            for s in [-1,1]:
                p = X*radius*s + UP*.77*height
                disk(p,X,.031,.026,BRONZE)
                rivet(p + X*.015*s,X*s,.015,BRASS)
            points = [V(((radius+.018)*cos(i*pi/22),.035*sin(i*pi/22),.77*height+radius*1.29*sin(i*pi/22)))
                      for i in range(23)]
            pipe(points,.009,IRON,6)
            pipe(points[9:14],.019,CEDAR,8)


def creel(p, angle, r=.195, h=.365):
    with place(p,rot=angle):
        with block("Willow creel"):
            rings = 16
            count = 23
            def at(j, t, offset=0):
                a = tau * j / count
                radius = r * (.78 + .27 * sin(pi*t) - .11 * t) + offset
                return V((radius * cos(a),radius * 1.29 * sin(a), h * t))
            for j in range(count):
                points = [at(j,k/6) for k in range(7)]
                pipe(points,.007, pick(WICKER),5)
            for k in range(rings):
                c = pick(WICKER)
                for j in range(count):
                    a = .008 if (j+k)%2 else -.008
                    low = (k+.016)/rings
                    high = (k+.937)/rings
                    face([at(j,low,a),at(j+1,low,-a),at(j+1,high,-a),at(j,high,a)],c,True)
            for z in [0.,.065,.925,1.]:
                pipe([at(j,z) for j in range(count)],.0115,CORD,6,closed=True)
            disk((0,0,.04),UP,r*.73,.033,ESPRESSO,14)
            for s in [-1,1]:
                path = bezier((.118,-.085,.306),(.22,-.09,.47),(-.219,.04,.475),(-.117,.08,.306),12)
                pipe([V((v.x,v.y*.34 + s*.13,v.z)) for v in path],.012,HEMP,5)
            for i in range(3):
                dr = V((cos(i*2.4),sin(i*2.4),.0))
                position = dr*r*.26 + UP*h*.87
                ball(position,(.047,.077),'Metal_547e83',8,4,UP+dr*.41)
                sign = dr.cross(UP)
                for s in [-1,1]:
                    face([position+UP*.07,position+UP*.155+sign*.039*s,position+UP*.133+dr*.013], 'Paint_b65339')
