"""adobe_in: 도윤네 흙집 안 (7편). 둥근 흙벽 반원(-y 쪽), 나무 서까래 천장, 창으로 드는 햇빛, 선반·항아리·양탄자,
뒤쪽 가운데 몸 묶는 나무 기둥. 카메라는 +y 쪽 (앞은 열려 있음). 룩: adobe_in. (engine_ext, 2026-12)"""
import math

import sand_kit as K
import sets as S


def build(rng, lk):
    m = K.mats()
    floor = K.stone_mat("sd_earthfloor", "#8a6446", "#9c7452", 0.3)
    S.plane("sd_floor", -60, -60, 60, 60, 0.0, floor)
    R = 14.0
    # 벽: 반원 + 양옆 (두께 있는 회전체를 반만)
    verts, faces = [], []
    n, H = 40, 11.0
    for i in range(n + 1):
        a = math.pi + math.pi * i / n          # -y 쪽 반원
        for (r, z) in ((R, 0), (R, H), (R + 1.2, H), (R + 1.2, 0)):
            rr = r + 0.15 * K.noise.noise(K.Vector((math.cos(a) * 3, math.sin(a) * 3, z * 0.3)))
            verts.append((rr * math.cos(a), rr * math.sin(a), z))
    for i in range(n):
        for j in range(4):
            j2 = (j + 1) % 4
            faces.append((i * 4 + j, i * 4 + j2, (i + 1) * 4 + j2, (i + 1) * 4 + j))
    w = K._mesh_ob("sd_inwall", verts, faces, m["adobe"][1])
    K.subsurf(w, 1)
    # 창문 2개 (벽에 어두운 구멍 대신 밝은 바깥) + 나무 창틀
    sky = S.emit_mat("sd_winsky", "#ffe9c8", 2.5)
    for ang in (-50, 35):
        a = math.radians(-90 + ang)
        x, y = (R - 0.1) * math.cos(a), (R - 0.1) * math.sin(a)
        yaw = math.degrees(a) + 90
        K.blob_box("sd_inwin", (x, y, 6.5), (2.6, 0.3, 2.8), sky, yaw=yaw, round_=0.8, wobble=0.0, levels=0)
        K.blob_box("sd_inwinsill", (x * 0.97, y * 0.97, 5.0), (3.4, 0.8, 0.3), m["wood"], yaw=yaw, round_=0.1,
                   wobble=0.03, levels=0)
    # 천장 서까래
    for i in range(7):
        x = -12 + i * 4
        c = K.lathe("sd_beam", [(0.35, -16), (0.38, 0), (0.35, 16)], m["wood"], 10)
        c.location = (x, -2, H + 0.2)
        c.rotation_euler = (math.radians(90), 0, 0)
    # 선반 + 항아리, 양탄자
    for side in (-1, 1):
        x = side * 9.5
        K.blob_box("sd_shelf", (x, -9.5, 5.2), (5.0, 1.4, 0.3), m["wood"], yaw=side * -35, round_=0.1, wobble=0.02,
                   levels=0)
        for j in range(3):
            K.pot(m, x - 1.6 + j * 1.6 - side * 0.3, -9.6 + j * 0.3 * side, 0.45).location.z = 5.35
    rug = K.cloth_mat("sd_rug", "#9c3a30", "#86302a")
    K.blob_box("sd_rug", (0, -2, 0.05), (12, 8, 0.1), rug, round_=0.04, wobble=0.0, levels=0)
    K.blob_box("sd_rugtrim", (0, -2, 0.04), (13, 9, 0.08), K.cloth_mat("sd_rug2", "#e6c27a", "#d8b46c"), round_=0.04,
               wobble=0.0, levels=0)
    for i in range(5):
        K.pot(m, rng.uniform(-11, -8), rng.uniform(-6, 2), rng.uniform(0.7, 1.1))
    ceil = K.wood_mat("sd_ceil", "#5a3a22", "#6b4a2c", 0.3)
    S.plane("sd_ceiling", -30, -30, 30, 30, H + 0.7, ceil)
    # 창으로 드는 빛 기둥 (스포트)
    import bpy
    for ang in (-50, 35):
        a = math.radians(-90 + ang)
        L = bpy.data.lights.new("sd_winlight", "SPOT")
        L.energy = 2500.0
        L.spot_size = math.radians(40)
        L.color = (1.0, 0.88, 0.7)
        L.shadow_soft_size = 0.3
        ob = bpy.data.objects.new("sd_winlight", L)
        bpy.context.scene.collection.objects.link(ob)
        ob.location = ((R + 4) * math.cos(a), (R + 4) * math.sin(a), 12.0)
        d = K.Vector((0, -1, 0)) - ob.location
        ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    K.light((0, 6, 9), "#ffe2c0", 600.0, radius=4.0)
