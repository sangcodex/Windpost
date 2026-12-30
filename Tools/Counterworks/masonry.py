"""Irregular sea-stone stopper with a continuous split from crown to sill."""

from bench import (BRASS, BRONZE, DARK, FLAG, GOLD, JADE, MOSS, OLD, SALT, SHALE, SIDES, TAN, dot,
                   rhombus, tides)
from geo import U, V, block, box, locator, outline, pick, pipe, pivot, rod, sweep

LEVELS = (0,.378,.836,1.346,1.849,2.364,2.8)
FAULT = (.214,-.083,.123,-.054,.269,-.127,.035)
LEFT = (-.589,-.514,-.728,-.597,-.779,-.623)
RIGHT = (.694,.543,.764,.592,.731,.588)
COUNT = 12


def _slices(i):
    # Different joints in each course. The two centre chunks share the same break curve.
    bottom,top = LEVELS[i],LEVELS[i+1]
    jag = (.087,-.063,.127,-.089,.072,-.105)[i]
    fracture = [(FAULT[i],bottom),(.69*FAULT[i]+.31*FAULT[i+1]+jag,bottom+(top-bottom)*.327),
                (.35*FAULT[i]+.65*FAULT[i+1]-jag,bottom+(top-bottom)*.704),(FAULT[i+1],top)]
    lo,hi = LEFT[i],RIGHT[i]
    west,east = (-1.011,1.295) if i%2 else (-1.31,1.104)
    bounds = [[(x,bottom),(x,top)] for x in (-1.8,west,lo,hi,east,1.8)]
    bounds.insert(3,fracture)
    for k in range(6):
        left,right = bounds[k],bounds[k+1]
        group = (i//2)*4 + (0,0,1,2,3,3)[k]
        yield group,i,k,left,right


def _stone(i,k,left,right):
    top,base = LEVELS[i+1],LEVELS[i]
    zlo,zhi = base+(.004 if i else 0),top-(.004 if i!=5 else 0)
    xlo = left[0][0]+(.004 if k else 0)
    xhi = right[0][0]-(.004 if k!=5 else 0)
    face_y = -U(.177,.199)
    core_y = .172
    broken = k in (2,3)
    color = pick(SHALE) if i in (0,5) else pick(FLAG)
    if broken:
        color = pick(TAN) if i not in (0,5) else pick(FLAG)
    radius = U(.023,.059)
    path = []
    def border(inset,y):
        contour = []
        for edge,s in ((right,1),(left,-1)):
            edge_pts = []
            if len(edge)==2:
                xx = (xhi if s>0 else xlo)-s*inset
                edge_pts = [(xx-s*radius,zlo+inset),(xx,zlo+radius+inset),
                            (xx,zhi-radius-inset),(xx-s*radius,zhi-inset)]
            else:
                for j,(x,z) in enumerate(edge):
                    widen = .021 if j in (0,3) else .023+.016*((i+j)%2)
                    z = zlo+inset if j==0 else zhi-inset if j==3 else z
                    edge_pts.append((x-s*(widen+inset),z))
                    if y==face_y:
                        path.append((x-s*(widen+inset+.014),face_y-.002,z))
            contour.extend(edge_pts if s>0 else reversed(edge_pts))
        return [(x,y,z) for x,z in contour]
    sweep([border(.013,core_y),border(0,core_y-.013),border(0,face_y+.021),border(.021,face_y)],
          color,smooth=False)
    # Each chunk carries its own recessed mortar. Seal hairline seams but keep
    # the centre fracture open and leave no continuous slab after a collapse.
    backing = []
    for edge,s in ((right,1),(left,-1)):
        def lip(j,n,x,z):
            depth = .017 if n==2 else -.025
            if x in (-1.8,1.8):
                depth = -.013
            if z!=0 and z!=2.8:
                z += -.013 if j==0 else .013 if j==n-1 else 0
            else:
                z += .009 if z==0 else -.009
            return x+s*depth,z
        band = [lip(j,len(edge),x,z) for j,(x,z) in enumerate(edge)]
        backing.extend(band if s>0 else reversed(band))
    outline(backing,-.104+.006*k+.012*(i%2),.019,DARK)
    if broken:
        s = 1 if k==2 else -1
        # Exposed inner metal leaf, plus short tributary cracks across the bedding.
        pipe(path,.011,OLD if i in (0,5) else BRASS,5)
        p = V(path[2 if (i+k)%2 else 1])
        f = face_y-.003
        room = min(.36,abs(p.x-(xlo if k==2 else xhi))-.061)
        if i+k not in (3,6):
            direction = 1 if p.z<(base+top)*.5 else -1
            xrun = room*(.69+.09*((i+k)%4))*s
            zrun = direction*(.089+.04*((2*i+k)%3))
            outline([(p.x,p.z),(p.x-xrun*.46,p.z+zrun*.67),(p.x-xrun*.593,p.z+zrun*.42),
                     (p.x-xrun,p.z+zrun),(p.x-xrun*.613,p.z+zrun*.21),(p.x-xrun*.49,p.z+zrun*.38)],
                    f,.009,DARK)
        if i in (2,3):
            origin = -.457 if k==2 else .441
            rhombus(origin,f,(base+top)/2,.104,.142,BRONZE)
            rhombus(origin,f-.012,(base+top)/2,.071,.101,JADE)
            rhombus(origin,f-.02,(base+top)/2,.027,.053,GOLD)
    else:
        center = (xlo+xhi)/2
        if i in (0,5):
            z = (zlo+zhi)/2
            span = (xhi-xlo)*.5-.054
            box((center,face_y,z),(span*2,.032,.196),MOSS)
            tides(center,face_y-.022,z-.029,span*.857,.081,BRASS)
            for s in SIDES:
                dot((center+s*(span-.023),face_y-.017,z),.016,OLD)
        else:
            for j in range(2+(i+k)%3):
                x = U(xlo+.063,xhi-.08)
                z = U(zlo+.053,zhi-.068)
                r = U(.014,.063)
                outline([(x-r,z),(x+r,z+.019),(x+.021,z-.022)],face_y,.004,
                        pick((MOSS,FLAG[2],SHALE[4],FLAG[0])))
            if (i+k)%3==0:
                for j in range(3):
                    x = center+(j-1)*.068
                    z = base+.073+.051*(j%2)
                    rod((x,face_y,z),(x,face_y-.043,z),.041,SALT,6,tip=.018)
                    dot((x,face_y-.042,z),.012,DARK)


def _mass(pieces):
    # Integrate the width of each linear band, then average by occupied area.
    mass,xm,zm = 0.,0.,0.
    for _,i,k,left,right in pieces:
        if len(left)!=len(right):
            if len(left)==2:
                left = [(left[0][0],z) for _,z in right]
            else:
                right = [(right[0][0],z) for _,z in left]
        for (l1,z1),(l2,z2),(r1,_),(r2,_) in zip(left,left[1:],right,right[1:]):
            a,b = r1-l1,r2-l2
            w = (z2-z1)*(a+b)/2
            mass += w
            xm += (z2-z1)/6*(r1*r1+r1*r2+r2*r2-l1*l1-l1*l2-l2*l2)
            zm += w*(z1+(z2-z1)*(a+2*b)/(3*(a+b)))
    return xm/mass,-.011,zm/mass


def fracture():
    groups = [[] for _ in range(COUNT)]
    for i in range(6):
        for piece in _slices(i):
            groups[piece[0]].append(piece)
    for idx,pieces in enumerate(groups):
        with pivot(f"Chunk{idx}",_mass(pieces)), block("Split course"):
            for _,i,k,left,right in pieces:
                _stone(i,k,left,right)
    locator("Breach",(0,-.201,1.346))
    return {}
