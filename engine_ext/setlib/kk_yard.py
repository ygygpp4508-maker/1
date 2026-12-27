# -*- coding: utf-8 -*-
"""kk_yard: 산속 초가 도장 마당 (38편 세트A, 전부 직접 모델링. 글자는 현판의 "천하제일 도장").

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 앞 무대 [-7..7, -5..16] 비움 (평평한 황토 마당).
- 초가: 앞벽 y -12, 툇마루 y -12..-9.6 윗면 z 1.2 (x ±7.4), 창호문 가운데 (0,-12), 댓돌 (0,-8.7) 윗면 z 0.55, 현판 (0,-9.35, 7.75).
- 장독대: 화면 왼쪽 뒤 (6..9.5, -8). 돌우물: 화면 오른쪽 뒤 (-7.4,-7.4).
- 낮은 돌담 x ±13, y -20..24, 싸리문은 앞쪽 (0, 24) (반대로 볼 때 보임).
룩 kk = day eve night gold morn
"""
import math

import bpy

import kk_kita as A

K, F, YG, P, W, SB = A.K, A.F, A.YG, A.P, A.W, A.SB
ss = K.ss


def height(x, y):
    d = max(abs(x) - 14.5, y - 27.0, -21.0 - y, 0.0)
    path = ss((13.0 - abs(x)) / 10.0) if y > 20 else 0.0
    return ss(d / 26.0) * (5.0 + 1.4 * math.sin(x * 0.09 + 1.0) + 1.2 * math.sin(y * 0.1 + x * 0.04)) * (1 - 0.88 * path) - 6.0 * ss((-60.0 - y) / 50.0) - 4.0 * ss((y - 60.0) / 50.0)


def ground():
    def mk(nm):
        n = K.Nodes(nm, 0.95, 0.05)
        mm = n.math
        r = lambda v, a, b: A.PK.D.ramp01(n, v, a, b)                                          # noqa: E731
        gr = n.mix(0.45, n.blotch("#98cc60", "#80bc50", 0.05), n.blotch("#a8d66c", "#84c258", 0.018))
        dirt = n.mix(0.5, n.blotch("#d6a566", "#c8935a", 0.09), n.blotch("#dcae70", "#cc9a5e", 0.03))
        wob = mm("MULTIPLY", mm("SINE", mm("MULTIPLY", n.x, 0.6)), mm("SINE", mm("MULTIPLY", n.y, 0.47)))
        ax = mm("ADD", mm("ABSOLUTE", n.x), mm("MULTIPLY", wob, 0.45))
        ins = mm("MULTIPLY", r(ax, 11.7, 11.2), mm("MULTIPLY", r(n.y, -14.5, -14.0), r(mm("ADD", n.y, mm("MULTIPLY", wob, 0.4)), 23.0, 22.5)))
        road = mm("MULTIPLY", r(ax, 3.2, 2.7), mm("MULTIPLY", r(n.y, 21.0, 21.5), r(n.y, 46.0, 36.0)))
        return n.done(n.mix(mm("MAXIMUM", ins, road), gr, dirt))
    return K.cached("kk_gnd", mk)


def house(k):
    night = k == "night"
    mud, wd, wd2 = A.blot("kk_mud", "#dfb06c", "#cf9c58", 0.22), P(A.WOOD, 0.8, 0.14), P(A.WOOD2, 0.8, 0.14)
    pm = A.glow("#ffd078", 1.25) if night else (A.glow("#ffe2a8", 0.95) if k in ("eve", "gold") else P(A.PAPER, 0.9))
    B, G = SB("kk_house"), SB("kk_paper")
    W.plate(B, (0, -16.0, 0.0), 15.4, 8.6, 1.0, P("#a89c8c", 0.93, 0.07), 0.3, 0.12)                    # 돌 기단
    W.plate(B, (0, -16.1, 0.9), 14.4, 8.2, 8.4, mud, 0.12, 0.05)                                         # 벽 몸통 (앞면 y -12)
    f0 = -12.0
    for x in (-7.1, -3.45, 3.45, 7.1):                                                                 # 벽 기둥
        W.plate(B, (x, f0 - 0.1, 5.1), 0.5, 8.2, 0.3, wd, 0.08, 0.05, "y+")
    for z in (1.55, 8.75):
        W.plate(B, (0, f0 - 0.1, z), 14.7, 0.5, 0.36, wd2, 0.08, 0.05, "y+")
    A.changho(B, G, 0.0, f0, 1.72, 4.3, 5.0, "y+", pm, 2, 4, 2)
    for s in (-1, 1):
        A.changho(B, G, s * 5.3, f0, 3.6, 2.0, 2.3, "y+", pm, 2, 2, 1)
    pl = K.planks("kk_plank", ("#b98350", "#c48e5a", "#ad7848"), 0.9, 0.6, axis="y", seam="#8a5c38")          # 툇마루
    W.plate(B, (0, -10.75, 0.92), 14.8, 2.5, 0.28, pl, 0.08, 0.05)
    W.plate(B, (0, -9.62, 0.8), 15.0, 0.4, 0.2, wd2, 0.08, 0.05, "y+")
    for x in (-7.1, -3.7, 3.7, 7.1):                                                                   # 앞 기둥과 주춧돌
        W.lathe(B, x, -9.75, W.curve([(0.62, -0.1), (0.62, 0.2), (0.5, 0.36), (0.05, 0.36)], 2), P("#b3aba0", 0.93, 0.07), 26)
        W.cyl(B, (x, -9.75, 0.3), (0, 0, 1), 0.27, 8.6, wd, sides=24)
    W.cyl(B, (-7.9, -9.75, 8.72), (1, 0, 0), 0.26, 15.8, wd2, sides=22)
    for i in range(9):                                                                                 # 처마 밑 서까래 끝
        x = -7.6 + 1.9 * i
        W.capsule(B, (x, -12.0, 9.62), (x, -9.35, 9.12), 0.2, wd, 14)
    W.plate(B, (0, -8.75, 0.0), 3.4, 1.3, 0.55, P("#b9b1a4", 0.93, 0.07), 0.35, 0.12)                    # 댓돌
    A.thatch(B, 0.0, -15.9, 9.0, 9.6, 7.1, 4.6, A.straw_mat(), P(A.ROPE, 0.95), 5)
    # 벽에 건 것: 마늘과 옥수수 다발 (통통하게)
    for x, c, c2 in ((-3.45, "#f4e8d4", "#d8c8a8"), (3.45, "#f2bd42", "#e8d8a0")):
        W.capsule(B, (x, -11.45, 7.6), (x, -11.45, 5.3), 0.09, P(A.ROPE, 0.95), 10)
        for i in range(6):
            q = 0.26 * (1 if i % 2 else -1)
            if x < 0:
                W.ball(B, (x + q, -11.4, 7.1 - 0.34 * i), 0.27, 0.25, 0.25, P(c, 0.8), 18, 11)
            else:
                W.ball(B, (x + q, -11.4, 7.1 - 0.34 * i), 0.17, 0.17, 0.4, P(c, 0.8), 16, 11)
    W.done(B, 45)
    G.build(shadows=False)
    B, G = SB("kk_lan"), SB("kk_lang")
    for i, s in enumerate((-1, 1)):
        A.lantern(B, G, s * 5.4, -9.4, 8.55, 0.95, night or k == "eve", i)
    for s in (-1, 1):
        W.capsule(B, (s * 2.5, -9.5, 8.75), (s * 2.5, -9.42, 8.35), 0.09, P(A.ROPE, 0.95), 12)
    W.done(B, 45)
    G.build(shadows=False)
    A.signboard(0.0, -9.35, 7.72)


def build(rng, lk):
    k = lk.get("kk", "day")
    night, warm = k == "night", k in ("eve", "gold")
    K.grid_mesh("kk_g", K.steps((-300, -48, 9), (-48, 48, 1.6), (48, 300, 9)), K.steps((-300, -64, 9), (-64, 64, 1.6), (64, 300, 9)), height, ground())
    house(k)
    # ---------------- 장독대, 우물, 돌담, 싸리문
    B = SB("kk_jars")
    W.plate(B, (7.9, -7.9, 0.0), 4.4, 3.0, 0.3, P("#b3aba0", 0.93, 0.07), 0.6, 0.1)
    br = [(P(a, 0.45, 0.35), P(b, 0.45, 0.35)) for a, b in (("#8a4c34", "#74402e"), ("#7a4636", "#66392c"), ("#9a5a3c", "#804a34"))]
    for i, (x, y, s) in enumerate(((6.7, -8.4, 1.12), (8.75, -8.5, 1.3), (7.65, -7.2, 0.72), (9.35, -7.0, 0.85), (6.3, -7.05, 0.55))):
        A.jar(B, x, y, 0.28, s, *br[i % 3])
    W.done(B, 50)
    B = SB("kk_well")
    A.well(B, -7.5, -7.4, rng)
    W.done(B, 50)
    B = SB("kk_wall")
    for p0, p1 in (((13.0, -20.0), (13.0, 24.0)), ((-13.0, 24.0), (-13.0, -20.0)), ((13.0, 24.0), (4.1, 24.0)), ((-4.1, 24.0), (-13.0, 24.0)), ((-13.0, -20.0), (13.0, -20.0))):
        A.stone_wall(B, p0, p1, rng)
    A.gate(B, 0.0, 24.0)
    W.done(B, 50)
    # ---------------- 마당 가장자리: 장작더미, 돌, 꽃, 풀
    B = SB("kk_edge")
    wm = [(P(a, 0.85), P(b, 0.85)) for a, b in (("#9a6a44", "#e6c48c"), ("#865a3a", "#dcb67c"))]
    for r in range(3):
        for i in range(5 - r):
            y = 4.6 + 0.92 * (i + r / 2)
            m, m2 = wm[(i + r) % 2]
            W.cyl(B, (-11.6, y, 0.45 + 0.78 * r), (1, 0, 0), 0.44, 2.3, m, sides=20)
            W.cyl(B, (-9.32, y, 0.45 + 0.78 * r), (1, 0, 0), 0.34, 0.09, m2, sides=20)
    rk = [P(c, 0.94, 0.06) for c in ("#a8a29e", "#bab2aa")]
    for i, (x, y, s) in enumerate(((10.9, -4.0, 0.9), (11.3, 1.2, 0.7), (-11.0, -2.6, 0.95), (10.8, 9.5, 1.0), (-11.2, 13.0, 0.9), (10.9, 18.6, 1.1), (-10.6, 19.6, 1.0))):
        A.boulder(B, x, y, 0.0, s, rk[i % 2], rng)
    W.done(B, 70)
    st, ht = P("#5fa544", 0.8, 0.1), P("#ee9a2c", 0.7, 0.12)
    ps = [P(c, 0.7, 0.12) for c in ("#fff6e6", "#ffd23c", "#ff9a86")]
    B, G = SB("kk_fl"), SB("kk_tuft")
    gm = [P(c, 0.85, 0.08) for c in ("#6fb648", "#84c656")]
    for n in range(46):
        s = 1 if n % 2 else -1
        x, y = s * rng.uniform(10.9, 11.9), -13.0 + 36.0 * (n + rng.uniform(0, 0.6)) / 46
        if s < 0 and 3.0 < y < 9.6:
            continue
        if n % 4 < 2:
            q = SB("kk_tmp")
            YG.tuft(q, 0.0, 0.0, rng.uniform(0.7, 1.0), rng, gm[n % 3 % 2], 6)
            for m, (vs, fs) in q.parts.items():
                V, Fs = G.parts.setdefault(m, ([], []))
                o = len(V)
                V += [(a + x, b + y, c) for a, b, c in vs]
                Fs += [tuple(o + j for j in f) for f in fs]
        else:
            F.flower(B, x, y, 0.0, rng.uniform(0.7, 0.95), st, ps[n % 3], ht, rng)
    B.build()
    G.build()
    # ---------------- 나무
    wd = P("#8a6450", 0.9, 0.06)
    gn = [F.leaf_mat("kk_gn%d" % i, *c) for i, c in enumerate((("#5a9c48", "#aadc6a"), ("#66a84e", "#b8e478")))]
    pn = [F.leaf_mat("kk_pn%d" % i, *c) for i, c in enumerate((("#3f8456", "#80c878"), ("#4a9060", "#8cd084")))]
    pk = [F.leaf_mat("kk_pk%d" % i, *c) for i, c in enumerate((("#e88a6a", "#ffcf90"), ("#ee9874", "#ffdc9e")))]
    for i, (x, y, s, c) in enumerate(((-12.0, -23.5, 2.1, gn), (12.8, -25.0, 2.3, pn), (18.0, -13.0, 1.5, gn), (-18.0, -12.0, 1.5, pk), (-19.0, 4.0, 1.4, pn), (19.0, 5.0, 1.4, pk), (-17.5, 18.0, 1.4, gn), (18.0, 20.0, 1.5, pn),
                                      (-10.0, 33.0, 1.5, pk), (11.0, 35.0, 1.6, gn), (24.0, -28.0, 1.8, gn), (-25.0, -30.0, 1.9, pn), (-20.0, 44.0, 1.7, pn), (22.0, 46.0, 1.7, gn))):
        F.round_tree("kk_tr%d" % i, x, y, height(x, y), s, wd, c, rng)
        if y > 0:                                                                                  # 낮은 해에 나무 그림자가 빈 무대에 얼룩지지 않게
            for o in bpy.data.objects:
                if o.name.startswith("kk_tr%d" % i):
                    o.visible_shadow = False
    # ---------------- 겹겹의 산과 구름
    mc = {"day": ("#8fcb74", "#86c39a", "#93c6c4"), "morn": ("#a0d07e", "#9ccba4", "#aed0cc"), "eve": ("#a8745e", "#a86270", "#b0647c"), "gold": ("#b8b46a", "#c8ac74", "#d8b088"),
          "night": ("#3c4a7c", "#40437f", "#4a4690")}[k]
    ly = ((-150.0, 9.0, ((-62, 34, 34), (48, 40, 38), (-160, 44, 50), (150, 38, 50), (0, 20, 30))), (-255.0, 26.0, ((-20, 84, 40), (74, 74, 36), (-108, 92, 44), (170, 96, 50), (-220, 80, 60))),
          (-380.0, 44.0, ((44, 150, 52), (-72, 138, 46), (-180, 160, 60), (170, 142, 56), (290, 150, 60))))
    for i, (y, base, tp) in enumerate(ly):
        m = K.M("kk_mt%d%s" % (i, k), mc[i], 0.98, spec=0.02)
        A.peaks("kk_rb%d" % i, y, tp, base, m)
        A.peaks("kk_rf%d" % i, -y + 10.0, [(-x * 0.9 + 20, h * 0.8, w) for x, h, w in tp], base * 0.8, m, back=-1.0)
    top, low = {"day": ("#ffffff", "#c9dff2"), "morn": ("#fffaf0", "#e8d8d4"), "eve": ("#ffd0a4", "#d87074"), "gold": ("#fff4d4", "#f4b890"), "night": ("#6a62b4", "#403c84")}[k]
    cm = YG.cloud_mat("kk_cl" + k, top, low)
    C = SB("kk_clouds")
    for x, y, z, s in ((-150.0, -640.0, 268.0, 34.0), (120.0, -680.0, 330.0, 40.0), (-40.0, -700.0, 385.0, 30.0), (340.0, -560.0, 300.0, 44.0), (-380.0, -520.0, 300.0, 48.0), (130.0, 640.0, 230.0, 42.0), (-120.0, 660.0, 280.0, 44.0)):
        if night and x == -150.0:
            continue
        YG.cloud(C, x, y, z, s, cm, rng)
    for x, z, s in ((-52.0, 40.0, 10.0), (60.0, 52.0, 12.0)):                                              # 산허리에 걸린 구름
        YG.cloud(C, x, -205.0, z, s, cm, rng)
    C.build(shadows=False)
    # ---------------- 빛
    if night:
        A.heaven(rng)
        for s in (-1, 1):
            K.light((s * 5.4, -8.6, 7.0), "#ffb85c", 260.0, 0.9).data.use_shadow = False
        K.light((0.0, -8.0, 4.4), "#ffbe68", 260.0, 1.2).data.use_shadow = False
        K.front_fill("#ffdcbc", 1.15, 12.0)
    else:
        K.front_fill({"day": "#fff2e0", "morn": "#fff0dc", "eve": "#ffd0b0", "gold": "#ffe2b8"}[k], 0.55 if not warm else 0.8, 14.0)
    if k == "eve":                                                                                 # 인물·소품에만 닿는 맑은 빛: 얼굴이 붉게 물들지 않게 (하늘·집·땅은 노을 그대로)
        fls = [K.front_fill("#c4e2ff", 0.85, 14.0), A.S.sun(0.4, 14.0, 180.0, "#d8ecff", 20.0, False)]
        col = bpy.data.collections.new("kk_eve_set")
        for o in bpy.data.objects:
            if o.type in ("MESH", "FONT", "CURVE"):
                col.objects.link(o)
        for fl in fls:
            fl.data.specular_factor = 0.0
            fl.light_linking.receiver_collection = col
        for c in col.collection_objects:
            c.light_linking.link_state = "EXCLUDE"
    A.S.sun(0.5 if not night else 0.7, 14.0, 180.0, {"day": "#e8f0f8", "morn": "#f8f0e4", "eve": "#f0b8a8", "gold": "#ffdcb0", "night": "#d8b8d0"}[k], 20.0, False).data.specular_factor = 0.0
