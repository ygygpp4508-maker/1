# -*- coding: utf-8 -*-
"""38편 헤어 (사기꾼 사부의 진짜 제자) 허풍·솔이. 앞편 스타일은 그대로 두고 새 스타일만 더함. 전부 직접 만든 모양.
머리 좌표: 중심 0, 반지름 0.6, 앞 -z, 위 +y, +x = 화면 왼쪽(앞에서 볼 때). 앞머리 끝은 눈썹(y 0.27) 위, 콧수염은 입(y -0.12) 위.

- kk_sangtu (허풍): 정수리로 엉성하게 빗어 올린 상투 + 삐친 끝 + 이마와 귀 앞의 흘러내린 잔머리. 수염은 beard().
- kk_breeze (솔이): 바람에 날려 화면 왼쪽으로 쏠린 폭신한 앞머리 + 뒤통수 짧은 꽁지. 꽁지는 stub(긴 정도).
"""
import functools
import math

import numpy as np

import wl_hair as LH
import wz_hair as W
from cl_hair import _ss, curve
from dr_hair import back_fall  # noqa: F401  (dr_cast 가 찾는 이름)
from jj_hair import _at, _bundle
from ng_hair import Hair, on_surface, _outward

OFF = W.OFF
STYLES = ("kk_sangtu", "kk_breeze")
R = math.radians


def _unit(v):
    v = np.array(v, float)
    return v / np.linalg.norm(v)


def _gather(H, rng, line, bd, lays, loose=0.05, clump=5, end=0.97):
    """머리선 line(방위) 에서 묶은 자리 방향 bd 로 둥글게 빗어 모은 결. lays: (가닥 수, 머리선에서 올린 높이, 부푼 정도, 폭)."""
    for lay, (n, dy, puff, w) in enumerate(lays):
        for k in range(n):
            a = 2 * math.pi * (k + 0.31 * lay + rng.uniform(-0.12, 0.12)) / n - math.pi
            y0 = line(a) + dy + 0.016 * math.cos(2 * math.pi * k / 6.0)
            d0 = _unit(_at(a, math.sqrt(max(0.05, 1 - (y0 / 0.75) ** 2)) * 0.62, y0))
            om = math.acos(max(-1, min(1, float(np.dot(d0, bd)))))
            g = loose * math.sin(2 * math.pi * k / clump + lay)
            sw = np.cross(d0, bd)
            sw /= max(1e-6, np.linalg.norm(sw))
            P = []
            for s in np.linspace(0, end, 30):
                q = (math.sin((1 - s) * om) * d0 + math.sin(s * om) * bd) / math.sin(om)
                q = q + sw * g * math.sin(math.pi * s)
                lift = (OFF + 0.008 * lay) * (0.35 + 0.65 * _ss(s, 0.0, 0.14)) + puff * math.sin(math.pi * min(1.0, s * 1.1)) ** 0.7 + \
                    0.014 * math.sin(2 * math.pi * k / clump) * math.sin(math.pi * s)
                P.append(on_surface(q, lift))
            H.add(P, w * rng.uniform(0.92, 1.08), 0.055, _outward, taper=0.3)


def _wisp(H, rng, pts, n=4, w=0.075, spread=0.05, off=0.02, taper=0.9):
    """조절점을 따라 흘러내리는 고운 잔머리 한 다발. 끝에서 모임."""
    P = [np.array(p, float) for p in pts]
    for q in range(n):
        u = (q - (n - 1) / 2) / max(1, (n - 1) / 2)
        L = []
        for i, p in enumerate(P):
            s = i / (len(P) - 1)
            a = math.atan2(p[0], -p[2])
            side = np.array([math.cos(a), 0, math.sin(a)])
            L.append(p + side * u * spread * (1 - 0.6 * s) + np.array([0, 0.03 * abs(u) * s, 0]))
        H.add(curve(L, 32, OFF + off), w * rng.uniform(0.92, 1.08), 0.05, _outward, taper=taper)


# ------------------------------------------------------------------ 허풍
KD = _unit((0.05, 1.0, 0.16))
KNOT = on_surface(KD, OFF + 0.03)                                  # 상투 밑동
KAX = _unit((0.2, 1.0, 0.12))                                      # 조금 기울어짐


def _frame(ax):
    u = np.cross(ax, [0, 0, 1.0])
    u /= np.linalg.norm(u)
    return u, np.cross(ax, u)


def _sangtu(H, rng):
    H.cap(OFF * 0.8, front_line=0.47, back_low=-0.38, side_low=0.0)

    def line(a):
        d = abs(a)
        return 0.4 + 0.02 * math.cos(3 * a) - 0.36 * _ss(d, R(38), R(68)) - 0.16 * _ss(d, R(66), R(95)) - 0.28 * _ss(d, R(105), R(165))
    _gather(H, rng, line, KD, ((92, 0.0, 0.02, 0.12), (78, 0.015, 0.045, 0.12), (64, 0.05, 0.075, 0.125), (40, 0.2, 0.07, 0.13)), loose=0.075)
    u, v = _frame(KAX)
    c0 = KNOT + KAX * 0.27                                       # 통통한 상투 몸통: 비스듬히 감은 결
    N = lambda p: _unit(p - c0)
    for lay in range(2):
        n = 24 - 3 * lay
        for k in range(n):
            P = []
            for s in np.linspace(0, 1, 40):
                lat = R(-62 + 140 * s)
                th = 2 * math.pi * k / n + 1.7 * s + 0.12 * math.sin(2 * math.pi * k / 4)
                r = 0.185 - 0.04 * (1 - lay) + 0.018 * math.sin(2 * math.pi * k / 4.0)
                P.append(c0 + r * math.cos(lat) * (math.cos(th) * u + math.sin(th) * v) + 1.25 * r * math.sin(lat) * KAX)
            H.add(P, 0.1 * rng.uniform(0.95, 1.08), 0.06, N, taper=0.6)
    top = c0 + KAX * 0.17
    for k in range(18):                                           # 꼭대기에서 삐친 끝: 여섯 다발이 저마다 휨
        g = k // 3
        th = 2 * math.pi * g / 6 + 0.35
        dr = math.cos(th) * u + math.sin(th) * v
        sd = np.cross(KAX, dr)
        L = (0.27, 0.19, 0.24, 0.17, 0.26, 0.2)[g]
        j = (k % 3 - 1) * 0.035
        P = [top + dr * 0.02 + sd * j, top + dr * 0.075 + KAX * 0.12 + sd * j, top + dr * (0.1 + 0.4 * L) + KAX * (0.06 + 0.55 * L) + sd * j * 0.8, top + dr * (0.12 + 0.85 * L) + KAX * (0.02 + 0.55 * L) + sd * j * 0.3]
        H.add(curve(P, 20, 0.0), 0.075, 0.05, lambda p: _unit(p - top + KAX * 0.1), taper=0.85)
    # 이마로 흘러내린 잔머리 (눈썹 위에서 끝남), 귀 앞과 목덜미의 고운 잔머리
    _wisp(H, rng, [(0.1, 0.63, -0.1), _at(R(12), 0.53, 0.55), _at(R(24), 0.68, 0.45), _at(R(33), 0.7, 0.3)], n=4, spread=0.045, off=0.09)
    _wisp(H, rng, [(-0.02, 0.63, -0.1), _at(R(-4), 0.54, 0.56), _at(R(-9), 0.69, 0.46), _at(R(-19), 0.7, 0.325)], n=3, w=0.065, spread=0.035, off=0.095)
    for sx, L in ((1, ((55, 58, -0.2, 0.05), (70, 74, -0.36, 0.045))), (-1, ((58, 62, -0.32, 0.05), (74, 79, -0.24, 0.045)))):
        for i, (a0, a1, ye, off) in enumerate(L):
            P = [_at(R(sx * a0), 0.5, 0.52)] + [_at(R(sx * (a0 + (a1 - a0) * t + 4 * math.sin(5 * t + i))), 0.665 + off + 0.035 * math.sin(math.pi * t) + 0.05 * _ss(t, 0.75, 1), 0.36 + (ye - 0.36) * t) for t in np.linspace(0, 1, 7)]
            _wisp(H, rng, P, n=4, w=0.08, spread=0.05, off=off)
    for k, a in enumerate((150, 172, 196, 214)):
        P = [_at(R(a), 0.64, -0.2), _at(R(a + 2), 0.69, -0.32), _at(R(a + (6 if k % 2 else -5)), 0.73, -0.46 - 0.03 * (k % 2))]
        _wisp(H, rng, P, n=3, w=0.07, spread=0.04, off=0.02)


def knot_ring():
    """상투 밑동의 끈 자리: (중심, 두 방향)"""
    u, v = _frame(KAX)
    return KNOT + KAX * 0.075, u, v


@functools.lru_cache(None)
def beard(seed=1):
    """가는 콧수염(양 끝이 살짝 들림)과 턱 끝의 짧은 염소수염."""
    H = Hair(seed + 30)
    rng = H.rng
    for s in (-1, 1):
        for q in range(4):
            u = (q - 1.5) / 1.5
            P = []
            for t in np.linspace(0, 1, 16):
                x = s * (0.012 + 0.29 * t)
                y = -0.058 - 0.05 * math.sin(math.pi * min(1, t * 1.25) * 0.8) + 0.075 * _ss(t, 0.62, 1.0) + 0.013 * u * (1 - t) * _ss(t, -0.2, 0.3)
                P.append(np.array([x, y, -math.sqrt(0.645 ** 2 - x * x) - 0.014 * math.sin(math.pi * t) - 0.02 * _ss(t, 0.6, 1)]))
            H.add(P, 0.05, 0.055, _outward, taper=0.75)
    for q in range(11):                                           # 염소수염: 턱에서 모여 한 끝으로
        u = (q - 5) / 5
        for d in (0, 1):
            if d and q % 2:
                continue
            P = [np.array([0.105 * u, -0.415 - 0.02 * abs(u), -0.585 + 0.03 * abs(u)]), np.array([0.115 * u, -0.48, -0.655 - 0.03 * d + 0.03 * abs(u)]),
                 np.array([0.08 * u, -0.575, -0.72 - 0.035 * d]), np.array([0.022 * u + 0.012, -0.69 + 0.05 * abs(u), -0.79 - 0.015 * d])]
            H.add([p - [0, 50, 0] for p in curve([p + [0, 50, 0] for p in P], 20, 0.0)], 0.062, 0.055, lambda c: np.array([0, 0.1, -1.0]) / math.hypot(0.1, 1), taper=0.7)
    return H.mesh()


# ------------------------------------------------------------------ 솔이
BD = _unit((0.0, 0.42, 0.9))
TIE = on_surface(BD, OFF + 0.06)


def _breeze(H, rng):
    H.cap(OFF * 0.8, front_line=0.44, back_low=-0.36, side_low=-0.02)

    def line(a):
        d = abs(a)
        return 0.4 - 0.36 * _ss(d, R(40), R(70)) - 0.2 * _ss(d, R(66), R(95)) - 0.2 * _ss(d, R(105), R(165))
    _gather(H, rng, line, BD, ((92, 0.0, 0.02, 0.12), (80, 0.015, 0.05, 0.12), (66, 0.05, 0.08, 0.125), (44, 0.2, 0.09, 0.13)), loose=0.06)
    # 폭신한 앞머리: 정수리에서 솟아 +x 쪽으로 날림. 다발 끝이 가볍게 들림
    #        끝 방위, 끝 높이, 이마 높이, 뜨는 정도, 끝이 들리는 정도
    locks = [(-52, 0.2, 0.43, 0.0, 0.02), (-38, 0.28, 0.44, 0.008, 0.02), (-24, 0.31, 0.44, 0.014, 0.03), (-9, 0.3, 0.44, 0.02, 0.03), (6, 0.305, 0.44, 0.026, 0.04), (21, 0.3, 0.44, 0.03, 0.045), (36, 0.24, 0.44, 0.032, 0.05), (51, 0.13, 0.43, 0.034, 0.055), (64, 0.0, 0.42, 0.034, 0.06),
             (-34, 0.33, 0.5, 0.055, 0.03), (-15, 0.335, 0.5, 0.065, 0.04), (5, 0.34, 0.5, 0.072, 0.055), (25, 0.33, 0.5, 0.08, 0.07), (44, 0.24, 0.49, 0.084, 0.08), (62, 0.1, 0.47, 0.08, 0.085),
             (-12, 0.4, 0.57, 0.115, 0.05), (12, 0.4, 0.57, 0.125, 0.07), (36, 0.34, 0.56, 0.13, 0.09), (58, 0.22, 0.54, 0.12, 0.1)]
    for i, (az, ye, ym, off, up) in enumerate(locks):
        for q in range(7):
            u = (q - 3) / 3
            b0 = -16 + 9 * u + 0.3 * (az + 16)
            e = az + 2.6 * u + 1.2 * math.sin(1.7 * i)
            dip = 0.03 + 0.25 * up
            P = [(-0.05 + 0.0012 * az, 0.63 + 0.75 * off, -0.05 - 0.05 * u), _at(R(b0 - 3), 0.5 + off, 0.56 + 0.4 * off), _at(R(b0 + (e - b0) * 0.4), 0.655 + 1.1 * off, ym + 0.03),
                 _at(R(b0 + (e - b0) * 0.75 + 2 * u), 0.68 + 1.05 * off, ye + dip * 0.2 + 0.35 * (ym - ye)), _at(R(e), 0.675 + 0.95 * off + 0.7 * up, ye + 0.02 * abs(u) + rng.uniform(-0.004, 0.004))]
            H.add(curve(P, 34, OFF + 0.01 + 0.7 * off), rng.uniform(0.1, 0.122), 0.055, _outward, taper=0.88)
    # 옆머리: 귀 앞에서 바깥으로 폭신하게 날리는 다발
    for sx, L in ((1, ((62, 70, -0.1, 0.05, 0.1), (74, 86, -0.2, 0.06, 0.12), (90, 104, -0.24, 0.055, 0.1))), (-1, ((62, 58, -0.12, 0.04, 0.03), (76, 72, -0.22, 0.05, 0.04), (92, 88, -0.26, 0.05, 0.05)))):
        for i, (a0, a1, ye, off, fl) in enumerate(L):
            for q in range(6):
                u = (q - 2.5) / 2.5
                P = [(sx * 0.12, 0.63, 0.04 * u + 0.05 * i), _at(R(sx * a0 + 7 * u), 0.52 + off, 0.52)]
                for t in np.linspace(0.15, 1, 7):
                    P.append(_at(R(sx * (a0 + (a1 - a0) * t) + 7 * u * (1 - 0.55 * t)), 0.668 + off + 0.02 * math.sin(math.pi * t) + fl * _ss(t, 0.55, 1.0), 0.42 + (ye + 0.04 * abs(u) - 0.42) * t))
                H.add(curve(P, 34, OFF + 0.01 + 0.5 * off), rng.uniform(0.1, 0.12), 0.055, _outward, taper=0.87)
    for k, a in enumerate((128, 148, 168, 190, 212, 232)):       # 목덜미 잔머리
        P = [_at(R(a), 0.64, -0.12), _at(R(a + 2), 0.69, -0.26), _at(R(a + (7 if k % 2 else -3)), 0.745, -0.4 - 0.03 * (k % 2))]
        _wisp(H, rng, P, n=5, w=0.09, spread=0.075, off=0.02)


def _stub_axis(L, n=30):
    """L = 0 짧은 꽁지(12살), 1 조금 긴 꽁지(15살). 묶은 자리에서 위로 톡 솟았다가 바람 쪽으로 휘어 내려옴."""
    A = [(0, 0, 0), (0.01, 0.07, 0.12), (0.05, 0.08, 0.25), (0.11, -0.03, 0.36), (0.17, -0.2, 0.41)]
    B = [(0, 0, 0), (0.01, 0.07, 0.13), (0.04, 0.05, 0.28), (0.09, -0.17, 0.38), (0.14, -0.45, 0.38), (0.21, -0.72, 0.33)]
    P = [TIE + np.array(p) + [0, 50, 0] for p in (B if L else A)]
    return [q - [0, 50, 0] for q in curve(P, n + 10 * L)]


@functools.lru_cache(None)
def stub(L=0, seed=1):
    H = Hair(seed + 60)
    _bundle(H, H.rng, _stub_axis(L), ((9, 0.5), (24, 1.0)), rad=0.085 if L else 0.095, wave=0.016, tip=0.35, r0=0.06, width=(0.09, 0.112), clump=4)
    return H.mesh()


def stub_tie(L=0):
    ax = np.array(_stub_axis(L))
    i = 3
    t = _unit(ax[i + 1] - ax[i - 1])
    s = _unit(np.cross(t, [1.0, 0, 0]))
    return ax[i], s, np.cross(s, t)


_FN = dict(kk_sangtu=_sangtu, kk_breeze=_breeze)


@functools.lru_cache(None)
def _make(style, seed):
    H = Hair(seed)
    _FN[style](H, H.rng)
    return H.mesh()


def hair(style, seed=1):
    return _make(style, seed) if style in STYLES else LH.hair(style, seed)
