# -*- coding: utf-8 -*-
"""38편 헤어 (죽은 척만 하는 최강 헌터) 단잠·협회장. 앞편 스타일은 그대로 두고 새 스타일만 더함.
머리 좌표: 중심 0, 반지름 0.6, 앞 -z, 위 +y, +x = 화면 왼쪽(앞에서 볼 때). 앞머리 끝은 새 표정의 눈썹(y 0.27) 위.

- jj_dream (단잠): +x 쪽 가르마에서 -x 쪽으로 폭신하게 흐르는 채운 앞머리. 뒤는 목덜미에서 +x 쪽으로 낮게 묶음.
  안쪽 머리(진한 남보라)는 inner(), 어깨 앞으로 내린 꽁지는 몸통에 붙는 tail() / tail_in().
- jj_updo (협회장): 이마에서 둥글게 부풀려 빗어 올린 결 고운 올림머리 + 정수리 뒤의 큰 쪽.
"""
import functools
import math

import numpy as np

import tw_hair as TW
import wl_hair as LH
import wz_hair as W
from cl_hair import _ss, curve
from dr_hair import back_fall  # noqa: F401  (dr_cast 가 찾는 이름)
from ng_hair import Hair, on_surface, _outward

OFF = W.OFF
STYLES = ("jj_dream", "jj_updo")
R = math.radians


def _at(a, r, y):
    return (math.sin(a) * r, y, -math.cos(a) * r)


# ------------------------------------------------------------------ 단잠
TA = R(146)                                                       # 묶은 자리의 방위 (+x 쪽 뒤)
TIE = np.array(_at(TA, 0.78, -0.3))
PX = 0.2                                                          # 가르마 x


def _comb(H, rng, n, off, lo, hi, width, low=0.0):
    """가르마에서 뒤로 빗어 묶은 자리로 모이는 결. 방위 lo..hi (도, 0 = 앞, 90 = +x 옆, 270 = -x 옆)."""
    for k in range(n):
        a = R(lo + (hi - lo) * (k + rng.uniform(0.3, 0.7)) / n)
        d = TA - a
        t = abs(d) / R(150)
        sx = 1 if a < math.pi else -1
        z = 0.2 - 0.5 * _ss(math.cos(a), -0.4, 0.7)
        P = [(PX - 0.03 * (1 - sx), 0.64 + off, z), _at(a + 0.04 * d, 0.5 + off, 0.5), _at(a + 0.1 * d, 0.655 + off, 0.3 - low),
             _at(a + 0.36 * d, 0.69 + off, 0.06 - 0.12 * t - low), _at(a + 0.72 * d, 0.71 + off, -0.17 - 0.06 * t), _at(a + 0.94 * d, 0.73 + 0.5 * off, -0.28), tuple(TIE)]
        H.add(curve(P, 40, OFF + 0.006 + 0.6 * off), width * rng.uniform(0.92, 1.1), 0.055, _outward, taper=0.4)


def _lock(H, rng, a0, a1, y1, off, n=5, w=0.115, flip=0.05, wave=0.03, spread=9, root=None, seed=0.0):
    """옆머리 한 다발: 정수리에서 귀 앞으로 흘러 끝이 부드럽게 바깥으로 휨. 끝에서 모임."""
    for q in range(n):
        u = (q - (n - 1) / 2) / max(1, (n - 1) / 2)
        b0, b1 = R(a0 + spread * u), R(a1 + 0.45 * spread * u)
        r0 = root or (PX * 0.6, 0.64, -0.1)
        ye = y1 + 0.045 * abs(u) + rng.uniform(-0.01, 0.01)
        P = [(r0[0], r0[1] + 0.4 * off, r0[2] + 0.05 * u), _at(b0, 0.5 + off, 0.52)]
        for t in np.linspace(0.12, 1, 8):
            y = 0.42 + (ye - 0.42) * t
            P.append(_at(b0 + (b1 - b0) * t + wave * math.sin(5.5 * t + seed) * _ss(t, 0.2, 0.6), 0.665 + off + 0.03 * math.sin(math.pi * t) + flip * _ss(t, 0.72, 1.0), y))
        H.add(curve(P, 36, OFF + 0.008 + 0.5 * off), rng.uniform(0.92, 1.08) * w, 0.055, _outward, taper=0.86)


def _bangs(H, rng):
    """폭신한 앞머리: 가르마에서 솟아 이마를 넘어 -x 쪽으로 흐르는 굵은 다발. 다발 끝이 둥글게 모이고 살짝 들림."""
    #        끝 방위, 끝 높이, 이마를 지나는 높이, 뜨는 정도
    locks = [(12, 0.31, 0.44, 0.0), (0, 0.3, 0.44, 0.006), (-12, 0.295, 0.44, 0.012), (-24, 0.29, 0.44, 0.018), (-37, 0.24, 0.44, 0.024), (-50, 0.12, 0.43, 0.03), (-62, -0.02, 0.42, 0.034),
             (4, 0.325, 0.5, 0.045), (-12, 0.315, 0.5, 0.055), (-29, 0.29, 0.5, 0.062), (-45, 0.2, 0.49, 0.068), (-61, 0.03, 0.47, 0.07), (-76, -0.12, 0.45, 0.062),
             (-20, 0.35, 0.56, 0.1), (-39, 0.29, 0.56, 0.11), (-57, 0.15, 0.55, 0.112), (-75, 0.0, 0.52, 0.1)]
    for i, (az, ye, ym, off) in enumerate(locks):
        for q in range(7):
            u = (q - 3) / 3
            s = 1 - u                                            # u = 1: 다발의 -x 쪽 결
            b0 = 20 - 9 * u - 0.12 * (20 - az)
            e = az + 2.3 * u + 1.2 * math.sin(1.7 * i)
            P = [(PX - 0.02 * i / 16, 0.62 + 0.8 * off, -0.16 - 0.07 * u), _at(R(b0 + 4), 0.5 + off, 0.555 + 0.4 * off), _at(R(b0 + (e - b0) * 0.4), 0.655 + 1.15 * off, ym + 0.05 + 0.012 * u),
                 _at(R(b0 + (e - b0) * 0.74 - 3 * u), 0.678 + 1.1 * off, ym - 0.38 * (ym - ye)), _at(R(e), 0.672 + 0.9 * off + 0.012 * s, ye + 0.022 * abs(u) + rng.uniform(-0.004, 0.004))]
            H.add(curve(P, 34, OFF + 0.01 + 0.7 * off), rng.uniform(0.11, 0.13), 0.055, _outward, taper=0.88)
    for i, (az, ye, off) in enumerate(((22, 0.31, 0.0), (33, 0.28, 0.008), (45, 0.18, 0.016), (56, 0.04, 0.022), (28, 0.315, 0.045), (42, 0.23, 0.052), (57, 0.06, 0.055))):   # 가르마 +x 쪽의 짧은 앞머리
        for q in range(6):
            u = (q - 2.5) / 2.5
            P = [(PX + 0.02, 0.62 + 0.8 * off, -0.14 + 0.06 * u), _at(R(18 + 0.35 * (az - 18) + 5 * u), 0.52 + off, 0.55 + 0.4 * off), _at(R(az - 3 + 5 * u), 0.668 + off, 0.45),
                 _at(R(az + 3.2 * u + 2), 0.672 + off, ye + 0.028 * abs(u) + rng.uniform(-0.005, 0.005))]
            H.add(curve(P, 28, OFF + 0.01 + 0.7 * off), rng.uniform(0.105, 0.125), 0.055, _outward, taper=0.86)


def _dream(H, rng):
    H.cap(OFF * 0.8, front_line=0.42, back_low=-0.36, side_low=-0.06)
    for lay, (n, off) in enumerate(((52, 0.0), (44, 0.035), (36, 0.08))):
        _comb(H, rng, n, off, 58 + 6 * lay, 302 - 6 * lay, 0.155)
    for k, (yl, a0, a1) in enumerate(((0.02, 150, 285), (-0.14, 160, 275))):     # 목덜미 쪽 낮은 결
        for j in range(22):
            a = R(a0 + (a1 - a0) * (j + 0.5) / 22)
            P = [_at(a, 0.66, yl + 0.26), _at(a + 0.2 * (TA - a), 0.685, yl + 0.08), _at(a + 0.6 * (TA - a), 0.7, -0.2), tuple(TIE)]
            H.add(curve(P, 30, OFF + 0.012), rng.uniform(0.13, 0.15), 0.055, _outward, taper=0.4)
    TW._part_cover(H, rng, 26, part_x=PX)
    for k in range(5):                                            # 가르마 골을 메움
        x = PX + 0.024 * (k - 2)
        H.add(curve([(x, 0.6, -0.36), (x, 0.675, -0.2), (x - 0.03, 0.69, 0.05), (x - 0.08, 0.67, 0.27), (x - 0.1, 0.56, 0.5)], 26, OFF + 0.02), 0.11, 0.05, _outward, taper=0.6)
    _bangs(H, rng)
    for j in range(20):                                           # 뜬 앞머리 아래를 메우는 속결 (-x 이마와 관자놀이)
        a = -26 - 52 * j / 19
        ye = 0.3 - 0.42 * _ss(-a, 36, 74)
        P = [_at(R(a + 12), 0.45, 0.62), _at(R(a + 8), 0.6, 0.52), _at(R(a + 4), 0.655, 0.42), _at(R(a), 0.66, ye + rng.uniform(-0.005, 0.005))]
        H.add(curve(P, 22, OFF + 0.004), 0.12, 0.05, _outward, taper=0.8)
    for sx, L in ((1, ((60, 57, -0.16, 0.03), (72, 72, -0.25, 0.045), (86, 90, -0.3, 0.05))), (-1, ((68, 62, -0.2, 0.05), (80, 78, -0.29, 0.065), (94, 95, -0.32, 0.065)))):
        for i, (a0, a1, y1, off) in enumerate(L):
            _lock(H, rng, sx * a0, sx * a1, y1, off, seed=1.3 * i + sx, root=(PX, 0.63, 0.0) if sx > 0 else (PX - 0.1, 0.64, 0.0))


@functools.lru_cache(None)
def inner(seed=1):
    """안쪽 머리 (진한 남보라): 겉머리 아래로 살짝 길게 나와 옆과 목덜미에서 보임."""
    H = Hair(seed + 50)
    rng = H.rng
    for sx in (1, -1):
        for i, (a, y1) in enumerate(((66, -0.34), (77, -0.39), (89, -0.41), (102, -0.41), (115, -0.42))):
            for q in range(6):
                u = (q - 2.5) / 2.5
                b, e = sx * R(a + 9 * u), sx * R(a + 4 * u)
                ye = y1 + 0.04 * abs(u)
                P = [_at(b, 0.6, 0.08), _at(b, 0.625, -0.06), _at((b + e) / 2 + 0.02 * math.sin(i), 0.655, -0.2), _at(e, 0.665, ye)]
                H.add(curve(P, 22, OFF * 0.5), rng.uniform(0.105, 0.125), 0.05, _outward, taper=0.8)
    for j in range(26):                                           # 목덜미
        a = R(112 + 136 * (j + 0.5) / 26)
        P = [_at(a, 0.63, 0.05), _at(a, 0.645, -0.15), _at(a, 0.65, -0.3), _at(a + 0.03 * math.sin(2.0 * j), 0.645, -0.415 + rng.uniform(-0.01, 0.01))]
        H.add(curve(P, 20, OFF * 0.6), 0.13, 0.05, _outward, taper=0.75)
    return H.mesh()


# 몸통 좌표 (머리 좌표 + 1.5). 목덜미의 묶은 자리 -> 어깨 위 -> 가슴 앞
TAIL = [tuple(TIE + [0, 1.5, 0]), (0.63, 1.23, 0.46), (0.8, 1.27, 0.16), (0.86, 1.27, -0.2), (0.79, 1.17, -0.58), (0.68, 0.92, -0.9), (0.61, 0.62, -0.99), (0.59, 0.34, -0.97), (0.62, 0.1, -0.92)]


def _axis(n):
    return [q - [0, 50, 0] for q in curve([np.array(p) + [0, 50, 0] for p in TAIL], n)]


def _bundle(H, rng, axis, nrs, rad, wave, tip, r0, width=(0.09, 0.115), clump=4):
    """축을 따라 내려오는 다발. 단면 틀을 이어서 옮겨 가며 써서 굽은 어깨 위에서도 결이 끊기지 않음. 몇 가닥씩 끝이 모임."""
    ax = np.array(axis)
    n = len(ax)
    T = np.gradient(ax, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    B = [np.cross(T[0], [0, 1.0, 0])]
    for t in T[1:]:
        b = B[-1] - t * np.dot(B[-1], t)
        B.append(b)
    B = np.array([b / np.linalg.norm(b) for b in B])
    C = np.cross(B, T)
    for ring, (nr, k_) in enumerate(nrs):
        for k in range(nr):
            g = k // clump
            a0 = 2 * math.pi * k / nr + 0.3 * ring
            gc = 2 * math.pi * (g * clump + (clump - 1) / 2) / nr + 0.3 * ring
            m = int(n * (0.93 + 0.07 * math.sin(2.4 * g + ring)))
            pts = []
            for i in range(m):
                s = i / (n - 1)
                a = a0 + (gc - a0) * 0.75 * _ss(s, 0.7, 1.0) + 0.9 * s
                q = (r0 + rad * _ss(s, 0.02, 0.35)) * (1 - tip * _ss(s, 0.6, 1.0)) * k_ * (1 + 0.07 * math.sin(9 * s + 2.1 * g))
                w = wave * math.sin(s * 11 + 0.9 * g) * _ss(s, 0.2, 0.5)
                pts.append(ax[i] + B[i] * (math.cos(a) * q + w) + C[i] * math.sin(a) * q * 0.8)
            H.add(pts, rng.uniform(*width), 0.055, lambda c: (lambda q: q / max(1e-6, np.linalg.norm(q)))(c - ax[np.argmin(((ax - c) ** 2).sum(1))]), taper=0.86)


@functools.lru_cache(None)
def tail(seed=1):
    H = Hair(seed + 70)
    _bundle(H, H.rng, _axis(44), ((10, 0.55), (28, 1.0)), rad=0.105, wave=0.02, tip=0.55, r0=0.07)
    return H.mesh()


@functools.lru_cache(None)
def tail_in(seed=1):
    """꽁지 속의 남보라 결: 끝에서 조금 더 길게 나옴."""
    ax = _axis(44)
    ax = ax[24:] + [ax[-1] + np.array([0.012, -0.05, 0.02]) * k for k in range(1, 5)]
    H = Hair(seed + 90)
    _bundle(H, H.rng, ax, ((8, 0.4), (18, 0.86)), rad=0.07, wave=0.014, tip=0.6, r0=0.055, width=(0.08, 0.1))
    return H.mesh()


def tie_at(i=19, n=44):
    ax = _axis(n)
    t = ax[i + 1] - ax[i - 1]
    return ax[i], t / np.linalg.norm(t)


# ------------------------------------------------------------------ 협회장
BD = np.array([0.0, 0.88, 0.34])
BD = BD / np.linalg.norm(BD)
BUN_R = 0.35
BUN = on_surface(BD, OFF + 0.05) + BD * 0.2


def _updo(H, rng):
    H.cap(OFF * 0.8, front_line=0.47, back_low=-0.38, side_low=0.0)
    tie = on_surface(BD, OFF + 0.05)
    td = tie / np.linalg.norm(tie)

    def line(a):                                                 # 머리선
        d = abs(a)
        return 0.385 + 0.03 * _ss(d, 0.0, R(22)) - 0.38 * _ss(d, R(34), R(66)) - 0.14 * _ss(d, R(66), R(95)) - 0.28 * _ss(d, R(105), R(165))
    for lay, (n, dy, puff, w) in enumerate(((96, 0.0, 0.03, 0.12), (84, 0.012, 0.075, 0.12), (72, 0.03, 0.115, 0.125), (44, 0.22, 0.13, 0.135))):
        for k in range(n):                                       # 머리선에서 쪽까지 둥글게 부푼 결. 다섯 가닥씩 같은 물결
            a = 2 * math.pi * (k + 0.31 * lay + rng.uniform(-0.1, 0.1)) / n - math.pi
            y0 = line(a) + dy + 0.014 * math.cos(2 * math.pi * k / 6.0)
            d0 = np.array(_at(a, math.sqrt(max(0.05, 1 - (y0 / 0.75) ** 2)) * 0.62, y0))
            d0 = d0 / np.linalg.norm(d0)
            om = math.acos(max(-1, min(1, float(np.dot(d0, td)))))
            fr = 1 - _ss(abs(a), R(70), R(150))                  # 앞과 옆이 더 부풂
            g = 0.05 * math.sin(2 * math.pi * k / 5.0)
            sw = np.cross(d0, td)
            sw /= max(1e-6, np.linalg.norm(sw))
            P = []
            for s in np.linspace(0, 0.97, 30):
                q = (math.sin((1 - s) * om) * d0 + math.sin(s * om) * td) / math.sin(om)
                q = q + sw * (0.07 * math.sin(math.pi * s) * (1 if a > 0 else -1) + g * 0.35 * math.sin(math.pi * s))
                lift = (OFF + 0.008 * lay) * (0.35 + 0.65 * _ss(s, 0.0, 0.14)) + puff * (0.55 + 0.6 * fr) * math.sin(math.pi * min(1.0, s * 1.12)) ** 0.7 + 0.012 * math.sin(2 * math.pi * k / 5.0) * math.sin(math.pi * s)
                P.append(on_surface(q, lift))
            H.add(P, w * rng.uniform(0.92, 1.08), 0.055, _outward, taper=0.3)
    u = np.array([1.0, 0, 0])
    v = np.cross(BD, u)
    N = lambda p: (p - BUN) / max(1e-6, np.linalg.norm(p - BUN))
    for lay in range(2):                                         # 큰 쪽: 바닥에서 꼭대기로 비스듬히 감아 올라가는 가닥
        n = 30 - 4 * lay
        for k in range(n):
            P = []
            for s in np.linspace(0, 1, 44):
                lat = R(-52 + 134 * s)
                th = 2 * math.pi * k / n + 2.5 * s + 0.1 * math.sin(2 * math.pi * k / 5)
                r = BUN_R - 0.05 * (1 - lay) + 0.018 * math.sin(2 * math.pi * k / 5.0)
                P.append(BUN + r * (math.cos(lat) * (math.cos(th) * u + math.sin(th) * v) * 1.08 + math.sin(lat) * 0.86 * BD))
            H.add(P, 0.115 * rng.uniform(0.95, 1.08), 0.06, N, taper=0.72)
    for ph in (0.0, math.pi):                                    # 쪽 밑을 도는 꼰 테
        P = []
        for s in np.linspace(0, 1, 90):
            th = 2 * math.pi * s
            r = 0.355 + 0.045 * math.cos(11 * th + ph)
            P.append(BUN - BD * (0.2 - 0.045 * math.sin(11 * th + ph)) + r * (math.cos(th) * u + math.sin(th) * v))
        H.add(P, 0.1, 0.085, N, taper=0.0)
    for sx in (-1, 1):                                           # 귀 앞의 가늘고 부드러운 잔머리 한 다발
        _lock(H, rng, sx * 64, sx * 61, -0.12, 0.012, n=4, w=0.08, flip=0.0, wave=0.05, spread=5, root=(sx * 0.32, 0.52, -0.1), seed=0.6)


_FN = dict(jj_dream=_dream, jj_updo=_updo)


@functools.lru_cache(None)
def _make(style, seed):
    H = Hair(seed)
    _FN[style](H, H.rng)
    return H.mesh()


def hair(style, seed=1):
    return _make(style, seed) if style in STYLES else LH.hair(style, seed)
