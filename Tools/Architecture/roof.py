"""Compound roofs built from lapped, slightly cambered, fired-clay shingles."""
from math import sin, cos, pi, ceil
import geo
from geo import *
from palette import *


def depth_curve(t, arched):
    return (.5-.5*cos(pi*t)) if arched else .43*t+.57*t*t


def roof_z(x, y, w, d, eave, rise, arched=False, sag=.16):
    return eave + rise*depth_curve(1-abs(y)/(d*.5), arched) + sag*(x/(w*.5))**2


def _skin(w,d,eave,rise,arched,sag,tiles,pitch,skip):
    half = d*.5
    z = lambda x, y: roof_z(x,y,w,d,eave,rise,arched,sag)
    count = max(3,round(half/pitch))
    step = half/count
    lanes = max(2,round(w/(pitch*1.45)))
    span = w/lanes
    for side in (-1,1):
        def point(x,s,delta=0.):
            y = side*(half-s)
            return V((x,y,z(x,y)+delta))
        with block('Cedar sheathing'):
            for j in range(count):
                for k in range(min(10,lanes)):
                    a = w*(k/min(10,lanes)-.5)
                    b = a+w/min(10,lanes)
                    pts = [point(a,j*step),point(b,j*step),point(b,(j+1)*step),point(a,(j+1)*step)]
                    prism(pts,(0,0,-.112),pick(GRAIN))
        with block('Hand-cut roof tiles'):
            for row in range(count):
                start = row*step-.031
                for col in range(lanes+(row%2)):
                    x0 = span*(col-row%2*.5)-w*.5
                    x1 = min(x0+span,w*.5)-.005
                    x0 = max(x0,-w*.5)+.005
                    if skip and skip((x0+x1)*.5,side*(half-start)):
                        continue
                    t = start+U(-.011,.011)
                    slope = U(-.009,.009)
                    h = U(.017,.026)
                    high = min(start+step+.095,half)
                    rings = []
                    for u in ((0,.19,.5,.81,1) if tiles is BLUE else (0,.5,1)):
                        x = x0+(x1-x0)*u
                        toe = t+(u-.5)*slope+(abs(u-.5)**2*.239 if tiles is BLUE else abs(u-.5)*.015)
                        r = h+.012*(1-4*(u-.5)**2)
                        rings.append([point(x,toe,r-.041),point(x,toe-.002,r+.047),
                                      point(x,toe+.012,r+.060),point(x,high,r-.004)])
                    tone = pick(tiles)
                    if geo.far:
                        a,b = rings[0],rings[-1]
                        for quad in ([a[2],b[2],b[3],a[3]],[a[0],b[0],b[2],a[2]]):
                            face(quad if side<0 else quad[::-1],tone)
                    else:
                        sweep(rings,tone,reverse=side<0,smooth=False)
        with block('Rafter tails',.008):
            n = max(3,int((w-.12)/.57))
            for i in range(n+1):
                x = (w-.18)*(i/n-.5)
                a = point(x,.018,-.143)
                b = point(x,min(half,.81),-.145)
                beam(a,b,.113,pick(GRAIN),.166)
                box(a-Vector((0,side*.016,.016)),(.093,.083,.142),OAK)
            for i in range(min(8,lanes)):
                a = w*(i/min(8,lanes)-.5)
                b = a+w/min(8,lanes)
                beam(point(a,.018,-.062),point(b,.018,-.062),.13,CEDAR,.137,Y)
        for end in (-1,1):
            x = end*(w*.5+.005)
            arc = [point(x,half*i/18,-.079) for i in range(19)]
            with block('Raking bargeboard',.009):
                for a,b in zip(arc,arc[1:]):
                    beam(a,b,.127,CEDAR,.22)
            with block('Raking inlay'):
                pipe([p+V((end*.066,0,-.018)) for p in arc],.014,PINE,6)
                pipe([p+V((end*.066,0,.079)) for p in arc],.025,OAK,7)


def roof(w,d,eave,rise,tiles=CLAY,pitch=.21,arched=False,sag=.16,skip=None,finials=True):
    _skin(w,d,eave,rise,arched,sag,tiles,pitch,skip)
    count = max(2,round(w/.34))
    r = .147 if w>4 else .102
    with block('Barrel ridge caps'):
        for i in range(count):
            x = (i/count-.5)*w
            end = x+w/count+.032
            rings = []
            for u in (x,end):
                z = roof_z(u,0,w,d,eave,rise,arched,sag)+.034
                a = [pi*j/8 for j in range(0,9,2 if geo.far else 1)]
                rings.append([(u,r*cos(t),z+r*sin(t)) for t in a]+[(u,(r-.041)*cos(t),z+(r-.041)*sin(t)) for t in reversed(a)])
            sweep(rings,pick(tiles),smooth=False)
        if finials:
            for sign in (-1,1):
                p = V((sign*(w*.5-.075),0,eave+rise+sag+.1))
                turned(p,[(0,.087),(.045,.106),(.104,.064),(.18,.034),(.23,.014)],IRON)
                ball(p+UP*.22,.047,BRASS,8,4)
                turned(p,[(.237,.043),(.28,.077),(.39,.005)],OXIDE,6,smooth=False)


def gables(w,d,over,eave,rise,wall=WALL,arched=False,sag=.16,detail=False):
    """Walls stop short of the roof skin. The gable edges follow its curvature."""
    half = d*.5-over
    for side in (-1,1):
        with place((side*(w*.5-over),0,0),side*pi*.5):
            p = lambda t: roof_z(w*.5-over,t,w,d,eave,rise,arched,sag)
            curve = [(t,p(t)-.045) for t in (half*(j/18-1) for j in range(37))]
            with block('Limewashed gable'):
                outline([(-half,eave-.166),(half,eave-.166)]+curve[::-1],.087,.19,wall)
            if detail:
                with block('Cross ties',.012):
                    box((0,-.028,eave+.11),(2*half+.12,.14,.169),CEDAR)
                    for s in (-1,1):
                        beam((s*(half-.155),-.035,eave+.117),(s*(half-1.56),-.035,p(half-1.56)-.228),.123,GRAIN[0],.12,Y)
                        beam((s*(half-1.2),-.041,eave+.146),(s*(half-1.2),-.041,p(half-1.2)-.07),.133,GRAIN[2],.126,Y)
                        beam((s*.117,-.041,p(.117)-.16),(s*.78,-.041,p(.78)-.19),.13,GRAIN[5],.129,Y)


def gutters(w,d,eave,rise,sag=.16,front=True,downpipes=(-1,1),near_end=False):
    for side in ((-1,1) if front else (1,)):
        with place(rot=0. if side<0 else pi):
            def point(x):
                return V((x,-d*.5-.051,roof_z(x,d*.5,w,d,eave,rise,sag=sag)-.058))
            with block('Folded copper rain gutter'):
                for j in range(10):
                    a,b = (w*(u/10-.5) for u in (j,j+1))
                    pipe([point(a),point(b)],.074,pick(PATINA),10)
                for j in range(17):
                    x = (w-.04)*(j/16-.5)
                    rod(point(x)-X*.023,point(x)+X*.023,.084,BRONZE,10)
                pipe([point(w*(i/20-.5))+V((0,-.061,.044)) for i in range(21)],.011,DARK_GOLD,5)
            with block('Rainwater leaders'):
                for sign in downpipes:
                    x = (side if near_end else sign)*(w*.5-.769)
                    p = point(x)
                    path = [p,p-UP*.19,p+V((0,.035,-.278)),p+V((0,.449,-.51)),
                            p+V((0,.492,-.576)),p+V((0,.492,-.75)),
                            V((x,p.y+.492,.84)),V((x,p.y+.469,.733)),V((x,p.y+.364,.602)),
                            V((x,p.y+.331,.534)),V((x,p.y+.331,.272)),V((x,p.y+.255,.214))]
                    pipe(path,.067,OXIDE,11)
                    for loc in [path[1],path[5],path[6],path[9],path[5].lerp(path[6],.42)]:
                        turned(loc,[(-.038,.071),(-.027,.080),(.027,.08),(.039,.071)],BRONZE,10)
                        ring(loc+UP*.026,.076,.008,BRASS,UP,10,5)


def chimney(height=1.95):
    locator('Smoke',(0,0,height+.257))
    with block('Chimney breast',.017):
        box((0,0,height*.5),(.721,.645,height),MORTAR)
        for i in range(ceil(height/.194)):
            for side in range(4):
                with place(rot=side*pi*.5):
                    w,d = (.810,.717) if side%2==0 else (.717,.810)
                    n = 3 if (i+side)%2 else 2
                    for j in range(n):
                        x = w*((j+.5)/n-.5)
                        z = (i+.5)*.194
                        box((x,-d*.5+.05,z),(w/n-.009,.112,.184),pick(BRICK))
        for z,s,c in [(height-.152,.874,CEDAR),(height-.072,.929,SLATE[1]),(height+.038,.971,SLATE[3])]:
            box((0,0,z),(s,s-.078,.103),c)
    with block('Pot cowls'):
        for x in [-.2,.2]:
            turned((x,0,height+.076),[(0,.164),(.052,.175),(.077,.149),(.24,.127),(.284,.153),(.329,.152),(.331,.101)],'Ceramic_a74d30',12)
            rod((x,0,height+.4),(x,0,height+.41),.1,ESPRESSO,12)
