# -*- coding: utf-8 -*-
"""pk_galley: 28편 배 부엌 (engine_ext 2026-12, 전부 직접 모델링, 오리지널, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 방 x -9..9, y -6..30, 천장 z 10.2 (굵은 들보). 빈 무대 [-7..7, 1.5..28].
- 뒤 왼쪽: 벽돌 화덕 (x 3.2, y -3.4) 위 큰 수프 솥, 김과 불꽃 (48프레임 반복). 뒤 가운데 벽: 둥근 창 2개와 선반.
- 뒤 오른쪽: 조리대 (x -3.9, y -3.9, 높이 2.7) 위 빵·당근·양파·도마. 오른쪽 구석 큰 나무 통들.
- 들보에 매달린 냄비·국자·양파 줄 (y -2.2, z 6.3 위), 등불 3개. 옆벽 x=±9 에 선반과 창.
- 반대 샷: y 30 에 문 있는 벽 (카메라가 뒤로 가면 숨음). 옆벽도 카메라가 벽 뒤로 가면 숨음.
룩: pk_galley_warm.
"""
import math
import random

import pk_kita as P

K, M = P.K, P.M
X, YB, YE, H = 9.0, -6.0, 30.0, 10.2


def pan(B, x, y, z, r, m, dark, hang):
    """들보에 매달린 프라이팬 (앞을 봄). z = 고리 자리."""
    K.capsule(B, (x, y, z + 0.05), (x, y, hang), 0.06, dark, 12)
    K.capsule(B, (x, y, z), (x, y, z - 1.15), 0.12, dark, 14)
    c = z - 1.1 - r
    n = 32
    rings = []
    for q, d in ((r * 0.5, -0.12), (r * 0.98, -0.1), (r * 1.04, 0.26), (r * 0.94, 0.26), (r * 0.86, 0.06), (r * 0.3, 0.05)):
        rings.append([(x + q * math.cos(-2 * math.pi * k / n), y + d, c + q * math.sin(-2 * math.pi * k / n)) for k in range(n)])
    P.loft(B, rings, m)


def pot(B, x, y, z, r, h, m, handle=None):
    P.lathe(B, x, y, [(r * 0.8, z), (r * 0.98, z + 0.12 * h), (r * 1.04, z + 0.5 * h), (r, z + 0.92 * h), (r * 1.1, z + 0.95 * h), (r * 1.1, z + h), (r * 0.96, z + h), (r * 0.92, z + 0.82 * h)], m, 36)
    if handle:
        for s in (-1, 1):
            P.torus(B, (x + s * r * 1.12, y, z + 0.72 * h), 0.24 * r + 0.06, 0.07 * r + 0.03, handle, "y", 24, 10)


def jar(B, x, y, z, r, h, m, lid):
    P.lathe(B, x, y, [(r * 0.86, z), (r, z + 0.1), (r, z + h * 0.72), (r * 0.7, z + h * 0.86), (r * 0.7, z + h * 0.9)], m, 22)
    P.lathe(B, x, y, [(r * 0.6, z + h * 0.84), (r * 0.82, z + h * 0.88), (r * 0.82, z + h), (r * 0.5, z + h * 1.04)], lid, 22)


def bread(B, x, y, z, s, m, cut):
    P.ball(B, (x, y, z + 0.36 * s), 0.86 * s, 0.5 * s, 0.42 * s, m, 28, 14)
    for d in (-0.4, 0.0, 0.4):
        P.ball(B, (x + d * s, y + 0.06 * s, z + (0.72 - 0.16 * d * d) * s), 0.09 * s, 0.26 * s, 0.09 * s, cut, 16, 8)


def build(rng, lk):
    rng = random.Random(2802)
    mid, drk, lit, red = (P.wood("pk_gl", k) for k in ("mid", "dark", "light", "red"))
    iron, brass, copper = M("pk_iron", "#4c5260", 0.45, spec=0.5), M("pk_brass", "#d8aa48", 0.35, spec=0.6), M("pk_copper", "#d0784a", 0.35, spec=0.6)
    rope = M("pk_rope", "#dcbc82", 0.9, spec=0.1)
    floor = K.planks("pk_gl_floor", ("#a5764e", "#9b6d46", "#ae8058"), 1.55, 0.6, seam="#7a4e2c")
    wallx = K.planks("pk_gl_wallx", ("#bd9068", "#b3875f", "#c69a72"), 1.7, 0.75, seam="#83603f")
    wally = K.planks("pk_gl_wally", ("#bd9068", "#b3875f", "#c69a72"), 1.7, 0.75, axis="y", seam="#83603f")
    B = K.Batch("pk_gl_floor")
    B.box((0.0, (YB + YE) / 2, -0.4), (2 * X + 1.0, YE - YB + 1.0, 0.8), floor)
    B.build()
    with K.cut((0.0, 0.0, H), (0.0, 0.0, -1.0)):
        B = K.Batch("pk_gl_ceil")
        B.box((0.0, (YB + YE) / 2, H + 0.4), (2 * X + 1.0, YE - YB + 1.0, 0.8), K.planks("pk_gl_ceilm", ("#9a6a42", "#92633c", "#a27148"), 1.7, 0.85, seam="#6b4529"))
        B.build()
        for y in (-2.2, 4.4, 11.0, 17.6, 24.2):
            K.rbox("pk_gl_beam", (0.0, y, H - 0.42), (2 * X + 0.6, 0.95, 0.95), drk, bevel=0.1)
    # ---------------- 벽
    B = K.Batch("pk_gl_back")
    B.box((0.0, YB - 0.3, H / 2), (2 * X + 1.0, 0.6, H), wallx)
    B.build()
    K.rbox("pk_gl_kick", (0.0, YB + 0.12, 0.35), (2 * X, 0.3, 0.7), drk, bevel=0.07)
    for sx in (-1, 1):
        with K.cut((sx * X, 0.0, 0.0), (-sx, 0.0, 0.0)):
            B = K.Batch("pk_gl_side")
            B.box((sx * (X + 0.3), (YB + YE) / 2, H / 2), (0.6, YE - YB + 1.0, H), wally)
            B.build()
            K.rbox("pk_gl_kicks", (sx * (X - 0.12), (YB + YE) / 2 + 0.2, 0.35), (0.3, YE - YB - 0.5, 0.7), drk, bevel=0.07)
            for y in (-5.7, 4.4, 11.0, 17.6, 24.2):                                        # 들보를 받치는 기둥
                K.rbox("pk_gl_col", (sx * (X - 0.24), y, H / 2 - 0.3), (0.7, 0.72, H - 0.9), drk, bevel=0.1)
            G = K.Batch("pk_gl_ports")
            for y in (1.0, 14.3, 20.9):
                P.port(G, sx * X, y, 5.7, 1.05, "x", -sx, brass)
            K.smooth(G.build())
    G = K.Batch("pk_gl_port")
    for x in (0.1, -7.0):
        P.port(G, x, YB, 6.3, 1.15, "y", 1, brass)
    K.smooth(G.build())
    # ---------------- 벽돌 화덕 + 큰 솥
    fx, fy = 3.3, -3.5
    brick = K.brick_mat("pk_gl_brick", ("#b9604a", "#ad5642", "#c46c54"), "#dcb89c", 1.25, 0.62, 0.1)
    B = K.Batch("pk_gl_hearth")
    for (c, s) in (((fx - 1.72, fy, 1.05), (1.0, 3.4, 2.1)), ((fx + 1.72, fy, 1.05), (1.0, 3.4, 2.1)), ((fx, fy - 1.3, 1.05), (2.5, 0.8, 2.1))):
        B.box(c, s, brick)
    K.bev(B.build(), 0.05)
    K.rbox("pk_gl_hearthin", (fx, fy - 0.86, 0.9), (2.5, 0.12, 1.9), M("pk_soot", "#4a2c26", 0.95, spec=0.05), bevel=0.02)
    K.rbox("pk_gl_hearthtop", (fx, fy, 2.28), (4.9, 3.8, 0.42), M("pk_stone", "#a49a98", 0.85, spec=0.15), bevel=0.1)
    P.fire(fx, fy + 0.35, 0.34, 1.0)
    G = P.SB("pk_gl_logs")
    for i, (dx, dy) in enumerate(((-0.45, 0.62), (0.45, 0.66), (0.0, 0.2))):
        K.capsule(G, (fx + dx - 0.55, fy + dy, 0.2), (fx + dx + 0.55, fy + dy + 0.16 * (i - 1), 0.24), 0.19, drk, 16)
    pot(G, fx, fy, 2.46, 1.62, 1.95, iron, iron)
    P.lathe(G, fx, fy, [(1.5, 3.95), (1.52, 4.12), (1.2, 4.2), (0.1, 4.24)], M("pk_soup", "#f0a040", 0.45, spec=0.4), 36)   # 수프
    for (dx, dy, r, c) in ((0.7, 0.5, 0.24, "#e8703a"), (-0.6, 0.7, 0.26, "#f6d27a"), (0.0, 0.98, 0.22, "#7fb457"), (-0.85, -0.1, 0.22, "#e8703a")):
        P.ball(G, (fx + dx, fy + dy, 4.2), r, r, r * 0.75, M("pk_soup_%s" % c[1:], c, 0.6), 18, 10)
    K.capsule(G, (fx - 0.75, fy + 0.2, 4.0), (fx - 2.05, fy + 0.5, 5.75), 0.12, lit, 16)                                      # 솥에 꽂힌 나무 국자
    G.build()
    P.steam(fx + 0.1, fy, 4.35, 0.42, 5, 3.4)
    # ---------------- 조리대
    cx, cy = -3.7, -4.0
    K.rbox("pk_gl_ctop", (cx, cy, 2.62), (5.6, 2.9, 0.34), lit, bevel=0.1)
    K.rbox("pk_gl_cbody", (cx, cy - 0.1, 1.25), (5.1, 2.4, 2.5), mid, bevel=0.06)
    for k in (-1, 0, 1):
        K.rbox("pk_gl_cdoor", (cx + k * 1.62, cy + 1.14, 1.28), (1.42, 0.16, 1.86), red if k == 0 else lit, bevel=0.06)
        G = P.SB("pk_gl_knob")
        P.ball(G, (cx + k * 1.62 + 0.45, cy + 1.3, 1.4), 0.13, 0.13, 0.13, brass, 16, 10)
        G.build()
    K.rbox("pk_gl_board", (cx + 1.25, cy + 0.45, 2.88), (1.9, 1.15, 0.2), drk, bevel=0.07)
    G = P.SB("pk_gl_food")
    crust, crumb = M("pk_crust", "#d9974e", 0.75, spec=0.15), M("pk_crumb", "#f7dca4", 0.85, spec=0.05)
    bread(G, cx + 1.25, cy + 0.45, 2.96, 0.82, crust, crumb)
    bread(G, cx - 0.55, cy - 0.5, 2.78, 0.78, crust, crumb)
    car, grn = M("pk_carrot", "#f0803a", 0.6), M("pk_leafy", "#6db058", 0.75)
    for k in range(3):
        a, b = (cx - 0.3 - 0.14 * k, cy + 0.42 + 0.36 * k, 2.97), (cx - 1.3 - 0.08 * k, cy + 0.36 + 0.36 * k, 2.92)
        K.loft(G, [[(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + r * math.cos(2 * math.pi * q / 16), 2.79 + 0.18 + r * math.sin(2 * math.pi * q / 16)) for q in range(16)]
                   for t, r in ((0.0, 0.05), (0.04, 0.15), (0.12, 0.18), (0.6, 0.12), (0.96, 0.05), (1.0, 0.02))], car)
        P.ball(G, (a[0] + 0.16, a[1], 2.98), 0.2, 0.13, 0.13, grn, 14, 8)
    on = M("pk_onion", "#e6b464", 0.5, spec=0.3)
    for (dx, dy, r) in ((-2.05, -0.5, 0.36), (-1.75, -1.0, 0.33), (-2.3, 0.35, 0.34)):
        P.lathe(G, cx + dx, cy + dy, [(0.12, 2.76), (r * 0.8, 2.78 + r * 0.25), (r, 2.78 + r * 0.8), (r * 0.7, 2.78 + r * 1.45), (0.09, 2.78 + r * 1.85), (0.05, 2.78 + r * 2.3)], on, 22)
    G.build()
    # ---------------- 벽 선반 + 항아리·접시
    for (x, z, w) in ((-3.1, 4.85, 3.7),):
        K.rbox("pk_gl_shelf", (x, YB + 0.62, z), (w, 1.2, 0.24), drk, bevel=0.06)
        for s in (-1, 1):
            K.rbox("pk_gl_brk", (x + s * (w / 2 - 0.4), YB + 0.42, z - 0.42), (0.24, 0.8, 0.62), drk, bevel=0.05)
    G = P.SB("pk_gl_jars")
    J = [M("pk_jar%d" % i, c, 0.45, spec=0.4) for i, c in enumerate(("#5fa7a0", "#f0e2c4", "#d7694f", "#6f86c4"))]
    for i, (x, r, h) in enumerate(((-1.8, 0.36, 1.05), (-2.65, 0.42, 1.25), (-3.55, 0.36, 0.95), (-4.4, 0.4, 1.15))):
        jar(G, x, YB + 0.66, 4.95, r, h, J[i], lit)
    G.build()
    # ---------------- 매달린 냄비·국자·양파
    top = H - 0.8
    G = P.SB("pk_gl_hang")
    pan(G, -2.1, -1.95, 9.05, 0.68, copper, iron, top)
    pan(G, -3.55, -1.95, 9.1, 0.58, iron, iron, top)
    pan(G, -5.0, -1.95, 9.05, 0.68, copper, iron, top)
    K.capsule(G, (1.75, -1.95, top), (1.75, -1.95, 7.3), 0.09, iron, 14)                                   # 국자
    P.lathe(G, 1.75, -1.8, [(0.1, 6.78), (0.32, 6.9), (0.4, 7.24), (0.33, 7.24), (0.2, 7.0)], copper, 24)
    K.capsule(G, (6.5, -1.95, top), (6.5, -1.95, 6.5), 0.08, rope, 12)                                     # 양파 줄
    for k in range(5):
        a = 2.3 * k
        P.ball(G, (6.5 + 0.27 * math.cos(a), -1.95 + 0.27 * math.sin(a), 6.55 + 0.42 * k), 0.35, 0.35, 0.33, on, 20, 12)
    G.build()
    # ---------------- 통
    G = P.SB("pk_gl_brl")
    P.barrel(G, -7.75, -2.0, 0.0, 1.08, 2.8)
    P.barrel(G, -7.8, -4.7, 0.0, 1.05, 2.8)
    P.barrel(G, 7.6, -4.6, 0.0, 1.08, 2.8)
    P.barrel(G, 7.85, -1.5, 0.0, 0.95, 2.3)
    P.barrel(G, -7.9, 7.6, 0.0, 0.95, 2.4)
    K.smooth(G.build(), 50)
    P.crate("pk_gl_cr", 7.9, 7.9, 0.0, 1.8, 0.0)
    G = P.SB("pk_gl_sack")
    sack = M("pk_sack", "#dcc49a", 0.95, spec=0.05)
    for (x, y, s) in ((7.75, 1.1, 1.0), (-7.75, 1.0, 1.05)):
        P.loft(G, [P.oval(x, y, z * s, r * s, r * 0.86 * s, 28) for r, z in ((0.7, -0.03), (0.92, 0.2), (0.96, 0.75), (0.8, 1.35), (0.36, 1.7), (0.3, 1.82), (0.5, 2.1), (0.4, 2.16))], sack)
        P.torus(G, (x, y, 1.76 * s), 0.33 * s, 0.09 * s, rope, "z", 26, 10)
    G.build()
    # ---------------- 등불
    G = P.SB("pk_gl_lamp")
    for (x, y, z) in ((2.0, 4.4, 9.05), (-4.4, 4.4, 9.05), (0.0, 17.6, 9.05)):
        K.capsule(G, (x, y, H - 0.7), (x, y, z), 0.07, iron, 12)
        P.lantern(G, x, y, z, 1.15)
    G.build(shadows=False)
    # ---------------- 문 있는 앞벽
    with K.cut((0.0, YE, 0.0), (0.0, -1.0, 0.0)):
        B = K.Batch("pk_gl_front")
        B.box((0.0, YE + 0.3, H / 2), (2 * X + 1.0, 0.6, H), wallx)
        B.build()
        K.rbox("pk_gl_fkick", (0.0, YE - 0.12, 0.35), (2 * X, 0.3, 0.7), drk, bevel=0.07)
        K.rbox("pk_gl_door", (0.0, YE - 0.14, 3.2), (4.0, 0.4, 6.5), drk, bevel=0.12)
        K.rbox("pk_gl_door2", (0.0, YE - 0.36, 3.05), (3.2, 0.24, 5.8), red, bevel=0.1)
        G = P.SB("pk_gl_dknob")
        P.ball(G, (1.15, YE - 0.6, 3.0), 0.2, 0.2, 0.2, brass, 18, 12)
        G.build()
        for x in (-5.8, 5.8):
            G = K.Batch("pk_gl_fport")
            P.port(G, x, YE, 5.7, 1.05, "y", -1, brass)
            K.smooth(G.build())
    # ---------------- 빛
    K.front_fill("#fff0e0", 0.7)
    K.light((fx, fy + 2.4, 1.6), "#ff9a4a", 130.0, 0.9)
    K.light((0.0, 2.6, 7.4), "#ffd6a4", 230.0, 1.4)
    K.area((0.0, 9.0, 9.4), "#ffe8cc", 480.0, size=13.0)
    K.area((0.0, 21.0, 9.4), "#ffe8cc", 330.0, size=12.0)
    key = P.S.sun(1.3, 48.0, 34.0, "#ffe8cc", 5.0, True)
    key.name = "pk_gl_key"
