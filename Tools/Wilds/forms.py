"""Shared anatomy, jewellery and hard-surface work for the Echo Atlas bestiary."""
from __future__ import annotations

import sys
from pathlib import Path
from random import Random
from math import radians

sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(HERE.parent/"Characters"))
import atelier
from atelier import *

atelier.SOURCE=ROOT/"ArtSource"/"Wilds"
atelier.CHECKS=ROOT/".local"/"Wilds"
MODEL_DIR=atelier.SOURCE
OUT=atelier.CHECKS
SIDES=(("L",1.),("R",-1.))
rng=Random(279)
rand=rng.uniform
pick=rng.choice
P=Part

PEARL="Eye_Glint_FFFBD7"
IVORY="Matte_Bone_F1D395"
CLOUD="Fur_Cloud_FFF8DC"
INK="Matte_Ink_191B29"
BLACK="Eye_Pupil_10121C"
COAL="Metal_Forged_322E35"
GOLD="Brass_Honey_DE9133"
LIGHT="Brass_Sunbeam_FFCF61"
BRONZE="Metal_Pitted_805231"
PATINA="Metal_Aged_357A75"
STORM="Metal_Blued_233C47"
CARMINE="Fabric_Wine_9E2531"
SCARLET="Fabric_Silk_D34327"
TEAL="Fabric_Lagoon_1D6978"
LEATHER="Leather_Sienna_874729"
BRIDLE="Leather_Ochre_BD6B36"
COCOA="Leather_Cherry_482127"
DARKWOOD="Wood_Weathered_643B2B"
OAK="Wood_Gold_A86939"
HONEY="Wood_Ash_D08C4A"
GEM="Eye_Turquoise_64E6F1"
EMBERS="Glow_Lantern_FFB52A"


def blend(a,b,t):
    f=clamp(t)
    return tuple(u+(v-u)*f for u,v in zip(a,b))


def stripe(x,w):
    return exp(-((x/w)**2))


def body_loft(k,sections,mat,n=20,steps=3,power=1.,warp=None,**kw):
    """Longitudinal sections in ordered forward-to-rear Y, with Z, radii X/Z and optional center X."""
    rows=[]
    for y,z,rx,rz,cx in interpolate([(*q,0.) if len(q)==4 else q for q in sections],steps):
        row=ellipse((cx,y,z),(max(rx,.0003),max(rz,.0003)),n,X,-Z,power)
        if warp:
            row=[warp(v,tau*j/n) for j,v in enumerate(row)]
        rows.append(row)
    return k.skin(rows,mat,**kw)


def ring(k,p,axis,r,w,mat,n=16,sides=5):
    a,b=frame(V(axis),X)
    return k.rim(ellipse(p,scalar_radius(r),n,a,b),w,mat,sides)


def raised(k,p,axis,r,mat,thick=.012,decor=LIGHT,n=11):
    d=V(axis).normalized()
    c=V(p)
    k.disk(c,d,r,thick,mat,n)
    if decor:
        k.disk(c+d*thick*.53,d,r*.62,thick*.47,decor,n)


def panel(k,p,w,d,h,mat,edge=.15,power=.32,n=16):
    c=V(p)
    a,b,v=.5*w,.5*d,.5*h
    cutter=min(a,b,v)*edge
    rows=[ellipse(c+Z*z,(a-m,b-m),n,power=power) for z,m in
          [(-v,cutter),(-v+cutter,0.),(v-cutter,0.),(v,cutter)]]
    return k.skin(rows,mat)


def shell(k,rings,mat,n=16,steps=2,power=1.,guide=X,**kw):
    pts=[p for p,r in rings]
    radii=[r for p,r in rings]
    return k.sweep(pts,radii,mat,n,steps,guide,power=power,**kw)


def wire(k,points,w,mat,n=6,steps=2,guide=X,**kw):
    return k.sweep(points,w,mat,n,steps,guide,**kw)


def plate(k,outline,offset,mat,bevel=.05,soft=False):
    """A rounded, capped polygon with an outer bevel ring."""
    axis=V(offset)
    pts=[V(q) for q in outline]
    if sum(p.cross(q).dot(axis) for p,q in zip(pts,pts[1:]+pts[:1]))<0:
        pts.reverse()
    c=sum(pts,V())/len(pts)
    k.skin([[p.lerp(c,bevel) for p in pts],[p+axis*.15 for p in pts],
            [p+axis*.85 for p in pts],[p.lerp(c,bevel)+axis for p in pts]],mat,soft=soft)


def tuft(k,start,end,wide,deep,mat,normal,bend=.16,n=7):
    p,q=V(start),V(end)
    direction=q-p
    axis=V(normal).normalized()
    bump=axis*direction.length*bend
    side=axis.cross(direction)
    if side.length<.001:
        side=direction.orthogonal()
    k.sweep([p,p.lerp(q,.29)+bump*.73,p.lerp(q,.66)+bump,q],
            [(wide*.72,deep*.63),(wide,deep),(wide*.69,deep*.64),(.00035,.00027)],mat,n,1,side)


def crystal(k,base,tip,r,tones,n=6):
    start,end=V(base),V(tip)
    d=(end-start).normalized()
    a,b=frame(d,X)
    u=rand(0,tau)
    rim=[a*cos(u+tau*j/n)+b*sin(u+tau*j/n) for j in range(n)]
    widths=[rand(.79,1.08) for j in rim]
    rows=[]
    for t,scale in [(.0,.68),(.18,1.),(.73,.9),(.8,.87),(1.,.039)]:
        rows.append([start.lerp(end,t)+v*(scale*r*w) for v,w in zip(rim,widths)])
    k.skin(rows,lambda i,j:tones[min(len(tones)-1,(i%2)+max(0,j-1))],soft=False)


def eye(k,p,normal,r,iris,shape=1.,vertical=False):
    center,d=V(p),V(normal).normalized()
    u,v=frame(d,X)
    if v.z<0:
        u=-u
        v=-v
    for w,h,bias,depth,mat in [(1.19,1.11,-.28,.39,INK),(1.,.929,.09,.41,iris),
                               (.315 if vertical else .661,.756,.388,.17,BLACK)]:
        rows=[]
        for t in [-.86,-.63,0.,.74,.999]:
            contour=sqrt(max(.0004,1.-t*t))
            rows.append(ellipse(center+d*r*(bias+t*depth),(w*r*contour,h*r*shape*contour),14,u,v))
        k.skin(rows,mat)
    q=center+(d*.53+v*.317*shape-u*.213)*r
    k.oval(q,(r*.159,r*.136,r*.187),PEARL,8,4)
    k.oval(center+(d*.514+u*.202-v*.286)*r,(r*.064,)*3,PEARL,6,3)


def ground_row(p,scale):
    return V((p.x,p.y,max(.0005*scale,p.z)))
