# -*- coding: utf-8 -*-
"""40편 "도둑 100명이 갇힌 금고" 번개손·콩이·할머니. 완전 오리지널, 전부 자체 디자인·직접 모델링(상업용 OK).
실제 작품의 인물·의상·문양을 따르지 않음 (글자·상표 없음). 칠하기·검사는 pk_cast(28편), 천 덮개는 wl_cast(34편), 밑창·띠·덧댄 조각은 kk_cast(38편).
    python make_faces_rb.py <engine_root> vt:bg,kg,extra
    python vt_cast.py <engine_root> [name ...]   /   python vt_cast.py --check [name ...]

- vt_bg 번개손 (키 1.06, 표정 vt_bg_*), vt_kg 콩이 (키 0.72, 표정 vt_kg_*), vt_hm 할머니 (키 0.88, 표정 vt_extra_*)
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kk_cast as KK  # noqa: E402
import vt_hair  # noqa: E402

PK, DR, MU, GP = KK.PK, KK.DR, KK.MU, KK.GP
Q, prism, tube, loft, smooth, cloth = KK.Q, KK.prism, KK.tube, KK.loft, KK.smooth, KK.cloth
ARMS, LEGS, _ss = KK.ARMS, KK.LEGS, KK._ss
_side, _sq, sole, toe, cuff, flat, rag, pants = KK._side, KK._sq, KK.sole, KK.toe, KK.cuff, KK.flat, KK.rag, KK.pants
DR.dr_hair = MU.mu_hair = GP.gp_hair = PK.pk_hair = vt_hair

TEAL = "#2A9A93"
WINE, WINE_D, WINE_L = "#7A2B45", "#571C31", "#96405C"
CREAM, CREAM_D, WHITE = "#F5EAD2", "#DCCBA6", "#F7F3E8"
MUST, MUST_D, GOLD = "#DDA63A", "#B07F26", "#F2BE3E"
INK, INK_L, TROU, BOOT, BOOT_D = "#2B2D38", "#444859", "#3A3F57", "#5C3B2B", "#38241B"
BEAN, BEAN_D, BEAN_HAIR = "#86B14C", "#5F8634", "#C4BB68"
BROWN, BROWN_D, TAN = "#8A6140", "#66452C", "#C99A62"
LAV, LAV_D, LAV_L, NAVY, NAVY_D = "#B79BD6", "#8F72B3", "#CDB8E4", "#2C3866", "#1F284B"
LILAC, SLIP, SLIP_D = "#DCCFEA", "#7A5470", "#553A4F"
SKIN_B, SKIN_K, SKIN_G = "#F0C6A0", "#F9DABC", "#F2CFB2"


def shoes(col, dark, top=-0.56, out=0.57):
    """앞코가 둥근 신발과 도톰한 밑창."""
    ms = []
    for l in LEGS:
        s = _side(l)
        ms += [sole(l, col, out=out, front=0.6, y0=-0.96, y1=top, heel=0.585), sole(l, dark, out=0.612, front=0.87), (l, (lambda s=s: toe(s)), col, "grass")]
    return ms


def ring(r, rz, yf, yb, w, dz=0.0):
    return lambda: DR.ring_tube(DR._neck_path(r, rz, yf, yb, dz), lambda a, b: w)


# ------------------------------------------------------------------ 번개손
def long_vest():
    """포도주색 긴 조끼 외투: 앞이 열려 셔츠가 보이고, 자락이 다리 옆과 뒤를 따라 움직임."""
    out = cloth("Torso", (WINE,), y0=-1.14, y1=1.07, size=lambda v: (1.09 + 0.05 * (2 * v - 1) ** 2, 0.7 + 0.05 * (2 * v - 1) ** 2), n=8, gap=lambda v: 0.34 - 0.1 * math.sin(math.pi * min(1, v * 1.15)) + 0.1 * _ss(v, 0.6, 1), nv=50)
    hem = lambda u, v: (1 if v > 0.89 else 0, 0.0, 0.0)
    for l, ph in zip(LEGS, (0.0, 1.1)):
        s = _side(l)
        for part, fn, c, k in cloth(l, (WINE, WINE_D), y0=-0.3, y1=0.98, size=lambda v: (0.6 + 0.07 * v, 0.66 + 0.13 * v), n=5, fold=0.022, kf=7, cells=hem, phase=ph):
            def open_front(fn=fn, s=s):
                m = fn()
                V = np.array(m["verts"])
                x, z = V[:, 0] * s, V[:, 2]
                f = z < 0.0                                        # 앞쪽 안면을 다리 속으로 접어 넣어 앞이 열림 (바깥 0.2 만 남김)
                k_ = np.clip((0.3 - x) / 0.06, 0, 1) * f
                V[:, 2] = z + (np.maximum(z, -0.4) - z) * k_
                V[:, 0] = np.where(x < -0.44, -0.44, x) * s
                return DR._finish(V, m["faces"])
            out.append((part, open_front, c, k))
    for s in (-1, 1):                                              # 큰 접은 깃: 목에서 가슴 아래까지
        q = [(0.27, 1.0), (0.62, 0.98), (0.8, 0.62), (0.62, 0.5), (0.72, 0.36), (0.31, -0.2)]
        out.append(("Torso", (lambda s=s: prism([(s * x, y) for x, y in (q[::-1] if s > 0 else q)], -0.845, -0.66)), WINE_D, "grass"))
        out += [("Torso", (lambda s=s, y=y: DR.ball((s * 0.42, y, -0.76), (0.075, 0.075, 0.055), 26, 16)), GOLD, "grass") for y in (-0.42, -0.74)]
    return out


def bolt(cx, cy, k, z0, z1):
    """작은 금색 번개 핀 (통통한 여섯 모서리)."""
    p = [(0.18, 1.0), (-0.62, -0.12), (-0.08, -0.12), (-0.3, -1.0), (0.62, 0.26), (0.08, 0.26), (0.5, 1.0)]
    return prism([(cx + k * x, cy + k * y) for x, y in p], z0, z1)


def scarf():
    k = (0.12, 0.72, -0.92)
    out = [("Torso", ring(0.71, 0.73, 0.96, 1.09, (0.15, 0.14)), MUST, "grass"), ("Torso", ring(0.62, 0.74, 0.8, 1.0, (0.1, 0.1), 0.0), MUST_D, "grass"),
           ("Torso", lambda: DR.ball(k, (0.15, 0.14, 0.11), 30, 20), MUST, "grass")]
    for dx, L, i in ((0.1, 0.62, 0), (-0.14, 0.5, 1)):
        P = [(k[0], k[1] - 0.05, k[2] + 0.02), (k[0] + 0.7 * dx, k[1] - 0.5 * L, k[2] + 0.0 - 0.05 * i), (k[0] + dx, k[1] - L, k[2] + 0.01 - 0.05 * i)]
        out.append(("Torso", (lambda P=P: flat(P, [0.07, 0.12, 0.145], 0.42)), MUST_D if i else MUST, "grass"))
    return out


def gloves():
    """손끝까지 덮는 먹색 장갑 + 도톰한 손목 테."""
    out = []
    for a in ARMS:
        out += cloth(a, (INK,), y0=-1.07, y1=-0.5, size=lambda v: (0.575 - 0.015 * v, 0.575 - 0.015 * v), n=5, nv=24)
        out.append((a, lambda: DR.ring_tube(lambda t: _sq(t, -0.52, 0.6), lambda t, b: (0.085, 0.1), 96, 16), INK_L, "grass"))
    return out


def bg():
    ms = cloth("Torso", (CREAM,), y0=-0.8, y1=1.03, size=lambda v: (1.03, 0.6), n=9, nv=30) + long_vest() + scarf() + gloves() + shoes(BOOT, BOOT_D, -0.4)
    for a, ph in zip(ARMS, (0.0, 1.6)):
        ms += cloth(a, (CREAM,), y0=-0.44, y1=1.12, size=lambda v: (0.59 + 0.05 * math.sin(math.pi * v), 0.59 + 0.05 * math.sin(math.pi * v)), n=4.5, fold=0.018, kf=6, nv=40, phase=ph)
    ms += [("Torso", (lambda y=y: DR.ball((0, y, -0.61), (0.06, 0.06, 0.045), 24, 14)), CREAM_D, "grass") for y in (0.02, -0.28)]
    ms += [cuff(l, -0.4, 0.55, (0.08, 0.1), BOOT_D) for l in LEGS]
    ms += cloth("Torso", (INK,), y0=-0.84, y1=-0.58, size=lambda v: (1.045, 0.645), n=8.5, nv=14)
    ms += [("Torso", lambda: tube([(-0.12, -0.8, -0.665), (0.12, -0.8, -0.665), (0.12, -0.62, -0.665), (-0.12, -0.62, -0.665)], 0.04, True, 12), GOLD, "grass"),
           ("Torso", lambda: bolt(-0.56, 0.74, 0.16, -0.93, -0.8), GOLD, "grass")]
    return Q(SKIN_B, ("vt_wave", TEAL), 4001, 1.06, [], ms, ((-0.42, TROU), (-2, BOOT)), 0.4, kind="hoodie", main=CREAM, trim=TROU, inner=CREAM, arm=CREAM, sleeve=-0.5)


# ------------------------------------------------------------------ 콩이
def bean_cape():
    """완두콩색 짧은 망토: 둥근 깃, 큰 단추 둘, 짙은 아랫단."""
    band = lambda u, v: (1 if v > 0.84 else 0, 0.0, 0.0)
    out = cloth("Torso", (BEAN, BEAN_D), y0=0.0, y1=1.07, size=lambda v: (1.07 + 0.04 * v, 0.68 + 0.14 * v), n=8, fold=0.022, kf=9, cells=band)
    for a, ph in zip(ARMS, (0.0, 0.9)):
        out += cloth(a, (BEAN, BEAN_D), y0=0.1, y1=1.13, size=lambda v: (0.61 + 0.08 * v, 0.61 + 0.1 * v), n=4.5, fold=0.022, kf=7, cells=band, phase=ph)
    out.append(("Torso", ring(0.7, 0.735, 0.96, 1.08, (0.135, 0.13)), BEAN_D, "grass"))
    for y, z in ((0.62, -0.8), (0.27, -0.845)):
        out += [("Torso", (lambda y=y, z=z: DR.ball((0, y, z), (0.155, 0.155, 0.075), 34, 20)), TAN, "grass"),
                ("Torso", (lambda y=y, z=z: DR.join(*[DR.ball((sx * 0.05, y, z - 0.07), (0.026, 0.026, 0.022), 16, 10) for sx in (-1, 1)])), BROWN_D, "grass")]
    return out


def kg():
    ms = pants(BROWN, BROWN_D) + cloth("Torso", (BROWN_D,), y0=-1.09, y1=-0.6, size=lambda v: (1.045, 0.585), n=8, nv=16) + cloth("Torso", (CREAM,), y0=-0.72, y1=1.03, size=lambda v: (1.075 + 0.02 * v, 0.63 + 0.05 * v), n=8, nv=36, fold=0.008, kf=7) + bean_cape() + shoes(TAN, BROWN_D, -0.58)
    for a, ph in zip(ARMS, (0.0, 1.5)):
        ms += cloth(a, (CREAM,), y0=-0.5, y1=0.98, size=lambda v: (0.57 + 0.035 * v, 0.57 + 0.035 * v), n=4.5, fold=0.012, kf=6, nv=36, phase=ph)
        ms.append((a, lambda: DR.ring_tube(lambda t: _sq(t, -0.53, 0.58), lambda t, b: (0.08, 0.09), 96, 16), CREAM_D, "grass"))
    ms += rag("Right Leg", 0.02, 0.1, 0.5, 0.46, -0.71, -0.5, TAN, 0.08, CREAM) + rag("Left Leg", -0.02, 0.06, 0.48, 0.48, -0.71, -0.5, BEAN, -0.1, CREAM)
    ms.append(("Head", lambda: vt_hair.sprout(4002), BEAN_HAIR, "hair"))
    return Q(SKIN_K, ("vt_sprout", BEAN_HAIR), 4002, 0.72, [], ms, ((-0.56, BROWN), (-2, TAN)), 0.5, kind="hoodie", main=CREAM, trim=BROWN, inner=CREAM, arm=CREAM, sleeve=-0.54)


# ------------------------------------------------------------------ 할머니
def glasses():
    """둥근 놋쇠 안경: 얼굴 곡면을 따라 도톰한 테 (렌즈 없음)."""
    rz = lambda x: -math.sqrt(0.672 ** 2 - x * x)
    out = []
    for sx in (-1, 1):
        out.append(tube([(sx * 0.2 + 0.158 * math.sin(t), 0.045 + 0.158 * math.cos(t), rz(sx * 0.2 + 0.158 * math.sin(t))) for t in np.linspace(0, 2 * math.pi, 48, endpoint=False)], 0.024, True, 14))
        out.append(tube([(0.672 * math.sin(a), 0.075, -0.672 * math.cos(a)) for a in [sx * math.radians(d) for d in np.linspace(32, 100, 20)]], 0.022, False, 12))
    out.append(tube([(x, 0.075 + 0.02 * (1 - (x / 0.05) ** 2), rz(x)) for x in np.linspace(-0.05, 0.05, 9)], 0.022, False, 12))
    return DR.join(*out)


def shawl():
    """라벤더 뜨개 숄: 세로로 굵게 골이 지고, 아랫단은 몽글몽글한 테. 앞에서 여며 큰 단추로 고정."""
    def ribs(n):
        return lambda u, v: (0, 2 * ((u * n) % 1.0) - 1, 0.0)
    out = cloth("Torso", (LAV,), y0=-0.12, y1=1.09, size=lambda v: (1.09 + 0.06 * v, 0.74 + 0.17 * v), n=7, cells=ribs(22), puff=0.045, nv=40, m=176)
    for a in ARMS:
        out += cloth(a, (LAV,), y0=-0.08, y1=1.14, size=lambda v: (0.62 + 0.08 * v, 0.62 + 0.1 * v), n=4.5, cells=ribs(14), puff=0.04, nv=38, m=140)
        out.append((a, lambda: DR.ring_tube(lambda t: _sq(t, -0.1, 0.72, 4.5), lambda t, b: (0.085 + 0.018 * math.cos(16 * t), 0.1 + 0.018 * math.cos(16 * t)), 192, 16), LAV_D, "grass"))
    hem = lambda t: np.array([1.0, 1, 1]) * _box(t, -0.14, 1.16, 0.93)
    out.append(("Torso", lambda: DR.ring_tube(hem, lambda t, b: (0.085 + 0.018 * math.cos(26 * t), 0.1 + 0.018 * math.cos(26 * t)), 260, 16), LAV_D, "grass"))
    out.append(("Torso", ring(0.74, 0.8, 0.965, 1.1, (0.145, 0.14)), LAV_L, "grass"))
    out += [("Torso", lambda: DR.ball((0, 0.58, -0.87), (0.14, 0.14, 0.075), 32, 20), GOLD, "grass"), ("Torso", lambda: DR.ball((0, 0.58, -0.935), (0.07, 0.07, 0.045), 24, 16), LAV_D, "grass")]
    return out


def _box(a, y, hx, hz, n=7.0):
    s, c = math.sin(a), math.cos(a)
    k = (abs(s / hx) ** n + abs(c / hz) ** n) ** (-1 / n)
    return np.array([k * s, y, -k * c])


def hm():
    hem = lambda u, v: (1 if v > 0.9 else 0, 0.0, 0.0)
    ms = cloth("Torso", (NAVY,), y0=-1.14, y1=1.03, size=lambda v: (1.07 + 0.05 * _ss(v, 0.3, 0.9), 0.64 + 0.14 * math.sin(math.pi * min(1.0, v * 0.95)) ** 1.5), n=6, nv=46)
    for l, ph in zip(LEGS, (0.0, 1.1)):
        ms += cloth(l, (NAVY, NAVY_D), y0=-0.62, y1=0.98, size=lambda v: (0.61 + 0.05 * v, 0.68 + 0.13 * v), n=4.5, fold=0.03, kf=8, cells=hem, phase=ph)
    for a, ph in zip(ARMS, (0.0, 1.6)):
        ms += cloth(a, (LILAC,), y0=-0.5, y1=1.0, size=lambda v: (0.57 + 0.05 * v, 0.57 + 0.05 * v), n=4.5, fold=0.014, kf=6, nv=36, phase=ph)
        ms.append((a, lambda: DR.ring_tube(lambda t: _sq(t, -0.53, 0.59), lambda t, b: (0.085, 0.095), 96, 16), LAV_D, "grass"))
    ms += shawl() + shoes(SLIP, SLIP_D, -0.6) + [("Head", glasses, "#C9973A", "grass")]
    return Q(SKIN_G, ("vt_puff", LILAC), 4003, 0.88, [], ms, ((0.1, NAVY_D), (-0.6, NAVY_D), (-2, SLIP)), 0.25, kind="hoodie", main=NAVY, trim=NAVY, inner=LILAC, arm=LILAC, sleeve=-0.54)


VT_CAST = {"vt_bg": bg(), "vt_kg": kg(), "vt_hm": hm()}
PK.PK_CAST.update(VT_CAST)


def check(name):
    s = VT_CAST[name]
    return list(DR.check_gaps(s)) + list(DR.mesh_check(name, s)) + list(DR.side_check(s)) + list(PK.hair_dig(s))


if __name__ == "__main__":
    eng = sys.argv[1]
    names = sys.argv[2:] or list(VT_CAST)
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
