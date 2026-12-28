# -*- coding: utf-8 -*-
"""40편 헤어 (도둑 100명이 갇힌 금고) 번개손·콩이·할머니. 앞편 스타일은 그대로 두고 새 스타일만 더함. 전부 직접 만든 모양.
머리 좌표: 중심 0, 반지름 0.6, 앞 -z, 위 +y, +x = 화면 왼쪽(앞에서 볼 때). 앞머리 끝은 눈썹(y 0.27) 위.

- vt_wave (번개손): 화면 오른쪽 가르마에서 왼쪽으로 크게 물결치며 넘긴 굵고 풍성한 머리 + 이마로 흘러내린 한 다발.
- vt_sprout (콩이): 끝이 안으로 말린 둥근 단발. 정수리의 새싹 두 가닥은 sprout().
- vt_puff (할머니): 앞 물결 + 폭신하게 올린 큰 쪽머리.
"""
import functools
import math

import numpy as np

import kk_hair as KH
import wz_hair as W
from cl_hair import _ss, curve
from dr_hair import back_fall  # noqa: F401  (dr_cast 가 찾는 이름)
from jj_hair import _at
from kk_hair import _gather, _unit, _wisp
from ng_hair import Hair, on_surface, _outward

OFF = W.OFF
STYLES = ("vt_wave", "vt_sprout", "vt_puff")
R = math.radians


# ------------------------------------------------------------------ 번개손
PX = -0.2                                                          # 가르마 x (화면 오른쪽)


def _lane(H, pts, amp, ph, width, taper, lift=0.0, n=44, freq=1.45):
    """조절점을 지나는 결에 큰 물결을 얹음. 물결은 뿌리에서 0, 끝으로 갈수록 커짐."""
    C = curve(pts, n, OFF + 0.01 + lift)
    out = []
    for i, p in enumerate(C):
        s = i / (n - 1)
        t = C[min(n - 1, i + 1)] - C[max(0, i - 1)]
        t = t / max(1e-6, np.linalg.norm(t))
        o = _outward(p)
        b = np.cross(t, o)
        b /= max(1e-6, np.linalg.norm(b))
        w = _ss(s, 0.08, 0.4)
        q = 2 * math.pi * freq * s + ph
        out.append(p + b * amp * w * math.sin(q) + o * 0.55 * amp * w * (1 + math.cos(q)))
    H.add(out, width, 0.058, _outward, taper=taper)


def _wave(H, rng):
    H.cap(OFF * 0.8, front_line=0.46, back_low=-0.36, side_low=0.0)
    for lay, (n, puff, w) in enumerate(((66, 0.02, 0.125), (56, 0.075, 0.125), (44, 0.135, 0.13))):     # +x 쪽으로 넘긴 큰 머리
        for k in range(n):
            t = (k + rng.uniform(0.3, 0.7)) / n
            g, u = k // 5, (k % 5 - 2) / 2
            pf = puff * (1.0 - 0.35 * t) + 0.02 * math.sin(2.1 * g + lay)
            z = -0.5 + 0.86 * t + 0.03 * lay
            y0 = 0.5 + 0.13 * _ss(t, 0.0, 0.16)
            ph = 0.9 * lay + 0.5 * math.sin(1.7 * g)
            end = 0.03 * abs(u) + 0.02 * math.sin(2.7 * g)
            P = [(PX, y0, z), (PX + 0.2, 0.655 + 1.25 * pf + 0.05 * (1 - t), z * 0.98 - 0.02), _at(R(25 + 78 * t), 0.6 + pf, 0.5 + 0.06 * (1 - t) + 0.5 * pf),
                 _at(R(47 + 68 * t), 0.69 + pf, 0.26), _at(R(70 + 58 * t), 0.7 + 0.8 * pf, 0.02), _at(R(90 + 54 * t - 3 * u), 0.7 + 0.55 * pf, -0.18 - 0.08 * t),
                 _at(R(104 + 52 * t - 5 * u), 0.72 + 0.4 * pf, -0.31 - 0.1 * t + end)]
            _lane(H, P, 0.034, ph, w * rng.uniform(0.94, 1.06), 0.78, 0.5 * pf)
    for lay, (n, puff, w) in enumerate(((44, 0.012, 0.12), (36, 0.045, 0.12))):                            # -x 쪽 짧은 옆머리
        for k in range(n):
            t = (k + rng.uniform(0.3, 0.7)) / n
            g, u = k // 4, (k % 4 - 1.5) / 1.5
            z = -0.5 + 0.86 * t
            P = [(PX, 0.5 + 0.13 * _ss(t, 0.0, 0.16), z), _at(-R(36 + 66 * t), 0.58 + puff, 0.5), _at(-R(56 + 60 * t), 0.665 + puff, 0.27), _at(-R(76 + 54 * t), 0.68 + puff, 0.03),
                 _at(-R(93 + 51 * t - 3 * u), 0.68 + puff, -0.17 - 0.08 * t), _at(-R(105 + 50 * t - 5 * u), 0.7 + puff, -0.3 - 0.1 * t + 0.03 * abs(u) + 0.02 * math.sin(2.3 * g))]
            _lane(H, P, 0.018, 0.5 * math.sin(1.9 * g), w, 0.8, puff * 0.5)
    for lay, (n, puff) in enumerate(((40, 0.015), (32, 0.06), (24, 0.1))):                                 # 뒤통수
        for k in range(n):
            a = (122, 104, 98)[lay] + (116, 134, 140)[lay] * (k + rng.uniform(0.3, 0.7)) / n
            g, u = k // 5, (k % 5 - 2) / 2
            P = [(-0.06, 0.63, 0.14), _at(R(a), 0.52 + puff, 0.53), _at(R(a - 3), 0.68 + puff, 0.28), _at(R(a - 7), 0.7 + puff, 0.0), _at(R(a - 9 - 3 * u), 0.69 + 0.6 * puff, -0.24), _at(R(a - 11 - 5 * u), 0.715, -0.44 + 0.03 * abs(u))]
            _lane(H, P, 0.03, 0.6 * math.sin(1.7 * g), 0.13, 0.78, puff * 0.5)
    for k in range(40):                                            # 이마 머리선에서 뒤로 빗어 올린 결 (큰 머리 아래로 보이는 곳)
        a = -40 + 86 * (k + rng.uniform(0.4, 0.6)) / 40
        P = [_at(R(a), 0.585, 0.415 + 0.004 * math.sin(0.9 * k)), _at(R(a + 1), 0.625, 0.46), _at(R(a + 3), 0.6, 0.555), (0.5 * math.sin(R(a)) + 0.06, 0.65, -0.3), (0.42 * math.sin(R(a)) + 0.1, 0.66, -0.05)]
        H.add(curve(P, 26, lambda q: -0.02 + (OFF + 0.035) * _ss(q, 0.0, 0.16)), 0.12, 0.055, _outward, taper=0.4)
    for k in range(7):                                             # 가르마 골을 메움
        x = PX + 0.03 * (k - 3)
        H.add(curve([(x, 0.47, -0.55), (x, 0.6, -0.42), (x, 0.65, -0.1), (x * 0.8, 0.64, 0.16), (x * 0.7, 0.55, 0.44)], 26, OFF + 0.012), 0.11, 0.05, _outward, taper=0.5)
    # 이마로 흘러내린 한 다발: 솟았다가 S 자로 휘어 눈썹 위에서 안으로 말림
    for k in range(9):
        u = (k - 4) / 4
        P = [(-0.12 + 0.03 * u, 0.62, -0.32), _at(R(-13 + 4.5 * u), 0.64, 0.61), _at(R(-17 + 5 * u), 0.76, 0.5), _at(R(-8 + 4.2 * u), 0.745, 0.385), _at(R(4 + 1.2 * u), 0.715, 0.3 + 0.012 * abs(u))]
        H.add(curve(P, 34, OFF + 0.05), 0.1, 0.058, _outward, taper=0.84)
    for sx in (1, -1):                                             # 귀 앞 짧은 구레나룻
        _wisp(H, rng, [_at(R(sx * 62), 0.655, 0.28), _at(R(sx * 65), 0.68, 0.1), _at(R(sx * 69), 0.68, -0.08)], n=5, w=0.095, spread=0.06, off=0.012, taper=0.85)


# ------------------------------------------------------------------ 콩이
TOP = np.array([0.0, 0.66, 0.05])


def _sprout(H, rng):
    H.cap(OFF * 0.8, front_line=0.42, back_low=-0.36, side_low=-0.1)

    def low(d):                                                    # 끝선: 앞머리 -> 볼 옆 -> 목덜미
        return 0.305 - 0.022 * math.cos(math.pi * d / R(44)) * (d < R(44)) - 0.6 * _ss(d, R(43), R(62)) - 0.08 * _ss(d, R(100), R(170))
    for lay, (n, puff, dy, w) in enumerate(((112, 0.0, 0.035, 0.12), (98, 0.045, 0.02, 0.125), (98, 0.09, 0.0, 0.125))):
        for k in range(n):
            a = 2 * math.pi * (k + 0.37 * lay + rng.uniform(-0.15, 0.15)) / n - math.pi
            g, u = k // 7, (k % 7 - 3) / 3
            d = abs(a)
            fr = 1 - _ss(d, R(40), R(58))
            pf = puff * (1 - 0.72 * fr)
            y = low(d) + dy + ((0.034 - 0.016 * fr) * abs(u) ** 1.4 if lay == 2 else 0.0) + 0.006 * math.sin(2.3 * g + lay)
            tw = R(5 * math.sin(1.3 * g + lay)) * (1 - 0.5 * fr) + R(4) * fr
            e = a + tw - R((4.5 - 2.3 * fr) * u) * (lay == 2)
            P = [TOP + np.array([0.05 * math.sin(a), 0.3 * pf, -0.05 * math.cos(a)]), _at(a, 0.33 + 0.6 * pf, 0.655 + 0.6 * pf), _at(a, 0.53 + 0.85 * pf, 0.575 + 0.5 * pf), _at(a, 0.63 + pf, 0.47 + 0.25 * pf)]
            m = 6 if fr < 0.5 else 3
            for t in np.linspace(0.0, 1.0, m + 1)[1:]:
                yy = 0.47 + (y - 0.47) * t
                bulge = (0.05 + pf) * math.sin(math.pi * min(1, 0.25 + 0.62 * t)) if fr < 0.5 else 0.02 + pf * (1 - 0.4 * t)
                P.append(_at(a + (e - a) * t, 0.655 + bulge - 0.035 * _ss(t, 0.75, 1.0) * (1 - fr), yy))
            H.add(curve(P, 34, OFF + 0.01 + 0.4 * pf), w * rng.uniform(0.94, 1.06), 0.055, _outward, taper=0.74 if lay == 2 else 0.5)


@functools.lru_cache(None)
def sprout(seed=1):
    """정수리에서 솟아 양쪽으로 휘어지는 새싹 두 가닥: 가운데가 통통하고 끝이 뾰족한 잎 모양."""
    H = Hair(seed + 20)
    for sx, L, yaw in ((1, 1.0, 0.0), (-1, 0.82, 0.05)):
        for q in range(7):
            u = (q - 3) / 3
            P, base = [], np.array([0.015 * sx, 0.68, 0.0])
            for t in np.linspace(0, 1, 26):
                x = sx * L * (0.02 + 0.34 * t ** 1.7)
                y = L * (0.42 * math.sin(math.pi * 0.62 * t) / math.sin(math.pi * 0.5) - 0.02 * t)
                wide = 0.085 * math.sin(math.pi * min(1.0, 0.1 + 0.9 * t) ** 1.25) + 0.012 * (1 - t)
                P.append(base + np.array([x, y + 0.02 * (1 - u * u) * math.sin(math.pi * t), yaw * t + u * wide]))
            H.add(P, 0.05, 0.05, lambda c, sx=sx: _unit((-0.5 * sx, 1.0, -0.25)), taper=0.55)
    return H.mesh()


# ------------------------------------------------------------------ 할머니
BD = _unit((0.0, 0.92, 0.4))
BUN_R = 0.36
BUN = on_surface(BD, OFF + 0.05) + BD * 0.23


def _puff(H, rng):
    H.cap(OFF * 0.8, front_line=0.46, back_low=-0.38, side_low=0.0)

    def line(a):
        d = abs(a)
        return 0.43 - 0.39 * _ss(d, R(36), R(68)) - 0.16 * _ss(d, R(66), R(95)) - 0.26 * _ss(d, R(105), R(165))
    _gather(H, rng, line, BD, ((124, 0.0, 0.03, 0.105), (96, 0.012, 0.075, 0.115), (70, 0.03, 0.12, 0.125), (44, 0.2, 0.13, 0.135)), loose=0.085, clump=7)
    u = np.array([1.0, 0, 0])
    v = np.cross(BD, u)
    N = lambda p: _unit(p - BUN)
    for lay in range(2):                                           # 폭신한 큰 쪽: 굵은 물결로 감아 올린 가닥
        n = 34 - 4 * lay
        for k in range(n):
            P = []
            for s in np.linspace(0, 1, 46):
                lat = R(-56 + 138 * s)
                th = 2 * math.pi * k / n + 1.5 * s + 0.16 * math.sin(2 * math.pi * k / 6 + 5 * s)
                r = BUN_R - 0.05 * (1 - lay) + 0.03 * math.sin(2 * math.pi * k / 6.0 + 3 * s)
                P.append(BUN + r * (math.cos(lat) * (math.cos(th) * u + math.sin(th) * v) * 1.12 + math.sin(lat) * 0.84 * BD))
            H.add(P, 0.118 * rng.uniform(0.95, 1.08), 0.06, N, taper=0.7)
    for sx in (1, -1):                                             # 앞쪽 물결: 가운데에서 양옆으로 세 번 굽이치는 도톰한 다발
        for row, (off, dy) in enumerate(((0.07, 0.0), (0.115, 0.075))):
            for q in range(7):
                w = (q - 3) / 3
                P = []
                for t in np.linspace(0, 1, 40):
                    a = R(sx * (-7 + 97 * t))
                    y = 0.5 + dy - 0.46 * _ss(t, 0.3, 1.0) + 0.045 * math.sin(2 * math.pi * 2.1 * t + 0.6 * row) * _ss(t, 0.0, 0.12) + 0.062 * w * (1 - 0.55 * _ss(t, 0.75, 1))
                    r = 0.6 + off + 0.03 * math.cos(2 * math.pi * 2.1 * t) + 0.03 * (1 - w * w) - 0.1 * _ss(y, 0.5, 0.66)
                    P.append(np.array(_at(a, r, y)))
                H.add(P, 0.075, 0.06, _outward, taper=0.55)
        _wisp(H, rng, [_at(R(sx * 66), 0.67, 0.12), _at(R(sx * 70), 0.72, -0.04), _at(R(sx * 65), 0.71, -0.18), _at(R(sx * 71), 0.73, -0.29)], n=4, w=0.075, spread=0.04, off=0.03)


_FN = dict(vt_wave=_wave, vt_sprout=_sprout, vt_puff=_puff)


@functools.lru_cache(None)
def _make(style, seed):
    H = Hair(seed)
    _FN[style](H, H.rng)
    return H.mesh()


def hair(style, seed=1):
    return _make(style, seed) if style in STYLES else KH.hair(style, seed)
