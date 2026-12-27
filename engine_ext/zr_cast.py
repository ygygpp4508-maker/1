# -*- coding: utf-8 -*-
"""37편 "측정기가 고장 난 줄 알았다" 영(14살)·마지막 옷의 영·루카(15살). 완전 오리지널, 전부 자체 디자인·직접 모델링(상업용 OK).
실제 게임·만화·애니의 인물·의상·문양을 따르지 않음 (상표·글자 없음). 몸·옷 칠하기·검사는 pk_cast(28편), 천 덮개는 wl_cast(34편)를 쓰고
학교 망토, 후드 망토, 촛불 목걸이, 헐렁한 장화만 더함.
    python make_faces_rb.py <engine_root> zr:yo,extra
    python zr_cast.py <engine_root> [name ...]   /   python zr_cast.py --check [name ...]

학생들도 같은 학교 망토를 쓰려면: import zr_cast; meshes += zr_cast.school_cape()  (셔츠·바지 색은 자유)
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fk_cast as FK  # noqa: E402
import zr_hair  # noqa: E402

WL, PK, DR, MU, GP = FK.WL, FK.PK, FK.DR, FK.MU, FK.GP
Q, prism, tube, loft, cloth, BTN = FK.Q, FK.prism, FK.tube, FK.loft, FK.cloth, FK.BTN
ARMS, LEGS, _ss = FK.ARMS, FK.LEGS, FK._ss
DR.dr_hair = MU.mu_hair = GP.gp_hair = PK.pk_hair = zr_hair

VANILLA_D, VANILLA, ROSE_D, ROSE = "#CB9C68", "#FFE2AE", "#6E1A33", "#E04F6C"
OAT, OAT_D, OAT_L, MOSS, CHEST, CHEST_L = "#D9C39A", "#C0A678", "#E6D4B0", "#6E7F49", "#6B4030", "#8A5844"
LEATHER, LEATHER_D, SOLE = "#9A6A42", "#7C5231", "#5A3B26"
WOOD, WOOD_L = "#A9683A", "#EDBE6C"
SKY, CREAM, CREAM_D, NAVY, NAVY_D = "#7DB9E3", "#F7ECD2", "#E6D5AE", "#2B3A67", "#1F2B50"
BRASS, GOLD, WHITE, CORAL, CORAL_D = "#D9A441", "#E3B448", "#F4F1EA", "#EF7B66", "#D55F4D"
SKIN_Y, SKIN_L = "#F6D3B6", "#F3CBAA"


# ------------------------------------------------------------------ 망토
def mantle(col, hem, ring, y0, arm0, gap, band=0.86, r=0.1, dip=0.12):
    """앞이 열린 망토: 몸통 덮개 + 팔을 따라 움직이는 두 팔 덮개 + 목 테."""
    cells = lambda u, v: (1 if v > band else 0, 0.0, 0.0)
    out = cloth("Torso", (col, hem), y0=y0, y1=1.075, size=lambda v: (1.06 + 0.03 * v, 0.665 + 0.085 * v), n=10, gap=gap, fold=0.034, kf=11, cells=cells, dip=dip)
    for a, ph in zip(ARMS, (0.0, 0.9)):
        out += cloth(a, (col, hem), y0=arm0, y1=1.085, size=lambda v: (0.6 + 0.05 * v, 0.6 + 0.05 * v), n=4.5, fold=0.024, kf=8, cells=cells, phase=ph)
    if ring:
        out.append(("Torso", lambda: DR.ring_tube(DR._neck_path(0.7, 0.62, 0.95, 1.08), lambda a, b: (r, r)), ring, "grass"))
    return out


def clasp(col, y=0.74, x=0.42, z=-0.8):
    """망토를 여미는 두 단추와 그 사이의 끈."""
    strap = lambda: loft(WL.smooth([(-x, y, z + 0.03), (0, y - 0.05, z + 0.0), (x, y, z + 0.03)], 20), [0.042] * 20, 14)
    return [("Torso", strap, col, "grass")] + [("Torso", (lambda s=s: DR.ball((s * x, y, z + 0.02), (0.125, 0.125, 0.085), 28, 18)), col, "grass") for s in (-1, 1)]


def school_cape(col=SKY, hem=CREAM, metal=BRASS, y0=-0.12, arm0=0.02):
    """왕립 마법 학교 망토: 크림색 아랫단과 목 테, 놋쇠 단추."""
    return mantle(col, hem, hem, y0, arm0, lambda v: 0.3 + 0.2 * v) + clasp(metal)


def hood_mantle():
    """낡았지만 깨끗한 귀리색 후드 망토."""
    hood = lambda: DR.hood_down(y=0.93, z=0.76, w=0.72, r0=0.12)
    return mantle(OAT, OAT_D, None, -0.02, 0.06, lambda v: 0.2 + 0.32 * v ** 0.8) + [("Torso", hood, OAT_L, "grass")]


def necklace():
    """목에 건 촛불 모양 나무 조각."""
    cord = lambda: DR.join(*[loft(WL.smooth([(s * 0.3, 0.93, -0.6), (s * 0.2, 0.66, -0.66), (s * 0.03, 0.4, -0.67)], 24), [0.034] * 24, 12) for s in (-1, 1)])
    body = lambda: loft([(0, 0.24, -0.68), (0, 0.2, -0.68), (0, 0.05, -0.68), (0, 0.0, -0.68)], [0.09, 0.105, 0.105, 0.09], 24)
    fl = lambda: loft([(0, y, -0.68) for y in (0.24, 0.29, 0.34, 0.39, 0.44, 0.48)], [0.055, 0.082, 0.088, 0.07, 0.042, 0.016], 24)
    return [("Torso", cord, LEATHER_D, "grass"), ("Torso", body, WOOD, "grass"), ("Torso", fl, WOOD_L, "grass")]


# ------------------------------------------------------------------ 신발
def loose_boots():
    """헐렁한 장화: 넓은 목과 접힌 단."""
    return [FK.WL_foot(l, -0.98, -0.42, 1.16, LEATHER, 0.44) for l in LEGS] + [FK.WL_foot(l, -0.5, -0.3, 1.27, LEATHER_D, 0.485) for l in LEGS] + \
           [FK.WL_foot(l, -1.03, -0.87, 1.27, SOLE, 0.485) for l in LEGS]


def shoes(col, sole):
    return [FK.WL_foot(l, -0.97, -0.66, 1.13, col, 0.44) for l in LEGS] + [FK.WL_foot(l, -1.03, -0.86, 1.25, sole, 0.485) for l in LEGS]


# ------------------------------------------------------------------ 인물
def yo():
    ex = loose_boots() + [FK.WL_foot(l, -0.14, 0.06, 1.17, CHEST_L, 0.46) for l in LEGS] + DR.cuffs(ARMS, -0.56, 0.18, "#5D6D3C", 1.14)
    return Q(SKIN_Y, ("zr_layer", VANILLA), 3701, 0.92, ex, hood_mantle() + necklace(), ((-0.1, CHEST), (-0.24, "skin"), (-2, LEATHER)), 0.45,
             kind="hoodie", main=MOSS, trim=MOSS, inner=MOSS, arm=MOSS, sleeve=-0.62)


def yo_s():
    ex = shoes("#6A4632", "#3E2A20") + DR.cuffs(ARMS, -0.56, 0.18, CREAM_D, 1.14) + [("Torso", [(0, -0.92, 0, 2.1, 0.24, 1.14)], NAVY_D)]
    ms = school_cape() + MU.flaps("#FFF8E8", z=-0.6) + [("Torso", BTN(0, y, 0.085, -0.52), BRASS, "plain") for y in (0.3, -0.08, -0.46)]
    return Q(SKIN_Y, ("zr_layer", VANILLA), 3701, 0.92, ex, ms, ((-0.6, NAVY), (-2, "#6A4632")), 0.45,
             kind="hoodie", main=CREAM, trim=CREAM, inner=CREAM, arm=CREAM, sleeve=-0.62)


def lk():
    """금테 두른 흰 학교 망토 (영의 것보다 길고 화려함), 남색 조끼, 산호색 넥타이."""
    ex = shoes("#2A2A36", GOLD) + DR.cuffs(ARMS, -0.56, 0.18, GOLD, 1.14)
    ms = school_cape(WHITE, GOLD, GOLD, y0=-0.62, arm0=-0.16) + MU.tie(CORAL, CORAL_D) + MU.flaps("#FFFDF6", z=-0.6, x0=0.1)
    return Q(SKIN_L, ("zr_slick", ROSE), 3702, 1.0, ex, ms, ((-0.6, "#3A3F5A"), (-2, "#2A2A36")), 0.45,
             kind="vest", main=NAVY, inner=CREAM, belt=NAVY_D, arm="#FBF6EA", sleeve=-0.62)


ZR_CAST = {"zr_yo": yo(), "zr_yo_s": yo_s(), "zr_lk": lk()}
DYE = {"zr_yo": (VANILLA_D, VANILLA), "zr_yo_s": (VANILLA_D, VANILLA), "zr_lk": (ROSE_D, ROSE)}            # (다발 사이 그늘, 밝은 결)


def check(name):
    s = ZR_CAST[name]
    return list(DR.check_gaps(s)) + list(DR.mesh_check(name, s)) + list(DR.side_check(s)) + list(PK.hair_dig(s))


def dye(eng, name):
    """다발 사이 그늘에서 가운데 밝은 결로 이어지는 명암을 머릿결 그림에 곱해 넣음."""
    c0, c1 = DYE[name]
    out = os.path.join(eng, "assets", "avatars_classic", name)
    f = os.path.join(out, "hair.png")
    im = np.asarray(Image.open(f).convert("RGB"), dtype=np.float32)
    k = np.array([_ss(v, 0.0, 1.0) for v in np.linspace(0.0, 1.0, im.shape[0])])[:, None, None]   # 그림 맨 위 = 그늘
    Image.fromarray(np.clip(im * (PK.hexc(c0) * (1 - k) + PK.hexc(c1) * k) / 255.0, 0, 255).astype(np.uint8)).save(f)
    f = os.path.join(out, "avatar.json")
    av = json.load(open(f))
    next(q for q in av["accessories"] if q["id"] == name + "_ghair")["tint"] = [1.0, 1.0, 1.0]
    json.dump(av, open(f, "w"))


def build(eng, name):
    PK.PK_CAST = dict(PK.PK_CAST, **ZR_CAST)
    PK.build(eng, name)
    dye(eng, name)


if __name__ == "__main__":
    eng = sys.argv[1]
    names = sys.argv[2:] or list(ZR_CAST)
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
