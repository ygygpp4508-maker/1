# -*- coding: utf-8 -*-
"""43편 헤어 (레벨 1만 뽑는 길드) 찬들·순이 할머니·황금 길드장·꼬마 순이. 앞편 스타일은 그대로 두고 새 스타일만 더함. 전부 직접 만든 모양.
머리 좌표: 중심 0, 반지름 0.6, 앞 -z, 위 +y, +x = 화면 왼쪽(앞에서 볼 때). 앞머리 끝은 눈썹(y 0.27) 위.

- lg_wind (찬들): 화면 왼쪽으로 바람에 날린 듯한 층 머리. 하얀 앞머리 한 가닥은 white().
- lg_bun (순이 할머니): 가운데 가르마에서 곱게 빗어 뒤로 쪽 찐 머리.
- lg_slick (황금 길드장): 이마에서 부풀려 뒤로 넘긴 물결, 목덜미에서 살짝 뻗침.
- lg_bob (꼬마 순이): 끝이 안으로 말린 찰랑한 단발.
"""
import functools
import math

import numpy as np

import yr_hair as YH
import zt_hair as ZH
from cl_hair import _ss, curve
from dr_hair import back_fall  # noqa: F401  (dr_cast 가 찾는 이름)
from jj_hair import _at
from ng_hair import Hair, _outward

OFF = ZH.OFF
STYLES = ("lg_wind", "lg_bun", "lg_slick", "lg_bob")
R = math.radians
SPLIT = 0.8                                                        # 결 그림에서 하얀 가닥이 시작하는 가로 자리


def texture(path, dark, base, light, white=None):
    """결마다 밝은 색이 섞인 머릿결. white 가 있으면 오른쪽 띠에 하얀 가닥 색을 따로 그림."""
    ZH.texture(path, dark, base, light, seed=43)
    if white:
        from PIL import Image
        im = Image.open(path).convert("RGB")
        w, h = im.size
        ZH.texture(path, *white, seed=44)
        k = int(w * SPLIT)
        out = Image.new("RGB", (w, h))
        out.paste(im.resize((k, h)), (0, 0))
        out.paste(Image.open(path).convert("RGB").resize((w - k, h)), (k, 0))
        out.save(path)


def _band(m, lo, hi):
    m["uvs"] = [[round(lo + (hi - lo) * min(1.0, max(0.0, u)), 4), v] for u, v in m["uvs"]]
    return m


# ------------------------------------------------------------------ 찬들
def _wind(H, rng):
    H.cap(OFF * 0.8, front_line=0.42, back_low=-0.36, side_low=-0.08)
    ZH._under(H, rng, lambda d: -0.1 - 0.24 * _ss(d, 80, 140))
    #       간격, 시작 방위, 끝 높이, 부푼 정도, 뻗는 정도, 굵기
    rows = ((13, 52, -0.15, 0.03, 0.1, 0.1), (15, 56, 0.03, 0.07, 0.12, 0.11), (18, 50, 0.16, 0.11, 0.13, 0.115), (24, 48, 0.27, 0.145, 0.1, 0.12), (40, 52, 0.36, 0.17, 0.05, 0.125))
    for row, (st, a0, y1, puff, flip, r) in enumerate(rows):
        n = int(round((360 - 2 * a0) / st)) + 1
        for k in range(n):
            a = a0 + (360 - 2 * a0) * k / (n - 1)
            sa = (a if a < 180 else a - 360) + rng.uniform(-3, 3)
            lee = max(0.0, math.sin(R(sa)))                        # 1: 바람이 빠져나가는 화면 왼쪽
            back = _ss(abs(sa), 85, 150)
            sw = 22 * math.cos(R(sa)) if row else 12 * math.cos(R(sa))
            sw *= 0.25 + 0.75 * _ss(math.sin(R(sa)), -0.55, 0.25)      # 바람을 맞는 쪽은 머리에 붙어 곧게
            ye = y1 - 0.15 * back * (row < 2) + 0.05 * math.sin(3.1 * k + row) + 0.1 * lee * (row > 0)
            f = flip * (0.15 + 1.0 * lee)
            y0 = 0.47 + 0.5 * puff
            P = [(-0.06 + 0.03 * math.sin(R(sa)), 0.61 + 0.95 * puff, 0.04 - 0.05 * math.cos(R(sa))), _at(R(sa), 0.42 + 0.5 * puff, 0.63 + 0.95 * puff), _at(R(sa + 0.25 * sw), 0.62 + puff, y0),
                 _at(R(sa + 0.6 * sw), 0.685 + puff, 0.45 * y0 + 0.55 * ye), _at(R(sa + 0.9 * sw), 0.69 + puff + 0.4 * f, ye + 0.0), _at(R(sa + 1.35 * sw + 7 * lee), 0.7 + puff + 1.3 * f, ye - 0.09 + 0.05 * lee)]
            YH._lock(H, rng, P, r=r, n=10, amp=0.008, freq=0.7, ph=1.9 * k + row, out=_at(R(sa), 1, 0.35), flat=0.45, tip=0.9, width=0.088, twist=0.25, steps=34)
    #        뿌리 방위, 끝 방위, 끝 높이, 뜨는 정도: 화면 왼쪽으로 쓸린 앞머리 두 겹
    for i, (a0, a1, ye, off) in enumerate(((-46, -38, 0.12, 0.02), (-36, -22, 0.29, 0.03), (-24, -7, 0.31, 0.04), (-11, 8, 0.31, 0.05), (3, 23, 0.31, 0.045), (17, 38, 0.29, 0.04), (31, 52, 0.17, 0.035),
                                           (-40, -20, 0.36, 0.09), (-27, -6, 0.37, 0.1), (11, 34, 0.355, 0.105), (25, 50, 0.29, 0.1))):
        YH._lock(H, rng, _fringe(a0, a1, ye, off), r=0.1, n=11, amp=0.015, freq=1.0, ph=1.3 * i, out=_at(R(a0), 1, 0.3), flat=0.5, tip=0.86, width=0.085, twist=0.4, steps=30, r0=0.7)


def _fringe(a0, a1, ye, off):
    return [(-0.07 + 0.002 * a0, 0.62 + 0.9 * off, 0.02), _at(R(a0), 0.43 + 0.6 * off, 0.64 + 0.9 * off), _at(R(a0 + 0.15 * (a1 - a0)), 0.63 + off, 0.52 + 0.4 * off),
            _at(R(a0 + 0.55 * (a1 - a0)), 0.69 + off, 0.45 * 0.52 + 0.55 * ye + 0.02), _at(R(a1), 0.7 + off, ye), _at(R(a1 + 7), 0.72 + off, ye + 0.012)]


@functools.lru_cache(None)
def white(seed=1):
    """하얀 앞머리 한 가닥 (이마 가운데에서 화면 왼쪽으로)."""
    H = Hair(seed + 30)
    YH._lock(H, H.rng, _fringe(-8, 15, 0.33, 0.115), r=0.105, n=15, amp=0.012, freq=1.0, ph=0.6, out=_at(R(-8), 1, 0.3), flat=0.36, tip=0.9, width=0.07, twist=0.3, steps=34, r0=0.7)
    return _band(H.mesh(), SPLIT + 0.03, 0.97)


# ------------------------------------------------------------------ 순이 할머니
BUN = np.array([0.0, 0.16, 0.86])


def _bun(H, rng):
    H.cap(OFF * 0.8, front_line=0.44, back_low=-0.36, side_low=-0.02)
    for lay, (n, off) in enumerate(((46, 0.0), (40, 0.045), (32, 0.09))):
        for sx in (1, -1):
            for k in range(n):
                q = (k + rng.uniform(0.3, 0.7)) / n                # 0: 이마 선, 1: 정수리 뒤
                g = 0.012 * math.sin(2 * math.pi * k / 6)
                z0 = -0.46 + 0.8 * q
                a = 30 + 112 * q
                low = (0.2 - 0.3 * _ss(q, 0.0, 0.3) + 0.36 * _ss(q, 0.35, 1.0))
                P = [(0.012 * sx, 0.6 + off + 0.05 * _ss(q, 0, 0.3) + g, z0), _at(R(sx * (a - 6 * (1 - q))), 0.47 + off + g, 0.585 + 0.4 * off), _at(R(sx * a), 0.63 + off + g, 0.45),
                     _at(R(sx * (a + 0.35 * (150 - a))), 0.675 + off + g, 0.45 + (low - 0.45) * 0.75), _at(R(sx * (a + 0.7 * (160 - a))), 0.69 + off + g, 0.5 * low + 0.06), tuple(BUN * [1, 1, 0.86] + [0.07 * sx, 0, 0])]
                H.add(curve(P, 38, OFF + 0.008 + 0.6 * off), rng.uniform(0.115, 0.14), 0.05, _outward, taper=0.35)
        for sx in (1, -1):                                         # 귀 뒤와 목덜미에서 올려 빗은 결
            for k in range(26):
                a = 92 + 88 * (k + 0.5) / 26
                P = [_at(R(sx * a), 0.635 + 0.4 * off, -0.34 + 0.2 * _ss(-a, -120, -92)), _at(R(sx * (a + 0.2 * (180 - a))), 0.68 + 0.5 * off, -0.18), _at(R(sx * (a + 0.6 * (180 - a))), 0.71 + 0.5 * off, 0.0), tuple(BUN * [1, 1, 0.86])]
                H.add(curve(P, 24, OFF + 0.01 + 0.3 * off), 0.13, 0.05, _outward, taper=0.3)
    for lay, (r0, r1, d) in enumerate(((0.3, 0.3, 0.0), (0.29, 0.28, 0.08), (0.24, 0.22, 0.15), (0.17, 0.14, 0.19), (0.09, 0.05, 0.21))):   # 쪽: 겹겹이 감긴 둥근 결
        for k in range(9):
            t0 = 2 * math.pi * k / 9 + 0.7 * lay
            P = []
            for i in range(20):
                s = i / 19
                t, rr = t0 + 2.2 * s, r0 + (r1 - r0) * s + 0.022 * math.sin(3 * t0)
                P.append(BUN + [rr * 1.06 * math.cos(t), rr * 0.94 * math.sin(t), d - 0.03 + 0.012 * math.sin(2 * t0)])
            H.add(P, 0.125, 0.07, lambda c: (lambda q: q / np.linalg.norm(q))((c - BUN) * [1, 1, 0.6] + [0, 0, 0.13]), taper=0.25)
    for k in range(3):                                             # 쪽 한가운데를 메우는 짧은 결
        v = np.array([math.cos(1.05 * k), math.sin(1.05 * k), 0])
        H.add([BUN + v * t + [0, 0, 0.215 - 2.2 * t * t] for t in np.linspace(-0.13, 0.13, 12)], 0.12, 0.06, lambda c: np.array([0, 0, 1.0]), taper=0.1)
    for sx in (1, -1):                                             # 귀 앞으로 살짝 내려온 잔머리
        YH._lock(H, rng, [(sx * 0.12, 0.62, -0.32), _at(R(sx * 54), 0.56, 0.5), _at(R(sx * 63), 0.68, 0.26), _at(R(sx * 66), 0.7, 0.02), _at(R(sx * 63), 0.71, -0.16)],
                 r=0.07, n=9, amp=0.025, freq=1.2, ph=1.0 + sx, out=_at(R(sx * 62), 1, 0), tip=0.8, steps=30, width=0.08)


# ------------------------------------------------------------------ 황금 길드장
def _slick(H, rng):
    H.cap(OFF * 0.8, front_line=0.46, back_low=-0.36, side_low=0.0)
    ZH._under(H, rng, lambda d: 0.16 - 0.5 * _ss(d, 62, 120), front=54)
    for lay, (n, p, w) in enumerate(((13, 0.02, 0.1), (11, 0.08, 0.11), (8, 0.14, 0.115))):   # 이마에서 넘어가는 물결
        for k in range(n):
            u = -1 + 2 * k / (n - 1)
            a = (60 - 5 * lay) * u
            x = 0.56 * math.sin(R(a)) / math.sin(R(60))
            c = math.cos(R(a))
            up = p + 0.1 * (1 - u * u) + 0.012 * math.sin(2.2 * k)
            e = 0.05 * math.sin(1.7 * k + lay)
            P = [_at(R(a), 0.585 + 0.2 * p, 0.43 + 0.02 * lay), (x * 1.0, 0.63 + 0.8 * up, -0.52 * c - 0.05), (x, 0.7 + up, -0.22 * c), (x * 0.98, 0.69 + 0.9 * up, 0.14), (x * 0.98, 0.52 + 0.4 * up, 0.5 * (1 - 0.18 * u * u) + 0.4 * p),
                 (x * 1.0, 0.18, 0.66 * (1 - 0.3 * u * u) + p), (x * 1.0, -0.12 + e, 0.7 * (1 - 0.3 * u * u) + 0.9 * p), (x * 1.06, -0.28 + e + 0.07 * lay, 0.8 * (1 - 0.3 * u * u) + p)]
            YH._lock(H, rng, P, r=w, n=11, amp=0.028, freq=1.8, ph=0.5 * k + lay, out=(0.3 * u, 1, 0), side=(1, 0, 0), flat=0.55, tip=0.8, width=0.09, twist=0.25, steps=46, r0=0.75)
    for sx in (1, -1):                                             # 옆머리: 관자놀이에서 뒤로
        for i, (y, p) in enumerate(((0.36, 0.02), (0.23, 0.012), (0.1, 0.006), (-0.03, 0.0), (0.3, 0.05), (0.16, 0.045), (0.03, 0.035))):
            a0 = 60 + 7 * (0.36 - y) / 0.2 * 1.2
            P = [_at(R(sx * a0), 0.6, y + 0.03), _at(R(sx * (a0 + 12)), 0.675 + p, y + 0.03), _at(R(sx * (a0 + 34)), 0.7 + p, y - 0.01), _at(R(sx * (a0 + 58)), 0.7 + p, y - 0.09), _at(R(sx * (a0 + 82)), 0.7 + p, y - 0.19), _at(R(sx * (a0 + 104)), 0.7 + p, y - 0.27)]
            YH._lock(H, rng, P, r=0.105, n=12, amp=0.008, freq=1.2, ph=1.1 * i, out=_at(R(sx * 100), 1, 0), side=(0, 1, 0), flat=0.38, tip=0.82, width=0.088, twist=0.3, steps=36, r0=0.7)


# ------------------------------------------------------------------ 꼬마 순이
def _bob(H, rng):
    H.cap(OFF * 0.8, front_line=0.42, back_low=-0.36, side_low=-0.1)
    for lay, (n, puff, w) in enumerate(((96, 0.0, 0.125), (90, 0.045, 0.125), (84, 0.09, 0.125))):
        for k in range(n):
            a = 45 + 2 * lay + (270 - 4 * lay) * (k + rng.uniform(0.35, 0.65)) / n
            sa = a if a < 180 else a - 360
            u = (k % 8 - 3.5) / 3.5
            back = _ss(abs(sa), 60, 130)
            low = -0.36 + 0.02 * back + 0.035 * lay + 0.01 * abs(u)
            P = [(0, 0.63 + 0.5 * puff, -0.2 + 0.36 * back), _at(R(sa), 0.44 + 0.7 * puff, 0.6 + 0.6 * puff), _at(R(sa), 0.62 + puff, 0.44 + 0.2 * puff)]
            for t in (0.3, 0.6, 0.82):
                P.append(_at(R(sa - 0.8 * u * t), 0.67 + puff + 0.055 * math.sin(math.pi * 0.8 * t), 0.44 + (low - 0.44) * t))
            P.append(_at(R(sa - 2.0 * u), 0.655 + 0.85 * puff, low))
            H.add(curve(P, 40, OFF + 0.01 + 0.4 * puff), w * rng.uniform(0.94, 1.06), 0.055, _outward, taper=0.35)
    for i, (az, ye, off) in enumerate(((-44, 0.1, 0.0), (-33, 0.27, 0.004), (-22, 0.295, 0.008), (-11, 0.3, 0.004), (0, 0.302, 0.008), (11, 0.3, 0.004), (22, 0.295, 0.008), (33, 0.27, 0.004), (44, 0.1, 0.0),
                                       (-28, 0.315, 0.045), (-14, 0.325, 0.047), (0, 0.327, 0.045), (14, 0.325, 0.047), (28, 0.315, 0.045))):
        for q in range(9):
            u = (q - 4) / 4
            b0 = az * 0.96 + 6.5 * u
            P = [(0.002 * az, 0.63 + 0.7 * off, -0.06), _at(R(b0 * 0.9), 0.46 + 0.8 * off, 0.6 + 0.4 * off), _at(R(b0), 0.63 + off, 0.5 + 0.1 * off), _at(R(b0), 0.68 + 1.1 * off, 0.5 * (ye + 0.5)), _at(R(az + 5.6 * u), 0.668 + 0.9 * off, ye + 0.006 * abs(u))]
            H.add(curve(P, 32, OFF + 0.008 + 0.7 * off), rng.uniform(0.1, 0.115), 0.052, _outward, taper=0.5)


_FN = dict(lg_wind=_wind, lg_bun=_bun, lg_slick=_slick, lg_bob=_bob)


@functools.lru_cache(None)
def _make(style, seed):
    H = Hair(seed)
    _FN[style](H, H.rng)
    m = H.mesh()
    return _band(m, 0.0, SPLIT - 0.02) if style == "lg_wind" else m


def hair(style, seed=1):
    return _make(style, seed) if style in STYLES else ZH.hair(style, seed)
