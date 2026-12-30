# -*- coding: utf-8 -*-
"""43편 "레벨 1만 뽑는 길드" 인물 둘째 묶음: 레벨 2 지원자, 줄 선 사람 둘, 새싹 길드 식구 셋, 용사 셋, 칠십 년 전 어른 둘. 완전 오리지널, 전부 자체 디자인·직접 모델링(상업용 OK).
지어낸 모험가 나라의 옷. 실제 영화·만화·게임의 인물, 의상, 상표, 문양을 따르지 않음.
모든 인물의 배는 평평함: 둥근 배 부품(belly, belly_z, paunch)을 쓰지 않고, 갑옷도 앞면이 곧은 판(plate)임.
표정은 새로 리빌딩한 세트만 (lg_extra_*):
    python make_faces_rb.py <engine_root> lg:extra
    python lg_cast_b.py <engine_root> [name ...]   /   python lg_cast_b.py --check [name ...]
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import zt_cast_b as ZT  # noqa: E402
import kk_cast_b as KK  # noqa: E402
import lg_hair_b  # noqa: E402

VT, FK, WL, KW, SV, PK, DR, MU, CV, GP = ZT.VT, ZT.FK, ZT.WL, ZT.KW, ZT.SV, ZT.PK, ZT.DR, ZT.MU, ZT.CV, ZT.GP
Q, prism, loft, smooth, soft_box = PK.Q, PK.prism, PK.loft, PK.smooth, FK.soft_box
ring, hoop, top = VT.ring, VT.hoop, VT.top
ARMS, LEGS = PK.ARMS, PK.LEGS
DR.dr_hair = MU.mu_hair = GP.gp_hair = PK.pk_hair = WL.wl_hair_b = lg_hair_b

LIME, LIME_D, STEM, CREAM, CREAM_D = "#8CC63F", "#6BA32C", "#5E9A34", "#FBF1DA", "#E3CFA4"


# ------------------------------------------------------------------ 부품
def plate(y0, y1, rx=1.13, rz=0.74):
    """앞뒤가 곧은 판 몸통: 위아래 모서리만 굴리고 가운데는 전혀 부풀지 않음."""
    return KW._barrel([(y0, rx - 0.3, rz - 0.3), (y0, rx - 0.05, rz - 0.05), (y0 + 0.05, rx, rz), (y1 - 0.12, rx, rz), (y1 - 0.03, rx - 0.04, rz - 0.05), (y1, rx - 0.14, rz - 0.14), (y1, rx - 0.5, rz - 0.4)], p=9.0)


def sprout(x, y, z, k=1.0):
    """가슴의 작은 떡잎: 짧은 줄기 위에 끝이 둥근 잎 두 장이 V 로 활짝 벌어짐."""
    def leaf(s):
        P = [(x + s * q * k, y + r * k, z) for q, r in ((0.0, -0.05), (0.06, 0.0), (0.13, 0.05), (0.19, 0.085))]
        return loft(smooth(P, 16), list(k * np.interp(np.linspace(0, 1, 16), [0, 0.35, 0.75, 1], [0.018, 0.046, 0.06, 0.034])), 16)
    stem = lambda: loft([(x, y - 0.17 * k, z), (x, y - 0.1 * k, z), (x, y - 0.04 * k, z)], [0.024 * k, 0.026 * k, 0.024 * k], 12)
    return [("Torso", (lambda: DR.join(leaf(-1), leaf(1))), STEM, "grass"), ("Torso", stem, STEM, "grass")]


def pack_strap(col):
    """배낭 멜빵: 어깨를 넘어 허리띠까지 곧게 내려오는 두 줄."""
    P = lambda s: [(s * 0.56, 0.72, 0.78), (s * 0.7, 0.98, 0.6), (s * 0.82, 1.12, 0.25), (s * 0.82, 1.12, -0.3), (s * 0.82, 0.98, -0.66), (s * 0.82, 0.5, -0.67), (s * 0.82, -0.1, -0.67), (s * 0.82, -0.7, -0.66)]
    return [("Torso", (lambda s=s: loft(smooth(P(s), 40), [0.085] * 40, 16)), col, "grass") for s in (-1, 1)]


def back_panel(y0, y1, rx, rz, cz):
    """조끼 등판: 어깨부터 허리까지 한 장. 모서리만 둥글려 어깨와 겨드랑이 선에 계단이 없음."""
    g = KW._barrel([(y0, rx - 0.3, rz - 0.16), (y0, rx - 0.05, rz - 0.04), (y0 + 0.04, rx, rz), (y1 - 0.09, rx, rz), (y1 - 0.025, rx - 0.03, rz - 0.03), (y1, rx - 0.1, rz - 0.09), (y1, rx - 0.4, rz - 0.2)], p=11.0)
    V = np.array(g["verts"])
    V[:, 2] += cz
    return DR._finish(V, g["faces"])


def guild(shirt, roll, sleeve=-0.46, hem=LIME_D):
    """새싹 길드 옷: 앞을 연 연두 조끼(앞판 평평) + 셔츠 + 떡잎 배지. 배지 밑판은 크림색 네모."""
    ex = [("Torso", [(sx * 0.77, -0.01, 0, 0.6, 2.1, 1.22)], LIME) for sx in (-1, 1)] + FK.long_sleeves(shirt, roll, sleeve, 1.13, 0.22) + [("Torso", [(sx * 0.77, -0.93, 0, 0.68, 0.2, 1.34)], hem) for sx in (-1, 1)]
    ms = [ring(shirt, 0.14, 0.99, 1.07), ("Torso", lambda: back_panel(-1.0, 1.08, 1.13, 0.4, 0.36), LIME, "grass"), ("Torso", lambda: back_panel(-1.07, -0.82, 1.18, 0.46, 0.36), hem, "grass")] + [("Torso", lambda: soft_box((0.74, 0.42, -0.65), (0.22, 0.2, 0.06), 0.3, nu=40, nv=26), CREAM, "grass")] + sprout(0.74, 0.44, -0.72, 0.95)
    return ex, ms


# ------------------------------------------------------------------ 레벨 2 지원자
def v2():
    """배낭 멘 초보 모험가: 하늘색 웃옷, 밤색 멜빵과 허리띠, 짧은 주황 목수건."""
    B, BD, L, LD, O = "#5FA3D0", "#417FAA", "#8C5B39", "#66402A", "#EE8A3C"
    ex = [top(B)] + FK.long_sleeves(B, CREAM, -0.3, 1.18, 0.24) + DR.skirt_tail(B, BD, 0.2) + FK.boots(L, LD, -0.5) + [("Torso", CV.backpack(), L), ("Torso", CV.backpack_pocket(), LD)]
    ms = [hoop(-0.72, 0.11, 1.16, 0.7, LD), ring(O, 0.18, 0.96, 1.05, 0.67, 0.57)] + pack_strap(LD)
    return Q("#F3C9A4", ("curtain_part", "#D9A256"), 4311, 1.02, ex, ms, ((-0.5, "#6A5B4E"), (-2, "#4B2F20")), 0.5, kind="hoodie", main=B, trim=B, inner=B, arm=B, sleeve=-0.4)


# ------------------------------------------------------------------ 줄 선 사람 둘
def vl():
    """포도주빛 단발 아주머니: 물빛 블라우스, 살구색 긴 치마와 평평한 앞치마."""
    M, MD, S, SD = "#7CC4B8", "#55A193", "#F0A080", "#D27E5E"
    ex = [top(M)] + FK.long_sleeves(M, CREAM, -0.1, 1.18, 0.26) + DR.skirt_tail(S, SD, -0.6) + [("Torso", [(0, -0.88, 0, 2.24, 0.36, 1.34)], S)]
    ex += [(l, [(-sx * 0.07, 0.42, -0.6, 0.86, 1.1, 0.18)], CREAM) for l, sx in zip(LEGS, (-1, 1))]
    ms = [ring(MD, 0.14, 0.98, 1.07), hoop(-0.62, 0.1, 1.17, 0.74, MD)]
    return Q("#F0C4A0", ("bob_side", "#8A3551"), 4321, 0.98, ex, ms, ((-0.64, S), (-2, "#7A4A34")), 0.45, kind="hoodie", main=M, trim=M, inner=M, arm="#F0C4A0", sleeve=-0.1)


def vm():
    """흰 콧수염 할아버지: 풀빛 납작모자, 벽돌색 조끼, 크림 셔츠."""
    R, RD, G, GD = "#B65A41", "#8F4230", "#6F8F6A", "#55734F"
    ex = FK.long_sleeves(CREAM, CREAM_D, -0.46, 1.18, 0.22) + FK.boots("#5F4738", "#443127", -0.62)
    ms = [("Torso", lambda: plate(-0.95, 1.04), R, "grass"), ("Torso", lambda: prism([(-0.1, 0.8), (0.1, 0.8), (0.1, -0.86), (-0.1, -0.86)], -0.82, -0.6), RD, "grass"), ring(CREAM, 0.16, 0.99, 1.08), ("Head", FK.stache, "#F2F1EC", "grass")]
    return dict(Q("#E8BB98", ("short_salt", "#E6E6EA"), 4322, 0.96, ex, ms, ((-0.62, "#6A6E7C"), (-2, "#443127")), 0.35, kind="hoodie", main=CREAM, trim=CREAM, inner=CREAM, arm=CREAM, sleeve=-0.55), pkhat=("flat", G, GD, "#3F5A3B"))


# ------------------------------------------------------------------ 새싹 길드 식구 셋
def g1():
    ex, ms = guild(CREAM, CREAM_D, 0.0)
    ex += [(l, [(sx * 0.05, 0.42, 0, 1.06, 1.08, 1.14)], "#7E8FB5") for l, sx in zip(LEGS, (-1, 1))] + FK.boots("#C9683E", "#A04E2B", -0.76)
    return Q("#F6CFAC", ("fk_puff", "#F2C445"), 4331, 0.76, ex, ms, ((-0.12, "#7E8FB5"), (-0.76, "skin"), (-2, "#A04E2B")), 0.5, kind="hoodie", main=CREAM, trim=CREAM, inner=CREAM, arm="#F6CFAC", sleeve=0.0)


def g2():
    ex, ms = guild("#F7D9A8", "#E2B979", -0.46)
    ex += DR.skirt_tail("#4F7F8C", "#39636F", -0.3) + FK.boots("#7C5038", "#5A3826", -0.7)
    return Q("#DDA57C", ("tidy_tail", "#B4482F"), 4332, 0.98, ex, ms, ((-0.44, "#4F7F8C"), (-2, "#5A3826")), 0.45, kind="hoodie", main="#F7D9A8", trim="#F7D9A8", inner="#F7D9A8", arm="#F7D9A8", sleeve=-0.55)


def g3():
    ex, ms = guild("#C9DDEB", "#9FBDD3", -0.5)
    ex += FK.boots("#54483F", "#3B322C", -0.72)
    return Q("#EFC7A6", ("neat_part", "#2E3350"), 4333, 1.05, ex, ms + [("Head", FK.specs, "#7A5134", "grass")], ((-0.72, "#8A7358"), (-2, "#3B322C")), 0.5, kind="hoodie", main="#C9DDEB", trim="#C9DDEB", inner="#C9DDEB", arm="#C9DDEB", sleeve=-0.6)


# ------------------------------------------------------------------ 용사 셋 (장난감처럼 뭉툭한 갑옷, 앞면은 곧은 판)
def armor(skin, hair, seed, h, col, dark, hi, cloth, meshes=(), light=0.5, **kw):
    ex = DR.skirt_tail(cloth, dark, 0.22) + FK.gloves(col, dark) + FK.boots(col, dark, -0.4)
    ms = [("Torso", lambda: plate(-0.78, 1.02, 1.13, 0.76), col, "grass"), hoop(-0.84, 0.13, 1.19, 0.84, dark), ring(hi, 0.17, 1.0, 1.09, 0.68, 0.58)]
    ms += [("Torso", lambda: prism([(-0.62, 0.62), (-0.62, 0.36), (0, 0.02), (0.62, 0.36), (0.62, 0.62), (0, 0.28)], -0.86, -0.66), hi, "grass")]     # 가슴의 굵은 V 띠
    for a, sx in zip(ARMS, (-1, 1)):
        ms += [(a, (lambda sx=sx: KW.shoulder(sx)), col, "grass"), (a, (lambda sx=sx: KW.shoulder_rim(sx)), hi, "grass")]
    return dict(Q(skin, hair, seed, h, ex, ms + list(meshes), ((-0.4, "#4C4F5E"), (-2, dark)), light, kind="hoodie", main=cloth, trim=cloth, inner=cloth, arm=cloth, sleeve=-0.6), **kw)


def crest():
    """투구 꼭대기의 뭉툭한 깃: 앞에서 뒤로 넘어가는 둥근 덩어리 다섯."""
    return DR.join(*[DR.ball((0, y, z), (0.12, r, r * 1.1), 28, 18) for y, z, r in ((0.86, -0.3, 0.13), (0.98, -0.1, 0.17), (1.0, 0.13, 0.18), (0.92, 0.36, 0.17), (0.74, 0.55, 0.15))])


HELM_RIM = (0.4, -0.04, -0.2)


def knight(off, col, band):
    """뭉툭한 장난감 투구: 이마가 트이고 귀와 뒷머리를 덮음. 도톰한 테두리와 이마에서 정수리로 이어지는 굵은 띠."""
    rim = CV.rim_line(*HELM_RIM)
    b = CV.ring_band(rim, off + 0.06, h=0.13)
    CV._fix_winding_outward(b)
    return [(PK._crown(rim, off + 0.03, 0.08), col), (PK._norm(b.mesh()), band)]


PK.HAT_FN["lghelm"] = (HELM_RIM, knight)


def heroes():
    return {"lg_h1": armor("#EBBB92", ("vt_crop", "#5B3A28"), 4341, 1.14, "#5E8FC9", "#3E689B", "#E9EEF4", "#36507C", [("Head", crest, "#F4C84A", "grass")], pkhat=("lghelm", "#5E8FC9", "#E9EEF4")),
            "lg_h2": armor("#F6D2B6", ("jj_high", "#4FB5AC"), 4342, 1.08, "#E7705A", "#B94A3A", "#FFF0D2", "#8A3A44"),
            "lg_h3": armor("#C98F66", ("kk_mane", "#F0E3CC"), 4343, 1.12, "#7F66BC", "#59458F", "#F2C65A", "#46376F")}


# ------------------------------------------------------------------ 칠십 년 전 마을 어른 둘 (옛날 옷)
def coat(col, dark, collar, y0=-0.12):
    """짧은 저고리. 배 앞으로 튀어나오던 둥근 매듭과 끈을 납작한 판으로 바꿈."""
    ex, ms = KK.jeogori(col, dark, collar, y0)
    tie = [lambda: prism([(-0.24, 0.35), (0.06, 0.35), (0.06, 0.17), (-0.24, 0.17)], -0.86, -0.6), lambda: prism([(-0.21, 0.2), (-0.06, 0.2), (-0.08, -0.3), (-0.29, -0.3)], -0.76, -0.55), lambda: prism([(-0.02, 0.2), (0.03, 0.2), (0.17, -0.16), (0.0, -0.2)], -0.76, -0.55)]
    return ex, ms[:3] + [("Torso", t, dark, "grass") for t in tie]


def o1():
    C, CD = "#C99C6B", "#4F7480"
    ex, ms = coat(C, CD, "#F7EAD0", -0.4)
    ex += FK.boots("#F1E4C8", "#CDB68C", -0.5)
    return dict(Q("#E2AE84", ("gen_tie", "#4A3B36"), 4351, 1.0, ex, ms, ((-0.5, "#8B7F70"), (-2, "#6F5238")), 0.4, kind="hoodie", main=C, trim=C, inner=C, arm=C, sleeve=-0.62), pkhat=("band", "#F3E8D2", "#D9C39A"))


def o2():
    C, CD, K, KD = "#F3D7A6", "#A8506A", "#7B6FA6", "#5D5286"
    ex, ms = coat(C, CD, "#FFF8EA")
    return Q("#F1C8A6", ("maid_low", "#33262B"), 4352, 1.0, ex + KK.skirt(K, KD), ms, ((-0.66, K), (-2, "#EADFC8")), 0.45, kind="hoodie", main=C, trim=C, inner=C, arm=C, sleeve=-0.62)


LG_CAST_B = dict({"lg_v2": v2(), "lg_vl": vl(), "lg_vm": vm(), "lg_g1": g1(), "lg_g2": g2(), "lg_g3": g3()}, **heroes(), lg_o1=o1(), lg_o2=o2())
PK.PK_CAST.update(LG_CAST_B)
BARE = {"gen_tie": "gen_tie0"}            # 턱수염은 턱과 함께 가슴 위로 내려오므로 검사에서 뺌


def check(name):
    s = LG_CAST_B[name]
    st, col = s["ng_hair"]
    return list(DR.check_gaps(s)) + list(DR.mesh_check(name, s)) + list(DR.side_check(s)) + list(PK.hair_dig(dict(s, ng_hair=(BARE.get(st, st), col))))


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
