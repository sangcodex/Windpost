"""Copper-trimmed postal packet. All canvas follows a double curved panel grid."""
from math import cos, sin, pi, tau

import details
import geo
from geo import UP, V, X, Y, ball, block, box, face, pick, pipe, place, ring, rod, turned
from palette import BRASS, BRONZE, CEDAR, DARK_GOLD, GOLD, HONEY, IRON, OAK, OXIDE, PINE
from nautical import BLUE, CORD, DEEP, HEMP, RED, SEAL, TWINE, cleat, coil, disk, lantern, wrap
from craft import Clinker, lifering

MAST_Y = -.48
FLAG = V((0., MAST_Y, 5.202))
CANVAS = geo.colors("Fabric","f6ebca eee1bf f5edd5 fbeecd f2e6c9 f6e9cf")
SILK = geo.colors("Fabric","a92f26 bf382c b63326 ce4735 bd332a")
BORDER = 'Fabric_cb9f6e'
BISQUE = 'Paint_ffe4aa'
AZURE = 'Paint_357381'
SEA_GREEN = 'Paint_34696a'


def paperhouse():
    """Small glazed sorting cabin with an arched roof and brass roundels."""
    with block("Painted cabin sides",.019,2):
        box((0,.567,.986),(1.237,1.324,1.199),BISQUE)
        for j in range(9):
            u = -.028 + j*.149
            for s in (-1,1):
                box((s*.632,u,.702),(.043,.146,.526),pick([BLUE,AZURE,SEA_GREEN]))
        for k in [-1,1]:
            x = k*.626
            for z,h in [(.477,.083),(.876,.093),(.961,.064),(1.511,.095)]:
                box((x,.561,z),(.106,1.385,h),OAK)
            for y in (-.082,.371,.766,1.205):
                box((x,y,1.013),(.093,.082,1.156), CEDAR)
    with block("Window casements",.006):
        for s in [-1,1]:
            x = s*.632
            for j in range(3):
                cy = .148+j*.421
                box((x,cy,1.241),(.048,.352,.476),'Glass_698283')
                for z in [.998,1.341,1.472]:
                    box((x+s*.031,cy,z),(.035,.361,.027),PINE)
                box((x+s*.031,cy,1.166),(.028,.018,.327),OAK)
            if s > 0:
                for k in range(4):
                    x0 = (k-1.5)*.266
                    box((x0,-.111,1.237),(.251,.041,.422),'Glass_8a8268')
                    box((x0-.13,-.137,1.237),(.027,.042,.484),CEDAR)
            box((s*.549,-.136,1.237),(.048,.047,.472),CEDAR)
            box((s*.29,-.137,1.457),(.588,.057,.047),PINE)
            box((s*.29,-.146,1.023),(.559,.071,.077),OAK)
            box((s*.441,1.228,1.191),(.246,.027,.467),'Glass_767a69')
            box((s*.441,1.26,1.452),(.315,.064,.053),CEDAR)
            box((s*.441,1.26,.947),(.315,.064,.053),CEDAR)
        for j in range(7):
            box(((j-3)*.077,1.247,.971),(.073,.061,1.089),pick(HONEY))
        for x in (-.308,.308):
            box((x,1.276,1.01),(.058,.073,1.133),CEDAR)
    with block("Door portlight"):
        disk((0,1.289,1.237),Y,.165,.049,IRON,20)
        disk((0,1.314,1.237),Y,.135,.024,'Glass_5e7f8b',20)
        ring((0,1.335,1.237),.147,.018,BRASS,Y,24,7)
        ball((.189,1.305,.955),.029,GOLD,8,4)
        for s in [-1,1]:
            for j in range(3):
                p = V((s*.681,.148+j*.421,.707))
                disk(p,X,.106,.023,IRON,18)
                disk(p+X*s*.017,X,.079,.018,'Glass_455c6e',16)
                ring(p+X*s*.025,.091,.013,BRASS,X,18,6)
    with block("Coopered cabin roof",.009):
        for k in range(12):
            a = k/12.
            p = -.72+a*1.44
            q = p+.12-.003
            h0 = 1.558+.125*(1.-(p/.72)**2)
            h1 = 1.558+.125*(1.-(q/.72)**2)
            geo.prism([(p,-.242,h0),(q,-.242,h1),(q,1.334,h1),(p,1.334,h0)],-UP*.068,
                      pick([BLUE, AZURE, SEA_GREEN]))
        for j in [-1,1]:
            box((j*.715,.55,1.517),(.066,1.592,.115), CEDAR)
    with block("Cabin trim"):
        for y in [-.242,1.326]:
            points = [V((u*.747,y,1.519+.135*(1.-u*u))) for u in (k/12.-1. for k in range(25))]
            pipe(points,.049,OAK,9)
            pipe([p+UP*.037 for p in points],.017,BRASS,7)
        for s in [-1,1]:
            rod((s*.737,-.222,1.513),(s*.737,1.309,1.513),.023,DARK_GOLD,8)
            lifering((s*.735,.544,.86),X*s,.145)
    with place((0,-.16,.78)):
        details.seal((0,0,0),.43,True)


def main_surface(u,v):
    bay = (.047 + .28 * sin(pi*v)) * sin(pi*u) + .006 * sin(pi*u*8.0) * sin(pi*v)
    return V((.054+u*(.111+.041*v)+bay,
              -.356+u*(2.57-.918*v),
              1.887+.078*u+(2.2+.688*u)*v + .032*sin(pi*u)*cos(pi*v)))


def jib_surface(u,v):
    width = 2.125*(1-v)+.033
    return V((-.036-.371*(1.-v)**.52*sin(pi*u)*(.82+.12*sin(pi*v))-.256*(1-u)*(1-v),
              -.617-width*(1-u),1.117+3.599*v+.56*u*(1-v)+.063*sin(pi*u)*(1-v)))


def flag_surface(u,v):
    taper = .371*(1.-abs(2*v-1.)) * u**3
    return FLAG + V((.108*sin(u*2.*pi+v*.48)*u+.214*u,
                     .062 + 1.31*u-taper,-.22+.446*v+.079*sin(4.27*u)*u-.096*u))


def panel(name, surface, shadeset, nu, nv, thickness, red_border=False):
    """Pair front and rear skins with stitched edges to preserve cloth from every direction."""
    with block(name):
        skins = []
        for sign in [-1,1]:
            shift = X*sign*thickness*.5
            start = geo.buf.points(surface(i/nu,j/nv)+shift for j in range(nv+1) for i in range(nu+1))
            skins.append(start)
            for i in range(nu):
                for j in range(nv):
                    a = start + j*(nu+1)+i
                    b = a+nu+1
                    color = shadeset[(i//3) % len(shadeset)]
                    if red_border and j==0:
                        color = SILK[1]
                    f = (a,a+1,b+1,b)
                    geo.buf.face(f if sign>0 else f[::-1],color,True)
        pts = ([i for i in range(nu)] + [j*(nu+1)+nu for j in range(nv)]
                + [nv*(nu+1)+i for i in range(nu,0,-1)] + [j*(nu+1) for j in range(nv,0,-1)])
        for i,a in enumerate(pts):
            b = pts[(i+1)%len(pts)]
            geo.buf.face((skins[0]+a,skins[0]+b,skins[1]+b,skins[1]+a), shadeset[1],True)
    with block(name+" hem"):
        for t in [0.,1.]:
            pipe([surface(i/nu,t) for i in range(nu+1)],.012,BORDER,6)
            pipe([surface(t,j/nv) for j in range(nv+1)],.012,BORDER,6)
        if surface != flag_surface:
            for i in range(3,nu,3):
                pipe([surface(i/nu,j/nv) for j in range(nv+1)],.0055,BORDER,4,caps=False)
            for j in [1,2,nv-1]:
                pipe([surface(i/nu,j/nv) for i in range(nu+1)],.006,HEMP,4,caps=False)


def heraldry():
    """Double-sided winged envelope following the belly of the sail."""
    with block("Guild insignia"):
        for side in [-1,1]:
            def point(u,v,depth):
                return main_surface(.509+u*.396,.494+v*.327-u*.065)+X*(depth*side)

            def fill(corners, color, depth):
                p,q,r,s = corners
                grid = []
                for k in range(17):
                    t = k / 16.
                    l = (p[0]*(1-t)+q[0]*t,p[1]*(1-t)+q[1]*t)
                    h = (s[0]*(1-t)+r[0]*t,s[1]*(1-t)+r[1]*t)
                    grid.append((point(*l,depth),point(*h,depth)))
                for j in range(16):
                    row = [grid[j][0],grid[j+1][0],grid[j+1][1],grid[j][1]]
                    forward = (row[1]-row[0]).cross(row[2]-row[0]).x * side > 0
                    face(row if forward else row[::-1],color,True)
            def ribbon(points,radius,color,depth):
                coords = []
                for p,q in zip(points[:-1],points[1:]):
                    for j in range(5):
                        t = j/5.
                        coords.append(point(p[0]*(1-t)+q[0]*t,p[1]*(1-t)+q[1]*t,depth))
                coords.append(point(*points[-1],depth))
                pipe(coords,radius,color,6)
            fill([(-.469,-.293),(.469,-.293),(.469,.296),(-.469,.296)],'Fabric_204552',.028)
            fill([(-.41,-.241),(.41,-.241),(.41,.244),(-.41,.244)],'Fabric_e7af57',.035)
            ribbon([(-.411,.237),(.0,-.042),(.411,.237)],.022,DEEP,.047)
            for sense in [-1,1]:
                ribbon([(.411*sense,-.24),(.088*sense,-.014)],.0135,DEEP,.047)
                for j in range(3):
                    k = .165 - .176*j
                    reach = .956 - j * .098
                    corners = [(.45*sense,k-.081),((reach-.084)*sense,k+.154),
                               (reach*sense,k+.324),(.45*sense,k+.052)]
                    fill(corners, 'Fabric_b76d32', .031)
                    ribbon([corners[0],corners[1],corners[2],corners[3]],.014,DEEP,.039)
            p = point(0.,-.026,.06)
            axis = X*side
            turned(p,[(-.013,.128),(.012,.152),(.03,.139),(.035,.117)],SEAL,22,axis)
            ring(p+axis*.036,.104,.009,RED,axis,19,5)
            pts = [p+axis*.046+(Y*cos(i*tau/10)+UP*sin(i*tau/10))*(.078 if i%2==0 else .039) for i in range(10)]
            geo.prism(pts, axis*.01,GOLD)


def mast():
    with block("Heart of the mast"):
        turned((0,MAST_Y,0), [(.39,.145),(.514,.138),(.557,.111),(1.279,.093),(2.06,.084),
                              (4.482,.063),(5.37,.046),(5.429,.062)], OAK,16)
        for h,r in [(.559,.12),(1.103,.111),(1.823,.098),(4.101,.085),(4.732,.076),(5.377,.058)]:
            turned((0,MAST_Y,h),[(-.034,r),(-.028,r+.011),(.026,r+.011),(.035,r)],OXIDE,14)
            disk((0,MAST_Y,h+.017),UP,r+.014,.011,DARK_GOLD,14)
        ball((0,MAST_Y,5.463),.086,BRASS,12,6)
        for v,r in [(0.,.063),(1.,.046)]:
            a = main_surface(0.,v)
            b = main_surface(1.,v)
            start = a-Y*.143+UP*(.034 if v else -.039)
            end = b+Y*.169+UP*(.077 if v else -.032)
            rod(start,end,r, OAK,13,r*.72)
            for i in range(1,10):
                u = i/10.
                p = main_surface(u,v)
                anchor = a.lerp(b,u) + UP * (.034 if v else -.039)
                disk(p, X, .019, .014, BRONZE,8)
                pipe([anchor - X*.042, p - X*.011, p + X*.011, anchor + X*.042], .007, TWINE, 5)
            for q in (.065,.92):
                wrap(start.lerp(end,q),end-start,r*1.054,3.42,.077,.012,TWINE)
        for j in range(8):
            p = main_surface(0.,.068+j*.121)
            center = V((0,MAST_Y,p.z))
            ring(center,.127,.012,BRONZE,UP,14,6)
            disk(p,X,.032,.026,DARK_GOLD,9)
        stem = V((0,-2.349,.872))
        stem_end = V((-.254,-2.872,1.107))
        rod(stem,stem_end,.071,OAK,12,.043)
        wrap(stem.lerp(stem_end,.73),stem_end-stem,.052,3,.075,.011,HEMP)


def rigging(hull):
    with block("Shrouds and stays"):
        top = V((.0,MAST_Y,4.788))
        for s in (-1,1):
            for j in range(2):
                y = -.862 + j*.488
                a = hull.pt(s,y/hull.half,1,.032)
                b = top - UP*(.082 + j*.051)
                c = a.lerp(b,.126)
                pipe([c,b],.011, CORD,6)
                for h in [.049,.128]:
                    u = a.lerp(b,h)
                    disk(u,X,.055,.038, CEDAR,12)
                    ring(u,.054,.009, BRONZE,X,12,4)
                for d in [-.035,.0,.035]:
                    pipe([a+Y*d, c+Y*d], .0076, TWINE,5)
                wrap(c+UP*.115,b-a,.017,4.,.054,.006,TWINE)
            a = hull.pt(s,.841,1,.021)
            pipe([a,top],.011,HEMP,6)
            wrap(a.lerp(top,.084),top-a,.017,4.,.07,.008,TWINE)
        tail = main_surface(1.,1.)
        pipe([tail, top+UP*.248], .011, CORD,6)
        pipe([tail,main_surface(1.,0.)+Y*.151, hull.pt(-1,.849,1.)],.012,HEMP,6)
        pipe([jib_surface(0,0),jib_surface(0,1),top],.016,CORD,7)
        for v in (.096, .796):
            for u in [.05,.235,.412,.629,.841,.987]:
                q = main_surface(u,v)
                disk(q,X,.023,.017,DARK_GOLD,8)
                for s in [-1,1]:
                    dr = X*s
                    pipe([q, q+dr*.055-UP*.062, q+dr*.031-UP*.139],.006,CORD,4)
        for j in range(10):
            q = jib_surface(0., .021+.105*j)
            ring(q,.033,.006,HEMP,X,10,4)


def helm(hull):
    c = V((0.,1.849,1.066))
    with block("Tiller box",.016):
        box((0.,1.849,.699),(.177,.156,.593),PINE)
        box((0.,1.866,.481),(.32,.281,.152),CEDAR)
        box((0.,1.849,.989),(.209,.164,.123),OAK)
    with block("Wheel and steering drum"):
        hub = c + Y*.092
        ring(hub,.262,.027,OAK,Y,28,8)
        ring(hub,.241,.007,BRASS,Y,28,5)
        for j in range(8):
            dr = X*cos(j*pi*.25)+UP*sin(j*pi*.25)
            rod(hub,hub+dr*.322,.016,BRONZE,8)
            turned(hub,[(.261,.018),(.276,.016),(.299,.021),(.329,.02),(.343,.009)],PINE,7,dr)
        rod(c-Y*.133, hub+Y*.071,.051,OXIDE,10)
        disk(hub+Y*.079,Y,.067,.028,DARK_GOLD,14)
        ball(hub+Y*.098,.035,GOLD)
        p = V((0,hull.half+.079,.0))
        rod(p-UP*.267,p+UP*.786,.047,IRON,9)
        geo.prism([p+Y*.00-UP*.23,p+Y*.187-UP*.223,p+Y*.177+UP*.348,p+UP*.417],X*.049,CEDAR)
        rod(p+UP*.721,V((0.,2.04,.696)),.031, OAK,9)
    for s in [-1,1]:
        b = hull.pt(s,.641,1.,-.047)+UP*.042
        cleat(b,pi*.5,.7)
        with block("After guard rail"):
            pts = []
            for t in [.46,.604,.747,.891]:
                start = hull.pt(s,t,1,-.027)
                end = start+UP*.342
                turned(start,[(0.,.039),(.045,.024),(.287,.021),(.314,.037),(.35,.032)],BRONZE,10)
                pts.append(end)
            pipe(pts,.032,OAK,9)
            pipe([v-UP*.17 for v in pts],.012,IRON,6)
        lifering((s*.678,1.858,.837),V((s,.2,0)),.19)


def ferry():
    hull = Clinker(True)
    hull.make()
    paperhouse()
    helm(hull)
    mast()
    panel("Cutter mainsail",main_surface,CANVAS,24,16,.008,True)
    panel("Foresail",jib_surface,CANVAS,12,20,.008,True)
    heraldry()
    rigging(hull)
    with geo.pivot('Flag',FLAG):
        panel("Forked signal",flag_surface,SILK,20,6,.007,False)
    pos = V((0.,-2.28,hull.free(-2.28/hull.half)+.188))
    lantern(pos,.73)
    geo.locator('Lens',pos)
    with block("Foredeck coil"):
        coil((.197,-1.46,.401),.192,3.43,TWINE,.015,.913,.32,.021)
    details.parcel(-.12,-1.156,.403,.619,.466,.361,.091)
    details.parcel(-.119,-1.133,.769,.353,.264,.176,-.087)
    details.cask(.466,-.741,.398,.65)
    details.cask(-.427,1.661,.396,.59)
