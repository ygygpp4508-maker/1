# -*- coding: utf-8 -*-
"""lv_swamp: 32편 보랏빛 안개 늪 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 가운데 둥근 마른 땅: z 0, 무대 [-9..9, -8..16] 비움. 바깥은 어두운 물 (z -0.75) 로 완만하게 잠김.
- 굵은 뿌리 나무: 가까운 것 (12.6,-11) (-12.8,-9). 큰 버섯, 연잎, 부들. 뒤쪽 (0,-16) 은 트인 물.
- 반딧불 16개 (굵은 구슬, 48 반복).
룩: lv_swamp_day
"""
import math
import random

import lv_kitb as W
import sets as S

K, M = W.K, W.M
WATER = -0.75


def edge(x, y):
    return ((abs(x) / 13.2) ** 4 + (abs(y - 8.0) / 21.5) ** 4) ** 0.25


def ground_z(x, y):
    r = edge(x, y) + 0.03 * math.sin(3 * math.atan2(y - 8.0, x) + 0.7)
    return -2.2 * W.ss((r - 0.86) / 0.34)


def ground():
    n = K.Nodes("lv_sw_g", 0.95, 0.08)
    col = n.blotch("#76748c", "#86808e", 0.1)
    moss = n.blotch("#5f8a76", "#6f9878", 0.12)
    dx, dy = n.math("DIVIDE", n.x, 8.2), n.math("DIVIDE", n.math("SUBTRACT", n.y, 6.0), 14.0)
    r = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", dx, dx), n.math("MULTIPLY", dy, dy)))
    r = n.math("ADD", r, n.math("MULTIPLY", n.math("SINE", n.math("ADD", n.math("MULTIPLY", n.x, 0.8), n.math("MULTIPLY", n.y, 0.55))), 0.05))
    col = n.mix(W.ramp01(n, r, 0.82, 1.05), col, moss)
    col = n.mix(W.ramp01(n, n.z, -0.25, -0.62), col, "#4a4a6c")                                              # 젖은 가장자리
    W.grid_mesh("lv_sw_ground", W.steps((-18, 18, 0.75)), W.steps((-18, 34, 0.8)), ground_z, n.done(col))
    n = K.Nodes("lv_sw_w", 0.45, 0.3)
    S.plane("lv_sw_water", -400.0, -400.0, 400.0, 400.0, WATER, n.done(n.blotch("#4a4c86", "#565698", 0.06)))


def tree(name, x, y, s, rng, m, leaf, lean=0.0, canopy=True):
    """굵은 뿌리로 선 늪 나무: 휘어진 줄기, 물로 뻗은 뿌리 여섯, 둥근 잎 덩이와 늘어진 이끼."""
    G = W.Geo()
    a0 = rng.uniform(0, 6.28)
    top = (lean * 3.0, 0.4, 13.0)
    trunk = [(0, 0, 2.4), (lean * 0.4, 0.2, 5.0), (lean * 1.6, -0.2, 8.0), (lean * 2.2, 0.2, 10.6), top]
    W.tube(G, smooth(trunk), lambda t: 1.35 - 0.62 * t, m, 22)
    for k in range(6):
        a = a0 + 2 * math.pi * k / 6 + rng.uniform(-0.2, 0.2)
        c, v, R = math.cos(a), math.sin(a), rng.uniform(3.4, 4.6)
        W.tube(G, smooth([(0.2 * c, 0.2 * v, 3.9), (0.9 * c, 0.9 * v, 2.9), (0.52 * R * c, 0.52 * R * v, 1.6), (0.84 * R * c, 0.84 * R * v, 0.1), (R * c, R * v, -2.0)]),
               lambda t: 0.72 - 0.34 * t, m, 16)
    if canopy:
        for k in range(4):
            a = a0 + 0.5 + 2 * math.pi * k / 4
            c, v = math.cos(a), math.sin(a)
            e = (top[0] * 0.8 + 4.6 * c, 3.8 * v, 13.2 + 0.7 * (k % 2))
            W.tube(G, smooth([(lean * 2.2, 0.2, 10.4), (top[0] * 0.8 + 2.2 * c, 1.8 * v, 12.0), e]), lambda t: 0.6 - 0.25 * t, m, 14)
            r = rng.uniform(2.7, 3.3)
            W.orb(G, (e[0], e[1], e[2] + 0.9), r, r, r * 0.72, leaf[k % 2], 30, 16)
            for dx in (-0.45, 0.4):
                h = rng.uniform(1.6, 2.8)
                W.tube(G, [(e[0] + dx * r, e[1] + 0.3, e[2] + 0.4), (e[0] + dx * r, e[1] + 0.3, e[2] - 0.6), (e[0] + dx * r + 0.1, e[1] + 0.3, e[2] - 0.6 - h)], lambda t: 0.42 - 0.24 * t * t, leaf[(k + 1) % 2], 14)
        W.orb(G, (top[0], top[1], 15.2), 3.4, 3.2, 2.4, leaf[0], 32, 16)
    return W.put(G.mesh(name), x, y, WATER, 0.0, s)


def smooth(P, sub=5):
    """점들을 부드럽게 잇는 곡선 (Catmull-Rom)."""
    Q, out = [P[0]] + list(P) + [P[-1]], []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for k in range(sub):
            t = k / sub
            out.append(tuple(0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in range(3)))
    return out + [tuple(P[-1])]


def shroom(G, x, y, z, s, cap, lean=0.0):
    """큰 버섯: 통통한 대, 넓은 갓, 갓 밑은 은은하게 빛남, 갓 위 굵은 점."""
    st, gl, sp = M("lv_sh_stem", "#e8dcf0", 0.85, spec=0.1), W.glow("#ffc890", 0.95), M("lv_sh_spot", "#ffe6c8", 0.85, spec=0.1)
    cm = M("lv_sh_" + cap[1:], cap, 0.7, spec=0.2)
    q = lambda pr: [K.oval(x + lean * h * 0.25 * s, y, z + h * s, r * s, r * s, 40) for r, h in pr]                       # noqa: E731
    K.loft(G, q(((0.62, -0.4), (0.56, 0.2), (0.4, 1.2), (0.38, 2.2), (0.46, 2.95))), st)
    K.loft(G, q(((0.42, 2.72), (1.3, 2.7), (1.74, 2.62), (1.76, 2.66))), gl, True, False)
    K.loft(G, q(((1.76, 2.62), (1.95, 2.6), (2.0, 2.78), (1.84, 3.2), (1.4, 3.7), (0.8, 4.05), (0.02, 4.18))), cm, False, True)
    for a, r, h, e in ((0.9, 1.36, 3.6, 0.32), (2.2, 1.5, 3.42, 0.26), (3.6, 1.2, 3.74, 0.3), (5.2, 1.45, 3.5, 0.3), (1.6, 0.55, 4.02, 0.3)):
        K.ball(G, (x + lean * h * 0.25 * s + r * s * math.cos(a), y + r * s * math.sin(a), z + h * s), e * s, e * s, e * 0.62 * s, sp, 22, 12)


def pads(rng):
    """연잎과 꽃 (물 위, 도톰함)."""
    import bpy
    g = [M("lv_pad%d" % i, c, 0.75, spec=0.15) for i, c in enumerate(("#5c9a7c", "#6cab86", "#4f8a78"))]
    G = K.SB("lv_padf")
    pet, mid = M("lv_petal", "#f2b8dc", 0.8, spec=0.1), M("lv_petal_m", "#ffd878", 0.8, spec=0.1)
    for i, (x, y, r) in enumerate(((3.5, -17.5, 1.7), (-2.8, -19.0, 1.4), (0.6, -21.5, 1.9), (7.2, -20.0, 1.3), (-7.0, -17.4, 1.7), (16.2, 2.0, 1.6), (-16.0, 4.0, 1.8), (17.4, 8.0, 1.3),
                                    (-17.2, 11.0, 1.4), (-4.4, -24.5, 1.5), (5.0, -26.0, 1.6), (16.4, 15.0, 1.7), (-16.4, 18.0, 1.5), (3.0, 33.5, 1.7), (-5.0, 34.5, 1.5))):
        a0 = rng.uniform(0, 6.28)
        d = W.Shape()
        d.prism([(0.0, 0.0)] + [(r * math.cos(a0 + 0.24 + (6.283 - 0.48) * k / 36), r * math.sin(a0 + 0.24 + (6.283 - 0.48) * k / 36)) for k in range(37)], -0.09, 0.09, g[i % 3], bevel=0.04)
        ob = S._link(bpy.data.objects.new("lv_pad", d.done("lv_pad")))
        ob.location, ob.rotation_euler = (x, y, WATER + 0.09), (math.pi / 2, 0.0, 0.0)
        if i % 3 == 0:
            for q, n, h, u in ((0.42, 7, 0.22, 0.34), (0.22, 5, 0.42, 0.26)):
                for k in range(n):
                    a = 2 * math.pi * k / n + q
                    K.ball(G, (x + q * 1.1 * math.cos(a), y + q * 1.1 * math.sin(a), WATER + 0.16 + h), u * 0.8, u * 0.8, u, pet, 18, 10)
            K.ball(G, (x, y, WATER + 0.66), 0.2, 0.2, 0.18, mid, 18, 10)
    G.build(shadows=False)


def cattails(rng):
    """부들: 굵은 잎 여섯과 통통한 갈색 이삭."""
    st, hd, lf = M("lv_ct_s", "#6f9a72", 0.9, spec=0.08), M("lv_ct_h", "#9a6248", 0.9, spec=0.05), M("lv_ct_l", "#5f8f74", 0.9, spec=0.08)
    ms = []
    for v in range(2):
        G = W.Geo()
        for k in range(4):
            a = v + 1.57 * k
            bx, by, h = 0.42 * math.cos(a), 0.42 * math.sin(a), 3.2 + 0.7 * ((k + v) % 3)
            W.tube(G, [(bx, by, -0.6), (bx * 1.2, by * 1.2, h * 0.5), (bx * 1.5, by * 1.5, h)], 0.085, st, 12)
            W.tube(G, [(bx * 1.5, by * 1.5, h - 0.05), (bx * 1.5, by * 1.5, h + 0.12), (bx * 1.55, by * 1.55, h + 0.9), (bx * 1.55, by * 1.55, h + 1.08)], lambda t: 0.1 + 0.15 * math.sin(math.pi * min(1, max(0, t))) ** 0.5, hd, 16)
        for k in range(6):
            U = W.U
            U.leaf(G, (0.1 * math.cos(k), 0.1 * math.sin(k), -0.3), 1.05 * k + v, 3.2 + 0.4 * (k % 3), 0.2, 82, 40, lf, None, 0.3, 8, 0.0, True)
        ms.append(G.mesh("lv_cattail%d" % v))
    for i, (x, y, s) in enumerate(((10.6, -14.2, 1.0), (9.0, -15.4, 0.85), (-9.8, -14.4, 1.05), (-11.6, -15.2, 0.9), (15.0, -3.0, 1.0), (-15.0, -1.0, 1.05), (15.2, 11.0, 0.95), (-15.2, 13.0, 1.0),
                                    (8.0, 32.0, 1.1), (-9.0, 31.5, 1.1), (5.6, -23.4, 0.95), (-9.0, -22.0, 1.0))):
        W.put(ms[i % 2], x, y, WATER - 0.1, rng.uniform(0, 6.28), s)


def fireflies(rng):
    m = W.glow("#e4ff9a", 2.4)
    for i, (x, y, z) in enumerate(((5.6, -7.0, 5.4), (-6.2, -8.0, 6.8), (2.4, -13.0, 8.6), (-3.0, -15.0, 4.8), (7.8, -3.0, 8.0), (-7.6, -2.0, 4.0), (8.8, 5.0, 5.6), (-8.8, 6.0, 7.4),
                                     (0.8, -18.0, 11.2), (-5.4, -17.0, 10.0), (5.0, -19.0, 6.2), (-8.4, -12.0, 9.0), (7.0, 20.0, 5.0), (-6.4, 22.0, 6.8), (2.6, 26.0, 8.0), (-1.8, 27.0, 5.0))):
        G = K.SB("lv_fly%d" % i)
        r = 0.17 + 0.05 * (i % 3)
        K.ball(G, (0, 0, 0), r, r, r, m, 20, 11)
        for o in G.build(shadows=False):
            o.location = (x, y, z)
            p, q = 1 + i % 2, 1.3 * i
            W.drive(o, "location", "%.3f+0.8*sin(2*pi*frame/48+%.2f)" % (x, q), 0)
            W.drive(o, "location", "%.3f+0.45*sin(2*pi*%d*frame/48+%.2f)" % (z, p, q * 0.7), 2)
            for k in range(3):
                W.drive(o, "scale", "0.86+0.22*sin(2*pi*frame/48+%.2f)" % (q * 1.7), k)


def build(rng, lk):
    rng = random.Random(3202)
    ground()
    bark = [M("lv_bark%d" % i, c, 0.92, spec=0.08) for i, c in enumerate(("#6a5474", "#5e4a6c", "#766090"))]
    lf = [M("lv_sleaf%d" % i, c, 0.95, spec=0.05) for i, c in enumerate(("#5c7f86", "#6b8f8c", "#7274a0", "#7f82ac"))]
    for i, (x, y, s, l) in enumerate(((12.6, -11.0, 1.0, -0.7), (-12.8, -9.0, 1.1, 0.7), (17.5, 1.5, 1.05, -0.5), (-17.8, 5.0, 1.1, 0.5), (16.8, 17.0, 1.0, -0.6), (-17.0, 21.0, 1.05, 0.6),
                                       (8.6, -25.0, 1.15, -0.4), (-8.0, -27.0, 1.2, 0.5), (10.0, 39.0, 1.1, -0.4), (-10.5, 41.0, 1.15, 0.4))):
        tree("lv_tree%d" % i, x, y, s, rng, bark[i % 2], lf[:2], l)
    for i, (x, y, s) in enumerate(((0.8, -44.0, 1.5), (15.0, -40.0, 1.4), (-15.5, -43.0, 1.5), (24.0, -30.0, 1.4), (-25.0, -28.0, 1.4), (30.0, -4.0, 1.4), (-31.0, 0.0, 1.5), (29.0, 24.0, 1.4), (-30.0, 28.0, 1.5),
                                     (0.0, 58.0, 1.5), (17.0, 54.0, 1.4), (-18.0, 57.0, 1.5), (9.0, -62.0, 1.8), (-9.0, -64.0, 1.8), (28.0, -58.0, 1.8), (-29.0, -60.0, 1.8))):
        tree("lv_treef%d" % i, x, y, s, rng, bark[2], lf[2:], rng.uniform(-0.6, 0.6))
    G = K.SB("lv_shroom")
    for x, y, s, c, l in ((8.6, -10.6, 1.25, "#c0608c", -0.2), (10.6, -9.0, 0.7, "#e08a6a", 0.2), (-9.0, -11.6, 1.5, "#d8785e", 0.2), (-11.0, -6.0, 0.8, "#a85a9c", -0.2), (11.6, 3.4, 0.9, "#a85a9c", -0.2),
                          (-11.8, 9.0, 1.0, "#c0608c", 0.2), (11.2, 14.5, 0.8, "#d8785e", 0.0), (6.8, 25.5, 1.1, "#c0608c", 0.0), (-7.4, 26.0, 1.3, "#d8785e", 0.0)):
        shroom(G, x, y, ground_z(x, y), s, c, l)
    G.build()
    pads(rng)
    cattails(rng)
    fireflies(rng)
    G = K.SB("lv_bank")                                                                                      # 물 위 안개 덩어리 (불투명, 멀리)
    m0, m1 = (W.cached("lv_bank%d" % i, lambda nm, c=c: S.mat(nm, c, 1.0, emit=0.25, spec=0.0)) for i, c in enumerate(("#9482b8", "#8876ae")))
    for x, y, r, h, m in ((6.0, -34.0, 9.0, 2.4, m0), (-8.0, -36.0, 10.0, 2.8, m0), (20.0, -36.0, 9.0, 2.8, m0), (-22.0, -36.0, 10.0, 3.0, m0), (0.0, -52.0, 18.0, 5.0, m1), (24.0, -50.0, 16.0, 5.0, m1), (-25.0, -52.0, 16.0, 5.4, m1),
                          (26.0, 8.0, 8.0, 2.4, m0), (-27.0, 14.0, 8.0, 2.4, m0), (6.0, 48.0, 11.0, 2.8, m0), (-9.0, 50.0, 11.0, 3.0, m0), (20.0, 46.0, 9.0, 2.6, m0), (-22.0, 47.0, 9.0, 2.6, m0)):
        K.ball(G, (x, y, WATER - 0.2), r, r * 0.45, h, m, 48, 20)
    G.build(shadows=False)
    K.front_fill("#fff0f4", 0.55) if hasattr(K, "front_fill") else None
    W.back_fill("#e4d4ff", 0.8)
