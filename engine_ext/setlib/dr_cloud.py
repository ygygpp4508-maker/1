"""dr_cloud: 23편 구름 위 (engine_ext 2026-12, 전부 직접 모델링, 오리지널, 글씨 없음).

배치 (x 오른쪽 +, y 카메라 쪽 +, 바닥 z=0, 캐릭터 키 약 5)
- 폭신한 구름 바닥: 빈 무대 [-11..11, -10..14] 는 z=0 평지, 바깥으로 갈수록 둥근 덩어리가 솟음.
- 하얀 풍차 (-8, -30): 날개 중심 높이 15.5, 날개 길이 9.5, 천천히 돎 (384프레임에 한 바퀴, 96프레임마다 같은 모습).
- 멀리 굵은 5색 무지개 (y -210), 떠 있는 구름 덩이들.
룩: dr_cloud_day.
"""
import math
import random

import bpy

import dr_kitb as D
import sets as S


def windmill(x, y, z0):
    wh, cap = D.M("dr_wm_white", "#fbfaf6", 0.65), D.M("dr_wm_cap", "#f08c78", 0.6)
    blue, wood = D.M("dr_wm_blue", "#6fa8dc", 0.4), D.M("dr_wm_wood", "#c89a68", 0.7)
    B = D.Batch("dr_wm")
    B.cone((x, y, z0), 4.5, 4.3, 1.4, D.M("dr_wm_base", "#d9dcea", 0.8), sides=48)
    R = lambda z: 3.8 - 1.4 * z / 14.0                                                    # noqa: E731
    B.cone((x, y, z0 + 1.2), R(1.2), R(14.0), 12.8, wh, sides=48)
    B.cone((x, y, z0 + 13.8), 2.85, 2.85, 0.6, cap, sides=48)
    rings = [D.C.oval(x, y, z0 + 14.35 + 3.0 * math.sin(t), 2.65 * math.cos(t) + 0.02, 2.65 * math.cos(t) + 0.02, 48) for t in (math.pi / 2 * k / 10 for k in range(11))]
    D.loft(B, rings, cap)
    for z, s in ((6.4, 0.85), (10.4, 0.7)):                                               # 둥근 창 (앞)
        r = R(z) - 0.5
        D.cyl(B, (x, y + r, z0 + z), (0, 1, 0), s, 0.72, cap, sides=28)
        D.cyl(B, (x, y + r - 0.1, z0 + z), (0, 1, 0), s * 0.7, 0.94, blue, sides=28)
    yd = y + R(2.5)
    D.C.rbox("dr_wm_door", (x, yd - 0.1, z0 + 2.9), (2.2, 0.9, 3.6), wood, bevel=0.2)
    D.C.rbox("dr_wm_doorf", (x, yd - 0.25, z0 + 3.0), (2.8, 0.9, 4.1), cap, bevel=0.2)
    hub = (x, y + 4.2, z0 + 15.5)
    D.cyl(B, (x, y + 1.0, hub[2]), (0, 1, 0), 0.5, 3.4, wood, sides=20)
    for ob in B.build():
        for p in ob.data.polygons:
            p.use_smooth = len(p.vertices) == 4
        ob.modifiers.new("es", "EDGE_SPLIT").split_angle = math.radians(35)
    # ---------------- 날개 (굵은 살 + 통판 돛)
    root = S._link(bpy.data.objects.new("dr_wm_blades", None))
    root.location = hub
    W = D.Batch("dr_wm_hub")
    D.cyl(W, (0, -0.45, 0), (0, 1, 0), 0.95, 1.1, cap, sides=28)
    D.ball(W, (0, 0.62, 0), 0.62, 0.5, 0.62, wh, 24, 14)
    for ob in W.build():
        ob.parent = root
        for p in ob.data.polygons:
            p.use_smooth = len(p.vertices) < 5
        ob.modifiers.new("es", "EDGE_SPLIT").split_angle = math.radians(35)
    for k in range(4):
        arm = S._link(bpy.data.objects.new("dr_wm_arm%d" % k, None))
        arm.parent = root
        arm.rotation_euler = (0.0, math.pi / 2 * k, 0.0)
        D.C.rbox("dr_wm_spar%d" % k, (0.0, 0.1 , 5.0), (0.42, 0.42, 9.0), wood, bevel=0.1, parent=arm)
        D.C.rbox("dr_wm_sail%d" % k, (0.92, 0.1, 5.7), (1.95, 0.2, 7.0), wh, bevel=0.08, parent=arm)
        D.C.rbox("dr_wm_tip%d" % k, (0.92, 0.1, 8.55), (2.06, 0.32, 0.9), cap, bevel=0.1, parent=arm)
    D.drive(root, "rotation_euler", "frame*2*pi/384", 1)


def rainbow(cx, y, cz, R, w):
    """굵은 다섯 띠. 띠끼리 모서리만 맞닿은 한 장 (겹침 없음)."""
    B = D.Batch("dr_rainbow")
    n = 96
    for i, c in enumerate(("#ff8a86", "#ffc27a", "#fff09a", "#9be0a4", "#8cc4f6")):
        vs, fs = B.parts.setdefault(D.glow(c, 1.0), ([], []))
        for k in range(n + 1):
            a = math.pi * (-0.05 + 1.1 * k / n)
            for r in (R - i * w, R - (i + 1) * w):
                vs.append((cx + r * math.cos(a), y, cz + r * math.sin(a)))
        fs += [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(n)]
    B.build(shadows=False)


def build(rng, lk):
    rng = random.Random(2303)
    cm = D.cloud_mats("sky")
    # ---------------- 바닥: 가운데는 평지, 바깥은 둥근 덩어리 지형 한 장
    dom, tries = [], 0
    while len(dom) < 430 and tries < 40000:
        tries += 1
        x, y = rng.uniform(-90, 90), rng.uniform(-90, 60)
        q = max(abs(x) - 11.0, -10.0 - y, y - 14.0)
        if q < 1.0:
            continue
        r = rng.uniform(3.2, 5.2) * (1 + D.smooth01(q / 60.0) * 0.9)
        if q < r * 0.75 or any(math.hypot(x - a, y - b) < 0.72 * (r + c) * 0.86 for a, b, c, _ in dom):
            continue
        dom.append((x, y, r, r * rng.uniform(0.34, 0.5) * (0.35 + 0.65 * D.smooth01(q / 14.0))))
    cell = {}
    for d in dom:
        for i in range(int((d[0] - d[2]) // 8), int((d[0] + d[2]) // 8) + 1):
            for j in range(int((d[1] - d[2]) // 8), int((d[1] + d[2]) // 8) + 1):
                cell.setdefault((i, j), []).append(d)

    def h(x, y):
        z = 0.0
        for a, b, r, hh in cell.get((int(x // 8), int(y // 8)), ()):
            t = 1 - ((x - a) ** 2 + (y - b) ** 2) / (r * r)
            if t > 0:
                z = max(z, hh * t ** 0.62)
        return z
    n = D.Nodes("dr_cloud_floor", 0.95, 0.05)
    floor = n.done(n.blotch("#ffffff", "#eef4fd", 0.07))
    D.grid_mesh("dr_cloud_floor", D.steps((-400, -92, 60), (-92, -40, 1.0), (-40, 40, 0.5), (40, 92, 1.0), (92, 400, 60)),
                D.steps((-400, -92, 60), (-92, -45, 1.0), (-45, 30, 0.5), (30, 62, 1.0), (62, 400, 60)), h, floor)
    # ---------------- 솟은 구름 언덕 + 떠 있는 구름
    B = D.SB("dr_cloud_puff")
    for (x, y, s) in ((18, -22, 4.2), (25, -14, 4.6), (-24, -16, 4.4), (-21, 2, 3.0), (22, 4, 3.2), (6, -44, 5.4), (-24, -42, 6.4), (30, -40, 7.0),
                      (-34, -4, 5.6), (36, -2, 6.0), (-15, 26, 4.0), (14, 28, 4.6), (-32, 22, 6.0), (32, 24, 6.0), (0, 40, 6.0)):
        D.puff(B, x, y, s * 0.12, s, cm, rng, n=7, flat=0.72)
    for (x, y, z, s) in ((26, -70, 24, 4.6), (-30, -80, 31, 5.4), (6, -110, 41, 6.4), (48, -90, 38, 6.0), (-58, -70, 22, 5.6), (22, 70, 24, 6.0), (-26, 80, 28, 7.0)):
        D.puff(B, x, y, z, s, cm, rng, n=7, flat=0.55)
    B.build(shadows=False)
    windmill(-8.0, -30.0, -0.2)
    rainbow(12.0, -210.0, -8.0, 92.0, 5.2)
