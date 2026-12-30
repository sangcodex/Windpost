"""Postal marque: folded vellum with a wing on either side."""
from tailoring import *


def emblem(k, c, size, side=1, winged=True):
    def at(x,z,d=0):
        return V(c)+size*V((x,side*d,z))
    shape=[(-.57,.316),(-.57,-.277),(-.544,-.313),(.544,-.313),(.57,-.277),(.57,.316)]
    badge=[at(x,z) for x,z in shape]
    if side>0:
        badge.reverse()
    k.skin([badge,[p+Y*.072*size*side for p in badge]],"Brass_Foil_B27631",soft=False)
    k.rim([p+Y*.075*size*side for p in badge],.03*size,LIGHT,5)
    pts=[(.58,.296),(0,-.053),(-.58,.296)]
    if side>0:
        pts.reverse()
    ids=[k.vertex(at(x,z,.083)) for x,z in pts]
    k.face(ids,COTTON,False)
    for s in [-1,1]:
        k.sweep([at(0,-.06,.095),at(.574*s,.298,.095)],.021*size,"Leather_Fold_78381C",5,1,Z)
        k.sweep([at(.12*s,-.058,.082),at(.54*s,-.295,.082)],.019*size,GOLD,5,1,Z)
        if winged:
            for j in range(4):
                tip=1.28-.115*j
                y=.64-j*.22
                path=[at(s*.54,.22-j*.094,.01),at(s*.78,y*.56,.027),
                      at(s*(tip-.1),y-.08,.044),at(s*tip,y,.049)]
                k.sweep(path,[(.081*size,.041*size),(.089*size,.038*size),(.046*size,.021*size),(.002*size,.002*size)],
                        LIGHT if j%2==0 else GOLD,7,2,Z)
    k.disk(at(0,-.063,.114),Y*side,.12*size,.049*size,"Fabric_Seal_A72822",12)


def rose(k,p,r,shade="Fabric_Blossom_D04945",hi="Fabric_Sunlit_F59970",axis=-Y):
    x,y=frame(axis,X)
    center=V(p)
    for j in range(7):
        a=tau*j/7.
        radial=x*cos(a)+y*sin(a)
        points=[center,center+r*radial*.42+r*axis*.2,center+r*radial*.93+r*axis*.07]
        k.sweep(points,[(r*.045,r*.03),(r*.276,r*.152),(r*.18,r*.072)],shade if j%2 else hi,7,2,-y*cos(a)+x*sin(a))
    k.disk(center+axis*.25*r,axis,r*.31,r*.235,GOLD,10)
