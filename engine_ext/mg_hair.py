# -*- coding: utf-8 -*-
"""32편 헤어 (1분 뒤가 보이는 안경). 앞편 스타일은 그대로 두고 새 스타일만 더함.
머리 좌표: 중심 0, 반지름 0.6, 앞 -z, 위 +y. 앞머리 끝은 새 표정의 눈썹(y 0.27) 위.

- plum_sweep (유찬): 가르마에서 옆으로 볼륨 있게 넘어가는 짧은 층 머리, 둥근 뒤통수. 뒤에 _deep 을 붙이면 밝은 결만 따로.
- night_wave (윤슬): 반묶음한 긴 물결 머리. 머리에는 목 위까지만, 등 뒤 부분은 back_fall 로 몸통에 붙음 (고개를 돌려도 등을 파고들지 않음).
- pencil_bun (선생님): 느슨하게 틀어 올린 머리.
"""
import functools
import math

import numpy as np

import hp_hair as HP
import kw_hair as KH
import tw_hair as TW
import wz_hair as W
from cl_hair import _ss, curve
from ng_hair import Hair, on_surface, _outward

OFF = W.OFF
STYLES = ("plum_sweep", "night_wave", "pencil_bun")
rad = math.radians


class Strands(Hair):
    """가닥마다 면의 자리를 기억해 두 가지 색으로 나눌 수 있음."""
    def __init__(self, seed):
        super().__init__(seed)
        self.at = []

    def add(self, *a, **k):
        n = len(self.F)
        super().add(*a, **k)
        self.at.append((n, len(self.F)))

    def split(self, pick):
        """(나머지, 고른 가닥) 메시."""
        F = ([list(f) for f in self.F[:self.at[0][0]]], [])
        for i, (a, b) in enumerate(self.at):
            F[1 if pick(i) else 0].extend(self.F[a:b])
        out = []
        for fs in F:
            used = sorted({q for f in fs for q in f})
            m = {q: j for j, q in enumerate(used)}
            out.append(dict(verts=[self.V[q] for q in used], normals=[self.N[q] for q in used], uvs=[self.U[q] for q in used], faces=[[m[q] for q in f] for f in fs]))
        return out


def _at(a, y, r):
    """앞에서 a(라디안, + = 화면 왼쪽) 만큼 돌아간 점."""
    return (math.sin(a) * r, y, -math.cos(a) * r)


# ------------------------------------------------------------------ 유찬
PART = 0.24


def _plum(H, rng):
    H.cap(OFF * 0.8, front_line=0.4, back_low=-0.34, side_low=-0.04)

    def end(b):
        """방향 b(0 앞 ~ 180 뒤) 의 머리 끝 높이: 귀 위에서 짧고 목덜미에서 길어짐."""
        return 0.3 - 0.28 * _ss(b, rad(42), rad(72)) - 0.29 * _ss(b, rad(98), rad(160))

    for sx in (-1, 1):                                           # 두피가 비치지 않게 막는 고른 바탕
        for k in range(46):
            a = rad(40 + 140 * (k + 0.5) / 46)
            y1 = end(a) + 0.03 + rng.uniform(-0.015, 0.015)
            P = [(PART * (1 - _ss(a, 1.6, 2.8)) + sx * 0.05 * math.sin(a), 0.62, max(-0.4, min(0.3, -math.cos(a) * 0.42))), _at(sx * a, 0.645, 0.42), _at(sx * a, 0.45, 0.65), _at(sx * a, (0.42 + y1) / 2, 0.68), _at(sx * a, y1, 0.645)]
            H.add(curve(P, 28, OFF + 0.004), rng.uniform(0.12, 0.14), 0.05, _outward, taper=0.7)
    for tier in range(4):                                        # 층: 아래 다발부터 위로 겹쳐 둥근 뒤통수를 만듦
        n = 9 - (tier > 2)
        for sx in (-1, 1):
            for k in range(n):
                ac = 52 + 130 * (k + 0.5 * (tier % 2) + 0.15) / n
                ph = 2.3 * k + 1.7 * tier + sx
                for q in range(7):
                    u = (q - 3) / 3
                    a = rad(min(181, ac + 9 * u))
                    b = rad(min(182, ac + 7 + 2.6 * u + 3 * math.sin(ph)))
                    y1 = end(b) + 0.155 * tier + 0.03 * math.sin(ph) + 0.03 * abs(u) + rng.uniform(-0.01, 0.01)
                    o = 0.022 * tier
                    full = 0.07 * _ss(b, rad(75), rad(140))      # 뒤통수 볼륨
                    up = 0.055 * _ss(tier, 0, 3)
                    r1 = 0.68 + o + (0.15 + 0.28 * tier) * full + 0.02 * (tier > 0) + 0.012 * math.sin(3 * ph)
                    P = [(PART * (1 - _ss(a, 1.6, 2.8)) + sx * 0.03 * math.sin(a), 0.685 + 0.6 * o + up, max(-0.4, min(0.16, -math.cos(a) * 0.42))), _at(sx * a, 0.675 + 0.6 * o + up, 0.4), _at(sx * a, 0.5 + 0.03 * tier + 0.5 * up, 0.64 + o + 0.5 * full),
                         _at(sx * (a + b) / 2, y1 + (0.5 - y1) * 0.45, 0.7 + o + full), _at(sx * b, y1, r1)]
                    H.add(curve(P, 30, OFF + 0.008 + 0.008 * tier), rng.uniform(0.095, 0.12), 0.055, _outward, taper=0.82)
    TW._part_cover(H, rng, 30, part_x=PART)
    for k in range(26):                                          # 가마: 정수리가 꺼져 보이지 않게 위를 덮으며 뒤로 눕는 결
        u = (k + 0.5) / 26
        x0 = PART + 0.1 - 0.62 * u
        y = 0.775 + 0.02 * math.sin(5 * k) - 0.05 * abs(2 * u - 1) ** 2
        P = [(x0 * 0.9 + 0.04, y - 0.045, -0.2 + 0.05 * math.sin(3 * k)), (x0 * 0.95, y, -0.02), (x0, y - 0.005, 0.2), (x0 * 1.04, y - 0.07, 0.42), (x0 * 1.06, 0.5, 0.64), (x0 * 1.06, 0.3 + 0.04 * math.sin(4 * k), 0.71)]
        H.add(curve(P, 30, OFF + 0.03), rng.uniform(0.11, 0.135), 0.055, _outward, taper=0.8)
    for layer in range(4):                                       # 가르마에서 솟아 화면 오른쪽으로 크게 넘어가는 앞머리·윗머리
        n = 8
        for k in range(n):
            c = (k + 0.25 * layer + 0.1) / n                     # 0 = 가르마 바로 밑, 1 = 귀 위
            ph = 1.9 * k + 2.4 * layer
            for q in range(8):
                u = (q - 3.5) / 3.5
                a1 = rad(20 - 102 * c + 2.2 * u)
                a0 = rad(20 - 102 * c + 24 + 8.5 * u)
                y1 = 0.325 - 0.2 * _ss(c, 0.5, 1.0) + 0.035 * layer + 0.025 * math.sin(ph) + 0.045 * abs(u) + rng.uniform(-0.006, 0.006)
                lift = (0.065 + 0.026 * layer) * (1 - 0.35 * _ss(c, 0.55, 1.0))   # 뿌리에서 부풀어 오름
                z0 = -0.34 + 0.55 * c + 0.05 * u
                r = 0.69 + 0.022 * layer
                P = [(PART + 0.01, 0.62 + 0.5 * lift, z0), (PART - 0.13, 0.66 + lift, z0 - 0.07), _at(a0, 0.655 + 0.9 * lift, 0.47 + 0.02 * layer), _at((a0 + a1) / 2 + rad(4), 0.53 + 0.5 * lift, r - 0.01), _at(a1, y1, r + 0.012 * math.sin(ph))]
                H.add(curve(P, 32, OFF + 0.01 + 0.01 * layer), rng.uniform(0.09, 0.115), 0.055, _outward, taper=0.82)
    for layer in range(2):                                       # 가마에서 살짝 돌며 퍼지는 결 (모인 뿌리 끝을 덮음)
        for k in range(24):
            b = 2 * math.pi * (k + 0.5 * layer) / 24
            at = lambda d, r, y: (0.13 + math.sin(b + d) * r, y + 0.012 * layer, -0.02 - math.cos(b + d) * r)
            P = [at(-0.5, 0.012, 0.822), at(-0.2, 0.1, 0.826), at(0.1, 0.21, 0.812), at(0.3, 0.33, 0.775), at(0.42, 0.45 + 0.03 * math.sin(3 * k), 0.7)]
            H.add(curve(P, 24, OFF), rng.uniform(0.085, 0.1), 0.05, lambda q: np.array([0.3 * (q[0] - 0.13), 1.0, 0.3 * (q[2] + 0.02)]), taper=0.55)
    for layer in range(3):                                       # 가르마 반대쪽(화면 왼쪽): 짧게 옆으로 눕는 결
        for k in range(12):
            c = (k + 0.33 * layer + 0.2) / 12
            a1 = rad(24 + 42 * c)
            y1 = 0.35 - 0.24 * _ss(c, 0.35, 1.0) + 0.025 * layer + rng.uniform(-0.012, 0.012)
            P = [(PART + 0.02, 0.62, -0.36 + 0.4 * c), _at(a1 * 0.95, 0.665 + 0.012 * layer, 0.47), _at(a1, 0.52, 0.66 + 0.015 * layer), _at(a1 + rad(5), y1, 0.685 + 0.018 * layer)]
            H.add(curve(P, 26, OFF + 0.01 + 0.01 * layer), rng.uniform(0.1, 0.125), 0.052, _outward, taper=0.8)


# ------------------------------------------------------------------ 윤슬
HALF_TIE = np.array([0.0, 0.34, 0.745])


def _night(H, rng):
    H.cap(OFF * 0.8, front_line=0.34, back_low=-0.335, side_low=-0.18)
    for layer in range(3):                                       # 귀 뒤로 흐르는 옆머리와 뒷머리
        n = 32
        for k in range(n):
            for sx in (-1, 1):
                a = rad(50 + 131 * (k + 0.5 + 0.33 * layer) / n)
                bk = _ss(a, 2.62, 3.0)
                b = a + rad(34) * (1 - _ss(a, rad(60), rad(150)))  # 볼 앞을 비우고 뒤로 돌아감
                o = 0.028 * layer
                ph = 5.0 * a + layer
                wv = lambda y, m: m * math.sin(8 * y + ph)
                s = lambda q: sx * (a + (b - a) * q)
                P = [(sx * 0.05 * math.sin(a), 0.6, max(-0.42, min(0.3, -math.cos(a) * 0.42))), _at(s(0), 0.62 + 0.5 * o, 0.42), _at(s(0.1), 0.37, 0.64 + o), _at(s(0.5) + wv(0.05, 0.02), 0.06, 0.695 + o),
                     _at(s(0.9) + wv(-0.2, 0.03), -0.18, 0.715 + o + 0.08 * bk), _at(s(1) + wv(-0.4, 0.03), -0.29 + 0.07 * _ss(a, 1.2, 1.9) - 0.11 * bk + 0.02 * layer + rng.uniform(-0.025, 0.025), 0.7 + o + 0.15 * bk)]
                H.add(curve(P, 32, OFF + 0.006 + 0.01 * layer), rng.uniform(0.12, 0.15), 0.055, _outward, taper=0.45 + 0.4 * _ss(a, 1.8, 2.4))
    TW._part_cover(H, rng, 26, part_x=0.0)
    for k in range(5):                                           # 가르마 골을 메우는 결
        x = 0.022 * (k - 2)
        H.add(curve([(x, 0.6, -0.34), (x, 0.668, -0.2), (x, 0.675, 0.05), (x, 0.665, 0.27), (1.5 * x, 0.56, 0.5)], 26, OFF + 0.012), 0.1, 0.05, _outward, taper=0.6)
    for layer in range(3):                                       # 눈썹 위에서 둥글게 떨어지는 앞머리 (끝이 살짝 모인 다발)
        n = 11
        for k in range(n):
            c = -1 + 2 * (k + 0.33 * layer + 0.17) / n
            for q in range(6):
                u = (q - 2.5) / 2.5
                a0, a1 = rad(49 * c + 6.0 * u), rad(51 * c + 3.6 * u + 1.5 * math.sin(2.6 * k + layer))
                y1 = 0.325 - 0.1 * _ss(abs(c), 0.72, 1.0) + 0.02 * layer + 0.03 * abs(u) + 0.012 * math.sin(3.7 * k + layer) + rng.uniform(-0.006, 0.006)
                r = 0.665 + 0.018 * layer
                P = [(0.05 * c, 0.62, -0.1), _at(a0, 0.67 + 0.01 * layer, 0.42), _at(a0, 0.56, r - 0.045), _at((a0 + a1) / 2, 0.44, r + 0.01), _at(a1, y1, r - 0.005)]
                H.add(curve(P, 26, OFF + 0.01 + 0.01 * layer), rng.uniform(0.095, 0.115), 0.05, _outward, taper=0.72)
    for sx in (-1, 1):                                           # 반묶음: 관자놀이에서 뒤로 모아 묶은 두 다발
        for layer in range(2):
            for k in range(13):
                a = rad(50 + 40 * (k + 0.5 * layer) / 13)
                y0 = 0.6 - 0.26 * (k + 0.5 * layer) / 13
                e = HALF_TIE + np.array([sx * rng.uniform(0.0, 0.06), 0.07 - 0.14 * (k / 12), rng.uniform(-0.02, 0.02)])
                P = [_at(sx * (a - rad(26)), y0 - 0.13, 0.62), _at(sx * a, y0 - 0.02, 0.69 + 0.02 * layer), _at(sx * (a + rad(150)) / 2, (y0 + 0.36) / 2 - 0.02, 0.72 + 0.018 * layer), _at(sx * rad(150), 0.345 + 0.1 * (0.5 - k / 12), 0.745 + 0.018 * layer), tuple(e)]
                H.add(curve(P, 34, OFF + 0.026 + 0.01 * layer), rng.uniform(0.09, 0.11), 0.055, _outward, taper=0.35)
    for layer in range(2):                                       # 묶은 자리에서 다시 흘러내리는 다발
        for k in range(15):
            u = -1 + 2 * (k + 0.5) / 15
            P = [tuple(HALF_TIE + np.array([0.05 * u, 0.02, 0.0])), (0.17 * u, 0.2, 0.76 + 0.03 * layer), (0.26 * u, -0.04, 0.795 + 0.03 * layer - 0.03 * u * u), (0.3 * u + 0.02 * math.sin(3 * k), -0.4 + 0.08 * abs(u) + 0.03 * math.sin(2 * k), 0.87 + 0.03 * layer - 0.05 * u * u)]
            H.add(curve(P, 24, OFF + 0.06), rng.uniform(0.1, 0.12), 0.055, _outward, taper=0.6)


def back_fall(seed=1, y_end=-1.75):
    """등 가운데까지 늘어진 매끈한 물결. 몸통 좌표(= 머리 좌표 y + 1.5). 뿌리는 뒷머리 속에 묻힘."""
    H = Hair(seed + 77)
    rng = H.rng
    for layer in range(3):
        n = 28 - 2 * layer
        for k in range(n):
            u = -1 + 2 * (k + 0.5) / n
            ph = 0.9 * math.floor(k / 4) + 0.7 * layer            # 네 가닥씩 같은 물결
            z0 = 0.715 + 0.062 * layer
            ye = y_end + 0.1 * layer + 0.3 * abs(u) ** 2.2 + 0.05 * math.sin(2.1 * (k // 4) + layer) + rng.uniform(-0.03, 0.03)
            pts = []
            for i in range(40):
                s = i / 39
                y = -0.08 + (ye + 0.08) * s
                t = _ss(-y, 0.08, 0.6 - 0.2 * abs(u))
                th = u * rad(72)
                r = 0.6 + 0.05 * layer
                z = r * math.cos(th) * (1 - t) + z0 * t - 0.03 * u * u * t + 0.05 * _ss(-y, 0.9, 1.75)
                m = u + 0.12 * _ss(s, 0.72, 1.0) * math.sin(ph) * 0.6   # 끝이 다발로 모임
                x = r * math.sin(th) * (1 - t) + m * (0.68 + 0.02 * layer - 0.12 * _ss(-y, 1.0, 1.8)) * t
                a = 0.05 * _ss(-y, 0.3, 0.9)
                x += a * math.sin(4.6 * y + ph)
                z += 0.35 * a * (1 + math.cos(4.6 * y + ph))
                pts.append(np.array([x, y + 1.5, z]))
            H.add(pts, rng.uniform(0.13, 0.155), 0.06, lambda q, u=u: np.array([0.45 * u, 0.0, 1.0]), taper=0.84)
    return H.mesh()


# ------------------------------------------------------------------ 선생님
BUN_DIR = np.array([0.0, 0.78, 0.63]) / math.hypot(0.78, 0.63)


def bun_center():
    return on_surface(BUN_DIR, OFF + 0.03) + BUN_DIR * 0.17


def _pencil(H, rng):
    H.cap(OFF * 0.8, front_line=0.4, back_low=-0.36, side_low=-0.06)
    tie = on_surface(BUN_DIR, OFF + 0.05)
    for layer in range(3):                                       # 머리선에서 뒤 위로 느슨하게 빗어 올린 결
        n = 70
        for k in range(n):
            a = 2 * math.pi * (k + 0.33 * layer) / n - math.pi
            f = abs(a)
            y0 = 0.42 - 0.46 * _ss(f, 0.8, 1.35) - 0.27 * _ss(f, 1.7, 2.4) + 0.035 * layer + rng.uniform(-0.012, 0.012)
            puff = (0.03 * math.sin(3 * a + layer) + 0.03) * (0.25 + 0.75 * _ss(f, 0.7, 1.4))
            back = _ss(f, 1.5, 2.5)
            y2 = (0.62 if y0 > 0.2 else 0.5) * (1 - back) + 0.28 * back
            P = [_at(a, y0, 0.655), _at(a, y0 + (y2 - y0) * 0.5, 0.685 + 0.015 * layer + 0.5 * puff), _at(a + (0.25 * (1 if a > 0 else -1)) * (1 - back) * _ss(f, 0.2, 0.9), y2, 0.64 + puff if y2 < 0.55 else 0.52)]
            P += [tuple(on_surface(np.array([math.sin(a) * 0.34, 0.95 - 0.25 * back, -math.cos(a) * 0.3 + 0.28]), OFF + 0.03 + puff)), tuple(tie + np.array([math.sin(a), 0.3 * math.cos(a), -0.5 * math.cos(a)]) * 0.12)]
            H.add(curve(P, 36, OFF + 0.008 + 0.012 * layer), rng.uniform(0.1, 0.125), 0.055, _outward, taper=0.4)
    for layer in range(2):                                       # 옆으로 비껴 넘긴 앞머리 (눈썹 위)
        for sx, n, a0, a2 in ((1, 9, 14, 56), (-1, 15, -6, 58)):
            for k in range(n):
                u = (k + 0.5 * layer + 0.2) / n
                a1 = rad(a0 + (a2 - a0) * u)
                y1 = 0.4 - 0.05 * u - 0.24 * _ss(u, 0.62, 1.0) + rng.uniform(-0.01, 0.01)
                P = [(0.14, 0.62, -0.1 - 0.2 * (1 - u)), _at(sx * a1 * 0.7 + 0.08, 0.675 + 0.012 * layer, 0.42), _at(sx * a1 * 0.92, 0.585, 0.59), _at(sx * a1, y1 + 0.09, 0.662 + 0.014 * layer), _at(sx * (a1 + rad(7)), y1, 0.648 + 0.012 * layer)]
                H.add(curve(P, 28, OFF + 0.016 + 0.01 * layer), rng.uniform(0.1, 0.12), 0.05, _outward, taper=0.8)
    HP._wound_bun(H, rng, bun_center(), BUN_DIR, R=0.29)
    c = bun_center() + BUN_DIR * 0.2                             # 소용돌이 가운데 작은 구멍을 막음
    H.add([c + np.array([0.02 * i - 0.09, 0.0, 0.0]) for i in range(10)], 0.16, 0.07, lambda q: BUN_DIR, taper=0.3)


_FN = dict(plum_sweep=_plum, night_wave=_night, pencil_bun=_pencil)


@functools.lru_cache(None)
def _parts(style, seed):
    H = Strands(seed)
    _FN[style](H, H.rng)
    r = np.random.default_rng(seed)
    pick = r.random(len(H.at)) < {"plum_sweep": 0.2, "night_wave": 0.12, "pencil_bun": 0.0}[style]
    return H.split(lambda i: pick[i])


def hair(style, seed=1):
    base = style.replace("_deep", "")
    if base not in STYLES:
        return KH.hair(style, seed)
    return _parts(base, seed)[1 if style.endswith("_deep") else 0]
