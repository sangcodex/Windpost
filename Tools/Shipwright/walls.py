"""Walls built around shared, through-cut openings and reversible interior trim."""
from __future__ import annotations

from math import pi

from geo import Y, beam, block, box, face, outline, pick, pivot, place, ring, rod
from palette import BRASS, BRONZE, GOLD

from bench import (BEAM, BLACK, BLUE, BONE, CORK, DARK, IRON, JADE, LAGOON, OLD, PINE, SALT, SHALE,
                   SIDES, SUN, TAN, TAR, WOOD, crest, dot, lights, peg_strip, plank, rhombus,
                   stripe, tides, worn)

HALF = .825
HEAD = 2.26
SILL = .85


def _oak_bay(left,right,low,high):
    rows = max(1,round((high-low)/.274))
    step = (high-low)/rows
    box(((left+right)*.5,0,(low+high)*.5),(right-left,.074,high-low),TAR)
    for i in range(rows):
        z = low+step*i
        plank(left,right,z+.002,z+step-.002,0,.105,
              pick(WOOD) if i>=2 or low>.2 else BLUE)
        if i%2==0:
            for side in SIDES:
                x = left+(right-left)*(.21+(i*.165)%.438)
                y = side*.0529
                face([(x,y,z+.113),(x+.128,y,z+.126),(x+.157,y,z+.117),
                      (x+.073,y,z+.119),(x+.026,y,z+.112)],BEAM)


def _oak_frame(opening,window):
    with block("Carvel boards and dark splines"):
        if opening:
            for s in SIDES:
                with place((0,0,0),0 if s>0 else pi):
                    _oak_bay(.984,1.871,.137,2.843)
            if window:
                _oak_bay(-.882,.882,.137,.705)
            _oak_bay(-.906,.906,2.402,2.843)
        else:
            _oak_bay(-1.871,1.871,.137,2.843)
    with block("Haunched corner posts and transom",.007):
        for s in SIDES:
            box((1.928*s,0,1.5),(.144,.196,3),BEAM)
            if opening:
                box((.909*s,0,1.49),(.168,.178,2.733),BEAM)
                if not window:
                    box((1.427*s,0,.07),(.868,.192,.14),BEAM)
                    box((.911*s,0,.084),(.172,.192,.168),BLUE)
            else:
                box((1.014*s,0,1.49),(.118,.147,2.746),BEAM)
        if window or not opening:
            box((0,0,.07),(3.733,.189,.14),BEAM)
        box((0,0,2.916),(3.742,.192,.168),BEAM)
        if opening:
            box((0,0,2.336),(1.684,.189,.152),BEAM)
            if window:
                box((0,0,.774),(1.669,.198,.152),BEAM)
        else:
            box((0,0,1.49),(.144,.175,2.741),BEAM)
    with block("Cabin knee braces"):
        for side in SIDES:
            for s in SIDES:
                y = side*.067
                for a,z,b,h in ((1.014,.612,1.863,1.46),(1.014,2.64,1.863,1.795)):
                    stripe((s*a,y,z),(s*b,y,h),.155,.043,BEAM)
                if not opening:
                    stripe((.058*s,y,.618),(.986*s,y,1.48),.161,.043,BEAM)
                    stripe((.058*s,y,2.636),(.986*s,y,1.787),.161,.043,BEAM)
                box((1.428*s,y,1.629),(.872,.044,.113),BEAM)
                box((1.43*s,y,.647),(.883,.048,.082),PINE)
                peg_strip(1.428*s,side*.091,1.031,2.218,side)
                if not opening:
                    box((.518*s,y,1.629),(.946,.044,.113),BEAM)
                    box((.518*s,y,.647),(.944,.048,.082),PINE)
            if window:
                for i in range(7):
                    rhombus(.211*(i-3),side*.06,.441,.068,.114,BRASS if i==3 else LAGOON)
        for s in SIDES:
            for z,h,mat in ((.113,.226,BLUE),(.24,.038,BRONZE),(2.782,.195,BLUE),(2.877,.033,OLD)):
                box((1.922*s,0,z),(.156,.207,h),mat)
            for side in SIDES:
                peg_strip(1.922*s,side*.104,.13,2.811,side)
    with block("Seven lamps above the crossbeam"):
        for side in SIDES:
            if opening:
                lights(0,side*.057,2.603,.062,side)
                for s in SIDES:
                    box((s*.854,.091*side,1.594 if window else 1.134),
                        (.056,.024,1.381 if window else 2.248),BLUE)
                box((0,side*.093,2.302),(1.711,.018,.043),OLD)
            else:
                crest(0,side*.088,1.636,.173,side)
                tides(0,side*.059,1.784,.858,.171,BONE)
                lights(0,side*.061,.395,.077,side)


def _stone_bay(left,right,low,top,rows):
    step = (top-low)/rows
    box(((left+right)/2,0,(low+top)/2),(right-left,.159,top-low),DARK)
    for j in range(rows):
        stride = (right-left)/max(1,round((right-left)/.774))
        n = round((right-left)/stride)
        if n>1 and j%2:
            cuts = [left]+[left+(i+.47)*stride for i in range(n)]+[right]
        elif n==1 and j%3==1:
            cuts = [left,left+.455*stride,right]
        else:
            cuts = [left+i*stride for i in range(n)]+[right]
        z = low+j*step
        for i,(x1,x2) in enumerate(zip(cuts,cuts[1:])):
            c = pick(SHALE)
            w = .188+pick((-.005,-.001,.006))
            worn(x1+.004,x2-.004,z+.005,z+step-.004,0,w,c,
                 chip=.012+.004*((i+j*3)%6),bevel=.009)
            if (i*3+j)%4==1:
                for s in SIDES:
                    y = s*(w*.5+.0006)
                    a = x1+.089
                    b = z+.019
                    face([(a,y,b), (a+.103,y,b+.009), (a+.063,y,b+.021),
                          (a+.038,y,b+.019),(a+.021,y,b+.033)],pick(TAN))


def _stone_frame(opening,window):
    with block("Bond courses"):
        if opening:
            for s in SIDES:
                with place(rot=pi if s<0 else 0):
                    _stone_bay(1.053,2,0,3,8)
            if window:
                _stone_bay(-1.052,1.052,0,.704,2)
            _stone_bay(-1.055,1.055,2.429,3,2)
        else:
            _stone_bay(-2,2,0,3,8)
        for s in SIDES:
            for side in SIDES:
                if opening:
                    for j in range(4):
                        box((s*1.973,.091*side,.188+j*.75),(.054,.023,.314),TAN[2])
                else:
                    box((s*1.932,.083*side,1.5),(.135,.046,3),DARK)
        for side in SIDES:
            box((0,side*.09,2.939),(3.986,.032,.122),DARK)
            box((0,side*.108,2.888),(3.988,.009,.019),JADE)
    with block("Pale limestone reveals"):
        if opening:
            low = .704 if window else 0
            n = 4 if window else 6
            for s in SIDES:
                ctr = s*.951
                box((ctr,0,(2.429+low)/2),(.252,.163,2.429-low),DARK)
                for j in range(n):
                    z = low+(2.429-low)*j/n
                    w = .113 if j not in (0,n-1) else .126
                    worn(ctr-w,ctr+w,z+.002,z+(2.429-low)/n-.002,
                         0,.216,pick(TAN),chip=.025,bevel=.008)
            if window:
                worn(-.851,.851,.705,.85,0,.227,SALT)
            worn(-.866,.866,HEAD,2.441,0,.219,TAN[2])
            for side in SIDES:
                y = .102*side
                for i in range(9):
                    a = (i-4)*.24
                    def arch(x, rise):
                        return 2.29+.413*(1.-(x/1.186)**2) + rise
                    x1,x2 = a-.116,a+.116
                    q = .15 if i!=4 else .22
                    outline([(x1,arch(x1,0)),(x2,arch(x2,0)),
                             (x2,arch(x2,q)),(x1,arch(x1,q))],y,.018,pick(TAN))
                crest(0,y*1.074,2.759,.122,side)
                for s in SIDES:
                    box((s*.943,y,2.302),(.228,.027,.067),JADE)
                    box((s*.941,y,2.406),(.257,.029,.043),OLD)
        else:
            for side in SIDES:
                y = side*.099
                c = .819
                outline([(-c,1.448),(-.549,1.788),(0,1.907),(.549,1.788),(c,1.448),
                         (.541,1.235),(-.541,1.235)],y,.015,DARK)
                crest(0,side*.103,1.648,.173,side)
                tides(0,side*.109,1.452,.811,.193,JADE)
                lights(0,side*.113,1.34,.046,side)


def _door(stone):
    # Rotate around Blender +Z (Unity -Y) toward the harbour. The leaf sits
    # proud of the frame so the reverse face clears the doorpost at 90 degrees.
    with pivot("Door",(HALF,-.055,0)):
        with block("Rebated leaf and weatherboard"):
            box((0,-.093,1.13),(1.632,.028,2.249),TAR)
            for j in range(9):
                x = (j-4)*.18
                box((x,-.093,1.126),(.176,.034,2.22),pick(WOOD) if not stone else pick((BLUE,LAGOON,BLUE)))
            for side in SIDES:
                y = -.093+side*.024
                for s in SIDES:
                    box((s*.743,y,1.128),(.132,.02,2.221),BEAM if not stone else BLACK)
                for z in (.076,.337,1.814,2.172):
                    box((0,y,z),(1.596,.018,.104),BEAM if not stone else BLACK)
                stripe((-.682,y,.428),(.685,y,1.736),.135,.017,BEAM if not stone else BLACK)
                box((0,y+side*.008,.105),(1.583,.011,.033),OLD)
            for j in range(7):
                rhombus((j-3)*.18,-.112,2,.044,.09,GOLD if j==3 else PINE)
        with block("Pintles and long forged straps"):
            for z in (.326,1.817):
                for i in range(3):
                    a = z+(i-1.5)*.067
                    rod((.814,-.094,a),(.814,-.094,a+.064),.037,BRONZE if i==1 else BLACK,8)
                outline([(.78,z+.044),(.303,z+.054),(.224,z+.091),(.095,z),
                         (.224,z-.091),(.303,z-.054),(.78,z-.044)],-.132,.017,IRON)
                for x in (.229,.486,.722):
                    dot((x,-.141,z),.024)
            for side in SIDES:
                y = -.093+side*.047
                rod((-.572,y,1.091),(-.572,y+side*.018,1.091),.108,BLACK,8)
                dot((-.572,y+side*.016,1.139),.042,SUN,side*Y,.031)
                ring((-.572,y+side*.04,1.052),.082,.014,BRASS,side*Y,12,5)
            crest(0,-.134,1.314,.189)
            tides(0,-.112,1.43,.542,.178,BONE if stone else LAGOON)
            dot((0,-.117,.682),.051,BLACK,depth=.019)
            for j in range(6):
                x = -.51 + j*.196
                dot((x,-.134,.085),.012,SUN)
            for j in range(8):
                x = (j-3.5)*.151
                dot((x,-.13,1.818),.016,SUN)


def _window(stone):
    with block("Open mullions and carved sill"):
        for x in (-.781,0,.781):
            box((x,0,1.553),(.083,.122,1.421),BEAM)
        for z in (.895,1.819,2.215):
            box((0,0,z),(1.634,.112,.081),BEAM)
        for side in SIDES:
            y = side*.066
            box((0,y,1.825),(1.613,.018,.024),OLD)
            box((0,y,.927),(1.607,.017,.022),JADE)
            for x in (-.78,.0,.78):
                for z in (.949,1.774):
                    box((x,y,z),(.126,.026,.067),BRONZE)
                    dot((x,y+side*.012,z),.018,GOLD,side*Y)
        for s in SIDES:
            x = s*.39
            beam((x-.336,0,1.852),(x,0,2.184),.049,PINE,.065,Y)
            beam((x+.336,0,1.852),(x,0,2.184),.049,PINE,.065,Y)
            rhombus(x,0,1.987,.098,.129,LAGOON,.043)
            rhombus(x,-.022,1.987,.051,.08,GOLD)
            for j in range(2):
                w = x+(j-.5)*.239
                box((w,0,1.363),(.021,.029,.876),IRON)
        box((0,0,.854),(1.891,.249,.072),SALT if stone else CORK)
    if stone:
        return
    with block("Folding shutters in storm blue"):
        for s in SIDES:
            x = s*1.354
            y = -.093
            box((x,y,1.549),(.582,.023,1.359),BEAM)
            for j in range(9):
                box((x,y-.012,1.063+j*.12),(.49,.035,.107),
                    BLUE if j%3 else LAGOON, (.142,0,0))
            for k in SIDES:
                box((x+k*.269,-.117,1.547),(.056,.054,1.336),BLUE)
                z = 1.549+.621*k
                box((x,-.117,z),(.546,.061,.086),BLUE)
                box((x,-.144,z),(.216,.021,.046),BLACK)
                dot((x,-.155,z),.018,SUN)
            rhombus(x,-.139,1.541,.123,.171,BRONZE)
            rhombus(x,-.147,1.541,.092,.123,BONE)


def wall(*,stone=False,window=False,door=False):
    if stone:
        _stone_frame(door or window,window)
    else:
        _oak_frame(door or window,window)
    if window:
        _window(stone)
    if door:
        _door(stone)
