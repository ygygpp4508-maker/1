# -*- coding: utf-8 -*-
"""mu_fall: 24편 폭포와 둥근 웅덩이 (engine_ext 2026-12, 전부 직접 모델링, 오리지널, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 폭포: y -16, 폭 약 8, 높이 26. 굵은 물줄기 7가닥, 흐름 48프레임 이음매 없는 반복.
- 웅덩이: 가운데 (0,-10.5), 반지름 9.5 x 5.6 (물 면 z -0.3), 둘레에 둥근 돌.
- 풀밭 무대 [-10..10, -4..16] 평평 z=0. 무지개 하나: 폭포 오른쪽(-x) 앞.
- 반대 방향(+y)은 y 27 부터 정글 벽.
룩: mu_fall_day.
"""
import math
import random

from mathutils import Vector, noise

import mu_kitb as U
import sets as S

PX, PY, RX, RY = 0.0, -10.5, 9.5, 5.6
WZ = -0.3


def pool_r(x, y):
    a = math.atan2((y - PY) / RY, (x - PX) / RX)
    return math.hypot((x - PX) / RX, (y - PY) / RY) / (1 + 0.04 * math.sin(3 * a + 1) + 0.03 * math.sin(5 * a))


def ground(x, y):
    z = -1.7 * U.smooth01((1.1 - pool_r(x, y)) / 0.24)
    d = max(0.0, abs(x) - 13.0)
    return z + 0.9 * U.smooth01(d / 10.0) * (1 + 0.4 * math.sin(x * 0.3 + y * 0.2)) + 4.0 * U.smooth01((y - 28.0) / 22.0)


def wall_y(x):
    return -18.6 + 11.0 * U.smooth01((abs(x) - 8.0) / 20.0) + 9.0 * U.smooth01((abs(x) - 24.0) / 22.0)


def cliff():
    """절벽 한 장: 둥글둥글한 바위 기둥과 턱."""
    top = lambda x: 27.5 - 1.9 * (1 - U.smooth01((abs(x) - 3.6) / 1.6)) + 5.0 * U.smooth01((abs(x) - 5.0) / 7.0) + 2.0 * math.sin(x * 0.17 + 1)                      # noqa: E731
    xs = U.steps((-64, -24, 1.6), (-24, 24, 0.8), (24, 64, 1.6))
    N = 72
    v = []
    for j in range(N + 7):
        for x in xs:
            t = min(1.0, j / N)
            H = top(x)
            z = -2.0 + (H + 2.0) * t
            p = Vector((x, 0.0, z))
            col = 1.5 * (0.5 + 0.5 * math.sin(x * 0.62 + 1.6 * noise.noise(Vector((x * 0.1, 3.0, z * 0.07)))))            # 세로 기둥
            q = (z / 7.5 + 0.8 * noise.noise(Vector((x * 0.07, 8.0, 0.0)))) % 1.0
            led = -1.5 * U.smooth01((q - 0.3) / 0.45) * (1 - U.smooth01((q - 0.78) / 0.2))                          # 가로 턱 (앞으로 나온 선반)
            y = wall_y(x) + col - led - 0.09 * z + 1.3 * noise.noise(p * 0.16)
            ch = 1 - U.smooth01((abs(x) - 3.4) / 2.4)                                                           # 폭포 뒤는 오목
            y = y * (1 - ch) + (-19.6 - 0.02 * z) * ch
            if j > N:                                                                                         # 꼭대기는 뒤로 넘어감
                y -= (j - N) * 2.2
                z = H + 0.35 * math.sin((j - N) * 0.8) * (1 - ch)
            v.append((x, y, z))
    n = len(xs)
    f = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(N + 6) for i in range(n - 1)]
    G = U.Geo()
    G.add(v, f, U.strata_mat("mu_cliff", ("#a08c78", "#b8a48c", "#968878"), 5.0, moss="#7fae5a"))
    return U.put(G.mesh("mu_fl_cliff"), 0, 0)


def water_mat(name):
    """떨어지는 물: 길쭉한 흰 결이 아래로 흐름. 높이 13 마다 같은 무늬, 48프레임에 두 칸."""
    n = U.Nodes(name, 0.5, 0.3)
    t = n.nt.nodes.new("ShaderNodeValue")
    U.drive(t.outputs[0], "default_value", "frame/48")
    ph = n.math("MULTIPLY", n.math("ADD", n.math("DIVIDE", n.z, 13.0), n.math("MULTIPLY", t.outputs[0], 2.0)), 2 * math.pi)
    cv = n.nt.nodes.new("ShaderNodeCombineXYZ")                          # 높이를 원 둘레로 감은 노이즈: 위아래로 이음매 없음
    for i, q in enumerate((n.math("MULTIPLY", n.x, 1.7), n.math("MULTIPLY", n.math("COSINE", ph), 0.42), n.math("MULTIPLY", n.math("SINE", ph), 0.42))):
        n.nt.links.new(q, cv.inputs[i])
    s = U.noise01(n, 1.0, cv.outputs[0], 0.6)
    col = n.mix(U.ramp01(n, s, 0.34, 0.5), "#6cc4ea", "#b4e6f8")
    col = n.mix(U.ramp01(n, s, 0.5, 0.62), col, "#ffffff")
    return n.done(n.mix(U.ramp01(n, n.z, 3.2, 0.2), col, "#ffffff"))


def fall(rng):
    """굵은 물줄기 가닥: 절벽 끝에서 넘어와 둥글게 떨어짐. 가닥끼리는 서로 파묻힘 (앞뒤 깊이가 다름)."""
    G = U.Geo()
    m = U.cached("mu_fl_water", water_mat)
    for k, (x, w, dy, dz) in enumerate(((-3.3, 0.95, -0.35, -0.3), (-2.2, 1.15, 0.3, 0.1), (-1.0, 1.0, -0.15, 0.0), (0.15, 1.3, 0.55, 0.2), (1.4, 1.05, 0.0, 0.05),
                                         (2.4, 1.1, 0.35, 0.1), (3.4, 0.9, -0.3, -0.25))):
        path = [(-36.0, 26.0), (-28.0, 26.0), (-22.0, 26.0), (-20.0, 25.9), (-18.7, 25.5), (-17.7, 24.6), (-17.1, 23.2), (-16.7, 21.0)]
        path += [(-16.6 + 0.5 * i / 14, 19.6 - 21.2 * i / 14) for i in range(15)]
        rows, seg = [], 20
        for i, (y, z) in enumerate(path):
            a, b = path[max(0, i - 1)], path[min(len(path) - 1, i + 1)]
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            ny, nz = -(b[1] - a[1]) / L, (b[0] - a[0]) / L                                                     # 흐름에 수직 (바깥쪽)
            fall_t = max(0.0, (24.0 - z) / 24.0)
            ww = w * (1 + 0.28 * fall_t)
            th = 0.62 + 0.15 * fall_t
            xx = x * (1 + 0.1 * fall_t) + 0.1 * math.sin(z * 0.3 + k)
            for j in range(seg):
                t = 2 * math.pi * j / seg
                o = dy + th * math.sin(t)
                rows.append((xx + ww * math.cos(t), y + ny * o, z + dz + nz * o))
        fs = [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(len(path) - 1) for j in range(seg)]
        G.add(rows, fs, m)
    U.put(G.mesh("mu_fl_fall"), 0, 0, shadow=False)


def pool():
    n = U.Nodes("mu_fl_pool", 0.22, 0.5)
    t = n.nt.nodes.new("ShaderNodeValue")
    U.drive(t.outputs[0], "default_value", "frame/48")
    dx, dy = n.math("SUBTRACT", n.x, 0.0), n.math("MULTIPLY", n.math("SUBTRACT", n.y, -15.6), 1.35)
    r = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", dx, dx), n.math("MULTIPLY", dy, dy)))
    r2 = n.math("ADD", r, n.math("MULTIPLY", U.noise01(n, 0.3), 2.4))
    col = n.mix(U.ramp01(n, r2, 5.0, 13.5), "#7fe0e6", "#2fa9c4")
    w = n.math("SINE", n.math("MULTIPLY", n.math("SUBTRACT", n.math("DIVIDE", r2, 3.0), n.math("MULTIPLY", t.outputs[0], 2.0)), 2 * math.pi))
    ring = n.math("MULTIPLY", U.ramp01(n, w, 0.62, 0.92), U.ramp01(n, r, 15.0, 7.0))
    col = n.mix(n.math("MULTIPLY", ring, 0.7), col, "#dcf8fa")                                              # 퍼져 나가는 굵은 물결
    col = n.mix(U.ramp01(n, r2, 6.4, 4.9), col, "#ffffff")                                                  # 폭포 발치 거품
    U.grid_mesh("mu_fl_poolw", U.steps((-13, 13, 1.0)), U.steps((-19, -3.4, 1.0)), lambda x, y: WZ, n.done(col))


def rainbow(cx, y, cz, R, w):
    """굵은 다섯 띠 (띠끼리 모서리만 맞닿은 한 장)."""
    G = U.Geo()
    n = 80
    for i, c in enumerate(("#ffb0ac", "#ffd6a4", "#fff4b8", "#bcecc4", "#b4dcfa")):
        vs = []
        for k in range(n + 1):
            a = math.pi * (-0.06 + 1.12 * k / n)
            for r in (R - i * w, R - (i + 1) * w):
                vs.append((cx + r * math.cos(a), y, cz + r * math.sin(a)))
        G.add(vs, [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(n)], U.glow(c, 1.0))
    U.put(G.mesh("mu_fl_rainbow"), 0, 0, shadow=False)


def build(rng, lk):
    rng = random.Random(2402)
    F = U.flora(rng)

    def floor(name):
        n = U.Nodes(name, 0.95, 0.08)
        g = n.blotch("#6cb84e", "#8ccc5c", 0.1)
        sand = U.ramp01(n, n.z, -0.06, -0.3)
        return n.done(n.mix(sand, g, "#d8c496"))
    U.grid_mesh("mu_fl_ground", U.steps((-240, -60, 20), (-60, -14, 2.0), (-14, 14, 0.5), (14, 60, 2.0), (60, 240, 20)),
                U.steps((-22, -3, 0.5), (-3, 60, 2.0), (60, 240, 20)), ground, U.cached("mu_fl_floor", floor))
    cliff()
    fall(rng)
    pool()
    # ---------------- 폭포 발치 거품
    pts = [(-4.6 + 9.2 * k / 8 + rng.uniform(-0.2, 0.2), -15.0 + rng.uniform(-0.2, 0.3), WZ, rng.uniform(0.95, 1.35)) for k in range(9)]
    pts += [(-3.8 + 7.6 * k / 6 + rng.uniform(-0.3, 0.3), -13.9 + rng.uniform(-0.2, 0.3), WZ - 0.05, rng.uniform(0.55, 0.85)) for k in range(7)]
    U.foam_balls(pts, rng)
    # ---------------- 웅덩이 둘레 돌
    B = U.SB("mu_fl_rock")
    rk = U.strata_mat("mu_rock_moss", ("#8c9088", "#a0a498", "#7c847c"), 3.2, moss="#6aa84e")
    for k in range(26):
        a = 2 * math.pi * k / 26 + rng.uniform(-0.05, 0.05)
        x, y = PX + RX * 1.05 * math.cos(a), PY + RY * 1.07 * math.sin(a)
        if y < -14.6 and abs(x) < 5.5:
            continue
        s = rng.uniform(0.55, 0.8) if y > -7.5 else rng.uniform(0.9, 1.4)
        U.rock(B, x, y, -0.3 if y > -7.5 else 0.0, s, rk, rng, n=2)
    for (x, y, s) in ((-12.4, -8.0, 2.0), (12.6, -7.0, 1.8), (-12.6, 4.0, 1.1), (12.8, 9.0, 1.2), (-7.2, -17.0, 2.4), (7.4, -17.0, 2.6)):
        U.rock(B, x, y, 0.1, s, rk, rng)
    B.build()
    # ---------------- 절벽 위·턱·옆 초록
    for x in range(-60, 61, 4):
        if abs(x) > 5:
            U.bush(F, x + rng.uniform(-1, 1), wall_y(x) - 4.5, rng.uniform(2.2, 3.0), rng, 31.0, shadow=False)
            if x % 8 == 0:
                U.put(F["tree"][rng.randrange(3)], x, wall_y(x) - 9.0, 24.0, rng.uniform(0, 6.28), 0.7)
                U.canopy(F, x, wall_y(x) - 9.0, 39.0 + rng.uniform(-2, 2), 4.4, rng)
    # 물이 시작되는 뒤쪽: 숲으로 막음 (잎 사이로 하늘 조각이 안 보이게 두 겹 + 속을 채운 덩어리)
    for (y, z, s, xs) in ((-39.0, 28.0, 4.4, (-9, -4.5, 0, 4.5, 9)), (-42.0, 34.0, 5.4, (-12, -6, 0, 6, 12)), (-46.0, 41.0, 6.4, (-14, -7, 0, 7, 14)), (-50.0, 49.0, 7.4, (-16, -8, 0, 8, 16))):
        for x in xs:
            U.put(F["far"][rng.randrange(3)], x, y, z, rng.uniform(0, 6.28), s, False)
    for sd in (1, -1):
        for (x, z, s) in ((6.6, 22.0, 1.3), (8.4, 12.5, 1.5), (13.0, 18.5, 1.8), (12.0, 7.0, 1.6), (17.5, 11.0, 2.0), (20.0, 21.0, 2.1)):   # 턱에 붙은 수풀
            U.bush(F, sd * x, wall_y(x) + 0.9 - 0.09 * z, s, rng, z, shadow=False)
        for (x, y, s) in ((13.6, -3.5, 1.0), (14.4, 2.0, 1.05), (13.8, 8.0, 0.95), (14.6, 14.0, 1.0), (14.0, 20.0, 1.0), (11.6, -11.0, 1.0)):
            U.put(F["flower" if y in (2.0, 14.0) else "taro"][rng.randrange(3)], sd * x, y, ground(x, y), rng.uniform(0, 6.28), s)
        for (x, y) in ((17.5, -2.0), (18.5, 7.0), (17.8, 16.0)):
            U.put(F["banana"][rng.randrange(3)], sd * x, y, ground(x, y), rng.uniform(0, 6.28), 1.1)
        for y in range(-4, 30, 6):
            U.bush(F, sd * (22.0 + rng.uniform(-1, 1)), y, rng.uniform(2.4, 3.2), rng, 0.6)
        for i, y in enumerate((-1.0, 10.0, 21.0)):
            x = sd * (20.0 + 2.5 * (i % 2))
            U.put(F["tree"][i], x, y, 0.4, rng.uniform(0, 6.28), 1.05)
            U.canopy(F, x, y, 19.0 + rng.uniform(-1, 2), 4.4, rng)
        for (dx, z, s) in ((28, 2.0, 4.6), (32, 9.0, 5.4), (37, 17.0, 6.6), (43, 26.0, 7.4)):
            for y in range(-2, 50, 8):
                U.put(F["far"][rng.randrange(3)], sd * (dx + rng.uniform(-1, 1)), y + rng.uniform(-1.5, 1.5), z, rng.uniform(0, 6.28), s, False)
        U.put(U.vine_swag("mu_fl_vine%d" % sd, rng, (sd * 6.4, -16.6, 25.5), (sd * 7.4, -15.4, 10.0), 0.0, r=0.2, step=2, L=1.3, wig=0.7), 0, 0, 0, shadow=False)
    # ---------------- 반대 방향: 정글 벽
    for (y, z, s) in ((31, 1.6, 4.2), (37, 7.5, 5.4), (44, 15.0, 6.6), (53, 24.0, 7.8)):
        for x in range(-42, 43, 7):
            U.put(F["far"][rng.randrange(3)], x + rng.uniform(-1.5, 1.5), y + rng.uniform(-1, 1), z + rng.uniform(-0.8, 0.8), rng.uniform(0, 6.28), s, False)
    for i, x in enumerate((-13.0, -5.0, 4.5, 12.0)):
        U.put(F["taro"][i], x, 26.8, 0.0, i, 1.1)
        U.put(F["tree"][i % 3], x + 2.5, 29.5, 0.0, i * 2.0, 1.0)
        U.canopy(F, x + 2.5, 29.5, 19.5, 4.0, rng)
    rainbow(-9.2, -13.2, -0.6, 8.6, 0.42)
