# -*- coding: utf-8 -*-
"""35편 헤어 (접속을 끊을 수 없는 게임). wl_hair 까지의 스타일은 그대로 두고 새 스타일만 더함.
머리 좌표: 중심 0, 반지름 0.6, 앞 -z, 위 +y. 앞머리 끝은 새 표정의 눈썹(y 0.27) 위.

리프컷: 가운데에서 살짝 갈라진 앞머리가 나뭇잎처럼 양옆으로 휘어 귀를 스치고, 뒤는 목덜미까지 흐름.
색은 그림 한 장에 두 칸으로 (lg_cast.dye): u 0~0.5 = 겉머리 연보라, 0.5~1 = 안쪽 층 라임.

- lg_leaf (지한, 주인공) / lg_leaf_hs: 헤드셋과 바이저를 쓸 때. 겉층을 머리에 붙인 같은 머리
- lg_leaf_long (현실에서 깨어난 지한): 같은 결로 어깨에 닿게 자란 머리
"""
import math

import numpy as np

import wl_hair as WH
import wz_hair as W
from cl_hair import _ss, curve
from dr_hair import back_fall  # noqa: F401  (dr_cast 가 찾는 이름)
from ng_hair import Hair, _outward

OFF = W.OFF
STYLES = ("lg_leaf", "lg_leaf_hs", "lg_leaf_long")
R = math.radians
N = 44

# 층마다: (다발 수, 머리에서 뜨는 정도, 끝선보다 짧은 정도, 너비, 끝이 가늘어지는 정도, 안쪽 층이면 1)
ROWS = dict(
    lg_leaf=((46, 0.0, 0.03, 0.165, 0.5, 1), (40, 0.014, 0.0, 0.13, 0.93, 1), (38, 0.036, 0.15, 0.145, 0.92, 0), (30, 0.066, 0.23, 0.16, 0.92, 0), (22, 0.095, 0.36, 0.175, 0.92, 0)),
    lg_leaf_hs=((46, 0.0, 0.03, 0.165, 0.5, 1), (40, 0.012, 0.0, 0.13, 0.93, 1), (38, 0.026, 0.15, 0.145, 0.92, 0), (30, 0.038, 0.24, 0.155, 0.92, 0)),
    lg_leaf_long=((46, 0.0, 0.03, 0.17, 0.5, 1), (42, 0.014, 0.0, 0.135, 0.93, 1), (40, 0.036, 0.14, 0.15, 0.92, 0), (32, 0.066, 0.27, 0.165, 0.92, 0), (22, 0.095, 0.46, 0.18, 0.92, 0)))
BANGS = dict(lg_leaf=(0.012, 0.03, 0.05), lg_leaf_hs=(0.012, 0.03), lg_leaf_long=(0.012, 0.03, 0.05))


def end_line(a, long=False):
    """방위 a(0 = 앞) 의 머리 끝 높이."""
    d = abs(a)
    y = 0.42 + (-0.12 - 0.42) * _ss(d, R(44), R(64))             # 앞은 _bangs 가 맡고, 옆은 귀를 덮음
    if long:
        return y - 0.28 * _ss(d, R(52), R(84)) - 0.07 * _ss(d, R(110), R(160))
    return y - 0.07 * _ss(d, R(70), R(105)) - 0.23 * _ss(d, R(112), R(162))


def _at(a, r, y):
    return (math.sin(a) * r, y, -math.cos(a) * r)


class Two(Hair):
    """가닥마다 겉/안 색을 기억하는 머리."""
    def put(self, pts, width, inner, vmax=1.0, taper=0.92):
        o = len(self.U)
        self.add(pts, width, 0.05, _outward, taper=taper)
        self.tag(o, inner, vmax)

    def tag(self, o, inner, vmax=1.0):
        for i in range(o, len(self.U)):
            u, v = self.U[i]
            self.U[i] = [0.5 * inner + 0.01 + 0.48 * min(1.0, max(0.0, u)), v * vmax]


def _flow(H, rng, style):
    long = style == "lg_leaf_long"
    for row, (n, off, short, width, tp, inner) in enumerate(ROWS[style]):
        for k in range(n):
            a1 = 2 * math.pi * (k + 0.41 * row + rng.uniform(-0.2, 0.2)) / n - math.pi
            d, sx = abs(a1), (-1 if a1 < 0 else 1)
            if d < R(46) and row:                                # 이마 위 겉결은 _bangs 가 맡음
                continue
            ye = end_line(a1, long) + short * (0.75 + 0.25 * _ss(d, R(60), R(120))) + rng.uniform(-0.035, 0.035) * (d > R(50))
            lift = off * rng.uniform(0.8, 1.15)
            b0 = sx * (d * (0.42 + 0.58 * _ss(d, R(60), R(160))))   # 가르마에서 뒤로 빗겨 내려옴
            z = 0.16 - 0.48 * _ss(math.cos(a1), -0.45, 0.85)
            root = np.array([sx * 0.025, 0.625 + 0.7 * lift, z])
            flick = (0.02 + 0.05 * _ss(d, R(100), R(160))) * rng.uniform(0.3, 1.0) * (0.4 if long else 1.0)    # 목덜미 끝은 살짝 바깥으로
            tuck = 0.03 * (1 - _ss(d, R(75), R(110))) * _ss(d, R(48), R(60))
            shade = 0.4 + 0.6 * min(1.0, (0.6 - ye) / 0.9)       # 짧은 가닥은 짙은 끝까지 가지 않음
            for j in (-1, 0, 1):
                c0, c1 = b0 + j * 2.0 / n, a1 + j * 0.3 / n
                da = c1 - c0
                P = [root + np.array([0.0, 0.0, 0.03 * j]), _at(c0, 0.36, 0.64 + 1.15 * lift), _at(c0 + 0.4 * da, 0.61 + 0.75 * lift, 0.525 + 0.6 * lift),
                     _at(c0 + 0.84 * da, 0.68 + lift, ye + (0.5 - ye) * 0.5), _at(c1 - 0.02 * da, 0.672 + 0.85 * lift - tuck, ye + (0.5 - ye) * 0.16), _at(c1, 0.67 + 0.4 * lift + flick - tuck, ye)]
                if long and d > R(110):                          # 어깨 뒤로 넘어가는 끝은 등판에 파묻히지 않게 살짝 띄움
                    w = 0.07 * _ss(d, R(110), R(150))
                    P[-2], P[-1] = _at(c1 - 0.02 * da, 0.68 + 0.85 * lift + 0.6 * w, ye + 0.15), _at(c1, 0.68 + 0.4 * lift + w, ye)
                H.put(curve(P, N, lambda q, l=lift: OFF + 0.006 + 0.5 * l * (1 - 0.7 * _ss(q, 0.75, 1.0))), width * rng.uniform(0.92, 1.1), inner * (d > R(58)), shade, tp)


def _bangs(H, rng, style, n=11):
    """가운데에서 갈라져 이마를 스치고 관자놀이로 휘어 내려가는 잎 모양 앞머리."""
    long = style == "lg_leaf_long"
    for row, lift in enumerate(BANGS[style]):
        for sx in (-1, 1):
            for k in range(n):
                t = (k + 0.5 * row) / (n - 0.5)                  # 0 = 이마 맨 아래 결, 1 = 정수리 쪽
                l = lift + 0.015 * t
                y = 0.40 + 0.015 * row + 0.17 * t + rng.uniform(-0.008, 0.008) + (0.012 if sx > 0 else 0.0)
                e = 0.13 - (0.42 if long else 0.24) * t + rng.uniform(-0.05, 0.05)
                az = 51 + 19 * t + rng.uniform(-2, 2)
                P = [(sx * 0.03 - 0.01, 0.632 + l, -0.3 + 0.28 * t), _at(sx * R(4 + 3 * t), 0.56 + 0.7 * l, 0.575 + 0.05 * t + 0.5 * l), _at(sx * R(11 + 5 * t), 0.62 + l, y + 0.1 - 0.05 * t),
                     _at(sx * R(27 + 6 * t), 0.65 + l, y + 0.005), _at(sx * R(42 + 9 * t), 0.66 + l, y - 0.1 - 0.05 * t), _at(sx * R(az), 0.665 + 0.8 * l, e + 0.04), _at(sx * R(az + 1), 0.665 + 0.4 * l, e)]
                H.put(curve(P, N, lambda q, l=l: OFF + 0.008 + 0.6 * l * (1 - 0.7 * _ss(q, 0.75, 1.0))), rng.uniform(0.115, 0.14), 0, 0.75, 0.9)
    for sx, a, y in ((1, 9, 0.375), (1, 16, 0.35), (-1, 12, 0.36), (-1, 19, 0.348), (1, 23, 0.345), (-1, 26, 0.345)):    # 이마에 흘러내린 잔머리
        l = BANGS[style][-1] * 0.6
        P = [(sx * 0.02, 0.63 + l, -0.28), _at(sx * R(a * 0.3), 0.57 + 0.7 * l, 0.57 + 0.4 * l), _at(sx * R(a * 0.75), 0.665 + l, 0.47), _at(sx * R(a + 5), 0.675 + l, y)]
        H.put(curve(P, 30, OFF + 0.01 + 0.6 * l), 0.095, 0, 0.6, 0.93)


def _part_top(H, top):
    """가르마 속 언덕: 뿌리가 모인 자리의 틈을 아래에서 메움."""
    c, r, nu, nv = np.array([0.0, 0.54, -0.08]), np.array([0.2, top - 0.54, 0.4]), 40, 14
    o = len(H.V)
    for j in range(nv + 1):
        for i in range(nu):
            t, a = 0.5 * math.pi * j / nv, 2 * math.pi * i / nu
            d = np.array([math.sin(t) * math.cos(a), math.cos(t), math.sin(t) * math.sin(a)])
            q = d / r
            q[1] += 0.7 / r[1]
            H.V.append([float(v) for v in c + d * r])
            H.N.append([float(v) for v in q / np.linalg.norm(q)])
            H.U.append([0.2 + 0.35 * abs(d[2]), 0.3 + 0.12 * abs(d[0])])
    for j in range(nv):
        for i in range(nu):
            a, b, e, f = o + j * nu + i, o + j * nu + (i + 1) % nu, o + (j + 1) * nu + (i + 1) % nu, o + (j + 1) * nu + i
            H.F += [[a, b, e], [a, e, f]]
    H.tag(o, 0)


def hair(style, seed=1):
    if style not in STYLES:
        return WH.hair(style, seed)
    H = Two(seed)
    H.cap(OFF * 0.8, front_line=0.42, back_low=-0.36, side_low=-0.06)
    H.tag(0, 0)
    _flow(H, H.rng, style)
    _bangs(H, H.rng, style)
    _part_top(H, 0.68 if style == "lg_leaf_hs" else 0.715)
    return WH.SH.lift_fringe(H.mesh())
