# -*- coding: utf-8 -*-
"""42편 "답을 다 아는데 0점 맞는 아이" 해솔·누나·보미. 완전 오리지널, 전부 자체 디자인·직접 모델링(상업용 OK).
실제 작품의 인물·의상을 따르지 않음 (글자·상표 없음). 칠하기·검사는 pk_cast(28편), 천 덮개는 wl_cast(34편), 밑창·띠는 kk_cast(38편), 별 단추는 yr_cast(41편).
    python make_faces_rb.py <engine_root> zt:hs,nu,bm,extra
    python zt_cast.py <engine_root> [name ...]   /   python zt_cast.py --check [name ...]

- zt_hs 해솔 (키 0.84, 표정 zt_hs_*), zt_nu 누나 (키 0.95, 표정 zt_nu_*), zt_bm 보미 (키 0.82, 표정 zt_bm_*)
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import yr_cast as YR  # noqa: E402
import zt_hair  # noqa: E402

KK, PK, DR, MU, GP = YR.KK, YR.PK, YR.DR, YR.MU, YR.GP
Q, prism, tube, loft, smooth, cloth = YR.Q, YR.prism, YR.tube, YR.loft, YR.smooth, YR.cloth
ARMS, LEGS, _ss = YR.ARMS, YR.LEGS, YR._ss
_side, _sq, sole, toe, cuff, flat, ring, star = YR._side, YR._sq, YR.sole, YR.toe, YR.cuff, YR.flat, YR.ring, YR.star
DR.dr_hair = MU.mu_hair = GP.gp_hair = PK.pk_hair = zt_hair

CREAM, CREAM_D, WHITE = "#FBEFD6", "#E6D2A8", "#FAF6EC"
SKY, SKY_D, SKY_L = "#86C1EA", "#5A9ACB", "#C4E2F7"
NAVY, NAVY_D, GOLD = "#2E3E73", "#212D57", "#F0BE3F"
TEAL, TEAL_D, TEAL_L = "#2F9E94", "#20766F", "#8FD6CC"
SKIRT, SKIRT_D = "#5C93CC", "#4173AB"
SHOE, SHOE_D, SHOE_N, SHOE_ND, SHOE_B, SHOE_BD = "#A85F3C", "#6F3B24", "#6B4A3A", "#452E24", "#D9707F", "#A94C5B"
RED, WOOD, YEL = "#E0322F", "#F0CF9C", "#FFD23F"
SKIN_H, SKIN_N, SKIN_B = "#F7D3B2", "#F8D8BC", "#FBDDC8"
HAIR = {"zt_hs": ("#2348A8", "#2F5FD0", "#6C95F0"), "zt_nu": ("#2348A8", "#2F5FD0", "#6C95F0"), "zt_bm": ("#DB7F97", "#F4A6B8", "#FFCDD6")}


def uniform(y0=-0.98, seed=0.0):
    """시험 탑 제복: 크림색 웃옷, 넓은 하늘색 목깃(앞이 V 로 열림), 별 단추 하나, 하늘색 소매 끝."""
    out = cloth("Torso", (CREAM,), y0=y0, y1=1.04, size=lambda v: (1.055 + 0.02 * v, 0.62 + 0.04 * v), n=8.5, nv=40, fold=0.006, kf=6)
    band = lambda u, v: (1 if v > 0.8 else 0, 0.0, 0.0)
    out += cloth("Torso", (SKY, SKY_D), y0=0.42, y1=1.12, size=lambda v: (1.12 + 0.03 * v, 0.7 + 0.06 * v), n=7.5, gap=lambda v: 0.045 + 0.385 * v ** 1.3, cells=band, nv=26, m=176)
    out.append(("Torso", ring(0.68, 0.73, 1.03, 1.12, (0.12, 0.1)), SKY, "grass"))
    out.append(("Torso", lambda: star(0, 0.5, 0.18, -0.86, -0.67), GOLD, "grass"))
    for a, ph in zip(ARMS, (seed, 1.5 + seed)):
        out += cloth(a, (CREAM,), y0=-0.42, y1=1.05, size=lambda v: (0.585 + 0.045 * v, 0.585 + 0.045 * v), n=4.5, fold=0.014, kf=6, nv=36, phase=ph)
        out.append((a, lambda: DR.ring_tube(lambda t: _sq(t, -0.44, 0.61), lambda t, b: (0.085, 0.11), 96, 16), SKY, "grass"))
    return out


def shoes(col, dark, top=-0.7):
    ms = []
    for l in LEGS:
        s = _side(l)
        ms += [sole(l, col, out=0.57, front=0.6, y0=-0.96, y1=top, heel=0.585), sole(l, dark, out=0.612, front=0.87), (l, (lambda s=s: toe(s)), col, "grass")]
    return ms


def sock(l, y0, y1, col=WHITE):
    return cloth(l, (col,), y0=y0, y1=y1, size=lambda v: (0.56, 0.56), n=5, nv=20)


# ------------------------------------------------------------------ 해솔
def hs():
    ms = uniform() + shoes(SHOE, SHOE_D)
    ms += cloth("Torso", (NAVY,), y0=-1.2, y1=-0.76, size=lambda v: (1.12, 0.71), n=8, nv=16)
    hem = lambda u, v: (1 if v > 0.86 else 0, 0.0, 0.0)
    for l, ph in zip(LEGS, (0.0, 1.2)):
        ms += cloth(l, (NAVY, NAVY_D), y0=0.12, y1=0.97, size=lambda v: (0.585 + 0.055 * v, 0.6 + 0.07 * v), n=4.8, fold=0.016, kf=6, cells=hem, nv=32, phase=ph)
    up, down = LEGS[0], LEGS[1]                                    # 화면 오른쪽은 단정히 올린 양말, 왼쪽은 흘러내린 양말
    ms += sock(up, -0.9, -0.3) + [cuff(up, -0.32, 0.545, (0.07, 0.085), SKY)] + sock(down, -0.9, -0.62)
    ms += [cuff(down, y, 0.555, (0.085 + 0.012 * i, 0.09), c) for i, (y, c) in enumerate(((-0.52, SKY), (-0.64, WHITE)))]
    return Q(SKIN_H, ("zt_fluff", "#FFFFFF"), 4201, 0.84, [], ms, ((0.2, NAVY), (-0.6, "skin"), (-0.7, WHITE), (-2, SHOE)), 0.4, kind="hoodie", main=CREAM, trim=CREAM, inner=CREAM, arm=CREAM, sleeve=-0.46)


# ------------------------------------------------------------------ 누나
def pencil():
    """귀 뒤에 꽂은 빨간 연필 (화면 왼쪽): 도톰한 육각 몸, 나무 끝과 심, 지우개."""
    a, b = np.array([0.79, 0.1, -0.5]), np.array([0.82, 0.25, 0.32])
    d = (b - a) / np.linalg.norm(b - a)
    L = np.linalg.norm(b - a)
    body = loft([a + d * t for t in (0.16, 0.4, L - 0.1)], [0.055] * 3, 6)
    tip = loft([a + d * 0.17, a + d * 0.09, a + d * 0.035], [0.05, 0.034, 0.018], 18)
    lead = loft([a + d * 0.05, a + d * 0.01], [0.022, 0.012], 14)
    band = loft([a + d * (L - 0.1), a + d * (L - 0.04)], [0.06, 0.06], 20)
    return [("Head", lambda: body, RED, "grass"), ("Head", lambda: tip, WOOD, "grass"), ("Head", lambda: lead, "#3A2A2E", "grass"), ("Head", lambda: band, GOLD, "grass")]


def apron():
    """청록 앞치마: 가슴판 + 허리끈 + 다리마다 나뉜 앞자락 (걸음을 따라 움직임). 옅은 청록 아랫단."""
    r = 0.16
    q = []
    for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for a in (0, 22, 45, 68, 90):
            t = math.radians(a0 + a)
            q.append((sx * (0.6 - r) + r * math.cos(t), -0.31 + sy * (0.57 - r) + r * math.sin(t)))
    out = [("Torso", lambda: prism(q, -0.8, -0.6), TEAL, "grass"), ("Torso", lambda: flat([(-0.6, 0.17, -0.815), (0, 0.175, -0.82), (0.6, 0.17, -0.815)], [0.085] * 3, 0.5), TEAL_L, "grass")]
    for s in (-1, 1):                                              # 어깨끈
        P = [(s * 0.5, 0.16, -0.76), (s * 0.55, 0.5, -0.83), (s * 0.6, 0.86, -0.84), (s * 0.63, 1.1, -0.6), (s * 0.64, 1.17, 0.0), (s * 0.62, 1.08, 0.66), (s * 0.5, 0.4, 0.84), (s * 0.36, -0.3, 0.78), (s * 0.28, -0.9, 0.76)]
        out.append(("Torso", (lambda P=P: tube(smooth(P, 60), 0.075, False, 16)), TEAL_D, "grass"))
    out += cloth("Torso", (TEAL_D,), y0=-1.17, y1=-0.8, size=lambda v: (1.14, 0.83), n=8, nv=14)
    pocket = [(-0.3, -0.12), (-0.3, -0.36), (-0.2, -0.46), (0.2, -0.46), (0.3, -0.36), (0.3, -0.12)]
    out.append(("Torso", lambda: prism(pocket, -0.87, -0.74), TEAL_L, "grass"))
    return out


def nu():
    ms = uniform(seed=0.7) + apron() + shoes(SHOE_N, SHOE_ND, -0.62) + pencil()

    def cells(u, v):                                               # 앞쪽은 앞치마(0, 단 1), 옆과 뒤는 남색 치마(2, 단 3)
        f = min(u, 1 - u) < 0.155
        return (1 if v > 0.88 else 0) if f else (3 if v > 0.92 else 2), 0.0, 0.0
    ms += cloth("Torso", (NAVY,), y0=-1.22, y1=-0.86, size=lambda v: (1.09, 0.7), n=8, nv=12)
    for l, ph in zip(LEGS, (0.0, 1.1)):
        ms += cloth(l, (TEAL, TEAL_L, NAVY, NAVY_D), y0=-0.36, y1=0.98, size=lambda v: (0.6 + 0.07 * v, 0.58 + 0.2 * _ss(v, 0.0, 0.45) + 0.06 * v), n=5, fold=0.016, kf=7, cells=cells, phase=ph, nv=42, m=160)
        ms += sock(l, -0.9, -0.42)
    c, t = zt_hair.tie_at()
    s = np.cross(t, [0, 0, 1.0])
    s /= np.linalg.norm(s)
    u = np.cross(s, t)
    ms += [("Torso", lambda: zt_hair.braid(4202), "#FFFFFF", "hair"), ("Torso", lambda: DR.ring_tube(lambda a: c + 0.1 * (s * math.cos(a) + u * math.sin(a)), lambda a, b: (0.055, 0.07), 56, 16), TEAL_L, "grass")]
    return Q(SKIN_N, ("zt_braid", "#FFFFFF"), 4202, 0.95, [], ms, ((-0.3, NAVY), (-0.62, WHITE), (-2, SHOE_N)), 0.4, kind="hoodie", main=CREAM, trim=CREAM, inner=CREAM, arm=CREAM, sleeve=-0.46)


# ------------------------------------------------------------------ 보미
def hairpin():
    """노란 머리핀 두 개 (화면 왼쪽 앞머리): 머리 곡면을 따라 도톰하게."""
    out = []
    for y0, y1 in ((0.43, 0.38), (0.33, 0.28)):
        P = [(0.775 * math.sin(a), y0 + (y1 - y0) * k, -0.775 * math.cos(a)) for k, a in zip(np.linspace(0, 1, 12), np.radians(np.linspace(26, 50, 12)))]
        out.append(tube(P, 0.036, False, 16))
    return DR.join(*out)


def bm():
    ms = uniform(seed=1.9) + shoes(SHOE_B, SHOE_BD)
    ms += cloth("Torso", (SKIRT_D,), y0=-1.2, y1=-0.78, size=lambda v: (1.12, 0.72), n=8, nv=14)
    hem = lambda u, v: (1 if v > 0.88 else 0, 0.0, 0.0)
    for l, ph in zip(LEGS, (0.0, 0.9)):
        ms += cloth(l, (SKIRT, SKIRT_D), y0=0.1, y1=0.98, size=lambda v: (0.6 + 0.11 * v, 0.66 + 0.17 * v), n=4.6, fold=0.04, kf=10, cells=hem, phase=ph, nv=34, m=176)
        ms += sock(l, -0.9, -0.34) + [cuff(l, -0.36, 0.545, (0.07, 0.085), SKIRT_D)]
    ms.append(("Head", hairpin, YEL, "grass"))
    return Q(SKIN_B, ("zt_flip", "#FFFFFF"), 4203, 0.82, [], ms, ((0.2, SKIRT_D), (-0.38, "skin"), (-0.7, WHITE), (-2, SHOE_B)), 0.4, kind="hoodie", main=CREAM, trim=CREAM, inner=CREAM, arm=CREAM, sleeve=-0.46)


ZT_CAST = {"zt_hs": hs(), "zt_nu": nu(), "zt_bm": bm()}
PK.PK_CAST.update(ZT_CAST)


def build(eng, name):
    PK.build(eng, name)
    zt_hair.texture(os.path.join(eng, "assets", "avatars_classic", name, "hair.png"), *HAIR[name])


def check(name):
    s = ZT_CAST[name]
    return list(DR.check_gaps(s)) + list(DR.mesh_check(name, s)) + list(DR.side_check(s)) + list(PK.hair_dig(s))


if __name__ == "__main__":
    eng = sys.argv[1]
    names = sys.argv[2:] or list(ZT_CAST)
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
