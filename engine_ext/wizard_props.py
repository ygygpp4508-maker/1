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
    k.sphere(0.09, (0, 1.62, 0), "#7fcfff", rough=0.1, emit=2.0)
    k.torus(0.15, 0.022, (0, 1.6, 0), SILVER, rot=(90, 0, 0), rough=0.2)                 # 왕관 테
    for a in range(9):                                                                    # 얼음 결정 왕관 (곧게 선 가시)
        ang = a * 2 * math.pi / 9
        h = 0.3 if a % 2 else 0.2
        _seg(k, (math.cos(ang) * 0.15, 1.6, math.sin(ang) * 0.15),
             (math.cos(ang) * 0.17, 1.6 + h, math.sin(ang) * 0.17), 0.03, 0.004, "#9fdcff", rough=0.08, emit=1.0, sides=6)
    _seg(k, (0, 1.62, 0), (0, 1.98, 0), 0.03, 0.003, "#cfeeff", rough=0.05, emit=1.6, sides=6)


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


# ------------------------------------------------------------------ 수여식 / 전투 / 각성 소품
def _text(k, body, size, color, emit, extrude=0.06, font="BlackHanSans-Regular.ttf"):
    """root 에 붙는 글자 (앞 -y 에서 읽힘, 가운데 정렬, 바닥 z=0 이 글자 가운데)."""
    import os
    import bpy
    import sets as S
    cu = bpy.data.curves.new("wz_txt", "FONT")
    cu.body = body
    try:
        cu.font = bpy.data.fonts.load(os.path.join(os.environ.get("NG_FONTS", "/tmp/fonts"), font), check_existing=True)
    except Exception:
        pass
    cu.size = size
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    cu.extrude = extrude
    cu.bevel_depth = extrude * 0.3
    ob = bpy.data.objects.new("wz_txt", cu)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = k.root
    ob.rotation_euler = (math.radians(90), 0, 0)
    ob.data.materials.append(S.mat("wz_txt_%s_%d" % (color.strip("#"), int(emit * 10)), color, 0.4, emit=emit))
    return ob


def crystal_orb(k, state="glow"):
    """수정 구슬 (지름 1.6, 가운데 z=0.8). state: glow(은은한 푸른빛) / white(S등급, 하얗게 타오름) /
    grey(F등급, 탁하게 흐려짐) / shards(깨진 조각)."""
    if state == "shards":
        rnd = random.Random(5)
        for _ in range(26):
            a, b = rnd.uniform(0, 2 * math.pi), rnd.uniform(-1, 1)
            r = rnd.uniform(0.6, 2.2)
            k.box((rnd.uniform(0.12, 0.35), rnd.uniform(0.08, 0.2), rnd.uniform(0.15, 0.4)),
                  (math.cos(a) * r, math.sin(a) * r, 0.8 + b * r * 0.6), "#cfe4ff",
                  rot=(rnd.uniform(0, 90), rnd.uniform(0, 90), rnd.uniform(0, 90)), rough=0.05, emit=1.5, bevel=0.0)
        k.sphere(0.35, (0, 0, 0.8), "#fff2c0", rough=0.1, emit=12.0)
        return
    col, e = {"glow": ("#4a78d0", 0.45), "white": ("#f4f8ff", 3.0), "grey": ("#868a92", 0.1)}[state]
    import bmesh
    bm = bmesh.new()                                                                # 매끈한 완전 구 (면이 보이지 않게 촘촘히)
    bmesh.ops.create_uvsphere(bm, u_segments=72, v_segments=48, radius=0.8)
    k._ob(bm, col, (0, 0, 0.8), (0, 0, 0), 0.3, e, 0.0, True)
    for j in range(2):
        k.torus(1.05 + 0.15 * j, 0.025, (0, 0, 0.8), "#c9a24a", rot=(70 + 40 * j, 20 * j, 0), seg=72, ring=12, rough=0.3,
                emit=0.0 if state == "grey" else 0.6)


def glyph(k, body="S", color="#eaf4ff", size=1.6, emit=8.0):
    _text(k, body, size, color, emit)


def rune_circle(k, r=2.2, color="#ffd56a"):
    """태초 각성 때 리안 주위를 도는 오리지널 기호 고리 (원·선 조합, 실제 문자 아님). 수평 고리, z=0."""
    k.torus(r, 0.03, (0, 0, 0), color, emit=6.0)
    k.torus(r * 0.82, 0.02, (0, 0, 0), color, emit=4.0)
    for i in range(12):
        a = 2 * math.pi * i / 12
        cx, cy = math.cos(a) * r * 0.91, math.sin(a) * r * 0.91
        kind = i % 4
        if kind == 0:
            k.torus(0.12, 0.015, (cx, cy, 0), color, emit=7.0)
        elif kind == 1:
            k.box((0.03, 0.3, 0.02), (cx, cy, 0), color, rot=(0, 0, math.degrees(a)), emit=7.0, bevel=0.0)
            k.box((0.18, 0.03, 0.02), (cx, cy, 0), color, rot=(0, 0, math.degrees(a)), emit=7.0, bevel=0.0)
        elif kind == 2:
            k.sphere(0.06, (cx, cy, 0), color, emit=9.0)
            k.torus(0.16, 0.012, (cx, cy, 0), color, emit=5.0)
        else:
            k.box((0.03, 0.26, 0.02), (cx, cy, 0), color, rot=(0, 0, math.degrees(a) + 30), emit=7.0, bevel=0.0)
            k.box((0.03, 0.26, 0.02), (cx, cy, 0), color, rot=(0, 0, math.degrees(a) - 30), emit=7.0, bevel=0.0)


def bolt(k, color="#ff7a2a", length=14.0, w=0.35, emit=2.2):
    """주문 빛줄기: +y 로 뻗는 빛 기둥 (두꺼운 심 + 옅은 겉)."""
    k.cyl(w * 0.45, length, (0, length / 2, 0), "#ffffff", rot=(90, 0, 0), r2=w * 0.3, sides=10, emit=emit * 1.5)
    k.cyl(w, length, (0, length / 2, 0), color, rot=(90, 0, 0), r2=w * 0.7, sides=12, emit=emit)
    k.sphere(w * 1.6, (0, length, 0), color, emit=emit)


def ice_burst(k):
    """얼음 결정 파편 덩어리 (세라핀이 자기 얼음에 맞는 순간 / 분수가 얼 때)."""
    rnd = random.Random(9)
    for _ in range(18):
        a, b = rnd.uniform(0, 2 * math.pi), rnd.uniform(0.2, 1.2)
        h = rnd.uniform(0.6, 1.8)
        k.cyl(rnd.uniform(0.12, 0.25), h, (math.cos(a) * b, math.sin(a) * b, h / 2), "#c8eeff",
              rot=(rnd.uniform(-25, 25), rnd.uniform(-25, 25), 0), r2=0.01, sides=6, rough=0.05, emit=1.2)


def smoke_puff(k):
    rnd = random.Random(4)
    for _ in range(7):
        k.sphere(rnd.uniform(0.15, 0.3), (rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), rnd.uniform(0, 0.6)), "#9a9a9e",
                 rough=1.0)


def leaves_fall(k):
    rnd = random.Random(6)
    for _ in range(7):
        k.sphere(0.12, (rnd.uniform(-0.6, 0.6), rnd.uniform(-0.3, 0.3), rnd.uniform(0, 1.4)),
                 rnd.choice(("#b8642a", "#c88a3a", "#8a4a22")), scale=(0.5, 1.0, 0.1), rough=0.9)


def bark_chips(k):
    """태초 지팡이가 깨어날 때 떨어지는 껍질 조각."""
    rnd = random.Random(8)
    for _ in range(14):
        k.box((0.06, 0.18, 0.02), (rnd.uniform(-0.3, 0.3), rnd.uniform(-0.2, 0.2), rnd.uniform(0, 1.2)), "#6e5a48",
              rot=(rnd.uniform(0, 180), rnd.uniform(0, 180), 0), rough=0.9, bevel=0.0)


def gold_burst(k, r=4.0, n=60):
    """보스가 흩어질 때 / 마법이 원래 주인에게 돌아갈 때의 빛 조각."""
    rnd = random.Random(12)
    for _ in range(n):
        a, b = rnd.uniform(0, 2 * math.pi), rnd.uniform(-1, 1)
        d = rnd.uniform(0.3, r)
        k.box((0.12, 0.12, 0.12), (math.cos(a) * d * math.sqrt(1 - b * b), math.sin(a) * d * math.sqrt(1 - b * b),
                                   b * d), rnd.choice(("#ffd56a", "#fff3c4", "#9fd8ff", "#c9a8ff")),
              rot=(rnd.uniform(0, 90), rnd.uniform(0, 90), 0), emit=10.0, bevel=0.0)


def float_lantern(k, lit=True):
    """떠 있는 등불 한 개 (꺼지는 장면 클로즈업용)."""
    k.cyl(0.32, 0.55, (0, 0, 0.27), "#ffc070" if lit else "#4a4238", sides=6, emit=3.2 if lit else 0.0)
    k.cyl(0.42, 0.35, (0, 0, 0.72), "#2a2420", r2=0.05, sides=6)
    k.cyl(0.38, 0.08, (0, 0, -0.04), "#2a2420", sides=6)


def fallen_wand(k, grade="A"):
    """쓰러진 사람 옆에 떨어진 지팡이 (바닥에 눕힘, 지팡이가 리안 쪽으로 기우는 장면은 yaw/pitch path 로)."""
    grade_wand(k, grade)


def sky_crack_glow(k):
    """하늘의 금이 닫힐 때 금빛 선 (넓은 판)."""
    for (x, z, L, a) in ((0, 0, 18, -60), (5, -4, 12, -100), (-6, -5, 10, -30)):
        k.box((L, 0.2, 0.6), (x, 0, z), "#ffd56a", rot=(0, a, 0), emit=8.0, bevel=0.0)



# ------------------------------------------------------------------ 반으로 갈라지는 달 (10편 코르소 수정)
MOON = "#e6e4f4"


def half_moon_bm(r, side, seed=11):
    """반쪽 달 메시 (bmesh): 구를 x=0 에서 자르고, 자른 면 가장자리를 들쭉날쭉하게 + 구멍을 막음."""
    import bmesh
    rnd = random.Random(seed + (side > 0))
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=64, v_segments=40, radius=r)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(1, 0, 0),
                           clear_inner=side > 0, clear_outer=side < 0)
    teeth = {}
    for v in bm.verts:
        if abs(v.co.x) < 1e-3:
            k = int((v.co.z + r) / (0.11 * r))
            if k not in teeth:
                teeth[k] = (0.09 * r if k % 2 else 0.0) + rnd.uniform(0.0, 0.05 * r)
            v.co.x = side * teeth[k]
    bmesh.ops.holes_fill(bm, edges=bm.edges[:], sides=0)
    return bm


def _craters(k, r, side=0):
    rnd = random.Random(21 + side)
    for _ in range(14):                                                        # 크레이터 (앞면 안쪽에 납작하게 박힌 얼룩)
        x = rnd.uniform(-0.6, 0.6) * r
        if side and x * side < 0.1 * r:
            continue
        z = rnd.uniform(-0.6, 0.6) * r
        t = 1 - (x / r) ** 2 - (z / r) ** 2
        if t < 0.35:
            continue
        rr = rnd.uniform(0.05, 0.11) * r
        k.sphere(rr, (x, math.sqrt(t) * r - rr * 0.32, z), "#c4c0d6", scale=(1.0, 0.35, 1.0), rough=0.9, emit=0.4)


def moon_full(k, r=10.0):
    """갈라지기 전 둥근 달."""
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=64, v_segments=40, radius=r)
    k._ob(bm, MOON, (0, 0, 0), (0, 0, 0), 0.6, 0.55, 0.0, True)
    for side in (-1, 1):
        _craters(k, r, side)


def moon_half(k, side, r=10.0):
    """반쪽 달 (평평한 갈라진 면이 x=0, 둥근 쪽이 side 방향). 앞(+y)에 크레이터."""
    k._ob(half_moon_bm(r, side), MOON, (0, 0, 0), (0, 0, 0), 0.6, 0.55, 0.0, True)
    _craters(k, r, side)


def moon_rift(k, r=10.0):
    """갈라진 달 사이의 보랏빛 틈: 들쭉날쭉한 빛 줄기 + 옅은 보라 안개판."""
    rnd = random.Random(5)
    pts = [(rnd.uniform(-0.06, 0.06) * r, -1.05 * r + i * 0.15 * r) for i in range(15)]
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        _seg(k, (x0, 0, z0), (x1, 0, z1), 0.05 * r, 0.05 * r, "#b48cff", rough=0.5, emit=6.0, sides=8)


def moon_crackline(k, r=10.0):
    """갈라지기 직전 달 표면에 번지는 금 (앞 +y 에 붙음)."""
    rnd = random.Random(5)
    pts = [(rnd.uniform(-0.06, 0.06) * r, -0.95 * r + i * 0.135 * r) for i in range(15)]
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        _seg(k, (x0, 0, z0), (x1, 0, z1), 0.018 * r, 0.018 * r, "#2a1440", rough=0.9, sides=6)
        _seg(k, (x0, 0.02 * r, z0), (x1, 0.02 * r, z1), 0.007 * r, 0.007 * r, "#c9a0ff", rough=0.5, emit=5.0, sides=6)
    for (a, b) in ((4, 0.3), (9, -0.28), (11, 0.22)):                          # 잔금
        x0, z0 = pts[a]
        _seg(k, (x0, 0, z0), (x0 + b * r, 0, z0 + 0.12 * r), 0.01 * r, 0.004 * r, "#2a1440", rough=0.9, sides=6)

BUILDERS = {
    "moon_half_L": lambda k: moon_half(k, -1), "moon_half_R": lambda k: moon_half(k, 1), "moon_rift": moon_rift,
    "moon_crackline": moon_crackline, "moon_full": moon_full,"twig_wand": twig_wand, "origin_wand": origin_wand, "frost_crown": frost_crown,
            "frost_crown_broken": lambda k: frost_crown(k, broken=True), "wand_wall": wand_wall}
for _g in "SABCD":
    BUILDERS["wand_" + _g] = (lambda g: (lambda k: grade_wand(k, g)))(_g)

_W = dict(size=(0.3, 2.6, 0.3), hand=True, grip=(0.0, 0.0, -1.0), hold_rot=(-90.0, 0.0, 0.0))
BUILDERS.update({
    "orb": crystal_orb, "orb_white": lambda k: crystal_orb(k, "white"), "orb_grey": lambda k: crystal_orb(k, "grey"),
    "orb_shards": lambda k: crystal_orb(k, "shards"),
    "glyph_S": lambda k: glyph(k, "S", "#eaf4ff", 1.6, 8.0), "glyph_F": lambda k: glyph(k, "F", "#8a8e96", 1.6, 0.6),
    "glyph_taecho": lambda k: glyph(k, "태초", "#ffd56a", 9.0, 9.0),
    "rune_circle": rune_circle, "bolt_fire": lambda k: bolt(k, "#ff6a2a"), "bolt_ice": lambda k: bolt(k, "#8fe0ff"),
    "bolt_zap": lambda k: bolt(k, "#f4f07a", w=0.22), "bolt_purple": lambda k: bolt(k, "#9a5cff", w=0.5),
    "bolt_gold": lambda k: bolt(k, "#ffd56a", length=22.0, w=0.6, emit=6.0),
    "ice_burst": ice_burst, "smoke_puff": smoke_puff, "leaves_fall": leaves_fall, "bark_chips": bark_chips,
    "gold_burst": gold_burst, "float_lantern": float_lantern, "float_lantern_off": lambda k: float_lantern(k, False),
    "sky_crack_glow": sky_crack_glow,
})
for _g in "SABCD":
    BUILDERS["fallen_" + _g] = (lambda g: (lambda k: grade_wand(k, g)))(_g)

SIZES = {n: dict(_W) for n in ("twig_wand", "origin_wand", "frost_crown", "frost_crown_broken", "wand_S", "wand_A",
                               "wand_B", "wand_C", "wand_D")}
SIZES["wand_wall"] = dict(size=(14.4, 0.6, 10.4))
SIZES.update({
    "moon_half_L": dict(size=(10.0, 20.0, 20.0)), "moon_half_R": dict(size=(10.0, 20.0, 20.0)),
    "moon_rift": dict(size=(5.0, 1.0, 22.0)), "moon_full": dict(size=(20.0, 20.0, 20.0)), "moon_crackline": dict(size=(2.0, 0.5, 20.0)),
    "orb": dict(size=(2.2, 2.2, 1.6)), "orb_white": dict(size=(2.2, 2.2, 1.6)), "orb_grey": dict(size=(2.2, 2.2, 1.6)),
    "orb_shards": dict(size=(4.0, 4.0, 3.0)), "glyph_S": dict(size=(1.4, 0.2, 1.6)), "glyph_F": dict(size=(1.4, 0.2, 1.6)),
    "glyph_taecho": dict(size=(18.0, 0.4, 9.0)), "rune_circle": dict(size=(4.6, 4.6, 0.1)),
    "bolt_fire": dict(size=(0.8, 14.0, 0.8)), "bolt_ice": dict(size=(0.8, 14.0, 0.8)), "bolt_zap": dict(size=(0.6, 14.0, 0.6)),
    "bolt_purple": dict(size=(1.0, 14.0, 1.0)), "bolt_gold": dict(size=(1.2, 22.0, 1.2)),
    "ice_burst": dict(size=(2.6, 2.6, 1.8)), "smoke_puff": dict(size=(1.0, 1.0, 1.0)), "leaves_fall": dict(size=(1.2, 0.6, 1.4)),
    "bark_chips": dict(size=(0.6, 0.4, 1.2)), "gold_burst": dict(size=(8.0, 8.0, 8.0)),
    "float_lantern": dict(size=(0.9, 0.9, 1.0)), "float_lantern_off": dict(size=(0.9, 0.9, 1.0)),
    "sky_crack_glow": dict(size=(20.0, 1.0, 10.0)),
    "fallen_S": dict(size=(0.3, 2.4, 0.3)), "fallen_A": dict(size=(0.3, 2.4, 0.3)), "fallen_B": dict(size=(0.3, 2.4, 0.3)),
    "fallen_C": dict(size=(0.3, 2.4, 0.3)), "fallen_D": dict(size=(0.3, 2.4, 0.3)),
})
