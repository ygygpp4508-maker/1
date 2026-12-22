# -*- coding: utf-8 -*-
"""gp_stair: 26편 종탑 안 나무 계단 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 탑 안: 벽돌 벽 안쪽 면 x ±12, 뒤 y -13, 앞 y 17 (카메라가 밖이면 숨음). 높이 44.
- 층계참 무대 [-8..8, -4..14] 평평한 나무 바닥 z=0 (제자리 걷기·뛰기용, 바닥은 y 40 까지).
- 계단: 뒤 벽을 따라 화면 왼쪽(+x 8)에서 오른쪽(-x 8)으로 z 0->8, 이어 오른쪽 벽 z 8->16, 앞 벽 16->24, 왼쪽 벽 24->32.
- 작은 등 하나: 뒤 벽 (4.2, z 9.2). 뒤 벽과 오른쪽 벽 위에 좁은 아치 창.
룩: gp_stair_night.
"""
import math
import random

import gp_kitb as G

X, YB, YF, H, W = 12.0, -13.0, 17.0, 44.0, 4.0


def flight(p, d, side, L, z0, z1, n, mats):
    """p 시작 모서리(벽 쪽 아래), d 오르는 방향, side 벽에서 방 쪽 방향. 폭 W."""
    tread, body, rail = mats
    run, rise = L / n, (z1 - z0) / n
    at = lambda u, v: (p[0] + d[0] * u + side[0] * v, p[1] + d[1] * u + side[1] * v)                       # noqa: E731
    size = lambda u, v, h: (u, v, h) if d[0] else (v, u, h)                                               # noqa: E731
    B, T = G.Batch("gp_st_body"), G.Batch("gp_st_tread")
    for k in range(n):
        z = z0 + rise * (k + 1)
        c = at(run * (k + 0.5), W / 2)
        T.box((*at(run * (k + 0.5) - 0.07, W / 2), z - 0.11), size(run + 0.14, W, 0.22), tread)
        lo = max(z - 1.15, z0 - 0.3)
        B.box((*c, (lo + z - 0.2) / 2), size(run, W - 0.3, z - 0.2 - lo), body)
    G.bev(T.build(), 0.05)
    B.build()
    R = G.Batch("gp_st_rail")
    sl = (z1 - z0) / L
    v = W - 0.16
    G.beam(R, (*at(-0.2, v + 0.12), z0 + 0.0 - 0.2 * sl), (*at(L + 0.1, v + 0.12), z1 + 0.1 * sl), 0.34, 1.0, rail)                       # 옆판
    G.beam(R, (*at(-0.1, v), z0 + rise + 2.5), (*at(L + 0.1, v), z1 + rise + 2.5), 0.42, 0.34, rail)                                        # 손잡이
    for k in range(0, n, 2):
        u = run * (k + 0.5)
        z = z0 + rise * (k + 1)
        R.box((*at(u, v), z + 1.15), (0.26, 0.26, 2.5), rail)
    G.bev(R.build(), 0.05)


def build(rng, lk):
    rng = random.Random(2602)
    # 벽돌은 x 벽·y 벽 재질을 따로 (재질이 벽 방향을 따라 줄을 맞춤)
    bx = G.brick_mat("gp_st_brx", ("#94687a", "#a07284", "#865e74"), "#6c5470", 2.4, 1.05, 0.13, "x")
    by = G.brick_mat("gp_st_bry", ("#94687a", "#a07284", "#865e74"), "#6c5470", 2.4, 1.05, 0.13, "y")
    trim = G.M("gp_st_trim", "#b9a6b4", 0.85)
    wood, wood2, rail = G.M("gp_st_tread", "#c98d5a", 0.6), G.M("gp_st_body", "#8c5c44", 0.8), G.M("gp_st_rail", "#a8704a", 0.6)
    F = G.Batch("gp_st_floor")
    F.box((0.0, (YB + 40.0) / 2, -0.5), (2 * X + 1.6, 40.0 - YB + 1.6, 1.0), G.planks("gp_st_floor", ("#b57f54", "#c08a5e", "#aa764e"), 1.9, 0.6, axis="x", seam="#8a5c40"))
    F.build()
    B = G.Batch("gp_st_back")
    G.arch_wall(B, "x", YB, 1, -X - 0.5, X + 0.5, H, [(-4.0, 3.2, 12.6, 16.2), (4.6, 3.2, 21.0, 24.6)], bx, thick=1.2, trim=trim)
    B.build()
    with G.cut((X - 0.2, 0.0, 0.0), (-1.0, 0.0, 0.0)):
        B = G.Batch("gp_st_left")
        G.arch_wall(B, "y", X, -1, YB - 0.4, YF + 0.4, H, [(-4.0, 3.2, 13.0, 16.6)], by, thick=1.2, trim=trim)
        B.build()
        flight((X, 11.0), (0, -1), (-1, 0), 20.0, 24.0, 32.0, 14, (wood, wood2, rail))
    with G.cut((-X + 0.2, 0.0, 0.0), (1.0, 0.0, 0.0)):
        B = G.Batch("gp_st_right")
        G.arch_wall(B, "y", -X, 1, YB - 0.4, YF + 0.4, H, [(3.0, 3.2, 4.2, 7.6)], by, thick=1.2, trim=trim)
        B.build()
        flight((-X, -9.0), (0, 1), (1, 0), 20.0, 8.0, 16.0, 14, (wood, wood2, rail))
        P = G.Batch("gp_st_post")                                          # 오른쪽 계단 받침 기둥
        P.box((-X + W - 0.5, 11.4, 7.6), (0.7, 0.7, 15.4), wood2)
        G.bev(P.build(), 0.08)
    with G.cut((0.0, YF - 0.2, 0.0), (0.0, -1.0, 0.0)):
        B = G.Batch("gp_st_front")
        G.arch_wall(B, "x", YF, -1, -X - 0.5, X + 0.5, H, [(0.0, 4.6, -0.1, 5.4)], bx, thick=1.2, trim=trim)
        B.box((0.0, YF + 0.5, 3.9), (4.8, 0.3, 8.2), G.M("gp_st_door", "#7c5140", 0.7))
        B.build()
        flight((-8.0, YF), (1, 0), (0, -1), 16.0, 16.0, 24.0, 14, (wood, wood2, rail))
    flight((8.0, YB), (-1, 0), (0, 1), 16.0, 0.0, 8.0, 14, (wood, wood2, rail))
    L = G.Batch("gp_st_land")                                              # 모퉁이 참
    for (x, y, z) in ((-X + W / 2, YB + W / 2, 8.0), (-X + W / 2, YF - 3.0, 16.0), (X - W / 2, YF - 3.0, 24.0), (X - W / 2, YB + W / 2, 32.0)):
        L.box((x, y, z - 0.3), (W + 0.02, W + 0.02 if y < 0 else 6.0, 0.52), wood)
    L.box((-X + W - 0.45, YB + W - 0.45, 3.7), (0.7, 0.7, 7.5), wood2)
    L.box((-X + W - 0.36, YB + W - 0.36, 9.4), (0.42, 0.42, 3.4), rail)
    L.box((X - W + 0.05, YB + W - 0.1, 1.9), (0.5, 0.5, 4.0), rail)              # 첫 계단 엄지 기둥
    G.bev(L.build(), 0.07)
    K = G.SB("gp_st_knob")
    G.ball(K, (X - W + 0.05, YB + W - 0.1, 4.1), 0.42, 0.42, 0.42, wood, 20, 12)
    K.build()
    # ---------------- 위쪽 들보와 지붕 (올려다볼 때)
    B = G.Batch("gp_st_beam")
    for z in (34.0, 39.0):
        for y in (-7.0, 2.0, 11.0):
            B.box((0.0, y, z + (0.5 if y == 2.0 else 0.0)), (2 * X + 0.6, 0.9, 0.9), wood2)
    B.box((0.0, 2.0, H + 0.2), (2 * X + 2.4, YF - YB + 3.0, 0.6), G.M("gp_st_roof", "#4a4468", 0.95))
    B.build()
    # ---------------- 계단 밑: 궤짝과 통 (글씨 없음)
    G.rbox("gp_st_crate", (-1.4, -11.0, 1.05), (2.2, 2.0, 2.1), G.M("gp_st_cr", "#a87850", 0.7), bevel=0.1, yaw=8)
    R = G.Batch("gp_st_barrel")
    ov = lambda r, z: G.oval(-4.6, -11.2, z, r, r, 32)                                                    # noqa: E731
    G.loft(R, [ov(0.95, 0.0), ov(1.16, 0.8), ov(1.2, 1.35), ov(1.14, 1.9), ov(0.95, 2.7)], G.M("gp_st_brl", "#9c6a48", 0.7))
    for z, r in ((0.62, 1.2), (2.1, 1.17)):
        G.loft(R, [ov(r - 0.1, z - 0.18), ov(r + 0.03, z - 0.14), ov(r + 0.03, z + 0.14), ov(r - 0.1, z + 0.18)], G.M("gp_lamp_iron", "#3a3f52", 0.45, spec=0.5), False, False)
    G.smooth(R.build())
    # ---------------- 창밖 달 + 빛
    G.moon(52.0, -400.0, 170.0, 26.0)
    G.lantern(4.2, YB, 9.2, (0.0, 1.0), 900.0)
    k = G.area((5.0, 13.0, 15.0), "#cfdcff", 1500.0, size=5.0, rot=(math.radians(38), 0.0, math.radians(155)))
    k.data.use_shadow = True                                               # 인물 그림자용 큰 빛
    G.area((-5.0, -6.0, 15.0), "#9cb8ff", 700.0, size=7.0)
    G.area((0.0, 4.0, 26.0), "#90acf4", 1500.0, size=12.0)
    G.front_fill("#cdd6ff", 0.62)
