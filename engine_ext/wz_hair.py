# -*- coding: utf-8 -*-
"""10편 (코르소: 헤어가 부자연스럽고 종류가 적음 -> 진짜 다양하게).

ng_hair 의 가닥 시뮬레이션 위에 헤어스타일을 크게 늘림. 가닥 수를 1.6~2배로 늘리고 폭은 줄여
가닥 사이 틈과 '띠' 느낌을 줄임. 머리 좌표: 중심 0, 반지름 0.6, 앞 -z, 위 +y.

hair(style, seed) -> dict(verts, normals, uvs, faces)
"""
import math

import numpy as np

import ng_hair as N
from ng_hair import Hair, on_surface, simulate, _outward

OFF = 0.045


def _bangs(H, rng, n=14, cut=0.30, width=0.15, side=0.0, wisp=0.0, length=0.62):
    """앞머리: 정수리 앞쪽에서 이마로 내려와 눈썹 위에서 멈춤. side: 한쪽으로 쓸어 넘김 (-1..1)."""
    for k in range(n):
        u = (k + 0.5) / n - 0.5                                  # -0.5..0.5 이마 가로
        root = on_surface(np.array([u * 0.7, 1.0, -0.42]), OFF)
        fl = np.array([u * 0.35 + side * 0.5, -0.25, -1.0])
        pts = simulate(root, fl, length * rng.uniform(0.92, 1.06), OFF + 0.012, steps=26, gravity=3.2, drag=0.7)
        c = cut + rng.uniform(-0.015, 0.015) + wisp * math.sin(k * 2.1) * 0.04 - side * u * 0.12
        pts = [p for p in pts if p[1] > c or -p[2] < 0.4] or pts[:2]
        if len(pts) >= 3:
            H.add(pts, width * rng.uniform(0.85, 1.1), 0.06, _outward, taper=0.8)


def _loose(H, rng, n, L, part_x=0.06, wave=0.0, curl=0.0, tie=None, skip_front=False, gravity=2.6, part_back=True):
    """가르마에서 양쪽으로 흘러내리는 가닥들. wave: 웨이브 진폭, curl: 곱슬 (나선)."""
    for k in range(n):
        side = 1 if k % 2 else -1
        az = math.radians(rng.uniform(8, 178)) * side
        if skip_front and -math.cos(az) < -0.55:
            continue
        d = np.array([math.sin(az) * 0.32 + part_x, 0.95, -math.cos(az) * 0.32])
        root = on_surface(d, OFF)
        fl = np.array([math.sin(az) * 0.6, -0.7, -math.cos(az) * 0.6])          # 처음부터 아래로 (옆으로 뻗어 종 모양 X)
        if -math.cos(az) < -0.2:
            fl = np.array([math.copysign(0.5, math.sin(az) or 1), -0.8, 0.35])
        pts = simulate(root, fl, L * rng.uniform(0.9, 1.06), OFF + rng.uniform(0.0, 0.025), steps=48, tie=tie,
                       gravity=gravity, drag=0.8, neck_out=0.32 if L > 1.4 else 0.0)
        ph = rng.uniform(0, 6.28)
        for i, p in enumerate(pts):
            s = i / len(pts)
            if p[1] < -0.5:                                      # 머리 아래(어깨)에서 종처럼 퍼지지 않게: 둘레 가까이로 모음
                h = math.hypot(p[0], p[2])
                lim = 0.74 + 0.04 * min(1.0, (-0.5 - p[1]) / 1.2)
                if h > lim:
                    k_ = lim / h
                    p[0] *= k_
                    p[2] *= k_
            if wave:
                a = wave * min(1.0, s * 2.2)
                p += np.array([math.sin(s * 13 + ph) * a, 0, math.cos(s * 13 + ph) * a * 0.6])
            if curl:
                a = curl * min(1.0, s * 3)
                p += np.array([math.sin(s * 40 + ph) * a, math.cos(s * 40 + ph) * a * 0.4, math.cos(s * 40 + ph) * a])
        H.add(pts, rng.uniform(0.12, 0.17), 0.055, _outward, taper=0.3 if tie is not None else 0.6)


def _tail(H, t, length, n=22, spread=0.1, back=0.12, swing=0.0, curl=0.0, rng=None):
    """묶은 꼬리: 묶는 점 t 에서 아래(등 쪽)로. swing: 옆으로 흔들린 정도."""
    t = np.array(t)
    for k in range(n):
        a = 2 * math.pi * k / n
        st = t + np.array([math.cos(a) * 0.06, math.sin(a) * 0.05, 0.02])
        c = []
        for s in np.linspace(0, 1, 32):
            sp = 0.05 + spread * math.sin(min(1.0, s * 1.4) * math.pi * 0.75)
            x = math.cos(a) * sp * 0.9 + swing * s * s
            z = back * s + 0.06 + 0.05 * math.sin(a) * s
            if curl:
                x += math.sin(s * 22 + k) * curl * s
                z += math.cos(s * 22 + k) * curl * s
            c.append(st + np.array([x, -length * s, z]))
        H.add(c, 0.11, 0.06, lambda c_: np.array([0, 0, 1.0]), taper=0.7)


def _tie_band(H, t, r=0.09, normal=(0, 0, 1.0)):
    t = np.array(t)
    for k in range(10):
        a = 2 * math.pi * k / 10
        c = [t + np.array([math.cos(a + s * 0.7) * r, math.sin(a + s * 0.7) * r * 0.9, 0.04]) for s in np.linspace(0, 1, 5)]
        H.add(c, 0.05, 0.05, lambda c_: np.array(normal), taper=0.0)


def _gathered(H, rng, n, tie, front_line=0.3):
    """모든 가닥을 한 점(tie)으로 빗어 모음 (포니테일, 똥머리, 양갈래 쪽)."""
    ties = tie if isinstance(tie, list) else [tie]
    for k in range(n):
        az = 2 * math.pi * k / n + rng.uniform(-0.05, 0.05)
        d = np.array([math.sin(az) * 0.55, 0.85, -math.cos(az) * 0.55])
        root = on_surface(d, OFF)
        tt = min(ties, key=lambda q: np.linalg.norm(np.array(q) - root)) if len(ties) > 1 else ties[0]
        if len(ties) > 1 and abs(root[0]) < 0.03:
            tt = ties[k % 2]
        fl = np.array(tt) - root
        pts = simulate(root, fl, np.linalg.norm(fl) * 1.25, OFF + rng.uniform(0.0, 0.02), steps=30, tie=tt, gravity=0.6)
        H.add(pts, rng.uniform(0.14, 0.2), 0.06, _outward, taper=0.35)


def _short(H, rng, n, L, whorl=(0.05, 0.62, 0.3), up=0.0, gravity=3.2, side_part=None, back_comb=False, curl=0.0,
           front_len=None, spike=0.0):
    """짧은 머리: 가마에서 퍼져 나가는 결. up: 위로 세움, side_part: 가르마 x, back_comb: 뒤로 넘김."""
    whorl = on_surface(np.array(whorl), OFF)
    for k in range(n):
        az = 2 * math.pi * k / n + rng.uniform(-0.06, 0.06)
        ring = rng.choice((0.22, 0.38, 0.55))
        d = np.array([math.sin(az) * ring, 1.0, -math.cos(az) * ring + 0.18])
        root = on_surface(d, OFF)
        fl = root - whorl
        fl[1] = -0.2 + up
        if side_part is not None:
            fl[0] = (1.0 if root[0] > side_part else -1.0) * (0.6 + abs(fl[0]))
            if root[2] < -0.1:
                fl[2] = -0.4
        if back_comb:
            fl = np.array([root[0] * 0.4, -0.05 + up * 0.5, 1.0])
        Ls = L * rng.uniform(0.85, 1.08) * (1.15 if root[2] > 0 else 1.0)
        front = -root[2] > 0.2
        if front and front_len is not None and not back_comb:
            Ls = front_len
            fl = np.array([fl[0] * 0.4 + (0.6 if side_part is not None and root[0] > side_part else
                                         (-0.6 if side_part is not None else 0.0)), -0.2, -1.0])
        st = 0.55 if spike else 0.0
        pts = simulate(root, fl, Ls, OFF + rng.uniform(0.0, 0.025), steps=26, gravity=gravity * (1 - st), drag=0.7,
                       stiff=st)
        if front and front_len is not None and not back_comb:
            cut = 0.3 + rng.uniform(-0.015, 0.015)
            pts = [p for p in pts if p[1] > cut or -p[2] < 0.4] or pts[:2]
        if curl:
            ph = rng.uniform(0, 6.28)
            for i, p in enumerate(pts):
                s = i / len(pts)
                p += np.array([math.sin(s * 30 + ph), 0.3 * math.cos(s * 30 + ph), math.cos(s * 30 + ph)]) * curl * min(1, s * 4)
        if len(pts) >= 3:
            H.add(pts, rng.uniform(0.13, 0.2) * (0.8 if spike else 1.0), 0.06, _outward, taper=0.9 if spike else 0.65)


STYLES = ("long_bangs", "long_wavy", "long_side", "high_pony", "low_pony", "twin_tails", "top_bun", "bob_girl",
          "bob_bangs", "braid_side", "curly_long", "half_up", "shaggy", "side_part", "swept_back", "spiky", "curly_short",
          "buzz", "messy_kid", "mop_kid", "wavy_short", "undercut")


def hair(style, seed=1):
    if style not in STYLES:
        return N.hair(style, seed)
    H = Hair(seed)
    rng = H.rng
    if style in ("long_bangs", "long_wavy", "long_side", "curly_long", "half_up", "bob_girl", "bob_bangs",
                 "braid_side"):
        H.cap(OFF * 0.8, front_line=0.3, back_low=-0.42, side_low=0.0)
        L = {"long_bangs": 2.3, "long_wavy": 2.1, "long_side": 2.2, "curly_long": 1.8, "half_up": 2.0,
             "bob_girl": 1.05, "bob_bangs": 1.0, "braid_side": 1.0}[style]
        wave = {"long_wavy": 0.05, "curly_long": 0.02, "half_up": 0.02}.get(style, 0.012)
        curl = 0.02 if style == "curly_long" else 0.0
        part = {"long_side": 0.22, "bob_girl": 0.12}.get(style, 0.04)
        bangs = style in ("long_bangs", "bob_bangs")
        _loose(H, rng, 120, L, part_x=part, wave=wave, curl=curl, skip_front=bangs)
        if bangs:
            _bangs(H, rng, n=18, cut=0.3, width=0.12)
        if style == "half_up":                                  # 윗머리만 뒤에서 작게 묶음
            t = (0.0, 0.35, 0.64)
            _tie_band(H, t, 0.07)
            _tail(H, t, 0.7, n=12, spread=0.07, back=0.06, rng=rng)
        if style == "braid_side":                               # 옆으로 내린 땋은 머리
            t = np.array([0.42, -0.35, -0.3])
            for k in range(3):
                c = []
                for s in np.linspace(0, 1, 40):
                    ph = s * 18 + k * 2.09
                    c.append(t + np.array([0.05 * math.sin(ph) + 0.04 * s, -1.2 * s, -0.12 * s + 0.05 * math.cos(ph)]))
                H.add(c, 0.13 * (1 - 0.3 * 0), 0.1, lambda c_: np.array([0.3, 0, -1.0]), taper=0.4)
            _tie_band(H, t + np.array([0.04, -1.2, -0.12]), 0.06, normal=(0.3, 0, -1.0))
    elif style in ("high_pony", "low_pony", "twin_tails", "top_bun"):
        H.cap(OFF * 0.8, front_line=0.32, back_low=-0.4, side_low=0.0)
        if style == "high_pony":
            t = (0.0, 0.42, 0.64)
            _gathered(H, rng, 90, t)
            _tail(H, t, 1.35, n=26, spread=0.11, back=0.22, swing=0.08, rng=rng)
            _tie_band(H, t)
        elif style == "low_pony":
            t = (0.0, -0.3, 0.64)
            _gathered(H, rng, 90, t)
            _tail(H, t, 1.2, n=22, spread=0.08, back=0.14, rng=rng)
            _tie_band(H, t)
        elif style == "twin_tails":
            ts = [(-0.62, 0.15, 0.2), (0.62, 0.15, 0.2)]
            _gathered(H, rng, 100, ts)
            for t, sw in zip(ts, (-0.12, 0.12)):
                _tail(H, t, 1.1, n=20, spread=0.09, back=0.05, swing=sw * 2.2, rng=rng)
                _tie_band(H, t, 0.08, normal=(math.copysign(1, t[0]), 0, 0.3))
        else:
            t = (0.0, 0.66, 0.22)
            _gathered(H, rng, 90, t)
            t = np.array(t)
            for k in range(18):                                 # 정수리 똥머리
                a = 2 * math.pi * k / 18
                c = [t + np.array([math.cos(a + s * 5) * 0.2 * (1 - s * 0.5), 0.1 + s * 0.22 + math.sin(a + s * 5) * 0.03,
                                   math.sin(a + s * 5) * 0.2 * (1 - s * 0.5)]) for s in np.linspace(0, 1, 16)]
                H.add(c, 0.13, 0.09, lambda c_: np.array([0, 1.0, 0]), taper=0.5)
        _bangs(H, rng, n=12, cut=0.32, width=0.11, wisp=1.0, length=0.55) if style == "twin_tails" else None
        for sx in (-1, 1):                                       # 잔머리
            root = on_surface(np.array([sx * 0.62, 0.42, -0.5]), OFF)
            H.add(simulate(root, (sx * 0.2, -1, 0.0), 0.5, OFF + 0.005, steps=20, gravity=2.0), 0.05, 0.02, _outward, taper=0.8)
    else:
        front = {"shaggy": 0.3, "side_part": 0.4, "swept_back": 0.45, "spiky": 0.42, "curly_short": 0.38, "buzz": 0.42,
                 "messy_kid": 0.3, "mop_kid": 0.28, "wavy_short": 0.34, "undercut": 0.42}[style]
        H.cap(OFF * (0.55 if style == "buzz" else 0.8), front_line=front,
              back_low={"shaggy": -0.42, "mop_kid": -0.38, "buzz": -0.15, "undercut": 0.0}.get(style, -0.25),
              side_low={"undercut": 0.25, "buzz": -0.05}.get(style, -0.05))
        if style == "shaggy":
            _short(H, rng, 100, 1.1, gravity=3.0, front_len=0.66)
        elif style == "side_part":
            _short(H, rng, 80, 0.7, side_part=0.25, gravity=2.0, front_len=0.55)
        elif style == "swept_back":
            _short(H, rng, 90, 0.6, back_comb=True, up=0.0, gravity=2.8)
        elif style == "spiky":
            _short(H, rng, 90, 0.5, up=1.3, spike=1.0, gravity=1.0)
        elif style == "curly_short":
            _short(H, rng, 120, 0.5, curl=0.028, gravity=1.8, up=0.2)
        elif style == "buzz":
            _short(H, rng, 60, 0.22, gravity=4.0)
        elif style == "messy_kid":
            _short(H, rng, 100, 0.85, gravity=2.8, front_len=0.6, up=0.1)
        elif style == "mop_kid":
            _short(H, rng, 100, 1.0, gravity=3.6, front_len=0.66)
        elif style == "wavy_short":
            _short(H, rng, 90, 0.85, gravity=2.4, side_part=-0.2, front_len=0.6, curl=0.025)
        elif style == "undercut":
            _short(H, rng, 70, 0.75, up=0.6, gravity=1.4, side_part=0.2)
    return H.mesh()
