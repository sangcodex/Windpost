"""Bare fingers, knotted lines and beachcomber keepsakes in millimetres."""
from math import cos, pi, sin, tau

import anatomy
import bpy
from tailor_cut import V, Y, Z, bind, cut, disk, dye, rim


def hands(hero,s,side,rope,metal,stone):
    male=hero=='Kael'
    flesh=dye(hero+'Shore',anatomy.SKIN[hero],.61)
    nail=dye('Salt rose' if male else 'Shell pink','E0A183' if male else 'FFD7C1',.41)
    p=V((s*(384 if male else 349),-76,787))
    def local(x,y,z):
        return p+V((s*x,y,z))
    def at(row):
        x,y,z=row
        return local(x,y,z)
    rows=[(z+787,w,d,p.x+x*s,y-76) for z,w,d,x,y in (
        (-26,5,28,25,0),(-20,10,40,26,0),(-10,14,43,27,0),(8,16,44,25,1),
        (24,20,43,19,3),(37,23,39,13,5),(50,25,36,3,11),(62,26,34,-5,18),
        (78,24,31,-9,24),(88,19,24,-10,25))]
    cut('Metacarpals',flesh,'arm'+side,rows,18,power=.82)
    for i in range(4):
        y=(i-1.5)*21
        size=1-i*.036
        first='Finger'+side+str(i)
        last='Tip'+side+str(i)
        bind('Proximal',flesh,first,[local(x,y,z) for x,z in
             [(24,-11),(27,-15),(26,-21),(18,-27),(5,-30),(-8,-29),(-16,-26),(-20,-20)]],
             [r*size for r in (7,10,10,10,9,10,10,8)],10,axis=Y)
        bind('Distal',flesh,last,[local(x,y,z-i*1.3) for x,z in
             [(-10,-28),(-17,-25),(-24,-17),(-27,-8),(-27,1),(-26,7),(-25,10),(-23,12)]],
             [r*size for r in (8,10,10,9,9,8,6,2)],10,axis=Y)
        bind('Nail',nail,last,[local(-35,y,z-i*1.3) for z in (-4,-1,4,8)],
             [(3,1),(6,1.1),(5,1.4),(3,.6)],8,axis=Y)
        if (i==2 and s==1) or (i==1 and s<0 and not male):
            rim('Ring',metal,first,[local(13,y+11*sin(j*tau/18),-28+11*cos(j*tau/18)) for j in range(18)],1.6)
    bind('Thenar',flesh,'Thumb'+side,[at(q) for q in ((16,-17,38),(10,-30,33),(0,-40,26),(-15,-40,20),(-26,-34,15),(-33,-23,11),(-35,-12,8),(-35,-5,7),(-32,1,7))],
         [11,14,13,12,11,10,9,8,3],12)
    bind('Thumbnail',nail,'Thumb'+side,[local(-42,y,12) for y in (-19,-15,-8,-4)],[(3,1),(6,1.2),(6,1.4),(3,.45)],8,axis=Z)
    # Follow the oval palm root below and the rounder forearm above.
    wrap=cut('Wrist knot',rope,'arm'+side,
        [(838,27,37,p.x+2*s,-64),(842,30,40,p.x-s,-62),(854,31,39,p.x-6*s,-56),
         (865,30,38,p.x-8*s,-53),(872,30,38,p.x-10*s,-48),(875,26,34,p.x-10*s,-48)],20,
        power=.89)
    for i in (1,4):
        rim('Waxed edge',metal,'arm'+side,wrap[i],1.4)
    # The setting follows the cuff instead of rotating independently on the hand.
    normal=V((s*.64,-.76,.11)).normalized()
    disk('Reef clasp',stone,'arm'+side,wrap[2][2*s]+normal,normal,8,4,7,True)


def finish(hero,body):
    male=hero=='Kael'
    rope=dye('Rust braid' if male else 'Ocean braid','672930' if male else '0E415B',.71)
    metal=dye('Burnished brass' if male else 'Sea silver','D39B53' if male else 'CDE3E1',.37,.65)
    stone=dye('Cinder glass' if male else 'Tidal shard','E89B48' if male else '00BDC1',.22,.21,.33)
    for s,side in ((-1,'R'),(1,'L')):
        hands(hero,s,side,rope,metal,stone)
        if (s==1)==male:
            continue
        c=V(((143 if male else 125)*s,1,127))
        for j in range(2):
            rim('Ankle braid',rope if j==0 else metal,'leg'+side,
                [c+V(((35 if male else 32)*sin(a),-41*cos(a),-8*j+3*sin(a))) for a in [i*tau/26 for i in range(26)]],2.2,6)
        for i in range(3):
            disk('Sea beads',metal if i!=1 else stone,'leg'+side,c+V((s*9*(i-1),-43,-8-7*(i==1))),-Y,4,6,7,True)
    from shorewear import _Fit
    fit=_Fit(body)
    before=set(bpy.context.scene.objects)
    for s in (-1,1):
        path=[]
        for i in range(41):
            t=i/40
            a=pi*t
            x=(.083 if male else .079)*sin(a)**.73
            z=1.391+.043*t
            p=fit.place(V((s*x,0,z)),V((0,-cos(a),sin(a)*.764)),3.7)
            path.append(p)
        bind('Sail cord',rope if male else metal,'Chest',path,2.3 if male else 1.8,7)
        for j in (2,4,5):
            disk('Salt bead',metal,'Chest',path[j],path[j+1]-path[j],3.3,4.,8)
    center=fit.front(0,1379,6.)
    disk('Keepsake',metal,'Chest',center,-Y,15.5,6,8)
    disk('Lucky stone',stone,'Chest',center-Y*4.5,-Y,10.,6,6,True)
    if male:
        # A second, healed mark below the left collarbone.
        scar=dye('Pale scar','E3A17F',.67)
        for x,z,slope in [(94,1322,1.12),(88,1318,1.23)]:
            line=[fit.front(x+i*8,z+slope*i*8+sin(i*4),1.9) for i in range(-4,5)]
            bind('Salt scar',scar,'Chest',line,[.3,.65,1.1,1.6,2.,1.43,1.2,.69,.25],6)
    for item in set(bpy.context.scene.objects)-before:
        fit.transfer(item)
