# -*- coding: utf-8 -*-
"""sv_bus: 33편 시골 버스 안 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음). 창밖 산 풍경이 48프레임마다 되풀이되며 흘러감.

배치 (+y 가 버스 앞쪽이자 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 안쪽 [-5.2..5.2, -7..21], 천장 8.8. 앞 유리벽 y=21 은 카메라가 y 19 를 넘으면 숨음.
- 카메라가 앞 유리벽 밖으로 나가면 옆벽·바닥·천장이 y 46 까지 이어져 보임 (안쪽 카메라에서는 숨음).
- 앞줄 두 자리: seat_l (1.8, 0) 화면 왼쪽, seat_r (-1.8, 0) 화면 오른쪽, 앉는 면 1.5 (SEATS sv_bus).
- 맨 뒤 긴 의자 (한 단 높음): back_l (3.3, -4.6), back_r (-3.3, -4.6), 앉는 면 2.0. 뒤 창 (y=-7) 으로 멀어지는 길.
- 머리 위 큰 네모 에어컨 송풍구: 가운데 (0, -0.5), 아랫면 z 7.5.
- 운전석 (3.0, 16.6) 은 반대 샷에서 보임. 무대 [-3.4..3.4, 2..14] 비움.
룩: sv_bus_day
"""
import math
import random

import kw_kitb as W
import sets as S
import sv_kitb as V

K, M = V.K, V.M
X, YB, YF, YE, CEIL = 5.2, -7.0, 21.0, 46.0, 8.8
P = 26.0                                                         # 48프레임에 지나가는 거리


def seat(x, y, w, z, back, cloth, pipe, floor=0.0):
    """푹신한 좌석 하나 (앞 +y). z 앉는 면."""
    base = M("sv_b_base", "#8d9a9c", 0.6, spec=0.2)
    K.rbox("sv_b_sb", (x, y + 0.02, (z - 0.44 + floor) / 2), (w - 0.5, 1.3, z - 0.44 - floor + 0.04), base, bevel=0.08)
    K.rbox("sv_b_sc", (x, y + 0.06, z - 0.24), (w, 1.86, 0.48), cloth, bevel=0.17, seg=4)
    K.rbox("sv_b_sk", (x, y - 1.06, z + back / 2 - 0.2), (w, 0.5, back + 0.4), cloth, bevel=0.2, seg=4)
    K.rbox("sv_b_sh", (x, y - 1.04, z + back - 0.24), (w - 0.5, 0.66, 0.66), pipe, bevel=0.2, seg=4)


def interior():
    cream, green, dark = M("sv_b_wall", "#f1e6cc", 0.85, spec=0.1), M("sv_b_low", "#7fae96", 0.7, spec=0.15), M("sv_b_trim", "#4f7f74", 0.6, spec=0.2)
    n = K.Nodes("sv_b_floor", 0.75, 0.15)                                                                # 바닥: 가운데 통로 띠만 색이 다름
    ax = n.math("ABSOLUTE", n.x)
    col = n.mix(V.ramp01(n, ax, 3.56, 3.5), n.blotch("#a9947a", "#9f8a70", 0.2), n.blotch("#c4ae8e", "#baa484", 0.2))
    fl = n.done(col)
    B = K.Batch("sv_b_fl")
    B.box((0.0, (YF + YB) / 2, -0.5), (2 * X + 1.0, YF - YB + 1.0, 1.0), fl)
    B.build()
    with K.cut((0.0, YF - 2.0, 0.0), (0.0, 1.0, 0.0)):
        B = K.Batch("sv_b_fl2")
        B.box((0.0, (YE + YF + 0.5) / 2, -0.5), (2 * X + 1.0, YE - YF - 0.5, 1.0), fl)
        B.build()
    ctr = [-4.4 + 4.6 * k for k in range(11)]                                                              # 옆 창 가운데 y
    for s in (-1, 1):
        with K.cut((s * (X - 0.3), 0.0, 0.0), (-s, 0.0, 0.0)):
            side(s, YB, YF, ctr[:6], (cream, green, dark), True)
        with K.cut((0.0, YF - 2.0, 0.0), (0.0, 1.0, 0.0)):
            side(s, YF, YE, ctr[6:], (cream, green, dark), False)
    with K.cut((0.0, YB + 0.3, 0.0), (0.0, 1.0, 0.0)):                                                     # 뒤 벽 + 큰 창
        B = K.Batch("sv_b_back")
        K.wall_open(B, "x", YB, 1, -X, X, CEIL + 0.2, [(0.0, 7.4, 4.5, 7.4)], cream)
        B.build()
        B = K.Batch("sv_b_back2")
        B.box((0.0, YB + 0.02, 1.5), (2 * X - 0.3, 0.3, 3.1), green)
        for z in (4.34, 7.56):
            B.box((0.0, YB + 0.08, z), (8.1, 0.62, 0.34), dark)
        for sx in (-1, 1):
            B.box((sx * 3.86, YB + 0.08, 5.95), (0.34, 0.62, 3.0), dark)
        B.box((0.0, YB - 0.2, 5.95), (0.26, 0.24, 3.1), dark)
        K.bev(B.build(), 0.06)
    with K.cut((0.0, YF - 2.0, 0.0), (0.0, -1.0, 0.0)):                                                    # 앞 유리벽과 운전석 (반대 샷)
        B = K.Batch("sv_b_front")
        K.wall_open(B, "x", YF, -1, -X, X, CEIL + 0.2, [(0.0, 9.0, 3.6, 7.4)], cream)
        B.build()
        B = K.Batch("sv_b_front2")
        B.box((0.0, YF - 0.5, 1.6), (2 * X - 0.3, 1.2, 3.3), green)
        B.box((0.0, YF - 0.66, 3.42), (2 * X - 0.3, 1.7, 0.34), dark)
        B.box((0.0, YF - 0.08, 7.56), (9.8, 0.62, 0.34), dark)
        K.bev(B.build(), 0.06)
        cl, pp = M("sv_b_drv", "#6a8fb4", 0.9, spec=0.06), M("sv_b_drvp", "#f1e6cc", 0.9, spec=0.06)
        seat(3.0, 16.6, 2.5, 1.7, 3.0, cl, pp)
        G = K.SB("sv_b_wheel")
        K.capsule(G, (3.0, YF - 0.9, 2.6), (3.0, YF - 2.3, 3.5), 0.16, M("sv_b_dkm", "#4a5058", 0.5, spec=0.3), 18)
        V.W.P.torus(G, (3.0, YF - 2.36, 3.6), 0.86, 0.13, M("sv_b_dkm", "#4a5058", 0.5, spec=0.3), "y", 44, 14)
        G.build()


def side(s, y0, y1, ctr, mats, inner):
    """옆벽 한 쪽 (창, 띠, 창틀, 커튼, 손잡이 봉). inner: 버스 안쪽 부분."""
    cream, green, dark = mats
    a, m, w = y0 - (0.5 if inner else 0.0), (y0 + y1) / 2, y1 - y0
    B = K.Batch("sv_b_side")
    K.wall_open(B, "y", s * X, -s, a, y1, CEIL + 0.2, [(c, 3.7, 3.5, 7.3) for c in ctr], cream)
    B.build()
    B = K.Batch("sv_b_side2")
    B.box((s * (X - 0.02), m, 1.5), (0.3, w - 0.02, 3.1), green)
    B.box((s * (X - 0.08), m, 3.28), (0.62, w - 0.02, 0.36), dark)
    B.box((s * (X - 0.06), m, 7.52), (0.5, w - 0.02, 0.36), dark)
    for c in ctr:
        B.box((s * (X + 0.2), c, 5.4), (0.24, 0.26, 3.9), dark)
    K.bev(B.build(), 0.06)
    if inner:
        G = K.SB("sv_b_cur")
        for c in ctr:
            K.curtain(G, "y", s * (X - 0.42), c - 2.62, c - 1.98, 3.62, 7.3, M("sv_b_cur", "#f2b45a", 0.95, spec=0.04), 0.2)
        G.build()
    G = K.SB("sv_b_rail")
    K.capsule(G, (s * 3.7, y0 + 0.2, 8.05), (s * 3.7, y1 + (0.2 if inner else -1.0), 8.05), 0.11, M("sv_b_pole", "#e8b84c", 0.45, spec=0.35), 18)
    for y in (-2.9, 3.2, 6.4, 10.4, 13.6) if inner else ():
        K.capsule(G, (s * 3.7, y, 8.05), (s * 3.7, y, 7.55), 0.1, M("sv_b_strap", "#fff2d8", 0.8, spec=0.1), 14)
        V.W.P.torus(G, (s * 3.7, y, 7.12), 0.32, 0.09, M("sv_b_ring", "#e07a62", 0.55, spec=0.2), "y", 32, 12)
    G.build()


def seats():
    cloth, pipe = M("sv_b_cloth", "#4f86a8", 0.95, spec=0.05), M("sv_b_pipe", "#f3e2b8", 0.95, spec=0.05)
    cl2, step = M("sv_b_cloth2", "#d9785c", 0.95, spec=0.05), M("sv_b_step", "#8f7d68", 0.8, spec=0.1)
    for s in (-1, 1):
        seat(s * 1.8, 0.0, 3.4, 1.5, 2.3, cloth, pipe)
        seat(s * 3.3, -4.6, 3.1, 2.0, 2.3, cl2, pipe, 0.5)
    seat(0.0, -4.6, 3.3, 2.0, 2.3, cl2, pipe, 0.5)
    B = K.Batch("sv_b_step")
    B.box((0.0, -4.55, 0.24), (2 * X - 0.24, 4.7, 0.56), step)
    K.bev(B.build(), 0.08)


def aircon():
    """머리 위 큰 네모 송풍구: 앞(+y)으로 굵은 바람 날개 세 장."""
    box, inn, fin = M("sv_b_ac", "#c3d0d6", 0.6, spec=0.15), M("sv_b_acin", "#466a84", 0.85, spec=0.05), M("sv_b_acf", "#8fc4dc", 0.55, spec=0.2)
    K.rbox("sv_ac", (0.0, -0.6, 8.2), (5.0, 2.5, 1.44), box, bevel=0.16, seg=4)
    K.rbox("sv_acr", (0.0, 0.62, 8.08), (4.66, 0.3, 1.12), M("sv_b_acr", "#bccace", 0.6, spec=0.15), bevel=0.08)
    K.rbox("sv_aci", (0.0, 0.72, 8.08), (4.3, 0.26, 0.86), inn, bevel=0.05)
    for z in (7.82, 8.08, 8.34):
        K.rbox("sv_acf", (0.0, 0.92, z), (4.16, 0.42, 0.12), fin, bevel=0.05)


def outside():
    """흘러가는 산길: 같은 모양이 P 마다 되풀이되는 굵은 덩어리만."""
    rng = random.Random(3302)
    near = []
    for s in (-1, 1):
        for k, (dx, dy, z, r) in enumerate(((10.0, 2.0, 1.5, 0), (15.0, 9.5, 1.9, 1), (11.5, 16.5, 1.6, 2), (18.0, 21.5, 2.1, 0))):
            near.append((s * (dx + 6.0), dy + (3.0 if s > 0 else 0.0), z, r))
    G, C = K.SB("sv_o_trees"), K.SB("sv_o_mid")
    for j in range(-6, 7):
        y0 = j * P
        for x, y, s, i in near:
            V.tree(G, x, y0 + y, -1.2, s, i)
        for s in (-1, 1):
            for dy, i in ((5.0, 0), (13.0, 1), (22.0, 0)):
                V.bush(G, s * 10.2, y0 + dy, -1.0, 1.3, i)
            for q in range(4):
                x = s * 8.4
                K.loft(G, [K.oval(x, y0 + 1.5 + q * P / 4, z, r, r, 24) for r, z in ((0.36, -1.4), (0.36, 1.5), (0.28, 1.74), (0.02, 1.8))], M("sv_o_post", "#e6dcc4", 0.9, spec=0.06))
            K.ball(C, (s * 52.0, y0 + 6.0, -4.0), 19.0, 13.5, 13.0, M("sv_o_hill0", "#7fb86a", 0.95, spec=0.04), 40, 20)
            K.ball(C, (s * 56.0, y0 + 19.0, -4.0), 21.0, 13.0, 17.0, M("sv_o_hill1", "#74ad6c", 0.95, spec=0.04), 40, 20)
        for q in range(2):
            b = K.Batch("sv_o_dash")
            b.box((0.0, y0 + q * P / 2, -1.06), (0.8, 5.6, 0.24), M("sv_o_paint", "#ecc05a", 0.8, spec=0.06))
            V.scroll(b.build(shadows=False), P)
    V.scroll(G.build(shadows=False), P)
    V.scroll(C.build(shadows=False), P)
    # 움직이지 않는 것: 땅, 길, 먼 산
    S.plane("sv_o_ground", -420.0, -420.0, 420.0, 420.0, -1.24, M("sv_o_grass", "#8cc466", 0.95, spec=0.04))
    B = K.Batch("sv_o_road")
    B.box((0.0, 0.0, -1.3), (14.6, 800.0, 0.32), M("sv_o_asph", "#8b8886", 0.9, spec=0.06))
    B.build(shadows=False)
    G = K.SB("sv_o_end")                                                   # 줄 끝을 덮는 언덕: 되풀이될 때 나무가 갑자기 나타나지 않게
    for s in (-1, 1):
        K.ball(G, (0.0, s * 6.5 * P, -1.6), 112.0, 1.35 * P, 20.0, M("sv_o_end", "#83bb72", 0.95, spec=0.04), 72, 36)
    G.build(shadows=False)
    W.hills("sv_o_mt", [(-190, -40, 90, 40), (-200, 90, 110, 46), (190, -60, 100, 42), (205, 80, 100, 38), (-80, -230, 90, 30), (74, -240, 100, 36), (0, -300, 130, 27),
                        (-90, 260, 110, 36), (100, 250, 110, 40), (0, 310, 150, 32)], True, ("#86bb92", "#94c4a8", "#a4ccbe"))


def build(rng, lk):
    interior()
    seats()
    aircon()
    outside()
    for y0, y1, p, nrm in ((YB - 0.5, YF + 0.5, (0.0, 0.0, CEIL + 0.3), (0.0, 0.0, -1.0)), (YF + 0.5, YE, (0.0, YF - 2.0, 0.0), (0.0, 1.0, 0.0))):
        with K.cut(p, nrm):
            B = K.Batch("sv_b_ceil")
            B.box((0.0, (y0 + y1) / 2, CEIL + 0.25), (2 * X + 1.0, y1 - y0, 0.5), M("sv_b_ceil", "#e9dfc8", 0.9, spec=0.08))
            for s in (-1, 1):
                a = max(y0, 2.4)
                B.box((s * 2.5, (a + min(y1, YF - 1.0 if y1 < YE else YE)) / 2, CEIL - 0.04), (0.7, min(y1, YF - 1.0 if y1 < YE else YE) - a, 0.3), K.ceil_mat("sv_b_light", "#fff1d8", 0.32))
            B.build()
    for y, e, z in ((6.0, 420.0, 5.6), (12.5, 340.0, 5.6), (30.0, 420.0, 5.6)):
        K.area((0.0, y, 8.7), "#fff4e2", e, size=z).data.use_shadow = y < 10
    K.front_fill("#f6f4f6", 0.95)
    S.sun(0.5, 14.0, 180.0, "#f8f2ea", 20.0, False).data.specular_factor = 0.0
