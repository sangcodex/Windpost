"""Small-scale enamel, joint casings and salvage from the old harbour."""
from __future__ import annotations

from math import cos, pi, sin, tau

from atelier import V, X, Y, Z, ellipse, frame
from tidework import (AQUA, BLUE, BONE, BRONZE, CORD, FLAX, GILT, GOLD, GREEN, INK, LAMP, MIDNIGHT,
                      MINT, OXIDE, PATINA, PEARL, PITCH, RED, SALT, SHADOW, SIDES, SILVER, STEEL,
                      TEAK, TIDE, WAVE, WRECK, Piece)

F = -Y
RUST = "Brass_CopperOxide_A44F2E"
TURQUOISE = "Brass_Seaglass_279495"
PATENT = "Paint_Signal_D24623"
EMBER = "Glow_Tally_FF631E"
WHITE = "Glow_Hearth_FFE9AA"
LIGHTNING = "Glow_Static_83FFFF"
TAR = "Metal_Tar_202639"
NAVY = "Paint_Broadside_1A3858"
GULF = "Paint_Strait_256679"
VIOLET = "Ceramic_Iris_67468A"
CARAPACE = "Ceramic_Sunset_D14935"
RUBY = "Ceramic_DeepCoral_781A34"
WAX = "Ceramic_Wax_FCC579"
SEAL = "Fabric_Seal_C63325"


class Enamel(Piece):
    """Atelier part with reliable matching silhouettes at two resolutions."""

    def egg(self,c,r,mat,*,power=1.,tilt=None,n=14,tint=None):
        self.oval(c,r,mat,7 if self.far else n,4 if self.far else n//2,
                  power=power,tilt=tilt,tint=tint)

    def pin(self,c,n,r,mat=GOLD,h=.006):
        c = V(c)
        self.sweep((c-n*h*.5,c+n*h*.5),(r,r*.79),mat,5 if self.far else 7,1,soft=False)

    def casing(self,start,end,r,mat,*,count=12):
        u,v = V(start),V(end)
        widths = (r,r) if isinstance(r,(float,int)) else r
        sections = [(0,widths[0]*.807),(.139,widths[0]),(.862,widths[1]),(1,widths[1]*.821)]
        if self.far:
            sections = [(0,widths[0]),(1,widths[1])]
        self.sweep([u.lerp(v,t) for t,r in sections],[r for t,r in sections],mat,
                   7 if self.far else count,1)

    def lozenge(self,c,n,h,w,depth,mat,guide=Z):
        a,b = frame(n,guide)
        rim = [c+a*h,c+b*w,c-a*h,c-b*w]
        self.skin([[c+(p-c)*s+n*d for p in rim] for s,d in ((1,-depth*.5),(.987,0),(.43,depth))],
                  mat,soft=False)

    def link(self,points,wire,*,guide=Z):
        coords = [V(p) for p in points]
        if self.far:
            self.line(coords,wire*1.87,STEEL,guide)
            return
        for i,(p,q) in enumerate(zip(coords,coords[1:])):
            a = (q-p).normalized()
            b,c = frame(a,guide)
            width = wire*2.17
            link = ellipse((p+q)*.5,((p-q).length*.5+wire*1.91,width),10,a,b if i%2 else c,.746)
            self.rim(link,wire,OXIDE if i%2 else STEEL,5)

    def shutter(self,c,n,r):
        self.shield(c,n,r,TAR,.031,count=10)
        self.shield(c+n*.017,n,r*.86,GILT,.021,count=10)
        self.shield(c+n*.033,n,r*.718,NAVY,.015,count=10)
        a,b = frame(n,Z)
        for s in (-1,1):
            edge = [(0,.537),(.527,.039),(.119,-.403)]
            pts = [c+n*.044+b*(x*s*r)+a*(z*r) for x,z in edge]
            self.line(pts,[r*.057,r*.099,r*.049],GOLD,n,steps=1,sides=5)
        self.lozenge(c+n*.044,n,r*.233,r*.117,.009,EMBER)

    def heart(self,c,n,r):
        c = V(c)
        self.shield(c-n*r*.32,n,r*1.21,TAR,r*.79,count=12)
        self.shield(c-n*r*.092,n,r*1.099,RUST,r*.357,count=12)
        self.lens(c,n,(r*.98,r*.863,r*.53),EMBER,guide=Z,count=18)
        self.ring(c+n*r*.05,n,r*.962,r*.117,GOLD,count=16)
        self.lozenge(c+n*r*.521,n,r*.682,r*.434,r*.102,WHITE)
        if not self.far:
            a,b = frame(n,Z)
            for k in range(7):
                u = a*cos(tau*k/7)+b*sin(tau*k/7)
                self.pin(c+u*r*1.107+n*r*.101,n,r*.079,PEARL,r*.073)
