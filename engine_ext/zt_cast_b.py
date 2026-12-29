# -*- coding: utf-8 -*-
"""42편 "답을 다 아는데 0점 맞는 아이" 인물 둘째 묶음: 탑 주인, 임금님, 기계 속 아이 넷, 시험장 아이 둘, 구경꾼 둘. 완전 오리지널, 전부 자체 디자인·직접 모델링(상업용 OK).
지어낸 구름 위 시험 탑의 옷. 실제 영화·만화·게임의 인물, 의상, 교복, 상표, 문양을 따르지 않음.
몸·옷 칠하기·검사는 앞편 틀(pk/wl/fk/vt/yr_cast)을 쓰고 별 단추, 솜사탕 수염, 납작한 금관, 시험 탑 제복만 더함. 머리는 zt_hair_b.
표정은 새로 리빌딩한 세트만 (zt_extra_*):
    python make_faces_rb.py <engine_root> zt:extra
    python zt_cast_b.py <engine_root> [name ...]   /   python zt_cast_b.py --check [name ...]
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import yr_cast_b as YR  # noqa: E402
import zt_hair_b  # noqa: E402

VT, FK, WL, KW, SV, PK, DR, MU, CV, GP = YR.VT, YR.FK, YR.WL, YR.KW, YR.SV, YR.PK, YR.DR, YR.MU, YR.CV, YR.GP
Q, prism, loft, smooth, soft_box = PK.Q, PK.prism, PK.loft, PK.smooth, FK.soft_box
ring, hoop, top, bow = VT.ring, VT.hoop, VT.top, VT.bow
ARMS, LEGS = PK.ARMS, PK.LEGS
DR.dr_hair = MU.mu_hair = GP.gp_hair = PK.pk_hair = WL.wl_hair_b = zt_hair_b

GOLD, CREAM, CREAM_D, SKY, SKY_D, NAVY, NAVY_D = "#E9B949", "#FBEFD6", "#E6D2A8", "#86C1EA", "#5A9ACB", "#2E3E73", "#212D57"      # 제복 색은 zt_cast.py (주인공 묶음) 와 같게


# ------------------------------------------------------------------ 부품
def star(x, y, z, r=0.15, col=GOLD):
    """끝이 둥근 다섯 갈래 별 단추 (도톰)."""
    def make():
        arms = []
        for i in range(5):
            a = math.pi / 2 + 2 * math.pi * i / 5
            P = [(x + t * r * math.cos(a), y + t * r * math.sin(a), z) for t in (0.0, 0.35, 0.7, 0.92)]
            arms.append(loft(P, [r * 0.5, r * 0.43, r * 0.3, r * 0.2], 14))
        return DR.join(DR.ball((x, y, z), (r * 0.56, r * 0.56, r * 0.42), 24, 14), *arms)
    return ("Torso", make, col, "grass")


def stars(x, ys, z, r=0.15):
    return [star(x, y, z, r) for y in ys]


# ------------------------------------------------------------------ 탑 주인
def master():
    C, CD, W_, S = "#1F6B70", "#154E53", "#F7F2E4", "#3B3F4C"
    ex = FK.shell(C) + FK.long_sleeves(C, GOLD, -0.36, 1.18, 0.16) + FK.gloves(W_, "#E3DAC2") + DR.skirt_tail(C, GOLD, -0.52) + FK.boots("#2E3038", "#20222A", -0.78)
    ms = MU.flaps(W_, z=-0.72, x0=0.05) + [ring(CD, 0.14, 0.92, 1.07, 0.72, 0.6)]
    ms += [("Torso", (lambda s=s: prism([(s * x, y) for x, y in ((0.34, 1.0), (0.78, 1.0), (0.74, 0.5), (0.46, 0.1))], -0.8, -0.58)), CD, "grass") for s in (-1, 1)]
    ms += [m for s in (-1, 1) for m in stars(0.62 * s, (-0.12, -0.5), -0.68, 0.16)] + bow(CD, GOLD, 0.66, -0.88, 0.3)
    ms += [("Torso", (lambda s=s: soft_box((s * 0.98, 1.05, 0.0), (0.22, 0.08, 0.44), 0.5, nu=36, nv=20)), GOLD, "grass") for s in (-1, 1)]
    return Q("#F0CBAA", ("zt_sweep", "#AEB6C4"), 4211, 1.22, ex, ms, ((-0.6, C), (-2, "#26282F")), 0.55, kind="cardi", main=C, inner=W_, waist=S, arm=C, sleeve=-0.5)


# ------------------------------------------------------------------ 임금님
def cotton():
    """솜사탕 같은 수염: 둥근 솜뭉치가 턱과 볼을 감싸고 가슴 위로 부풂 (입은 비움)."""
    out = []
    for row, (n, w, y0, r, o) in enumerate(((11, 82, -0.42, 0.135, 0.02), (9, 62, -0.55, 0.165, 0.07), (6, 42, -0.7, 0.17, 0.08), (3, 20, -0.83, 0.15, 0.06))):
        for k in range(n):
            u = -1 + 2 * k / (n - 1)
            a = math.radians(w * u)
            y = y0 + (0.34 if row == 0 else 0.16 if row == 1 else 0.07) * u * u
            q = r * (1 + 0.1 * math.sin(2.3 * k + row))
            out.append(DR.ball(((0.6 + o) * math.sin(a), y, -(0.6 + o) * math.cos(a)), (q, q * 0.95, q), 26, 18))
    return DR.join(*out)


def puff_stache():
    out = []
    for s in (-1, 1):
        for a, y, r in ((0.11, -0.105, 0.07), (0.28, -0.115, 0.075), (0.45, -0.15, 0.062)):
            out.append(DR.ball((s * 0.64 * math.sin(a), y, -0.64 * math.cos(a)), (r * 1.15, r * 0.8, r * 0.8), 24, 16))
    return DR.join(*out)


def flat_crown():
    """작고 납작한 금관: 두꺼운 고리 위에 둥근 봉우리 여섯."""
    y = 0.74
    base = SV.revolve([(0.3, y), (0.43, y), (0.45, y + 0.04), (0.45, y + 0.15), (0.42, y + 0.19), (0.3, y + 0.19), (0.3, y)], 72)
    return DR.join(base, *[DR.ball((0.38 * math.sin(a), y + 0.22, -0.38 * math.cos(a)), (0.1, 0.11, 0.1), 24, 16) for a in np.linspace(0, 2 * math.pi, 6, endpoint=False)])


def king():
    B, BD, A, AD, F_ = "#F7E3B4", "#E0C27E", "#F5AE84", "#DE8A5E", "#FFF8EA"
    ex = [(a, [(0, 0.27, 0, 1.2, 1.56, 1.2)], B) for a in ARMS] + DR.cuffs(ARMS, -0.48, 0.24, F_, 1.34) + DR.skirt_tail(B, F_, -0.6)
    ex += [(a, [(0, 0.72, 0, 1.36, 0.78, 1.36)], A) for a in ARMS] + [(a, [(0, 0.3, 0, 1.48, 0.18, 1.48)], F_) for a in ARMS]                     # 어깨를 덮는 망토
    ms = [("Torso", lambda: WL.chest(1.12, 0.78), B, "grass"), YR.paunch(B, 1.02, 0.86, 0.58, -0.2, -0.42), hoop(-0.84, 0.11, 1.18, 0.86, AD)]
    ms += [("Torso", lambda: soft_box((0, -0.12, 0.86), (1.12, 1.12, 0.13), 0.35, nu=60, nv=40), A, "grass"), ("Torso", lambda: soft_box((0, -1.2, 0.87), (1.18, 0.13, 0.19), 0.5, nu=60, nv=24), F_, "grass")]
    ms += [("Torso", DR.fur_collar, F_, "plain"), ("Head", cotton, "#FFFDF6", "grass"), ("Head", puff_stache, "#FFFDF6", "grass"), ("Head", flat_crown, GOLD, "grass")]
    ms += [("Head", (lambda: DR.join(*[DR.ball((0.46 * math.sin(a), 0.835, -0.46 * math.cos(a)), (0.055, 0.055, 0.055), 18, 12) for a in np.linspace(0, 2 * math.pi, 6, endpoint=False) + math.pi / 6])), "#E4574B", "grass")]
    return Q("#F6CDB0", ("yr_curl_all", "#F6F3EC"), 4221, 0.9, ex, ms, ((-0.62, B), (-2, "#A4573C")), 0.3, kind="hoodie", main=B, trim=B, inner=B, arm=B, sleeve=-0.55)


# ------------------------------------------------------------------ 기계 속 아이 넷 (시험 탑 제복)
def uniform(skin, hair, seed, h, girl, meshes=(), light=0.5, sock="#F6F1E6"):
    """크림색 웃옷 + 하늘색 목깃 + 별 단추 하나. 남자는 남색 반바지, 여자는 남색 치마."""
    ex = [top(CREAM)] + FK.long_sleeves(CREAM, SKY, -0.44, 1.2, 0.22) + [("Torso", [(0, -0.9, 0, 2.26, 0.22, 1.34)], SKY)]
    ex += DR.skirt_tail(NAVY, NAVY_D, 0.02) if girl else [(l, [(sx * 0.05, 0.5, 0, 1.06, 0.92, 1.14)], NAVY) for l, sx in zip(LEGS, (-1, 1))]
    ex += [(l, [(sx * 0.05, -0.86, 0, 1.06, 0.3, 1.14)], "#7A4B33") for l, sx in zip(LEGS, (-1, 1))]
    ms = [ring(SKY, 0.15, 0.98, 1.07)] + [("Torso", (lambda s=s: prism([(s * x, y) for x, y in ((0.03, 0.98), (0.7, 0.98), (0.72, 0.62), (0.36, 0.44))], -0.8, -0.58)), SKY, "grass") for s in (-1, 1)]
    ms += [star(0, 0.12, -0.68, 0.2)] + list(meshes)
    return Q(skin, hair, seed, h, ex, ms, ((0.04, NAVY), (-0.42, "skin"), (-0.72, sock), (-2, "#5B3525")), light, kind="hoodie", main=CREAM, trim=CREAM, inner=CREAM, arm=CREAM, sleeve=-0.58)


def kids():
    return {"zt_k1": uniform("#F3C39A", ("zt_tuft", "#EF8A35"), 4231, 0.8, False),
            "zt_k2": uniform("#F9D8BC", ("amber_bob", "#7E62C4"), 4232, 0.74, True, [("Head", lambda: hairpin(), "#F6D35B", "grass")]),
            "zt_k3": uniform("#C98F63", ("vt_soft0", "#3A2C2E"), 4233, 0.9, False, [("Head", FK.specs, "#E05A47", "grass")]),
            "zt_k4": uniform("#EDBB93", ("wl_gather", "#4FA874"), 4234, 0.86, True, WL.braid_parts("#4FA874", 4234, -1.45, 0.05, 1.0, "#F6D35B")),
            # 시험장에 남아 있는 두 아이 (기계 속 아이들과 다른 사람)
            "zt_k5": uniform("#F1C7A0", ("bowl_sprout", "#7A4B2E"), 4235, 0.85, False),
            "zt_k6": uniform("#F8D9BF", ("low_twins", "#F2CF6B"), 4236, 0.87, True)}


def hairpin():
    """앞머리 옆의 도톰한 별 머리핀."""
    a, y = math.radians(38), 0.42
    c = np.array([0.76 * math.sin(a), y, -0.76 * math.cos(a)])
    ux, uy = np.array([math.cos(a), 0, math.sin(a)]), np.array([0, 1.0, 0])
    parts = [DR.ball(c, 0.07, 20, 14)]
    for i in range(5):
        t = math.pi / 2 + 2 * math.pi * i / 5
        d = ux * math.cos(t) + uy * math.sin(t)
        parts.append(loft([tuple(c + d * k * 0.13) for k in (0.0, 0.5, 0.9)], [0.06, 0.05, 0.03], 12))
    return DR.join(*parts)


# ------------------------------------------------------------------ 구경 온 어른 둘
def v1():
    """자두색 조끼에 겨자색 셔츠, 파란 띠를 두른 챙 넓은 여름 모자를 쓴 아저씨."""
    P_, PD, Y, YD = "#8B4B7E", "#6B3661", "#F0C557", "#CFA136"
    ex = FK.long_sleeves(Y, YD, -0.1, 1.2, 0.26) + FK.boots("#6B4A35", "#4C3324", -0.6)
    ms = [("Torso", lambda: WL.chest(1.13, 0.76), P_, "grass"), ring(Y, 0.17, 0.99, 1.08), ("Torso", lambda: prism([(-0.09, 0.8), (0.09, 0.8), (0.09, -0.8), (-0.09, -0.8)], -0.86, -0.6), PD, "grass")]
    ms += [("Torso", (lambda s=s: soft_box((s * 0.6, -0.42, -0.78), (0.28, 0.2, 0.08), 0.5, nu=36, nv=24)), PD, "grass") for s in (-1, 1)] + [("Head", FK.stache, "#5A3A2A", "grass")]
    return dict(Q("#DDA278", ("sv_crop", "#5A3A2A"), 4241, 1.06, ex, ms, ((-0.6, "#6C7186"), (-2, "#4C3324")), 0.45, kind="hoodie", main=P_, trim=P_, inner=P_, arm="#DDA278", sleeve=-0.1), pkhat=("wide", "#E3BE78", "#5B7FA8"))


def v2():
    """둥글게 묶은 밤색 머리 아주머니: 연두 원피스, 산호색 숄."""
    P_, PD, S, SD = "#F08A74", "#D26A56", "#8DBB5C", "#6C9A40"
    ex, ms = WL.shawl(P_, PD)
    ex = ex + DR.skirt_tail(S, SD, -0.6) + DR.cuffs(ARMS, -0.56, 0.22, SD, 1.16) + [("Torso", [(0, -0.88, 0, 2.12, 0.2, 1.12)], SD)]
    return Q("#F5CFB2", ("soft_bun", "#7A3E2C"), 4242, 0.95, ex, ms, ((-0.64, S), (-2, "#6B4430")), 0.4, kind="hoodie", main=S, trim=S, inner=S, arm=S, sleeve=-0.66)


ZT_CAST_B = dict({"zt_tj": master(), "zt_kg": king()}, **kids(), zt_v1=v1(), zt_v2=v2())
PK.PK_CAST.update(ZT_CAST_B)
BARE = {"zt_sweep": "zt_sweep0"}            # 턱수염은 턱과 함께 가슴 위로 내려오므로 검사에서 뺌


def check(name):
    s = ZT_CAST_B[name]
    st, col = s["ng_hair"]
    return list(DR.check_gaps(s)) + list(DR.mesh_check(name, s)) + list(DR.side_check(s)) + list(PK.hair_dig(dict(s, ng_hair=(BARE.get(st, st), col))))


if __name__ == "__main__":
    eng = sys.argv[1]
    names = sys.argv[2:] or list(ZT_CAST_B)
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
