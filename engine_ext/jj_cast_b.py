# -*- coding: utf-8 -*-
"""38편 "죽은 척만 하는 최강 헌터" 인물 둘째 묶음: 마루, 곰솥, 토리, 장례식 손님 넷. 완전 오리지널, 전부 자체 디자인·직접 모델링(상업용 OK).
실제 게임·애니·만화의 인물·의상·문양, 실제 상표·글자·종교 문양을 따르지 않음. 몸·옷 칠하기·검사는 앞편 틀(pk/sv/wl/fk_cast)을 쓰고
번개 줄 겉옷, 등 쪽 나무 칼집, 솥뚜껑, 공책 가방, 가슴의 흰 꽃만 더함. 머리는 jj_hair_b.
표정은 새로 리빌딩한 세트만 (jj_extra_*):
    python make_faces_rb.py <engine_root> jj:dj,extra
    python jj_cast_b.py <engine_root> [name ...]   /   python jj_cast_b.py --check [name ...]
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fk_cast_b as FK  # noqa: E402
import fk_hair_b  # noqa: E402
import jj_hair_b  # noqa: E402

WL, KW, SV, PK, DR, MU, CV, GP = FK.WL, FK.KW, FK.SV, FK.PK, FK.DR, FK.MU, FK.CV, FK.GP
Q, prism, loft, smooth = PK.Q, PK.prism, PK.loft, PK.smooth
ARMS, LEGS = PK.ARMS, PK.LEGS
DR.dr_hair = MU.mu_hair = GP.gp_hair = PK.pk_hair = WL.wl_hair_b = jj_hair_b

BLACK, BLACK_D = "#34363F", "#24262E"
WOOD, WOOD_D = "#A06A3C", "#7A4C2A"


def collar_ring(col, r=0.13, y0=0.98):
    return ("Torso", lambda: DR.ring_tube(DR._neck_path(0.64, 0.53, y0, 1.07), lambda a, b: (r, r)), col, "plain")


def white_flower(z=-0.72, x=-0.56, y=0.42, r=0.17):
    """가슴의 흰 꽃: 꽃잎 다섯 + 노란 속 + 잎 둘 (앞에서 볼 때 오른쪽 가슴)."""
    leaf = lambda: DR.join(*[DR.ball((x + s * 0.17, y - 0.2, z + 0.1), (0.13, 0.075, 0.05), 20, 12) for s in (-1, 1)])
    return WL.flowers("Torso", [((x, y, z - 0.05), r, "#FFFDF6")]) + [("Torso", leaf, "#6FA58A", "grass")]


# ------------------------------------------------------------------ 마루
def bolt(w=0.105, z0=-0.8, z1=-0.55):
    """겉옷 앞을 비스듬히 가르는 굵은 번개 줄 하나 (꺾인 곳은 뾰족하게 맞물리고 양 끝은 가늘어짐)."""
    P = np.array([(-0.72, 0.84), (0.02, 0.36), (-0.2, 0.14), (0.34, -0.14), (0.14, -0.36), (0.74, -0.7)], float)
    n = len(P)
    T = [(P[k + 1] - P[k]) / np.linalg.norm(P[k + 1] - P[k]) for k in range(n - 1)]
    up, dn = [], []
    for k in range(n):
        a, b = T[max(0, k - 1)], T[min(n - 2, k)]
        m = np.array([-(a + b)[1], (a + b)[0]])
        m = m / np.linalg.norm(m)
        q = w / max(0.42, abs(np.dot(m, [-b[1], b[0]]))) * (0.35 if k in (0, n - 1) else 1.0)
        up.append(P[k] + m * q)
        dn.append(P[k] - m * q)
    return DR.join(*[prism([tuple(dn[k]), tuple(dn[k + 1]), tuple(up[k + 1]), tuple(up[k])], z0, z1) for k in range(n - 1)])


def sheath():
    """등에 비스듬히 멘 나무 칼집: 허리띠에서 어깨 위로. 앞에서는 어깨 위로 손잡이가 보임."""
    a, b = np.array([0.9, -0.98, 0.86]), np.array([-1.06, 1.12, 0.88])
    d = (b - a) / np.linalg.norm(b - a)
    L = np.linalg.norm(b - a)
    seg = lambda t0, t1, r0, r1=None: loft([a + d * (t0 + (t1 - t0) * t) for t in np.linspace(0, 1, 14)], list(np.linspace(r0, r1 or r0, 14)), 20)
    return [("Torso", lambda: seg(0.0, 0.8 * L, 0.115, 0.125), WOOD, "grass"), ("Torso", lambda: seg(-0.03, 0.16, 0.155), WOOD_D, "grass"), ("Torso", lambda: seg(0.72 * L, 0.8 * L, 0.165), WOOD_D, "grass"),
            ("Torso", lambda: seg(0.81 * L, 0.835 * L, 0.24), "#5FC4EE", "grass"), ("Torso", lambda: seg(0.82 * L, 1.1 * L, 0.095), "#E9E0CC", "grass"), ("Torso", lambda: seg(1.09 * L, 1.13 * L, 0.13), WOOD_D, "grass")]


def hair_cord():
    c, d = jj_hair_b.high_tie()
    c = c + d * 0.1
    u = np.array([1.0, 0, 0])
    v = np.cross(d, u)
    return DR.ring_tube(lambda a: c + (u * math.sin(a) + v * math.cos(a)) * 0.15, lambda a, b: (0.06, 0.075), 44, 14)


def maru():
    N, ND, SKY, IN, PANTS = "#2C3E70", "#1F2C54", "#5FC8F2", "#E9E6DE", "#4B5162"
    ex = FK.long_sleeves(N, ND, -0.36, 1.2, 0.24) + [("Torso", [(0, 0.0, 0, 2.14, 2.02, 1.2)], N), ("Torso", [(0, -0.84, 0, 2.26, 0.26, 1.34)], "#D9CDB2")] + FK.boots("#5A4334", "#43301F", -0.5)
    ms = [("Torso", bolt, SKY, "grass"), collar_ring(IN, 0.13, 1.03), ("Head", hair_cord, SKY, "grass")] + sheath()
    return Q("#F1C9A3", ("jj_high", "#6E3864"), 3811, 1.05, ex, ms, ((-0.5, PANTS), (-2, "#3A2A20")), 0.7, kind="hoodie", main=N, trim=N, inner=IN, arm=IN, sleeve=-0.62)


# ------------------------------------------------------------------ 곰솥
def lid():
    """등에 멘 작은 솥뚜껑: 둥글게 부푼 무쇠 + 두꺼운 테 + 꼭지."""
    c = (0, 0.12, 0.0)

    def rev(prof):
        g = SV.revolve(prof, 72)                                 # y 축 회전체를 등 쪽(+z)으로 눕힘
        V = np.array(g["verts"])
        return DR._finish(np.stack([V[:, 0] + c[0], -V[:, 2] + c[1], V[:, 1]], 1), g["faces"])
    return [("Torso", lambda: rev([(0.0, 0.70), (0.76, 0.70), (0.78, 0.76), (0.74, 0.84), (0.55, 0.93), (0.3, 0.98), (0.0, 1.0), (0.0, 0.70)]), "#4C525E", "grass"),
            ("Torso", lambda: rev([(0.66, 0.66), (0.86, 0.66), (0.89, 0.73), (0.86, 0.81), (0.7, 0.81), (0.66, 0.66)]), "#383D47", "grass"),
            ("Torso", lambda: rev([(0.0, 0.94), (0.1, 0.94), (0.1, 1.08), (0.19, 1.12), (0.19, 1.22), (0.1, 1.27), (0.0, 1.28), (0.0, 0.94)]), WOOD, "grass")]


def gomsot():
    S, SD, A, AD, HAIR = "#D9A02F", "#B57E1C", "#FBF7EC", "#E4DCC8", "#E58A38"
    bz = WL.belly_z(1.02, 0.9, 0.54, -0.2, -0.5, 0.1, -0.86)
    ex = [(a, [(0, 0.55, 0, 1.2, 1.02, 1.2)], S) for a in ARMS] + DR.cuffs(ARMS, 0.02, 0.26, SD, 1.3)
    ex += [(l, [(-sx * 0.05, 0.44, -0.74, 0.94, 1.04, 0.14)], A) for l, sx in zip(LEGS, (-1, 1))] + FK.boots("#5B4031", "#44301F", -0.56)
    ms = [("Torso", lambda: WL.chest(1.12, 0.74), S, "grass"), ("Torso", lambda: DR.ball((0, -0.2, -0.5), (1.0, 0.86, 0.52), 48, 32), S, "grass"),
          ("Torso", lambda: WL.sheet(WL.round_corner(0.88, -1.02, 0.2), -1.02, 0.6, bz), A, "grass"), collar_ring(SD, 0.15)]
    ms += WL.straps(AD, 0.5, -0.93) + lid()
    return Q("#E6B187", ("jj_beard", HAIR), 3812, 1.22, ex, ms, ((-0.56, "#6B5A48"), (-2, "#35251A")), 0.4, kind="hoodie", main=S, trim=S, inner=S, arm=S, sleeve=0.04)


# ------------------------------------------------------------------ 토리
def specs():
    """커다란 둥근 안경 (렌즈 면 없음)."""
    keep = MU.GX, MU.GY, MU.GR_
    MU.GX, MU.GY, MU.GR_ = 0.27, 0.02, 0.226
    try:
        return MU.glasses()
    finally:
        MU.GX, MU.GY, MU.GR_ = keep


def notebook_bag():
    """옆으로 멘 가죽 공책 가방: 네모난 몸통 + 덮개 + 놋쇠 단추 + 위로 살짝 나온 공책."""
    C, CD = "#9A6238", "#74462A"
    def strap():
        g = SV.satchel(C, CD)[0][1]()
        return DR._finish([[x, y, z + 0.12 * math.tanh(6 * z)] for x, y, z in g["verts"]], g["faces"])
    ms = [("Torso", strap, CD, "grass")]
    ms += [("Torso", lambda: FK.soft_box((0.56, -0.62, -0.74), (0.37, 0.31, 0.15), 0.32, nu=48, nv=30), C, "grass"),
           ("Torso", lambda: FK.soft_box((0.56, -0.45, -0.85), (0.43, 0.17, 0.12), 0.36, nu=48, nv=24), CD, "grass"),
           ("Torso", lambda: DR.ball((0.56, -0.56, -0.97), (0.075, 0.075, 0.05), 20, 12), "#F2CC62", "grass"),
           ("Torso", lambda: prism([(0.32, -0.6), (0.78, -0.6), (0.78, -0.17), (0.32, -0.17)], -0.76, -0.66), "#FFF6DF", "grass")]
    return ms


def tori():
    O, OD, W_, SK, SKD = "#7F8A45", "#646E33", "#FBF1DC", "#B9785A", "#99604A"
    ex = DR.cuffs(ARMS, -0.56, 0.2, "#EADBBB", 1.16) + SV.dress(SK, SKD, 0.0) + MU.open_shell(O) + FK.boots("#8A5A3A", "#6A432A", -0.62)
    ms = MU.flaps(W_, z=-0.72, x0=0.06) + notebook_bag() + [("Head", specs, "#3E3A4A", "grass")]
    ms += [("Torso", (lambda y=y: SV.dot(0, y, -0.52, 0.085)), "#E9C48A", "grass") for y in (0.2, -0.2)]
    return Q("#F9D8BE", ("jj_curl", "#B97266"), 3813, 0.70, ex, ms, ((-0.05, SK), (-0.6, "#F4EAD6"), (-2, "#5A3B28")), 0.5, kind="cardi", main=O, inner=W_, waist=SK, arm=W_, sleeve=-0.62)


# ------------------------------------------------------------------ 장례식 손님 넷 (어두운 옷 + 흰 꽃)
def mourner(col, dark, shirt):
    return FK.shell(col) + FK.long_sleeves(col, dark, -0.52, 1.32, 0.22) + [("Torso", [(0, -0.86, 0, 2.02, 0.2, 1.1)], dark)]


def guest1():
    """콧수염 신사."""
    C, CD, W_ = "#30343F", "#22252E", "#F1EEE6"
    ms = MU.flaps(W_, z=-0.72, x0=0.05) + MU.tie("#6A6F80", "#555A6A") + [("Head", WL.curl_stache, "#5B4334", "grass")] + white_flower()
    return Q("#EBC09A", ("slick_back", "#5B4334"), 3821, 1.04, mourner(C, CD, W_), ms, ((-0.72, "#2B2E38"), (-2, "#1D1A1C")), 0.5, kind="cardi", main=C, inner=W_, waist=CD, arm=C, sleeve=-0.66)


def guest2():
    """긴 물결 머리 여자."""
    C, CD, HAIR = "#3B3050", "#2A2239", "#C99A5B"
    ex = DR.skirt_tail(C, CD, -0.62) + DR.cuffs(ARMS, -0.54, 0.2, CD, 1.16) + [("Torso", [(0, -0.74, 0, 2.12, 0.2, 1.12)], CD)]
    ms = [collar_ring("#E9E3D6", 0.12), ("Torso", lambda: fk_hair_b.wave_back(3822), HAIR, "hair")] + white_flower(-0.62, -0.3, 0.3)
    return Q("#F6D3B8", ("fk_wave", HAIR), 3822, 0.96, ex, ms, ((-0.66, C), (-2, "#2A2028")), 0.35, kind="hoodie", main=C, trim=C, inner=C, arm=C, sleeve=-0.62)


def guest3():
    """불 쓰는 헌터: 붉은 조끼, 어두운 셔츠."""
    R, RD, B, BD = "#A83A32", "#822A26", "#3A3A46", "#292A33"
    ex = FK.shell(R) + FK.long_sleeves(B, BD, -0.5, 1.16, 0.2) + [("Torso", [(0, -0.86, 0, 2.02, 0.2, 1.1)], "#4A3428")] + FK.boots("#3A2D2A", "#2A201E", -0.52)
    flame = lambda: prism([(0.56, 0.0), (0.76, 0.2), (0.76, 0.4), (0.64, 0.56), (0.58, 0.76), (0.48, 0.5), (0.4, 0.44), (0.36, 0.22)], -0.76, -0.55)
    ms = [collar_ring(BD, 0.13), ("Torso", flame, "#F2A03C", "grass")] + white_flower()
    return Q("#E2AC80", ("quiff_back", "#74332A"), 3823, 1.03, ex, ms, ((-0.52, "#454754"), (-2, "#231A18")), 0.5, kind="cardi", main=R, inner=B, waist="#4A3428", arm=B, sleeve=-0.66)


def guest4():
    """회색 짧은 머리 할아버지."""
    C, CD, K, H = "#46505A", "#353D46", "#D8D0BF", "#A9ADB6"
    ex = FK.shell(C) + FK.long_sleeves(C, CD, -0.52, 1.32, 0.2) + [("Torso", [(0, -0.86, 0, 2.02, 0.2, 1.1)], CD)]
    ms = [collar_ring(K, 0.14)] + [("Torso", (lambda y=y: SV.dot(0, y, -0.53, 0.09)), "#8A93A0", "grass") for y in (0.4, 0.0, -0.4)] + white_flower()
    return Q("#E8C19E", ("sv_crop", H), 3824, 0.94, ex, ms, ((-0.7, "#3B3F48"), (-2, "#2B2422")), 0.3, kind="cardi", main=C, inner=K, waist=CD, arm=C, sleeve=-0.66)


JJ_CAST_B = {"jj_mr": maru(), "jj_gs": gomsot(), "jj_tr": tori(), "jj_g1": guest1(), "jj_g2": guest2(), "jj_g3": guest3(), "jj_g4": guest4()}
PK.PK_CAST.update(JJ_CAST_B)


def check(name):
    s = JJ_CAST_B[name]
    h = dict(s, ng_hair=("jj_beard0", s["ng_hair"][1])) if s["ng_hair"][0] == "jj_beard" else s      # 턱수염은 턱과 함께 가슴 위로 내려옴
    return list(DR.check_gaps(s)) + list(DR.mesh_check(name, s)) + list(DR.side_check(s)) + list(PK.hair_dig(h))


if __name__ == "__main__":
    eng = sys.argv[1]
    names = sys.argv[2:] or list(JJ_CAST_B)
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
