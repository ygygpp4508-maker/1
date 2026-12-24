# -*- coding: utf-8 -*-
"""34편 "세상에서 제일 약한 자물쇠" 세트B(자물쇠 문 앞) 공용 부품 + 룩 (engine_ext, 2026-12).
전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음). 완전 오리지널, 글씨·로고 없음.
render/ 에 복사해서 setlib/wl_door 가 import 한다. import 되면 LOOKS 에 룩을 등록한다 (33편 sv_kita 부품 재사용).

룩: wl_door_night(달빛과 등불) wl_door_day wl_door_snow(눈 쌓인 밤). 뒤에 +ajar(한 뼘 열림) / +open(안쪽으로 활짝)
반짝임 방지: 바닥 무늬는 재질 안의 색만, 부품은 0.04 이상 띄우거나 파묻음. 반투명 재질·가는 선 없음.
"""
import math
import random

import bmesh
import bpy
from mathutils import Vector

import gp_kitc as K
import sets as S
import sv_kita as A

M, glow, ball, cyl, loft, oval, rbox = K.M, K.glow, K.ball, K.cyl, K.loft, K.oval, K.rbox
SB, Nodes, capsule, ss, Shape, rope, stone, place = K.SB, K.Nodes, K.capsule, K.ss, A.Shape, A.rope, A.stone, A.place
ramp01, snow_mat, drift = A.ramp01, A.snow_mat, A.drift
_DOF = ((18.0, 0.0), (10.0, 2.5), (5.5, 5.0))
TAU = 2 * math.pi

S.LOOKS["wl_door_night"] = dict(
    exposure=0.24, sat=1.1, contrast=0.06, lift=(0.0, 0.003, 0.012),
    bloom=0.42, bloom_threshold=0.88, bloom_size=0.6,
    haze=dict(color="#4a4e9c", start=45.0, scale=190.0, max=0.74), dof=_DOF,
    sun=dict(energy=1.7, elev=46.0, az=-38.0, color="#d2dcff", angle=3.0),
    ambient=dict(color="#6c74c0", strength=0.62), wl="night", night=True, no_stars=True,
    sky=[(0.0, "#6a5aa8"), (0.1, "#4a4694"), (0.35, "#2a2e70"), (1.0, "#161b4c")],
    clouds=[(0.5, "#34387c"), (0.75, "#50509a")])
S.LOOKS["wl_door_day"] = dict(
    exposure=0.12, sat=1.1, contrast=0.05, lift=(0.003, 0.002, 0.0),
    bloom=0.22, bloom_threshold=0.95, bloom_size=0.5,
    haze=dict(color="#d8ecf4", start=70.0, scale=280.0, max=0.7), dof=_DOF,
    sun=dict(energy=3.0, elev=48.0, az=-36.0, color="#fff0d2", angle=2.0),
    ambient=dict(color="#cfdcf0", strength=0.8), wl="day",
    sky=[(0.0, "#e4f5fa"), (0.08, "#b6e2f8"), (0.3, "#66b8f2"), (0.85, "#3486e0")],
    clouds=[(0.5, "#e2eef6"), (0.75, "#ffffff")])
S.LOOKS["wl_door_snow"] = dict(
    exposure=0.18, sat=1.08, contrast=0.05, lift=(0.002, 0.002, 0.012),
    bloom=0.4, bloom_threshold=0.9, bloom_size=0.6,
    haze=dict(color="#7078b8", start=36.0, scale=150.0, max=0.78), dof=_DOF,
    sun=dict(energy=1.35, elev=48.0, az=-38.0, color="#ccd8ff", angle=5.0),
    ambient=dict(color="#949acc", strength=0.66), wl="snow", night=True, no_stars=True,
    sky=[(0.0, "#8c80b8"), (0.1, "#666cb0"), (0.36, "#404e94"), (1.0, "#26326c")],
    clouds=[(0.5, "#4e5a9c"), (0.8, "#6c76b2")])

HW, Z0, ZS = 2.2, 0.4, 5.6                                        # 문 구멍 반폭, 문턱 높이, 아치 시작 높이 (꼭대기 7.8)
HINGE, DY = (2.2, -3.0), -3.0
LOCK = (-1.25, 4.5)                                                # 자물쇠 고리 자리 (x, z), 닫힘 상태


def P(name, color, rough=0.88, spec=0.1):
    return M("wl_" + name, color, rough, spec=spec)


def arch(r, z0, zs, n=28):
    """위가 둥근 문 모양 (x, z), 반시계."""
    return [(-r, z0), (r, z0)] + [(r * math.cos(math.pi * k / n), zs + r * math.sin(math.pi * k / n)) for k in range(n + 1)]


def link(sh, name, loc=(0, 0, 0), yaw=0.0):
    ob = S._link(bpy.data.objects.new(name, sh.done(name)))
    ob.location, ob.rotation_euler = loc, (0, 0, yaw)
    return ob


# ------------------------------------------------------------------ 자물쇠와 문
def lock(name, s=1.0, opened=False):
    """통통한 하트에 가까운 둥근 놋쇠 자물쇠. 원점 = 고리 꼭대기 안쪽 (매달리는 점), 앞 +y."""
    B = SB(name)
    br, hi, sh = M("wl_brass", "#d9a441", 0.42, spec=0.4), M("wl_brass_hi", "#f3cf7a", 0.3, spec=0.5), M("wl_shackle", "#8c6a3a", 0.5, spec=0.3)
    zc = -1.02
    ball(B, (0, 0.17 * s, (zc - 0.03) * s), 0.31 * s, 0.17 * s, 0.3 * s, hi, 32, 18)
    dk = M("wl_keyhole", "#4a3322", 0.8, spec=0.05)
    ball(B, (0, 0.29 * s, (zc + 0.02) * s), 0.085 * s, 0.07 * s, 0.085 * s, dk, 20, 12)
    capsule(B, (0, 0.33 * s, (zc - 0.01) * s), (0, 0.3 * s, (zc - 0.17) * s), 0.05 * s, dk, 14)
    pts = [(-0.27, zc + 0.2), (-0.27, -0.27)] + [(-0.27 * math.cos(math.pi * k / 12), -0.27 + 0.27 * math.sin(math.pi * k / 12)) for k in range(1, 12)] + [(0.27, -0.27), (0.27, zc + (0.62 if opened else 0.2))]
    if opened:                                                      # 고리가 왼 다리를 축으로 옆으로 돌아 풀림
        a = math.radians(62)
        pts = [(x, 0.0, z + 0.14) for x, z in pts]
        pts = [(-0.27 + (x + 0.27) * math.cos(a), (x + 0.27) * math.sin(a), z) for x, _, z in pts]
    else:
        pts = [(x, 0.0, z) for x, z in pts]
    rope(B, [(x * s, y * s, z * s) for x, y, z in pts], 0.088 * s, sh, 14)
    sh2 = Shape()                                                   # 통통하게 부푼 하트 몸통 (이음매 없는 한 덩어리)
    bm = bmesh.new()
    na, nb, rows = 64, 9, []
    for i in range(-nb, nb + 1):
        f = math.pi / 2 * i / nb
        c, y = max(0.0, math.cos(f)) ** 0.8, 0.29 * math.sin(f)
        if abs(i) == nb:
            rows.append([bm.verts.new((0, y * s, zc * s))])
            continue
        row = []
        for k in range(na):
            t = math.pi - abs(math.pi - TAU * k / na)               # 0 = 위, pi = 아래
            r = 0.63 - 0.13 * math.exp(-(t / 0.42) ** 2) + 0.05 * math.exp(-((t - 0.75) / 0.5) ** 2) + 0.05 * math.exp(-((t - math.pi) / 0.5) ** 2) - 0.03 * math.exp(-((t - 2.3) / 0.4) ** 2)
            q = TAU * k / na
            row.append(bm.verts.new((r * c * math.sin(q) * s, y * s, (zc + r * c * math.cos(q)) * s)))
        rows.append(row)
    for a0, b0 in zip(rows, rows[1:]):
        for k in range(na):
            j = (k + 1) % na
            bm.faces.new((a0[0], b0[k], b0[j]) if len(a0) == 1 else (a0[k], a0[j], b0[0]) if len(b0) == 1 else (a0[k], a0[j], b0[j], b0[k]))
    sh2._add(bm, br)
    ob = link(sh2, name + "_body")
    for p in ob.data.polygons:
        p.use_smooth = True
    return B.build() + [ob]


def door(state):
    """두꺼운 참나무 문짝 (경첩 x +2.2). state: closed / ajar / open (안쪽 -y 로 열림)."""
    ang = {"closed": 0.0, "ajar": 24.0, "open": 104.0}[state]
    r = HW - 0.06
    sh = Shape()
    n = 5
    wood = [P("oak%d" % i, c, 0.8, 0.12) for i, c in enumerate(("#8a5a34", "#7d502d", "#8f5e38"))]
    top = lambda x: ZS + math.sqrt(max(0.0, r * r - x * x))                               # noqa: E731
    for i in range(n):
        a, b = -r + 2 * r * i / n + 0.025, -r + 2 * r * (i + 1) / n - 0.025
        q = [(a, Z0 + 0.06), (b, Z0 + 0.06)] + [(b + (a - b) * k / 8, top(b + (a - b) * k / 8)) for k in range(9)]
        sh.prism([(x - HINGE[0], z) for x, z in q], -0.2 - 0.02 * (i % 2), 0.2 + 0.03 * (i % 2), wood[(0, 1, 2, 1, 0)[i]], 0.05)
    core = [(x - HINGE[0], z) for x, z in arch(r - 0.08, Z0 + 0.12, ZS)]
    sh.prism(core, -0.1, 0.1, P("oakin", "#5c3a22", 0.9), 0.0)
    iron = M("wl_iron", "#4c4f5e", 0.55, spec=0.3)
    bolts = []
    for z in (1.75, 5.55):                                          # 굵은 무쇠 띠 두 줄 (끝이 둥근 화살촉)
        q = [(0.02, z - 0.23), (0.02, z + 0.23), (-3.5, z + 0.23), (-3.78, z + 0.36), (-4.05, z), (-3.78, z - 0.36), (-3.5, z - 0.23)]
        for y0, y1 in ((0.14, 0.33), (-0.33, -0.14)):
            sh.prism(q[::-1], y0, y1, iron, 0.05)
        for x in (-0.55, -1.75, -2.95):
            for y in (0.33, -0.33):
                bolts.append((x, y, z))
    lx = LOCK[0] - HINGE[0]
    sh.prism([(lx + 0.42 * math.cos(TAU * k / 28), LOCK[1] + 0.16 + 0.42 * math.sin(TAU * k / 28)) for k in range(28)], 0.12, 0.34, iron, 0.06)     # 둥근 걸쇠판
    ob = link(sh, "wl_door", (HINGE[0], HINGE[1], 0.0), math.radians(ang))
    B = SB("wl_staple")                                             # 자물쇠가 걸린 굵은 고리
    c = (LOCK[1] + 0.14)
    capsule(B, (lx, 0.2, c), (lx, 0.62, c), 0.1, iron, 18)
    ball(B, (lx, 0.64, c), 0.16, 0.09, 0.16, iron, 20, 12)
    for q in bolts:
        ball(B, q, 0.13, 0.1, 0.13, iron, 22, 13)
    obs = B.build()
    lk = lock("wl_lock", 1.0, state != "closed")
    for o in obs + lk:
        o.parent = ob
    for o in lk:
        o.location = (lx, 0.46, LOCK[1] + 0.05)
        o.rotation_euler = (0, 0.0 if state == "closed" else 0.12, 0)
    return ob


def gable_roof(sh, w, z0, h, y0, y1, cols, n=5, t=0.34, snow=False):
    """앞이 삼각인 널지붕 (반폭 w, 처마 z0, 용마루 z0+h): 층층이 겹친 널. snow 면 도톰한 눈 이불. (sv_kita 판에서 층 앞면 간격만 넓힘)"""
    ln = math.hypot(w, h)
    nx, nz = h / ln, w / ln
    at = lambda u, d: (w * (1 - u) + nx * d, z0 + h * u + nz * d)                              # noqa: E731
    for s in (-1, 1):
        e = 0.045 * (s > 0)
        for i in range(n):
            a, b = i / n, (i + 1.0) / n
            q = [at(a, 0.16), at(b + (0.05 if i < n - 1 else 0.0), 0.0), at(b + (0.05 if i < n - 1 else 0.0), t), at(a, t + 0.18)]
            sh.prism([(s * x, z) for x, z in (q if s > 0 else q[::-1])], y0 + e + 0.09 * (i % 2), y1 - e - 0.09 * (i % 2), A.P("shin%s%d" % (cols[0].strip("#"), i % 2), cols[i % 2], 0.85), 0.05)
        if snow:
            q = [at(-0.05, t - 0.05), at(1.0, t - 0.05), at(1.03, t + 0.75), at(0.5, t + 0.72), at(-0.02, t + 0.55), at(-0.07, t + 0.25)]
            sh.prism([(s * x, z) for x, z in (q if s > 0 else q[::-1])], y0 - 0.12 + e, y1 + 0.14 - e, snow_mat(), 0.2)
    rt = z0 + h + t                                                                            # 용마루 덮개
    top = [(math.cos(a), 0.75 * math.sin(a)) for a in (math.pi * i / 12 for i in range(13))] + [(-0.35, -0.55), (0.35, -0.55)]
    k, dz, m = (1.0, 0.22, snow_mat()) if snow else (0.5, 0.0, A.P("shin%s1" % cols[0].strip("#"), cols[1], 0.85))
    sh.prism([(x * k, rt + dz + z * k) for x, z in top], y0 - 0.2, y1 + 0.2, m, 0.14 if snow else 0.06)


# ------------------------------------------------------------------ 꾸밈
def ivy(name, paths, rng, snow=False, day=False):
    """굵은 덩굴 줄기 + 통통한 잎 (벽 앞면에서 띄움). paths: [(점들 (x, z)), ...], 벽 앞 y -2.45."""
    B = SB(name)
    st = P("vine", "#6a5038", 0.9)
    lm = [P("ivy%d" % i, c, 0.85, 0.12) for i, c in enumerate(("#4f9a56", "#5dac60", "#438a4e"))]
    for pts in paths:
        q = [Vector((x, -2.36, z)) for x, z in pts]
        fine = []
        for a, b in zip(q, q[1:]):
            m = max(2, int((b - a).length / 0.35))
            fine += [a.lerp(b, k / m) for k in range(m)]
        fine.append(q[-1])
        rope(B, [tuple(p) for p in fine], 0.09, st, 10)
        for i, p in enumerate(fine):
            for k in range(2):
                s = rng.uniform(0.27, 0.4)
                x, z = p.x + rng.uniform(-0.42, 0.42), p.z + rng.uniform(-0.25, 0.25)
                y = -2.2 + 0.13 * ((i * 2 + k) % 4) + rng.uniform(0, 0.03)
                m = lm[rng.randint(0, 2)]
                t = rng.uniform(-0.5, 0.5)
                for u in (-1, 1):                                   # 하트 모양 잎: 도톰한 두 쪽 + 뾰족한 아래
                    ball(B, (x + u * 0.36 * s * math.cos(t), y, z + 0.18 * s + u * 0.36 * s * math.sin(t)), 0.56 * s, 0.17 * s, 0.6 * s, m, 16, 10)
                ball(B, (x + 0.35 * s * math.sin(t), y, z - 0.4 * s * math.cos(t)), 0.44 * s, 0.15 * s, 0.62 * s, m, 16, 10)
                if snow and (i + k) % 4 == 0:
                    ball(B, (x, y + 0.02, z + 0.62 * s), 0.8 * s, 0.24 * s, 0.24 * s, snow_mat(), 16, 10)
    B.build()


def pot(x, y, s, col, rng, snow=False):
    """토분과 동글 꽃. 눈 룩이면 도톰한 눈 모자."""
    B = SB("wl_pot")
    t = P("terra%d" % (x > 0), ("#c87850", "#bc6e4a")[x > 0], 0.85)
    loft(B, [oval(x, y, h * s, r * s, r * s, 32) for r, h in ((0.5, 0.0), (0.56, 0.05), (0.74, 0.92), (0.74, 0.96))], t)
    loft(B, [oval(x, y, h * s, r * s, r * s, 32) for r, h in ((0.72, 0.86), (0.86, 0.9), (0.86, 1.16), (0.78, 1.2), (0.66, 1.18))], t)
    if snow:
        drift(B, x, y, 1.1 * s, 0.84 * s, 0.84 * s, 0.62 * s)
        lf = P("potleaf", "#4f8f5c", 0.9)
        for k in range(5):
            a = TAU * k / 5 + 0.4
            ball(B, (x + 0.72 * s * math.cos(a), y + 0.72 * s * math.sin(a), 1.3 * s), 0.26 * s, 0.26 * s, 0.17 * s, lf, 18, 11)
    else:
        lf = [P("potleaf%d" % i, c, 0.9) for i, c in enumerate(("#58a45c", "#6cb868"))]
        for k in range(7):
            a = TAU * k / 7
            ball(B, (x + 0.52 * s * math.cos(a), y + 0.52 * s * math.sin(a), (1.35 + 0.12 * (k % 2)) * s), 0.38 * s, 0.38 * s, 0.34 * s, lf[k % 2], 20, 12)
        ball(B, (x, y, 1.6 * s), 0.55 * s, 0.55 * s, 0.46 * s, lf[0], 22, 13)
        pm, ym = P("petal_" + col[1:], col, 0.8), P("pollen", "#ffd25c", 0.8)
        for dx, dy, h, r in ((-0.42, 0.42, 1.88, 0.27), (0.4, 0.46, 1.8, 0.29), (0.02, 0.5, 2.2, 0.31), (-0.6, 0.0, 2.1, 0.24), (0.62, 0.05, 2.14, 0.25)):
            c = (x + dx * s, y + dy * s, h * s)
            for j in range(5):
                a = TAU * j / 5 + 0.3
                ball(B, (c[0] + r * 0.72 * s * math.cos(a), c[1], c[2] + r * 0.72 * s * math.sin(a)), r * 0.52 * s, r * 0.34 * s, r * 0.52 * s, pm, 16, 10)
            ball(B, (c[0], c[1] + 0.1 * s, c[2]), r * 0.4 * s, r * 0.3 * s, r * 0.4 * s, ym, 16, 10)
    B.build()


def lantern(x, lit, snow=False):
    """벽에서 나온 굵은 무쇠 팔 + 매단 등불 (문 양옆)."""
    B, G = SB("wl_lan"), SB("wl_lanl")
    iron = M("wl_iron", "#4c4f5e", 0.55, spec=0.3)
    y, z, r = -1.55, 5.7, 0.52
    ball(B, (x, -2.5, 7.0), 0.3, 0.2, 0.42, iron, 22, 13)
    rope(B, [(x, -2.5, 6.9), (x, -2.2, 7.25), (x, -1.85, 7.35), (x, y, 7.2), (x, y, 6.85)], 0.1, iron, 14)
    loft(B, [oval(x, y, z + q * r, k * r, k * r, 28) for q, k in ((0.9, 0.78), (0.95, 1.24), (1.12, 1.2), (1.55, 0.66), (1.9, 0.26), (2.3, 0.16))], iron)
    loft(B, [oval(x, y, z + q * r, k * r, k * r, 28) for q, k in ((-1.26, 0.66), (-1.2, 1.0), (-0.95, 1.0), (-0.9, 0.7))], iron)
    loft(G, [oval(x, y, z + q * r, k * r, k * r, 28) for q, k in ((-1.0, 0.62), (-0.7, 0.86), (0.0, 0.94), (0.7, 0.86), (1.0, 0.62))], glow("#ffbe6c", 1.2) if lit else P("lanoff", "#f8ecd0", 0.5, 0.25))
    if snow:
        ball(B, (x, y, z + 1.42 * r), 1.0 * r, 1.0 * r, 0.42 * r, snow_mat(), 26, 14)
    B.build(shadows=False)
    G.build(shadows=False)
    if lit:
        L = A.lamp((x * 0.94, y + 0.75, z - 0.1), "#ffbe78", 150.0, 0.7)
        L.data.specular_factor = 0.3


def cottage(x, y, z, s, yaw, wall, roof, lit, snow, rng):
    """앞쪽 마을의 작은 집 (앞 -y 를 봄). 창문 셋, 굴뚝."""
    sh = Shape()
    wm, rm = P("cw_" + wall[1:], wall, 0.92), roof
    W, D, H = 3.6, 3.0, 4.6
    sh.prism([(-W, -3.0), (W, -3.0), (W, H), (0, H + 3.4), (-W, H)], -D, D, wm, 0.1)
    gable_roof(sh, W + 0.8, H - 0.75, 4.2, -D - 0.7, D + 0.7, rm, 4, snow=snow)
    sh.prism([(1.4, H + 0.8), (2.5, H + 0.8), (2.5, H + 4.4), (1.4, H + 4.4)], 0.2, 1.4, P("chim", "#a08c94", 0.92), 0.1)
    fr = P("cfr", "#6e4e3c", 0.85)
    wg = glow("#ffcf7e", 1.35) if lit else P("cglass", "#8fb8d4", 0.4, 0.3)
    for cx, cz, w, h in ((-1.8, 2.2, 0.75, 0.85), (1.8, 2.2, 0.75, 0.85), (0.0, 5.3, 0.6, 0.7)):
        b = lambda e: [(cx - w - e, cz - h - e), (cx + w + e, cz - h - e), (cx + w + e, cz + h + e), (cx - w - e, cz + h + e)]     # noqa: E731
        sh.prism(b(0.22), -D - 0.16, -D + 0.1, fr, 0.06)
        sh.prism(b(0.0), -D - 0.26, -D + 0.1, wg, 0.04)
        sh.prism([(cx - 0.09, cz - h - 0.05), (cx + 0.09, cz - h - 0.05), (cx + 0.09, cz + h + 0.05), (cx - 0.09, cz + h + 0.05)], -D - 0.34, -D + 0.1, fr, 0.03)
    ob = link(sh, "wl_cot", (x, y, z), yaw)
    ob.scale = (s, s, s)


def spot(at, to, deg, power, col, soft=0.6, blend=0.7):
    ld = bpy.data.lights.new("wl_beam", "SPOT")
    ld.energy, ld.color, ld.spot_size, ld.spot_blend, ld.shadow_soft_size = power, S.hexcol(col)[:3], math.radians(deg), blend, soft
    ld.specular_factor = 0.2
    ob = S._link(bpy.data.objects.new("wl_beam", ld))
    ob.location = at
    ob.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    return ob
