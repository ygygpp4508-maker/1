# -*- coding: utf-8 -*-
"""mg_yard: 학교 운동장 (32편 engine_ext 2026-12, 전부 직접 모델링, 지어낸 건물, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5). 빈 무대 [-9..9, -8..18]
- 가운데 길 x -4..4 는 y -44 까지 비어 있음 (달려오는 장면용).
- 학교: 앞면 y -56, 3층 (높이 17.4), 초록 지붕, 가운데 둥근 시계탑 (x 0, 앞 y -51, 꼭대기 37).
- 강당: 화면 왼쪽 뒤, 가운데 x 18, 앞면 y -32, 둥근 지붕, 큰 초록 문 (18,-31).
- 축구 골대: 화면 오른쪽 (-14,-14). 플라타너스는 x ±12 바깥. 반대쪽(y 44)은 교문과 산울타리, 동네 지붕과 언덕.
룩: mg_yard_day, mg_yard_sun
"""
import math

import mg_kitd as G
import yg_kita as YG

K, W, M = G.K, G.W, G.M


def ground():
    """운동장 흙 + 밝은 길 + 바깥 잔디 (경계는 재질 안에서만)."""
    def mk(nm):
        n = K.Nodes(nm, 0.95, 0.05)
        r = lambda v, a, b: G.D.ramp01(n, v, a, b)                                          # noqa: E731
        ax = n.math("ABSOLUTE", n.x)
        col = n.blotch("#dcbd90", "#d3b184", 0.06)
        wob = n.math("MULTIPLY", n.math("SINE", n.math("MULTIPLY", n.y, 0.21)), 0.22)
        col = n.mix(r(n.math("ADD", ax, wob), 4.6, 4.2), col, "#ecd6ae")                       # 길
        dx, dy = n.x, n.math("SUBTRACT", n.y, 5.0)                                            # 굵은 흰 원 (한 줄)
        q = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", dx, dx), n.math("MULTIPLY", dy, dy)))
        ln = n.math("ABSOLUTE", n.math("SUBTRACT", q, 8.0))
        col = n.mix(r(ln, 0.24, 0.17), col, "#f6eddb")
        gr = n.blotch("#83b45c", "#76a853", 0.05)
        out = n.math("MAXIMUM", r(n.math("SUBTRACT", n.math("ADD", ax, wob), n.math("MULTIPLY", n.math("MULTIPLY", r(n.y, -15.0, -20.0), r(n.x, 6.0, 9.0)), 14.0)), 17.6, 18.0), n.math("MAXIMUM", r(n.y, 45.8, 46.2), r(n.y, -62.0, -62.4)))
        return n.done(n.mix(out, col, gr))
    return K.cached("mg_y_ground", mk)


def school(late):
    cr, cr2 = M("mg_y_cream", "#f3e9d6", 0.88, spec=0.1), M("mg_y_cream2", "#e2d2b4", 0.88, spec=0.1)
    gr, roof = M("mg_y_green", "#4e7a5a", 0.65, spec=0.2), M("mg_y_roof", "#5a8a66", 0.7, spec=0.18)
    fr, gl = M("mg_y_frame", "#fffaf0", 0.6, spec=0.25), M("mg_y_glass", "#f2c98c" if late else "#93c4e2", 0.35, spec=0.4)
    li, dark, gold = M("mg_y_shine", "#ffe9c4" if late else "#cfe8f6", 0.5), M("mg_y_dark", "#5b4a3c", 0.6), M("mg_y_gold", "#f6c445", 0.4, spec=0.5)
    y, H = -56.0, 17.4
    B = K.Batch("mg_y_body")
    B.box((0.0, y - 6.0, H / 2 - 0.5), (60.0, 12.0, H + 1.0), cr)
    B.build()
    B = K.Batch("mg_y_bands")
    B.box((0.0, y - 5.9, 0.5), (60.8, 12.8, 2.2), cr2)
    for z in (6.3, 11.9):
        B.box((0.0, y - 5.9, z), (60.6, 12.7, 0.5), cr2)
    B.box((0.0, y - 5.9, H - 0.1), (61.6, 13.8, 0.8), gr)
    K.bev(B.build(), 0.1)
    B = K.Batch("mg_y_roofb")                                                            # 네모 지붕
    q = lambda a, b, z: [(-a, y - 6.0 - b, z), (a, y - 6.0 - b, z), (a, y - 6.0 + b, z), (-a, y - 6.0 + b, z)]         # noqa: E731
    K.loft(B, [q(31.4, 7.4, H + 0.2), q(31.4, 7.4, H + 0.7), q(27.0, 1.2, H + 6.0), q(26.6, 0.8, H + 6.2)], roof)
    K.bev(B.build(), 0.12)
    F, P, L = K.Batch("mg_y_wf"), K.Batch("mg_y_wg"), K.Batch("mg_y_wl")
    for z in (3.95, 9.2, 14.7):
        for k in range(6):
            for s in (-1, 1):
                G.window(F, P, L, s * (7.0 + 4.3 * k), y, z, 2.9, 3.0, fr, gl, li)
    K.bev(F.build(), 0.05)
    P.build()
    L.build()
    # 시계탑: 둥근 몸통, 초록 고깔 지붕
    ty = y + 0.4
    B = K.Batch("mg_y_tower")
    W.lathe(B, 0.0, ty, [(4.9, -0.5), (4.9, 1.6), (4.5, 1.62), (4.5, 26.2)], cr, 56)
    for z in (6.3, 11.9, 17.6):
        W.lathe(B, 0.0, ty, [(4.3, z - 0.32), (4.74, z - 0.32), (4.74, z + 0.32), (4.3, z + 0.32)], cr2, 56)
    W.lathe(B, 0.0, ty, [(4.3, 25.4), (5.3, 25.8), (5.3, 26.5), (4.4, 26.6)], gr, 56)
    W.lathe(B, 0.0, ty, W.curve([(5.6, 26.4), (5.3, 26.9), (3.6, 29.6), (1.6, 33.0), (0.3, 36.0)], 5), roof, 56)
    K.ball(B, (0.0, ty, 36.3), 0.62, 0.62, 0.62, gold, 28, 16)
    K.smooth(B.build(), 40)
    B, H2 = K.Batch("mg_y_clock"), K.Batch("mg_y_hands")
    G.clock(B, H2, 0.0, ty + 4.5, 21.8, 2.5, gr, M("mg_y_face", "#fffaf0", 0.6), dark, gold)
    K.smooth(B.build(), 40)
    K.bev(H2.build(), 0.03)
    F, P, L = K.Batch("mg_y_twf"), K.Batch("mg_y_twg"), K.Batch("mg_y_twl")
    for z in (9.3, 14.8):
        G.window(F, P, L, 0.0, ty + 4.46, z, 3.0, 3.2, fr, gl, li)
    K.bev(F.build(), 0.05)
    P.build()
    L.build()
    # 현관: 둥근 아치 문과 낮은 계단
    f = ty + 4.4
    B = K.Batch("mg_y_door")
    G.slab(B, G.arch(2.7, -0.3, 2.9), f - 1.4, f + 0.9, cr2)
    G.slab(B, G.arch(2.1, 0.5, 2.8), f - 1.0, f + 1.02, gr)
    G.slab(B, [(0.12, 0.62), (0.12, 4.86), (-0.12, 4.86), (-0.12, 0.62)], f, f + 1.12, cr2)
    K.bev(B.build(), 0.06)
    B = K.Batch("mg_y_steps")
    for k in range(2):
        B.box((0.0, f + 0.9 + 0.7 * (1 - k), 0.12 + 0.26 * k), (7.4 - 0.9 * k, 2.4, 0.42), cr2)
    K.bev(B.build(), 0.05)
    B = K.SB("mg_y_knob")
    for s in (-1, 1):
        K.ball(B, (s * 0.5, f + 1.1, 2.5), 0.17, 0.17, 0.17, gold, 18, 10)
    B.build()


def gym(late):
    """강당: 둥근 지붕, 큰 두 짝 문, 높은 둥근 창."""
    cr, cr2 = M("mg_y_cream", "#f3e9d6", 0.88, spec=0.1), M("mg_y_cream2", "#e2d2b4", 0.88, spec=0.1)
    gr, roof, fr = M("mg_y_green", "#4e7a5a", 0.65, spec=0.2), M("mg_y_roof", "#5a8a66", 0.7, spec=0.18), M("mg_y_frame", "#fffaf0", 0.6, spec=0.25)
    gl, gold = M("mg_y_glass", "#93c4e2", 0.35, spec=0.4), M("mg_y_gold", "#f6c445", 0.4, spec=0.5)
    x, y, a = 18.0, -32.0, 10.0
    top = lambda r, z, k: [(x + r * math.cos(math.pi * i / 28), z + r * k * math.sin(math.pi * i / 28)) for i in range(29)]     # noqa: E731
    B = K.Batch("mg_y_gym")
    G.slab(B, [(x + a, -0.5)] + top(a, 8.0, 0.62) + [(x - a, -0.5)], y - 18.0, y, cr)
    B.build()
    B = K.Batch("mg_y_gymb")
    B.box((x, y - 8.9, 0.4), (2 * a + 0.7, 18.8, 2.0), cr2)
    K.bev(B.build(), 0.1)
    B = K.SB("mg_y_gymr")                                                                # 둥근 지붕 (두께 0.7, 앞뒤로 나옴)
    o, i = top(a + 0.9, 7.7, 0.64), top(a + 0.1, 7.7, 0.64)
    K.loft(B, [[(xx, yy, z) for xx, z in o + i[::-1]][::-1] for yy in (y - 18.8, y + 1.0)], roof)
    K.smooth(B.build(), 40)
    B = K.Batch("mg_y_gymd")
    f = y + 0.02
    G.slab(B, [(x + 3.5, 0.02), (x + 3.5, 6.1), (x - 3.5, 6.1), (x - 3.5, 0.02)], f - 0.4, f + 0.55, cr2)
    for s in (-1, 1):
        G.slab(B, [(x + s * 1.5 + 1.42, 0.12), (x + s * 1.5 + 1.42, 5.6), (x + s * 1.5 - 1.42, 5.6), (x + s * 1.5 - 1.42, 0.12)], f - 0.2, f + 0.75, gr)
        B.box((x + s * 1.5, f + 0.76, 3.9), (1.7, 0.3, 1.9), gl)
        B.box((x + s * 0.42, f + 0.9, 2.3), (0.22, 0.44, 1.2), gold)
    K.bev(B.build(), 0.05)
    B = K.Batch("mg_y_gymw")
    K.cyl(B, (x, y - 0.3, 10.2), (0, 1, 0), 1.75, 0.8, fr, sides=48)
    K.cyl(B, (x, y - 0.2, 10.2), (0, 1, 0), 1.35, 0.8, gl, sides=48)
    B.box((x, y + 0.5, 10.2), (0.26, 0.42, 2.6), fr)
    B.box((x, y + 0.46, 10.2), (2.6, 0.42, 0.26), fr)
    K.smooth(B.build(), 40)
    F, P, L = K.Batch("mg_y_gwf"), K.Batch("mg_y_gwg"), K.Batch("mg_y_gwl")
    li = M("mg_y_shine", "#ffe9c4" if late else "#cfe8f6", 0.5)
    for s in (-1, 1):
        G.window(F, P, L, x + s * 6.6, y, 5.2, 2.7, 3.4, fr, gl, li)
    K.bev(F.build(), 0.05)
    P.build()
    L.build()
    B = K.Batch("mg_y_flags")                                                             # 축제 준비: 굵은 색 삼각 깃발
    cs = [M("mg_y_fl%d" % j, c, 0.8) for j, c in enumerate(("#e8663c", "#f6c445", "#4e7a5a", "#7fb8dc"))]
    pt = lambda t: (x - 8.4 + 16.8 * t, 8.3 - 1.0 * (1 - (2 * t - 1) ** 2))                    # noqa: E731
    for j in range(9):
        (xa, za), (xb, zb) = pt((j + 0.06) / 9), pt((j + 0.94) / 9)
        G.slab(B, [(xb, zb), (xa, za), ((xa + xb) / 2, (za + zb) / 2 - 1.5)], y + 0.62, y + 0.76, cs[j % 4])
    B.build()
    B = K.SB("mg_y_flagr")
    W.tube(B, [(pt(t / 8)[0], y + 0.69, pt(t / 8)[1] + 0.04) for t in range(9)], 0.11, fr, 12, 4)
    B.build()


def build(rng, lk):
    late = lk.get("mg") == "sun"
    cr, cr2, gr = M("mg_y_cream", "#f3e9d6", 0.88, spec=0.1), M("mg_y_cream2", "#e2d2b4", 0.88, spec=0.1), M("mg_y_green", "#4e7a5a", 0.65, spec=0.2)
    f = lambda x, y: 0.0 if abs(x) < 34 and -80 < y < 60 else 0.8 * math.sin(x * 0.05) * math.sin(y * 0.045) - 0.2       # noqa: E731
    K.grid_mesh("mg_y_gnd", K.steps((-260, -34, 9), (-34, 34, 4), (34, 260, 9)), K.steps((-200, -80, 9), (-80, 60, 4), (60, 300, 9)), f, ground())
    school(late)
    gym(late)
    G.goal("mg_y_goal", -14.0, -14.0, -58.0)
    wood = G.bark()
    lv = [G.leaf_mat("mg_y_leaf%d" % i, *c, 5.0, 17.0) for i, c in enumerate((("#3f7a42", "#6aa84f", "#93c767"), ("#47844a", "#76b257", "#9ccb6c"), ("#3a713f", "#5f9d4b", "#86bd60")))]
    for i, (x, y, s) in enumerate(((-13.5, -27.0, 1.15), (-21.0, -36.0, 1.3), (-12.5, -43.0, 1.05), (14.8, -13.5, 1.1), (21.0, -4.0, 1.2), (-21.0, -4.0, 1.2),
                                   (16.5, 13.0, 1.1), (-17.5, 12.0, 1.15), (-16.5, 31.0, 1.15), (17.0, 32.0, 1.2), (31.5, -24.0, 1.3), (-31.0, -22.0, 1.4),
                                   (-9.5, 53.0, 1.2), (11.0, 55.0, 1.3), (-27.0, 52.0, 1.4), (28.0, 52.0, 1.4), (7.5, -47.5, 0.85))):
        G.plane_tree("mg_y_tr%d" % i, x, y, s, wood, lv, rng)
    hg = M("mg_y_hedge", "#5c9550", 0.92, spec=0.06)
    for i, (x0, x1) in enumerate(((-25.0, -7.2), (9.2, 25.0))):                             # 학교 앞 화단
        G.hedge("mg_y_hg%d" % i, x0, x1, -53.6, -51.8, 1.5, hg)
    for s in (-1, 1):
        G.hedge("mg_y_hs%d" % s, min(s * 23.2, s * 25.2), max(s * 23.2, s * 25.2), -12.0 if s > 0 else -26.0, 43.0, 2.6, hg)
    G.bench("mg_y_b0", 12.2, -7.0, -62.0)
    G.bench("mg_y_b1", -12.4, 5.5, 74.0)
    # ---------------- 교문 쪽 (반대 샷)
    with K.cut((0.0, 43.0, 0.0), (0.0, -1.0, 0.0)):
        for s in (-1, 1):
            K.rbox("mg_y_gp", (s * 6.0, 44.4, 2.7), (1.9, 1.9, 6.0), cr, bevel=0.14)
            K.rbox("mg_y_gc", (s * 6.0, 44.4, 5.9), (2.5, 2.5, 0.6), gr, bevel=0.14)
            G.hedge("mg_y_hf%d" % s, min(s * 7.1, s * 25.4), max(s * 7.1, s * 25.4), 43.6, 45.4, 3.0, hg)
        B = K.SB("mg_y_gball")
        for s in (-1, 1):
            K.ball(B, (s * 6.0, 44.4, 6.75), 0.72, 0.72, 0.72, M("mg_y_gold", "#f6c445", 0.4, spec=0.5), 28, 16)
        B.build()
    B, R = K.Batch("mg_y_town"), K.Batch("mg_y_townr")                                       # 동네 집
    wl = [M("mg_y_hw%d" % i, c, 0.9, spec=0.08) for i, c in enumerate(("#f0dcc0", "#e6cdb4", "#dfe3dc"))]
    rf = [M("mg_y_hr%d" % i, c, 0.85, spec=0.1) for i, c in enumerate(("#c9785a", "#6f93a8", "#b98a58"))]
    for i, (x, y, w, h) in enumerate(((-34, 84, 13, 9), (-17, 92, 12, 11), (0, 98, 13, 9), (17, 90, 12, 10), (34, 86, 14, 8), (-52, 92, 14, 11), (52, 94, 14, 11),
                                      (-52, -78, 15, 11), (54, -76, 16, 10), (48, -30, 12, 9), (-48, -34, 13, 9))):
        B.box((x, y, h / 2 - 0.6), (w, 10.0, h + 1.2), wl[i % 3])
        K.loft(R, [[(x + a, yy, h + b) for a, b in ((-w / 2 - 0.9, -0.3), (w / 2 + 0.9, -0.3), (w / 2 + 0.9, 0.3), (0.0, 5.0), (-w / 2 - 0.9, 0.3))][::-1] for yy in (y - 5.8, y + 5.8)], rf[i % 3])
    B.build()
    K.bev(R.build(), 0.12)
    mc = ("#8fb884", "#9cc3a6", "#a9cbc4") if not late else ("#a8a878", "#c0ae90", "#d0b8a4")
    for i, (yb, h0, amp) in enumerate(((-130.0, 13.0, 5.0), (-185.0, 24.0, 8.0), (-245.0, 38.0, 12.0))):
        m = M("mg_y_mt%d" % i, mc[i], 0.98, spec=0.02)
        YG.ridge("mg_y_mb%d" % i, yb, h0, amp, 1.1 + 2.1 * i, m, -280.0, 280.0)
        YG.ridge("mg_y_mf%d" % i, -yb + 25.0, h0, amp, 3.9 + 1.7 * i, m, -280.0, 280.0, back=-1.0)
    C = K.SB("mg_y_clouds")
    cm = YG.cloud_mat("mg_y_cl" + ("s" if late else ""), "#fff0d8" if late else "#ffffff", "#f2b89c" if late else "#cfe2f2")
    for x, y, z, s in ((-150.0, -640.0, 215.0, 40.0), (118.0, -680.0, 290.0, 46.0), (330.0, -560.0, 200.0, 44.0), (-380.0, -520.0, 280.0, 48.0),
                       (130.0, 640.0, 230.0, 44.0), (-160.0, 660.0, 290.0, 46.0)):
        YG.cloud(C, x, y, z, s, cm, rng)
    C.build(shadows=False)
    K.front_fill("#fff2e0", 0.42)
