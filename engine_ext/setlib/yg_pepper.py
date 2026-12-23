# -*- coding: utf-8 -*-
"""yg_pepper: 29편 고추 화산 꼭대기 (engine_ext 2026-12, 전부 직접 모델링, 오리지널, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 앞 무대 [-6..6, -2..14] 평평한 z=0 붉은 바위, 비움 (평지는 [-9..9, -4..22] 까지).
- 뒤로 분화구: 용암 호수 가운데 (0,-26), 반지름 약 19 x 17, 용암 면 z -2.2. 먼 가장자리 바위벽 높이 9~15, 용암 줄기 셋이 흘러내림 (48프레임 반복).
- 양옆 |x| 8 부터 큰 빨간 고추가 달린 덤불과 붉은 바위. 분화구 위로 불투명한 연기 덩이.
- 반대쪽(+y): 산비탈이 내려가고 멀리 초록 들판과 산.
룩: yg_pepper_hot.
"""
import math
import random

from mathutils import Vector, noise

import yg_kita as K
import sets as S

CX, CY, AX, AY, LZ = 0.0, -26.0, 19.0, 17.5, -2.2


def ground(x, y):
    a = math.atan2((y - CY) / AY, (x - CX) / AX)
    r = math.hypot((x - CX) / AX, (y - CY) / AY) / (1 + 0.05 * math.sin(3 * a + 0.6) + 0.035 * math.sin(7 * a + 2.0))
    back = K.ss((-math.sin(a) + 0.42) / 0.75)                                                          # 뒤쪽·옆쪽만 벽이 솟음
    rim = back * (11.0 + 2.6 * math.sin(4 * a + 1.0) + 1.5 * math.sin(9 * a))
    lum = 1.5 * noise.noise(Vector((x * 0.22, y * 0.22, 4.0))) + 0.7 * noise.noise(Vector((x * 0.5, y * 0.5, 9.0)))
    z = -5.5 + (rim + 5.5) * K.ss((r - 0.93) / (0.09 + 0.34 * back))
    z += back * K.ss((r - 1.0) / 0.2) * lum * 1.4
    z -= back * 9.0 * K.ss((r - 1.5) / 0.9)                                                             # 벽 바깥은 다시 내려감
    d = math.hypot(max(0.0, abs(x) - 9.5), max(0.0, y - 22.0))
    z -= (1 - back) * 26.0 * K.ss((d - 6.0) / 60.0)
    return z + (1 - back) * K.ss(d / 8.0) * lum * 0.9 * (1 - K.ss((d - 60) / 60.0))


def rock_mat():
    def mk(nm):
        n = K.Nodes(nm, 0.92, 0.1)
        col = n.mix(0.5, n.blotch("#9c5a48", "#84463e", 0.16), n.blotch("#b06a50", "#8e4c42", 0.06))
        w = n.math("SINE", n.math("ADD", n.math("MULTIPLY", n.z, 1.5), n.math("MULTIPLY", K.U.noise01(n, 0.12), 6.0)))
        g = n.nt.nodes.new("ShaderNodeNewGeometry")
        sp = n.nt.nodes.new("ShaderNodeSeparateXYZ")
        n.nt.links.new(g.outputs["Normal"], sp.inputs[0])
        steep = K.ramp01(n, sp.outputs["Z"], 0.86, 0.6)                                                 # 가파른 곳만 굵은 지층
        col = n.mix(n.math("MULTIPLY", n.math("MULTIPLY", K.ramp01(n, w, -0.2, 0.5), steep), 0.6), col, "#6c3436")
        glow = K.ramp01(n, n.z, -0.3, LZ)                                                                # 용암 가까운 바위는 달아오른 색
        return n.done(n.mix(n.math("MULTIPLY", glow, 0.85), col, "#ff7c34"))
    return K.cached("yg_redrock", mk)


def lava_mat(name, flow):
    """빛나는 용암: 노란 속, 주황 겉. 호수는 제자리에서 일렁, 줄기는 아래로 흐름 (48프레임 반복)."""
    n = K.Nodes(name, 0.6, 0.1)
    ph = n.math("MULTIPLY", K.frame01(n), 2 * math.pi)
    cv = n.nt.nodes.new("ShaderNodeCombineXYZ")
    if flow:
        ph = n.math("ADD", ph, n.math("MULTIPLY", n.z, 2 * math.pi / 9.0))
        v = (n.math("MULTIPLY", n.x, 0.8), n.math("MULTIPLY", n.math("COSINE", ph), 0.45), n.math("MULTIPLY", n.math("SINE", ph), 0.45))
    else:
        v = (n.math("ADD", n.math("MULTIPLY", n.x, 0.17), n.math("MULTIPLY", n.math("COSINE", ph), 0.16)), n.math("MULTIPLY", n.y, 0.22), n.math("MULTIPLY", n.math("SINE", ph), 0.16))
    for i, q in enumerate(v):
        n.nt.links.new(q, cv.inputs[i])
    s = K.U.noise01(n, 1.0, cv.outputs[0], 0.8)
    col = n.mix(K.ramp01(n, s, 0.3, 0.46), "#e04a20", "#ff8a2a")
    col = n.mix(K.ramp01(n, s, 0.46, 0.66), col, "#ffd65c")
    n.nt.links.new(col, n.b.inputs["Emission Color"])
    n.b.inputs["Emission Strength"].default_value = 1.0
    n.b.inputs["Base Color"].default_value = (0, 0, 0, 1)
    return n.m


def pepper_bush(seed):
    """고추 덤불 (폭 약 4.6, 높이 약 4): 굵은 줄기, 넓은 잎 덩이, 큰 빨간 고추 7개."""
    def fn(B):
        rng = random.Random(seed)
        bark = K.P("yg_pbark", "#7c5a3c")
        lf = [K.P("yg_pleaf%d" % i, c, 0.8) for i, c in enumerate(("#4f9a48", "#62ae52", "#438a42"))]
        red = [K.P("yg_pred%d" % i, c, 0.28, 0.5) for i, c in enumerate(("#e8302a", "#f2482e", "#d62428"))]
        cap = K.P("yg_pcap", "#6cb04a", 0.6)
        K.cyl(B, (0, 0, -0.4), (0.05, 0, 1), 0.34, 2.4, bark, sides=14, r1=0.24)
        for i, (x, y, z, r) in enumerate(((0, 0, 3.0, 1.35), (1.25, 0.1, 2.45, 1.0), (-1.3, 0.0, 2.5, 1.05), (0.1, 1.0, 2.3, 0.95), (0.0, -1.0, 2.5, 1.0))):
            K.ball(B, (x, y, z), r, r, r * 0.8, lf[i % 3], 24, 13)
        for i in range(16):                                                                             # 넓은 잎
            a, e = 2.39996 * i, 0.15 + 0.075 * i
            p = Vector((1.75 * math.cos(a) * math.cos(e), 1.6 * math.sin(a) * math.cos(e), 2.55 + 1.35 * math.sin(e)))
            out = Vector((math.cos(a), math.sin(a), 0.35)).normalized()
            side = out.cross(Vector((0, 0, 1))).normalized()
            up = side.cross(out)
            rings = []
            for t, w in ((-0.35, 0.12), (0.0, 0.34), (0.35, 0.42), (0.7, 0.28), (0.95, 0.1), (1.05, 0.02)):
                c = p + out * (t * 1.15) - Vector((0, 0, 0.5 * max(0.0, t) ** 2))
                rings.append([tuple(c + side * (math.cos(b) * w) + up * (math.sin(b) * 0.09 - abs(math.cos(b)) * w * 0.25)) for b in (2 * math.pi * j / 12 for j in range(12))])
            K.loft(B, rings, lf[i % 3])
        for i in range(7):
            a = 0.35 + 0.898 * i + rng.uniform(-0.1, 0.1)
            r = 2.05 if i % 2 else 2.25
            K.chili(B, (r * math.cos(a), r * math.sin(a), 2.45 + 0.35 * (i % 3)), rng.uniform(1.6, 2.0), 0.36, a, red[i % 3], cap)
    return fn


def build(rng, lk):
    rng = random.Random(2902)
    P = K.P
    rock = rock_mat()
    K.grid_mesh("yg_pground", K.steps((-420, -100, 20), (-100, -48, 4), (-48, 48, 0.8), (48, 100, 4), (100, 420, 20)),
                K.steps((-120, -70, 5), (-70, 0, 0.8), (0, 40, 1.0), (40, 100, 4), (100, 420, 20)), ground, rock)
    K.grid_mesh("yg_lava", [-24, 0, 24], [-48, -26, -4.5], lambda x, y: LZ, lava_mat("yg_lava", False), smooth=False).visible_shadow = False
    # ---------------- 용암 줄기 (먼 벽을 타고 내려옴)
    fm = lava_mat("yg_lavaf", True)
    for k, (a, w) in enumerate(((-1.95, 1.15), (-1.42, 1.6), (-0.85, 1.0))):
        G, rows, seg, pts = K.U.Geo(), [], 16, []
        for i in range(30):
            r = 1.42 - 0.56 * i / 29
            aa = a + 0.05 * math.sin(i * 0.4 + k)
            x, y = CX + AX * r * math.cos(aa), CY + AY * r * math.sin(aa)
            pts.append(Vector((x, y, max(LZ - 0.4, ground(x, y)))))
        for i, p in enumerate(pts):
            d = (pts[min(29, i + 1)] - pts[max(0, i - 1)]).normalized()
            side = d.cross(Vector((0, 0, 1))).normalized()
            up = side.cross(d)
            ww = w * (0.75 + 0.35 * i / 29)
            rows += [tuple(p + side * (ww * math.cos(t)) + up * (0.55 * math.sin(t))) for t in (2 * math.pi * j / seg for j in range(seg))]
        G.add(rows, [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(29) for j in range(seg)], fm)
        K.U.put(G.mesh("yg_lavaf%d" % k), 0, 0, shadow=False)
    # ---------------- 용암 방울: 호수에서 천천히 부풀었다 가라앉음
    lb = K.glow("#ffb03c", 1.0)
    for i, (x, y, r) in enumerate(((-7.0, -16.0, 1.0), (5.5, -14.5, 0.8), (1.0, -20.0, 1.3), (-3.0, -27.0, 1.3), (10.0, -23.0, 1.2), (-11.5, -25.0, 1.1))):
        G = K.SB("yg_bub%d" % i)
        K.ball(G, (x, y, LZ - r * 0.55), r, r, r, lb, 24, 13)
        K.bob(G.build(shadows=False), r * 0.4, i * 1.3)
    # ---------------- 바위, 덤불
    R = K.SB("yg_rocks")
    rm = [K.D.C.noise("yg_rock%d" % i, a, b, scale=0.3, rough=0.92) for i, (a, b) in enumerate((("#a84c3c", "#94403a"), ("#bc5e44", "#a44a3c")))]
    for i, (x, y, s) in enumerate(((10.4, -3.6, 1.5), (-10.6, -3.8, 1.7), (8.2, -5.6, 0.9), (-1.6, -6.9, 0.6), (13.4, 3.0, 1.9), (-13.8, 1.6, 1.8), (12.0, 13.0, 1.4), (-12.4, 11.6, 1.6), (15.5, 20.0, 2.0), (-15.0, 21.0, 2.0), (8.0, 26.5, 1.2), (-6.5, 27.5, 1.3))):
        K.D.rock(R, x, y, ground(x, y) - 0.1, s, rm[i % 2], rng, 4)
    red, cap = P("yg_pred0", "#e8302a", 0.28, 0.5), P("yg_pcap", "#6cb04a", 0.6)
    for x, y, L, r, a in ((2.2, -5.2, 1.7, 0.42, 0.4), (8.7, -1.2, 2.6, 0.62, 0.4), (9.5, -0.3, 1.8, 0.46, 1.4), (-8.7, 4.6, 2.4, 0.58, 2.6), (-9.4, 5.5, 1.7, 0.44, 1.8), (9.2, 9.6, 2.0, 0.5, 0.2)):       # 땅에서 솟은 고추 (거꾸로)
        K.chili(R, (x, y, ground(x, y) - 0.1), L, r, a, red, cap, down=False, bend=0.18)
    R.build()
    bs = [K.Stamp("yg_pbush%d" % i, pepper_bush(5 + i)) for i in range(2)]
    for i, (x, y, s) in enumerate(((4.9, -4.7, 0.92), (-5.4, -4.6, 1.0), (10.9, 0.8, 1.05), (-10.8, -0.6, 1.15), (10.6, 6.6, 0.9), (-10.8, 8.0, 0.95), (14.6, -2.6, 1.3), (-15.0, -3.2, 1.3), (-10.6, 16.0, 1.0), (11.0, 17.5, 1.05), (17.0, 9.0, 1.2), (-17.0, 6.0, 1.2), (5.0, 28.0, 0.9), (-2.0, 30.0, 1.0))):
        bs[i % 2].place(x, y, ground(x, y) - 0.05, s, rng.uniform(0, 6.28), sway=(0.9, i * 1.1))
    for b in bs:
        b.close()
    # ---------------- 연기: 분화구 뒤에서 오르는 불투명 덩이
    sm = [K.cloud_mat("yg_smoke%d" % i, a, b) for i, (a, b) in enumerate((("#b88478", "#9c6862"), ("#c8968a", "#ac786e"), ("#dcac9c", "#c08c80")))]
    for k, (x0, y0, z0, s, w) in enumerate(((-10.0, -52.0, 13.0, 4.2, -2.2), (11.5, -56.0, 13.0, 4.8, 2.0))):
        for i in range(8):
            G = K.SB("yg_smoke%d_%d" % (k, i))
            q, x, z = s * (0.72 + 0.13 * i), x0 + 0.75 * w * i + 1.9 * math.sin(i * 2.3 + k), z0 + 4.1 * i
            for dx, dy, dz, e in ((0, 0, 0, 1.1), (-0.75, -0.1, 0.1, 0.72), (0.78, -0.1, -0.05, 0.74)):
                K.ball(G, (x + dx * q, y0 + dy * q, z + dz * q), e * q, e * q * 0.85, e * q * 0.96, sm[min(2, i // 3)], 26, 14)
            K.bob(G.build(shadows=False), 0.45, i * 1.1 + k, 1, 0.35)
    # ---------------- 먼 배경: 산 아래 초록 들판(반대 샷), 산줄기
    for i, (y, h, a, s, c, b) in enumerate(((-190, 34, 16, 1.3, "#8a4a50", 1.0), (-300, 66, 26, 2.9, "#a45e58", 1.0), (260, 12, 12, 0.6, "#8a9a5c", -1.0), (360, 40, 22, 2.2, "#a0866c", -1.0))):
        K.ridge("yg_pridge%d" % i, y, h, a, s, P("yg_prm%d" % i, c, 0.95, 0.03), depth=100.0, back=b)
    F = K.grid_mesh("yg_pfar", [-900, 0, 900], [60, 300, 900], lambda x, y: -22.0, P("yg_pfarm", "#a2b066", 0.95, 0.03))
    F.visible_shadow = False
    G = K.SB("yg_sky")
    cm = K.cloud_mat("yg_cl_p", "#ffc48c", "#c86460")
    for x, y, z, s in ((230, -1000, 720, 66), (-150, -1040, 900, 60), (-260, 1000, 380, 70), (220, 1000, 480, 76), (900, 80, 420, 80), (-900, 40, 400, 80)):
        K.cloud(G, x, y, z, s, cm, rng)
    G.build(shadows=False)
    K.K.light((0.0, -12.0, 1.5), "#ff8a3c", 900.0, 3.0)                                                 # 용암 빛
    K.front_fill("#ffe8d0", 0.55)
    b = S.sun(0.9, 24.0, 180.0, "#ffb884", 20.0, False)
    b.name, b.data.specular_factor = "yg_back", 0.0
