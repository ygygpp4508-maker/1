# -*- coding: utf-8 -*-
"""jj_office: 헌터 협회 협회장 방 (38편 engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5). 빈 무대 [-5..5, -3..14]
- 방: x -9..9, 뒤 벽 y -9, 앞 벽(반대 샷) y 24, 천장 z 11.6.
- 뒤 벽 화면 왼쪽: 커다란 세계 지도 (꾸며 낸 대륙), 가운데 (2.65, z 6.5) 폭 5.8 높이 4.4. 그 아래 낮은 책장, 왼쪽 벽에 키 큰 책장.
- 뒤 벽 화면 오른쪽: 둥근 창 가운데 (-3.1, z 6.2) 반지름 1.8, 밖에 노을과 비행선.
- 협회장 책상: 가운데 (0,-4.6), 폭 5.4 깊이 1.9 윗면 z 2.6 (비어 있음). 의자 (0,-6.7), 앉는 면 1.5, +y 를 봄. 룩에 +nodesk 를 붙이면 책상과 의자가 없음.
- 천장 등: (0, 0.5, 9.0).
룩: jj_office_eve
"""
import math

import jj_kitb as J

F, K, W, A, P, S = J.F, J.K, J.W, J.A, J.P, J.S
X, YB, YF, H = 9.0, -9.0, 24.0, 11.6
WX, WZ, WR = -3.1, 6.2, 1.8
WALL, WOOD, WOOD2, GOLD, CREAM = "#c98f6c", "#7a4a30", "#94603c", "#d2a24c", "#f6e6c8"


def floor_mat(name):
    """넓은 널마루 + 도톰해 보이는 둥근 네모 양탄자 (재질 안의 색)."""
    def mk(nm):
        n = K.Nodes(nm, 0.6, 0.22)
        mm = n.math
        i = mm("FLOOR", mm("DIVIDE", n.x, 1.7))
        a = mm("GREATER_THAN", mm("FLOORED_MODULO", i, 2.0), 0.5)
        col = n.mix(mm("GREATER_THAN", mm("FLOORED_MODULO", i, 3.0), 1.5), n.mix(a, "#a86f46", "#9c653e"), "#b27a4e")
        u, v = mm("DIVIDE", n.x, 6.0), mm("DIVIDE", mm("SUBTRACT", n.y, 4.4), 7.4)
        p4 = lambda q: mm("MULTIPLY", mm("MULTIPLY", q, q), mm("MULTIPLY", q, q))                      # noqa: E731
        r = mm("POWER", mm("ADD", p4(u), p4(v)), 0.25)
        for e, c in ((1.0, "#c99a4a"), (0.955, "#2f6a62"), (0.80, "#e2c488"), (0.765, "#3f8074")):
            col = n.mix(F.D.ramp01(n, r, e + 0.004, e - 0.004), col, c)
        return n.done(col)
    return K.cached(name, mk)


def round_hole(B, m):
    """둥근 창 구멍이 난 벽 조각 (네모 구멍 5x5 자리를 채움)."""
    n, q = 64, 2.5
    pts = []
    for i in range(n):
        a = J.TAU * i / n
        c, s = math.cos(a), math.sin(a)
        k = q / max(abs(c), abs(s))
        pts.append(((WX + WR * c, WZ + WR * s), (WX + k * c, WZ + k * s)))
    vs, fs = B.parts.setdefault(m, ([], []))
    o = len(vs)
    for (a, b) in pts:
        vs += [(b[0], YB, b[1]), (a[0], YB, a[1]), (a[0], YB - 0.6, a[1])]
    for i in range(n):
        p, r = o + 3 * i, o + 3 * ((i + 1) % n)
        fs += [(p, p + 1, r + 1, r), (p + 1, p + 2, r + 2, r + 1)]


def blob(cx, cz, rx, rz, sd, n=54):
    f = lambda a: 1 + 0.17 * math.sin(2 * a + sd) + 0.13 * math.sin(3 * a + 2.3 * sd) + 0.07 * math.sin(5 * a + 4.1 * sd)      # noqa: E731
    return [(cx + rx * f(a) * math.cos(a), cz + rz * f(a) * math.sin(a)) for a in (J.TAU * i / n for i in range(n))]


def world_map(cx, cz, w, h):
    """꾸며 낸 세계 지도: 액자, 옥빛 바다, 도톰한 대륙과 섬, 둥근 핀, 위에 길드 문장."""
    y = YB
    B = K.SB("jj_b_map")
    A.plate(B, (cx, y - 0.05, cz), w + 0.7, h + 0.7, 0.34, P(WOOD, 0.55, 0.3), 0.3, 0.08, "y+")
    A.plate(B, (cx, y + 0.1, cz), w + 0.16, h + 0.16, 0.28, P(GOLD, 0.45, 0.45), 0.2, 0.04, "y+")
    A.plate(B, (cx, y + 0.2, cz), w - 0.16, h - 0.16, 0.26, P("#7fb8ae", 0.85, 0.08), 0.12, 0.03, "y+")
    L = ((2.2, 0.75, 1.15, 0.95, 0.6, "#ecd49a"), (1.45, -1.25, 0.62, 0.85, 2.4, "#e0b878"), (-0.35, 0.95, 1.0, 0.72, 3.9, "#c8d08a"), (-0.45, -0.95, 0.72, 0.85, 5.2, "#ecd49a"),
         (-2.35, 0.55, 0.95, 1.15, 1.7, "#e8a87c"), (-2.25, -1.5, 0.72, 0.42, 4.4, "#c8d08a"), (0.55, -0.15, 0.24, 0.2, 0.9, "#e0b878"), (3.05, -1.35, 0.3, 0.38, 3.1, "#c8d08a"), (0.75, 1.75, 0.34, 0.2, 2.0, "#e8a87c"))
    q = w / 7.6
    for x, z, rx, rz, sd, c in L:
        J.slab(B, blob(cx + x * q, cz + z * 0.92, rx * q, rz * 0.92, sd), y + 0.3, y + 0.56, P(c, 0.9, 0.06))
    for x, z, c in ((2.4, 0.9, "#d8523e"), (-0.3, -0.9, "#d8523e"), (-2.3, 0.9, "#3f6fb0")):          # 둥근 핀
        x, z = x * q, z * 0.92
        K.cyl(B, (cx + x, y + 0.5, cz + z), (0, 1, 0), 0.05, 0.3, P(GOLD, 0.45, 0.45), sides=12)
        K.ball(B, (cx + x, y + 0.86, cz + z), 0.17, 0.17, 0.17, P(c, 0.45, 0.4), 22, 14)
    A.done(B, 40)
    B = K.SB("jj_b_emb")
    K.cyl(B, (cx, y - 0.05, cz + h / 2 + 0.98), (0, 1, 0), 0.92, 0.36, P(WOOD, 0.55, 0.3), sides=48)
    K.cyl(B, (cx, y + 0.1, cz + h / 2 + 0.98), (0, 1, 0), 0.8, 0.3, P("#2f6a62", 0.7, 0.15), sides=48)
    J.emblem(B, cx, y + 0.4, cz + h / 2 + 0.86, 0.55, P(GOLD, 0.45, 0.45), P(CREAM, 0.6, 0.2))
    A.done(B, 40)


BOOKS = ("#a8483c", "#2f6a62", "#d2a24c", "#4a5a8c", "#e2cfa4", "#7a4a6c", "#c8764a", "#5f8a5a")


def book_row(B, put, u0, u1, z, hmax, rng, gap=0.06):
    """굵은 책들. put(u, z, 폭, 높이, 깊이 차, 재질)."""
    u, last = u0, None
    while u < u1 - 0.3:
        w = min(rng.uniform(0.3, 0.46), u1 - u)
        c = rng.choice([c for c in BOOKS if c != last])
        last = c
        h = hmax * rng.uniform(0.72, 0.97)
        put(u + w / 2, z + h / 2 - 0.02, w - 0.02, h, rng.uniform(0.0, 0.14), P(c, 0.75, 0.15))
        u += w


def shelves(rng):
    """뒤 벽 아래 낮은 책장과 화면 왼쪽 벽 키 큰 책장, 화면 오른쪽 낮은 장."""
    w1, w2 = P(WOOD, 0.6, 0.25), P(WOOD2, 0.6, 0.25)
    B, G = K.Batch("jj_b_sh"), K.Batch("jj_b_bk")
    x0, x1, d = -0.3, 6.9, 1.2                                              # 낮은 책장 (지도 아래)
    yc = YB + d / 2
    B.box(((x0 + x1) / 2, YB + 0.1, 1.55), (x1 - x0 - 0.2, 0.3, 3.1), P("#5c3826", 0.8, 0.1))
    B.box(((x0 + x1) / 2, yc + 0.04, 3.3), (x1 - x0 + 0.3, d + 0.2, 0.26), w2)
    B.box(((x0 + x1) / 2, yc + 0.03, 0.14), (x1 - x0 + 0.12, d + 0.06, 0.44), w1)
    n = 3
    for i in range(n + 1):
        B.box((x0 + 0.12 + (x1 - x0 - 0.24) * i / n, yc, 1.72), (0.24, d - 0.06, 3.0), w1)
    B.box(((x0 + x1) / 2, yc - 0.03, 1.78), (x1 - x0 - 0.3, d - 0.18, 0.2), w1)
    put = lambda u, z, w, h, e, m: G.box((u, YB + 0.62 - e / 2, z), (w, 0.8 - e, h), m)                 # noqa: E731
    for i in range(n):
        a, b = x0 + 0.26 + (x1 - x0 - 0.24) * i / n, x0 + 0.1 + (x1 - x0 - 0.24) * (i + 1) / n - 0.12
        for z in (0.36, 1.88):
            book_row(G, put, a, b, z, 1.2, rng)
    d2, y0, y1, h = 1.3, -8.6, 2.2, 8.2                                      # 키 큰 책장 (화면 왼쪽 벽)
    xc = X - d2 / 2
    B.box((X - 0.1, (y0 + y1) / 2, h / 2), (0.3, y1 - y0 - 0.2, h - 0.1), P("#5c3826", 0.8, 0.1))
    B.box((xc - 0.05, (y0 + y1) / 2, h + 0.1), (d2 + 0.3, y1 - y0 + 0.3, 0.32), w2)
    B.box((xc - 0.04, (y0 + y1) / 2, 0.14), (d2 + 0.08, y1 - y0 + 0.12, 0.44), w1)
    for i in range(4):
        B.box((xc, y0 + 0.13 + (y1 - y0 - 0.26) * i / 3, h / 2 + 0.05), (d2 - 0.06, 0.26, h - 0.2), w1)
    for z in (2.05, 4.0, 5.95):
        B.box((xc + 0.04, (y0 + y1) / 2, z), (d2 - 0.2, y1 - y0 - 0.3, 0.2), w1)
    put = lambda u, z, w, h, e, m: G.box((X - 0.66 + e / 2, u, z), (0.86 - e, w, h), m)                 # noqa: E731
    for i in range(3):
        a, b = y0 + 0.3 + (y1 - y0 - 0.26) * i / 3, y0 + (y1 - y0 - 0.26) * (i + 1) / 3 - 0.06
        for z in (0.36, 2.15, 4.1, 6.05):
            book_row(G, put, a, b, z, 1.55, rng)
    # 창 아래 낮은 장
    B.box((WX - 0.2, YB + 0.62, 1.35), (5.6, 1.24, 2.7), w1)
    B.box((WX - 0.2, YB + 0.66, 2.8), (5.9, 1.42, 0.26), w2)
    for s in (-1.75, 0.0, 1.75):
        B.box((WX - 0.2 + s, YB + 1.24, 1.4), (1.5, 0.16, 2.0), w2)
    K.bev(B.build(), 0.05)
    K.bev(G.build(), 0.045)
    B = K.SB("jj_b_shd")
    for s in (-1.75, 0.0, 1.75):
        K.ball(B, (WX - 0.2 + s, YB + 1.38, 1.5), 0.13, 0.13, 0.13, P(GOLD, 0.45, 0.45), 18, 12)
    # 장 위 장식: 지구본(꾸며 낸 땅), 화분
    gx, gy, gz = -5.2, YB + 0.72, 2.92
    W.lathe(B, gx, gy, W.curve([(0.46, gz), (0.46, gz + 0.1), (0.14, gz + 0.2), (0.1, gz + 0.42), (0.05, gz + 0.46)], 3), P(WOOD, 0.55, 0.3), 32)
    K.ball(B, (gx, gy, gz + 0.95), 0.56, 0.56, 0.56, P("#7fb8ae", 0.5, 0.35), 36, 22)
    W.torus(B, (gx, gy, gz + 0.95), 0.66, 0.06, P(GOLD, 0.45, 0.45), "y", 44, 10)
    K.capsule(B, (gx, gy, gz + 0.3), (gx, gy, gz + 0.4), 0.09, P(GOLD, 0.45, 0.45), 12)
    for a, e, r in ((0.5, 0.35, 0.27), (1.5, -0.2, 0.22), (2.5, 0.3, 0.25)):
        v = (math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e))
        K.ball(B, (gx + 0.42 * v[0], gy + 0.42 * v[1], gz + 0.95 + 0.42 * v[2]), r, r, r, P("#ecd49a", 0.7, 0.15), 22, 14)
    W.lathe(B, 5.7, YB + 0.7, W.curve([(0.3, 3.43), (0.42, 3.55), (0.5, 3.95), (0.4, 4.2), (0.44, 4.28), (0.34, 4.28), (0.05, 4.15)], 4), P("#e2cfa4", 0.5, 0.3), 36)
    for i in range(9):
        a = 2.4 * i
        q = 0.16 + 0.05 * i
        K.ball(B, (5.7 + q * math.cos(a), YB + 0.7 + q * 0.8 * math.sin(a), 4.95 - 0.055 * i), 0.24, 0.24, 0.3, P(("#4f8a52", "#64a05c")[i % 2], 0.85, 0.1), 18, 12)
    A.done(B, 45)


def desk():
    w1, w2 = P(WOOD, 0.5, 0.35), P(WOOD2, 0.5, 0.35)
    B = K.SB("jj_b_desk")
    y = -4.6
    A.plate(B, (0, y, 2.36), 5.4, 1.9, 0.24, w2, 0.22, 0.07)
    for s in (-1, 1):
        A.plate(B, (s * 1.95, y, 0.0), 1.1, 1.5, 2.42, w1, 0.12, 0.05)
    A.plate(B, (0, y + 0.45, 0.3), 3.1, 0.3, 2.1, w1, 0.05, 0.03)
    A.plate(B, (0, y + 0.55, 1.32), 2.1, 1.5, 0.16, P("#2f6a62", 0.75, 0.12), 0.2, 0.04, "y+")
    J.emblem(B, 0.0, y + 0.71, 1.18, 0.5, P(GOLD, 0.45, 0.45), P(CREAM, 0.6, 0.2))
    y = -6.7                                                              # 의자
    cu = P("#2f6a62", 0.85, 0.1)
    A.plate(B, (0, y, 1.12), 2.0, 1.7, 0.38, cu, 0.3, 0.14)
    A.plate(B, (0, y, 0.88), 2.1, 1.8, 0.28, w1, 0.3, 0.06)
    A.plate(B, (0, y - 1.0, 3.0), 2.3, 4.0, 0.3, w1, 0.7, 0.08, "y+")
    A.plate(B, (0, y - 0.78, 3.1), 1.8, 3.3, 0.24, cu, 0.55, 0.1, "y+")
    for s in (-1, 1):
        K.capsule(B, (s * 1.12, y - 0.8, 2.2), (s * 1.12, y + 0.6, 2.15), 0.17, w2, 18)
        K.capsule(B, (s * 1.12, y + 0.5, 0.95), (s * 1.12, y + 0.5, 2.1), 0.13, w1, 16)
        for yy in (y - 0.7, y + 0.65):
            K.cyl(B, (s * 0.8, yy, 0.0), (0, 0, 1), 0.15, 0.95, w1, sides=18)
    A.done(B, 40)


def lamp(x, y, z):
    """천장 등: 굵은 놋쇠 고리에 둥근 등 다섯."""
    B = K.SB("jj_b_lamp")
    g = P(GOLD, 0.45, 0.45)
    K.cyl(B, (x, y, H + 0.05), (0, 0, -1), 0.6, 0.3, g, sides=36)
    K.cyl(B, (x, y, H), (0, 0, -1), 0.1, H - z, g, sides=16)
    K.ball(B, (x, y, z), 0.42, 0.42, 0.42, g, 28, 18)
    W.torus(B, (x, y, z), 1.55, 0.12, g, "z", 60, 14)
    for i in range(5):
        a = J.TAU * i / 5 + 0.3
        px, py = x + 1.55 * math.cos(a), y + 1.55 * math.sin(a)
        K.capsule(B, (x, y, z), (px, py, z), 0.09, g, 14)
        W.lathe(B, px, py, [(0.1, z - 0.1), (0.3, z + 0.12), (0.32, z + 0.26), (0.05, z + 0.26)], g, 26)
        K.ball(B, (px, py, z + 0.55), 0.36, 0.36, 0.38, K.glow("#ffd990", 1.7), 28, 18)
    A.done(B, 45, shadows=False)
    K.light((x, y, z - 1.2), "#ffcf8c", 240.0, 1.2).data.use_shadow = False


def picture(name, at, yaw, w, h, kind):
    """벽 그림 (액자 + 도톰한 색면). kind: tree 구름 위 큰 나무 / hills 언덕과 해 / flag 문장 걸개."""
    B = K.SB(name)
    if kind == "flag":
        W.tube(B, [(-w / 2 - 0.3, 0.2, h / 2), (w / 2 + 0.3, 0.2, h / 2)], 0.13, P(GOLD, 0.45, 0.45), 16, 2)
        for u, c, t in ((0.0, GOLD, 0.0), (0.16, "#2f6a62", 0.08)):
            a, b, z = w / 2 - u, h / 2 - 0.02 - 0.5 * u, 1.35 * u
            J.slab(B, [(-a, b), (a, b), (a, -h / 2 + 0.7 + z), (0.0, -h / 2 + z), (-a, -h / 2 + 0.7 + z)], 0.06, 0.2 + t, P(c, 0.9, 0.06))
        J.emblem(B, 0.0, 0.32, -0.1, 0.72, P(GOLD, 0.45, 0.45), P(CREAM, 0.6, 0.2))
        return A.done(B, 40, at, yaw)
    A.plate(B, (0, -0.05, 0), w + 0.5, h + 0.5, 0.3, P(WOOD, 0.55, 0.3), 0.2, 0.07, "y+")
    A.plate(B, (0, 0.1, 0), w, h, 0.26, P("#f2c992" if kind == "hills" else "#a9d4d2", 0.9, 0.05), 0.1, 0.03, "y+")
    e = lambda x: 0.16 * math.sin(4.2 * x / w + (0.5 if kind == "hills" else 2.0))                # noqa: E731
    for z, d, c in ((-0.12 * h, 0.44, "#c9805a" if kind == "hills" else "#7fb48c"), (-0.3 * h, 0.54, "#8a5a5c" if kind == "hills" else "#4f8a6a")):
        q, lo = w / 2 - (0.2 if d < 0.5 else 0.12), -h / 2 + (0.2 if d < 0.5 else 0.12)
        J.slab(B, [(-q, lo), (q, lo)] + [(q - 2 * q * i / 16, z + e((q - 2 * q * i / 16) * (1 if d < 0.5 else -1))) for i in range(17)], 0.3, d, P(c, 0.9, 0.05))
    if kind == "hills":
        K.cyl(B, (0.2 * w, 0.3, 0.2 * h), (0, 1, 0), 0.13 * h, 0.12, P("#f6e6c8", 0.8, 0.08), sides=40)
    else:
        J.slab(B, [(-0.13, -0.2 * h), (0.13, -0.2 * h), (0.09, 0.2 * h), (-0.09, 0.2 * h)], 0.3, 0.64, P("#8a6048", 0.9, 0.05))
        for x, z, r, d in ((-0.34, 0.16, 0.34, 0.72), (0.36, 0.17, 0.33, 0.78), (0.0, 0.27, 0.42, 0.86)):
            K.cyl(B, (x, 0.3, z * h), (0, 1, 0), r, d - 0.3, P("#5f9a58", 0.9, 0.05), sides=36)
    return A.done(B, 40, at, yaw)


def sconce(name, at, yaw):
    """벽 등: 둥근 받침 + 굵은 팔 + 둥근 등."""
    B, g = K.SB(name), P(GOLD, 0.45, 0.45)
    K.cyl(B, (0, -0.05, 0), (0, 1, 0), 0.34, 0.22, g, sides=32)
    W.tube(B, [(0, 0.1, 0), (0, 0.45, -0.12), (0, 0.72, 0.0), (0, 0.74, 0.2)], 0.09, g, 14, 5)
    W.lathe(B, 0, 0.74, [(0.1, 0.12), (0.3, 0.3), (0.32, 0.42), (0.05, 0.42)], g, 26)
    K.ball(B, (0, 0.74, 0.7), 0.34, 0.34, 0.36, K.glow("#ffd990", 1.6), 26, 16)
    A.done(B, 45, at, yaw, shadows=False)


def build(rng, lk):
    wall = K.cached("jj_b_wall", lambda nm: K.C.noise(nm, WALL, "#c08562", scale=0.16, rough=0.93))
    trim, trim2 = P(WOOD, 0.6, 0.25), P(WOOD2, 0.6, 0.25)
    B = K.Batch("jj_b_floor")
    B.box((0.0, 7.5, -0.5), (20.0, 36.0, 1.0), floor_mat("jj_b_flm"))
    B.build()
    B = K.Batch("jj_b_walls")
    K.wall_open(B, "x", YB, 1, -X - 0.6, X + 0.6, H + 0.3, [(WX, 5.0, WZ - 2.5, WZ + 2.5)], wall, 0.6)
    round_hole(B, wall)
    for s in (-1, 1):
        K.wall_open(B, "y", s * X, -s, YB, YF + 0.6, H + 0.3, [], wall, 0.6)
    B.build()
    B = K.Batch("jj_b_ceil")
    B.box((0.0, 7.5, H + 0.4), (20.0, 36.0, 0.8), K.ceil_mat("jj_b_ceilm", "#e8c8a0", 0.12))
    B.build()
    B = K.Batch("jj_b_trim")                                                # 징두리 판과 몰딩, 천장 들보
    for s, yc, L in ((1, 12.8, 21.4), (-1, 7.4, 32.2)):
        B.box((s * (X - 0.04), yc, 1.5), (0.26, L, 3.2), trim)
        B.box((s * (X - 0.08), yc, 3.2), (0.42, L + 0.1, 0.3), trim2)
    B.box((0.0, YB + 0.14, H - 0.25), (2 * X, 0.5, 0.7), trim)
    for s in (-1, 1):
        B.box((s * (X - 0.14), 7.4, H - 0.31), (0.5, 33.0, 0.7), trim)
    for y in (-4.4, 5.4, 11.8, 18.2):
        B.box((0.0, y, H - 0.2), (2 * X - 0.4, 0.8, 0.72), trim2)
    K.bev(B.build(), 0.05)
    B = K.SB("jj_b_win")                                                    # 둥근 창틀: 굵은 테와 굵은 십자 살
    W.torus(B, (WX, YB + 0.06, WZ), WR + 0.16, 0.34, trim2, "y", 72, 16)
    W.torus(B, (WX, YB + 0.26, WZ), WR - 0.02, 0.13, P(GOLD, 0.45, 0.45), "y", 72, 12)
    for a in (0.0, math.pi / 2):
        c, s = math.cos(a) * WR, math.sin(a) * WR
        K.capsule(B, (WX - c, YB - 0.2, WZ - s), (WX + c, YB - 0.2, WZ + s), 0.11, trim2, 16)
    A.done(B, 45)
    world_map(2.65, 6.5, 5.8, 4.4)
    shelves(rng)
    if not lk.get("nodesk"):
        desk()
    lamp(0.0, 0.5, 8.9)
    picture("jj_b_pic0", (-X, -3.9, 6.6), -90.0, 2.0, 4.0, "flag")            # 화면 오른쪽 벽
    picture("jj_b_pic1", (-X, 0.9, 6.5), -90.0, 4.2, 2.9, "tree")
    picture("jj_b_pic2", (-X, 10.0, 6.5), -90.0, 4.2, 2.9, "hills")
    picture("jj_b_pic3", (X, 6.6, 6.5), 90.0, 4.2, 2.9, "hills")
    sconce("jj_b_sc0", (-X, -1.9, 6.3), -90.0)
    sconce("jj_b_sc1", (-X, 5.4, 6.3), -90.0)
    sconce("jj_b_sc2", (X, 3.4, 6.3), 90.0)
    sconce("jj_b_sc3", (X, 10.0, 6.3), 90.0)
    # ---------------- 창밖: 노을 구름과 비행선
    J.airship("jj_b_oship", -6.6, -40.0, 9.4, 0.42, 196.0, ph=0.6, dz=0.14, dx=0.2)
    C = K.SB("jj_b_ocl")
    cm = J.YG.cloud_mat("jj_b_ocm", "#fff0d8", "#eea08c")
    for x, z, s in ((-4.0, 1.5, 4.2), (-16.0, 2.5, 5.0), (-24.0, 1.5, 5.4), (6.0, 1.5, 5.0), (-32.0, 3.0, 6.0)):
        J.YG.cloud(C, x, -75.0, z, s, cm, rng)
    C.build(shadows=False)
    # ---------------- 앞 벽 (반대로 볼 때): 두 짝 문
    with K.cut((0.0, YF - 1.0, 0.0), (0.0, -1.0, 0.0)):
        B = K.SB("jj_b_front")
        A.plate(B, (0.0, YF + 0.6, H / 2), 2 * X + 1.0, H + 0.6, 0.6, wall, 0.05, 0.02, "y-")
        A.plate(B, (0.0, YF + 0.05, 4.1), 6.4, 8.6, 0.4, trim, 0.4, 0.08, "y-")
        for s in (-1, 1):
            A.plate(B, (s * 1.4, YF - 0.2, 3.95), 2.7, 7.7, 0.32, trim2, 0.2, 0.07, "y-")
            for z, h in ((2.2, 2.9), (5.7, 3.0)):
                A.plate(B, (s * 1.4, YF - 0.42, z), 1.9, h, 0.24, P("#a56d46", 0.6, 0.25), 0.2, 0.07, "y-")
            K.ball(B, (s * 0.32, YF - 0.72, 3.9), 0.2, 0.2, 0.2, P(GOLD, 0.45, 0.45), 22, 14)
        for s in (-1, 1):
            A.plate(B, (s * 6.1, YF + 0.05, 1.5), 5.4, 3.2, 0.2, trim, 0.05, 0.03, "y-")
        A.done(B, 40)
        for i, s in enumerate((-1, 1)):
            sconce("jj_b_sf%d" % i, (s * 4.4, YF, 6.3), 180.0)
            picture("jj_b_pf%d" % i, (s * 6.8, YF, 6.6), 180.0, 2.0, 4.0, "flag")
    # ---------------- 빛
    K.area((0.0, 3.0, 10.6), "#ffdca8", 300.0, size=8.0).data.use_shadow = True
    K.area((0.0, 16.0, 10.4), "#ffdca8", 420.0, size=9.0)
    K.light((WX, YB + 1.8, WZ), "#ffb070", 170.0, 1.2).data.use_shadow = False
    K.front_fill("#fff0dc", 0.85)
    S.sun(0.45, 12.0, 180.0, "#ffd0a0", 20.0, False).data.specular_factor = 0.0
    J.foot_key("#ffe2b8", 1.7)
