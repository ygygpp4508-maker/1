# -*- coding: utf-8 -*-
"""41편 헤어 (범인이 탐정을 고용했다) 한설. 앞편 스타일은 그대로 두고 새 스타일만 더함. 전부 직접 만든 모양.
머리 좌표: 중심 0, 반지름 0.6, 앞 -z, 위 +y, +x = 화면 왼쪽(앞에서 볼 때). 앞머리 끝은 눈썹(y 0.27) 위.

- yr_wave (한설): 어깨 아래로 풍성하게 굽이치는 굵은 웨이브 + 가볍게 채운 앞머리 + 화면 왼쪽만 자다 눌려 위로 뻗친 옆머리.
  어깨 아래로 늘어진 다발은 몸통에 붙는 fall() (고개를 돌려도 몸을 뚫지 않음).
- yr_bob (일곱 살 한설): 끝이 바깥으로 살짝 뻗은 짧은 단발 + 정수리에서 뻗친 한 가닥 (ahoge).
- 색: 위는 코코아 밤색, 끝으로 갈수록 크림색. 결의 uv 세로값을 높이로 바꿔 두고(_grade) texture() 가 그 색을 그림.
"""
import functools
import math

import numpy as np

import vt_hair as VH
import wz_hair as W
from cl_hair import _ss, curve
from dr_hair import back_fall  # noqa: F401  (dr_cast 가 찾는 이름)
from jj_hair import _at
from ng_hair import Hair, _outward

OFF = W.OFF
STYLES = ("yr_wave", "yr_bob")
R = math.radians
UP = np.array([0, 50.0, 0])
PX = -0.06                                                         # 가르마 x
GRADE = dict(yr_wave=(1.36, -0.62), yr_bob=(1.5, 1.08))            # 몸통 높이: 밤색이 끝나는 곳, 크림색이 되는 곳


def _grade(m, style, dy=0.0):
    """uv 세로값 = 색이 바뀐 정도. 결마다 조금씩 어긋나 자연스럽게 섞임."""
    a, b = GRADE[style]
    m["uvs"] = [[u, round(min(0.995, max(0.005, (a - (p[1] + dy)) / (a - b) + 0.05 * math.sin(23 * u))), 4)] for (u, _v), p in zip(m["uvs"], m["verts"])]
    return m


def texture(path, seed=41, top="#7A4F3A", mid="#A97F5E", end="#F3DFBC", w=256, h=1024):
    from PIL import Image, ImageFilter
    rng = np.random.default_rng(seed)
    hx = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float)
    u, v = np.arange(w) / w, np.linspace(0, 1, h)
    st = np.zeros(w)
    for f, a in ((3, 0.25), (9, 0.18), (23, 0.14), (61, 0.08)):
        st += a * np.sin(2 * np.pi * (u * f + rng.uniform(0, 1)))
    col = np.stack([np.interp(v, (0, 0.08, 0.52, 0.95, 1), [hx(c)[k] for c in (top, top, mid, end, end)]) for k in range(3)], 1)
    k = 0.93 + 0.2 * st[None, :, None] * (1 - 0.35 * v[:, None, None])
    Image.fromarray(np.clip(col[:, None, :] * k, 0, 255).astype(np.uint8), "RGB").filter(ImageFilter.GaussianBlur(0.6)).save(path)


def _wavy(C, amp, freq, ph, up=0.3):
    """결에 큰 물결을 얹음: 옆으로 굽이치고 바깥으로 부풂. 뿌리에서 0."""
    out, n = [], len(C)
    for i, p in enumerate(C):
        s = i / (n - 1)
        t = C[min(n - 1, i + 1)] - C[max(0, i - 1)]
        t = t / max(1e-6, np.linalg.norm(t))
        o = _outward(p)
        b = np.cross(t, o)
        b /= max(1e-6, np.linalg.norm(b))
        w = amp * _ss(s, up, up + 0.4)
        q = 2 * math.pi * freq * s + ph
        out.append(p + b * w * math.sin(q) + o * 0.5 * w * (1 + math.cos(q)))
    return out


def _lock(H, rng, pts, r=0.14, n=13, amp=0.07, freq=1.7, ph=0.0, out=(0, 0, -1.0), flat=0.62, tip=0.78, width=0.1, twist=1.3, r0=0.5, steps=48, side=None):
    """굵게 굽이치는 다발 하나: 물결치는 축 둘레에 결을 납작하게 감고 끝에서 모음."""
    ax = np.array([q - UP for q in curve([np.array(p, float) + UP for p in pts], steps, 0.0)])
    o = np.array(out, float)
    o /= np.linalg.norm(o)
    T = np.gradient(ax, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    B = np.cross(T, o) if side is None else np.array(side, float) - T * (T @ np.array(side, float))[:, None]
    B /= np.linalg.norm(B, axis=1)[:, None]
    O = np.cross(B, T)
    S = np.linspace(0, 1, steps)
    q = 2 * math.pi * freq * S + ph
    w = np.array([amp * _ss(s, 0.12, 0.45) * (1 - 0.25 * s) for s in S])
    ax = ax + B * (w * np.sin(q))[:, None] + O * (0.55 * w * (1 + np.cos(q)))[:, None]
    for ring, k_, m in ((0, 0.45, max(4, n // 3)), (1, 1.0, n)):
        for k in range(m):
            a0 = 2 * math.pi * k / m + 0.4 * ring
            L = int(steps * (0.94 + 0.06 * math.sin(2.3 * k + ph)))
            P = []
            for i in range(L):
                s = S[i]
                rr = r * k_ * (r0 + (1 - r0) * _ss(s, 0.0, 0.35)) * (1 - tip * _ss(s, 0.55, 1.0)) * (1 + 0.1 * math.sin(q[i] + 1.0))
                a = a0 + twist * s
                P.append(ax[i] + B[i] * math.cos(a) * rr + O[i] * math.sin(a) * rr * flat)
            H.add(P, width * rng.uniform(0.92, 1.1), 0.055, lambda c: (lambda d: d / max(1e-6, np.linalg.norm(d)))(c - ax[np.argmin(((ax - c) ** 2).sum(1))] + 0.03 * o), taper=0.8)


# ------------------------------------------------------------------ 한설
def _bangs(H, rng, ends, n=11, w=0.105):
    """앞머리 다발: ends = (뿌리 방위, 끝 방위, 끝 높이, 뜨는 정도). 둥글게 부풀어 내려와 끝이 옆으로 흐르며 모임."""
    for i, (a0, a1, ye, off) in enumerate(ends):
        for q in range(n):
            u = (q - (n - 1) / 2) / ((n - 1) / 2)
            b0, b1 = a0 + 7.5 * u, a1 + 3.0 * u
            P = [(PX + 0.0022 * a0, 0.63 + 0.7 * off, -0.08 - 0.03 * u), _at(R(b0 * 0.9), 0.46 + 0.8 * off, 0.6 + 0.4 * off), _at(R(b0), 0.63 + off, 0.5 + 0.1 * off),
                 _at(R(b0 + 0.45 * (b1 - b0)), 0.675 + 1.1 * off, ye + 0.42 * (0.5 - ye) + 0.01), _at(R(b1), 0.665 + 0.9 * off, ye + 0.022 * abs(u) + rng.uniform(-0.004, 0.004))]
            H.add(curve(P, 32, OFF + 0.008 + 0.7 * off), w * rng.uniform(0.92, 1.08), 0.052, _outward, taper=0.84)


BANGS = [(-40, -47, 0.12, 0.0), (-29, -36, 0.25, 0.004), (-18, -24, 0.3, 0.008), (-7, -11, 0.305, 0.004), (4, 2, 0.31, 0.008), (15, 16, 0.305, 0.004), (26, 31, 0.28, 0.008), (38, 46, 0.14, 0.0),
         (-34, -43, 0.2, 0.05), (-16, -23, 0.325, 0.052), (1, -4, 0.335, 0.05), (18, 20, 0.33, 0.052), (34, 42, 0.22, 0.05)]


def _wave(H, rng):
    H.cap(OFF * 0.8, front_line=0.42, back_low=-0.4, side_low=-0.2)
    for lay, (n, puff, w) in enumerate(((92, 0.0, 0.13), (84, 0.05, 0.13), (74, 0.1, 0.135))):
        for k in range(n):
            a = 48 + 3 * lay + (264 - 6 * lay) * (k + rng.uniform(0.35, 0.65)) / n
            sa = a if a < 180 else a - 360                         # -180..180, + = 화면 왼쪽
            g, u = k // 6, (k % 6 - 2.5) / 2.5
            back = _ss(abs(sa), 60, 130)
            z = -0.26 + 0.46 * back
            top = [(PX, 0.63 + 0.5 * puff, z), _at(R(sa), 0.44 + 0.7 * puff, 0.6 + 0.6 * puff), _at(R(sa), 0.62 + puff, 0.44 + 0.2 * puff)]
            low = -0.46 - 0.03 * lay + 0.03 * abs(u)
            for t in (0.3, 0.55, 0.8, 1.0):
                top.append(_at(R(sa - 2.2 * u * t), 0.67 + puff + 0.12 * math.sin(math.pi * 0.62 * t) - 0.05 * _ss(t, 0.8, 1), 0.44 + (low - 0.44) * t))
            C = _wavy(curve(top, 42, OFF + 0.01 + 0.5 * puff), 0.06, 1.8, 1.1 * math.sin(2.3 * g + lay) + 0.8 * lay)
            H.add(C, w * rng.uniform(0.94, 1.06), 0.055, _outward, taper=0.5)
    _bangs(H, rng, BANGS)
    for s in (1, -1):                                              # 얼굴 옆을 따라 굽이쳐 내려오는 다발
        for a, r_, y1, ph in ((52, 0.7, -0.42, 0.4), (64, 0.76, -0.47, 2.2)):
            _lock(H, rng, [(s * 0.2, 0.62, -0.18), _at(R(s * a), 0.6, 0.46), _at(R(s * (a + 3)), r_ + 0.02, 0.16), _at(R(s * (a + 5)), r_ + 0.05, -0.14), _at(R(s * (a + 3)), r_ + 0.03, y1)],
                  r=0.115, n=11, amp=0.045, freq=1.5, ph=ph, out=_at(R(s * a), 1, 0), tip=0.35)
    # 화면 왼쪽(+x) 옆머리: 자다 눌려 위로 뻗친 다발들
    for a, y0, rr, y1, r_ in ((66, 0.3, 1.0, 0.56, 0.12), (82, 0.22, 1.08, 0.52, 0.14), (99, 0.28, 1.05, 0.62, 0.14), (116, 0.2, 1.0, 0.5, 0.12), (74, 0.05, 1.08, 0.24, 0.12), (91, -0.02, 1.13, 0.22, 0.14), (108, 0.04, 1.08, 0.3, 0.12)):
        _lock(H, rng, [_at(R(a - 9), 0.5, min(0.48, y0 + 0.32)), _at(R(a - 5), 0.68, y0 + 0.13), _at(R(a - 1), 0.79, y0), _at(R(a + 1), 0.5 * (0.79 + rr) + 0.03, y0 - 0.02), _at(R(a + 7), rr, y0 + 0.4 * (y1 - y0)), _at(R(a + 15), rr - 0.01, y1)],
              r=1.35 * r_, n=18, amp=0.0, out=_at(R(a), 0.6, 0.1), side=(math.cos(R(a)), 0, math.sin(R(a))), flat=0.3, tip=0.86, twist=0.2, steps=36, width=0.085)


@functools.lru_cache(None)
def fall(seed=1):
    """어깨 아래로 늘어진 다발 (몸통 좌표 = 머리 좌표 y + 1.5): 등 뒤 두 겹, 가슴 앞 양쪽 두 다발씩."""
    H = Hair(seed + 70)
    rng = H.rng
    for lay, (n, w0, z0, ye) in enumerate(((7, 0.72, 0.95, -0.86), (6, 0.6, 1.08, -0.62))):
        for k in range(n):
            u = -1 + 2 * k / (n - 1)
            y1 = ye + 0.2 * abs(u) ** 2 + 0.07 * math.sin(2.7 * k + lay)
            th = R(68 * u)
            _lock(H, rng, [(0.6 * math.sin(th), 1.36, 0.6 * math.cos(th)), (0.68 * math.sin(th), 1.16, 0.3 + 0.48 * math.cos(th) + 0.08 * lay), (u * w0, 0.85, z0), (u * w0 * 1.03, 0.4, z0 + 0.02), (u * w0 * 0.98, y1 + 0.35, z0 + 0.02), (u * w0 * 0.94, y1, z0 + 0.03)],
                  r=0.165, n=14, amp=0.13, freq=2.3, ph=0.9 * k + 1.6 * lay, out=(0.35 * u, 0, 1), width=0.11, tip=0.6, steps=60)
    for s in (1, -1):
        for x0, x1, ya, y1, z1, ph, r in ((0.74, 0.7, 1.3, -0.1, -1.05, 0.3, 0.16), (0.62, 0.54, 1.3, -0.36, -1.1, 2.6, 0.15)):
            _lock(H, rng, [(s * (x0 - 0.04), ya + 0.17, -0.16), (s * (x0 + 0.02), 1.26, -0.46), (s * x0, 1.0, -0.83), (s * x1, 0.6, z1), (s * x1, 0.55 + 0.55 * (y1 - 0.55), z1), (s * (x1 + 0.02), y1, z1 + 0.02)],
                  r=r, n=14, amp=0.095, freq=2.2, r0=0.8, tip=0.6, steps=60, ph=ph + (0.8 if s > 0 else 0), out=(0.2 * s, 0, -1), width=0.1)
    return _grade(H.mesh(), "yr_wave")


# ------------------------------------------------------------------ 일곱 살 한설
def _bob(H, rng):
    H.cap(OFF * 0.8, front_line=0.42, back_low=-0.36, side_low=-0.1)
    for lay, (n, puff, w) in enumerate(((96, 0.0, 0.125), (88, 0.045, 0.125), (80, 0.09, 0.125))):
        for k in range(n):
            a = 46 + 2 * lay + (268 - 4 * lay) * (k + rng.uniform(0.35, 0.65)) / n
            sa = a if a < 180 else a - 360
            g, u = k // 6, (k % 6 - 2.5) / 2.5
            back = _ss(abs(sa), 60, 130)
            low = -0.27 - 0.06 * back + 0.045 * lay * 0.3 + 0.035 * abs(u) + 0.015 * math.sin(2.1 * g)
            P = [(PX, 0.63 + 0.5 * puff, -0.26 + 0.46 * back), _at(R(sa), 0.44 + 0.7 * puff, 0.6 + 0.6 * puff), _at(R(sa), 0.62 + puff, 0.44 + 0.2 * puff)]
            for t in (0.35, 0.65, 0.85, 1.0):
                P.append(_at(R(sa - 5 * u * t), 0.67 + puff * (1 - 0.3 * t) + 0.06 * math.sin(math.pi * t) + 0.16 * _ss(t, 0.68, 1.0), 0.44 + (low - 0.44) * t))
            H.add(curve(P, 36, OFF + 0.01 + 0.4 * puff), w * rng.uniform(0.94, 1.06), 0.055, _outward, taper=0.72)
    _bangs(H, rng, BANGS)
    ax = [(0.02, 0.6, 0.0), (0.03, 0.78, 0.0), (0.1, 0.96, -0.02), (0.25, 1.05, -0.04), (0.4, 0.98, -0.05)]     # 뻗친 한 가닥
    _lock(H, rng, ax, r=0.085, n=10, amp=0.0, out=(0, 0, -1), flat=0.8, tip=0.92, twist=0.4, r0=0.8, steps=30, width=0.075)


_FN = dict(yr_wave=_wave, yr_bob=_bob)


@functools.lru_cache(None)
def _make(style, seed):
    H = Hair(seed)
    _FN[style](H, H.rng)
    return _grade(H.mesh(), style, 1.5)


def hair(style, seed=1):
    return _make(style, seed) if style in STYLES else VH.hair(style, seed)
