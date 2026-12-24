# -*- coding: utf-8 -*-
"""10편 디자인 시안 렌더 (배우 없이 소품/보스만).

    blender -b --python concept.py -- <engine_root> <shot> <out.png> [WxH] [samples]
shot: wands (쓰레기 지팡이 vs 태초의 지팡이), lineup (등급 지팡이 + 서리왕관), boss, boss_face, boss_absorb
"""
import math
import os
import sys

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
eng, shot, out = argv[0], argv[1], argv[2]
W, H = [int(v) for v in (argv[3] if len(argv) > 3 else "1080x1920").split("x")]
SAMP = int(argv[4]) if len(argv) > 4 else 32
R = os.path.join(eng, "bounce", "render")
sys.path[:0] = [R, os.path.join(eng, "blender")]

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
import proplib  # noqa: E402
import wizard_props as WP  # noqa: E402
import wizard_boss as WB  # noqa: E402

scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x, scene.render.resolution_y = W, H
ee = scene.eevee
ee.taa_render_samples = SAMP
for attr, val in (("use_shadows", True), ("use_raytracing", True), ("shadow_ray_count", 3), ("shadow_step_count", 12),
                  ("use_fast_gi", True), ("shadow_resolution_scale", 1.0), ("use_bloom", True)):
    try:
        setattr(ee, attr, val)
    except Exception:
        pass
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"

world = bpy.data.worlds.new("w")
scene.world = world
world.use_nodes = True
nt = world.node_tree
bg = nt.nodes["Background"]
tc = nt.nodes.new("ShaderNodeTexCoord")
gr = nt.nodes.new("ShaderNodeSeparateXYZ")
ramp = nt.nodes.new("ShaderNodeValToRGB")
nt.links.new(tc.outputs["Window"], gr.inputs[0])
nt.links.new(gr.outputs["Y"], ramp.inputs[0])
ramp.color_ramp.elements[0].color = (0.012, 0.012, 0.035, 1)
ramp.color_ramp.elements[1].color = (0.09, 0.05, 0.16, 1)
nt.links.new(ramp.outputs[0], bg.inputs[0])
bg.inputs[1].default_value = 1.0


def light(kind, loc, energy, color, size=2.0, target=(0, 0, 0)):
    ld = bpy.data.lights.new(kind + "L", kind)
    ld.energy = energy
    ld.color = color
    if kind == "AREA":
        ld.size = size
    ob = bpy.data.objects.new(kind, ld)
    scene.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return ob


def camera(loc, target, lens=50):
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.data.sensor_fit = "VERTICAL"
    cam.data.sensor_height = 24.0
    cam.data.lens = lens
    cam.data.clip_end = 500
    cam.location = loc
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


def prop(fn, loc, rot=(90, 0, 0), scale=1.0):
    k = proplib.Kit("p")
    fn(k)
    k.root.location = loc
    k.root.rotation_euler = tuple(math.radians(a) for a in rot)
    k.root.scale = (scale,) * 3
    return k.root


def floor(color="#2a2633", z=0.0, size=60):
    k = proplib.Kit("floor")
    k.box((size, size, 0.2), (0, 0, z - 0.1), color, rough=0.7, bevel=0.0)


if shot == "wands":
    prop(WP.twig_wand, (-0.42, 0, 0.75), rot=(90, 0, 6))
    prop(lambda k: WP.origin_wand(k), (0.42, 0, 0.75), rot=(90, 0, -6))
    light("AREA", (-2.5, -3.5, 3.0), 160, (1.0, 0.85, 0.7), 3.0, (0, 0, 1.6))
    light("AREA", (2.5, 2.0, 2.5), 90, (0.6, 0.5, 1.0), 2.0, (0, 0, 1.6))
    camera((0, -5.2, 1.7), (0, 0, 1.75), lens=50)
elif shot == "lineup":
    names = [("wand_D", None), ("wand_C", None), ("wand_B", None), ("wand_A", None), ("wand_S", None),
             ("frost_crown", None)]
    for i, (n, _) in enumerate(names):
        prop(WP.BUILDERS[n], (-1.25 + i * 0.5, 0, 0.7), rot=(90, 0, 0))
    light("AREA", (-2.5, -3.5, 3.0), 200, (1.0, 0.9, 0.8), 3.0, (0, 0, 1.5))
    light("AREA", (2.5, 2.0, 2.5), 90, (0.6, 0.6, 1.0), 2.0, (0, 0, 1.5))
    camera((0, -9.0, 1.6), (0, 0, 1.55), lens=40)
elif shot.startswith("boss"):
    pose = {"boss": "float", "boss_face": "float", "boss_absorb": "absorb", "boss_break": "break"}[shot]
    k = proplib.Kit("boss")
    WB.nocturn(k, pose=pose)
    floor("#1e1b26", z=0.0, size=300)
    light("AREA", (-6, 9, 14), 2600, (0.75, 0.8, 1.0), 6.0, (0, 0, 7))
    light("AREA", (7, -6, 10), 1800, (0.7, 0.45, 1.0), 5.0, (0, 0, 6))
    light("AREA", (0, 10, 3), 500, (0.5, 0.4, 1.0), 6.0, (0, 0, 6))
    if shot == "boss_face":
        camera((0.6, 7.5, 8.8), (0, 0.5, 8.75), lens=60)
    else:
        # 사람 크기 비교용 실루엣 (키 약 1.7)
        kk = proplib.Kit("kid")
        kk.box((0.5, 0.3, 1.0), (2.6, 3.0, 0.6), "#2a2a30", rough=0.9, bevel=0.05)
        kk.box((0.45, 0.4, 0.45), (2.6, 3.0, 1.35), "#2a2a30", rough=0.9, bevel=0.05)
        camera((9.0, 20, 3.0), (0, 0, 5.6), lens=38)

scene.render.filepath = out
bpy.ops.render.render(write_still=True)
print("wrote", out)
