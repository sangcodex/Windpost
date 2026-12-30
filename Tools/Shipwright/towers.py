"""Lantern towers and covered walks. Static front doorways and open rear landings."""
from __future__ import annotations

from math import asin, cos, pi, sin, tau

from geo import block, box, face, pick, place, prism

from bench import (BEAM, BLUE, DARK, FLAG, IRON, JADE, OLD, SALT, SHALE, SIDES, SUN, TAN, lights,
                   rhombus, tides)


def _decks():
    # Both faces of the standing surface are visible in Enamel. The transom
    # conceals its edge, leaving the full 3 m clearance through the centre.
    with block("Level threshold and overhead platform"):
        box((0,0,-.092),(4,4,.136),DARK)
        for j in range(5):
            x = -2+j*.8
            for k in range(5):
                y = -2+k*.8
                box((x+.4,y+.4,-.013),(.796,.796,.026),pick(FLAG))
                face([(x,y,3),(x+.8,y,3),(x+.8,y+.8,3),(x,y+.8,3)],pick(FLAG))
        for s in SIDES:
            for j in (0,1):
                with place(rot=j*pi*.5):
                    box((s*1.913,0,2.937),(.174,4 if j else 3.65,.124),DARK)
                    box((s*1.954,0,2.865),(.092,4 if j else 3.812,.036),JADE)


def _parapet(start=-2,end=2):
    w = end-start
    c = (start+end)*.5
    box((c,-1.868,3.207),(w,.22,.414),DARK)
    n = round(w/.985)
    for j in range(n):
        x = start+(j+.5)*w/n
        box((x,-1.878,3.218),(w/n-.009,.236,.342),pick(SHALE))
        box((x,-1.858,3.439),(w/n-.01,.278,.098),pick(TAN))
        box((x,-1.87,3.668),(.546,.248,.375),pick(SHALE))
        box((x,-1.862,3.886),(.595,.274,.085),pick(TAN))
        rhombus(x,-1.994,3.663,.087,.116,BLUE,.011)
        rhombus(x,-1.999,3.661,.043,.066,OLD,.002)


def _battlement(walk):
    with block("Merlons, weather copings and rear landing"):
        _parapet()
        with place(rot=pi):
            if walk:
                _parapet()
            else:
                _parapet(-2,-1.02)
                _parapet(1.02,2)
        if not walk:
            for s in SIDES:
                with place(rot=pi*.5*s):
                    _parapet(-1.723,1.723)


def _ashlars(lo,hi,*,slit=False):
    cuts = (0,.371,.765,1.139,1.531,1.889,2.26,2.619,2.865)
    for j,(a,b) in enumerate(zip(cuts,cuts[1:])):
        if slit and 3<=j<=5:
            continue
        n = max(1,round((hi-lo)/.778))
        edge = [lo] + [lo+(hi-lo)*(k-.5*(j%2))/n for k in range(1,n+j%2)] + [hi]
        box(((lo+hi)*.5,-1.872,(a+b)/2),(hi-lo,.188,b-a),DARK)
        for x1,x2 in zip(edge,edge[1:]):
            mat = pick(TAN) if j==0 else pick(SHALE)
            box(((x1+x2)*.5,-1.871,(a+b)/2),(x2-x1-.012,.237,b-a-.012),mat)
    if slit:
        mid = (lo+hi)/2
        reveal = .106 if hi-lo < .47 else .183
        w = (hi-lo)*.5-reveal
        for s in SIDES:
            x = mid+(reveal+w/2)*s
            box((x,-1.874,1.699),(w,.247,1.121),pick(TAN))
        for z in (1.139,2.26):
            box((mid,-1.873,z),(hi-lo+.039,.251,.1),SALT)
        if hi-lo>.47:
            box((mid,-1.901,1.689),(.041,.065,1.061),IRON)
            box((mid,-1.907,1.572),(.38,.058,.039),IRON)


def _gateway():
    for s in SIDES:
        for j in range(6):
            box((.927*s,-1.873,(j+.5)*2.26/6),(.204,.251,2.26/6-.006),pick(TAN))
    box((0,-1.873,2.575),(2.048,.219,.63),DARK)
    for s in SIDES:
        box((s*.928,-1.873,2.563),(.192,.243,.603),pick(TAN))
    box((0,-1.881,2.357),(1.669,.236,.19),pick(TAN))
    box((0,-1.879,2.61),(1.652,.237,.289),BLUE)
    lights(0,-1.988,2.599,.06)
    for s in SIDES:
        for z in (.195,2.217):
            box((.934*s,-1.871,z),(.212,.257,.071),JADE)


def _buttress():
    for s in SIDES:
        box((s*1.818,-1.842,.256),(.36,.316,.512),DARK)
        box((s*1.819,-1.88,.542),(.357,.236,.064),pick(TAN))
        box((s*1.831,-1.865,2.59),(.333,.263,.424),DARK)
        box((s*1.808,-1.865,2.792),(.382,.27,.103),pick(TAN))
        rhombus(s*1.832,-1.996,2.565,.113,.166,OLD,.008)


def tower_square():
    _decks()
    with block("Square tower - entry"):
        _ashlars(-2,-1.018)
        _ashlars(1.018,2)
        _gateway()
        _buttress()
    with block("Square tower - arrow loops"):
        for j in (1,2,3):
            with place(rot=j*pi*.5):
                _ashlars(-1.758,-.193)
                _ashlars(-.194,.194,slit=True)
                _ashlars(.193,1.758)
                _buttress()
    _battlement(False)


def _voussoir(a,b,z,h,outer,inner,color):
    prism([(r*sin(t),-r*cos(t),z) for r,t in ((inner,a),(outer,a),(outer,b),(inner,b))],
          (0,0,h),color)


def tower_round():
    _decks()
    cut = asin(.825/1.697)
    with block("Round tower - staggered ring courses"):
        for j in range(8):
            z = 2.26*j/6
            h = 2.26/6 if j<7 else 2.866-z
            start = cut if j<6 else 0.
            n = 18
            angles = [start]+[start+(tau-2*start)*(k-.5*(j%2))/n for k in range(1,n+(j%2))]+[tau-start]
            for k,(a,b) in enumerate(zip(angles,angles[1:])):
                stock = TAN if k in (0,len(angles)-2) or j==0 else SHALE
                _voussoir(a,b,z,h,1.964,1.716,DARK)
                _voussoir(a+.003,b-.003,z+.008,h-.016,1.991,1.703,pick(stock))
        for s in SIDES:
            box((s*.94,-1.615,1.135),(.23,.292,2.27),DARK)
            for j in range(6):
                box((s*.947,-1.652,(j+.5)*2.26/6),(.243,.247,2.26/6-.005),pick(TAN))
        box((0,-1.814,2.364),(1.879,.334,.193),pick(TAN))
        for j in range(4):
            with place(rot=pi*.5*j):
                # A corbel bridges each corner of the square fighting platform.
                for k in range(3):
                    w = .352+.122*k
                    box((1.317+.133*k,-1.317-.133*k,2.537+.134*k),(w,w,.133),pick(SHALE))
                box((0,-1.936,2.582),(.48,.113,.401),DARK)
                rhombus(0,-1.992,2.571,.172,.176,JADE,.013)
                rhombus(0,-1.997,2.571,.084,.121,SUN,.005)
    _battlement(False)


def covered_walk():
    _decks()
    for j in (0,1):
        with place(rot=pi*j), block("Covered walk - side ports"):
            for i in range(5):
                _ashlars(i*.8-2,(i+1)*.8-2,slit=i%2==1)
            _buttress()
            box((0,-1.988,1.511),(.718,.012,.591),BLUE)
            tides(0,-1.994,1.389,.328,.119,OLD)
            lights(0,-1.989,1.681,.027)
            for s in SIDES:
                for z in (.582,2.348):
                    box((s*.836,-1.79,z),(1.377,.129,.08),BEAM)
                rhombus(s*1.608,-1.754,1.793,.119,.254,JADE)
                rhombus(s*1.608,-1.743,1.793,.064,.143,OLD)
    _battlement(True)
