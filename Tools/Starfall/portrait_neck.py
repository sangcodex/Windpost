"""Keep the fitted clavicles and continue their final loop into the jaw."""
from __future__ import annotations

from math import atan2, sin, cos

import bmesh


def extend(bm: bmesh.types.BMesh, hero: str) -> None:
    """Replace the temporary stump with a continuous weighted cervical surface."""
    height = 1.515
    bmesh.ops.bisect_plane(bm,
        geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
        plane_co=(0.,0.,height),plane_no=(0.,0.,1.),
        clear_outer=True, dist=.00001)
    rim = [edge for edge in bm.edges if edge.is_boundary
           and all(abs(v.co.z-height)<.00002 for v in edge.verts)]
    ring = {v for edge in rim for v in edge.verts}
    if len(ring)<12 or len(rim)!=len(ring):
        raise ValueError(f"Open cervical section in {hero}: {len(ring)} vertices, {len(rim)} edges")
    male = hero=="Kael"
    sx = 1.14 if male else .963 if hero=="Lyssia" else 1.
    sy = 1.07 if male else .96 if hero=="Lyssia" else 1.
    # Retain the exact open edge shared with the shoulders, then converge onto
    # the measured underside of the stylised jaw. One continuous quad strip.
    for z,width,front,back,factor in (
            (1.530,.057,.058,.056,.52),(1.548,.056,.062,.058,.65),
            (1.568,.057,.066,.061,.76),(1.591,.055,.065,.060,.85),
            (1.620,.046,.059,.051,1.)):
        out = bmesh.ops.extrude_edge_only(bm, edges=rim)
        verts = {v for v in out["geom"] if isinstance(v,bmesh.types.BMVert)}
        rim = [edge for edge in out["geom"] if isinstance(edge,bmesh.types.BMEdge)
               and all(v in verts for v in edge.verts)]
        if len(verts)!=len(ring) or len(rim)!=len(ring):
            raise ValueError(f"Broken cervical extrusion in {hero} at {z}")
        for v in verts:
            x,y,_ = v.co
            a = atan2(x,-y)
            tx = sin(a)*width*sx
            ty = (.5*(back-front)-.5*(front+back)*cos(a))*sy
            v.co = (x+(tx-x)*factor,y+(ty-y)*factor,z)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
