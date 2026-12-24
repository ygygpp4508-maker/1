# -*- coding: utf-8 -*-
"""32편 "1분 뒤가 보이는 안경" 주요 인물. 완전 오리지널, 전부 자체 디자인·직접 모델링(상업용 OK).
실제 게임·만화·애니의 인물, 교복, 문양을 따르지 않음. 몸·옷 칠하기·검사는 pk_cast(28편)를 그대로 쓰고 교복, 운동화, 안경, 연필, 별 핀만 더함.
    python make_faces_rb.py <engine_root> mg:hero,girl,teach,kid,extra
    python mg_cast.py <engine_root> [name ...]   /   python mg_cast.py --check [name ...]
반 친구들은 mg_cast_b.py (머리 함수를 갈아 끼우므로 한 프로세스에서 함께 불러오지 말 것).
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pk_cast as PK  # noqa: E402
import mg_hair  # noqa: E402

DR, MU, GP = PK.DR, PK.MU, PK.GP
Q, BTN, prism, tube, loft = PK.Q, PK.BTN, PK.prism, PK.tube, PK.loft
ARMS, LEGS = PK.ARMS, PK.LEGS
DR.dr_hair = MU.mu_hair = GP.gp_hair = PK.pk_hair = mg_hair
DR.fall_mesh = lambda spec: mg_hair.back_fall(spec["seed"]) if spec["ng_hair"][0] == "night_wave" else None

CREAM, CREAM_D, MOSS, MOSS_D, TAUPE, TAUPE_D = "#F7EFDD", "#E2D3B2", "#4E7A5A", "#3A5E46", "#5B5450", "#474140"
GOLD, AMBER, ORANGE, SOLE, SOCK = "#F0BE48", "#D98A2B", "#E8663C", "#FBF6EA", "#F6DF7C"
PLUM, PLUM_L, NIGHT, NIGHT_L = "#5A2F63", "#8C5596", "#26345F", "#4A62A0"


# ------------------------------------------------------------------ 옷 부품
def band(arms, y, h, col, w=1.18):
    """팔을 두르는 띠. 몸통 쪽 면은 팔 옆면 바로 안에서 멈춰, 팔을 들 때 옷 앞면을 파고들지 않음."""
    return [(a, [((-1 if a == ARMS[0] else 1) * (w / 2 - 0.45) / 2, y, 0, w / 2 + 0.45, h, w)], col) for a in arms]


def vest():
    """이끼 초록 V 목 조끼 (등판 + 앞판 + 아랫단) 와 왼쪽 가슴의 작은 금빛 단추. -> (상자, 메시)"""
    front = prism([(0.0, 0.2), (0.46, 1.07), (1.015, 1.07), (1.015, -0.92), (-1.015, -0.92), (-1.015, 1.07), (-0.46, 1.07)], -0.65, -0.2)
    edge = prism([(0.0, 0.2), (0.46, 1.04), (0.6, 1.04), (0.0, -0.04), (-0.6, 1.04), (-0.46, 1.04)], -0.705, -0.25)
    ex = [("Torso", [(0, 0.08, 0.1, 2.04, 2.0, 1.0)], MOSS), ("Torso", [(0, -0.89, 0, 2.12, 0.18, 1.42)], MOSS_D)]
    return ex, [("Torso", lambda: front, MOSS, "plain"), ("Torso", lambda: edge, MOSS_D, "plain"), ("Torso", BTN(-0.68, 0.44, 0.11, -0.66), GOLD, "plain")]


def foot(l, y0, y1, w, col, inner):
    """발에 씌우는 상자. 안쪽 면은 다리 속에서 멈춰, 걸을 때 두 신발이 서로 파고들지 않음."""
    s = -1 if l == LEGS[0] else 1
    return (l, [(s * (w / 2 - inner) / 2, (y0 + y1) / 2, 0, w / 2 + inner, y1 - y0, w)], col)


def sneakers(col, legs=LEGS):
    """운동화: 몸체 + 도톰한 밑창 + 발등 띠."""
    out = [foot(l, -0.97, -0.54, 1.13, col, 0.44) for l in legs] + [foot(l, -1.03, -0.85, 1.25, SOLE, 0.485) for l in legs]
    return out + [(l, [(0, -0.68, -0.6, 0.6, 0.12, 0.12)], SOLE if col != SOLE_W else "#DDD6C6") for l in legs]


SOLE_W = "#FFFFFF"


# ------------------------------------------------------------------ 안경
GX, GY, GR_, GZ, GT = 0.2, 0.05, 0.166, 0.685, 0.027


def glasses():
    """크고 동그란 굵은 테 안경 (알은 비움). 얼굴 곡면을 따라 휘고, 다리는 옆머리 속으로 들어감."""
    def at(x, y):
        a = x / GZ
        return [GZ * math.sin(a), y, -GZ * math.cos(a)]
    out = []
    for sx in (-1, 1):
        out.append(tube([at(sx * GX + GR_ * math.cos(t), GY + GR_ * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 56, endpoint=False)], GT, True, 14))
        e = GX + GR_
        out.append(tube([at(sx * e, GY + 0.05), at(sx * (e + 0.1), GY + 0.06), [sx * 0.68, GY + 0.07, -0.3], [sx * 0.63, GY + 0.06, -0.02]], GT, False, 14))
    g = GX - GR_
    out.append(tube([at(x, GY + 0.05 + 0.02 * (1 - (x / g) ** 2)) for x in np.linspace(-g, g, 7)], GT, False, 14))
    return DR.join(*out)


# ------------------------------------------------------------------ 유찬
def deep(style, seed, col):
    """결 색이 다른 가닥 (같은 머리를 가닥별로 나눈 것)."""
    return [("Head", lambda: mg_hair.hair(style + "_deep", seed), col, "hair")]


def hero(g=False):
    ex, ms = vest()
    ex = ex + band(ARMS, 0.02, 0.24, CREAM_D) + sneakers(ORANGE)
    ms = ms + MU.flaps(CREAM, z=-0.79, x0=0.05) + deep("plum_sweep", 3301, PLUM_L) + ([("Head", glasses, AMBER, "grass")] if g else [])
    return Q("#F8D6B6", ("plum_sweep", PLUM), 3301, 1.0, ex, ms, ((-0.58, TAUPE), (-0.86, ORANGE), (-2, SOLE)), 0.45, kind="vest", main=MOSS, inner=CREAM, belt=TAUPE, arm=CREAM, sleeve=0.02)


# ------------------------------------------------------------------ 윤슬
def star_pin():
    """반묶음 매듭 옆에 꽂은 도톰한 금빛 별."""
    V = np.array(GP.star(0, 0, 0.15, -0.045, 0.045, 0.52)["verts"])
    F = GP.star(0, 0, 0.15, -0.045, 0.045, 0.52)["faces"]
    a = math.radians(60)                                         # 화면 왼쪽 옆머리 위
    ex, ez = np.array([math.cos(a), 0, math.sin(a)]), np.array([math.sin(a), 0.12, -math.cos(a)])
    return DR._finish(V[:, :1] * ex + V[:, 1:2] * np.array([0, 1.0, 0]) + -V[:, 2:3] * ez + np.array([math.sin(a) * 0.815, 0.36, -math.cos(a) * 0.815]), F)


def girl(sock=False):
    ex, ms = vest()
    ex = ex + band(ARMS, -0.6, 0.22, CREAM_D) + GP.pleats(TAUPE, TAUPE_D, -0.3) + (sneakers(SOLE_W, LEGS[:1]) + [foot(LEGS[1], -1.03, -0.48, 1.12, SOCK, 0.56)] if sock else sneakers(SOLE_W))
    ms = ms + MU.flaps(CREAM, z=-0.79, x0=0.05) + deep("night_wave", 3302, NIGHT_L) + [("Head", star_pin, GOLD, "grass")]
    return Q("#FBE0CB", ("night_wave", NIGHT), 3302, 0.94, ex, ms, ((-0.1, TAUPE_D), (-0.46, "skin"), (-0.6, SOCK), (-2, SOLE_W)), 0.4, kind="vest", main=MOSS, inner=CREAM, belt=TAUPE_D, arm=CREAM, sleeve=-0.62)


# ------------------------------------------------------------------ 선생님
def pencil():
    """머리 뭉치를 비스듬히 가로지르는 굵은 연필."""
    c = mg_hair.bun_center() + np.array([0, -0.03, -0.02])
    d = np.array([1.0, 0.2, 0.0])
    d /= np.linalg.norm(d)
    at = lambda t: c + d * t
    return [("Head", lambda: loft([at(t) for t in (-0.5, 0.0, 0.44)], (0.052, 0.052, 0.052), 16), "#F2B93B", "grass"), ("Head", lambda: loft([at(0.45), at(0.56)], (0.064, 0.064), 16), "#E8866A", "grass"),
            ("Head", lambda: loft([at(-0.36), at(-0.55), at(-0.64)], (0.04, 0.036, 0.012), 16), "#6A4632", "grass")]


def teach():
    T, TD, SK, SKD = "#1F5D63", "#17484D", "#A98A6B", "#8C6F54"
    ex = MU.open_shell(T) + MU.sleeves(T, TD, -0.58, 1.16, 0.2) + DR.skirt_tail(SK, SKD, -0.6)
    ms = MU.flaps(CREAM, z=-0.68, x0=0.05) + [("Torso", BTN(0, y, 0.085, -0.52), CREAM_D, "plain") for y in (0.3, -0.1, -0.5)] + pencil()
    return Q("#F6D2B2", ("pencil_bun", "#7A3F2C"), 3303, 1.06, ex, ms, ((-0.74, SKD), (-2, "#5A3528")), 0.5, kind="cardi", main=T, inner=CREAM, waist=SKD, arm=T, sleeve=-0.64)


MG_CAST = {"mg_hero": hero(), "mg_hero_g": hero(True), "mg_girl": girl(), "mg_girl_sock": girl(True), "mg_teach": teach()}


def build(eng, name, cast=None):
    """따로 색을 입힌 머리카락에도 머릿결 텍스처를 입힘 (PK.build)."""
    PK.PK_CAST = dict(PK.PK_CAST, **(cast or MG_CAST))
    PK.build(eng, name)


def check(name):
    """면 겹침. 결 색이 다른 가닥은 같은 머리를 나눈 것이라 머리끼리의 검사는 뺌."""
    s = MG_CAST[name]
    hair_k = [i for i, m in enumerate(DR.mesh_accessories(s)) if m[3] == "hair"]
    bad = DR.check_gaps(s) + DR.side_check(s) + DR.hair_dig_check(s)
    for b in DR.mesh_check(name, s):
        if b[0] == "hair_touch" and b[1] in hair_k or b[0] == "mesh_parallel" and b[2] in hair_k and b[3] in hair_k or b[0] == "surface_parallel" and b[1] == "Head" and b[2] in hair_k:
            continue
        bad.append(b)
    return bad


if __name__ == "__main__":
    names = sys.argv[2:] or list(MG_CAST)
    if sys.argv[1] == "--check":
        nbad = 0
        for n in names:
            for b in check(n):
                nbad += 1
                print(n, b)
        print("check:", len(names), "cast,", nbad, "close faces")
        sys.exit(1 if nbad else 0)
    for n in names:
        build(sys.argv[1], n)
