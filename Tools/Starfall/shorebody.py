"""Continuous shoulder, torso, leg and foot cages fitted to the expedition rig."""
from math import atan2, cos, exp, pi, sin
import bmesh
import bpy
from mathutils import Vector

import anatomy
import portrait_neck
from anatomy import ramp
from tailor_cut import dye


def profile(z, rows):
    for a, b in zip(rows, rows[1:]):
        if z<=b[0]:
            t=max(0,(z-a[0])/(b[0]-a[0]))
            return [x+(y-x)*t for x,y in zip(a[1:],b[1:])]
    return rows[-1][1:]


def part(x,y,z,heavy):
    # Mirror across the sagittal plane. The medial contour follows the axillary fold.
    if z<.595 or z>1.408:
        return 0.
    shaft=profile(z,[(.595,.31),(.9,.241),(1.05,.19),(1.2,.142),(1.36,.155)])[0]
    if heavy:
        shaft+=.028
    shaft+=.008*ramp(-.02,-.083,y)
    width=.008+.057*ramp(1.184,1.31,z)
    return ramp(shaft-width,shaft+width,x)*ramp(1.408,1.315,z)


def shape(v,heavy):
    x,y,z=v
    s=1 if x>=0 else -1
    x=abs(x)
    arm=part(x,y,z,heavy)
    leg=ramp(.873,.692,z)*(1-arm)
    inside=ramp(.23,.127,x)
    h=z*(1.058 if heavy else 1.078)
    neck=ramp(1.354 if heavy else 1.317,1.436 if heavy else 1.387,z)
    if not heavy:
        h+=.009*ramp(.86,1.25,z)-.021*ramp(1.325,1.42,z)*ramp(.052,.146,x)+.055*ramp(1.395,1.428,z)
    # The reference has a different ankle spread and elbow height on each model.
    offset=.035 if heavy else 0
    source=([(0,.175,.055),(.15,.168,.061),(.32,.157,.05),(.47,.128,.006),(.53,.118,-.005),(.76,.093,-.018),(.87,.103,.0)] if heavy else
            [(0,.122,.033),(.15,.124,.04),(.32,.121,.037),(.47,.103,-.002),(.53,.101,-.012),(.76,.091,-.012),(.87,.092,0)])
    sx,sy=profile(z,source)
    tx,ty=profile(h,[(0,.125,0),(.103,.125,0),(.34,.119,.008),(.516,.108,-.022),(.692,.099,-.015),(.829,.094,0)])
    foot=ramp(.153,.035,h)
    lx=(x-sx)*(1.02 if heavy else 1.047)+tx+(.018 if heavy else 0)-foot*ramp(0,-.165,y-sy)*(.044 if heavy else .015)
    ly=(y-sy)*(1.015 if heavy else 1.059)+ty
    # Use the natural forearm volume and retarget its centre line to the weapon socket.
    along=([(0,.394,-.061),(.86,.38,-.064),(.91,.366,-.048),(1.04,.313,-.009),(1.105,.283,.002),(1.22,.223,.017),(1.32,.197,.007)] if heavy else
           [(0,.37,-.057),(.817,.366,-.057),(.88,.33,-.022),(1.,.265,.016),(1.09,.225,.031),(1.16,.204,.024),(1.3,.172,.011)])
    ax,ay=profile(z,along)
    bx,by=profile(h,[(.79,.349,-.076),(.863,.34,-.052),(.985,.319,-.02),(1.117,.282,.012),(1.25,.232,.008),(1.4,.183,0)])
    fore=(x-ax)*(1.025 if heavy else 1.08)+bx+offset
    deep=(y-ay)*1.06+by
    # Taper abdomen and add volume across the upper back without expanding the jaw.
    width=profile(h,[(0,1.),(.78,1.01),(.935,1.057),(1.12,1.016),(1.305,1.089),(1.415,1.092),(1.535,1.01)])[0]
    tx=x*width
    ty=y*(1+.076*(1-neck))+.014*neck+.014*ramp(.95,1.1,h)*ramp(1.4,1.24,h)
    if .95<h<1.41:
        ab=exp(-((x-.046)/.041)**2-((h-1.15)/.14)**2)
        trough=sum(exp(-((h-u)/.008)**2) for u in (1.066,1.136,1.205))
        ty-=ramp(-.045,-.1,y)*ab*(.0055 if heavy else .0023)*(1-.52*trough)
        ty-=ramp(.028,.06,y)*exp(-(x/.013)**2-((h-1.167)/.23)**2)*.004
    return Vector((s*((1-leg-arm)*tx+leg*lx+arm*fore),(1-leg-arm)*ty+leg*ly+arm*deep,h))


def paint(body,hero):
    mesh=body.data
    attr=mesh.color_attributes.new(name='Tint',type='FLOAT_COLOR',domain='POINT')
    layer=mesh.uv_layers.new(name='Body')
    for edge in mesh.loops:
        x,y,z=mesh.vertices[edge.vertex_index].co
        layer.data[edge.index].uv=(atan2(x,-y)/(2*pi)+.5,z/1.8)
    for v in mesh.vertices:
        x,y,z=v.co
        a=abs(x)
        blush=exp(-((z-.511)/.057)**2)+exp(-((z-.101)/.046)**2)*.45
        blush+=ramp(.195,.23,a)*exp(-((z-1.119)/.061)**2)
        blush+=.24*ramp(.17,.09,a)*exp(-((z-1.326)/.051)**2)
        shade=.19*ramp(1.46,1.535,z)+.11*exp(-((z-.885)/.09)**2)
        shade+=.094*ramp(.13,.058,a)*ramp(1.06,.936,z)*ramp(.43,.769,z)
        shade+=.12*ramp(.11,.144,a)*ramp(.26,.18,a)*exp(-((z-1.282)/.084)**2)
        shade+=.026*(1+sin(z*56+x*17)*cos(y*51-z*23))
        navel=exp(-(x/.009)**2-((z-1.061)/.011)**2)*ramp(-.056,-.096,y)
        v.co.y+=.0065*navel
        shade+=navel*.38
        attr.data[v.index].color=(1-shade*.68,1-shade-blush*.146,1-shade-blush*.109,1.)
    for poly in mesh.polygons:
        poly.use_smooth=True


def deltoids(mesh, heavy):
    """Measure distance along the skin so folds cannot transfer weights across the armpit."""
    from heapq import heappop, heappush
    graph={}
    chest=[]
    sleeve=[]
    for v in mesh.vertices:
        x,y,z=v.co
        a=abs(x)-(.035 if heavy else 0)
        if z<1.167 or z>1.498 or a<.041:
            continue
        graph[v.index]=[]
        if a<=.079 or z<1.201 and a<.157 or z>1.46:
            chest.append(v.index)
        elif a>.195 and z<1.22:
            sleeve.append(v.index)
    for edge in mesh.edges:
        a,b=edge.vertices
        if a in graph and b in graph:
            length=(mesh.vertices[a].co-mesh.vertices[b].co).length
            graph[a].append((b,length))
            graph[b].append((a,length))
    def distance(seeds):
        work=[]
        values={i:float("inf") for i in graph}
        for seed in seeds:
            values[seed]=0
            heappush(work,(0.,seed))
        while work:
            value,i=heappop(work)
            if value>values[i]:
                continue
            for j,length in graph[i]:
                advance=value+length
                if advance<values[j]:
                    values[j]=advance
                    heappush(work,(advance,j))
        return values
    torso=distance(chest)
    arm=distance(sleeve)
    weights={}
    for i in graph:
        w=torso[i]/max(.0001,arm[i]+torso[i])
        weights[i]=.65*w+.35*ramp(0,1,w)
    for _ in range(5):
        result=weights.copy()
        for i,linked in graph.items():
            neighbors=[(weights[j],1/max(d,.00001)) for j,d in linked]
            if neighbors and torso[i]>0 and arm[i]>0:
                result[i]=.25*weights[i]+.75*sum(v*w for v,w in neighbors)/sum(w for v,w in neighbors)
        weights=result
    return weights


def make(hero,arm):
    heavy=hero=='Kael'
    sex='male' if heavy else 'female'
    path=anatomy.ROOT/'ArtSource'/'Characters'/'BaseMeshes'/(sex+'.blend')
    with bpy.data.libraries.load(str(path)) as (_,out):
        out.meshes=[sex]
    mesh=out.meshes[0]
    mesh.materials.append(dye(hero+'Shore',anatomy.SKIN[hero],.61))
    for v in mesh.vertices:
        v.co=shape(v.co,heavy)
    reference=bpy.data.objects.new('Fit reference - '+hero,mesh)
    bpy.context.collection.objects.link(reference)
    reference.hide_set(True)
    reference.hide_render=True
    mesh=mesh.copy()
    body=bpy.data.objects.new('Coastal figure',mesh)
    bpy.context.collection.objects.link(body)
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if abs(v.co.x)>.246 and v.co.z<.88],context='VERTS')
    bmesh.ops.bisect_plane(bm,geom=[e for e in [*bm.verts,*bm.edges,*bm.faces] if abs(e.co.x if isinstance(e,bmesh.types.BMVert) else e.verts[0].co.x)>.241],
        plane_co=(0,0,.918),plane_no=(0,0,1),clear_inner=True,dist=.00001)
    for v in bm.verts:
        if v.co.z>1.505 and v.co.y<-.076:
            v.co.z+=.13
    wrist_loops(bm,heavy)
    portrait_neck.extend(bm,hero)
    # Collapse small fluctuations in the axillary crease before assigning influences.
    bmesh.ops.smooth_vert(bm,verts=[v for v in bm.verts if .128<abs(v.co.x)<.239 and 1.243<v.co.z<1.407],
        factor=.32,use_axis_x=True,use_axis_y=True,use_axis_z=True)
    bm.to_mesh(mesh)
    bm.free()
    paint(body,hero)
    shoulder_weights=deltoids(mesh,heavy)
    for v in mesh.vertices:
        x,y,z=v.co
        a=abs(x)
        side='L' if x>0 else 'R'
        center=.193 if heavy else .166
        shoulder=ramp(center-.042,center+.063,a)*ramp(1.514,1.407,z)
        limb=profile(z,[(0,.22),(.86,.235),(1.11,.20),(1.295,.151),(1.39,.16)])[0]+(.032 if heavy else 0)
        blend=ramp(1.224,1.371,z)
        arm_weight=shoulder*blend+(1-blend)*ramp(limb-.024,limb+.026,a)
        if v.index in shoulder_weights:
            mix=ramp(1.177,1.23,z)*ramp(1.473,1.427,z)
            arm_weight+=(shoulder_weights[v.index]-arm_weight)*mix
        if z>1.451:
            group=anatomy.weights('skin',v.co)
        elif z>.84 and arm_weight>.0001:
            lower=ramp(1.19,1.042,z)
            wrist=ramp(.925,.843,z)
            group={'Chest':1-arm_weight,'UpperArm'+side:arm_weight*(1-lower),
                   'LowerArm'+side:arm_weight*lower*(1-wrist),'Hand'+side:arm_weight*lower*wrist}
        elif z<.99:
            hip=ramp(.808,.979,z)
            hip+=ramp(.07,.024,a)*ramp(.725,.834,z)*(1-hip)*.65
            thigh=ramp(.462,.594,z)
            ankle=ramp(.161,.068,z)
            toes=ramp(-.096,-.166,y)*ramp(.1,.056,z)
            group={'Hips':hip,'UpperLeg'+side:(1-hip)*thigh,'LowerLeg'+side:(1-hip)*(1-thigh)*(1-ankle),
                   'Foot'+side:ankle*(1-toes),'Toes'+side:ankle*toes}
        else:
            group=anatomy.weights('torso',v.co)
        for k,w in group.items():
            if w>.00001:
                vg=body.vertex_groups.get(k) or body.vertex_groups.new(name=k)
                vg.add([v.index],w,'REPLACE')
    anatomy.bind(body,arm)
    return body


def wrist_loops(bm,heavy):
    """Follow the open forearm boundary into a round, closed wrist under the cord."""
    for s in (-1,1):
        rim=[e for e in bm.edges if e.is_boundary and all(v.co.x*s>.258 and abs(v.co.z-.918)<.00001 for v in e.verts)]
        if len(rim)<8:
            raise ValueError('Broken wrist contour')
        for z,cx,cy,rx,ry in [(.893,.335,-.041,.025,.031),(.871,.339,-.049,.024,.03),(.846,.343,-.056,.026,.034)]:
            old={v for e in rim for v in e.verts}
            center=sum((v.co for v in old),Vector())/len(old)
            result=bmesh.ops.extrude_edge_only(bm,edges=rim)
            verts={v for v in result['geom'] if isinstance(v,bmesh.types.BMVert)}
            rim=[e for e in result['geom'] if isinstance(e,bmesh.types.BMEdge) and all(v in verts for v in e.verts)]
            for v in verts:
                d=v.co-center
                angle=atan2(d.y,d.x)
                v.co=((cx+(.035 if heavy else 0))*s+rx*cos(angle),cy+ry*sin(angle),z)
        bmesh.ops.holes_fill(bm,edges=rim)


def detail(body,hero):
    # Bake a single Catmull-Clark pass without touching the preserved source cage.
    deform=body.modifiers.get('Expedition')
    deform.show_viewport=False
    sub=body.modifiers.new('Surface refinement','SUBSURF')
    sub.levels=1
    sub.render_levels=1
    sub.use_creases=True
    bpy.context.view_layer.update()
    mesh=bpy.data.meshes.new_from_object(body.evaluated_get(bpy.context.evaluated_depsgraph_get()),
        preserve_all_data_layers=True,depsgraph=bpy.context.evaluated_depsgraph_get())
    body.modifiers.remove(sub)
    deform.show_viewport=True
    body.data=mesh
    for poly in mesh.polygons:
        poly.use_smooth=True
    skin={i for f in mesh.polygons if f.material_index==0 for i in f.vertices}
    tint=mesh.color_attributes['Tint'].data
    for v in mesh.vertices:
        x,y,z=v.co
        a=abs(x)
        side='L' if x>0 else 'R'
        if .821<z<.979 and a>.264:
            bias=ramp(.971,.891,z)*ramp(.821,.875,z)
            for name in ('Hand','LowerArm'):
                group=body.vertex_groups[name+side]
                w=sum(g.weight for g in v.groups if g.group==group.index)
                if w>0:
                    group.add([v.index],w*(1-bias),'REPLACE')
                    roll=body.vertex_groups.get('ForearmRoll'+side) or body.vertex_groups.new(name='ForearmRoll'+side)
                    roll.add([v.index],w*bias,'ADD')
        if v.index in skin:
            # Anatomical relief follows muscle insertion, independent of specular highlights.
            front=ramp(-.054,-.115,y)
            back=ramp(.034,.084,y)
            male=hero=='Kael'
            navel=exp(-(x/.008)**2-((z-1.062)/.009)**2)*front
            groove=exp(-(x/.012)**2-((z-1.185)/.162)**2)*front
            ridge=exp(-((a-.047)/.039)**2-((z-1.15)/.145)**2)*front
            cut=sum(exp(-((z-k-.008*cos(27*x))/.011)**2) for k in (1.102,1.165,1.224))
            line=exp(-((a-.086-.18*(z-1.102))/.009)**2-((z-1.116)/.107)**2)*front
            collar=exp(-((z-1.397-.33*a)/.011)**2)*ramp(.162,.128,a)*front
            blade=exp(-((z-1.203-1.14*a)/.021)**2)*back*ramp(1.444,1.384,z)*ramp(1.119,1.245,z)
            contour=(groove*.54+ridge*cut*.86+line*.42 if male else groove*.26+line*.18)
            shade=.43*navel+.19*contour+.164*collar+.125*blade
            v.co.y+=.005*navel+.006*contour-.004*collar-.003*blade
            red,green,blue,_=tint[v.index].color
            tint[v.index].color=(red*(1-.71*shade),green*(1-shade),blue*(1-shade),1)
        if not v.groups:
            raise ValueError('Unweighted coast vertex')
