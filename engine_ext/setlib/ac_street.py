# -*- coding: utf-8 -*-
"""ac_street: 27편 봄꽃이 활짝 핀 동네 길 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 평평한 길 폭 14 (x -7..7), y -50..24 완전히 비움 (실제 바닥은 y 60 까지 이어짐). 달리기 레인 x -4, 0, 4.
- 보도 |x| 7..9.6 (윗면 z 0.24): 화분과 꽃나무. 담장 |x| 10 (높이 2.7). 집들은 |x| 12 바깥, 박공이 ±y 를 봄.
- 꽃나무 가지는 z 5.2 위로만 길 쪽(|x| 4.5 까지) 들어옴. 카메라가 가로수 밑을 지날 때 z 5 이하면 걸리지 않음.
- 길 끝(-y): 돌담 너머 초록 언덕과 산. 반대쪽(+y 62)도 담과 나무로 막힘.
룩: ac_street_day. 꽃가루는 소품 ac_pollen (배우 뒤 y 에 놓기).
"""
import math
import random

import ac_kita as K
import sets as S


def build(rng, lk):
    rng = random.Random(2702)
    P, rb = K.P, K.rbox
    # ---------------- 바닥 한 장: 풀 / 길(큰 포장돌, 가장자리에 분홍 꽃잎이 쌓인 색)
    n = K.Nodes("ac_road", 0.92, 0.1)
    t = 3.5
    a = n.math("ADD", n.math("FLOOR", n.math("DIVIDE", n.x, t)), n.math("FLOOR", n.math("DIVIDE", n.y, t)))
    road = n.mix(n.math("GREATER_THAN", n.math("FLOORED_MODULO", a, 2.0), 0.5), "#e2d2bc", "#d8c8b2")
    for q in (n.x, n.y):
        f = n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FLOORED_MODULO", n.math("DIVIDE", q, t), 1.0), 0.5))
        road = n.mix(n.math("GREATER_THAN", f, 0.5 - 0.07 / t), road, "#c6b49e")
    ax = n.math("ABSOLUTE", n.x)
    wob = n.math("ADD", n.math("SINE", n.math("MULTIPLY", n.y, 0.7)), n.math("SINE", n.math("ADD", n.math("MULTIPLY", n.y, 0.31), n.math("MULTIPLY", n.x, 0.5))))
    petal = K.ramp01(n, n.math("ADD", ax, n.math("MULTIPLY", wob, 0.42)), 5.75, 5.95)
    road = n.mix(petal, road, "#f3c6d2")
    grass = n.blotch("#86c862", "#9ad46e", 0.09)
    out = n.math("MAXIMUM", n.math("GREATER_THAN", ax, 9.0), n.math("GREATER_THAN", n.math("ABSOLUTE", n.math("SUBTRACT", n.y, 2.2)), 60.5))
    S.plane("ac_road", -700, -700, 700, 700, 0.0, n.done(n.mix(out, road, grass)))
    # ---------------- 보도
    walk = P("ac_walk", "#f0e6d6")
    for s in (-1, 1):
        rb("ac_walk", (s * 8.35, 2.2, 0.02), (2.7, 119.5, 0.44), walk, bevel=0.1)
    # ---------------- 담장 (집마다 색이 다름), 문기둥
    wallc = ("#fdf3e0", "#f6d8c4", "#dcebdc", "#fbe7b4", "#dfe6f4")
    capc = ("#ee8f74", "#6fb0a8", "#e8b04a", "#7f9ccc", "#e07f94")
    ys = [-46.0 + 13.5 * i for i in range(8)]
    for s in (-1, 1):
        for i, y in enumerate(ys):
            j = (i * 2 + (0 if s > 0 else 3)) % 5
            wm, cm = P("ac_wall%d" % j, wallc[j]), P("ac_cap%d" % j, capc[j])
            for y0, y1 in ((y - 6.4, y - 1.7), (y + 1.7, y + 6.4)):                              # 가운데는 대문 자리
                rb("ac_wall", (s * 10.1, (y0 + y1) / 2, 1.2), (0.8, y1 - y0, 2.8), wm, bevel=0.08)
                rb("ac_wallc", (s * 10.1, (y0 + y1) / 2, 2.72), (1.25, y1 - y0 + 0.2, 0.42), cm, bevel=0.14)
            for u in (-1.75, 1.75):
                rb("ac_post", (s * 10.1, y + u, 1.7), (1.15, 1.0, 3.7), wm, bevel=0.1)
                rb("ac_postc", (s * 10.1, y + u, 3.62), (1.5, 1.35, 0.44), cm, bevel=0.14)
            rb("ac_gate", (s * 10.25, y, 1.35), (0.34, 2.6, 2.3), P("ac_gatew", "#a8714a", 0.7), bevel=0.08)
    # ---------------- 집
    hw = ("#fff2d2", "#fbd9c8", "#d6ecdf", "#d8e6f8", "#fbe4a8", "#f4dcea")
    hr = ("#e9785c", "#4f9f9a", "#d9913c", "#6c86c2", "#d9647c")
    glass, fr = K.M("ac_glass", "#86bfe0", 0.3, spec=0.5), P("ac_frame", "#fffaf0", 0.7)
    dc = ("#d0744a", "#4c9a8a", "#e0a83c", "#5a7cc0")
    for s in (-1, 1):
        for i, y in enumerate(ys):
            q = i + (0 if s > 0 else 3)
            K.house("ac_h%d%d" % (s, i), s * (18.0 + 0.7 * (q % 2)), y + (0.8 if q % 3 else -0.6), 11.0 + (q % 3) * 0.6, 9.2, 6.4 + 0.8 * (q % 3), 3.9,
                    P("ac_hw%d" % (q % 6), hw[q % 6]), P("ac_hr%d" % (q % 5), hr[q % 5]), fr, glass, -s, dc[q % 4], q % 2 == 0)
    # ---------------- 꽃나무
    kinds = [K.Stamp("ac_blossom%d" % i, K.blossom(c, 11 + i, tag)) for i, (c, tag) in enumerate(((K.PINK, "p"), (K.IVORY, "w"), (K.YEL, "y"), (K.PINK, "p")))]
    order = (0, 1, 3, 2, 0, 3, 1, 0, 2, 3, 1, 0)
    for s in (-1, 1):
        for i in range(9):                                                                     # 대문과 대문 사이마다 한 그루 (집 앞면이 보이게)
            y = -52.0 + 13.5 * i + (1.2 if s < 0 else -0.6)
            kinds[order[(i + (0 if s > 0 else 5)) % 12]].place(s * 8.75, y, 0.2, rng.uniform(0.92, 1.06), rng.uniform(0, 6.28))
        for i in range(9):                                                                     # 집 뒤 마당 나무
            kinds[(i * 3 + (1 if s > 0 else 2)) % 4].place(s * rng.uniform(27.5, 31.0), -50.0 + 13.0 * i, -0.2, rng.uniform(1.1, 1.35), rng.uniform(0, 6.28))
    for i, x in enumerate((-26, -17, -8.5, 0, 8.5, 17, 26)):                                    # 길 양 끝
        kinds[(i * 2 + 1) % 4].place(x, 70.0 + 2.0 * (i % 2), -0.2, 1.15, i)
        if abs(x) > 5:
            kinds[(i + 2) % 4].place(x, -66.0 - 2.0 * (i % 2), -0.2, 1.1, i)
    for k in kinds:
        k.close()
    for y in (62.5, -58.0):                                                                    # 막다른 담
        rb("ac_end", (0.0, y, 1.2), (60.0, 0.9, 2.8), P("ac_wall0", wallc[0]), bevel=0.08)
        rb("ac_endc", (0.0, y, 2.72), (60.4, 1.4, 0.42), P("ac_cap1", capc[1]), bevel=0.14)
    # ---------------- 화분 (보도 위, 나무 사이)
    G = K.SB("ac_pots")
    pots = [P("ac_pot%d" % i, c, 0.7) for i, c in enumerate(("#d9764e", "#6aa9b8", "#f0c860"))]
    fl = [P("ac_pf%d" % i, c) for i, c in enumerate(("#ff8fa8", "#ffd23c", "#fbf4ea", "#b48ce0"))]
    lf = P("ac_leafp", "#62b456")
    for s in (-1, 1):
        for i in range(16):                                                                    # 대문 양옆
            y = ys[i // 2] + (-3.1 if i % 2 else 3.1)
            for k, dy in enumerate((-0.95, 0.85)):
                r, x = (0.68, 0.56)[k], s * (8.75 + 0.1 * k)
                K.loft(G, [K.oval(x, y + dy, 0.18 + z, q * r, q * r, 26) for q, z in ((0.70, 0.0), (0.74, 0.08), (0.96, 1.0 * r / 0.68), (1.1, 1.04 * r / 0.68), (1.1, 1.28 * r / 0.68), (0.85, 1.28 * r / 0.68))], pots[(i + k) % 3])
                z0 = 0.18 + 1.28 * r / 0.68
                K.ball(G, (x, y + dy, z0 + 0.22), r * 1.05, r * 1.05, r * 0.72, lf, 22, 12)
                for j in range(6):                                                             # 큰 꽃송이
                    a = 1.047 * j + i
                    e = 0.62 if j % 2 else 0.35
                    K.ball(G, (x + r * 0.98 * math.cos(a) * math.cos(e), y + dy + r * 0.98 * math.sin(a) * math.cos(e), z0 + 0.24 + r * 0.8 * math.sin(e)), 0.24, 0.24, 0.21, fl[(i + k * 2) % 4], 14, 8)
                K.ball(G, (x, y + dy, z0 + 0.24 + r * 0.74), 0.26, 0.26, 0.22, fl[(i + k * 2) % 4], 14, 8)
    G.build()
    # ---------------- 길 끝 언덕과 산
    H = K.SB("ac_hills")
    hm = [P("ac_hm%d" % i, c, 0.95, 0.05) for i, c in enumerate(("#8ccc6a", "#7cbf66"))]
    leaf = [P("ac_leaf%d" % i, c, 0.92) for i, c in enumerate(("#62b456", "#76c25e", "#54a452"))]
    for x, y, r, h, m in ((6, -150, 62, 24, 0), (-78, -146, 60, 17, 1), (92, -152, 62, 19, 1), (-40, 170, 80, 22, 0), (60, 175, 80, 26, 1)):
        K.ball(H, (x, y, -3.0), r, r * 0.7, h, hm[m], 60, 30)
    for x, y in ((-10, -128), (20, -126), (30, -138), (-26, -134), (-60, -122), (-90, -128), (66, -126), (96, -124), (48, -122), (-42, -120)):
        z = max([-3.0 + h * math.sqrt(max(0.0, 1 - ((x - cx) / r) ** 2 - ((y - cy) / (0.7 * r)) ** 2)) for cx, cy, r, h in ((6, -150, 62, 24), (-78, -146, 60, 17), (92, -152, 62, 19))] + [0.0])
        K.round_tree(H, x, y, z, rng.uniform(1.0, 1.4), leaf, rng)
    H.build()
    for i, (y, h, a, sd, b) in enumerate(((-300, 46, 18, 1.7, 1.0), (-430, 84, 28, 3.1, 1.0), (300, 48, 18, 0.9, -1.0))):
        K.ridge("ac_ridge%d" % i, y, h, a, sd, P("ac_rm%d" % (1 + i % 2), ("#6aaa94", "#7ba4bc")[i % 2], 0.95, 0.03), depth=100.0, back=b)
    G = K.SB("ac_sky")
    cm = K.cloud_mat("ac_cl_m", "#ffffff", "#c2dbf2")
    for x, y, z, s in ((-190, -1000, 420, 60), (170, -1040, 560, 66), (20, -1100, 330, 44), (-240, 1000, 420, 70), (200, 1000, 520, 70)):
        K.cloud(G, x, y, z, s, cm, rng)
    G.build(shadows=False)
    K.front_fill("#fff4e6", 0.32)
    b = S.sun(0.8, 26.0, 180.0, "#fff0dc", 20.0, False)
    b.name, b.data.specular_factor = "ac_back", 0.0
