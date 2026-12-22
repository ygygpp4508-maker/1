# -*- coding: utf-8 -*-
"""27편 세트C 소품: 거대 민들레·홀씨·전신 거울 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).
gp_snowfall 과 같은 방식으로 kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐진다 (ac_installc.py).

바닥 z=0, 앞 = +y(카메라 쪽), 앞에서 보면 +x 가 화면 왼쪽. 키프레임은 첫 프레임 1 기준 (props 의 delay 로 늦춤).
- ac_dandelion       높이 5.2, 홀씨 공 가운데 (0,0,3.9) 지름 2.6, 홀씨 62개 (굵은 우산 모양)
- ac_dandelion_blow  1→36 홀씨가 화면 왼쪽(+x) 위로 흩날려 사라짐, 줄기는 남음
- ac_dandelion_back  1→36 거꾸로: 홀씨가 돌아와 붙음
- ac_seed            홀씨 하나 (우산 폭 0.9, 원점 = 가운데, 우산이 위)
- ac_seed_fly        1→24 홀씨가 앞(+y) 왼쪽 위에서 둥실둥실 다가와 원점에서 쏙 작아져 사라짐
- ac_mirror          전신 거울 (틀 폭 4.4, 높이 7.6). 유리 대신 안쪽 방 (안 폭 5.2, 깊이 3): 두 번째 인물을 원점에서 y -1.6 에 세움
"""
import math
import random

from mathutils import Vector

import game_props as G
import tw_props as T

TAU = 2 * math.pi
WHITE, CREAM, STALK, SEED = "#ffffff", "#fff6e2", "#e8d9b4", "#8a5f3c"
STEM, STEM2, LEAF, LEAF2 = "#9cc45e", "#86b04c", "#6fae4a", "#8cc460"
BALL, R, N = (0.0, 0.0, 3.9), 1.3, 62


def _parasol(kk, r, z, color, lobes=9, th=0.06, emit=0.16):
    """도톰한 우산: 가운데가 움푹한 물결 접시. 앞뒤 두 겹이라 두께가 있음. 축 +z, 가장자리가 위."""
    seg, rows = lobes * 6, 5
    V, F = [], []

    def ring(t, off):
        o = len(V)
        for j in range(seg):
            a = TAU * j / seg
            rr = r * t * (1.0 - (0.4 * t * t) * (0.5 - 0.5 * math.cos(lobes * a)))
            V.append((rr * math.cos(a), rr * math.sin(a), z + 0.5 * r * t * t + off * (1.0 - 0.55 * t * t)))
        return o
    top = [ring((i + 1) / rows, th / 2) for i in range(rows)]
    bot = [ring((i + 1) / rows, -th / 2) for i in range(rows)]
    ct, cb = len(V), len(V) + 1
    V.extend([(0, 0, z + th / 2), (0, 0, z - th / 2)])
    for j in range(seg):
        j2 = (j + 1) % seg
        F += [(ct, top[0] + j, top[0] + j2), (cb, bot[0] + j2, bot[0] + j)]
        for i in range(rows - 1):
            F += [(top[i] + j, top[i + 1] + j, top[i + 1] + j2, top[i] + j2), (bot[i] + j2, bot[i + 1] + j2, bot[i + 1] + j, bot[i] + j)]
        F.append((top[-1] + j, bot[-1] + j, bot[-1] + j2, top[-1] + j2))
    G._mesh(kk, V, F, color, 0.85, emit)


def _seed(kk, L, r, color, w=0.045):
    """홀씨 하나: 원점에서 +z 로. 아래 씨앗, 굵은 대, 끝에 우산."""
    G._tube(kk, [(0, 0, 0.0), (0, 0, L * 0.12), (0, 0, L * 0.26), (0, 0, L * 0.36)], [w * 0.7, w * 1.9, w * 1.7, w * 0.8], SEED, 12, 0.6)
    G._tube(kk, [(0, 0, L * 0.3), (0, 0, L * 0.7), (0, 0, L + 0.01)], [w, w, w * 1.1], STALK, 10, 0.7)
    _parasol(kk, r, L, color)


def _dirs():
    """피보나치 공 위 고른 방향 (줄기 자리인 맨 아래는 비움)."""
    out, g = [], math.pi * (3 - math.sqrt(5))
    M = N + 3
    for i in range(N):
        z = 1 - 2 * (i + 0.5) / M
        q = math.sqrt(1 - z * z)
        out.append(Vector((q * math.cos(g * i), q * math.sin(g * i), z)))
    return out


def _plant(k):
    """줄기, 꽃받침, 뿌리잎."""
    P = [(0.10 * math.sin(t * 2.6) * (1 - t), 0.05 * math.sin(t * 3.1), -0.05 + 3.6 * t) for t in [i / 14 for i in range(15)]]
    G._tube(k, P, [0.2 - 0.06 * i / 14 for i in range(15)], STEM, 20, 0.6)
    k.sphere(0.34, BALL, STEM2, rough=0.7)
    for j in range(7):                                                        # 젖혀진 꽃받침
        a = TAU * j / 7
        c, s = math.cos(a), math.sin(a)
        G._tube(k, [(0.1 * c, 0.1 * s, 3.62), (0.3 * c, 0.3 * s, 3.56), (0.42 * c, 0.42 * s, 3.34)], [0.1, 0.09, 0.03], STEM2, 10, 0.7)
    for j in range(8):                                                        # 톱니가 굵은 잎
        a = TAU * j / 8 + 0.25
        ln, up = (2.0, 1.5)[j % 2], (0.75, 1.15)[j % 2]
        c, s = math.cos(a), math.sin(a)
        n, V, F = 25, [], []
        for i in range(n):
            t = i / (n - 1)
            saw = 1.0 - 0.36 * (0.5 - 0.5 * math.cos(TAU * 4 * t))
            w = 0.46 * math.sin(math.pi * min(1.0, 0.12 + 0.88 * t)) ** 0.7 * saw * (1 if t < 1 else 0) + 0.02
            d, z = 0.12 + ln * t, 0.06 + up * math.sin(math.pi * (0.06 + 0.8 * t)) - 0.1 * t
            for q, dz in ((-1, 0.10), (0, -0.02), (1, 0.10), (1, 0.02), (0, -0.12), (-1, 0.02)):
                x, y = d, q * w
                V.append((x * c - y * s, x * s + y * c, z + dz * (w / 0.46 if q else 1.0)))
        for i in range(n - 1):
            for e in range(6):
                e2 = (e + 1) % 6
                F.append((6 * i + e, 6 * i + e2, 6 * i + 6 + e2, 6 * i + 6 + e))
        F += [tuple(range(6)), tuple(range(6 * n - 1, 6 * n - 7, -1))]
        G._mesh(k, V, F, (LEAF, LEAF2)[j % 2], 0.75)


def _ball(k, mode):
    """mode None: 그대로 / blow / back."""
    rnd = random.Random(2714)
    for i, d in enumerate(_dirs()):
        q = d.to_track_quat("Z", "Y").to_euler()
        rot = tuple(math.degrees(v) for v in q)
        L, r = R - 0.18 - 0.1 * (i % 2) - 0.04 * (i % 3), 0.33
        p = T._pivot(k, "acseed_%02d" % i, BALL, lambda kk, i=i, L=L, r=r: _seed(kk, L, r, (WHITE, CREAM)[i % 3 == 0]), rot=rot)
        if not mode:
            continue
        # 바람은 -x 쪽에서 붊: 바람이 밀어내는 화면 왼쪽(+x) 위의 홀씨부터 흩어져 떠남
        t0 = 1.5 + 14.0 * max(0.0, min(1.0, 0.5 - 0.3 * d.x - 0.16 * d.z + rnd.uniform(-0.34, 0.34)))
        T1 = min(36.0, t0 + rnd.uniform(19.0, 23.0))
        vx, vy, vz = rnd.uniform(4.0, 11.0), rnd.uniform(-5.0, 2.0), rnd.uniform(1.6, 7.6)
        am, ph, tw = rnd.uniform(0.25, 0.6), rnd.uniform(0, TAU), rnd.uniform(-70, 70)
        loc, rt, sc = [], [], []
        for f in range(1, 37):
            u = max(0.0, (f - t0) / (T1 - t0))
            e = u ** 1.35                                                     # 천천히 떨어져 나와 빨라짐
            w = min(1.0, u * 3.0)
            pos = (BALL[0] + d.x * 0.5 * w * u + vx * e, BALL[1] + d.y * 0.5 * w * u + vy * e + am * 0.5 * w * math.sin(5.0 * u + ph) * u,
                   BALL[2] + d.z * 0.5 * w * u + vz * e + am * w * math.sin(7.0 * u + ph) * u)
            s = 1.0 - max(0.0, min(1.0, (u - 0.72) / 0.28)) ** 2
            s = max(0.0, s)
            g = f if mode == "blow" else 37 - f
            loc.append((g, pos))
            rt.append((g, tuple(v + a * w * u for v, a in zip(rot, (tw * 0.6, tw * 0.5, tw)))))
            sc.append((g, (s, s, s)))
        T._keys(p, "location", sorted(loc), "LINEAR")
        T._keys(p, "rotation_euler", sorted(rt), "LINEAR", deg=True)
        T._keys(p, "scale", sorted(sc), "LINEAR")


def ac_dandelion(k):
    _plant(k)
    _ball(k, None)


def ac_dandelion_blow(k):
    _plant(k)
    _ball(k, "blow")


def ac_dandelion_back(k):
    _plant(k)
    _ball(k, "back")


def _one(kk):
    """폭 0.9 홀씨, 가운데가 원점."""
    T._pivot(kk, "acseed_one", (0, 0, -0.62), lambda q: _seed(q, 1.1, 0.45, WHITE, 0.055))


def ac_seed(k):
    _one(k)


def ac_seed_fly(k):
    p = T._pivot(k, "acseed_fly", (0, 0, 0), _one)
    L, S, A = [], [], []
    for f in range(1, 25):
        u = (f - 1) / 23.0
        e = u * u * (3 - 2 * u)
        w = (1 - e)
        L.append((f, (2.3 * w + 0.28 * math.sin(TAU * 1.1 * u) * w, 2.6 * w, 1.7 * w + 0.3 * math.sin(TAU * 1.5 * u + 0.6) * w)))
        s = 1.0 if u < 0.7 else max(0.0, 1 - ((u - 0.7) / 0.3) ** 1.6)
        S.append((f, (s, s, s)))
        A.append((f, (14 * math.sin(TAU * u) * w, 18 * math.sin(TAU * 1.2 * u + 0.8) * w, 60 * u)))
    T._keys(p, "location", L, "LINEAR")
    T._keys(p, "scale", S, "LINEAR")
    T._keys(p, "rotation_euler", A, "LINEAR", deg=True)


def ac_mirror(k):
    """원점 = 틀 앞면 바로 뒤 바닥 가운데. 틀 앞면 y 0.2. 안쪽 방 x -2.6..2.6, y -3..-0.2 (바깥 껍데기 x ±2.75, y -3.15)."""
    wd, wd2, in_w, in_f = "#a9713f", "#c48a52", "#eef0ec", "#c39a72"
    e = 0.16                                                                  # 안쪽은 스스로 살짝 밝아 어둡지 않음
    HT, OW, OH = 7.6, 4.4, 7.6
    # 안쪽 방 (껍데기 판들: 서로 파묻힘)
    k.box((5.5, 0.15, 7.5), (0, -3.07, 3.8), in_w, rough=0.95, emit=e, bevel=0)
    for s in (-1, 1):
        k.box((0.15, 2.95, 7.5), (s * 2.675, -1.6, 3.8), in_w, rough=0.95, emit=e, bevel=0)
        k.box((1.0, 0.14, 7.5), (s * 2.25, -0.2, 3.8), in_w, rough=0.95, emit=e, bevel=0)    # 앞판 양옆 (틀 뒤에 숨음)
    k.box((5.5, 2.95, 0.15), (0, -1.6, 7.5), in_w, rough=0.95, emit=e, bevel=0)
    k.box((5.5, 0.14, 0.4), (0, -0.21, 7.35), in_w, rough=0.95, emit=e, bevel=0)
    k.box((5.4, 2.95, 0.14), (0, -1.6, 0.03), in_f, rough=0.7, emit=0.05, bevel=0)           # 비친 바닥
    k.box((5.3, 0.14, 0.7), (0, -2.98, 0.4), "#dccfbb", rough=0.7, emit=0.1, bevel=0)        # 비친 걸레받이
    # 나무 틀
    for s in (-1, 1):
        k.box((0.44, 0.42, HT - 0.1), (s * (OW / 2 - 0.22), 0.0, HT / 2 - 0.02), wd, rough=0.55, bevel=0.1)
        k.box((0.2, 0.2, HT - 0.7), (s * (OW / 2 - 0.24), 0.19, HT / 2), wd2, rough=0.55, bevel=0.07)
    k.box((OW + 0.24, 0.52, 0.5), (0, 0.02, OH - 0.25), wd, rough=0.55, bevel=0.12)
    k.box((OW - 0.5, 0.2, 0.2), (0, 0.27, OH - 0.25), wd2, rough=0.55, bevel=0.07)
    k.box((OW + 0.24, 0.56, 0.42), (0, 0.02, 0.21), wd, rough=0.55, bevel=0.12)
    # 유리 느낌: 왼쪽 위와 오른쪽 아래 모서리의 짧고 굵은 빗금 (불투명)
    for (x, z, ln) in ((1.28, 6.35, 0.95), (0.98, 6.35, 0.5), (-1.32, 1.15, 0.8)):
        d = ln / 2 * 0.7071
        G._tube(k, [(x + d, -0.06, z - d), (x + d * 0.9, -0.06, z - d * 0.9), (x - d * 0.9, -0.06, z + d * 0.9), (x - d, -0.06, z + d)], [0.03, 0.07, 0.07, 0.03], WHITE, 12, 0.4, 0.5)


_ALL = (ac_dandelion, ac_dandelion_blow, ac_dandelion_back, ac_seed, ac_seed_fly, ac_mirror)
SIZES = {"ac_dandelion": dict(size=(4.2, 4.2, 5.2)), "ac_dandelion_blow": dict(size=(4.2, 4.2, 5.2)),
         "ac_dandelion_back": dict(size=(4.2, 4.2, 5.2)), "ac_seed": dict(size=(0.9, 0.9, 1.3)),
         "ac_seed_fly": dict(size=(0.9, 0.9, 1.3)), "ac_mirror": dict(size=(4.7, 3.4, 7.6))}
BUILDERS = {f.__name__: G._clean(f) for f in _ALL}
