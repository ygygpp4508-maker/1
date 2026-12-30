# -*- coding: utf-8 -*-
"""43편 "레벨 1만 뽑는 길드" 찬들·순이 할머니·황금 길드장·꼬마 순이. 완전 오리지널, 전부 자체 디자인·직접 모델링(상업용 OK).
실제 작품의 인물·의상을 따르지 않음 (글자·상표 없음). 배는 모두 평평함 (옷 앞면 두께가 위아래로 같음, 둥근 배 부품 없음).
    python make_faces_rb.py <engine_root> lg:cd,gm,gd,su,extra
    python lg_cast.py <engine_root> [name ...]   /   python lg_cast.py --check [name ...]

- lg_cd 찬들 (키 0.90), lg_gm 순이 할머니 (키 0.80), lg_gd 황금 길드장 (키 1.20), lg_su 꼬마 순이 (키 0.62). 표정 lg_cd_* 처럼 이름 그대로.
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import yr_cast as YR  # noqa: E402
import lg_hair  # noqa: E402


def KNOT(k):
    """옷고름 매듭: 둥근 공 대신 납작한 네모 판 (배 앞에 동그란 것이 안 보이게)."""
    from cl_cast import prism
    x, y, z = k
    return prism([(x - 0.15, y + 0.03), (x + 0.11, y + 0.1), (x + 0.15, y - 0.03), (x - 0.11, y - 0.1)], z - 0.045, z + 0.09)


KK, PK, DR, MU, GP = YR.KK, YR.PK, YR.DR, YR.MU, YR.GP
Q, prism, tube, loft, smooth, cloth = YR.Q, YR.prism, YR.tube, YR.loft, YR.smooth, YR.cloth
ARMS, LEGS, _ss = YR.ARMS, YR.LEGS, YR._ss
_side, _sq, sole, toe, cuff, flat, ring = YR._side, YR._sq, YR.sole, YR.toe, YR.cuff, YR.flat, YR.ring
DR.dr_hair = MU.mu_hair = GP.gp_hair = PK.pk_hair = lg_hair

LEAF, STEM = "#8CC63F", "#5E9A34"                                  # 떡잎 (모두 같은 색)
CREAM, CREAM_D, WHITE = "#FAEDD0", "#E3CDA0", "#FAF6EC"
VEST, VEST_D = "#93C94B", "#5F9636"
BROWN, BROWN_D, BOOT, BOOT_D = "#8A5F3F", "#64422A", "#6E4A33", "#48301F"
COAT, COAT_D, SKIRT = "#86BF4C", "#5A9038", "#F3E6C8"
GOLD, GOLD_L, GOLD_D, CRIM, CRIM_D = "#E8B53A", "#F9DB78", "#BF8A22", "#B8283C", "#871C2C"
APR, APR_D, APR_L = "#F6B48C", "#E58C63", "#FCD9BE"
SKIN_C, SKIN_G, SKIN_D, SKIN_S = "#F5CFAC", "#F3CFB2", "#E9B78F", "#FBDCC6"
HAIR = {"lg_cd": ("#2A1A15", "#3F2A22", "#8A5B3F", ("#BFB09A", "#F1EADD", "#FFFFFF")), "lg_gm": ("#A9AEB8", "#C9CDD4", "#F1F3F6", None),
        "lg_gd": ("#7E3F1E", "#A9582B", "#E09A5A", None), "lg_su": ("#17151D", "#26232E", "#5D5870", None)}


# ------------------------------------------------------------------ 떡잎
def sprout(c, k=1.0, up=(0, 1, 0), face=(0, 0, -1)):
    """끝이 둥근 연두 잎 두 장이 V 로 벌어진 떡잎 (잎, 줄기) 메시. c 는 줄기 밑."""
    up, face = np.array(up, float) / np.linalg.norm(up), np.array(face, float)
    face -= up * (face @ up)
    face /= np.linalg.norm(face)
    s = np.cross(up, face)
    c = np.array(c, float)
    top = c + up * 0.13 * k

    def leaf(q):
        m = DR.ball((0, 0, 0), 1.0, 36, 26)
        V = np.array(m["verts"], float)
        ax = up * math.cos(0.72) + s * q * math.sin(0.72)
        b = np.cross(ax, face)
        t = 0.5 + 0.5 * V[:, 1]
        w = 0.1 * (0.42 + 0.68 * t)
        P = top + np.outer(0.165 * V[:, 1] + 0.135, ax) * k + np.outer(w * V[:, 0], b) * k + np.outer(0.045 * V[:, 2] - 0.02 * t * t, face) * k
        F = m["faces"]
        A, B, C_ = P[F[len(F) // 2][0]], P[F[len(F) // 2][1]], P[F[len(F) // 2][2]]
        if np.cross(B - A, C_ - A) @ ((A + B + C_) / 3 - P.mean(0)) < 0:
            F = [f[::-1] for f in F]
        return DR._finish(P, F)
    return (lambda: DR.join(leaf(1), leaf(-1))), (lambda: tube(smooth([tuple(c), tuple(c + up * 0.07 * k), tuple(top + up * 0.02 * k)], 10), 0.03 * k, False, 16))


def sprout_parts(part, *a, **k):
    f, g = sprout(*a, **k)
    return [(part, f, LEAF, "grass"), (part, g, STEM, "grass")]


def shoes(col, dark, top=-0.7):
    ms = []
    for l in LEGS:
        s = _side(l)
        ms += [sole(l, col, out=0.57, front=0.6, y0=-0.96, y1=top, heel=0.585), sole(l, dark, out=0.612, front=0.87), (l, (lambda s=s: toe(s)), col, "grass")]
    return ms


def sleeves(col, trim, y0=-0.42, w=0.585, puff=0.045, ph=0.0):
    out = []
    for a, p in zip(ARMS, (ph, ph + 1.5)):
        out += cloth(a, (col,), y0=y0, y1=1.05, size=lambda v: (w + puff * v, w + puff * v), n=4.5, fold=0.014, kf=6, nv=36, phase=p)
        out.append((a, lambda: DR.ring_tube(lambda t: _sq(t, y0 - 0.02, w + 0.025), lambda t, b: (0.085, 0.1), 96, 16), trim, "grass"))
    return out


# ------------------------------------------------------------------ 찬들
def cd():
    ms = cloth("Torso", (CREAM,), y0=-1.0, y1=1.04, size=lambda v: (1.055, 0.62), n=8.5, nv=40, fold=0.006, kf=6)
    ms += sleeves(CREAM, CREAM_D)
    # 앞이 열린 평평한 조끼 + 도톰한 앞단
    ms += cloth("Torso", (VEST, VEST_D), y0=-0.72, y1=1.09, size=lambda v: (1.13, 0.71), n=8, gap=lambda v: 0.36 - 0.14 * v, cells=lambda u, v: (1 if v > 0.92 else 0, 0.0, 0.0), nv=46, m=160)
    for s in (-1, 1):
        P = [(s * 0.4, 1.0, -0.7), (s * 0.375, 0.8, -0.735), (s * 0.33, 0.3, -0.74), (s * 0.25, -0.7, -0.74)]
        ms.append(("Torso", (lambda P=P: loft(smooth(P, 30), [0.055] * 30, 16)), VEST_D, "grass"))
        q = [(0.03, 0.88), (0.14, 1.02), (0.46, 1.04), (0.5, 0.86), (0.34, 0.66)]
        ms.append(("Torso", (lambda s=s, q=q: prism([(s * x, y) for x, y in (q[::-1] if s > 0 else q)], -0.86, -0.7)), CREAM, "grass"))
    ms.append(("Torso", ring(0.66, 0.68, 0.98, 1.1, (0.11, 0.1)), CREAM, "grass"))
    b = [(-0.68 + 0.2 * (abs(math.cos(t)) ** 0.6) * np.sign(math.cos(t)), 0.36 + 0.215 * (abs(math.sin(t)) ** 0.6) * np.sign(math.sin(t))) for t in np.linspace(0, 2 * math.pi, 49)[:-1]]
    ms.append(("Torso", lambda: prism(b, -0.785, -0.66), CREAM, "grass"))
    ms += sprout_parts("Torso", (-0.68, 0.215, -0.83), 0.82)         # 가슴 배지
    ms += cloth("Torso", (BROWN_D,), y0=-1.18, y1=-0.86, size=lambda v: (1.12, 0.7), n=8, nv=14)
    for l, ph in zip(LEGS, (0.0, 1.2)):
        ms += cloth(l, (BROWN,), y0=-0.5, y1=0.97, size=lambda v: (0.585 + 0.012 * v, 0.6 + 0.012 * v), n=4.8, fold=0.016, kf=6, nv=34, phase=ph)
        ms += cloth(l, (BOOT,), y0=-0.92, y1=-0.36, size=lambda v: (0.565, 0.565), n=5, nv=18)
        ms += cloth(l, (BOOT_D,), y0=-0.58, y1=-0.38, size=lambda v: (0.655, 0.665), n=4.8, nv=12)
    ms += shoes(BOOT, BOOT_D, -0.62)
    ms.append(("Head", lambda: lg_hair.white(4301), "#FFFFFF", "hair"))
    return Q(SKIN_C, ("lg_wind", "#FFFFFF"), 4301, 0.90, [], ms, ((-0.5, BROWN), (-2, BOOT)), 0.4, kind="hoodie", main=CREAM, trim=CREAM, inner=CREAM, arm=CREAM, sleeve=-0.46)


# ------------------------------------------------------------------ 순이 할머니
def binyeo():
    """나무 비녀: 쪽을 비스듬히 지나 화면 오른쪽 위로 나온 끝에 떡잎."""
    b = lg_hair.BUN
    a, c = b + [0.5, -0.3, 0.02], b + [-0.84, 0.5, 0.0]
    d = (c - a) / np.linalg.norm(c - a)
    return [("Head", lambda: loft([a, a + d * 0.05, a + d * 0.8, c - d * 0.02], [0.035, 0.055, 0.05, 0.05], 20), "#8B5A34", "grass")] + sprout_parts("Head", c - d * 0.05, 1.35, up=(-0.35, 1, 0))


def gm():
    hem = lambda u, v: (1 if v > 0.9 else 0, 0.0, 0.0)
    ms = cloth("Torso", (COAT,), y0=-1.16, y1=1.045, size=lambda v: (1.08, 0.66), n=8, nv=46)
    for l, ph in zip(LEGS, (0.0, 1.1)):
        ms += cloth(l, (COAT, COAT_D), y0=-0.3, y1=0.98, size=lambda v: (0.6 + 0.05 * v, 0.6 + 0.12 * v), n=5, fold=0.02, kf=7, cells=hem, phase=ph)
        ms += cloth(l, (SKIRT,), y0=-0.72, y1=0.2, size=lambda v: (0.565, 0.565), n=5, nv=18)
    for a, ph in zip(ARMS, (0.0, 1.7)):
        ms += cloth(a, (COAT, CREAM), y0=-0.56, y1=1.1, size=lambda v: (0.6 + 0.09 * v * v, 0.6 + 0.11 * v * v), n=4.5, nv=44, fold=0.014, kf=6, cells=lambda u, v: (1 if v > 0.87 else 0, 0.0, 0.0), phase=ph)
    ms.append(KK.vneck(WHITE, -0.745))
    ms += KK.collar(CREAM, z=-0.73, low=0.1)
    k = (-0.44, 0.06, -0.9)                                        # 옷고름: 납작한 매듭 + 두 자락
    ms.append(("Torso", lambda: KNOT(k), STEM, "grass"))
    for dx, L, i in ((0.09, 0.78, 0), (-0.12, 0.6, 1)):
        P = [(k[0], k[1] - 0.03, k[2] + 0.02), (k[0] + 0.7 * dx, k[1] - 0.5 * L, k[2] + 0.06 - 0.06 * i), (k[0] + dx, k[1] - L, k[2] + 0.1 - 0.06 * i)]
        ms.append(("Torso", (lambda P=P: flat(P, [0.06, 0.09, 0.1], 0.4)), COAT_D if i else STEM, "grass"))
    ms += shoes(WHITE, COAT_D, -0.66) + binyeo()
    return Q(SKIN_G, ("lg_bun", "#FFFFFF"), 4302, 0.80, [], ms, ((-0.3, COAT_D), (-0.66, SKIRT), (-2, WHITE)), 0.4, kind="hoodie", main=COAT, trim=COAT, inner=WHITE, arm=COAT, sleeve=-0.6)


# ------------------------------------------------------------------ 황금 길드장
def cape():
    """진홍 망토: 어깨에서 등 뒤로 떨어져 아래로 갈수록 벌어짐 (다리가 뒤로 가도 닿지 않음). 두께 있는 한 장."""
    nu, nv = 72, 40
    U, V_ = np.linspace(-1, 1, nu), np.linspace(0, 1, nv)
    out = []
    for side in (1, 0):
        for v in V_:
            for u in U:
                w = 0.7 + 0.6 * _ss(v, 0.4, 1.0)
                y = 1.02 - 2.75 * v
                z = 0.95 + 0.76 * v ** 1.05 + 0.085 * _ss(v, 0.08, 0.6) * math.cos(5 * math.pi * u) - 0.1 * u * u
                out.append((w * u, y, z + (0.075 if side else 0.0)))
    V = np.array(out)
    F = []
    I = lambda s, j, i: (0 if s else nu * nv) + j * nu + i         # s=1 바깥(+z)
    for j in range(nv - 1):
        for i in range(nu - 1):
            a, b, c, d = I(1, j, i), I(1, j, i + 1), I(1, j + 1, i + 1), I(1, j + 1, i)
            F += [[a, d, c], [a, c, b]]
            a, b, c, d = I(0, j, i), I(0, j, i + 1), I(0, j + 1, i + 1), I(0, j + 1, i)
            F += [[a, c, d], [a, b, c]]
    for j in range(nv - 1):
        for i, f in ((0, 1), (nu - 1, 0)):
            a, b, c, d = I(1, j, i), I(1, j + 1, i), I(0, j + 1, i), I(0, j, i)
            t = [[a, c, b], [a, d, c]]
            F += t if f else [x[::-1] for x in t]
    for i in range(nu - 1):
        for j, f in ((0, 1), (nv - 1, 0)):
            a, b, c, d = I(1, j, i), I(1, j, i + 1), I(0, j, i + 1), I(0, j, i)
            t = [[a, b, c], [a, c, d]]
            F += t if f else [x[::-1] for x in t]
    return DR._finish(V, F)


def gd():
    two = lambda lo, hi: (lambda u, v: (1 if v < lo or v > hi else 0, 0.0, 0.0))
    ms = cloth("Torso", (GOLD, GOLD_L), y0=-0.72, y1=1.08, size=lambda v: (1.12, 0.7), n=7, nv=46, cells=two(-1, 0.92))       # 평평한 가슴 갑옷
    q = [(-0.8, 0.74), (0.8, 0.74), (0.62, 0.1), (0.0, -0.22), (-0.62, 0.1)]
    ms.append(("Torso", lambda: prism(q[::-1], -0.79, -0.6), GOLD_L, "grass"))
    g = [(0, 0.62), (0.17, 0.37), (0, 0.12), (-0.17, 0.37)]        # 가슴 가운데 진홍 마름모
    ms.append(("Torso", lambda: prism(g[::-1], -0.9, -0.7), CRIM, "grass"))
    ms += cloth("Torso", (CRIM,), y0=-1.0, y1=-0.66, size=lambda v: (1.1, 0.67), n=8, nv=14)
    ms += cloth("Torso", (GOLD_D,), y0=-1.2, y1=-0.94, size=lambda v: (1.17, 0.83), n=8, nv=12)
    ms.append(("Torso", ring(0.7, 0.68, 0.98, 1.12, (0.13, 0.13)), GOLD_D, "grass"))
    ms.append(("Torso", cape, CRIM, "grass"))
    for a, ph in zip(ARMS, (0.0, 1.5)):
        ms += cloth(a, (CRIM_D,), y0=-0.3, y1=0.9, size=lambda v: (0.565, 0.565), n=4.5, fold=0.01, kf=6, nv=24, phase=ph)
        for y0, y1, w, c, d in ((0.42, 1.2, 0.72, GOLD, GOLD_L), (0.1, 0.52, 0.65, GOLD_D, GOLD)):           # 어깨 갑옷 두 단
            ms += cloth(a, (c, d), y0=y0, y1=y1, size=lambda v, w=w: (w + 0.05 * v, w + 0.05 * v), n=4.2, nv=26, cells=two(-1, 0.76))
        ms += cloth(a, (GOLD,), y0=-0.62, y1=-0.16, size=lambda v: (0.63 - 0.02 * v, 0.63 - 0.02 * v), n=4.5, nv=18)          # 팔목 갑옷
        ms.append((a, lambda: DR.ring_tube(lambda t: _sq(t, -0.16, 0.63), lambda t, b: (0.08, 0.09), 96, 16), GOLD_L, "grass"))
    for l in LEGS:
        s = _side(l)
        ms += cloth(l, (CRIM_D,), y0=-0.4, y1=0.97, size=lambda v: (0.57, 0.575), n=4.8, nv=26)
        ms += cloth(l, (GOLD, GOLD_L), y0=0.24, y1=0.62, size=lambda v: (0.625 + 0.03 * v, 0.66 + 0.05 * v), n=4.8, nv=16, cells=two(-1, 0.7))    # 허벅지 판
        ms += cloth(l, (GOLD,), y0=-0.94, y1=-0.12, size=lambda v: (0.585, 0.585), n=4.8, nv=24)
        ms.append(cuff(l, -0.14, 0.59, (0.085, 0.1), GOLD_L))
        ms += [sole(l, GOLD, out=0.6, front=0.6, y0=-0.96, y1=-0.6, heel=0.61), sole(l, GOLD_D, out=0.64, front=0.87), (l, (lambda s=s: toe(s)), GOLD, "grass")]
    return Q(SKIN_D, ("lg_slick", "#FFFFFF"), 4303, 1.20, [], ms, ((-0.1, CRIM_D), (-2, GOLD)), 0.4, kind="hoodie", main=GOLD, trim=GOLD, inner=GOLD, arm=CRIM_D, sleeve=-0.6)


# ------------------------------------------------------------------ 꼬마 순이
def su():
    ms = cloth("Torso", (APR,), y0=-0.62, y1=1.045, size=lambda v: (1.09, 0.67), n=8, nv=40, fold=0.006, kf=7)
    ms += cloth("Torso", (APR_D,), y0=-1.18, y1=-0.5, size=lambda v: (1.05, 0.62), n=8, nv=20)
    ms += sleeves(APR, APR_L, w=0.6, puff=0.05)
    ms.append(KK.vneck(WHITE, -0.755))
    ms += KK.collar(APR_L, z=-0.74, low=0.18, r=0.095)
    k = (-0.42, 0.16, -0.91)
    ms.append(("Torso", lambda: KNOT(k), CRIM, "grass"))
    for dx, L, i in ((0.09, 0.62, 0), (-0.12, 0.48, 1)):
        P = [(k[0], k[1] - 0.03, k[2] + 0.02), (k[0] + 0.7 * dx, k[1] - 0.5 * L, k[2] + 0.05 - 0.06 * i), (k[0] + dx, k[1] - L, k[2] + 0.08 - 0.06 * i)]
        ms.append(("Torso", (lambda P=P: flat(P, [0.06, 0.09, 0.1], 0.4)), CRIM_D if i else CRIM, "grass"))
    hem = lambda u, v: (1 if v > 0.88 else 0, 0.0, 0.0)
    for l, ph in zip(LEGS, (0.0, 0.9)):
        ms += cloth(l, (APR_D, APR_L), y0=-0.32, y1=0.98, size=lambda v: (0.6 + 0.08 * v, 0.62 + 0.15 * v), n=4.6, fold=0.03, kf=9, cells=hem, phase=ph, nv=36, m=170)
        ms += cloth(l, (WHITE,), y0=-0.9, y1=-0.2, size=lambda v: (0.56, 0.56), n=5, nv=18)
    ms += shoes(CRIM, CRIM_D, -0.7)
    a = math.radians(48)                                           # 떡잎 머리핀 (화면 왼쪽 앞머리 옆)
    ms += sprout_parts("Head", (0.86 * math.sin(a), 0.3, -0.86 * math.cos(a)), 1.3, up=(0.25, 1, 0.05), face=(math.sin(a), 0, -math.cos(a)))
    return Q(SKIN_S, ("lg_bob", "#FFFFFF"), 4304, 0.62, [], ms, ((-0.3, APR_D), (-0.7, WHITE), (-2, CRIM)), 0.4, kind="hoodie", main=APR, trim=APR, inner=WHITE, arm=APR, sleeve=-0.46)


LG_CAST = {"lg_cd": cd(), "lg_gm": gm(), "lg_gd": gd(), "lg_su": su()}
PK.PK_CAST.update(LG_CAST)


def build(eng, name):
    PK.build(eng, name)
    lg_hair.texture(os.path.join(eng, "assets", "avatars_classic", name, "hair.png"), *HAIR[name])


def check(name):
    s = LG_CAST[name]
    return list(DR.check_gaps(s)) + list(DR.mesh_check(name, s)) + list(DR.side_check(s)) + list(PK.hair_dig(s))


if __name__ == "__main__":
    eng = sys.argv[1]
    names = sys.argv[2:] or list(LG_CAST)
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
