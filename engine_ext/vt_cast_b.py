# -*- coding: utf-8 -*-
"""40편 "도둑 100명이 갇힌 금고" 인물 둘째 묶음: 덩치, 쌍둥이, 콧수염, 친구, 그 밖의 도둑 넷. 완전 오리지널, 전부 자체 디자인·직접 모델링(상업용 OK).
지어낸 동화풍 도시의 옷. 실제 영화·만화·게임의 도둑 의상, 상표, 문양을 따르지 않음 (눈가리개 없음, 무늬는 굵은 줄뿐).
몸·옷 칠하기·검사는 앞편 틀(pk/wl/fk_cast)을 쓰고 줄무늬 옷, 멜빵, 중절모, 말린 콧수염, 뜨개 카디건만 더함. 머리는 vt_hair_b.
표정은 새로 리빌딩한 세트만 (vt_extra_*):
    python make_faces_rb.py <engine_root> vt:bg,kg,extra
    python vt_cast_b.py <engine_root> [name ...]   /   python vt_cast_b.py --check [name ...]
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fk_cast_b as FK  # noqa: E402
import vt_hair_b  # noqa: E402

WL, KW, SV, PK, DR, MU, CV, GP = FK.WL, FK.KW, FK.SV, FK.PK, FK.DR, FK.MU, FK.CV, FK.GP
Q, prism, loft, smooth, soft_box = PK.Q, PK.prism, PK.loft, PK.smooth, FK.soft_box
ARMS, LEGS = PK.ARMS, PK.LEGS
DR.dr_hair = MU.mu_hair = GP.gp_hair = PK.pk_hair = WL.wl_hair_b = vt_hair_b


# ------------------------------------------------------------------ 부품
def ring(col, r=0.13, y0=0.98, y1=1.07, rx=0.64, rz=0.53):
    return ("Torso", lambda: DR.ring_tube(DR._neck_path(rx, rz, y0, y1), lambda a, b: (r, r)), col, "plain")


def hoop(y, h, rx, rz, col):
    """몸통을 도는 도톰한 띠."""
    return ("Torso", lambda: KW._barrel([(y - h, rx - 0.14, rz - 0.14), (y - h, rx, rz), (y + h, rx, rz), (y + h, rx - 0.14, rz - 0.14)]), col, "grass")


def suspenders(col, metal, x=0.5, z=-0.85, y0=-0.86):
    """멜빵: 허리에서 어깨를 넘어 등으로 (앞에 놋쇠 단추)."""
    P = [(x, y0, z), (x, 0.0, z - 0.02), (x, 0.8, z + 0.04), (x + 0.01, 1.06, -0.56), (x + 0.01, 1.17, -0.1), (x, 1.12, 0.45), (x - 0.02, 0.8, 0.82), (x - 0.12, 0.0, 0.88), (x - 0.2, y0, 0.88)]
    ms = [("Torso", lambda: DR.join(*[loft(smooth([(s * a, b, c) for a, b, c in P], 72), [0.085] * 72, 16) for s in (-1, 1)]), col, "grass")]
    return ms + [("Torso", (lambda s=s: DR.ball((s * x, y0 + 0.16, z - 0.09), (0.11, 0.11, 0.06), 24, 14)), metal, "grass") for s in (-1, 1)]


def bow(col, dark, y=0.86, z=-0.76, w=0.3):
    """나비넥타이."""
    return [("Torso", lambda: DR.join(*[DR.ball((s * w * 0.62, y, z), (w * 0.56, w * 0.48, 0.09), 28, 16) for s in (-1, 1)]), col, "grass"), ("Torso", lambda: DR.ball((0, y, z - 0.04), (0.09, 0.11, 0.09), 22, 14), dark, "grass")]


def brows(col, y=0.27, w=0.33, h=0.13):
    return [("Head", (lambda s=s: GP.brow(s, y, w, h)), col, "grass") for s in (-1, 1)]


def big_stache():
    """양 끝이 동그랗게 말려 올라간 커다란 콧수염 (입 위에만)."""
    out = []
    at = lambda s, a, y, o: (s * (0.6 + o) * math.sin(a), y, -(0.6 + o) * math.cos(a))
    C, r = (0.86, -0.045), 0.105                                 # 말린 고리의 가운데 (방위, 높이)와 반지름
    curl = [(C[0] + r / 0.66 * math.cos(t), C[1] + r * math.sin(t)) for t in np.linspace(-1.75, 3.5, 12)]
    for s in (-1, 1):
        P = [(0.02, -0.098), (0.16, -0.106), (0.34, -0.135), (0.56, -0.165)] + [(a, y) for a, y in curl]
        n = 64
        rad = np.interp(np.linspace(0, 1, n), [0, 0.18, 0.4, 0.7, 1], [0.045, 0.062, 0.062, 0.045, 0.03])
        out.append(loft(smooth([at(s, a, y, 0.06) for a, y in P], n), list(rad), 16))
    return DR.join(*out)


def fedora(off, col, band):
    """낮은 중절모: 둥근 몸통 + 도톰한 띠 + 옆이 살짝 들린 챙."""
    rim = CV.rim_line(*vt_hair_b.HAT_RIM)
    s = lambda a: math.sin(a) ** 2
    br, _ = PK._brim(rim, off, lambda a: 0.3 + 0.03 * s(a), lambda a: 0.04 + 0.1 * s(a), lambda a: 0.2, th=0.08)
    b = CV.ring_band(lambda a: rim(a) + 0.13, off + 0.05, h=0.17)
    CV._fix_winding_outward(b)
    return [(PK._crown(rim, off, 0.2, 0.09), col), (br, col), (PK._norm(b.mesh()), band)]


PK.HAT_FN["vtfed"] = (vt_hair_b.HAT_RIM, fedora)


def top(col):
    """어깨까지 덮는 웃옷 몸통."""
    return ("Torso", [(0, 0.02, 0, 2.16, 2.08, 1.24)], col)


# ------------------------------------------------------------------ 덩치
def big():
    """소매 줄은 팔을 한 바퀴 돌고, 팔을 앞으로 들면 뒤에서 보이는 어깨 윗면에도 줄 셋을 얹음 (차렷 자세의 앞모습은 그대로)."""
    M, B, S, HAIR = "#E2AC34", "#7A4A2C", "#3B4668", "#F0803A"
    ex = [(a, [(0, 0.27, 0, 1.3, 1.6, 1.3)], M) for a in ARMS] + [(a, [(0, y, 0, 1.42, 0.27, 1.42)], B) for a in ARMS for y in (0.66, 0.12, -0.42)]
    ex += [(a, [(0, 1.05, z, 1.27, 0.13, 0.22)], B) for a in ARMS for z in (-0.42, 0.0, 0.42)] + FK.boots("#54392B", "#3C281E", -0.56)
    ms = [("Torso", lambda: WL.chest(1.12, 0.78), M, "grass")] + [hoop(y, 0.135, 1.18, 0.84 - 0.03 * (y > 0.5), B) for y in (0.66, 0.12, -0.42)]
    ms += [hoop(-0.92, 0.12, 1.17, 0.83, S)] + suspenders(S, "#F0C65A", 0.52, -0.9) + [ring(B, 0.15)] + brows("#B4521C")
    return Q("#E9B286", ("vt_crop", HAIR), 4011, 1.28, ex, ms, ((-0.56, S), (-2, "#33241C")), 0.5, kind="hoodie", main=M, trim=M, inner=M, arm=M, sleeve=-0.5)


# ------------------------------------------------------------------ 쌍둥이
def twin(style, C, CD, K, KD):
    """같은 모양의 웃옷. K 는 짝의 색 (깃, 소매 끝, 단추, 신발)."""
    ex = [top(C), ("Torso", [(0, -0.92, 0, 2.28, 0.3, 1.36)], K)] + FK.long_sleeves(C, K, -0.46, 1.2, 0.26) + FK.boots(K, KD, -0.68)
    ms = [ring(K, 0.17, 0.99, 1.08)] + FK.buttons(KD, 0.0, (0.42, 0.0, -0.42), -0.63, 0.13)
    return Q("#F4CBA6", (style, "#8456B8"), 4021, 0.97, ex, ms, ((-0.68, "#4C4A72"), (-2, KD)), 0.45, kind="hoodie", main=C, trim=C, inner=C, arm=C, sleeve=-0.6)


# ------------------------------------------------------------------ 콧수염
def moustache():
    G, GD, W_, R, HAIR = "#8B929E", "#6A717E", "#F6F1E4", "#9C3044", "#2B2A33"
    ex = FK.shell(G) + FK.long_sleeves(G, GD, -0.54, 1.3, 0.2) + [("Torso", [(0, -0.86, 0, 2.04, 0.2, 1.1)], GD)] + DR.cuffs(LEGS, -0.72, 0.14, GD, 1.1)
    ms = MU.flaps(W_, z=-0.72, x0=0.05) + bow(R, "#7A2234", 0.84, -0.84) + [("Torso", (lambda y=y: SV.dot(0, y, -0.52, 0.08)), GD, "grass") for y in (0.2, -0.2)]
    ms += [("Head", big_stache, HAIR, "grass")]
    return dict(Q("#EFC29C", ("sv_crop+hat", HAIR), 4031, 1.10, ex, ms, ((-0.76, G), (-2, "#2E2A30")), 0.5, kind="cardi", main=G, inner=W_, waist=GD, arm=G, sleeve=-0.68), pkhat=("vtfed", "#5A606C", R))


# ------------------------------------------------------------------ 친구
def friend():
    B, BD, W_, A, AD, HAIR = "#B9553A", "#94402A", "#F4E6CC", "#FFF4DC", "#D9BF92", "#74452B"
    ex = FK.shell(B) + FK.long_sleeves(B, BD, -0.4, 1.28, 0.32) + [("Torso", [(0, -0.92, 0, 2.28, 0.3, 1.36)], BD)]
    ex += [(l, [(-sx * 0.07, 0.35, -0.6, 0.86, 1.26, 0.18)], A) for l, sx in zip(LEGS, (-1, 1))]                      # 다리를 따라 움직이는 치마 자락
    wide = lambda y: 0.6 + 0.32 * float(np.clip((-0.02 - y) / 0.16, 0, 1))                                              # 가슴판에서 허리 아래로 넓어지는 한 장
    ms = [ring(BD, 0.14, 0.9, 1.05, 0.72, 0.62), ("Torso", lambda: WL.sheet(wide, -1.12, 0.5, lambda x, y: -0.8), A, "grass"), hoop(-0.2, 0.1, 1.17, 0.86, "#F0DFB8"),
          ("Torso", lambda: WL.sheet(WL.round_corner(0.32, 0.0, 0.1), 0.0, 0.3, lambda x, y: -0.9), AD, "grass")] + WL.straps(AD, 0.48, -0.78)
    return Q("#F0C6A0", ("vt_soft", HAIR), 4041, 1.02, ex, ms, ((-0.72, "#5F6B84"), (-2, "#6A4630")), 0.35, kind="cardi", main=B, inner=W_, waist=BD, arm=B, sleeve=-0.56)


# ------------------------------------------------------------------ 그 밖의 도둑 넷
def e1():
    """높이 묶은 밀빛 머리 여자: 올리브빛 작업복, 노란 목수건."""
    R, RD, W_ = "#93A63C", "#71822A", "#FFD25E"
    c, d = vt_hair_b.JB.high_tie()

    def cord():
        o, v = c + d * 0.1, np.cross(d, [1.0, 0, 0])
        return DR.ring_tube(lambda a: o + (np.array([1.0, 0, 0]) * math.sin(a) + v * math.cos(a)) * 0.15, lambda a, b: (0.06, 0.075), 44, 14)
    ex = [top(R)] + FK.long_sleeves(R, RD, 0.02, 1.2, 0.24) + FK.boots("#7A4B30", "#573420", -0.58)
    ms = [ring(W_, 0.17, 0.99, 1.08), hoop(-0.72, 0.12, 1.16, 0.72, "#7A4B30"), ("Torso", lambda: soft_box((0, -0.72, -0.74), (0.17, 0.15, 0.08), 0.3), "#F0C65A", "grass")]
    ms += FK.buttons(RD, 0.0, (0.46, 0.0), -0.63, 0.11) + [("Head", cord, "#E8643C", "grass")]
    return Q("#D99F74", ("jj_high", "#EBC873"), 4051, 1.04, ex, ms, ((-0.58, R), (-2, "#573420")), 0.5, kind="hoodie", main=R, trim=R, inner=R, arm="#D99F74", sleeve=0.02)


def e2():
    """뒤로 넘긴 검은 머리 남자: 파란 긴 외투, 흰 목폴라."""
    C, CD, W_ = "#3D6FD0", "#2C52A4", "#F5F1EA"
    ex = FK.shell(C) + FK.long_sleeves(C, CD, -0.5, 1.3, 0.24) + DR.skirt_tail(C, CD, 0.1) + [("Torso", [(0, -0.86, 0, 2.02, 0.2, 1.1)], CD)]
    ms = [("Torso", FK.tall_collar(0.15, 0.99, 1.09, 0.64, 0.54), W_, "plain")] + FK.buttons("#F0C65A", -0.68, (0.5, 0.04, -0.42), -0.62, 0.1)
    return Q("#F2CBA8", ("quiff_back", "#2F2A35"), 4052, 1.08, ex, ms, ((-0.2, C), (-0.7, "#4A4650"), (-2, "#2A2427")), 0.5, kind="cardi", main=C, inner=W_, waist=W_, arm=C, sleeve=-0.66)


def e3():
    """분홍 단발 여자: 크림색 웃옷, 토마토색 치마."""
    W_, WD, G, GD = "#FFF0D2", "#E6CC98", "#E2553F", "#B93E2C"
    ex = [("Torso", [(0, 0.3, 0, 2.16, 1.52, 1.24)], W_)] + FK.long_sleeves(W_, G, -0.42, 1.22, 0.22) + [("Torso", [(0, -0.72, 0, 2.08, 0.7, 1.14)], G)] + DR.skirt_tail(G, GD, -0.4)
    ms = [ring(G, 0.15, 0.99, 1.07), hoop(-0.46, 0.1, 1.17, 0.73, GD)] + bow(G, GD, 0.7, -0.74, 0.34)
    return Q("#F7D4BA", ("amber_bob", "#F08FB0"), 4053, 0.92, ex, ms, ((-0.46, G), (-0.72, W_), (-2, "#7A4E34")), 0.4, kind="hoodie", main=W_, trim=W_, inner=W_, arm=W_, sleeve=-0.6)


def e4():
    """둥근 회색 수염 아저씨: 자두색 누빈 조끼, 옅은 노란 셔츠."""
    P_, PD, S, SD = "#8A3F78", "#6A2C5C", "#F3DE94", "#D2B860"
    ex = FK.long_sleeves(S, SD, 0.1, 1.2, 0.26) + FK.boots("#5B4434", "#412F24", -0.6)
    ms = [("Torso", FK.quilt, P_, "grass"), ("Torso", lambda: prism([(-0.1, 0.86), (0.1, 0.86), (0.1, -0.96), (-0.1, -0.96)], -0.82, -0.5), PD, "grass"), ring(PD, 0.15, 0.99, 1.07)]
    return Q("#D9A379", ("jj_beard", "#A7ADBA"), 4054, 0.98, ex, ms, ((-0.6, "#6B7284"), (-2, "#412F24")), 0.3, kind="hoodie", main=P_, trim=P_, inner=P_, arm="#D9A379", sleeve=0.1)


VT_CAST_B = {"vt_dc": big(), "vt_t1": twin("vt_twin_l", "#6FC0EC", "#4C9CCB", "#F48FB1", "#D2688E"), "vt_t2": twin("vt_twin_r", "#F48FB1", "#D2688E", "#6FC0EC", "#4C9CCB"),
             "vt_cs": moustache(), "vt_fr": friend(), "vt_e1": e1(), "vt_e2": e2(), "vt_e3": e3(), "vt_e4": e4()}
PK.PK_CAST.update(VT_CAST_B)
BARE = {"vt_soft": "vt_soft0", "jj_beard": "jj_beard0"}            # 턱수염은 턱과 함께 가슴 위로 내려오므로 검사에서 뺌


def check(name):
    s = VT_CAST_B[name]
    st, col = s["ng_hair"]
    return list(DR.check_gaps(s)) + list(DR.mesh_check(name, s)) + list(DR.side_check(s)) + list(PK.hair_dig(dict(s, ng_hair=(BARE.get(st, st), col))))


if __name__ == "__main__":
    eng = sys.argv[1]
    names = sys.argv[2:] or list(VT_CAST_B)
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
