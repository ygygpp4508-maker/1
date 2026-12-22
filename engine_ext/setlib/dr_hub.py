"""dr_hub: 23편 문만 가득한 광장 (engine_ext 2026-12, 전부 직접 모델링, 오리지널, 글씨 없음).

배치 (x 오른쪽 +, y 카메라 쪽 +, 바닥 z=0, 캐릭터 키 약 5)
- 둥근 흰 돌 광장 반지름 26 (낮은 테 높이 0.45, 반지름 25.1..26). 바깥은 하늘에 뜬 섬처럼 끝나고 아래는 구름.
- 빈 무대 [-13..13, -12..16]. 앞줄 소품 문 자리: y=-12, x=-12,-6,0,6,12 (비워 둠).
- 둘레 문 12개 (반지름 23.2, 가운데를 봄), 뒤쪽 허공에 떠 있는 문 20개 (층층이 위로, 가운데 하늘은 V 자로 비움), 반대편(+y) 허공 8개.
  떠 있는 문은 96프레임 주기로 천천히 오르내림.
- 거대한 열쇠 자리: (0, -75, 52) 근처 (길이 40 이 문에 안 가림).
룩: dr_hub_day (기본) / dr_hub_dusk / dr_hub_night.
"""
import math
import random

import dr_kitb as D
import sets as S

# (가로 각도, 올려본 각도, 거리, 크기): 카메라 자리 (0, 14, 0) 에서 본 위치
FAR = ((-3.6, 13.5, 58, 1.0), (4.4, 14.5, 62, 1.05), (-9.6, 16.5, 53, 1.0), (10.2, 15.5, 55, 1.05), (-16, 18, 60, 1.15), (15.6, 19.5, 63, 1.1),
       (-15.2, 27.5, 76, 1.25), (16.4, 29, 80, 1.3), (-21.6, 14, 52, 1.0), (22, 15, 54, 1.05), (-22.4, 24.5, 70, 1.2), (22.8, 25.5, 72, 1.2),
       (-21.4, 35, 92, 1.4), (22.4, 37, 96, 1.45), (-28.6, 19, 62, 1.15), (28.8, 20, 64, 1.1), (-29.4, 31, 84, 1.35), (30, 32, 86, 1.3),
       (-35.4, 25, 74, 1.2), (36, 26, 72, 1.25))
RING = (156, 180, 203, 223, 241.5, 260, 280, 298.5, 317, 337, 0, 24)       # 도 (270 = 뒤 -y)
BACK = ((-18.0, 40.0, 3.0, 1.15), (-7.0, 50.0, 8.5, 1.2), (6.5, 44.0, 3.5, 1.1), (17.0, 52.0, 9.0, 1.25), (30.0, 38.0, 5.0, 1.15), (-31.0, 34.0, 8.0, 1.2),
        (-13.0, 62.0, 19.0, 1.3), (13.0, 66.0, 21.0, 1.3))


def floor(mode):
    """큰 고리 돌판 바닥 (판 윗면 z=0, 넓은 줄눈은 0.12 아래 바탕)."""
    pal = {"day": ("#eceaf2", "#e2e0ec", "#f3f1f5", "#c9c4dc"), "dusk": ("#ece4ec", "#e0d8e6", "#f2eaee", "#b8a8cc"),
           "night": ("#dfe2f0", "#d2d6e8", "#e8eaf4", "#98a0c8")}[mode]
    st = [D.M("dr_hub_st%d" % i, c, 0.7, spec=0.25) for i, c in enumerate(pal[:3])]
    joint, gold = D.M("dr_hub_joint", pal[3], 0.85), D.M("dr_hub_gold", "#e6bc58", 0.45, spec=0.4)
    B = D.Batch("dr_hub_floor")
    B.cone((0.0, 0.0, -1.2), 25.9, 25.9, 1.08, joint, sides=128)
    g, j = 0.24, 0
    rows = ((3.3, 7.4, 8, 0), (7.4, 8.4, 24, 1), (8.4, 12.8, 16, 0), (12.8, 17.2, 24, 0), (17.2, 21.4, 30, 0), (21.4, 25.2, 36, 0))
    for r0, r1, n, kind in rows:
        off = 0.0 if j % 2 else 0.5
        for k in range(n):
            q = max(2, int(48 / n) + 1)
            m = gold if kind else st[(k * 2 + j) % 3]
            vs, fs = B.parts.setdefault(m, ([], []))
            o = len(vs)
            for r in (r0 + g / 2, r1 - g / 2):
                pad = g / 2 / r
                a0, a1 = 2 * math.pi * (k + off) / n + pad, 2 * math.pi * (k + 1 + off) / n - pad
                for i in range(q + 1):
                    a = a0 + (a1 - a0) * i / q
                    for z in (0.0, -0.3):
                        vs.append((r * math.cos(a), r * math.sin(a), z))
            w = 2 * (q + 1)
            for i in range(q):                                    # 0 안쪽 위, 1 안쪽 아래, w 바깥 위, w+1 바깥 아래
                p = o + 2 * i
                fs += [(p, p + w, p + w + 2, p + 2), (p + w, p + w + 1, p + w + 3, p + w + 2), (p + 2, p + 3, p + 1, p)]
            e = o + 2 * q
            fs += [(o, o + 1, o + w + 1, o + w), (e + w, e + w + 1, e + 1, e)]
        j += 1
    B.build()
    # 가운데 둥근 판: 열쇠구멍 무늬는 재질 안에서만 (겹친 판 없음)
    n = D.Nodes("dr_hub_mid", 0.7, 0.25)
    r2 = lambda cy: n.math("SQRT", n.math("ADD", n.math("MULTIPLY", n.x, n.x), n.math("POWER", n.math("SUBTRACT", n.y, cy), 2.0)))  # noqa: E731
    head = n.math("LESS_THAN", r2(-0.55), 0.95)
    half = n.math("ADD", 0.36, n.math("MULTIPLY", n.math("ADD", n.y, 0.2), 0.28))
    leg = n.math("MULTIPLY", n.math("LESS_THAN", n.math("ABSOLUTE", n.x), half), n.between(n.y, -0.2, 1.9))
    hole = n.math("MAXIMUM", head, leg)
    col = n.mix(n.math("GREATER_THAN", r2(0.0), 2.6), pal[2], "#e6bc58")
    col = n.mix(hole, col, "#7c86c8")
    C2 = D.Batch("dr_hub_mid")
    C2.cone((0.0, 0.0, -0.3), 3.18, 3.18, 0.3, n.done(col), sides=72)
    C2.build()
    # 테 + 섬 밑면
    R = D.Batch("dr_hub_rim")
    D.C.K.ring_wall(R, 25.1, 26.0, -0.9, 0.45, D.M("dr_hub_rim", pal[2], 0.7), 0.0, 2 * math.pi, sides=128)
    R.build()
    U = D.SB("dr_hub_under")
    rng = random.Random(5)
    rk = D.C.noise("dr_hub_rock_" + mode, *{"day": ("#b4a8c8", "#a498bc"), "dusk": ("#8c6c9c", "#7c5e90"), "night": ("#56609c", "#4a548e")}[mode], scale=0.25, rough=0.9)
    prof = ((25.7, -0.7), (25.2, -2.4), (22.5, -5.0), (17.0, -9.0), (11.0, -14.0), (5.0, -20.0), (1.0, -24.0))
    jit = [rng.uniform(-1, 1) for _ in range(48)]
    D.loft(U, [[(r * (1 + 0.035 * jit[k % 48] * min(1, i)) * math.cos(-2 * math.pi * k / 96), r * (1 + 0.035 * jit[k % 48] * min(1, i)) * math.sin(-2 * math.pi * k / 96),
                 z) for k in range(96)] for i, (r, z) in enumerate(prof)], rk)
    U.build()


def build(rng, lk):
    rng = random.Random(2301)
    mode = lk.get("hub", "day")
    floor(mode)
    # ---------------- 문
    lit = {"day": D.glow("#fff0c4", 1.05), "dusk": D.glow("#ffd48a", 1.5), "night": D.glow("#ffc860", 2.6)}[mode]
    isl = D.C.noise("dr_isl_" + mode, *{"day": ("#dcd6e8", "#cfc8de"), "dusk": ("#b898bc", "#a888b0"), "night": ("#7c88c0", "#6c78b2")}[mode], scale=0.6, rough=0.85)
    nc, nf = len(D.DOOR_COLORS), len(D.FRAME_COLORS)
    k = 0

    def kw(ajar, island=None):
        c = D.DOOR_COLORS[(k * 5 + 1) % nc]
        f = D.FRAME_COLORS[(k + k // 4) % nf]
        if c == "#f3f0ea" and f == "#fbf6ec":
            f = "#8a5a34"
        if c == "#a9713f" and f == "#8a5a34":
            f = "#fbf6ec"
        return dict(color=c, frame=f, light_mat=lit, arched=k % 3 == 1, style=(0, 1, 2, 0, 1)[k % 5], ajar=ajar, island=island)
    for deg in RING:
        a = math.radians(deg)
        s = (1.08, 1.18, 1.0, 1.14)[k % 4]
        ob = D.put_door("dr_hub_ring%d" % k, 23.2 * math.cos(a), 23.2 * math.sin(a), 0.02, deg + 90.0, s, **kw(34.0 if k % 4 == 2 else 0.0))
        S.occluder([ob])
        k += 1
    for (az, el, d, s) in FAR:
        x, y = -d * math.sin(math.radians(az)), 14.0 - d * math.cos(math.radians(az))
        z = d * math.tan(math.radians(el))
        yaw = math.degrees(math.atan2(-x, 10.0 - y)) * -1.0 + rng.uniform(-7, 7)
        D.put_door("dr_hub_far%d" % k, x, y, z, yaw, s, bob=(0.35, 96, rng.uniform(0, 6.28)), **kw(38.0 if k % 3 == 0 else 0.0, isl))
        k += 1
    for (x, y, z, s) in BACK:
        yaw = 180.0 - math.degrees(math.atan2(x, y))
        D.put_door("dr_hub_back%d" % k, x, y, z, yaw, s, bob=(0.35, 96, rng.uniform(0, 6.28)), **kw(38.0 if k % 2 else 0.0, isl))
        k += 1
    # ---------------- 구름 바다
    cm = D.cloud_mats(mode)
    B = D.SB("dr_hub_cloud")
    for i in range(26):                                        # 섬 바로 둘레
        a = 2 * math.pi * (i + rng.uniform(-0.3, 0.3)) / 26
        r = rng.uniform(33.0, 42.0)
        D.puff(B, r * math.cos(a), r * math.sin(a), rng.uniform(-13.0, -8.5), rng.uniform(4.0, 6.0), cm, rng)
    for i in range(70):                                        # 멀리
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(48.0, 190.0)
        D.puff(B, r * math.cos(a), r * math.sin(a), -17.0 - r * 0.035 + rng.uniform(-2, 2), rng.uniform(7.0, 11.0) * (1 + r / 170.0), cm, rng)
    B.build(shadows=False)
    S.plane("dr_hub_deep", -1500.0, -1500.0, 1500.0, 1500.0, -30.0, cm[1])
    # ---------------- 하늘·빛
    if mode == "night":
        T = D.Batch("dr_hub_stars")
        ms, pts, tries = [D.glow("#fffbe8", 2.0), D.glow("#cfe0ff", 1.7)], [], 0
        while len(pts) < 220 and tries < 20000:
            tries += 1
            az, el = rng.uniform(0, 2 * math.pi), math.asin(rng.uniform(0.2, 0.98))
            r = 4.6 if len(pts) < 30 else (3.3 if len(pts) < 100 else 2.4)
            p = tuple(300 * v for v in (math.cos(el) * math.sin(az), math.cos(el) * math.cos(az), math.sin(el)))
            if all(math.dist(p, q[0]) > 2.2 * (r + q[1]) + 6.0 for q in pts):
                pts.append((p, r))
        for i, (p, r) in enumerate(pts):
            D.star(T, p, r, ms[i % 2], rot=rng.uniform(-0.4, 0.4))
        T.build(shadows=False)
        D.area((0.0, 27.0, 14.0), "#e4e0ff", 2600.0, size=24.0, rot=(math.radians(62), 0.0, math.radians(180)))
        D.area((0.0, -30.0, 22.0), "#ffc870", 2600.0, size=20.0, rot=(math.radians(50), 0.0, 0.0))        # 뒤 금빛 테두리
        for deg in (180, 223, 260, 298, 337, 0):
            a = math.radians(deg)
            D.light((17.0 * math.cos(a), 17.0 * math.sin(a), 6.0), "#ffc468", 380.0, 1.2)
    elif mode == "dusk":
        D.area((0.0, 27.0, 13.0), "#ffd8c8", 1500.0, size=24.0, rot=(math.radians(62), 0.0, math.radians(180)))
        D.area((0.0, -32.0, 22.0), "#ff8ab0", 2200.0, size=20.0, rot=(math.radians(50), 0.0, 0.0))
