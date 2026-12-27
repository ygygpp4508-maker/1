# -*- coding: utf-8 -*-
"""35편 "접속을 끊을 수 없는 게임" 인물 둘째 묶음: 루아, 국숫집 아주머니와 엄마, 도시 사람들. 완전 오리지널, 전부 자체 디자인·직접 모델링(상업용 OK).
실제 게임·애니·영화의 인물·의상, 실제 상표·글자를 따르지 않음. 몸·옷 칠하기·검사는 pk_cast(28편), 앞치마·끈·둥근 배는 wl_cast_b(34편) 부품을 쓰고
고양이 귀 우비 모자, 고양이 머리핀, 형광 띠 비옷만 더함. 머리는 lg_hair_b.
표정은 새로 리빌딩한 세트만:
    python make_faces_rb.py <engine_root> lg:jh,extra        (여기 인물은 모두 lg_extra_*)
    python lg_cast_b.py <engine_root> [name ...]   /   python lg_cast_b.py --check [name ...]
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wl_cast_b as WL  # noqa: E402
import lg_hair_b  # noqa: E402
from ng_hair import on_surface  # noqa: E402

SV, KW, PK, DR, MU, CV, GP = WL.SV, WL.KW, WL.PK, WL.DR, WL.MU, WL.CV, WL.GP
Q, prism, loft, smooth = PK.Q, PK.prism, PK.loft, PK.smooth
ARMS, LEGS, _ss = PK.ARMS, PK.LEGS, PK._ss
DR.dr_hair = MU.mu_hair = GP.gp_hair = PK.pk_hair = lg_hair_b

LILAC, YEL, YEL_D, SKY, SKY_D = "#B9A2E8", "#FFD23F", "#E9AE22", "#6EC3EE", "#4A9FD0"
CYAN, MAGENTA = "#3FE3E6", "#FF5CB8"
RUA_SKIN = "#F9DCC6"


# ------------------------------------------------------------------ 고양이 귀 우비 모자
HOOD_OFF = 0.17


def _hood_rim(az):
    """앞은 이마 위, 관자놀이에서 턱 아래로 내려오는 모자 앞자락."""
    d = abs((az + math.pi) % (2 * math.pi) - math.pi)
    return 0.6 - 1.06 * _ss(d, math.radians(30), math.radians(66))


def hood():
    m, _ = CV.dome(_hood_rim, lambda t, az: HOOD_OFF + 0.035 * _ss(t, 0.0, 0.5), nu=150, nv=30)
    CV._fix_winding_outward(m)
    return PK._norm(m.mesh())


def hood_edge():
    P = [on_surface(CV._dir(a, _hood_rim(a), HOOD_OFF, 0.0), HOOD_OFF) for a in np.linspace(-math.pi, math.pi, 220, endpoint=False)]
    P = np.array(P)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.vstack([P, P[:1]]), axis=0), axis=1))])
    s = np.linspace(0, d[-1], 180, endpoint=False)
    W = np.vstack([P, P[:1]])
    return MU.tube([[np.interp(t, d, W[:, k]) for k in range(3)] for t in s], 0.068, closed=True, nv=14)


def ear(sx, inner=False):
    """둥글고 도톰한 고양이 귀."""
    k = 0.62 if inner else 1.0
    b = np.array([sx * 0.4, 0.72, -0.02])
    u = np.array([sx * 0.42, 1.0, 0.0]) / math.hypot(0.42, 1.0)
    t = np.linspace(0, 1, 16)
    if inner:
        b = b + u * 0.09
    g = loft([b + u * (0.5 * k * q) for q in t], [k * 0.25 * (1 - q ** 1.5) ** 0.75 + 0.03 for q in t], 28)
    V = np.array(g["verts"])
    V[:, 2] = b[2] + (V[:, 2] - b[2]) * 0.55 - (0.085 if inner else 0.0)
    return DR._finish(V, g["faces"])


def rua_small():
    ex = MU.sleeves(YEL, YEL_D, -0.5, 1.18, 0.2) + DR.skirt_tail(YEL, YEL_D, -0.02)
    ex += [("Torso", [(0, -0.06, 0, 2.12, 2.0, 1.16)], YEL), ("Torso", [(0, -0.08, -0.62, 0.34, 1.86, 0.12)], YEL_D)]
    ex += [(l, [(0, -0.68, 0, 1.16, 0.66, 1.16)], SKY) for l in LEGS] + DR.cuffs(LEGS, -0.36, 0.16, SKY_D, 1.26)
    ms = [("Torso", SV.neck_ring, YEL_D, "plain")] + [("Torso", (lambda y=y: SV.dot(0, y, -0.7, 0.17)), "#FFFFFF", "grass") for y in (0.52, 0.0, -0.52)]
    ms += [("Head", hood, YEL, "grass"), ("Head", hood_edge, YEL_D, "grass")]
    for s in (-1, 1):
        ms += [("Head", (lambda s=s: ear(s)), YEL, "grass"), ("Head", (lambda s=s: ear(s, True)), "#FF9FB6", "grass")]
        T = lg_hair_b.TAIL
        ms += [("Head", (lambda s=s: DR.ball((s * T[2][0], T[2][1] + 0.02, T[2][2] + 0.01), (0.185, 0.1, 0.165), 26, 16)), SKY, "grass")]
    return Q(RUA_SKIN, ("lg_rain", LILAC), 3511, 0.60, ex, ms, ((-0.3, RUA_SKIN), (-2, SKY)), 0.4, kind="hoodie", main=YEL, trim=YEL, inner=YEL, arm=YEL, sleeve=-0.5)


# ------------------------------------------------------------------ 열한 살 루아
def tie_ring(c, n, r=0.15, w=0.06):
    n = np.array(n, float) / np.linalg.norm(n)
    u = np.cross(n, [1.0, 0, 0])
    u /= np.linalg.norm(u)
    v = np.cross(n, u)
    return MU.tube([np.array(c) + r * (math.cos(a) * u + math.sin(a) * v) for a in np.linspace(0, 2 * math.pi, 48, endpoint=False)], w, closed=True, nv=14)


def cat_pin(az=38, y=0.44, off=0.15):
    """고양이 귀가 달린 도톰한 머리핀 (머리 옆)."""
    a = math.radians(az)
    c = on_surface(np.array([math.sin(a), y, -math.cos(a)]), off)
    n = np.array([math.sin(a), 0.25, -math.cos(a)])
    n /= np.linalg.norm(n)
    u = np.array([math.cos(a), 0, math.sin(a)])
    v = np.cross(u, n)
    v = v if v[1] > 0 else -v
    parts = [DR.ball((0, 0, 0), (0.175, 0.14, 0.07), 30, 18)]
    for s in (-1, 1):
        q = np.linspace(0, 1, 10)
        g = loft([np.array([s * (0.09 + 0.05 * k), 0.06 + 0.17 * k, 0.0]) for k in q], [0.075 * (1 - k ** 1.6) ** 0.7 + 0.016 for k in q], 18)
        V = np.array(g["verts"])
        V[:, 2] *= 0.7
        parts.append(DR._finish(V, g["faces"]))
    g = DR.join(*parts)
    V = np.array(g["verts"])
    P = c + V[:, :1] * u + V[:, 1:2] * v + V[:, 2:] * n
    F = g["faces"] if np.dot(np.cross(u, v), n) > 0 else [f[::-1] for f in g["faces"]]
    return DR._finish(P, F)


def rua_big():
    P_, PD, W_ = "#F48FB1", "#D86C93", "#FBFAF6"
    fz = lambda x, y: -0.68
    ex = [("Torso", [(0, -0.6, 0, 2.12, 0.84, 1.16)], P_), ("Torso", [(0, -0.2, 0, 2.2, 0.16, 1.26)], PD)] + DR.cuffs(ARMS, 0.16, 0.2, "#E9E6EE", 1.16)
    ex += [(l, [(sx * 0.055, 0.12, 0, 0.97, 1.4, 1.12)], P_) for l, sx in zip(LEGS, (-1, 1))] + [(l, [(sx * 0.055, -0.56, 0, 1.0, 0.2, 1.24)], PD) for l, sx in zip(LEGS, (-1, 1))]
    bib = lambda: WL.sheet(WL.round_corner(0.62, -0.3, 0.05), -0.3, 0.46, fz)
    pocket = lambda: WL.sheet(WL.round_corner(0.32, -0.08, 0.12), -0.08, 0.26, lambda x, y: -0.76)
    S = [(0.48, 0.36, -0.74), (0.48, 0.74, -0.7), (0.5, 1.06, -0.46), (0.5, 1.12, 0.0), (0.5, 1.06, 0.46), (0.48, 0.7, 0.62), (0.46, -0.16, 0.64)]
    strap = lambda: DR.join(*[loft(smooth([(s * a, b, c) for a, b, c in S], 56), [0.075] * 56, 14) for s in (-1, 1)])
    ms = [("Torso", bib, P_, "grass"), ("Torso", pocket, PD, "grass"), ("Torso", strap, PD, "grass"), ("Torso", SV.neck_ring, W_, "plain")]
    ms += [("Torso", (lambda s=s: SV.dot(s * 0.48, 0.34, -0.83, 0.12)), YEL, "grass") for s in (-1, 1)]
    ms += [("Head", cat_pin, YEL, "grass"), ("Head", lambda: tie_ring(lg_hair_b.PONY_AT, lg_hair_b.PONY), YEL, "grass")]
    return Q(RUA_SKIN, ("lg_pony", LILAC), 3512, 0.76, ex, ms, ((-0.62, P_), (-0.76, W_), (-2, "#F7F3EA")), 0.4, kind="hoodie", main=W_, trim=W_, inner=W_, arm=W_, sleeve=0.16)


# ------------------------------------------------------------------ 국숫집 아주머니 = 엄마 (같은 얼굴, 같은 머리)
MOM_SKIN, MOM_HAIR = "#F3CFB2", "#7A6478"


def kerchief(off, col, dark):
    """붉은 두건: 매끈한 천 + 이마 단 + 옆에서 묶은 매듭과 짧은 두 자락 (뒤의 쪽머리에 닿지 않게)."""
    crown, band = PK.bandana(off, col, dark)[:2]
    a = math.radians(-52)
    n, u = np.array([math.sin(a), 0.0, -math.cos(a)]), np.array([math.cos(a), 0.0, math.sin(a)])
    c = on_surface(np.array([n[0], 0.0, n[2]]), off + 0.11) + np.array([0, CV.rim_line(*PK.BAND_RIM)(a) + 0.09, 0])
    parts = [DR.ball(c, (0.1, 0.09, 0.1), 24, 14)]
    for s in (-1, 1):
        parts.append(loft(smooth([c + u * s * x + n * z + np.array([0, y, 0]) for x, y, z in ((0.02, 0.0, 0.02), (0.09, -0.1, 0.05), (0.13, -0.25, 0.05))], 14), list(np.linspace(0.045, 0.08, 14)), 16))
    return [(crown[0], col), (band[0], dark), (DR.join(*parts), dark)]


PK.HAT_FN["ker"] = (PK.BAND_RIM, kerchief)


def noodle_lady():
    S, SD, N, ND = "#EFE3CF", "#D3C2A4", "#2F4278", "#22315C"
    ex = DR.cuffs(ARMS, -0.02, 0.22, SD, 1.18) + [(l, [(-sx * 0.05, 0.4, -0.68, 0.92, 1.12, 0.12)], N) for l, sx in zip(LEGS, (-1, 1))]
    ex += [("Torso", [(0, -0.5, 0, 2.14, 0.2, 1.16)], ND)]
    ms = [("Torso", lambda: WL.sheet(WL.round_corner(0.78, -1.0, 0.1), -1.0, 0.54, lambda x, y: -0.7), N, "grass"),
          ("Torso", lambda: WL.sheet(WL.round_corner(0.46, -0.9, 0.14), -0.9, -0.46, lambda x, y: -0.8), ND, "grass"), ("Torso", SV.neck_ring, SD, "plain")] + WL.straps(ND, 0.46, -0.74)
    return dict(Q(MOM_SKIN, ("lg_bun", MOM_HAIR), 3513, 0.98, ex, ms, ((-0.62, "#6E6478"), (-2, "#4A3A44")), 0.45, kind="hoodie", main=S, trim=S, inner=S, arm=S, sleeve=-0.02),
                pkhat=("ker", "#CF4640", "#A5332F"))


def mom():
    B, BD = "#DCC5A0", "#C2A67C"
    ex = MU.sleeves(B, BD, -0.56, 1.14, 0.2) + [("Torso", [(0, -0.03, 0, 2.1, 1.9, 1.12)], B), ("Torso", [(0, -0.92, 0, 2.2, 0.22, 1.24)], BD)]
    ms = [("Torso", lambda: DR.ring_tube(DR._neck_path(0.66, 0.56, 0.95, 1.05), lambda a, b: (0.14, 0.14)), BD, "plain")]
    return Q(MOM_SKIN, ("lg_bun_w", MOM_HAIR), 3513, 0.98, ex, ms, ((-0.66, "#6F7690"), (-2, "#F1ECE2")), 0.45, kind="hoodie", main=B, trim=B, inner=B, arm=B, sleeve=-0.56)


# ------------------------------------------------------------------ 네온 도시 사람들
def bars(parts, y, col, w=1.2, h=0.13, tw=2.2, tz=1.26):
    """형광 띠: 몸은 tw x tz, 팔다리는 w."""
    return [(p, [(0, y, 0) + ((tw, h, tz) if p == "Torso" else (w, h, w))], col) for p in parts]


def big_guy():
    J, JD = "#3B3F78", "#2A2D58"
    ex = [(a, [(0, 0.18, 0, 1.22, 1.72, 1.22)], J) for a in ARMS] + DR.cuffs(ARMS, -0.62, 0.2, JD, 1.32) + bars(ARMS, 0.2, MAGENTA, 1.31, 0.16)
    ms = [("Torso", lambda: WL.chest(1.1, 0.8), J, "grass"), ("Torso", lambda: KW._barrel([(-0.4, 0.95, 0.6), (-0.4, 1.15, 0.86), (-0.22, 1.15, 0.86), (-0.22, 0.95, 0.6)]), MAGENTA, "grass"),
          ("Torso", lambda: KW._barrel([(-0.98, 0.9, 0.5), (-0.98, 1.13, 0.78), (-0.76, 1.13, 0.78), (-0.76, 0.9, 0.5)]), JD, "grass"),
          ("Torso", lambda: DR.ring_tube(DR._neck_path(0.7, 0.58, 0.98, 1.08), lambda a, b: (0.15, 0.15)), JD, "plain"),
          ("Torso", lambda: prism([(-0.07, -0.18), (0.07, -0.18), (0.07, 0.8), (-0.07, 0.8)], -0.9, -0.72), "#C9CDE6", "grass")]
    return Q("#DDA77C", ("wl_smith0", "#2E9C94"), 3514, 1.14, ex, ms, ((-0.6, "#4A4F63"), (-2, "#E8EAF2")), 0.45, kind="hoodie", main=J, trim=J, inner=J, arm=J, sleeve=-0.62)


def rain_girl():
    W_, WD = "#EDF1F8", "#C6D0E2"
    ex = MU.sleeves(W_, WD, -0.5, 1.18, 0.2) + DR.skirt_tail(W_, CYAN, -0.1) + [("Torso", [(0, -0.06, 0, 2.12, 2.0, 1.16)], W_), ("Torso", [(0, -0.08, -0.62, 0.3, 1.86, 0.12)], WD)]
    ex += bars(["Torso"], -0.3, CYAN, h=0.16) + bars(ARMS, 0.12, CYAN, 1.27, 0.15) + [(l, [(0, -0.7, 0, 1.12, 0.62, 1.12)], "#4C5BA8") for l in LEGS]
    ms = [("Torso", SV.neck_ring, WD, "plain")]
    return Q("#F5D2B8", ("bob_side", "#E8628F"), 3515, 0.94, ex, ms, ((-0.34, "#5B5F7C"), (-2, "#4C5BA8")), 0.4, kind="hoodie", main=W_, trim=W_, inner=W_, arm=W_, sleeve=-0.5)


def jacket_guy():
    J, JD, T = "#F0823C", "#C9622A", "#E9EDF5"
    ex = MU.open_shell(J) + MU.sleeves(J, JD, -0.56, 1.18, 0.2) + bars(ARMS, 0.1, CYAN, 1.27, 0.15) + bars(LEGS, -0.1, CYAN, 1.12, 0.14)
    ex += [("Torso", [(sx * 0.79, -0.94, 0, 0.66, 0.2, 1.34)], JD) for sx in (-1, 1)] + [("Torso", [(0, -0.94, 0.39, 1.0, 0.18, 0.66)], JD)]
    ms = [("Torso", (lambda s=s: prism([(s * x, y) for x, y in ((0.18, 1.0), (0.84, 1.0), (0.8, 0.7), (0.42, 0.5))], -0.8, -0.65)), JD, "grass") for s in (-1, 1)]
    return Q("#C98F67", ("sv_crop", "#4F7FE0"), 3516, 1.02, ex, ms, ((-0.6, "#383C52"), (-2, "#E9EDF5")), 0.45, kind="cardi", main=J, inner=T, waist="#383C52", arm=J, sleeve=-0.56)


def curl_lady():
    C, CD = "#7B52B8", "#5D3A94"
    ex = MU.sleeves(C, CD, -0.5, 1.18, 0.2) + DR.skirt_tail(C, CD, 0.04) + [("Torso", [(0, -0.06, 0, 2.12, 2.0, 1.16)], C), ("Torso", [(0, -0.5, 0, 2.2, 0.2, 1.24)], CD)]
    ex += [("Torso", [(sx * 0.5, 0.28, -0.63, 0.16, 1.3, 0.14)], MAGENTA) for sx in (-1, 1)] + bars(ARMS, 0.1, MAGENTA, 1.27, 0.15)
    ms = [("Torso", lambda: DR.ring_tube(DR._neck_path(0.68, 0.58, 0.95, 1.06), lambda a, b: (0.15, 0.15)), "#F3D6E8", "plain")]
    return Q("#E9BC95", ("curly_tousle", "#E98B4A"), 3517, 0.92, ex, ms, ((-0.6, "#46406A"), (-2, "#F0E6F4")), 0.4, kind="hoodie", main=C, trim=C, inner=C, arm=C, sleeve=-0.5)


LG_CAST_B = {"lg_ru": rua_small(), "lg_nd": noodle_lady(), "lg_mom": mom(), "lg_r2": rua_big(), "lg_c0": big_guy(), "lg_c1": rain_girl(), "lg_c2": jacket_guy(), "lg_c3": curl_lady()}
PK.PK_CAST.update(LG_CAST_B)


def check(name):
    s = LG_CAST_B[name]
    return list(DR.check_gaps(s)) + list(DR.mesh_check(name, s)) + list(DR.side_check(s)) + list(PK.hair_dig(s))


if __name__ == "__main__":
    eng = sys.argv[1]
    names = sys.argv[2:] or list(LG_CAST_B)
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
