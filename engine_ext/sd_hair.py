# -*- coding: utf-8 -*-
"""39편 헤어 (방패만 100개 든 기사) 브람·로안. 앞편 스타일은 그대로 두고 새 스타일만 더함. 전부 직접 만든 모양.
머리 좌표: 중심 0, 반지름 0.6, 앞 -z, 위 +y, +x = 화면 왼쪽(앞에서 볼 때). 앞머리 끝은 새 표정의 눈썹(y 0.27) 위.
굵은 다발(_lock) 하나 = 볼록하게 나란히 놓인 결 여러 줄이 끝에서 부드럽게 뾰족해지는 덩어리.
결 그림의 v 를 명암으로 씀: 0 = 다발 사이 그늘, 1 = 밝은 결. 은빛 가닥은 SIL 위쪽 칸을 씀 (색은 sd_cast.dye).

- sd_wave (브람): 가르마에서 물결치며 뒤로 느슨하게 묶은 어깨 길이 머리 + 뺨 옆에 흘러내린 두 가닥 + 짧은 턱수염. 은빛 가닥이 섞임.
- sd_gold (십 년 전 브람): 이마에서 위로 쓸어 올린 짧은 머리.
- sd_plum (로안): 짧게 층진 머리, 정수리에 뻗친 한 가닥.   - sd_plum0 (7살): 같은 머리의 더 폭신한 모양.
"""
import functools
import math

import numpy as np

import fk_hair as FH
import wz_hair as W
from cl_hair import _ss, curve
from ng_hair import Hair, _outward

OFF = W.OFF
STYLES = ("sd_wave", "sd_gold", "sd_plum", "sd_plum0")
ROOT = lambda s: OFF - 0.075 * (1 - _ss(s, 0.0, 0.13))             # 뿌리는 머리 속에서 시작 (이마에 뜬 끝이 보이지 않게)
GOLD_TOP, SIL = 0.62, 0.7                                         # 결 그림에서 금빛 칸 0~0.62, 은빛 칸 0.7~1
rad = math.radians
_at = FH._at


def _lock(H, rng, pts, w, bulge=0.045, tone=0.6, m=7, off=OFF, n=34, root=0.6, tip=0.45, nf=None, con=0.32, sil=False):
    """굵은 다발. pts: 가운데 선의 조절점, w: 가장 넓은 곳의 너비, bulge: 가운데가 솟는 높이, tone: 밝기, root: 뿌리 너비 비율."""
    nf = nf or _outward
    C = np.array(curve(pts, n, off))
    T = np.gradient(C, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    N = np.array([nf(c) for c in C])
    for _ in range(4):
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
            x = min(0.98, max(0.02, v + 0.1 * _ss(t, 0.5, 1.0) - 0.14 * (1 - _ss(t, 0.0, 0.3))))
            H.U[i][1] = (SIL + 0.02 + (0.98 - SIL - 0.02) * x) if sil else x * GOLD_TOP


def _tone(H, o, v):
    for i in range(o, len(H.U)):
        H.U[i][1] = v * GOLD_TOP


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
            H.U.append([0.2 + 0.3 * abs(d[0]), v * GOLD_TOP])
    for j in range(nv):
        for i in range(nu):
            a, b, e, f = o + j * nu + i, o + j * nu + (i + 1) % nu, o + (j + 1) * nu + (i + 1) % nu, o + (j + 1) * nu + i
            H.F += [[a, b, e], [a, e, f]]


# ------------------------------------------------------------------ 브람
KNOT = np.array([0.0, -0.3, 0.80])                                # 뒤에서 느슨하게 묶은 자리


def _wave(H, rng):
    H.cap(OFF * 0.8, front_line=0.45, back_low=-0.42, side_low=-0.06)
    _tone(H, 0, 0.4)
    _mound(H, (0, 0.44, 0.03), (0.675, 0.325, 0.68), 0.32)
    J = lambda k, s: math.sin(2.4 * k + s)
    for sx in (-1, 1):
        # 옆과 뒤: 관자놀이에서 물결치며 묶은 자리로 모이는 다발 (아래에서 위로 겹침)
        for k, (a0, y0, w, tn) in enumerate(((86, -0.16, 0.25, 0.36), (78, 0.02, 0.27, 0.5), (69, 0.17, 0.28, 0.44), (60, 0.31, 0.29, 0.6), (50, 0.43, 0.3, 0.52))):
            r, P = 0.655 + 0.014 * k, []
            for i, t in enumerate(np.linspace(0, 1, 8)):
                a = a0 + (172 - a0) * t
                y = y0 + (KNOT[1] + 0.05 * k - y0) * _ss(t, 0.0, 1.0) + 0.045 * math.sin(2 * math.pi * 1.35 * t + 0.8 * k) * math.sin(math.pi * t)
                P.append(_at(sx * rad(a), y, r + (0.06 + 0.01 * k) * math.sin(math.pi * min(1, 1.15 * t)) + 0.09 * t))
            _lock(H, rng, P, w * 1.1, 0.055, tn, tip=0.72, root=0.3, con=0.5, n=44, sil=(sx, k) in ((1, 2), (-1, 1)))
        # 겉: 가르마에서 이마 위로 부풀었다가 뒤로 넘어가는 다발
        for k, (a0, y0, rise, xt, w, tn) in enumerate(((47, 0.44, 0.045, 0.5, 0.33, 0.6), (31, 0.47, 0.09, 0.35, 0.34, 0.72), (14, 0.48, 0.12, 0.17, 0.31, 0.62))):
            a, xp = sx * rad(a0) + 0.06, sx * xt + 0.04
            P = [_at(a, y0 - 0.05, 0.55), _at(a + sx * 0.05, y0 + 0.1, 0.665), (xp, 0.64 + rise, -0.36), (xp * 1.12, 0.65 + rise, -0.02), (xp * 1.2 + 0.03 * J(k, sx), 0.52 + 0.7 * rise, 0.4),
                 (xp * 1.05, 0.24 + 0.03 * J(k, 1), 0.70 + 0.03 * k), (xp * 0.6, -0.04, 0.80), (xp * 0.2, KNOT[1] + 0.04, KNOT[2] + 0.02)]
            _lock(H, rng, P, w, 0.075, tn, m=8, n=52, tip=0.75, root=0.5, con=0.55, off=ROOT, sil=(sx, k) in ((-1, 0), (1, 1)))
    _lock(H, rng, [(0.05, 0.7, -0.3), (0.03, 0.79, 0.0), (0.0, 0.66, 0.4), (0.0, 0.34, 0.74), (0, 0.0, 0.83), (0, KNOT[1], KNOT[2] + 0.03)], 0.27, 0.06, 0.66, tip=0.75, n=40, con=0.5)
    # 가르마에서 뺨 옆으로 흘러내린 물결 가닥 (눈과 입을 가리지 않음)
    for sx, L in ((1, ((49, 65, -0.46, 0.17, 0.62), (60, 77, -0.33, 0.16, 0.5))), (-1, ((52, 68, -0.38, 0.16, 0.6), (63, 80, -0.5, 0.17, 0.48)))):
        for i, (a0, a1, ye, w, tn) in enumerate(L):
            P = [(sx * 0.16 + 0.04, 0.72, -0.34), _at(sx * rad(a0 - 16), 0.57, 0.69), _at(sx * rad(a0), 0.42, 0.72)]
            for t in np.linspace(0.2, 1, 6):
                P.append(_at(sx * rad(a0 + (a1 - a0) * t + 5 * math.sin(2 * math.pi * 1.15 * t + i)), 0.42 + (ye - 0.42) * t, 0.715 + 0.035 * math.sin(2 * math.pi * 1.1 * t + 1.3 * i) + 0.02 * t))
            _lock(H, rng, P, w, 0.04, tn, m=6, n=44, tip=0.6, root=0.5, con=0.45, sil=(sx, i) == (-1, 0))
    # 묶은 끝: 어깨에 닿는 물결 꼬리
    for k in range(9):
        b = 2 * math.pi * k / 9
        c, s = math.cos(b), math.sin(b)
        P = [KNOT + [0.03 * c, 0.05, 0.02 * s]]
        for t in np.linspace(0.2, 1, 6):
            q = 0.13 * math.sin(math.pi * (0.15 + 0.75 * t)) + 0.05 * t
            P.append(KNOT + np.array([q * 1.35 * c + 0.05 * math.sin(6.5 * t + 0.5 * c), -(0.52 + 0.05 * J(k, 0)) * t, 0.06 + 0.1 * math.sin(math.pi * t) + q * s * 0.9]))
        P = [p + [0, 50, 0] for p in P]
        ax = KNOT + np.array([0, 0, 0.08])
        lift = [q - [0, 50, 0] for q in curve(P, 24, 0.0)]
        _lock(H, rng, lift[::3] + [lift[-1]], 0.17, 0.03, 0.46 + 0.16 * (k % 2), m=5, n=30, off=0.0, tip=0.55, root=0.5, con=0.4, sil=k == 2,
              nf=lambda p, ax=ax: (lambda q: q / max(1e-6, np.linalg.norm(q)))(np.array([p[0] - ax[0], 0.0, p[2] - ax[2]]) + [0, 0, 1e-3]))


@functools.lru_cache(None)
def beard(seed=1):
    """짧고 단정한 턱수염: 구레나룻에서 턱선을 따라 이어지고 입 아래에서 둥글게 모임. 입(y -0.12 ~ -0.27)은 비워 둠."""
    H = Hair(seed + 30)
    rng = H.rng
    B = lambda s: OFF - 0.05 * (1 - _ss(s, 0.0, 0.2))             # 윗선은 살갗에서 자라나듯
    for sx in (-1, 1):
        for k, a in enumerate((80, 72, 63.5, 55, 46.5, 38)):
            top = (0.06, -0.03, -0.12, -0.2, -0.27, -0.325)[k]
            _lock(H, rng, [_at(sx * rad(a), top, 0.58), _at(sx * rad(a - 1), top - 0.1, 0.63), _at(sx * rad(a - 4), 0.5 * top - 0.29, 0.66), _at(sx * rad(a - 8), -0.545 - 0.008 * k, 0.645)], 0.2, 0.028, 0.5 + 0.08 * (k % 2), m=6, n=24, tip=0.55, root=0.8, off=B, sil=k == 4 and sx > 0)
    for k, a in enumerate((-29, 29, -19.5, 19.5, -10, 10, 0)):
        d = 1 - abs(a) / 40
        _lock(H, rng, [_at(rad(a), -0.35 - 0.012 * d, 0.58), _at(rad(a * 0.95), -0.42, 0.645), _at(rad(a * 0.8), -0.52, 0.68 + 0.025 * d), _at(rad(a * 0.6), -0.575 - 0.035 * d, 0.675 + 0.04 * d)], 0.2, 0.035, 0.56 + 0.08 * (k % 2), m=6, n=24, tip=0.55, root=0.8, off=B, sil=k == 2)
    return H.mesh()


def tie_ring():
    """머리끈: (중심, 두 방향, 반지름)"""
    return KNOT + [0, -0.05, 0.035], np.array([1.0, 0, 0]), np.array([0, 0.25, 0.968]), 0.105


def _gold(H, rng):
    """이마에서 위로 쓸어 올려 옆으로 넘긴 짧은 머리."""
    H.cap(OFF * 0.8, front_line=0.44, back_low=-0.3, side_low=0.04)
    _tone(H, 0, 0.4)
    _mound(H, (0, 0.44, 0.0), (0.645, 0.29, 0.63), 0.2)
    for sx in (-1, 1):
        for k in range(8):                                       # 짧은 옆과 뒤
            a = 64 + 16 * k
            ye = (0.02, -0.08, -0.1, -0.1, -0.18, -0.28, -0.33, -0.35)[k]
            _lock(H, rng, [_at(sx * rad(a - 10), 0.5, 0.62), _at(sx * rad(a - 5), 0.36, 0.68), _at(sx * rad(a + 2), 0.5 * (0.36 + ye), 0.69), _at(sx * rad(a + 9), ye, 0.655)], 0.27, 0.045, 0.42 + 0.1 * (k % 2), tip=0.5, con=0.42)
        for k in range(4):
            a = 80 + 27 * k
            _lock(H, rng, [_at(sx * rad(a - 14), 0.62, 0.5), _at(sx * rad(a - 8), 0.5, 0.68), _at(sx * rad(a), 0.3, 0.715), _at(sx * rad(a + 9), 0.1 - 0.03 * k, 0.69)], 0.29, 0.05, 0.62 + 0.07 * (k % 2), tip=0.48, con=0.42)
    # 위: 이마에서 솟아 -x 쪽 뒤로 넘어가는 굵은 다발
    for a0, x1, rise, x2, ye, w, tn in ((-52, -0.56, 0.06, -0.58, 0.2, 0.29, 0.5), (50, 0.5, 0.09, 0.42, 0.2, 0.29, 0.5), (-34, -0.43, 0.15, -0.5, 0.26, 0.31, 0.66), (34, 0.31, 0.18, 0.2, 0.26, 0.31, 0.62), (-14, -0.24, 0.215, -0.32, 0.28, 0.32, 0.6), (10, 0.02, 0.235, -0.08, 0.3, 0.32, 0.74)):
        a = rad(a0)
        _lock(H, rng, [_at(a, 0.40 - 0.03 * abs(a), 0.55), _at(a, 0.52, 0.65), (0.5 * (math.sin(a) * 0.6 + x1), 0.63 + rise, -0.5 * math.cos(a) - 0.03), (x1, 0.67 + rise, -0.12), (x1 * 0.6 + x2 * 0.4, 0.64 + 0.6 * rise, 0.24), (x2, 0.5, 0.56 - 0.2 * abs(x2)), (x2, ye, 0.70 - 0.3 * x2 * x2)],
              w, 0.07, tn, m=8, n=48, tip=0.5, root=0.55, con=0.6, off=ROOT)


# ------------------------------------------------------------------ 로안
CROWN = np.array([-0.04, 0.655, 0.08])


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


def _plum(H, rng, kid=False):
    p, dn = (0.035, 0.1) if kid else (0.0, 0.0)                   # 아이는 더 폭신하고 조금 길게
    H.cap(OFF * 0.8, front_line=0.41, back_low=-0.34 - dn, side_low=0.0 - dn)
    _tone(H, 0, 0.12)
    _mound(H, (0, 0.44, 0.0), (0.65 + p, 0.255 + p, 0.64 + p), 0.2)
    J = lambda k, s: math.sin(2.4 * k + s)
    for sx in (-1, 1):                                           # 속: 귀 앞과 목덜미
        for k in range(8):
            a = 62 + 16.5 * k
            ye = (-0.1, -0.17, -0.12, -0.12, -0.24, -0.34, -0.38, -0.4)[k] - dn
            _lock(H, rng, _fall(sx * a, ye + 0.03 * J(k, sx), 0.665, sx * (4 + 5 * J(k, 1.0)), 0.035 + p, 0.015 + p), 0.28, 0.035, 0.34 + 0.07 * J(k, 2.0), tip=0.55)
        for k in range(6):                                       # 가운데 층: 끝이 바깥으로 살짝 뻗침
            a = 68 + 21 * k + (4 if sx > 0 else 0)
            _lock(H, rng, _fall(sx * a, 0.06 - 0.03 * k + 0.05 * J(k, 0.7 * sx) - dn, 0.695 + 0.5 * p, sx * (10 + 6 * J(k, 0.3)), 0.045 + p, 0.045), 0.27, 0.05, 0.54 + 0.08 * J(k, 1.1), tip=0.45)
        for k in range(4):                                       # 겉의 짧은 층
            a = 80 + 28 * k + (7 if sx > 0 else 0)
            _lock(H, rng, _fall(sx * a, 0.25 - 0.02 * k + 0.04 * J(k, 1.9 * sx), 0.725 + p, sx * (11 + 6 * J(k, 0.9)), 0.04, 0.05), 0.26, 0.055, 0.7 + 0.08 * J(k, 0.4), tip=0.4)
    # 앞머리: 화면 오른쪽에서 왼쪽(+x)으로 비스듬히 쏠린 층
    for a, tip, sw in ((-56, 0.1, -4), (-42, 0.24, 6), (-26, 0.315, 9), (-9, 0.33, 10), (9, 0.315, 12), (27, 0.29, 13), (46, 0.13, 10)):
        _lock(H, rng, _fall(a, tip, 0.655 + 0.6 * p, sw, 0.045 + p), 0.25, 0.035, 0.42 + 0.06 * math.sin(a), tip=0.32)
    for a, tip, sw in ((-50, 0.27, 4), (-33, 0.36, 14), (-14, 0.345, 17), (5, 0.37, 19), (25, 0.33, 19), (45, 0.24, 14)):
        _lock(H, rng, _fall(a, tip, 0.68 + p, sw, 0.045 + p), 0.25, 0.05, 0.66 + 0.09 * math.sin(3 * a), tip=0.3)
    # 정수리: 짧게 들뜬 다발과 뻗친 한 가닥
    c = CROWN
    for a, l in ((-70, 0.3), (60, 0.32), (150, 0.34), (-150, 0.33)):
        u = np.array([math.sin(rad(a)), 0, -math.cos(rad(a))])
        _lock(H, rng, [c + [0, p, 0], c + u * 0.12 + [0, 0.085 + p, 0], c + u * 0.7 * l + [0, 0.09 + p, 0], c + u * l * 1.15 + [0, 0.05 + p, 0]], 0.2, 0.03, 0.72, m=5, n=22, off=0.0, tip=0.3, nf=lambda q: np.array([0, 1.0, 0]))
    c = c + [0, 0.02 + p, 0]
    k = 1.0
    _lock(H, rng, [c, c + np.array([-0.02, 0.12, 0.0]) * k, c + np.array([0.02, 0.24, -0.02]) * k, c + np.array([0.12, 0.33, -0.05]) * k, c + np.array([0.25, 0.335, -0.08]) * k], 0.12, 0.03, 0.72, m=5, off=0.0, n=26, root=0.95, tip=0.35,
          nf=lambda q: np.array([0.0, 0.3, -0.954]))


_FN = dict(sd_wave=_wave, sd_gold=_gold, sd_plum=_plum, sd_plum0=lambda H, rng: _plum(H, rng, True))


@functools.lru_cache(None)
def _make(style, seed):
    H = Hair(seed)
    _FN[style](H, H.rng)
    return H.mesh()


def hair(style, seed=1):
    return _make(style, seed) if style in STYLES else FH.hair(style, seed)
