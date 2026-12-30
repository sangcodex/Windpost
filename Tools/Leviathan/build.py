"""Assemble the seven-light keeper and photograph non-destructive pose tests."""
from __future__ import annotations

import argparse
from math import cos, sin
from pathlib import Path
import sys

import bpy

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.dont_write_bytecode = True
for folder in (HERE, HERE.parent / "Characters", HERE.parent / "Hunters"):
    sys.path.insert(0, str(folder))

import atelier
from atelier import PIVOTS, V, pivot
import keeper
from tidework import SIDES

STILLS = ROOT / ".local" / "leviathan"
SOURCE = ROOT / "ArtSource" / "Leviathan"
SUBJECT = "Bellback"


def armature():
    pivot("Body", (0,0,0))
    pivot("Head", (0,-1.86,.377), "Body")
    pivot("Jaw", (0,-1.96,.307), "Head")
    for side, s in SIDES:
        pivot("Eye"+side, (1.198*s,-3.226,.807), "Head")
        pivot("Fin"+side, (1.228*s,-1.336,.334), "Body")
        pivot("Chain"+side, (1.52*s,-.68,.64), "Body")
    pivot("Tail", (0,1.94,.157), "Body")
    pivot("Fluke", (0,3.79,.207), "Tail")
    pivot("Bell", (0,-.183,3.739), "Body")
    pivot("Clapper", (0,-.183,3.32), "Bell")


def room():
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 5
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 3
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 2
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.world = bpy.data.worlds.new("Salt wharf")
    scene.world.color = (.46, .57, .75)
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = -.12
    for mat in bpy.data.materials:
        if mat.name.startswith("Glow_"):
            node = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            node.inputs["Emission Color"].default_value = mat.diffuse_color
            node.inputs["Emission Strength"].default_value = 3.6
    for loc, power, radius, rgb in (
            ((-5,-6,10), 1720, 5, (1,.76,.59)),
            ((5,-5,6), 1240, 6, (.77,.89,1)),
            ((1,6,7), 1680, 4, (1,.84,.58))):
        bpy.ops.object.light_add(type='AREA', location=loc)
        light = bpy.context.object
        light.rotation_euler = (V((0,0,1))-V(loc)).to_track_quat('-Z','Y').to_euler()
        light.data.energy = power
        light.data.size = radius
        light.data.color = rgb
    bpy.ops.object.camera_add(location=(0,-15,1))
    scene.camera = bpy.context.object
    scene.camera.data.type = 'ORTHO'
    bpy.ops.mesh.primitive_plane_add(size=120, location=(0,0,-1.2))
    floor = bpy.context.object
    mat = bpy.data.materials.new("Sea study")
    mat.diffuse_color = (.121,.235,.291,1.)
    mat.roughness = .39
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = mat.diffuse_color
    bsdf.inputs["Roughness"].default_value = mat.roughness
    floor.data.materials.append(mat)
    return floor


def still(label, angle, tilt, focus, width, pixels=1140, aspect=1.41):
    scene = bpy.context.scene
    direction = V((sin(angle)*cos(tilt),-cos(angle)*cos(tilt),sin(tilt)))
    scene.camera.location = V(focus) + direction*19
    scene.camera.rotation_euler = (-direction).to_track_quat('-Z','Y').to_euler()
    scene.camera.data.ortho_scale = width
    scene.render.resolution_x = pixels
    scene.render.resolution_y = round(pixels/aspect)
    scene.render.filepath = str(STILLS / f"{label}.png")
    bpy.ops.render.render(write_still=True)


def photographs(far):
    floor = room()
    if far:
        floor.location.z = 0
        still("distant",.886,.372,(0,.74,1.757),10.46,660)
        return
    still("port",.886,.372,(0,.74,1.757),10.46)
    still("starboard",-1.54,.151,(0,.673,1.75),10.9)
    still("astern",2.46,.71,(0,.51,1.059),10.63)
    still("face",.563,.208,(0,-2.68,.787),4.75,920)
    still("approach",.012,.162,(0,-.686,1.829),9.669,900)
    floor.location.z = 0
    still("afloat",-.61,.236,(0,.77,2.042),9.78)
    still("lock",1.217,.182,(1.44,-.661,.979),3.913,810)
    still("belfry",.461,.136,(0,-.183,2.911),3.975,810)
    for obj in bpy.context.scene.objects:
        if obj.parent and obj.parent.name.startswith("WP_Chain"):
            obj.hide_render = True
    for bone, angles in (("Tail",(.124,0,-.072)),("Head",(-.071,0,.032)),
                         ("Jaw",(.09,0,0)),("Fluke",(.139,0,.13)),
                         ("Bell",(.21,0,0)), ("Clapper",(-.237,0,0)),
                         ("FinL",(0,-.29,0)), ("FinR",(0,.257,0))):
        PIVOTS[bone][0].rotation_euler = angles
    still("released",-1.124,.456,(0,.777,1.701),10.64)
    for obj in bpy.context.scene.objects:
        if obj.parent and obj.parent.name.startswith("WP_Chain"):
            obj.hide_render = False
        if obj.type == "LIGHT":
            obj.data.color = (.36,.64,1)
            obj.data.energy *= .31
    bpy.context.scene.world.color = (.042,.075,.162)
    for xyz in ((.82,-1.604,2.153),(-.82,-1.604,2.153),(0,-.894,2.719),(0,1.948,1.96)):
        bpy.ops.object.light_add(type="POINT", location=xyz)
        lamp = bpy.context.object
        lamp.data.color = (1,.36,.056)
        lamp.data.energy = 24
        lamp.data.shadow_soft_size = .199
    still("midnight",1.031,.38,(0,.777,1.701),10.699,1520)


def _restage(far):
    name = SUBJECT + ("_Far" if far else "")
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE / f"{name}.blend"), load_ui=False, use_scripts=False)
    PIVOTS.clear()
    for obj in bpy.context.scene.objects:
        if obj.name.startswith("WP_"):
            PIVOTS[obj.name[3:]] = (obj, obj.matrix_world.translation.copy())
    photographs(far)


def build(far, pictures):
    import wreck
    import carillon
    atelier.reset()
    atelier.SOURCE = SOURCE
    armature()
    keeper.head(far)
    keeper.body(far)
    wreck.ship(far)
    carillon.bell(far)
    carillon.chains(far)
    name = SUBJECT + ("_Far" if far else "")
    atelier.finish(name, False)
    for space in (area.spaces.active for area in bpy.context.screen.areas if area.type=="VIEW_3D"):
        space.region_3d.view_location = (0,.51,1.451)
        space.region_3d.view_distance = 15.7
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / f"{name}.blend"), compress=True, check_existing=False)
    if pictures:
        photographs(far)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pictures", action="store_true")
    parser.add_argument("--stills-only", action="store_true",
                        help="Render the two saved models without rebuilding any geometry.")
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    for lower in (False, True):
        if args.stills_only:
            _restage(lower)
        else:
            build(lower, args.pictures)
