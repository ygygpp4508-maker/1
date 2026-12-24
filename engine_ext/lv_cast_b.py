# -*- coding: utf-8 -*-
"""32편 "레벨이 거꾸로 내려가는 용사" 인물 둘째 묶음: 마왕, 힘을 잃고 작아진 마왕, 가온이 구해 준 사람 10명.
완전 오리지널, 전부 자체 디자인·직접 모델링(상업용 OK). 실제 게임·애니·영화의 인물·로고·의상을 따르지 않음.

pk_cast(28편)의 몸·옷 칠하기·모자 틀·검사와 kw_cast_b(31편)의 둥근 갑옷 틀을 쓰고, 갈라진 돌 갑옷, 부러진 뿔 왕관, 제빵 모자를 더함. 머리는 lv_hair_b.
표정은 새로 리빌딩한 세트만 (make_faces_rb.py):
    python make_faces_rb.py <engine_root> lv:maou,extra
    python lv_cast_b.py <engine_root> [name ...]
    python lv_cast_b.py --check [name ...]
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kw_cast_b as KB  # noqa: E402
import yg_cast_b as YB  # noqa: E402
import lv_hair_b  # noqa: E402

PK = KB.PK
GP, DR, MU, CV, CL = PK.GP, PK.DR, PK.MU, PK.CV, PK.DR.CL
P, Q, BTN, prism, loft, smooth, tube = PK.P, PK.Q, PK.BTN, PK.prism, PK.loft, PK.smooth, PK.tube
ARMS, LEGS, _ss = PK.ARMS, PK.LEGS, PK._ss
DR.dr_hair = MU.mu_hair = GP.gp_hair = PK.pk_hair = lv_hair_b

STONE, STONE_HI, STONE_DK, LAVA = "#35283F", "#4B3A58", "#241A2C", "#F0643C"
CAPE, ASH, MAOU_SKIN = "#2B1A30", "#8E8896", "#C2B2CA"


# ------------------------------------------------------------------ 돌 갑옷 부품
def _fix(V, F):
    W = np.array(V)
    if sum(np.dot(W[f[0]], np.cross(W[f[1]], W[f[2]])) for f in F) < 0:
        F = [f[::-1] for f in F]
    return DR._finish(V, F)


def _flat(V, F):
    """면마다 법선이 따로인 각진 돌 느낌."""
    V, W, N, G = [np.array(v, float) for v in V], [], [], []
    vol = sum(np.dot(V[f[0]], np.cross(V[f[1]], V[f[2]])) for f in F)
    for f in F:
        f = f if vol >= 0 else f[::-1]
        n = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]])
        if np.linalg.norm(n) < 1e-9:
            continue
        o = len(W)
        W += [V[i] for i in f]
        N += [n / np.linalg.norm(n)] * 3
        G.append([o, o + 1, o + 2])
    return DR._finish(W, G, N)


CHEST = [(-0.72, 0.88, 0.4), (-0.72, 1.06, 0.74), (-0.62, 1.09, 0.8), (-0.3, 1.1, 0.88), (0.1, 1.12, 0.94), (0.45, 1.12, 0.93), (0.74, 1.1, 0.84), (0.88, 1.06, 0.74), (0.88, 0.88, 0.4)]
CP = 5.0                                                        # 가슴판 모서리 둥근 정도


def chest_plate():
    return KB._barrel(CHEST, p=CP)


def chest_z(x, y):
    """가슴판 앞면의 z."""
    r = CHEST[1:-1]
    rx, rz = (np.interp(y, [q[0] for q in r], [q[i] for q in r]) for i in (1, 2))
    return -rz * (1 - min(0.98, abs(x) / rx) ** CP) ** (1 / CP)


def crack(pts, zf, w=0.1, up=0.05, down=0.06, taper=(0.25, 0.25), side=0):
    """갈라진 틈: 꺾은선을 따라가는 굵은 띠. 겉면에서 up 만큼 떠 있고 down 만큼 묻힘. zf(x, y) -> 앞면 z.
    side: 0 앞면, +1/-1 이면 옆면(x)으로 눕힘 (pts 의 x 를 z 로 씀)."""
    P = [np.array(p, float) for p in pts]
    L = np.cumsum([0] + [np.linalg.norm(b - a) for a, b in zip(P[:-1], P[1:])])
    n = max(8, int(L[-1] / 0.045))
    at = lambda s: np.array([np.interp(s, L, [p[i] for p in P]) for i in (0, 1)])
    ss = sorted(set(list(np.linspace(0, L[-1], n)) + list(L)))
    ss = [s for i, s in enumerate(ss) if i == 0 or s - ss[i - 1] > 1e-4]
    V, F = [], []
    for s in ss:
        d = at(min(L[-1], s + 0.03)) - at(max(0, s - 0.03))
        d /= np.linalg.norm(d)
        m = np.array([-d[1], d[0]])
        t = s / L[-1]
        k = w / 2 * min(1.0, taper[0] + (1 - taper[0]) * t / 0.25, taper[1] + (1 - taper[1]) * (1 - t) / 0.25)
        c = at(s)
        a, b = c + m * k, c - m * k
        V += [(a[0], a[1], zf(*a) - up), (b[0], b[1], zf(*b) - up), (b[0], b[1], zf(*b) + down), (a[0], a[1], zf(*a) + down)]
    q = len(ss)
    for i in range(q - 1):
        for j in range(4):
            a, b = i * 4 + j, i * 4 + (j + 1) % 4
            F += [[a, b, b + 4], [a, b + 4, a + 4]]
    e = (q - 1) * 4
    F += [[0, 2, 1], [0, 3, 2], [e, e + 1, e + 2], [e, e + 2, e + 3]]
    if side:
        V = [(side * -v[2], v[1], v[0]) for v in V]
    return _fix(V, F)


def chest_cracks():
    c = lambda p, w=0.11, **k: crack(p, chest_z, w, **k)
    return DR.join(c([(0.08, 0.72), (-0.06, 0.5), (0.12, 0.3), (-0.04, 0.06), (0.1, -0.18), (0.0, -0.46)], 0.13, up=0.075),
                   c([(0.1, 0.3), (0.34, 0.4), (0.5, 0.28), (0.72, 0.36)], up=0.035, taper=(1, 0.2)), c([(-0.03, 0.07), (-0.28, -0.02), (-0.42, 0.14), (-0.68, 0.06)], up=0.035, taper=(1, 0.2)),
                   c([(0.08, -0.17), (0.32, -0.26), (0.44, -0.44)], 0.1, up=0.035, taper=(1, 0.2)))


def pauldron(sx):
    """큰 어깨판: 두 겹의 돌판. 몸통에서 떨어지게 바깥으로 치우침."""
    o = lambda m, dx: dict(m, verts=[[v[0] + sx * dx, v[1], v[2]] for v in m["verts"]])
    return o(KB._barrel([(0.42, 0.4, 0.4), (0.42, 0.72, 0.78), (0.52, 0.78, 0.84), (0.8, 0.78, 0.84), (1.02, 0.7, 0.76), (1.2, 0.55, 0.6), (1.32, 0.32, 0.36), (1.35, 0.1, 0.1)], p=4.0), 0.36)


def pauldron_low(sx):
    m = KB._barrel([(0.1, 0.35, 0.4), (0.1, 0.63, 0.68), (0.16, 0.67, 0.72), (0.4, 0.69, 0.74), (0.52, 0.69, 0.74), (0.52, 0.35, 0.4)], p=4.0)
    return dict(m, verts=[[v[0] + sx * 0.27, v[1], v[2]] for v in m["verts"]])


def _spike(c, d, L, r, tip=0.04, nv=6, bend=(0, 0, 0), n=5, broken=False, seed=0):
    """육각 돌 뿔. broken: 끝이 비스듬히 부러져 뭉툭함."""
    c, d, bend = np.array(c, float), np.array(d, float), np.array(bend, float)
    d /= np.linalg.norm(d)
    s = np.cross(d, [0, 0, 1.0] if abs(d[2]) < 0.9 else [1.0, 0, 0])
    s /= np.linalg.norm(s)
    u = np.cross(d, s)
    V, F = [], []
    for i in range(n):
        t = i / (n - 1)
        q = r + (tip - r) * t
        for k in range(nv):
            a = 2 * math.pi * (k + 0.5) / nv
            e = (0.1 * math.cos(a + 0.7 + seed) + (0.05 if k % 2 else -0.04)) if broken and i == n - 1 else 0
            V.append(c + d * (L * t + e) + bend * t * t + (s * math.cos(a) + u * math.sin(a)) * q)
    for i in range(n - 1):
        for k in range(nv):
            a, b = i * nv + k, i * nv + (k + 1) % nv
            F += [[a, b, b + nv], [a, b + nv, a + nv]]
    for i in (0, n - 1):
        m = len(V)
        V.append(np.mean(V[i * nv:i * nv + nv], axis=0) + (d * (0.03 if i else 0)))
        for k in range(nv):
            a, b = i * nv + k, i * nv + (k + 1) % nv
            F.append([a, b, m] if i else [b, a, m])
    return _flat(V, F)


def pauldron_horns(sx):
    return DR.join(_spike((sx * 0.68, 1.05, 0.0), (sx * 0.75, 1, 0), 0.62, 0.21, bend=(0, 0.12, 0)), _spike((sx * 0.95, 0.78, -0.02), (sx, 0.42, 0), 0.4, 0.17, 0.09, broken=True))


def pauldron_crack(sx):
    zf = lambda x, y: -0.84 * (1 - min(0.97, abs(x - sx * 0.36) / 0.78) ** 4) ** 0.25 * float(np.interp(y, (0.52, 0.8, 1.02, 1.2), (1, 1, 0.905, 0.72)))
    return DR.join(crack([(sx * (0.36 + a), y) for a, y in ((-0.42, 0.98), (-0.2, 0.8), (0.04, 0.9), (0.2, 0.64), (0.46, 0.7))], zf, 0.11))


CROWN_R = 0.5


def crown_band(y0=0.6, R=CROWN_R, h=0.2, cy=0.0, cz=0.03):
    """돌 왕관의 띠 (모서리를 굴린 고리)."""
    p = [(R - 0.09, y0), (R + 0.06, y0), (R + 0.09, y0 + 0.03), (R + 0.09, y0 + h - 0.03), (R + 0.06, y0 + h), (R - 0.06, y0 + h), (R - 0.09, y0 + h - 0.03), (R - 0.09, y0)]
    return YB._revolve(p, 80, 0.0, (0, cy, cz))


HORNS = ((0, 0.30, 0.135, 1), (-42, 0.66, 0.15, 0), (42, 0.42, 0.15, 1), (-88, 0.46, 0.14, 0), (88, 0.6, 0.14, 0), (-140, 0.36, 0.13, 1), (140, 0.44, 0.13, 0))


def crown_horns(y0=0.68, R=CROWN_R, cz=0.03):
    """왕관에서 솟은 뿔 모양 돌 일곱. 셋은 부러져 뭉툭함."""
    out = []
    for i, (a, L, r, br) in enumerate(HORNS):
        q = math.radians(a)
        d = np.array([math.sin(q), 0, -math.cos(q)])
        out.append(_spike(d * (R - 0.02) + [0, y0, cz], d * 0.42 + [0, 1, 0], L, r, 0.1 if br else 0.03, bend=-d * 0.14 * (0 if br else 1), broken=bool(br), seed=i))
    return DR.join(*out)


def crown_crack(y0=0.6, R=CROWN_R, cz=0.03):
    zf = lambda x, y: cz - math.sqrt(max(0.01, (R + 0.09) ** 2 - x * x))
    return crack([(-0.2, y0 + 0.06), (-0.08, y0 + 0.14), (0.05, y0 + 0.06), (0.2, y0 + 0.14)], zf, 0.07, 0.045, 0.05)


def crown_meshes():
    return [("Head", crown_band, STONE_HI, "grass"), ("Head", crown_horns, STONE, "grass"), ("Head", crown_crack, LAVA, "grass")]


def maou_cape(L=3.86, flare=0.62, z0=1.0):
    """바닥까지 오는 짙은 망토. 팔이 지나가는 높이까지는 몸 폭 안쪽, 그 아래에서 넓어짐. 아랫단은 크게 찢긴 톱니."""
    nu, nv, th = 60, 44, 0.09
    tooth = lambda u: abs(((u + 1) * 2.5) % 1.0 - 0.5) * 2           # 큰 이 다섯
    V, F = [], []
    for sd in (0, 1):
        for j in range(nv + 1):
            t = j / nv
            for i in range(nu + 1):
                u = 2 * i / nu - 1
                y = 0.92 - L * t * (1 - 0.055 * tooth(u) * _ss(t, 0.5, 1.0))
                w = 0.9 + 0.08 * _ss(t, 0.0, 0.2) + 0.62 * _ss(-y, 1.0, 2.7)
                amp = 0.08 * _ss(t, 0.1, 0.8)
                z = z0 + flare * t ** 1.6 + amp * (1 + math.cos(4 * math.pi * u + 0.6)) - 0.05 * u * u * (1 - t)
                V.append((w * u, y, z + (th if sd == 0 else 0)))
    s, B = nu + 1, (nu + 1) * (nv + 1)
    for j in range(nv):
        for i in range(nu):
            a = j * s + i
            F += [[a, a + s, a + s + 1], [a, a + s + 1, a + 1], [B + a, B + a + s + 1, B + a + s], [B + a, B + a + 1, B + a + s + 1]]
        for a, fl in ((j * s, 0), (j * s + nu, 1)):
            q = [[a, B + a, B + a + s], [a, B + a + s, a + s]]
            F += [f[::-1] for f in q] if fl else q
    for i in range(nu):
        for a, fl in ((i, 1), (nv * s + i, 0)):
            q = [[a, B + a, B + a + 1], [a, B + a + 1, a + 1]]
            F += [f[::-1] for f in q] if fl else q
    return _fix(V, F)


def cape_yoke():
    """망토가 어깨에 걸린 두툼한 목 둘레 (앞은 가슴판 위, 뒤는 망토 윗단을 덮음)."""
    return DR.ring_tube(lambda a: np.array([1.0 * math.sin(a), 0.99 + 0.06 * (0.5 - 0.5 * math.cos(a)), (-0.74 if math.cos(a) > 0 else -0.98) * math.cos(a)]),
                        lambda a, b: (0.16, 0.17), nu=96)


def maou(cape=(3.86, 0.62), skirt=-0.55):
    ex = [("Torso", [(0, -0.88, 0, 2.24, 0.26, 1.56)], STONE_DK)] + DR.skirt_tail(CAPE, STONE_DK, skirt)
    me = [("Torso", chest_plate, STONE, "grass"), ("Torso", chest_cracks, LAVA, "grass"), ("Torso", cape_yoke, STONE_HI, "grass"),
          ("Torso", lambda: maou_cape(*cape), CAPE, "grass"), ("Torso", lambda: lv_hair_b.mane_fall(-1.07, 1.3), ASH, "hair"),
          ("Torso", lambda: _spike((0, -0.88, -0.7), (0, 0, -1), 0.24, 0.25, 0.15), STONE_HI, "grass")]
    for l, sx in zip(LEGS, (-1, 1)):                                    # 허벅지 돌판 + 돌 장화
        ex += [(l, [(sx * 0.07, 0.42, -0.68, 0.84, 0.86, 0.2)], STONE), (l, [(0, -0.72, 0, 1.18, 0.44, 1.2)], STONE), (l, [(0, -0.46, 0, 1.3, 0.16, 1.32)], STONE_HI)]
        me.append((l, (lambda sx=sx: crack([(sx * 0.07 + sx * a, y) for a, y in ((-0.16, 0.76), (0.08, 0.56), (-0.08, 0.36), (0.12, 0.1))], lambda x, y: -0.78, 0.1)), LAVA, "grass"))
    for a, sx in zip(ARMS, (-1, 1)):                                    # 어깨판 + 팔 돌판
        ex += [(a, [(sx * 0.03, -0.42, 0, 1.18, 0.56, 1.2)], STONE), (a, [(sx * 0.03, -0.13, 0, 1.28, 0.14, 1.32)], STONE_HI), (a, [(sx * 0.03, -0.72, 0, 1.28, 0.14, 1.32)], STONE_HI)]
        me += [(a, (lambda sx=sx: pauldron(sx)), STONE, "grass"), (a, (lambda sx=sx: pauldron_low(sx)), STONE_HI, "grass"), (a, (lambda sx=sx: pauldron_horns(sx)), STONE_HI, "grass"),
               (a, (lambda sx=sx: pauldron_crack(sx)), LAVA, "grass"),
               (a, (lambda sx=sx: crack([(sx * -0.3, -0.24), (sx * -0.06, -0.42), (sx * 0.14, -0.32), (sx * 0.36, -0.56)], lambda x, y: -0.6, 0.1)), LAVA, "grass")]
    return Q(MAOU_SKIN, ("ash_mane", ASH), 321, 1.75, ex, me + crown_meshes(), ((-2, STONE_DK),), 0.75, kind="old", main=STONE_DK, belt=STONE_DK, arm=STONE_DK, sleeve=-2)


# ------------------------------------------------------------------ 작아진 마왕
def baker_cap(c=(0.0, 0.0, 0.03)):
    """머리에 얹은 작은 제빵 모자: 곧은 띠 + 봉긋하게 부푼 윗부분 (굵은 주름 여덟)."""
    band = YB._revolve([(0.3, 0.6), (0.44, 0.6), (0.47, 0.63), (0.47, 0.83), (0.44, 0.86), (0.3, 0.86), (0.3, 0.6)], 72, 0.0, c)
    prof = [(0.3, 0.82), (0.44, 0.82), (0.55, 0.9), (0.6, 1.0), (0.57, 1.11), (0.45, 1.19), (0.25, 1.23), (0.0, 1.24)]
    m = YB._revolve(prof, 96, 0.0, (0, 0, 0))
    V = []
    for x, y, z in m["verts"]:
        k = 1 + 0.045 * math.cos(8 * math.atan2(x, -z)) * _ss(math.hypot(x, z), 0.2, 0.5)
        V.append((x * k + c[0] + 0.05 * _ss(y, 0.85, 1.2), y, z * k + c[2]))
    return band, DR._finish(V, m["faces"])


def maou_small():
    BLACK, BLACK_D, CREAM, CREAM_D = "#322B3A", "#241E2B", "#F7E9CC", "#E4CFA6"
    ex = CL.apron(CREAM, CREAM_D)[:2] + [(l, [(0, 0.44, -0.6, 0.94, 0.92, 0.24)], CREAM) for l in LEGS] + DR.cuffs(ARMS, -0.42, 0.22, "#4A4056", 1.16)
    ex += [("Torso", [(0, -0.52, 0.0, 2.12, 0.2, 1.22)], CREAM_D)]
    me = [("Head", (lambda i=i: baker_cap()[i]), col, "grass") for i, col in enumerate(("#F2E6D0", "#FFFBF0"))]
    me += [("Torso", lambda: DR.ring_tube(DR._neck_path(0.7, 0.58, 0.98, 1.05), lambda a, b: (0.14, 0.15)), LAVA, "plain"),
           ("Torso", lambda: DR.ball((0, 0.86, -0.76), (0.13, 0.12, 0.1), 24, 16), LAVA, "plain"),
           ("Torso", lambda: lv_hair_b.mane_fall(-0.84, 0.86, 0.62, 3222, 0.62), ASH, "hair")]
    return Q(MAOU_SKIN, ("ash_mane", ASH), 321, 0.60, ex, me, ((-0.7, BLACK_D), (-0.9, "#4A3226"), (-2, "#2A1D17")), 0.75, kind="old", main=BLACK, belt=BLACK_D, arm=BLACK, sleeve=-0.42)


# ------------------------------------------------------------------ 구해 준 사람들
def book(arm="Left Arm", cover="#8E3B46", clasp="#E2B24A"):
    """손에 든 두꺼운 책: 표지 두 장 + 책등 + 속지 + 굵은 책갈피 (글자 없음)."""
    return [(arm, [(0, -0.78, -0.62, 0.98, 1.16, 0.1), (0, -0.78, -0.98, 0.98, 1.16, 0.1), (-0.5, -0.78, -0.8, 0.12, 1.08, 0.56)], cover),
            (arm, [(0.0, -0.78, -0.8, 0.86, 1.04, 0.28)], "#F5ECD6"), (arm, [(0.0, -0.78, -1.04, 0.42, 0.42, 0.08)], clasp)]


def satchel(col, dark, sx=1):
    """옆으로 멘 가방: 엉덩이 앞쪽의 도톰한 주머니 + 덮개."""
    return [("Torso", [(sx * 0.58, -0.78, -0.72, 0.74, 0.62, 0.4)], col), ("Torso", [(sx * 0.58, -0.6, -0.76, 0.82, 0.32, 0.46)], dark)]


def strap(col, sx=1):
    """가슴을 비스듬히 가로지르는 굵은 가방끈."""
    return ("Torso", lambda: prism([(-sx * 0.94, 0.98), (-sx * 0.64, 0.98), (sx * 0.62, -0.6), (sx * 0.32, -0.6)], -0.58, -0.44), col, "plain")


def leaves(cx=0.58, cy=-0.42):
    """가방 위로 삐져나온 약초 잎 (도톰한 잎 다섯)."""
    out = []
    for i, (a, L) in enumerate(((-50, 0.34), (-24, 0.44), (2, 0.5), (28, 0.42), (52, 0.32))):
        d = np.array([math.sin(math.radians(a)), math.cos(math.radians(a)), 0])
        b = np.array([cx + 0.05 * (i - 2), cy, -0.74 - 0.05 * (i % 2)])
        out.append(loft([b + d * L * t for t in np.linspace(0, 1, 9)], [0.04, 0.06, 0.085, 0.1, 0.105, 0.095, 0.075, 0.05, 0.02], 14))
    return DR.join(*out)


def scarf(rad=0.14, rx=0.7, rz=0.57):
    return lambda: DR.ring_tube(DR._neck_path(rx, rz, 0.98, 1.05), lambda a, b: (rad, rad + 0.01))


def fleece():
    """몽실몽실한 양털 깃."""
    def rad(a, b):
        k = 1 + 0.1 * math.sin(11 * a + 2 * math.sin(b)) + 0.05 * math.sin(3 * b + 4 * a)
        return 0.19 * k, 0.18 * k
    return DR.ring_tube(DR._neck_path(0.72, 0.6, 1.02, 1.09), rad, nu=110, nv=20)


def round_belly():
    """멜빵바지 앞뒤로 둥글게 나온 배."""
    return KB._barrel([(-0.93, 0.85, 0.4), (-0.93, 1.065, 0.6), (-0.8, 1.08, 0.72), (-0.5, 1.09, 0.82), (-0.2, 1.08, 0.8), (0.04, 1.07, 0.7), (0.2, 1.065, 0.58), (0.3, 0.88, 0.4)], p=8.0)


def dress(skin, hair, seed, height, main, dark, inner, hem_y=-0.5, extras=(), meshes=(), light=0.4, legs=None, sleeve=-0.62):
    return Q(skin, hair, seed, height, DR.skirt_tail(main, dark, hem_y) + DR.cuffs(ARMS, sleeve + 0.06, 0.2, inner, 1.16) + list(extras), list(meshes),
             legs or ((-0.62, main), (-0.76, "#EDE4D2"), (-2, "#5A3A28")), light, kind="vest", main=main, inner=inner, belt=dark, arm=main, sleeve=sleeve)


def _legs(pants, boot="#4A3226", y=-0.5):
    return ((y, pants), (-0.9, boot), (-2, "#2A1D17"))


def knight():
    """성에 갇혔던 기사: 투구 없이 은회색 가슴판, 빛바랜 푸른 옷자락."""
    S, SH, SD, B, BD = "#A7B2BD", "#CBD4DB", "#77838F", "#4C6C94", "#37506F"
    ex = DR.skirt_tail(B, BD, -0.05) + [("Torso", [(0, -0.86, 0, 2.2, 0.22, 1.36)], "#5A3E2C")] + DR.cuffs(ARMS, -0.36, 0.44, S, 1.16) + DR.cuffs(ARMS, -0.1, 0.14, SD, 1.26)
    for l in LEGS:
        ex += [(l, [(0, -0.62, 0, 1.14, 0.46, 1.14)], S), (l, [(0, -0.38, 0, 1.24, 0.16, 1.24)], SD)]
    me = [("Torso", KB.breastplate, S, "grass"), ("Torso", lambda: prism([(-0.13, 0.62), (0.13, 0.62), (0.13, -0.5), (0.0, -0.62), (-0.13, -0.5)], -0.96, -0.74), SH, "grass"),
          ("Torso", scarf(0.18, 0.66, 0.5), B, "plain"), ("Torso", lambda: DR.ball((0, -0.86, -0.7), (0.17, 0.14, 0.09), 24, 16), "#E2B24A", "grass")]
    for a in ARMS:
        me += [(a, (lambda: KB.shoulder(1)), S, "grass"), (a, (lambda: KB.shoulder_rim(1)), SD, "grass")]
    return Q("#EDC29C", ("quiff_back", "#A9713F"), 349, 1.04, ex, me, ((-0.4, BD), (-0.9, SD), (-2, "#3A424C")), 0.5, kind="old", main=B, belt="#5A3E2C", arm=B, sleeve=-0.72)


VILLAGERS = {
    # 0 늪지기 아저씨: 이끼색 두꺼운 웃옷, 허벅지까지 오는 장화, 챙 넓은 모자
    "lv_vil0": dict(Q("#D7A27A", ("dad_beard_hat", "#5A4A3A"), 340, 1.0, DR.cuffs(ARMS, -0.56, 0.2, "#4B5A36", 1.16) + DR.cuffs(LEGS, 0.36, 0.22, "#8A6B3C", 1.14) + [("Torso", [(s * 0.55, -0.4, -0.55, 0.6, 0.5, 0.2)], "#4B5A36") for s in (-1, 1)],
                      [("Torso", scarf(), "#C98A3A", "plain")], ((0.36, "#4E4A40"), (-0.9, "#6B5230"), (-2, "#33281A")), 0.6, kind="old", main="#66774A", belt="#4B5A36", arm="#66774A", sleeve=-0.68), pkhat=("wide", "#7C7048", "#4B4630")),
    # 1 고개 넘던 상인 아주머니: 머릿수건, 살구색 긴 옷, 담요를 얹은 큰 배낭
    "lv_vil1": dict(dress("#EDBE97", ("soft_bun", "#7E3F2C"), 341, 0.96, "#D98B5F", "#A9603C", "#F6E8CE", -0.56,
                          [("Torso", CV.backpack(), "#7A5536"), ("Torso", CV.backpack_pocket(), "#5C3E27"), ("Torso", CV.pack_straps(), "#5C3E27")], [("Torso", YB.pack_roll, "#3F8A8C", "grass")]), pkhat=("band", "#3F8A8C", "#2E6A6C")),
    # 2 목동 소년: 밀색 곱슬머리, 양털 깃 조끼
    "lv_vil2": Q("#F3CBA6", ("cloud_curl", "#D9A95C"), 342, 0.75, [("Torso", [(0, 0.0, 0, 2.1, 1.7, 1.18)], "#F1E8D6"), ("Torso", [(0, -0.8, 0, 2.18, 0.24, 1.28)], "#8A5C38")] + DR.cuffs(ARMS, -0.3, 0.2, "#5F8FB0", 1.14),
                 [("Torso", fleece, "#FFFBF0", "plain")], _legs("#7A6A4C", "#8A5C38", -0.62), 0.3, kind="old", main="#7FB0CE", belt="#8A5C38", arm="#7FB0CE", sleeve=-0.36),
    # 3 약초 캐는 할아버지: 흰 수염, 쑥색 긴 옷, 잎이 삐져나온 가방
    "lv_vil3": KB.robe("#E6B98F", ("dad_beard", "#EDEBE4"), 361, 0.92, "#8FA98A", "#5F7C5E", "#F1E7CF", "#7A5536", "#6E6350", "#5C4432",
                       DR.skirt_tail("#8FA98A", "#5F7C5E", -0.5) + DR.cuffs(ARMS, -0.58, 0.2, "#5F7C5E", 1.16) + satchel("#A8703F", "#7F4F2A"), [strap("#7F4F2A"), ("Torso", leaves, "#4E9A4A", "grass")], 0.25),
    # 4 양 갈래 머리 소녀: 딸기빛 머리, 개나리색 원피스에 흰 앞치마
    "lv_vil4": dress("#F8D8BC", ("low_twins", "#D9785C"), 344, 0.68, "#EDBE52", "#C4922F", "#FFFFFF", -0.3, CL.apron("#FFF8EA", "#F0DFC0")[:2] + [(l, [(0, 0.5, -0.6, 0.9, 0.8, 0.24)], "#FFF8EA") for l in LEGS],
                     [("Torso", scarf(0.12, 0.66, 0.55), "#FFF8EA", "plain")], 0.35, ((-0.36, "#C4922F"), (-0.52, "skin"), (-0.76, "#FFFFFF"), (-2, "#A8443C")), -0.3),
    # 5 대장장이: 검은 머리와 뻗친 수염, 걷어붙인 팔, 가죽 앞치마, 두꺼운 장갑
    "lv_vil5": Q("#C98F64", ("wire_beard", "#2F2A2E"), 345, 1.05, CL.apron("#7A4B2C", "#5E3820") + DR.cuffs(ARMS, 0.24, 0.24, "#B9B0A2", 1.18) + DR.cuffs(ARMS, -0.76, 0.5, "#4A3630", 1.18) + DR.cuffs(ARMS, -0.48, 0.16, "#6B4E40", 1.28),
                 (), _legs("#4A4C58"), 0.6, kind="old", main="#D3CABB", belt="#4A3226", arm="#D3CABB", sleeve=0.24),
    # 6 어부: 굵은 줄무늬 옷, 노란 비옷 모자, 노란 긴 장화
    "lv_vil6": dict(Q("#E0A67C", ("short_salt", "#9FA3A8"), 346, 1.0, DR.cuffs(ARMS, -0.3, 0.2, "#F6F1E4", 1.14) + DR.cuffs(LEGS, 0.02, 0.2, "#D99A1E", 1.16) + [("Torso", [(0, -0.86, 0, 2.12, 0.2, 1.14)], "#3E4D66")],
                      [("Torso", scarf(), "#D2553F", "plain")], ((0.02, "#3E4D66"), (-0.88, "#F2BC3A"), (-2, "#A8761A")), 0.3, kind="stripe", main="#F6F1E4", stripe="#3D6E9E", belt="#3E4D66", arm="#F6F1E4", sleeve=-0.36), pkhat=("wide", "#F2BC3A", "#D99A1E")),
    # 7 책 든 학자: 둥근 안경, 자줏빛 긴 옷, 두꺼운 책
    "lv_vil7": KB.robe("#F5D2B0", ("curtain_part", "#4A3A5E"), 347, 1.0, "#6E5A9E", "#E2C27A", "#F6EFE0", "#4A3A70", "#4A3A70", "#3A2C25",
                       DR.skirt_tail("#6E5A9E", "#4A3A70", -0.62) + DR.cuffs(ARMS, -0.52, 0.22, "#E2C27A", 1.16) + book("Left Arm", "#2F7A6B"), [("Head", KB.specs, "#7A4A2A", "grass")], 0.5),
    # 8 덩치 큰 농부: 밀짚모자, 멜빵바지, 둥근 배
    "lv_vil8": dict(Q("#DDA577", ("dad_short_hat", "#A8632F"), 348, 1.08, DR.cuffs(ARMS, -0.2, 0.2, "#6E9A4E", 1.16) + DR.cuffs(LEGS, -0.42, 0.16, "#7A5230", 1.12), [("Torso", round_belly, "#9C6B3E", "grass")],
                      _legs("#9C6B3E", "#54382A", -0.5), 0.5, kind="bib", main="#8FBF68", pants="#9C6B3E", arm="#8FBF68", sleeve=-0.26), pkhat=("wide", "#E8C46A", "#6E9A4E")),
    # 9 성에 갇혔던 기사 (투구 없음)
    "lv_vil9": knight(),
}


LV_CAST_B = {
    # 마왕: 갈라진 흑자색 돌 갑옷, 큰 어깨판, 부러진 뿔 왕관, 바닥까지 오는 망토
    "lv_maou": maou(),
    "lv_maou_sit": maou((2.32, 0.2, 1.08), -0.1),                              # 앉거나 무릎 꿇을 때: 망토가 짧아 바닥·의자를 뚫지 않음
    # 힘을 잃은 마왕: 같은 얼굴과 머리, 작은 제빵 모자, 까만 옷에 크림색 앞치마
    "lv_maou_small": maou_small(),
    **VILLAGERS,
}
PK.PK_CAST.update(LV_CAST_B)


def build(eng, name):
    PK.build(eng, name)


def check(name):
    s = LV_CAST_B[name]
    return list(DR.check_gaps(s)) + list(DR.mesh_check(name, s)) + list(DR.side_check(s)) + list(PK.hair_dig(s))


if __name__ == "__main__":
    eng = sys.argv[1]
    names = sys.argv[2:] or list(LV_CAST_B)
    if eng == "--check":
        nbad = 0
        for n in names:
            for b in check(n):
                nbad += 1
                print(n, b)
        print("check:", len(names), "cast,", nbad, "close faces")
        sys.exit(1 if nbad else 0)
    for n in names:
        build(eng, n)
