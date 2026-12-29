# -*- coding: utf-8 -*-
"""41편 "범인이 탐정을 고용했다" 인물 둘째 묶음: 두루(지금, 십오 년 전), 시장(모자 쓴 판, 벗은 판), 빵집 아주머니, 마을 사람 넷. 완전 오리지널, 전부 자체 디자인·직접 모델링(상업용 OK).
지어낸 눈 마을의 옷. 실제 영화·만화·게임의 인물, 의상, 상표, 문양을 따르지 않음.
몸·옷 칠하기·검사는 앞편 틀(pk/wl/fk/vt_cast)을 쓰고 처진 눈썹, 풍성한 콧수염, 빳빳한 콧수염, 아주 높은 모자만 더함. 머리는 yr_hair_b.
표정은 새로 리빌딩한 세트만 (yr_extra_*):
    python make_faces_rb.py <engine_root> yr:extra
    python yr_cast_b.py <engine_root> [name ...]   /   python yr_cast_b.py --check [name ...]
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import vt_cast_b as VT  # noqa: E402
import yr_hair_b  # noqa: E402

FK, WL, KW, SV, PK, DR, MU, CV, GP = VT.FK, VT.WL, VT.KW, VT.SV, VT.PK, VT.DR, VT.MU, VT.CV, VT.GP
Q, prism, loft, smooth, soft_box = PK.Q, PK.prism, PK.loft, PK.smooth, FK.soft_box
ring, hoop, top, bow = VT.ring, VT.hoop, VT.top, VT.bow
ARMS, LEGS = PK.ARMS, PK.LEGS
DR.dr_hair = MU.mu_hair = GP.gp_hair = PK.pk_hair = WL.wl_hair_b = yr_hair_b

GOLD, MOSS, MOSS_D, CREAM = "#E8B53A", "#6E7F56", "#53623F", "#F6EED8"


# ------------------------------------------------------------------ 부품
def on_face(s, a, y, o):
    return (s * (0.6 + o) * math.sin(a), y, -(0.6 + o) * math.cos(a))


def sad_brows(col):
    """바깥 끝이 처진 순한 눈썹."""
    def one(s):
        P = [on_face(s, 0.15 + 0.5 * t, 0.315 - 0.02 * t - 0.055 * t * t, 0.02) for t in np.linspace(0, 1, 10)]
        return loft(P, [0.052, 0.062, 0.065, 0.065, 0.063, 0.06, 0.055, 0.048, 0.04, 0.028], 14)
    return [("Head", (lambda s=s: one(s)), col, "grass") for s in (-1, 1)]


def bushy():
    """코밑에서 양옆으로 풍성하게 흘러내린 콧수염: 굵은 결 세 겹 (입 위에만)."""
    out = []
    for s in (-1, 1):
        for dy, o, k in ((0.0, 0.05, 1.0), (0.045, 0.075, 1.0), (0.07, 0.045, 0.82)):
            P = [on_face(s, a * k, y + dy, o) for a, y in ((0.02, -0.12), (0.17, -0.112), (0.34, -0.13), (0.5, -0.175), (0.62, -0.235))]
            out.append(loft(smooth(P, 26), list(np.interp(np.linspace(0, 1, 26), [0, 0.3, 0.7, 1], [0.044, 0.056, 0.05, 0.024])), 16))
    return DR.join(*out)


def stiff():
    """양옆으로 빳빳하게 뻗은 콧수염: 얼굴 밖으로 곧게 나가 끝만 살짝 들림."""
    out = []
    for s in (-1, 1):
        P = [on_face(s, 0.02, -0.105, 0.05), on_face(s, 0.22, -0.112, 0.07), on_face(s, 0.5, -0.115, 0.1), (s * 0.52, -0.1, -0.56), (s * 0.72, -0.05, -0.55)]
        out.append(loft(smooth(P, 30), list(np.interp(np.linspace(0, 1, 30), [0, 0.3, 0.65, 1], [0.05, 0.064, 0.05, 0.016])), 16))
    return DR.join(*out)


def paunch(col, rx=0.98, ry=0.84, rz=0.52, cy=-0.2, cz=-0.42):
    """둥근 배."""
    return ("Torso", lambda: DR.ball((0, cy, cz), (rx, ry, rz), 56, 36), col, "grass")


def front_buttons(col, ys, bz, x=0.0, r=0.1):
    return [("Torso", (lambda y=y: DR.ball((x, y, bz(x, y)), (r, r, 0.07), 24, 14)), col, "grass") for y in ys]


HAT_RIM = (0.42, 0.38, 0.34)
HAT_TOP = 2.16


def tall_hat(off, col, band, dark):
    """아주 높은 원통 모자 (챙 위로 1.7). 위로 갈수록 조금 넓고 윗모서리가 둥긂."""
    rim = CV.rim_line(*HAT_RIM)
    br, _ = PK._brim(rim, off, lambda a: 0.3, lambda a: 0.03 + 0.09 * math.sin(a) ** 2, lambda a: 0.2, th=0.09)
    r = 0.6 + off
    body = SV.revolve([(0.0, 0.4), (r, 0.4), (r + 0.01, 0.7), (r + 0.05, 1.3), (r + 0.1, 1.95), (r + 0.09, 2.07), (r + 0.02, 2.14), (r - 0.08, HAT_TOP), (0.0, HAT_TOP)], 80)
    bnd = SV.revolve([(r - 0.12, 0.56), (r + 0.075, 0.56), (r + 0.095, 0.62), (r + 0.1, 0.8), (r + 0.08, 0.86), (r - 0.12, 0.86)], 80)
    return [(body, col), (br, dark), (bnd, band)]


PK.HAT_FN["yrtall"] = (HAT_RIM, tall_hat)


# ------------------------------------------------------------------ 두루
def duru(young=False):
    M, D = ("#8A7458", "#6B5842") if young else (MOSS, MOSS_D)
    HAIR, GREY = ("#4B3023", None) if young else ("#7B5E47", "#B5A797")
    bz = WL.belly_z(1.0, 0.86, 0.54, -0.2, -0.42, 0.04, -0.76)
    ex = [(a, [(0, 0.27, 0, 1.24, 1.6, 1.24)], M) for a in ARMS]
    ms = [("Torso", lambda: WL.chest(1.14, 0.8), M, "grass"), paunch(M, 1.0, 0.86, 0.54), hoop(-0.94, 0.12, 1.19, 0.86, D)] + sad_brows("#3B261B" if young else "#6A4F3B")
    ms += [("Head", bushy, "#4B3023" if young else "#A08C78", "grass")]
    if young:                                                    # 낡은 외투: 소매 단, 기운 자국, 두꺼운 목도리
        ex += DR.cuffs(ARMS, -0.5, 0.26, D, 1.4) + KW.patches((ARMS[0], 0.0, 0.12, 0.5, 0.46, "#A4684A"), (ARMS[1], 0.0, 0.5, 0.46, 0.42, "#5F7480")) + FK.boots("#5A4030", "#3F2C20", -0.5)
        ms += [ring("#A9553F", 0.2, 0.98, 1.08, 0.7, 0.6)] + front_buttons("#4F3E2E", (0.42, 0.02, -0.4), bz)
    else:
        ex += FK.gloves(CREAM, "#E4D8BA") + FK.boots("#5B4333", "#3E2C21", -0.36)
        ms += [ring(D, 0.17, 0.98, 1.08, 0.68, 0.57)] + front_buttons(GOLD, (0.5, 0.14, -0.22, -0.58), bz)
        ms += [("Head", lambda: yr_hair_b.hair("yr_curl_g", 4111), GREY, "hair")]
        ms += [("Torso", lambda: soft_box((0.62, 0.42, -0.79), (0.23, 0.2, 0.07), 0.5, nu=36, nv=24), D, "grass")]
    return Q("#EDBE98", ("yr_curl_all" if young else "yr_curl", HAIR), 4111, 1.16, ex, ms, ((-0.4, "#5A5346" if young else "#4C5740"), (-2, "#33241C")), 0.4, kind="hoodie", main=M, trim=M, inner=M, arm=M, sleeve=-0.5)


# ------------------------------------------------------------------ 시장
def mayor(hat=True):
    P_, PD, W_, HAIR = "#8C3A78", "#6B2A5B", "#FBF2DC", "#A5A9B4"
    bz = WL.belly_z(0.96, 0.82, 0.54, -0.22, -0.42, 0.04, -0.7)
    ex = [top(P_)] + FK.long_sleeves(P_, PD, -0.46, 1.2, 0.3) + DR.skirt_tail(P_, PD, 0.1) + FK.boots("#3A2C36", "#2A1F28", -0.7)
    ms = [paunch(P_, 0.96, 0.82, 0.54), hoop(-0.88, 0.1, 1.16, 0.74, GOLD), ring(PD, 0.17, 0.98, 1.08, 0.68, 0.57)] + bow(W_, "#E4D3A8", 0.78, -0.82, 0.36)
    ms += [m for s in (-1, 1) for m in front_buttons(GOLD, (0.34, -0.04, -0.42), bz, 0.3 * s, 0.1)]
    ms += [("Torso", (lambda s=s: soft_box((s * 0.98, 1.05, 0.0), (0.2, 0.09, 0.42), 0.5, nu=36, nv=20)), GOLD, "grass") for s in (-1, 1)]
    ms += [("Head", stiff, HAIR, "grass")]
    s = Q("#F0C3A0", ("yr_side", HAIR), 4121, 1.02, ex, ms, ((-0.7, "#4B4152"), (-2, "#2A1F28")), 0.45, kind="hoodie", main=P_, trim=P_, inner=P_, arm=P_, sleeve=-0.6)
    return dict(s, pkhat=("yrtall", "#6B2A5B", GOLD, "#57214A")) if hat else s


# ------------------------------------------------------------------ 빵집 아주머니
def bakery():
    D, DD, A, AD, S, SD = "#4F8FA0", "#3B7282", "#FFF3DA", "#DDC496", "#F2A27C", "#D9835C"
    ex = [top(D)] + FK.long_sleeves(D, A, 0.0, 1.2, 0.26) + DR.skirt_tail(D, DD, -0.56)
    ex += [(l, [(-sx * 0.07, 0.38, -0.6, 0.86, 1.2, 0.18)], A) for l, sx in zip(LEGS, (-1, 1))]
    wide = lambda y: 0.56 + 0.32 * float(np.clip((-0.02 - y) / 0.16, 0, 1))
    ms = [ring(A, 0.14, 0.98, 1.07), ("Torso", lambda: WL.sheet(wide, -1.12, 0.5, lambda x, y: -0.75), A, "grass"), hoop(-0.2, 0.1, 1.15, 0.81, S),
          ("Torso", lambda: WL.sheet(WL.round_corner(0.34, -0.92, 0.12), -0.92, -0.5, lambda x, y: -0.9), AD, "grass")] + WL.straps(AD, 0.44, -0.72)
    return dict(Q("#F4C6A4", ("soft_bun", "#96432B"), 4131, 0.94, ex, ms, ((-0.6, D), (-2, "#6B4430")), 0.5, kind="hoodie", main=D, trim=D, inner=D, arm="#F4C6A4", sleeve=0.0), pkhat=("band", S, SD))


# ------------------------------------------------------------------ 마을 사람 넷
def v1():
    """귀 덮는 털모자를 쓴 키 큰 청년: 겨자색 누빈 조끼, 파란 웃옷."""
    Y, YD, B, BD = "#E0A93C", "#B9852A", "#4A74B4", "#365A92"
    ex = FK.long_sleeves(B, BD, -0.46, 1.2, 0.26) + FK.boots("#6A4A36", "#4B3325", -0.5)
    ms = [("Torso", FK.quilt, Y, "grass"), ("Torso", lambda: prism([(-0.1, 0.86), (0.1, 0.86), (0.1, -0.96), (-0.1, -0.96)], -0.82, -0.5), YD, "grass"), ring(BD, 0.17, 0.99, 1.08)]
    return dict(Q("#E2AE86", ("sv_crop", "#3A2C2A"), 4141, 1.1, ex, ms, ((-0.5, "#55596A"), (-2, "#3B2A20")), 0.5, kind="hoodie", main=B, trim=B, inner=B, arm=B, sleeve=-0.55), pkhat=("flap", B, BD, "#EFE2C6"))


def v2():
    """까만 단발 아가씨: 귤빛 외투, 도톰한 크림색 털깃, 자두색 허리띠."""
    R, RD, W_ = "#E4853C", "#6E3F6B", "#F3E3C4"
    ex = [top(R)] + FK.long_sleeves(R, W_, -0.46, 1.2, 0.26) + DR.skirt_tail(R, W_, -0.3) + FK.boots("#7A4E38", "#583626", -0.72)
    ms = [("Torso", DR.fur_collar, W_, "plain"), hoop(-0.5, 0.1, 1.16, 0.72, RD)] + VT.FK.buttons(GOLD, 0.0, (0.3, -0.1), -0.63, 0.12)
    return Q("#F6D0B4", ("amber_bob", "#35303F"), 4142, 0.9, ex, ms, ((-0.4, R), (-2, "#583626")), 0.45, kind="hoodie", main=R, trim=R, inner=R, arm=R, sleeve=-0.6)


def v3():
    """흰 수염 할아버지: 솔빛 외투, 밤색 납작모자."""
    G, GD, C, CD = "#3F7D6B", "#2D6052", "#9A5E3C", "#774529"
    ex = [top(G)] + FK.long_sleeves(G, GD, -0.46, 1.2, 0.26) + DR.skirt_tail(G, GD, 0.1) + FK.boots("#5B4434", "#412F24", -0.6)
    ms = [hoop(-0.72, 0.11, 1.16, 0.72, CD)] + VT.FK.buttons("#F0DDAE", 0.0, (0.05, -0.32), -0.63, 0.12)
    return dict(Q("#E9BC97", ("jj_beard", "#E3E4EA"), 4143, 0.97, ex, ms, ((-0.6, "#5E5A60"), (-2, "#412F24")), 0.3, kind="hoodie", main=G, trim=G, inner=G, arm=G, sleeve=-0.6), pkhat=("flat", C, CD, "#5F3620"))


def v4():
    """꿀빛 땋은 머리 아주머니: 분홍 숄, 자주빛 긴 치마."""
    P_, PD, S, SD = "#E78FA6", "#C76A84", "#6C5AA8", "#524387"
    ex, ms = WL.shawl(P_, PD)
    ex = ex + DR.skirt_tail(S, SD, -0.66) + DR.cuffs(ARMS, -0.56, 0.22, "#E4D6BC", 1.16) + [("Torso", [(0, -0.88, 0, 2.12, 0.2, 1.12)], SD)]
    return Q("#EBB992", ("wl_gather", "#D9A24E"), 4144, 1.0, ex, ms + WL.braid_parts("#D9A24E", 4144, -1.5, 0.05, 1.1, S), ((-0.7, S), (-2, "#5A3E2E")), 0.3, kind="hoodie", main="#F6EAD2", trim="#F6EAD2", inner="#F6EAD2", arm="#F6EAD2", sleeve=-0.66)


YR_CAST_B = {"yr_dr": duru(), "yr_dr0": duru(True), "yr_mj": mayor(), "yr_mj2": mayor(False), "yr_vl": bakery(), "yr_v1": v1(), "yr_v2": v2(), "yr_v3": v3(), "yr_v4": v4()}
PK.PK_CAST.update(YR_CAST_B)
BARE = {"jj_beard": "jj_beard0"}            # 턱수염은 턱과 함께 가슴 위로 내려오므로 검사에서 뺌


def check(name):
    s = YR_CAST_B[name]
    st, col = s["ng_hair"]
    return list(DR.check_gaps(s)) + list(DR.mesh_check(name, s)) + list(DR.side_check(s)) + list(PK.hair_dig(dict(s, ng_hair=(BARE.get(st, st), col))))


if __name__ == "__main__":
    eng = sys.argv[1]
    names = sys.argv[2:] or list(YR_CAST_B)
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
