# -*- coding: utf-8 -*-
"""32편 헤어 (레벨이 거꾸로 내려가는 용사). kw_hair 까지의 스타일은 그대로 두고 새 스타일만 더함.
머리 좌표: 중심 0, 반지름 0.6, 앞 -z, 위 +y. 앞머리 끝은 새 표정의 눈썹(y 0.27) 위.

- lion_mane / lion_mane_old (가온): 뒤로 흐르는 어깨 길이 갈기 머리 + 옆으로 넘긴 앞머리. 뒤에 _deep 을 붙이면 짙은 결만 따로 (같은 머리를 가닥별로 나눈 것).
  side_braid(): 얼굴 화면 오른쪽 옆의 가는 땋은 한 가닥.
- mop (밤이): 더벅머리.  top_bun (할머니): 정수리에 튼 머리.  elder_beard (촌장): 두건 아래 짧은 머리 + 가슴까지 오는 수염. elder_beard0 은 수염 없음.
"""
import functools
import math

import numpy as np

import cl_hair as CH
import dr_hair as DH
import gp_hair as GH
import hp_hair as HP
import kw_hair as KH
import pk_hair as PH
import tw_hair as TW
import wz_hair as W
from cl_hair import _ss, curve
from dr_hair import back_fall  # noqa: F401  (dr_cast 가 찾는 이름)
from ng_hair import Hair, on_surface, _outward

OFF = W.OFF
STYLES = ("lion_mane", "lion_mane_old", "mop", "top_bun", "elder_beard", "elder_beard0")
PART = -0.2                                                     # 가르마 (화면 오른쪽)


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
        first = self.at[0][0]
        F = ([list(f) for f in self.F[:first]], [])
        for i, (a, b) in enumerate(self.at):
            F[1 if pick(i) else 0].extend(self.F[a:b])
        out = []
        for fs in F:
            used = sorted({q for f in fs for q in f})
            m = {q: j for j, q in enumerate(used)}
            out.append(dict(verts=[self.V[q] for q in used], normals=[self.N[q] for q in used], uvs=[self.U[q] for q in used], faces=[[m[q] for q in f] for f in fs]))
        return out


# ------------------------------------------------------------------ 가온
def _mane(H, rng, messy=0.0):
    H.cap(OFF * 0.8, front_line=0.4, back_low=-0.33, side_low=-0.12)
    rad = math.radians

    def lock(a, layer, tip, j, w, du=0.0):
        """옆머리일수록 뒤로 많이 돌아가며 흐르는 한 가닥. a: 뿌리 방향, tip: 다발 끝의 (방향, 높이, 반지름)."""
        sx = 1 if a > 0 else -1
        a = abs(a)
        o = 0.03 * layer
        ta, ty, tr = tip
        at = lambda q, y, r: (sx * math.sin(a + (ta - a) * q) * r, y, -math.cos(a + (ta - a) * q) * r)
        P = [(PART * (1 - _ss(a, 1.6, 2.8)) + sx * math.sin(a) * 0.05, 0.62, max(-0.4, min(0.3, -math.cos(a) * 0.42))), at(0.0, 0.655 + 0.6 * o, 0.44), at(0.08, 0.42 + o, 0.655 + o), at(0.3, 0.1 + j, 0.715 + o),
             at(0.62, -0.13 + 0.45 * (ty + 0.3) + j, 0.745 + o + 0.3 * (tr - 0.8)), at(0.9, ty + 0.06, tr - 0.03), at(1.0 + du, ty, tr)]
        H.add(curve(P, 38, OFF + 0.008 + 0.01 * layer), w, 0.055, _outward, taper=0.86)

    def tip_of(a, k, layer):
        b = a + rad(46) * (1 - _ss(a, rad(60), rad(178))) + rad(4)
        b = min(b, rad(180))
        low, mid = _ss(b, rad(154), rad(177)), _ss(b, rad(102), rad(124))
        return b, -0.28 + 0.08 * mid - 0.36 * low + 0.045 * layer + 0.05 * math.sin(2.7 * k + layer) + messy * rng.uniform(-0.05, 0.07), 0.9 - 0.04 * mid + 0.05 * low + 0.03 * math.sin(1.9 * k + 2 * layer) + messy * rng.uniform(-0.02, 0.07)

    for sx in (-1, 1):                                           # 빈틈을 막는 고른 바탕 결
        for k in range(44):
            a = rad(47 + 133 * (k + 0.5) / 44)
            b, ty, tr = tip_of(a, k // 3, 0)
            lock(sx * a, 0, (b, ty + 0.05, tr - 0.06), rng.uniform(-0.012, 0.012), rng.uniform(0.12, 0.145))
    for layer in range(1, 4):                                    # 끝이 모이는 굵은 다발들
        n = 11
        for sx in (-1, 1):
            for k in range(n):
                ac = 50 + 128 * (k + 0.33 * layer - 0.2) / n
                tip = tip_of(rad(ac), k, layer)
                for q in range(6):
                    u = (q - 2.5) / 2.5
                    a = min(rad(180), rad(ac + 7.5 * u))
                    t = (min(rad(181), tip[0] + rad(2.2 * u)), tip[1] + 0.05 * abs(u) + rng.uniform(-0.02, 0.02), tip[2] + rng.uniform(-0.012, 0.012))
                    lock(sx * a, layer - 0.4, t, rng.uniform(-0.01, 0.01), rng.uniform(0.09, 0.12))
    TW._part_cover(H, rng, 30, part_x=PART)
    for layer in range(3):                                       # 옆으로 크게 넘긴 앞머리
        for sx, n, a0, a2 in ((1, 23, -13, 52), (-1, 9, 19, 50)):
            for k in range(n):
                u = (k + 0.33 * layer + 0.15) / n
                a1 = rad(a0 + (a2 - a0) * u)
                y1 = (0.385 - 0.035 * u - 0.27 * _ss(u, 0.68, 1.0)) + rng.uniform(-0.014, 0.014) + 0.02 * math.sin(2.1 * (k // 3)) + messy * rng.uniform(-0.01, 0.06)
                r = 0.67 + 0.02 * layer
                x0 = PART + sx * 0.02
                back = rad(15) if sx > 0 else rad(6)              # 끝으로 갈수록 옆으로 눕는 정도
                at = lambda q, y, r_, d: (x0 * (1 - q) + sx * math.sin(a1 - d) * r_ * q, y, -math.cos(a1 - d) * r_)
                P = [(x0, 0.62, -0.08 - 0.22 * (1 - u)), at(0.4, 0.68 + 0.012 * layer, 0.44, back * 1.3), at(0.72, 0.645, 0.6, back * 1.2), at(0.92, 0.53, r + 0.01, back * 0.8), at(1.0, y1, r + 0.005, 0.0)]
                H.add(curve(P, 30, OFF + 0.01 + 0.012 * layer), rng.uniform(0.095, 0.125), 0.052, _outward, taper=0.78)
    for i, (a, y1, r1) in enumerate(((180, 0.2, 0.93), (150, 0.27, 0.92), (-152, 0.25, 0.93), (122, 0.3, 0.9), (-124, 0.31, 0.9), (166, 0.0, 0.94), (-167, 0.02, 0.94), (136, 0.06, 0.92), (-138, 0.05, 0.92), (104, 0.1, 0.89), (-106, 0.12, 0.89))):
        r1 += messy * (0.07 if i % 2 else 0.03)                  # 바람에 살짝 들려 뒤로 뻗은 겉 다발
        y1 += messy * (0.04 if i % 3 == 0 else -0.02)
        for q in range(7):
            u = (q - 3) / 3
            at = lambda y, r, w: (math.sin(rad(a + w * u)) * r, y, -math.cos(rad(a + w * u)) * r)
            P = [at(0.62, 0.16, 20), at(0.665, 0.42, 17), at(0.5 + 0.35 * (y1 - 0.1), 0.7, 14), at(y1 + 0.16, r1 - 0.13, 9), at(y1 + 0.02 * abs(u), r1, 2)]
            H.add(curve(P, 32, OFF + 0.045), rng.uniform(0.095, 0.12), 0.06, _outward, taper=0.88)


@functools.lru_cache(None)
def _mane_parts(style, seed):
    H = Strands(seed)
    _mane(H, H.rng, 1.0 if style.endswith("old") else 0.0)
    r = np.random.default_rng(seed)
    deep = r.random(len(H.at)) < 0.2
    return H.split(lambda i: deep[i])


SIDE_BRAID = [(-0.60, 0.3, -0.44), (-0.655, 0.12, -0.45), (-0.665, -0.1, -0.455), (-0.655, -0.3, -0.46), (-0.645, -0.43, -0.47)]


def side_braid(seed=3207):
    H = Hair(seed)
    ax = PH.braid(H, H.rng, SIDE_BRAID, R=0.036, r=0.056, turns=2.6, n=46)
    return dict(H.mesh(), end=[float(v) for v in ax[-1]])


# ------------------------------------------------------------------ 밤이
def _mop(H, rng):
    H.cap(OFF * 0.8, front_line=0.32, back_low=-0.36, side_low=-0.06)
    for layer in range(3):
        for k in range(22):                                      # 끝이 모이는 짧은 다발로 덮은 더벅머리
            ac = 2 * math.pi * (k + 0.33 * layer) / 22
            for q in range(6):
                u = (q - 2.5) / 2.5
                a, b = ac + 0.17 * u, ac + 0.045 * u + 0.09 * math.sin(3.1 * k + layer)
                f = abs((ac + math.pi) % (2 * math.pi) - math.pi)
                y1 = 0.335 - 0.29 * _ss(f, 0.62, 1.1) - 0.2 * _ss(f, 1.7, 2.7) + 0.05 * layer + 0.025 * math.sin(5 * k) + 0.02 * abs(u) + rng.uniform(-0.01, 0.01)
                o = 0.025 * layer
                r1 = 0.7 + o + 0.02 * math.sin(4 * k + layer)
                P = [(math.sin(a) * 0.05, 0.62, 0.06 - math.cos(a) * 0.05), (math.sin(a) * 0.42, 0.63 + 0.3 * o, -math.cos(a) * 0.42), (math.sin(a) * (0.6 + o), 0.56, -math.cos(a) * (0.6 + o)),
                     (math.sin((a + b) / 2) * (0.68 + o), y1 + (0.56 - y1) * 0.5, -math.cos((a + b) / 2) * (0.68 + o)), (math.sin(b) * r1, y1, -math.cos(b) * r1)]
                H.add(curve(P, 28, OFF + 0.006 + 0.01 * layer), rng.uniform(0.1, 0.125), 0.055, _outward, taper=0.8)


# ------------------------------------------------------------------ 할머니
BUN_DIR = np.array([0.0, 1.0, 0.16]) / math.hypot(1.0, 0.16)


def bun_center():
    return on_surface(BUN_DIR, OFF + 0.03) + BUN_DIR * 0.16


def _top_bun(H, rng):
    H.cap(OFF * 0.8, front_line=0.42, back_low=-0.34, side_low=-0.04)
    tie = on_surface(BUN_DIR, OFF + 0.05)
    for layer in range(3):                                       # 머리선에서 정수리까지 끊기지 않고 빗어 올린 결
        n = 74
        for k in range(n):
            a = 2 * math.pi * (k + 0.33 * layer) / n - math.pi
            f = abs(a)
            y0 = 0.43 - 0.5 * _ss(f, 0.75, 1.35) - 0.22 * _ss(f, 1.7, 2.4) + 0.04 * layer + rng.uniform(-0.012, 0.012)
            at = lambda y, r: (math.sin(a) * r, y, -math.cos(a) * r)
            P = [at(y0, 0.655), at(y0 + (0.5 - y0) * 0.5, 0.668 + 0.012 * layer), at(max(0.52, y0 + 0.08), 0.615), at(0.645, 0.42), tuple(tie + np.array([math.sin(a), 0, -math.cos(a)]) * 0.1)]
            H.add(curve(P, 34, OFF + 0.008 + 0.012 * layer), rng.uniform(0.09, 0.115), 0.052, _outward, taper=0.4)
    HP._wound_bun(H, rng, bun_center(), BUN_DIR, R=0.27)


# ------------------------------------------------------------------ 촌장
def _elder(H, rng, beard=True):
    H.cap(OFF * 0.8, front_line=0.4, back_low=-0.36, side_low=-0.1)
    CH._crop_sides(H, rng, 150, side=-0.14, back=-0.37, length=1.05)
    if not beard:
        return
    DH._beard(H, rng)
    for row in range(4):                                         # 턱선에서 가슴으로 모이는 긴 수염
        n = 25 - 2 * row
        for k in range(n):
            u = -1 + 2 * (k + 0.5) / n
            a = math.radians(66 * u)
            s, c, au = math.sin(a), math.cos(a), abs(u)
            z = -0.045 * row
            e = -1.12 + 0.3 * au ** 1.6 + 0.07 * row + rng.uniform(-0.04, 0.04)
            y0 = -0.43 + 0.2 * _ss(au, 0.45, 1.0)
            P = [(s * 0.6, y0, -c * 0.6), (s * 0.63, y0 - 0.14, -c * 0.62 - 0.05 + z), (s * 0.52, -0.7, -0.67 - 0.04 * c + z), (s * 0.34, -0.9, -0.72 + z), (s * 0.1 + 0.02 * math.sin(3 * k), e, -0.7 + z)]
            H.add(curve(P, 28, 0.02 + 0.012 * row), rng.uniform(0.125, 0.155), 0.06, lambda q, s=s: np.array([0.7 * s, -0.1, -1.0]), taper=0.84)
    for sg in (-1, 1):                                          # 입 위에서 옆으로 내려오는 콧수염
        for k in range(8):
            y0 = -0.125 - 0.006 * k
            P = [(sg * (0.03 + 0.012 * k), y0, -0.66), (sg * 0.2, y0 - 0.02 - 0.004 * k, -0.66), (sg * 0.36, y0 - 0.12 - 0.012 * k, -0.6), (sg * (0.43 - 0.008 * k), y0 - 0.33 - 0.015 * k, -0.6)]
            H.add(curve(P, 18, lambda q: 0.045 + 0.025 * math.sin(math.pi * q)), 0.075, 0.055, _outward, taper=0.85)


_FN = dict(mop=_mop, top_bun=_top_bun, elder_beard=_elder)


@functools.lru_cache(None)
def _hair(style, seed):
    base = style.replace("_deep", "")
    if base.startswith("lion_mane"):
        return _mane_parts(base, seed)[1 if style.endswith("_deep") else 0]
    H = Hair(seed)
    if style == "elder_beard0":
        _elder(H, H.rng, False)
    else:
        _FN[style](H, H.rng)
    return H.mesh()


def hair(style, seed=1):
    if style.replace("_deep", "") not in STYLES:
        return KH.hair(style, seed)
    return _hair(style, seed)
