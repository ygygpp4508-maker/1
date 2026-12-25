# -*- coding: utf-8 -*-
"""36편 새 판 "한 명이 가짜인 대피소" 소품. 전부 직접 모델링 (2026-12, 상업용 OK). 글꼴은 엔진의 Black Han Sans (OFL) 만.

fk_props.py 의 색과 통조림(_can)을 그대로 불러 쓴다. 설치: fk2_props_install.py
바닥 z = 0, 앞 = +y (카메라 쪽). 앞에서 보면 +x 가 화면 왼쪽. 첫 프레임 = 1.
반짝임 방지: 같은 방향 면은 0.04 이상 띄움. 가는 선·촘촘한 무늬·반투명 없음. 사라짐은 크기 0.
"""
import math
import os
import random

import fk_props as F
import game_props as G
import gp_props as P
import tw_props as T
import yg_props as Y

_plate, _prism, _round_rect, _lathe, _mesh = G._plate, G._prism, G._round_rect, G._lathe, G._mesh
_keys, _pivot = T._keys, T._pivot
_ease = P._ease
_stube, _blob, _crisp, _bevel, _ramp, _paint, _polar, _noise = Y._stube, Y._blob, Y._crisp, Y._bevel, Y._ramp, Y._paint, Y._polar, Y._noise
_box_b, _can, _shelf, _grid = F._box_b, F._can, F._shelf, F._grid
WOOD, WOOD_DK, WOOD_HI, SNOW, STEEL, STEEL_DK, CREAM = F.WOOD, F.WOOD_DK, F.WOOD_HI, F.SNOW, F.STEEL, F.STEEL_DK, F.CREAM
TAU = 2 * math.pi

BODY, BODY_DK, BODY_HI = "#5f7a72", "#465c57", "#7c988e"       # 낡은 무전기 (바랜 청록회색)
IRON = "#3b414c"
BRASS = "#c79a4a"


# ================================================================== 1. 무전기
def _pulse(ob, color, lo, hi, P0=48):
    """재질 하나를 새로 만들어 P0 반복으로 천천히 밝아졌다 어두워지게."""
    import bpy
    m = bpy.data.materials.new("fk2_pulse")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    c = (*Y._rgb(color), 1.0)
    b.inputs["Base Color"].default_value, b.inputs["Emission Color"].default_value = c, c
    b.inputs["Roughness"].default_value = 0.4
    s = b.inputs["Emission Strength"]
    for j in range(13):
        s.default_value = lo + (hi - lo) * (0.5 - 0.5 * math.cos(TAU * j / 12))
        s.keyframe_insert("default_value", frame=1 + P0 * j / 12)
    for fc in T._fcurves(m.node_tree):
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
        fc.modifiers.new("CYCLES")
    ob.data.materials.clear()
    ob.data.materials.append(m)


def _disc(k, r, t, col, loc, rough=0.5, emit=0.0, sides=64, name="disc", edge=0.03):
    """+y 를 보는 둥근 판 (loc = 뒷면 가운데)."""
    return _pivot(k, name, loc, lambda kk: _crisp(_lathe(kk, [(0, 0), (r, 0), (r, t - edge), (r - edge, t), (0, t)], col, sides=sides, rough=rough, emit=emit), 50), rot=(-90, 0, 0))


def _radio(k, on):
    """낡은 무전기 (폭 5.5, 높이 4, 원점 = 바닥 가운데)."""
    for s in (1, -1):                                         # 발
        _box_b(k, (0.8, 1.3, 0.24), (s * 1.8, 0, 0.12), IRON, 0.06)
    _bevel(_plate(k, 5.3, 2.75, 1.9, BODY, 0, 0, 1.56, 0.42, 0.7), 0.16)                                 # 몸: z 0.185 ~ 2.935, 앞면 y 0.95
    _bevel(_plate(k, 4.86, 2.32, 0.20, BODY_DK, 0, 0.93, 1.56, 0.28, 0.75), 0.05)                          # 앞판: 앞면 1.03
    for sx in (1, -1):                                        # 귀퉁이 나사
        for z in (0.62, 2.50):
            _disc(k, 0.10, 0.09, STEEL_DK, (sx * 2.22, 1.0, z), 0.4, sides=28)
    # 스피커 (화면 왼쪽)
    X = 1.12
    _disc(k, 0.96, 0.16, BODY_HI, (X, 0.98, 1.56), 0.6)        # 앞면 1.14
    _disc(k, 0.82, 0.06, "#20262b", (X, 1.12, 1.56), 0.95)     # 앞면 1.18
    for r in (0.62, 0.36):
        _pivot(k, "ring", (X, 1.17, 1.56), lambda kk: kk.torus(r, 0.075, (0, 0, 0), "#59636b", rot=(90, 0, 0), seg=64, ring=14, rough=0.6))
    k.sphere(1.0, (X, 1.16, 1.56), "#59636b", scale=(0.16, 0.10, 0.16), rough=0.6)
    # 눈금판 (화면 오른쪽 위): 굵은 눈금 다섯, 바늘
    x0, z0 = -1.12, 2.08
    _bevel(_plate(k, 2.05, 0.98, 0.16, BRASS, x0, 1.06, z0, 0.16, 0.45), 0.04)                              # 앞면 1.14
    _bevel(_plate(k, 1.78, 0.72, 0.10, "#ffb648" if on else "#5b4a33", x0, 1.14, z0, 0.08, 0.5, 0.75 if on else 0.0), 0.02)          # 앞면 1.19
    tick = "#6b3510" if on else "#2c241b"
    for i in range(5):
        a = -0.66 + 0.33 * i
        h = 0.36 if i % 2 == 0 else 0.22
        _bevel(_plate(k, 0.085, h, 0.08, tick, x0 + a, 1.20, z0 + 0.27 - h / 2, 0.03, 0.8), 0.015)          # 앞면 1.24
    _pivot(k, "needle", (x0 + (0.18 if on else 0.80), 1.27, z0 - 0.27), lambda kk: _bevel(_plate(kk, 0.10, 0.56, 0.08, "#d3402f" if on else "#7a3029", 0, 0, 0.27, 0.04, 0.5, 0.35 if on else 0.0), 0.02), rot=(0, -4, 0))
    # 다이얼 둘과 빨간 등
    for x, r, a in ((-0.55, 0.34, 25), (-1.42, 0.34, -40)):
        def knob(kk, r=r):
            n, V = 60, []
            O = [((r + 0.022 * math.cos(12 * TAU * i / n)) * math.cos(TAU * i / n), (r + 0.022 * math.cos(12 * TAU * i / n)) * math.sin(TAU * i / n)) for i in range(n)]
            _bevel(_prism(kk, O, 0.34, "#e6dcc4", "xz", 0.16, rough=0.55), 0.05)
            _bevel(_plate(kk, 0.09, 0.24, 0.10, "#6b5a3e", 0, 0.34, 0.15, 0.04, 0.6), 0.02)
        _pivot(k, "knob", (x, 1.02, 0.98), knob, rot=(0, a, 0))
    _disc(k, 0.235, 0.14, IRON, (-2.12, 1.0, 1.12), 0.5, sides=40)
    lamp = _polar(k, lambda a, b, c: 1 / math.sqrt((a / 0.17) ** 2 + (b / 0.13) ** 2 + (c / 0.17) ** 2), "#ff3b2a" if on else "#5c2320", (-2.12, 1.15, 1.12), 40, 20, rough=0.35)
    if on:
        _pulse(lamp, "#ff2a1c", 0.12, 2.6)
    # 손잡이와 안테나
    _stube(k, [(1.75, 0, 2.88), (1.72, 0, 3.20), (1.45, 0, 3.36), (0.4, 0, 3.38), (-0.65, 0, 3.36), (-0.92, 0, 3.20), (-0.95, 0, 2.88)], 0.115, IRON, n=6, sides=18, rough=0.6)
    _crisp(_lathe(k, [(0, 0), (0.24, 0), (0.24, 0.14), (0.15, 0.22), (0, 0.22)], IRON, center=(-2.02, -0.2, 2.88), sides=36, rough=0.5), 40)
    _pivot(k, "ant", (-2.02, -0.2, 3.02), lambda kk: (_stube(kk, [(0, 0, 0), (0, 0, 0.5), (0, 0, 1.02)], [0.10, 0.085, 0.07], STEEL, n=4, sides=18, rough=0.3), kk.sphere(0.13, (0, 0, 1.06), STEEL, rough=0.3)), rot=(0, -26, 0))
    # 낡은 느낌: 모서리에 붙인 천 테이프
    _pivot(k, "tape", (2.10, 1.0, 2.06), lambda kk: _bevel(_plate(kk, 0.30, 0.78, 0.16, "#cdbd97", 0, 0, 0, 0.05, 0.95), 0.03), rot=(0, 24, 0))


def fk_radio_on(k):
    """켜진 무전기 클로즈업 (눈금판 호박색, 빨간 등이 48 반복으로 밝아짐: 25 프레임에 가장 밝음)."""
    _radio(k, True)


def fk_radio_off(k):
    """꺼진 무전기 클로즈업."""
    _radio(k, False)


def _radio_set(k, on):
    """나무 상자(높이 1.62) 위 무전기 (전체 폭 2.45, 깊이 1.8, 높이 3.4)."""
    for z in (0.40, 1.02):
        for s in (1, -1):
            _box_b(k, (2.16, 0.13, 0.54), (0, s * 0.72, z), WOOD, 0.045)
            _box_b(k, (0.13, 1.24, 0.54), (s * 1.0, 0, z), WOOD, 0.045)
    for sx in (1, -1):
        for sy in (1, -1):
            _box_b(k, (0.32, 0.32, 1.44), (sx * 1.0, sy * 0.68, 0.72), WOOD_DK, 0.05)
    for i in range(3):
        _box_b(k, (2.42, 0.56, 0.17), (0, (i - 1) * 0.61, 1.535), WOOD_HI, 0.045)
    _pivot(k, "radio", (0, 0, 1.62), lambda kk: _radio(kk, on), scale=0.43)


def fk_radio_s(k):
    """나무 상자 위의 켜진 무전기 (세트 소품)."""
    _radio_set(k, True)


def fk_radio_s_off(k):
    """나무 상자 위의 꺼진 무전기 (세트 소품)."""
    _radio_set(k, False)


# ================================================================== 3. 하나만 남는 선반
LEFT = 5                                                      # 남는 통조림: 아랫줄 오른쪽에서 세 번째
BEAT = (6, 10, 14, 18, 22, 25, 29)                            # 효과음 fk_canrow 를 4 프레임 늦춘 박자


def fk_left1(k):
    """fk_shelf8 과 같은 선반. 일곱 개가 화면 왼쪽부터 6 10 14 18 22 25 29 에 하나씩 사라지고(32 에 끝) 아랫줄 오른쪽에서 세 번째 하나만 남음."""
    _left(k, BEAT)


def fk_left1e(k):
    """fk_left1 과 같지만 네 프레임 먼저 시작 (28 프레임짜리 짧은 장면에서도 하나만 남게)."""
    _left(k, [f - 4 for f in BEAT])


def _left(k, beat):
    q = iter(beat)
    for i, (x, z) in enumerate(_grid(8, 4, _shelf(k, 4, 2))):
        p = _pivot(k, "can", (x, -0.02, z), lambda kk: _can(kk, F.CS))
        if i == LEFT:
            continue
        f = next(q)
        _keys(p, "location", [(1, (x, -0.02, z)), (f - 0.5, (x, -0.02, z)), (f + 1, (x, 0.08, z + 0.24)), (f + 3, (x, 0.12, z + 0.70))], "LINEAR")
        _keys(p, "scale", [(1, (1, 1, 1)), (f - 0.5, (1, 1, 1)), (f, (1.12, 1.12, 0.86)), (f + 1, (0.90, 0.90, 1.05)), (f + 2, (0.50,) * 3), (f + 3, (0,) * 3)], "LINEAR")


# ================================================================== 4. 맨발 발자국
def _foot(k, side):
    """눈 묻은 맨발 자국 (길이 1.1, 발가락이 -y, 원점 = 가운데. side 1 = 왼발). 바닥에 살짝 잠긴 도톰한 한 덩어리라 바닥과 겹치지 않음."""
    s, h = side, 0.085
    B = [(0.02 * s, 0.36, 0, 0.165, 0.185, h), (0.03 * s, 0.24, 0, 0.150, 0.16, h), (0.075 * s, 0.10, 0, 0.115, 0.17, h), (0.075 * s, -0.03, 0, 0.140, 0.15, h), (0.03 * s, -0.15, 0, 0.205, 0.13, h), (0.0, -0.21, 0, 0.215, 0.10, h)]
    _blob(k, B, SNOW, voxel=0.022, smooth=5, rough=1.0, emit=0.22)
    for x, y, r in ((-0.165, -0.425, 0.092), (-0.030, -0.445, 0.066), (0.080, -0.418, 0.060), (0.172, -0.366, 0.055), (0.246, -0.292, 0.050)):      # 엄지발가락은 안쪽
        k.sphere(1.0, (x * s, y, 0), SNOW, scale=(r, 1.18 * r, 0.075), rough=1.0, emit=0.22)


def _steps(k, move):
    for i in range(8):
        s = 1 if i % 2 == 0 else -1
        y = -0.60 - 1.3 * i
        p = _pivot(k, "foot%d" % i, (0.40 * s, y, 0.0), lambda kk: _foot(kk, s), rot=(0, 0, 5 * s))
        if move:
            f = 4 + round(36 * i / 7.0)
            _keys(p, "scale", [(1, (0,) * 3), (f - 1, (0,) * 3), (f, (0.7, 0.7, 0.5)), (f + 1, (1.05, 1.05, 1.0)), (f + 3, (1,) * 3)], "LINEAR")


def fk_fstep(k):
    """맨발 자국 여덟 개가 앞에서부터 하나씩 (4 9 14 19 25 30 35 40 프레임. y -0.6 ~ -9.7, 왼발부터)."""
    _steps(k, True)


def fk_fstep_on(k):
    """맨발 자국 여덟 개 (처음부터 다 있음, 움직임 없음)."""
    _steps(k, False)


# ================================================================== 5. 손등불
def _lantern(k, on):
    """손등불 (높이 1.6, 지름 0.85, 원점 = 바닥)."""
    c, c2 = "#c9502e", "#94371f"
    _crisp(_lathe(k, [(0, 0), (0.40, 0), (0.43, 0.03), (0.43, 0.17), (0.36, 0.23), (0, 0.23)], c, sides=56, rough=0.45), 40)
    _crisp(_lathe(k, [(0, 0.20), (0.27, 0.20), (0.345, 0.34), (0.345, 0.58), (0.27, 0.74), (0, 0.74)], "#ffc552" if on else "#56616e", sides=56, rough=0.25, emit=1.5 if on else 0.0), 60)
    _crisp(_lathe(k, [(0, 0.70), (0.37, 0.70), (0.40, 0.73), (0.40, 0.78), (0.24, 0.92), (0.17, 0.98), (0.17, 1.03), (0, 1.05)], c, sides=56, rough=0.45), 40)
    for i in range(4):                                        # 굵은 살 넷
        a = math.radians(45 + 90 * i)
        _stube(k, [(0.385 * math.cos(a), 0.385 * math.sin(a), 0.14), (0.415 * math.cos(a), 0.415 * math.sin(a), 0.46), (0.375 * math.cos(a), 0.375 * math.sin(a), 0.76)], 0.036, c2, n=5, sides=12, rough=0.5)
    _stube(k, [(0.40, 0, 0.75), (0.45, 0, 1.00), (0.40, 0, 1.33), (0.20, 0, 1.53), (0, 0, 1.56), (-0.20, 0, 1.53), (-0.40, 0, 1.33), (-0.45, 0, 1.00), (-0.40, 0, 0.75)], 0.045, IRON, n=6, sides=14, rough=0.5)


def fk_lantern(k):
    """노란 빛 나는 손등불 (손 소품). 둘레를 밝히는 빛은 세트 조명으로 따로."""
    _lantern(k, True)


def fk_lantern_x(k):
    """꺼진 손등불 (손 소품)."""
    _lantern(k, False)


# ================================================================== 6, 7. 잠자리
def _cushion(k, w, d, h, col, loc, rot=(0, 0, 0), p=3.2, q=2.4, rough=0.95):
    """푹신한 네모 덩이 (둥근 모서리, 원점 = 가운데)."""
    def rad(a, b, c):
        t = (abs(a / (w / 2)) ** p + abs(b / (d / 2)) ** p) ** (q / p) + abs(c / (h / 2)) ** q
        return t ** (-1 / q)
    return _pivot(k, "cushion", loc, lambda kk: _polar(kk, rad, col, (0, 0, 0), 96, 64, rough=rough), rot=rot)


def fk_mat(k):
    """바닥 잠자리 (요 폭 3, 길이 6, 눕는 면 z 0.42, 베개 -y 쪽(윗면 0.92), 개어 둔 이불은 화면 오른쪽 옆 x -2.45)."""
    _bevel(_prism(k, _round_rect(3.0, 6.0, 0.35, 8), 0.36, "#5f7f93", "xy", 0.18, rough=0.95), 0.12)
    _bevel(_prism(k, _round_rect(2.72, 5.72, 0.30, 8), 0.16, "#dfe3e2", "xy", 0.34, rough=0.95), 0.06)       # 요 덮개: 윗면 0.42
    _cushion(k, 2.1, 1.15, 0.62, "#f3ead8", (0, -2.18, 0.62))
    for i, (z, c) in enumerate(((0.21, "#b5563f"), (0.58, "#c96a4c"), (0.93, "#b5563f"))):
        _bevel(_prism(k, _round_rect(1.55 - 0.06 * i, 1.9 - 0.08 * i, 0.22, 6, -2.45, 0.9 + 0.02 * i), 0.36, c, "xy", z, rough=0.95), 0.13)


def _bed(k, puff):
    """두 사람용 낮은 침대 (폭 5, 깊이 6, 발치 +y). puff = 이불 가운데가 솟는 높이."""
    for sx in (1, -1):
        for y in (-2.64, 2.64):
            _box_b(k, (0.46, 0.46, 0.40), (sx * 2.14, y, 0.20), WOOD_DK, 0.07)
        _box_b(k, (0.26, 5.2, 0.42), (sx * 2.30, 0, 0.40), WOOD, 0.07)
    _box_b(k, (5.0, 0.30, 0.62), (0, 2.83, 0.44), WOOD, 0.09)                                            # 발치 판
    _box_b(k, (5.0, 0.30, 1.22), (0, -2.83, 0.73), WOOD, 0.10)                                           # 머리맡 판: 높이 1.34
    _bevel(_prism(k, _round_rect(4.34, 5.32, 0.3, 8), 0.50, "#dfe3e2", "xy", 0.63, rough=0.95), 0.14)      # 요: 윗면 0.88
    for sx in (1, -1):
        _cushion(k, 1.86, 1.05, 0.52, "#f3ead8", (sx * 1.04, -2.02, 1.04), rot=(0, 0, 3 * sx))
    # 이불: 한 장, 가운데 불룩, 옆과 발치는 요를 감싸 내려옴
    nx, ny, V = 72, 72, []
    y0, y1, W, t = -1.18, 2.62, 4.50, 0.12

    def top(u, v):                                            # u -1..1 (x), v 0..1 (머리 -> 발치)
        e = (1 - abs(u) ** 5) * (1 - max(0.0, (v - 0.80) / 0.20) ** 3)
        b = (max(0.0, math.cos(math.pi * u / 2)) ** 0.8 if puff < 0.6 else 1 - abs(u) ** 5) * _ease(v / 0.10 + 0.55) * _ease((1 - v) / 0.35 + 0.1)
        return 0.62 + 0.40 * e + puff * b + 0.022 * _noise(1.6 * u, 2.2 * v, 0.3) * e
    for sg in (1, 0):
        for j in range(ny + 1):
            v = j / ny
            for i in range(nx + 1):
                u = -1 + 2 * i / nx
                a = math.sin(u * math.pi / 2) if abs(u) > 0.0 else 0.0
                V.append((0.5 * W * (0.55 * u + 0.45 * a), y0 + (y1 - y0) * v, top(u, v) if sg else 0.58))
    n = (nx + 1) * (ny + 1)
    Fc = []
    for s in (0, 1):
        Fc += [(s * n + j * (nx + 1) + i, s * n + j * (nx + 1) + i + 1, s * n + (j + 1) * (nx + 1) + i + 1, s * n + (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]
    R = [i for i in range(nx)] + [j * (nx + 1) + nx for j in range(ny)] + [ny * (nx + 1) + nx - i for i in range(nx)] + [(ny - j) * (nx + 1) for j in range(ny)]
    Fc += [(R[i], R[(i + 1) % len(R)], n + R[(i + 1) % len(R)], n + R[i]) for i in range(len(R))]
    _crisp(_mesh(k, V, Fc, "#3f7d86", 0.95), 50)
    # 접힌 이불깃
    Z = [((-1 + 2 * i / 24), ) for i in range(25)]
    _stube(k, [(0.5 * W * (0.55 * u + 0.45 * math.sin(u * math.pi / 2)) * 1.0, y0 + 0.05, top(u, 0.02) - 0.02) for (u,) in Z], [0.10] + [0.17] * 23 + [0.10], CREAM, n=2, sides=18, rough=0.95)


def fk_bed2(k):
    """둘이 쓰는 낮은 침대 (폭 5, 깊이 6, 높이 1.4, 빈 침대에 이불만 살짝 불룩, 발치 +y)."""
    _bed(k, 0.36)


def fk_bed2_in(k):
    """fk_bed2 와 같은데 이불이 높이 부풂 (윗면 1.95: 사람 둘이 이불을 덮고 누운 장면용)."""
    _bed(k, 0.92)


# ================================================================== 8. 칠판
def _write(k, body, x, y, z, size, col, seed=0, tr=0.06, th=0.03):
    """분필 손글씨 (글자마다 조금씩 기울고 오르내림). (x, z) = 가운데 아래. 뒤쪽은 판에 묻히고 앞면은 y + th."""
    import bpy
    import sets as S
    font = bpy.data.fonts.load(os.path.join(S.ROOT, "assets", "fonts", "BlackHanSans-Regular.ttf"), check_existing=True)
    import proplib
    obs, W = [], []
    for i, ch in enumerate(body):
        if ch == " ":
            obs.append(None)
            W.append((0, 0.34 * size))
            continue
        cu = bpy.data.curves.new("fk2_ch", "FONT")
        cu.body, cu.size, cu.font, cu.extrude, cu.bevel_depth, cu.resolution_u = ch, size, font, th, 0.0, 6
        cu.offset = 0.004 * size
        ob = bpy.data.objects.new("fk2_ch", cu)
        bpy.context.scene.collection.objects.link(ob)
        bpy.context.view_layer.update()
        xs = [c[0] for c in ob.bound_box]
        W.append((min(xs), max(xs) - min(xs)))
        cu.materials.append(proplib._m(col, 1.0, 0.18))
        ob.parent = k.root
        obs.append(ob)
    tot = sum(w for _, w in W) + tr * size * (len(W) - 1)
    u = tot / 2
    for i, (ob, (lo, w)) in enumerate(zip(obs, W)):
        if ob is not None:
            q = (i * 7 + 5 * seed) % 5 - 2
            ob.location = (x + u + lo, y, z + 0.018 * size * q + (0.075 * size if ch.isdigit() else 0.0))
            ob.rotation_euler = (math.radians(90), math.radians(1.3 * ((i * 3 + seed) % 3 - 1)), math.radians(180))
        u -= w + tr * size
    return tot


def fk_tally(k):
    """벽에 붙은 칠판 클로즈업 (폭 6, 높이 5, 원점 = 아래 가운데): "첫날 들어온 사람" / 아주 큰 "7명"."""
    W, H = 6.0, 5.0
    _bevel(_plate(k, W - 0.3, H - 0.3, 0.20, "#2e4a45", 0, 0.0, H / 2, 0.10, 0.95), 0.03)                   # 앞면 0.10
    for s in (1, -1):
        _box_b(k, (0.34, 0.42, H), (s * (W / 2 - 0.17), 0.05, H / 2), WOOD, 0.07)
        _box_b(k, (W - 0.60, 0.36, 0.34), (0, 0.05, H / 2 + s * (H / 2 - 0.17)), WOOD_HI if s < 0 else WOOD, 0.07)
    _box_b(k, (2.6, 0.42, 0.12), (0, 0.40, 0.40), WOOD_DK, 0.04)
    for x, c, a in ((0.55, "#fffdf4", 8), (-0.35, "#f6d77a", -12)):
        _pivot(k, "chalk", (x, 0.44, 0.54), lambda kk: _crisp(_lathe(kk, [(0, -0.3), (0.075, -0.3), (0.08, 0.27), (0.06, 0.3), (0, 0.3)], c, sides=24, rough=0.95), 40), rot=(0, 90, a))
    _write(k, "첫날 들어온 사람", 0, 0.14, 3.72, 0.78, "#f2f5ee", 1)
    _write(k, "7명", 0, 0.14, 1.02, 2.75, "#fffdf2", 2)


# ================================================================== 9. 열리는 철문
def fk_doorgap(k):
    """두꺼운 철문 클로즈업 (문 폭 4.4, 높이 7.6. 둘레 벽은 폭 14, z -6 ~ 13). 1 -> 30 에 화면 오른쪽이 한 뼘 반(폭 약 1.1) 열리고 틈 뒤는 남색 밤과 눈 (눈은 144 프레임까지)."""
    W, H, xh = 4.4, 7.6, 2.2                                  # 경첩 = 화면 왼쪽 (+x)
    wall, band, d1, d2 = "#7f8d9c", "#5d7286", "#6f8796", "#5b7282"
    T0 = 0.9
    for s in (1, -1):                                         # 벽 (문 둘레)
        k.box((4.55, T0, 19.0), (s * (W / 2 + 0.15 + 2.275), -0.45, 3.5), wall, rough=0.95, bevel=0.0)
    k.box((W + 0.3, T0, 5.25), (0, -0.45, H + 0.15 + 2.625), wall, rough=0.95, bevel=0.0)
    k.box((W + 0.3, T0, 5.98), (0, -0.45, -3.01), wall, rough=0.95, bevel=0.0)
    for s in (1, -1):                                         # 굵은 문틀
        _box_b(k, (0.82, 0.62, H + 0.9), (s * (W / 2 + 0.24), 0.24, H / 2), band, 0.09, 0.7)
    _box_b(k, (W + 1.46, 0.70, 0.86), (0, 0.29, H + 0.25), band, 0.09, 0.7)
    _box_b(k, (W + 1.46, 0.70, 0.60), (0, 0.28, -0.12), band, 0.09, 0.7)
    for s in (1, -1):
        for z in (0.7, 2.75, 4.85, 6.9):
            k.sphere(1.0, (s * (W / 2 + 0.30), 0.55, z), "#6a7b8a", scale=(0.16, 0.12, 0.16), rough=0.5)

    def door(kk):                                             # 원점 = 경첩, 문은 -x 로 뻗음
        c = -W / 2
        _bevel(_plate(kk, W - 0.06, H - 0.06, 0.46, d1, c, -0.25, H / 2, 0.24, 0.5), 0.09)                 # 앞면 -0.02
        for z, h in ((1.60, 2.2), (6.20, 1.5)):
            _bevel(_plate(kk, W - 1.1, h, 0.24, d2, c, -0.02, z, 0.24, 0.5), 0.06)                         # 앞면 0.10
        _pivot(kk, "wheel", (c, 0, 4.05), lambda q: (_crisp(_pivot(q, "hub", (0, -0.1, 0), lambda r: _lathe(r, [(0, 0), (0.34, 0), (0.34, 0.40), (0.26, 0.46), (0, 0.46)], IRON, sides=40, rough=0.6), rot=(-90, 0, 0)).children[0], 40),
              q.torus(0.88, 0.125, (0, 0.42, 0), BRASS, rot=(90, 0, 0), seg=72, ring=16, rough=0.45), q.sphere(1.0, (0, 0.42, 0), BRASS, scale=(0.24, 0.20, 0.24), rough=0.45),
              [_stube(q, [(0.86 * math.cos(a), 0.42, 0.86 * math.sin(a)), (0, 0.42, 0), (-0.86 * math.cos(a), 0.42, -0.86 * math.sin(a))], 0.085, BRASS, n=2, sides=14, rough=0.45) for a in (0.3, 0.3 + math.pi / 3, 0.3 + 2 * math.pi / 3)]))
    p = _pivot(k, "door", (xh, -0.10, 0.03), door)
    for z in (1.3, 6.1):                                      # 경첩 (문틀 쪽)
        _crisp(_lathe(k, [(0, 0), (0.20, 0), (0.22, 0.03), (0.22, 0.87), (0.20, 0.90), (0, 0.90)], IRON, center=(xh - 0.14, 0.52, z - 0.45), sides=32, rough=0.6), 40)
    A = [(1, 0.0)] + [(f, 52.0 * _ease((f - 2) / 27.0) ** 0.9) for f in range(3, 30, 2)] + [(30, 52.0)]
    _keys(p, "rotation_euler", [(f, (0, 0, a)) for f, a in A], "LINEAR", deg=True)
    w = _pivot(p, "x", (0, 0, 0), lambda kk: None) if False else [o for o in p.children if o.name.startswith("wheel")][0]
    _keys(w, "rotation_euler", [(1, (0, 0, 0)), (4, (0, -20, 0)), (10, (0, -50, 0)), (30, (0, -62, 0))], "LINEAR", deg=True)
    # 바깥: 남색 밤 (뒤와 옆, 위아래를 막은 상자 안쪽)
    _pivot(k, "night", (0, -9.0, 5.0), lambda kk: _plate(kk, 22, 20, 0.2, "#16224a", 0, 0, 0, 0.05, 1.0, 0.55))
    ob = _blob(k, [(-3.4, -5.6, -1.6, 4.0, 2.4, 2.5), (1.5, -6.0, -1.6, 4.0, 2.4, 2.1), (-1.0, -4.0, -1.7, 4.2, 1.7, 1.9)], "#8fa6d6", voxel=0.16, smooth=6, rough=1.0, emit=0.20)      # 눈 언덕
    ob.name = "flake_hill"
    r = random.Random(6)
    for i in range(26):                                       # 바깥에서 비스듬히 흩날리는 눈
        q, y = 0.09 + 0.07 * ((i * 3) % 5) / 4, -3.4 - 3.4 * ((i * 0.3287) % 1.0)
        x = -4.6 + 5.4 * ((i * 0.7548) % 1.0)
        ph, n = (i * 0.5698) % 1.0, 48
        L, S = [], []
        for j in range(25):
            u = (j / 24.0 + ph) % 1.0
            L.append((1 + j * 2, (x + 1.5 * (0.5 - u), y, 9.6 - 9.6 * u)))
            e = _ease(min(1.0, u / 0.08, (1 - u) / 0.08))
            S.append([1 + j * 2, 0.0 if e < 0.12 else e])
        for j in range(24):
            if ((j + 1) / 24.0 + ph) % 1.0 < (j / 24.0 + ph) % 1.0:
                S[j][1] = S[j + 1][1] = 0.0
        if S[0][1] != S[-1][1]:
            S[0][1] = S[-1][1] = 0.0
        p = _pivot(k, "flake", (0, 0, 0), lambda kk: kk.sphere(1.0, (0, 0, 0), SNOW, scale=(q, q, q), rough=1.0, emit=0.55))
        _keys(p, "location", L, "LINEAR", cyc=True)
        _keys(p, "scale", [(f, (v,) * 3) for f, v in S], "LINEAR", cyc=True)
    for i in range(7):                                        # 틈으로 날려 들어오는 눈
        q, z = 0.085 + 0.05 * ((i * 3) % 4) / 3, 1.2 + 5.6 * ((0.3 + i * 0.7548) % 1.0)
        x = -1.72 - 0.10 * (i % 2)
        L, S = [(1, (x, -2.2, z))], [(1, 0.0)]
        f = 19 + 4.3 * i
        while f < 144:
            for u in (0, 0.25, 0.5, 0.75, 1.0):
                L.append((f + 26 * u, (x + 1.3 * u * u, -2.2 + 4.4 * u, z - 2.0 * u * u)))
            S += [(f, 0.0), (f + 4, 1.0), (f + 20, 1.0), (f + 26, 0.0)]
            f += 33
            L.append((f - 1, (x, -2.2, z)))
            S.append((f - 1, 0.0))
        p = _pivot(k, "flake", (0, 0, 0), lambda kk: kk.sphere(1.0, (0, 0, 0), SNOW, scale=(q, q, q), rough=1.0, emit=0.4))
        _keys(p, "location", L, "LINEAR")
        _keys(p, "scale", [(f, (v,) * 3) for f, v in S], "LINEAR")


# ------------------------------------------------------------------ 목록
NAMES = ("fk_radio_on fk_radio_off fk_radio_s fk_radio_s_off fk_left1 fk_left1e fk_fstep fk_fstep_on fk_lantern fk_lantern_x "
         "fk_mat fk_bed2 fk_bed2_in fk_tally fk_doorgap").split()
_NS_PART = ("flake", "foot")                                  # 눈·발자국은 그림자를 안 만듦


def _build(name):
    fn = G._clean(globals()[name])

    def b(k):
        fn(k)
        for o in k.root.children_recursive:
            q, ns = o, False
            while q is not None and not ns:
                ns = q.name.startswith(_NS_PART)
                q = q.parent
            if ns:
                o.visible_shadow = False
    b.__doc__ = fn.__doc__
    return b


BUILDERS = {n: _build(n) for n in NAMES}

_R90 = (-90.0, 0.0, 0.0)
SIZES = {
    "fk_radio_on": dict(size=(5.4, 2.4, 4.1)), "fk_radio_off": dict(size=(5.4, 2.4, 4.1)),
    "fk_radio_s": dict(size=(2.45, 1.8, 3.4)), "fk_radio_s_off": dict(size=(2.45, 1.8, 3.4)),
    "fk_left1": dict(size=(6.3, 1.9, 4.4)), "fk_left1e": dict(size=(6.3, 1.9, 4.4)), "fk_fstep": dict(size=(1.4, 10.6, 0.1)), "fk_fstep_on": dict(size=(1.4, 10.6, 0.1)),
    "fk_lantern": dict(size=(0.95, 0.9, 1.6), hand=True, grip=(0.0, -1.54, -0.80), hold_rot=_R90),
    "fk_lantern_x": dict(size=(0.95, 0.9, 1.6), hand=True, grip=(0.0, -1.54, -0.80), hold_rot=_R90),
    "fk_mat": dict(size=(4.8, 6.0, 1.15)), "fk_bed2": dict(size=(5.0, 6.0, 1.4)), "fk_bed2_in": dict(size=(5.0, 6.0, 2.0)),
    "fk_tally": dict(size=(6.0, 0.9, 5.0)), "fk_doorgap": dict(size=(14.0, 10.0, 19.0)),
}
