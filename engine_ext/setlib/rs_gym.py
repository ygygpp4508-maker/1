# -*- coding: utf-8 -*-
"""rs_gym: 35편 로봇 학교 체육관 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 방 x -11..11, 뒤 벽 y=-9, 앞 벽 y=22 (카메라가 밖이면 숨음), 천장 13. 바닥·천장·옆벽은 y=46 까지 뻗음.
- 뒤 벽 가운데 농구대: 판 (0,-7.6,9.7), 림 (0,-6.1,8.5) 반지름 1.05. 양옆 둥근 창 x ±5.1, z 8.3, 반지름 2.
- 뜀틀 (5.0,-4.6) 폭 3.4 높이 3.5 (화면 왼쪽), 공 수레 (-5.2,-5.2) (화면 오른쪽).
- 앞 무대 [-8..8, -2..18] 비어 있음. 바닥의 둥근 띠와 선은 재질 안의 색 (두께 0).
룩: rs_gym_day
"""
import math

import rs_kitc as K
import sets as S

M = K.M
X, YB, YF, YE, CEIL = 11.0, -9.0, 22.0, 46.0, 13.0


def build(rng, lk):
    wall, trim = M("rs_g_wall", "#9fd2dc", 0.92, spec=0.05), M("rs_g_trim", "#f4f2fb", 0.6, spec=0.2)
    pads = [M("rs_g_pad%d" % i, c, 0.9, spec=0.06) for i, c in enumerate(("#5d62b8", "#7f78d0"))]
    F = K.Batch("rs_g_floor")
    wh = "#fff4dc"
    F.box((0.0, (YE + YB - 0.8) / 2, -0.5), (2 * X + 1.6, YE - YB + 0.8, 1.0),
          K.band_floor("rs_g_floor", ("#e6b67c", "#dfad72"), 1.8, [("x", 8.6, 0.16, wh), ("x", -8.6, 0.16, wh)], rough=0.6,
                       rings=((0.0, 7.0, 0.0, 3.7, "#7cc4cc"), (0.0, 7.0, 3.7, 4.0, wh), (0.0, -7.0, 6.1, 6.4, wh))))
    F.build()
    with K.cut((0.0, YB + 0.3, 0.0), (0.0, 1.0, 0.0)):
        B = K.Batch("rs_g_back")
        K.round_wall(B, YB, [(-5.1, 8.3, 2.0), (5.1, 8.3, 2.0)], -X - 0.8, X + 0.8, CEIL + 0.2, wall)
        B.build()
        for k in range(8):                                                         # 푹신한 벽 매트
            K.rbox("rs_g_mat", (-9.55 + 2.73 * k, YB + 0.14, 1.95), (2.62, 0.5, 3.9), pads[k % 2], bevel=0.16, seg=4)
        K.rbox("rs_g_rail", (0.0, YB + 0.16, 4.2), (2 * X, 0.6, 0.34), M("rs_g_yel", "#ffd268", 0.75, spec=0.12), bevel=0.12, seg=4)
        B = K.SB("rs_g_win")
        for s in (-1, 1):
            K.window_ring(B, s * 5.1, YB + 0.05, 8.3, 2.0, trim)
        B.build()
        hoop(trim)
    K.city(YB)
    vault()
    balls(trim)
    for s in (-1, 1):
        with K.cut((s * (X - 0.3), 0.0, 0.0), (-s * 1.0, 0.0, 0.0)):
            B = K.Batch("rs_g_side")
            B.box((s * (X + 0.4), (YB + YE) / 2, CEIL / 2), (0.8, YE - YB + 1.6, CEIL + 0.4), wall)
            B.build()
            for k in range(20):
                K.rbox("rs_g_mats", (s * (X - 0.14), YB + 1.75 + 2.73 * k, 1.95), (0.5, 2.62, 3.9), pads[k % 2], bevel=0.16, seg=4)
            K.rbox("rs_g_rails", (s * (X - 0.16), (YB + YE) / 2 + 0.25, 4.2), (0.6, YE - YB - 0.6, 0.34), M("rs_g_yel", "#ffd268", 0.75, spec=0.12), bevel=0.12, seg=4)
            G = K.SB("rs_g_pan")
            for j, y in enumerate((-3.5, 4.5, 12.5, 20.5, 28.5, 36.5)):
                K.cyl(G, (s * (X + 0.05), y, 8.3), (-s, 0, 0), 2.0, 0.3, (pads[0], M("rs_g_or", "#ffa95c", 0.85, spec=0.08), pads[1])[j % 3], sides=64)
                K.torus(G, (s * (X - 0.24), y, 8.3), 2.0, 0.2, trim, "x", 64, 14)
                ic = (K.star_pts(y, 8.3, 1.15), K.gear_pts(y, 8.3, 1.15), K.heart_pts(y, 8.25, 1.15))[(j + (s > 0)) % 3]
                K.plate(G, ic, s * (X - 0.2), s * (X - 0.44), M("rs_g_ic", "#fff3d0", 0.8, spec=0.1), axis="x", b=0.05)
            G.build(shadows=False)
    with K.cut((0.0, YF - 1.0, 0.0), (0.0, -1.0, 0.0)):
        B = K.Batch("rs_g_front")
        B.box((0.0, YF + 0.4, CEIL / 2), (2 * X + 0.1, 0.8, CEIL + 0.3), wall)
        B.build()
        G = K.SB("rs_g_door")
        for s in (-1, 1):
            K.rbox("rs_g_dr", (s * 1.72, YF - 0.12, 3.75), (3.3, 0.4, 7.5), M("rs_g_drm", "#ffa95c", 0.8, spec=0.1), bevel=0.16, seg=4)
            K.cyl(G, (s * 1.72, YF - 0.24, 5.2), (0, -1, 0), 0.9, 0.2, M("rs_g_glass", "#d8f2fa", 0.5, spec=0.2), sides=48)
            K.capsule(G, (s * 0.5, YF - 0.55, 2.9), (s * 0.5, YF - 0.55, 4.1), 0.13, trim, 18)
            for k in range(2):
                K.rbox("rs_g_matf", (s * (5.4 + 2.73 * k), YF - 0.14, 1.95), (2.62, 0.5, 3.9), pads[k % 2], bevel=0.16, seg=4)
            K.torus(G, (s * 7.0, YF - 0.12, 8.3), 1.8, 0.24, trim, "y", 64, 14)
            K.plate(G, K.star_pts(s * 7.0, 8.3, 1.2), YF + 0.02, YF - 0.24, M("rs_g_or", "#ffa95c", 0.85, spec=0.08), b=0.06)
        K.tube_loop(G, K.arch(0.0, YF - 0.28, 7.5, 8.1, 1.3), 0.24, trim, 18, closed=False)
        G.build()
    with K.cut((0.0, 0.0, CEIL + 0.22), (0.0, 0.0, -1.0)):
        B = K.Batch("rs_g_ceil")
        B.box((0.0, (YE + YB - 0.8) / 2, CEIL + 0.45), (2 * X + 1.6, YE - YB + 0.8, 0.9), K.ceil_mat("rs_g_ceil", "#e6e6f6", 0.2))
        B.build()
        for y in (-5.5, 3.5, 12.5, 21.5, 30.5, 39.5):
            K.rbox("rs_g_beam", (0.0, y, CEIL - 0.25), (2 * X + 0.3, 1.0, 0.9), M("rs_g_beam", "#8a94d4", 0.75, spec=0.1), bevel=0.2, seg=4)
        L = K.SB("rs_g_lamp")
        for y in (-1.0, 8.0, 17.0, 26.0, 35.0):
            for x in (-4.6, 4.6):
                K.lathe(L, x, y, [(0.05, CEIL + 0.1), (1.5, CEIL + 0.1), (1.55, CEIL - 0.24), (1.4, CEIL - 0.36), (0.05, CEIL - 0.36)], trim, 52)
                K.lathe(L, x, y, [(0.05, CEIL - 0.26), (1.16, CEIL - 0.26), (1.12, CEIL - 0.44), (0.9, CEIL - 0.52), (0.05, CEIL - 0.56)], K.glow("#fff6dc", 1.0), 48)
        L.build(shadows=False)
    k = K.area((0.8, 6.5, CEIL - 1.6), "#fff4e4", 680.0, size=8.0)
    k.data.specular_factor = 0.2
    for y, e in ((-3.5, 260.0), (27.0, 400.0), (37.0, 400.0)):
        a = K.area((0.0, y, CEIL - 1.6), "#fff4e4", e, size=7.0)
        a.data.use_shadow, a.data.specular_factor = False, 0.1
    K.front_fill("#fff4ea", 0.72).data.specular_factor = 0.1
    S.sun(0.4, 14.0, 180.0, "#fff0dc", 20.0, False).data.specular_factor = 0.0


def hoop(trim):
    y = YB + 1.4
    navy, orange = M("rs_g_navy", "#4c50a4", 0.7, spec=0.12), M("rs_g_or2", "#ff8a3c", 0.6, spec=0.2)
    B = K.SB("rs_g_hoop")
    for s in (-1, 1):
        K.capsule(B, (s * 0.9, YB + 0.1, 8.7), (s * 0.9, y - 0.1, 9.2), 0.17, navy, 20)
    K.plate(B, K.rpath(0.0, 9.7, 4.6, 3.2, 0.5), y - 0.15, y + 0.2, navy, b=0.08)
    K.plate(B, K.rpath(0.0, 9.7, 4.1, 2.7, 0.36), y + 0.05, y + 0.28, trim, b=0.05)
    K.tube_loop(B, [(u, y + 0.3, v) for u, v in K.rpath(0.0, 9.45, 1.7, 1.3, 0.2)], 0.12, orange)
    cy, z, r = y + 1.5, 8.5, 1.05
    K.rbox("rs_g_brk", (0.0, y + 0.42, z), (0.9, 0.5, 0.36), orange, bevel=0.1, seg=4)
    K.torus(B, (0.0, cy, z), r, 0.14, orange, "z", 60, 16)
    for k in range(10):
        a = 2 * math.pi * k / 10
        K.capsule(B, (r * math.cos(a), cy + r * math.sin(a), z - 0.08), (0.62 * r * math.cos(a + 0.3), cy + 0.62 * r * math.sin(a + 0.3), z - 1.5), 0.075, trim, 14)
    for q, d in ((0.83, 0.75), (0.62, 1.5)):
        K.torus(B, (0.0, cy, z - d), r * q, 0.085, trim, "z", 52, 12)
    B.build()


def vault():
    """뜀틀: 아래가 넓은 네 단 + 푹신한 윗면, 앞에 낮은 구름판."""
    x, y = 5.0, -4.6
    w = [M("rs_g_v%d" % i, c, 0.75, spec=0.12) for i, c in enumerate(("#f2c98c", "#e9bb78"))]
    B = K.SB("rs_g_vlt")
    for j in range(4):
        z0, a, b = 0.72 * j, 1.75 - 0.11 * j, 1.05 - 0.07 * j
        K.loft(B, [K.oval(x, y, z, a - 0.11 * t - e, b - 0.07 * t - e, 48, 7.0) for z, t, e in ((z0 + 0.02, 0.0, 0.08), (z0 + 0.09, 0.0, 0.0), (z0 + 0.6, 1.0, 0.0), (z0 + 0.67, 1.0, 0.08))], w[j % 2])
        K.loft(B, [K.oval(x, y + b - 0.05, z0 + 0.36 + dz, 0.4 * q, 0.1, 32, 3.0) for dz, q in ((-0.12, 0.8), (-0.06, 1.0), (0.06, 1.0), (0.12, 0.8))], M("rs_g_vh", "#8a5c3c", 0.85, spec=0.06))
    K.loft(B, [K.oval(x, y, z, 1.36 * q, 0.84 * q, 48, 5.0) for z, q in ((2.84, 0.94), (2.94, 1.02), (3.3, 1.02), (3.45, 0.94), (3.52, 0.7))], M("rs_g_vt", "#ff9a5c", 0.95, spec=0.05))
    B.build()
    K.rbox("rs_g_brd", (x, y + 2.35, 0.24), (2.0, 1.3, 0.2), M("rs_g_brdm", "#6fd0bc", 0.8, spec=0.1), bevel=0.08, seg=4, rot=(math.radians(10.0), 0.0, 0.0))


def balls(trim):
    x, y = -5.2, -5.2
    navy = M("rs_g_navy", "#4c50a4", 0.7, spec=0.12)
    K.rbox("rs_g_cart", (x, y, 0.78), (3.6, 1.9, 0.9), navy, bevel=0.22, seg=5)
    B = K.SB("rs_g_ball")
    for sx in (-1, 1):
        for sy in (-1, 1):
            K.ball(B, (x + sx * 1.35, y + sy * 0.6, 0.22), 0.22, 0.22, 0.22, trim, 24, 14)
    cs = [M("rs_g_bl%d" % i, c, 0.65, spec=0.18) for i, c in enumerate(("#ff9650", "#6fd0e0", "#ffd45e", "#f58cb0"))]
    for dx, dy, z, c in ((-1.12, 0.1, 1.7, 0), (0.0, 0.12, 1.72, 1), (1.12, 0.1, 1.7, 2), (-0.56, 0.0, 2.58, 3), (0.56, 0.0, 2.58, 0)):
        K.ball(B, (x + dx, y + dy, z), 0.55, 0.55, 0.55, cs[c], 40, 24)
        K.torus(B, (x + dx, y + dy, z), 0.545, 0.05, trim, "x", 44, 10)
    B.build()
