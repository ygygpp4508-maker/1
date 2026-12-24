# -*- coding: utf-8 -*-
"""29편 "으르렁산의 전설의 열매" 주인공 남매. 완전 오리지널, 전부 자체 디자인·직접 모델링(상업용 OK).
실제 게임·애니·영화의 인물·의상을 따르지 않음. 몸·옷 칠하기·검사는 pk_cast(28편)를 그대로 쓰고 솥뚜껑, 허리 주머니만 더함.
    python make_faces_rb.py <engine_root> yg:mujin,sodam,bello,extra
    python yg_cast.py <engine_root> [name ...]   /   python yg_cast.py --check [name ...]
악당 일행과 마을 사람은 yg_cast_b.py.
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pk_cast as PK  # noqa: E402
import yg_hair  # noqa: E402

DR, MU, CV, GP = PK.DR, PK.MU, PK.CV, PK.GP
Q, BTN, prism, tube, loft, smooth = PK.Q, PK.BTN, PK.prism, PK.tube, PK.loft, PK.smooth
ARMS, LEGS = PK.ARMS, PK.LEGS
DR.dr_hair = MU.mu_hair = GP.gp_hair = PK.pk_hair = yg_hair

MUSTARD, MUSTARD_D, MOSS, BROWN, BROWN_D = "#E5A92E", "#B9801C", "#3C6B47", "#7A4E30", "#5A3823"
WHITE, SKY, SKY_D, IRON, IRON_D = "#FAF7EF", "#6FB9E8", "#4B97CC", "#565B66", "#3B3F49"
INK, TANGERINE, PEACH = "#3A3947", "#FF9A3C", "#F6A58F"


def lathe_z(prof, c, nu=64):
    """z 축을 도는 닫힌 회전체. prof: 축 위에서 시작해 축 위에서 끝나는 (반지름, z)."""
    V, F, m = [], [], len(prof)
    for i in range(nu):
        a = 2 * math.pi * i / nu
        V += [(c[0] + r * math.cos(a), c[1] + r * math.sin(a), z) for r, z in prof]
    for i in range(nu):
        for j in range(m - 1):
            a, b, c_, d = i * m + j, ((i + 1) % nu) * m + j, ((i + 1) % nu) * m + j + 1, i * m + j + 1
            F += [[a, c_, b], [a, d, c_]]
    vol = sum(np.dot(V[f[0]], np.cross(V[f[1]], V[f[2]])) for f in F)
    if vol < 0:
        F = [f[::-1] for f in F]
    return DR._finish(V, F)


LID = (0.0, -0.02)                                              # 솥뚜껑 가운데 (몸통 좌표. 몸 뒤 = +z)


def lid():
    """등에 멘 무쇠 솥뚜껑: 볼록한 뚜껑 + 둥근 테 + 나무 꼭지."""
    R = 1.08
    dome = [(0.0, 0.66), (0.5, 0.66), (0.98, 0.68)] + [(R * math.cos(q), 0.76 + 0.34 * math.sin(q)) for q in np.linspace(0.0, math.pi / 2, 16)]
    dome[-1] = (0.0, 1.1)
    rim = tube([(LID[0] + 1.07 * math.cos(a), LID[1] + 1.07 * math.sin(a), 0.76) for a in np.linspace(0, 2 * math.pi, 72, endpoint=False)], 0.085, True, 16)
    ring = tube([(LID[0] + 0.62 * math.cos(a), LID[1] + 0.62 * math.sin(a), 1.035) for a in np.linspace(0, 2 * math.pi, 60, endpoint=False)], 0.05, True, 12)
    knob = lathe_z([(0.0, 1.0), (0.13, 1.02), (0.12, 1.16), (0.2, 1.2), (0.23, 1.27), (0.2, 1.34), (0.1, 1.38), (0.0, 1.385)], LID, 32)
    return [(lathe_z(dome, LID), IRON), (rim, IRON_D), (ring, IRON_D), (knob, BROWN)]


def lid_strap():
    """솥뚜껑을 멘 가죽 끈 (오른 어깨에서 왼 허리로 비스듬히)."""
    p = smooth([(0.62, 1.0, 0.6), (0.62, 1.08, 0.2), (0.6, 1.08, -0.3), (0.52, 0.86, -0.6), (0.1, 0.28, -0.63), (-0.42, -0.32, -0.63), (-0.92, -0.62, -0.58), (-1.02, -0.66, 0.1), (-0.86, -0.6, 0.6)], 48)
    return tube(p, 0.075, False, 14)


def pouch():
    """허리에 찬 작은 주머니."""
    return [("Left Leg", [(-0.1, 0.62, -0.66, 0.56, 0.5, 0.24)], BROWN), ("Left Leg", [(-0.1, 0.76, -0.7, 0.64, 0.2, 0.26)], BROWN_D)]


def mujin(with_lid=True, with_pouch=True):
    """앉는 장면용은 주머니를 뺌 (다리를 앞으로 들면 주머니가 조끼를 뚫음)."""
    ms = [("Head", lambda: yg_hair.hair("ink_lock", 311), TANGERINE, "hair"), ("Torso", lambda: DR.ring_tube(DR._neck_path(0.64, 0.53, 0.96, 1.05), lambda a, b: (0.12, 0.11)), "#D9512C", "plain")]
    ms += [("Torso", BTN(0, y, 0.12, -0.55), BROWN_D, "plain") for y in (-0.32, -0.64)]
    if with_lid:
        ms += [("Torso", (lambda m=m: m), c, "grass") for m, c in lid()] + [("Torso", lid_strap, BROWN_D, "plain")]
    return Q("#F2C79E", ("ink_curl", INK), 311, 0.90, DR.cuffs(ARMS, 0.06, 0.2, "#E6DFCE", 1.16) + (pouch() if with_pouch else []), ms, ((-0.4, MOSS), (-0.56, BROWN_D), (-0.92, BROWN), (-2, "#3A2519")), 0.7,
             kind="vest", main=MUSTARD, inner=WHITE, belt=BROWN_D, arm=WHITE, sleeve=0.06)


def sodam():
    ex = DR.cuffs(ARMS, 0.1, 0.22, "#E6DFCE", 1.18) + GP.pleats(SKY, SKY_D, -0.1) + [("Torso", [(0, -0.86, 0, 2.14, 0.22, 1.14)], SKY_D), ("Torso", [(0, -0.36, -0.6, 0.7, 0.44, 0.14)], WHITE)]
    ms = MU.flaps(WHITE, z=-0.64, x0=0.04) + [("Torso", BTN(s * 0.5, 0.36, 0.13, -0.56), PEACH, "plain") for s in (-1, 1)]
    ms += [("Torso", (lambda i=i: GP.bow(0.7)[i]), c, "grass") for i, c in enumerate((PEACH, "#E07F68", "#E07F68"))]
    return Q("#FBDCC4", ("peach_buns", PEACH), 312, 0.64, ex, ms, ((-0.4, "skin"), (-0.72, WHITE), (-0.9, "#B5573F"), (-2, "#6E3226")), 0.35,
             kind="bib", main=WHITE, pants=SKY, arm=WHITE, sleeve=0.1)


YG_CAST = {"yg_mujin": mujin(), "yg_mujin_nolid": mujin(False, False), "yg_mujin_ride": mujin(True, False), "yg_sodam": sodam()}


def build(eng, name, cast=None):
    """귤색 가닥처럼 따로 색을 입힌 머리카락에도 머릿결 텍스처를 입힘."""
    PK.PK_CAST = dict(PK.PK_CAST, **(cast or YG_CAST))
    PK.build(eng, name)


if __name__ == "__main__":
    names = sys.argv[2:] or list(YG_CAST)
    if sys.argv[1] == "--check":
        bad = 0
        for n in names:
            s = YG_CAST[n]
            for b in DR.check_gaps(s) + DR.mesh_check(n, s) + DR.side_check(s) + DR.hair_dig_check(s):
                bad += 1
                print(n, b)
        print("check:", len(names), "cast,", bad, "close faces")
        sys.exit(1 if bad else 0)
    for n in names:
        build(sys.argv[1], n)
