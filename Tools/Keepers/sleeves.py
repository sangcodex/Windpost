"""Distant folded cuffs. A single shell preserves the stripes that collapse on layered trim."""
from __future__ import annotations

import bpy
import atelier
from atelier import Part, V
from craft import CLAY
from emblems import STEAM
from tailoring import palette


def replace_cuffs(name: str) -> None:
    """Call on the open reduced asset. Keep glove and cufflink geometry intact."""
    atelier.material.cache_clear()
    body, edge, trim, *_ = palette(name)
    for side, sign in (("L", -1), ("R", 1)):
        joint = "Elbow" + side
        anchor = bpy.data.objects["WP_" + joint]
        for source in list(anchor.children):
            if source.name.startswith(("Folded linen sleeve", "Wool - gauntlet cuff")):
                bpy.data.objects.remove(source, do_unlink=True)
        atelier.PIVOTS[joint] = anchor, anchor.matrix_world.translation.copy()
        sleeve = Part("One-piece gauntlet " + side, joint)
        turn = .011 if name == "Cook" else 0.
        levels = [(.578 + turn, .05, .05, .234, -.071), (.586 + turn, .062, .06, .234, -.07),
                  (.593 + turn, .063, .062, .235, -.065), (.635, .072, .069, .238, -.048),
                  (.643, .072, .068, .238, -.047)]
        tones = [trim, edge, trim, edge]
        if name == "Cook":
            levels.extend([(.652, .064, .065, .238, -.046), (.664, .073, .074, .238, -.041),
                           (.685, .071, .072, .238, -.033), (.69, .074, .074, .238, -.03),
                           (.715, .069, .07, .237, -.018)])
            tones.extend([trim, STEAM, STEAM, CLAY, STEAM])
        else:
            levels.extend([(.652, .056, .059, .239, -.042), (.699, .062, .064, .239, -.026)])
            tones.extend([trim, body])
        levels.extend([(.744, .065, .067, .235, -.008), (.79, .034, .037, .235, .003)])
        tones.extend([body, body])
        sleeve.loft([(z, w, d, sign * x, y) for z, w, d, x, y in levels],
                    lambda i, j: tones[j], n=10,
                    warp=lambda v, a: v - V((0, 0, (.076 + v.y) * .325 * max(0., min(1., (.737 - v.z) / .107)))))
        obj = sleeve.bake()
        # The existing jacket materials read Tint on every island, even undecorated cloth.
        layer = obj.data.color_attributes.new(name="Tint", type="FLOAT_COLOR", domain="POINT")
        layer.data.foreach_set("color", [1.] * (4 * len(obj.data.vertices)))
        for slot, key in enumerate(sleeve.slots):
            obj.data.materials[slot] = bpy.data.materials[key]
    atelier.material.cache_clear()
