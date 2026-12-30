"""Creased paper courier with wax insignia."""
from math import sin, cos, tau

import geo
from geo import UP, V, X, Y, block, face, pipe, ring, turned
from nautical import BLUE, SEAL
from palette import ENAMEL, GOLD

BUFF = 'Fabric_f9e2bf'
IVORY = 'Fabric_fff8dd'
BOND = 'Fabric_eed8b5'
CREASE = 'Fabric_c0a078'


def sheet(points, color, depth=.001):
    verts = list(map(V, points))
    normal = (verts[1]-verts[0]).cross(verts[2]-verts[0]).normalized()
    geo.prism(verts,normal*depth,color)


def paper_boat():
    bow = V((0.,-.275,.118))
    stern = V((0.,.275,.118))
    top = V((0.,0.,.211))
    with block("Folded deck"):
        for sign in [-1,1]:
            middle = V((sign*.094,0,.084))
            keel = V((sign*.051,0,-.024))
            for end in [bow,stern]:
                foot = V((sign*.047,end.y*.547,-.016))
                sheet([middle,end,foot],IVORY)
                sheet([keel,middle,foot],BUFF)
                sheet([end,top,middle],BOND if sign < 0 else IVORY)
                sheet([end,middle+UP*.002,keel+UP*.006],IVORY if sign<0 else BUFF)
                sheet([end,keel,foot],BOND)
                for j in range(8):
                    a = (j+.08)/8.
                    b = (j+.59)/8.
                    first = middle.lerp(end,a)
                    second = middle.lerp(end,b)
                    inward = V((.0022*sign,0,-.011))
                    shift = X*.0014*sign
                    face([first+shift,second+shift,second+inward,first+inward],ENAMEL if j%2 else BLUE)
                pipe([middle+UP*.002,end+UP*.001],.00145,CREASE,5)
                pipe([top,end],.00174,IVORY,5)
            sheet([top, middle.lerp(bow,.391),middle.lerp(stern,.391)],IVORY)
            center = V((sign*.098,0,.075))
            axis = V((sign,0,.013))
            turned(center,[(-.005,.029),(.001,.036),(.008,.032),(.012,.025)],ENAMEL,18,axis,smooth=True)
            ring(center+axis*.012,.022,.0024,SEAL,axis,16,5)
            n = center+axis*.011
            outline = [n+(Y*cos(q*tau/10)+UP*sin(q*tau/10))*(.018 if q%2==0 else .009) for q in range(10)]
            geo.prism(outline,axis*.0027,GOLD)
