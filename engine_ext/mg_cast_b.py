# -*- coding: utf-8 -*-
"""32편 "1분 뒤가 보이는 안경" 인물 둘째 묶음: 단짝 다온, 반 친구 9명, 급식 아주머니.
완전 오리지널, 전부 자체 디자인·직접 모델링(상업용 OK). 실제 게임·애니·영화의 인물·교복·로고를 따르지 않음.

교복 = 크림 셔츠 + 이끼 초록 조끼(왼쪽 가슴에 작은 금빛 단추) + 짙은 회갈색 바지나 주름치마.
pk_cast(28편)의 몸·옷 칠하기·모자 틀·검사를 쓰고 머리는 mg_hair_b. 표정은 새로 리빌딩한 세트만:
    python make_faces_rb.py <engine_root> mg:kid,extra
    python mg_cast_b.py <engine_root> [name ...]
    python mg_cast_b.py --check [name ...]
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kw_cast_b as KB  # noqa: E402
import mg_hair_b  # noqa: E402

PK = KB.PK
GP, DR, MU, CV, CL = PK.GP, PK.DR, PK.MU, PK.CV, PK.DR.CL
Q, BTN, prism, loft = PK.Q, PK.BTN, PK.prism, PK.loft
ARMS, LEGS = PK.ARMS, PK.LEGS
DR.dr_hair = MU.mu_hair = GP.gp_hair = PK.pk_hair = mg_hair_b

CREAM, CREAM_D, MOSS, MOSS_D, GOLD = "#F8F0DF", "#DFD2B8", "#4E7A5A", "#3A5F45", "#F6C445"
TAUPE, TAUPE_D, WHITE, ORANGE = "#5C5148", "#453C35", "#FAF8F2", "#E8663C"


# ------------------------------------------------------------------ 교복 부품
def collar(x0=0.05, z=-0.68):
    return MU.flaps(WHITE, z=z, x0=x0)


def badge(x=-0.55, z=-0.5):
    """왼쪽 가슴의 작은 금빛 단추."""
    return [("Torso", BTN(x, 0.3, 0.115, z), GOLD, "plain")]


def tie(col, dark, loose=0.0):
    """넥타이. loose: 느슨하게 내려 맨 만큼 (매듭이 내려가고 살짝 비뚤어짐)."""
    y, d = 0.62 - 0.26 * loose, 0.12 * loose
    return [("Torso", lambda: prism([(-0.1, y - 0.12), (0.1, y - 0.12), (0.17 + d, -0.24), (0.03 + d, -0.42), (-0.13 + d, -0.24)], -0.6, -0.46), col, "plain"),
            ("Torso", lambda: prism([(-0.14, y + 0.1), (0.14, y + 0.1), (0.1, y - 0.14), (-0.1, y - 0.14)], -0.74, -0.46), dark, "plain")]


def ribbon(col):
    """여학생 깃의 도톰한 나비 리본."""
    return [("Torso", lambda: DR.join(DR.ball((-0.2, 0.56, -0.72), (0.2, 0.13, 0.09), 24, 16), DR.ball((0.2, 0.56, -0.72), (0.2, 0.13, 0.09), 24, 16)), col, "plain"),
            ("Torso", lambda: DR.ball((0, 0.56, -0.77), (0.09, 0.1, 0.09), 20, 14), GOLD, "plain")]


def band(y, h, col, d=1.12):
    """소매 띠. 몸통 쪽 면은 몸통 옆면 바로 앞에서 멈춰, 팔을 흔들 때 옷 앞면에 파고들지 않음."""
    return [(a, [(s * 0.045, y, 0, 1.1, h, d)], col) for a, s in zip(ARMS, (-1, 1))]


def roll(y, col=CREAM_D):
    """걷어 올린 소매 단."""
    return band(y + 0.02, 0.22, col, 1.16)


def cardigan(col, dark, y=-0.56):
    """앞을 연 카디건 + 소맷단."""
    out = [("Torso", [(sx * 0.745, -0.07, 0, 0.57, 1.98, 1.22) for sx in (-1, 1)], col), ("Torso", [(0, -0.125, 0.33, 1.94, 1.97, 0.66)], col)]
    for a, s in zip(ARMS, (-1, 1)):
        out.append((a, [(s * 0.035, (0.94 + y) / 2, 0, 1.06, 0.94 - y, 1.14)], col))
    return out + band(y, 0.2, dark, 1.26)


def crotch(col):
    """다리를 크게 벌릴 때 두 다리와 허리 사이로 배경이 비치지 않게 속을 채움."""
    return [("Torso", [(0, -1.07, 0, 0.56, 0.26, 0.86)], col)]


def uniform(skin, hair, seed, height, girl=False, sleeve=-0.62, extras=(), meshes=(), light=0.5, sock="#FAF8F2", shoe="#EFEAE0", sole="#B9B0A2", kind="vest", main=MOSS, arm=CREAM, **kw):
    ex, ms = list(extras) + crotch(TAUPE_D if girl else TAUPE), collar() + (badge(-0.74, -0.61) if kind == "cardi" else badge()) + list(meshes)
    if girl:
        ex += GP.pleats(TAUPE, TAUPE_D, -0.26)
        legs = ((-0.2, TAUPE_D), (-0.46, "skin"), (-0.68, sock), (-0.88, shoe), (-2, sole))
    else:
        legs = ((-0.6, TAUPE), (-0.88, shoe), (-2, sole))
    return Q(skin, hair, seed, height, ex, ms, legs, light, kind=kind, main=main, inner=MOSS if kind == "cardi" else WHITE, belt=TAUPE_D, arm=arm, sleeve=sleeve, **kw)


def headband(col=ORANGE):
    """이마에 두른 도톰한 주홍 띠. 곱슬 앞머리 바로 아래, 눈썹보다 위."""
    def make():
        b = CV.ring_band(lambda a: 0.415 - 0.09 * (0.5 - 0.5 * math.cos(a)), 0.105, h=0.13)
        CV._fix_winding_outward(b)
        return PK._norm(b.mesh())
    return [("Head", make, col, "grass")]


def cook():
    """급식 아주머니: 흰 두건, 살구색 앞치마, 크림색 윗옷, 둥근 체형."""
    A, AD = "#F4A987", "#DB8566"
    ex = CL.apron(A, AD)[:2] + [(l, [(0, 0.3, -0.6, 0.94, 1.2, 0.24)], A) for l in LEGS] + DR.skirt_tail("#7E8FA6", "#66768C", -0.5) + roll(-0.2, "#E6DCC8")
    ex += [("Torso", [(0, -0.5, 0, 2.14, 0.2, 1.2)], AD)]
    ex += crotch("#66768C")
    ms = [("Torso", lambda: DR.ring_tube(DR._neck_path(0.66, 0.55, 0.96, 1.05), lambda a, b: (0.12, 0.12)), "#FFFDF6", "plain")]
    s = Q("#F0C4A0", ("soft_bun", "#5A3B2C"), 351, 0.98, ex, ms, ((-0.6, "#66768C"), (-0.76, "#F1EBDC"), (-2, "#FFFDF6")), 0.5, kind="old", main="#FBF3E2", belt=AD, arm="#FBF3E2", sleeve=-0.2)
    return dict(s, pkhat=("band", "#FFFDF6", "#E4DCCB"))


MG_CAST_B = {
    # 단짝 다온: 모래색 짧은 곱슬 + 주홍 머리띠, 소매 걷은 교복, 주홍 넥타이 느슨하게
    "mg_kid": uniform("#F0C39A", ("sand_curl", "#D9B27A"), 330, 1.02, sleeve=-0.1, extras=roll(-0.1), meshes=headband() + tie(ORANGE, "#C24E2A", 0.6), light=0.35, shoe="#4E7A5A", sole="#F1EADB"),
}
MG_CAST_B.update({
    # 반 친구: 남자 0, 2, 4, 6, 8 / 여자 1, 3, 5, 7
    "mg_c0": uniform("#F2C9A4", ("curtain_part", "#3E2B24"), 331, 0.98, meshes=tie("#8A3F35", "#6E2F28"), extras=band(-0.6, 0.18, CREAM_D, 1.12)),
    "mg_c1": uniform("#F8D8BC", ("amber_bob", "#94502F"), 332, 0.92, True, extras=cardigan("#E9C98C", "#CFA962"), meshes=ribbon("#8A3F35"), kind="cardi", main="#E9C98C", arm="#E9C98C", waist=TAUPE_D),
    "mg_c2": uniform("#C98F64", ("quiff_back", "#2C2726"), 333, 1.06, sleeve=0.05, extras=roll(0.05), shoe="#34363E", sole="#EDE6D8"),
    "mg_c3": uniform("#F6D0AE", ("low_twins", "#CC7440"), 334, 0.90, True, extras=band(-0.6, 0.18, MOSS, 1.12), meshes=ribbon(MOSS_D), shoe="#8A4B34", sole="#5E3222"),
    "mg_c4": uniform("#F5D2B0", ("leaf_crop", "#7A4A2C"), 335, 0.92, extras=cardigan("#8C7B6A", "#6F6052"), meshes=tie("#D9A03A", "#B9812A"), kind="cardi", main="#8C7B6A", arm="#8C7B6A", waist=TAUPE_D),
    "mg_c5": uniform("#E3B48C", ("tidy_tail", "#2F6F62"), 336, 0.97, True, sleeve=-0.1, extras=roll(-0.1), meshes=ribbon("#E8663C"), sock="#4A4440", shoe="#EFEAE0"),
    "mg_c6": uniform("#F1C7A1", ("bed_hair", "#A8412E"), 347, 1.0, meshes=tie("#D9A03A", "#B9812A", 0.8), extras=band(-0.6, 0.18, CREAM_D, 1.12), shoe="#D9A03A", sole="#F1EADB"),
    "mg_c7": uniform("#F9DCC4", ("peach_buns", "#DB8C97"), 338, 0.93, True, extras=band(-0.6, 0.18, "#E7A9A9", 1.12), meshes=ribbon("#DB8C97"), light=0.35, shoe="#E7A9A9", sole="#F5EDE0"),
    "mg_c8": uniform("#DFA67B", ("wave_crop", "#E3B955"), 339, 1.04, sleeve=-0.3, extras=roll(-0.3), meshes=tie("#4A6A8C", "#36506C"), light=0.4, shoe="#4A6A8C", sole="#EDE6D8"),
    # 급식 아주머니
    "mg_cook": cook(),
})
PK.PK_CAST.update(MG_CAST_B)


def build(eng, name):
    PK.build(eng, name)


def check(name):
    s = MG_CAST_B[name]
    return list(DR.check_gaps(s)) + list(DR.mesh_check(name, s)) + list(DR.side_check(s)) + list(PK.hair_dig(s))


if __name__ == "__main__":
    eng = sys.argv[1]
    names = sys.argv[2:] or list(MG_CAST_B)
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
