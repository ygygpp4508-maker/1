# -*- coding: utf-8 -*-
"""kk_arena: 산꼭대기 결투장 (38편 engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5). 빈 무대 [-8..8, -6..16]
- 가운데 (0,5), 반지름 17 의 둥근 구릿빛 흙바닥. 뒤와 옆을 네 단 나무 관중석이 반원보다 조금 넓게 감쌈 (첫 단 바닥 z 2.2, 단마다 1.6 높아짐).
- 큰 북 둘 (4.4,-9.4), (-4.4,-9.4). 관중석 뒤에 주홍·남색 깃발. 뒤로 뾰족한 봉우리와 구름.
- 앞쪽(반대 샷)은 낮은 나무 울타리와 문기둥, 그 너머 구름 바다와 봉우리.
- 관중은 앉아서 가볍게 들썩임. 룩에 +cheer 를 붙이면 모두 두 팔을 들고 폴짝폴짝, +empty 면 관중 없음.
- 앞줄에 kk_crowd 를 더 놓으려면 (0,-7.4,0).
룩: kk_arena_day, kk_arena_dark, kk_arena_gold
"""
import math

import kk_kitb as J

F, K, W, A, P, S = J.F, J.K, J.W, J.A, J.P, J.S
CY, R0 = 5.0, 17.0
A1 = 104.0                                                                 # 관중석이 감싸는 반각 (도, 뒤가 0)
pt = lambda r, a: (r * math.sin(math.radians(a)), CY - r * math.cos(math.radians(a)))      # noqa: E731


def floor(t):
    def mk(nm):
        n = K.Nodes(nm, 0.95, 0.05)
        mm = n.math
        r = lambda v, a, b: F.D.ramp01(n, v, a, b)                                             # noqa: E731
        col = n.mix(0.5, n.blotch("#d08c5c", "#bf7a4c", 0.07), n.blotch("#cb8656", "#d89868", 0.025))
        dy = mm("SUBTRACT", n.y, CY)
        d = mm("SQRT", mm("ADD", mm("MULTIPLY", n.x, n.x), mm("MULTIPLY", dy, dy)))
        for a, b, c in ((10.9, 11.5, "#e8b684"),):                                                # 굵은 결투 원
            f = mm("MULTIPLY", r(d, a - 0.08, a + 0.08), r(d, b + 0.08, b - 0.08))
            col = n.mix(mm("MULTIPLY", f, 0.75), col, c)
        col = n.mix(r(d, 26.0, 33.0), col, "#8fae5c")
        return n.done(col)
    return K.cached("kk_b_afl", mk)


def ground(t):
    prof = [(0.05, 0.0)] + [(3.0 * i, 0.0) for i in range(1, 11)] + [(33.0, -0.3), (36.0, -2.0), (39.0, -7.0), (42.0, -18.0), (45.0, -40.0)]
    B, n = K.SB("kk_b_agr"), 96
    K.loft(B, [[(r * math.cos(J.TAU * i / n), CY + r * math.sin(J.TAU * i / n), z) for i in range(n)][::-1] for r, z in prof], floor(t))
    B.build()


def arc(B, r0, r1, z0, z1, a0, a1, m, e=0.05, n=None):
    """둥근 띠 모양 나무 (모서리 살짝 깎음)."""
    n = n or max(4, int(abs(a1 - a0) / 2.5))
    sec = ((r0, z0), (r1, z0), (r1, z1 - e), (r1 - e, z1), (r0 + e, z1), (r0, z1 - e))
    K.loft(B, [[(*pt(r, a0 + (a1 - a0) * i / n), z) for r, z in sec[::-1]] for i in range(n + 1)], m)


def stands(lk, rng):
    w = [P(c, 0.82, 0.1) for c in ("#b07848", "#a46c40", "#ba8452")]
    dk, rail = P("#7a4c34", 0.8, 0.1), P("#8f5a3a", 0.75, 0.14)
    B = K.SB("kk_b_st")
    spots, q = [], 0
    for i in range(4):
        r, z = R0 + 2.3 * i, 2.2 + 1.6 * i
        arc(B, r, r + 2.5, z - 1.9 if i else -0.4, z, -A1, A1, w[i % 3])
        arc(B, r - 0.12, r + 0.34, z - 0.34, z + 0.1, -A1 - 0.3, A1 + 0.3, dk)               # 단 앞 굵은 테
        n = int(math.radians(2 * A1 - 8) * (r + 1.3) / 2.25)
        for k in range(n):
            a = -A1 + 4 + (2 * A1 - 8) * (k + 0.5 * (i % 2) + 0.25) / n
            x, y = pt(r + 1.35 + rng.uniform(-0.12, 0.12), a + rng.uniform(-0.5, 0.5))
            spots.append((x, y, z + 0.45, a, rng.uniform(0.94, 1.1), q))                       # 가운데를 봄
            q += 1
    arc(B, R0 + 9.3, R0 + 9.8, -0.5, 9.0, -A1, A1, w[1])                                       # 맨 뒤 난간 벽
    arc(B, R0 + 9.15, R0 + 9.95, 8.9, 9.3, -A1 - 0.2, A1 + 0.2, dk)
    for a in range(-100, 101, 10):                                                             # 앞 벽 기둥
        x, y = pt(R0 - 0.06, a)
        K.cyl(B, (x, y, -0.3), (0, 0, 1), 0.26, 2.62, dk, sides=18)
    for s in (-1, 1):                                                                          # 양 끝 막음 벽
        for i in range(4):
            r, z = R0 + 2.3 * i, 2.2 + 1.6 * i
            arc(B, r - 0.2, r + 2.6, -0.4, z + 0.5, s * (A1 - 0.1), s * (A1 + 1.4), rail, n=2)
    A.done(B, 35)
    if not lk.get("empty"):
        J.crowd("kk_b_cr", spots, bool(lk.get("cheer")), 0.6 if lk.get("cheer") else 0.1)
    return len(spots)


def build(rng, lk):
    t = lk.get("kk", "day")
    ground(t)
    stands(lk, rng)
    J.drum("kk_b_dr0", 4.4, -9.4, 0.0, -8.0, 1.0)
    J.drum("kk_b_dr1", -4.4, -9.4, 0.0, 8.0, 1.0)
    red, navy, cr = "#e2512f", "#33508c", "#f8e2b0"
    for i, a in enumerate((-84, -63, -44, -27, -9.5, 9.5, 27, 44, 63, 84)):
        x, y = pt(R0 + 10.6, a)
        J.banner("kk_b_fl%d" % i, x, y, 0.0, a, 17.5 + 1.2 * (i % 2), (red, navy)[i % 2], cr, 1.1 * i)
    # ---------------- 앞쪽 울타리와 문기둥 (반대 샷)
    B = K.SB("kk_b_fence")
    wd, wd2 = P("#a06a42", 0.8, 0.1), P("#8f5a3a", 0.8, 0.1)
    for s in (-1, 1):
        ang = [s * (110 + 7.4 * k) for k in range(8)]
        for a in ang:
            x, y = pt(R0 + 1.6, a)
            K.capsule(B, (x, y, -0.3), (x, y, 2.3), 0.27, wd, 16)
        for z in (0.95, 1.8):
            arc(B, R0 + 1.45, R0 + 1.75, z - 0.17, z + 0.17, ang[0], ang[-1], wd2)
        x, y = pt(R0 + 1.6, s * 166.5)
        K.cyl(B, (x, y, -0.3), (0, 0, 1), 0.5, 7.6, P("#c8452e", 0.7, 0.18), sides=28)
        K.ball(B, (x, y, 7.4), 0.66, 0.66, 0.5, P("#e0ae4c", 0.5, 0.35), 26, 16)
    A.done(B, 40)
    rng2 = __import__("random").Random(5)
    for i, (r, a, s) in enumerate(((27.0, 128, 1.1), (28.5, 153, 1.25), (27.0, -133, 1.2), (28.0, -156, 1.0))):
        J.pine("kk_b_apn%d" % i, *pt(r, a), 0.0, s, rng2, 0.7 if i % 2 else -0.7)
    # ---------------- 봉우리와 구름
    rk = J.rockmat(t)
    for i, (x, y, top, R) in enumerate(((-19.0, -150.0, 50.0, 17.0), (17.0, -175.0, 70.0, 21.0), (37.0, -150.0, 46.0, 16.0), (-44.0, -190.0, 72.0, 24.0), (-3.0, -240.0, 62.0, 26.0), (72.0, -200.0, 70.0, 26.0), (-84.0, -160.0, 58.0, 24.0),
                                        (-130.0, -60.0, 66.0, 28.0), (130.0, -40.0, 60.0, 28.0), (-120.0, 60.0, 54.0, 26.0), (125.0, 70.0, 60.0, 26.0),
                                        (-24.0, 170.0, 40.0, 24.0), (22.0, 200.0, 56.0, 28.0), (62.0, 170.0, 44.0, 24.0), (-70.0, 200.0, 58.0, 28.0))):
        J.peak("kk_b_pk%d" % i, x, y, -45.0, top, R * 1.25, 1.7 * i + 0.6, rk)
    J.clouds("kk_b_cl", [(-30.0, -170.0, 27.0, 9.0), (6.0, -145.0, 24.0, 8.0), (34.0, -185.0, 36.0, 10.0), (-120.0, -640.0, 200.0, 38.0), (110.0, -680.0, 260.0, 42.0), (30.0, -700.0, 330.0, 36.0),
                         (-330.0, -520.0, 230.0, 46.0), (340.0, -540.0, 240.0, 46.0), (120.0, 640.0, 200.0, 42.0), (-130.0, 660.0, 260.0, 44.0)], t, rng)
    J.sea_of_clouds("kk_b_sea", [(x, y, -13.0 + 2.0 * math.sin(x * 0.7 + y), 20.0) for y in (78.0, 106.0, 140.0, 180.0) for x in range(-150, 151, 50)] +
                    [(x, y, -16.0, 24.0) for y in (-80.0, -120.0) for x in range(-150, 151, 60)] + [(s * x, y, -15.0, 24.0) for s in (-1, 1) for x in (72.0, 108.0) for y in (-30.0, 20.0, 60.0)], t, rng)
    K.front_fill({"day": "#fff2e0", "dark": "#e6e8fb", "gold": "#ffe8c8"}[t], {"day": 0.42, "dark": 1.05, "gold": 0.55}[t])
