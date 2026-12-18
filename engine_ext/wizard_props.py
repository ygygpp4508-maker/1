# -*- coding: utf-8 -*-
"""10편 "F급 쓰레기 지팡이가 태초의 지팡이였다" 소품 (전부 직접 모델링, 2026-12).

kingdom_props 끝에 BUILDERS/SIZES 를 합쳐 proplib 에서 쓴다. 손에 드는 지팡이는 +y 가 몸에서 멀어지는 방향,
손잡이 끝 y = -0.6, 지팡이 끝 y = 약 1.8 (길이 2.4).
"""
import math
import random

TWIG = "#6e5a48"       # 회갈색 마른 껍질
TWIG2 = "#8a7560"      # 벗겨진 속살
TWIG3 = "#4f4034"      # 어두운 마디
MOSS = "#6b7d3e"
LEAF_DEAD = "#8a6a3a"
AMBER = "#e9a23b"      # 태초 지팡이 호박색 나무
GOLD = "#ffd56a"
WHITE_L = "#fff6e0"
BLUE_L = "#9fd8ff"
SILVER = "#dfe6ee"
ICE = "#bfeaff"


def _seg(k, p0, p1, r0, r1, color, rough=0.85, emit=0.0, sides=10):
    """p0 -> p1 을 잇는 원뿔대 (반지름 r0 -> r1)."""
    from mathutils import Vector
    a, b = Vector(p0), Vector(p1)
    d = b - a
    q = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_euler()
    rot = tuple(math.degrees(v) for v in q)
    return k.cyl(r0, d.length, tuple((a + b) / 2), color, rot=rot, r2=r1, sides=sides, rough=rough, emit=emit,
                 bevel=0.0)


# 휘어진 마디 세 개 (손잡이 -> 끝). 두 지팡이가 같은 뼈대를 써서 "같은 나뭇가지" 로 보이게
BONES = [(0.0, -0.6, 0.0), (0.03, 0.05, 0.02), (-0.07, 0.62, -0.03), (0.06, 1.2, 0.05), (0.0, 1.78, 0.0)]
RAD = [0.075, 0.066, 0.056, 0.044, 0.03]


def _leaf(k, loc, color, rot, emit=0.0, s=1.0):
    k.sphere(0.13 * s, loc, color, scale=(0.55, 1.0, 0.12), rough=0.7, emit=emit)
    lx, ly, lz = loc
    return k.box((0.012, 0.22 * s, 0.012), (lx, ly - 0.02, lz + 0.006), TWIG3 if not emit else GOLD, rot=rot,
                 emit=emit * 0.6, bevel=0.0)


def twig_wand(k):
    """F급 '쓰레기 지팡이': 마디 셋이 휜 마른 나뭇가지, 벗겨진 껍질, 이끼, 잔가지, 끝의 시든 잎 한 장."""
    rnd = random.Random(7)
    for i in range(4):
        _seg(k, BONES[i], BONES[i + 1], RAD[i], RAD[i + 1], TWIG)
        k.sphere(RAD[i + 1] * 1.25, BONES[i + 1], TWIG3, rough=0.9)                       # 불룩한 마디
    for _ in range(9):                                                                     # 껍질 벗겨진 자리
        i = rnd.randrange(4)
        t = rnd.uniform(0.15, 0.85)
        p = [BONES[i][j] + (BONES[i + 1][j] - BONES[i][j]) * t for j in range(3)]
        r = RAD[i] + (RAD[i + 1] - RAD[i]) * t
        ang = rnd.uniform(0, 2 * math.pi)
        k.box((0.05, 0.12, 0.02), (p[0] + math.cos(ang) * r * 0.92, p[1], p[2] + math.sin(ang) * r * 0.92), TWIG2,
              rot=(0, -math.degrees(ang) + 90, rnd.uniform(-15, 15)), rough=0.9, bevel=0.0)
    for (i, t) in ((0, 0.6), (2, 0.4)):                                                    # 이끼 얼룩
        p = [BONES[i][j] + (BONES[i + 1][j] - BONES[i][j]) * t for j in range(3)]
        k.sphere(RAD[i] * 0.75, (p[0], p[1], p[2] + RAD[i] * 0.7), MOSS, scale=(1.2, 1.8, 0.5), rough=1.0)
    _seg(k, (0.02, 0.6, 0.0), (0.26, 0.86, 0.05), 0.022, 0.008, TWIG)                      # 삐죽한 잔가지
    _seg(k, (0.26, 0.86, 0.05), (0.3, 0.98, 0.08), 0.008, 0.004, TWIG3)
    k.box((0.004, 0.5, 0.004), (0.12, 1.05, 0.06), "#dcdcdc", rot=(0, 0, -28), rough=0.4, bevel=0.0)   # 거미줄 한 가닥
    _seg(k, (0.0, 1.78, 0.0), (0.04, 1.9, 0.03), 0.01, 0.006, TWIG3)                       # 잎자루
    _leaf(k, (0.08, 1.98, 0.02), LEAF_DEAD, rot=(0, 0, -20))
    k.box((0.07, 0.06, 0.03), (0.12, 2.05, 0.02), "#5e4526", rot=(0, 0, 30), rough=1.0, bevel=0.0)    # 말린 잎 끝


def origin_wand(k, crack=0.0):
    """태초의 지팡이 (각성 뒤): 같은 뼈대, 껍질이 벗겨진 호박색 나무 속 금빛 결, 마디마다 빛 고리 (흰/금/청),
    끝에 금빛 잎 세 장과 씨앗 모양 빛."""
    for i in range(4):
        _seg(k, BONES[i], BONES[i + 1], RAD[i], RAD[i + 1], AMBER, rough=0.3, emit=0.35)
        k.sphere(RAD[i + 1] * 1.2, BONES[i + 1], "#c9862a", rough=0.3, emit=0.5)
        for s in range(5):                                                                 # 나이테 같은 금빛 결 (나선)
            for j in range(4):
                t0, t1 = j / 4, (j + 1) / 4
                a0 = 2 * math.pi * s / 5 + t0 * 1.2 + i
                a1 = 2 * math.pi * s / 5 + t1 * 1.2 + i
                p0 = [BONES[i][m] + (BONES[i + 1][m] - BONES[i][m]) * t0 for m in range(3)]
                p1 = [BONES[i][m] + (BONES[i + 1][m] - BONES[i][m]) * t1 for m in range(3)]
                r0 = (RAD[i] + (RAD[i + 1] - RAD[i]) * t0) * 1.01
                r1 = (RAD[i] + (RAD[i + 1] - RAD[i]) * t1) * 1.01
                _seg(k, (p0[0] + math.cos(a0) * r0, p0[1], p0[2] + math.sin(a0) * r0),
                     (p1[0] + math.cos(a1) * r1, p1[1], p1[2] + math.sin(a1) * r1), 0.007, 0.007, GOLD,
                     rough=0.2, emit=3.0, sides=6)
    for (i, col) in ((1, WHITE_L), (2, GOLD), (3, BLUE_L)):                                 # 마디의 빛 고리 셋
        k.torus(RAD[i] * 2.0, 0.008, BONES[i], col, rot=(90, 0, 0), emit=4.0)
    # 손잡이 쪽 뿌리 같은 빛줄기
    for a in range(4):
        ang = a * math.pi / 2 + 0.4
        _seg(k, (math.cos(ang) * 0.07, -0.45, math.sin(ang) * 0.07),
             (math.cos(ang) * 0.12, -0.75, math.sin(ang) * 0.12), 0.012, 0.004, GOLD, rough=0.2, emit=3.0, sides=6)
    _seg(k, (0.0, 1.78, 0.0), (0.0, 1.92, 0.0), 0.016, 0.01, "#f3b650", rough=0.25, emit=3.0)
    for (rz, rx) in ((-50, 15), (0, -20), (50, 15)):                                         # 금빛 잎 세 장 (부채꼴)
        a = math.radians(rz)
        ob = k.sphere(0.13, (0, 0, 0), "#f2c14e", scale=(0.45, 1.0, 0.1), rough=0.3, emit=1.6)
        ob.location = (-math.sin(a) * 0.15, 1.92 + math.cos(a) * 0.15, 0.0)
        ob.rotation_euler = (math.radians(rx), 0, a)
        k.box((0.01, 0.2, 0.01), ob.location, "#fff0b0", rot=(rx, 0, rz), emit=4.0, bevel=0.0)   # 잎맥
    k.sphere(0.05, (0.0, 2.02, 0.0), "#fff3c4", scale=(0.8, 1.25, 0.8), rough=0.2, emit=8.0)   # 씨앗 빛


def frost_crown(k, broken=False):
    """랭킹 1위 세라핀의 '서리왕관': 길고 곧은 백금색 나무, 끝에 얼음 결정 왕관. broken=True 면 가운데가 부러진 반쪽."""
    top = 0.55 if broken else 1.55
    _seg(k, (0, -0.6, 0), (0, top, 0), 0.06, 0.04 if not broken else 0.05, "#e9e2d0", rough=0.35)
    for y in (-0.42, -0.3, -0.18):                                                       # 은 고리 셋
        k.torus(0.068, 0.012, (0, y, 0), SILVER, rot=(90, 0, 0), rough=0.2)
    _seg(k, (0, -0.6, 0), (0, -0.66, 0), 0.07, 0.05, SILVER, rough=0.2)
    for s in range(3):                                                                    # 은 나선 상감
        for j in range(6):
            t0, t1 = j / 6, (j + 1) / 6
            a0, a1 = 2 * math.pi * s / 3 + t0 * 4, 2 * math.pi * s / 3 + t1 * 4
            y0, y1 = -0.1 + t0 * (top + 0.1), -0.1 + t1 * (top + 0.1)
            if y1 > top:
                break
            _seg(k, (math.cos(a0) * 0.052, y0, math.sin(a0) * 0.052), (math.cos(a1) * 0.05, y1, math.sin(a1) * 0.05),
                 0.008, 0.008, SILVER, rough=0.2, sides=6)
    if broken:
        for a in range(6):                                                                # 부러진 날카로운 끝
            ang = a * math.pi / 3
            _seg(k, (math.cos(ang) * 0.03, top, math.sin(ang) * 0.03),
                 (math.cos(ang) * 0.035, top + 0.06 + 0.05 * (a % 2), math.sin(ang) * 0.035), 0.012, 0.002,
                 "#d8d0bc", sides=4)
        return
    k.sphere(0.1, (0, 1.62, 0), ICE, rough=0.1, emit=4.0)
    for a in range(7):                                                                    # 얼음 결정 왕관
        ang = a * 2 * math.pi / 7
        h = 0.32 if a % 2 else 0.22
        _seg(k, (math.cos(ang) * 0.06, 1.6, math.sin(ang) * 0.06),
             (math.cos(ang) * 0.17, 1.6 + h, math.sin(ang) * 0.17), 0.03, 0.004, ICE, rough=0.08, emit=3.0, sides=6)
    _seg(k, (0, 1.62, 0), (0, 2.02, 0), 0.035, 0.003, "#e8f8ff", rough=0.05, emit=6.0, sides=6)


def grade_wand(k, grade="S"):
    """수여식 벽의 등급별 일반 지팡이."""
    spec = {"S": ("#f1ece2", "#cfe8ff", 6.0, SILVER), "A": ("#2b2320", "#ff4a3a", 4.0, "#e8b83a"),
            "B": ("#8a3f2a", "#ffa04a", 2.0, "#b87333"), "C": ("#8b6a44", "#ffe28a", 0.8, "#6b4f33"),
            "D": ("#9a8462", None, 0.0, "#9a8462")}[grade]
    wood, glow, e, ring = spec
    _seg(k, (0, -0.6, 0), (0, 1.6, 0), 0.055, 0.035, wood, rough=0.4 if grade in "SA" else 0.8)
    for y in ((-0.45, -0.3, -0.15) if grade in "SAB" else (-0.4,)):
        k.torus(0.062, 0.011, (0, y, 0), ring, rot=(90, 0, 0), rough=0.3)
    if glow:
        k.sphere(0.06 if grade != "S" else 0.08, (0, 1.66, 0), glow, rough=0.2, emit=e)


def wand_wall(k, rows=10, cols=14, seed=3):
    """각인의 탑 벽: 벌집 칸에 지팡이 손잡이가 삐죽 나온 판 (가로 14, 높이 10, 앞 +y)."""
    rnd = random.Random(seed)
    k.box((cols * 1.0 + 0.4, 0.6, rows * 1.0 + 0.4), (0, -0.3, rows / 2), "#5d5a57", rough=0.95, bevel=0.05)
    for r in range(rows):
        for c in range(cols):
            x = -cols / 2 + 0.5 + c + (0.5 if r % 2 else 0.0)
            if x > cols / 2 - 0.3:
                continue
            z = 0.5 + r
            k.cyl(0.38, 0.2, (x, 0.02, z), "#2a2624", rot=(90, 0, 0), sides=6, rough=0.95, bevel=0.0)   # 육각 칸
            g = rnd.choices("SABCD", weights=(1, 3, 5, 6, 6))[0]
            col = {"S": "#f1ece2", "A": "#2b2320", "B": "#8a3f2a", "C": "#8b6a44", "D": "#9a8462"}[g]
            k.cyl(0.05, 0.5, (x + rnd.uniform(-0.08, 0.08), 0.3, z + rnd.uniform(-0.08, 0.08)), col,
                  rot=(90 + rnd.uniform(-8, 8), rnd.uniform(-8, 8), 0), rough=0.6, bevel=0.0)
            if g in "SA" and rnd.random() < 0.6:
                k.sphere(0.035, (x, 0.56, z), "#cfe8ff" if g == "S" else "#ff4a3a", emit=5.0)


BUILDERS = {"twig_wand": twig_wand, "origin_wand": origin_wand, "frost_crown": frost_crown,
            "frost_crown_broken": lambda k: frost_crown(k, broken=True), "wand_wall": wand_wall}
for _g in "SABCD":
    BUILDERS["wand_" + _g] = (lambda g: (lambda k: grade_wand(k, g)))(_g)

_W = dict(size=(0.3, 2.6, 0.3), hand=True, grip=(0.0, 0.0, -1.0), hold_rot=(-90.0, 0.0, 0.0))
SIZES = {n: dict(_W) for n in ("twig_wand", "origin_wand", "frost_crown", "frost_crown_broken", "wand_S", "wand_A",
                               "wand_B", "wand_C", "wand_D")}
SIZES["wand_wall"] = dict(size=(14.4, 0.6, 10.4))
