# -*- coding: utf-8 -*-
"""jj_field: 헌터들의 땅 (38편 engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 앞 무대 [-7..7, -5..16] 비움 (평평한 풀밭, 가운데 흙길).
- 뒤: 구름을 뚫는 커다란 나무 세 그루 (가운데 (3,-190), 왼쪽 (31,-165), 오른쪽 (-29,-215)), 떠 있는 바위 섬 셋 (12,-62,21) (-14,-88,30) (24,-105,40).
- 멀리 통통한 비행선: 화면 오른쪽 위 (-13,-75,17). 천천히 떠다님 (48프레임 반복).
- 갈림길 나무 팻말(글씨 없음)은 화면 왼쪽 뒤 (5.6,-10), 둥근 바위와 꽃은 무대 바깥.
룩: jj_field_day, jj_field_eve
"""
import math

import jj_kitb as J

F, K, W, YG, P, M, ss = J.F, J.K, J.W, J.YG, J.P, J.M, J.K.ss


def path_x(y):
    return 5.5 * math.sin((y + 6.0) * 0.07) * ss((-6.0 - y) / 14.0)


def height(x, y):
    r = math.hypot(x * 0.95, y - 5.0)
    hill = ss((r - 19.0) / 40.0) * (3.4 + 1.6 * math.sin(x * 0.075 + 1.0) + 1.3 * math.sin(y * 0.08 + x * 0.03))
    side = 4.0 * ss((abs(x) - 22.0) / 40.0)
    return hill * (1.0 if y < 5 else 0.7) + side - 4.0 * ss((-75.0 - y) / 60.0)


def ground():
    def mk(nm):
        n = K.Nodes(nm, 0.94, 0.06)
        mm = n.math
        r = lambda v, a, b: F.D.ramp01(n, v, a, b)                                          # noqa: E731
        col = n.mix(0.45, n.blotch("#8fcc5a", "#74b84c", 0.045), n.blotch("#a2d566", "#7cc052", 0.016))
        px = mm("MULTIPLY", mm("SINE", mm("MULTIPLY", mm("ADD", n.y, 6.0), 0.07)), mm("MULTIPLY", r(n.y, -6.0, -20.0), 5.5))
        px = mm("ADD", px, mm("MULTIPLY", mm("SINE", mm("MULTIPLY", n.y, 0.19)), 0.35))
        d = mm("ABSOLUTE", mm("SUBTRACT", n.x, px))
        return n.done(n.mix(mm("MULTIPLY", r(d, 2.7, 2.1), 0.85), col, "#dcc48e"))
    return K.cached("jj_b_gnd", mk)


def signpost(x, y):
    """갈림길 팻말: 굵은 말뚝 + 화살 모양 널 둘 (글씨 없음)."""
    B = K.SB("jj_b_sign")
    wd, pl, pl2 = P("#8a5f3e", 0.8, 0.12), P("#d9a867", 0.75, 0.14), P("#c98f58", 0.75, 0.14)
    z = height(x, y)
    K.cyl(B, (0, 0, z - 0.4), (0, 0, 1), 0.24, 5.0, wd, sides=22)
    K.ball(B, (0, 0, z + 4.62), 0.34, 0.34, 0.26, P("#e8745c", 0.6, 0.2), 24, 14)
    for zc, sg, m in ((3.75, 1, pl), (2.75, -1, pl2)):
        pts = [(sg * a, z + zc + b) for a, b in ((-0.9, -0.36), (1.15, -0.36), (1.65, 0.0), (1.15, 0.36), (-0.9, 0.36))]
        J.slab(B, pts, 0.16, 0.42, m)
        K.cyl(B, (0, 0.4, z + zc), (0, 1, 0), 0.12, 0.12, wd, sides=16)
    J.A.done(B, 40, (x, y, 0.0), -14.0)


def build(rng, lk):
    eve = lk.get("jj") == "eve"
    K.grid_mesh("jj_b_g", K.steps((-330, -48, 9), (-48, 48, 1.6), (48, 330, 9)), K.steps((-330, -64, 9), (-64, 48, 1.6), (48, 330, 9)), height, ground())
    signpost(5.6, -10.0)
    # ---------------- 커다란 나무 세 그루
    bark = [K.cached("jj_b_bark%d" % i, lambda nm, c=c: K.C.noise(nm, c[0], c[1], scale=0.11, rough=0.95)) for i, c in enumerate((("#9a7a62", "#87684f"), ("#a08468", "#8c7056"), ("#93786a", "#7f6658")))]
    lf = [[F.leaf_mat("jj_b_lf%d%d" % (i, k), *c) for k, c in enumerate(cc)] for i, cc in enumerate((
        (("#3f8f4c", "#8fd060"), ("#4a9c50", "#9cd868"), ("#378448", "#82c65a")), (("#3a9470", "#86d8a0"), ("#46a078", "#92e0a8"), ("#328a68", "#7ccc96")), (("#7f9c3c", "#d4dc68"), ("#8ca844", "#dee272"), ("#759238", "#c8d25e"))))]
    top, low = ("#fff0dc", "#e8a9a0") if eve else ("#ffffff", "#c9dff2")
    cm = YG.cloud_mat("jj_b_cl" + ("e" if eve else "d"), top, low)
    J.giant_tree("jj_b_t0", 3.0, -190.0, 62.0, 5.6, bark[0], lf[0], rng, 1.5, cm)
    J.giant_tree("jj_b_t1", 33.0, -165.0, 41.0, 4.0, bark[1], lf[1], rng, -1.5, cm)
    J.giant_tree("jj_b_t2", -31.0, -215.0, 47.0, 4.8, bark[2], lf[2], rng, 1.2, cm)
    # ---------------- 떠 있는 바위 섬
    rock = K.cached("jj_b_rock", lambda nm: K.C.noise(nm, "#b09a8c", "#94807a", scale=0.35, rough=0.95))
    gr = F.leaf_mat("jj_b_ig", "#5fa848", "#a4dc68")
    wd = P("#8a6450", 0.9, 0.06)
    tl = [F.leaf_mat("jj_b_gn%d" % i, *c) for i, c in enumerate((("#4f9a4c", "#a0d86a"), ("#5ca652", "#b0e078")))]
    pk = [F.leaf_mat("jj_b_pk%d" % i, *c) for i, c in enumerate((("#e8926a", "#ffd08a"), ("#ee9e74", "#ffdc9a")))]
    J.sky_isle("jj_b_is0", 11.0, -62.0, 19.0, 4.6, rng, rock, gr, ((-0.8, 0.0, 0.62), (2.0, 0.6, 0.42)), wd, tl, 0.3)
    J.sky_isle("jj_b_is1", -13.0, -92.0, 34.0, 4.4, rng, rock, gr, ((0.4, 0.0, 0.6),), wd, pk, 2.2)
    J.sky_isle("jj_b_is2", 19.0, -120.0, 41.0, 5.0, rng, rock, gr, ((0.6, 0.0, 0.7), (-2.4, 0.4, 0.5)), wd, tl, 4.1)
    # ---------------- 비행선
    J.airship("jj_b_ship", -12.5, -84.0, 20.0, 0.82, 200.0, ph=1.0, dz=0.35, dx=0.5)
    # ---------------- 가까운 나무, 바위, 꽃, 풀
    for i, (x, y, s, c) in enumerate(((-11.5, -12.0, 1.05, tl), (14.5, -17.0, 1.15, tl), (-17.0, -26.0, 1.2, pk), (21.0, -34.0, 1.3, tl), (-25.0, -46.0, 1.4, tl), (31.0, -8.0, 1.3, pk), (-23.0, 6.0, 1.2, tl), (17.0, 14.0, 1.1, tl),
                                      (-15.5, 26.0, 1.15, pk), (12.0, 40.0, 1.25, tl), (-4.0, 52.0, 1.3, tl), (27.0, 44.0, 1.4, pk), (-29.0, 48.0, 1.4, tl))):
        F.round_tree("jj_b_tr%d" % i, x, y, height(x, y), s, wd, c, rng)
    B = K.SB("jj_b_bld")
    bm, bm2 = P("#a8a29e", 0.95, 0.06), P("#bab2aa", 0.95, 0.06)
    for i, (x, y, s) in enumerate(((-8.8, -7.5, 1.25), (-10.3, -6.4, 0.75), (9.9, -7.6, 0.8), (-9.6, 9.0, 0.95), (10.2, 6.5, 1.0), (11.3, 7.6, 0.6), (-7.2, -21.0, 1.3), (13.0, -28.0, 1.6), (9.5, 24.0, 1.2), (-9.0, 28.0, 1.0))):
        J.boulder(B, x, y, height(x, y), s, (bm, bm2)[i % 2], rng)
    J.A.done(B, 70)
    st, ht = P("#5fa544", 0.8, 0.1), P("#ee9a2c", 0.7, 0.12)
    ps = [P(c, 0.7, 0.12) for c in ("#fff6e6", "#ffd23c", "#ff9a86")]
    B, G = K.SB("jj_b_fl"), K.SB("jj_b_tuft")
    gm = [P(c, 0.85, 0.08) for c in ("#6fb648", "#84c656")]
    n = 0
    while n < 84:
        x, y = rng.uniform(-18, 18), rng.uniform(-24, 26)
        if (abs(x) < 7.6 and y > -5.8) or abs(x - path_x(y)) < 3.6:
            continue
        n += 1
        if n % 3 == 0:
            q = J.SB("jj_tmp")
            YG.tuft(q, 0.0, 0.0, rng.uniform(0.8, 1.15), rng, gm[n % 2], 6)
            z = height(x, y)
            for m, (vs, fs) in q.parts.items():
                V, Fs = G.parts.setdefault(m, ([], []))
                o = len(V)
                V += [(a + x, b + y, c + z) for a, b, c in vs]
                Fs += [tuple(o + k for k in f) for f in fs]
        else:
            F.flower(B, x, y, height(x, y), rng.uniform(0.7, 1.0), st, ps[n % 5 % 3], ht, rng)
    B.build()
    G.build()
    # ---------------- 먼 산줄기와 구름
    mc = ("#b8b48c", "#c8b09c", "#d4b0a8") if eve else ("#93cf90", "#a2d4b4", "#b0dccc")
    for i, (yb, h0, amp) in enumerate(((-250.0, 9.0, 4.0), (-330.0, 18.0, 7.0), (-420.0, 31.0, 11.0))):
        m = M("jj_b_mt%d%s" % (i, "e" if eve else ""), mc[i], 0.98, spec=0.02)
        YG.ridge("jj_b_rb%d" % i, yb, h0, amp, 1.4 + 2.1 * i, m, -420.0, 420.0)
        YG.ridge("jj_b_rf%d" % i, -yb - 40.0, h0 * 1.2, amp, 3.9 + 1.7 * i, m, -420.0, 420.0, back=-1.0)
    C = K.SB("jj_b_clouds")
    for x, y, z, s in ((-150.0, -640.0, 150.0, 34.0), (95.0, -680.0, 205.0, 40.0), (-60.0, -700.0, 235.0, 30.0), (340.0, -560.0, 220.0, 44.0), (-380.0, -520.0, 230.0, 48.0), (130.0, 640.0, 190.0, 42.0), (-120.0, 660.0, 230.0, 44.0)):
        YG.cloud(C, x, y, z, s, cm, rng)
    C.build(shadows=False)
    K.front_fill("#ffe6cc" if eve else "#fff2e0", 0.5 if eve else 0.45)
