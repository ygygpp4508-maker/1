# -*- coding: utf-8 -*-
"""35편 인물 둘째 묶음 헤어 (인간은 나 하나뿐인 로봇 학교). lg_hair_b 까지의 스타일은 그대로 두고 새 스타일만 더함.
머리 좌표: 중심 0, 반지름 0.6, 앞 -z, 위 +y. 앞머리 끝은 새 표정의 눈썹(y 0.27) 위.

- rs_none (로봇 머리를 쓴 것): 머리 속에 숨은 작은 조각뿐. 로봇 머리 안에 머리카락을 만들지 않아 가볍고 뚫고 나오지 않음
- rs_sides (교장): 정수리는 벗어지고 귀 위에서 뒤통수까지 도톰하게 남은 옆머리 + 정수리의 가는 세 가닥
"""
import math

import numpy as np

import hp_hair as HP
import lg_hair_b as LB
import sv_hair as SH
import wl_hair_b as WB
from cl_hair import _ss, curve
from dr_hair import back_fall  # noqa: F401  (dr_cast 가 찾는 이름)
from ng_hair import Hair, _outward

OFF = LB.OFF
STYLES = ("rs_none", "rs_sides", "rs_buns")


def _sides(H, rng):
    at = lambda a, r, y: (math.sin(a) * r, y, -math.cos(a) * r)
    for row, (n, lift, y0, y1) in enumerate(((74, 0.0, 0.26, -0.36), (66, 0.02, 0.28, -0.32), (56, 0.04, 0.3, -0.24), (46, 0.055, 0.31, -0.12))):
        for k in range(n):
            u = -1 + 2 * (k + 0.5) / n                              # 뒤 가운데가 0
            a = math.pi + math.radians(112) * u
            e = _ss(abs(u), 0.78, 1.0)                              # 귀 앞쪽은 짧게
            top, bot = y0 - 0.1 * e + rng.uniform(-0.05, 0.03), y1 + 0.16 * e + rng.uniform(-0.03, 0.03)
            b = a + math.copysign(0.05, -u)
            P = [at(a, 0.6, top + 0.06), at(a, 0.625 + 0.4 * lift, top - 0.04), at((a + b) / 2, 0.67 + lift, (top + bot) / 2), at(b, 0.655 + 0.6 * lift, bot)]
            H.add(curve(P, 22, lambda q, l=lift: 0.004 + (OFF + 0.006 + 0.5 * l) * _ss(q, 0.0, 0.4)), rng.uniform(0.13, 0.155), 0.055, _outward, taper=0.72)
    for k in range(3):                                              # 정수리에 남은 세 가닥
        s = (k - 1) * 0.1
        P = [(s * 0.6, 0.6, 0.12), (s * 1.2 + 0.02, 0.72, 0.02), (s * 2.0 + 0.1, 0.77, -0.14), (s * 2.4 + 0.24, 0.7, -0.24)]
        H.add(curve(P, 18, 0.03), 0.075, 0.05, _outward, taper=0.85)


def _buns(H, rng):
    """양 똥머리: 목덜미에서 양쪽 똥머리로 곧게 빗어 올린 겉결 + 루아식 앞머리."""
    H.cap(OFF * 0.8, front_line=0.28, back_low=-0.42, side_low=-0.1)
    at = lambda a, r, y: (math.sin(a) * r, y, math.cos(a) * r)     # a = 0 이 뒤 가운데
    for s in (-1, 1):
        tie, c, n = HP._bun_center(s)
        for row in range(3):
            for k in range(20):
                u = (k + 0.5 * (row % 2)) / 19.5                    # 0 = 뒤 가운데, 1 = 귀 앞
                a = math.radians(-4 + 118 * u) * s
                m = math.radians(62) * s                           # 똥머리 바로 아래 방향
                j = rng.uniform(-0.012, 0.012)
                P = [at(a, 0.66, -0.4 + 0.06 * u + j), at(a + (m - a) * 0.06, 0.68, -0.12), at(a + (m - a) * 0.2, 0.69, 0.2), at(a + (m - a) * 0.48, 0.66, 0.48), tuple(tie)]
                H.add(curve(P, 40, OFF + 0.03 + 0.014 * row), rng.uniform(0.14, 0.165), 0.055, _outward, taper=0.3)
        for k in range(22):                                        # 정수리: 가운데 가르마에서 똥머리로
            z = -0.42 + 0.92 * k / 21
            P = [(0.0, 0.64, z), (s * 0.16, 0.66, z * 0.92 + 0.01), (s * 0.32, 0.65, z * 0.6 + 0.05), tuple(tie)]
            H.add(curve(P, 26, OFF + 0.045 + 0.012 * (k % 2)), 0.15, 0.055, _outward, taper=0.3)
        HP._wound_bun(H, rng, c, n)
    LB._front(H, rng)


def hair(style, seed=1):
    if style not in STYLES:
        return LB.hair(style, seed)
    H = Hair(seed)
    if style == "rs_sides":
        _sides(H, H.rng)
    elif style == "rs_buns":
        with WB.lite():
            _buns(H, H.rng)
        return SH.lift_fringe(H.mesh())
    else:
        H.add([np.array([0.0, 0.1 * k, 0.0]) for k in range(-1, 3)], 0.05, 0.03, lambda c: np.array([0.0, 0.0, 1.0]), taper=0.5)
    return H.mesh()
