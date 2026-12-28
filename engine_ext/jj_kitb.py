# -*- coding: utf-8 -*-
"""38편 "죽은 척만 하는 최강 헌터" 세트B(헌터 들판·협회장 방·회상 무대) 공용 부품 + 룩 (engine_ext, 2026-12).
전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음). 완전 오리지널, 글씨·로고·실제 지도 없음.

render/ 에 복사해서 setlib/jj_field·jj_office·jj_trick 이 import 한다. import 되면 LOOKS 에 룩을 등록한다. (fk_kita, fk_kitc, yg_kita 필요)
룩: jj_field_day jj_field_eve / jj_office_eve / jj_trick_blue jj_trick_red
움직임(비행선·구름·바위 섬)은 프레임 식 드라이버라 어느 프레임부터 렌더해도 이어진다 (48프레임 반복).
반짝임 방지: 붙는 부품은 0.06 이상 띄우거나 파묻음. 가는 선·작은 점·반투명 재질 없음.
"""
import math

import bpy

import fk_kita as A
import fk_kitc as F
import sets as S
import yg_kita as YG

K, W, D = F.K, F.W, F.D
P, M, SB, Batch, drive = A.P, K.M, K.SB, K.Batch, K.drive
TAU = 2 * math.pi

_DOF = ((18.0, 0.0), (10.0, 2.5), (5.5, 5.0))
_NOSUN = dict(energy=0.0, elev=60.0, az=-30.0, color="#ffffff", angle=1.0, shadow=False)
S.LOOKS["jj_field_day"] = dict(
    exposure=0.02, sat=1.1, contrast=0.05, lift=(0.004, 0.002, 0.0),
    bloom=0.22, bloom_threshold=0.95, bloom_size=0.5,
    haze=dict(color="#cfeaf6", start=60.0, scale=330.0, max=0.6), dof=_DOF,
    sun=dict(energy=2.5, elev=44.0, az=38.0, color="#fff0d2", angle=2.5),
    ambient=dict(color="#b8ceee", strength=0.7), jj="day",
    sky=[(-0.2, "#e2f4fa"), (0.0, "#d6f0fa"), (0.1, "#a6dbf7"), (0.35, "#62b4f0"), (1.0, "#3a8ae0")],
    clouds=[(0.6, "#dcedf8"), (0.85, "#f4fafd")])
S.LOOKS["jj_field_eve"] = dict(
    exposure=0.1, sat=1.06, contrast=0.05, lift=(0.012, 0.005, 0.002),
    bloom=0.32, bloom_threshold=0.9, bloom_size=0.6,
    haze=dict(color="#f8bc94", start=50.0, scale=300.0, max=0.62), dof=_DOF,
    sun=dict(energy=2.5, elev=28.0, az=50.0, color="#ffc48c", angle=3.0),
    ambient=dict(color="#b09cce", strength=0.76), jj="eve", no_stars=True,
    sky=[(-0.2, "#ffd9a4"), (0.0, "#ffd79c"), (0.08, "#ffb884"), (0.22, "#f09488"), (0.45, "#b47cae"), (1.0, "#6656a0")],
    clouds=[(0.55, "#f4a894"), (0.8, "#ffdcb8")])
S.LOOKS["jj_office_eve"] = dict(
    exposure=0.06, sat=1.07, contrast=0.05, lift=(0.008, 0.004, 0.0),
    bloom=0.32, bloom_threshold=0.92, bloom_size=0.55, haze=None, dof=_DOF, sun=dict(_NOSUN),
    ambient=dict(color="#e0c8bc", strength=0.62), jj="eve", no_stars=True,
    sky=[(-0.2, "#ffdca0"), (0.0, "#ffd694"), (0.1, "#ffbc82"), (0.3, "#f09a8c"), (1.0, "#a878ac")],
    clouds=[(0.55, "#f8b096"), (0.8, "#ffe0ba")])
for _n, _amb, _l, _sky in (("blue", "#a9b4e4", (0.002, 0.004, 0.012), "#3a3f86"), ("red", "#d0a0b8", (0.01, 0.0, 0.006), "#5a2348")):
    S.LOOKS["jj_trick_" + _n] = dict(
        exposure=0.12, sat=1.06, contrast=0.05, lift=_l,
        bloom=0.3, bloom_threshold=0.92, bloom_size=0.6, haze=None, dof=_DOF, sun=dict(_NOSUN),
        ambient=dict(color=_amb, strength=0.66), jj=_n, night=True, no_stars=True,
        sky=[(-0.2, _sky), (1.0, _sky)], clouds=[(0.5, _sky), (0.75, _sky)])


# ------------------------------------------------------------------ 모양
def slab(B, pts, y0, y1, m, r=0.0):
    """(x, z) 외곽을 y0→y1 로 두껍게 뽑은 판 (앞면 +y). r 을 주면 앞 모서리를 그만큼 둥글림(가운데로 줄임)."""
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1])) > 0:
        pts = pts[::-1]
    cx, cz = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    rows = [[(x, y0, z) for x, z in pts], [(x, y1 - r, z) for x, z in pts]]
    if r:
        q = max(math.hypot(x - cx, z - cz) for x, z in pts)
        k = 1 - r / q
        rows.append([(cx + (x - cx) * k, y1, cz + (z - cz) * k) for x, z in pts])
    K.loft(B, rows, m)


def crescent(cx, cz, R, n=30, k=0.62, w=0.86):
    """위로 벌어진 초승달 외곽 (두 끝이 위)."""
    a0 = math.radians(28.0)
    out = [(cx + R * math.cos(t), cz + R * math.sin(t)) for t in (math.pi - a0 + (math.pi + 2 * a0) * i / n for i in range(n + 1))]
    x1, z1 = R * math.cos(a0), R * math.sin(a0)
    c = k * R                                                              # 안쪽 원의 가운데 높이
    r = math.hypot(x1, z1 - c)
    b0 = math.atan2(z1 - c, x1)
    return out + [(cx + r * math.cos(t), cz + c + r * math.sin(t)) for t in (b0 + (-math.pi - 2 * b0) * i / n for i in range(1, n))]


def emblem(B, x, y, z, s, m, m2):
    """길드 문장(직접 그림): 초승달 위에 감은 눈 하나. (x, z) 가운데, 벽면 y 에서 +y 로 도드라짐."""
    slab(B, crescent(x, z, 1.0 * s), y - 0.05, y + 0.16 * s, m)
    pts = [(x + 0.56 * s * math.cos(t), y + 0.1 * s, z + (0.72 - 0.3 * math.sin(t)) * s) for t in (math.pi * i / 10 for i in range(11))]
    W.tube(B, pts, 0.075 * s, m2, 12, 3)
    for t in (0.25, 0.5, 0.75):                                              # 굵은 속눈썹 셋
        a = math.pi * t
        p = (x + 0.56 * s * math.cos(a), y + 0.1 * s, z + (0.72 - 0.3 * math.sin(a)) * s)
        K.capsule(B, p, (p[0] + 0.2 * s * math.cos(a), p[1], p[2] - 0.2 * s), 0.06 * s, m2, 12)


def bob(obs, dz, ph, dx=0.0):
    """48프레임 반복으로 천천히 떠다님 (지금 자리 기준)."""
    for o in obs:
        x, z = o.location.x, o.location.z
        drive(o, "location", "%.3f+%.3f*sin(frame*2*pi/48+%.2f)" % (z, dz, ph), 2)
        if dx:
            drive(o, "location", "%.3f+%.3f*cos(frame*2*pi/48+%.2f)" % (x, dx, ph), 0)


def foot_key(color, energy, elev=64.0, az=24.0, angle=7.0):
    """실내에서 인물 발밑 그림자용 위쪽 빛: 이미 놓인 세트 물건은 가리지 않고 나중에 들어오는 인물과 소품만 그림자를 만든다. build() 끝에서 부를 것."""
    ob = S.sun(energy, elev, az, color, angle, True)
    ob.data.specular_factor = 0.0
    col = bpy.data.collections.new("jj_noblock")
    for o in list(bpy.context.scene.objects):
        if o.type == "MESH":
            col.objects.link(o)
    for c in col.collection_objects:
        c.light_linking.link_state = "EXCLUDE"
    ob.light_linking.blocker_collection = col
    return ob


# ------------------------------------------------------------------ 비행선
def airship(name, x, y, z, s, yaw=0.0, cols=("#f6e6c4", "#e8745c"), trim="#c9973f", hull="#8a5a3a", ph=0.0, dz=0.5, dx=0.0):
    """통통한 비행선 (길이 약 13*s, 머리는 +x). 넓은 색 줄무늬 주머니, 둥근 곤돌라, 꼬리 날개 셋, 도는 바람개비."""
    N = 40
    prof = lambda t: 3.3 * math.sin(math.pi * min(1.0, max(0.0, t)) ** 0.88) ** 0.62             # noqa: E731
    ring = lambda t: [(-6.5 + 13.0 * t, prof(t) * math.cos(TAU * i / 44), prof(t) * math.sin(TAU * i / 44)) for i in range(44)]      # noqa: E731
    B = SB(name)
    cuts = (0.004, 0.14, 0.32, 0.50, 0.68, 0.86, 0.996)
    for j, (a, b) in enumerate(zip(cuts, cuts[1:])):
        K.loft(B, [ring(a + (b - a) * i / 10) for i in range(11)], P(cols[j % 2], 0.7, 0.2), cap0=j == 0, cap1=j == 5)
    K.ball(B, (6.42, 0, 0), 0.42, 0.7, 0.7, P(trim, 0.45, 0.45), 24, 14)
    fin = P(cols[1], 0.7, 0.2)
    for a in (90.0, 210.0, 330.0):                                         # 꼬리 날개
        u, v = math.cos(math.radians(a)), math.sin(math.radians(a))
        rows = []
        for q, x0, x1, th in ((1.4, -6.0, -2.9, 0.26), (2.8, -6.7, -3.7, 0.24), (4.0, -7.3, -4.9, 0.2), (4.35, -7.1, -5.4, 0.1)):
            rows.append([(xx, q * u - e * v, q * v + e * u) for xx, e in ((x0, 0.0), (x0 + 0.3, th), (x1 - 0.5, th), (x1, 0.0), (x1 - 0.5, -th), (x0 + 0.3, -th))])
        K.loft(B, rows, fin)
    h = P(hull, 0.65, 0.22)
    K.loft(B, [K.oval(0.3, 0.0, zz, rx, ry, 36) for zz, rx, ry in ((-5.35, 0.9, 0.4), (-5.25, 1.5, 0.75), (-4.9, 2.0, 1.02), (-4.2, 2.15, 1.1), (-4.05, 2.15, 1.1))], h)
    K.loft(B, [K.oval(0.3, 0.0, zz, rx, ry, 36) for zz, rx, ry in ((-4.1, 2.32, 1.26), (-3.8, 2.32, 1.26))], P(trim, 0.45, 0.45))
    K.loft(B, [K.oval(0.5, 0.0, zz, rx, ry, 36) for zz, rx, ry in ((-3.9, 1.5, 0.8), (-2.6, 1.5, 0.8))], P("#f6e2b8", 0.7, 0.15))
    for xx in (-0.35, 0.5, 1.35):
        for sd in (-1, 1):
            K.cyl(B, (xx, sd * 0.5, -3.42), (0, sd, 0), 0.29, 0.44, K.glow("#ffd98a", 1.3), sides=20)
    for xx in (-1.45, 2.05):
        for sd in (-1, 1):
            K.capsule(B, (xx, sd * 0.85, -4.0), (xx * 1.15, sd * 1.35, -2.3), 0.11, h, 10)
    obs = A.done(B, 48)
    G = SB(name + "_prop")
    K.cyl(G, (0.7, 0, 0), (-1, 0, 0), 0.24, 0.9, P(trim, 0.45, 0.45), sides=18)
    for i in range(3):
        a = TAU * i / 3
        rows = [[(e1, q * math.cos(a) - e2 * math.sin(a), q * math.sin(a) + e2 * math.cos(a)) for e1, e2 in ((0.07, -w), (0.12, 0.0), (-0.02, w), (-0.09, 0.0))] for q, w in ((0.1, 0.12), (0.6, 0.3), (1.2, 0.32), (1.5, 0.16))]
        K.loft(G, rows, P("#7a4a30", 0.6, 0.25))
    pr = A.done(G, 40)
    root = S._link(bpy.data.objects.new(name + "_root", None))
    root.location, root.rotation_euler, root.scale = (x, y, z), (0, 0, math.radians(yaw)), (s, s, s)
    for o in obs + pr:
        o.parent = root
    for o in pr:
        o.location = (-2.15, 0.0, -4.55)
        drive(o, "rotation_euler", "frame*2*pi/48", 0)
    bob([root], dz, ph, dx)
    return root


# ------------------------------------------------------------------ 구름을 뚫는 나무
def giant_tree(name, x, y, h, r, bark, leaves, rng, lean=0.0, cl=None):
    """아주 커다란 나무: 뿌리가 벌어진 골 진 줄기, 굵은 가지, 우산처럼 넓은 잎 지붕. h = 잎 지붕 가운데 높이, r = 줄기 반지름."""
    B = SB(name)
    rows, n = [], 48
    ph = rng.uniform(0, 6.28)
    cx = lambda t: x + lean * math.sin(t * math.pi * 0.9) + 0.0 * t                              # noqa: E731
    for i in range(25):
        t = i / 24
        q = r * (0.62 + 0.9 * math.exp(-t * 11.0) + 0.38 * (1 - t))
        g = 0.05 + 0.2 * math.exp(-t * 9.0)
        rows.append([(cx(t) + q * (1 + g * math.cos(7 * a + ph + 1.2 * t)) * math.cos(a), y + q * (1 + g * math.cos(7 * a + ph + 1.2 * t)) * math.sin(a), -3.0 + (h + 3.0) * t)
                     for a in (TAU * k / n for k in range(n))])
    K.loft(B, rows, bark)
    for i in range(6):                                                     # 굵은 가지
        a, t = ph + TAU * i / 6 + rng.uniform(-0.2, 0.2), rng.uniform(0.62, 0.74)
        L = r * rng.uniform(3.4, 4.2)
        p = [(cx(t) + L * q * math.cos(a), y + L * q * 0.7 * math.sin(a), h * t + (h * 0.3) * q ** 1.25) for q in (0.0, 0.35, 0.7, 1.0)]
        W.tube(B, p, r * 0.24, bark, 16, 6)
    B.build()
    G = SB(name + "_l")
    pts = [(0, 0, 1.2, 2.6)]
    for m, d, dz, q in ((8, 4.0, -0.4, 1.75), (7, 2.5, 0.75, 1.85), (5, 1.4, 2.3, 1.6)):
        b = rng.uniform(0, 6.28)
        for i in range(m):
            a = b + TAU * i / m + rng.uniform(-0.15, 0.15)
            pts.append((d * math.cos(a), 0.7 * d * math.sin(a), dz + rng.uniform(-0.25, 0.25), q * rng.uniform(0.88, 1.12)))
    for i, (dx, dy, dz, q) in enumerate(pts):
        K.ball(G, (cx(1.0) + dx * r, y + dy * r, h + dz * r), q * r, q * r, 0.78 * q * r, leaves[i % len(leaves)], 32, 18)
    G.build()
    if cl:                                                                 # 줄기를 감싼 구름 띠
        for j, (t, w) in enumerate(((0.55, 1.0), (0.66, 0.72))):
            C = SB(name + "_c%d" % j)
            for i in range(9):
                u = -1 + 2 * i / 8
                q = r * w * (1.45 - 0.75 * abs(u)) * rng.uniform(0.9, 1.1)
                K.ball(C, (cx(t) + (0.9 if j else -0.6) * r + u * 4.6 * r * w, y + r * (2.0 - 0.6 * u * u), h * t + 0.35 * q), q * 1.25, q, q * 0.8, cl, 28, 16)
            K.ball(C, (cx(t) + (0.9 if j else -0.6) * r, y + r * 1.9, h * t), 5.4 * r * w, r * 1.1, r * 0.5 * w, cl, 40, 16)
            bob(C.build(shadows=False), 0.25, 1.4 * j + ph, 0.8)


# ------------------------------------------------------------------ 떠 있는 바위 섬
def sky_isle(name, x, y, z, R, rng, rock, grass, trees=(), wood=None, leaves=None, ph=0.0):
    """떠 있는 바위 섬: 위는 풀밭, 아래는 층 진 바위가 뾰족하게 모임. 나무 [(dx, dy, 크기)]."""
    n, B = 40, SB(name)
    a1, a2 = rng.uniform(0, 6.28), rng.uniform(0, 6.28)
    f = lambda a: 1 + 0.1 * math.cos(3 * a + a1) + 0.06 * math.cos(5 * a + a2)                     # noqa: E731
    rk = [(0.06, -1.5), (0.2, -1.32), (0.3, -1.02), (0.48, -0.9), (0.56, -0.62), (0.76, -0.5), (0.84, -0.26), (0.97, -0.16), (0.98, -0.04)]
    K.loft(B, [[(R * q * f(a + 1.4 * zz) * math.cos(a), R * 0.8 * q * f(a + 1.4 * zz) * math.sin(a), R * zz) for a in (TAU * k / n for k in range(n))] for q, zz in rk], rock)
    K.loft(B, [[(R * q * f(a) * math.cos(a), R * 0.8 * q * f(a) * math.sin(a), R * zz) for a in (TAU * k / n for k in range(n))]
               for q, zz in ((0.9, -0.16), (1.04, -0.14), (1.09, -0.04), (1.05, 0.05), (0.85, 0.1), (0.5, 0.15), (0.05, 0.17))], grass)
    obs = A.done(B, 50)
    for i, (dx, dy, s) in enumerate(trees):
        T = "%s_t%d" % (name, i)
        F.round_tree(T, dx, dy, R * 0.1, s, wood, leaves, rng)
        obs += [o for o in bpy.context.scene.objects if o.name.startswith(T)]
    root = S._link(bpy.data.objects.new(name + "_root", None))
    root.location = (x, y, z)
    for o in obs:
        o.parent = root
    bob([root], 0.3, ph)
    return root


def boulder(B, x, y, z, s, m, rng):
    """둥글넓적한 바위 하나."""
    n, a1 = 28, rng.uniform(0, 6.28)
    f = lambda a, k: 1 + 0.12 * math.cos(3 * a + a1 + k) + 0.07 * math.cos(5 * a - a1)              # noqa: E731
    K.loft(B, [[(x + s * q * f(a, zz) * math.cos(a), y + s * 0.85 * q * f(a, zz) * math.sin(a), z + s * zz) for a in (TAU * k / n for k in range(n))]
               for q, zz in ((1.0, -0.3), (1.05, 0.0), (1.05, 0.22), (0.97, 0.48), (0.82, 0.69), (0.58, 0.85), (0.3, 0.94), (0.05, 0.96))], m)
