# -*- coding: utf-8 -*-
"""새 38편 "사기꾼 사부의 진짜 제자" 인물 둘째 묶음: 흑호 대왕, 산적 두목과 산적 셋, 구경꾼 넷. 완전 오리지널, 전부 자체 디자인·직접 모델링(상업용 OK).
지어낸 산골 세상의 옷. 실제 무협 만화·소설·게임·영화의 인물·의상·문양, 문파 이름, 글자, 종교 문양을 따르지 않음.
몸·옷 칠하기·검사는 앞편 틀(pk/sv/wl/fk_cast)을 쓰고 갈기, 줄무늬 털 어깨, 가죽 조끼, 짧은 저고리만 더함. 머리는 kk_hair_b.
표정은 새로 리빌딩한 세트만 (kk_extra_*):
    python make_faces_rb.py <engine_root> kk:hp,sl,extra
    python kk_cast_b.py <engine_root> [name ...]   /   python kk_cast_b.py --check [name ...]
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fk_cast_b as FK  # noqa: E402
import kk_hair_b  # noqa: E402

WL, KW, SV, PK, DR, MU, CV, GP = FK.WL, FK.KW, FK.SV, FK.PK, FK.DR, FK.MU, FK.CV, FK.GP
Q, prism, loft, smooth, soft_box = PK.Q, PK.prism, PK.loft, PK.smooth, FK.soft_box
ARMS, LEGS = PK.ARMS, PK.LEGS
DR.dr_hair = MU.mu_hair = GP.gp_hair = PK.pk_hair = WL.wl_hair_b = kk_hair_b

LEATHER, LEATHER_D = "#8A5A38", "#64402A"
STRAW, STRAW_D = "#D9B878", "#B08E52"


# ------------------------------------------------------------------ 부품
def ring(col, r=0.13, y0=0.98, y1=1.07, rx=0.64, rz=0.53):
    return ("Torso", lambda: DR.ring_tube(DR._neck_path(rx, rz, y0, y1), lambda a, b: (r, r)), col, "plain")


def sash(col, dark, y=-0.72, h=0.13, rx=1.12, rz=0.72, x=0.34, tail=True):
    """허리를 도는 도톰한 띠 + 앞의 매듭과 두 자락."""
    ms = [("Torso", lambda: KW._barrel([(y - h, rx - 0.14, rz - 0.14), (y - h, rx, rz), (y + h, rx, rz), (y + h, rx - 0.14, rz - 0.14)]), col, "grass")]
    if tail:
        ms += [("Torso", lambda: DR.ball((x, y, -rz - 0.03), (0.15, 0.14, 0.11), 26, 16), dark, "grass")]
        ms += [("Torso", (lambda s=s: loft(smooth([(x + s * 0.04, y - 0.05, -rz - 0.04), (x + s * 0.11, y - 0.24, -rz - 0.07), (x + s * 0.15, y - 0.45, -rz - 0.06)], 14), list(np.linspace(0.07, 0.11, 14)), 16)), col, "grass") for s in (-1, 1)]
    return ms


def vest(col, front=0.7, rz=0.74):
    """앞이 트인 도톰한 가죽 조끼: 앞판 둘과 등판 (모서리를 굴림)."""
    ms = [("Torso", (lambda s=s: soft_box((s * 0.67, 0.0, -0.02), (0.31, 0.9, rz), 0.36, nu=56, nv=40)), col, "grass") for s in (-1, 1)]
    return ms + [("Torso", lambda: soft_box((0, 0.0, 0.52), (0.95, 0.86, 0.3), 0.36, nu=64, nv=40), col, "grass")]


def belly(col, rx=0.94, ry=0.84, rz=0.5, cy=-0.16, cz=-0.42):
    return ("Torso", lambda: DR.ball((0, cy, cz), (rx, ry, rz), 48, 32), col, "grass")


def shoes(col, sole, top=-0.62):
    return FK.boots(col, sole, top)


# ------------------------------------------------------------------ 흑호 대왕
def shoulder_fur(sx):
    """어깨를 덮는 부푼 털 + 굵은 먹색 줄무늬 셋."""
    a = ARMS[0] if sx < 0 else ARMS[1]
    F, S = "#D9D2C6", "#2A2632"
    out = [(a, lambda: soft_box((sx * 0.06, 0.66, 0), (0.8, 0.54, 0.8), 0.72, 0.02, 64, 44, 7.0, sx), F, "grass")]
    for x, k in ((-0.42, 0.93), (0.02, 1.0), (0.46, 0.9)):
        out.append((a, (lambda x=x, k=k: soft_box((sx * 0.06 + x, 0.66, 0), (0.1, 0.6 * k, 0.86 * k), 0.72, 0.0, 28, 44)), S, "grass"))
    return out


def brows(col, y=0.262, w=0.34, h=0.135):
    return [("Head", (lambda s=s: GP.brow(s, y, w, h)), col, "grass") for s in (-1, 1)]


def heukho():
    B, BD, BL, R, RD, HAIR = "#33313F", "#23212C", "#4C495C", "#E2502E", "#B93A20", "#443160"
    plates = lambda y: (lambda: KW._barrel([(y - 0.13, 0.9, 0.5), (y - 0.13, 1.13, 0.86), (y - 0.08, 1.16, 0.9), (y + 0.06, 1.14, 0.88), (y + 0.11, 0.9, 0.5)]))
    ex = [(a, [(0, 0.05, 0, 1.18, 0.9, 1.18)], B) for a in ARMS] + DR.cuffs(ARMS, -0.46, 0.34, BL, 1.32) + DR.skirt_tail(B, BL, 0.1) + shoes("#2A2731", "#1C1A22", -0.5)
    ms = [("Torso", lambda: WL.chest(1.08, 0.8), B, "grass")] + [("Torso", plates(y), BL, "grass") for y in (0.2, -0.14, -0.48)] + sash(R, RD, -0.84, 0.14, 1.18, 0.92, 0.0)
    ms += shoulder_fur(-1) + shoulder_fur(1) + brows("#2A1E3E")
    ms += [("Torso", lambda: DR.ring_tube(DR._neck_path(0.74, 0.62, 0.96, 1.1), lambda a, b: (0.17 * (1 + 0.06 * math.sin(11 * a)), 0.16)), "#D9D2C6", "grass"), ("Torso", lambda: kk_hair_b.mane_fall(3831), HAIR, "hair")]
    return Q("#D79A70", ("kk_mane", HAIR), 3831, 1.32, ex, ms, ((-0.5, "#2E2B38"), (-2, "#1C1A22")), 0.6, kind="hoodie", main=B, trim=B, inner=B, arm=B, sleeve=-0.6)


# ------------------------------------------------------------------ 산적
def boss():
    S, SD, P_, PD, HAIR = "#C9A878", "#A5855A", "#7E3F7C", "#5C2B5C", "#8C3F24"
    ex = [("Torso", [(0, 0.11, 0, 2.18, 1.9, 1.24)], S)] + [(a, [(0, 0.6, 0, 1.2, 0.92, 1.2)], S) for a in ARMS] + DR.cuffs(ARMS, 0.12, 0.24, SD, 1.3) + shoes("#5B4031", "#3E2B20", -0.46)
    ms = [belly(S, 0.96, 0.86, 0.56, -0.18, -0.46)] + vest(LEATHER) + sash(P_, PD, -0.86, 0.13, 1.17, 0.8, -0.4)
    return dict(Q("#D89C70", ("kk_shag+band", HAIR), 3832, 1.12, ex, ms, ((-0.46, "#5E5348"), (-2, "#33241A")), 0.45, kind="hoodie", main=S, trim=S, inner=S, arm=S, sleeve=0.12), pkhat=("band", P_, PD))


def bandit(skin, hair, seed, h, shirt, sd, vcol, band, band_d, pants, fat=False, belt=STRAW, meshes=(), light=0.5):
    ex = [("Torso", [(0, 0.11, 0, 2.18, 1.9, 1.24)], shirt)] + [(a, [(0, 0.62, 0, 1.18, 0.88, 1.18)], shirt) for a in ARMS] + DR.cuffs(ARMS, 0.16, 0.22, sd, 1.28) + shoes("#6B4A34", "#48301F", -0.52)
    ms = ([belly(shirt, 0.96, 0.86, 0.54, -0.18, -0.46)] if fat else []) + vest(vcol) + sash(belt, STRAW_D, -0.86, 0.11, 1.17, 0.8 if fat else 0.78, 0.36) + list(meshes)
    return dict(Q(skin, hair, seed, h, ex, ms, ((-0.52, pants), (-2, "#3B281C")), light, kind="hoodie", main=shirt, trim=shirt, inner=shirt, arm=shirt, sleeve=0.16), pkhat=("band", band, band_d))


def bandits():
    s1 = bandit("#E3B48A", ("sv_crop+band", "#3C3F4C"), 3833, 1.10, "#9DB0A0", "#7D9282", "#6E5A48", "#2F8583", "#226361", "#4D5562", meshes=[("Head", SV.long_stache, "#3C3F4C", "grass")])
    s2 = bandit("#EDBE97", ("curly_tousle+band", "#B98343"), 3834, 0.98, "#D98E5A", "#B87142", "#7A4E32", "#E0B03A", "#B98A20", "#6D5A45", True)
    s3 = bandit("#DBA47A", ("wl_shag+band", "#5A3428"), 3835, 0.80, "#B9C46A", "#98A34C", "#5D4636", "#D2553F", "#A63E2C", "#58657A")
    return s1, s2, s3


# ------------------------------------------------------------------ 구경꾼: 짧은 저고리
def jeogori(col, dark, collar, y0=-0.12, sleeve=-0.5):
    """짧은 저고리: 도톰한 윗옷 + 어긋나게 여민 깃 + 앞 매듭 끈. (옷 부품, 메시)"""
    c = (1.06 + y0) / 2
    ex = [("Torso", [(0, c, 0, 2.16, 1.06 - y0, 1.24)], col), ("Torso", [(0, y0 + 0.02, 0, 2.24, 0.14, 1.34)], dark)] + FK.long_sleeves(col, dark, sleeve, 1.24, 0.2)
    lap = lambda s: prism([(s * x, y) for x, y in ((0.47, 1.03), (0.25, 1.03), (-0.17, 0.36), (0.0, 0.25))], -0.74 - 0.05 * (s > 0), -0.6)
    ms = [ring(collar, 0.13, 1.0)] + [("Torso", (lambda s=s: lap(s)), collar, "grass") for s in (-1, 1)]
    ms += [("Torso", lambda: DR.ball((-0.1, 0.26, -0.83), (0.12, 0.11, 0.08), 24, 14), dark, "grass")]
    ms += [("Torso", (lambda dx=dx, y=y, z=z: loft(smooth([(-0.1, 0.24, z), (-0.1 + 0.6 * dx, 0.02, z - 0.02), (-0.1 + dx, y, z)], 14), list(np.linspace(0.055, 0.095, 14)), 14)), dark, "grass") for dx, y, z in ((-0.06, -0.42, -0.8), (0.14, -0.3, -0.87))]
    return ex, ms


def skirt(col, hem):
    """저고리 아래 부푼 치마: 허리 덮개 + 다리를 따라 움직이는 자락."""
    return [("Torso", [(0, -0.6, 0, 2.1, 0.92, 1.16)], col)] + DR.skirt_tail(col, hem, -0.62)


def aunt():
    C, CD, K, KD = "#F08A72", "#D0583F", "#7CC7A6", "#58A886"
    ex, ms = jeogori(C, CD, "#FFF8EA")
    ms += [("Torso", lambda: WL.sheet(WL.round_corner(0.62, -0.98, 0.16), -0.98, -0.2, lambda x, y: -0.7), "#FFF3D6", "grass")]
    return Q("#F2C49E", ("maid_low", "#4B2F26"), 3836, 0.98, ex + skirt(K, KD), ms, ((-0.66, K), (-2, "#F1E7D2")), 0.55, kind="hoodie", main=C, trim=C, inner=C, arm=C, sleeve=-0.62)


def grandpa():
    C, CD, K = "#A9CDE6", "#7FAACB", "#F5EDDC"
    ex, ms = jeogori(C, CD, "#FFFDF4", -0.3)
    ex += [("Torso", [(0, -0.66, 0, 2.08, 0.66, 1.14)], C)] + DR.skirt_tail(C, CD, 0.0) + DR.cuffs(LEGS, -0.6, 0.16, "#E2D6BC", 1.12)
    return Q("#EBC29C", ("gen_tie", "#E6E8EC"), 3837, 0.94, ex, ms, ((-0.3, C), (-0.7, K), (-2, "#8A6A48")), 0.2, kind="hoodie", main=C, trim=C, inner=C, arm=C, sleeve=-0.62)


def lad():
    C, CD, V, VD = "#FFF2D0", "#E6CF98", "#58A05A", "#3F7F45"
    ex, ms = jeogori(C, CD, "#FFFDF4", -0.62)
    ms = [m for m in ms if m[2] != CD] + vest(V, rz=0.78) + sash("#E9A23A", "#C47F20", -0.86, 0.11, 1.18, 0.84, 0.3)
    ms += [("Torso", (lambda y=y: SV.dot(0.0, y, -0.66, 0.1)), VD, "grass") for y in (0.02, -0.36)]
    return Q("#E8B68C", ("curtain_part", "#33405F"), 3838, 1.03, ex + DR.cuffs(LEGS, -0.52, 0.16, "#7E93B4", 1.14), ms, ((-0.6, "#94A9CA"), (-0.74, "#F4ECD8"), (-2, "#7A5638")), 0.5, kind="hoodie", main=C, trim=C, inner=C, arm=C, sleeve=-0.62)


def girl():
    C, CD, K, KD = "#FFD75E", "#E08A3A", "#E96A92", "#C94A74"
    ex, ms = jeogori(C, CD, "#FFFDF4")
    return Q("#F8D5B8", ("peach_buns", "#6B3D28"), 3839, 0.70, ex + skirt(K, KD), ms, ((-0.62, K), (-0.8, "#FFFDF4"), (-2, "#C8584E")), 0.45, kind="hoodie", main=C, trim=C, inner=C, arm=C, sleeve=-0.62)


_s = bandits()
KK_CAST_B = {"kk_hk": heukho(), "kk_sj": boss(), "kk_s1": _s[0], "kk_s2": _s[1], "kk_s3": _s[2], "kk_g1": aunt(), "kk_g2": grandpa(), "kk_g3": lad(), "kk_g4": girl()}
PK.PK_CAST.update(KK_CAST_B)
BARE = {"kk_shag+band": "kk_shag0+band", "gen_tie": "gen_tie0"}                  # 턱수염은 턱과 함께 가슴 위로 내려오므로 검사에서 뺌


def check(name):
    s = KK_CAST_B[name]
    st, col = s["ng_hair"]
    return list(DR.check_gaps(s)) + list(DR.mesh_check(name, s)) + list(DR.side_check(s)) + list(PK.hair_dig(dict(s, ng_hair=(BARE.get(st, st), col))))


if __name__ == "__main__":
    eng = sys.argv[1]
    names = sys.argv[2:] or list(KK_CAST_B)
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
