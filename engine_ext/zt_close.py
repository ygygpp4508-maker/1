# -*- coding: utf-8 -*-
"""42편 "답을 다 아는데 0점 맞는 아이" 클로즈업 소품. 전부 직접 모델링 (2026-12, 상업용 OK).
완전 오리지널: 실제 상표·작품의 디자인을 닮지 않은 창작 소품. 글자는 엔진의 Black Han Sans (OFL), 한글과 숫자만.

kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (zt_close_install.py). vt_close.py (40편) 의 도우미를 쓴다.
원점 = 바닥 가운데, 폭 6, 높이 7 안 (zt_c_up / zt_c_down 만 폭 10, 높이 14). 앞 = +y (카메라 쪽). 장면 첫 프레임 = 1.
안쪽 도우미의 u 는 화면 가로 (오른쪽이 +), z 는 높이. 실제 x = -u.
반짝임 방지: 같은 방향 면은 0.04 이상 띄우거나 둥근 면으로. 가는 선·촘촘한 무늬·반투명 없음.
"""
import math
import os

import game_props as G
import vt_close as C

_mesh, _lathe, _plate, _keys, _pivot, _ease = C._mesh, C._lathe, C._plate, C._keys, C._pivot, C._ease
_curve, _stube, _blob, _crisp, _bevel, _ramp, _paint = C._curve, C._stube, C._blob, C._crisp, C._bevel, C._ramp, C._paint
_box_b, _extr, _puffy, _closed, _sleeve, _bevel3 = C._box_b, C._extr, C._puffy, C._closed, C._sleeve, C._bevel3
TAU = 2 * math.pi

PAPER, EDGE, GRAY, RING = "#fff6e0", "#a9d3ee", "#a7adb8", "#7d8594"
RED, RED_DK, INK = "#e0322f", "#b01f22", "#2d2f45"
SKY, SKY_DK, NAVY = "#dcebfa", "#9cc4e6", "#24386e"
GOLD, GOLD_HI, GOLD_DK = "#e9b949", "#ffe08a", "#b07f22"
STONE, STONE_HI, STONE_DK, BLUE = "#efe8dc", "#fbf6ec", "#d3cabb", "#8cc4e8"
COPPER, COPPER_HI, COPPER_DK, TEAL, TEAL_DK = "#c77b4a", "#e6a173", "#8d4f2c", "#2fa79b", "#12464a"
PEACH, SKIN, SKIN2, CREAM = "#ffb48a", "#f6cbab", "#f2c09c", "#f8eed8"


# ================================================================== 도우미
def _paper(k, W=5.4, H=6.75, z=3.45, col=PAPER, edge=EDGE):
    """둥근 모서리 종이와 도톰한 테두리 (종이 앞면 y 0.08)."""
    _bevel(_plate(k, W, H, 0.12, edge, 0, 0, z, 0.26, 0.9), 0.03)
    _bevel(_plate(k, W - 0.34, H - 0.34, 0.08, col, 0, 0.09, z, 0.16, 0.92), 0.02)


def _bar(k, u, z, w, h=0.20, col=GRAY, y=0.15):
    """문제 줄을 나타내는 굵은 막대 (왼쪽 끝 = u)."""
    _bevel(_plate(k, w, h, 0.08, col, -(u + w / 2), y, z, h * 0.48, 0.9), 0.02)


def _disc(k, u, z, r, col, y0, y1, emit=0.0):
    _pivot(k, "disc", (-u, 0, z), lambda q: _crisp(_lathe(q, [(0, y0), (r - 0.02, y0), (r, y0 + 0.02), (r, y1 - 0.03), (r - 0.03, y1), (0, y1)], col, sides=56, rough=0.85, emit=emit), 40), rot=(-90, 0, 0))


def _circle(k, u, z, r, num=None, fill=False, tr=0.05, y=0.16):
    """답 동그라미 (고리). num: 안의 숫자, fill: 까맣게 칠한 답."""
    _pivot(k, "ring", (-u, y, z), lambda q: q.torus(r, tr, (0, 0, 0), RING, seg=56, ring=12, rough=0.8), rot=(90, 0, 0))
    if fill:
        _disc(k, u, z, r * 0.80, INK, 0.12, 0.21)
    if num is not None:
        C._text(k, str(num), -u, 0.24 if fill else 0.17, z, r * 1.25, "#ffffff" if fill else RING, 0.03)


def _row(k, z, ans, u0=-0.55, r=0.24, gap=0.62, wbar=1.35, n2=False):
    """작은 문제 한 줄: 왼쪽 막대와 동그라미 다섯."""
    _bar(k, u0 - 0.42 - wbar - 0.05, z + (0.13 if n2 else 0), wbar, 0.18)
    if n2:
        _bar(k, u0 - 0.42 - wbar - 0.05, z - 0.17, wbar * 0.66, 0.18)
    for i in range(5):
        _circle(k, u0 + i * gap, z, r, None, i + 1 == ans, 0.042)


def _stroke(k, P, r, col=RED, y=0.30, n=8):
    """손글씨 획: 화면 좌표 (u, z) 를 잇는 둥근 관. r 은 숫자 하나거나 점마다의 굵기."""
    R = r if isinstance(r, (list, tuple)) else [r * 0.86] + [r] * (len(P) - 2) + [r * 0.80]
    ob = _stube(k, [(-u, y, z) for u, z in P], R, col, n, sides=18, rough=0.55, emit=0.12)
    for (u, z), q in ((P[0], R[0]), (P[-1], R[-1])):
        k.sphere(q, (-u, y, z), col, rough=0.55, emit=0.12)
    return ob


def _star(k, r, col=RED, T=0.20, hi="#ff6a5e"):
    """누나의 별: 끝이 둥근 다섯 갈래 별 (원점 = 가운데, 앞 = +y)."""
    P = []
    for i in range(10):
        a = math.pi / 2 + TAU * i / 10
        if i % 2 == 0:
            P += [(r * math.cos(a + d), r * math.sin(a + d)) for d in (-0.12, 0.12)]
        else:
            P.append((0.52 * r * math.cos(a), 0.52 * r * math.sin(a)))
    O = _closed(P, 6)
    ob = _extr(k, O, -T * r, T * r, col, 0.09 * r, 0.5)
    _paint(ob, lambda x, y, z: _ramp([(0, RED_DK if col == RED else GOLD_DK), (0.45, col), (1, hi)], 0.45 + 0.7 * y / r + 0.22 * z / r), rough=0.5, emit=0.15)


def _starat(k, u, z, r, y=0.34, rot=8, name="star"):
    return _pivot(k, name, (-u, y, z), lambda q: _star(q, r), rot=(0, rot, 0))


def _pop(p, f, s1=1.0, big=1.35):
    """f 에 톡 나타나 f + 5 에 멈춤 (그 앞은 크기 0)."""
    K = [(f, 0.35), (f + 1, 0.95), (f + 2, big), (f + 3, 1.12), (f + 4, 0.95), (f + 5, 1.0), (f + 6, 1.0)]
    if f > 1:
        K = [(1, 0.0)] + ([(f - 1, 0.0)] if f > 2 else []) + K
    _keys(p, "scale", [(g, (s * s1,) * 3) for g, s in K], "LINEAR")


def _slash(k, a, b, r, f0=None, f1=None, star=0.0, y=0.32, sf=None):
    """빨간 빗금 a -> b (화면 좌표), 끝에 별. f0 -> f1 에 그어지고 별은 sf (없으면 f1) 에 톡."""
    du, dz = b[0] - a[0], b[1] - a[1]
    L, t = math.hypot(du, dz), math.degrees(math.atan2(du, dz))

    def b_(q):
        n = 10
        _stube(q, [(-0.035 * L * math.sin(math.pi * i / n), 0, L * i / n) for i in range(n + 1)], [r * (0.62 + 0.42 * math.sin(math.pi * min(1.0, 0.15 + 0.85 * i / n))) for i in range(n + 1)], RED, 3, sides=18, rough=0.55, emit=0.12)
        q.sphere(r * 0.80, (0, 0, 0), RED, rough=0.55, emit=0.12)
        q.sphere(r * 0.62, (0, 0, L), RED, rough=0.55, emit=0.12)
    p = _pivot(k, "slash", (-a[0], y, a[1]), b_, rot=(0, -t, 0))
    if f0:
        K = [] if f0 <= 1 else [(1, (0,) * 3)] + ([(f0 - 1, (0,) * 3)] if f0 > 2 else [])
        for i in range(f1 - f0 + 1):
            e = _ease((i + 0.6) / (f1 - f0 + 0.6))
            K.append((f0 + i, (min(1.0, 0.75 + e), min(1.0, 0.75 + e), max(0.05, e))))
        K.append((f1 + 1, (1, 1, 1)))
        _keys(p, "scale", K, "LINEAR")
    if star:
        s = _starat(k, b[0] + 0.62 * star * du / L, b[1] + 0.62 * star * dz / L, star, y + 0.10)
        if f0:
            _pop(s, sf or f1)
        return p, s
    return p, None


def _glyph(k, ch, size, col, th=0.05, emit=0.1):
    """글자 하나 (가운데 = 원점, 앞면 y + th). 돌려주는 값 = 폭."""
    import bpy
    import proplib
    import sets as S
    font = bpy.data.fonts.load(os.path.join(S.ROOT, "assets", "fonts", "BlackHanSans-Regular.ttf"), check_existing=True)
    cu = bpy.data.curves.new("zt_ch", "FONT")
    cu.body, cu.size, cu.font, cu.extrude, cu.resolution_u = ch, size, font, th, 8
    cu.offset = -0.013 * size                                 # 굵은 글꼴의 획 사이가 붙지 않게 살짝 가늘게
    ob = bpy.data.objects.new("zt_ch", cu)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.update()
    xs, zs = [c[0] for c in ob.bound_box], [c[1] for c in ob.bound_box]
    cu.materials.append(proplib._m(col, 0.6, emit))
    ob.parent = k.root
    ob.location = ((min(xs) + max(xs)) / 2, 0, -(min(zs) + max(zs)) / 2)
    ob.rotation_euler = (math.radians(90), 0, math.radians(180))
    return max(xs) - min(xs)


# ================================================================== 시험지
def _zero(k, r=0.17):
    """손글씨 0 (가운데 = 원점, 폭 1.35, 높이 1.85)."""
    P = []
    for i in range(33):
        a = math.radians(100) + math.radians(384) * i / 32
        q = 1.0 + 0.05 * i / 32
        P.append((0.60 * q * math.cos(a) + 0.06 * math.sin(a), 0.86 * q * math.sin(a)))
    _stroke(k, P, r, y=0.0, n=3)


def _nine(k, r=0.15):
    P = [(0.42 * math.cos(math.radians(20 + 330 * i / 16)), 0.42 + 0.44 * math.sin(math.radians(20 + 330 * i / 16))) for i in range(17)]
    P += [(0.44, 0.55), (0.42, 0.10), (0.30, -0.45), (0.06, -0.86)]
    _stroke(k, P, r, y=0.0, n=4)


ROWS = (3.92, 2.92, 1.92, 0.92)


def _sheet(k, answers=(2, 5, 1, 4)):
    _paper(k)
    _bar(k, -2.30, 6.10, 2.0, 0.30, "#8fb9d8")                # 이름 자리
    _bar(k, -2.30, 5.55, 1.35, 0.22)
    for z, a in zip(ROWS, answers):
        _row(k, z, a, u0=-0.36, r=0.25, gap=0.63, wbar=1.30, n2=True)


def zt_c_sheet0(k):
    """0점 시험지: 큰 빨간 0 이 도장처럼 쿵 (6 에 닿음, 8 에 멈춤), 옆에 누나의 별이 톡 (8 -> 13). 문제마다 빗금과 별."""
    def b(q):
        _sheet(q)
        for i, z in enumerate(ROWS):
            _slash(q, (-2.34, z - 0.36), (-1.36, z + 0.24), 0.09, star=0.30)
        _starat(q, 0.05, 5.62, 0.42, 0.36, -10, "star0")
        p = _pivot(q, "zero", (-1.45, 0.34, 5.58), lambda e: _zero(e, 0.19), rot=(0, 6, 0), scale=1.08)
        A = [(1, 2.05, 3.0), (2, 1.95, 2.6), (3, 1.75, 1.95), (4, 1.45, 1.1), (5, 1.18, 0.35), (6, 1.08, 0.0), (8, 1.08, 0.0), (9, 1.08, 0.0)]
        _keys(p, "location", [(f, (-1.45, 0.34 + y, 5.58)) for f, s, y in A], "LINEAR")
        S = [(1, 2.05, 2.05), (2, 1.95, 1.95), (3, 1.75, 1.75), (4, 1.45, 1.45), (5, 1.18, 1.18), (6, 1.17, 1.00), (7, 1.05, 1.11), (8, 1.08, 1.08), (9, 1.08, 1.08)]
        _keys(p, "scale", [(f, (x, 1.08, z)) for f, x, z in S], "LINEAR")
        return q
    t = _pivot(k, "all", (0, 0, 0), b)
    _pop([c for c in t.children_recursive if c.name.startswith("star0")][0], 8)
    _keys(t, "rotation_euler", [(1, (0, 0, 0)), (5, (0, 0, 0)), (6, (1.6, 0, 0)), (7, (-0.8, 0, 0)), (8, (0, 0, 0)), (9, (0, 0, 0))], "LINEAR", deg=True)


def zt_c_99(k):
    """99점 시험지: 빨간 동그라미 셋과 빗금 하나 (움직임 없음)."""
    _sheet(k, (3, 1, 4, 2))
    for u in (0.72, 1.92):
        _pivot(k, "nine", (-u, 0.34, 5.52), lambda e: _nine(e, 0.15), rot=(0, 5, 0), scale=1.0)
    for i, z in enumerate(ROWS):
        if i == 2:
            _slash(k, (-2.34, z - 0.36), (-1.36, z + 0.24), 0.09, star=0.30)
        else:                                                 # 맞은 문제: 손글씨 동그라미
            P = [(-1.70 + (0.52 + 0.03 * j / 26) * math.cos(math.radians(80 + 372 * j / 26)), z + (0.40 + 0.02 * j / 26) * math.sin(math.radians(80 + 372 * j / 26))) for j in range(27)]
            _stroke(k, P, 0.065, n=3)


def _question(k, num, bars, z0=1.55, r=0.44, ans=None, digits=True, H=6.75, z=3.45):
    """문제 하나를 크게: 번호, 막대, 동그라미 다섯 (u = -2.1 .. 2.1)."""
    _paper(k, 5.8, H, z)
    if num:
        C._text(k, num, 1.95, 0.17, z + H / 2 - 0.95, 1.25 if len(num) < 3 else 1.0, INK, 0.05)
    for u, zz, w in bars:
        _bar(k, u, zz, w, 0.30)
    for i in range(5):
        _circle(k, -2.10 + 1.05 * i, z0, r, i + 1 if digits else None, ans == i + 1, 0.06)


def zt_c_mark(k):
    """빨간 빗금이 크게 그어지고 (1 -> 9) 끝에 별이 톡 (9 -> 14 에 멈춤)."""
    _question(k, None, ((-2.35, 6.00, 4.4), (-2.35, 5.35, 3.0)), z0=1.45, ans=2)
    _slash(k, (-1.75, 2.35), (1.05, 4.45), 0.22, 1, 9, star=0.80, y=0.42)


def zt_c_57(k):
    """57번 문제: 틀린 답, 빗금과 별, 옆에 물음표 낙서 (움직임 없음)."""
    _question(k, "57", ((-0.55, 6.10, 2.9), (-0.55, 5.45, 1.7)), z0=1.45, ans=4)
    _slash(k, (-2.15, 2.60), (-0.62, 4.25), 0.16, star=0.48)
    # 연필로 그린 물음표
    P = [(0.85, 3.72), (0.95, 4.05), (1.28, 4.22), (1.62, 4.05), (1.66, 3.70), (1.42, 3.42), (1.26, 3.18), (1.25, 2.92)]
    _stroke(k, P, 0.095, "#5a6072", 0.24)
    k.sphere(0.13, (-1.25, 0.24, 2.58), "#5a6072", rough=0.7)
    P = [(2.02, 3.95), (2.08, 4.12), (2.24, 4.18), (2.36, 4.06), (2.30, 3.90), (2.20, 3.78), (2.19, 3.66)]
    _stroke(k, P, 0.055, "#8a90a0", 0.22)
    k.sphere(0.075, (-2.19, 0.22, 3.47), "#8a90a0", rough=0.7)


def _pencil(k, L=4.6):
    """큰 연필 (심 끝 = 원점, 몸은 +z)."""
    _lathe(k, [(0, 0), (0.05, 0.02), (0.13, 0.26)], INK, sides=24, rough=0.6)
    _lathe(k, [(0.125, 0.23), (0.36, 0.80)], "#f2d3a0", sides=24, rough=0.85)
    _crisp(_lathe(k, [(0.34, 0.78), (0.385, 0.86), (0.385, L - 0.7), (0, L - 0.7)], "#3f7fd6", sides=6, rough=0.45), 30)
    _lathe(k, [(0, L - 0.76), (0.42, L - 0.76), (0.42, L - 0.36), (0, L - 0.36)], GOLD, sides=32, rough=0.35)
    _lathe(k, [(0, L - 0.42), (0.37, L - 0.42), (0.37, L - 0.12), (0.26, L), (0, L + 0.02)], "#f29bb0", sides=32, rough=0.85)


def zt_c_pick(k):
    """정답 3번이 금빛으로 빛나는데 연필이 그 위에서 머뭇거리다 (7 -> 10) 옆의 2번을 콕 찍음 (17 에 닿음, 20 에 멈춤)."""
    _question(k, None, ((-2.35, 6.05, 4.4), (-2.35, 5.40, 3.0), (-2.35, 4.75, 3.8)), z0=2.55, r=0.44)
    z0, u3, u2 = 2.55, 0.0, -1.05

    def glow(q):
        _disc(q, 0, 0, 0.40, GOLD, 0.11, 0.235, 0.55)
        _pivot(q, "gr", (0, 0.20, 0), lambda e: e.torus(0.50, 0.105, (0, 0, 0), GOLD_HI, seg=56, ring=14, rough=0.35, emit=0.7), rot=(90, 0, 0))
        _pivot(q, "n3", (0, 0.28, 0), lambda e: _glyph(e, "3", 0.60, "#8a5a10", 0.03))
        for i in range(8):
            a = TAU * (i + 0.5) / 8
            _pivot(q, "ray", (0, 0.22, 0), lambda e: _blob(e, [(0, 0, 0.72 + 0.03 * j, 0.055, 0.05, 0.055) for j in range(6)], GOLD_HI, voxel=0.025, smooth=2, rough=0.6, emit=0.8), rot=(0, math.degrees(a), 0))
    g = _pivot(k, "glow", (-u3, 0.0, z0), glow)
    K = [(f, (s, 1, s)) for f, s in ((1, 1.0), (4, 1.10), (7, 1.0), (10, 1.14), (13, 1.0), (16, 1.08), (20, 1.0), (21, 1.0))]
    _keys(g, "scale", K, "LINEAR")
    d = _pivot(k, "dot", (-u2, 0, z0), lambda q: _disc(q, 0, 0, 0.35, INK, 0.12, 0.25))
    _keys(d, "scale", [(1, (0, 1, 0)), (16, (0, 1, 0)), (17, (0.45, 1, 0.45)), (18, (0.85, 1, 0.85)), (19, (1.08, 1, 1.08)), (20, (1, 1, 1)), (21, (1, 1, 1))], "LINEAR")
    p = _pivot(k, "pencil", (0, 0, 0), _pencil, rot=(-46, -34, 0))
    A = [(1, 2.55, 2.9, 1.6), (3, 1.75, 2.75, 1.15), (5, 0.80, 2.62, 0.80), (7, 0.12, 2.56, 0.60), (8, 0.02, 2.54, 0.55), (9, -0.03, 2.60, 0.62), (10, 0.03, 2.55, 0.56), (11, -0.10, 2.70, 0.70), (13, -0.60, 2.86, 0.92), (15, -0.98, 2.76, 0.78), (16, -1.04, 2.62, 0.52), (17, -1.05, 2.55, 0.25), (18, -1.05, 2.55, 0.24), (19, -1.05, 2.57, 0.30), (20, -1.05, 2.56, 0.27), (21, -1.05, 2.56, 0.27)]
    _keys(p, "location", [(f, (-u, y, z)) for f, u, z, y in A], "LINEAR")


def zt_c_rows(k):
    """여덟 문제가 위에서부터 차례로 전부 빨간 빗금과 별 (1 -> 40 뒤 멈춤)."""
    _paper(k, 5.8, 6.85, 3.47)
    for i, a in enumerate((3, 1, 5, 2, 4, 1, 3, 5)):
        z = 6.32 - 0.815 * i
        _row(k, z, a, u0=-0.42, r=0.255, gap=0.68, wbar=1.55)
        f = 1 + round(4.43 * i)
        _slash(k, (-2.42, z - 0.27), (-1.20, z + 0.20), 0.085, f, f + 3, star=0.25, sf=f + 3)


# ================================================================== 편지
LINES = ("나는 만이 행복해", "여기는 점말 좋아", "밥도 맞있고", "경지도 멋져", "마일 웃어")
WRONG = ((0, 3), (1, 4), (2, 3), (3, 1), (4, 0))              # 줄, 글자 자리: 만 점 맞 지 마


def _letter(k, pop=False):
    """하늘색 편지와 남색 손글씨 다섯 줄. pop: 틀린 글자 다섯이 차례로 빨갛게 커짐."""
    _paper(k, 5.9, 6.9, 3.47, SKY, SKY_DK)
    size, em, sp = 0.92, 0.655, 0.34
    for i, line in enumerate(LINES):
        z = 6.02 - 1.27 * i
        w = sum(sp if c == " " else em for c in line)
        u = -w / 2 if i < 2 else -2.52
        _bar(k, -2.55, z - 0.55, 5.1, 0.075, SKY_DK, 0.135)
        for j, ch in enumerate(line):
            if ch == " ":
                u += sp
                continue
            uc, zc = u + em / 2, z + 0.035 * math.sin(2.3 * j + 1.7 * i)
            u += em
            rot = 3.0 * math.sin(1.9 * j + 2.6 * i)
            n = WRONG.index((i, j)) if (i, j) in WRONG else -1
            p = _pivot(k, "ch", (-uc, 0.17, zc), lambda q: _glyph(q, ch, size, NAVY, 0.03), rot=(0, rot, 0))
            if pop and n >= 0:
                f = 2 + 9 * n
                _keys(p, "scale", ([(1, (1, 1, 1))] if f > 1 else []) + [(f, (1, 1, 1)), (f + 1, (0, 0, 0)), (49, (0, 0, 0))], "LINEAR")
                r = _pivot(k, "red", (-uc, 0.22, zc), lambda q: _glyph(q, ch, size, RED, 0.09, 0.30), rot=(0, rot, 0))
                uu = max(-2.0, min(2.0, uc))                  # 커져도 종이 안에
                A = [(f, 1.0, 0.0), (f + 1, 1.10, 0.10), (f + 2, 1.45, 0.35), (f + 3, 1.66, 0.62), (f + 4, 1.76, 0.72), (f + 5, 1.64, 0.66), (f + 6, 1.58, 0.60), (f + 7, 1.60, 0.62), (49, 1.60, 0.62)]
                B = [(1, 0.0)] + ([(f - 1, 0.0)] if f > 2 else [])
                _keys(r, "scale", [(g, (s,) * 3) for g, s in B] + [(g, (s,) * 3) for g, s, y in A], "LINEAR")
                _keys(r, "location", [(1, (-uc, 0.22, zc))] + [(g, (-(uc + (uu - uc) * y / 0.62), 0.22 + 0.5 * y, zc)) for g, s, y in A], "LINEAR")
                _keys(r, "rotation_euler", [(1, (0, rot, 0)), (f, (0, rot, 0)), (f + 3, (0, -7, 0)), (f + 5, (0, 4, 0)), (f + 7, (0, 0, 0)), (49, (0, 0, 0))], "LINEAR", deg=True)


def zt_c_letter(k):
    """누나의 편지 다섯 줄 (움직임 없음)."""
    _letter(k)


def zt_c_letter5(k):
    """같은 편지에서 틀린 글자 만, 점, 맞, 지, 마 가 차례로 빨갛게 커지며 튀어나옴 (시작 2, 11, 20, 29, 38, 45 에 모두 멈춤)."""
    _letter(k, True)


# ================================================================== 암호
def zt_c_code(k):
    """틀린 번호 두 개씩 "3 1 / 5 2 / 4 4" 가 줄로 이어져 글자 "틀", "리", "자" 가 됨 (9, 17, 25 에 톡, 30 에 멈춤)."""
    _paper(k, 5.9, 6.6, 3.45)
    for i, (pair, ch) in enumerate((((3, 1), "틀"), ((5, 2), "리"), ((4, 4), "자"))):
        u0, f = -1.86 + 1.86 * i, 1 + 8 * i
        for j, d in enumerate(pair):
            u = u0 + (-0.44, 0.44)[j]

            def cell(q, d=d):
                _pivot(q, "ring", (0, 0.18, 0), lambda e: e.torus(0.37, 0.055, (0, 0, 0), RED, seg=48, ring=12, rough=0.6, emit=0.12), rot=(90, 0, 0))
                _pivot(q, "num", (0, 0.17, 0), lambda e: _glyph(e, str(d), 0.60, INK, 0.04))
            c = _pivot(k, "cell", (-u, 0, 5.72), cell)
            _keys(c, "scale", [(1, (1, 1, 1))] + ([(f, (1, 1, 1))] if f > 1 else []) + [(f + 2 + j, (1.18, 1, 1.18)), (f + 5 + j, (1, 1, 1)), (31, (1, 1, 1))], "LINEAR")
            # 아래로 모이는 줄
            a, b = (u, 5.24), (u0 + (-0.07, 0.07)[j], 3.62)
            du, dz = b[0] - a[0], b[1] - a[1]
            L = math.hypot(du, dz)
            p = _pivot(k, "line", (-a[0], 0.22, a[1]), lambda q: (_stube(q, [(0, 0, 0), (0, 0, L / 2), (0, 0, L)], [0.075] * 3, RED, 4, sides=16, rough=0.6, emit=0.12), q.sphere(0.075, (0, 0, 0), RED, rough=0.6, emit=0.12), q.sphere(0.075, (0, 0, L), RED, rough=0.6, emit=0.12)), rot=(0, -math.degrees(math.atan2(du, dz)), 0))
            K = [(1, (0, 0, 0))] + ([(f + 1, (0, 0, 0))]) + [(f + 2, (1, 1, 0.12)), (f + 4, (1, 1, 0.45)), (f + 6, (1, 1, 0.80)), (f + 7, (1, 1, 1)), (31, (1, 1, 1))]
            _keys(p, "scale", K, "LINEAR")
        g = _pivot(k, "big", (-u0, 0.26, 2.28), lambda q: _glyph(q, ch, 2.0, NAVY, 0.10, 0.12))
        F = f + 8
        T = [(1, 0.0), (F - 1, 0.0), (F, 0.40), (F + 1, 0.95), (F + 2, 1.16), (F + 3, 1.05), (F + 4, 0.97), (F + 5, 1.0), (31, 1.0)]
        _keys(g, "scale", [(a, (s, s, s)) for a, s in T], "LINEAR")


# ================================================================== 승강기
def _liftcar(k):
    """황금 승강기 바깥 (바닥 z 0, 폭 2.9, 높이 4.1, 앞면 y 0.6): 둥근 아치 문 두 짝, 문마다 큰 별."""
    def arch(w, h, n=24):
        r = w / 2
        return [(r, 0), (r, h - r)] + [(r * math.cos(math.pi * i / n), h - r + r * math.sin(math.pi * i / n)) for i in range(1, n)] + [(-r, h - r), (-r, 0)]
    _extr(k, arch(2.9, 4.0), -0.5, 0.42, GOLD_DK, 0.10, 0.35)
    _extr(k, [(x, z + 0.10) for x, z in arch(2.55, 3.70)], 0.30, 0.56, GOLD, 0.07, 0.32)
    for s in (1, -1):
        O = [(x, z + 0.24) for x, z in arch(2.16, 3.36) if s * x >= -1e-6]
        O = [(max(0.05, s * x) * s, z) for x, z in O]
        if s > 0:
            O += [(0.05, 0.24)]
        else:
            O = [(-0.05, 0.24)] + O
        _extr(k, O, 0.44, 0.68, GOLD_HI if s > 0 else "#f6cc66", 0.05, 0.3)
        _pivot(k, "st", (s * 0.56, 0.72, 1.95), lambda q: _star(q, 0.40, GOLD, 0.16, "#fff0b8"))
    _box_b(k, (3.2, 1.3, 0.28), (0, 0.05, -0.05), GOLD_DK, 0.08)
    k.sphere(1.0, (0, 0.0, 4.10), "#fff2c0", scale=(0.30, 0.30, 0.30), rough=0.4, emit=0.8)
    k.torus(0.30, 0.09, (0, 0.0, 3.99), GOLD, seg=40, ring=12, rough=0.35)


def _towerlift(k, up):
    R, H = 4.75, 14.0
    yc = -R - 0.2                                             # 탑 가운데 (앞면 y -0.2)
    # 탑 벽: 큰 돌 단 여덟 (단마다 색과 지름을 살짝 다르게)
    n = 8
    for i in range(n):
        z0, z1 = H * i / n, H * (i + 1) / n
        r = R - (0.10 if i % 2 else 0.0)
        _crisp(_lathe(k, [(r - 0.8, z0), (r - 0.10, z0), (r, z0 + 0.08), (r, z1 - 0.08), (r - 0.10, z1), (r - 0.8, z1)], (STONE, STONE_HI)[i % 2], sides=128, rough=0.9), 40).location = (0, yc, 0)
    for z in (0.30, H * 0.5, H - 0.32):                       # 하늘색 띠와 금색 테
        _crisp(_lathe(k, [(R - 0.3, z - 0.30), (R + 0.12, z - 0.30), (R + 0.20, z - 0.20), (R + 0.20, z + 0.20), (R + 0.12, z + 0.30), (R - 0.3, z + 0.30)], BLUE, sides=128, rough=0.8), 40).location = (0, yc, 0)
        k.torus(R + 0.22, 0.075, (0, yc, z), GOLD, seg=128, ring=12, rough=0.35)
    for s in (1, -1):                                         # 둥근 창
        for z in (3.6, 10.4):
            a = math.radians(40)
            _pivot(k, "win", (s * R * math.sin(a), yc + R * math.cos(a), z), lambda q: (_crisp(_lathe(q, [(0, -0.2), (0.92, -0.2), (0.92, 0.12), (0.82, 0.22), (0.66, 0.22), (0.62, 0.08), (0, 0.08)], GOLD, sides=64, rough=0.4), 40), _crisp(_lathe(q, [(0, -0.1), (0.63, -0.1), (0.63, 0.14), (0, 0.16)], "#6fb4e2", sides=64, rough=0.3, emit=0.1), 40)), rot=(-90, 0, -s * 40))
        # 금빛 길 두 줄
        _stube(k, [(s * 1.62, 0.20, 0.0), (s * 1.62, 0.20, H / 2), (s * 1.62, 0.20, H)], [0.15] * 3, GOLD, 6, sides=20, rough=0.35)
        for i in range(7):
            _bevel3(k, (0.52, 0.62, 0.36), (s * 1.62, 0.02, 1.0 + 2.0 * i), GOLD_DK)
    _box_b(k, (2.72, 0.60, H - 0.1), (0, -0.10, H / 2), "#c4dff2", 0.05)
    # 발치의 구름
    for j, (x, y, z, r) in enumerate(((-4.0, 0.9, 0.55, 1.0), (-2.7, 1.5, 0.40, 0.85), (4.0, 0.9, 0.55, 1.0), (2.75, 1.5, 0.40, 0.85))):
        _blob(k, [(x, y, z, r, 0.8 * r, 0.75 * r), (x + 0.75 * r, y, z - 0.12, 0.7 * r, 0.6 * r, 0.55 * r), (x - 0.75 * r, y, z - 0.12, 0.7 * r, 0.6 * r, 0.55 * r)], "#f4f8ff", voxel=0.08, smooth=6, rough=0.95)
    p = _pivot(k, "car", (0, 0.86, 0.9), _liftcar)
    A = []
    for f in range(1, 50):
        u = min(1.0, (f - 1) / 47.0)
        e = 0.5 * u + 0.5 * _ease(u)
        A.append((f, (0, 0.86, 0.75 + 8.6 * (e if up else 1 - e))))
    _keys(p, "location", A, "LINEAR")


def zt_c_up(k):
    """탑 바깥벽을 황금 승강기가 올라감 (1 -> 48 뒤 멈춤). 폭 10, 높이 14, 뒤 하늘은 비어 있음."""
    _towerlift(k, True)


def zt_c_down(k):
    """같은 승강기가 내려옴 (1 -> 48 뒤 멈춤)."""
    _towerlift(k, False)


# ================================================================== 나팔 입
def zt_c_horn(k):
    """기계의 나팔 입이 뿌우 벌어짐 (1 -> 10 뒤 멈춤)."""
    Z = 3.55
    # 뒤의 구리 관
    _stube(k, [(0, -2.6, 0.0), (0, -2.9, 1.2), (0, -2.7, 2.6), (0, -2.0, 3.4), (0, -1.0, Z)], [0.80, 0.80, 0.78, 0.74, 0.70], COPPER_DK, 6, sides=40, rough=0.35)

    def bell(q):                                              # 축 +z, 나중에 +y 로 눕힘
        pr = [(0.55, -1.2), (0.62, -0.9), (0.72, -0.4), (0.95, 0.15), (1.40, 0.72), (2.10, 1.18), (2.72, 1.42), (2.90, 1.50), (2.96, 1.62), (2.90, 1.74), (2.74, 1.74), (2.10, 1.50), (1.40, 1.02), (0.95, 0.45), (0.70, -0.1), (0.62, -0.5), (0, -0.55)]
        ob = _crisp(_lathe(q, pr, COPPER, sides=112, rough=0.32), 60)
        _paint(ob, lambda x, y, z: _ramp([(0, TEAL_DK), (0.22, "#7a3d2a"), (0.45, COPPER), (0.80, COPPER_HI), (1, "#ffd0a4")], min(1.0, (math.hypot(x, y) - 0.45) / 2.45) * 0.95 + 0.04 * math.sin(3 * math.atan2(y, x))), rough=0.32)
        q.torus(2.88, 0.17, (0, 0, 1.63), GOLD, seg=112, ring=18, rough=0.3)
        for i in range(8):                                    # 테두리의 둥근 못
            a = TAU * (i + 0.5) / 8
            q.sphere(1.0, (2.36 * math.cos(a), 2.36 * math.sin(a), 1.62), GOLD_HI, scale=(0.17, 0.17, 0.13), rough=0.3)
        q.sphere(1.0, (0, 0, -0.45), "#0e3438", scale=(0.72, 0.72, 0.16), rough=0.9)
    p = _pivot(k, "bell", (0, -0.9, Z), lambda q: _pivot(q, "b", (0, 0, 0), bell, rot=(-90, 0, 0)))
    A = [(1, 0.52, 1.12), (2, 0.50, 1.16), (3, 0.48, 1.08), (4, 0.64, 0.95), (5, 0.92, 0.90), (6, 1.10, 0.92), (7, 1.12, 0.96), (8, 1.04, 1.02), (9, 0.98, 1.01), (10, 1.0, 1.0), (11, 1.0, 1.0)]
    _keys(p, "scale", [(f, (s, d, s)) for f, s, d in A], "LINEAR")
    _pivot(k, "neck", (0, -1.55, Z), lambda q: _pivot(q, "n", (0, 0, 0), lambda e: _lathe(e, [(0.6, -0.26), (0.92, -0.22), (1.0, 0), (0.92, 0.22), (0.6, 0.26)], GOLD, sides=64, rough=0.35), rot=(-90, 0, 0)))


# ================================================================== 맞잡은 손
def zt_c_hand(k):
    """동생 손(화면 오른쪽)이 들어오고 누나 손(왼쪽 아래)이 감싸 꼭 잡음 (1 -> 10 에 닿고 11 -> 14 꼭 쥠, 뒤로 멈춤)."""
    def cuff(q, L, r):                                        # -z 로 뻗는 제복 소매 (원점 = 손목)
        _pivot(q, "arm", (0, 0, 0), lambda e: _sleeve(e, L, CREAM, r, None, 1.1), rot=(90, 0, 0))
        _pivot(q, "cu", (0, 0, -0.62), lambda e: _lathe(e, [(0.98 * r, -0.30), (1.12 * r, -0.27), (1.16 * r, 0.0), (1.12 * r, 0.27), (0.98 * r, 0.30)], BLUE, sides=56, rough=0.85, scale=(1.0, 0.82, 1.0)))

    def small(q):                                             # 동생 손: 손끝 +x (화면 왼쪽), 손목 -x, 엄지가 위
        B = []
        for j in range(12):
            u = j / 11.0
            B += [(-1.55 + 1.75 * u, 0.0, (-1 + 2 * i / 6) * (0.40 + 0.14 * _ease(u * 1.6)), 0.34, 0.40, 0.30) for i in range(7)]
        for i, (z, L) in enumerate(((0.52, 0.95), (0.18, 1.12), (-0.17, 1.06), (-0.50, 0.82))):
            B += [(0.20 + L * j / 13, 0.02 - 0.18 * (j / 13.0) ** 2, z - 0.12 * (j / 13.0) ** 2, 0.23, 0.26, 0.205) for j in range(14)]
        _blob(q, B, SKIN, voxel=0.05, smooth=6, rough=0.6)
        _blob(q, [(-0.95 + 0.98 * j / 11, 0.22 + 0.10 * math.sin(math.pi * j / 11), 0.62 + 0.36 * math.sin(math.pi * 0.62 * j / 11), 0.24, 0.24, 0.23) for j in range(12)], SKIN, voxel=0.05, smooth=5, rough=0.6)
        _pivot(q, "w", (-1.72, 0, 0), lambda e: cuff(e, 4.2, 0.80), rot=(0, 90, 0))

    def big(q):                                               # 누나 손: 가로 막대를 앞에서 감싸 쥠 (원점 = 막대 가운데, 팔 -z)
        B, r = [], 0.92
        for j in range(12):
            z = -1.95 + 1.75 * j / 11
            w = 0.56 + 0.20 * _ease(j / 8.0)
            B += [((-1 + 2 * i / 8) * w, 0.80 - 0.05 * abs(-1 + 2 * i / 8), z, 0.30, 0.30, 0.30) for i in range(9)]
        for x, a1 in ((-0.76, 128), (-0.26, 142), (0.26, 142), (0.76, 126)):
            for j in range(22):
                a = math.radians(-14 + (a1 + 14) * j / 21)
                B.append((x, r * math.cos(a) * 0.88, r * math.sin(a) * 1.06, 0.255, 0.24, 0.24))
        _blob(q, B, SKIN2, voxel=0.05, smooth=6, rough=0.6)
        _pivot(q, "w", (0, 0.76, -2.05), lambda e: cuff(e, 4.6, 0.92))
    Z = 4.15
    a = _pivot(k, "small", (0, 0, Z), small, scale=1.0)
    b = _pivot(k, "big", (0, 0, Z), lambda q: _pivot(q, "t", (0, 0, 0), big, rot=(0, 24, 0)))
    T = [(1, 1.0), (2, 0.96), (3, 0.86), (4, 0.72), (5, 0.55), (6, 0.38), (7, 0.23), (8, 0.11), (9, 0.03), (10, 0.0), (15, 0.0)]
    _keys(a, "location", [(f, (0.50 - 4.2 * u, 0, Z + 0.12 * math.sin(math.pi * u))) for f, u in T], "LINEAR")
    _keys(b, "location", [(f, (0.55 + 1.5 * u, 0, Z - 1.6 * u)) for f, u in T], "LINEAR")
    _keys(b, "scale", [(1, (1, 1, 1)), (10, (1, 1, 1)), (11, (0.985, 0.97, 0.965)), (12, (1.0, 0.98, 0.98)), (13, (0.985, 0.97, 0.965)), (14, (0.99, 0.975, 0.97)), (15, (0.99, 0.975, 0.97))], "LINEAR")


# ------------------------------------------------------------------ 목록
NAMES = ("zt_c_letter5 zt_c_sheet0 zt_c_mark zt_c_pick zt_c_code zt_c_letter zt_c_99 zt_c_rows zt_c_57 zt_c_up zt_c_down zt_c_horn zt_c_hand").split()


def _build(name):
    fn = G._clean(globals()[name])

    def b(k):
        fn(k)
    b.__doc__ = fn.__doc__
    return b


BUILDERS = {n: _build(n) for n in NAMES}
SIZES = {n: dict(size=(10.0, 10.0, 14.0) if n in ("zt_c_up", "zt_c_down") else (6.0, 4.0, 7.0)) for n in NAMES}
