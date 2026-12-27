# -*- coding: utf-8 -*-
"""새 38편 인물 둘째 묶음 헤어 (사기꾼 사부의 진짜 제자). jj_hair_b 까지의 스타일은 그대로 두고 새 스타일만 더함.
머리 좌표: 중심 0, 반지름 0.6, 앞 -z, 위 +y, +x = 화면 왼쪽(앞에서 볼 때). 앞머리 끝은 새 표정의 눈썹(y 0.27) 위.

- kk_mane (흑호 대왕): 이마에서 뒤로 넘겨 사방으로 부푼 굵은 갈기.  mane_fall(): 등 뒤로 흐르는 갈기 (몸통에 붙음)
- 이름 뒤에 +band 를 붙이면 머릿수건에 눌린 모양.
- kk_shag (산적 두목): 덥수룩한 층 머리 + 가슴까지 오는 덥수룩한 수염.  kk_shag0: 수염 뺀 것 (검사용)
"""
import functools
import math

import numpy as np

import fk_hair_b as FB
import jj_hair_b as JB
import sv_hair as SH
import wl_hair_b as WB
from cl_hair import _ss, curve
from dr_hair import back_fall  # noqa: F401  (dr_cast 가 찾는 이름)
from ng_hair import Hair, _outward

OFF = WB.OFF
STYLES = ("kk_mane", "kk_shag", "kk_shag0")


def _mane(H, rng):
    H.cap(OFF * 0.8, front_line=0.42, back_low=-0.4, side_low=-0.12)
    for layer in range(2):                                       # 이마에서 뒤로 넘긴 바탕 결
        for k in range(25):
            u = -1 + 2 * (k + 0.5 * layer) / 24
            x = 0.55 * u
            z0 = -math.sqrt(max(0.0, 0.36 - x * x)) * 0.98
            P = [(x, 0.43 - 0.03 * abs(u), z0), (1.05 * x, 0.66 - 0.05 * abs(u), z0 + 0.05), (1.08 * x, 0.74 - 0.12 * u * u, -0.1), (x, 0.64 - 0.1 * u * u, 0.36), (0.95 * x, 0.2, 0.66)]
            H.add(curve(P, 28, OFF + 0.015 + 0.014 * layer), rng.uniform(0.13, 0.155), 0.06, _outward, taper=0.5)
    at = lambda a, r, y: (math.sin(a) * r, y, -math.cos(a) * r)
    for row, (n, y0, r1, y1, y2, R) in enumerate(((15, 0.36, 0.78, 0.05, -0.42, 0.135), (13, 0.52, 0.86, 0.34, -0.1, 0.145), (10, 0.62, 0.8, 0.62, 0.24, 0.15))):
        for k in range(n):                                       # 옆과 뒤로 부풀어 끝이 뾰족하게 들리는 굵은 다발 세 층
            q = -1 + 2 * (k + 0.5) / n
            a = math.pi + q * math.radians(122 - 9 * row)
            j = rng.uniform(-0.03, 0.03)
            fw = _ss(abs(q), 0.55, 1.0)                           # 얼굴 옆 다발은 짧고 바깥으로
            P = [at(a, 0.3, 0.62), at(a, 0.56, y0 + 0.12), at(a, r1 - 0.05, (y0 + y1) / 2 + 0.06), at(a + 0.05 * math.sin(3 * k), r1 + 0.05 + j, y1 - 0.1), at(a + 0.1 * math.sin(3 * k + 1), r1 + 0.17 + 0.05 * fw + j, y2 + 0.1 * fw + j)]
            FB.lock(H, rng, P, R, 0.025, 1.2, ph=1.7 * k + row, turns=0.4, n=9, m=34)
    for k in range(7):                                           # 이마 위에서 들렸다 뒤로 눕는 앞 갈기
        u = -1 + 2 * k / 6
        x = 0.4 * u
        P = [(x, 0.44, -0.52 + 0.1 * u * u), (1.1 * x, 0.72 - 0.05 * u * u, -0.6 + 0.12 * u * u), (1.25 * x, 0.9 - 0.12 * u * u, -0.34), (1.35 * x, 0.86 - 0.12 * u * u, 0.02), (1.4 * x, 0.72 - 0.1 * u * u, 0.34)]
        FB.lock(H, rng, P, 0.125, 0.02, 1.0, ph=1.1 * k, turns=0.35, n=9, m=34)


def mane_fall(seed):
    """등 뒤 허리께까지 흐르는 굵은 갈기 (몸통 좌표. 뿌리는 머리 갈기 속)."""
    H = Hair(seed)
    for layer in range(2):
        n = 7 - layer
        for k in range(n):
            u = -1 + 2 * (k + 0.5) / n
            z = 1.0 + 0.1 * layer
            P = [(0.42 * u, 1.45, 0.5), (0.62 * u, 1.24, 0.78), (0.78 * u, 0.85, z), (0.84 * u, 0.3, z + 0.05), (0.8 * u + 0.05 * math.sin(2 * k), -0.35 + 0.3 * u * u + 0.22 * layer, z + 0.1)]
            FB.lock(H, H.rng, P, 0.165, 0.045, 1.6, ph=1.3 * k + 2 * layer, n=10, m=46)
    return H.mesh()


def _shag_beard(H, rng):
    WB._full_beard(H, rng)
    for k in range(11):                                          # 제멋대로 뻗친 다발
        u = -1 + 2 * (k + 0.5) / 11
        a = math.radians(66 * u)
        s, c, t = math.sin(a), -math.cos(a), 0.07 * math.sin(2.6 * k)
        P = [(s * 0.62, -0.3 + 0.2 * u * u, c * 0.62), (s * 0.76, -0.46 + 0.15 * u * u, c * 0.78), (s * 0.74 + t, -0.66 + 0.2 * u * u, c * 0.84), (s * 0.68 + 1.6 * t, -0.86 + 0.28 * u * u + 0.4 * abs(t), c * 0.86)]
        FB.lock(H, rng, P, 0.1, 0.015, 1.0, ph=k, turns=0.3, n=7, m=24)


def _under_band(g):
    """머릿수건 둘레의 머리카락을 수건 안쪽으로 눌러 뚫고 나오지 않게 함 (수건 아래로 갈수록 원래 부피)."""
    import pk_cast as PK
    rim = PK.CV.rim_line(*PK.BAND_RIM)
    V = []
    for v in g["verts"]:
        p = np.array(v, float)
        w = _ss(p[1] - rim(math.atan2(p[0], -p[2])), -0.3, -0.06)
        d = PK.pk_hair_sdf(p)
        if w > 0 and d > 0.03:
            n = _outward(p)
            p = p - n * w * (d - 0.03 - 0.05 * math.tanh((d - 0.03) / 0.12))
        V.append([round(float(c), 4) for c in p])
    return dict(g, verts=V)


@functools.lru_cache(maxsize=16)
def _banded(style, seed):
    return _under_band(hair(style, seed))


def hair(style, seed=1):
    if style.endswith("+band"):
        return _banded(style[:-5], seed)
    if style not in STYLES:
        return JB.hair(style, seed)
    with WB.lite():
        H = Hair(seed)
        if style == "kk_mane":
            _mane(H, H.rng)
        else:
            SH._wind(H, H.rng, "wl_shag")
            if style == "kk_shag":
                _shag_beard(H, H.rng)
        return H.mesh()
