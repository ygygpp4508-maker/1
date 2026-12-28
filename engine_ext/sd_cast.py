# -*- coding: utf-8 -*-
"""39편 "방패만 100개 든 기사" 브람(지금·방패 지게·십 년 전)과 로안(17살·7살). 완전 오리지널, 전부 자체 디자인·직접 모델링(상업용 OK).
실제 작품의 인물·갑옷·문장을 따르지 않음 (글자·상표·종교·나라 문양 없음).
    python make_faces_rb.py <engine_root> sd:br,ro,extra
    python sd_cast.py <engine_root> [name ...]   /   python sd_cast.py --check [name ...]

- sd_br 브람 (키 1.16), sd_brp 방패 지게를 멘 브람, sd_br0 십 년 전 브람 (키 1.14): 표정 sd_br_*
- sd_ro 로안 17살 (키 0.96), sd_ro0 로안 7살 (키 0.62): 표정 sd_ro_*
다른 병사도 같은 군복: import sd_cast; ex, ms = sd_cast.uniform()  (다리 색은 sd_cast.UNI_LEGS, 칠하기 인자는 **sd_cast.UNI)
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kk_cast as KK  # noqa: E402
import yg_cast_b as YB  # noqa: E402
import sd_hair  # noqa: E402

WL, PK, DR, MU, GP = KK.WL, KK.PK, KK.DR, KK.MU, KK.GP
Q, prism, tube, loft, smooth, cloth, revolve = KK.Q, KK.prism, KK.tube, KK.loft, KK.smooth, KK.cloth, WL.revolve
ARMS, LEGS, _ss = KK.ARMS, KK.LEGS, KK._ss
DR.dr_hair = MU.mu_hair = GP.gp_hair = PK.pk_hair = sd_hair

TEAL, TEAL_D, TEAL_L = "#6F9C98", "#4D7876", "#A6C4BE"
PAD, PAD_D = "#3F5A60", "#334A50"
SILVER, SILVER_D, SILVER_L, SPAD = "#C6D2DC", "#93A3B3", "#E6EDF2", "#55627A"
VERM, VERM_D = "#D9553A", "#A93C27"
CREAM, CREAM_D, WHITE = "#F3E6C8", "#DCC99E", "#F7F3E8"
CHEST, CHEST_D, CHEST_L, BRASS = "#6B4030", "#4B2C21", "#8E5C44", "#D3A447"
NAVY, NAVY_D, MUST, MUST_D = "#34487E", "#26365F", "#DBAA3F", "#AD8128"
YEL, YEL_D, DENIM, DENIM_D = "#F3C945", "#D9A92C", "#5D8BB4", "#466F96"
IRON, IRON_D, WOOD, WOOD_D = "#8C8B84", "#6F6E68", "#A3754A", "#7C5535"
SHIELD = ("#3F8C8A", "#E8D3A6", "#D98A5B", "#D0A13C")
GOLD_D, GOLD_H, SIL_D, SIL_H, PLUM_D, PLUM = "#C48C42", "#FFDC8C", "#CFC8B8", "#FBF7EC", "#3F1428", "#8E3A5C"
SKIN_B, SKIN_R = "#EFC7A0", "#F5D0B0"


# ------------------------------------------------------------------ 갑옷
def scratch(part, P, col):
    """옅은 흠집: 짧고 도톰하게 돋은 줄."""
    return (part, lambda: loft(smooth(P, 14), list(0.034 * np.sin(np.linspace(0.35, math.pi - 0.35, 14)) + 0.006), 12), col, "grass")


def dome(a, c=(0, 0.8, 0), r=(0.77, 0.47, 0.77), low=0.6):
    """둥근 어깨판: 아래를 low 높이에서 자른 반구 + 도톰한 테."""
    prof = [(0.0, low + 0.03)] + [(r[0] * math.cos(t), max(low, c[1] + r[1] * math.sin(t))) for t in np.linspace(math.asin((low - c[1]) / r[1]), math.pi / 2, 26)]
    return (a, lambda: revolve(prof, 72))


def armor(c, d, l, pad, worn=True):
    """몸통판, 허리 아래 두 단 치마판, 허벅지판, 어깨판 두 단, 팔뚝 보호대, 정강이판, 장화. (extras, meshes)"""
    hem = lambda lim: (lambda u, v: (1 if v > lim else 0, 0.0, 0.0))
    chest = lambda v: (1.09 - 0.02 * v, 0.68 + 0.13 * math.sin(math.pi * min(1.0, 0.18 + 0.8 * v)) ** 1.5)
    ms = cloth("Torso", (c,), y0=-0.46, y1=1.045, size=chest, n=5.5, nv=44, dip=0.1)
    ms += cloth("Torso", (c, d), y0=-1.0, y1=-0.66, size=lambda v: (1.1 + 0.05 * v, 0.7 + 0.07 * v), n=6.5, nv=20, cells=hem(0.68))
    for g in LEGS:                                                # 허벅지판: 다리를 따라 움직임
        ms += cloth(g, (c, d), y0=0.22, y1=1.09, size=lambda v: (0.6 + 0.045 * v, 0.63 + 0.07 * v), n=5, nv=26, cells=hem(0.85))
        ms.append((g, lambda: DR.ball((0, -0.03, -0.5), (0.37, 0.27, 0.24), 36, 24), l, "grass"))
        ms += cloth(g, (c,), y0=-0.52, y1=-0.12, size=lambda v: (0.57 + 0.02 * v, 0.6 + 0.02 * v), n=5, nv=18)
        ms.append(KK.cuff(g, -0.55, 0.57, (0.085, 0.1), CHEST_L))
        ms.append(KK.sole(g, CHEST, out=0.57, front=0.6, y0=-0.96, y1=-0.55, heel=0.585))
        ms.append(KK.sole(g, CHEST_D, out=0.615, front=0.875))
        ms.append((g, (lambda s=KK._side(g): KK.toe(s)), CHEST, "grass"))
    for a in ARMS:
        ms += cloth(a, (d,), y0=0.3, y1=0.72, size=lambda v: (0.63 + 0.04 * v, 0.63 + 0.04 * v), n=3.4, nv=20)
        ms.append(dome(a) + (c, "grass"))
        ms.append((a, lambda: DR.ring_tube(lambda t: np.array([0.775 * math.sin(t), 0.63, -0.775 * math.cos(t)]), lambda t, b: (0.075, 0.075), 84, 16), l, "grass"))
        ms += cloth(a, (c,), y0=-0.58, y1=-0.02, size=lambda v: (0.6 + 0.045 * (1 - v), 0.6 + 0.045 * (1 - v)), n=4, nv=22)
        for y, h in ((-0.03, 0.62), (-0.6, 0.585)):
            ms.append((a, (lambda y=y, h=h: DR.ring_tube(lambda t: KK._sq(t, y, h, 4.0), lambda t, b: (0.065, 0.07), 96, 16)), l, "grass"))
    ms += cloth("Torso", (CHEST,), y0=-0.7, y1=-0.44, size=lambda v: (1.14, 0.755), n=6.5, nv=14)
    ms.append(("Torso", lambda: DR.join(*[tube([(x, -0.57 + y, -0.81) for x, y in ((-0.2, -0.13), (0.2, -0.13), (0.2, 0.13), (-0.2, 0.13))], 0.055, True, 14)]), BRASS, "grass"))
    if worn:
        ms += [scratch("Torso", [(0.62, 0.06, -0.775), (0.5, 0.14, -0.8), (0.36, 0.19, -0.812)], l), scratch("Torso", [(0.6, -0.1, -0.76), (0.5, -0.05, -0.785), (0.42, -0.02, -0.795)], l),
               scratch("Torso", [(-0.66, 0.3, -0.765), (-0.56, 0.2, -0.79), (-0.5, 0.07, -0.795)], l)]
        for a, sg in zip(ARMS, (-1, 1)):
            E = lambda th, ph: (0.775 * math.cos(ph) * math.sin(th), 0.8 + 0.475 * math.sin(ph), -0.775 * math.cos(ph) * math.cos(th))
            ms.append(scratch(a, [E(0.5 * sg, 0.32), E(0.34 * sg, 0.45), E(0.2 * sg, 0.52)], l))
    return [], ms


def scarf(col, dark):
    """목을 두 번 두른 도톰한 목도리와 앞으로 늘어진 한 자락."""
    ms = [("Torso", lambda: DR.ring_tube(DR._neck_path(0.75, 0.80, 0.80, 1.02), lambda a, b: (0.18 + 0.012 * math.sin(3 * a), 0.165 + 0.01 * math.sin(4 * a + 1))), col, "grass"),
          ("Torso", lambda: DR.ring_tube(DR._neck_path(0.70, 0.70, 0.91, 1.12), lambda a, b: (0.13, 0.105 + 0.008 * math.sin(3 * a))), dark, "grass")]
    P = [(-0.36, 0.76, -0.95), (-0.41, 0.56, -0.985), (-0.44, 0.28, -0.975), (-0.42, -0.02, -0.96)]
    ms += [("Torso", lambda: KK.flat(P, [0.13, 0.2, 0.22, 0.23], 0.42), col, "grass"), ("Torso", lambda: DR.ball((-0.35, 0.78, -0.985), (0.19, 0.18, 0.12), 32, 20), dark, "grass")]
    ms.append(("Torso", lambda: KK.flat([(-0.435, 0.11, -0.965), (-0.425, 0.0, -0.965)], [0.25, 0.25], 0.55), dark, "grass"))
    return ms


def br():
    ex, ms = armor(TEAL, TEAL_D, TEAL_L, PAD)
    c, u, v, r = sd_hair.tie_ring()
    ms = ms + scarf(CREAM, CREAM_D) + [("Head", KK.ring(c, u, v, r, (0.05, 0.065)), CHEST_L, "grass"), ("Head", lambda: sd_hair.beard(3901), "#FFFFFF", "hair")]
    return Q(SKIN_B, ("sd_wave", GOLD_H), 3901, 1.16, ex, ms, ((-0.5, PAD), (-2, CHEST)), 0.45, kind="hoodie", main=PAD, trim=PAD, inner=PAD, arm=PAD, sleeve=-0.62)


def cape():
    """등판 뒤로 0.2 물린 망토 (갑옷 등판과 겹치지 않음). 윗부분은 목 테 속으로 모임."""
    m = YB.cape_mesh(L=2.8, flare=0.62)
    V = np.array(m["verts"])
    V[:, 2] += 0.23
    k = np.array([_ss(y, 0.55, 0.97) for y in V[:, 1]])
    V[:, 0] *= 1 - 0.16 * k
    V[:, 1] += 0.09 * k
    V[:, 2] -= 0.12 * np.array([_ss(y, 0.9, 1.06) for y in V[:, 1]])
    return DR._finish(V, m["faces"])


def br0():
    ex, ms = armor(SILVER, SILVER_D, SILVER_L, SPAD, worn=False)
    ms = ms + [("Torso", cape, VERM, "grass"), ("Torso", lambda: DR.ring_tube(DR._neck_path(0.74, 0.79, 0.9, 1.07), lambda a, b: (0.17, 0.155)), VERM, "grass"),
               ("Torso", lambda: DR.ball((0, 0.86, -0.97), (0.16, 0.16, 0.1), 32, 20), BRASS, "grass")]
    return Q(SKIN_B, ("sd_gold", GOLD_H), 3902, 1.14, ex, ms, ((-0.5, SPAD), (-2, CHEST)), 0.45, kind="hoodie", main=SPAD, trim=SPAD, inner=SPAD, arm=SPAD, sleeve=-0.62)


# ------------------------------------------------------------------ 방패 지게
RS, TH = 1.3 / 1.16, 0.28 / 1.16                                   # 규격(지름 2.6, 두께 0.28)을 키 1.16 몸 좌표로
#        (x, y) 다섯 겹. 같은 겹끼리는 서로 닿지 않고, 겹 사이는 0.45
STACK = (((-1.32, 0.95), (1.32, 0.95), (0.0, 2.8)), ((0.0, 0.2), (-1.42, 1.95), (1.42, 1.95), (0.0, 3.72)), ((-1.2, 0.0), (1.2, 0.0), (-1.18, 2.9), (1.18, 2.9)),
         ((0.0, 1.0), (-1.75, -0.45), (1.75, -0.45), (0.0, 3.3), (-1.98, 1.95), (1.98, 1.95)), ((-1.16, 0.55), (1.16, 0.55), (0.0, 2.55)))
COLS = ((0, 2, 3), (1, 3, 1, 0), (2, 0, 1, 2), (3, 1, 0, 2, 0, 3), (1, 2, 0))        # 이웃한 방패끼리 색이 다르게
Z0, DZ = 1.42, 0.45


def _discs():
    for j, L in enumerate(STACK):
        for i, (x, y) in enumerate(L):
            yield x, y, Z0 + DZ * j, (1 if j == len(STACK) - 1 else -1), COLS[j][i]


def _turn(prof, x, y, z, s, nu=56):
    """(반지름, 앞으로 나온 높이) 단면을 방패 앞뒤 축으로 돌림. s = -1 이면 앞면이 앞(-z)."""
    m = revolve(prof, nu)
    V = np.array(m["verts"])
    P = np.stack([x + V[:, 0], y + V[:, 2] * (1 if s > 0 else -1) * -1, z + s * V[:, 1]], 1)
    n = np.cross(P[m["faces"][0][1]] - P[m["faces"][0][0]], P[m["faces"][0][2]] - P[m["faces"][0][0]])
    a = np.cross(V[m["faces"][0][1]] - V[m["faces"][0][0]], V[m["faces"][0][2]] - V[m["faces"][0][0]])
    a = np.array([a[0], a[2] * (1 if s > 0 else -1) * -1, s * a[1]])
    F = m["faces"] if np.dot(n, a) > 0 else [f[::-1] for f in m["faces"]]
    return DR._finish(P, F)


def pack():
    """등에 진 지게와 방패 스무 장."""
    h = TH / 2
    wood = [(0.0, -h), (RS - 0.08, -h), (RS - 0.05, -h + 0.03), (RS - 0.05, h - 0.03), (RS - 0.08, h), (0.6 * RS, h + 0.02), (0.0, h + 0.035)]
    rim = [(RS - 0.17, -h - 0.03), (RS - 0.03, -h - 0.035), (RS, -h + 0.02), (RS, h + 0.0), (RS - 0.03, h + 0.05), (RS - 0.13, h + 0.055), (RS - 0.17, h + 0.03), (RS - 0.17, -h - 0.03)]
    boss = [(0.0, h)] + [(0.215 * math.cos(t), h + 0.03 + 0.17 * math.sin(t)) for t in np.linspace(-0.3, math.pi / 2, 14)]
    D = list(_discs())
    ms = [("Torso", (lambda k=k: DR.join(*[_turn(wood, x, y, z, s) for x, y, z, s, c in D if c == k])), SHIELD[k], "grass") for k in range(4)]
    ms.append(("Torso", lambda: DR.join(*[_turn(rim, x, y, z, s) for x, y, z, s, _c in D]), IRON, "grass"))
    ms.append(("Torso", lambda: DR.join(*[_turn(boss, x, y, z, s, 32) for x, y, z, s, _c in D]), IRON_D, "grass"))
    rod = lambda P, r: loft([np.array(p, float) for p in P], [r] * len(P), 16)
    ms.append(("Torso", lambda: DR.join(*[rod([(s * 0.52, y, 1.0) for y in np.linspace(-0.95, 2.1, 8)], 0.085) for s in (-1, 1)], *[rod([(x, y, 0.84) for x in np.linspace(-0.78, 0.78, 6)], 0.075) for y in (-0.6, 0.25, 0.85)],
                                         *[rod([(s * 0.52, -0.85, z) for z in np.linspace(0.95, 3.35, 8)], 0.085) for s in (-1, 1)]), WOOD_D, "grass"))
    for s in (-1, 1):                                             # 어깨끈: 등에서 어깨를 넘어 허리띠까지
        P = [(s * 0.6, 0.7, 0.86), (s * 0.6, 1.02, 0.72), (s * 0.6, 1.14, 0.3), (s * 0.6, 1.14, -0.3), (s * 0.6, 1.02, -0.74), (s * 0.6, 0.72, -0.86), (s * 0.62, 0.2, -0.86), (s * 0.64, -0.44, -0.79)]
        ms.append(("Torso", (lambda P=P: loft(smooth(P, 44), [0.085] * 44, 16)), CHEST_L, "grass"))
    return ms


def brp():
    s = br()
    s["meshes"] = s["meshes"] + pack()
    return s


# ------------------------------------------------------------------ 군복
def uniform():
    """적군 병사 옷: 남색 누비 윗옷, 겨자색 깃과 허리띠, 짙은 밤색 바지와 장화. (extras, meshes)"""
    def quilt(nu, nv, lim=2.0):
        def f(u, v):                                              # 굵은 세로 누비 골
            return (1 if v > lim else 0), 2 * ((u * nu + 0.5) % 1.0) - 1, 0.0
        return f
    ms = cloth("Torso", (NAVY,), y0=-0.62, y1=1.045, size=lambda v: (1.075, 0.635), n=7, nv=60, cells=quilt(14, 1), puff=0.045, dip=0.06, m=154)
    for g in LEGS:
        ms += cloth(g, (NAVY,), y0=0.26, y1=1.09, size=lambda v: (0.58 + 0.07 * v, 0.6 + 0.08 * v), n=5, nv=34, cells=quilt(8, 1), puff=0.04, m=128)
        ms.append(KK.cuff(g, 0.25, 0.63, (0.06, 0.07), MUST))
        ms.append(KK.cuff(g, -0.5, 0.57, (0.09, 0.1), CHEST_L))
        ms.append(KK.sole(g, CHEST, out=0.57, front=0.6, y0=-0.96, y1=-0.5, heel=0.585))
        ms.append(KK.sole(g, CHEST_D, out=0.615, front=0.875))
        ms.append((g, (lambda s=KK._side(g): KK.toe(s)), CHEST, "grass"))
    for a in ARMS:
        ms += cloth(a, (NAVY,), y0=-0.5, y1=1.1, size=lambda v: (0.585 + 0.02 * v, 0.585 + 0.02 * v), n=4.5, nv=60, cells=quilt(8, 1), puff=0.04, m=128)
        ms.append((a, lambda: DR.ring_tube(lambda t: KK._sq(t, -0.53, 0.59, 4.5), lambda t, b: (0.085, 0.1), 96, 16), MUST, "grass"))
    ms += KK.sash(MUST, MUST_D, y0=-0.74, y1=-0.44, size=(1.13, 0.72), kx=0.4, L=0.5, w=0.1)
    ms.append(("Torso", lambda: DR.ring_tube(DR._neck_path(0.7, 0.62, 0.95, 1.06), lambda a, b: (0.13, 0.13)), MUST, "grass"))
    ms.append(("Torso", lambda: DR.join(*[DR.ball((0, y, -0.72), (0.09, 0.09, 0.06), 26, 16) for y in (0.62, 0.21, -0.2)]), BRASS, "grass"))
    return [], ms


UNI_LEGS = ((-0.5, "#5A4A48"), (-2, CHEST))
UNI = dict(kind="hoodie", main=NAVY, trim=NAVY, inner=NAVY, arm=NAVY, sleeve=-0.56)


def ro():
    ex, ms = uniform()
    return Q(SKIN_R, ("sd_plum", PLUM), 3903, 0.96, ex, ms, UNI_LEGS, 0.45, **UNI)


def ro0():
    """해바라기 마을 아이: 노란 윗옷, 하늘빛 멜빵 바지."""
    ms = cloth("Torso", (YEL,), y0=-0.7, y1=1.045, size=lambda v: (1.07 + 0.02 * v, 0.63 + 0.02 * v), n=7, nv=36, fold=0.008, kf=7, dip=0.05)
    ms.append(("Torso", lambda: DR.ring_tube(DR._neck_path(0.68, 0.6, 0.95, 1.05), lambda a, b: (0.1, 0.1)), YEL_D, "grass"))
    for a, ph in zip(ARMS, (0.0, 1.5)):
        ms += cloth(a, (YEL,), y0=-0.42, y1=1.09, size=lambda v: (0.59 + 0.04 * v, 0.59 + 0.04 * v), n=4.5, fold=0.012, kf=6, nv=36, phase=ph)
        ms.append((a, lambda: DR.ring_tube(lambda t: KK._sq(t, -0.44, 0.6, 4.5), lambda t, b: (0.075, 0.085), 96, 16), YEL_D, "grass"))
    ms += cloth("Torso", (DENIM,), y0=-1.02, y1=-0.36, size=lambda v: (1.14, 0.71), n=7, nv=20)
    bib = [(-0.62, -0.5), (0.62, -0.5), (0.62, 0.34), (0.54, 0.42), (-0.54, 0.42), (-0.62, 0.34)]
    ms.append(("Torso", lambda: prism(bib, -0.785, -0.6), DENIM, "grass"))
    ms.append(("Torso", lambda: prism([(-0.3, -0.18), (0.3, -0.18), (0.3, 0.16), (-0.3, 0.16)], -0.85, -0.75), DENIM_D, "grass"))
    for s in (-1, 1):
        P = [(s * 0.5, 0.3, -0.76), (s * 0.5, 0.75, -0.74), (s * 0.52, 1.06, -0.6), (s * 0.52, 1.13, 0.0), (s * 0.5, 1.03, 0.6), (s * 0.4, 0.4, 0.71), (s * 0.3, -0.4, 0.74)]
        ms.append(("Torso", (lambda P=P: loft(smooth(P, 40), [0.085] * 40, 16)), DENIM_D, "grass"))
        ms.append(("Torso", (lambda s=s: DR.ball((s * 0.49, 0.3, -0.835), (0.11, 0.11, 0.07), 28, 18)), BRASS, "grass"))
    for g, ph in zip(LEGS, (0.0, 1.3)):
        ms += cloth(g, (DENIM,), y0=-0.48, y1=1.09, size=lambda v: (0.575 + 0.03 * v, 0.585 + 0.04 * v), n=5, fold=0.012, kf=6, phase=ph)
        ms.append(KK.cuff(g, -0.5, 0.6, (0.085, 0.1), "#A9C8E0"))
        ms.append(KK.sole(g, CHEST_L, out=0.56, front=0.6, y0=-0.96, y1=-0.6, heel=0.58))
        ms.append(KK.sole(g, CHEST_D, out=0.615, front=0.875))
        ms.append((g, (lambda s=KK._side(g): KK.toe(s)), CHEST_L, "grass"))
    ms += KK.rag("Right Leg", 0.02, 0.1, 0.42, 0.4, -0.72, -0.5, YEL_D, 0.12)
    return Q(SKIN_R, ("sd_plum0", PLUM), 3904, 0.62, [], ms, ((-0.6, DENIM), (-2, CHEST_L)), 0.45, kind="hoodie", main=YEL, trim=YEL, inner=YEL, arm=YEL, sleeve=-0.48)


SD_CAST = {"sd_br": br(), "sd_brp": brp(), "sd_br0": br0(), "sd_ro": ro(), "sd_ro0": ro0()}
_G, _P = (GOLD_D, GOLD_H, SIL_D, SIL_H), (PLUM_D, PLUM, PLUM_D, PLUM)
DYE = {"sd_br": _G, "sd_brp": _G, "sd_br0": _G, "sd_ro": _P, "sd_ro0": _P}   # (그늘, 밝은 결, 은빛 그늘, 은빛)
PK.PK_CAST.update(SD_CAST)


def check(name):
    s = SD_CAST[name]
    return list(DR.check_gaps(s)) + list(DR.mesh_check(name, s)) + list(DR.side_check(s)) + list(PK.hair_dig(s))


def dye(eng, name):
    """다발 사이 그늘에서 밝은 결로 이어지는 명암과 은빛 칸을 머릿결 그림에 곱해 넣음."""
    c0, c1, s0, s1 = map(PK.hexc, DYE[name])
    out = os.path.join(eng, "assets", "avatars_classic", name)
    f = os.path.join(out, "hair.png")
    im = np.asarray(Image.open(f).convert("RGB"), dtype=np.float32)
    v = np.linspace(0.0, 1.0, im.shape[0])                        # 그림 맨 위 = 그늘
    k = np.array([_ss(x, 0.0, sd_hair.GOLD_TOP) if x < 0.66 else _ss(x, sd_hair.SIL, 1.0) for x in v])[:, None]
    sil = (v >= 0.66)[:, None]
    row = np.where(sil, s0 * (1 - k) + s1 * k, c0 * (1 - k) + c1 * k)[:, None, :]
    Image.fromarray(np.clip(im * row / 255.0, 0, 255).astype(np.uint8)).save(f)
    f = os.path.join(out, "avatar.json")
    av = json.load(open(f))
    for q in av["accessories"]:
        if q.get("texture") == "hair.png":
            q["tint"] = [1.0, 1.0, 1.0]
    json.dump(av, open(f, "w"))


def build(eng, name):
    PK.build(eng, name)
    dye(eng, name)


if __name__ == "__main__":
    eng = sys.argv[1]
    names = sys.argv[2:] or list(SD_CAST)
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
