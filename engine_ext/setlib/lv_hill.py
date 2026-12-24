# -*- coding: utf-8 -*-
"""lv_hill: 마을 밖 언덕 꼭대기, 큰 나무 한 그루 (32편 engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5). 빈 무대 [-8..8, -3..16]
- 화면 왼쪽 뒤: 큰 나무 줄기 (5.6,-8.4), 수관은 z 9.5 위로 무대 위까지 덮음. 가지에 나무 그네 (0.6,-7.6), 옆에 돌과 꽃.
- y -13 부터 땅이 내려가고, 아래 골짜기 (y -62 .. -120) 에 마을 지붕들과 풍차가 보임. 그 뒤 겹겹 언덕, 먼 산 위 작은 검은 마왕성.
- 반대쪽(y 24 뒤)은 풀 언덕과 나무.
룩: lv_hill_day (맑은 낮), lv_hill_sun (황금빛 노을).
"""
import math

import lv_kita as W

K, P = W.K, W.P
TREE = (5.6, -8.4)


def h(x, y):
    a = -W.ease(-13.0, -46.0, y) * 13.0 + W.ease(-52.0, -128.0, y) * 9.5
    b = W.ease(22.0, 60.0, y) * 6.0 - W.ease(66.0, 120.0, y) * 10.0
    s = -W.ease(16.0, 60.0, abs(x)) * 6.0 * (1.0 - W.ease(-30.0, -50.0, y))
    k = min(1.0, W.ease(-12.0, -22.0, y) + W.ease(20.0, 30.0, y) + W.ease(14.0, 26.0, abs(x)))
    return a + b + s + 0.55 * k * math.sin(x * 0.19 + 0.5) * math.sin(y * 0.16)


def bigtree(sun, rng):
    x, y = TREE
    tr = P("lv_bigtrunk", "#8f6040", 0.92)
    B = K.SB("lv_bigt")
    W.tube(B, [(x, y, -1.0), (x + 0.1, y, 1.5), (x - 0.25, y, 4.2), (x + 0.1, y, 7.0), (x - 0.3, y - 0.2, 10.0)], 1.35, tr, 28, 6)
    for a in (0.2, 1.25, 2.3, 3.3, 4.3, 5.4):                                             # 뿌리
        W.tube(B, [(x + 0.5 * math.cos(a), y + 0.5 * math.sin(a), 1.7), (x + 1.45 * math.cos(a), y + 1.45 * math.sin(a), 0.62), (x + 2.7 * math.cos(a + 0.15), y + 2.7 * math.sin(a + 0.15), -0.25)], 0.52, tr, 16, 6)
    for p in ([(x - 0.1, y, 6.0), (x - 2.6, y + 0.4, 8.0), (x - 6.6, y + 0.9, 9.0)], [(x, y, 6.8), (x + 2.4, y + 0.3, 9.0), (x + 4.8, y + 0.6, 10.8)], [(x, y, 7.4), (x - 1.0, y - 1.8, 9.6), (x - 2.4, y - 3.4, 11.6)]):
        W.tube(B, p, 0.55, tr, 18, 6)
        W.ball(B, p[-1], 0.68, 0.68, 0.68, tr, 24, 14)
    ball = W.ball
    ball(B, (x + 0.55, y + 1.22, 3.5), 0.42, 0.2, 0.56, P("lv_knot", "#6e4630", 0.95), 22, 14)       # 옹이
    B.build()
    c = ("#6d9640", "#8bac48", "#b2c254", "#d6cc66") if sun else ("#4a9446", "#5ba850", "#72ba5a", "#92cc6a")
    ms = [P("lv_big%d" % i, q, 0.95, 0.04) for i, q in enumerate(c)]
    B = K.SB("lv_bigc")
    core = ((x - 0.4, y - 0.4, 13.2, 4.6), (x - 5.0, y + 0.4, 12.0, 3.3), (x + 3.8, y, 13.4, 3.4), (x - 2.4, y - 3.0, 14.6, 3.6), (x - 3.0, y + 1.6, 15.2, 3.4), (x + 1.4, y + 1.2, 16.6, 3.6), (x - 7.4, y + 0.8, 11.4, 2.2), (x + 6.2, y + 0.4, 12.4, 2.3), (x - 0.9, y - 0.6, 18.4, 3.0))
    for i, (a, b, z, r) in enumerate(core):
        ball(B, (a, b, z), r, r * 0.86, r * 0.78, ms[1], 32, 18)
        for k in range(26):
            u = 1 - 1.75 * (k + 0.5) / 26
            t = k * 2.39996 + i
            q = math.sqrt(max(0.0, 1 - u * u))
            p = (a + r * 0.9 * q * math.cos(t), b + r * 0.78 * q * math.sin(t), z + r * 0.7 * u)
            if any(j != i and math.dist(p, core[j][:3]) < core[j][3] * 0.7 for j in range(len(core))):
                continue
            e = r * rng.uniform(0.27, 0.36)
            ball(B, p, e, e, e * 0.85, ms[0] if u < -0.25 else ms[1] if u < 0.2 else ms[2] if u < 0.68 else ms[3], 18, 11)
    B.build()


def swing(x, y, z):
    """굵은 가지에 매단 나무 그네 (48프레임 살랑)."""
    B = K.SB("lv_swing")
    rp, wd = P("lv_rope", "#e0bd80", 0.95), P("lv_cartw", "#b0713e", 0.75, 0.15)
    for s in (-1, 1):
        K.capsule(B, (0.95 * s, 0, 0.0), (0.95 * s, 0, -6.5), 0.085, rp, 12)
        W.torus(B, (0.95 * s, 0, -0.06), 0.76, 0.13, rp, "x", 26, 10)
    W.pillow(B, 0, 0, -6.72, 2.6, 0.9, 0.24, wd, 6, 0.06)
    for o in B.build():
        o.location = (x, y, z)
        W.drive(o, "rotation_euler", "0.09*sin(frame*2*pi/48)", 0)


def build(rng, lk):
    sun = lk.get("lv") == "sun"
    g = ("#93bd50", "#a8cb5c", "#bcd468") if sun else ("#74bf56", "#8acb60", "#a0d86e")
    dirt = ("#eec48a", "#e6b67a", "#cfa468") if sun else ("#e8cc98", "#dfbf88", "#c8b074")
    road = W.smoothpath([(-9.5, 34.0), (-11.0, 20.0), (-10.6, 6.0), (-10.0, -6.0), (-7.0, -16.0), (-1.0, -26.0), (5.0, -38.0), (2.0, -52.0), (-5.0, -64.0), (0.0, -78.0), (4.0, -92.0), (-2.0, -108.0)], 2)
    m = W.lawn("lv_h_lawn", *g, dirt=dirt, paths=[(road, 1.5)])
    K.grid_mesh("lv_h_ground", K.steps((-190.0, -60.0, 10.0), (-60.0, -20.0, 3.0), (-20.0, 20.0, 2.0), (20.0, 60.0, 3.0), (60.0, 190.0, 10.0)),
                K.steps((-170.0, -130.0, 8.0), (-130.0, -10.0, 2.5), (-10.0, 20.0, 3.0), (20.0, 66.0, 3.0), (66.0, 150.0, 10.0)), h, m)
    bigtree(sun, rng)
    swing(0.3, -7.6, 8.85)
    # ---------------- 아래 마을
    H = [W.Stamp("lv_h%d" % i, W.house(i, rx, ry, hh, rh, sun)) for i, (rx, ry, hh, rh) in enumerate(((3.1, 2.6, 4.2, 3.4), (2.7, 2.5, 4.8, 3.6), (3.5, 2.7, 4.0, 3.3)))]
    spots = []
    for r, (y, n, off) in enumerate(((-64.0, 6, 0.0), (-74.0, 7, 4.0), (-84.0, 7, -2.0), (-95.0, 8, 3.0), (-106.0, 8, -1.0), (-118.0, 8, 4.0))):
        for i in range(n):
            x, yy = (i - (n - 1) / 2) * 9.2 + off + rng.uniform(-1.2, 1.2), y + rng.uniform(-2.0, 2.0)
            if min(math.hypot(x - a, yy - b) for a, b in road) < 4.2:
                continue
            spots.append((x, yy))
            H[(i + r) % 3].place(x, yy, h(x, yy) + 0.1, rng.uniform(0.95, 1.12), math.radians(rng.uniform(-22, 22)))
    for s in H:
        s.close()
    W.windmill(-15.0, -90.0, h(-15.0, -90.0), 1.35, sun)
    # ---------------- 나무
    cols = (("#6f9a40", "#8cb04a", "#b4c458") if sun else ("#4f9a48", "#62ad54", "#78bd5e"), ("#86973c", "#a4ab48", "#cfc05a") if sun else ("#5fa85a", "#78bd66", "#94cd74"))
    T = [W.Stamp("lv_t%d" % i, W.tree(i + 3, c)) for i, c in enumerate(cols)] + [W.Stamp("lv_t2", W.poplar(5, (cols[0][1], cols[0][2])))]
    tr = [(-16.5, -17.0), (-19.0, -9.0), (17.5, -14.0), (21.0, -3.0), (-20.0, 6.0), (19.0, 12.0), (-18.5, 20.0), (17.0, 28.0), (-13.0, 38.0), (10.0, 40.0), (1.0, 47.0), (-24.0, 34.0), (26.0, 24.0), (5.0, 33.0), (-6.0, 44.0), (7.0, 55.0), (-3.0, 60.0), (-12.0, 52.0), (14.0, 50.0), (-8.0, 31.0), (20.0, 44.0)]
    for k in range(46):
        x, y = rng.uniform(-44, 44), rng.uniform(-126, -48)
        if all(math.hypot(x - a, y - b) > 5.2 for a, b in spots) and min(math.hypot(x - a, y - b) for a, b in road) > 3.6 and math.hypot(x + 15, y + 90) > 6:
            tr.append((x, y))
    for i, (x, y) in enumerate(tr):
        T[i % 3].place(x, y, h(x, y), rng.uniform(0.85, 1.1), rng.uniform(0, 6.28))
    for s in T:
        s.close()
    # ---------------- 언덕 위 풀, 꽃, 덤불, 돌, 울타리
    BU = [W.Stamp("lv_b%d" % i, W.bush(i, cols[0][:2], c)) for i, c in enumerate((None, "#ff8f8f", "#ffe07a"))]
    for i, (x, y) in enumerate(((11.4, -10.6), (-4.6, -12.8), (13.0, 0.5), (-13.6, -4.0), (12.6, 9.0), (-14.0, 11.0), (2.0, -13.6), (12.2, 19.0), (-14.0, 24.0))):
        BU[i % 3].place(x, y, h(x, y), 0.9, i * 1.3)
    for s in BU:
        s.close()
    fl = ("#ff8f8f", "#ffffff", "#ffc93c", "#c89bff")
    TU = [W.Stamp("lv_g%d" % i, W.tuft(i, (g[0], g[2]))) for i in range(2)]
    FL = [W.Stamp("lv_f%d" % i, W.flowers(i, c, "#ffd24a" if c != "#ffc93c" else "#e8863c")) for i, c in enumerate(fl)]
    n = 0
    for k in range(2000):
        x, y = rng.uniform(-22, 22), rng.uniform(-24, 30)
        if (abs(x) < 8.6 and -3.6 < y < 17.0) or min(math.hypot(x - a, y - b) for a, b in road) < 2.6 or math.hypot(x - TREE[0], y - TREE[1]) < 3.0:
            continue
        n += 1
        if n > 340:
            break
        q = FL[(n // 4) % 4] if n % 5 < 2 else TU[n % 2]
        q.place(x, y, h(x, y), rng.uniform(0.85, 1.25), rng.uniform(-0.5, 0.5), (5.0, x * 0.4) if n % 3 == 0 else None)
    for s in TU + FL:
        s.close()
    B = K.SB("lv_fences")
    W.fence(B, [(-8.2, -10.5), (-5.0, -15.4), (0.0, -16.4), (6.0, -16.0), (12.0, -13.8), (16.0, -8.0)], h, P("lv_fence", "#c08a56", 0.85))
    B.build()
    B = K.SB("lv_rocks")
    rk = P("lv_rock", "#c8b8a0", 0.95)
    for x, y, s in ((9.4, -7.2, 0.9), (-7.4, -7.6, 0.7), (-13.0, 3.0, 0.7), (12.8, 5.0, 0.6), (2.4, -11.6, 0.6)):
        W.rockball(B, x, y, h(x, y), s, rk, rng)
    B.build()
    hl = ((-165.0, 12.0, 8.0, "#b0c060" if sun else "#7cc266", 0.6), (-215.0, 28.0, 12.0, "#c4b468" if sun else "#6cb47a", 2.9), (-280.0, 44.0, 17.0, "#cf9f7c" if sun else "#74b0a2", 4.4))
    W.far(lk, rng, hl, None, (-66.0, -430.0, 104.0, 1.25))
    K.front_fill("#ffe2c4" if sun else "#fff6e6", 0.45)
