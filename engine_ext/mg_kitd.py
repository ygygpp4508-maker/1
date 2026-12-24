# -*- coding: utf-8 -*-
"""32편 "1분 뒤가 보이는 안경" 세트D(학교 운동장) 공용 부품 + 룩 (engine_ext, 2026-12). 전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음).

완전 오리지널. 실제 학교·게임·애니의 건물을 따르지 않음. 글씨·로고·깃발 없음.
render/ 에 복사해서 setlib/mg_yard 가 import 한다. import 되면 LOOKS 에 룩을 등록한다. (31편 kw_kita 필요)

룩: mg_yard_day(맑은 낮) mg_yard_sun(늦은 오후 금빛)
반짝임 방지: 붙는 부품은 0.06 이상 띄우거나 파묻음. 가는 선·작은 점·반투명 재질 없음. 유리는 불투명한 옅은 색 + 밝은 줄 두 개.
"""
import math

import kw_kita as W
import sets as S

K, D = W.K, W.D
M, glow, SB, Batch = K.M, K.glow, K.SB, K.Batch

_DOF = ((18.0, 0.0), (10.0, 2.5), (5.5, 5.0))
S.LOOKS["mg_yard_day"] = dict(
    exposure=0.02, sat=1.1, contrast=0.05, lift=(0.004, 0.002, 0.0),
    bloom=0.22, bloom_threshold=0.95, bloom_size=0.5,
    haze=dict(color="#cfe6f4", start=70.0, scale=300.0, max=0.6), dof=_DOF,
    sun=dict(energy=2.7, elev=46.0, az=40.0, color="#fff1d6", angle=2.0),
    ambient=dict(color="#b4caee", strength=0.68), mg="day",
    sky=[(-0.2, "#e2f2f8"), (0.0, "#dcf0f8"), (0.08, "#b2dcf6"), (0.3, "#66b2f0"), (0.8, "#3787de")],
    clouds=[(0.6, "#d6eaf7"), (0.85, "#f2f9fd")])
S.LOOKS["mg_yard_sun"] = dict(
    exposure=0.06, sat=1.08, contrast=0.05, lift=(0.008, 0.003, 0.0),
    bloom=0.32, bloom_threshold=0.92, bloom_size=0.55,
    haze=dict(color="#fbd6a4", start=60.0, scale=280.0, max=0.62), dof=_DOF,
    sun=dict(energy=2.6, elev=31.0, az=52.0, color="#ffddb0", angle=2.5),
    ambient=dict(color="#c4bce0", strength=0.68), mg="sun",
    sky=[(-0.2, "#ffe6b4"), (0.0, "#ffe2ac"), (0.08, "#ffcf98"), (0.26, "#f4b49c"), (0.5, "#b4a6cc"), (1.0, "#6f8cc8")],
    clouds=[(0.6, "#fbc9a4"), (0.85, "#ffe8c4")])


def arch(w, z0, z1, n=32, x0=0.0):
    """둥근 아치 윤곽 (반시계): 아래 오른쪽(+x) -> 꼭대기 -> 아래 왼쪽. w 반폭, z1 = 둥근 부분이 시작하는 높이."""
    return [(x0 + w, z0)] + [(x0 + w * math.cos(math.pi * i / n), z1 + w * math.sin(math.pi * i / n)) for i in range(n + 1)] + [(x0 - w, z0)]


def slab(B, pts, y0, y1, m):
    """(x, z) 윤곽을 y0..y1 (y0 < y1) 로 민 덩어리."""
    K.loft(B, [[(x, y, z) for x, z in pts][::-1] for y in (y0, y1)], m)


def window(F, G, H, x, y, z, w, h, fr, gl, li, bars=True):
    """벽(앞면 y)에 붙는 큰 창: 도톰한 틀 + 불투명 유리 + 밝은 줄 두 개. F, G, H = 틀, 유리, 줄 Batch."""
    G.box((x, y, z), (w - 0.1, 0.36, h - 0.1), gl)                                         # 유리 앞면 y+0.18
    t = 0.3
    for s in (-1, 1):
        F.box((x + s * (w - t) / 2, y + 0.1, z), (t, 0.62, h - 0.12), fr)
        F.box((x, y + 0.08, z + s * (h - t) / 2), (w - 2 * t + 0.1, 0.58, t), fr)
    F.box((x, y + 0.16, z - h / 2 - 0.12), (w + 0.5, 0.9, 0.3), fr)                          # 창턱
    if bars:
        F.box((x, y + 0.06, z), (0.24, 0.52, h - 0.4), fr)
    for dx, q in ((-0.2, 0.15), (0.3, 0.08)):                                            # 비스듬한 밝은 줄
        cx, k = x + w * 0.27 + dx, h * 0.22
        P = [(cx - q, z - k), (cx + q, z - k), (cx + q - 0.24, z + k), (cx - q - 0.24, z + k)]
        slab(H, P[::-1], y - 0.05, y + 0.26, li)


def bark():
    """플라타너스 껍질: 크림색과 올리브색 큰 얼룩."""
    def mk(nm):
        n = K.Nodes(nm, 0.9, 0.1)
        nz = n.nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 0.9, 0.5
        n.nt.links.new(n.pos, nz.inputs["Vector"])
        f = nz.outputs["Fac"]
        col = n.mix(D.ramp01(n, f, 0.47, 0.53), "#b9a784", "#e2d6b8")
        return n.done(n.mix(D.ramp01(n, f, 0.4, 0.34), col, "#93895f"))
    return K.cached("mg_y_bark", mk)


def leaf_mat(name, low, mid, top, z0, z1):
    """나뭇잎 덩어리: 위를 보는 면은 밝고 아래는 짙게 (부드럽게)."""
    def mk(nm):
        n = K.Nodes(nm, 0.9, 0.08)
        g = n.nt.nodes.new("ShaderNodeNewGeometry")
        s = n.nt.nodes.new("ShaderNodeSeparateXYZ")
        n.nt.links.new(g.outputs["Normal"], s.inputs[0])
        col = n.mix(D.ramp01(n, s.outputs["Z"], -0.7, 0.75), low, mid)
        return n.done(n.mix(n.math("MULTIPLY", D.ramp01(n, n.z, z0, z1), 0.7), col, top))
    return K.cached(name, mk)


def plane_tree(name, x, y, s, wood, leaves, rng, z=0.0):
    """플라타너스: 얼룩 줄기, 굵은 가지 넷, 뭉실뭉실한 큰 잎 덩어리. 높이 약 12*s."""
    B = SB(name)
    W.tube(B, [(x, y, z - 0.4), (x + 0.1 * s, y, z + 2.0 * s), (x - 0.12 * s, y, z + 4.2 * s), (x, y, z + 7.0 * s)], 0.52 * s, wood, 20, 5)
    W.lathe(B, x, y, W.curve([(1.0 * s, z - 0.3), (0.72 * s, z + 0.25 * s), (0.54 * s, z + 0.9 * s), (0.42 * s, z + 1.4 * s)], 4), wood, 24)
    a0 = rng.uniform(0, 6.28)
    for i in range(4):
        a = a0 + i * 1.57
        K.capsule(B, (x, y, z + (3.6 + 0.25 * i) * s), (x + 2.1 * s * math.cos(a), y + 2.1 * s * math.sin(a), z + 6.2 * s), 0.24 * s, wood, 14)
    B.build()
    G = SB(name + "_l")
    pts = [(0.0, 0.0, 8.6, 2.7)]
    for n, d, h, r in ((6, 2.3, 6.9, 1.75), (5, 1.7, 9.4, 1.7), (3, 0.9, 10.6, 1.45)):
        b = rng.uniform(0, 6.28)
        for i in range(n):
            a = b + 2 * math.pi * i / n + rng.uniform(-0.2, 0.2)
            pts.append((d * math.cos(a), d * math.sin(a), h + rng.uniform(-0.35, 0.35), r * rng.uniform(0.9, 1.12)))
    for i, (dx, dy, h, r) in enumerate(pts):
        K.ball(G, (x + dx * s, y + dy * s, z + h * s), r * s, r * s, r * 0.86 * s, leaves[i % len(leaves)], 30, 16)
    G.build()


def hedge(name, x0, x1, y0, y1, h, m):
    """모서리가 둥근 낮은 산울타리."""
    K.rbox(name, ((x0 + x1) / 2, (y0 + y1) / 2, h / 2 - 0.1), (x1 - x0, y1 - y0, h + 0.2), m, bevel=0.38, seg=5)


def goal(name, x, y, yaw, w=8.0, h=4.0, d=2.8):
    """축구 골대: 굵은 흰 기둥, 굵고 성긴 그물 줄. 입구는 yaw 방향(0 = +y)."""
    wh, nt = M("mg_y_post", "#fbf8f0", 0.45, spec=0.35), M("mg_y_net", "#e4ddcc", 0.85, spec=0.1)
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    P = lambda u, v, z: (x + u * c - v * s, y + u * s + v * c, z)                            # noqa: E731
    B = SB(name)
    a = w / 2
    for u in (-a, a):
        K.capsule(B, P(u, 0, -0.2), P(u, 0, h), 0.19, wh, 20)
        K.capsule(B, P(u, 0, h), P(u, -d * 0.45, h), 0.12, wh, 16)
        K.capsule(B, P(u, -d * 0.45, h), P(u, -d, 0.1), 0.12, wh, 16)
        K.capsule(B, P(u, -d, 0.1), P(u, 0, 0.1), 0.12, wh, 16)
    K.capsule(B, P(-a, 0, h), P(a, 0, h), 0.19, wh, 20)
    K.capsule(B, P(-a, -d, 0.1), P(a, -d, 0.1), 0.12, wh, 16)
    K.capsule(B, P(-a, -d * 0.45, h), P(a, -d * 0.45, h), 0.12, wh, 16)
    B.build()
    B = SB(name + "_n")
    for i in range(1, 6):                                                                  # 세로 줄 (뒤)
        u = -a + w * i / 6
        K.capsule(B, P(u, -d * 0.45, h), P(u, -d, 0.1), 0.06, nt, 10)
        K.capsule(B, P(u, 0, h), P(u, -d * 0.45, h), 0.06, nt, 10)
    for k in (1, 2):                                                                       # 가로 줄
        t = k / 3
        v, z = -d * (0.45 + 0.55 * t), h + (0.1 - h) * t
        K.capsule(B, P(-a, v, z), P(a, v, z), 0.06, nt, 10)
        for u in (-a, a):
            K.capsule(B, P(u, v, z), P(u, 0, z), 0.06, nt, 10)
    B.build()


def bench(name, x, y, yaw):
    wd, gr = M("mg_y_bench", "#c98f58", 0.6, spec=0.25), M("mg_y_green", "#4e7a5a", 0.65, spec=0.2)
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    P = lambda u, v, z: (x + u * c - v * s, y + u * s + v * c, z)                            # noqa: E731
    B = Batch(name)
    for v in (-0.36, 0.36):
        B.box(P(0, v, 1.12), (4.2, 0.6, 0.18), wd, yaw)
    for z in (1.7, 2.3):
        B.box(P(0, -0.86, z), (4.2, 0.18, 0.46), wd, yaw)
    for u in (-1.6, 1.6):
        B.box(P(u, 0, 0.47), (0.3, 1.3, 1.14), gr, yaw)
        B.box(P(u, -1.04, 1.25), (0.3, 0.24, 2.7), gr, yaw)
    K.bev(B.build(), 0.05)


def clock(B, H, x, y, z, r, rim, face, dark, gold):
    """+y 를 보는 둥근 시계 (숫자 없이 굵은 눈금 넷)."""
    K.cyl(B, (x, y - 0.4, z), (0, 1, 0), r + 0.36, 0.8, rim, sides=56)
    K.cyl(B, (x, y - 0.3, z), (0, 1, 0), r, 0.84, face, sides=56)                            # 앞면 y+0.54
    for k in range(4):
        a = k * math.pi / 2
        c, s = math.cos(a), math.sin(a)
        q = r * 0.8
        H.box((x + q * c, y + 0.56, z + q * s), (0.26 + 0.26 * abs(c), 0.3, 0.26 + 0.26 * abs(s)), dark)
    for a, L, w, e in ((62.0, 0.5, 0.17, 0.74), (150.0, 0.7, 0.13, 0.84)):                     # 두 바늘
        a = math.radians(a)
        c, s = math.cos(a), math.sin(a)
        P = [(x - s * w - c * 0.2, z + c * w - s * 0.2), (x + s * w - c * 0.2, z - c * w - s * 0.2),
             (x + s * w * 0.7 + c * L * r, z - c * w * 0.7 + s * L * r), (x - s * w * 0.7 + c * L * r, z + c * w * 0.7 + s * L * r)]
        slab(H, P, y + 0.4, y + e, dark)
    K.cyl(H, (x, y + 0.4, z), (0, 1, 0), 0.24, 0.54, gold, sides=28)
