# -*- coding: utf-8 -*-
"""lg_ward: 35편 해 뜨는 하얗고 따뜻한 병실 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 방 x -7..7, 뒤 벽 y=-6.5, 앞 벽 y=15.5 (카메라가 밖이면 숨음), 천장 9.6. 바닥·천장·옆벽은 y=45 까지 뻗음.
- 침대: 가운데 (0,0), 폭 4.7, y -3.1..4.4. 앉는 자리 SEATS bed (0,0) 앉는 면 2.0, 앞(+y)을 봄. 세운 등받이와 베개는 y -0.62 뒤.
  도톰한 이불이 다리를 덮음 (y 0.62..4.15, 윗면 3.45). 룩 뒤에 +noblanket 을 붙이면 이불이 발치에 접힘.
- 의자: SEATS chair (-4.7,1.8) 앉는 면 1.5, 침대와 카메라 쪽을 비스듬히 봄 (화면 오른쪽).
- 큰 창: 뒤 벽 x 0.7..6.3, z 2.7..7.7, 밖은 해 뜨는 도시와 바다. 크레파스 그림 여섯 장: 뒤 벽 x -6.4..-0.9.
- 협탁: (3.7,-1.9), 윗면 z 2.5 (SURFACES side, 앞쪽 절반 비어 있음). 앞 무대 [-6..6, 5.2..14] 비어 있음.
룩: lg_ward_dawn (+noblanket)
"""
import math
import random

import lg_kitc as K
import sets as S

G, M = K.K, K.M
X, YB, YF, YE, CEIL = 7.0, -6.5, 15.5, 45.0, 9.6
WX, WW, W0, W1 = 3.5, 5.6, 2.7, 7.7


def build(rng, lk):
    rng = random.Random(3502)
    wall, low = M("lg_h_wall", "#f8efe2", 0.95, spec=0.05), M("lg_h_low", "#cfe4dc", 0.85, spec=0.08)
    white, wood = M("lg_h_white", "#fbf8f4", 0.55, spec=0.25), M("lg_h_wood", "#e2bd8c", 0.75, spec=0.12)
    F = G.Batch("lg_h_floor")
    F.box((0.0, (YE + YB - 0.8) / 2, -0.5), (2 * X + 1.6, YE - YB + 0.8, 1.0), G.planks("lg_h_floor", ("#ecd6b6", "#e6cdaa", "#f0dcc0"), 1.75, rough=0.75, off=0.2))
    F.build()
    # ---------------- 뒤 벽과 큰 창
    with G.cut((0.0, YB + 0.3, 0.0), (0.0, 1.0, 0.0)):
        B = G.Batch("lg_h_back")
        G.wall_open(B, "x", YB, 1, -X - 0.8, X + 0.8, CEIL + 0.2, [(WX, WW, W0, W1)], wall, thick=0.8)
        B.build()
        B = G.Batch("lg_h_back2")
        B.box((0.0, YB + 0.02, 1.05), (2 * X, 0.2, 2.3), low)
        B.box((0.0, YB + 0.05, 2.28), (2 * X, 0.36, 0.22), white)
        G.bev(B.build(), 0.06)
        B = G.Batch("lg_h_win")
        G.window_frame(B, WX, YB - 0.05, W0, WW, W1 - W0, white, axis="x", t=0.34, depth=0.62)
        B.box((WX, YB + 0.36, W0 - 0.05), (WW + 1.2, 0.9, 0.24), wood)
        G.bev(B.build(), 0.06)
        C = K.SB("lg_h_cur")
        cm = M("lg_h_curt", "#ffe9a8", 0.95, spec=0.03)
        for a, b in ((0.35, 1.2), (5.75, 6.6)):
            G.curtain(C, "x", YB + 0.62, a, b, 2.35, 8.02, cm, r=0.27)
        K.capsule(C, (0.0, YB + 0.62, 8.06), (6.8, YB + 0.62, 8.06), 0.15, wood, 18)
        C.build()
        drawings(rng)
    outside()
    bed(lk, white, wood)
    chair(wood)
    side_table(white, wood)
    drip(white)
    # ---------------- 옆 벽
    with G.cut((X - 0.3, 0.0, 0.0), (-1.0, 0.0, 0.0)):
        side(1, wall, low, white)
        K.rbox("lg_h_cab", (X - 0.75, 4.4, 1.5), (1.5, 4.2, 3.0), white, bevel=0.14, seg=4)
        K.rbox("lg_h_cabt", (X - 0.8, 4.4, 3.12), (1.7, 4.5, 0.26), wood, bevel=0.09)
        B = K.SB("lg_h_cabd")
        for j in range(2):
            for i in range(2):
                K.rbox("lg_h_cabf", (X - 1.52, 3.4 + 2.0 * i, 0.86 + 1.3 * j), (0.2, 1.8, 1.12), low, bevel=0.09)
                K.ball(B, (X - 1.68, 3.4 + 2.0 * i, 0.86 + 1.3 * j), 0.13, 0.16, 0.16, wood, 20, 12)
        G.pot_plant(B, X - 0.85, 5.6, 0.62, random.Random(4), pot="#f0a48c", z0=3.25)
        B.build()
    with G.cut((-X + 0.3, 0.0, 0.0), (1.0, 0.0, 0.0)):
        side(-1, wall, low, white, door=(5.2, 3.4))
        K.rbox("lg_h_door", (-X + 0.12, 5.2, 3.4), (0.3, 3.3, 6.8), M("lg_h_door", "#a8d0c8", 0.7, spec=0.15), bevel=0.1)
        for y in (3.36, 7.04):
            K.rbox("lg_h_dj", (-X + 0.12, y, 3.55), (0.52, 0.4, 7.1), white, bevel=0.1)
        K.rbox("lg_h_dt", (-X + 0.12, 5.2, 7.1), (0.6, 4.2, 0.42), white, bevel=0.1)
        B = K.SB("lg_h_dk")
        K.capsule(B, (-X + 0.5, 6.3, 2.8), (-X + 0.5, 6.3, 4.0), 0.12, wood, 18)
        for z in (2.85, 3.95):
            K.capsule(B, (-X + 0.2, 6.3, z), (-X + 0.5, 6.3, z), 0.1, wood, 16)
        K.cyl(B, (-X + 0.24, 5.0, 5.3), (1, 0, 0), 0.62, 0.12, M("lg_h_dg", "#fff2cc", 0.5, spec=0.2), sides=40)
        K.torus(B, (-X + 0.34, 5.0, 5.3), 0.66, 0.12, white, "x", 44, 12)
        B.build()
    # ---------------- 앞 벽 (반대 샷)
    with G.cut((0.0, YF - 1.4, 0.0), (0.0, -1.0, 0.0)):
        B = G.Batch("lg_h_front")
        B.box((0.0, YF + 0.4, CEIL / 2), (2 * X + 0.1, 0.8, CEIL + 0.3), wall)
        B.build()
        B = G.Batch("lg_h_front2")
        B.box((0.0, YF - 0.02, 1.05), (2 * X - 0.3, 0.2, 2.3), low)
        B.box((0.0, YF - 0.05, 2.28), (2 * X - 0.3, 0.36, 0.22), white)
        G.bev(B.build(), 0.06)
        K.rbox("lg_h_sofa", (0.0, YF - 1.1, 0.75), (6.4, 1.9, 1.1), M("lg_h_sofa", "#f2b8a0", 0.95, spec=0.04), bevel=0.3, seg=5)
        K.rbox("lg_h_sofb", (0.0, YF - 0.42, 1.75), (6.5, 0.7, 2.3), M("lg_h_sofa2", "#eaa890", 0.95, spec=0.04), bevel=0.28, seg=5)
        B = K.SB("lg_h_clock")
        K.cyl(B, (0.0, YF + 0.02, 6.2), (0, -1, 0), 0.95, 0.24, white, sides=48)
        K.torus(B, (0.0, YF - 0.22, 6.2), 0.95, 0.15, M("lg_h_teal", "#7cc0b8", 0.6), "y", 52, 14)
        for a, L in ((60.0, 0.42), (-40.0, 0.62)):
            K.capsule(B, (0.0, YF - 0.32, 6.2), (L * math.sin(math.radians(a)), YF - 0.32, 6.2 + L * math.cos(math.radians(a))), 0.08, M("lg_h_hand", "#5a6a8c", 0.7), 14)
        B.build()
    # ---------------- 천장
    with G.cut((0.0, 0.0, CEIL + 0.22), (0.0, 0.0, -1.0)):
        B = G.Batch("lg_h_ceil")
        B.box((0.0, (YE + YB - 0.8) / 2, CEIL + 0.45), (2 * X + 1.6, YE - YB + 0.8, 0.9), G.ceil_mat("lg_h_ceil", "#fdf4e8", 0.2))
        B.build()
        L = K.SB("lg_h_lamp")
        for y in (1.0, 27.0, 38.0):
            K.lathe(L, 0.0, y, [(0.05, CEIL + 0.1), (1.75, CEIL + 0.1), (1.8, CEIL - 0.12), (1.66, CEIL - 0.2), (0.05, CEIL - 0.2)], white, 56)
            K.lathe(L, 0.0, y, [(0.05, CEIL - 0.1), (1.42, CEIL - 0.1), (1.4, CEIL - 0.26), (1.2, CEIL - 0.34), (0.05, CEIL - 0.38)], G.glow("#fff6dc", 1.0), 52)
        L.build(shadows=False)
    # ---------------- 빛: 창으로 드는 해 + 고른 실내 빛
    s = S.sun(1.5, 17.0, 166.0, "#ffd9a0", 3.0, True)
    s.data.specular_factor = 0.2
    k = G.area((0.6, 6.4, CEIL - 1.0), "#fff6ea", 360.0, size=6.5)
    k.data.specular_factor = 0.2
    for y, e in ((-1.4, 120.0), (21.0, 300.0), (33.0, 300.0)):
        a = G.area((0.0, y, CEIL - 1.0), "#fff4e4", e, size=5.5)
        a.data.use_shadow, a.data.specular_factor = False, 0.1
    G.front_fill("#fff5ec", 0.62).data.specular_factor = 0.1
    S.sun(0.4, 14.0, 180.0, "#ffe8d0", 20.0, False).data.specular_factor = 0.0


def side(s, wall, low, white, door=None):
    B = G.Batch("lg_h_side")
    B.box((s * (X + 0.4), (YB + YE) / 2, CEIL / 2), (0.8, YE - YB + 1.6, CEIL + 0.4), wall)
    B.build()
    B = G.Batch("lg_h_side2")
    runs = [(YB + 0.05, YE)] if not door else [(YB + 0.05, door[0] - door[1] / 2 - 0.22), (door[0] + door[1] / 2 + 0.22, YE)]
    for a, b in runs:
        B.box((s * (X - 0.02), (a + b) / 2, 1.05), (0.2, b - a, 2.3), low)
        B.box((s * (X - 0.05), (a + b) / 2, 2.33), (0.36, b - a, 0.22), white)
    G.bev(B.build(), 0.06)


def outside():
    """창밖: 해 뜨는 진짜 도시 (둥근 지붕의 낮은 건물, 바다, 해)."""
    g = lambda nm, c: K.no_haze(S.mat(nm, c, 0.95, emit=0.55, spec=0.02))
    B = G.Batch("lg_o_g")
    B.box((0.0, -300.0, -21.0), (900.0, 480.0, 1.0), g("lg_o_sea", "#e8b8a8"))
    B.build()
    O = G.Batch("lg_o_b")
    W = G.Batch("lg_o_w")
    cs = [g("lg_o_b%d" % i, c) for i, c in enumerate(("#e6a8a0", "#f0c4a0", "#c8a4b8", "#f4d8b4", "#a8a8cc", "#dc9c98"))]
    wm = K.sky_glow("lg_o_win", "#fff0b8", 1.05)
    hs = (5.0, 1.0, 8.5, 3.0, 6.5, 0.0, 4.5, 9.0, 2.0, 6.0, 3.5, 7.5)
    for i in range(24):
        back = i % 2
        x, y = -34.0 + 4.6 * i, -104.0 if back else -80.0 - 2.0 * (i % 4)
        w, h = (6.6 + 0.8 * (i % 3), hs[i % 12] + 3.0) if back else (6.0 + 0.9 * (i % 3), hs[(i * 5 + 2) % 12] - 4.0)
        O.box((x, y, (h - 22.0) / 2), (w, 8.0, h + 22.0), cs[(i * 3 + back) % 6])
        O.box((x, y, h + 0.3), (w + 0.8, 8.8, 0.9), cs[(i * 3 + 2) % 6])
        if not back:
            for j in range(3):
                for q in (-1, 1):
                    if (i + j * 2 + q) % 3:
                        W.box((x + q * w * 0.23, y + 4.0, h - 2.2 - 3.6 * j), (1.9, 0.4, 2.0), wm)
    G.bev(O.build(shadows=False), 0.25)
    W.build(shadows=False)
    B = K.SB("lg_o_sun")
    K.ball(B, (32.0, -210.0, 17.0), 10.0, 2.0, 10.0, K.sky_glow("lg_o_sun", "#fff3c4", 1.5), 56, 30)
    B.build(shadows=False)


def bed(lk, white, wood):
    """등을 세운 침대 (원점 = 앉는 자리)."""
    sheet = M("lg_b_sheet", "#fffaf2", 0.95, spec=0.04)
    K.rbox("lg_b_fr", (0.0, 0.5, 1.16), (4.7, 7.2, 0.6), white, bevel=0.16, seg=4)
    K.rbox("lg_b_mat", (0.0, 0.5, 1.7), (4.5, 6.9, 0.6), sheet, bevel=0.2, seg=5)
    K.rbox("lg_b_foot", (0.0, 4.42, 1.4), (5.1, 0.4, 1.5), white, bevel=0.18, seg=5)
    K.rbox("lg_b_head", (0.0, -3.2, 2.5), (5.0, 0.4, 3.7), white, bevel=0.18, seg=5)
    B = K.SB("lg_b_leg")
    for sx in (-1, 1):
        for y in (-2.6, 3.7):
            K.capsule(B, (sx * 2.0, y, 0.95), (sx * 2.0, y, 0.45), 0.17, white, 18)
            K.cyl(B, (sx * 2.0 - 0.14, y, 0.32), (1, 0, 0), 0.32, 0.28, M("lg_b_wh", "#8a94a8", 0.7), sides=30)
    # 세운 등받이: 옆모습 (y, z) 을 x 로 민 덩어리
    prof = [(-0.62, 1.7), (-0.66, 2.3), (-1.18, 4.9), (-1.34, 5.16), (-1.62, 5.2), (-1.86, 5.0), (-2.85, 2.1), (-2.85, 1.7)]
    rg = []
    for x, q in ((-2.15, 0.9), (-2.07, 0.97), (-1.9, 1.0), (1.9, 1.0), (2.07, 0.97), (2.15, 0.9)):
        rg.append([(x, -1.6 + (y + 1.6) * q, 1.7 + (z - 1.7) * q) for y, z in prof])
    K.loft(B, rg, sheet)
    pm = M("lg_b_pil", "#ffffff", 0.95, spec=0.04)
    r2 = []
    for x, q in ((-1.55, 0.3), (-1.48, 0.62), (-1.2, 0.9), (-0.7, 1.0), (0.7, 1.0), (1.2, 0.9), (1.48, 0.62), (1.55, 0.3)):                                     # 도톰한 베개
        r2.append([(x, -1.16 + 0.42 * q * math.cos(a) - 0.2 * math.sin(a) * (0.72 + 0.16 * q), 4.5 + 0.86 * (0.72 + 0.28 * q) * math.sin(a)) for a in (2 * math.pi * k / 28 for k in range(28))])
    K.loft(B, r2, pm)
    # 이불
    bl, cr = M("lg_b_blue", "#a8d0ee", 0.95, spec=0.04), M("lg_b_cream", "#fff2d4", 0.95, spec=0.04)

    def arch(y, rx, rz, z0=1.75, lo=0.98):
        return [(x, y, max(lo, z)) for x, _, z in [(p[0], 0, p[1]) for p in [(o[0], o[1]) for o in K.oval(0.0, z0, 0.0, rx, rz, 56, 6.0)]]]
    if lk.get("noblanket"):
        K.rbox("lg_b_fold", (0.0, 3.45, 2.3), (4.5, 1.3, 0.62), bl, bevel=0.26, seg=5)
        K.rbox("lg_b_fold2", (0.0, 3.4, 2.82), (4.4, 1.2, 0.5), cr, bevel=0.22, seg=5)
    else:
        K.loft(B, [arch(y, a, b) for y, a, b in ((1.3, 2.3, 1.2), (1.32, 2.52, 1.62), (2.6, 2.52, 1.62), (3.5, 2.5, 1.46), (3.9, 2.48, 1.16), (4.08, 2.4, 0.94), (4.16, 2.1, 0.6))], bl)
        K.loft(B, [arch(y, a, b, lo=0.9) for y, a, b in ((0.62, 2.3, 1.24), (0.68, 2.5, 1.46), (0.82, 2.6, 1.7), (1.36, 2.6, 1.7), (1.5, 2.56, 1.65), (1.54, 2.4, 1.3))], cr)
    B.build()


def chair(wood):
    """둥근 의자: 앉는 면 1.5, 낮은 등받이 (yaw -25: 침대와 카메라 쪽)."""
    x, y, h, a = -4.7, 1.8, 1.5, math.radians(-25.0)
    c = M("lg_h_cush", "#f0a890", 0.95, spec=0.05)
    f = lambda u, v, z: (x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a), z)
    B = K.SB("lg_h_chair")
    K.lathe(B, x, y, [(0.03, h - 0.5), (0.95, h - 0.5), (1.02, h - 0.4), (0.95, h - 0.3), (0.03, h - 0.3)], wood, 44)
    K.lathe(B, x, y, [(0.03, h - 0.34), (0.88, h - 0.34), (0.98, h - 0.2), (0.9, h - 0.05), (0.7, h), (0.03, h)], c, 44)
    for su in (-1, 1):
        for sv in (-1, 1):
            K.capsule(B, f(su * 0.6, sv * 0.6, h - 0.5), f(su * 0.78, sv * 0.78, 0.13), 0.13, wood, 16)
        K.capsule(B, f(su * 0.72, -0.72, h - 0.42), f(su * 0.78, -1.02, h + 1.3), 0.13, wood, 16)
    B.build()
    K.rbox("lg_h_cb", f(0.0, -0.98, h + 1.3), (1.9, 0.36, 1.0), c, bevel=0.17, seg=5, yaw=-25.0)


def side_table(white, wood):
    x, y = 3.7, -1.9
    K.rbox("lg_h_st", (x, y, 1.3), (1.6, 1.5, 2.0), white, bevel=0.14, seg=4)
    K.rbox("lg_h_stt", (x, y, 2.38), (1.9, 1.7, 0.24), wood, bevel=0.09)
    B = K.SB("lg_h_sti")
    for z in (0.92, 1.72):
        K.rbox("lg_h_std", (x, y + 0.74, z), (1.4, 0.2, 0.68), M("lg_h_low", "#cfe4dc", 0.85, spec=0.08), bevel=0.08)
        K.ball(B, (x, y + 0.9, z), 0.15, 0.12, 0.12, wood, 20, 12)
    vx, vy = x + 0.42, y - 0.36
    K.lathe(B, vx, vy, [(r * 0.8, 2.5 + z * 0.8) for r, z in K.curve([(0.28, 0.0), (0.44, 0.3), (0.4, 0.7), (0.24, 1.0), (0.3, 1.16)], 4)] + [(0.16, 3.4)], M("lg_h_vase", "#8cc4d8", 0.5, spec=0.3), 34)
    gm = M("lg_h_stem", "#7cb070", 0.9, spec=0.05)
    for i, (dx, dy, dz, c) in enumerate(((-0.42, 0.1, 1.72, "#ffd23f"), (0.36, 0.16, 1.86, "#ff9cb4"), (0.0, -0.1, 2.22, "#ffffff"))):
        K.capsule(B, (vx, vy, 3.3), (vx + dx, vy + dy, 2.5 + dz), 0.07, gm, 14)
        pm = M("lg_h_pet%d" % i, c, 0.9, spec=0.05)
        for k in range(6):
            q = 2 * math.pi * k / 6
            K.ball(B, (vx + dx + 0.24 * math.cos(q), vy + dy + 0.08, 2.5 + dz + 0.24 * math.sin(q)), 0.17, 0.1, 0.17, pm, 18, 11)
        K.ball(B, (vx + dx, vy + dy + 0.16, 2.5 + dz), 0.14, 0.12, 0.14, M("lg_h_pmid", "#e8a040", 0.9), 18, 11)
    B.build()


def drip(white):
    """링거대: 굵고 둥근 봉과 통통한 물주머니."""
    x, y = 3.2, -3.9
    m, w = M("lg_h_pole", "#b8c4d0", 0.5, spec=0.35), M("lg_h_bag", "#cfeaf4", 0.45, spec=0.4)
    B = K.SB("lg_h_drip")
    K.lathe(B, x, y, [(0.03, 0.1), (0.8, 0.1), (0.86, 0.2), (0.8, 0.3), (0.2, 0.42), (0.03, 0.42)], m, 40)
    K.capsule(B, (x, y, 0.3), (x, y, 6.3), 0.1, m, 18)
    K.tube(B, [(x - 0.62, y, 6.12), (x - 0.5, y, 6.3), (x, y, 6.36), (x + 0.5, y, 6.3), (x + 0.62, y, 6.12)], 0.1, m, 16, 5)
    K.loft(B, [K.oval(x + 0.6, y, z, 0.42 * q, 0.26 * q, 32, 3.0) for z, q in ((4.62, 0.3), (4.72, 0.7), (4.95, 1.0), (5.7, 1.0), (5.92, 0.8), (6.02, 0.35))], w)
    B.build()


# ------------------------------------------------------------------ 크레파스 그림
CR = dict(y="#ffc42e", r="#ee5a52", b="#4a86dc", g="#5cb45c", p="#a878d8", o="#f28c3c", k="#5a4a5c", s="#f7bfa0", c="#58c0d0")


def drawings(rng):
    yf = YB + 0.16
    pap = [M("lg_d_p%d" % i, c, 0.95, spec=0.03) for i, c in enumerate(("#fffdf6", "#fff6dc", "#f2faff"))]
    B = K.SB("lg_d_line")
    for i, (cx, cz, w, h, rot, kind) in enumerate(((-1.95, 6.55, 1.9, 1.6, 5.0, "sun"), (-4.05, 6.75, 2.0, 1.6, -4.0, "pair"), (-6.0, 6.45, 1.5, 1.7, 6.0, "star"),
                                                  (-2.0, 4.35, 1.9, 1.7, -5.0, "house"), (-4.2, 4.55, 1.9, 1.6, 4.0, "cat"), (-6.05, 4.1, 1.5, 1.6, -6.0, "bowl"))):
        a = math.radians(rot)
        K.rbox("lg_d_paper", (cx, yf - 0.05, cz), (w, 0.1, h), pap[i % 3], bevel=0.03, seg=2, rot=(0.0, a, 0.0))

        def W(u, v, d=0.0):
            return (cx + u * math.cos(a) + v * math.sin(a), yf + 0.03 + d, cz - u * math.sin(a) + v * math.cos(a))
        K.rbox("lg_d_tape", W(0.0, h / 2 - 0.02, 0.06), (0.5, 0.08, 0.2), M("lg_d_tape", "#ffb4c0", 0.9), bevel=0.02, seg=2, rot=(0.0, a + 0.12, 0.0))
        n = [0]

        def line(c, *pts, r=0.062):
            """손으로 그린 굵은 선 (조금씩 삐뚤, 겹치는 선은 높이가 다름)."""
            n[0] += 1
            d = 0.012 * (n[0] % 4)
            K.tube(B, [W(u + rng.uniform(-0.02, 0.02), v + rng.uniform(-0.02, 0.02), d) for u, v in pts], r, M("lg_d_" + c, CR[c], 0.95, spec=0.03), 12, 5)

        def ring(c, u, v, ru, rv):
            line(c, *[(u + ru * math.cos(q), v + rv * math.sin(q)) for q in (2 * math.pi * k / 12 + 0.4 for k in range(13))])

        def dot(c, u, v, ru, rv=None):
            n[0] += 1
            K.ball(B, W(u, v), ru, 0.06 + 0.012 * (n[0] % 4), rv or ru, M("lg_d_" + c, CR[c], 0.95, spec=0.03), 24, 13)
        if kind == "sun":
            dot("y", 0.0, 0.12, 0.3)
            for k in range(8):
                q = 2 * math.pi * k / 8 + 0.2
                line("o", (0.42 * math.cos(q), 0.12 + 0.42 * math.sin(q)), (0.6 * math.cos(q), 0.12 + 0.6 * math.sin(q)))
            line("b", (-0.75, -0.6), (-0.4, -0.5), (0.0, -0.62), (0.4, -0.5), (0.75, -0.6))
        elif kind == "pair":                                             # 오빠와 동생, 손을 잡음
            for u, s, c in ((-0.36, 1.0, "g"), (0.42, 0.76, "y")):
                dot("s", u, 0.3 * s, 0.19 * s)
                line("p", (u - 0.2 * s, 0.32 * s), (u - 0.1 * s, 0.52 * s), (u + 0.12 * s, 0.52 * s), (u + 0.2 * s, 0.32 * s))
                line(c, (u, 0.04), (u - 0.2 * s, -0.36 * s), (u + 0.2 * s, -0.36 * s), (u, 0.04))
                for q in (-1, 1):
                    line("k", (u + q * 0.1 * s, -0.4 * s), (u + q * 0.11 * s, -0.62 * s))
            line("s", (-0.26, -0.1), (0.04, -0.18), (0.32, -0.08))
            dot("r", 0.04, 0.5, 0.09)
        elif kind == "star":
            line("y", *[((0.55 if k % 2 == 0 else 0.25) * math.sin(math.pi * k / 5), 0.05 + (0.55 if k % 2 == 0 else 0.25) * math.cos(math.pi * k / 5)) for k in range(11)])
            dot("c", -0.5, -0.6, 0.09)
            dot("r", 0.52, 0.62, 0.09)
        elif kind == "house":
            line("r", (-0.62, 0.05), (0.0, 0.56), (0.62, 0.05), (-0.62, 0.05))
            line("b", (-0.48, 0.0), (-0.48, -0.6), (0.48, -0.6), (0.48, 0.0))
            line("o", (-0.12, -0.56), (-0.12, -0.24), (0.14, -0.24), (0.14, -0.56))
            line("g", (-0.82, -0.68), (-0.4, -0.7), (0.3, -0.68), (0.82, -0.7))
        elif kind == "cat":
            ring("o", 0.0, -0.05, 0.48, 0.42)
            for q in (-1, 1):
                line("o", (q * 0.44, 0.16), (q * 0.42, 0.56), (q * 0.14, 0.36))
                dot("k", q * 0.17, 0.04, 0.075)
            line("r", (-0.14, -0.2), (0.0, -0.27), (0.14, -0.2))
        else:                                                           # 김 나는 국수 그릇
            line("r", (-0.5, 0.0), (0.5, 0.0), (0.32, -0.48), (-0.32, -0.48), (-0.5, 0.0))
            line("y", (-0.34, 0.12), (-0.14, 0.2), (0.06, 0.1), (0.3, 0.2))
            for u in (-0.2, 0.18):
                line("c", (u, 0.34), (u + 0.08, 0.46), (u, 0.6))
    B.build()
