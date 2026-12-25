# -*- coding: utf-8 -*-
"""36편 "밤마다 한 명이 가짜로 바뀌는 대피소" 새봄·보리와 두 흙인형. 완전 오리지널, 전부 자체 디자인·직접 모델링(상업용 OK).
실제 게임·만화·애니의 인물·의상·문양을 따르지 않음 (상표·글자 없음). 몸·옷 칠하기·검사는 pk_cast(28편), 천 덮개는 wl_cast(34편)를 쓰고
귀마개, 누빔 점퍼, 털 깃·털장화, 털조끼, 흙 금, 멜빵바지만 더함.
    python make_faces_rb.py <engine_root> fk:sb,extra
    python fk_cast.py <engine_root> [name ...]   /   python fk_cast.py --check [name ...]
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wl_cast as WL  # noqa: E402
import fk_hair  # noqa: E402

PK, DR, MU, GP = WL.PK, WL.DR, WL.MU, WL.GP
MC = PK.MC
Q, prism, tube, loft, cloth, BTN = WL.Q, WL.prism, WL.tube, WL.loft, WL.cloth, PK.BTN
ARMS, LEGS, _ss = WL.ARMS, WL.LEGS, WL._ss
DR.dr_hair = MU.mu_hair = GP.gp_hair = PK.pk_hair = fk_hair

LILAC, LILAC_D, CHEST = "#B49BDB", "#8F78C4", "#7B4A2E"
YELLOW, YELLOW_D, TEAL, TEAL_D, FUR = "#F5C93B", "#DDA521", "#2F7F86", "#22626A", "#F6EAD2"
PANTS, BOOT, SOLE, WOOD = "#3B3F55", "#8C5F42", "#F3E6CB", "#C98F55"
RED, RED_D, KNIT, KNIT_D, BLUE = "#CC3F35", "#A42E2A", "#F4E8CF", "#DFCDA6", "#4C5E86"
LEMON, LEMON_D, WHITE, SKORT, SKORT_D = "#F7E08A", "#E8C964", "#FFFDF6", "#2F8E90", "#24757A"
GRASS, GRASS_D, BUTTER = "#7DAF52", "#5F9140", "#FBE9A8"
CRACK, CLAY = "#B8693E", "#C67B4E"
SKIN_S, SKIN_B = "#FADFCB", "#F7D3B4"


# ------------------------------------------------------------------ 흙인형: 손과 목만 흙색 (얼굴 살색은 그대로)
_prev = MC.kingdom_color


def _color(part, p, n, spec):
    c = _prev(part, p, n, spec)
    if spec.get("clay") and part in ARMS + ("Torso",) and c is not None and np.allclose(c, PK.hexc(spec["skin"]), atol=1):
        return PK.hexc(spec["clay"])
    return c


MC.kingdom_color = _color


def _face(x, y, r=0.612):
    """얼굴 곡면 위의 점."""
    a = x / 0.6
    return np.array([r * math.sin(a), y, -r * math.cos(a)])


def crack(pts, w):
    """굵은 금 한 줄: 꺾인 길을 따라 얼굴에서 도톰하게 솟은 흙 줄. 양 끝은 뾰족하게."""
    P = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        P += [(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t) for t in np.linspace(0, 1, 7)[:-1]]
    P.append(pts[-1])
    n = len(P)
    rad = [max(0.006, w * math.sin(math.pi * (0.06 + 0.88 * i / (n - 1))) ** 0.6) for i in range(n)]
    return loft([_face(x, y) for x, y in P], rad, 14)


def cracks(small=False):
    """볼 한쪽(화면 왼쪽)과 이마 옆의 금. 눈·입·눈썹을 가리지 않음."""
    if small:
        L = [([(0.47, 0.02), (0.41, -0.07), (0.46, -0.15), (0.38, -0.25)], 0.03), ([(0.45, -0.13), (0.52, -0.2)], 0.022)]
    else:
        L = [([(0.5, 0.04), (0.42, -0.06), (0.47, -0.15), (0.37, -0.25), (0.4, -0.34)], 0.034), ([(0.46, -0.14), (0.54, -0.23)], 0.025),
             ([(-0.4, 0.34), (-0.44, 0.25), (-0.39, 0.18), (-0.45, 0.09)], 0.03)]
    return [("Head", (lambda p=p, w=w: crack(p, w)), CRACK, "grass") for p, w in L]


# ------------------------------------------------------------------ 털·누빔
def fur_ring(y, hx, hz, r, seed=0.0, n=4.0, bump=13):
    """몽실몽실한 털 테 (굵은 굴곡, 잔털 없음). 팔·다리·몸통을 도는 둥근 네모."""
    def path(a):
        s, c = math.sin(a), math.cos(a)
        k = (abs(s / hx) ** n + abs(c / hz) ** n) ** (-1 / n)
        return np.array([k * s, y, -k * c])

    def rad(a, b):
        k = 1 + 0.1 * math.sin(bump * a + 2 * math.sin(b) + seed) + 0.06 * math.sin(3 * b + 5 * a + seed)
        return r * k, r * k
    return DR.ring_tube(path, rad, nu=120, nv=20)


def collar():
    """목을 도는 도톰한 크림색 털 깃."""
    def rad(a, b):
        k = 1 + 0.09 * math.sin(14 * a + 2 * math.sin(b)) + 0.06 * math.sin(3 * b + 5 * a)
        return 0.2 * k, 0.17 * k
    return DR.ring_tube(DR._neck_path(0.8, 0.66, 0.96, 1.09), rad, nu=130, nv=22)


def rows(k):
    """가로로만 부푼 누빔 k 단."""
    def f(u, v):
        b = min(v, 0.99999) * k
        return 0, 0.0, 2 * (b - int(b)) - 1
    return f


def fleece(u, v):
    """고르지 않게 몽실몽실한 양털 결 (여러 방향의 물결을 겹쳐 휘게 함)."""
    x, y = 6.4 * u, 1.95 * v
    x, y = x + 0.03 * math.sin(5.1 * y + 1.0) + 0.02 * math.sin(7.3 * x), y + 0.03 * math.sin(4.3 * x) + 0.015 * math.sin(9.1 * y + 2.0)
    h = sum(math.cos(19.0 * (x * math.cos(a) + y * math.sin(a)) + b) for a, b in ((0.2, 0.0), (1.25, 1.1), (2.3, 2.5))) / 3
    h = max(0.0, min(1.0, 0.45 + 0.8 * h))
    return 0, (1 - h) ** 0.25, 0.0


def jacket():
    """두꺼운 청록 누빔 점퍼: 통통한 네 단 + 앞단 + 나무 단추 + 털 깃과 털 소매 끝."""
    out = cloth("Torso", (TEAL,), y0=-1.2, y1=1.04, size=lambda v: (1.06 + 0.05 * v, 0.68 + 0.12 * v), n=8, cells=rows(4), puff=0.08, nv=60)
    for a, s in zip(ARMS, (0.0, 1.7)):
        out += cloth(a, (TEAL,), y0=-0.5, y1=1.12, size=lambda v: (0.6 + 0.02 * v, 0.6 + 0.02 * v), n=4.5, cells=rows(3), puff=0.075, nv=46)
        out.append((a, (lambda s=s: fur_ring(-0.53, 0.53, 0.53, 0.13, s)), FUR, "grass"))
    out.append(("Torso", lambda: prism([(-0.15, -1.13), (0.15, -1.13), (0.15, 0.86), (-0.15, 0.86)], -0.915, -0.55), TEAL_D, "grass"))
    out += [("Torso", (lambda y=y: loft([(x, y, -0.95) for x in np.linspace(-0.2, 0.2, 9)], [0.05, 0.068, 0.075, 0.078, 0.08, 0.078, 0.075, 0.068, 0.05], 16)), WOOD, "grass") for y in (0.32, -0.24, -0.8)]
    return out + [("Torso", collar, FUR, "grass")]


def boots(col, fur, y=-0.42):
    """목에 털이 둘린 장화."""
    ex = [WL_foot(l, -0.98, y, 1.12, col, 0.44) for l in LEGS] + [WL_foot(l, -1.03, -0.86, 1.24, SOLE, 0.485) for l in LEGS]
    return ex, [(l, (lambda s=s: fur_ring(y + 0.02, 0.5, 0.5, 0.12, s)), fur, "grass") for l, s in zip(LEGS, (0.4, 2.2))]


def WL_foot(l, y0, y1, w, col, inner):
    """발에 씌우는 상자. 안쪽 면은 다리 속에서 멈춰, 걸을 때 두 신발이 서로 파고들지 않음."""
    s = -1 if l == LEGS[0] else 1
    return (l, [(s * (w / 2 - inner) / 2, (y0 + y1) / 2, 0, w / 2 + inner, y1 - y0, w)], col)


def sneakers(col, y=-0.56):
    return [WL_foot(l, -0.97, y, 1.13, col, 0.44) for l in LEGS] + [WL_foot(l, -1.03, -0.85, 1.25, SOLE, 0.485) for l in LEGS] + [(l, [(0, -0.7, -0.6, 0.6, 0.12, 0.12)], WHITE) for l in LEGS]


# ------------------------------------------------------------------ 귀마개
def _fluff(c, r, seed):
    """동글동글 굴곡진 털 뭉치."""
    m = DR.ball((0, 0, 0), 1.0, 48, 32)
    V = np.array(m["verts"])
    t, p = np.arccos(np.clip(V[:, 0], -1, 1)), np.arctan2(V[:, 1], V[:, 2])
    k = 1 + 0.06 * np.sin(6 * p + 2 * np.sin(4 * t) + seed) * np.sin(t) + 0.045 * np.cos(7 * t + seed)
    return DR._finish(V * k[:, None] * np.array(r) + np.array(c), m["faces"])


def muffs():
    """개나리색 털 귀마개: 정수리를 넘는 굵은 띠 + 양쪽 털 뭉치. 머리카락 바깥에 놓임."""
    pts = [(0.87 * math.sin(a), 0.0 + 0.815 * math.cos(a), 0.0) for a in np.linspace(-rad90, rad90, 40)]
    band = lambda: loft(pts, [0.055] * 40, 16)
    return [("Head", band, YELLOW_D, "grass")] + [("Head", (lambda s=s: _fluff((s * 0.87, -0.01, 0.0), (0.17, 0.27, 0.27), s)), YELLOW, "grass") for s in (-1, 1)]


rad90 = math.radians(88)


def braid_tie(col=YELLOW):
    e = fk_hair.braid_end()
    return [("Head", lambda: DR.ring_tube(lambda a: e + np.array([0.06 * math.sin(a), 0.01, -0.06 * math.cos(a)]), lambda a, b: (0.035, 0.04), 30, 14), col, "grass")]


# ------------------------------------------------------------------ 인물
def sb(clay=False):
    bx, bm = boots(BOOT, FUR)
    ms = jacket() + bm + muffs() + braid_tie() + (cracks() if clay else [])
    s = Q(SKIN_S, ("fk_wave", LILAC), 3601, 0.92, bx, ms, ((-0.42, PANTS), (-0.86, BOOT), (-2, SOLE)), 0.45, kind="hoodie", main=TEAL, trim=TEAL, inner=TEAL, arm=TEAL, sleeve=-0.6)
    return dict(s, clay=CLAY) if clay else s


def br(clay=False):
    """빨간 털조끼 + 크림색 니트."""
    bx, bm = boots("#B4793F", FUR, -0.5)
    vest = cloth("Torso", (RED,), y0=-0.86, y1=1.05, size=lambda v: (1.05 + 0.04 * v, 0.66 + 0.09 * v), n=8, gap=lambda v: 0.2 + 0.1 * v, cells=fleece, puff=0.085, nv=84, m=300)
    knit = [("Torso", (lambda s=s: fur_ring(1.0, 0.68, 0.58, 0.15, s, 2.6, 0)), KNIT_D, "grass") for s in (0.0,)]
    cuff = [(a, (lambda: fur_ring(-0.6, 0.5, 0.5, 0.1, 0.0, 4.0, 0)), KNIT_D, "grass") for a in ARMS]
    ms = vest + knit + cuff + bm + [("Torso", BTN(0, y, 0.09, -0.52), WOOD, "plain") for y in (0.3, -0.15, -0.6)] + (cracks(True) if clay else [])
    s = Q(SKIN_B, ("fk_puff", CHEST), 3602, 0.62, bx, ms, ((-0.5, BLUE), (-0.86, "#B4793F"), (-2, SOLE)), 0.5, kind="hoodie", main=KNIT, trim=KNIT, inner=KNIT, arm=KNIT, sleeve=-0.62)
    return dict(s, clay=CLAY) if clay else s


def sb_s():
    """봄: 연노랑 카디건, 흰 셔츠, 청록 치마바지."""
    ex = sneakers("#F2F0EA")
    ms = MU.flaps(WHITE, z=-0.68, x0=0.05) + [("Torso", BTN(0, y, 0.08, -0.52), LEMON_D, "plain") for y in (0.25, -0.15, -0.55)] + braid_tie()
    hem = lambda lim: (lambda u, v: (1 if v > lim else 0, 0.0, 0.0))
    ms += cloth("Torso", (LEMON, LEMON_D), y0=-1.02, y1=1.045, size=lambda v: (1.09 + 0.02 * v, 0.66 + 0.04 * v), n=8, gap=lambda v: 0.36 + 0.1 * v, cells=hem(0.9), nv=50)
    for a in ARMS:
        ms += cloth(a, (LEMON, LEMON_D), y0=-0.62, y1=1.11, size=lambda v: (0.62 + 0.02 * v, 0.62 + 0.02 * v), n=5, cells=hem(0.87), nv=40)
    for l, ph in zip(LEGS, (0.0, 1.1)):
        ms += cloth(l, (SKORT, SKORT_D), y0=-0.34, y1=0.98, size=lambda v: (0.605 + 0.03 * v, 0.63 + 0.07 * v), n=5, fold=0.028, kf=9, cells=lambda u, v: (1 if v > 0.88 else 0, 0.0, 0.0), phase=ph)
    return Q(SKIN_S, ("fk_wave", LILAC), 3601, 0.92, ex, ms, ((-0.1, SKORT_D), (-0.42, "skin"), (-0.6, WHITE), (-2, "#F2F0EA")), 0.45, kind="cardi", main=LEMON, inner=WHITE, waist=SKORT, arm=LEMON, sleeve=-0.62)


def br_s():
    """봄: 풀색 멜빵바지, 버터색 셔츠."""
    ex = DR.cuffs(LEGS, -0.42, 0.2, GRASS_D, 1.14) + sneakers("#E8743B", -0.6) + DR.cuffs(ARMS, 0.0, 0.2, "#F1D98A", 1.18)
    bib = lambda: prism([(-0.66, -0.985), (0.66, -0.985), (0.6, 0.36), (0.5, 0.44), (-0.5, 0.44), (-0.6, 0.36)], -0.63, -0.45)
    pocket = lambda: prism([(-0.34, 0.12), (0.34, 0.12), (0.34, -0.22), (0.24, -0.34), (-0.24, -0.34), (-0.34, -0.22)], -0.71, -0.56)
    strap = lambda s: loft(WL.smooth([(s * 0.44, 0.3, -0.6), (s * 0.48, 0.92, -0.58), (s * 0.5, 1.06, -0.4), (s * 0.5, 1.07, 0.3), (s * 0.46, 0.92, 0.57), (s * 0.3, 0.0, 0.57), (s * 0.2, -0.8, 0.5)], 60), [0.075] * 60, 14)
    ex += [("Torso", [(0, -0.82, 0, 2.12, 0.36, 1.14)], GRASS)]
    ms = [("Torso", bib, GRASS, "grass"), ("Torso", pocket, GRASS_D, "grass")] + [("Torso", (lambda s=s: strap(s)), GRASS_D, "grass") for s in (-1, 1)] + [("Torso", BTN(s * 0.44, 0.3, 0.1, -0.7), YELLOW, "plain") for s in (-1, 1)]
    return Q(SKIN_B, ("fk_puff", CHEST), 3602, 0.62, ex, ms, ((-0.42, GRASS), (-0.6, WHITE), (-2, "#E8743B")), 0.5, kind="cardi", main=BUTTER, inner=BUTTER, waist=GRASS, arm=BUTTER, sleeve=0.0)


FK_CAST = {"fk_sb": sb(), "fk_sb_d": sb(True), "fk_br": br(), "fk_br_d": br(True), "fk_sb_s": sb_s(), "fk_br_s": br_s()}


def check(name):
    s = FK_CAST[name]
    return list(DR.check_gaps(s)) + list(DR.mesh_check(name, s)) + list(DR.side_check(s)) + list(PK.hair_dig(s))


def dye(eng, name):
    """새봄 머리: 연보라에서 끝의 조금 진한 보라로 이어지는 색을 머릿결 그림에 곱해 넣음."""
    out = os.path.join(eng, "assets", "avatars_classic", name)
    f = os.path.join(out, "hair.png")
    im = np.asarray(Image.open(f).convert("RGB"), dtype=np.float32)
    k = np.array([_ss(v, 0.5, 1.0) for v in np.linspace(0.0, 1.0, im.shape[0])])[:, None, None]   # 그림 맨 위 = 뿌리
    Image.fromarray(np.clip(im * (PK.hexc(LILAC) * (1 - k) + PK.hexc(LILAC_D) * k) / 255.0, 0, 255).astype(np.uint8)).save(f)
    f = os.path.join(out, "avatar.json")
    av = json.load(open(f))
    next(a for a in av["accessories"] if a["id"] == name + "_ghair")["tint"] = [1.0, 1.0, 1.0]
    json.dump(av, open(f, "w"))


def build(eng, name):
    PK.PK_CAST = dict(PK.PK_CAST, **FK_CAST)
    PK.build(eng, name)
    if "_sb" in name:
        dye(eng, name)


if __name__ == "__main__":
    eng = sys.argv[1]
    names = sys.argv[2:] or list(FK_CAST)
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
