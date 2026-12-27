# -*- coding: utf-8 -*-
"""38편 "죽은 척만 하는 최강 헌터" 단잠과 협회장. 완전 오리지널, 전부 자체 디자인·직접 모델링(상업용 OK).
실제 게임·만화·애니의 인물·의상·문양을 따르지 않음 (상표·글자·종교 문양 없음). 몸·옷 칠하기·검사는 pk_cast(28편), 천 덮개는 wl_cast(34편).
    python make_faces_rb.py <engine_root> jj:dj,extra
    python jj_cast.py <engine_root> [name ...]   /   python jj_cast.py --check [name ...]

- jj_dj 단잠 (키 1.0, 표정 jj_dj_*), jj_hj 협회장 (키 1.0, 표정 jj_extra_*. 왼발 빨간 구두, 오른발 파란 구두)
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wl_cast as WL  # noqa: E402
import jj_hair  # noqa: E402

PK, DR, MU, GP = WL.PK, WL.DR, WL.MU, WL.GP
Q, prism, tube, loft, smooth, cloth, BTN = WL.Q, WL.prism, WL.tube, WL.loft, WL.smooth, WL.cloth, PK.BTN
ARMS, LEGS, _ss = WL.ARMS, WL.LEGS, WL._ss
DR.dr_hair = MU.mu_hair = GP.gp_hair = PK.pk_hair = jj_hair

JADE, VIOLET, BRASS, BRASS_D = "#2F8F86", "#3A2F63", "#E0B04C", "#A87A2E"
CREAM, CREAM_D, SHIRT, SASH, SASH_D = "#F3E8D0", "#D9C6A0", "#7C70B4", "#4B3E82", "#382E66"
PANTS, BOOT, BOOT_D = "#2A3152", "#7B4A33", "#52301F"
PLUM, PLUM_D, PLUM_L, SILVER, JADE_L = "#743C66", "#552A4C", "#8C4F7C", "#C5BCDB", "#4FB79C"
RED, BLUE, STOCK = "#D8433B", "#2F7FD8", "#3B2F45"
SKIN_D, SKIN_H = "#F8D8BD", "#F0CDB0"


def _side(l):
    return -1 if l == LEGS[0] else 1                             # 왼다리 = -x = 앞에서 볼 때 화면 오른쪽


def foot(l, y0, y1, w, z0, z1, col, inner):
    """발에 씌우는 상자 (앞 z0, 뒤 z1). 안쪽 면은 다리 속에서 멈춰, 걸을 때 두 신발이 서로 파고들지 않음."""
    s = _side(l)
    return (l, [(s * (w / 2 - inner) / 2, (y0 + y1) / 2, (z0 + z1) / 2, w / 2 + inner, y1 - y0, z1 - z0)], col)


def band(y, r, rz=None):
    """소매·장화 목을 도는 도톰한 테."""
    return lambda: DR.ring_tube(lambda a: _sq(a, y, 0.55), lambda a, b: (r, rz or r), 96, 16)


def _sq(a, y, h, n=5.0):
    s, c = math.sin(a), math.cos(a)
    k = (abs(s / h) ** n + abs(c / h) ** n) ** (-1 / n)
    return np.array([k * s, y, -k * c])


def crest(cx, cy, z, r):
    """협회 문장: 초승달 위에 감은 눈 하나 (직접 그린 것). [(메시, 색)] 앞(-z)으로 돋음."""
    plate = DR.disc(cx, cy, r, z, z + 0.14, 40)
    rim = tube([(cx + r * math.sin(t), cy + r * math.cos(t), z + 0.02) for t in np.linspace(0, 2 * math.pi, 48, endpoint=False)], 0.16 * r, True, 14)
    out = [(cx + 0.62 * r * math.sin(t), cy - 0.02 * r - 0.62 * r * math.cos(t)) for t in np.linspace(R(-88), R(88), 25)]
    inn = [(cx + 0.6 * r * math.sin(t), cy + 0.2 * r - 0.56 * r * math.cos(t)) for t in np.linspace(R(80), R(-80), 25)]
    moon = prism(out + inn, z - 0.045, z + 0.05)
    lid = tube([(cx + 0.36 * r * t, cy + 0.42 * r - 0.17 * r * (1 - t * t), z - 0.02) for t in np.linspace(-1, 1, 15)], 0.075 * r, False, 12)
    lash = [tube([(cx + 0.36 * r * t, cy + 0.42 * r - 0.17 * r * (1 - t * t), z - 0.02), (cx + 0.5 * r * t, cy + 0.42 * r - 0.17 * r * (1 - t * t) - 0.15 * r, z - 0.02)], 0.06 * r, False, 10) for t in (-0.62, 0, 0.62)]
    return [(plate, VIOLET), (rim, BRASS), (moon, "#F6DE9A"), (DR.join(lid, *lash), "#F6DE9A")]


R = math.radians


# ------------------------------------------------------------------ 단잠
def boots():
    ex = [foot(l, -0.98, -0.34, 1.12, -0.58, 0.56, BOOT, 0.44) for l in LEGS] + [foot(l, -0.92, -0.66, 1.18, -0.74, 0.5, BOOT, 0.46) for l in LEGS] + \
         [foot(l, -1.03, -0.87, 1.26, -0.8, 0.64, BOOT_D, 0.485) for l in LEGS]
    return ex


def boot_cuff(l):
    s = _side(l)

    def f():
        m = DR.ring_tube(lambda a: _sq(a, -0.33, 0.55), lambda a, b: (0.085, 0.1), 96, 16)
        V = np.array(m["verts"])
        V[:, 0] = np.where(V[:, 0] * s < -0.45, -s * (0.45 + 0.02 * (np.abs(V[:, 0]) - 0.45)), V[:, 0])   # 안쪽은 다리 속으로
        return DR._finish(V, m["faces"])
    return f


def sash():
    """남보라 넓은 허리띠: 굵은 주름 세 단 + 옆 매듭 + 두 자락."""
    def folds(u, v):
        b = min(v + 0.05 * math.sin(2 * math.pi * u), 0.99999) * 3
        b = max(0.0, b)
        return 0, 0.0, 2 * (b - int(b)) - 1
    out = cloth("Torso", (SASH,), y0=-1.08, y1=-0.36, size=lambda v: (1.08, 0.61), n=9, cells=folds, puff=0.05, nv=40)
    k = (-0.52, -0.66, -0.71)
    out.append(("Torso", lambda: DR.ball(k, (0.17, 0.2, 0.13), 32, 20), SASH_D, "grass"))
    for dx, y, w in ((-0.1, -1.3, 0.11), (0.12, -1.18, 0.1)):
        def strip(dx=dx, y=y, w=w):
            P = smooth([(k[0], k[1] - 0.08, k[2]), (k[0] + 0.5 * dx, k[1] - 0.3, k[2] - 0.02 - 0.04 * (dx > 0)), (k[0] + dx, y, k[2] - 0.03 - 0.04 * (dx > 0))], 20)
            m = loft(P, list(np.interp(np.linspace(0, 1, 20), [0, 0.3, 1], [0.07, w, w * 1.15])), 20)
            V = np.array(m["verts"])
            V[:, 2] = k[2] - 0.04 * (dx > 0) + (V[:, 2] - k[2]) * 0.42
            return DR._finish(V, m["faces"])
        out.append(("Torso", strip, SASH if dx < 0 else SASH_D, "grass"))
    return out


def jacket():
    """크림색 짧은 재킷: 앞이 열리고 아랫단과 앞단이 도톰함. 넉넉한 소매에 남보라 소매 끝."""
    out = cloth("Torso", (CREAM,), y0=-0.42, y1=1.045, size=lambda v: (1.1 + 0.05 * v, 0.66 + 0.09 * v), n=8, gap=lambda v: 0.2 + 0.16 * v, fold=0.012, kf=7, nv=44)
    for a, ph in zip(ARMS, (0.0, 1.3)):
        out += cloth(a, (CREAM,), y0=-0.52, y1=1.11, size=lambda v: (0.6 + 0.045 * v, 0.6 + 0.045 * v), n=4.5, fold=0.014, kf=6, nv=40, phase=ph)
        out.append((a, lambda: DR.ring_tube(lambda t: _sq(t, -0.55, 0.6), lambda t, b: (0.1, 0.11), 96, 16), SASH, "grass"))
    col = lambda: DR.ring_tube(DR._neck_path(0.7, 0.58, 0.97, 1.07), lambda a, b: (0.13, 0.12))
    out.append(("Torso", col, CREAM_D, "grass"))
    for s in (-1, 1):                                            # 앞단: 목에서 아랫단까지 도톰한 줄
        P = [(s * 0.29, 0.9, -0.71), (s * 0.31, 0.5, -0.735), (s * 0.35, 0.05, -0.765), (s * 0.4, -0.34, -0.785)]
        out.append(("Torso", (lambda P=P: loft(smooth(P, 24), [0.062] * 24, 16)), CREAM_D, "grass"))
    return out


def dj():
    i, t = jj_hair.tie_at(12)
    s = np.cross(t, [0, 1.0, 0])
    s /= np.linalg.norm(s)
    u = np.cross(s, t)
    tie = lambda: DR.ring_tube(lambda a: i + 0.135 * (s * math.cos(a) + u * math.sin(a) * 0.75), lambda a, b: (0.05, 0.07), 48, 16)
    ms = jacket() + sash() + [(l, boot_cuff(l), BOOT_D, "grass") for l in LEGS]
    c = (-0.7, 0.42, -0.81, 0.21)
    ms += [("Torso", (lambda k=k: crest(*c)[k][0]), crest(*c)[k][1], "grass") for k in range(4)]
    ms += [("Head", lambda: jj_hair.inner(3801), VIOLET, "hair"), ("Torso", lambda: jj_hair.tail(3801), JADE, "hair"), ("Torso", lambda: jj_hair.tail_in(3801), VIOLET, "hair"),
           ("Torso", tie, BRASS, "grass")]
    return Q(SKIN_D, ("jj_dream", JADE), 3801, 1.0, boots(), ms, ((-0.34, PANTS), (-2, BOOT_D)), 0.45, kind="cardi", main=SHIRT, inner=SHIRT, waist=SASH, arm=CREAM, sleeve=-0.55)


# ------------------------------------------------------------------ 협회장
def shoes():
    """왼발 빨강, 오른발 파랑. 앞코가 앞으로 길게 나와 정면과 위에서 모두 보임."""
    ex, ms = [], []
    for l, c, d in zip(LEGS, (RED, BLUE), ("#8E2420", "#1C4F92")):
        s = _side(l)
        ex += [foot(l, -0.95, -0.52, 1.14, -0.6, 0.58, c, 0.44), foot(l, -1.03, -0.9, 1.24, -0.86, 0.64, d, 0.485)]
        ms.append((l, (lambda s=s: toe(s)), c, "grass"))
        ms.append((l, (lambda s=s: tube([(s * 0.05 + x, y, -0.87) for x, y in ((-0.13, -0.83), (0.13, -0.83), (0.13, -0.66), (-0.13, -0.66))], 0.04, True, 12)), BRASS, "grass"))
    return ex, ms


def toe(s):
    """둥글고 도톰한 앞코."""
    x0, x1 = (-0.44, 0.6) if s > 0 else (-0.6, 0.44)
    m = DR.ball((0, 0, 0), 1.0, 56, 36)
    V = np.array(m["verts"])
    P = np.sign(V) * np.abs(V) ** 0.55
    P = np.stack([(x0 + x1) / 2 + P[:, 0] * (x1 - x0) / 2, -0.75 + 0.2 * P[:, 1], -0.52 + 0.34 * P[:, 2]], 1)
    return DR._finish(P, m["faces"])


def coat():
    """자둣빛 긴 코트: 몸통 + 두 다리를 따라 움직이는 자락 + 넓은 소매단, 놋쇠 단추 두 줄, 크림색 목깃."""
    hem = lambda lim: (lambda u, v: (1 if v > lim else 0, 0.0, 0.0))
    out = cloth("Torso", (PLUM,), y0=-1.14, y1=1.045, size=lambda v: (1.08 + 0.02 * math.cos(2 * math.pi * v), 0.65 + 0.04 * math.cos(2 * math.pi * v)), n=8, nv=50)
    for l, ph in zip(LEGS, (0.0, 1.1)):
        out += cloth(l, (PLUM, PLUM_D), y0=-0.44, y1=0.98, size=lambda v: (0.6 + 0.05 * v, 0.62 + 0.13 * v), n=5, fold=0.022, kf=8, cells=hem(0.9), phase=ph)
    for a, ph in zip(ARMS, (0.0, 1.7)):
        out += cloth(a, (PLUM,), y0=-0.42, y1=1.11, size=lambda v: (0.6 + 0.02 * v, 0.6 + 0.02 * v), n=4.5, nv=40, phase=ph)
        out += cloth(a, (PLUM_D,), y0=-0.62, y1=-0.32, size=lambda v: (0.69, 0.69), n=4.5, nv=14)
    belt = cloth("Torso", (PLUM_D,), y0=-0.62, y1=-0.38, size=lambda v: (1.13, 0.71), n=8, nv=16)
    out += belt
    out.append(("Torso", lambda: tube([(-0.16, -0.59, -0.77), (0.16, -0.59, -0.77), (0.16, -0.41, -0.77), (-0.16, -0.41, -0.77)], 0.045, True, 12), BRASS, "grass"))
    out += [("Torso", (lambda s=s, y=y: DR.ball((s * 0.36, y, -0.7), (0.1, 0.1, 0.07), 28, 16)), BRASS, "grass") for s in (-1, 1) for y in (0.3, -0.05, -0.82)]
    for s in (-1, 1):                                            # 큰 크림색 목깃 두 쪽
        q = [(0.03, 0.97), (0.5, 1.0), (0.72, 0.84), (0.6, 0.56), (0.34, 0.5), (0.1, 0.72)]
        out.append(("Torso", (lambda s=s: prism([(s * x, y) for x, y in q], -0.8, -0.6)), CREAM, "grass"))
    out.append(("Torso", lambda: DR.ring_tube(DR._neck_path(0.68, 0.57, 0.97, 1.07), lambda a, b: (0.13, 0.12)), CREAM, "grass"))
    c = (0, 0.8, -0.88, 0.17)
    return out + [("Torso", (lambda k=k: crest(*c)[k][0]), crest(*c)[k][1], "grass") for k in range(4)]


def hairpin():
    """쪽을 비스듬히 지나는 작은 옥 비녀: 앞에서 양 끝이 보임."""
    B = jj_hair.BUN
    a, b = B + [-0.5, 0.1, -0.02], B + [0.5, -0.06, -0.02]
    rod = loft([a + (b - a) * t for t in np.linspace(0, 1, 12)], [0.038] * 12, 14)
    return DR.join(rod, DR.ball(a, (0.1, 0.1, 0.1), 28, 18), DR.ball(b, (0.055, 0.055, 0.055), 20, 14))


def hj():
    ex, sh = shoes()
    ears = [("Head", (lambda s=s: DR.ball((s * 0.655, -0.2, -0.08), 0.06, 22, 14)), JADE_L, "grass") for s in (-1, 1)]
    ms = coat() + sh + [("Head", hairpin, JADE_L, "grass")] + ears
    return Q(SKIN_H, ("jj_updo", SILVER), 3802, 1.0, ex, ms, ((0.1, PLUM_D), (-0.55, STOCK), (-2, "#2A2030")), 0.25, kind="hoodie", main=PLUM, trim=PLUM, inner=CREAM, arm=PLUM, sleeve=-0.6)


JJ_CAST = {"jj_dj": dj(), "jj_hj": hj()}
PK.PK_CAST.update(JJ_CAST)


def check(name):
    s = JJ_CAST[name]
    return list(DR.check_gaps(s)) + list(DR.mesh_check(name, s)) + list(DR.side_check(s)) + list(PK.hair_dig(s))


if __name__ == "__main__":
    eng = sys.argv[1]
    names = sys.argv[2:] or list(JJ_CAST)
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
