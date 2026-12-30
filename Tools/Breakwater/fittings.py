"""Metal castings, chain tackles and plank details common to the six tideworks."""
from __future__ import annotations

from math import cos, sin, tau

from bench import (BEAM, BLACK, BLUE, BRASS, BRONZE, GOLD, JADE, LANTERN, OAK, OLD, PINE, RED, SIDES,
                   TAR, WOOD, dot, plank)
from geo import FRONT, UP, V, beam, box, face, frame, pick, place, rod, sweep, turned

ROPE = "Wood_cb9356"
HEMP = "Wood_b88656"


def rim(center,r,band,width,metal,axis=FRONT,n=20):
    # A rectangular section carries specular highlights on the inside of the hoop.
    a,b,d = frame(axis)
    u = [a*cos(tau*i/n)+b*sin(tau*i/n) for i in range(n)]
    cycle = [(-width/2,r), (width/2,r), (width/2,r-band), (-width/2,r-band)]
    sweep([[V(center)+d*z+k*rad for k in u] for z,rad in cycle],metal,closed=True,smooth=False)


def gear(center,r,axis=FRONT,*,teeth=12):
    a,b,d = frame(axis)
    p = V(center)
    rim(p,r*.85,.173*r,.32*r,OLD,d,teeth*2)
    rim(p+d*.174*r,r*.788,.063*r,.043*r,GOLD,d,teeth*2)
    for i in range(teeth):
        t = i*tau/teeth
        u,v = a*cos(t)+b*sin(t),b*cos(t)-a*sin(t)
        beam(p+u*(.826*r),p+u*r,.181*r,BRASS,.266*r,v)
        if i%2==0:
            beam(p+u*(.113*r),p+u*r*.703,.168*r,JADE,.247*r,v)
    turned(p,[(-.2*r,.304*r),(.203*r,.304*r),(.276*r,.231*r)],BRONZE,8,d)
    rod(p,p+d*(.3*r),.16*r,GOLD,6)


def coiled(center,r,h,axis=UP,count=4):
    a = V(center)
    turned(a,[(-h*.5,r), (h*.5,r)],BEAM,12,axis)
    for i in range(count):
        z = h*((i+.5)/count-.5)
        turned(a,[(z-h*.491/count,r*.986),(z,r*1.078),(z+h*.491/count,r*.986)],
               HEMP if i%2 else ROPE,12,axis,caps=False)


def deck(width,edge,*,fascia=0):
    # Treads have bevelled noses, a black caulk line and two countersunk studs per seam.
    box((0,fascia/2,-.087),(width,4-fascia,.064),TAR)
    for j in range(16):
        y = (j-7.5)*.25
        plank(-width/2,width/2,-.064,0,y,.248,pick(OAK),.006)
        for s in SIDES:
            dot((s*(edge-.11),y,-.008),.022,BRONZE,UP,.0093)
            u = (.293+.198*((j+(2 if s<0 else 0))%4))*s
            face([(u-.187,y-.024,.0006),(u+.018,y-.012,.0006),
                  (u+.197,y+.01,.0006),(u-.036,y+.005,.0006)],pick(WOOD))
    for s in SIDES:
        box((s*edge,0,-.098),(.023,4,.198),OLD)
        box((s*(width/2-.058),0,-.115),(.116,4,.114),BEAM)
        box((0,1.941*s+(fascia if s<0 else 0),-.132),(width-.206,.118,.08),PINE)


def signal_post(center,h):
    with place(center,scale=h):
        turned((0,0,0),[(0,.168),(.183,.168),(.216,.101),(.783,.091),(.837,.126)],BLUE,8)
        for z in (.151,.57,.714):
            rod((0,0,z),(0,0,z+.04),.124,BRASS)
        rod((0,0,.80),(0,0,.951),.095,LANTERN)
        turned((0,0,0),[(.935,.151),(.961,.151),(1,.064)],RED,8,smooth=False)
        for s in SIDES:
            box((s*.091,0,.872),(.017,.067,.16),BLACK)
