# -*- coding: utf-8 -*-
"""35편 "인간은 나 하나뿐인 로봇 학교" 인물 둘째 묶음: 교장과 반 친구 여섯. 완전 오리지널, 전부 자체 디자인·직접 모델링(상업용 OK).
실제 로봇·게임·애니·영화의 인물·의상, 실제 상표·글자를 따르지 않음. 몸·옷 칠하기·검사는 pk_cast(28편), 둥근 몸통은 kw_cast_b(31편), 망토 천은 wl_cast(34편) 부품을 씀.
인물마다 두 벌: 로봇 머리를 쓴 것(rs_c0)과 벗은 것(rs_c0x). 몸 옷은 같은 함수로 만들어 완전히 같음.
로봇 머리만 따로 쓰려면(손 소품): robot_head("rs_c0") -> [(메시 함수, 색)] (머리 좌표, 앞 -z, 아래 끝 y -0.36 쯤. 목 가림통은 빠짐)
표정은 새로 리빌딩한 세트만:
    python make_faces_rb.py <engine_root> rs:ec,extra        (여기 인물은 모두 rs_extra_*)
    python rs_cast_b.py <engine_root> [name ...]   /   python rs_cast_b.py --check [name ...]
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lg_cast_b as LG  # noqa: E402
import wl_cast as WC  # noqa: E402
import rs_hair_b  # noqa: E402

WL, SV, KW, PK, DR, MU, CV, GP = LG.WL, LG.SV, LG.KW, LG.PK, LG.DR, LG.MU, LG.CV, LG.GP
Q, prism, loft, smooth = PK.Q, PK.prism, PK.loft, PK.smooth
ARMS, LEGS, _ss = PK.ARMS, PK.LEGS, PK._ss
DR.dr_hair = MU.mu_hair = GP.gp_hair = PK.pk_hair = rs_hair_b

JOINT, SCREEN, WARM, CYAN, PINK = "#3B4159", "#1B2032", "#FFE27A", "#7FF0FF", "#FF9CC0"


# ------------------------------------------------------------------ 부품
def rbox(c, r, p=0.36, nu=56, nv=36):
    """모서리가 둥근 상자 (c 가운데, r 반지름 셋, p 가 작을수록 네모남)."""
    g = DR.ball((0, 0, 0), 1.0, nu, nv)
    V = np.array(g["verts"])
    return DR._finish(np.sign(V) * np.abs(V) ** p * np.array(r) + np.array(c), g["faces"])


def pill(c, r):
    return lambda: DR.ball(c, r, 30, 20)


def stick(P, r, n=16):
    return lambda: loft(smooth(P, n), [r] * n, 14)


def ringz(c, R, r=0.05):
    """앞을 보는 고리."""
    return lambda: MU.tube([(c[0] + R * math.cos(a), c[1] + R * math.sin(a), c[2]) for a in np.linspace(0, 2 * math.pi, 44, endpoint=False)], r, closed=True, nv=14)


def ringy(y, R, r, c=(0, 0)):
    """머리를 두르는 고리."""
    return lambda: DR.ring_tube(lambda a: np.array([c[0] + R * math.sin(a), y, c[1] - R * math.cos(a)]), lambda a, b: (r, r))


def screen(y=0.2, w=0.6, h=0.35, z=-0.76, p=0.45):
    return (lambda: rbox((0, y, z), (w, h, 0.1), p), SCREEN)


def eyes(col, y=0.21, x=0.26, r=(0.13, 0.17), z=-0.86, sq=False):
    return [((lambda s=s: rbox((s * x, y, z), (r[0], r[1], 0.05), 0.4)) if sq else pill((s * x, y, z), (r[0], r[1], 0.05)), col) for s in (-1, 1)]


def antenna(col, tip, y=0.74, h=0.3, x=0.0, r=0.105):
    return [(pill((x, y, 0), (0.17, 0.07, 0.17)), col), (stick([(x, y, 0), (x, y + h * 0.5, 0), (x, y + h, 0)], 0.04), col), (pill((x, y + h + 0.06, 0), (r, r, r)), tip)]


# ------------------------------------------------------------------ 로봇 머리 일곱
def head_red():
    R, RD = "#EC5650", "#B93A3C"
    return [(lambda: rbox((0, 0.2, 0), (0.81, 0.56, 0.77), 0.24), R), screen(0.2, 0.62, 0.36, -0.74, 0.3)] + eyes("#FFF3C4", 0.21, 0.27, (0.13, 0.15), -0.84, True) + \
        [(pill((s * 0.83, 0.18, 0), (0.09, 0.19, 0.19)), RD) for s in (-1, 1)] + antenna(RD, WARM)


def head_blue():
    B, BD = "#4F8FF0", "#3567BE"
    return [(lambda: DR.ball((0, 0.2, 0), (0.86, 0.68, 0.84), 60, 40), B), (lambda: rbox((0, 0.18, -0.74), (0.56, 0.31, 0.16), 0.75), SCREEN)] + eyes(CYAN, 0.19, 0.22, (0.115, 0.15), -0.895) + \
        [(pill((s * 0.86, 0.18, 0), (0.1, 0.22, 0.22)), BD) for s in (-1, 1)] + antenna(BD, CYAN, 0.86, 0.22, r=0.12)


def head_yellow():
    Y, YD = "#F8CB45", "#D9A021"
    ears = []                                                       # 옆으로 늘어진 강아지 귀
    for s in (-1, 1):
        ears.append((lambda s=s: loft(smooth([(s * 0.7, 0.66, 0.0), (s * 0.9, 0.62, 0.0), (s * 0.99, 0.38, 0.0), (s * 0.97, 0.08, 0.0)], 22), list(np.interp(np.linspace(0, 1, 22), [0, 0.35, 0.8, 1], [0.1, 0.15, 0.19, 0.1])), 20), YD))
    return [(lambda: rbox((0, 0.2, 0), (0.83, 0.56, 0.77), 0.46), Y), screen(0.2, 0.58, 0.34, -0.74, 0.55)] + eyes("#FFFFFF", 0.21, 0.25, (0.125, 0.16), -0.84) + ears + antenna(YD, "#FF7F66", 0.74, 0.24)


def head_purple():
    V, VD = "#9C70E6", "#7148B8"
    prof = [(0.0, -0.36), (0.66, -0.36), (0.74, -0.32), (0.77, -0.24), (0.77, 0.6), (0.74, 0.7), (0.64, 0.76), (0.0, 0.78), (0.0, -0.36)]
    return [(lambda: SV.revolve(prof, 96), V), (ringy(0.62, 0.78, 0.07), VD), (lambda: rbox((0, 0.14, -0.7), (0.5, 0.33, 0.14), 0.42), SCREEN)] + eyes(PINK, 0.15, 0.21, (0.12, 0.15), -0.85) + \
        [(pill((s * 0.79, 0.12, 0), (0.09, 0.17, 0.17)), VD) for s in (-1, 1)] + antenna(VD, PINK, 0.78, 0.26)


def head_green():
    G, GD = "#5CC777", "#3A9756"
    arc = [(0.84 * math.cos(q) ** 0.8, 0.02 + 0.78 * math.sin(q) ** 0.9) for q in np.linspace(0, math.pi / 2 - 0.02, 26)]
    dome = [(0.0, -0.36), (0.68, -0.36), (0.78, -0.33), (0.83, -0.27), (0.84, -0.18)] + arc + [(0.0, 0.8), (0.0, -0.36)]
    star = lambda: DR._finish(np.array(GP.star(0, 1.2, 0.23, -0.07, 0.07)["verts"]), GP.star(0, 1.2, 0.23, -0.07, 0.07)["faces"])
    return [(lambda: SV.revolve(dome, 96), G), (ringy(-0.24, 0.84, 0.07), GD), (lambda: rbox((0, 0.18, -0.75), (0.54, 0.32, 0.14), 0.6), SCREEN)] + eyes("#D8FF8A", 0.19, 0.22, (0.12, 0.15), -0.9) + \
        antenna(GD, G, 0.8, 0.2, r=0.06)[:2] + [(star, "#FFD84F")]


def head_white():
    W, WD, C = "#F3F5FA", "#C9D0DF", "#FF7FA6"
    band = lambda: MU.tube([(0.9 * math.cos(a), 0.18 + 0.72 * math.sin(a), 0.0) for a in np.linspace(0, math.pi, 40)], 0.075, nv=16)
    cups = [f for s in (-1, 1) for f in ((pill((s * 0.86, 0.16, 0), (0.13, 0.29, 0.29)), C), (pill((s * 0.98, 0.16, 0), (0.06, 0.17, 0.17)), W))]
    return [(lambda: rbox((0, 0.2, 0), (0.79, 0.56, 0.76), 0.4), W), screen(0.2, 0.57, 0.34, -0.73, 0.5)] + eyes("#FFB3CC", 0.21, 0.24, (0.12, 0.16), -0.83) + [(band, C)] + cups + \
        [(stick([(0.5, 0.74, 0.0), (0.54, 0.92, 0.0), (0.56, 1.06, 0.0)], 0.04), WD), (pill((0.565, 1.12, 0), (0.09, 0.09, 0.09)), C)]


def iron_stache():
    """철판을 겹친 콧수염."""
    out = []
    for s in (-1, 1):
        P = smooth([(s * 0.03, -0.02, -1.02), (s * 0.2, -0.0, -1.04), (s * 0.4, -0.08, -1.02), (s * 0.56, -0.02, -0.99), (s * 0.62, 0.09, -0.98)], 26)
        out.append(loft(P, list(np.interp(np.linspace(0, 1, 26), [0, 0.3, 0.7, 1], [0.08, 0.115, 0.085, 0.035])), 18))
    return DR.join(*out)


def head_steel():
    S, SD, SL = "#59637A", "#3E465A", "#AEB8CC"
    brow = lambda s: loft(smooth([(s * 0.1, 0.5, -1.0), (s * 0.3, 0.58, -1.0), (s * 0.52, 0.68, -0.98)], 14), [0.075] * 14, 16)
    return [(lambda: rbox((0, 0.3, 0), (0.96, 0.7, 0.9), 0.22), S), (lambda: rbox((0, 0.4, -0.86), (0.72, 0.25, 0.12), 0.3), SCREEN)] + eyes("#FFD23A", 0.38, 0.3, (0.17, 0.12), -0.98) + \
        [(lambda: brow(-1), SD), (lambda: brow(1), SD), (iron_stache, SL), (lambda: rbox((0, -0.2, -0.88), (0.36, 0.08, 0.1), 0.4), SD), (lambda: rbox((0, 1.02, 0), (0.62, 0.08, 0.58), 0.3), SD)] + \
        [(pill((s * 0.98, 0.28, 0), (0.12, 0.25, 0.25)), SD) for s in (-1, 1)] + antenna(SD, "#FF6A4D", 1.08, 0.2, r=0.11)


HEADS = dict(rs_pr=head_steel, rs_c0=head_red, rs_c1=head_blue, rs_c2=head_yellow, rs_c3=head_purple, rs_c4=head_green, rs_c5=head_white)


def robot_head(name):
    return HEADS[name]()


def neck_tube():
    """로봇 머리 아래로 턱과 목을 가리는 통."""
    return SV.revolve([(0.0, -0.62), (0.62, -0.62), (0.655, -0.58), (0.655, -0.2), (0.62, -0.16), (0.0, -0.16), (0.0, -0.62)], 72)


def worn(name):
    return [("Head", neck_tube, JOINT, "grass")] + [("Head", f, c, "grass") for f, c in robot_head(name)]


# ------------------------------------------------------------------ 반 친구들의 몸 (두 벌이 똑같음)
def suit(col, dark, light):
    """관절이 보이는 로봇 옷: 팔 두 마디 + 장갑, 다리 두 마디 + 장화, 둥근 네모 몸통."""
    ex = []
    for a in ARMS:
        ex += [(a, [(0, 0.565, 0, 1.16, 1.01, 1.16)], col), (a, [(0, -0.36, 0, 1.16, 0.52, 1.16)], col), (a, [(0, -0.85, 0, 1.26, 0.36, 1.26)], light)]
    for l, sx in zip(LEGS, (-1, 1)):
        ex += [(l, [(sx * 0.055, 0.5, 0, 0.97, 0.84, 1.12)], col), (l, [(sx * 0.055, -0.26, 0, 0.97, 0.44, 1.12)], col), (l, [(sx * 0.055, -0.79, 0, 1.0, 0.46, 1.26)], light)]
    body = lambda: KW._barrel([(-0.86, 0.9, 0.46), (-0.86, 1.05, 0.6), (-0.76, 1.08, 0.64), (0.8, 1.08, 0.64), (0.96, 1.05, 0.6), (1.04, 0.95, 0.5), (1.04, 0.5, 0.2)], p=6.0)
    belt = lambda: KW._barrel([(-0.98, 0.9, 0.5), (-0.98, 1.12, 0.7), (-0.72, 1.12, 0.7), (-0.72, 0.9, 0.5)], p=6.0)
    ms = [("Torso", body, col, "grass"), ("Torso", belt, dark, "grass"), ("Torso", SV.neck_ring, JOINT, "plain"), ("Torso", lambda: rbox((0, 0.14, -0.64), (0.66, 0.54, 0.12), 0.32), light, "grass")]
    return ex, ms


Z = -0.77                                                          # 가슴판 위 부품의 z


def lights():
    return [(pill((x, 0.32, Z), (0.13, 0.13, 0.07)), c) for x, c in ((0.36, "#FFD84F"), (0.0, "#EC5650"), (-0.36, "#5CC777"))] + [(lambda: rbox((0, -0.08, Z), (0.46, 0.14, 0.06), 0.35), JOINT)]


def dial():
    return [(ringz((0, 0.14, Z), 0.33, 0.06), "#3567BE"), (stick([(0, 0.14, Z), (-0.08, 0.24, Z), (-0.17, 0.35, Z)], 0.045), "#EC5650"), (pill((0, 0.14, Z), (0.09, 0.09, 0.08)), "#3567BE")]


def smile():
    return [(pill((s * 0.24, 0.34, Z), (0.1, 0.12, 0.07)), "#D9861F") for s in (-1, 1)] + [(stick([(-0.34, 0.06, Z), (-0.18, -0.09, Z), (0, -0.14, Z), (0.18, -0.09, Z), (0.34, 0.06, Z)], 0.055, 26), "#D9861F")]


def bars3():
    return [((lambda x=x, h=h: rbox((x, -0.24 + h, Z), (0.11, h, 0.06), 0.35)), c) for x, h, c in ((0.34, 0.2, PINK), (0.0, 0.38, "#7148B8"), (-0.34, 0.28, CYAN))]


def chest_star():
    return [(lambda: GP.star(0, 0.14, 0.4, -0.86, -0.72), "#FFD84F")]


def reels():
    return [(ringz((s * 0.29, 0.22, Z), 0.17, 0.055), "#FF7FA6") for s in (-1, 1)] + [(lambda: rbox((0, -0.18, Z), (0.44, 0.08, 0.06), 0.4), "#C9D0DF")]


KIDS = {  # 옷(겉, 띠, 밝은 곳), 가슴, 키, 살색, 머리
    "rs_c0": (("#EC5650", "#B93A3C", "#FFE9D6"), lights, 0.88, "#F0C39C", ("sv_crop", "#33272A"), 3521, 0.5),       # 남: 짧은 검정
    "rs_c1": (("#4F8FF0", "#3567BE", "#E3EEFF"), dial, 0.84, "#F9DBC3", ("wl_gather_f", "#E3B45E"), 3522, 0.35),    # 여: 금빛, 옆으로 넘긴 굵은 땋은 머리
    "rs_c2": (("#F8CB45", "#D9A021", "#FFF6DA"), smile, 0.80, "#C98F67", ("lg_pony", "#7A2F45"), 3523, 0.45),       # 여: 높이 묶은 자두색
    "rs_c3": (("#9C70E6", "#7148B8", "#EFE6FF"), bars3, 0.90, "#F4CDAE", ("wl_shag", "#4A6BC4"), 3524, 0.4),        # 남: 덥수룩한 파랑
    "rs_c4": (("#5CC777", "#3A9756", "#E6F8E4"), chest_star, 0.82, "#E3B089", ("quiff_back", "#EADFC8"), 3525, 0.3),  # 남: 뒤로 넘긴 크림색
    "rs_c5": (("#F3F5FA", "#C9D0DF", "#FFD9E5"), reels, 0.86, "#FBE0CC", ("rs_buns", "#F19AB8"), 3526, 0.35),    # 여: 분홍 양 똥머리
}


def mate(name, bare=False):
    cols, front, h, skin, hair, seed, light = KIDS[name]
    ex, ms = suit(*cols)
    ms = ms + [("Torso", f, c, "grass") for f, c in front()]
    if not bare:
        ms = ms + worn(name)
    elif name == "rs_c1":
        ms = ms + WL.braid_parts(hair[1], seed, -1.4, 0.1, 1.0, "#EC5650")
    elif name == "rs_c2":
        ms = ms + [("Head", lambda: LG.tie_ring(LG.lg_hair_b.PONY_AT, LG.lg_hair_b.PONY), "#4F8FF0", "grass")]
    return Q(skin, hair if bare else ("rs_none", "#333333"), seed, h, ex, ms, ((-2, JOINT),), light, kind="hoodie", main=cols[0], trim=cols[0], inner=cols[0], arm=JOINT, sleeve=-2.0)


# ------------------------------------------------------------------ 교장
STEEL, STEEL_D, STEEL_L, NAVY, NAVY_D = "#59637A", "#3E465A", "#AEB8CC", "#33447F", "#232F5E"
GREY = "#D3D5DC"


def soft_stache():
    """폭신한 콧수염: 가운데에서 양옆으로 누운 도톰한 다발 열 개 (입은 가리지 않음)."""
    out = []
    at = lambda s, a, y, o: (s * (0.6 + o) * math.sin(a), y, -(0.6 + o) * math.cos(a))
    for s in (-1, 1):
        for a0, a1, y0, y1, r in ((0.02, 0.16, -0.07, -0.17, 0.055), (0.1, 0.28, -0.07, -0.175, 0.055), (0.2, 0.4, -0.08, -0.18, 0.052), (0.3, 0.5, -0.095, -0.185, 0.046), (0.0, 0.42, -0.095, -0.12, 0.05)):
            P = smooth([at(s, a0, y0, 0.04), at(s, (a0 + a1) / 2, (y0 + y1) / 2 + 0.01, 0.075), at(s, a1, y1, 0.045)], 14)
            out.append(loft(P, list(np.interp(np.linspace(0, 1, 14), [0, 0.4, 1], [0.7 * r, r, 0.35 * r])), 14))
    return DR.join(*out)


def cape():
    """어깨를 덮고 등 뒤로 넓게 내려오는 남색 망토. 앞은 가슴판이 보이게 벌어짐."""
    band = lambda u, v: (1 if v > 0.87 else 0, 0.0, 0.0)
    out = WC.cloth("Torso", (NAVY, NAVY_D), y0=-0.12, y1=1.16, size=lambda v: (1.17 + 0.03 * v, 0.86 + 0.08 * v), n=9, gap=lambda v: 0.42 + 0.3 * v ** 0.8, fold=0.034, kf=9, cells=band)
    for a, ph in zip(ARMS, (0.0, 0.9)):
        out += WC.cloth(a, (NAVY, NAVY_D), y0=0.1, y1=1.17, size=lambda v: (0.68 + 0.05 * v, 0.68 + 0.05 * v), n=4.5, fold=0.022, kf=7, cells=band, phase=ph)
    return out


def principal(bare=False):
    ex = []
    for a in ARMS:
        ex += [(a, [(0, 0.565, 0, 1.2, 1.01, 1.2)], STEEL), (a, [(0, -0.36, 0, 1.2, 0.52, 1.2)], STEEL), (a, [(0, -0.85, 0, 1.32, 0.36, 1.32)], STEEL_D)]
    for l, sx in zip(LEGS, (-1, 1)):
        ex += [(l, [(sx * 0.055, 0.5, 0, 0.97, 0.84, 1.14)], STEEL), (l, [(sx * 0.055, -0.26, 0, 0.97, 0.44, 1.14)], STEEL), (l, [(sx * 0.055, -0.79, 0, 1.0, 0.46, 1.3)], STEEL_D)]
    ms = [("Torso", lambda: WL.chest(1.08, 0.76), STEEL, "grass"), ("Torso", lambda: KW._barrel([(-1.0, 0.95, 0.6), (-1.0, 1.14, 0.84), (-0.72, 1.14, 0.84), (-0.72, 0.95, 0.6)]), STEEL_D, "grass"),
          ("Torso", lambda: rbox((0, 0.02, -0.78), (0.36, 0.56, 0.1), 0.3), STEEL_L, "grass")]
    ms += [("Torso", pill((0, y, -0.89), (0.12, 0.12, 0.06)), c, "grass") for y, c in ((0.32, "#FFD23A"), (0.0, "#FFD23A"), (-0.32, "#FF6A4D"))]
    ms += [("Torso", lambda: DR.ring_tube(DR._neck_path(0.72, 0.66, 1.0, 1.14), lambda a, b: (0.13, 0.13)), NAVY_D, "grass")] + cape()
    if bare:
        ms += [("Head", soft_stache, GREY, "grass")] + [("Head", (lambda s=s: GP.brow(s, 0.33, 0.27, 0.08)), GREY, "grass") for s in (-1, 1)]
    else:
        ms += worn("rs_pr")
    return Q("#F0C6A2", ("rs_sides" if bare else "rs_none", GREY), 3520, 1.12, ex, ms, ((-2, JOINT),), 0.3, kind="hoodie", main=STEEL, trim=STEEL, inner=STEEL, arm=JOINT, sleeve=-2.0)


RS_CAST_B = {"rs_pr": principal(), "rs_prx": principal(True)}
for _n in KIDS:
    RS_CAST_B[_n], RS_CAST_B[_n + "x"] = mate(_n), mate(_n, True)
PK.PK_CAST.update(RS_CAST_B)


def check(name):
    s = RS_CAST_B[name]
    return list(DR.check_gaps(s)) + list(DR.mesh_check(name, s)) + list(DR.side_check(s)) + list(PK.hair_dig(s))


if __name__ == "__main__":
    eng = sys.argv[1]
    names = sys.argv[2:] or list(RS_CAST_B)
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
