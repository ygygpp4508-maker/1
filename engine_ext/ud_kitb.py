# -*- coding: utf-8 -*-
"""30편 "드래곤을 중고로 샀어요" 세트B(대회 출발선·구름 위 하늘) 공용 부품 + 룩 (engine_ext, 2026-12).
전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음). 완전 오리지널, 글씨·로고 없음.
render/ 에 복사해서 setlib/ud_race·ud_sky 가 import 한다. import 되면 LOOKS 에 룩을 등록한다 (24~28편 부품 재사용).

룩: ud_race_day(맑은 한낮) ud_sky_day(눈부신 하늘, 구름이 -y 로) ud_sky_up(위로 솟음, 구름이 아래로)
반짝임 방지: 바닥 줄은 재질 안에서 색만 바꿈. 붙는 부품은 0.04 이상 띄우거나 파묻음. 반투명 재질·가는 선 없음.
구름은 그림자를 만들지 않음 (빠르게 지나갈 때 인물 얼굴에 그림자가 깜빡이지 않게).
"""
import math

import bpy

import gp_kitc as K
import mu_kita as D
import sets as S

M, glow, ball, cyl, loft, oval, rbox = K.M, K.glow, K.ball, K.cyl, K.loft, K.oval, K.rbox
SB, Batch, Nodes, capsule, ss, drive = K.SB, K.Batch, K.Nodes, K.capsule, K.ss, D.drive
ramp01, sky_glow = D.ramp01, D.sky_glow
_DOF = ((18.0, 0.0), (10.0, 2.5), (5.5, 5.0))

S.LOOKS["ud_race_day"] = dict(
    exposure=0.03, sat=1.1, contrast=0.05, lift=(0.003, 0.002, 0.0),
    bloom=0.24, bloom_threshold=0.95, bloom_size=0.5,
    haze=dict(color="#d4ecf8", start=80.0, scale=330.0, max=0.66), dof=_DOF,
    sun=dict(energy=3.0, elev=50.0, az=36.0, color="#fff2d8", angle=2.0),
    ambient=dict(color="#b8d0f2", strength=0.72), ud="race",
    sky=[(0.0, "#e2f5fb"), (0.07, "#b4e4f8"), (0.28, "#66bcf4"), (0.8, "#3288e2")],
    clouds=[(0.5, "#e0edf6"), (0.75, "#ffffff")])
S.LOOKS["ud_sky_day"] = dict(
    exposure=0.04, sat=1.1, contrast=0.05, lift=(0.003, 0.002, 0.0),
    bloom=0.3, bloom_threshold=0.95, bloom_size=0.55,
    haze=dict(color="#d2ecfa", start=60.0, scale=230.0, max=0.8), dof=_DOF,
    sun=dict(energy=2.9, elev=48.0, az=34.0, color="#fff0d2", angle=2.0),
    ambient=dict(color="#c0d6f6", strength=0.78), ud="day",
    sky=[(0.0, "#d6effa"), (0.08, "#a6def8"), (0.3, "#54b2f4"), (0.85, "#2a7ee0")],
    clouds=[(0.5, "#dfeef8"), (0.75, "#ffffff")])
S.LOOKS["ud_sky_up"] = dict(
    exposure=0.04, sat=1.12, contrast=0.05, lift=(0.003, 0.002, 0.004),
    bloom=0.32, bloom_threshold=0.94, bloom_size=0.55,
    haze=dict(color="#c6e6fa", start=60.0, scale=230.0, max=0.78), dof=_DOF,
    sun=dict(energy=3.0, elev=56.0, az=30.0, color="#fff0d2", angle=2.0),
    ambient=dict(color="#bcd2f6", strength=0.78), ud="up",
    sky=[(0.0, "#c4e8fa"), (0.1, "#86ccf8"), (0.36, "#3f9cf0"), (0.85, "#2066cc")],
    clouds=[(0.5, "#d8eaf8"), (0.75, "#ffffff")])


# ------------------------------------------------------------------ 구름
def cloud_mat(i=0):
    return K.cached("ud_cloud%d" % i, lambda nm: S.mat(nm, ("#fbfdff", "#f3f9ff", "#d9e9f8")[i], 0.95, emit=(0.08, 0.08, 0.0)[i], spec=0.03))


def cloud_mesh(name, rng, m, n=7, flat=0.72):
    """반지름 1 남짓한 굵은 뭉게구름 한 덩이 (원점 가운데)."""
    B = SB(name)
    ball(B, (0, 0, 0), 0.8, 0.66, 0.62 * flat + 0.1, m, 32, 18)
    for k in range(n):
        a = 2 * math.pi * (k + rng.uniform(-0.2, 0.2)) / n
        r = rng.uniform(0.36, 0.52)
        ball(B, (0.86 * math.cos(a), 0.62 * math.sin(a), rng.uniform(-0.14, 0.02)), r, r * 0.94, r * 0.86, m, 26, 15)
    for k in range(3):
        a = 2.1 * k + rng.uniform(0, 1)
        r = rng.uniform(0.38, 0.5)
        ball(B, (0.36 * math.cos(a), 0.26 * math.sin(a), 0.36 + 0.1 * (k == 0)), r, r, r * 0.92, m, 26, 15)
    obs = B.build(shadows=False)
    me = obs[0].data
    for o in obs:
        bpy.data.objects.remove(o)
    return me


def put(me, loc, s, yaw=0.0, name="ud_put"):
    o = S._link(bpy.data.objects.new(name, me))
    o.location, o.rotation_euler = loc, (0, 0, yaw)
    o.scale = s if isinstance(s, tuple) else (s, s, s)
    o.visible_shadow = False
    return o


def stream(me, loc, s, yaw, axis, L, k, k0, k1, loops=24):
    """loops 프레임에 L 만큼 axis 의 음의 방향으로 흐르는 구름 한 개 (k 번째 칸). 맨 끝 칸은 커지며 나타나고 작아지며 사라짐."""
    o = put(me, loc, s, yaw, "ud_stream")
    u = "((frame/%d)-floor(frame/%d))" % (loops, loops)
    drive(o, "location", "%.3f-%.3f*%s" % (loc[axis] + k * L, L, u), axis)
    if k in (k0, k1):
        g = u if k == k1 else "(1-%s)" % u
        sc = s if isinstance(s, tuple) else (s, s, s)
        for i in range(3):
            drive(o, "scale", "%.3f*max(0.0,%s-0.06)/0.94" % (sc[i], g), i)
    return o


# ------------------------------------------------------------------ 떠 있는 섬
def round_tree(B, x, y, z, s, col):
    """동그란 사탕 같은 나무."""
    capsule(B, (x, y, z - 0.3 * s), (x, y, z + 1.9 * s), 0.26 * s, M("ud_trunk", "#a9764c", 0.85, spec=0.1), 16)
    m = M("ud_tree_" + col[1:], col, 0.92, spec=0.06)
    ball(B, (x, y, z + 3.0 * s), 1.5 * s, 1.5 * s, 1.45 * s, m, 28, 16)
    ball(B, (x + 0.8 * s, y + 0.3 * s, z + 2.4 * s), 0.85 * s, 0.85 * s, 0.8 * s, m, 22, 13)
    ball(B, (x - 0.85 * s, y + 0.2 * s, z + 2.55 * s), 0.8 * s, 0.8 * s, 0.76 * s, m, 22, 13)


def dome_house(B, x, y, z, s, roof):
    """멀리 보이는 동글 지붕 집."""
    w = M("ud_hs_wall", "#fff2dc", 0.85, spec=0.08)
    loft(B, [oval(x, y, z + h * s, r * s, r * s, 32) for r, h in ((1.5, -0.4), (1.55, 0.2), (1.5, 2.2))], w)
    loft(B, [oval(x, y, z + h * s, r * s, r * s, 36) for r, h in ((1.4, 1.95), (2.0, 2.0), (2.05, 2.2), (1.75, 3.0), (1.1, 3.75), (0.4, 4.15), (0.04, 4.22))], M("ud_hs_" + roof[1:], roof, 0.75, spec=0.1))
    d = rbox("ud_hs_door", (x, y + 1.42 * s, z + 0.75 * s), (0.8 * s, 0.4 * s, 1.5 * s), M("ud_hs_dr", "#b0744a", 0.8), bevel=0.16 * s, seg=4)
    d.visible_shadow = False                                       # 구름바다에 작은 그림자 얼룩이 생기지 않게


def islet(name, x, y, z, s, rng, kind=0):
    """하늘에 뜬 섬: 둥근 풀밭 위 + 아래로 뾰족해지는 둥근 바위 + 나무와 집."""
    G = SB(name)
    grass = M("ud_is_grass", ("#92d070", "#8ad27c")[kind % 2], 0.95, spec=0.05)
    rk = [M("ud_is_rock%d" % i, c, 0.95, spec=0.05) for i, c in enumerate(("#cdb096", "#bd9c86", "#d8bfa4"))]
    loft(G, [oval(x, y, z + h * s, r * s, r * 0.82 * s, 44) for r, h in ((8.6, -1.5), (9.5, -0.9), (9.7, -0.3), (9.2, 0.25), (7.0, 0.62), (3.6, 0.85), (0.1, 0.92))], grass)
    loft(G, [oval(x, y, z + h * s, r * s, r * 0.82 * s, 40) for r, h in ((8.9, -0.9), (8.4, -2.4), (6.4, -4.6), (4.2, -7.0), (2.1, -9.6), (0.5, -11.4), (0.05, -11.7))], rk[0])
    for k in range(9):
        a = 2 * math.pi * k / 9 + rng.uniform(-0.2, 0.2)
        r = rng.uniform(1.7, 2.6)
        ball(G, (x + 6.5 * s * math.cos(a), y + 5.3 * s * math.sin(a), z + (-2.7 - (k % 3) * 0.7) * s), r * s, r * s, r * 1.25 * s, rk[k % 3], 24, 14)
    for k in range(5):
        a = 2 * math.pi * k / 5 + 0.4
        ball(G, (x + 3.3 * s * math.cos(a), y + 2.7 * s * math.sin(a), z - 6.0 * s), 1.8 * s, 1.7 * s, 2.7 * s, rk[(k + 1) % 3], 24, 14)
    cols = ("#74c065", "#f6a8c0", "#86cc72", "#ffd07a")
    for k, (dx, dy, q) in enumerate(((-5.2, 1.0, 1.0), (4.8, 1.8, 1.15), (6.6, -1.2, 0.85), (-2.6, -2.6, 1.2))):
        round_tree(G, x + dx * s, y + dy * s, z + 0.45 * s, q * s, cols[(k + kind) % 4])
    if kind % 3 != 2:
        dome_house(G, x + 0.4 * s, y - 0.4 * s, z + 0.7 * s, 1.15 * s, ("#f0785e", "#5fb0d8")[kind % 2])
    G.build(shadows=False)


# ------------------------------------------------------------------ 대회장 부품
def runway(name):
    """풀밭 활주로: 굵은 깎은 무늬, 흰 출발선(y 2), 양옆 흰 줄. 모두 한 장 재질 안의 색."""
    n = Nodes(name, 0.95, 0.06)
    base = n.blotch("#7abb58", "#6eb052", 0.05)
    ax = n.math("ABSOLUTE", n.x)
    on = n.math("MULTIPLY", n.math("MULTIPLY", ramp01(n, ax, 11.75, 11.65), ramp01(n, n.y, -76.0, -75.8)), ramp01(n, n.y, 76.0, 75.8))
    w = n.math("FLOORED_MODULO", n.math("SUBTRACT", n.y, 2.0), 14.0)
    band = n.math("MULTIPLY", ramp01(n, w, 0.0, 0.2), ramp01(n, w, 7.2, 7.0))
    col = n.mix(on, base, n.mix(band, "#82c25e", "#93cf6c"))
    white = "#fffdf4"
    side = n.math("MULTIPLY", n.math("MULTIPLY", ramp01(n, ax, 11.12, 11.2), ramp01(n, ax, 11.88, 11.8)), n.math("MULTIPLY", ramp01(n, n.y, -76.4, -76.2), ramp01(n, n.y, 76.4, 76.2)))
    line = n.math("MULTIPLY", n.math("MULTIPLY", ramp01(n, n.y, 1.32, 1.4), ramp01(n, n.y, 2.68, 2.6)), ramp01(n, ax, 11.88, 11.8))
    return n.done(n.mix(line, n.mix(side, col, white), white))


def flag(x, y, h, col, col2, side, ph, L=3.4):
    """굵은 장대 + 두께 있는 물결 깃발 (48프레임에 두 번 흔들림). side: 깃발이 뻗는 x 방향."""
    B = SB("ud_pole")
    capsule(B, (x, y, -0.3), (x, y, h), 0.15, M("ud_pole", "#fff4e0", 0.6), 18)
    ball(B, (x, y, h + 0.2), 0.34, 0.34, 0.34, M("ud_gold", "#ffc84a", 0.45, spec=0.35), 22, 13)
    B.build()
    F = SB("ud_flag")
    rings = []
    for i in range(19):
        t = i / 18
        w = 1.05 * (1 - t) ** 0.8 + 0.1
        cy = 0.34 * math.sin(2 * math.pi * 0.9 * t + ph) * t ** 0.7
        rings.append([(side * (0.1 + L * t), cy + 0.05 * math.sin(2 * math.pi * q / 16), h - 1.25 + w * math.cos(2 * math.pi * q / 16)) for q in range(16)])
    k = 6
    loft(F, rings[:k + 1], M("ud_fl_" + col2[1:], col2, 0.85, spec=0.06), True, True)
    loft(F, rings[k:], M("ud_fl_" + col[1:], col, 0.85, spec=0.06), True, True)
    for o in F.build():
        o.location = (x, y, 0)
        drive(o, "rotation_euler", "%.4f*sin(frame*2*pi*2/48+%.3f)" % (0.2, ph), 2)


def peg(B, x, y, z, s, c, c2):
    """단순한 동글 관중 (얼굴 없음)."""
    loft(B, [oval(x, y, z + h * s, r * s, r * s, 22) for r, h in ((0.5, -0.1), (0.6, 0.25), (0.56, 0.8), (0.36, 1.3), (0.1, 1.44))], M("ud_pb_" + c[1:], c, 0.9, spec=0.05))
    ball(B, (x, y, z + 1.72 * s), 0.5 * s, 0.5 * s, 0.5 * s, M("ud_ph_" + c2[1:], c2, 0.9, spec=0.05), 22, 13)


CROWD = (("#f08a72", "#ffd2bc"), ("#6cb4dc", "#e4c4a8"), ("#f7c55c", "#ffdcc0"), ("#8ccb80", "#d8b090"), ("#c79ae0", "#ffd6c4"), ("#f59ab8", "#eac8ac"))


def stand(cx, cy, yaw, W, rng, awn):
    """층층 관중석: +y 쪽(yaw 0)이 앞. 폭 W, 깊이 8. 줄무늬 차양과 통통 뛰는 동글 관중."""
    wood, cream = M("ud_st_wood", "#d9a066", 0.75), M("ud_st_cream", "#fff1d8", 0.75)
    obs = []
    for k in range(3):
        obs.append(rbox("ud_st%d" % k, (0, -1.3 - 2.3 * k, 0.55 + 0.6 * k), (W, 2.36, 1.1 + 1.2 * k), (cream, wood)[k % 2], bevel=0.1))
    obs.append(rbox("ud_stf", (0, 0.16, 0.95), (W + 0.5, 0.4, 1.9), M("ud_st_f" + awn[1:], awn, 0.75), bevel=0.14))
    obs.append(rbox("ud_stb", (0, -8.3, 3.0), (W + 0.5, 0.5, 6.4), wood, bevel=0.12))
    G = SB("ud_st_awn")
    for s in (-1, 1):
        for q in (0.0, -8.0):
            capsule(G, (s * (W / 2 - 0.1), q - 0.15, 0.0), (s * (W / 2 - 0.1), q - 0.15, 7.7 if q == 0 else 8.7), 0.2, cream, 18)
    n = max(5, int(round(W / 2.1)) | 1)
    w = (W + 1.6) / n
    for i in range(n):                                             # 차양: 둥근 줄기마다 한 색, 앞 끝은 동그랗게 늘어짐
        x0 = -(W + 1.6) / 2 + (i + 0.5) * w
        m = M("ud_aw_" + awn[1:], awn, 0.9, spec=0.05) if i % 2 == 0 else M("ud_aw_w", "#fffaf0", 0.9, spec=0.05)
        rings = []
        for q, z in ((-9.2, 8.9), (-6.0, 8.75), (-2.5, 8.3), (0.3, 7.7), (1.1, 7.35), (1.35, 6.75), (1.36, 6.5)):
            hw = w * 0.5 * (0.62 if z == 6.5 else 1.0)
            rings.append([(x0 + hw * math.cos(2 * math.pi * j / 20), q + 0.1 * math.sin(2 * math.pi * j / 20) * (1 if z < 7.5 else 0), z + (0.16 if z >= 7.5 else 0.0) * math.sin(2 * math.pi * j / 20)) for j in range(20)])
        loft(G, rings, m)
    obs += G.build()
    P = [SB("ud_crowd%d" % i) for i in range(4)]
    k = 0
    for r in range(3):
        nn = int((W - 1.4) / 1.62)
        for i in range(nn):
            if rng.random() < 0.1:
                continue
            k += 1
            c, c2 = CROWD[rng.randint(0, 5)]
            peg(P[rng.randint(0, 3)], -(nn - 1) * 0.81 + i * 1.62 + rng.uniform(-0.12, 0.12), -1.35 - 2.3 * r, 1.1 + 1.2 * r, rng.uniform(0.92, 1.12), c, c2)
    root = S._link(bpy.data.objects.new("ud_stand", None))
    root.location, root.rotation_euler = (cx, cy, 0), (0, 0, math.radians(yaw))
    for i, B in enumerate(P):
        for o in B.build():
            drive(o, "location", "0.24*abs(sin(frame*2*pi*%d/48+%.2f))" % (1 + i % 2, 0.8 * i), 2)
            obs.append(o)
    for o in obs:
        o.parent = root
