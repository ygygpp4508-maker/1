# -*- coding: utf-8 -*-
"""37편 헤어 (측정기가 고장 난 줄 알았다) 영·루카. 앞편 스타일은 그대로 두고 새 스타일만 더함.
머리 좌표: 중심 0, 반지름 0.6, 앞 -z, 위 +y, +x = 화면 왼쪽(앞에서 볼 때). 앞머리 끝은 새 표정의 눈썹(y 0.27) 위.
굵은 다발(_lock) 하나 = 볼록하게 나란히 놓인 결 여러 줄이 끝에서 부드럽게 뾰족해지는 덩어리.
결 그림의 v 를 명암으로 씀: 0 = 다발 사이 그늘, 1 = 다발 가운데 밝은 곳 (색은 zr_cast.dye).

- zr_layer (영): 앞머리부터 옆머리까지 굵은 다발이 겹겹이 흐르는 폭신한 층 머리. 정수리에 짧게 삐친 한 가닥.
- zr_slick (루카): 이마에서 뒤로 넘어가는 굵은 다발들과 이마로 흘러내린 두 가닥.
"""
import functools
import math

import numpy as np

import fk_hair as FH
import wz_hair as W
from cl_hair import _ss, curve
from ng_hair import Hair, _outward

OFF = W.OFF
STYLES = ("zr_layer", "zr_slick")
rad = math.radians
_at = FH._at


def _lock(H, rng, pts, w, bulge=0.045, tone=0.6, m=7, off=OFF, n=34, root=0.6, tip=0.45, nf=None, con=0.32):
    """굵은 다발. pts: 가운데 선의 조절점, w: 가장 넓은 곳의 너비, bulge: 가운데가 솟는 높이, tone: 밝기, root: 뿌리 너비 비율."""
    nf = nf or _outward
    C = np.array(curve(pts, n, off))
    T = np.gradient(C, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    N = np.array([nf(c) for c in C])
    for _ in range(4):                                           # 법선을 부드럽게 (다발이 꺾여 보이지 않게)
        N[1:-1] = (N[:-2] + 2 * N[1:-1] + N[2:]) / 4
    N -= T * (N * T).sum(1)[:, None]
    N /= np.linalg.norm(N, axis=1)[:, None]
    B = np.cross(T, N)
    s = np.linspace(0, 1, n)
    prof = np.array([(root + (1 - root) * _ss(t, 0.0, 0.35)) * (1 - _ss(t, tip, 1.02) ** 1.25) for t in s])
    for k in sorted(range(m), key=lambda k: -abs(k - (m - 1) / 2)):
        u = -1 + 2 * k / (m - 1)
        e = 1 - 0.07 * u * u - rng.uniform(0, 0.03)
        P = C + B * (u * w / 2 * prof)[:, None] + N * (bulge * (1 - u * u) * (0.35 + 0.65 * prof))[:, None]
        q = np.linspace(0, e, n)
        P = np.stack([np.interp(q, s, P[:, i]) for i in range(3)], 1)
        o = len(H.U)
        H.add(list(P), 2.5 * w / m, 0.05, nf, taper=0.86)
        v = tone + con * (1 - abs(u) ** 1.5) - 0.75 * con
        for i in range(o, len(H.U)):
            t = min(1.0, (i - o) / 8 / n)
            H.U[i][1] = min(0.98, max(0.02, v + 0.1 * _ss(t, 0.5, 1.0) - 0.14 * (1 - _ss(t, 0.0, 0.3))))


def _tone(H, o, v):
    for i in range(o, len(H.U)):
        H.U[i][1] = v


def _mound(H, c, r, v=0.2, nu=44, nv=16):
    """겉결 아래를 채우는 둥근 속머리 (띄운 결 사이로 뒤가 비치지 않게)."""
    c, r, o = np.array(c, float), np.array(r, float), len(H.V)
    for j in range(nv + 1):
        for i in range(nu):
            t, a = 0.5 * math.pi * j / nv, 2 * math.pi * i / nu
            d = np.array([math.sin(t) * math.cos(a), math.cos(t), math.sin(t) * math.sin(a)])
            q = d / r
            H.V.append([float(x) for x in c + d * r])
            H.N.append([float(x) for x in q / np.linalg.norm(q)])
            H.U.append([0.2 + 0.3 * abs(d[0]), v])
    for j in range(nv):
        for i in range(nu):
            a, b, e, f = o + j * nu + i, o + j * nu + (i + 1) % nu, o + (j + 1) * nu + (i + 1) % nu, o + (j + 1) * nu + i
            H.F += [[a, b, e], [a, e, f]]


# ------------------------------------------------------------------ 영
CROWN = np.array([0.05, 0.66, 0.06])                              # 다발이 갈라져 나오는 정수리


def _fall(a, tip, r, sweep=0.0, puff=0.05, flick=0.03):
    """정수리에서 방위 a(도) 로 흘러 높이 tip 에서 끝나는 가운데 선. puff: 볼록한 정도, flick: 끝이 들리는 정도."""
    A, B = rad(a), rad(a + sweep)
    u = np.array([math.sin(A), 0, -math.cos(A)])
    P = [CROWN + u * 0.05, CROWN * [0.6, 1, 0.6] + u * 0.3 + [0, 0.045 + (r - 0.66) * 0.6, 0], _at(A, 0.585 + 0.4 * (r - 0.66), r - 0.09), _at(A + 0.25 * (B - A), 0.43, r + 0.02)]
    if tip > 0.2:
        return P[:3] + [_at(A + 0.4 * (B - A), 0.475, r + puff * 0.55), _at(B, tip, r + 0.004)]
    for t in (0.33, 0.66, 1.0):
        P.append(_at(A + (0.25 + 0.75 * t) * (B - A), 0.43 + (tip - 0.43) * t, r + puff * math.sin(math.pi * (0.25 + 0.7 * t)) + flick * _ss(t, 0.7, 1.0)))
    return P


def _layer(H, rng):
    H.cap(OFF * 0.8, front_line=0.4, back_low=-0.42, side_low=-0.2)
    _tone(H, 0, 0.12)
    _mound(H, (0, 0.44, 0.0), (0.655, 0.255, 0.64), 0.2)
    J = lambda k, s: math.sin(2.4 * k + s)
    for sx in (-1, 1):                                           # 속: 턱선까지 내려오는 다발
        for k in range(8):
            a = 60 + 17 * k
            _lock(H, rng, _fall(sx * a, -0.43 + 0.05 * J(k, sx), 0.665, sx * (3 + 5 * J(k, 1.0)), 0.045, 0.02), 0.31, 0.035, 0.34 + 0.06 * J(k, 2.0), tip=0.6)
    for sx in (-1, 1):                                           # 가운데: 뺨 높이에서 끝나는 다발
        for k in range(7):
            a = 63 + 18.5 * k + (3 if sx > 0 else 0)
            _lock(H, rng, _fall(sx * a, -0.2 + 0.07 * J(k, 0.7 * sx), 0.70, sx * (5 + 6 * J(k, 0.3)), 0.06, 0.05 + 0.02 * J(k, 0)), 0.29, 0.05, 0.52 + 0.07 * J(k, 1.1), tip=0.52)
    for sx in (-1, 1):                                           # 겉: 귀 위에서 끝나는 짧은 다발
        for k in range(5):
            a = 72 + 25 * k + (6 if sx > 0 else 0)
            _lock(H, rng, _fall(sx * a, 0.07 + 0.06 * J(k, 1.9 * sx), 0.725, sx * (7 + 6 * J(k, 0.9)), 0.05, 0.05), 0.28, 0.055, 0.68 + 0.07 * J(k, 0.4), tip=0.5)
    _lock(H, rng, _fall(180, 0.02, 0.725, 4, 0.05, 0.04), 0.3, 0.055, 0.7, tip=0.5)
    # 앞머리: 아래층 여섯, 위층 다섯. 한쪽으로 가볍게 쏠린 부드러운 뾰족 다발
    for a, tip, sw in ((-46, 0.17, -10), (-29, 0.31, -8), (-11, 0.325, -7), (7, 0.31, 6), (25, 0.315, 8), (44, 0.18, 9)):
        _lock(H, rng, _fall(a, tip, 0.655, sw, 0.05), 0.28, 0.035, 0.44 + 0.05 * math.sin(a), tip=0.34)
    for a, tip, sw in ((-55, -0.2, -5), (54, -0.16, 6)):            # 앞머리와 옆머리를 잇는 다발 (얼굴 옆을 감쌈)
        _lock(H, rng, _fall(a, tip, 0.675, sw, 0.045, 0.03), 0.24, 0.045, 0.6, tip=0.4)
    for a, tip, sw in ((-38, 0.31, -12), (-20, 0.365, -11), (-1, 0.335, -9), (17, 0.375, 9), (36, 0.32, 12)):
        _lock(H, rng, _fall(a, tip, 0.675, sw, 0.045), 0.25, 0.05, 0.68 + 0.06 * math.sin(3 * a), tip=0.3)
    # 정수리에 가볍게 삐친 한 가닥
    c = CROWN
    _lock(H, rng, [c + [0, 0.0, 0], c + [0.01, 0.1, -0.02], c + [0.06, 0.185, -0.05], c + [0.15, 0.215, -0.08], c + [0.215, 0.18, -0.1]], 0.06, 0.012, 0.75, m=3, off=0.0, n=22, root=1.0, tip=0.3,
          nf=lambda p: np.array([0.0, 0.35, -0.937]))


# ------------------------------------------------------------------ 루카
def _slick(H, rng):
    H.cap(OFF * 0.8, front_line=0.42, back_low=-0.32, side_low=0.02)
    _tone(H, 0, 0.1)
    _mound(H, (0, 0.46, -0.02), (0.62, 0.3, 0.61), 0.12)
    for k in range(9):                                           # 속: 다발 사이 골을 메우는 낮은 결
        c = -1 + 2 * (k + 0.5) / 9
        a, x = rad(56 * c), 0.55 * c
        q = math.sqrt(1 - 0.7 * c * c)
        _lock(H, rng, [_at(a, 0.42 - 0.07 * _ss(abs(c), 0.6, 1), 0.625), _at(a, 0.55, 0.655), (x, 0.655 + 0.07 * q, -0.32 * math.cos(a) - 0.05), (x, 0.665 + 0.07 * q, 0.05), (x, 0.58, 0.45), (x, 0.3, 0.68), (0.95 * x, -0.34, 0.665)],
              0.24, 0.02, 0.2, tip=0.75)
    for sx in (-1, 1):                                           # 옆: 관자놀이에서 뒤로 빗겨 넘긴 다발 (아래에서 위로 겹침)
        for k, (y0, y1, a0, w, tn) in enumerate(((-0.12, -0.38, 82, 0.2, 0.36), (0.02, -0.28, 72, 0.22, 0.48), (0.16, -0.2, 62, 0.24, 0.42), (0.3, -0.02, 56, 0.25, 0.56), (0.44, 0.2, 57, 0.26, 0.5))):
            r = 0.645 + 0.012 * k
            _lock(H, rng, [_at(sx * rad(a0), y0 - 0.02, 0.618), _at(sx * rad(a0 + 18), y0 + 0.04, r + 0.015), _at(sx * rad(112), 0.62 * y0 + 0.38 * y1 + 0.03, r + 0.03), _at(sx * rad(142), 0.2 * y0 + 0.8 * y1, r + 0.04), _at(sx * rad(170), y1 - 0.06, r + 0.05)],
                  w, 0.045, tn, tip=0.6, root=0.2, con=0.5)
        _lock(H, rng, [_at(sx * rad(46), 0.50, 0.63), _at(sx * rad(52), 0.36, 0.655), _at(sx * rad(59), 0.2, 0.665), _at(sx * rad(70), 0.04, 0.67), _at(sx * rad(86), -0.12, 0.68), _at(sx * rad(104), -0.2, 0.70)],
              0.15, 0.035, 0.6, m=6, tip=0.35, root=0.7, con=0.4)   # 옆머리선을 따라 뒤로 흐르는 가장자리 다발
    for k, (b, ye) in enumerate(((-142, -0.3), (144, -0.27), (-123, -0.2), (125, -0.23), (-162, -0.36), (163, -0.34), (180, -0.38))):   # 뒤통수: 목덜미로 모이는 다발
        _lock(H, rng, [_at(rad(b), 0.5, 0.66), _at(rad(b), 0.3, 0.725), _at(rad(b + (180 - abs(b)) * (0.15 if b > 0 else -0.15)), 0.02, 0.735), _at(rad(b + (180 - abs(b)) * (0.3 if b > 0 else -0.3)), ye, 0.70)],
              0.3, 0.045, 0.42 + 0.05 * (k % 2), m=7, tip=0.5, root=0.8, con=0.45)
    # 겉: 가르마(+x 쪽)에서 갈라져 비스듬히 뒤로 넘어가는 굵은 다발 여섯. 너비, 높이, 끝나는 자리가 모두 달라 하나하나 보임
    #        이마 시작 x, 정수리 x, 뒤 x, 솟는 높이, 끝 높이, 너비, 밝기
    for x0, x1, x2, rise, ye, w, tn in ((0.50, 0.60, 0.56, 0.02, -0.02, 0.27, 0.5), (-0.52, -0.60, -0.54, 0.05, -0.08, 0.28, 0.5), (-0.36, -0.44, -0.40, 0.135, 0.05, 0.30, 0.64),
                                        (0.31, 0.38, 0.36, 0.10, -0.12, 0.30, 0.66), (-0.17, -0.22, -0.16, 0.205, -0.06, 0.33, 0.78), (0.07, 0.10, 0.12, 0.165, 0.08, 0.27, 0.62)):
        a = math.asin(max(-0.86, min(0.86, x0 / 0.632)))
        hy = 0.47 - 0.07 * _ss(abs(x0), 0.36, 0.56)
        z = math.cos(a)
        dy = 0.13 * _ss(abs(x1), 0.36, 0.64)                     # 옆으로 갈수록 머리 모서리를 따라 둥글게 내려앉음
        _lock(H, rng, [_at(a, hy - 0.03, 0.625), _at(a, hy + 0.09, 0.648), ((x0 + x1) / 2, 0.63 + 0.75 * rise - 0.5 * dy, -0.47 * z - 0.02), (x1, 0.675 + rise - dy, -0.2), (x1 * 1.02, 0.665 + 0.82 * rise - dy, 0.18),
                       ((x1 + x2) / 2, 0.53 + 0.5 * rise - 0.6 * dy, 0.55 - 0.1 * abs(x1)), (x2, 0.28, 0.77 - 0.32 * x2 * x2), (0.92 * x2, ye, 0.775 - 0.36 * x2 * x2)],
              w, 0.085, tn, m=9, n=44, tip=0.55, root=0.3, con=0.62)
    # 이마로 흘러내린 앞머리 두 가닥
    for a, b, tip, w, h in ((10, 31, 0.285, 0.19, 0.0), (0, -17, 0.32, 0.145, 0.012)):
        _lock(H, rng, [(math.sin(rad(a)) * 0.45, 0.70, -0.42), _at(rad(a), 0.70, 0.64 + h), _at(rad(a + 0.3 * (b - a)), 0.60, 0.755 + h), _at(rad(a + 0.75 * (b - a)), 0.43, 0.765 + h), _at(rad(b), tip, 0.675)],
              w, 0.035, 0.92, m=6, n=26, root=0.6, tip=0.3, con=0.45)


_FN = dict(zr_layer=_layer, zr_slick=_slick)


@functools.lru_cache(None)
def _make(style, seed):
    H = Hair(seed)
    _FN[style](H, H.rng)
    return H.mesh()


def hair(style, seed=1):
    return _make(style, seed) if style in STYLES else FH.hair(style, seed)
