# -*- coding: utf-8 -*-
"""27편 "재채기하면 1년이 지나가요" 인물. 완전 오리지널, 전부 자체 디자인·직접 모델링(상업용 OK).
실제 게임·애니·영화의 인물·로고·의상을 따르지 않음.

gp_cast(26편)의 몸·옷 칠하기·메시 부품·검사를 그대로 쓰고, 중·고등학교 교복, 꽃 머리핀, 원피스, 턱수염만 더함.
머리는 ac_hair, 표정은 make_faces_rb.py (ac:doha,dohaman,hanui,bom,mom,extra).

    python ac_cast.py <engine_root> [name ...]
    python ac_cast.py --check [name ...]
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gp_cast as GP  # noqa: E402
import ac_hair  # noqa: E402

DR, MU, CL = GP.DR, GP.MU, GP.DR.CL
P, Q, BTN, prism = GP.P, GP.Q, GP.BTN, GP.prism
ARMS, LEGS = GP.ARMS, GP.LEGS
DR.dr_hair = MU.mu_hair = GP.gp_hair = ac_hair

IVORY, IVORY_D, GREEN, GREEN_D, GRAY, GRAY_D = "#F8EFD8", "#E2D4B2", "#1F5B45", "#174735", "#8C929E", "#747A87"
NAVY, NAVY_D, SKY, SLATE, SLATE_D = "#2A3966", "#1E2A4E", "#A9D6F2", "#5B6478", "#4A5265"
MUSTARD, MUSTARD_D, CORAL, CORAL_D, WHITE = "#E9B33A", "#C9932A", "#E0654F", "#BE4F3C", "#FAFAFC"
SHOE_W, SOLE, SHOE_B, SOLE_B, SOCK = "#F1F1EE", "#C9CBCF", "#6B4630", "#3F281B", "#F4F4F2"
FLOWER, FLOWER_D = "#FFD33D", "#F08A2C"


# ------------------------------------------------------------------ 부품
def flower(az=-62, el=26, r=0.2, off=0.17):
    """큰 노란 꽃 머리핀: 도톰한 꽃잎 5장 + 둥근 가운데. 인물의 왼쪽 옆머리(-x)."""
    a, e = math.radians(az), math.radians(el)
    n = np.array([math.sin(a) * math.cos(e), math.sin(e), -math.cos(a) * math.cos(e)])
    c = ac_hair.on_surface(n, off)
    u = np.cross([0, 1.0, 0], n)
    u /= np.linalg.norm(u)
    v = np.cross(n, u)
    R = np.array([u, v, n]).T
    pet = []
    for k in range(5):
        t = math.pi / 2 + 2 * math.pi * k / 5
        b = DR.ball((0, 0, 0), (r * 0.92, r * 0.66, r * 0.42), 24, 14)
        V = np.array(b["verts"])
        ct, st = math.cos(t), math.sin(t)
        V = V @ np.array([[ct, -st, 0], [st, ct, 0], [0, 0, 1]]).T + np.array([ct, st, 0]) * r * 0.86
        V[:, 2] += 0.22 * np.hypot(V[:, 0], V[:, 1])                # 꽃잎 끝이 살짝 들림
        pet.append(DR._finish(V @ R.T + c, b["faces"]))
    m = DR.ball((0, 0, 0), (r * 0.52, r * 0.52, r * 0.46), 24, 14)
    return DR.join(*pet), DR._finish((np.array(m["verts"]) + [0, 0, r * 0.3]) @ R.T + c, m["faces"])


def pin():
    return [("Head", lambda: flower()[0], FLOWER, "grass"), ("Head", lambda: flower()[1], FLOWER_D, "grass")]


def ribbon(col, dark):
    return [("Torso", (lambda i=i: GP.bow()[i]), c, "grass") for i, c in enumerate((col, dark, dark))]


# ------------------------------------------------------------------ 교복 (중학교: 아이보리 셔츠 + 짙은 초록 조끼 + 회색 / 고등학교: 남색 재킷 + 하늘색 셔츠)
def mid_boy(skin, hair, seed, height, light=0.5, sleeve=-0.62, hem=-0.74, meshes=()):
    legs = ((hem, GRAY),) + (((-0.62, "skin"),) if hem > -0.6 else ()) + (((-0.76, SOCK),) if hem > -0.7 else ()) + ((-0.88, SHOE_W), (-2, SOLE))
    ex = MU.sleeves(IVORY, IVORY_D, sleeve + 0.08, 1.14, 0.18) + DR.cuffs(LEGS, hem + 0.07, 0.14, GRAY_D, 1.12)
    return Q(skin, hair, seed, height, ex, MU.flaps(IVORY_D, z=-0.63) + MU.tie(MUSTARD, MUSTARD_D) + list(meshes), legs, light, kind="vest", main=GREEN, inner=IVORY,
             belt=GREEN_D, arm=IVORY, sleeve=sleeve)


def mid_girl(skin, hair, seed, height, light=0.5, meshes=()):
    ex = MU.sleeves(IVORY, IVORY_D, -0.54, 1.14, 0.18) + GP.pleats(GRAY, GRAY_D)
    return Q(skin, hair, seed, height, ex, MU.flaps(IVORY_D, z=-0.66, x0=0.04) + ribbon(MUSTARD, MUSTARD_D) + list(meshes),
             ((-0.12, GRAY_D), (-0.5, "skin"), (-0.74, SOCK), (-0.9, SHOE_B), (-2, SOLE_B)), light, kind="vest", main=GREEN, inner=IVORY, belt=GREEN_D,
             arm=IVORY, sleeve=-0.62)


def _blazer():
    return MU.open_shell(NAVY) + MU.sleeves(NAVY, NAVY_D, -0.55, 1.16, 0.2), [("Torso", BTN(-0.62, y, 0.1, -0.61), MUSTARD, "plain") for y in (-0.1, -0.55)]


def high_boy(skin, hair, seed, height, light=0.5):
    ex, ms = _blazer()
    return Q(skin, hair, seed, height, ex, ms + MU.flaps(SKY, z=-0.66, x0=0.04) + MU.tie(CORAL, CORAL_D), ((-0.74, SLATE), (-0.9, SHOE_B), (-2, SOLE_B)), light,
             kind="cardi", main=NAVY, inner=SKY, waist=SLATE_D, arm=NAVY, sleeve=-0.62)


def high_girl(skin, hair, seed, height, light=0.5):
    ex, ms = _blazer()
    return Q(skin, hair, seed, height, ex + GP.pleats(SLATE, SLATE_D), ms + MU.flaps(SKY, z=-0.66, x0=0.04) + ribbon(CORAL, CORAL_D),
             ((-0.12, SLATE_D), (-0.5, "skin"), (-0.76, NAVY_D), (-0.9, SHOE_B), (-2, SOLE_B)), light, kind="cardi", main=NAVY, inner=SKY, waist=SLATE_D,
             arm=NAVY, sleeve=-0.62)


# ------------------------------------------------------------------ 인물 정의
D_SKIN, D_COL = "#F8D6B8", "#A9CF5A"
D_HAIR, D_LONG = ("sprout_flow", D_COL), ("sprout_flow_long", D_COL)
H_SKIN = "#FBE0CC"
ZIP, ZIP_D = "#7CC6EE", "#5BAEDC"

AC_CAST = {
    # 도하 13살 (주인공): 새싹빛 연두 머리 + 새싹 두 가닥, 앞을 연 하늘색 후드 집업, 흰 티, 남색 바지
    "ac_doha13": Q(D_SKIN, D_HAIR, 281, 0.86, MU.open_shell(ZIP) + MU.sleeves(ZIP, ZIP_D, -0.55, 1.16, 0.2) + [("Torso", [(s * 0.77, -0.52, -0.62, 0.42, 0.42, 0.14)], ZIP_D) for s in (-1, 1)],
                   [("Torso", lambda: DR.hood_down(0.86, 0.78, 0.76), ZIP_D, "plain")], ((-0.72, NAVY), (-0.88, SHOE_W), (-2, SOLE)), 0.3, kind="cardi", main=ZIP,
                   inner=WHITE, waist=WHITE, arm=ZIP, sleeve=-0.62),
    "ac_doha13s": mid_boy(D_SKIN, D_HAIR, 281, 0.86, 0.3),
    # 자랄수록 교복이 짧아짐
    "ac_doha14": mid_boy(D_SKIN, D_HAIR, 281, 0.92, 0.3, sleeve=-0.46, hem=-0.58),
    "ac_doha15": mid_boy(D_SKIN, D_LONG, 281, 1.02, 0.3, sleeve=-0.12, hem=-0.26),
    "ac_doha16": high_boy(D_SKIN, D_HAIR, 281, 1.06, 0.3),
    # 38살 도하: 짧게 정리한 같은 머리, 짙은 올리브색 턱수염·콧수염, 황토색 니트, 갈색 바지
    "ac_dohaman": P(D_SKIN, ("sprout_neat", D_COL), 281, height=1.12, light=0.3, kind="plain", main="#C9923E", trim="#A97630", cuff="#A97630", pants="#6B4A35",
                    shoe="#3E2D24", boot_y=-0.76,
                    meshes=[("Torso", lambda: DR.ring_tube(DR._neck_path(0.64, 0.53, 0.96, 1.05), lambda a, b: (0.12, 0.11)), "#A97630", "plain"),
                            ("Head", lambda: ac_hair.beard(281), "#6F8433", "beard_"), ("Head", GP.stache, "#6F8433", "stache_")]),
    # 하늬 13살: 포도색 물결 단발 + 왼쪽 큰 노란 꽃 머리핀, 중학교 여학생 교복
    "ac_hanui": mid_girl(H_SKIN, ("wave_bob", "#5B3A78"), 282, 0.84, 0.5, pin()),
    # 봄이 8살: 연두색 작은 양 갈래, 엄마와 똑같은 꽃 머리핀, 살구색 원피스
    "ac_bom": Q(H_SKIN, ("mini_twins", D_COL), 283, 0.64, MU.sleeves("#FFB98E", "#FFF1E2", 0.32, 1.2, 0.18) + DR.skirt_tail("#FFB98E", "#FFF1E2", -0.2),
                MU.flaps("#FFF1E2", z=-0.62, x0=0.04) + [("Torso", BTN(0, y, 0.1), "#FFF1E2", "plain") for y in (0.2, -0.2)] + pin(),
                ((-0.5, "skin"), (-0.72, SOCK), (-0.9, "#E0654F"), (-2, "#B44A39")), 0.3, kind="cardi", main="#FFB98E", inner="#FFB98E", waist="#F39A6A",
                arm="#FFB98E", sleeve=0.3),
    # 엄마 30대 후반: 올려 묶은 밤색 머리, 노란 앞치마, 연분홍 윗옷
    "ac_mom": P("#F6D2B4", ("mom_updo", "#7E4A2F"), 284, height=0.98, extras=CL.apron("#F9CF45", "#E8B52C"), light=0.6, kind="plain", main="#F7E3DC", trim="#E9C6BC",
                cuff="#E9C6BC", pants="#5D7391", shoe="#F1EEE6", boot_y=-0.76),
    "ac_friend": high_boy("#E9B78C", ("quiff_back", "#3A2A26"), 285, 1.02, 0.6),
    # 반 친구: 0~3 중학교 (0, 2 여자), 4~7 고등학교 (4, 6 여자)
    "ac_mate0": mid_girl("#F3CBA6", ("side_pony_front", "#C4692F"), 286, 0.85, 0.6),
    "ac_mate1": mid_boy("#DDA97C", ("curly_crop", "#3A2A24"), 287, 0.88, 0.6),
    "ac_mate2": mid_girl("#F8DCC4", ("bun_fringe", "#E3C08A"), 288, 0.82, 0.5),
    "ac_mate3": mid_boy("#F0C8A2", ("curtain_part", "#8A4A34"), 289, 0.9, 0.6),
    "ac_mate4": high_girl("#F6D3B3", ("wave_long", "#3B2C2C"), 290, 0.96, 0.6),
    "ac_mate5": high_boy("#C98F64", ("perm_round", "#5A3A2C"), 291, 1.05, 0.6),
    "ac_mate6": high_girl("#EFC6A0", ("bob_side", "#A8382E"), 292, 0.93, 0.6),
    "ac_mate7": high_boy("#F8DCC4", ("comma_hair", "#5F7F9E"), 293, 1.08, 0.5),
}


def hair_dig(spec):
    """가슴 앞으로 내린 다발은 고개 15도·끄덕임 6도까지, 옷에 닿는 것을 0.2 까지 허용."""
    if spec["ng_hair"][0] in ("side_pony_front",):
        return DR.hair_dig_check(spec, yaw=(-15, 0, 15), nod=(-6, 0, 6), tol=0.2)
    return DR.hair_dig_check(spec)


def mesh_check(name, spec):
    """턱수염은 머리카락처럼 살에 심은 가닥이라 '면이 나란함' 셈에서 뺌 (깜빡임은 움직임 렌더로 확인)."""
    if name == "ac_dohaman":
        spec = dict(spec, meshes=[m for m in spec["meshes"] if m[3] != "beard_"])
    return DR.mesh_check(name, spec)


if __name__ == "__main__":
    eng = sys.argv[1]
    if eng == "--check":
        nbad = 0
        names = sys.argv[2:] or list(AC_CAST)
        for n in names:
            s = AC_CAST[n]
            for b in DR.check_gaps(s) + mesh_check(n, s) + DR.side_check(s) + hair_dig(s):
                nbad += 1
                print(n, b)
        print("check:", len(names), "cast,", nbad, "close faces")
        sys.exit(1 if nbad else 0)
    for n in (sys.argv[2:] or list(AC_CAST)):
        DR.build(eng, n, AC_CAST[n])
