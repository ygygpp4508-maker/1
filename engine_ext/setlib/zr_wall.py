# -*- coding: utf-8 -*-
"""zr_wall: 성벽을 통째로 바꾼 새 측정기 (37편 engine_ext 2026-12, 전부 직접 모델링).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0). 빈 무대 [-6..6, -3..16]
- 성벽 앞면 y=-6, x -95..95, 높이 47. 네 칸씩 묶인 남색 칸(칸 폭 1.8, 높이 2.4, 간격 2.4 x 3.0)이 14줄. 맨 아랫줄 가운데 z 6.2.
  가운데 묶음의 칸 x = 3.6, 1.2, -1.2, -3.6.
- 손 대는 둥근 놋쇠 판: (0, -5) z 2.2, 지름 1.9. 그 위 (0,-5.6) z 4.0 에 산호색 유리알.
- 앞쪽(+y, 반대로 볼 때)에는 광장 난간·나무·집·성문.
룩: zr_wall_off (빈 칸), zr_wall_zero (모두 0), zr_wall_fill (1→16 가운데 네 칸이 왼쪽부터 톡톡, 20→60 사방으로 번져 모두 0)
"""
import math

import zr_kita as Z

K, W, P = Z.K, Z.W, Z.P
YW, ROWS, NB, PB = -6.0, 14, 8, 10.8


def cells():
    for b in range(-NB, NB + 1):
        for i in range(4):
            for r in range(ROWS):
                yield -b * PB + 3.6 - 2.4 * i, 6.2 + 3.0 * r, b, i, r


def build(rng, lk):
    mode = lk.get("cells", "zero")
    cr, br, nv = Z.porcelain(), Z.brass(), P(Z.NAVY, 0.45, 0.3)
    Z.ground("zr_wground")
    X, H = 95.0, 47.6
    B = K.Batch("zr_w")
    B.box((0, YW - 2.0, H / 2 - 0.2), (2 * X, 4.0, H + 0.4), cr)
    B.build()
    B = K.Batch("zr_wt")
    B.box((0, YW, 0.4), (2 * X, 0.9, 1.0), P(Z.STONE, 0.9))
    K.bev(B.build(), 0.1)
    B = K.SB("zr_wb")
    for z in (4.45, 16.7, 28.7, 40.7, 47.4):                                                # 가로 놋쇠 띠
        K.capsule(B, (-X, YW, z), (X, YW, z), 0.2, br, 20)
    for b in range(-NB - 1, NB + 1):                                                        # 세로 놋쇠 기둥
        x = (b + 0.5) * PB
        K.capsule(B, (x, YW, 0.4), (x, YW, H), 0.34, br, 24)
        for z in (4.45, 16.7, 28.7, 40.7):
            K.ball(B, (x, YW + 0.1, z), 0.6, 0.55, 0.6, br, 28, 16)
    B.build()
    B, G = K.SB("zr_wrim"), K.SB("zr_wpan")
    for x, z, b, i, r in cells():
        near = abs(b) <= 2 and r < 8
        Z.loop_tube(B, [(x + u, YW + 0.06, z + v) for u, v in Z.A._ring(2.02, 2.62, 0.42, 0.0)], 0.15, br, 10 if near else 6)
        Z.plate(G, (x, YW - 0.1, z), 1.86, 2.46, 0.2, nv, 0.36, 0.03, "y+")
    B.build()
    K.smooth(G.build(), 40)
    if mode != "off":
        yel = K.glow("#FFE08A", 1.1)
        groups = {}
        for x, z, b, i, r in cells():
            d = math.hypot(x, (z - 6.2) * 1.1)
            k = 0 if mode == "zero" else i + 1 if b == 0 and r == 0 else 5 + int(d / 3.0)
            groups.setdefault(k, []).append((x, z, abs(b) <= 2 and r < 8))
        for k, L in groups.items():
            B = K.SB("zr_w0_%d" % k)
            for x, z, near in L:
                Z.zero(B, x, 0.24, z, 1.26, 1.86, 0.21, yel, 30 if near else 18, 10 if near else 7, 0.6)
            f0 = 1 + 5 * (k - 1) if k < 5 else 20 + (k - 5) * 1.25
            for o in B.build(shadows=False):
                o.location = (0.0, YW - 0.08, 0.0)
                if k:                                                                      # 칸 속에서 톡 올라옴
                    Z.drive(o, "scale", "0.001+0.999*min(1,max(0,(frame-%.2f)/3))" % f0, 1)
    # ---------------- 손판
    B = K.Batch("zr_whand")
    Z.plate(B, (0, YW - 0.1, 2.35), 3.7, 3.9, 0.5, cr, 1.2, 0.12, "y+")
    K.cyl(B, (0, YW, 2.2), (0, 1, 0), 1.12, 0.72, P(Z.WHITE, 0.5, 0.3), sides=56)
    K.cyl(B, (0, YW, 2.2), (0, 1, 0), 0.95, 1.0, br, sides=56)
    K.bev(B.build(), 0.05)
    B = K.SB("zr_whr")
    Z.loop_tube(B, [(u, YW + 0.36, 2.35 + v) for u, v in Z.A._ring(3.5, 3.7, 1.1, 0.0)], 0.13, br, 12)
    W.torus(B, (0, YW + 0.98, 2.2), 0.62, 0.09, P("#e6bd6c", 0.4, 0.5), "y", 48, 12)
    K.ball(B, (0, YW + 0.42, 3.78), 0.34, 0.26, 0.34, P(Z.CORAL, 0.25, 0.6), 32, 18)
    B.build()
    # ---------------- 앞쪽 광장
    for sx in (-1, 1):
        Z.balustrade(sx * 9.0, 4.0, 19.0, (4.0, 11.5, 19.0))
        Z.hedge(sx * 11.0, 5.0, 7, 0.0, 2.05, rng)
        Z.banner(sx * 10.6, 14.0, 9.6, 2.4 if sx > 0 else 0.2)
    Z.trees(((15.5, 7.0, 1.2), (-15.5, 8.5, 1.25), (15.0, 18.0, 1.3), (-15.0, 19.0, 1.2), (8.5, 32.0, 1.4), (-8.5, 33.0, 1.4)), rng)
    Z.city(skip_back=True)
    Z.gate_dress(rng)
    Z.fill("day")
