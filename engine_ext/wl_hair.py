# -*- coding: utf-8 -*-
"""34편 헤어 (세상에서 제일 약한 자물쇠). sv_hair 까지의 스타일은 그대로 두고 새 스타일만 더함.
머리 좌표: 중심 0, 반지름 0.6, 앞 -z, 위 +y. 앞머리 끝은 새 표정의 눈썹(y 0.27) 위.

- wl_sweep (제비, 주인공): -x 쪽 깊은 가르마에서 +x 쪽으로 길게 쓸어 넘긴 비대칭 단발. +x 는 턱선, -x 는 귀 위, 뒤는 비스듬히.
  끝의 은색은 가닥 방향(uv 의 v = 뿌리 0 -> 끝 1) 그라데이션 그림으로 입힘 (wl_cast.dye). 겉의 짧은 층은 v 를 덜 채워 아랫단만 은색
- wl_sweep_hat: 냄비를 쓸 때. 정수리 층을 뺀 같은 머리
- wl_tied (십 년 뒤): 앞머리는 같은 쪽으로 쓸고 뒤는 목덜미에서 낮게 묶어 등 뒤로 내린 머리
"""
import math

import numpy as np

import gp_hair as GH
import pk_hair as PH
import sv_hair as SH
import wz_hair as W
from cl_hair import _ss, curve
from dr_hair import back_fall  # noqa: F401  (dr_cast 가 찾는 이름)
from ng_hair import Hair, _outward

OFF = W.OFF
STYLES = ("wl_sweep", "wl_sweep_hat", "wl_tied")
PART = math.radians(-34)                                         # 가르마가 이마와 만나는 방위
R = math.radians


def end_line(a):
    """방위 a(0 = 앞, + = +x 쪽) 의 머리 끝 높이."""
    d = abs(a)
    fr = 0.42 - 0.085 * _ss(a, PART, R(8))                     # 앞머리 끝선은 가르마에서 +x 쪽으로 비스듬히 내려옴
    if a >= 0:
        y = fr - 0.75 * _ss(d, R(41), R(63))
        return y + 0.1 * _ss(d, R(115), R(180))
    y = fr - 0.475 * _ss(d, R(42), R(66))
    return y - 0.29 * _ss(d, R(92), R(180))


# 층마다: (다발 수, 머리에서 뜨는 정도, 끝선보다 짧은 정도, 너비, 끝이 가늘어지는 정도). 첫 층은 살이 비치지 않게 넓고 뭉툭한 속머리
ROWS = dict(wl_sweep=((44, 0.0, 0.07, 0.17, 0.45), (38, 0.018, 0.0, 0.14, 0.92), (30, 0.055, 0.06, 0.16, 0.92), (22, 0.095, 0.17, 0.175, 0.92), (18, 0.11, 0.31, 0.19, 0.92)),
            wl_sweep_hat=((44, 0.0, 0.07, 0.17, 0.45), (38, 0.016, 0.0, 0.14, 0.92), (26, 0.036, 0.08, 0.16, 0.92)))
N = 44


def _at(a, r, y):
    return (math.sin(a) * r, y, -math.cos(a) * r)


def _put(H, pts, width, vmax, taper=0.92):
    """가닥 하나. 끝의 v 를 vmax 까지만 채움."""
    o = len(H.U)
    H.add(pts, width, 0.06, _outward, taper=taper)
    for i in range(o, len(H.U)):
        H.U[i][1] *= vmax


def _flow(H, rng, rows, lo=-math.pi, hi=math.pi):
    for row, (n, off, short, width, tp) in enumerate(rows):
        for k in range(n):
            a1 = 2 * math.pi * (k + 0.41 * row + rng.uniform(-0.2, 0.2)) / n - math.pi
            if not lo <= a1 <= hi or (row and PART - 0.12 < a1 < R(43)):   # 이마 위 겉결은 _bangs 의 긴 가닥이 맡음
                continue
            d = abs(a1)
            L = 0.54 - end_line(a1)                              # 머리 길이에 맞춰 층을 줌
            ye = end_line(a1) + short * min(1.0, L / 0.6) + (rng.uniform(0.0, 0.03) if d < 0.75 else rng.uniform(-0.03, 0.04))
            lift = off * rng.uniform(0.8, 1.15)
            if a1 > PART:                                        # 가르마에서 이마를 가로질러 +x 쪽으로
                b0 = PART + (a1 - PART) * (0.24 + 0.68 * _ss(d, R(66), R(150)))
            else:                                                # 짧은 쪽은 살짝 뒤로 빗김
                b0 = a1 + R(14) * _ss(d, R(40), R(70)) * (1 - _ss(d, R(120), R(170)))
            z = 0.14 - 0.5 * _ss(math.cos(a1), -0.3, 0.85)
            root = np.array([-0.24 + 0.06 * _ss(z, -0.3, 0.14), 0.625 + 0.7 * lift, z])
            curl = 0.03 * _ss(d, R(60), R(90)) * rng.uniform(0.2, 1.0)
            vmax = (1.0 - 0.9 * max(0.0, ye - end_line(a1) - 0.03) / max(0.35, L)) * (0.86 + 0.14 * _ss(d, R(40), R(60)))   # 앞머리는 은색이 살짝만
            for j in (-1, 0, 1):                                 # 뿌리는 벌어지고 끝은 모이는 다발
                c0, c1 = b0 + j * 2.0 / n, a1 + j * 0.3 / n
                da = c1 - c0
                P = [root + np.array([0.0, 0.0, 0.03 * j]), _at(c0, 0.36, 0.64 + 1.15 * lift), _at(c0 + 0.42 * da, 0.61 + 0.75 * lift, 0.525 + 0.6 * lift),
                     _at(c0 + 0.86 * da, 0.675 + lift, ye + (0.5 - ye) * (0.5 if d > 0.75 else 0.42)), _at(c1, 0.672 + lift - curl, ye)]
                _put(H, curve(P, N, OFF + 0.006 + 0.5 * lift), width * rng.uniform(0.92, 1.1), vmax, tp)


def _bangs(H, rng, lifts, n=13):
    """가르마에서 이마를 비스듬히 가로질러 +x 관자놀이로 흘러 내려가는 긴 앞머리 (들쭉날쭉한 끝을 덮음)."""
    for row, lift in enumerate(lifts):
        for k in range(n):
            t = (k + 0.5 * row) / (n - 0.5)                      # 0 = 이마 맨 아래 결, 1 = 정수리 쪽
            y = 0.375 + 0.02 * row + 0.17 * t + rng.uniform(-0.006, 0.006)
            e = 0.2 - 0.34 * t + rng.uniform(-0.05, 0.05)
            az = 47 + 17 * t + rng.uniform(-2, 2)
            l = lift + 0.02 * t
            P = [(-0.27 + 0.05 * t, 0.63 + l, -0.3 + 0.26 * t), _at(PART + R(3 + 6 * t), 0.6 + 0.6 * l, 0.52 + 0.06 * t + 0.4 * l), _at(R(-10 + 6 * t), 0.665 + l, y + 0.045),
                 _at(R(14 + 6 * t), 0.675 + l, y), _at(R(35 + 8 * t), 0.675 + l, y - 0.035 - 0.06 * t), _at(R(az), 0.672 + l, e)]
            _put(H, curve(P, N, OFF + 0.01 + 0.6 * l), rng.uniform(0.12, 0.145), 0.93, 0.88)


def _part_top(H, top):
    """가르마 속 언덕: 가닥 뿌리가 모인 자리의 틈을 아래에서 메워, 고개를 숙일 때 검은 구멍으로 보이지 않게 함."""
    c, r, nu, nv = np.array([-0.215, 0.56, -0.1]), np.array([0.2, top - 0.56, 0.46]), 40, 14
    o = len(H.V)
    for j in range(nv + 1):
        for i in range(nu):
            t, a = 0.5 * math.pi * j / nv, 2 * math.pi * i / nu
            d = np.array([math.sin(t) * math.cos(a), math.cos(t), math.sin(t) * math.sin(a)])
            q = d / r
            q[1] += 2.0 / r[1] * 0.35                            # 위쪽 위주의 부드러운 법선
            H.V.append([float(v) for v in c + d * r])
            H.N.append([float(v) for v in q / np.linalg.norm(q)])
            H.U.append([0.2 + 0.35 * d[2], 0.3 + 0.12 * abs(d[0])])
    for j in range(nv):
        for i in range(nu):
            a, b, e, f = o + j * nu + i, o + j * nu + (i + 1) % nu, o + (j + 1) * nu + (i + 1) % nu, o + (j + 1) * nu + i
            H.F += [[a, b, e], [a, e, f]]


def _sweep(H, rng, style):
    H.cap(OFF * 0.8, front_line=0.42, back_low=-0.24, side_low=0.06)
    _flow(H, rng, ROWS[style])
    _bangs(H, rng, (0.012, 0.03) if style == "wl_sweep_hat" else (0.02, 0.05, 0.085))
    _part_top(H, 0.68 if style == "wl_sweep_hat" else 0.728)


# ------------------------------------------------------------------ 십 년 뒤: 목덜미에 낮게 묶은 머리
TIE = np.array([0.0, -0.13, 0.87])                                # 끈 자리 (wl_cast 의 끈 메시도 이 값을 씀)
TAIL = [(0, 0.0, 0.8), (0, -0.13, 0.9), (0.02, -0.3, 1.02), (0.05, -0.56, 1.06), (0.08, -0.86, 1.0)]


def _tied(H, rng):
    H.cap(OFF * 0.8, front_line=0.4, back_low=-0.36, side_low=-0.02)
    for layer in range(3):                                       # 가르마에서 뒤로 빗어 끈 자리로 모이는 결
        n = 46
        for k in range(n):
            u = -1 + 2 * (k + 0.33 * layer) / n                  # -1 = -x 옆얼굴, 0 = 뒤 가운데, 1 = +x 옆얼굴
            sx = -1 if u < 0 else 1
            t = abs(u)
            a = math.pi - R(130) * t
            o = 0.014 * layer
            x0 = -0.2 + sx * 0.02
            P = [(x0, 0.64, 0.16 - 0.44 * t), _at(sx * (a - 0.1 * t), 0.44, 0.64 + o), _at(sx * a, 0.64 + o, 0.5 - 0.06 * t),
                 _at(sx * (a + (math.pi - a) * 0.34), 0.68 + o, 0.26 - 0.2 * t), _at(sx * (a + (math.pi - a) * 0.74), 0.69 + o, 0.05 - 0.2 * t),
                 (sx * 0.07 * (0.3 + t), TIE[1] + 0.03, TIE[2] - 0.08)]
            _put(H, curve(P, 40, OFF + 0.006 + o), rng.uniform(0.14, 0.165), 0.55)
    PH._side_sweep(H, rng, np.array([0.0, TIE[1], TIE[2]]), a0=56, low=-0.36)
    PH._edge(H, rng, 0.45, -0.34)                                # 짧은 쪽 얼굴 옆선을 매끈하게
    for i in range(len(H.U)):                                    # 묶은 머리 결에는 은색이 들지 않게
        H.U[i][1] = min(H.U[i][1], 0.55)
    o = len(H.U)
    GH._bundle(H, rng, curve(TAIL, 36, 0.0), rad=0.14, wave=0.014, tip=0.72, r0=0.055)
    _flow(H, rng, [(n, 0.02 + 0.6 * off, s, w, t) for n, off, s, w, t in ROWS["wl_sweep"][:4]], R(-52), R(90))
    _bangs(H, rng, (0.015, 0.04, 0.065))
    _part_top(H, 0.705)


def hair(style, seed=1):
    if style not in STYLES:
        return SH.hair(style, seed)
    H = Hair(seed)
    if style == "wl_tied":
        _tied(H, H.rng)
    else:
        _sweep(H, H.rng, style)
    return SH.lift_fringe(H.mesh())
