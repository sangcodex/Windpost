"""The seven-light bell and two independent shackle groups."""
from __future__ import annotations

from math import cos, pi, sin, tau

from atelier import V, X, Y, Z, ellipse, frame
from tidework import (BONE, BRONZE, CORD, FLAX, GILT, GOLD, GREEN, LAMP,
                      MIDNIGHT, OXIDE, PATINA, PITCH, RED, SIDES, SILVER, STEEL,
                      Piece)

CENTER = V((0,-.183,0))


def _skirt(b):
    # From the inner crown down over the lip and up to the outer shoulder.
    profile = [(3.364,.119), (3.31,.383), (3.07,.429), (2.652,.516), (2.399,.593),
               (2.246,.708), (2.135,.771), (2.079,.795), (2.058,.834),
               (2.082,.863), (2.134,.877), (2.197,.841), (2.213,.797),
               (2.322,.721), (2.427,.681), (2.463,.706), (2.52,.682),
               (2.556,.637), (2.817,.567), (3.069,.528), (3.15,.536),
               (3.209,.554), (3.249,.532), (3.31,.511), (3.396,.413),
               (3.443,.263), (3.474,.158)]
    bands = [BRONZE]*7 + [GOLD, GILT, GILT, BRONZE, GOLD, GREEN, PATINA,
                          GILT, GOLD, BRONZE, GILT, GILT, GILT, GREEN, GOLD,
                          BRONZE, GILT, GILT, GOLD]

    def tarnish(i,j):
        if j in (17,18,19,23,24) and (i*3)%17 < 4:
            return GREEN if i%13 else PATINA
        return bands[j]

    rows = b.loft([(z,r,r,0,CENTER.y) for z,r in profile], tarnish, 16 if b.far else 44)
    if not b.far:
        for j in (10,13,16,20,22,25):
            b.rim(rows[j], .018 if j!=16 else .027, GOLD if j%2==0 else BRONZE, 5)
        # Scalloped breakers echo the lateral line on the animal.
        for i in range(14):
            a = i*tau/14
            trace = []
            for step in range(7):
                u = a + (step-3)*pi/42
                h = sin(pi*step/6)
                trace.append(CENTER + V((sin(u),-cos(u),0))*(.789-.097*h)+Z*(2.236+.178*h))
            b.line(trace,.019,GOLD,Z,sides=5,steps=1)
    for i in range(7):
        a = i*tau/7
        n = V((sin(a),-cos(a),0))
        c = CENTER + n*.588+Z*2.843
        u = Z
        v = n.cross(Z)
        b.shield(c,n,.185 if not i else .15,BRONZE,.096)
        b.shield(c+n*.051,n,.147 if not i else .119,GREEN,.037)
        b.lens(c+n*.072,n,(.107,.083,.038),LAMP,count=10)
        if not b.far:
            b.ring(c+n*.05,n,.141,.022,GOLD,count=14,sides=5)
            for k in range(4):
                d = u*cos(pi*k/2)+v*sin(pi*k/2)
                p = c + d*.136 + n*.046
                tip = c+d*(.276 if k%2==0 else .227)+n*(.029 if k!=2 else .096)
                b.line([p,p.lerp(tip,.37),tip],[.012,.042,.002],GOLD,n,sides=5,steps=1)
            for k in (-1,1):
                q = V((sin(a+k*.245),-cos(a+k*.245),0))
                b.line([CENTER+q*w+Z*z for z,w in ((2.52,.681),(2.731,.596),(2.95,.556),(3.151,.54))],
                       [.024,.017,.014,.024],PATINA,Z,sides=5,steps=2)
            b.shield(CENTER+n*.863+Z*2.136,n,.044,GOLD,.035,count=7)


def bell(far):
    bell = Piece("Seventh Watch - great bell", "Bell", far=far)
    _skirt(bell)
    for s in (-1,1):
        bell.ring(CENTER+X*(s*.102)+Z*3.573,X,(.201,.126),.058,BRONZE,guide=Z)
        bell.line([CENTER+X*(s*.07)+Z*3.743,CENTER+X*(s*.463)+Z*3.746,
                   CENTER+X*(s*.602)+Z*3.671,CENTER+X*(s*.639)+Z*3.525],
                  [.101,.096,.074,.014],GILT,Z)
    bell.line([CENTER+Z*3.467,CENTER+Z*3.746],.116,GREEN,Z)
    clapper = Piece("Seventh Watch - clapper", "Clapper", far=far)
    clapper.line([CENTER+Z*3.332,CENTER+Z*2.115],.064,OXIDE)
    clapper.oval(CENTER+Z*2.095,(.166,.166,.199),GILT,8 if far else 16,4 if far else 8)
    if not far:
        clapper.ring(CENTER+Z*2.067,Z,.171,.023,GOLD)


def _links(chain, coords):
    for i,(a,b) in enumerate(zip(coords,coords[1:])):
        c = a.lerp(b,.5)
        d = (b-a).normalized()
        u, v = frame(d, X)
        # The long axes overlap at the three-dimensional centre of each bend.
        pts = ellipse(c,((b-a).length*.5+.068,.111),8 if chain.far else 12,
                      d,u if i%2==0 else v,.752)
        chain.rim(pts,.037 if chain.far else .034,STEEL if i%3 else OXIDE,4 if chain.far else 6)
        if not chain.far and i%2==0:
            chain.line([p + Z*.022 for p in pts[2:5]], [.005,.015,.005], SILVER, Z, steps=2, sides=4)


def _lock(chain, p, n):
    u, v = frame(n, Z)
    chain.shield(p-n*.05,n,.316,OXIDE,.165,count=10)
    chain.shield(p+n*.031,n,.272,BRONZE,.084,count=10)
    chain.shield(p+n*.074,n,.215,GREEN,.086,count=10)
    chain.ring(p+n*.118,n,.206,.036,GOLD,count=16)
    chain.shield(p+n*.111,n,.158,MIDNIGHT,.04,count=8)
    # Broken golden lozenge. The gap is where a hunter's cable hooks.
    c = p+n*.146
    for sign in (-1,1):
        path = [c+u*(sign*.134),c+v*(sign*.103)+u*.018,c+v*(sign*.041)-u*(sign*.055)]
        chain.line(path,[.016,.031,.013],LAMP,n,sides=6,steps=1)
    if not chain.far:
        for j in range(8):
            q = p+n*.065+(u*cos(tau*j/8)+v*sin(tau*j/8))*.253
            chain.shield(q,n,.026,GOLD,.049,count=6)
        chain.line([c-v*.143+u*.211,c-v*.07+u*.242,c-v*.142+u*.28],
                   [.013,.011,.005], PITCH,n,steps=1,sides=4)
    chain.ring(p+n*.04-u*.279,n,(.133,.127),.034,GILT,guide=Z,count=11)
    for j in range(2):
        ribbon = [p+n*.087-u*.259, p+n*.131+Y*.122-u*.363,
                  p+n*(.15+j*.023)+Y*(.332-j*.081)-u*.394,
                  p+n*.197+Y*(.536-j*.084)-u*(.398+j*.11)]
        chain.line(ribbon,[(.054,.023),(.079,.016),(.081,.014),(.046,.01)],
                   RED if not j else FLAX,Z,power=.45)


def chains(far):
    for side,s in SIDES:
        p = V((1.52*s,-.68,.64))
        n = V((s,-.318,.184)).normalized()
        chain = Piece("Undertow - severable chain " + side,"Chain"+side,far=far)
        _lock(chain,p,n)
        _links(chain,[V((s*x,y,z)) for x,y,z in (
            (.905,-1.074,1.975),(1.094,-1.067,1.841),(1.227,-1.054,1.656),
            (1.377,-.984,1.478),(1.475,-.883,1.282),(1.513,-.789,1.068),
            (1.521,-.684,.865))])
        _links(chain,[V((s*x,y,z)) for x,y,z in (
            (1.545,-.578,.426),(1.556,-.354,.277),(1.534,-.091,.142),
            (1.485,.147,.016),(1.439,.372,-.121),(1.423,.587,-.294))])
        if not far:
            # Uneven strands at the frayed end of an old mooring line.
            for j in range(4):
                d = (.044*j-.066)
                rope = [V((s*(x+d),y,z)) for x,y,z in (
                    (1.142,-1.028,1.684),(1.311,-1.12,1.512),
                    (1.473,-1.075,1.305),(1.579,-1.15+d*1.47,1.038+d))]
                chain.line(rope,[.024,.026,.02,.003],CORD if j%2 else BONE,Z,sides=5)
