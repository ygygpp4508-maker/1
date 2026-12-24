# -*- coding: utf-8 -*-
"""sv_truck: 33편 아이스크림 냉동 트럭 짐칸 안 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 짐칸 [-6.4..6.4, -4..27], 천장 10.2. 뒤(-y)는 막힌 벽, 앞(y 27)은 닫힌 두 짝 문. 벽은 카메라가 밖이면 숨음.
- 앞 무대 [-4..4, -1..12] 비어 있음. 바닥 가운데 (0, 1) 둥근 깔개는 바닥 색이라 걸리지 않음 (그 위에 앉으면 됨).
- 양옆 선반 (|x| > 4.6) 세 단에 아이스크림 통과 콘 상자, 뒤 벽 위쪽에 냉풍기 (날개가 48프레임에 한 바퀴), 하얀 서리와 굵은 고드름.
룩: sv_truck_in.
"""
import math
import random

import sv_kitc as K
import sets as S

G, M = K.K, K.M
X, YB, YF, CEIL = 6.4, -4.0, 27.0, 10.2


def build(rng, lk):
    rng = random.Random(3302)
    wall, rib = M("sv_t_wall", "#c2dff0", 0.8, spec=0.1), M("sv_t_rib", "#a8cde6", 0.75, spec=0.12)
    steel, blue = M("sv_t_shelf", "#8fb6d8", 0.65, spec=0.2), M("sv_t_blue", "#6a9ccc", 0.7, spec=0.15)
    ice = M("sv_t_frost", "#f2faff", 0.95, spec=0.04)
    ic = M("sv_t_ice", "#c4e8fa", 0.45, spec=0.3)
    F = G.Batch("sv_t_floor")
    F.box((0.0, (YB + YF) / 2, -0.5), (2 * X + 2.0, YF - YB + 2.0, 1.0),
          G.rug_floor("sv_t_floor", ("#9cc4de", "#94bdd9", "#a4cae2"), 1.6, (0.0, 1.0), ((3.7, "#f6d5df"), (3.25, "#fbeae6"), (2.2, "#f6d5df")), rough=0.85))
    F.build()
    # ---------------- 천장
    with G.cut((0.0, 0.0, CEIL - 0.1), (0.0, 0.0, -1.0)):
        B = G.Batch("sv_t_ceil")
        B.box((0.0, (YB + YF) / 2, CEIL + 0.4), (2 * X + 2.0, YF - YB + 2.0, 0.8), wall)
        B.build()
        B = G.Batch("sv_t_ceil2")
        for y in (0.6, 5.4, 10.2, 15.0, 19.8, 24.6):
            B.box((0.0, y, CEIL - 0.08), (2 * X - 0.3, 0.7, 0.44), rib)
        G.bev(B.build(), 0.08)
        L = K.SB("sv_t_lamp")
        for y in (7.8, 17.4, 22.2):
            K.loft(L, [K.oval(0.0, y, CEIL - h, r, r, 36) for r, h in ((0.8, -0.05), (0.95, 0.1), (0.95, 0.3), (0.8, 0.4))], blue)
            K.ball(L, (0.0, y, CEIL - 0.38), 0.72, 0.72, 0.36, K.glow("#eaf8ff", 1.7), 30, 17)
        L.build(shadows=False)
    # ---------------- 뒤 벽: 굵은 골판, 냉풍기, 낮은 상자들
    with G.cut((0.0, YB + 0.3, 0.0), (0.0, 1.0, 0.0)):
        B = G.Batch("sv_t_back")
        B.box((0.0, YB - 0.4, CEIL / 2), (2 * X + 1.0, 0.8, CEIL), wall)
        B.build()
        B = G.Batch("sv_t_back2")
        for x in (-5.4, -3.24, -1.08, 1.08, 3.24, 5.4):
            B.box((x, YB + 0.04, CEIL / 2), (1.1, 0.3, CEIL - 0.1), rib)
        B.box((0.0, YB + 0.1, 0.45), (2 * X, 0.36, 1.0), blue)
        G.bev(B.build(), 0.08)
        K.rbox("sv_t_cool", (0.0, YB + 0.85, 8.35), (6.4, 1.5, 2.5), M("sv_t_cool", "#e4f2fa", 0.7, spec=0.15), bevel=0.22, seg=5)
        C = K.SB("sv_t_cool2")
        for s in (-1, 1):
            c = (s * 1.55, YB + 1.62, 8.35)
            K.cyl(C, (c[0], c[1] - 0.2, c[2]), (0, 1, 0), 1.04, 0.32, blue, sides=44)
            K.cyl(C, (c[0], c[1] + 0.0, c[2]), (0, 1, 0), 0.86, 0.2, M("sv_t_fan0", "#4c7cb0", 0.8), sides=44)
        C.build()
        for s in (-1, 1):
            A = K.SB("sv_t_fan")
            fm = M("sv_t_fan", "#d4ecfa", 0.7, spec=0.12)
            for k in range(4):
                a = math.pi / 2 * k
                K.ball(A, (0.42 * math.cos(a), 0.0, 0.42 * math.sin(a)), 0.36 if k % 2 == 0 else 0.2, 0.09, 0.2 if k % 2 == 0 else 0.36, fm, 24, 13)
            K.ball(A, (0, 0.05, 0), 0.22, 0.16, 0.22, blue, 22, 13)
            for o in A.build():
                o.location = (s * 1.55, YB + 1.93, 8.35)
                K.drive(o, "rotation_euler", "%.1f*frame*2*pi/48" % s, 1)
        P = K.SB("sv_t_stack")                                                              # 뒤 벽 앞 양옆에 쌓인 상자와 통 (가운데는 비움)
        for s in (-1, 1):
            K.rbox("sv_t_bx", (s * 3.3, YB + 1.05, 0.8), (2.2, 1.5, 1.6), M("sv_t_bx%d" % (s > 0), ("#f7c0cc", "#a8dcd0")[s > 0], 0.8, spec=0.1), bevel=0.12)
            K.rbox("sv_t_bxl", (s * 3.3, YB + 1.05, 1.68), (2.36, 1.66, 0.3), M("sv_t_bxl", "#fff0d8", 0.8, spec=0.1), bevel=0.1)
            K.tub(P, s * 3.3 - 0.52, YB + 1.05, 1.83, 0.72, 1 + s, 0)
            K.tub(P, s * 3.3 + 0.52, YB + 1.05, 1.83, 0.72, 4 + s, 0)
        # 가운데 벽 장식: 커다란 아이스크림콘 모형
        w = M("sv_waffle", "#e8aa5c", 0.85, spec=0.08)
        K.loft(P, [[(r * math.cos(2 * math.pi * q / 32), YB + 0.42 + 0.34 * r * math.sin(2 * math.pi * q / 32), z) for q in range(32)] for r, z in ((0.06, 3.0), (0.2, 3.1), (0.82, 4.9), (0.86, 5.05), (0.6, 5.1))], w)
        for (x, z, r, c) in ((-0.42, 5.35, 0.66, "#f48fb0"), (0.42, 5.35, 0.66, "#7fd0c0"), (0.0, 6.1, 0.64, "#fff0c8")):
            K.ball(P, (x, YB + 0.5, z), r, r * 0.55, r, M("sv_t_sc" + c[1:], c, 0.85, spec=0.08), 30, 17)
        K.ball(P, (0.0, YB + 0.56, 6.82), 0.2, 0.18, 0.2, M("sv_t_cherry", "#e8566a", 0.5, spec=0.3), 20, 12)
        P.build()
        Q = K.SB("sv_t_fr_b")
        K.frost(Q, (-X + 0.2, YB + 0.25, CEIL - 0.05), (-3.4, YB + 0.25, CEIL - 0.05), 0.5, rng, ice)
        K.frost(Q, (3.4, YB + 0.25, CEIL - 0.05), (X - 0.2, YB + 0.25, CEIL - 0.05), 0.5, rng, ice)
        K.frost(Q, (-3.0, YB + 0.95, 9.62), (3.0, YB + 0.95, 9.62), 0.42, rng, ice)
        K.frost(Q, (-X + 0.3, YB + 0.4, 0.05), (X - 0.3, YB + 0.4, 0.05), 0.34, rng, ice)
        for x, l in ((-2.7, 0.9), (-2.1, 0.55), (2.2, 0.62), (2.75, 1.0)):
            K.icicle(Q, x, YB + 1.1, 7.12, l, 0.17, ic)
        Q.build()
    # ---------------- 양옆: 벽, 선반 세 단, 통과 상자, 서리
    for s in (-1, 1):
        with G.cut((s * (X - 0.2), 0.0, 0.0), (-s, 0.0, 0.0)):
            B = G.Batch("sv_t_side")
            B.box((s * (X + 0.4), (YB + YF) / 2, CEIL / 2), (0.8, YF - YB + 1.6, CEIL), wall)
            B.build()
            for z in (0.7, 3.7, 6.7):
                K.rbox("sv_t_sh", (s * 5.5, (YB + YF) / 2 + 0.4, z), (1.7, YF - YB - 1.0, 0.26), steel, bevel=0.07)
                K.rbox("sv_t_rail", (s * 4.62, (YB + YF) / 2 + 0.4, z + 0.32), (0.16, YF - YB - 1.1, 0.22), blue, bevel=0.06)
            for y in (-3.35, 2.75, 8.85, 14.95, 21.05, 26.3):
                K.rbox("sv_t_post", (s * 4.72, y, 4.55), (0.3, 0.34, 9.1), blue, bevel=0.08)
            T, Q = K.SB("sv_t_goods"), K.SB("sv_t_fr_s")
            for i, z in enumerate((0.83, 3.83, 6.83)):
                k = i * 2 + (3 if s > 0 else 0)
                for b in range(5):                                                          # 기둥 사이 한 칸 (폭 6.1) 에 통 넷 또는 상자 셋
                    y0 = -3.35 + 6.1 * b
                    if b == 4 or (b + i + (s > 0)) % 3 == 2:
                        for j in range(2 if b == 4 else 3):
                            k += 1
                            K.cone_box(T, "sv_t_cb", s * 5.55, y0 + 1.15 + 1.9 * j, z, 1.12, k)
                    else:
                        for j in range(4):
                            k += 1
                            K.tub(T, s * 5.5, y0 + 0.95 + 1.4 * j, z, 0.9, k, -s)
                            if (k * 7 + i) % 5 < 2 and i < 2:
                                K.tub(T, s * 5.5, y0 + 0.95 + 1.4 * j, z + 1.16, 0.86, k + 2, -s)
            for z in (0.7, 3.7, 6.7):                                                       # 선반 앞에 뭉친 서리와 고드름
                y = YB + rng.uniform(1.2, 2.4)
                while y < 24.0:
                    l = rng.uniform(0.7, 1.5)
                    K.frost(Q, (s * 4.62, y, z + 0.02), (s * 4.62, y + l, z + 0.02), 0.25, rng, ice)
                    if z > 1.0:
                        for q in range(2):
                            K.icicle(Q, s * 4.62, y + l * (0.25 + 0.5 * q), z - 0.12, rng.uniform(0.4, 0.8), 0.12, ic)
                    y += l + rng.uniform(2.6, 4.6)
            K.frost(Q, (s * (X - 0.1), YB + 0.4, CEIL - 0.05), (s * (X - 0.1), YF - 0.4, CEIL - 0.05), 0.55, rng, ice)
            K.frost(Q, (s * 4.75, YB + 0.6, 0.0), (s * 4.75, YF - 0.6, 0.0), 0.3, rng, ice)
            T.build()
            Q.build()
    # ---------------- 앞: 닫힌 두 짝 문 (반대 샷)
    with G.cut((0.0, YF - 0.3, 0.0), (0.0, -1.0, 0.0)):
        B = G.Batch("sv_t_front")
        B.box((0.0, YF + 0.4, CEIL / 2), (2 * X + 1.0, 0.8, CEIL), wall)
        B.build()
        for s in (-1, 1):
            K.rbox("sv_t_door", (s * 2.28, YF - 0.06, 4.7), (4.4, 0.34, 8.6), rib, bevel=0.14)
            K.rbox("sv_t_doori", (s * 2.28, YF - 0.2, 4.7), (3.3, 0.3, 7.4), wall, bevel=0.14)
            K.rbox("sv_t_hd", (s * 0.62, YF - 0.42, 4.4), (0.28, 0.3, 2.0), blue, bevel=0.1)
        Q = K.SB("sv_t_fr_f")
        K.frost(Q, (-X + 0.3, YF - 0.2, 0.05), (X - 0.3, YF - 0.2, 0.05), 0.34, rng, ice)
        K.frost(Q, (-X + 0.3, YF - 0.2, CEIL - 0.05), (X - 0.3, YF - 0.2, CEIL - 0.05), 0.5, rng, ice)
        Q.build()
    # ---------------- 빛
    k = G.area((0.6, 7.5, CEIL - 0.9), "#f4faff", 520.0, size=7.0)
    k.data.specular_factor = 0.3
    for y, e in ((-1.0, 150.0), (14.5, 330.0), (22.5, 330.0)):
        a = G.area((0.0, y, CEIL - 0.9), "#d4ecff", e, size=6.0)
        a.data.use_shadow, a.data.specular_factor = False, 0.1
    G.front_fill("#fff0e6", 0.65)
