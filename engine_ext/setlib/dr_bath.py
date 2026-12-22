# -*- coding: utf-8 -*-
"""dr_bath: 23편 욕실 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0)
- 바닥 [-7..7, -6..6], 천장 9.6. 벽 안쪽 면 y=-6, x=±7, y=6 (바닥·천장·옆벽은 넓은 장면용으로 y=45 까지 뻗음). 민트 타일 한 칸 2 (재질 안).
- 욕조: 가운데 (0,-2.6), 길이 6 (x -3..3), 폭 3.5, 테 윗면 z 2.2, 물 면 z 1.7 (밝은 하늘색 불투명).
  가운데 |x|<1.5 는 비움 → 펭귄 (0,-2.6), 물 면 1.7. 거품 덩어리는 양 끝. 물에 앉은 상반신 소품은 물 면 아래로 0.3 넣으면 이음매가 안 보임.
- 문 자리: 오른쪽 벽(-x) 구멍 가운데 y=1.6, 폭 4.2, 높이 7.2. dr_door_* 를 (-7, 1.6, 0) 에 yaw -90 (앞이 +x 방 안쪽)으로 세움.
  문을 안 세워도 구멍 뒤 따뜻한 복도 벽이 보임.
- 변기 (5.1,-5): 왼쪽 뒤. 세면대·거울: 왼쪽 벽(+x) y 0..4, 윗면 3.0. 높은 창: 뒤 벽 x=0.
룩: dr_bath. 카메라가 벽 밖이면 그 벽과 붙은 것이 숨는다.
"""
import math
import random

import cl_kit as C
import dr_kita as D

X, Y, CEIL = 7.0, 6.0, 9.6
YE = 45.0            # 바닥·천장·옆벽이 앞으로 뻗는 끝
TX, TY = 0.0, -2.6


def floor_mat(name):
    """흰·연민트 큰 타일 + 둥근 욕실 깔개 (두께 0)."""
    n = D.Nodes(name, 0.3, 0.4)
    u, v = n.math("DIVIDE", n.x, 2.0), n.math("DIVIDE", n.y, 2.0)
    par = n.math("FLOORED_MODULO", n.math("ADD", n.math("FLOOR", u), n.math("FLOOR", v)), 2.0)
    col = n.mix(n.math("GREATER_THAN", par, 0.5), "#f7f8f4", "#dcefe8")
    dx, dy = n.math("DIVIDE", n.x, 1.5), n.math("SUBTRACT", n.y, 1.4)
    r = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", dx, dx), n.math("MULTIPLY", dy, dy)))
    for rad, c in ((1.6, "#f2a65e"), (1.34, "#fbe6c2")):
        col = n.mix(n.math("LESS_THAN", r, rad), col, c)
    return n.done(col)


def tub(B, H):
    por = D.M("dr_por", "#fdfdfb", 0.2, spec=0.5)
    gold = D.M("dr_bt_gold", "#e0b452", 0.3, spec=0.6)
    O = lambda rx, ry, z: C.oval(TX, TY, z, rx, ry, 64, 2.5)      # noqa: E731
    C.loft(B, [O(1.9, 0.9, 0.42), O(2.3, 1.2, 0.5), O(2.55, 1.42, 0.85), O(2.72, 1.55, 1.4), O(2.84, 1.62, 1.95),
               O(2.98, 1.73, 2.04), O(3.0, 1.75, 2.14), O(2.92, 1.68, 2.22), O(2.74, 1.52, 2.2), O(2.66, 1.45, 2.1), O(2.6, 1.4, 1.5)], por, True, False)
    C.loft(B, [O(2.67, 1.46, 1.5), O(2.67, 1.46, 1.7)], D.M("dr_bt_water", "#8edcf4", 0.12, spec=0.5), False, True)
    for sx in (-1, 1):
        for sy in (-1, 1):
            D.ball(B, (TX + sx * 1.9, TY + sy * 0.9, 0.24), 0.32, 0.3, 0.32, gold, 20, 11)
    D.cyl(H, (TX + 2.4, TY - 1.95, 0.0), (0, 0, 1), 0.13, 3.3, gold, sides=18)      # 바닥에서 선 수도꼭지 (욕조 뒤쪽)
    D.capsule(H, (TX + 2.4, TY - 1.95, 3.3), (TX + 2.15, TY - 1.05, 3.2), 0.13, gold, 18)
    D.ball(H, (TX + 2.4, TY - 1.95, 3.62), 0.24, 0.24, 0.18, D.M("dr_por", "#fdfdfb", 0.2), 18, 10)
    foam = D.M("dr_foam", "#ffffff", 0.75, spec=0.2)
    foam2 = D.M("dr_foam2", "#e9f6fb", 0.75, spec=0.2)
    pts = [(-2.2, 0.1, 0.55), (-1.75, 0.75, 0.46), (-1.8, -0.7, 0.5), (-2.35, -0.55, 0.36), (-2.3, 0.62, 0.36), (-1.45, 0.1, 0.33),
           (2.15, 0.2, 0.52), (1.75, -0.65, 0.5), (1.8, 0.8, 0.42), (2.3, -0.4, 0.38), (1.45, 0.25, 0.3),
           (-0.7, -1.08, 0.36), (0.2, -1.12, 0.42), (1.0, -1.08, 0.36), (-0.95, 1.12, 0.26), (0.75, 1.12, 0.25)]
    for k, (x, y, r) in enumerate(pts):
        D.ball(B, (TX + x, TY + y, 1.72 + r * 0.3), r, r, r * 0.85, foam if k % 3 else foam2, 22, 12)


def toilet(B, x, y0):
    """둥근 변기, 뚜껑 닫힘. y0 = 뒤 벽 면."""
    por, seat = D.M("dr_por", "#fdfdfb", 0.2, spec=0.5), D.M("dr_seat", "#f7d9a6", 0.35)
    cy = y0 + 2.75
    O = lambda ry, rx, z, dy=0.0: C.oval(x, cy + dy, z, rx, ry, 44, 2.3)      # noqa: E731
    C.loft(B, [O(0.95, 0.68, -0.03, -0.4), O(0.92, 0.66, 0.2, -0.4), O(0.82, 0.56, 0.55, -0.35), O(1.05, 0.78, 0.95, -0.12), O(1.32, 1.0, 1.35), O(1.36, 1.03, 1.5), O(1.3, 0.97, 1.56)], por)
    C.loft(B, [O(1.36, 1.03, 1.6), O(1.42, 1.09, 1.68), O(1.42, 1.09, 1.8), O(1.34, 1.02, 1.88), O(0.6, 0.45, 1.93)], seat)
    C.rbox("dr_tank", (x, y0 + 0.72, 2.7), (2.3, 1.15, 2.3), por, bevel=0.2, seg=4)
    C.rbox("dr_tankl", (x, y0 + 0.74, 3.94), (2.5, 1.32, 0.32), por, bevel=0.13, seg=4)
    C.rbox("dr_tankn", (x, y0 + 1.1, 1.05), (1.2, 1.6, 1.4), por, bevel=0.2, seg=4)


def build(rng, lk):
    rng = random.Random(2302)
    t1, t2, gr = "#b4e8d6", "#c6f0e2", "#f3fbf7"
    wxz = D.tile_mat("dr_bt_xz", t1, t2, gr, 2.0, "xz", off=(1.0, 0.0), rough=0.35)
    wyz = D.tile_mat("dr_bt_yz", t1, t2, gr, 2.0, "yz", off=(0.0, 0.0), rough=0.35)
    white = D.M("dr_bt_white", "#fcfcf8", 0.55)
    band = D.M("dr_bt_band", "#f2a65e", 0.45)
    wood = D.M("dr_bt_wood", "#d09a62", 0.5)
    gold = D.M("dr_bt_gold", "#e0b452", 0.3, spec=0.6)
    F = C.Batch("dr_bt_floor")
    F.box((0.0, 0.0, -0.5), (15.2, 13.2, 1.0), D.cached("dr_bt_floor", floor_mat))
    F.box((0.0, (6.6 + YE) / 2, -0.5), (15.0, YE - 6.6, 1.0), D.cached("dr_bt_floor", floor_mat))      # 카메라가 벽 밖일 때 앞바닥이 끊겨 보이지 않게
    F.box((13.1, (YE - 6.5) / 2, -0.5), (11.0, YE + 6.5, 1.0), D.cached("dr_bt_floor", floor_mat))
    F.build()

    def tile_wall(B, axis, face, n, a0, a1, holes=()):
        """타일 z 0..8 + 주황 띠 + 흰 윗벽."""
        D.wall_open(B, axis, face, n, a0, a1, 8.0, list(holes), wxz if axis == "x" else wyz)
        c = face - n * 0.25
        m, w = (a0 + a1) / 2, a1 - a0
        B.box((m, c, 8.8) if axis == "x" else (c, m, 8.8), (w, 0.5, 1.6) if axis == "x" else (0.5, w, 1.6), white)
        q = face + n * 0.02
        B.box((m, q, 8.0) if axis == "x" else (q, m, 8.0), (w - 0.5, 0.2, 0.36) if axis == "x" else (0.2, w - 0.5, 0.36), band)

    # ---------------- 뒤 벽: 높은 창, 욕조, 변기, 수건
    with D.cut((0.0, -Y + 0.3, 0.0), (0.0, 1.0, 0.0)):
        B = C.Batch("dr_bt_back")
        tile_wall(B, "x", -Y, 1, -7.5, 7.5)
        B.build()
        G, K = D.SB("dr_bt_win"), 48
        ring = lambda r, y: [(-1.2 + r * math.cos(-2 * math.pi * k / K), y, 5.6 + r * math.sin(-2 * math.pi * k / K)) for k in range(K)]      # noqa: E731
        C.loft(G, [ring(1.6, -6.1), ring(1.6, -5.78), ring(1.5, -5.7), ring(1.28, -5.7), ring(1.22, -5.78), ring(1.22, -6.1)], white, False, False)
        C.loft(G, [ring(1.26, -6.1), ring(1.26, -5.9)], D.glow("#e2f5ff", 1.25))
        toilet(G, 5.1, -Y)
        G.build()
        B = C.Batch("dr_bt_rail")                                         # 수건걸이 (욕조 오른쪽 뒤)
        D.cyl(B, (-6.3, -5.62, 5.3), (1, 0, 0), 0.1, 2.5, gold, sides=16)
        for x in (-6.2, -3.9):
            D.cyl(B, (x, -6.1, 5.3), (0, 1, 0), 0.12, 0.56, gold, sides=16)
        B.build()
        C.rbox("dr_towel", (-5.05, -5.6, 4.35), (1.7, 0.42, 2.2), D.M("dr_towel", "#f7c65a", 0.95, spec=0.05), bevel=0.18, seg=4)
        C.rbox("dr_towelb", (-5.05, -5.6, 3.75), (1.82, 0.54, 0.34), D.M("dr_towelb", "#fdf3da", 0.95, spec=0.05), bevel=0.1, seg=3)
    G, H = D.SB("dr_tub"), D.SB("dr_tubh")
    tub(G, H)
    G.build()
    H.build()
    # ---------------- 왼쪽(+x) 벽: 세면대 + 거울
    with D.cut((X - 0.3, 0.0, 0.0), (-1.0, 0.0, 0.0)):
        B = C.Batch("dr_bt_left")
        tile_wall(B, "y", X, -1, -6.0, YE)
        B.build()
        C.rbox("dr_van", (6.15, 2.0, 1.45), (1.9, 4.0, 2.6), wood, bevel=0.1)
        C.rbox("dr_vant", (6.05, 2.0, 2.88), (2.2, 4.3, 0.28), white, bevel=0.1)
        for sd in (-1, 1):
            C.rbox("dr_vand", (5.17, 2.0 + sd * 0.95, 1.5), (0.2, 1.7, 2.0), D.M("dr_bt_wood2", "#dcaa72", 0.5), bevel=0.08)
        G = D.SB("dr_bt_sink")
        for sd in (-1, 1):
            D.ball(G, (5.0, 2.0 + sd * 0.3, 1.8), 0.13, 0.13, 0.13, gold, 16, 9)
        C.loft(G, [C.oval(5.95, 2.0, z, rx, ry, 44, 2.3) for rx, ry, z in ((0.6, 0.9, 2.98), (0.86, 1.22, 3.36), (0.84, 1.2, 3.46), (0.74, 1.08, 3.44), (0.6, 0.86, 3.2), (0.1, 0.12, 3.14))], D.M("dr_por", "#fdfdfb", 0.2, spec=0.5))
        D.cyl(G, (6.84, 2.0, 2.98), (0, 0, 1), 0.12, 1.2, gold, sides=16)
        D.capsule(G, (6.84, 2.0, 4.18), (6.3, 2.0, 4.08), 0.12, gold, 16)
        for (y, c, h) in ((3.6, "#f0806a", 0.7), (3.95, "#6cb8dc", 0.55)):
            C.loft(G, [C.oval(6.5, y, z, r, r, 20) for r, z in ((0.17, 3.0), (0.18, 3.0 + h * 0.8), (0.08, 3.0 + h), (0.08, 3.14 + h))], D.M("dr_btl_" + c[1:], c, 0.4))
        ring = lambda r, x: [(x, 2.0 + r * math.cos(2 * math.pi * k / 48), 6.1 + r * math.sin(2 * math.pi * k / 48)) for k in range(48)]      # noqa: E731
        C.loft(G, [ring(1.6, 7.1), ring(1.6, 6.8), ring(1.5, 6.72), ring(1.3, 6.72), ring(1.24, 6.8), ring(1.24, 7.1)], gold, False, False)
        C.loft(G, [ring(1.28, 7.1), ring(1.28, 6.9)], D.M("dr_mirror", "#d8f0f4", 0.15, spec=0.6))
        G.build()
    # ---------------- 오른쪽(-x) 벽: 문 자리
    with D.cut((-X + 0.3, 0.0, 0.0), (1.0, 0.0, 0.0)):
        B = C.Batch("dr_bt_right")
        D.wall_open(B, "y", -X, 1, -6.0, YE, 8.0, [(1.6, 4.2, 0.0, 7.2)], wyz)
        B.box((-X - 0.25, (YE - 6.0) / 2, 8.8), (0.5, YE + 6.0, 1.6), white)
        B.box((-X + 0.02, (YE - 6.0) / 2, 8.0), (0.2, YE + 5.5, 0.36), band)
        B.box((-9.3, 1.6, 4.0), (0.4, 9.0, 9.4), D.M("dr_bt_hall", "#f0dcb8", 0.9))      # 복도 벽
        B.box((-8.4, 1.6, -0.5), (1.6, 9.0, 1.0), D.M("dr_bt_hallf", "#cf9c63", 0.6))
        B.build()
        G = D.SB("dr_bt_plant")
        D.pot_plant(G, -5.9, -4.6, 0.8, rng, "#f0936c")
        G.build()
    # ---------------- 앞 벽, 천장
    with D.cut((0.0, Y - 0.3, 0.0), (0.0, -1.0, 0.0)):
        B = C.Batch("dr_bt_front")
        tile_wall(B, "x", Y, -1, -7.1, 7.1)
        B.build()
    with D.cut((0.0, 0.0, CEIL + 0.22), (0.0, 0.0, -1.0)):
        B = C.Batch("dr_bt_ceil")
        B.box((0.0, (YE - 6.5) / 2, CEIL + 0.3), (15.0, YE + 6.5, 0.6), D.ceil_mat("dr_bt_ceil", "#fcfcf8", 0.25))
        B.build()
        G = D.SB("dr_bt_lamp")
        for y in (0.0, 16.0):
            C.loft(G, [C.oval(0, y, z, r, r, 48) for r, z in ((1.7, CEIL + 0.1), (1.7, CEIL - 0.22), (1.5, CEIL - 0.3))], gold)
            C.loft(G, [C.oval(0, y, z, r, r, 48) for r, z in ((1.4, CEIL - 0.1), (1.4, CEIL - 0.36), (1.1, CEIL - 0.46), (0.2, CEIL - 0.5))], D.glow("#fffaf0", 1.8))
        G.build()
    for y in (15.0, 30.0):                                               # 늘어난 앞쪽용 (그림자 없음)
        D.area((0.0, y, CEIL - 0.7), "#fff8ec", 330.0, size=7.0)
    k = D.area((1.0, 1.6, CEIL - 0.7), "#fff8ec", 330.0, size=4.5, rot=(math.radians(-14), 0.0, 0.0))
    k.data.use_shadow = True
    D.front_fill("#f6faff", 0.62)
    D.light((0.0, -3.0, 7.4), "#ffffff", 45.0, 1.5)
