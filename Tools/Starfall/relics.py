"""Tide glass, oathblade and nested astrolabe. Origin is the hand socket."""
from __future__ import annotations

from math import cos, pi, sin, tau

import bmesh
import bpy
from mathutils import Vector

from anatomy import surface


def build(hero, premium, shore=False):
    caster = hero=='Lyssia'
    great = hero=='Kael'
    hot = great and premium
    rose = not great and premium
    gold=surface('Warm electrum','EEBB64' if not hot else 'D07A4E',.78,.29)
    edge=surface('Honed edge','D4EFF9' if not hot else 'FFAE67',.68,.19)
    steel=surface('Forged steel','504366' if caster else '202031' if premium else '40526A' if great else '37618B',.65,.4)
    black=surface('Niello','160F21' if premium else '131F37',.3,.56)
    grip=surface('Braided hilt','612338' if great or premium else '173D55',.04,.69)
    rune=surface('Ember seam','FF470A' if hot else 'FF3955' if rose else 'FF9C49' if great else
                 'A68CFF' if caster else '2AEEDF',.23,.3,1.8)
    if shore:
        gold=surface('Salt bronze','BD8755' if great else '89AAB7',.55,.52)
        steel=surface('Tempered iron','524440' if great else '1C505A',.65,.41)
        rune=surface('Weathered sigil','EC9C58' if great else '32D1C9',.32,.4,.62)
    parts=[]
    def loft(name,rows,mat,smooth=False):
        n=len(rows[0])
        verts=sum(rows,[])
        faces=[(i,i+n,j+n,j) for i in range(len(verts)-n) for j in [i+1 if i%n<n-1 else i-n+1]]
        faces += [tuple(range(n)),tuple(range(len(verts)-n,len(verts)))]
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata(verts,[],faces)
        mesh.materials.append(mat)
        bm=bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.to_mesh(mesh)
        bm.free()
        for p in mesh.polygons:
            p.use_smooth=smooth and len(p.vertices)==4
        ob=bpy.data.objects.new(name,mesh)
        bpy.context.collection.objects.link(ob)
        parts.append(ob)
        return ob

    def turn(name,profile,mat,n=16,x=0,y=0):
        return loft(name,[[(x+r*cos(i*tau/n),y+r*sin(i*tau/n),z) for i in range(n)] for z,r in profile],mat,True)

    def line(name,points,radius,mat,n=6):
        rows=[]
        points=list(map(Vector,points))
        for i,p in enumerate(points):
            d=(points[min(len(points)-1,i+1)]-points[max(0,i-1)]).normalized()
            a=d.orthogonal().normalized()
            if rows:
                a=last-d*last.dot(d)
                a.normalize()
            last=a
            b=d.cross(a)
            r=radius if isinstance(radius,float) else radius[i]
            rows.append([p+r*(a*cos(tau*j/n)+b*sin(tau*j/n)) for j in range(n)])
        return loft(name,rows,mat,True)

    end=-.245 if great else -.112
    turn('Horn grip',[(end,.019),(end+.02,.022),(-.053,.019),(.055,.019),(.087,.024)],grip)
    for z in [end,.077]:
        turn('Ferrule',[(z-.01,.021),(z-.007,.025),(z+.005,.025),(z+.013,.021)],gold)
    for sign in (-1,1):
        line('Hilt wrap',[(.020*cos(i*.37),.020*sin(i*.37),end+.008+i*.0016) for i in range(1,int((.061-end)/.0016),1)
            ] if sign>0 else [(.02*cos(-i*.37),.02*sin(-i*.37),end+.008+i*.0016) for i in range(1,int((.061-end)/.0016))],.0018,black)
    turn('Counterweight',[(end-.086,.004),(end-.056,.028),(end-.041,.032),(end-.011,.018)],steel,8)
    turn('Pommel bezel',[(end-.052,.031),(end-.047,.034),(end-.041,.033)],gold,10)
    turn('Pommel jewel',[(end-.091,.001),(end-.072,.015),(end-.066,.011)],rune,7)
    if caster:
        turn('Spindle',[(.081,.03),(.103,.054),(.14,.034),(.355,.016),(.439,.035),(.55,.007)],steel)
        for s in (-1,1):
            line('Lyre',[(s*x,0,z) for x,z in [(0,.21),(.043,.295),(.052,.37),(.041,.42),(.109,.526),(.19,.586),(.216,.72)]],
                 [.009,.013,.01,.024,.028,.018,.001],gold)
        for i in range(3):
            n=48
            r=.21-i*.048
            ring=line('Orbit'+str(i),[(r*cos(a*tau/n),0,.785+r*sin(a*tau/n)) for a in range(n+1)],
                      .012-i*.002,gold if i!=1 else rune,8)
            for v in ring.data.vertices:
                v.co.z-=.785
            ring.location.z=.785
        for i in range(8):
            x=.226*sin(i*tau/8)
            z=.785+.226*cos(i*tau/8)
            turn('Guide star',[(z-.034,.002),(z-.003,.018),(z+.032,.001)],gold,5,x)
        turn('Vesper',[(.626,.001),(.744,.064),(.805,.067),(.952,.001)],rune,6)
        return parts
    w=.214 if great else .139
    for s in (-1,1):
        guard=[(0,.093,.037),(.27,.119,.028),(.62,.11,.023),(.78,.074,.016),(1,.053,.009),(1.18,.082,.001)]
        if premium:
            guard=[(0,.102,.034),(.37,.086,.024),(.53,.122,.031),(.85,.149,.017),(1,.22,.004),(1.08,.247,.001)]
        if shore:
            guard=[(0,.103,.024),(.42,.098,.021),(.72,.119,.015),(.88,.124,.007),(.98,.145,.001)]
        line('Wing guard',[(s*x*w,0,z) for x,z,r in guard],[r for x,z,r in guard],gold if not hot else steel,8)
        line('Quillon enamel',[(s*x*w,-r*.95,z) for x,z,r in guard],.0036,rune)
        if hot or rose:
            line('Thorn',[(s*w*x,0,z) for x,z in [(.35,.092),(.57,.061),(.72,-.017)]],[.019,.013,.001],gold)
    if great:
        profile=[(.115,.055),(.192,.082),(.283,.058),(.353,.073),(.899,.064),(1.219,.053),(1.395,.036),(1.53,.0003)]
        if hot:
            profile=[(.115,.067),(.24,.117),(.31,.078),(.365,.109),(.60,.089),(.635,.074),(.658,.09),
                     (1.07,.076),(1.10,.057),(1.15,.081),(1.37,.047),(1.53,.001)]
    else:
        profile=[(.099,.038),(.16,.057),(.207,.038),(.30,.036),(.435,.047),(.546,.054),(.646,.041),(.75,.021),(.82,.0002)]
    if shore:
        profile=[(z,w*.82) for z,w in profile]
    def center(z):
        return 0 if great else (.065 if rose else -.064)*sin((z-.1)*pi/.72)**2
    def section(z,w,k):
        return [(center(z)+x*w*k,y*min(w,.055)*k,z) for x,y in
                [(-1,0),(-.69,-.20),(0,-.39),(.69,-.20),(1,0),(.69,.20),(0,.39),(-.69,.20)]]
    loft('Keen edge',[section(z,w,1) for z,w in profile],edge)
    loft('Fluted blade',[[ (x,y*1.37,z) for x,y,z in section(z,w,.78)] for z,w in profile],steel)
    length=1.53 if great else .82
    for s in (-1,1):
        for side in (-1,1):
            line('Inlaid fuller',[(center(z)+w*.39*s,side*min(.055,w)*.308,z) for z,w in profile[:-1]],.0029,gold)
        for i in range(1 if shore else 6 if great else 3):
            z=.24+i*(.155 if great else .104)
            y=.024 if great else .018
            line('Mariner cipher',[(center(z+b)+a,s*y,z+b) for a,b in
                [(-.014,.018),(0,0),(.014,.022),(0,.04),(-.014,.018),(0,.04),(0,.077)]],.0038,rune,5)
        if hot:
            for i in range(7):
                z=.19+i*.158
                line('Fault',[(x*(-1)**i,s*y,z+b) for x,y,b in
                    [(0,.024,0),(.041,.016,.08),(.033,.019,.092),(.069,.009,.149)]],.0045,rune)
        turn('Guard frame',[(.024,.001),(.097,.047),(.202,.001)],gold,6,0,s*.021)
        turn('Guard cabochon',[(.05,.002),(.099,.031),(.171,.001)],rune,6,0,s*.045)
    return parts
