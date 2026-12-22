# -*- coding: utf-8 -*-
"""24편 헤어 (무인도에 떨어진 라이벌 둘). dr_hair 까지의 스타일은 그대로 두고 새 스타일만 더함.
머리 좌표: 중심 0, 반지름 0.6, 앞 -z, 위 +y.

- curtain_part (서준, 주인공): 가운데에서 살짝 비킨 가르마. 앞머리가 양쪽으로 부드럽게 넘어가 눈썹 끝에 닿음.
- quiff_back (강두): 짧은 옆머리 + 이마에서 위로 세웠다가 뒤로 자연스럽게 넘긴 도톰한 윗머리.
"""
import math

import numpy as np

import cl_hair as CH
import dr_hair as DH
import tw_hair as TW
import wz_hair as W
from cl_hair import _ss, curve
from dr_hair import back_fall  # noqa: F401  (dr_cast 가 찾는 이름)
from ng_hair import Hair, _outward

OFF = W.OFF
STYLES = ("curtain_part", "quiff_back")
PART = 0.09


def _on_side(a, y, r):
    """앞에서 a(라디안, + = +x) 만큼 돌아간 옆면의 점."""
    return (math.sin(a) * r, y, -math.cos(a) * r)


def _curtain(H, rng):
    H.cap(OFF * 0.8, front_line=0.4, back_low=-0.36, side_low=-0.06)
    CH._crop_sides(H, rng, 150, side=-0.1, back=-0.355, length=1.05)
    W._short(H, rng, 120, 0.72, gravity=3.0, side_part=PART, front_len=0.3, up=0.05)
    TW._part_cover(H, rng, 30, part_x=PART)
    for layer in range(3):                                       # 커튼 앞머리: 가르마에서 옆으로 둥글게 넘어감
        n = 17
        for sx in (-1, 1):
            for k in range(n):
                u = (k + 0.5 * (layer % 2) + 0.25) / n            # 0 = 가르마 바로 옆(얼굴 쪽), 1 = 귀 앞
                j = rng.uniform(-0.035, 0.035)
                a1 = math.radians(29 + 47 * u) + j                # 끝나는 방향
                y1 = 0.2 - 0.3 * u ** 1.2 + 0.03 * layer + j      # 끝 높이: 눈썹 끝 -> 귀 위
                z0 = -0.44 + 0.5 * u
                lift = 0.015 + 0.022 * layer                        # 뿌리 볼륨
                am = math.radians(12 + 44 * u)
                r = 0.655 + 0.022 * layer
                P = [(PART + sx * 0.02, 0.62 + lift * 0.4, z0), (PART + sx * (0.13 + 0.12 * u), 0.645 + lift, z0 - 0.06 * (1 - u)),
                     _on_side(am * sx, 0.5 + lift * 0.6, r - 0.03), _on_side((am + (a1 - am) * 0.62) * sx, 0.34 - 0.12 * u, r + 0.015),
                     _on_side(a1 * sx, y1, r + 0.02)]
                H.add(curve(P, 34, OFF + 0.01 + 0.012 * layer), rng.uniform(0.12, 0.15), 0.055, _outward, taper=0.72)


def _quiff(H, rng):
    H.cap(OFF * 0.8, front_line=0.42, back_low=-0.24, side_low=0.08)
    CH._crop_sides(H, rng, 150, side=0.13, back=-0.24)
    W._short(H, rng, 120, 0.42, gravity=3.4, front_len=0.1)
    rows = 6
    for row in range(rows):                                      # 앞줄일수록 높이 서고, 뒷줄은 그 뒤를 채우며 눕음
        v = row / (rows - 1)
        n = 21 - row
        for k in range(n):
            u = -1 + 2 * (k + 0.5) / n
            j = rng.uniform(-0.025, 0.025)
            x = 0.5 * u
            edge = 1 - 0.5 * u * u                                # 가장자리는 낮게
            zr = -math.sqrt(max(0.0, 0.6 ** 2 - x * x)) * (1 - 0.02) + 0.5 * v   # 뿌리: 이마선에서 정수리로
            yr = 0.43 + 0.17 * min(1.0, v * 3) - 0.04 * abs(u)
            sw = 0.09                                             # 한쪽으로 살짝 흐르는 결
            top = lambda z: 0.62 + 0.01 * (row % 3) + 0.31 * edge * (1 - _ss(z, -0.5, 0.26)) + j * (1 - _ss(z, -0.2, 0.3))   # 뒤로 갈수록 머리 면으로 가라앉음
            P = [(x, yr, zr), (x * 1.04 + sw * 0.15, (0.6 + top(zr)) / 2 + 0.02, zr - 0.05 * (1 - v))]
            for t in (0.16, 0.36, 0.56):
                z = zr + t * (0.36 - zr) / 0.62
                P.append((x * (1.02 - 0.2 * t) + sw * min(1.0, 2 * t), top(z), z))
            P += [(x * 0.92 + sw * 1.1, 0.4 - 0.06 * v, 0.6), (x * 0.92 + sw, 0.16 - 0.16 * v + j * 2, 0.65)]
            H.add(curve(P, 34, OFF + 0.008), rng.uniform(0.13, 0.165), 0.07, _outward, taper=0.7)
    for sx in (-1, 1):                                           # 윗머리와 짧은 옆머리 사이를 메움
        for k in range(16):
            a = math.radians(44 + 108 * k / 15)
            y1 = 0.2 + rng.uniform(-0.03, 0.03)
            P = [_on_side(a * sx, 0.62, 0.42), _on_side((a + 0.08) * sx, 0.5, 0.62), _on_side((a + 0.16) * sx, 0.32, 0.67), _on_side((a + 0.22) * sx, y1, 0.655)]
            H.add(curve(P, 20, OFF + 0.012), 0.14, 0.05, _outward, taper=0.65)


def hair(style, seed=1):
    if style not in STYLES:
        return DH.hair(style, seed)
    H = Hair(seed)
    (_curtain if style == "curtain_part" else _quiff)(H, H.rng)
    return H.mesh()
