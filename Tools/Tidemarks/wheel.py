"""Seven swept shell vanes on a bronze bearing around a stationary palm grip."""
from __future__ import annotations

from math import cos, sin, tau

from bench import SIDES, rhombus
from fittings import rim
from geo import FRONT, UP, block, face, locator, outline, pipe, pivot, place, rod, sweep, turned
from pigment import (AMBER, BIOLUM, BRASS, BRONZE, CORD, CORAL, ENAMEL, GILT, HEART, INK, OPAL, OXIDE,
                     PITCH, RUSSET, SEA, SHALLOW, SHELL)

RAY = tau/7
LENS = .201
# Centreline angles, inner and outer radii. Nine bevel stations per shell.
PROFILE = ((-.411,.216,.226),(-.343,.218,.245),(-.245,.223,.265),(-.138,.228,.282),
           (-.035,.231,.296),(.081,.236,.309),(.183,.249,.321),(.29,.276,.331),(.416,.333,.337))


def _polar(a,r,y):
    return (r*sin(a),y,r*cos(a))


def _foil(w,h,s,tone):
    panel = [(-w,0,0),(0,0,-h),(w,0,0),(0,0,h)]
    face(panel if s<0 else panel[::-1],tone)


def _wrap():
    # Both handed gloves close tighter on the rear edge of the shaft.
    # Flatten the back and keep a rounded bearing surface beneath the fingers.
    half = (.0242,.0196,.0155,.01355,.01257,.0122,.0123,.0128,.0136)
    radii = list(half)+list(reversed(half[:-1]))+[.02348]*15
    with block("Pressed leather grip"):
        def section(h,size):
            return [(size*r*cos(tau*i/32),size*r*sin(tau*i/32),h) for i,r in enumerate(radii) if i%2==0]
        sweep([section(h,.97) for h in (-.121,.121)],PITCH)
        for i in range(8):
            a = -.113+i*.0283
            sweep([section(a,.962),section(a+.004,1),section(a+.026,.97)],
                  RUSSET if i%2 else CORD,caps=False)

    with block("Counterweight locks"):
        for s in SIDES:
            turned((0,0,0),[(.111,.025),(.114,.031),(.135,.031),(.154,.024),(.169,.03)],BRASS,12,s*UP)
            turned((0,0,0),[(.118,.0317),(.129,.0317)],ENAMEL,12,s*UP)
            for sign in SIDES:
                outline([(x,s*z) for x,z in ((-.025,.118),(-.044,.149),(-.033,.164),(.033,.164),
                                              (.044,.149),(.025,.118))],.024*sign,.012,OXIDE)
                rhombus(0,.032*sign,.14*s,.023,.021,BRONZE,.01)
                rhombus(0,.038*sign,.14*s,.016,.015,GILT,.006)
                rhombus(0,.042*sign,.14*s,.009,.01,CORAL,.004)
        rim((0,0,0),.175,.021,.021,INK,FRONT,35)
        rim((0,0,0),.161,.006,.026,BRASS,FRONT,35)
        for s in SIDES:

            for i in range(14):
                with place(_polar((i+.5)*tau/14,.166,s*.0107),(0,(i+.5)*tau/14,0)):
                    _foil(.004,.004,s,GILT)


def _blade(index):
    # A broad rolled spine becomes a pearl edge. The underside has its own inlay.
    bands = ((0,.0),(.101,.008),(.24,.013),(.706,.009),(.809,.008),(1,.0))
    for s in (1,-1):
        rings = []
        for theta,lo,hi in PROFILE:
            bulge = min(1,(hi-lo)*23)
            rings.append([_polar(theta,lo+t*(hi-lo),-.006-s*depth*bulge) for t,depth in bands])
        for row,(p,q) in enumerate(zip(rings,rings[1:])):
            for j,tone in enumerate((BRONZE,BRASS,HEART,GILT,SHELL if row%2==0 else OPAL[0])):
                poly = [p[j],p[j+1],q[j+1],q[j]]
                face(poly if s<0 else poly[::-1],tone)
        if s>0:
            front = rings
        else:
            for i in (0,-1):
                for j in range(len(bands)-1):
                    poly = [front[i][j],rings[i][j],rings[i][j+1],front[i][j+1]]
                    # Outer and inner band tips meet at the bevel.
                    if j==0:
                        poly.pop(0)
                    elif j==len(bands)-2:
                        poly.pop(-1)
                    face(poly if i==0 else poly[::-1],BRONZE)
        # Inlaid nacre changes facet and hue along the shell, without relying on transparency.
        inset = []
        for i,(t,lo,hi) in enumerate(PROFILE[1:-1]):
            a = (hi-lo)*min(1,i*.69,(6-i)*.76)
            c = lo+.461*(hi-lo)
            y = -.006-s*(.0147*min(1,(hi-lo)*23))
            inset.append([_polar(t,c+v*a,y+s*abs(v)*.0049) for v in (-.205,0,.197)])
        for i,(p,q) in enumerate(zip(inset,inset[1:])):
            for j in (0,1):
                poly = [p[j],p[j+1],q[j+1],q[j]]
                poly = list(dict.fromkeys(poly))
                tint = OPAL[(i+index)%4] if j else (OXIDE if i%2 else SHALLOW)
                face(poly if s<0 else poly[::-1],tint)
            for j in (0,2):
                side = [p[j],q[j],(q[j][0],-.006,q[j][2]),(p[j][0],-.006,p[j][2])]
                face(side if (s<0)==(j==0) else side[::-1],BRASS)
        points = [_polar(t,lo+.235*(hi-lo),-.006-s*(.0133*min(1,(hi-lo)*23)))
                  for t,lo,hi in PROFILE[1:-1]]
        pipe(points,.00183,GILT,4)


def _shoe():
    with block("Floating race"):
        rim((0,-.004,0),.226,.05,.027,ENAMEL,FRONT,42)

        rim((0,-.004,0),.223,.007,.029,BRASS,FRONT,42)
    for i in range(7):
        with place(rot=(0,i*RAY,0)):
            with block("Shell vane"):
                _blade(i)
            with block("Lantern sockets"):
                for s in SIDES:
                    for k in (-1,1):
                        p = [(.02,.218),(.017,.202),(.026,.189),(.061,.18),(.043,.201)]
                        outline([(k*x,z) for x,z in p],-.004-s*.017,.01,BRASS)
                        with place((k*.035,-.004-s*.0224,.196)):
                            _foil(.005,.006,-s,INK)
                    y = -.004-s*.011
                    a = FRONT*s
                    turned((0,y,LENS),[(0,.023),(.011,.0245)],BRONZE,8,a,caps=False)
                    turned((0,y,LENS),[(.011,.0245),(.016,.0225)],GILT,8,a,caps=False)
                    rod((0,y-s*.016,LENS),(0,y-s*.018,LENS),.0225,INK,8)
                    # Between each pair of lamps a tide scale points with the spin.
                    for k in (0,1,2):
                        t = RAY*.5+(k-1)*.062
                        pos = _polar(t,.2,-.004-s*.014)
                        with place(pos,(0,t,0)):
                            _foil(.004,.013 if k==1 else .0075,-s,SHELL if k==1 else SEA)


def wheel():
    with pivot("Hilt",(0,0,0)):
        _wrap()
    with pivot("Rotor",(0,0,0)):
        _shoe()
    family = {"Rotor":"Hilt","Tip":"Rotor"}
    locator("Tip",_polar(PROFILE[-1][0],PROFILE[-1][-1],-.006))
    for i in range(7):
        key = "Lamp"+str(i)
        t = i*RAY
        with pivot(key,_polar(t,LENS,-.004)), place(rot=(0,t,0)), block("Seven port lights"):
            for s in SIDES:
                a = FRONT*s
                center = (0,-.004-s*.022,LENS)
                turned(center,[(0,.0168),(.005,.0173),(.012,.0029)],AMBER if i==0 else BIOLUM,
                       7,a,smooth=False)
        family[key] = "Rotor"
    return family
