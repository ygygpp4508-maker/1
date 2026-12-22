# -*- coding: utf-8 -*-
"""21편 인물 움직임 확인 (hp_motion_check.py 복사 + LIE=sit 계단 앉기, LIE=hug 둘씩 끌어안기, HOLD 예상 크기에 broom·hammer·shepherd_staff·oil_can,
TWO=1 이면 왼손도 앞으로 모아 두 손으로 쥠)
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
sc.eevee.taa_render_samples = int(os.environ.get("SPP", "8"))      # 본 렌더와 같은 8 샘플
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
s.rotation_euler = (math.radians(50), 0, math.radians(-30))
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
    tmp = "/tmp/mc_%s_%s" % (tag, name)          # 창마다 따로 (동시에 돌려도 서로 지우지 않게)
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
                amp = 55 if "Arm" in pn else 30
                J[pn].rotation_euler = (math.radians(amp * k * math.sin(2 * t + ph)), 0,
                                        math.radians(-k * 15 * max(0, math.sin(t))) if "Arm" in pn else 0)
                J[pn].keyframe_insert("rotation_euler", frame=f)
        if "Head" in J:
            J["Head"].rotation_euler = (math.radians(12 * math.sin(2 * t)), 0, math.radians(20 * math.sin(t + 1)))
            J["Head"].keyframe_insert("rotation_euler", frame=f)

if os.environ.get("LIE") in ("1", "prone", "kneel", "sit", "hug"):                       # 눕기: 뒤로 반듯이 누움, 가장 낮은 면이 바닥 위 0.01 (파고들지 않게)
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
        if LM == "sit":                                 # 앉기: 다리를 앞으로 접고 상자 계단에 앉음
            for pn in ("Left Leg", "Right Leg"):
                J[pn].rotation_euler = (math.radians(78), 0, 0)
        root.rotation_euler = (0, 0, 0) if LM in ("kneel", "sit", "hug") else (math.radians(-90 if LM == "1" else 90), 0, 0)
        root.rotation_euler.z = math.radians(25 if LM in ("kneel", "sit") else ((-62 if i % 2 == 0 else 118) if LM == "hug" else 0))
        root.location = Vector(((i - (W - 1) / 2) * SP, 0, 0))
        if LM == "hug":                                 # 마주 보고 몸 앞면끼리 살짝 떨어지게, 옆으로 0.2 어긋나게 (팔 안쪽 면과 상대 옆구리가 한 평면이 되지 않게)
            a = math.radians(-62)
            fw, sd = Vector((-math.sin(a), math.cos(a), 0)), Vector((math.cos(a), math.sin(a), 0))
            k = -1 if i % 2 == 0 else 1
            root.location = Vector((((i // 2) - (W // 2 - 1) / 2) * SP * 2, 0, 0)) + fw * k * float(os.environ.get("HUGD", "0.78")) + sd * k * 0.1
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
        root.location.z = -zmin + 0.01
        if LM == "sit":
            top = 1.45
            root.location.z += top
            bpy.ops.mesh.primitive_cube_add(size=1, location=(root.location.x, -0.9, top / 2))
            st = bpy.context.object
            st.name = "g_step%d" % i
            st.scale = (SP * 0.98, 3.2, top)
            st.data.materials.append(mat)
        for f in range(1, 49):
            t = (f - 1) / 48.0 * 2 * math.pi
            for pn, k in (("Left Arm", 1), ("Right Arm", -1)):
                if pn in J:
                    if os.environ["LIE"] == "hug":
                        J[pn].rotation_euler = (math.radians((82 if i % 2 == 0 else 58) + 3 * math.sin(t)), 0, math.radians(-k * (14 + 2 * math.sin(t))))
                    elif os.environ["LIE"] == "sit":
                        J[pn].rotation_euler = (math.radians(38 + 6 * math.sin(t + i)), 0, 0)
                    else:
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
    GUESS = {"broom": (0.8, 0.5, 4.2), "hammer": (0.9, 0.4, 1.8), "shepherd_staff": (0.9, 0.3, 4.6), "oil_can": (0.8, 1.2, 1.1), "sword_wood": (0.3, 2.6, 0.3), "sword_leon": (0.3, 3.6, 0.3), "staff_mia": (0.35, 4.2, 0.35), "shield_bor": (2.6, 2.6, 0.4), "seed_glow": (0.7, 0.7, 0.7), "prisoner_tag": (0.56, 0.62, 0.08), "rope": (0.4, 1.8, 0.4), "scroll_decree": (0.35, 1.4, 0.35), "barcode_scanner": (0.5, 1.3, 0.6), "cup_ramen": (1.0, 0.9, 1.0), "receipt": (0.7, 0.05, 1.3),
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
        jl = RIGS[i]["joints"].get("Left Arm")
        two = kind == "broom" and os.environ.get("TWO") == "1"
        for f in range(1, 49):                                # 오른팔은 앞으로 든 채 (소품을 보여 주는 자세)
            sw = math.sin(f / 48 * 2 * math.pi)
            ja.rotation_euler = (math.radians(80 + 10 * sw), 0, 0)
            if two:                                            # 두 손 빗자루: 오른팔 안으로 24도, 왼팔은 조금 낮게 안으로 40도
                ja.rotation_euler = (math.radians(66 + 4 * sw), 0, math.radians(24 + 6 * sw))
                jl.rotation_euler = (math.radians(50 + 4 * sw), 0, math.radians(-40 + 6 * sw))
                jl.keyframe_insert("rotation_euler", frame=f)
            ja.keyframe_insert("rotation_euler", frame=f)
        print("hold", name, kind, loc, rot)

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
