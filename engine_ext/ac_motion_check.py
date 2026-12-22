# -*- coding: utf-8 -*-
"""27편 인물 움직임 확인 (gp_motion_check.py 복사 + SEAT=1: LIE=sit 자세로 의자 높이 상자에 앉음). 8프레임씩 끊어 돌릴 것 (FR=1-8 ...)."""
"""23편 인물 움직임 확인 (cl_motion_check.py 에 LIE=sit 앉기, RUN=1 뛰기 추가)
22편 인물 움직임 확인 (hp_motion_check.py 복사 + MOP=1: 대걸레를 두 손으로 들고 쓱쓱 미는 자세)
20편 인물 움직임 확인 (tw_motion_check.py 복사: HOLD 에 test_paper·pencil 예상 크기, LIE=prone 엎드림, LIE=kneel 무릎 꿇기)
19편 인물 움직임 확인 (gr_motion_check.py 복사 + LIE=1 이면 모두 바닥에 반듯이 누워 숨쉬듯 조금 움직임: 눕기 바닥 효과 점검)
18편 인물 움직임 확인 (cv_motion_check.py 복사, HOLD 예상 크기에 18편 손 소품 추가)
17편 인물 움직임 확인 (sp_motion_check.py 바탕, CAM=orbit 이면 카메라가 돌며 다가감)
14편 인물 움직임 확인 (반짝임·겹침 점검용 2초 렌더):
    blender -b --python sp_motion_check.py -- <eng> <outdir> <tag> <name:face> ...
인물 여러 명을 한 줄로 세우고 48프레임(24fps, 2초) 동안 팔·다리를 흔들고 몸을 좌우로 돌리며, 고개를 끄덕임.
-> <outdir>/<tag>/%04d.png"""
import math
import os
import shutil
import sys

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
eng, outdir, tag = argv[0], argv[1], argv[2]
items = argv[3:]
sys.path.insert(0, os.path.join(eng, "blender"))
import rbx_import  # noqa: E402

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"
sc.eevee.taa_render_samples = 16
sc.view_settings.view_transform = "Standard"
W = len(items)
sc.render.resolution_x, sc.render.resolution_y = 300 * W, 500
w = bpy.data.worlds.new("w")
sc.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.42, 0.46, 0.56, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.7
s = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
s.data.energy = 3.2
s.data.angle = math.radians(2)
s.rotation_euler = (math.radians(50), 0, math.radians(150 if os.environ.get("FRONT") else -30))   # FRONT=1: 해가 앞에서
sc.collection.objects.link(s)
ground = bpy.data.objects.new("g", bpy.data.meshes.new("g"))
ground.data.from_pydata([(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [], [(0, 1, 2, 3)])
mat = bpy.data.materials.new("gm")
mat.diffuse_color = (0.3, 0.32, 0.36, 1)
ground.data.materials.append(mat)
sc.collection.objects.link(ground)

HMAX = float(os.environ.get("HMAX", "1.0"))          # 무리에서 가장 큰 키 (아이들만이면 0.62)
SP = 4.6 * HMAX
RIGS = []
for i, it in enumerate(items):
    name, face = it.split(":")
    tmp = "/tmp/mc_%s_%s_%d" % (tag, name, os.getpid())          # 창마다 따로 (동시에 돌려도 서로 지우지 않게)
    shutil.rmtree(tmp, ignore_errors=True)
    shutil.copytree(os.path.join(eng, "assets", "avatars_classic", name), tmp)
    shutil.copy(os.path.join(eng, "assets", "generated", "faces", face + ".png"), os.path.join(tmp, "face.png"))
    rig = rbx_import.import_avatar(tmp, name)
    RIGS.append(rig)
    root, J = rig["root"], rig["joints"]
    root.location = Vector(((i - (W - 1) / 2) * SP, 0, 0))
    h = rig["height"]
    root.scale = (h, h, h)
    ph = i * 0.7
    for f in range(1, 49):
        t = (f - 1) / 48.0 * 2 * math.pi
        root.rotation_euler = (0, 0, math.radians(35) * math.sin(t + ph))
        root.keyframe_insert("rotation_euler", frame=f)
        for pn, k in (("Left Arm", 1), ("Right Arm", -1), ("Left Leg", -1), ("Right Leg", 1)):
            if pn in J:
                amp = (55 if "Arm" in pn else 30) if not os.environ.get("RUN") else (70 if "Arm" in pn else 50)
                J[pn].rotation_euler = (math.radians(amp * k * math.sin(2 * t + ph)), 0,
                                        math.radians(-k * 15 * max(0, math.sin(t))) if "Arm" in pn else 0)
                if name == "gp_kid_snow" and "Arm" in pn:      # 동생을 업은 팔: 뒤로 받치고 거의 안 흔듦
                    J[pn].rotation_euler = (math.radians(-35 + 3 * math.sin(2 * t)), 0, 0)
                J[pn].keyframe_insert("rotation_euler", frame=f)
        if "Head" in J:
            J["Head"].rotation_euler = (math.radians(12 * math.sin(2 * t)), 0, math.radians(20 * math.sin(t + 1)))
            J["Head"].keyframe_insert("rotation_euler", frame=f)

if os.environ.get("LIE") in ("1", "prone", "kneel", "sit"):                       # 눕기: 뒤로 반듯이 누움, 가장 낮은 면이 바닥 위 0.01 (파고들지 않게)
    from mathutils import Matrix  # noqa: E402
    for i, rig in enumerate(RIGS):
        root, J = rig["root"], rig["joints"]
        root.animation_data_clear()
        for j in J.values():
            j.animation_data_clear()
            j.rotation_euler = (0, 0, 0)
        LM = os.environ.get("LIE")
        if LM == "kneel":                               # 무릎 꿇기: 다리를 뒤로 접음 (정강이가 바닥에 닿음)
            for pn in ("Left Leg", "Right Leg"):
                if pn in J:
                    J[pn].rotation_euler = (math.radians(-90), 0, 0)
        if LM == "sit":                                 # 앉기: 다리를 앞으로 뻗고 엉덩이가 바닥에 닿음
            for pn in ("Left Leg", "Right Leg"):
                if pn in J:
                    J[pn].rotation_euler = (math.radians(88), 0, 0)
        root.rotation_euler = (0, 0, 0) if LM in ("kneel", "sit") else (math.radians(-90 if LM == "1" else 90), 0, 0)
        root.rotation_euler.z = math.radians(25 if LM in ("kneel", "sit") else 0)
        root.location = Vector(((i - (W - 1) / 2) * SP, 0, 0))
        bpy.context.view_layer.update()
        zmin = 1e9
        for ob in bpy.data.objects:
            if ob.type == "MESH" and ob.name != "g":
                p = ob
                while p.parent is not None:
                    p = p.parent
                if p != root:
                    continue
                for v in ob.bound_box:
                    zmin = min(zmin, (ob.matrix_world @ Vector(v)).z)
        root.location.z = -zmin + 0.01 + (1.5 * rig["height"] if os.environ.get("SEAT") else 0)
        if os.environ.get("SEAT"):                      # 의자: 엉덩이 아래 상자 (윗면 0.01 아래)
            hh = rig["height"]
            bpy.ops.mesh.primitive_cube_add(size=1, location=(root.location.x, 0, 0.75 * hh))
            bpy.context.object.dimensions = (2.6 * hh, 2.2 * hh, 1.5 * hh)
        for f in range(1, 49):
            t = (f - 1) / 48.0 * 2 * math.pi
            for pn, k in (("Left Arm", 1), ("Right Arm", -1)):
                if pn in J:
                    J[pn].rotation_euler = (0, 0, math.radians(k * 8 * (1 + math.sin(t + i))))
                    J[pn].keyframe_insert("rotation_euler", frame=f)
            if "Head" in J:
                J["Head"].rotation_euler = (0, 0, math.radians(15 * math.sin(t + i)))
                J["Head"].keyframe_insert("rotation_euler", frame=f)

# HOLD="barcode_scanner cup_ramen ..." : 인물마다 오른손에 소품 자리 상자(크기는 소품 창 SIZES, 없으면 아래 예상 크기)를 쥐여
# 손·소매·장갑과 겹쳐 반짝이는 곳이 없는지 확인 (오른팔을 앞으로 들고 있음)
_HOLD = os.environ.get("HOLD", "").split()
if _HOLD:
    sys.path.insert(0, os.path.join(eng, "bounce", "core"))
    import propinfo  # noqa: E402
    GUESS = {"sword_wood": (0.3, 2.6, 0.3), "sword_leon": (0.3, 3.6, 0.3), "staff_mia": (0.35, 4.2, 0.35), "shield_bor": (2.6, 2.6, 0.4), "seed_glow": (0.7, 0.7, 0.7), "prisoner_tag": (0.56, 0.62, 0.08), "rope": (0.4, 1.8, 0.4), "scroll_decree": (0.35, 1.4, 0.35), "barcode_scanner": (0.5, 1.3, 0.6), "cup_ramen": (1.0, 0.9, 1.0), "receipt": (0.7, 0.05, 1.3),
             "hot_pack": (0.8, 0.12, 1.0), "phone": (0.55, 0.12, 0.95), "test_paper": (0.9, 0.04, 1.2), "pencil": (0.12, 1.0, 0.12)}
    COLS = [(0.9, 0.3, 0.2, 1), (0.95, 0.85, 0.3, 1), (0.95, 0.95, 0.95, 1), (0.95, 0.55, 0.2, 1), (0.15, 0.15, 0.18, 1)]
    for i, it in enumerate(items):
        name = it.split(":")[0]
        kind = _HOLD[i % len(_HOLD)]
        arm = RIGS[i]["parts"].get("Right Arm")
        ja = RIGS[i]["joints"].get("Right Arm")
        if propinfo.PROPS.get(kind) is None:
            propinfo.PROPS[kind] = dict(size=GUESS.get(kind, (0.6, 0.6, 0.6)), hand=True)
        sx, sy, sz = propinfo.size(kind)
        loc, rot = propinfo.grip(kind)
        me = bpy.data.meshes.new(kind)
        hx, hy, hz = sx / 2, sy / 2, sz / 2
        me.from_pydata([(-hx, -hy, -hz), (hx, -hy, -hz), (hx, hy, -hz), (-hx, hy, -hz), (-hx, -hy, hz), (hx, -hy, hz),
                        (hx, hy, hz), (-hx, hy, hz)], [], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
        mt = bpy.data.materials.new(kind)
        mt.diffuse_color = COLS[i % len(COLS)]
        me.materials.append(mt)
        ob = bpy.data.objects.new(kind, me)
        sc.collection.objects.link(ob)
        ob.parent = arm
        ob.location = loc
        ob.rotation_euler = tuple(math.radians(a) for a in rot)
        for f in range(1, 49):                                # 오른팔은 앞으로 든 채 (소품을 보여 주는 자세)
            ja.rotation_euler = (math.radians(80 + 10 * math.sin(f / 48 * 2 * math.pi)), 0, 0)
            ja.keyframe_insert("rotation_euler", frame=f)
        print("hold", name, kind, loc, rot)

# MOP=1: 대걸레를 두 손으로 들고 좌우로 미는 자세. 자루(길이 5, 굵기 0.2)는 두 주먹을 잇는 선 위에 놓음.
MOP_L, MOP_R = (100, 58), (50, 35)                           # (팔을 앞으로 드는 각, 안쪽으로 모으는 각): 왼손 위, 오른손 아래
if os.environ.get("MOP"):
    from mathutils import Matrix  # noqa: E402
    for i, rig in enumerate(RIGS):
        root, J, PT = rig["root"], rig["joints"], rig["parts"]
        root.animation_data_clear()
        for j in J.values():
            j.animation_data_clear()
            j.rotation_euler = (0, 0, 0)
        root.rotation_mode = "XYZ"
        bpy.ops.mesh.primitive_cylinder_add(radius=0.1, depth=5.0, vertices=20)
        rod = bpy.context.object
        bpy.ops.mesh.primitive_cylinder_add(radius=0.5, depth=0.4, vertices=20)
        hd = bpy.context.object
        for o, c in ((rod, (0.72, 0.5, 0.3, 1)), (hd, (0.93, 0.95, 0.97, 1))):
            m = bpy.data.materials.new("mop")
            m.use_nodes = True
            next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = c
            o.data.materials.append(m)
            o.rotation_mode = "QUATERNION"
        for f in range(1, 49):
            u = math.sin((f - 1) / 48.0 * 4 * math.pi + i)
            root.rotation_euler = (0, 0, math.radians(20 + 14 * u))
            root.keyframe_insert("rotation_euler", frame=f)
            for pn, (up, yaw), sg in (("Left Arm", MOP_L, -1), ("Right Arm", MOP_R, 1)):
                J[pn].rotation_euler = (math.radians(up + 4 * u), 0, math.radians(sg * yaw))
                J[pn].keyframe_insert("rotation_euler", frame=f)
            for pn, k in (("Left Leg", 1), ("Right Leg", -1)):
                J[pn].rotation_euler = (math.radians(12 * k), 0, 0)
                J[pn].keyframe_insert("rotation_euler", frame=f)
            bpy.context.view_layer.update()
            pl, pr = (PT[p].matrix_world @ Vector((0, 0, -0.82)) for p in ("Left Arm", "Right Arm"))
            d = (pr - pl).normalized()                           # 자루 방향: 왼손 -> 오른손 -> 바닥
            foot = pr + d * max(0.6, (pr.z - 0.25) / max(0.2, -d.z))
            q = d.to_track_quat("Z", "Y")
            rod.location, rod.rotation_quaternion = foot - d * 2.5, q
            hd.location, hd.rotation_quaternion = foot, (1, 0, 0, 0)
            for o in (rod, hd):
                o.keyframe_insert("location", frame=f)
                o.keyframe_insert("rotation_quaternion", frame=f)
            if f == 1:
                print("mop", items[i], "fists", [round(v, 2) for v in pl], [round(v, 2) for v in pr], "len to floor", round((foot - pl).length, 2))

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
sc.collection.objects.link(cam)
sc.camera = cam
if os.environ.get("CAM") == "orbit":
    # 원근 카메라가 인물 무리를 반 바퀴 가까이 돌면서 다가감 (손·옷·모자 깜빡임 확인)
    sc.render.resolution_x, sc.render.resolution_y = int(os.environ.get("RX", "720")), int(os.environ.get("RY", "1280"))
    cam.data.lens = 35
    tgt = bpy.data.objects.new("tgt", None)
    sc.collection.objects.link(tgt)
    tgt.location = Vector((0, 0, float(os.environ.get("TZ", str(3.2 * HMAX)))))
    con = cam.constraints.new("TRACK_TO")
    con.target = tgt
    con.track_axis, con.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
    R0, R1 = float(os.environ.get("R0", str(SP * W * 1.9))), float(os.environ.get("R1", str(SP * 1.4)))
    for f in range(1, 49):
        u = (f - 1) / 47.0
        a = math.radians(-60 + 120 * u)
        r = R0 + (R1 - R0) * u
        cam.location = Vector((r * math.sin(a), r * math.cos(a), tgt.location.z + 0.6 + 1.2 * (1 - u)))
        cam.keyframe_insert("location", frame=f)
else:
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = SP * W
    cam.location = Vector((0, 30, 2.9 * HMAX))                 # 얼굴 앞은 +y
    cam.rotation_euler = (math.radians(90), 0, math.radians(180))
F0, F1 = (int(v) for v in os.environ.get("FR", "1-48").split("-"))
sc.frame_start, sc.frame_end = F0, F1
os.makedirs(os.path.join(outdir, tag), exist_ok=True)
sc.render.filepath = os.path.join(outdir, tag, "")
sc.render.image_settings.file_format = "PNG"
bpy.ops.render.render(animation=True)
print("done", tag)
