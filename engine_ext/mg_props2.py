# -*- coding: utf-8 -*-
"""32편 "1분 뒤가 보이는 안경" 소품2: 책상과 의자, 남은 시간 초시계, 교실·축제 소품. 전부 직접 모델링 (2026-12, 상업용 OK).
완전 오리지널. 글씨 없음(직접 그린 숫자만). 실제 학교·상표·게임의 디자인을 닮지 않음.

kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (mg_props2_install.py).
바닥 z = 0, 앞 = +y (카메라 쪽), 캐릭터 키 약 5. 앞에서 보면 +x 가 화면 왼쪽. 키프레임은 장면 첫 프레임 = 1 기준.
반짝임(z-fighting) 방지: 같은 방향 면은 0.04 이상 띄움. 가는 선·촘촘한 무늬·반투명 재질 없음.
"""
import json
import math
import os
import random

import game_props as G
import mg_desk_part as MD
import tw_props as T
import yg_props as Y

_tube, _prism, _round_rect, _lathe, _mesh = G._tube, G._prism, G._round_rect, G._lathe, G._mesh
_keys, _pivot = T._keys, T._pivot
_cyc, _sin, _ease = Y._cyc, Y._sin, Y._ease
_stube, _crisp, _bevel = Y._stube, Y._crisp, Y._bevel
TAU = 2 * math.pi

CREAM, MOSS, MOSS_DK, AMBER, GOLD, GOLD_HI, RED = "#f3e9d6", "#4e7a5a", "#3c6248", "#d98a2b", "#f6c445", "#ffe08a", "#e8663c"
INK, PAPER, WOOD, WOOD_DK, CARD, CARD_DK = "#43302b", "#fffaf0", "#c98f4e", "#8f5f35", "#cf9f68", "#a97a48"
SKY, PINK = "#7fb9d6", "#ee9a8c"


# ------------------------------------------------------------------ 책
def _book(k, w, d, h, color):
    """덮인 책 (원점 = 아랫면 가운데, 책등 -x)."""
    c = 0.055
    _bevel(k.box((w, d, c), (0, 0, c / 2), color, rough=0.6, bevel=0), 0.018)
    _bevel(k.box((w, d, c), (0, 0, h - c / 2), color, rough=0.6, bevel=0), 0.018)
    _bevel(k.box((0.07, d - 0.004, h - 0.03), (-w / 2 + 0.045, 0, h / 2), color, rough=0.6, bevel=0), 0.018)
    k.box((w - 0.16, d - 0.12, h - 2 * c + 0.02), (0.0, 0, h / 2), PAPER, rough=0.85, bevel=0)


def _sheet(k, w, d, seed, color=PAPER):
    """살짝 휜 종이 한 장 (도톰, 원점 = 아랫면 가운데)."""
    r = random.Random(seed)
    a, b, n, m, t = r.uniform(0.05, 0.10), r.uniform(-0.5, 0.5), 10, 8, 0.03
    V = []
    for z0 in (t, 0.0):
        for i in range(n + 1):
            for j in range(m + 1):
                u, v = i / n - 0.5, j / m - 0.5
                V.append((w * u, d * v, z0 + 4 * a * (u + b * v) ** 2))
    q, F = (n + 1) * (m + 1), []
    for i in range(n):
        for j in range(m):
            e = i * (m + 1) + j
            F += [(e, e + m + 1, e + m + 2, e + 1), (q + e, q + e + 1, q + e + m + 2, q + e + m + 1)]
    R = [(i, 0) for i in range(n)] + [(n, j) for j in range(m)] + [(i, m) for i in range(n, 0, -1)] + [(0, j) for j in range(m, 0, -1)]
    I = [i * (m + 1) + j for i, j in R]
    F += [(I[i], I[(i + 1) % len(I)], q + I[(i + 1) % len(I)], q + I[i]) for i in range(len(I))]
    return _crisp(_mesh(k, V, F, color, 0.85), 40)


# ================================================================== 책상과 의자
def mg_desk(k):
    """책상 + 의자 한 벌 (원점 = 의자 자리 바닥 가운데, 앉는 면 1.0, 책상 윗면 2.6, 책상 가운데 y 1.7)."""
    MD.pair(parent=k.root)


def mg_desk_only(k):
    """책상만 (원점은 mg_desk 와 같음: 의자 자리 바닥 가운데)."""
    MD.desk(parent=k.root)


def _lying_chair(k, x, y, yaw):
    """뒤로 넘어져 등받이와 뒷다리로 바닥에 누운 의자."""
    a = 90 - math.degrees(math.atan2(0.17, 2.35))
    p = _pivot(k, "chair_down", (x, y, 0.055), lambda q: MD.chair(0, 0.71, 0, q.root), rot=(0, 0, yaw))
    c = p.children[0]
    c.rotation_euler = (math.radians(a), 0, 0)
    c.location = (0, 0.71 * math.cos(math.radians(a)), 0.71 * math.sin(math.radians(a)))
    return p


def mg_desk_empty(k):
    """사라진 자리: 책상은 그대로, 의자는 화면 왼쪽(+x) 통로에 뒤로 넘어져 있고 책과 종이가 화면 오른쪽 바닥에 흩어짐."""
    MD.desk(parent=k.root)
    _lying_chair(k, 2.48, 1.75, 9)
    for x, y, z, w, d, h, c, r in ((-1.95, 2.0, 0.02, 1.0, 1.35, 0.26, RED, 24), (-2.2, 0.2, 0.02, 0.95, 1.25, 0.22, SKY, -38)):
        _pivot(k, "book", (x, y, z), lambda q: _book(q, w, d, h, c), rot=(0, 0, r))
    _pivot(k, "book", (-1.98, 1.96, 0.335), lambda q: _book(q, 0.9, 1.2, 0.2, GOLD), rot=(0, 0, -12))
    for i, (x, y, r) in enumerate(((-1.55, 3.75, 15), (-2.95, 2.95, -30), (0.9, 3.45, 40))):
        _pivot(k, "sheet", (x, y, 0.02), lambda q: _sheet(q, 0.85, 1.1, i + 3), rot=(0, 0, r))


NAMES = "mg_desk mg_desk_empty mg_desk_only".split()
_HOLD = dict(hand=True, hold_rot=(-90.0, 0.0, 0.0))
SIZES = {
    "mg_desk": dict(size=(2.7, 3.55, 2.6)), "mg_desk_empty": dict(size=(6.4, 5.0, 2.6)), "mg_desk_only": dict(size=(2.7, 1.9, 2.6)),
}
BUILDERS = {n: G._clean(globals()[n]) for n in NAMES}
