# -*- coding: utf-8 -*-
"""mu_cave: 24편 산 위 동굴, 안쪽에서 입구를 바라봄 (engine_ext 2026-12, 전부 직접 모델링, 오리지널, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 입구: y=-9, 둥근 아치 폭 16 높이 13. 바닥 끝은 가운데가 y -8.2 (밖 바다가 잘 내려다보이게).
- 바닥 [-10..10, -7..14] 평평 z=0. 옆벽 |x| 약 12.5, 천장 약 15, 굴은 y 40 까지 이어지고 막힘.
- 바다: z=-14, y -24 부터 수평선까지. 물결 48프레임 반복. 뗏목 (0,-60,-13.6) 을 가리는 것 없음.
룩: mu_cave_dusk (기본) / mu_cave_storm.
"""
import math
import random

from mathutils import Vector, noise

import mu_kitb as U
import sets as S

SEA = -14.0


def section(y):
    """굴 단면 (반폭, 높이)."""
    t = U.smooth01((y + 9.0) / 9.0)
    e = U.smooth01((y - 26.0) / 16.0)
    return (8.0 + 4.8 * t) * (1 - 0.72 * e), (13.0 + 2.6 * t) * (1 - 0.66 * e)


def shell_pt(u, y, rough):
    """u 0..1: +x 바닥 -> 천장 -> -x 바닥."""
    w, h = section(y)
    a = math.pi * u
    c, s = math.cos(a), math.sin(a)
    x, z = w * math.copysign(abs(c) ** 0.8, c), h * abs(s) ** 0.8
    p = Vector((x, y, z))
    n = noise.noise(p * 0.17) * 1.7 + noise.noise(p * 0.42 + Vector((5, 1, 9))) * 0.8
    n = n * rough + 0.35 * rough
    return (x + c * n, y, max(z + s * n, 0.0) if 0.02 < u < 0.98 else -0.6)


def shell(m):
    ys = U.steps((-9, -4, 0.7), (-4, 42, 1.0))
    N = 60
    P = [[shell_pt(k / N, y, 0.25 + 0.75 * U.smooth01((y + 9) / 5.0)) for k in range(N + 1)] for y in ys]
    out = {}
    for key, k0, k1 in (("left", 0, 17), ("top", 17, 43), ("right", 43, N)):                                # left = +x
        G = U.Geo()
        w = k1 - k0 + 1
        G.add([p for row in P for p in row[k0:k1 + 1]], [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(len(ys) - 1) for i in range(w - 1)], m)
        out[key] = [U.put(G.mesh("mu_cv_" + key), 0, 0)]
    # 끝 막음 (y 42) 과 바깥 절벽 (입구 둘레에서 밖으로)
    G = U.Geo()
    G.add(P[-1] + [(0.0, 43.5, -0.6)], [(i, i + 1, N + 1) for i in range(N)], m)
    rows = [P[0]]
    for r, dy in ((1.12, -0.9), (1.32, -1.3), (1.75, -0.6), (2.4, 0.8), (3.4, 3.5), (5.0, 8.0)):
        row = []
        for k, (x, y, z) in enumerate(P[0]):
            q = Vector((x * r, -9.0 + dy, z * r + (r - 1) * 1.5))
            d = noise.noise(q * 0.14) * 1.8 * min(1.0, (r - 1) * 2)
            row.append((q.x, q.y - d, q.z if 0 < k < N else -0.6))
        rows.append(row)
    n = N + 1
    G.add([p for row in rows for p in row], [(j * n + i + 1, j * n + i, (j + 1) * n + i, (j + 1) * n + i + 1) for j in range(len(rows) - 1) for i in range(N)], m)
    U.put(G.mesh("mu_cv_out"), 0, 0)
    return out


def edge_y(x):
    return -8.2 - 2.2 * U.smooth01((abs(x) - 5.0) / 4.0) - 0.25 * math.sin(x * 0.8 + 0.6)


def floor(m):
    """바닥 한 장 + 앞 낭떠러지."""
    xs = U.steps((-44, -14, 3), (-14, 14, 0.7), (14, 44, 3))
    T = [0.0, 0.02, 0.05, 0.1, 0.16, 0.24, 0.34, 0.46, 0.6, 0.76, 0.9, 1.0]
    v = []
    for t in T[::-1]:
        v += [(x, edge_y(x) + (45.0 - edge_y(x)) * t, 0.0) for x in xs]
    drop = [(-0.18, -0.06), (-0.34, -0.3), (-0.42, -0.8), (0.3, -2.4), (0.5, -5.0), (-0.3, -9.0), (-1.2, -13.0), (-2.4, -19.0)]
    for dy, z in drop:
        v += [(x, edge_y(x) + dy + (0.9 * noise.noise(Vector((x * 0.25, z * 0.25, 2.0))) if z < -1 else 0.0), z) for x in xs]
    n = len(xs)
    R = len(T) + len(drop)
    G = U.Geo()
    G.add(v, [(j * n + i, (j + 1) * n + i, (j + 1) * n + i + 1, j * n + i + 1) for j in range(R - 1) for i in range(n - 1)], m)
    U.put(G.mesh("mu_cv_floor"), 0, 0)


def build(rng, lk):
    rng = random.Random(2403)
    storm = lk.get("cave") == "storm"
    rk = U.strata_mat("mu_cave_rock", ("#8a7468", "#a48c7a", "#806c6c"), 4.6)
    G = shell(rk)

    def fl(name):
        n = U.Nodes(name, 0.92, 0.12)
        return n.done(n.blotch("#a8927e", "#947e70", 0.13))
    floor(U.cached("mu_cave_floor", fl))
    # ---------------- 천장 고드름 바위 (굵게) + 벽 발치 바위
    B = U.Geo()
    for (x, y, r, L) in ((-5.6, 1.0, 1.2, 3.6), (-7.6, 4.6, 1.0, 2.7), (6.6, -0.6, 1.1, 3.1), (4.2, 8.0, 1.4, 4.0), (-2.4, 12.5, 1.2, 3.2), (7.6, 13.0, 1.2, 3.5), (0.6, 21.0, 1.5, 4.0), (-6.0, 20.0, 1.2, 3.5)):
        w, h = section(y)
        zt = h * (1 - min(0.95, abs(x) / w) ** 2.5) ** 0.4 + 1.6
        U.tube(B, [(x + 0.12 * k, y, zt - (L + 1.6) * k / 7) for k in range(8)], lambda t, r=r: r * (1.25 * (1 - t) ** 0.8 + 0.12), rk, 18)
    G["top"].append(U.put(B.mesh("mu_cv_stal"), 0, 0))
    for key, sd in (("left", 1), ("right", -1)):
        B = U.SB("mu_cv_rock_" + key)
        for (x, y, s) in ((11.4, -2.0, 1.5), (12.6, 4.5, 1.9), (12.4, 11.5, 1.5), (12.8, 19.0, 2.1), (11.0, 28.0, 2.0)):
            U.rock(B, sd * x, y + (1.5 if sd < 0 else 0), 0.1, s, rk, rng)
        G[key] += B.build()
    B = U.SB("mu_cv_rock_mouth")
    for (x, y, s) in ((8.6, -8.6, 1.3), (-8.8, -8.4, 1.5), (7.0, -9.6, 0.7), (-7.2, -9.7, 0.65)):
        U.rock(B, x, y, 0.0, s, rk, rng)
    B.build()
    # ---------------- 입구 위 덩굴과 풀 (바깥 테두리에 붙음)
    P = [U.taro("mu_cv_taro%d" % i, rng, i, n=8, L=1.9, W=0.55) for i in range(2)]
    for (x, y, s) in ((8.2, -7.2, 1.0), (-8.4, -6.9, 1.1), (9.6, -5.4, 0.9), (-9.9, -5.0, 0.9)):
        U.put(P[0 if x > 0 else 1], x, y, 0.0, x, s)
    for i, (x, L) in enumerate(((-5.6, 4.2), (-3.9, 2.4), (3.4, 2.0), (5.2, 3.6), (6.4, 5.2))):
        zt = 13.6 * (1 - (abs(x) / 8.2) ** 2.5) ** 0.4 + 0.8
        U.put(U.vine_swag("mu_cv_vine%d" % i, rng, (x, -9.7, zt), (x + 0.3, -9.8, zt - L - 0.8), 0.0, r=0.17, step=3, L=1.0, wig=0.35), 0, 0, 0, shadow=False)
    # ---------------- 바다 (입구 밖 아래)
    cols = ("#8c6cb4", "#7a62ac", "#ffd0c8") if not storm else ("#3c5468", "#33506a", "#a8bcc8")
    U.open_sea("mu_cv_sea_" + ("s" if storm else "d"), SEA, U.steps((-3000, -800, 550), (-800, -220, 40), (-220, -20, 1.8), (-20, 60, 20)), cols, 1.15 if storm else 0.5, 0.62 if storm else 0.36)
    if not storm:
        g = U.SB("mu_cv_sun")
        U.ball(g, (-190.0, -2400.0, 150.0), 105.0, 8.0, 105.0, U.glow("#ffe2b4", 1.6), 64, 32)
        g.build(shadows=False)
    # ---------------- 숨김 (카메라가 벽 밖이면)
    S.cutaway(G["left"], (12.4, 0, 0), (-1, 0, 0))
    S.cutaway(G["right"], (-12.4, 0, 0), (1, 0, 0))
    S.cutaway(G["top"], (0, 0, 14.6), (0, 0, -1))
    # ---------------- 인물용 빛
    U.area((-5.0, 15.0, 9.5), "#ffe6d0" if not storm else "#ffeeda", 1500.0, size=10.0, rot=(math.radians(62), 0.0, math.radians(200)))
    U.area((3.0, 3.0, 11.5), "#e6d8ff" if not storm else "#d8e6ff", 800.0, size=11.0)
    U.area((0.0, -11.0, 8.0), "#ffa8a0" if not storm else "#9cc0e4", 900.0, size=10.0, rot=(math.radians(68), 0.0, 0.0))
    U.area((0.0, 27.0, 9.0), "#d8c0d8" if not storm else "#a8b8d0", 700.0, size=9.0)
