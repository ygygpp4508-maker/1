# -*- coding: utf-8 -*-
"""38편 "사기꾼 사부의 진짜 제자" 허풍과 솔이. 완전 오리지널, 전부 자체 디자인·직접 모델링(상업용 OK).
지어낸 산골 세상 옷. 실제 작품의 인물·의상·문양을 따르지 않음 (글자·상표·종교 문양 없음). 칠하기·검사는 pk_cast(28편), 천 덮개는 wl_cast(34편).
    python make_faces_rb.py <engine_root> kk:hp,sl,extra
    python kk_cast.py <engine_root> [name ...]   /   python kk_cast.py --check [name ...]

- kk_hp 허풍 (키 1.05, 표정 kk_hp_*, 구멍 난 짚신), kk_hp2 (새 남색 신발)
- kk_sl 솔이 12살 (키 0.74, 표정 kk_sl_*), kk_sl3 솔이 15살 (키 0.88)
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wl_cast as WL  # noqa: E402
import kk_hair  # noqa: E402

PK, DR, MU, GP = WL.PK, WL.DR, WL.MU, WL.GP
Q, prism, tube, loft, smooth, cloth = WL.Q, WL.prism, WL.tube, WL.loft, WL.smooth, WL.cloth
ARMS, LEGS, _ss = WL.ARMS, WL.LEGS, WL._ss
DR.dr_hair = MU.mu_hair = GP.gp_hair = PK.pk_hair = kk_hair

ASH, ASH_D = "#8C7060", "#715747"
SSUK, SSUK_D, SSUK_L = "#7E9468", "#5F7450", "#A9B98A"
MUST, MUST_D = "#D5A23A", "#A87A24"
CREAM, CREAM_D, WHITE = "#F6EAD0", "#E0CDA4", "#F7F3E8"
STRAW, STRAW_D, STRAW_L, HOLE = "#CFA65E", "#9A7438", "#E3C486", "#4A3526"
NAVY, NAVY_D = "#2C4486", "#1E2F60"
SKY, SKY_D, SKY_L = "#6FB3DC", "#4C8FBC", "#A8D4EC"
APRI, OAT, OAT_D = "#FFB277", "#A98A66", "#7F6547"
SKIN_H, SKIN_S = "#EFC8A2", "#F8D6B8"


def _side(l):
    return -1 if l == LEGS[0] else 1                             # 왼다리 = -x = 앞에서 볼 때 화면 오른쪽


def foot(l, y0, y1, w, z0, z1, col, inner):
    """발에 씌우는 상자. 안쪽 면은 다리 속에서 멈춰, 걸을 때 두 신발이 서로 파고들지 않음."""
    s = _side(l)
    return (l, [(s * (w / 2 - inner) / 2, (y0 + y1) / 2, (z0 + z1) / 2, w / 2 + inner, y1 - y0, z1 - z0)], col)


def _sq(a, y, h, n=5.0):
    s, c = math.sin(a), math.cos(a)
    k = (abs(s / h) ** n + abs(c / h) ** n) ** (-1 / n)
    return np.array([k * s, y, -k * c])


def cuff(l, y, h, r, col):
    """바지 끝을 묶은 도톰한 테. 안쪽은 다리 속으로."""
    s = _side(l)

    def f():
        m = DR.ring_tube(lambda a: _sq(a, y, h), lambda a, b: r, 96, 16)
        V = np.array(m["verts"])
        V[:, 0] = np.where(V[:, 0] * s < -0.45, -s * (0.45 + 0.02 * (np.abs(V[:, 0]) - 0.45)), V[:, 0])
        return DR._finish(V, m["faces"])
    return (l, f, col, "grass")


def flat(P, rads, k=0.5, nv=18):
    """납작하고 도톰한 띠 (앞뒤 두께를 k 배로)."""
    n = 24
    C = np.array(smooth(P, n))
    m = loft(list(C), list(np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(rads)), rads)), nv)
    V = np.array(m["verts"])
    j = np.argmin(((V[:, None, :2] - C[None, :, :2]) ** 2).sum(2), 1)
    V[:, 2] = C[j, 2] + (V[:, 2] - C[j, 2]) * k
    return DR._finish(V, m["faces"])


def rag(part, cx, cy, w, h, z0, z1, col, tilt=0.0, stitch=CREAM):
    """덧댄 천 조각: 둥근 네모 + 네 변에 굵은 땀."""
    q = []
    for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for a in (0, 30, 60, 90):
            t = math.radians(a0 + a)
            q.append((sx * (w / 2 - 0.07) + 0.07 * math.cos(t), sy * (h / 2 - 0.07) + 0.07 * math.sin(t)))
    c, s = math.cos(tilt), math.sin(tilt)
    rot = lambda x, y: (cx + c * x - s * y, cy + s * x + c * y)
    out = [(part, lambda: prism([rot(*p) for p in q], z0, z1), col, "grass")]
    L = []
    for x, y, dx, dy in ((0, h / 2, 0, 1), (0, -h / 2, 0, 1), (w / 2, 0, 1, 0), (-w / 2, 0, 1, 0)):
        L.append([rot(x - 0.06 * dx, y - 0.06 * dy) + (z0 - 0.012,), rot(x + 0.06 * dx, y + 0.06 * dy) + (z0 - 0.012,)])
    out.append((part, lambda: DR.join(*[tube(p, 0.03, False, 12) for p in L]), stitch, "grass"))
    return out


# ------------------------------------------------------------------ 신발
CT, RT = (-0.75, -0.52), (0.2, 0.34)                              # 앞코 중심 (y, z), 반지름 (y, z)


def _toe_pt(s, d, k=1.0, x=None):
    x0, x1 = x or ((-0.44, 0.6) if s > 0 else (-0.6, 0.44))
    p = np.sign(d) * np.abs(d) ** 0.55
    return np.array([(x0 + x1) / 2 + k * p[0] * (x1 - x0) / 2, CT[0] + k * RT[0] * p[1], CT[1] + k * RT[1] * p[2]])


def toe(s):
    """둥글고 도톰한 앞코."""
    m = DR.ball((0, 0, 0), 1.0, 56, 36)
    return DR._finish(np.array([_toe_pt(s, d) for d in np.array(m["verts"])]), m["faces"])


def sole(l, col, out=0.6, front=0.875, y0=-1.03, y1=-0.9, heel=0.62):
    """신발 모양을 따라가는 도톰한 밑창: 앞은 둥근 코, 뒤꿈치 모서리도 둥글고 위아래 가장자리를 굴림. out 바깥쪽 끝, front 앞 끝."""
    s = _side(l)
    x0, x1 = (-0.47, out) if s > 0 else (-out, 0.47)

    def f(m=112):
        cx, hx, zc = (x0 + x1) / 2, (x1 - x0) / 2, -0.1
        V, F = [], []
        L = [(y0, 0.035), (y0 + 0.012, 0.012), (y0 + 0.035, 0.0), (y1 - 0.035, 0.0), (y1 - 0.012, 0.012), (y1, 0.035)]
        for y, d in L:
            for i in range(m):
                a = 2 * math.pi * i / m
                c, w = math.cos(a), math.sin(a)
                n, hz = (3.4, front + zc) if w < 0 else (7.0, heel - zc)
                k = (abs(c) ** n + abs(w) ** n) ** (-1 / n)
                V.append((cx + (hx - d) * k * c, y, zc + (hz - d) * k * w))
        for j in range(len(L) - 1):
            for i in range(m):
                a, b, c, d = j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i
                F += [[a, c, b], [a, d, c]]
        lo, hi = len(V), len(V) + 1
        V += [(cx, y0, zc), (cx, y1, zc)]
        t = (len(L) - 1) * m
        for i in range(m):
            F += [[lo, i, (i + 1) % m], [hi, t + (i + 1) % m, t + i]]
        return DR._finish(np.array(V, float), F)
    return (l, f, col, "grass")


def ropes(s, lats):
    """짚신 앞코를 넘어가는 굵은 새끼줄."""
    L = []
    for q in lats:
        T = [_toe_pt(s, np.array([math.cos(t) * math.cos(q), math.sin(t) * math.cos(q), -math.sin(q)]), 1.0) for t in np.linspace(math.radians(4), math.radians(176), 40)]
        L.append(tube([p + [0, 0.012, -0.012] for p in T], 0.05, False, 14))
    return DR.join(*L)


def straw(holed=True):
    """낡은 짚신. holed 면 오른발(화면 왼쪽) 앞에 구멍이 나 발가락 셋이 쏙 나옴."""
    ex, ms = [], []
    for l in LEGS:
        s = _side(l)
        hole = holed and s > 0
        ms.append(sole(l, STRAW, out=0.57, front=0.6, y0=-0.96, y1=-0.58, heel=0.585))
        ms.append(sole(l, STRAW_D, out=0.615, front=0.87))
        ms += [(l, (lambda s=s: toe(s)), STRAW, "grass"), (l, (lambda s=s, h=hole: ropes(s, (0.02, 0.36) if h else (0.02, 0.36, 0.78))), STRAW_L, "grass")]
        ms.append(cuff(l, -0.58, 0.55, (0.075, 0.09), STRAW_L))
        if hole:
            cx, cy = 0.1, -0.745
            E = [(cx + (0.29 + 0.022 * math.cos(5 * t)) * math.cos(t), cy + (0.125 + 0.012 * math.cos(4 * t + 1)) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 60, endpoint=False)]
            ms.append((l, lambda E=E: prism(E, -0.885, -0.7), HOLE, "grass"))
            ms.append((l, lambda E=E: tube([(x, y, -0.87) for x, y in E], 0.045, True, 14), STRAW_L, "grass"))
            toes = [(-0.075, 0.1, 0.0), (0.105, 0.085, -0.008), (0.255, 0.068, -0.014)]
            ms.append((l, lambda: DR.join(*[DR.ball((cx - 0.06 + x, cy - 0.012 + d, -0.88), (r, r * 0.95, 0.13), 28, 18) for x, r, d in toes]), SKIN_H, "grass"))
    return ex, ms


def new_shoes():
    """새 남색 신발: 흰 코, 흰 밑창."""
    ex, ms = [], []
    for l in LEGS:
        s = _side(l)
        x = (-0.4, 0.56) if s > 0 else (-0.56, 0.4)

        def nose(s=s, x=x):
            m = DR.ball((0, 0, 0), 1.0, 56, 36)
            V = np.array([_toe_pt(s, d, 1.0, x) for d in np.array(m["verts"])])
            V[:, 0] = np.mean(x) + (V[:, 0] - np.mean(x)) * 0.62
            V[:, 1] = -0.72 + (V[:, 1] - CT[0]) * 0.92 + 0.06 * np.clip((-0.6 - V[:, 2]) / 0.3, 0, 1)
            V[:, 2] = -0.76 + (V[:, 2] - CT[1]) * 0.55
            return DR._finish(V, m["faces"])
        ms.append(sole(l, NAVY, out=0.57, front=0.6, y0=-0.96, y1=-0.54, heel=0.585))
        ms.append(sole(l, WHITE, out=0.605, front=0.93))
        ms += [(l, (lambda s=s: toe(s)), NAVY, "grass"), (l, nose, WHITE, "grass"), cuff(l, -0.54, 0.55, (0.075, 0.09), NAVY_D)]
    return ex, ms


# ------------------------------------------------------------------ 옷
def collar(col, z=-0.71, low=0.02, r=0.1, x=0.42, ex=-0.46):
    """가슴에서 엇갈려 여민 깃. 화면 왼쪽 깃이 위. 목 뒤는 도톰한 테."""
    a = [(x, 1.0, -0.6), (x - 0.05, 0.9, z), (0.14, 0.62, z - 0.05), (-0.2, 0.28, z - 0.055), (ex, low, z - 0.05)]
    b = [(-x, 1.0, -0.6), (-x + 0.05, 0.9, z), (-0.17, 0.66, z - 0.005), (0.0, 0.48, z + 0.01)]
    return [("Torso", lambda: flat(b, [r, r, r], 0.6), col, "grass"), ("Torso", lambda: flat(a, [r, r, r * 0.9], 0.6), col, "grass"),
            ("Torso", lambda: DR.ring_tube(DR._neck_path(0.68, 0.64, 0.96, 1.07), lambda a, b: (0.12, 0.115)), col, "grass")]


def vneck(col, z):
    return ("Torso", lambda: prism([(-0.36, 0.95), (0.36, 0.95), (0.0, 0.5)][::-1], z, -0.55), col, "grass")


def sash(col, dark, y0=-0.62, y1=-0.32, size=(1.13, 0.72), kx=0.42, L=0.62, w=0.1):
    def folds(u, v):
        b = min(max(0.0, v + 0.05 * math.sin(2 * math.pi * u)), 0.99999) * 2
        return 0, 0.0, 2 * (b - int(b)) - 1
    out = cloth("Torso", (col,), y0=y0, y1=y1, size=lambda v: size, n=8.5, cells=folds, puff=0.045, nv=30)
    k = (kx, (y0 + y1) / 2, -size[1] - 0.09)
    out.append(("Torso", lambda: DR.ball(k, (0.15, 0.17, 0.12), 32, 20), dark, "grass"))
    for dx, l_, i in ((-0.13, L, 0), (0.13, L * 0.78, 1)):
        P = [(k[0], k[1] - 0.06, k[2] - 0.01), (k[0] + 0.6 * dx, k[1] - 0.45 * l_, k[2] - 0.04 - 0.05 * i), (k[0] + dx, k[1] - l_, k[2] - 0.05 - 0.05 * i)]
        out.append(("Torso", (lambda P=P: flat(P, [0.07, w, w * 1.15], 0.42)), dark if i else col, "grass"))
    return out


def dopo():
    """낡은 쑥색 도포: 넓게 벌어진 소매, 다리를 따라 움직이는 자락, 덧댄 조각."""
    hem = lambda lim: (lambda u, v: (1 if v > lim else 0, 0.0, 0.0))
    out = cloth("Torso", (SSUK,), y0=-1.14, y1=1.045, size=lambda v: (1.08 + 0.02 * math.cos(2 * math.pi * v), 0.66 + 0.035 * math.cos(2 * math.pi * v)), n=8, nv=50)
    for l, ph in zip(LEGS, (0.0, 1.1)):
        out += cloth(l, (SSUK, SSUK_D), y0=-0.36, y1=0.98, size=lambda v: (0.6 + 0.05 * v, 0.62 + 0.14 * v), n=5, fold=0.026, kf=7, cells=hem(0.9), phase=ph)
    for a, ph in zip(ARMS, (0.0, 1.7)):
        out += cloth(a, (SSUK, SSUK_D), y0=-0.6, y1=1.11, size=lambda v: (0.6 + 0.13 * v * v, 0.6 + 0.19 * v * v), n=4.5, nv=44, fold=0.016, kf=6, cells=hem(0.88), phase=ph)
    out.append(vneck(WHITE, -0.745))
    out += collar(SSUK_D, z=-0.73, low=-0.22)
    out += rag("Left Arm", 0.06, 0.12, 0.44, 0.42, -0.72, -0.5, SSUK_L, 0.12) + rag("Right Arm", -0.05, 0.2, 0.4, 0.44, -0.72, -0.5, MUST, -0.15)
    out += rag("Right Leg", 0.12, 0.2, 0.44, 0.4, -0.785, -0.55, SSUK_L, -0.12) + rag("Left Leg", -0.18, -0.02, 0.36, 0.36, -0.8, -0.55, CREAM_D, 0.14, SSUK_D)
    return out


def ring(c, u, v, r, w):
    return lambda: DR.ring_tube(lambda a: c + r * (u * math.cos(a) + v * math.sin(a)), lambda a, b: w, 56, 16)


def hp(new=False):
    ex, sh = new_shoes() if new else straw()
    c, u, v = kk_hair.knot_ring()
    ms = dopo() + sash(MUST, MUST_D) + sh + [("Head", ring(c, u, v, 0.135, (0.06, 0.075)), MUST, "grass"), ("Head", lambda: kk_hair.beard(3811), ASH_D, "hair")]
    return Q(SKIN_H, ("kk_sangtu", ASH), 3811, 1.05, ex, ms, ((0.1, SSUK_D), (-0.6, CREAM_D), (-2, NAVY if new else STRAW)), 0.3, kind="hoodie", main=SSUK, trim=SSUK, inner=WHITE, arm=SSUK, sleeve=-0.62)


def pants(col, dark, y0=-0.5):
    """발목에서 묶은 넉넉한 바지."""
    out = []
    for l, ph in zip(LEGS, (0.0, 1.3)):
        out += cloth(l, (col,), y0=y0, y1=0.97, size=lambda v: (0.565 + 0.05 * math.sin(math.pi * min(1, v * 1.02)), 0.565 + 0.07 * math.sin(math.pi * min(1, v * 1.02))), n=5, fold=0.014, kf=6, phase=ph)
        out.append(cuff(l, y0 - 0.03, 0.56, (0.07, 0.08), dark))
    return out


def jeogori(trim, y0=-0.4, sleeve=-0.46):
    out = cloth("Torso", (CREAM,), y0=y0, y1=1.045, size=lambda v: (1.085 + 0.03 * v, 0.655 + 0.05 * v), n=8, nv=40, fold=0.008, kf=7)
    for a, ph in zip(ARMS, (0.0, 1.5)):
        out += cloth(a, (CREAM,), y0=sleeve, y1=1.14, size=lambda v: (0.6 + 0.05 * v, 0.6 + 0.05 * v), n=4.5, fold=0.014, kf=6, nv=40, phase=ph)
        out.append((a, lambda: DR.ring_tube(lambda t: _sq(t, sleeve - 0.03, 0.605), lambda t, b: (0.09, 0.1), 96, 16), trim, "grass"))
    return out


def ribbon_tails(c, col, L=0.3):
    """머리끈의 짧은 두 자락."""
    out = []
    for dx, l_ in ((-0.1, L), (0.11, L * 0.8)):
        P = [c + [0, -0.05, 0.13], c + [dx * 0.7, -0.05 - 0.5 * l_, 0.17], c + [dx * 1.3, -0.05 - l_, 0.15]]
        out.append(("Head", (lambda P=P: flat(P, [0.05, 0.075, 0.08], 0.5)), col, "grass"))
    return out


def sl():
    ex, sh = straw(False)
    c, u, v = kk_hair.stub_tie(0)
    ms = pants(SKY, SKY_D) + jeogori(SKY) + sh + [vneck(WHITE, -0.745)] + collar(SKY, z=-0.725, low=0.16, r=0.09)
    k = (-0.46, 0.13, -0.84)                                     # 고름: 매듭과 짧은 두 자락
    ms.append(("Torso", lambda: DR.ball(k, (0.12, 0.11, 0.1), 28, 18), SKY_D, "grass"))
    for dx, l_, i in ((-0.12, 0.42, 0), (0.12, 0.55, 1)):
        P = [(k[0], k[1] - 0.04, k[2]), (k[0] + 0.6 * dx, k[1] - 0.5 * l_, k[2] - 0.02 - 0.05 * i), (k[0] + dx, k[1] - l_, k[2] - 0.02 - 0.05 * i)]
        ms.append(("Torso", (lambda P=P: flat(P, [0.055, 0.08, 0.09], 0.45)), SKY if i else SKY_D, "grass"))
    ms += rag("Right Leg", 0.02, 0.12, 0.42, 0.4, -0.7, -0.5, SKY_L, 0.12) + rag("Left Arm", 0.0, 0.15, 0.4, 0.38, -0.69, -0.5, "#E9C48E", -0.14, OAT)
    ms += [("Head", lambda: kk_hair.stub(0, 3812), APRI, "hair"), ("Head", ring(c, u, v, 0.105, (0.05, 0.065)), OAT, "grass")]
    return Q(SKIN_S, ("kk_breeze", APRI), 3812, 0.74, ex, ms, ((-0.56, SKY), (-2, STRAW)), 0.5, kind="hoodie", main=CREAM, trim=CREAM, inner=WHITE, arm=CREAM, sleeve=-0.5)


def vest():
    """하늘색 조끼: 앞이 열리고 앞단이 도톰함."""
    out = cloth("Torso", (SKY,), y0=-0.52, y1=1.075, size=lambda v: (1.09 + 0.07 * _ss(v, 0, 0.4), 0.74 + 0.05 * v), n=8, gap=lambda v: 0.4 - 0.12 * v, nv=44)
    for s in (-1, 1):
        P = [(s * 0.42, 0.93, -0.78), (s * 0.4, 0.5, -0.8), (s * 0.36, 0.05, -0.825), (s * 0.33, -0.44, -0.835)]
        out.append(("Torso", (lambda P=P: loft(smooth(P, 24), [0.06] * 24, 16)), SKY_D, "grass"))
    return out


def sl3():
    ex, sh = straw(False)
    c, u, v = kk_hair.stub_tie(1)
    ms = pants(OAT, OAT_D) + jeogori(CREAM_D, y0=-0.86) + vest() + sh + [vneck(WHITE, -0.745)] + collar(CREAM_D, z=-0.725, low=0.21, r=0.09, x=0.36, ex=-0.26)
    ms += sash(SKY_D, "#3C769E", y0=-0.88, y1=-0.6, size=(1.15, 0.745), kx=-0.3, L=0.5, w=0.09)
    ms += rag("Left Leg", -0.04, 0.05, 0.42, 0.4, -0.7, -0.5, CREAM_D, -0.12, OAT_D)
    ms += [("Head", lambda: kk_hair.stub(1, 3813), APRI, "hair"), ("Head", ring(c, u, v, 0.105, (0.055, 0.07)), SKY, "grass")] + ribbon_tails(c, SKY)
    return Q(SKIN_S, ("kk_breeze", APRI), 3812, 0.88, ex, ms, ((-0.56, OAT), (-2, STRAW)), 0.5, kind="hoodie", main=CREAM, trim=CREAM, inner=WHITE, arm=CREAM, sleeve=-0.5)


KK_CAST = {"kk_hp": hp(), "kk_hp2": hp(True), "kk_sl": sl(), "kk_sl3": sl3()}
PK.PK_CAST.update(KK_CAST)


def check(name):
    s = KK_CAST[name]
    return list(DR.check_gaps(s)) + list(DR.mesh_check(name, s)) + list(DR.side_check(s)) + list(PK.hair_dig(s))


if __name__ == "__main__":
    eng = sys.argv[1]
    names = sys.argv[2:] or list(KK_CAST)
    if eng == "--check":
        nbad = 0
        for n in names:
            for b in check(n):
                nbad += 1
                print(n, b)
        print("check:", len(names), "cast,", nbad, "close faces")
        sys.exit(1 if nbad else 0)
    for n in names:
        PK.build(eng, n)
