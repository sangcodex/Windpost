"""Verify baked parts, fastener positions and clear spaces in Unity coordinates."""
from __future__ import annotations

from itertools import combinations
from math import hypot, isfinite

from mathutils import Matrix, Vector

from check import require
from fitting import FORWARD, STYLES, rotation
from jewels import ELEMENTS
from poses import SADDLES, pose, present
from verify import Rig, xyz

STEPS = tuple(i/16 for i in range(17))


def _load(root,name,limit):
    key = "Foundry/"+name
    rig = Rig(root,key)
    require((root/"ArtSource"/(key+".blend")).is_file(),key+" missing source")
    for k,part in rig.parts.items():
        require(part.parent in rig.parts,key+" unresolved pivot "+k)
        require(all(0<i<30 for i in part.finishes),key+" invalid Enamel index")
        require(all(isfinite(c) for p in part.vertices for c in p),key+" invalid coordinates")
        for tri in part.faces:
            a,b,c = (part.vertices[j] for j in tri)
            require((a-b).cross(c-b).length>1.e-11,key+" flat face "+k)
    mesh = rig.surface()
    print(name,"bounds",mesh.bounds(),"triangles",len(mesh.triangles))
    require(len(mesh.triangles)<limit,key+" triangle budget")
    for k,part in rig.parts.items():
        if k:
            print(" ",k,"under",part.parent or "root",xyz(part.location),len(part.faces))
    return rig


def _sample(rig,t):
    joint,shift = pose(rig.key.split("/")[-1],t)
    for k,v in shift.items():
        rig.parts[k].location = rig.offsets[k]+v
    return joint


def _compare(problems,key,solid,other,t):
    if key in problems:
        return
    pairs = solid.tree().overlap(other)
    if pairs:
        first = solid.triangles[pairs[0][0]][0]
        problems[key] = (round(t,4),len(pairs),xyz(solid.points[first]))


def _jewel(rig,problems):
    require({k for k,m in rig.parts.items() if m.glow}=={"Core"},"light must follow Core")
    require(max(v.length for v in rig.offsets.values())<1e-6,"off-centre jewel")
    full = rig.surface()
    r = max(hypot(p.x,p.y) for p in full.points)
    require(.049<r<=.056,"bad diameter "+rig.key)
    require(full.bounds()[2]==(-.019,.019),"jewel thickness")
    core = rig.surface({"Core"}).tree()
    for sign in (-1,1):
        direction = FORWARD*sign
        hit = core.ray_cast(.25*direction,-direction)[0]
        require(hit and abs(hit.z-sign*.019)<1e-5,"hidden crown")
    for j in range(36):
        rim = rig.surface({"Rim"},pose={"Rim":rotation(z=j*10)})
        _compare(problems,rig.key+" rim-core",rim,core,j)
    print("  swept diameter",round(2*r,5))


def _equipment(root,marks,cast,problems):
    for weapon,(scale,offset) in SADDLES.items():
        arm = Rig(root,"Tidearms/"+weapon)
        where = arm.frame("Socket",{})[0]+FORWARD*offset
        fixed = arm.surface(set(arm.parts)-{"Socket"}).tree()
        near = fixed.find_nearest(where)[3]
        print(weapon,"centre",xyz(where),"scale",scale,"nearest support",round(near,6))
        for name,gem in marks.items():
            for j in range(7):
                model = gem.surface(pose=_sample(gem,j/6),where=where,basis=Matrix.Scale(scale,3))
                _compare(problems,weapon+" "+name,model,fixed,j)
    for actor in cast:
        p,gesture = present(actor.offsets)
        hand,r = actor.frame("HandR",gesture)
        require((hand+r@Vector((.014,-.181,.081))-p).length<1e-5,"presentation pivot")
        solid = actor.surface(pose=gesture).tree()
        print(actor.key,"palm display",xyz(p),"nearest finger",round(solid.find_nearest(p)[3],6))
        for name,gem in marks.items():
            for j in range(7):
                model = gem.surface(pose=_sample(gem,j/6),where=p)
                _compare(problems,actor.key+" "+name,model,solid,j)


def _corridor(key,mesh,problems):
    # The closed stand plus an approach lane. AABB projection overestimates each
    # triangle, making clearance conservative even on sloped slabs.
    if key in problems:
        return
    for tri in mesh.triangles:
        a,b,c = (mesh.points[j] for j in tri)
        if max(a.y,b.y,c.y)<.088 or max(a.z,b.z,c.z)<-.245:
            continue
        if max(a.x,b.x,c.x)<-.245 or min(a.x,b.x,c.x)>.245:
            continue
        problems[key] = (xyz(a),xyz(b),xyz(c))
        return


def _view(station,visitors):
    # Measure actor occlusion separately from the intentional casing around the mechanisms.
    focus = {"TideAnchor":(0,.847,-.319),"EmberAnchor":(0,.474,-.508),
             "GaleAnchor":(0,.72,-.518),"GlimmerAnchor":(0,.773,-.412),
             "GroveAnchor":(0,.846,-.511)}
    key = station.key.split("/")[-1]
    target = Vector(focus[key])
    counts = []
    for side in (0,1,-1):
        eye = Vector((3.4*side,2.,1.7 if side else 3.8))
        axis = target-eye
        blocked = [actor for actor,bvh in visitors.items()
                   if bvh.ray_cast(eye,axis.normalized(),axis.length)[0] is not None]
        counts.append(len(visitors)-len(blocked))
    print("  actor sight lines at front, +X and -X",counts)
    require(max(counts[1:])==len(visitors),"no clear lateral view "+key)


def _station(station,marks,visitors,problems):
    name = station.key.split("/")[-1]
    vise = name=="MarkVise"
    mount = station.offsets["Mount"]
    if not vise:
        _view(station,visitors)
        require((station.offsets["Seat"]-Vector((0,.088,0))).length<1e-5,"bad standing height")
    fixed = station.surface({""})
    if not vise:
        _corridor(name+" stationary lane",fixed,problems)
    static = fixed.tree()
    hit = static.ray_cast(mount+FORWARD*.33,-FORWARD)[0]
    depth = mount.z-hit.z
    print("  backstop",round(depth,6))
    require(.019<depth<.023,"bad receiver depth")
    for actor,tree in visitors.items():
        _compare(problems,name+" frame "+actor,fixed,tree,0)
    parts = [k for k,v in station.parts.items() if v.faces and k]
    ranges = [list(pair) for pair in fixed.bounds()]
    max_contact = {}
    for t in STEPS:
        motion = _sample(station,t)
        moving = {k:station.surface({k},pose=motion) for k in parts}
        trees = {k:mesh.tree() for k,mesh in moving.items()}
        for k,m in moving.items():
            if not vise:
                _corridor(name+" moving lane "+k,m,problems)
            for delta,extents in zip(ranges,m.bounds()):
                delta[0] = min(delta[0],extents[0])
                delta[1] = max(delta[1],extents[1])
            for actor,tree in visitors.items():
                _compare(problems,name+" "+k+" "+actor,m,tree,t)
            # Bearing seats, hinge pins and travelling nuts intentionally contact.
            hits = trees[k].overlap(static)
            if k=="Meridian":
                require(all(abs(m.points[m.triangles[j][0]].x)<.1 for j,_ in hits),"rear strut fouls ring")
            if hits and len(hits)>max_contact.get(k,(0,))[0]:
                points = [m.points[m.triangles[j][0]] for j,_ in hits]
                max_contact[k] = len(hits),t,[(round(min(c),3),round(max(c),3)) for c in zip(*points)]
        for a,b in combinations(parts,2):
            if (vise and "Drive" in (a,b)) or {a,b}=={"Drive","Bellows"}:
                continue
            _compare(problems,name+" "+a+"/"+b,moving[a],trees[b],t)
        for element,jewel in marks.items():
            model = jewel.surface(pose=_sample(jewel,t),where=mount)
            _compare(problems,name+" against "+element,model,static,t)
            if not vise:
                _corridor(name+" inserted jewel",model,problems)
            if t==0:
                # Front loading while jaws are released.
                for j in range(1,8):
                    lifted = model.shifted(FORWARD*(.016*j))
                    _compare(problems,name+" loading "+element,lifted,static,j)
                    for key,solid in trees.items():
                        _compare(problems,name+" loading "+key+" "+element,lifted,solid,j)
            for k,tree in trees.items():
                _compare(problems,name+" "+k+" against "+element,model,tree,t)
            for actor,tree in visitors.items():
                _compare(problems,name+" receiver "+actor,model,tree,t)
    for key,part in station.parts.items():
        if not part.parent:
            continue
        require(part.parent=="Drive",name+" unhandled marker "+key)
        world = station.frame(key,motion)[0]
        print("  active marker",key,xyz(world))
    print("  swept bounds",ranges)
    for k,entry in max_contact.items():
        print("  joint contact",k,*entry)
    w,d = (.55,.3) if vise else (.74,.75)
    require(max(map(abs,ranges[0]))<w and max(map(abs,ranges[2]))<d,"footprint "+name)


def run(root):
    problems = {}
    marks = {k:_load(root,k,3400) for k in ELEMENTS}
    for jewel in marks.values():
        _jewel(jewel,problems)
    cast = [Rig(root,"Hunters/"+name) for name in STYLES]
    _equipment(root,marks,cast,problems)
    visitors = {actor.key:actor.surface(where=Vector((0,.088,0)),basis=rotation(y=180)).tree()
                for actor in cast}
    for name,gem in marks.items():
        _station(_load(root,name+"Anchor",9300),{name:gem},visitors,problems)
    _station(_load(root,"MarkVise",8200),marks,{},problems)
    for name,detail in problems.items():
        print("CLASH",name,*detail)
    require(not problems,"intersections "+str(len(problems)))
    print("PASS Foundry geometry, loading, approach lane, motion, seven equipment mounts and five outfits")
