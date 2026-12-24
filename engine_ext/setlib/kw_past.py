# -*- coding: utf-8 -*-
"""kw_past: 천 년 전 노을국 궁궐 부엌 앞마당 (31편 engine_ext 2026-12, 전부 직접 모델링, 지어낸 양식, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5). 빈 무대 [-6..6, -2..16]
- 부엌채: 벽 y -5, 처마 끝 y -1.4 (높이 7), 지붕 마루 y -9 (높이 11.4). 큰 부엌문 가운데, 창 양옆.
- 화면 왼쪽: 흙 부뚜막과 큰 가마솥 (가마솥 가운데 (3.4,-1), 입구 높이 2.05). warm 에서만 불과 김, 솥 가득 밥.
- 처마 등불 한 개: 고리 위 (-2.5,-1.65,6.32), 크기 1.15 (kw_lamp_part, 가게 등불과 같은 모양). warm 에서만 켜짐.
- 화면 오른쪽 장독 (-7,-2.6), 왼쪽 끝 장작더미 (8.3,-2.6), 옆담 x ±13, 겨울나무. 뒤로 궁궐 지붕들과 산.
- 반대 샷: y 34 담과 솟을문, 그 뒤 산. 카메라가 담 뒤로 가면 담은 숨음.
룩: kw_past_cold (흉년, 눈 쌓인 회색 저녁, 불 꺼짐), kw_past_warm (밤, 가마솥 불과 등불의 따뜻한 빛).
"""
import math

import kw_kita as W
import yg_kita as YG

K, M, L = W.K, W.M, W.L
LAMP = (-2.5, -1.65, 6.32, 1.15)


def cols(cold):
    if cold:
        return dict(tile="#dfe6f2", tube="#f2f5fb", eave="#6f7a92", wall="#c9c4c0", wood="#7d6660", dark="#5f4f50", stone="#a9afbd",
                    ground="#e6ebf5", ridge="#eef2fa", clay="#a89488", tree="#6d6268", panel="#a99c94", far="#c3cad8")
    return dict(tile="#3f4a72", tube="#53608c", eave="#7f8cb8", wall="#e8d3b4", wood="#9a5a3c", dark="#6e4034", stone="#9a94a8",
                ground="#a98a78", ridge="#5f6c98", clay="#c08a62", tree="#5a4450", panel="#f0c888", far="#4a4a80")


def hall(name, cx, y, w, z0, h, c, tier=True):
    """멀리 보이는 궁궐 전각: 돌 기단, 벽과 기둥, 한두 겹 지붕."""
    st, wl, wd = M("kw_p_stone", c["stone"], 0.9, spec=0.12), M("kw_p_fwall", c["wall"], 0.92, spec=0.08), M("kw_p_wood", c["wood"], 0.75, spec=0.2)
    tl, tb, ev, rg = M("kw_p_tile", c["tile"], 0.75, spec=0.2), M("kw_p_tube", c["tube"], 0.7, spec=0.22), M("kw_p_eave", c["eave"], 0.7, spec=0.2), M("kw_p_ridge", c["ridge"], 0.7, spec=0.2)
    d = w * 0.42
    B = K.Batch(name)
    B.box((cx, y - d / 2, z0 / 2 - 0.5), (w + 3.0, d + 3.0, z0 + 1.0), st)
    B.box((cx, y - d / 2, z0 + h / 2), (w - 1.0, d - 1.0, h), wl)
    n = max(3, int(w / 3.6))
    for i in range(n + 1):
        W.cyl(B, (cx - w / 2 + 0.5 + (w - 1.0) * i / n, y - 0.3, z0 - 0.1), (0, 0, 1), 0.42, h + 0.1, wd, sides=20)
    B.build()
    z = z0 + h
    W.roof(name + "_f", cx, y + 2.6, y - d / 2, w + 6.0, z, z + w * 0.24, tl, tb, lift=1.8, step=1.7, r=0.36, eave=ev, under=(wd, wd), rafters=False)
    zt, wt = z + w * 0.24, w + 5.4
    if tier:
        B = K.Batch(name + "_u")
        B.box((cx, y - d / 2 - 0.4, zt - 1.0), (w * 0.66, d * 0.4, 7.2), wl)                     # 아래 지붕 속까지 내려 묻음
        for i in range(n):
            W.cyl(B, (cx - w * 0.31 + w * 0.62 * i / (n - 1), y - d / 2 + d * 0.2 - 0.3, zt - 4.6), (0, 0, 1), 0.36, 7.2, wd, sides=20)
        B.build()
        W.roof(name + "_g", cx, y - d * 0.1 + 1.0, y - d * 0.62, w * 0.66 + 5.0, zt + 2.6, zt + 2.6 + w * 0.2, tl, tb, lift=1.6, step=1.7, r=0.36, eave=ev, under=(wd, wd), rafters=False)
        W.ridge_beam(name + "_n", cx - w / 2 - 2.7, cx + w / 2 + 2.7, y - d / 2, zt + 0.2, 0.5, rg)     # 아래 지붕 마루
        zt, wt, d = zt + 2.6 + w * 0.2, w * 0.66 + 4.6, d * 1.24
    W.ridge_beam(name + "_m", cx - wt / 2, cx + wt / 2, y - d / 2, zt + 0.25, 0.62, rg, M("kw_p_gold", "#d8a850", 0.45, spec=0.5))


def wall_x(name, x, y0, y1, h, c):
    """옆담 (y 방향으로 긴 담, 기와 갓)."""
    st, wl, tl = M("kw_p_stone", c["stone"], 0.9, spec=0.12), M("kw_p_yard", c["wall"], 0.92, spec=0.08), M("kw_p_ridge", c["ridge"], 0.7, spec=0.2)
    B = K.Batch(name)
    B.box((x, (y0 + y1) / 2, 0.45), (1.5, y1 - y0, 1.5), st)
    B.box((x, (y0 + y1) / 2, h / 2 + 0.4), (1.1, y1 - y0 - 0.1, h - 0.6), wl)
    P = [(-1.15, h - 0.1), (1.15, h - 0.1), (1.15, h + 0.12), (0.3, h + 0.86), (-0.3, h + 0.86), (-1.15, h + 0.12)]
    W.loft(B, [[(x + a, y, z) for a, z in P][::-1] for y in (y0 - 0.2, y1 + 0.2)], tl)
    K.bev(B.build(), 0.08)
    B = K.SB(name + "_t")
    K.capsule(B, (x, y0 - 0.2, h + 0.95), (x, y1 + 0.2, h + 0.95), 0.32, tl, 18)
    B.build()


def hearth(c, warm):
    clay, st, iron = M("kw_p_clay", c["clay"], 0.92, spec=0.08), M("kw_p_stone", c["stone"], 0.9, spec=0.12), M("kw_p_iron", "#3f3c4e", 0.45, spec=0.5)
    x, y = 3.4, -1.0
    K.rbox("kw_p_hbase", (x, y - 0.1, 0.12), (5.4, 3.5, 0.5), st, bevel=0.14)
    # 불구멍이 있는 흙 부뚜막 (앞면 y 0.4)
    B = K.Batch("kw_p_hearth")
    B.box((x, y - 0.75, 0.98), (4.7, 1.9, 1.4), clay)
    for s in (-1, 1):
        B.box((x + s * 1.65, y + 0.75, 0.98), (1.4, 1.3, 1.4), clay)
    B.box((x, y + 0.75, 1.45), (2.0, 1.29, 0.46), clay)
    K.bev(B.build(), 0.12)
    K.rbox("kw_p_hback", (x, y + 0.24, 0.78), (1.88, 0.12, 0.88), M("kw_p_soot", "#2c2430", 0.95, spec=0.02), bevel=0.02)
    # 가마솥: 둥근 배 + 넓은 전 + 두 손잡이
    B = K.Batch("kw_p_pot")
    W.lathe(B, x, y, W.curve([(0.9, 1.3), (1.3, 1.5), (1.5, 1.78), (1.46, 2.02)], 4) + [(1.76, 2.05), (1.76, 2.17), (1.4, 2.19), (1.3, 2.0), (1.05, 1.84), (0.6, 1.76), (0.05, 1.74)], iron, 48)
    for s in (-1, 1):
        W.torus(B, (x + s * 1.78, y, 2.12), 0.24, 0.09, iron, "z", 24, 10)
    K.smooth(B.build())
    if warm:
        B = K.SB("kw_p_rice")                                                            # 가득한 밥: 굵은 알갱이 언덕
        rice = M("kw_p_ricem", "#fff6e2", 0.7, spec=0.2)
        W.ball(B, (x, y, 1.98), 1.29, 1.29, 0.56, rice, 40, 20)
        for i in range(26):
            r, a = 1.08 * math.sqrt((i + 0.6) / 26), i * 2.39996
            W.ball(B, (x + r * math.cos(a), y + r * math.sin(a), 1.98 + 0.56 * math.sqrt(max(0.0, 1 - (r / 1.29) ** 2)) - 0.02), 0.24, 0.2, 0.13, rice, 14, 8)
        B.build()
        B = K.SB("kw_p_logs")
        w = M("kw_p_log", "#6e4234", 0.85)
        for q, z in ((-0.42, 0.52), (0.42, 0.52), (0.0, 0.7)):
            K.capsule(B, (x + q, y + 0.5, z), (x + q * 0.7, y + 1.75, z), 0.19, w, 16)
        B.build()
        W.fire(x - 0.34, y + 0.95, 0.62, 0.52, "#ff8a2c", "#ffd35a")
        W.fire(x + 0.36, y + 0.9, 0.62, 0.46, "#ff8a2c", "#ffd35a")
        K.light((x, y + 2.3, 1.1), "#ff9a48", 260.0, 0.5)
        K.light((x, y + 0.3, 3.4), "#ffc27a", 120.0, 0.8)
        W.steam(x, y, 2.7, 0.42, 5, 3.0)
    else:                                                                                  # 텅 빈 솥 옆에 세워 둔 나무 뚜껑
        B = K.Batch("kw_p_lid")
        lid = M("kw_p_lidm", "#8b7468", 0.8)
        W.cyl(B, (x - 2.75, y + 1.35, 1.36), (-0.32, 0.9, 0.3), 1.3, 0.24, lid, sides=44)
        W.cyl(B, (x - 2.8, y + 1.53, 1.42), (-0.32, 0.9, 0.3), 0.3, 0.3, M("kw_p_dark", c["dark"], 0.8), sides=28)
        K.bev(B.build(), 0.05)


def build(rng, lk):
    cold = lk.get("kw") == "cold"
    c = cols(cold)
    st, wl, wd, dk = (M("kw_p_stone", c["stone"], 0.9, spec=0.12), M("kw_p_wall", c["wall"], 0.92, spec=0.08),
                      M("kw_p_wood", c["wood"], 0.75, spec=0.2), M("kw_p_dark", c["dark"], 0.8, spec=0.15))
    tl, tb, ev, rg = (M("kw_p_tile", c["tile"], 0.75, spec=0.2), M("kw_p_tube", c["tube"], 0.7, spec=0.22),
                      M("kw_p_eave", c["eave"], 0.7, spec=0.2), M("kw_p_ridge", c["ridge"], 0.7, spec=0.2))
    gold = M("kw_p_gold", "#d8a850", 0.45, spec=0.5)
    # ---------------- 땅 (무대는 평평, 바깥만 완만한 언덕)
    f = lambda x, y: 0.0 if -14 < x < 14 and -12 < y < 36 else -0.3 + 0.5 * math.sin(x * 0.09) * math.sin(y * 0.07)     # noqa: E731
    K.grid_mesh("kw_p_ground", W.K.steps((-150.0, -14.0, 8.0), (-14.0, 14.0, 4.0), (14.0, 150.0, 8.0)), sorted(set([-150 + 8 * i for i in range(17)] + [-12 + 4 * i for i in range(13)] + [44 + 8 * i for i in range(14)])),
                f, M("kw_p_gr", c["ground"], 0.95, spec=0.06))
    B = K.Batch("kw_p_path")                                                             # 납작한 디딤돌
    for i, (x, y) in enumerate(((0.4, 18.6), (-0.5, 21.4), (0.5, 24.2), (-0.4, 27.0), (0.3, 29.8))):
        W.cyl(B, (x, y, -0.14), (0, 0, 1), 1.15, 0.24, st, sides=32)
    K.bev(B.build(), 0.05)
    # ---------------- 부엌채
    K.rbox("kw_p_base", (0.0, -8.4, 0.2), (21.0, 7.6, 0.9), st, bevel=0.12)                 # 기단 (앞면 y -4.6)
    B = K.Batch("kw_p_kwall")
    for x0, x1, z0, z1 in ((-9.6, -1.9, 0.6, 2.7), (1.9, 9.6, 0.6, 2.7), (-9.6, -7.6, 2.7, 5.2), (-4.0, -1.9, 2.7, 5.2), (1.9, 4.0, 2.7, 5.2),
                           (7.6, 9.6, 2.7, 5.2), (-9.6, 9.6, 5.2, 8.6)):
        B.box(((x0 + x1) / 2, -5.4, (z0 + z1) / 2), (x1 - x0, 0.8, z1 - z0), wl)
    B.build()
    B = K.Batch("kw_p_kside")
    for s in (-1, 1):
        B.box((s * 9.2, -8.6, 4.4), (0.8, 5.6, 7.8), wl)
    B.box((0.0, -11.6, 4.4), (19.2, 0.8, 7.8), wl)
    B.box((0.0, -10.2, 4.0), (17.2, 0.4, 7.0), M("kw_p_in", "#5a5468" if cold else "#a8765a", 0.95, spec=0.03))          # 부엌 안쪽 벽
    B.build()
    B = K.Batch("kw_p_frame")
    for x in (-9.5, -2.25, 2.25, 9.5):                                                    # 둥근 기둥 + 주춧돌
        W.cyl(B, (x, -4.72, 0.5), (0, 0, 1), 0.44, 7.2, wd, sides=32)
        W.cyl(B, (x, -4.72, 0.55), (0, 0, 1), 0.66, 0.42, st, sides=32)
    B.box((0.0, -4.82, 5.44), (19.6, 0.7, 0.6), wd)
    B.box((0.0, -4.86, 7.3), (19.6, 0.8, 0.6), wd)
    for s in (-1, 1):                                                                    # 창틀과 굵은 살
        x = s * 5.8
        for dz in (2.62, 5.2):
            B.box((x, -4.93, dz), (4.3, 0.44, 0.36), dk)
        for dx in (-1.9, 1.9):
            B.box((x + dx, -4.95, 3.9), (0.36, 0.4, 2.5), dk)
        B.box((x, -4.97, 3.9), (0.26, 0.3, 2.4), dk)
    B.build()
    B = K.Batch("kw_p_pane")                                                             # 창호지
    pane = M("kw_p_panem", c["panel"], 0.9, spec=0.05) if cold else K.glow("#ffb765", 0.8)
    for s in (-1, 1):
        B.box((s * 5.8, -5.36, 3.95), (3.6, 0.3, 2.5), pane)
    B.build()
    B = K.Batch("kw_p_doors")                                                            # 활짝 연 나무 문 두 짝
    dm = K.planks("kw_p_doorm", (c["wood"], c["dark"], c["wood"]), 0.62, 0.8, axis="z", seam=c["dark"])
    for s in (-1, 1):
        B.box((s * 2.92, -4.12, 2.98), (1.5, 0.2, 4.4), dm, s * 14.0)
    K.bev(B.build(), 0.05)
    K.rbox("kw_p_sill", (0.0, -4.05, 0.05), (4.6, 1.5, 0.62), st, bevel=0.1)                # 댓돌
    # 부엌 안: 선반과 그릇 (열린 문으로 보임)
    B = K.Batch("kw_p_shelf")
    for z in (2.3, 4.0):
        B.box((0.0, -9.5, z), (6.4, 1.1, 0.24), dk)
    B.build()
    B = K.Batch("kw_p_bowls")
    bw = M("kw_p_bowl", "#d8d4d0" if cold else "#f0dcc0", 0.6, spec=0.3)
    for z in (2.42, 4.12):
        for x in (-1.5, 0.0, 1.5):
            W.lathe(B, x, -9.4, [(0.24, z), (0.52, z + 0.42), (0.5, z + 0.48), (0.42, z + 0.46), (0.1, z + 0.14)], bw, 28)
    K.smooth(B.build())
    if not cold:
        K.light((0.0, -8.0, 4.6), "#ffc488", 120.0, 1.0)
    h, yy = W.roof("kw_p_roof", 0.0, -1.4, -8.6, 23.0, 7.0, 11.4, tl, tb, lift=1.0, step=1.05, r=0.22, eave=ev, under=(wd, dk))
    W.roof("kw_p_roofb", 0.0, -15.6, -8.6, 23.0, 7.0, 11.4, tl, tb, lift=1.0, step=1.05, r=0.22, eave=ev, under=(wd, dk), rafters=False)
    W.ridge_beam("kw_p_rb", -11.3, 11.3, -8.6, 11.7, 0.46, rg, gold)
    # ---------------- 처마 등불 (이야기의 열쇠)
    x, y, z, s = LAMP
    d = L.lamp("kw_p_lamp", x, y, z, s, on=not cold, move=True)
    if not cold:
        L.shine(d, 210.0)
    B = K.SB("kw_p_hook")                                                                # 처마 나무에서 내려온 쇠고리
    K.capsule(B, (x, y, z + 0.3), (x, y, z - 0.1), 0.08, M("kw_p_iron", "#3f3c4e", 0.45, spec=0.5), 14)
    B.build()
    hearth(c, not cold)
    # ---------------- 장독과 장작
    jm, jl = M("kw_p_jar", "#7d6058" if cold else "#8e5240", 0.5, spec=0.35), M("kw_p_jarl", "#eaeff8" if cold else "#7a4438", 0.6, spec=0.3)
    K.rbox("kw_p_jbase", (-7.6, -2.5, 0.14), (4.8, 3.2, 0.52), st, bevel=0.12)
    B = K.Batch("kw_p_jars")
    for x, y, r, hh in ((-6.4, -2.9, 0.86, 1.9), (-8.5, -3.0, 0.98, 2.3), (-7.5, -1.65, 0.66, 1.25), (-9.2, -1.6, 0.52, 1.0)):
        W.jar(B, x, y, 0.38, r, hh, jm, jl)
    K.smooth(B.build(), 40)
    B = K.Batch("kw_p_wood")
    bark, cut = M("kw_p_bark", c["dark"], 0.88, spec=0.08), M("kw_p_cut", "#c3b0a0" if cold else "#d8a878", 0.85, spec=0.08)
    for row, n in ((0, 4), (1, 3), (2, 2)) if not cold else ((0, 2),):                    # 흉년에는 장작도 두 개뿐
        for i in range(n):
            x, z = 8.6 + (i - (n - 1) / 2) * 0.84, 0.4 + row * 0.73
            W.cyl(B, (x, -3.5, z), (0, 1, 0), 0.4, 2.2, bark, sides=26)
            W.cyl(B, (x, -1.36, z), (0, 1, 0), 0.31, 0.14, cut, sides=26)
    K.smooth(B.build(), 35)
    # ---------------- 담, 나무
    for s in (-1, 1):
        with K.cut((s * 13.0, 0.0, 0.0), (-s, 0.0, 0.0)):
            wall_x("kw_p_yw%d" % s, s * 13.0, -11.0, 33.2, 4.2, c)
    B = K.SB("kw_p_trees")
    tm, sn = M("kw_p_tree", c["tree"], 0.9, spec=0.06), M("kw_p_snow", "#f2f5fb", 0.95, spec=0.05) if cold else None
    for x, y, s in ((-16.5, -9.0, 1.9), (17.0, -12.0, 2.1), (-17.0, 12.0, 1.8), (17.5, 22.0, 2.0), (-10.0, 41.0, 2.0), (12.0, 43.0, 1.8)):
        W.bare_tree(B, x, y, 0.0, s, tm, rng, sn)
    B.build()
    # ---------------- 뒤: 궁궐 지붕과 산
    hall("kw_p_h1", -13.0, -34.0, 24.0, 5.0, 5.4, c)
    hall("kw_p_h2", 15.0, -46.0, 28.0, 7.0, 6.0, c)
    hall("kw_p_h3", 42.0, -40.0, 20.0, 3.0, 5.0, c, False)
    hall("kw_p_h4", -44.0, -44.0, 22.0, 3.0, 5.0, c, False)
    mc = ("#b9c3d6", "#a7b3ca", "#97a4be") if cold else ("#3c3a74", "#46427e", "#524c8a")
    for i, (yb, h0, amp) in enumerate(((-110.0, 34.0, 11.0), (-165.0, 60.0, 17.0), (-225.0, 88.0, 24.0))):
        m = M("kw_p_mt%d" % i, mc[i], 0.98, spec=0.02)
        YG.ridge("kw_p_mb%d" % i, yb, h0, amp, 1.3 + 2.1 * i, m, -260.0, 260.0)
        YG.ridge("kw_p_mf%d" % i, -yb + 20.0, h0 * 0.8, amp, 4.2 + 1.7 * i, m, -260.0, 260.0, back=-1.0)
    # ---------------- 앞담과 솟을문 (반대 샷)
    with K.cut((0.0, 33.0, 0.0), (0.0, -1.0, 0.0)):
        B = K.Batch("kw_p_fwall")
        fw = M("kw_p_yard", c["wall"], 0.92, spec=0.08)
        for s in (-1, 1):
            B.box((s * 8.25, 34.0, 0.45), (8.5, 1.5, 1.5), st)
            B.box((s * 8.25, 34.0, 2.5), (8.44, 1.1, 3.6), fw)
            P = [(-1.15, 4.1), (1.15, 4.1), (1.15, 4.32), (0.3, 5.06), (-0.3, 5.06), (-1.15, 4.32)]
            W.loft(B, [[(xx, 34.0 + a, z) for a, z in P] for xx in (s * 8.25 - 4.25, s * 8.25 + 4.25)], rg)
        K.bev(B.build(), 0.08)
        B = K.Batch("kw_p_gate")
        for s in (-1, 1):
            W.cyl(B, (s * 3.7, 34.0, -0.1), (0, 0, 1), 0.55, 6.6, wd, sides=32)
            B.box((s * 1.64, 34.0, 2.82), (3.2, 0.36, 5.8), dm)
        B.box((0.0, 34.0, 0.06), (6.6, 0.8, 0.5), st)                                    # 문지방
        B.box((0.0, 34.0, 2.8), (0.5, 0.52, 5.7), wd)                                    # 가운데 문설주 (틈 가림)
        B.box((0.0, 34.0, 6.0), (8.6, 0.9, 0.8), wd)
        K.bev(B.build(), 0.06)
        B = K.Batch("kw_p_gsun")
        W.sun_mountain(B, 0.0, 33.74, 3.4, 0.8, gold, -1)
        K.smooth(B.build(), 35)
        W.roof("kw_p_gr1", 0.0, 31.6, 34.0, 11.0, 6.7, 8.9, tl, tb, lift=0.8, step=1.0, r=0.22, eave=ev, under=(wd, dk), rafters=False)
        W.roof("kw_p_gr2", 0.0, 36.4, 34.0, 11.0, 6.7, 8.9, tl, tb, lift=0.8, step=1.0, r=0.22, eave=ev, under=(wd, dk), rafters=False)
        W.ridge_beam("kw_p_grb", -5.3, 5.3, 34.0, 9.1, 0.4, rg, gold)
    if not cold:
        W.PK.heaven("legend", rng, moon=(-96.0, 345.0, 46.0))
    K.front_fill("#dfe6fa" if cold else "#cfc0ff", 0.5 if cold else 0.6)
    if not cold:
        K.area((0.0, 9.0, 12.0), "#ffd6a8", 420.0, size=11.0)
