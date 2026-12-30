"""Walkable lake landing, north end to shore, south end to water."""
from math import cos, sin, pi, tau

import details
import geo
from geo import U, UP, V, X, Y, ball, beam, bezier, block, box, face, pick, pipe, place, ring, rod, turned
from palette import BARK, BRASS, BRONZE, CEDAR, DARK_GOLD, ENAMEL, GOLD, GRAIN, HONEY, IRON, OAK, OXIDE, PINE
from nautical import CORD, HEMP, NET, SALT, SAND, TWINE, bucket, cleat, coil, creel, disk, hawser, lantern, rivet, wrap


SEA_BLUE = 'Paint_305a66'
HEMP_EDGE = 'Fabric_b59a71'
POST_X = 1.278
STATIONS = [-2.895, -.965, .965, 2.895]
LAMP = V((-POST_X, STATIONS[0], 2.024))


def support_frame():
    with block("Weathered girders", .014, 2):
        for x in [-1.158,1.158,0]:
            box((x,0,-.222),(.203,6.11,.267), pick(GRAIN))
        for y in STATIONS:
            box((0,y,-.385),(2.796,.232,.164), CEDAR)
            for s in (-1,1):
                beam((s*POST_X,y,-1.33),(s*.29,y,-.364),.124,GRAIN[2],.106,X)
                for dy in (-.94,.94):
                    if abs(y+dy) < 3.09:
                        beam((s*1.249,y,-1.07),(s*1.174,y+dy,-.247),.109,pick(GRAIN),.116)
    with block("Joint plates",.008):
        for s in (-1,1):
            for y in STATIONS:
                for side in (-1,1):
                    box((s*1.234,y+side*.119,-.391),(.184,.023,.151),IRON)
    with block("Tie bolts"):
        for s in (-1,1):
            for y in STATIONS:
                for side in (-1,1):
                    for x in [1.17,1.29]:
                        rivet((s*x,y+side*.136,-.39),Y*side,.024,BRONZE)


def boards():
    n = 31
    pitch = 6.2/n
    ys = []
    with block("Salt-washed landing boards",.008,2):
        for j in range(n):
            y = pitch * (j - n//2)
            ys.append(y)
            width = U(.184,.193)
            h = U(.097,.117)
            x0,x1 = -U(1.403,1.425),U(1.405,1.425)
            a,b = y-width*.5, y+width*.5
            drift = U(-.002,.002)
            poly = [(x0+.028,a),(U(-.65,.19),a+drift),(x1-.022,a),(x1,a+.017),
                    (x1,b-.029),(x1-U(.024,.064),b),(.375,b-drift),(x0+.027,b),
                    (x0,b-.023),(x0,a+.025)]
            geo.prism([(x,y,0.) for x,y in poly],(0.,0.,-h),pick(HONEY+[SAND]))
    with block("Deck fasteners and checks"):
        for i,y in enumerate(ys):
            for s in (-1,1):
                for dy in (-.047,.047):
                    x = s*(1.102+U(-.012,.012))
                    disk((x,y+dy,.001),UP,.015,.0025,IRON,8)
                    rivet((x,y+dy,.0025),UP,.012,pick([BRONZE,IRON]))
            if i%3==1:
                x = U(-.91,.87)
                y += U(-.034,.034)
                phi = U(-.08,.08)
                for j in range(2):
                    r = .013 + .012 * j
                    oval = []
                    for k in range(15):
                        a = k * tau / 15
                        oval.append((x+cos(a)*r*2.88,y+sin(a)*r+cos(a)*r*phi,.0016))
                    pipe(oval,.0016,CEDAR,4,closed=True)
                ball((x,y,.0006),(.014,.0017),CEDAR,9,3)
            if i%4==0:
                x = pick([-1.,1.]) * 1.41
                y += U(-.033,.033)
                face([(x,y,.0019),(x*.766,y+.019,.0019),(x,y+.007,.0019)],BARK)


def landing_posts():
    for j, y in enumerate(STATIONS):
        for s in (-1,1):
            p = V((s*POST_X,y,0))
            with place(p):
                height = .916 if j in (0,3) else .811
                with block("Oak pile"):
                    turned((0,0,0),[(-3.3,.132),(-2.02,.128),(-.69,.137),(.103,.133),
                                     (height-.049,.129),(height-.022,.124),(height,.101)],
                           pick(GRAIN),14,smooth=False,phase=.13)
                    disk((0,0,height),UP,.1,.005, PINE,14)
                    for q in (.03,.063,.086):
                        ring((0,0,height+.003),q,.0017,CEDAR,UP,14,4)
                    for h in [-.61,-.153,.13,height-.151]:
                        turned((0,0,h),[(-.034,.139),(-.024,.143),(.025,.143),(.034,.139)], IRON,14,caps=False)
                        for i in range(4):
                            d = X*cos(tau*i/4)+Y*sin(tau*i/4)
                            rivet(UP*h+d*.144,d,.014,BRONZE)
                    turned((0,0,height-.061),[(-.01,.128),(0,.137),(.024,.133)], DARK_GOLD,14,caps=False)
                with block("Spliced guard rope"):
                    wrap((0,0,.62),UP,.141,3,.123,.022,TWINE)
                    wrap((0,0,.286),UP,.138,1.89,.062,.016,HEMP)
                    for z in (.451,):
                        disk((s*.137,0,z),X,.04,.025, OXIDE,9)
                        ring((s*.173,0,z-.046),.061,.011,IRON,X,14,5)
    with block("Sagging hand lines"):
        for s in (-1,1):
            for i in range(3):
                y,z = STATIONS[i:i+2]
                hawser((s*POST_X,y+.117,.64),(s*POST_X,z-.117,.637),U(.166,.25),.023,True)
                hawser((s*POST_X,y+.13,.303),(s*POST_X,z-.13,.303),U(.119,.179),.016)


def landing_light():
    with place(LAMP):
        with block("Forged lamp pillar"):
            turned((0,0,0),[(-1.112,.109),(-1.073,.144),(-1.042,.143),(-1.031,.107),
                           (-.992,.096),(-.888,.077),(-.838,.058),(-.796,.057),(-.736,.063),
                           (-.414,.059),(-.387,.082),(-.323,.063),(-.29,.109),(-.25,.108)], OXIDE,16)
            for h,r in [(-1.064,.15),(-.827,.076),(-.419,.084),(-.277,.109)]:
                turned((0,0,h),[(-.016,r*.94),(0,r),(.016,r*.94)], BRASS,14)
            for j in range(6):
                with place(rot=j*tau/6):
                    pipe(bezier((0,-.044,-.774),(0,-.117,-.553),(0,-.046,-.53),(0,-.104,-.313),9),
                         .009,BRONZE,6)
        lantern((0,0,0))
        geo.locator('Lens',(0,0,0))
        with block("Landing emblem support",.007):
            box((0,-.106,-.697),(.333,.062,.23),SEA_BLUE)
            for s in (-1,1):
                box((s*.164,-.105,-.697),(.017,.072,.238),GOLD)
        details.seal((0,-.152,-.697),.299,False)


def fishnet():
    """A slack diamond mesh over the outside rail. Alternating cork floats and sinkers."""
    with block("Hanging net"):
        def knot(u,v):
            y = -2.74 + u * 1.59 + .056 * sin(v*pi*1.51+u*5.4) * v
            top = .635 - sin(pi*u) * .211
            drop = (.58 + .251 * sin(pi*u) + .14 * cos(5.21*u)) * v
            x = POST_X + .139 * sin(pi*v) + .126 * v + .077 * cos(u*14 + v*4.6) * v
            return V((x,y,top-drop))
        count = 13
        for i in range(-6,count+7):
            for side in [-1,1]:
                points = []
                for j in range(13):
                    u = (i+side*j*.5) / count
                    if 0. <= u <= 1.:
                        points.append(knot(u,j/12.))
                if len(points)>1:
                    pipe(points,.0046,pick([NET,HEMP]),4,caps=False)
        for v in (0.,1.):
            edge = [knot(i/count,v) for i in range(count+1)]
            pipe(edge,.012, HEMP_EDGE,6)
            for i, point in enumerate(edge):
                if v and i%2==0:
                    rod(point,point-UP*.047,.006,HEMP,5)
                    ball(point-UP*.058,(.021,.026),IRON,7,3)
                if not v and i%2==0:
                    turned(point,[(-.067,.023),(-.051,.041),(.051,.041),(.067,.023)],
                           pick([SAND,SALT,ENAMEL]),10,Y)
                    disk(point,Y,.044,.018, BRONZE,10)
        for u in (0.,1.):
            pipe([knot(u,j/12) for j in range(13)],.013,CORD,6)


def steps():
    with block("Swimming ladder"):
        for x in (-.323,.323):
            path = [V((x,-2.745,0)), V((x,-2.772,-.154)), V((x,-3.11,-.155)),
                    V((x,-3.174,-.216)),V((x,-3.174,-1.81))]
            pipe(path,.039,OXIDE,10)
            disk((x,-2.753,.006),UP,.066,.018,IRON)
            rivet((x,-2.753,.019),UP,.036,BRASS)
        for j in range(6):
            z = -.225-j*.276
            rod((-.34,-3.181,z),(.34,-3.181,z),.027,IRON,10)
            turned((0,-3.181,z),[(-.268,.042),(-.251,.049),(.251,.049),(.268,.042)],OAK,10,X)
            for s in (-1,1):
                disk((s*.277,-3.181,z),X,.05,.028,BRONZE)


def dock():
    support_frame()
    boards()
    landing_posts()
    landing_light()
    fishnet()
    steps()
    cleat((1.075,.384,.001),pi*.5,.907)
    cleat((-1.056,2.235,.001),pi*.5,.901)
    bucket((-1.123,-1.618,.014),.178,.354)
    creel((1.13,1.922,.017),.098,.186)
    with block("Coiled line"):
        coil((1.122,-.126,.005),.146,3.21,TWINE,.013,1.39,.38,.019)
        coil((-1.127,1.65,.005),.167,3.95,HEMP,.015,1.29,.32,.019)
    with block("Line leads to a cleat"):
        pipe(bezier((1.235,.049,.026),(1.126,.19,.025),(1.024,.221,.038),(1.066,.291,.111),10),.013,TWINE,6)
        wrap((1.078,.287,.104),Y,.031,2.45,.075,.012,TWINE)
