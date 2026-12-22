# -*- coding: utf-8 -*-
"""25편 헤어 (하루 먼저 오는 신문). mu_hair 까지의 스타일은 그대로 두고 새 스타일만 더함.
머리 좌표: 중심 0, 반지름 0.6, 앞 -z, 위 +y. 어깨(몸통 윗면)는 y -0.5.

- windswept (은찬, 주인공): +x 쪽에서 분 바람에 -x 쪽으로 흩날린 머리. 도톰한 가닥 다발이 끝으로 갈수록 한 점으로 모여 살짝 들림.
- braid_fringe (소이): 채운 앞머리 + 머리 전체를 한쪽 목 옆으로 빗어 모음. 앞으로 내린 굵은 세 가닥 땋기는 braid_fall 로 몸통에 붙임
  (고개를 돌려도 땋은 머리가 가슴을 파고들지 않음).
- bald_side (시장): 정수리는 비우고 귀 둘레와 뒤통수에만 짧고 도톰한 머리.
- bowl_kid (꼬마): 둥근 바가지 머리. 끝을 안으로 살짝 말아 가지런히 자름.
"""
import math

import numpy as np

import cl_hair as CH
import mu_hair as MH
import tw_hair as TW
import wz_hair as W
from cl_hair import _ss, curve
from mu_hair import back_fall  # noqa: F401  (dr_cast 가 찾는 이름)
from ng_hair import Hair, _outward, grad, on_surface, simulate

OFF = W.OFF
STYLES = ("windswept", "braid_fringe", "bald_side", "bowl_kid")
BRAID = 1                                                       # 땋은 머리를 내리는 쪽 (+x = 앞에서 보면 화면 왼쪽)


def _unit(v):
    return v / max(1e-6, np.linalg.norm(v))


def _lock(H, rng, ctrl, r=0.1, n=7, width=(0.1, 0.13), flat=0.55, off=OFF + 0.01, tip=0.05, m=30):
    """가닥 다발: 조절점을 따라가는 축 둘레의 가닥 n 개가 끝으로 갈수록 한 점으로 모임."""
    ax = np.array(curve(ctrl, m, off))
    phase = rng.uniform(0, 6.28)
    ring = [(math.cos(2 * math.pi * k / n + phase), math.sin(2 * math.pi * k / n + phase)) for k in range(n)] + [(0.0, 0.5), (0.35, -0.2), (-0.35, -0.2)]
    for cx, cy in ring:
        ln = rng.uniform(0.95, 1.0)
        pts = []
        for i in range(m):
            s = i / (m - 1)
            q = s * ln * (m - 1)
            a = min(m - 2, int(q))
            c = ax[a] * (1 - q + a) + ax[a + 1] * (q - a)
            t = _unit(ax[a + 1] - ax[a])
            nn = _outward(c)
            nn = _unit(nn - t * np.dot(nn, t))
            b = np.cross(t, nn)
            k = r * (0.75 + 0.25 * _ss(s, 0, 0.3)) * (1 - (1 - tip) * _ss(s, 0.5, 1.0))
            pts.append(c + b * cx * k + nn * cy * k * flat)
        H.add(pts, rng.uniform(*width), 0.065, _outward, taper=0.68)


# ------------------------------------------------------------------ 은찬: 바람에 흩날린 머리
def _windswept(H, rng):
    px = 0.26
    H.cap(OFF * 0.8, front_line=0.38, back_low=-0.36, side_low=-0.04)
    CH._crop_sides(H, rng, 150, side=0.03, back=-0.27, length=0.95)
    W._short(H, rng, 130, 0.62, side_part=px, gravity=2.8, front_len=0.4, up=0.08)
    TW._part_cover(H, rng, 30, part_x=px)
    # 윗머리: 가르마에서 솟아 -x 쪽으로 흐르고 끝이 들림 (앞줄 -> 뒷줄, 두 겹)
    for layer in range(2):
        rows = 5
        for k in range(rows):
            v = (k + 0.5) / rows                                 # 0 앞, 1 뒤
            j, q = rng.uniform(-0.04, 0.04), rng.uniform(-0.05, 0.05)
            z = -0.44 + 0.84 * v
            w = math.sqrt(max(0.08, 0.40 - z * z))
            up = (0.16 - 0.06 * v) * (1.0 if layer else 0.65)
            out = (0.17 + 0.08 * math.sin(k * 2.4 + layer)) * (1.0 if layer else 0.75)
            ty = 0.2 + 0.2 * layer + 0.08 * math.sin(k * 1.7) + q
            P = [(px + 0.06, 0.58, z), (px - 0.12, 0.66 + up, z - 0.02), (-0.16, 0.67 + up * 1.15, z + 0.02 + j),
                 (-w * 0.82, 0.55 + up * 0.7, z + 0.05 + j), (-w - 0.1, ty + 0.1, z + 0.1 + j), (-w - 0.16 - out, ty + 0.07 + 0.05 * layer, z + 0.16 + j)]
            _lock(H, rng, P, r=0.165, n=11, width=(0.12, 0.15), tip=0.0)
    # 앞머리: 이마를 비스듬히 가로질러 -x 관자놀이 밖으로 날림. 눈은 가리지 않음
    for layer in range(3):
        n = 6
        for k in range(n):
            u = (k + 0.5) / n                                    # 0 = 가르마 쪽, 1 = 바깥
            j = rng.uniform(-0.02, 0.02)
            x1 = 0.17 - 0.58 * u
            y1 = 0.35 + 0.05 * layer - 0.03 * u + j
            P = [(px + 0.02, 0.6, -0.36 + 0.06 * layer), (px - 0.05 - 0.2 * u, 0.7 + 0.04 * layer, -0.53), (x1 + 0.1, 0.55 + 0.02 * layer, -0.68 + 0.08 * u),
                 (x1 - 0.1, y1 + 0.02, -0.69 + 0.17 * u), (x1 - 0.27, y1 - 0.04, -0.66 + 0.24 * u), (x1 - 0.42, y1 - 0.01 + 0.03 * layer, -0.6 + 0.26 * u)]
            _lock(H, rng, P, r=0.075, n=6, width=(0.09, 0.115), off=OFF + 0.012 + 0.01 * layer)
    for k in range(9):                                           # 가르마 반대쪽(+x) 짧은 앞·옆머리: 결이 바람 방향(뒤)으로 누움
        u = k / 8
        a = math.radians(30 + 52 * u)
        j = rng.uniform(-0.015, 0.015)
        s, c = math.sin(a), -math.cos(a)
        P = [(px + 0.02, 0.61, -0.36 + 0.4 * u), (s * 0.5, 0.64, c * 0.5), (s * 0.66, 0.44 + j, c * 0.66),
             (math.sin(a + 0.16) * 0.68, 0.26 - 0.1 * u + j, -math.cos(a + 0.16) * 0.68), (math.sin(a + 0.36) * 0.69, 0.13 - 0.16 * u + j, -math.cos(a + 0.36) * 0.69)]
        _lock(H, rng, P, r=0.075, n=6, width=(0.09, 0.115), off=OFF + 0.012)
    # -x 옆머리와 뒷머리: 바깥으로 살짝 뻗치는 다발
    for k in range(6):
        a = math.radians(64 + 17 * k)
        j = rng.uniform(-0.03, 0.03)
        f = lambda da, r, y: (-math.sin(a + da) * r, y, -math.cos(a + da) * r)
        P = [f(-0.1, 0.52, 0.55), f(-0.02, 0.66, 0.32), f(0.06, 0.69, 0.1 + j), f(0.16, 0.75, -0.08 + j), f(0.26, 0.87, -0.12 + j - 0.02 * k)]
        _lock(H, rng, P, r=0.09, n=7)
    for k in range(5):                                           # +x 옆머리: 뒤로 쓸리며 층지게 떨어짐
        a = math.radians(84 + 17 * k)
        j = rng.uniform(-0.03, 0.03)
        f = lambda da, r, y: (math.sin(a + da) * r, y, -math.cos(a + da) * r)
        P = [f(-0.2, 0.5, 0.58), f(-0.12, 0.68, 0.36), f(0.0, 0.725, 0.14 + j), f(0.16, 0.735, -0.05 + j), f(0.34, 0.75, -0.17 + j - 0.03 * k)]
        _lock(H, rng, P, r=0.09, n=7, off=OFF + 0.04)
    for row in range(3):                                         # 뒤통수: 가마에서 -x 아래로 비스듬히, 세 층 (끝마다 뾰족하게 갈라짐)
        for k in range(6):
            x = 0.52 - 1.0 * (k + 0.5 * (row % 2)) / 5.5
            j = rng.uniform(-0.035, 0.035)
            y1 = -0.34 + 0.2 * row + j
            zz = lambda x_: math.sqrt(max(0.05, 0.5 + 0.03 * row - x_ * x_))
            x2, x3 = x - 0.09, x - 0.2
            P = [(x * 0.5 + 0.08, 0.64, 0.16), (x * 0.85 + 0.04, 0.6, 0.46), (x, 0.36, zz(x)), (x2, y1 + 0.24, zz(x2) + 0.02), (x3, y1, zz(x3) + 0.05)]
            _lock(H, rng, P, r=0.1, n=7, off=OFF + 0.035 + 0.012 * row)


# ------------------------------------------------------------------ 소이: 앞머리 + 한쪽으로 빗어 모은 머리 (땋기는 braid_fall)
TIE = (BRAID * 0.58, -0.17, -0.12)


def _braid_head(H, rng):
    sx = BRAID
    H.cap(OFF * 0.8, front_line=0.28, back_low=-0.38, side_low=-0.16)
    tie = np.array(TIE)
    at = math.degrees(math.atan2(abs(tie[0]), -tie[2]))          # 묶는 자리의 방위 (0 = 앞, sx 쪽으로 +)
    for layer in range(3):                                       # 가르마에서 곧게 내려오다 목덜미를 감아 묶는 자리로 (반대쪽 옆 -> 뒤 -> sx 쪽)
        n = 84
        for k in range(n):
            a = 43 + (317 - 43) * (k + 0.33 * layer + 0.2) / n
            o = 0.024 * layer
            j = 0.05 * layer + 0.02 * math.sin(k * 2.1 + layer) + rng.uniform(-0.015, 0.015)
            low = lambda d: -0.235 - 0.07 * _ss(-math.cos(math.radians(d)), -0.5, 0.2) + j       # 고개를 젖혀도 어깨에 안 닿는 길이
            pt = lambda d, r, y: (sx * math.sin(math.radians(d)) * r, y, -math.cos(math.radians(d)) * r)
            P = [(-sx * 0.12 + sx * math.sin(math.radians(a)) * 0.05, 0.6, max(-0.4, min(0.32, -math.cos(math.radians(a)) * 0.42))), pt(a, 0.44, 0.63 + o * 0.5), pt(a, 0.66 + o, 0.36)]
            m = 7
            for i in range(1, m + 1):                            # 처음엔 곧게 떨어지고 아래로 갈수록 옆으로 감김
                t = i / m
                d = a + (at - a) * t ** 1.8
                y = 0.36 + (low(d) - 0.36) * (1 - (1 - min(1.0, t / 0.62)) ** 2)
                y += (tie[1] - y) * _ss(t, 0.8, 1.0)
                P.append(pt(d, 0.69 + o - (0.09 + o) * _ss(t, 0.8, 1.0), y))
            H.add(curve(P, 44, OFF + 0.006 + 0.01 * layer), rng.uniform(0.13, 0.165), 0.055, _outward, taper=0.3)
    for row in range(2):                                         # 뒤통수 다발: 정수리에서 묶는 쪽으로 비스듬히 휘어 내려오는 굵은 결 (뒤에서 봐도 머릿결이 보이게)
        n = 9
        for k in range(n):
            a = 92 + (276 - 92) * (k + 0.5 * row + 0.25) / n
            j = rng.uniform(-0.03, 0.03)
            pt = lambda d, r, y: (sx * math.sin(math.radians(d)) * r, y, -math.cos(math.radians(d)) * r)
            q = 0.16 + 0.14 * _ss(a, 100, 270)                   # 묶는 쪽에서 멀수록 더 많이 쓸림
            f = lambda s: a + (at - a) * q * s
            y1 = -0.27 + 0.16 * row + j
            P = [pt(a, 0.2, 0.66), pt(f(0.1), 0.5, 0.6), pt(f(0.3), 0.69, 0.36), pt(f(0.6), 0.73, 0.1 + 0.06 * row), pt(f(1.0), 0.72, y1)]
            _lock(H, rng, P, r=0.115, n=7, width=(0.1, 0.13), off=OFF + 0.03 + 0.014 * row, tip=0.12)
    TW._part_cover(H, rng, 28, part_x=-sx * 0.12)
    TW._front_fill(H, rng, n=32, cut=0.29, width=0.13, side=sx * 0.25, length=0.7, spread=0.96)
    for s2 in (-1, 1):                                           # 관자놀이 옆머리: 볼 옆으로 부드럽게 흘러내림
        for k in range(8):
            a = math.radians(37 + 5 * k)
            y1 = (-0.26 if k < 4 else -0.12) + 0.03 * k + rng.uniform(-0.03, 0.03)
            s, c = s2 * math.sin(a), -math.cos(a)
            P = [(s * 0.47, 0.62, c * 0.47), (s * 0.66, 0.37, c * 0.66), (s * 0.7, 0.05, c * 0.69), (s * 0.68, y1, c * 0.7)]
            H.add(curve(P, 26, OFF + 0.012 + 0.012 * (k % 2)), rng.uniform(0.11, 0.14), 0.05, _outward, taper=0.75)


def braid_path():
    """땋은 머리의 중심선 (몸통 좌표): 목 옆 -> 어깨 앞 -> 가슴 앞 (조끼 앞면 -0.66 보다 앞)."""
    s = BRAID
    return curve([(s * 0.55, 1.4, -0.12), (s * 0.68, 1.3, -0.4), (s * 0.67, 1.02, -0.72), (s * 0.67, 0.7, -0.9), (s * 0.66, 0.3, -0.9), (s * 0.64, -0.3, -0.87)], 90, -9)


def braid_fall(seed=1):
    """굵게 땋은 머리 + 끝의 술. 몸통 좌표. 세 가닥이 서로 앞뒤로 엇갈림 (가닥마다 결이 보이게 잔다발로)."""
    H = Hair(seed + 31)
    rng = H.rng
    ax = np.array(braid_path())
    n = len(ax)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(ax, axis=0), axis=1))])
    fr = []
    for i in range(n):
        t = _unit(ax[min(n - 1, i + 1)] - ax[max(0, i - 1)])
        b = _unit(np.array([1.0, 0, 0]) - t * t[0])
        fr.append((t, b, np.cross(b, t)))
    end = n - 14
    for k in range(3):
        core = []
        for i in range(end):
            w = 2 * math.pi * (L[i] / 0.62 + k / 3)
            g = 0.75 + 0.25 * _ss(i / n, 0, 0.25)
            g *= 1 - 0.3 * _ss(i / n, 0.5, 0.9)
            _, b, d = fr[i]
            core.append(ax[i] + b * 0.115 * g * math.sin(w) + d * 0.06 * g * math.sin(2 * w))
        core = np.array(core)
        for m in range(9):                                       # 가닥 하나 = 잔다발 8 + 가운데 1
            a = 2 * math.pi * m / 8
            rr = 0.0 if m == 8 else 1.0
            pts = []
            for i in range(end):
                g = 1 - 0.3 * _ss(i / n, 0.5, 0.9)
                t = _unit(core[min(end - 1, i + 1)] - core[max(0, i - 1)])
                b = _unit(fr[i][1] - t * np.dot(fr[i][1], t))
                d = np.cross(b, t)
                pts.append(core[i] + (b * math.cos(a) * 0.066 + d * math.sin(a) * 0.05) * rr * g)
            H.add(pts, 0.075 if rr else 0.12, 0.055, lambda c, cc=core: _unit(c - cc[np.argmin(((cc - c) ** 2).sum(1))] + np.array([0, 0, -0.03])), taper=0.15)
    c0, t = ax[end], fr[end][0]
    for k in range(16):                                          # 끝 술
        a = 2 * math.pi * k / 16
        rr = 0.055 if k % 2 else 0.035
        pts = [c0 + t * (-0.06 + 0.36 * s * (1 if k % 3 else 0.88)) + (fr[end][1] * math.cos(a) + fr[end][2] * math.sin(a)) * rr * (1 + 1.1 * math.sin(math.pi * min(1, s * 1.15)) * (1 - s * 0.45))
               for s in np.linspace(0, 1, 16)]
        H.add(pts, 0.085, 0.05, lambda c: _unit(c - (c0 + t * np.dot(c - c0, t)) + np.array([0, 0, -0.03])), taper=0.8)
    return H.mesh()


def braid_band():
    """머리끈 자리 (중심, 방향)."""
    ax = braid_path()
    i = len(ax) - 14
    return ax[i], _unit(ax[i + 1] - ax[i - 1])


# ------------------------------------------------------------------ 시장: 옆·뒤에만 남은 머리
def _bald_side(H, rng):
    for layer in range(4):                                       # 윗단에서 나와 뒤로 비스듬히 내려가는 긴 결 (층은 아랫단에서만 드러남)
        n = 64
        for k in range(n):
            deg = 64 + 232 * (k + 0.25 * layer) / (n - 0.25)      # 귀 앞 -> 뒤 -> 반대쪽 귀 앞
            az = math.radians(deg)
            e = abs(180 - deg)                                    # 0 뒤, 116 귀 앞
            j = rng.uniform(-0.02, 0.02)
            y0 = 0.13 + 0.06 * (1 - _ss(e, 40, 110)) + 0.02 * math.sin(k * 1.3) + j
            y1 = -0.3 + 0.17 * _ss(e, 62, 112) + 0.075 * layer + 0.03 * math.sin(k * 2.2 + layer) + j
            sg = (1 if az < math.pi else -1) * _ss(e, 0, 30)
            f = lambda da, r, y: (math.sin(az + sg * da) * r, y, -math.cos(az + sg * da) * r)
            o = 0.017 * layer
            P = [f(0, 0.56, y0 + 0.05), f(0.03, 0.645 + o, y0 - 0.01), f(0.09, 0.685 + o, y0 * 0.6 + y1 * 0.4), f(0.17, 0.69 + o, y0 * 0.25 + y1 * 0.75), f(0.24, 0.66 + o, y1)]
            H.add(curve(P, 22, -0.06), rng.uniform(0.11, 0.14), 0.06, _outward, taper=0.65)


# ------------------------------------------------------------------ 꼬마: 바가지 머리
def _bowl(H, rng):
    def cut(az):
        a = abs(az)
        return 0.27 - 0.2 * _ss(a, math.radians(42), math.radians(80)) - 0.17 * _ss(a, math.radians(100), math.radians(160))
    H.cap(OFF * 0.8, front_line=0.32, back_low=-0.1, side_low=0.12)
    for layer in range(3):
        n = 92
        for k in range(n):
            a = 2 * math.pi * (k + 0.33 * layer) / n
            j = rng.uniform(-0.014, 0.014)
            s, c = math.sin(a), -math.cos(a)
            o = 0.03 * layer
            yc = cut(math.atan2(s, -c)) + j + 0.012 * layer
            wh = (0.03, 0.12)                                    # 가마
            P = [(wh[0] + s * 0.05, 0.6, wh[1] + c * 0.05), (s * 0.36 + wh[0] * 0.5, 0.665 + o, c * 0.36 + wh[1] * 0.4), (s * (0.61 + o), 0.5 + o * 0.6, c * (0.61 + o)),
                 (s * (0.7 + o), (0.5 + yc) / 2 + 0.02, c * (0.7 + o)), (s * (0.685 + o), yc + 0.05, c * (0.685 + o)), (s * (0.645 + o), yc, c * (0.645 + o))]
            H.add(curve(P, 28, OFF + 0.006 + 0.01 * layer), rng.uniform(0.11, 0.135), 0.055, _outward, taper=0.35)
    TW._part_cover(H, rng, 20, part_x=0.03)


def hair(style, seed=1):
    if style not in STYLES:
        return MH.hair(style, seed)
    H = Hair(seed)
    {"windswept": _windswept, "braid_fringe": _braid_head, "bald_side": _bald_side, "bowl_kid": _bowl}[style](H, H.rng)
    return H.mesh()
