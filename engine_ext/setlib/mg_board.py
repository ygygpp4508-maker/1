# -*- coding: utf-8 -*-
"""mg_board: 같은 교실의 칠판 쪽 (32편 engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0). 빈 무대 [-8..8, -6..16]
- 뒤 벽 y=-10: 짙은 초록 칠판 (가운데 (-2.3, -9.62, 6.2), 폭 11 높이 4.4, 앞면 y -9.62). 분필 답 소품 mg_mathboard 는 (-2.3, -9.5, 6.2).
- 화면 왼쪽(+x) 끝 뒤 벽에 앞문: 가운데 x 6.6, 폭 4, 높이 7.7. +door_open 이면 문이 열려 복도가 보임 (인물이 (6.6, -10.5) 에 설 수 있음).
- 교탁은 화면 오른쪽 (-6.2, -7.9), 윗면 z 3.3. 화면 오른쪽 벽(-x)에 큰 창 셋.
룩: mg_board_day, mg_board_sun.
"""
import mg_kita as W

K, P = W.K, W.P
YB = -10.0


def build(rng, lk):
    sun, op = lk.get("mg") == "sun", bool(lk.get("door_open"))
    W.shell(-1, sun, YB)
    W.window_wall(-1, sun, (-5.6, 1.4, 8.4))
    W.low_shelf(-1, -2.4, 12.0)
    W.outside(-1, sun, 8.0)
    dx, bx = 6.6, -2.3
    with K.cut((0.0, YB + 0.3, 0.0), (0.0, 1.0, 0.0)):
        B = K.Batch("mg_bback")
        K.wall_open(B, "x", YB, 1, -W.X - 0.5, W.X + 0.5, W.CEIL, [(dx, 4.0, 0.0, 7.7)], P("#f6ecd8", 0.9))
        B.build()
        W.doorway(dx, YB, "y+", op, 1)
        if op:
            W.corridor("y+", dx, YB, sun)
        B = W.SB("mg_brd")
        wood, low = P("#c98f55", 0.6, 0.2), P("#6d9577", 0.85)
        for a, b in ((-9.9, dx - 2.42), (dx + 2.42, 9.9)):
            W.plate(B, ((a + b) / 2, YB - 0.02, 1.22), b - a, 2.66, 0.14, low, 0.05, 0.03, "y+")
            W.plate(B, ((a + b) / 2, YB - 0.02, 2.62), b - a, 0.28, 0.24, wood, 0.08, 0.05, "y+")
        W.plate(B, (bx, YB - 0.04, 6.2), 12.0, 5.4, 0.36, wood, 0.34, 0.1, "y+")
        W.plate(B, (bx, YB + 0.2, 6.2), 11.0, 4.4, 0.18, K.cached("mg_boardm", lambda nm: K.C.noise(nm, "#2f6350", "#2b5c4a", scale=0.3, rough=0.94)), 0.2, 0.04, "y+")
        W.plate(B, (bx, YB + 0.62, 3.5), 11.2, 0.72, 0.22, wood, 0.1, 0.06)
        for x, c in ((-6.0, "#fffaf0"), (-5.1, W.GOLD), (-4.2, "#f2a08c"), (0.4, "#fffaf0")):
            K.capsule(B, (x - 0.26, YB + 0.66, 3.82), (x + 0.26, YB + 0.66, 3.82), 0.1, P(c, 0.9), 14)
        W.plate(B, (1.8, YB + 0.62, 3.72), 1.1, 0.44, 0.2, P("#c98f55", 0.6, 0.2), 0.1, 0.05)
        W.plate(B, (1.8, YB + 0.62, 3.9), 1.0, 0.36, 0.2, P(W.RED, 0.9), 0.08, 0.05)
        for x, z, c in ((2.55, 7.9, W.RED), (2.55, 7.2, W.GOLD), (-7.2, 7.9, "#7fb0d8")):                     # 굵은 자석
            K.cyl(B, (x, YB + 0.3, z), (0, 1, 0), 0.22, 0.24, P(c, 0.5, 0.3), sides=28)
        W.clock(B, (dx, YB, 9.15), "y+", 0.6)
        # 교탁
        px, py = -6.2, -7.9
        W.plate(B, (px, py, 0.0), 3.0, 1.5, 3.1, P("#d9a468", 0.6, 0.2), 0.16, 0.07)
        W.plate(B, (px, py, 3.06), 3.4, 1.8, 0.24, P("#c98f55", 0.6, 0.2), 0.2, 0.08)
        W.plate(B, (px, py + 0.72, 1.6), 2.3, 2.1, 0.12, P(W.MOSS, 0.75), 0.2, 0.05, "y+")
        W.shape(B, (px, py + 0.82, 1.6), W.star_pts(0.7), 0.12, P(W.GOLD, 0.85), "y+", 0.04)
        W.plant(B, px + 1.05, py - 0.1, 3.3, 0.6, "#7fb0c4", 6)
        for k, (c, w) in enumerate((("#5b9fb8", 1.2), (W.RED, 1.05))):
            W.plate(B, (px - 0.6, py, 3.3 + 0.2 * k), w, 0.85, 0.2, P(c, 0.8), 0.08, 0.04, yaw=(5, -8)[k])
        # 문 옆 화분, 창가 구석 큰 화분
        W.plant(B, 9.25, YB + 1.1, 0.0, 1.35, W.RED, 8)
        W.plant(B, -9.0, YB + 1.0, 0.0, 1.5, "#e8a070", 9)
        W.done(B)
        W.garland("mg_flagb", -9.6, 9.6, YB + 1.3, 10.98, 0.35, 21, (W.RED, W.GOLD, "#7fb0d8", W.MOSS, "#fff6e0", "#f2a08c"))
    # ---------------- 문 쪽 벽 (+x): 게시판
    with K.cut((W.X - 0.3, 0.0, 0.0), (-1.0, 0.0, 0.0)):
        B = W.SB("mg_bside")
        x = W.X + 0.04
        W.plate(B, (x, -1.0, 6.2), 9.0, 3.6, 0.28, wood, 0.26, 0.08, "x-")
        W.plate(B, (x - 0.18, -1.0, 6.2), 8.4, 3.0, 0.14, P("#9cc4a0", 0.95), 0.2, 0.04, "x-")
        for k, c in enumerate(("#fffaf0", W.GOLD, "#f2a08c", "#7fb0d8", "#fffaf0")):
            y, z = -4.2 + 1.6 * k, 6.2 + 0.45 * (k % 2 - 0.5)
            if k % 2:
                W.flower(B, (x - 0.3, y, z), 0.74, c, W.RED, "x-")
            else:
                W.plate(B, (x - 0.3, y, z), 1.2, 1.7, 0.1, P(c, 0.9), 0.08, 0.03, "x-")
                W.ball(B, (x - 0.42, y, z + 0.66), 0.1, 0.13, 0.13, P(W.RED, 0.6), 14, 9)
        W.done(B)
    for i, (x, y, L, fn) in enumerate(((-7.0, -5.5, 1.2, W.paper_ball(0.74, "#f2a08c", W.GOLD)), (7.6, -4.5, 1.0, W.paper_star(0.7, W.GOLD)), (7.0, 2.0, 1.0, W.paper_ball(0.7, "#8cc4dc", "#fffaf0")), (-7.0, 2.5, 0.9, W.paper_star(0.7, W.RED)))):
        W.hang("mg_hangb%d" % i, x, y, W.CEIL - 0.02 - L, L, fn, i * 1.3)
    with K.cut((0.0, W.YF - 2.0, 0.0), (0.0, -1.0, 0.0)):
        B = K.Batch("mg_bfront")
        K.wall_open(B, "x", W.YF, -1, -W.X - 0.1, W.X + 0.1, W.CEIL + 0.05, [], P("#f6ecd8", 0.9))
        B.build()
    W.lights(sun, -1)
