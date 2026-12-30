"""The remains of a packet boat. Timberwork rises to the bell trestle."""
from __future__ import annotations

from math import cos, pi, sin
from random import Random

from atelier import V, X, Y, Z
from tidework import (BONE, BRONZE, CORD, FLAX, GILT, GOLD, GREEN, LAMP,
                      OAR, OXIDE, PITCH, RED, SALT, SIDES,
                      TEAK, WRECK, Piece, section)


# Centreline, gunwale half beam, sheer and keel.
HULL = ((-1.806,.072,2.322,1.403),(-1.61,.414,2.185,1.272),
        (-1.265,.761,2.015,1.163),(-.834,1.016,1.939,1.074),
        (-.226,1.122,1.868,1.056),(.486,1.103,1.854,1.103),
        (1.134,1.024,1.964,1.027),(1.621,.913,2.128,.927),
        (1.958,.831,2.237,.818),(2.193,.768,2.271,.932))
CINNABAR = "Paint_Hull_A33D2D"
NIGHT = "Paint_Shoal_1D4857"
SUNSET = "Fabric_Sunset_EC6737"
LINEN = "Fabric_Hemp_D9BA83"


def _hull(y, t, s):
    _, w, sheer, keel = section(HULL,y)
    return V((s*w*(.26+.74*(1-(1-t)**2)),y,keel+(sheer-keel)*t))


def _side(boards, s):
    # Alternating lengths expose the interior timbers at the fracture.
    ys = [row[0] for row in HULL]
    for j,mat in enumerate((PITCH,WRECK,TEAK,WRECK,TEAK,NIGHT,CINNABAR)):
        first = 1.621 if s<0 and j>3 else 1.958 if j>2 else 2.193
        end = [y for y in ys if y<=first]
        if not boards.far and j>2:
            end.append(first+.051+.081*(1+sin(j*3.42)))
        path = [_hull(y,(j+.5)/7,s) for y in end]
        sections = []
        for y in end:
            _, _, hi, lo = section(HULL,y)
            sections.append(((hi-lo)/14+.013,.052))
        boards.line(path,sections,mat,Z,sides=8,steps=1,power=.21,smooth=False)
    for t, r, mat in ((1.,.064,OAR),(.876,.028,GILT),(.71,.033,PITCH),(.41,.044,WRECK)):
        path = [_hull(y,t,s) + X*(s*.048) for y in ys if y < 1.91 or s>0]
        boards.line(path,r,mat,Z,power=.536,sides=6,steps=1)
    if not boards.far:
        rng = Random(253+s)
        for i in range(34):
            y = rng.uniform(-1.364,1.425)
            t = rng.randrange(2,6)/7+.073
            n = X*(s*.063)
            mid = _hull(y,t,s)+n
            boards.line([_hull(y-.096,t,s)+n,mid+Z*.009,_hull(y+.142,t,s)+n],
                        [.002,.011,.001],PITCH,Z,sides=4,steps=1)
    for j, y in enumerate((-1.599,-1.067,-.542,.037,.649,1.226,1.585,1.916)):
        points = [_hull(y,t,s)+X*(s*.083) for t in (.13,.325,.62,.96,1.081)]
        boards.line(points,[(.057,.042)]*5,WRECK if j%3 else GILT,Y,power=.31,steps=1,sides=8)
        if not boards.far:
            for t in (.429,.944):
                boards.shield(_hull(y,t,s)+X*(s*.136),X*s,.029,GILT,.045,count=6)
        if j==1:
            boards.ring(points[-1],X*s,.132,.036,OXIDE,guide=Z)
    for j in range(3):
        y = 1.394+j*.318
        h = 2.397 - .219*sin(j*2.02+s)
        p = _hull(y,.57,s)
        q = V(((.93-j*.064)*s,y,h))
        tip = q+V((.05*s,.073,.152+.106*cos(j+s)))
        boards.line([p,q,tip],[(.093,.069),(.08,.06),(.006,.019)],TEAK,Y,steps=1,power=.31, smooth=False)
        if not boards.far:
            boards.line([q-Z*.078,q+X*(.007*s)+Z*.026,q-Y*.067+Z*.104],
                        [.039,.032,.002],OAR,Y,sides=4,steps=1)
    # A few salt-crusted limpets below the wale.
    if not boards.far:
        for y,t in ((-1.144,.781),(-.624,.684),(.681,.411),(1.393,.55),(1.682,.357)):
            for j in range(3):
                p = _hull(y+.053*j,t+.031*sin(j*4),s)+X*(s*.047)
                d = (X*s+Z*.22).normalized()
                r = .044-j*.009
                boards.shield(p,d,r,SALT,r*1.69,count=7)
                boards.shield(p+d*r*.838,d,r*.47,PITCH,.006,count=6)


def _lantern(b,p):
    b.line([p-Z*.209,p-Z*.163,p+Z*.113,p+Z*.169],
           [.09,.15,.128,.071],LAMP,Z,steps=1,sides=8,smooth=False)
    b.line([p+Z*.126,p+Z*.168,p+Z*.256],[.182,.162,.039],GREEN,
           steps=1,sides=8,smooth=False)
    b.shield(p-Z*.198,Z,.135,GILT,.069,count=8)
    if not b.far:
        for i in range(4):
            d = X*cos(i*pi*.5)+Y*sin(i*pi*.5)
            b.line([p-Z*.177+d*.141,p+Z*.119+d*.124],.015,BRONZE,Z,sides=5,steps=1)
        b.ring(p+Z*.257,Y,.064,.017,GOLD,count=12,sides=4)


def _yoke(b):
    # Splayed keeps separate from the bell. Through axle runs along X.
    for _, s in SIDES:
        x = s*.981
        bottom = V((x,-.183,1.733))
        top = V((x,-.183,3.959))
        b.beam(bottom,top,.184,.181,WRECK,Y)
        for y in (-.875,.635):
            foot = V((.921*s,y,1.744))
            b.beam(foot, top-Z*.412,.128,.137,TEAK,X)
            b.beam(foot,foot+Z*.292,.171,.184,OXIDE,X)
        for z in (2.026,3.172,3.285,3.924):
            c = V((x,-.183,z))
            b.beam(c-Z*.049,c+Z*.049,.229,.228,BRONZE if z<3.2 else GILT,X)
        if not b.far:
            for j in range(3):
                a = bottom + Z*(.445+j*.273)-Y*.094
                b.line([a+X*(s*.026),a+Z*.126,a+Z*.192+X*.026],[.004,.019,.003],
                       OAR,X,sides=4,steps=1)
        c = V((1.082*s,-.183,3.739))
        b.shield(c,X*s,.188,OXIDE,.059)
        b.shield(c+X*(s*.051),X*s,.121,GILT,.058)
        b.shield(c+X*(s*.081),X*s,.058,GREEN,.058,count=8)
        if not b.far:
            b.ring(c+X*(s*.025),X*s,.158,.018,GOLD,count=12,sides=5)
        c = V((1.175*s,-.183,4.079))
        b.line([c-X*(s*.381),c-X*(s*.17)+Z*.028,c+Z*.122],
               [.063,.098,.007],GREEN,Z,sides=8)
    b.line([(-1.171,-.183,3.739),(1.171,-.183,3.739)],.081,OXIDE,Z,steps=1)
    b.beam((-1.145,-.183,3.955),(1.145,-.183,3.955),.176,.237,TEAK)
    b.beam((-1.081,-.183,4.049),(1.081,-.183,4.049),.052,.259,GILT)
    c = V((0,-.321,3.97))
    b.shield(c,-Y,.167,GREEN,.064)
    b.shield(c-Y*.041,-Y,.112,GILT,.031)
    b.shield(c-Y*.076,-Y,.057,LAMP,.044)


def _pennon(b):
    # A ragged gilt sail streamer pulled aft. The lamp stitch can be seen on both sides.
    def cloth(u,t):
        y = 1.559+1.751*u
        z = 4.487-.183*u+.067*sin(u*7)-(.622-.127*u)*t
        x = .035+.193*sin(6.6*u-.707*t)+.208*u
        return V((x,y,z))
    n = 7 if b.far else 21
    for low,high,mat in ((0,.083,SUNSET),(.083,.861,RED),(.861,1.,FLAX)):
        for j in range(n):
            u = j/n
            v = (j+1)/n
            ids=[]
            for k,t in ((u,low),(u,high),(v,high),(v,low)):
                q = cloth(k,t)
                if k==1:
                    q.y += .245 if t<.092 else .098
                ids.append(b.vertex(q))
            b.face(ids,mat)
    for j in range(7):
        p = cloth(.131+j*.112,.441+.148*sin(1.243*j))
        b.lens(p,X,(.049,.041,.046),BONE,count=6)
    for j in range(3):
        a = cloth(.941, .231+j*.206)
        c = a + Y*(.28+j*.133)-Z*(.071*j)
        b.line([a,a.lerp(c,.52)+X*.103,c],[(.052,.009),(.038,.009),(.006,.003)],
               RED if j!=1 else SUNSET,Z,power=.51)


def _mast(b):
    foot = V((0,.914,1.75))
    top = V((0,1.554,4.498))
    d = (top-foot).normalized()
    b.line([foot,foot.lerp(top,.77),top,top+V((.031,.107,.192))],
           [.145,.106,.073,.004],TEAK,Z,steps=1,sides=10)
    for t in (.09,.486,.75,.942):
        c = foot.lerp(top,t)
        b.shield(c,d,.128 if t>.161 else .17,OXIDE,.117,count=8)
        if not b.far:
            b.ring(c+d*.041,d,.139,.021,GILT,count=11,sides=5)
    _pennon(b)
    for _,s in SIDES:
        for j in range(2):
            start = foot.lerp(top,.916-j*.222)
            dest = _hull(1.678-j*2.536,1,s)
            mid = start.lerp(dest,.51)+X*(s*.267)-Z*.217
            b.line([start,mid,dest],.024 if not j else .018,CORD,X,steps=4,sides=5)
        if not b.far:
            c = _hull(1.506,1.,s)
            b.line([c,c+V((.08*s,.357,-.276)),c+V((.198*s,.79,-.229)),
                    c+V((.101*s,1.127,-.864))],[.031,.025,.018,.011],CORD,X)
    # A shortened yard above the broken stern with the remains of a square sail.
    left = V((-.629,1.253,3.063))
    right = V((1.264,1.116,2.804))
    b.line([left-X*.147,left,right,right+X*.097],[.004,.065,.061,.015],WRECK,Y,steps=1)
    for i in range(6):
        rows=[]
        for j in range(3):
            path=[]
            for k in (i,i+1):
                c = left.lerp(right,k/6)
                c.y += .218*sin(1.02*j)
                c.z -= .054+j*(.347+.067*sin(k*5))
                if j==2:
                    c.x -= .113
                path.append(c)
            rows.append(path)
        b.skin(rows,LINEN if i%3!=1 else NIGHT,closed=False,cap=False,soft=False)


def _transom(b):
    # The starboard planks are missing below the old sternlight. A short length
    # of salt-stained line still trails from a snapped stanchion.
    for j,mat in enumerate((PITCH,TEAK,WRECK,NIGHT,TEAK)):
        z = 1.136+.146*j
        c = V((0,2.004+.011*j,z))
        end = c + X*(.57-.056*j)
        if j == 3:
            end += X*.263
        b.beam(c-X*(.534+j*.036),end,.148,.081,mat)
        b.line([end,end+X*.104+Z*.012,end+X*(.13+.057*sin(j*4))-Z*.012],
               [(.058,.028),(.031,.024),(.006,.004)],OAR,Z,steps=1,power=.32)
    for s in (-1,1):
        b.beam((s*.566,2.09,1.061),(s*.631,2.119,1.829),.098,.095,WRECK,X)
        b.beam((s*.626,1.743,1.731),(s*.626,1.743,2.127),.087,.105,WRECK,X)
        a = V((s*.777,1.92,2.084))
        b.line([a, a+Y*.084-X*(s*.115), a+Y*.197-X*(s*.163)-Z*.265],
               [.038,.03,.006],CORD,Z,sides=5)
    hub = V((-.146,2.116,1.461))
    b.shield(hub,Y,.271,WRECK,.104,count=12)
    b.shield(hub+Y*.059,Y,.207,GREEN,.068,count=10)
    b.ring(hub+Y*.102,Y,.185,.034,GILT,count=14)
    b.shield(hub+Y*.105,Y,.135,LAMP,.012,count=10)
    for j in (-1,0,1):
        c = hub+Y*.123+X*(j*.088)
        b.beam(c-Z*.147,c+Z*.147,.027,.026,OXIDE,X)
    if b.far:
        return
    # The remains of the ferryman's coiled bow line.
    for j in range(4):
        c = V((-.316,1.491,1.814+j*.025))
        b.ring(c,Z,(.195-j*.016,.112),.02,CORD,count=14,sides=5)
    b.line([(-.204,1.45,1.853),(-.15,1.716,1.831),(.188,1.826,1.82),
            (.429,2.126,1.787),(.451,2.224,1.414),(.721,2.32,1.186)],
           [.022,.027,.023,.023,.021,.008],CORD,sides=5)


def ship(far):
    b = Piece("The wreck - scarred packet hull","Body",far=far)
    for _,s in SIDES:
        _side(b,s)
    for j in range(9):
        x = .214*(j-4)
        front = -1.59+.679*abs(x)**2
        aft = 2.123-.472*abs(x)
        b.beam((x,front,1.739),(x,aft,1.739),.109,.212,(TEAK,WRECK,OAR)[j%3])
    b.line([(0,-1.626,1.431),(0,-1.824,2.087),(0,-1.983,2.377),(0,-2.109,2.448)],
           [.126,.132,.111,.054],WRECK,X,power=.47)
    b.ring(V((0,-2.066,2.446)),X,.119,.034,GOLD)
    for _,s in SIDES:
        bottom = V((.667*s,-1.359,1.719))
        c = V((.762*s,-1.372,2.235))
        b.line([bottom,c],.073,WRECK,Z,steps=1)
        _lantern(b,c)
        if not far:
            b.line([bottom+Z*.285,V((s*.688,-1.512,1.876)),V((.113*s,-1.83,2.125))],
                   .021,CORD,Z,sides=5)
        _lantern(b,V((.625*s,1.742,2.249)))
    _transom(b)
    _yoke(Piece("The wreck - free axle belfry","Body",far=far))
    _mast(Piece("The wreck - torn seventh pennon","Body",far=far))
