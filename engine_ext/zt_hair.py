# -*- coding: utf-8 -*-
"""42편 헤어 (답을 다 아는데 0점 맞는 아이) 해솔·누나·보미. 앞편 스타일은 그대로 두고 새 스타일만 더함. 전부 직접 만든 모양.
머리 좌표: 중심 0, 반지름 0.6, 앞 -z, 위 +y, +x = 화면 왼쪽(앞에서 볼 때). 앞머리 끝은 눈썹(y 0.27) 위.

- zt_fluff (해솔): 층층이 굽이치는 복슬복슬한 더벅머리 + 정수리에 둥글게 말린 한 가닥.
- zt_braid (누나): 가벼운 앞머리, 화면 오른쪽 목덜미로 모은 머리. 어깨 앞으로 내린 굵고 느슨한 땋은 머리는 몸통에 붙는 braid().
- zt_flip (보미): 양 끝이 바깥으로 동그랗게 말린 짧은 단발.
"""
import functools
import math

import numpy as np

import jj_hair as JJ
import wz_hair as W
import yr_hair as YH
from cl_hair import _ss, curve
from dr_hair import back_fall  # noqa: F401  (dr_cast 가 찾는 이름)
from jj_hair import _at
from ng_hair import Hair, _outward

OFF = W.OFF
STYLES = ("zt_fluff", "zt_braid", "zt_flip")
R = math.radians
UP = YH.UP


def texture(path, dark, base, light, seed=42, w=256, h=1024):
    """결마다 밝은 색이 섞인 머릿결. 뿌리는 조금 진하고 끝은 조금 밝음."""
    from PIL import Image, ImageFilter
    rng = np.random.default_rng(seed)
    hx = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float)
    u, v = np.arange(w) / w, np.linspace(0, 1, h)
    st = np.zeros(w)
    for f, a in ((4, 0.3), (9, 0.3), (19, 0.25), (37, 0.15)):
        st += a * np.sin(2 * np.pi * (u * f + rng.uniform(0, 1)))
    t = st[None, :] * 0.75 + 0.12 + 0.4 * (_v(v, 0.35, 1.0) - _v(-v, -0.18, 0.0))[:, None]
    t = np.clip(t, -1, 1)[:, :, None]
    img = hx(base) + np.clip(t, 0, 1) * (hx(light) - hx(base)) + np.clip(-t, 0, 1) * (hx(dark) - hx(base))
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB").filter(ImageFilter.GaussianBlur(0.6)).save(path)


def _v(x, a, b):
    q = np.clip((x - a) / (b - a), 0, 1)
    return q * q * (3 - 2 * q)


def _under(H, rng, low, n=92, puff=0.0, front=44):
    """겉다발 아래를 채우는 결."""
    for k in range(n):
        a = front + (360 - 2 * front) * (k + rng.uniform(0.35, 0.65)) / n
        sa = a if a < 180 else a - 360
        P = [(0, 0.62, 0.0), _at(R(sa), 0.44 + 0.7 * puff, 0.6 + 0.5 * puff), _at(R(sa), 0.63 + puff, 0.44)]
        P += [_at(R(sa), 0.665 + puff, 0.44 + (low(abs(sa)) - 0.44) * t) for t in (0.35, 0.7, 1.0)]
        H.add(curve(P, 30, OFF + 0.006), 0.13, 0.055, _outward, taper=0.55)


# ------------------------------------------------------------------ 해솔
def _fluff(H, rng):
    H.cap(OFF * 0.8, front_line=0.42, back_low=-0.36, side_low=-0.08)
    _under(H, rng, lambda d: -0.12 - 0.22 * _ss(d, 80, 140))
    #      방위 간격, 시작 방위, 끝 높이, 부푼 정도, 끝이 뻗는 정도, 다발 굵기
    rows = ((13, 50, -0.22, 0.035, 0.085, 0.1), (15, 56, -0.03, 0.08, 0.09, 0.11), (17, 50, 0.17, 0.125, 0.08, 0.115), (21, 38, 0.36, 0.165, 0.05, 0.12), (45, 0, 0.55, 0.19, 0.0, 0.13))
    for row, (st, a0, y1, puff, flip, r) in enumerate(rows):
        n = int(round((360 - 2 * a0) / st)) + 1
        for k in range(n):
            a = a0 + (360 - 2 * a0) * k / (n - 1)
            sa = (a if a < 180 else a - 360) + rng.uniform(-3, 3)
            if row == 4 and (abs(sa) < 30 or k == n - 1):           # 이마 위는 앞머리가 맡음
                continue
            back = _ss(abs(sa), 85, 150)
            sw = 9 * math.sin(2.4 * k + 1.7 * row)
            ye = y1 - 0.16 * back * (row < 2) + 0.045 * math.sin(3.1 * k + row)
            P = [(0.03 * math.sin(R(sa)), 0.61 + 0.95 * puff, -0.05 * math.cos(R(sa))), _at(R(sa), 0.4 + 0.5 * puff, 0.64 + 0.95 * puff), _at(R(sa + 0.4 * sw), 0.62 + puff, 0.47 + 0.5 * puff)]
            y0 = 0.47 + 0.5 * puff
            if row < 3:
                P += [_at(R(sa + sw), 0.68 + puff, 0.5 * (y0 + ye)), _at(R(sa + 1.3 * sw), 0.69 + puff + 0.45 * flip, ye + 0.05), _at(R(sa + 1.7 * sw), 0.69 + puff + flip, ye + 0.02)]
            else:                                                  # 위쪽 짧은 다발은 매끈하게 흘러내려 아래 다발에 얹힘
                ye -= 0.14
                P += [_at(R(sa + sw), 0.685 + puff, 0.55 * y0 + 0.45 * ye), _at(R(sa + 1.6 * sw), 0.67 + puff, ye)]
            YH._lock(H, rng, P, r=r, n=10, amp=0.05 if row < 2 else 0.03, freq=1.4 if row < 2 else 0.9, ph=1.9 * k + row, out=_at(R(sa), 1, 0.35), flat=0.6, tip=0.8, width=0.09, twist=0.9, steps=30)
    # 앞머리: 도톰한 물결 다발이 두 겹
    for i, (a0, a1, ye, off) in enumerate(((-38, -46, 0.14, 0.03), (-23, -29, 0.3, 0.05), (-8, -4, 0.305, 0.04), (8, 14, 0.3, 0.05), (23, 30, 0.3, 0.04), (38, 47, 0.13, 0.03),
                                           (-32, -24, 0.345, 0.095), (-15, -20, 0.36, 0.105), (2, 8, 0.365, 0.11), (18, 14, 0.355, 0.105), (34, 40, 0.3, 0.095))):
        P = [(0.0035 * a0, 0.62 + 0.9 * off, 0.02), _at(R(a0 * 0.95), 0.43 + 0.6 * off, 0.64 + 0.9 * off), _at(R(a0), 0.63 + off, 0.52 + 0.4 * off), _at(R(0.5 * (a0 + a1) + 5 * math.sin(2.1 * i)), 0.69 + off, 0.5 * (0.52 + ye) + 0.01), _at(R(a1), 0.7 + off, ye)]
        YH._lock(H, rng, P, r=0.1, n=11, amp=0.03, freq=1.3, ph=1.3 * i, out=_at(R(a0), 1, 0.3), flat=0.55, tip=0.78, width=0.085, twist=0.7, steps=30, r0=0.7)
    # 정수리에 둥글게 말린 한 가닥
    c, ax = np.array([0.13, 1.17, -0.02]), [np.array([0.0, 0.74, 0.0]), np.array([-0.035, 0.88, 0.0]), np.array([-0.055, 1.0, -0.005])]
    for t in np.linspace(0, 1, 13)[1:]:
        th = math.pi * 1.06 - 2 * math.pi * 1.28 * t
        rr = 0.19 - 0.115 * t
        ax.append(c + np.array([rr * math.cos(th), rr * math.sin(th), -0.05 * t]))
    YH._lock(H, rng, ax, r=0.075, n=10, amp=0.0, out=(0, 0, -1), flat=0.9, tip=0.72, twist=0.4, r0=0.9, steps=60, width=0.066)


# ------------------------------------------------------------------ 누나
def _mirror(m):
    f = np.array([-1.0, 1, 1])
    return dict(verts=[[round(float(v), 4) for v in np.array(p) * f] for p in m["verts"]], normals=[list(map(float, np.array(p) * f)) for p in m["normals"]], uvs=m["uvs"], faces=[t[::-1] for t in m["faces"]])


def _side(H, rng):
    """+x 쪽 목덜미로 모으는 모양으로 만든 뒤 _make 에서 좌우를 뒤집음 (땋은 머리가 화면 오른쪽)."""
    H.cap(OFF * 0.8, front_line=0.35, back_low=-0.36, side_low=-0.1)
    for lay, (n, off) in enumerate(((54, 0.0), (46, 0.045), (38, 0.095))):
        JJ._comb(H, rng, n, off, 50 + 6 * lay, 310 - 6 * lay, 0.155)
    for yl, a0, a1 in ((0.02, 150, 285), (-0.14, 160, 275)):       # 목덜미 쪽 낮은 결
        for j in range(22):
            a = R(a0 + (a1 - a0) * (j + 0.5) / 22)
            P = [_at(a, 0.66, yl + 0.26), _at(a + 0.2 * (JJ.TA - a), 0.685, yl + 0.08), _at(a + 0.6 * (JJ.TA - a), 0.7, -0.2), tuple(JJ.TIE)]
            H.add(curve(P, 30, OFF + 0.012), rng.uniform(0.13, 0.15), 0.055, _outward, taper=0.4)
    for k in range(9):                                             # 가르마 골
        x = JJ.PX + 0.03 * (k - 4)
        H.add(curve([(x, 0.56, -0.46), (x, 0.675, -0.22), (x - 0.02, 0.7, 0.05), (x - 0.04, 0.67, 0.27), (x - 0.04, 0.54, 0.5)], 26, OFF + 0.03), 0.11, 0.05, _outward, taper=0.5)
    #       가르마에서 양옆으로 가볍게 흐르는 앞머리: 끝 방위, 끝 높이, 뜨는 정도
    for i, (az, ye, off) in enumerate(((12, 0.315, 0.0), (1, 0.31, 0.006), (-11, 0.305, 0.01), (-23, 0.3, 0.014), (-35, 0.26, 0.018), (-47, 0.1, 0.02), (26, 0.31, 0.0), (38, 0.25, 0.006), (50, 0.08, 0.01),
                                       (-4, 0.335, 0.055), (-20, 0.325, 0.06), (-36, 0.27, 0.062), (-50, 0.05, 0.06), (33, 0.29, 0.05), (48, 0.1, 0.052))):
        for q in range(8):
            u = (q - 3.5) / 3.5
            b0 = 18 + 0.42 * (az - 18) + 5.5 * u
            e = az + 2.6 * u
            P = [(JJ.PX, 0.63 + 0.8 * off, -0.14 - 0.05 * u), _at(R(b0 * 0.95), 0.48 + 0.8 * off, 0.585 + 0.4 * off), _at(R(b0), 0.635 + off, 0.49 + 0.1 * off), _at(R(b0 + 0.6 * (e - b0)), 0.68 + 1.1 * off, ye + 0.4 * (0.49 - ye)),
                 _at(R(e), 0.67 + 0.9 * off, ye + 0.02 * abs(u))]
            H.add(curve(P, 32, OFF + 0.01 + 0.7 * off), rng.uniform(0.1, 0.12), 0.052, _outward, taper=0.85)
    for sx in (1, -1):                                             # 이마 양옆을 메우는 속결
        for j in range(16):
            a = 20 + 46 * j / 15
            ye = 0.31 - 0.4 * _ss(a, 34, 66)
            P = [_at(R(sx * (a - 10)), 0.45, 0.62), _at(R(sx * (a - 7)), 0.6, 0.52), _at(R(sx * (a - 3)), 0.655, 0.42), _at(R(sx * a), 0.66, ye)]
            H.add(curve(P, 22, OFF + 0.004), 0.125, 0.05, _outward, taper=0.75)
    for sx, L in ((1, ((58, -0.3, 0.05, 0.4), (70, -0.4, 0.07, 1.9))), (-1, ((57, -0.34, 0.05, 1.2), (70, -0.26, 0.06, 2.7)))):   # 귀 앞 잔머리
        for a, y1, off, ph in L:
            YH._lock(H, rng, [(JJ.PX * 0.6, 0.62, -0.05), _at(R(sx * a), 0.54 + off, 0.5), _at(R(sx * (a + 2)), 0.68 + off, 0.2), _at(R(sx * (a + 3)), 0.69 + off, -0.08), _at(R(sx * a), 0.71 + off, y1)],
                     r=0.085, n=9, amp=0.04, freq=1.4, ph=ph, out=_at(R(sx * a), 1, 0), tip=0.75, steps=34, width=0.085)


AX = JJ.TAIL[:6] + [(0.6, 0.52, -1.03), (0.58, 0.14, -1.03), (0.58, -0.22, -1.0)]
N_AX = 96


@functools.lru_cache(None)
def _axis():
    return np.array([q - UP for q in curve([np.array(p) + UP for p in AX], N_AX, 0.0)])


def _frames(ax):
    T = np.gradient(ax, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    B = [np.cross(T[0], [0, 1.0, 0])]
    for t in T[1:]:
        b = B[-1] - t * np.dot(B[-1], t)
        B.append(b / np.linalg.norm(b))
    B = np.array(B)
    B /= np.linalg.norm(B, axis=1)[:, None]
    # 가슴 앞에서 납작한 면이 앞을 보도록 틀을 돌림
    C = np.cross(B, T)
    i = int(len(ax) * 0.75)
    f = np.array([0, 0, -1.0])
    g = math.atan2(B[i] @ f, C[i] @ f)
    return T, B * math.cos(g) - C * math.sin(g), B * math.sin(g) + C * math.cos(g)


@functools.lru_cache(None)
def braid(seed=1):
    """굵고 느슨한 세 갈래 땋은 머리 (몸통 좌표) + 묶은 끝의 짧은 붓털. 화면 오른쪽 어깨 앞."""
    H = Hair(seed + 70)
    rng = H.rng
    ax = _axis()
    _T, B, C = _frames(ax)
    S = np.linspace(0, 1, N_AX)
    env = np.array([_ss(s, 0.0, 0.16) * (1 - 0.3 * s) for s in S])
    for k in range(3):
        ph = 2 * math.pi * (4.3 * S + k / 3)
        core = ax + B * (np.sin(ph) * 0.1 * env)[:, None] + C * (np.sin(2 * ph) * 0.058 * env)[:, None]
        t = np.gradient(core, axis=0)
        t /= np.linalg.norm(t, axis=1)[:, None]
        b = B - t * (B * t).sum(1)[:, None]
        b /= np.linalg.norm(b, axis=1)[:, None]
        c = np.cross(b, t)
        rr = np.array([0.105 * (1 - 0.3 * s) for s in S])
        for ring, (m, k_) in enumerate(((5, 0.5), (12, 1.0))):
            for j in range(m):
                q = 2 * math.pi * j / m + 0.8 * np.sin(ph)
                H.add(list(core + b * (np.cos(q) * rr * k_)[:, None] + c * (np.sin(q) * rr * k_ * 0.82)[:, None]), 0.075 * rng.uniform(0.94, 1.08), 0.05,
                      lambda p, core=core: (lambda d: d / max(1e-6, np.linalg.norm(d)))(p - core[np.argmin(((core - p) ** 2).sum(1))]), taper=0.2)
    e, d = ax[-1], np.array([0.02, -1.0, 0.03])
    YH._lock(H, rng, [e + UP * 0 - d * 0.04, e + d * 0.06, e + d * 0.18 + [0.03, 0, 0], e + d * 0.36 + [0.0, 0, 0]], r=0.13, n=14, amp=0.0, out=(0, 0, -1), flat=0.75, tip=0.85, twist=0.3, r0=0.5, steps=26, width=0.085)
    return _mirror(H.mesh())


def tie_at():
    """땋은 끝 머리끈: (중심, 방향) 좌우 뒤집은 자리."""
    ax = _axis()
    t = ax[-1] - ax[-4]
    f = np.array([-1.0, 1, 1])
    return ax[-1] * f, t / np.linalg.norm(t) * f


# ------------------------------------------------------------------ 보미
FRINGE = [(a, ye, off) for a, ye, off in ((-44, 0.13, 0.0), (-32, 0.27, 0.004), (-20, 0.3, 0.008), (-8, 0.305, 0.004), (5, 0.31, 0.008), (17, 0.305, 0.004), (30, 0.29, 0.008), (43, 0.14, 0.0),
                                          (-26, 0.32, 0.05), (-9, 0.335, 0.052), (8, 0.335, 0.05), (25, 0.32, 0.05))]


def _flip(H, rng):
    H.cap(OFF * 0.8, front_line=0.42, back_low=-0.36, side_low=-0.1)
    for lay, (n, puff, w) in enumerate(((96, 0.0, 0.125), (90, 0.045, 0.125), (84, 0.095, 0.125))):
        for k in range(n):
            a = 46 + 2 * lay + (268 - 4 * lay) * (k + rng.uniform(0.35, 0.65)) / n
            sa = a if a < 180 else a - 360
            g, u = k // 7, (k % 7 - 3) / 3
            back = _ss(abs(sa), 60, 130)
            low = -0.33 - 0.04 * back + 0.03 * lay
            P = [(0, 0.63 + 0.5 * puff, -0.22 + 0.4 * back), _at(R(sa), 0.44 + 0.7 * puff, 0.6 + 0.6 * puff), _at(R(sa), 0.62 + puff, 0.44 + 0.2 * puff)]
            for t in (0.3, 0.6):
                P.append(_at(R(sa), 0.67 + puff + 0.04 * math.sin(math.pi * t), 0.44 + (low - 0.44) * t))
            e = 0.16 + 0.05 * lay + 0.03 * math.sin(1.9 * g)      # 바깥으로 동그랗게 말린 끝
            P += [_at(R(sa - 1.5 * u), 0.675 + 0.8 * puff + 0.02, low + 0.08), _at(R(sa - 2.5 * u), 0.7 + 0.8 * puff + 0.45 * e, low), _at(R(sa - 3.5 * u), 0.7 + 0.8 * puff + e, low + 0.06), _at(R(sa - 4.2 * u), 0.7 + 0.8 * puff + 0.92 * e, low + 0.15)]
            H.add(curve(P, 44, OFF + 0.01 + 0.4 * puff), w * rng.uniform(0.94, 1.06), 0.055, _outward, taper=0.6)
    for i, (az, ye, off) in enumerate(FRINGE):
        for q in range(9):
            u = (q - 4) / 4
            b0 = az * 0.92 + 7 * u
            P = [(0.002 * az, 0.63 + 0.7 * off, -0.06), _at(R(b0 * 0.9), 0.46 + 0.8 * off, 0.6 + 0.4 * off), _at(R(b0), 0.63 + off, 0.5 + 0.1 * off), _at(R(b0 + 0.3 * (az - b0)), 0.68 + 1.1 * off, 0.5 * (ye + 0.5)), _at(R(az + 4.2 * u), 0.668 + 0.9 * off, ye + 0.014 * abs(u))]
            H.add(curve(P, 32, OFF + 0.008 + 0.7 * off), rng.uniform(0.1, 0.115), 0.052, _outward, taper=0.7)


_FN = dict(zt_fluff=_fluff, zt_braid=_side, zt_flip=_flip)


@functools.lru_cache(None)
def _make(style, seed):
    H = Hair(seed)
    _FN[style](H, H.rng)
    m = H.mesh()
    return _mirror(m) if style == "zt_braid" else m


def hair(style, seed=1):
    return _make(style, seed) if style in STYLES else YH.hair(style, seed)
