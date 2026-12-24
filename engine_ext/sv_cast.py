# -*- coding: utf-8 -*-
"""33편 "눈사람의 여름휴가" 사람 인물. 완전 오리지널, 전부 자체 디자인·직접 모델링(상업용 OK).
실제 영화·애니·게임의 인물·로고·의상을 따르지 않음 (상표·글자·훈장 없음). 몸·옷 칠하기·모자 틀·검사는 pk_cast(28편)를 그대로 쓰고
선원 모자, 누빈 겨울 외투, 샌들, 작은 가방만 더함. 눈사람 뭉치는 sv_mung.py. 표정은 새로 리빌딩한 세트만:
    python make_faces_rb.py <engine_root> sv:on,extra
    python sv_cast.py <engine_root> [name ...]   /   python sv_cast.py --check [name ...]
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pk_cast as PK  # noqa: E402
import sv_hair  # noqa: E402

DR, MU, CV, GP = PK.DR, PK.MU, PK.CV, PK.GP
Q, BTN, prism, tube, loft, smooth = PK.Q, PK.BTN, PK.prism, PK.tube, PK.loft, PK.smooth
ARMS, LEGS, _ss = PK.ARMS, PK.LEGS, PK._ss
DR.dr_hair = MU.mu_hair = GP.gp_hair = PK.pk_hair = sv_hair

TEAL, MINT = "#1E5F63", "#74CDB6"
NAVY, NAVY_D, NAVY_L = "#2B4068", "#1E2F50", "#48628F"
CREAM, CREAM_D, GOLD, WHITE = "#FBF1DA", "#E8D8B4", "#E0AE4A", "#FAFAF7"
YELLOW, YELLOW_D, ROPE = "#F8CF4A", "#E3B02C", "#D9C08A"


# ------------------------------------------------------------------ 메시 부품
def revolve(prof, nu=64, tilt=0.0, c=(0, 0, 0), wob=None):
    """(반지름, 높이) 닫힌 단면을 세로축으로 돌린 회전체. wob(각, 높이비율) = 반지름 배율."""
    V, F, m, a = [], [], len(prof), math.radians(tilt)
    hs = [p[1] for p in prof]
    h0, h1 = min(hs), max(hs)
    for i in range(nu):
        t = 2 * math.pi * i / nu
        for r, y in prof:
            r = max(r, 0.002) * (wob(t, (y - h0) / (h1 - h0)) if wob else 1.0)
            x, z = r * math.sin(t), -r * math.cos(t)
            V.append((c[0] + x, c[1] + y * math.cos(a) - z * math.sin(a), c[2] + y * math.sin(a) + z * math.cos(a)))
    for i in range(nu):
        for j in range(m - 1):
            p, q = i * m, ((i + 1) % nu) * m
            F += [[p + j, q + j, q + j + 1], [p + j, q + j + 1, p + j + 1]]
    W = np.array(V, float)
    if sum(np.dot(W[f[0]], np.cross(W[f[1]], W[f[2]])) for f in F) < 0:
        F = [f[::-1] for f in F]
    return DR._finish(V, F)


def neck_ring():
    return DR.ring_tube(DR._neck_path(0.64, 0.53, 0.96, 1.05), lambda a, b: (0.12, 0.11))


def dot(x, y, z, r=0.1):
    return DR.ball((x, y, z), (r, r, r * 0.6), 22, 14)


def tummy(rz=0.4):
    return DR.ball((0, -0.17, -0.33), (0.925, 0.77, rz), 44, 30)


# ------------------------------------------------------------------ 모자
SAIL_RIM, FLAT_RIM = (0.45, 0.34, 0.2), (0.43, 0.33, 0.2)


def _band(rim, off, h):
    b = CV.ring_band(CV.rim_line(*rim), off, h=h)
    CV._fix_winding_outward(b)
    return PK._norm(b.mesh())


def _sailor_top(off):
    """폭신하게 부푼 둥근 윗부분, 뒤의 짧은 리본 두 가닥, 앞의 놋쇠 단추, 기운 천 조각."""
    ri = 0.6 + off
    prof = [(ri - 0.05, 0.0), (ri + 0.03, 0.0), (ri + 0.13, 0.07), (ri + 0.17, 0.17), (ri + 0.1, 0.28), (0.5, 0.35), (0.0, 0.38), (0.0, 0.05), (ri - 0.05, 0.0)]
    top = revolve(prof, 96, 7, (0.0, 0.58, 0.02), wob=lambda t, h: 1 + 0.016 * math.cos(5 * t + 0.7))
    z = ri + 0.1
    tails = DR.join(*[loft(smooth([(s * 0.05, 0.36, z), (s * 0.13, 0.2, z + 0.09), (s * 0.19, -0.02, z + 0.11), (s * 0.24, -0.22, z + 0.07)], 14), [0.055 + 0.03 * q for q in np.linspace(0, 1, 14)], 14) for s in (-1, 1)])
    return top, tails


def sailor(off, col=NAVY, band=NAVY_D):
    """아빠의 낡은 선원 모자 (글자·상징 없음)."""
    top, tails = _sailor_top(off)
    zf = -(0.6 + off + 0.07)
    t, r = math.radians(7), 0.6 + off + 0.18                       # 부푼 테를 도는 크림색 끈, 윗면의 기운 자리
    cord = DR.ring_tube(lambda a: np.array([r * math.sin(a), 0.58 + 0.17 * math.cos(t) + r * math.cos(a) * math.sin(t), 0.02 + 0.17 * math.sin(t) - r * math.cos(a) * math.cos(t)]), lambda a, b: (0.055, 0.055), 96, 14)
    patch = DR.ball((0.24, 0.915, 0.14), (0.17, 0.05, 0.15), 28, 14)
    return [(PK._crown(CV.rim_line(*SAIL_RIM), off, 0.0), col), (_band(SAIL_RIM, off + 0.05, 0.2), band), (top, col), (tails, band),
            (DR.ball((0, 0.565, zf), (0.085, 0.085, 0.06), 24, 14), GOLD), (cord, CREAM_D), (patch, NAVY_L)]


def hung_hat(col=NAVY, band=NAVY_D):
    """목 뒤에 걸어 등 위쪽에 눕힌 같은 모자. 머리 좌표의 모자를 눕혀 몸통 좌표로 옮김 (모자 윗면이 뒤를 봄)."""
    a, k = math.radians(-8), 0.9
    out = []
    for m, c in sailor(0.1, col, band):
        V = np.array(m["verts"]) * k
        V = np.stack([V[:, 0], -V[:, 2], V[:, 1]], 1)              # 위 -> 뒤, 앞 -> 위
        y, z = V[:, 1].copy(), V[:, 2] - 0.45
        V[:, 1], V[:, 2] = y * math.cos(a) - z * math.sin(a), y * math.sin(a) + z * math.cos(a)
        out.append(("Torso", (lambda V=V + np.array([0.0, 0.1, 0.72]), f=m["faces"]: DR._finish(V, f)), c, "grass"))
    P = [(0.5, 0.5, 0.76), (0.58, 0.86, 0.76), (0.66, 1.09, 0.65), (0.7, 1.13, 0.34), (0.71, 1.135, 0.0), (0.69, 1.13, -0.36), (0.62, 1.085, -0.66), (0.5, 0.9, -0.77), (0.28, 0.66, -0.77), (0.0, 0.46, -0.77)]
    cord = lambda: DR.join(*[loft(smooth([(s * x, y, z) for x, y, z in P], 48), [0.05] * 48, 14) for s in (-1, 1)])
    return out + [("Torso", cord, ROPE, "grass"), ("Torso", lambda: DR.ball((0, 0.46, -0.77), (0.1, 0.12, 0.09), 24, 14), "#8A5732", "grass")]


def flat_cap(off, col, dark, visor=None):
    """도톰하고 납작한 모자 + 짧은 앞챙."""
    ri = 0.6 + off
    prof = [(ri - 0.05, 0.0), (ri + 0.02, 0.0), (ri + 0.08, 0.06), (ri + 0.1, 0.15), (ri + 0.02, 0.26), (0.42, 0.33), (0.0, 0.35), (0.0, 0.05), (ri - 0.05, 0.0)]
    rim = CV.rim_line(*FLAT_RIM)
    w = lambda a: _ss(math.cos(a), 0.3, 0.8)
    br, _ = PK._brim(rim, off + 0.13, lambda a: 0.03 + 0.18 * w(a), lambda a: -0.03 * w(a), lambda a: 0.015 + 0.12 * w(a), th=0.08)
    return [(PK._crown(rim, off, 0.0), col), (_band(FLAT_RIM, off + 0.055, 0.2), dark), (revolve(prof, 80, 6, (0, 0.57, 0.02)), col), (br, visor or dark)]


PK.HAT_FN.update(sail=(SAIL_RIM, sailor), flat=(FLAT_RIM, flat_cap))


# ------------------------------------------------------------------ 옷 부품
def sandals(col="#8A5732", strap="#A56B3E"):
    out = []
    for l in LEGS:
        out += [(l, [(0, -0.95, -0.02, 1.14, 0.18, 1.2)], col), (l, [(0, -0.68, 0, 1.12, 0.2, 1.12)], strap)]
    return out


def puffer(col, dark, glove, cuff):
    """누빈 겨울 외투: 굵은 단 세 줄이 번갈아 부푼 몸통과 소매 + 장갑."""
    out = [("Torso", [(0, y, 0, 2.12 + 0.05 * (i % 2), 0.6, 1.32 + 0.12 * (i % 2))], (col, dark)[i % 2]) for i, y in enumerate((0.62, 0.04, -0.54))]
    out += [("Torso", [(0, -0.96, 0, 2.1, 0.26, 1.3)], dark)]
    for a in ARMS:
        out += [(a, [(0, y, 0, 1.14 + 0.1 * (i % 2), 0.48, 1.14 + 0.1 * (i % 2))], (col, dark)[i % 2]) for i, y in enumerate((0.7, 0.24, -0.22))]
        out += [(a, [(0, -0.8, 0, 1.1, 0.5, 1.1)], glove), (a, [(0, -0.54, 0, 1.24, 0.2, 1.24)], cuff)]
    return out


def muffler(col, dark):
    ring = lambda: DR.ring_tube(DR._neck_path(0.7, 0.62, 0.92, 1.04), lambda a, b: (0.17, 0.17))
    tail = lambda: prism([(0.24, 0.98), (0.56, 0.98), (0.64, 0.3), (0.64, 0.0), (0.24, 0.0), (0.24, 0.3)], -0.9, -0.74)
    band = lambda: prism([(0.2, 0.12), (0.68, 0.12), (0.68, 0.27), (0.2, 0.27)], -0.95, -0.72)
    return [("Torso", ring, col, "plain"), ("Torso", tail, col, "grass"), ("Torso", band, dark, "grass")]


def dress(col, hem, y0=0.12):
    """다리를 따라 움직이는 치맛자락 (무릎 위)."""
    return DR.skirt_tail(col, hem, y0)


def baggy(col, dark):
    """통 넓은 몸뻬 바지: 다리마다 불룩한 겉판 + 발목 고무단."""
    out = []
    for l, sx in zip(LEGS, (-1, 1)):
        out += [(l, [(sx * 0.08, 0.18, 0, 1.1, 1.5, 1.24)], col), (l, [(0, -0.64, 0, 1.12, 0.18, 1.12)], dark)]
    return out


def satchel(col, dark):
    """옆으로 멘 작고 둥근 가방 + 끈."""
    strap = lambda: loft(smooth([(0.8, -0.62, 0.46), (0.5, -0.36, 0.63), (0.0, 0.24, 0.63), (-0.52, 0.86, 0.62), (-0.7, 1.09, 0.3), (-0.72, 1.11, 0.0), (-0.7, 1.09, -0.3), (-0.55, 0.88, -0.64), (0.0, 0.2, -0.64), (0.5, -0.4, -0.65)], 80), [0.055] * 80, 14)
    return [("Torso", strap, dark, "grass"), ("Torso", lambda: DR.ball((0.5, -0.56, -0.68), (0.36, 0.31, 0.17), 32, 20), col, "grass"),
            ("Torso", lambda: DR.ball((0.5, -0.5, -0.86), (0.075, 0.075, 0.05), 20, 12), "#F6D36B", "grass")]


# ------------------------------------------------------------------ 온이
SKIN_ON, S_ON = "#F6D0AC", 3301


def on_summer():
    ex = DR.cuffs(ARMS, 0.08, 0.18, YELLOW_D, 1.15) + DR.cuffs(LEGS, 0.16, 0.18, NAVY_D, 1.14) + sandals() + [("Torso", [(0, -0.9, 0, 2.12, 0.18, 1.12)], NAVY_D)]
    ms = MU.flaps("#FFE48A", z=-0.61) + hung_hat() + [("Torso", (lambda y=y: dot(0, y, -0.53, 0.085)), WHITE, "grass") for y in (0.12, -0.28, -0.66)]
    return Q(SKIN_ON, ("sv_wind", TEAL), S_ON, 0.80, ex, ms, ((0.16, NAVY), (-0.88, "skin"), (-2, "#6B4226")), 0.3,
             kind="hoodie", main=YELLOW, trim=YELLOW, inner="#FFE48A", arm=YELLOW, sleeve=0.08)


def on_winter():
    ex = puffer("#2F4775", "#263B63", "#E39A3C", CREAM)
    ms = muffler(CREAM, CREAM_D)
    return dict(Q(SKIN_ON, ("sv_wind_hat", TEAL), S_ON, 0.80, ex, ms, ((-0.5, "#6B5A4C"), (-0.88, "#8A5732"), (-2, "#4A3020")), 0.3,
                  kind="hoodie", main="#2F4775", trim="#2F4775", inner="#2F4775", arm="#2F4775", sleeve=-0.6), pkhat=("sail",))


def on_kid():
    ex = puffer("#9BA3B0", "#858D9C", "#D9614E", "#C9CED8")
    ms = [("Torso", lambda: DR.ring_tube(DR._neck_path(0.7, 0.6, 0.94, 1.05), lambda a, b: (0.15, 0.16)), "#C9CED8", "plain")]
    return Q(SKIN_ON, ("sv_wind", TEAL), S_ON, 0.76, ex, ms, ((-0.5, "#4B587A"), (-0.88, "#8A5732"), (-2, "#4A3020")), 0.3,
             kind="hoodie", main="#9BA3B0", trim="#9BA3B0", inner="#9BA3B0", arm="#9BA3B0", sleeve=-0.6)


# ------------------------------------------------------------------ 나머지 인물
def girl():
    W1, W2, BERRY, BERRY_D = "#F1EFEA", "#D9DEE8", "#C8325E", "#97224A"
    ex = dress(W1, W2) + DR.cuffs(ARMS, 0.34, 0.2, W2, 1.16) + [("Torso", [(0, -0.72, 0, 2.12, 0.2, 1.12)], W2)] + sandals("#B8475F", "#D9738A")
    ms = [("Torso", neck_ring, W2, "plain")] + satchel(BERRY, BERRY_D)
    ms += [("Head", (lambda s=s: DR.ball(np.array(sv_hair.braid_axis(s)[2][-1]) + [0, -0.03, 0], (0.12, 0.065, 0.12), 28, 14)), "#8ED3C0", "grass") for s in (-1, 1)]
    return Q("#FADCC6", ("sv_braids", "#E2607A"), 3302, 0.62, ex, ms, ((0.1, W1), (-0.88, "skin"), (-2, "#8E3247")), 0.4,
             kind="hoodie", main=W1, trim=W1, inner=W1, arm=W1, sleeve=0.34)


def long_stache():
    """양 끝이 턱 쪽으로 길게 처진 풍성한 콧수염."""
    out = []
    for s in (-1, 1):
        out.append(loft([(0.645 * math.sin(s * a), y, -0.645 * math.cos(s * a)) for a, y in ((0.05, -0.15), (0.2, -0.165), (0.36, -0.215), (0.46, -0.3), (0.5, -0.4))], (0.05, 0.06, 0.058, 0.05, 0.026), 16))
    return DR.join(*out)


def driver():
    """위아래가 붙은 민트색 작업복(멜빵 없음), 크림색 목수건과 납작한 모자, 희끗한 머리와 처진 콧수염."""
    M, MD, H = "#8AD3BA", "#68B79C", "#9C9189"
    ex = DR.cuffs(ARMS, -0.3, 0.22, MD, 1.18) + [("Torso", [(0, -0.9, 0, 2.12, 0.18, 1.12)], MD)] + DR.cuffs(LEGS, -0.62, 0.18, MD, 1.14)
    kerchief = lambda: DR.join(DR.ring_tube(DR._neck_path(0.68, 0.57, 0.97, 1.06), lambda a, b: (0.13, 0.13)), prism([(-0.42, 0.98), (0.42, 0.98), (0.0, 0.5)], -0.72, -0.56))
    ms = [("Torso", tummy, M, "grass"), ("Torso", kerchief, CREAM, "plain"), ("Head", long_stache, H, "grass")]
    return dict(Q("#E9B68E", ("short_salt", H), 3303, 1.06, ex, ms, ((-0.62, M), (-0.9, "#7A5236"), (-2, "#3E2A1E")), 0.5, kind="hoodie", main=M, trim=M, inner=M, arm=M, sleeve=-0.3),
                pkhat=("flat", CREAM, CREAM_D))


def granny():
    V, VD, G = "#8468B0", "#6A5092", "#B7A3D0"
    ex = MU.open_shell(G) + baggy(V, VD) + DR.cuffs(ARMS, -0.54, 0.2, "#EADFCB", 1.14)
    d = np.array([0.0, -0.12, 0.99]) / np.linalg.norm([0.0, -0.12, 0.99])
    pin = lambda: loft([(x, -0.08 + 0.05 * x, 0.96) for x in np.linspace(-0.42, 0.42, 9)], [0.045] * 8 + [0.075], 14)
    ms = [("Head", pin, "#C98A3E", "grass"), ("Torso", neck_ring, "#EADFCB", "plain")] + [("Torso", (lambda y=y: dot(0.62, y, -0.64, 0.09)), VD, "grass") for y in (0.4, 0.0, -0.4)]
    return Q("#EFC9A8", ("maid_low", "#D9DBE3"), 3304, 0.82, ex, ms, ((-0.64, V), (-0.72, "#F3EEE2"), (-2, "#7A5E8E")), 0.2,
             kind="cardi", main=G, inner="#FBF5E8", waist=V, arm="#FBF5E8")


def dad():
    ex = DR.cuffs(ARMS, -0.52, 0.2, CREAM, 1.16) + [("Torso", [(0, 0.55, 0.56, 1.7, 0.86, 0.14)], CREAM), ("Torso", [(0, -0.88, 0, 2.12, 0.2, 1.12)], "#6B4630")] + DR.cuffs(LEGS, -0.5, 0.18, "#5A3B28", 1.16)
    fl = lambda s: prism([(s * x, y) for x, y in ((0.1, 0.98), (0.84, 0.98), (0.84, 0.72), (0.12, 0.3))], -0.64, -0.5)
    ms = [("Torso", (lambda s=s: fl(s)), CREAM, "grass") for s in (-1, 1)]
    ms += [("Torso", lambda: DR.ball((0, 0.27, -0.7), (0.13, 0.12, 0.1), 24, 14), "#6EC0DC", "grass"),
           ("Torso", lambda: DR.join(*[loft(smooth([(s * 0.03, 0.22, -0.68), (s * 0.13, 0.04, -0.66), (s * 0.17, -0.18, -0.63)], 10), list(np.linspace(0.06, 0.1, 10)), 14) for s in (-1, 1)]), "#6EC0DC", "grass")]
    return dict(Q("#EDBE97", ("sv_crop", TEAL), 3305, 1.04, ex, ms, ((-0.5, NAVY_L), (-0.9, "#6B4630"), (-2, "#33231A")), 0.4,
                  kind="hoodie", main=NAVY, trim=NAVY, inner=WHITE, arm=NAVY, sleeve=-0.6), pkhat=("sail",))


def bus_driver():
    SH, V, VD = "#BFD9EE", "#3C6A5C", "#2B4F44"
    ex = DR.cuffs(ARMS, -0.52, 0.2, "#A6C4DE", 1.14)
    return dict(Q("#DDA67C", ("neat_part", "#3A2E2A"), 3306, 1.02, ex, MU.flaps(SH, z=-0.66) + MU.tie("#D98A3A", "#B86E26"), ((-0.7, "#4A4F5C"), (-2, "#2A2320")), 0.6,
                  kind="vest", main=V, inner=SH, belt=VD, arm=SH, sleeve=-0.62), pkhat=("flat", V, VD, "#23302C"))


def lady():
    ex = MU.open_shell("#E98F6E") + MU.sleeves("#E98F6E", "#CF7354", -0.3, 1.16, 0.2) + DR.skirt_tail("#F3E6CC", "#DCC9A2", -0.5)
    return Q("#F4CFAE", ("bob_side", "#6B3F2E"), 3307, 0.94, ex, [("Torso", neck_ring, "#FBF5E8", "plain")], ((-0.5, "#F3E6CC"), (-0.8, "skin"), (-2, "#B5583C")), 0.4,
             kind="cardi", main="#E98F6E", inner="#FBF5E8", waist="#F3E6CC", arm="#E98F6E", sleeve=-0.3)


def grandpa():
    ex = DR.cuffs(ARMS, -0.52, 0.2, "#D8D2C2", 1.14) + [(l, [(0, -0.6, 0, 1.14, 0.16, 1.14)], "#6E6350") for l in LEGS]
    return dict(Q("#E7BC96", ("short_salt", "#E3E4E8"), 3308, 0.96, ex, [("Head", GP.stache, "#E3E4E8", "grass"), ("Torso", neck_ring, "#D8D2C2", "plain")],
                  ((-0.66, "#8C7F68"), (-2, "#4E4436")), 0.2, kind="vest", main="#7C8F6A", inner="#EFEADC", belt="#5F6E50", arm="#EFEADC", sleeve=-0.62), pkhat=("wide", "#EAD9AE", "#7C8F6A"))


def student():
    ex = DR.cuffs(ARMS, 0.02, 0.2, "#E8E4DA", 1.16) + DR.cuffs(LEGS, -0.66, 0.16, "#86A6CF", 1.14)
    return Q("#F3CDA8", ("wavy_sweep", "#8A5E44"), 3309, 1.0, ex, [("Torso", neck_ring, "#E8E4DA", "plain")], ((-0.66, "#5F83B4"), (-0.9, WHITE), (-2, "#C9CCD4")), 0.5,
             kind="stripe", main=WHITE, stripe="#E8734E", belt="#5F83B4", sleeve=0.02)


SV_CAST = {"sv_on": on_summer(), "sv_on_win": on_winter(), "sv_on_kid": on_kid(), "sv_girl": girl(), "sv_drv": driver(), "sv_gma": granny(), "sv_dad": dad(),
           "sv_busd": bus_driver(), "sv_pas0": lady(), "sv_pas1": grandpa(), "sv_pas2": student()}


def check(name):
    s = SV_CAST[name]
    if s["ng_hair"][0] == "sv_braids":
        dig = DR.hair_dig_check(s, yaw=(-15, 0, 15), nod=(-6, 0, 6), tol=0.2)
    else:
        dig = PK.hair_dig(s)
    return list(DR.check_gaps(s)) + list(DR.mesh_check(name, s)) + list(DR.side_check(s)) + list(dig)


def dye(eng, name):
    """온이 머리: 짙은 청록에서 끝의 민트로 이어지는 그라데이션을 머릿결 그림에 곱해 넣음 (경계선 없음)."""
    out = os.path.join(eng, "assets", "avatars_classic", name)
    f = os.path.join(out, "hair.png")
    im = np.asarray(Image.open(f).convert("RGB"), dtype=np.float32)
    n = im.shape[0]
    t = np.linspace(0.0, 1.0, n)                                  # 그림 맨 위 = 뿌리, 맨 아래 = 가닥 끝
    k = np.array([_ss(v, 0.6, 1.02) for v in t])[:, None, None]
    col = PK.hexc(TEAL) * (1 - k) + PK.hexc(MINT) * k
    Image.fromarray(np.clip(im * col / 255.0, 0, 255).astype(np.uint8)).save(f)
    f = os.path.join(out, "avatar.json")
    av = json.load(open(f))
    next(a for a in av["accessories"] if a["id"] == name + "_ghair")["tint"] = [1.0, 1.0, 1.0]
    json.dump(av, open(f, "w"))


def build(eng, name):
    PK.PK_CAST = dict(PK.PK_CAST, **SV_CAST)
    PK.build(eng, name)
    if SV_CAST[name]["ng_hair"][0] in ("sv_wind", "sv_wind_hat"):
        dye(eng, name)


if __name__ == "__main__":
    eng = sys.argv[1]
    names = sys.argv[2:] or list(SV_CAST)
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
