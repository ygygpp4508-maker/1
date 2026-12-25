# -*- coding: utf-8 -*-
"""35편 헤어 (인간은 나 하나뿐인 로봇 학교). lg_hair 까지의 스타일은 그대로 두고 새 스타일만 더함.
머리 좌표: 중심 0, 반지름 0.6, 앞 -z, 위 +y. 앞머리 끝은 새 표정의 눈썹(y 0.27) 위.

- rs_curl (은찬): 살짝 헝클어진 짧은 곱슬. 가마에서 퍼진 가닥이 두 번쯤 굽이치고 끝이 말림
- rs_curl_hat: 상자 머리를 쓸 때. 겉층을 뺀 같은 머리
- rs_flip (나나): 어깨에 닿고 끝이 바깥으로 뻗친 단발, 고른 앞머리
- rs_none: 둥근 로봇 머리 속 (밖에서 안 보임)
"""
import math

import numpy as np

import lg_hair as LH
import wz_hair as W
from cl_hair import _ss, curve
from dr_hair import back_fall  # noqa: F401  (dr_cast 가 찾는 이름)
from ng_hair import Hair, on_surface, _outward

OFF = W.OFF
STYLES = ("rs_curl", "rs_curl_hat", "rs_flip", "rs_none")
R = math.radians
_at = LH._at
N = 46

# 층마다: (다발 수, 머리에서 뜨는 정도, 끝선보다 짧은 정도, 너비, 물결 크기)
CURL = dict(rs_curl=((42, 0.0, 0.0, 0.15, 0.01), (30, 0.02, 0.0, 0.15, 0.042), (24, 0.05, 0.07, 0.16, 0.055), (18, 0.078, 0.17, 0.165, 0.06), (13, 0.095, 0.3, 0.17, 0.06)),
            rs_curl_hat=((42, 0.0, 0.0, 0.15, 0.008), (34, 0.014, 0.02, 0.13, 0.022)))


def _curl_end(d):
    y = 0.37 + (0.02 - 0.37) * _ss(d, R(44), R(66))
    return y - 0.3 * _ss(d, R(105), R(160))


def _curl(H, rng, style):
    H.cap(OFF * 0.8, front_line=0.42, back_low=-0.28, side_low=0.04)
    crown = np.array([0.05, 0.62, 0.1])
    for row, (n, off, short, width, amp) in enumerate(CURL[style]):
        for k in range(n):
            a1 = 2 * math.pi * (k + 0.37 * row + rng.uniform(-0.3, 0.3)) / n - math.pi
            d = abs((a1 + math.pi) % (2 * math.pi) - math.pi)
            ye = _curl_end(d) + short * (0.3 + 0.7 * _ss(d, R(50), R(80))) + (rng.uniform(0.0, 0.035) if d < R(48) else rng.uniform(-0.04, 0.04))
            lift = off * rng.uniform(0.8, 1.25) * (0.7 if d < R(52) else 1.0)
            b0 = a1 + rng.uniform(-0.25, 0.25) - 0.18
            sg, ph, fr = rng.choice((-1, 1)), rng.uniform(0, 6.28), rng.uniform(1.5, 1.9) * (0.75 + 0.6 * (0.5 - ye))
            for j in (-1, 0, 1):
                c0, c1 = b0 + j * 2.0 / n, a1 + j * 0.5 / n
                top = max(0.5, ye + 0.04)
                P = [crown + np.array([-math.sin(c0) * 0.02, 0.02 + 0.8 * lift, math.cos(c0) * 0.02]), _at(c0, 0.36, 0.635 + 1.1 * lift), _at(c0 + 0.4 * (c1 - c0), 0.6 + 0.8 * lift, top + 0.6 * lift),
                     _at(c0 + 0.8 * (c1 - c0), 0.67 + lift, ye + (top - ye) * 0.45), _at(c1, 0.672 + 0.8 * lift, ye)]
                pts = curve(P, N, OFF + 0.006 + 0.5 * lift)
                out = []
                for i, p in enumerate(pts):
                    s = i / (N - 1)
                    g = _outward(p)
                    t = pts[min(N - 1, i + 1)] - pts[max(0, i - 1)]
                    b = np.cross(t / max(1e-6, np.linalg.norm(t)), g)
                    w = 2 * math.pi * fr * s * sg + ph
                    A = amp * _ss(s, 0.12, 0.45) * (1.0 + 0.5 * s) * (0.55 if d < R(52) else 1.0)
                    out.append(p + b * A * math.sin(w) + g * A * 0.55 * (1 - math.cos(w)))
                H.add(out, width * rng.uniform(0.9, 1.12), 0.055, _outward, taper=0.8)
    if style == "rs_curl":                                       # 끝이 동그랗게 말린 굵은 고리 몇 개 (헝클어진 느낌)
        for k in range(40):
            a = 2 * math.pi * k * 0.381966 * 1.0
            y = 0.6 - 0.55 * ((k * 0.618) % 1.0)
            d = abs((a + math.pi) % (2 * math.pi) - math.pi)
            if y < _curl_end(d) + (0.17 if d > R(50) else 0.09):
                continue
            c = on_surface(np.array(_at(a, 0.62, y)), 0.115)
            n = _outward(c)
            u = np.cross(n, [0, 1.0, 0.15])
            u /= np.linalg.norm(u)
            v = np.cross(n, u)
            a0, sg, r = rng.uniform(0, 6.28), rng.choice((-1, 1)), rng.uniform(0.085, 0.115)
            pts = [c + (u * math.cos(a0 + sg * s * 5.6) + v * math.sin(a0 + sg * s * 5.6)) * r * (1 - 0.45 * s) + n * (0.03 - 0.02 * s) for s in np.linspace(0, 1, 24)]
            H.add(pts, 0.095, 0.07, lambda q, n=n: n, taper=0.7)


# ------------------------------------------------------------------ 바깥으로 뻗친 단발
ROWS = ((46, 0.0, 0.03, 0.17, 0.5), (42, 0.016, 0.0, 0.14, 0.6), (38, 0.036, 0.03, 0.145, 0.7), (34, 0.06, 0.09, 0.155, 0.93), (28, 0.08, 0.2, 0.17, 0.95))
PART = np.array([-0.12, 0.0, 0.0])                               # 가르마는 살짝 -x


def _flip(H, rng):
    H.cap(OFF * 0.8, front_line=0.4, back_low=-0.4, side_low=-0.1)
    for row, (n, off, short, width, tp) in enumerate(ROWS):
        for k in range(n):
            a1 = 2 * math.pi * (k + 0.41 * row + rng.uniform(-0.15, 0.15)) / n - math.pi
            d, sx = abs(a1), (-1 if a1 < 0 else 1)
            if d < R(50):
                continue
            ye = -0.4 - 0.03 * _ss(d, R(90), R(150)) + short + rng.uniform(-0.012, 0.012)
            lift = off * rng.uniform(0.85, 1.15)
            ye += rng.uniform(0.0, 0.1) * (row > 2)
            b0 = sx * (d * (0.5 + 0.5 * _ss(d, R(60), R(155))))
            z = 0.16 - 0.46 * _ss(math.cos(a1), -0.45, 0.85)
            flick = (0.15 - 0.13 * min(1.0, short / 0.14)) * rng.uniform(0.94, 1.06)
            for j in (-1, 0, 1):
                c0, c1 = b0 + j * 2.0 / n, a1 + j * 1.3 / n
                da = c1 - c0
                P = [PART + [sx * 0.02, 0.625 + 0.7 * lift, z + 0.03 * j], _at(c0, 0.36, 0.64 + 1.15 * lift), _at(c0 + 0.45 * da, 0.62 + 0.75 * lift, 0.51 + 0.6 * lift),
                     _at(c0 + 0.85 * da, 0.685 + lift, 0.12), _at(c1, 0.672 + lift, ye + 0.2), _at(c1, 0.685 + 0.8 * lift + 0.4 * flick, ye + 0.055), _at(c1, 0.69 + 0.6 * lift + flick, ye)]
                H.add(curve(P, N, OFF + 0.006 + 0.5 * lift), width * rng.uniform(0.95, 1.08), 0.05, _outward, taper=tp)
    for row, (n, lift) in enumerate(((23, 0.004), (20, 0.028), (15, 0.052))):    # 고른 앞머리: 가운데가 살짝 짧은 둥근 선
        for k in range(n):
            t = 2 * (k + 0.5) / n - 1 + rng.uniform(-0.02, 0.02)
            a1 = R(51) * t
            ye = 0.348 + 0.018 * row + rng.uniform(0.0, 0.022) - 0.1 * _ss(abs(t), 0.82, 1.0)
            P = [(-0.12 + 0.1 * t, 0.632 + lift, -0.12), _at(a1 * 0.45, 0.42 + 0.5 * lift, 0.625 + lift), _at(a1 * 0.8, 0.605 + 0.8 * lift, 0.535), _at(a1 * 0.96, 0.662 + lift, 0.44), _at(a1, 0.662 + 0.7 * lift, ye)]
            H.add(curve(P, 34, OFF + 0.01 + 0.6 * lift), rng.uniform(0.115, 0.135), 0.05, _outward, taper=0.6)
    for sx in (-1, 1):                                           # 얼굴 옆을 감싸는 긴 가닥
        for k in range(9):
            t = k / 8
            a1, l = R(50 + 13 * t), 0.015 + 0.05 * t
            P = [(-0.12 + sx * 0.04, 0.632 + l, -0.24 + 0.2 * t), _at(sx * a1 * 0.5, 0.42 + 0.5 * l, 0.63 + l), _at(sx * a1 * 0.86, 0.63 + l, 0.5), _at(sx * a1, 0.68 + l, 0.22),
                 _at(sx * a1, 0.67 + l, -0.18), _at(sx * a1 * 1.02, 0.7 + l, -0.34), _at(sx * a1 * 1.04, 0.775 + l, -0.4 + 0.02 * t)]
            H.add(curve(P, N, OFF + 0.01 + 0.5 * l), rng.uniform(0.11, 0.13), 0.05, _outward, taper=0.75)
    o = len(H.V)                                                 # 가르마 속 언덕
    T = LH.Two(1)
    T.V, T.N, T.U, T.F = H.V, H.N, H.U, H.F
    LH._part_top(T, 0.705)
    for i in range(o, len(H.V)):
        H.V[i][0] -= 0.12


def hair(style, seed=1):
    if style not in STYLES:
        return LH.hair(style, seed)
    H = Hair(seed)
    if style == "rs_none":
        H.cap(0.02, front_line=0.45, back_low=0.2, side_low=0.3)
        return H.mesh()
    if style == "rs_flip":
        _flip(H, H.rng)
    else:
        _curl(H, H.rng, style)
    return LH.WH.SH.lift_fringe(H.mesh())
