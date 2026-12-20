# -*- coding: utf-8 -*-
"""18편 "사형수 100명이 풀섬에 보내졌다" 소품. 전부 직접 모델링 (2026-12, 상업용 OK). 완전 오리지널 동양풍 가상 왕국.

cv_props.py 와 같은 방식: kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (gr_props_install.py).
바닥 z = 0, 앞 = +y (카메라 쪽), 캐릭터 키 약 5. 글씨는 Black Han Sans (OFL, 상업용 OK).
실존 국가 휘장·실존 궁궐·특정 작품의 인물/문양을 닮지 않은 창작 소품.

반짝임(z-fighting) 방지: 같은 방향 면은 0.04 이상 떨어뜨림, 판 위 글씨는 판 앞면에서 0.06 띄움, 감싸는 띠는 몸에서 0.06 이상.
가는 선·촘촘한 격자·작은 점 무늬 없음. 반투명 재질 없음(빛은 불투명 발광 재질). 풀은 가는 풀잎 대신 굵은 잎 다발 + 둥근 덩어리.

손 소품 (hand=True): 원점 = 쥐는 자리, 앞(+y) = 몸에서 먼 쪽.
- seed_glow: 주먹 크기 금빛 천년 씨앗 (높이 0.8, 바닥 z 0). seed_glow_big: 바닥에 놓인 같은 씨앗 (지름 0.8, 짧은 뿌리 4가닥).
- prisoner_tag (글자 "류"), prisoner_tag_jin ("진"), prisoner_tag_soha ("소하"), prisoner_tag_x ("죄"):
  가로 0.9 x 세로 1.2 나무 패, 위에 끈 고리. 원점 = 패 가운데 뒷면, 앞 +y. 다른 글자: make_tag("글자", "제12호") 또는
  register_tag("이름") 하면 BUILDERS["prisoner_tag_<이름>"] 가 생김.
- sword (소하의 곧은 칼, 날 +y 3.3, 손잡이 -y): kingdom 의 옛 "sword" 를 덮어씀. 같은 칼 sword_soha.
- scroll_decree: 감독관이 펼쳐 든 두루마리 (가로 1.9, 세로 2.4, 종이 앞면 +y, 원점 = 아래 축 가운데).
- rope: 둘둘 감은 굵은 새끼줄 뭉치 (손).
놓는/입는 소품:
- sign_rusty / sign_rusty_b / sign_rusty_c: 땅에 꽂힌 녹슨 나무 팻말 ("죄수 제27호 / 천화 12년", 기울기 서로 다름). 원점 = 기둥이 땅에 박힌 점.
- grass_tuft_s / _m / _l (높이 0.9 / 1.8 / 3.2), grass_tuft (= _m). grass_wither / _s / _l: 누렇게 시들어 처진 같은 덩어리.
- grass_wrap_ankle: 발목 감는 풀 (원점 = 다리 가운데 바닥, 안쪽 반지름 0.78: 다리 1x1 상자 모서리에서 0.07 띄움, 높이 ~1.1).
- grass_mound_a / _b / _c: 사람이 웅크린 모양 풀무덤 (a 무릎 꿇고 엎드림, b 무릎 끌어안고 앉음, c 옆으로 웅크려 누움). grass_mound = a.
  grass_mound_wither_a/b/c: 시든 색.
- rope_belt: 허리 새끼줄 (원점 = 몸통 가운데 띠 높이, 몸통 2x1 둘레에서 0.1 띄운 둥근 사각 고리, 앞 매듭 + 늘어진 두 끝).
- scabbard: 허리 칼집 (칼 꽂힘). scabbard_empty: 빈 칼집. 원점 = 허리 매는 자리, 칼집은 -y(뒤) 로 뻗고 끝이 25도 아래, 손잡이 +y.
- beast_grass: 풀로 된 거대한 짐승 (사슴+늑대 섞인 오리지널 네 발 짐승, 키 약 14, 머리 +y). 굵은 풀잎 덩어리 몸, 나무 뿔, 빛나는 초록 눈.
  빈 물체 "beast_head" (목 뿌리 피벗, rotation_euler.x 로 고개 끄덕임), "beast_jaw" (아래턱, rotation_euler.x + 이 입 벌림).
  beast_grass_roar: 입 벌림 + 고개 듦. beast_wither: 시든 색, 고개 숙임, 눈 흐림.
- seed_wind: 짐승이 뿜는 풀씨 바람. 불투명 초록 덩어리 36개가 원점에서 +y 로 16 흘러가며 퍼짐 (2초 = 48프레임 주기로 끝없이 반복,
  나타날 때·사라질 때 크기 0 → 이음매 없음). 원점 = 짐승 입.
- boat: 나무 배 (길이 14 = x, 뱃머리 -x, 돛 하나). 용골 바닥 z 0, 갑판 윗면 z 2.2 (감독관 서는 자리 = 원점 + (0, -1, 2.2)).
- wind_arrow: 떠 있는 바람 방향 화살표 (길이 4, 끝이 +x, 가운데 원점, 앞 +y 로 보임, 위에 "바람" 글씨). 빈 물체 "wind_arrow_bob" 아래.
- counter_100 ("남은 사형수 100명"), counter_30 ("30명", 빨강), counter_100_30 ("100 → 30"), counter_1 ("돌아온 건 1명", 금빛):
  가로 6, 가운데 원점, +y 를 봄.
- plum_tree_dead: 궁궐 정원의 죽은 매화나무 (높이 약 8, 마른 검은 가지, 둥근 돌 화단). 꽃 없음.
"""
import math
import random

import game_props as G

_mesh, _seg, _tube, _prism, _lathe, _group, _round_rect, _plate, _blade = (
    G._mesh, G._seg, G._tube, G._prism, G._lathe, G._group, G._round_rect, G._plate, G._blade)

# ------------------------------------------------------------------ 색
INK = "#1c1d22"
GOLD = "#ffb21e"
GOLD_HI = "#ffe27a"
GOLD_DK = "#c98a1a"
LEAF = "#7cc94a"
LEAF_G = ("#4f9a32", "#5fae3a", "#6fbf42", "#88d050", "#3f8a2c")
GRASS_CORE = "#3f7f2a"
WITHER = ("#b8973e", "#c9a64a", "#a8853a", "#d4b660", "#9a7834")
WITHER_CORE = "#8a6c2c"
WOOD = "#9a6a3e"
WOOD_LT = "#c49a64"
WOOD_DK = "#5e3d22"
WOOD_GREY = "#7a6a58"
WOOD_GREY_DK = "#544638"
RUST = "#8a4a26"
RUST_DK = "#5e3018"
STRAW = "#c9a86a"
STRAW_DK = "#a8874e"
PAPER = "#efe4c8"
RED = "#b8322c"
LACQ = "#1e1b1f"
STEEL = "#c8ced6"
STEEL2 = "#8f98a2"
SAIL = "#e8dfc8"
SAIL_BAND = "#b0623a"
EYE = "#7dff6a"
STONE = "#8d8f8a"
STONE_DK = "#6c6e69"
BARK_DEAD = "#3a322d"
BARK_DEAD2 = "#2c2622"
UI_EDGE = "#7dffb0"
UI_BG = "#10201a"


# ------------------------------------------------------------------ 도우미
def _txt(k, body, loc, size, color, emit=0.0, rot=None, yaw=0.0, extrude=0.012, align="CENTER"):
    ob = G._text(k, body, loc, size, color, emit=emit, yaw=yaw, extrude=extrude, align=align)
    if rot is not None:
        ob.rotation_euler = tuple(math.radians(a) for a in rot)
    return ob


def _fcurves(idb):
    ad = idb.animation_data
    if ad is None or ad.action is None:
        return []
    act = ad.action
    try:
        return list(act.fcurves)
    except AttributeError:
        pass
    out = []
    try:
        from bpy_extras import anim_utils
        cb = anim_utils.action_get_channelbag_for_slot(act, ad.action_slot)
        if cb is not None:
            return list(cb.fcurves)
    except Exception:
        pass
    for layer in act.layers:
        for strip in layer.strips:
            for cb in strip.channelbags:
                out += list(cb.fcurves)
    return out


def _loop(idb, interp="BEZIER"):
    for fc in _fcurves(idb):
        for kp in fc.keyframe_points:
            kp.interpolation = interp
        if not any(m.type == "CYCLES" for m in fc.modifiers):
            fc.modifiers.new("CYCLES")


def _pivot(k, name, loc, fn, rot=(0, 0, 0)):
    piv = _group(k, fn, loc, rot)
    piv.name = name
    return piv


_LEAF_BASES = []


def _leaf_free(p, min_d=0.14):
    """덮개 잎끼리 밑동이 너무 붙으면(면이 겹쳐 반짝일 수 있음) 건너뜀."""
    for q in _LEAF_BASES:
        if (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 + (p[2] - q[2]) ** 2 < min_d * min_d:
            return False
    _LEAF_BASES.append(p)
    return True


def _leaf(k, base, d, length, width, color, bend=0.35, flat=0.38, rough=0.7):
    """굵은 잎 하나: base 에서 방향 d 로 length, 끝으로 갈수록 가늘어지고 아래로 휨 (둥근 끝, 잎 두께 = width*flat)."""
    from mathutils import Vector
    b = Vector(base)
    dv = Vector(d).normalized()
    pts, rad = [], []
    n = 6
    for i in range(n):
        t = i / (n - 1)
        p = b + dv * (length * t)
        p.z -= bend * length * t * t
        pts.append(tuple(p))
        rad.append(width * (0.55 + 0.75 * math.sin(math.pi * min(0.92, 0.18 + t * 0.85))) * (1.0 - 0.55 * t))
    rad[-1] = max(0.05, width * 0.2)
    side = dv.cross(Vector((0, 0, 1)))
    up = dv.cross(side) if side.length > 1e-3 else Vector((1, 0, 0))
    return _tube(k, pts, rad, color, sides=8, rough=rough, flat=flat, up=tuple(up))


def _clump(k, cx, cy, h, r, cols, core, rnd, n=None, droop=0.0, z0=0.0):
    """굵은 풀 덩어리: 둥근 밑동 + 굵은 잎 n 장. 안쪽 잎은 곧게 서고 바깥 잎은 둥글게 벌어짐 (빽빽해서 거미 다리처럼 안 보이게).
    droop (시듦): 잎 끝이 꺾여 처지지만 땅 밑으로는 안 내려감."""
    k.sphere(r * 0.7, (cx, cy, z0 + h * 0.18), core, scale=(1.0, 1.0, 0.8), rough=0.85)
    n = n or max(12, int(12 + r * 10))
    for i in range(n):
        a = 2 * math.pi * i * 0.618 * 1.0 + rnd.uniform(-0.2, 0.2)       # 황금각으로 고르게
        ring = (i + 0.5) / n                                             # 0 안쪽(서는 잎) .. 1 바깥(벌어진 잎)
        elev = math.radians(84 - 50 * ring + rnd.uniform(-5, 5) - droop * 18)
        L = h * (1.05 - 0.4 * ring) * rnd.uniform(0.88, 1.05) * (1.0 - 0.15 * droop)
        bx = cx + math.cos(a) * r * 0.45 * ring
        by = cy + math.sin(a) * r * 0.45 * ring
        bz = z0 + h * (0.1 + 0.12 * (1 - ring))
        d = (math.cos(a) * math.cos(elev), math.sin(a) * math.cos(elev), math.sin(elev))
        w = max(0.12, r * 0.24) * rnd.uniform(0.85, 1.1)
        bend = (0.12 + 0.2 * ring) * (1 + droop * 1.4)
        bend = min(bend, max(0.05, (bz + L * d[2] - 0.12) / max(L, 1e-3) * 0.95))     # 끝이 땅 위
        _leaf(k, (bx, by, bz), d, L, w, cols[i % len(cols)], bend=bend)


# ------------------------------------------------------------------ 천년 씨앗
def _seed(k, s=1.0, z=0.0):
    """금빛 씨앗 (높이 0.8*s): 위가 뾰족한 물방울 몸 + 감싸는 굵은 금 골 4줄(몸에 반쯤 묻힘) + 작은 새싹 잎 2장."""
    prof = [(0.0, 0.0), (0.16, 0.02), (0.27, 0.1), (0.31, 0.24), (0.29, 0.4), (0.22, 0.56), (0.12, 0.7), (0.0, 0.8)]
    _lathe(k, [(r * s, z + zz * s) for r, zz in prof], GOLD, sides=32, rough=0.3, emit=0.8)
    for i in range(4):                                              # 골: 몸 표면을 따라가는 관 (중심이 표면 안쪽 → 반쯤 묻힘)
        a = math.radians(45 + 90 * i)
        pts = []
        for (r, zz) in prof[1:-1]:
            rr = (r - 0.012) * s
            pts.append((rr * math.cos(a), rr * math.sin(a), z + zz * s))
        _tube(k, pts, 0.035 * s, GOLD_HI, sides=8, rough=0.25, emit=1.6)
    for sd in (-1, 1):                                              # 꼭지 새싹
        _leaf(k, (0, 0, z + 0.76 * s), (sd * 0.7, 0.2, 0.7), 0.32 * s, 0.07 * s, "#8ff06a", bend=0.15, flat=0.45)


def seed_glow(k):
    """손에 든 천년 씨앗 (주먹 크기, 높이 0.8): 밝은 금빛 발광 (불투명)."""
    _seed(k, 1.0)


def seed_glow_big(k):
    """바닥(뿌리 사이)에 놓인 천년 씨앗 (지름 0.8, 높이 1.07) + 땅으로 파고드는 짧은 금빛 뿌리 4가닥."""
    _seed(k, 1.33, 0.0)
    for i in range(4):
        a = math.radians(20 + 90 * i)
        pts = [(0.3 * math.cos(a), 0.3 * math.sin(a), 0.12), (0.55 * math.cos(a), 0.55 * math.sin(a), 0.06),
               (0.8 * math.cos(a + 0.2), 0.8 * math.sin(a + 0.2), -0.05)]
        _tube(k, pts, [0.07, 0.055, 0.04], GOLD_DK, sides=8, rough=0.4, emit=1.5)


# ------------------------------------------------------------------ 죄수 나무 패
def make_tag(k, name, num=None):
    """가로 0.9 세로 1.2 두께 0.1 나무 패 (원점 = 뒷면 가운데, 앞 +y). 위에 끈 구멍 2개 + 끈 고리. 큰 글자 name + 작은 번호."""
    _plate(k, 0.9, 1.2, 0.1, WOOD_LT, 0.0, 0.05, 0.0, r=0.14, rough=0.75)
    fy = 0.1 + 0.06                                                                 # 앞면 0.1 에서 0.06 띄움
    sz = 0.5 if len(name) == 1 else (0.34 if len(name) == 2 else 0.26)
    _txt(k, name, (0, fy, 0.08), sz, INK, extrude=0.012)
    _txt(k, num or "사형수", (0, fy, -0.4), 0.14, "#5a2a1a", extrude=0.01)
    pts = [(-0.28, 0.05, 0.52), (-0.36, 0.05, 0.8), (-0.2, 0.05, 1.05), (0, 0.05, 1.12), (0.2, 0.05, 1.05),
           (0.36, 0.05, 0.8), (0.28, 0.05, 0.52)]
    _tube(k, pts, 0.035, STRAW_DK, sides=8, rough=0.8)


def prisoner_tag(k):
    """류의 나무 죄수 패 (글자 "류")."""
    make_tag(k, "류", "사형수 칠십삼")


def prisoner_tag_jin(k):
    make_tag(k, "진", "사형수 열하나")


def prisoner_tag_soha(k):
    make_tag(k, "소하", "사형수 마흔")


def prisoner_tag_x(k):
    """이름 없는 엑스트라 패 ("죄")."""
    make_tag(k, "죄", "사형수")


# ------------------------------------------------------------------ 녹슨 팻말
def _sign(k, num, date, tilt, yaw, seed):
    """땅에 꽂힌 녹슨 나무 팻말: 기둥(0.3 각) + 판(2.6 x 1.7) + 녹슨 쇠띠 2개 + 굵은 못. tilt 도 기울임(x 축), yaw 도 돌림."""
    rnd = random.Random(seed)

    def body(kk):
        kk.box((0.32, 0.3, 3.6), (0, -0.2, 1.3), WOOD_GREY_DK, rot=(0, rnd.uniform(-2, 2), 0), rough=0.9, bevel=0.06)
        # 판 (약간 비뚤게)
        _plate(kk, 2.6, 1.7, 0.16, WOOD_GREY, 0.0, 0.0, 2.35, r=0.18, rough=0.9)
        # 판 가장자리 썩은 홈 대신 어두운 덧댄 쪽판 (판 앞면 0.08 → 쪽판 앞면 0.08+0.06)
        for zz in (1.72, 2.98):
            kk.box((2.75, 0.08, 0.22), (0, 0.08 + 0.04 + 0.06, zz), RUST, rough=0.85, bevel=0.03)     # 녹슨 쇠띠 (앞면 0.22)
            for sx in (-1.15, 1.15):
                kk.sphere(0.07, (sx, 0.24, zz), RUST_DK, scale=(1, 0.6, 1), rough=0.7)              # 못 머리
        fy = 0.08 + 0.06
        _txt(kk, "죄수 제%s호" % num, (0, fy, 2.55), 0.4, "#2a1d16", extrude=0.012)
        _txt(kk, date, (0, fy, 2.02), 0.27, "#3a2618", extrude=0.012)
        # 녹물 얼룩: 판 앞에 묻힌 납작 덩어리 (앞면에서 0.06 이상 튀어나와 겹치지 않게 앞으로 둥글게)
        for (x, z) in ((-0.95, 2.75), (0.9, 1.9)):
            kk.sphere(0.16, (x, 0.08, z), RUST, scale=(1.3, 0.55, 0.9), rough=0.8)
    _group(k, body, (0, 0, 0), rot=(tilt, 0, yaw))
    # 기둥 밑 흙 둔덕 + 굵은 풀 몇 장
    k.sphere(0.55, (0, -0.2, -0.12), "#5a4a32", scale=(1.2, 1.0, 0.45), rough=0.95)
    for i in range(5):
        a = 2 * math.pi * i / 5 + 0.3
        _leaf(k, (0.3 * math.cos(a), -0.2 + 0.3 * math.sin(a), 0.05), (math.cos(a), math.sin(a), 1.1), 0.8, 0.13,
              LEAF_G[i % 5], bend=0.4)


def sign_rusty(k):
    """녹슨 팻말 1 (죄수 제27호 / 천화 12년 봄, 앞으로 6도 기울어짐)."""
    _sign(k, "27", "천화 12년 봄", -6, 4, 1)


def sign_rusty_b(k):
    """녹슨 팻말 2 (제31호 / 천화 12년 여름, 뒤로 12도 + 옆으로 돌아감)."""
    _sign(k, "31", "천화 12년 여름", 12, -14, 2)


def sign_rusty_c(k):
    """녹슨 팻말 3 (제46호 / 천화 12년 가을, 앞으로 18도 크게 기울어짐)."""
    _sign(k, "46", "천화 12년 가을", -18, 9, 3)


# ------------------------------------------------------------------ 풀 덩어리
def _tuft(k, h, r, cols, core, seed, droop=0.0):
    rnd = random.Random(seed)
    _clump(k, 0, 0, h, r, cols, core, rnd, droop=droop)
    if r > 0.8:                                                       # 큰 덩어리: 옆에 작은 덩어리 2개 더
        for (dx, dy, s) in ((r * 0.75, -r * 0.3, 0.6), (-r * 0.7, r * 0.25, 0.55)):
            _clump(k, dx, dy, h * s, r * s, cols, core, rnd, droop=droop)


def grass_tuft_s(k):
    """발목 높이 풀 덩어리 (높이 0.9)."""
    _tuft(k, 0.95, 0.55, LEAF_G, GRASS_CORE, 11)


def grass_tuft_m(k):
    """무릎 높이 풀 덩어리 (높이 1.8)."""
    _tuft(k, 1.8, 0.85, LEAF_G, GRASS_CORE, 12)


def grass_tuft_l(k):
    """가슴 높이 덤불 (높이 3.2)."""
    _tuft(k, 3.2, 1.5, LEAF_G, GRASS_CORE, 13)


def grass_tuft(k):
    grass_tuft_m(k)


def grass_wither_s(k):
    _tuft(k, 0.8, 0.5, WITHER, WITHER_CORE, 11, droop=0.7)


def grass_wither(k):
    """누렇게 시들어 처진 풀 덩어리 (grass_tuft_m 과 같은 덩어리, 잎이 아래로 처짐)."""
    _tuft(k, 1.6, 0.85, WITHER, WITHER_CORE, 12, droop=0.7)


def grass_wither_l(k):
    _tuft(k, 2.8, 1.5, WITHER, WITHER_CORE, 13, droop=0.7)


def grass_wrap_ankle(k):
    """발목 감는 풀: 다리(1x1 상자) 둘레를 굵은 풀줄기 2가닥이 나선으로 감아 오름 (안쪽 반지름 0.78) + 땅에서 솟은 잎."""
    R = 0.84
    for ph, col in ((0.0, "#4f9a32"), (math.pi, "#6fbf42")):
        pts = []
        for i in range(25):
            t = i / 24
            a = ph + t * 2.4 * math.pi
            pts.append((R * math.cos(a), R * math.sin(a), 0.12 + 0.95 * t))
        _tube(k, pts, [0.075 + 0.02 * math.sin(i * 0.9) for i in range(25)], col, sides=10, rough=0.75)
        tip = pts[-1]
        _leaf(k, tip, (math.cos(ph + 2.4 * math.pi), math.sin(ph + 2.4 * math.pi), 0.9), 0.5, 0.12, "#88d050",
              bend=0.2)
    rnd = random.Random(5)
    for i in range(8):
        a = 2 * math.pi * i / 8 + rnd.uniform(-0.2, 0.2)
        _leaf(k, (1.0 * math.cos(a), 1.0 * math.sin(a), 0.02), (math.cos(a) * 0.6, math.sin(a) * 0.6, 1.0),
              rnd.uniform(0.5, 0.8), 0.13, LEAF_G[i % 5], bend=0.35)
    for i in range(6):                                                # 땅 밑동 덩어리 (다리 바깥)
        a = 2 * math.pi * i / 6 + 0.4
        k.sphere(0.22, (1.05 * math.cos(a), 1.05 * math.sin(a), 0.04), GRASS_CORE, scale=(1.2, 1.2, 0.6), rough=0.85)


# ------------------------------------------------------------------ 풀무덤 (웅크린 사람 모양)
def _mound(k, pose, cols, core, seed):
    """사람이 웅크린 모양: 둥근 덩어리(몸통·머리·무릎·팔)를 굵은 잎이 촘촘히 덮음."""
    rnd = random.Random(seed)
    _LEAF_BASES.clear()
    if pose == "a":       # 무릎 꿇고 앞으로 엎드림 (머리 +y)
        blobs = [((0, -0.4, 0.9), 1.0, (1.0, 1.25, 0.8)), ((0, 0.95, 0.75), 0.55, (1, 1, 0.95)),
                 ((0.65, -1.2, 0.45), 0.5, (0.9, 1.4, 0.8)), ((-0.65, -1.2, 0.45), 0.5, (0.9, 1.4, 0.8)),
                 ((0.75, 0.6, 0.35), 0.35, (0.9, 1.5, 0.8)), ((-0.75, 0.6, 0.35), 0.35, (0.9, 1.5, 0.8))]
    elif pose == "b":     # 무릎 끌어안고 앉아 고개 숙임
        blobs = [((0, -0.3, 1.25), 0.85, (1.0, 0.8, 1.35)), ((0, 0.05, 2.45), 0.5, (1, 1, 0.95)),
                 ((0.45, 0.55, 1.3), 0.42, (0.9, 0.9, 1.6)), ((-0.45, 0.55, 1.3), 0.42, (0.9, 0.9, 1.6)),
                 ((0.4, 0.4, 0.35), 0.45, (1.0, 1.6, 0.75)), ((-0.4, 0.4, 0.35), 0.45, (1.0, 1.6, 0.75))]
    else:                 # 옆으로 웅크려 누움 (머리 +x)
        blobs = [((0, 0, 0.6), 0.75, (1.6, 0.95, 0.8)), ((1.45, 0.1, 0.55), 0.5, (1, 1, 0.95)),
                 ((-0.6, 0.65, 0.45), 0.45, (1.0, 1.4, 0.8)), ((-1.3, 0.3, 0.35), 0.4, (1.3, 0.9, 0.75)),
                 ((0.6, 0.6, 0.45), 0.35, (0.9, 1.3, 0.8))]
    for (c, r, sc) in blobs:
        k.sphere(r, c, core, scale=sc, rough=0.9)
        # 덩어리 표면에서 바깥쪽으로 굵은 잎 (아래쪽 반은 생략)
        n = int(10 + r * 14)
        for i in range(n):
            u = rnd.uniform(0, 2 * math.pi)
            v = rnd.uniform(-0.1, 1.0)
            el = math.asin(max(-0.2, min(0.98, v)))
            nx, ny, nz = math.cos(u) * math.cos(el), math.sin(u) * math.cos(el), math.sin(el)
            px = c[0] + nx * r * sc[0] * 0.85
            py = c[1] + ny * r * sc[1] * 0.85
            pz = c[2] + nz * r * sc[2] * 0.85
            if pz < 0.05 or not _leaf_free((px, py, pz), 0.16):
                continue
            _leaf(k, (px, py, pz), (nx, ny, nz + 0.6), rnd.uniform(0.45, 0.8) * (0.7 + r * 0.4), 0.12 + r * 0.05,
                  cols[i % len(cols)], bend=0.45)
    # 바닥 둘레 풀
    for i in range(12):
        a = 2 * math.pi * i / 12
        rr = 1.5 if pose != "b" else 1.1
        _leaf(k, (rr * math.cos(a), rr * math.sin(a) * (1.2 if pose == "a" else 0.9), 0.02),
              (math.cos(a), math.sin(a), 0.9), rnd.uniform(0.5, 0.75), 0.13, cols[(i + 2) % len(cols)], bend=0.4)


def grass_mound_a(k):
    """풀무덤 a: 무릎 꿇고 앞으로 엎드린 모양 (길이 약 3.6, 높이 1.8)."""
    _mound(k, "a", LEAF_G, GRASS_CORE, 21)


def grass_mound_b(k):
    """풀무덤 b: 무릎 끌어안고 앉아 고개 숙인 모양 (높이 약 3.2)."""
    _mound(k, "b", LEAF_G, GRASS_CORE, 22)


def grass_mound_c(k):
    """풀무덤 c: 옆으로 웅크려 누운 모양 (길이 약 4, 높이 1.4)."""
    _mound(k, "c", LEAF_G, GRASS_CORE, 23)


def grass_mound(k):
    grass_mound_a(k)


def grass_mound_wither_a(k):
    _mound(k, "a", WITHER, WITHER_CORE, 21)


def grass_mound_wither_b(k):
    _mound(k, "b", WITHER, WITHER_CORE, 22)


def grass_mound_wither_c(k):
    _mound(k, "c", WITHER, WITHER_CORE, 23)


# ------------------------------------------------------------------ 풀 짐승
def _beast(k, cols, core, antler, eye, eye_emit, jaw_open, head_pitch, seed):
    """네 발 풀 짐승 (사슴 몸 + 늑대 머리, 키 약 14, 머리 +y). 18.8 크기로 만들고 0.75 배로 줄임."""
    _group(k, lambda kk: _beast_body(kk, cols, core, antler, eye, eye_emit, jaw_open, head_pitch, seed), (0, 0, 0),
           scale=0.75)


def _beast_body(k, cols, core, antler, eye, eye_emit, jaw_open, head_pitch, seed):
    rnd = random.Random(seed)
    _LEAF_BASES.clear()

    def cover(c, r, sc, n, Lmul=1.0, wmul=1.0, below=-0.3, kk=None):
        kk = kk or k
        for i in range(n):
            u = rnd.uniform(0, 2 * math.pi)
            v = rnd.uniform(below, 1.0)
            el = math.asin(max(-0.95, min(0.98, v)))
            nx, ny, nz = math.cos(u) * math.cos(el), math.sin(u) * math.cos(el), math.sin(el)
            p = (c[0] + nx * r * sc[0] * 0.88, c[1] + ny * r * sc[1] * 0.88, c[2] + nz * r * sc[2] * 0.88)
            d = (nx, ny - 0.5, nz + 0.25)                              # 잎이 뒤로 흐르게 (털 결)
            if not _leaf_free(p, 0.3):
                continue
            _leaf(kk, p, d, rnd.uniform(0.9, 1.5) * Lmul, 0.26 * wmul, cols[i % len(cols)], bend=0.3, flat=0.4)

    # 몸통
    body_c, body_r, body_s = (0, -0.5, 7.0), 2.4, (1.25, 2.3, 1.15)
    k.sphere(body_r, body_c, core, scale=body_s, rough=0.9)
    k.sphere(2.0, (0, 2.6, 7.6), core, scale=(1.3, 1.2, 1.25), rough=0.9)             # 가슴
    cover(body_c, body_r, body_s, 120)
    cover((0, 2.6, 7.6), 2.0, (1.3, 1.2, 1.25), 50)
    # 다리 4개 (굵은 기둥 + 무릎 덩어리 + 발굽 대신 뿌리 발)
    for sx in (-1, 1):
        for (ly, bend) in ((3.0, 0.4), (-4.2, -0.5)):
            top = (sx * 1.7, ly, 6.2)
            knee = (sx * 1.9, ly + bend, 3.4)
            foot = (sx * 1.9, ly + 0.3, 0.35)
            _tube(k, [top, knee, foot], [1.25, 0.85, 0.72], core, sides=12, rough=0.9)
            k.sphere(0.95, knee, core, scale=(1, 1, 1.1), rough=0.9)
            cover(knee, 0.95, (1, 1, 2.4), 18, 0.8, 0.8, below=-0.6)
            cover(top, 1.0, (1, 1, 1.3), 10, 0.9, 0.9)
            for j in range(5):                                         # 뿌리 발가락
                a = math.radians(-60 + 30 * j + (90 if True else 0))
                _tube(k, [foot, (foot[0] + 0.7 * math.cos(a), foot[1] + 0.7 * math.sin(a), 0.15)], [0.3, 0.16],
                      WOOD_DK, sides=8, rough=0.85)
            k.sphere(0.8, (foot[0], foot[1], 0.4), WOOD_DK, scale=(1, 1.1, 0.6), rough=0.85)
    # 꼬리 (풀 다발)
    _tube(k, [(0, -5.6, 7.6), (0, -7.0, 7.2), (0, -7.8, 6.0)], [0.6, 0.45, 0.3], core, sides=10, rough=0.9)
    for i in range(9):
        a = 2 * math.pi * i / 9
        _leaf(k, (0, -7.6, 6.4), (math.cos(a) * 0.6, -0.6, math.sin(a) * 0.6 - 0.4), 1.4, 0.24, cols[i % 5], bend=0.3)

    # 머리 (목 뿌리 피벗 beast_head)
    def head(kk):
        # 목: 피벗(0,0,0) → 머리
        _tube(kk, [(0, 0, 0), (0, 1.2, 1.8), (0, 2.2, 3.2)], [1.6, 1.25, 1.05], core, sides=14, rough=0.9)
        cover((0, 1.1, 1.6), 1.3, (1.0, 1.0, 1.4), 40, 1.0, 0.9)
        hc = (0, 2.6, 3.6)
        kk.sphere(1.35, hc, core, scale=(1.0, 1.1, 0.95), rough=0.9)
        cover(hc, 1.35, (1.0, 1.1, 0.95), 26, 0.75, 0.8, below=0.1)
        # 위 주둥이 (늑대): 앞으로 길게
        _tube(kk, [(0, 3.3, 3.7), (0, 4.4, 3.55), (0, 5.2, 3.35)], [0.85, 0.7, 0.5], core, sides=12, rough=0.9)
        kk.sphere(0.32, (0, 5.45, 3.45), WOOD_DK, scale=(1.2, 0.8, 0.8), rough=0.6)    # 코 (나무 옹이)
        # 아래턱 (피벗 beast_jaw: 턱 관절)
        def jaw(kj):
            _tube(kj, [(0, 0, 0), (0, 1.1, -0.15), (0, 1.9, -0.1)], [0.6, 0.48, 0.36], core, sides=12, rough=0.9)
            for sx in (-1, 1):                                              # 나무 이빨 (굵은 원뿔)
                for j in range(3):
                    kj.cyl(0.1, 0.32, (sx * (0.28 - 0.05 * j), 0.9 + 0.35 * j, 0.42), "#e6dcbf",
                           r2=0.02, sides=8, rough=0.5, bevel=0.0)
            kj.sphere(0.4, (0, 1.1, 0.12), "#1f3a1a", scale=(0.8, 1.6, 0.35), rough=0.9)   # 입 안 (어두운 초록)
        _pivot(kk, "beast_jaw", (0, 3.4, 3.1), jaw, rot=(-jaw_open, 0, 0))
        for sx in (-1, 1):                                                  # 윗니
            for j in range(3):
                kk.cyl(0.1, 0.32, (sx * (0.36 - 0.05 * j), 4.3 + 0.32 * j, 3.0), "#e6dcbf", r2=0.02,
                       rot=(180, 0, 0), sides=8, rough=0.5, bevel=0.0)
        # 눈 (빛나는 초록, 아몬드 모양): 머리 표면에서 반쯤 튀어나옴
        for sx in (-1, 1):
            kk.sphere(0.32, (sx * 0.92, 3.35, 4.05), eye, scale=(0.7, 1.4, 0.75), rough=0.2, emit=eye_emit)
            kk.sphere(0.42, (sx * 0.92, 3.25, 4.4), core, scale=(0.9, 1.5, 0.45), rough=0.9)     # 눈두덩
        # 귀 (큰 잎 2장)
        for sx in (-1, 1):
            _leaf(kk, (sx * 0.8, 2.2, 4.6), (sx * 0.9, -0.5, 0.9), 1.4, 0.4, cols[1], bend=0.15, flat=0.35)
        # 나무 뿔 (사슴): 두 갈래 큰 가지 + 곁가지
        for sx in (-1, 1):
            b0 = (sx * 0.6, 2.4, 4.7)
            b1 = (sx * 1.4, 2.0, 6.4)
            b2 = (sx * 2.4, 1.2, 8.0)
            b3 = (sx * 2.9, 0.9, 9.6)
            _tube(kk, [b0, b1, b2, b3], [0.32, 0.26, 0.2, 0.13], antler, sides=10, rough=0.8)
            for (p, d, L) in ((b1, (sx * 0.1, 1.0, 1.0), 1.6), (b2, (-sx * 0.4, 0.6, 1.0), 1.7),
                              (b2, (sx * 1.0, 0.0, 0.7), 1.3), (b3, (sx * 0.2, 0.9, 0.6), 1.0)):
                from mathutils import Vector
                dv = Vector(d).normalized() * L
                e = (p[0] + dv.x, p[1] + dv.y, p[2] + dv.z)
                m = ((p[0] + e[0]) / 2, (p[1] + e[1]) / 2 + 0.1, (p[2] + e[2]) / 2 + 0.15)
                _tube(kk, [p, m, e], [0.17, 0.13, 0.1], antler, sides=8, rough=0.8)
            for j in range(2):                                         # 뿔에 걸린 잎 덩어리
                q = (b1, b2)[j]
                _leaf(kk, q, (sx * 0.5, 0.4, -0.3), 0.8, 0.2, cols[(j + 2) % 5], bend=0.3)
    _pivot(k, "beast_head", (0, 3.6, 8.6), head, rot=(head_pitch, 0, 0))


def beast_grass(k):
    """풀 짐승 (기본: 입 살짝 벌림, 고개 정면)."""
    _beast(k, LEAF_G, GRASS_CORE, "#6b4a2c", EYE, 6.0, 8, 0, 31)


def beast_grass_roar(k):
    """풀 짐승 울부짖음: 입 크게 벌림 + 고개 듦."""
    _beast(k, LEAF_G, GRASS_CORE, "#6b4a2c", EYE, 8.0, 38, 14, 31)


def beast_wither(k):
    """시든 풀 짐승: 누렇게 마름, 고개 숙임, 눈 빛 꺼짐."""
    _beast(k, WITHER, WITHER_CORE, "#5a4430", "#6a7a4a", 0.6, 4, -24, 31)


# ------------------------------------------------------------------ 풀씨 바람
def seed_wind(k):
    """풀씨 바람: 불투명 초록 덩어리 36개가 원점에서 +y 로 16 흘러가며 퍼짐. 48프레임 주기, 끝없이 반복."""
    import bpy
    P = 48
    rnd = random.Random(41)
    cols = ("#9be070", "#7cc94a", "#b8ee8a", "#6fbf42")
    root = k.root
    for i in range(36):
        ph = i * P / 36.0
        ax = rnd.uniform(-1, 1)
        az = rnd.uniform(-1, 1)
        r = rnd.uniform(0.18, 0.32)
        before = set(bpy.data.objects)
        k.sphere(r, (0, 0, 0), cols[i % 4], scale=(1.0, 1.5, 0.9), rough=0.6, emit=0.6)
        ob = [o for o in bpy.data.objects if o not in before][0]
        piv = bpy.data.objects.new("seed_wind_%02d" % i, None)
        bpy.context.scene.collection.objects.link(piv)
        piv.parent = root
        ob.parent = piv
        # 한 주기: t=0 원점 크기 0 → 커지며 앞으로 → t=1 거리 16, 크기 0
        for j in range(9):
            t = j / 8
            f = 1 + ((ph + t * P) % P)
            spread = 0.4 + 3.2 * t
            piv.location = (ax * spread + 0.6 * math.sin(t * 6 + i), 16.0 * t, az * spread * 0.7 + 0.5 * math.cos(t * 5 + i))
            s = math.sin(math.pi * t) ** 0.6
            piv.scale = (s, s, s)
            piv.keyframe_insert("location", frame=f)
            piv.keyframe_insert("scale", frame=f)
        # 주기 경계 처리: 키를 프레임 순으로 정렬해 1..P+1 사이를 이음매 없이 (t=0 과 t=1 둘 다 크기 0)
        for fc in _fcurves(piv):
            fc.update()
        _loop(piv, "LINEAR")


# ------------------------------------------------------------------ 나무 배
def boat(k):
    """나무 배 (길이 14 = x, 뱃머리 -x, 폭 4.4): 바닥 z 0, 뱃전 2.6, 갑판 윗면 2.2. 돛대 하나 + 네모 돛 (불투명 무명)."""
    # 선체: 단면(U자)을 x 방향으로 이어 붙임
    L = 14.0
    secs = []
    N = 15
    for i in range(N):
        t = i / (N - 1)
        x = -L / 2 + L * t
        w = 2.2 * (math.sin(math.pi * min(1.0, 0.12 + t * 0.92)) ** 0.6)    # 뱃머리(-x) 뾰족, 고물 조금 넓게
        w = max(w, 0.12)
        zb = 0.0 + 0.9 * (1 - t) ** 4 + 0.5 * t ** 6                         # 뱃머리·고물이 들림
        zt = 2.6 + 0.9 * (1 - t) ** 3 + 0.35 * t ** 4
        secs.append((x, w, zb, zt))
    verts, faces = [], []
    M = 9
    for (x, w, zb, zt) in secs:
        for j in range(M):
            a = math.pi * j / (M - 1)                                          # 0 (오른쪽 위) .. pi (왼쪽 위)
            yy = w * math.cos(a)
            zz = zb + (zt - zb) * (1 - math.sin(a) ** 1.6) if j not in (0, M - 1) else zt
            verts.append((x, yy, zz))
    for i in range(N - 1):
        for j in range(M - 1):
            a0, a1 = i * M + j, i * M + j + 1
            b0, b1 = (i + 1) * M + j, (i + 1) * M + j + 1
            faces.append((a0, b0, b1, a1))
    faces.append(tuple(range(M))[::-1])
    faces.append(tuple(range((N - 1) * M, N * M)))
    for i in range(N - 1):                                                   # 윗면(뚜껑)
        faces.append(((i + 1) * M + M - 1, i * M + M - 1, i * M, (i + 1) * M))
    hull = _mesh(k, verts, faces, WOOD, rough=0.8)
    for p in hull.data.polygons:
        p.use_smooth = True
    # 선체 위 판자 띠 (선체 바깥으로 0.08 띄운 굵은 관 2줄) + 뱃전 테두리
    for (frac, col) in ((0.45, WOOD_DK), (0.8, WOOD_DK)):
        for sd in (-1, 1):
            pts = []
            for (x, w, zb, zt) in secs[1:-1]:
                pts.append((x, sd * (w * math.cos(math.asin(min(1.0, frac))) + 0.08), zb + (zt - zb) * frac))
            _tube(k, pts, 0.09, col, sides=8, rough=0.8)
    # 갑판: 선체 윗면(뱃전 높이) 아래 0.4 에 판 → 선체 안에 넣지 않고, 뱃전보다 낮게 보이도록 두꺼운 판을 선체 위에 얹음
    # (선체 윗면은 2.6 이상, 갑판은 2.2 로 겹치지 않음: 갑판 판은 선체 윗면에 묻힌 부분이 안 보임 → 대신 뱃전 테두리를 세움)
    for sd in (-1, 1):
        pts = [(x, sd * (w + 0.02), zt + 0.12) for (x, w, zb, zt) in secs[1:-1]]
        _tube(k, pts, 0.16, WOOD_DK, sides=10, rough=0.75)
    # 서는 자리: 고물 쪽 판자 단 (윗면 2.2 이 아니라 선체 윗면 2.6 위 → 갑판 윗면 = 선체 윗면 중 가운데가 2.6)
    # 돛대 + 돛
    k.cyl(0.22, 10.0, (-1.0, 0, 2.6 + 5.0), WOOD_DK, sides=14, rough=0.8)
    k.cyl(0.13, 6.2, (-1.0, 0.0, 11.4), WOOD_DK, rot=(90, 0, 0), sides=12, rough=0.8)       # 위 활대 (y 방향)
    k.cyl(0.13, 6.2, (-1.0, 0.0, 4.6), WOOD_DK, rot=(90, 0, 0), sides=12, rough=0.8)        # 아래 활대

    # 돛: 바람에 부푼 네모 천 (활대 사이, x 로 볼록), 두께 0.06 판
    def sail_pts(bulge):
        vs, fs = [], []
        nu, nv = 9, 9
        for i in range(nu):
            for j in range(nv):
                u, v = i / (nu - 1), j / (nv - 1)
                y = -2.9 + 5.8 * u
                z = 4.85 + 6.3 * v
                x = -1.0 + 0.28 - bulge * math.sin(math.pi * u) * math.sin(math.pi * (0.15 + 0.85 * v))
                vs.append((x, y, z))
        for i in range(nu - 1):
            for j in range(nv - 1):
                a = i * nv + j
                fs.append((a, a + nv, a + nv + 1, a + 1))
        return vs, fs
    vs, fs = sail_pts(0.9)
    sail = _mesh(k, vs, fs, SAIL, rough=0.8)
    md = sail.modifiers.new("solid", "SOLIDIFY")
    md.thickness = 0.06
    md.offset = 0.0
    # 돛 무늬: 굵은 띠 2줄 (돛 앞(-x)면에서 0.06 띄운 별도 판)
    for zc in (6.6, 9.4):
        vs2, fs2 = [], []
        nu = 9
        for i in range(nu):
            u = i / (nu - 1)
            y = -2.9 + 5.8 * u
            for dz in (-0.35, 0.35):
                v = (zc + dz - 4.85) / 6.3
                x = -1.0 + 0.28 - 0.9 * math.sin(math.pi * u) * math.sin(math.pi * (0.15 + 0.85 * v)) - 0.1
                vs2.append((x, y * 0.995, zc + dz))
        for i in range(nu - 1):
            fs2.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
        band = _mesh(k, vs2, fs2, SAIL_BAND, rough=0.8)
        md = band.modifiers.new("solid", "SOLIDIFY")
        md.thickness = 0.04
    # 밧줄 (굵게): 돛대 꼭대기 → 뱃머리·고물
    _tube(k, [(-1.0, 0, 12.4), (-4.0, 0, 7.5), (-6.6, 0, 3.6)], 0.06, STRAW_DK, sides=8, rough=0.8)
    _tube(k, [(-1.0, 0, 12.4), (3.0, 0, 7.6), (6.3, 0, 3.0)], 0.06, STRAW_DK, sides=8, rough=0.8)
    # 고물 키 (노)
    _tube(k, [(6.6, 0, 3.4), (7.6, 0, 1.6), (8.0, 0, 0.6)], 0.12, WOOD_DK, sides=8, rough=0.8)
    k.box((0.9, 0.16, 1.4), (8.0, 0, 0.5), WOOD_DK, rot=(0, -20, 0), rough=0.8, bevel=0.05)
    # 등불 (뱃머리, 불투명 발광)
    k.cyl(0.05, 0.7, (-6.9, 0, 4.3), INK, sides=8, bevel=0.0)
    k.sphere(0.32, (-6.9, 0, 3.75), "#ffb347", scale=(1, 1, 1.2), emit=4.0, rough=0.4)


# ------------------------------------------------------------------ 소하의 칼 / 칼집
def sword(k):
    """소하의 곧은 칼 (날 +y 3.3, 손잡이 -y): 은빛 곧은 날, 둥근 검은 코등이, 붉은 끈 감은 검은 손잡이, 쇠 꼭지."""
    _blade(k, 0.2, 3.26, 0.3, 0.08, STEEL, 0.4, 0.9, rough=0.2)
    k.cyl(0.36, 0.1, (0, 0.08, 0), LACQ, rot=(90, 0, 0), sides=24, rough=0.4, bevel=0.02)
    k.cyl(0.13, 0.06, (0, 0.19, 0), STEEL2, rot=(90, 0, 0), sides=16, rough=0.3, bevel=0.0)  # 날밑 쇠
    k.cyl(0.11, 1.0, (0, -0.5, 0), LACQ, rot=(90, 0, 0), sides=16, rough=0.6)
    for i in range(4):                                                    # 붉은 끈 (손잡이 바깥 0.06)
        k.torus(0.13, 0.045, (0, -0.15 - i * 0.24, 0), RED, rot=(90, 0, 0), seg=16, ring=6, rough=0.7)
    k.cyl(0.14, 0.12, (0, -1.04, 0), STEEL2, rot=(90, 0, 0), sides=16, rough=0.35)
    _tube(k, [(0, -1.1, 0), (0.05, -1.3, -0.25), (0.0, -1.35, -0.55)], 0.04, RED, sides=8, rough=0.7)   # 끈 술


def sword_soha(k):
    sword(k)


def _sheath(k, with_sword):
    def body(kk):
        # 칼집: -y 로 3.4 (날 길이 + 여유), 납작한 타원 단면
        _tube(kk, [(0, -0.05, 0), (0, -1.7, 0), (0, -3.45, 0)], [0.2, 0.19, 0.16], LACQ, sides=14, rough=0.35, flat=0.55,
              up=(1, 0, 0))
        k_ = kk
        k_.torus(0.2, 0.05, (0, -0.25, 0), STEEL2, rot=(90, 0, 0), seg=18, ring=6, rough=0.3)        # 입구 쇠고리
        k_.torus(0.19, 0.05, (0, -1.15, 0), RED, rot=(90, 0, 0), seg=18, ring=6, rough=0.7)          # 매는 끈 고리
        k_.sphere(0.17, (0, -3.45, 0), STEEL2, scale=(0.6, 0.9, 1.0), rough=0.3)                    # 끝 쇠
        if with_sword:
            # 꽂힌 칼: 코등이 + 손잡이 (+y)
            k_.cyl(0.36, 0.1, (0, 0.06, 0), LACQ, rot=(90, 0, 0), sides=24, rough=0.4, bevel=0.02)
            k_.cyl(0.11, 1.0, (0, 0.62, 0), LACQ, rot=(90, 0, 0), sides=16, rough=0.6)
            for i in range(4):
                k_.torus(0.13, 0.045, (0, 0.28 + i * 0.24, 0), RED, rot=(90, 0, 0), seg=16, ring=6, rough=0.7)
            k_.cyl(0.14, 0.12, (0, 1.16, 0), STEEL2, rot=(90, 0, 0), sides=16, rough=0.35)
    _group(k, body, (0, 0, 0), rot=(-25, 0, 0))


def scabbard(k):
    """허리 칼집 (칼 꽂힘): 원점 = 허리 매는 자리, 칼집은 뒤(-y)로 뻗고 끝이 25도 아래, 손잡이 앞(+y)."""
    _sheath(k, True)


def scabbard_empty(k):
    """빈 칼집 (칼을 뽑은 뒤)."""
    _sheath(k, False)


# ------------------------------------------------------------------ 새끼줄
def _straw_rope(k, pts, r=0.09):
    """두 가닥을 꼰 굵은 새끼줄 (두 관이 서로 감김)."""
    from mathutils import Vector
    P = [Vector(p) for p in pts]
    n = len(P)
    for ph, col in ((0.0, STRAW), (math.pi, STRAW_DK)):
        out = []
        for i in range(n):
            d = (P[min(n - 1, i + 1)] - P[max(0, i - 1)]).normalized()
            a = d.orthogonal().normalized()
            b = d.cross(a)
            th = ph + i * 1.3
            out.append(tuple(P[i] + (a * math.cos(th) + b * math.sin(th)) * r * 0.55))
        _tube(k, out, r * 0.62, col, sides=8, rough=0.85)


def rope_belt(k):
    """허리 새끼줄: 몸통(2 x 1) 둘레 0.1 밖 둥근 사각 고리 + 앞 매듭 + 늘어진 두 끝."""
    pts = []
    A, B, e = 1.14, 0.64, 4.0
    for i in range(73):
        t = 2 * math.pi * i / 72
        c, s = math.cos(t), math.sin(t)
        x = A * math.copysign(abs(c) ** (2 / e), c)
        y = B * math.copysign(abs(s) ** (2 / e), s)
        pts.append((x, y, 0.06 * math.sin(3 * t)))
    _straw_rope(k, pts, 0.12)
    k.sphere(0.22, (0.35, B + 0.12, 0), STRAW_DK, scale=(1.3, 0.9, 1.0), rough=0.85)       # 매듭
    for sx in (0.2, 0.5):
        _straw_rope(k, [(0.35, B + 0.2, -0.05), (sx, B + 0.3, -0.3), (sx + 0.05, B + 0.28, -0.6)], 0.09)


def rope(k):
    """손에 든 새끼줄 뭉치 (둘둘 감은 고리 3겹 + 늘어진 끝)."""
    for i in range(3):
        pts = [(0.55 * math.cos(2 * math.pi * j / 24), 0.22 * (i - 1), 0.55 * math.sin(2 * math.pi * j / 24) + 0.6)
               for j in range(25)]
        _straw_rope(k, pts, 0.1)
    _straw_rope(k, [(0.55, 0.0, 0.6), (0.7, 0.1, 0.2), (0.6, 0.15, -0.3)], 0.09)


# ------------------------------------------------------------------ 두루마리
def scroll_decree(k):
    """감독관이 펼쳐 든 두루마리 (가로 1.9, 세로 2.4, 종이 +y). 원점 = 아래 축 가운데 (손으로 잡는 곳)."""
    k.cyl(0.11, 2.2, (0, 0, 0), WOOD_DK, rot=(0, 90, 0), sides=14, rough=0.6)
    k.cyl(0.11, 2.2, (0, 0, 2.5), WOOD_DK, rot=(0, 90, 0), sides=14, rough=0.6)
    for z in (0, 2.5):
        for sx in (-1, 1):
            k.sphere(0.15, (sx * 1.15, 0, z), GOLD_DK, rough=0.35)
    _plate(k, 1.9, 2.36, 0.05, PAPER, 0.0, 0.0, 1.25, r=0.02, rough=0.85)
    _plate(k, 1.7, 2.16, 0.05, "#9a2a22", 0.0, -0.06, 1.25, r=0.02, rough=0.7)          # 뒷면 붉은 비단 (종이 뒤 0.06)
    fy = 0.025 + 0.06
    _txt(k, "어명", (0, fy, 2.0), 0.42, "#7a1a14", extrude=0.012)
    for i, line in enumerate(("사형수 백 명", "풀섬으로 보낸다", "천년 씨앗을", "가져오면 사면")):
        _txt(k, line, (0, fy, 1.45 - i * 0.33), 0.2, INK, extrude=0.01)
    k.cyl(0.17, 0.05, (0.55, fy - 0.03, 0.18), "#c0392b", rot=(90, 0, 0), sides=20, rough=0.6, bevel=0.0)  # 붉은 도장 (원)


# ------------------------------------------------------------------ 떠 있는 UI
def wind_arrow(k):
    """떠 있는 바람 방향 화살표 (길이 4, 끝 +x, 가운데 원점, 두께 0.3). 위에 "바람". 빈 물체 wind_arrow_bob 이 1초 주기로 오르내림."""
    def arrow(kk):
        pts = [(-2.0, -0.35), (0.7, -0.35), (0.7, -0.85), (2.0, 0.0), (0.7, 0.85), (0.7, 0.35), (-2.0, 0.35)]
        _prism(kk, pts, 0.3, "#e9fff4", "xz", 0.0, rough=0.4, emit=1.6)
        big = [(-2.2, -0.55), (0.55, -0.55), (0.55, -1.12), (2.32, 0.0), (0.55, 1.12), (0.55, 0.55), (-2.2, 0.55)]
        _prism(kk, big, 0.2, "#22c07a", "xz", -0.1, rough=0.4, emit=1.2)               # 뒤 테두리 (앞면 0 vs 0.15)
        _txt(kk, "바람", (0.0, 0.15 + 0.06, 1.65), 0.6, "#7dffb0", emit=1.6)
    piv = _pivot(k, "wind_arrow_bob", (0, 0, 0), arrow)
    for f, z in ((1, 0.0), (13, 0.18), (25, 0.0)):
        piv.location.z = z
        piv.keyframe_insert("location", frame=f, index=2)
    _loop(piv)


def _counter_panel(k, edge):
    _plate(k, 6.0, 3.6, 0.12, edge, 0.0, -0.06, 0.0, r=0.5, emit=1.2)
    _plate(k, 5.7, 3.3, 0.12, UI_BG, 0.0, 0.0, 0.0, r=0.4, rough=0.4)
    return 0.06 + 0.06


def counter_100(k):
    """떠 있는 숫자판 '남은 사형수 / 100명' (흰 글씨)."""
    fy = _counter_panel(k, UI_EDGE)
    _txt(k, "남은 사형수", (0, fy, 0.95), 0.6, "#cfe9dc", emit=1.5)
    _txt(k, "100명", (0, fy, -0.45), 1.35, "#ffffff", emit=2.5, extrude=0.015)


def counter_30(k):
    """떠 있는 숫자판 '남은 사형수 / 30명' (빨강)."""
    fy = _counter_panel(k, "#ff6a6a")
    _txt(k, "남은 사형수", (0, fy, 0.95), 0.6, "#cfe9dc", emit=1.5)
    _txt(k, "30명", (0, fy, -0.45), 1.35, "#ff4d5a", emit=3.0, extrude=0.015)


def counter_100_30(k):
    """떠 있는 숫자판 '100 → 30' (화살표는 모양으로 그림: 글꼴에 화살표가 없어도 됨)."""
    fy = _counter_panel(k, "#ff6a6a")
    _txt(k, "남은 사형수", (0, fy, 0.95), 0.6, "#cfe9dc", emit=1.5)
    # 앞(+y)에서 보면 +x 가 왼쪽: 100 (왼쪽) → 30 (오른쪽)
    _txt(k, "100", (1.6, fy, -0.45), 1.2, "#ffffff", emit=2.5, extrude=0.015)
    _txt(k, "30", (-1.75, fy, -0.45), 1.2, "#ff4d5a", emit=3.0, extrude=0.015)
    _prism(k, [(0.45, -0.58), (-0.05, -0.58), (-0.05, -0.85), (-0.55, -0.4), (-0.05, 0.05), (-0.05, -0.22), (0.45, -0.22)],
           0.04, "#ffd23a", "xz", fy, emit=2.5)


def counter_1(k):
    """떠 있는 숫자판 '돌아온 건 / 1명' (금빛)."""
    fy = _counter_panel(k, GOLD)
    _txt(k, "돌아온 건", (0, fy, 0.95), 0.6, "#fff3c4", emit=1.5)
    _txt(k, "1명", (0, fy, -0.45), 1.35, GOLD, emit=3.0, extrude=0.015)


# ------------------------------------------------------------------ 죽은 매화나무
def plum_tree_dead(k):
    """궁궐 정원의 죽은 매화나무 (높이 약 8): 비틀린 검은 줄기, 마른 가지(끝도 굵게), 갈라진 껍질 덩어리, 둥근 돌 화단."""
    rnd = random.Random(61)
    # 돌 화단: 둥근 돌 12개 고리 + 흙
    for i in range(12):
        a = 2 * math.pi * i / 12
        k.sphere(0.45, (2.0 * math.cos(a), 2.0 * math.sin(a), 0.3), (STONE, STONE_DK)[i % 2], scale=(1.3, 1.0, 0.75),
                 rough=0.85)
    k.cyl(1.9, 0.3, (0, 0, 0.15), "#4a3a2a", sides=32, rough=0.95, bevel=0.0)
    # 줄기 (비틀림)
    trunk = [(0, 0, 0.0), (0.3, 0.1, 1.2), (-0.1, 0.0, 2.4), (0.4, -0.2, 3.6), (0.1, 0.1, 4.6)]
    _tube(k, trunk, [0.62, 0.5, 0.44, 0.38, 0.32], BARK_DEAD, sides=12, rough=0.95)
    k.sphere(0.4, (0.35, 0.3, 1.9), BARK_DEAD2, scale=(1, 0.7, 1.4), rough=0.95)          # 옹이
    k.sphere(0.32, (-0.25, 0.25, 3.0), BARK_DEAD2, scale=(1, 0.7, 1.3), rough=0.95)
    for (x, y) in ((0.7, 0.3), (-0.6, -0.4), (0.2, -0.7), (-0.3, 0.6)):                  # 뿌리 드러남
        _tube(k, [(0, 0, 0.6), (x, y, 0.45), (x * 1.8, y * 1.8, 0.28)], [0.32, 0.22, 0.14], BARK_DEAD, sides=8,
              rough=0.95)

    def branch(p, d, L, r, depth):
        from mathutils import Vector
        P = Vector(p)
        D = Vector(d).normalized()
        pts = [P]
        for i in range(3):
            D = (D + Vector((rnd.uniform(-0.35, 0.35), rnd.uniform(-0.35, 0.35), rnd.uniform(-0.1, 0.25)))).normalized()
            P = P + D * (L / 3)
            pts.append(P)
        rr = [r, r * 0.85, r * 0.7, max(0.09, r * 0.55)]
        _tube(k, [tuple(q) for q in pts], rr, BARK_DEAD, sides=8, rough=0.95)
        k.sphere(rr[-1], tuple(pts[-1]), BARK_DEAD, rough=0.95)                            # 둥근 끝 (부러진 마디)
        if depth > 0:
            for j in range(2):
                a = rnd.uniform(0, 2 * math.pi)
                nd = (D.x + 0.9 * math.cos(a), D.y + 0.9 * math.sin(a), D.z + 0.2)
                branch(tuple(pts[2 + j % 2]), nd, L * 0.6, max(0.1, r * 0.6), depth - 1)
    for (d, L, r) in (((1, 0.2, 0.8), 3.0, 0.26), ((-1, -0.1, 0.9), 2.8, 0.25), ((0.2, 0.9, 1.0), 2.5, 0.22),
                      ((-0.3, -0.8, 1.0), 2.4, 0.22), ((0.1, 0.1, 1.0), 2.6, 0.24)):
        branch(trunk[-1] if d[2] > 0.95 else trunk[3], d, L, r, 2)
    # 땅에 떨어진 마른 꽃잎 대신 시든 갈색 잎 덩어리 (꽃 없음)
    for i in range(6):
        a = rnd.uniform(0, 2 * math.pi)
        rr = rnd.uniform(0.8, 1.6)
        k.sphere(0.18, (rr * math.cos(a), rr * math.sin(a), 0.33), "#6a5236", scale=(1.4, 1.0, 0.35), rough=0.9)


# ------------------------------------------------------------------ 글자 바꾼 패 등록
BUILDERS = {}


def register_tag(name, num=None):
    """BUILDERS["prisoner_tag_<name>"] 추가 (예: register_tag("담")). SIZES 도 같이."""
    def b(k):
        make_tag(k, name, num)
    b.__doc__ = "나무 죄수 패 (%s)" % name
    key = "prisoner_tag_" + name
    BUILDERS[key] = G._clean(b)
    SIZES[key] = dict(size=(0.9, 0.3, 1.8), hand=True)
    return key


# ------------------------------------------------------------------ 목록
NAMES = ("seed_glow seed_glow_big prisoner_tag prisoner_tag_jin prisoner_tag_soha prisoner_tag_x sign_rusty sign_rusty_b "
         "sign_rusty_c grass_tuft grass_tuft_s grass_tuft_m grass_tuft_l grass_wither grass_wither_s grass_wither_l "
         "grass_wrap_ankle grass_mound grass_mound_a grass_mound_b grass_mound_c grass_mound_wither_a grass_mound_wither_b "
         "grass_mound_wither_c beast_grass beast_grass_roar beast_wither seed_wind boat sword sword_soha scabbard "
         "scabbard_empty rope_belt rope scroll_decree wind_arrow counter_100 counter_30 counter_100_30 counter_1 "
         "plum_tree_dead").split()
BUILDERS.update({n: G._clean(globals()[n]) for n in NAMES})

_HAND = dict(hand=True)
_SW = dict(hand=True, grip=(0.0, 0.0, -2.25), hold_rot=(-90.0, 0.0, 0.0))
SIZES = {
    "seed_glow": dict(size=(0.65, 0.65, 0.85), **_HAND), "seed_glow_big": dict(size=(1.7, 1.7, 1.1)),
    "prisoner_tag": dict(size=(0.9, 0.3, 1.8), **_HAND), "prisoner_tag_jin": dict(size=(0.9, 0.3, 1.8), **_HAND),
    "prisoner_tag_soha": dict(size=(0.9, 0.3, 1.8), **_HAND), "prisoner_tag_x": dict(size=(0.9, 0.3, 1.8), **_HAND),
    "sign_rusty": dict(size=(2.8, 1.2, 3.6)), "sign_rusty_b": dict(size=(2.8, 1.4, 3.6)),
    "sign_rusty_c": dict(size=(2.8, 1.6, 3.5)),
    "grass_tuft": dict(size=(2.4, 2.4, 1.9)), "grass_tuft_m": dict(size=(2.4, 2.4, 1.9)),
    "grass_tuft_s": dict(size=(1.3, 1.3, 0.95)), "grass_tuft_l": dict(size=(6.0, 5.0, 3.4)),
    "grass_wither": dict(size=(2.6, 2.6, 1.5)), "grass_wither_s": dict(size=(1.4, 1.4, 0.8)),
    "grass_wither_l": dict(size=(6.2, 5.2, 2.7)), "grass_wrap_ankle": dict(size=(2.6, 2.6, 1.5)),
    "grass_mound": dict(size=(3.6, 4.6, 2.0)), "grass_mound_a": dict(size=(3.6, 4.6, 2.0)),
    "grass_mound_b": dict(size=(3.0, 3.2, 3.3)), "grass_mound_c": dict(size=(4.6, 3.4, 1.7)),
    "grass_mound_wither_a": dict(size=(3.6, 4.6, 2.0)), "grass_mound_wither_b": dict(size=(3.0, 3.2, 3.3)),
    "grass_mound_wither_c": dict(size=(4.6, 3.4, 1.7)),
    "beast_grass": dict(size=(6.0, 14.0, 14.2)), "beast_grass_roar": dict(size=(6.0, 13.5, 14.3)),
    "beast_wither": dict(size=(6.0, 14.5, 13.3)), "seed_wind": dict(size=(8.0, 16.0, 6.0)),
    "boat": dict(size=(16.0, 6.4, 13.0)),
    "sword": dict(size=(0.75, 4.6, 0.75), **_SW), "sword_soha": dict(size=(0.75, 4.6, 0.75), **_SW),
    "scabbard": dict(size=(0.8, 4.4, 2.2)), "scabbard_empty": dict(size=(0.8, 3.6, 1.8)),
    "rope_belt": dict(size=(2.6, 1.8, 1.2)), "rope": dict(size=(1.4, 0.4, 1.5), **_HAND),
    "scroll_decree": dict(size=(2.6, 0.3, 2.7), **_HAND),
    "wind_arrow": dict(size=(4.6, 0.4, 3.9)),
    "counter_100": dict(size=(6.0, 0.3, 3.6)), "counter_30": dict(size=(6.0, 0.3, 3.6)),
    "counter_100_30": dict(size=(6.0, 0.3, 3.6)), "counter_1": dict(size=(6.0, 0.3, 3.6)),
    "plum_tree_dead": dict(size=(9.0, 9.0, 8.5)),
}
