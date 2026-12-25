# -*- coding: utf-8 -*-
"""rs_aud: 35편 로봇 학교 강당 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 방 x -10..10, 뒤 벽 y=-11.5, 앞 벽 y=22 (카메라가 밖이면 숨음), 천장 12.5. 바닥·천장·옆벽은 y=46 까지 뻗음.
- 뒤 무대: y -11..-5, 윗면 z 1.2, 디딤단 x ±6.2 (y -5..-3.9). 뒤에 커튼과 둥근 로봇 얼굴 장식 (0,-10,8.9).
- 검사 기계 소품 자리 (0,-1): 비어 있음. 청소 로봇 자리 (-4.6,-2.0) 비어 있음 (화면 오른쪽 뒤).
- 학생이 줄 서는 빈 바닥 [-7..7, -3..16]. 가운데 길 |x|<2.2 는 조금 밝은 색. 옆벽 앞 낮은 계단 의자 |x|>8.
룩: rs_aud_calm, rs_aud_warm
"""
import math

import rs_kitc as K
import sets as S

M = K.M
X, YB, YF, YE, CEIL = 10.0, -11.5, 22.0, 46.0, 12.5
SY, SZ = -5.0, 1.2


def build(rng, lk):
    warm = lk.get("mood") == "warm"
    wall, low = M("rs_a_wall", "#7f7cc4", 0.92, spec=0.05), M("rs_a_low", "#5a5aa6", 0.85, spec=0.08)
    trim, dark = M("rs_a_trim", "#c9c4ee", 0.6, spec=0.2), M("rs_a_dark", "#3c3a7c", 0.85, spec=0.08)
    n1 = K.neon("#ffcf62" if warm else "#8f7bff")
    n2 = K.neon("#ffa24a" if warm else "#4fd2e6")
    F = K.Batch("rs_a_floor")
    F.box((0.0, (YE + YB - 0.8) / 2, -0.5), (2 * X + 1.6, YE - YB + 0.8, 1.0),
          K.band_floor("rs_a_floor", ("#9080b4", "#897aae") if warm else ("#6e72b4", "#686cae"), 2.0, [("x", 0.0, 2.5, "#ffc46a" if warm else "#5cc0cc"), ("x", 0.0, 2.2, "#a892c0" if warm else "#858cc8")], rough=0.62))
    F.build()
    stage(warm, trim, dark, n2)
    # ---------------- 뒤 벽, 커튼, 장식
    with K.cut((0.0, YB + 0.3, 0.0), (0.0, 1.0, 0.0)):
        B = K.Batch("rs_a_back")
        K.wall_open(B, "x", YB, 1, -X - 0.8, X + 0.8, CEIL + 0.2, [], wall, thick=0.8)
        B.build()
        c1, c2, c3 = M("rs_a_cur", "#7d4a9c" if warm else "#5a4cb0", 0.95, spec=0.05), M("rs_a_cur2", "#3f94a8", 0.95, spec=0.05), M("rs_a_cur3", "#4c409c", 0.95, spec=0.05)
        C = K.SB("rs_a_cur")
        K.curtain(C, "x", YB + 0.75, -9.4, 9.4, SZ + 0.1, 11.8, c1, r=0.62)
        for s in (-1, 1):
            K.curtain(C, "x", YB + 2.6, *sorted((s * 7.1, s * 9.5)), SZ + 0.1, 11.8, c2, r=0.5)
            K.rbox("rs_a_tie", (s * 8.3, YB + 2.6, 5.0), (3.6, 1.36, 0.42), M("rs_a_tie", "#ffd98a", 0.7, spec=0.2), bevel=0.18, seg=5)
        C.build()
        B = K.SB("rs_a_val")                                                      # 위 장막: 둥근 물결
        for k in range(7):
            K.cyl(B, (-9.0 + 3.0 * k, YB + 3.0 + 0.05 * (k % 2), 11.7), (0, 1, 0), 1.55, 0.6 + 0.1 * (k % 2), c3 if k % 2 else c2, sides=52)
        B.build()
        K.rbox("rs_a_valb", (0.0, YB + 3.4, 12.1), (2 * X, 0.9, 1.0), dark, bevel=0.16, seg=4)
        B = K.SB("rs_a_emb")
        y = YB + 1.45
        K.cyl(B, (0.0, y, 8.6), (0, 1, 0), 2.25, 0.3, dark, sides=72)
        K.torus(B, (0.0, y + 0.34, 8.6), 2.2, 0.17, n1, "y", 72, 16)
        K.bot_face(B, 0.0, y + 0.36, 8.4, 0.95, M("rs_a_bot", "#eceaf8", 0.5, spec=0.25), M("rs_a_scr", "#26264e", 0.4, spec=0.3), K.neon("#ffe08a" if warm else "#8ff0e0", 1.15), M("rs_a_bott", "#9aa0d0", 0.55, spec=0.25))
        B.build(shadows=False)
        B = K.SB("rs_a_ban")                                                      # 양옆 세로 깃발: 별과 하트
        for s, col, ic in ((1, "#ff9a3c", "star"), (-1, "#6fd0bc", "heart")):
            bx = s * 4.9
            K.capsule(B, (bx - 1.35, YB + 1.62, 10.6), (bx + 1.35, YB + 1.62, 10.6), 0.14, trim, 20)
            pts = [(bx - 1.1, 10.55), (bx - 1.1, 6.9), (bx, 6.0), (bx + 1.1, 6.9), (bx + 1.1, 10.55)]
            K.plate(B, pts, YB + 1.5, YB + 1.74, M("rs_a_b" + ic, col, 0.9, spec=0.05), b=0.05)
            q = K.star_pts(bx, 8.6, 0.78) if ic == "star" else K.heart_pts(bx, 8.55, 0.8)
            K.plate(B, q, YB + 1.72, YB + 1.92, M("rs_a_icon", "#fff6e2", 0.8, spec=0.1), b=0.05)
        B.build()
    # ---------------- 옆 벽: 큰 둥근 네온 판과 낮은 계단 의자
    for s in (-1, 1):
        with K.cut((s * (X - 0.3), 0.0, 0.0), (-s * 1.0, 0.0, 0.0)):
            B = K.Batch("rs_a_side")
            B.box((s * (X + 0.4), (YB + YE) / 2, CEIL / 2), (0.8, YE - YB + 1.6, CEIL + 0.4), wall)
            B.build()
            for j, (w, h) in enumerate(((2.0, 0.7), (1.0, 1.4))):                 # 계단 의자 (앞단, 뒷단)
                K.rbox("rs_a_step", (s * (X - w / 2 + 0.1), (YE - 3.6) / 2, h / 2 - 0.05), (w + 0.2, YE + 3.4 - 0.1 * j, h + 0.1), (low, dark)[j], bevel=0.1, seg=4)
            G = K.SB("rs_a_panel")
            for j, y in enumerate((-1.0, 7.4, 15.8, 24.2, 32.6, 41.0)):
                p = K.rpath(y, 6.4, 4.6, 6.2, 1.5, 10)
                K.plate(G, p, s * (X + 0.05), s * (X - 0.24), dark, axis="x", b=0.06)
                K.tube_loop(G, [(s * (X - 0.3), u, v) for u, v in p], 0.16, (n1, n2)[j % 2])
                ic = (K.star_pts(y, 6.4, 1.15), K.gear_pts(y, 6.4, 1.15), K.heart_pts(y, 6.35, 1.2))[(j + (s > 0)) % 3]
                K.plate(G, ic, s * (X - 0.2), s * (X - 0.42), trim, axis="x", b=0.05)
            G.build(shadows=False)
    # ---------------- 앞 벽 (반대 샷): 큰 두 짝 문
    with K.cut((0.0, YF - 1.0, 0.0), (0.0, -1.0, 0.0)):
        B = K.Batch("rs_a_front")
        B.box((0.0, YF + 0.4, CEIL / 2), (2 * X + 0.1, 0.8, CEIL + 0.3), wall)
        B.build()
        G = K.SB("rs_a_door")
        dm = M("rs_a_doorm", "#5fb6c4", 0.7, spec=0.15)
        for s in (-1, 1):
            K.rbox("rs_a_dr", (s * 1.72, YF - 0.12, 3.75), (3.3, 0.4, 7.5), dm, bevel=0.16, seg=4)
            K.plate(G, K.rpath(s * 1.72, 5.2, 1.7, 2.2, 0.8), YF - 0.24, YF - 0.44, M("rs_a_glass", "#fff0c4", 0.6, spec=0.2), b=0.05)
            K.capsule(G, (s * 0.5, YF - 0.55, 2.9), (s * 0.5, YF - 0.55, 4.1), 0.13, trim, 18)
        K.tube_loop(G, K.arch(0.0, YF - 0.28, 7.5, 8.1, 1.3), 0.24, n1, 18, closed=False)
        for s in (-1, 1):
            for c, ic in (("#ff9a3c", K.gear_pts(s * 7.0, 6.6, 1.3)),):
                K.plate(G, ic, YF + 0.02, YF - 0.24, M("rs_a_gear", c, 0.8, spec=0.1), b=0.06)
                K.cyl(G, (s * 7.0, YF - 0.2, 6.6), (0, -1, 0), 0.5, 0.16, trim, sides=44)
        G.build()
    ceiling(trim, dark, n1, n2, warm)
    lights(warm)


def stage(warm, trim, dark, n2):
    K.rbox("rs_a_stg", (0.0, (YB + SY) / 2 - 0.2, SZ / 2 - 0.12), (2 * X + 0.4, SY - YB + 0.2, SZ - 0.1), dark, bevel=0.1, seg=4)
    K.rbox("rs_a_stgt", (0.0, (YB + SY) / 2 - 0.15, SZ - 0.13), (2 * X + 0.5, SY - YB + 0.5, 0.26), M("rs_a_stgt", "#a99ad8", 0.6, spec=0.2), bevel=0.1, seg=4)
    for s in (-1, 1):
        for j, h in enumerate((0.8, 0.4)):
            K.rbox("rs_a_stp", (s * 6.2, SY + 0.32 + 0.62 * j, h / 2 - 0.02), (3.0, 0.7, h + 0.04), trim, bevel=0.08)
    B = K.SB("rs_a_stgn")
    K.capsule(B, (-4.4, SY + 0.12, 0.55), (4.4, SY + 0.12, 0.55), 0.13, n2, 18)
    B.build(shadows=False)


def ceiling(trim, dark, n1, n2, warm):
    with K.cut((0.0, 0.0, CEIL + 0.22), (0.0, 0.0, -1.0)):
        B = K.Batch("rs_a_ceil")
        B.box((0.0, (YE + YB - 0.8) / 2, CEIL + 0.45), (2 * X + 1.6, YE - YB + 0.8, 0.9), K.ceil_mat("rs_a_ceil", "#8c7fc0" if warm else "#6460ac", 0.24))
        B.build()
        for y in (-4.6, 4.4, 13.4, 22.4, 31.4, 40.4):
            K.rbox("rs_a_beam", (0.0, y, CEIL - 0.25), (2 * X + 0.3, 1.1, 0.9), dark, bevel=0.2, seg=4)
        L = K.SB("rs_a_lamp")
        for k, y in enumerate((0.0, 9.0, 18.0, 27.0, 36.0)):
            K.torus(L, (0.0, y, CEIL - 0.55), 2.6, 0.24, n1, "z", 72, 16)
            for a in range(3):
                q = 2 * math.pi * a / 3 + 0.5
                K.capsule(L, (2.6 * math.cos(q), y + 2.6 * math.sin(q), CEIL - 0.4), (2.6 * math.cos(q), y + 2.6 * math.sin(q), CEIL + 0.1), 0.13, trim, 14)
            K.lathe(L, 0.0, y, [(0.05, CEIL + 0.1), (1.1, CEIL + 0.1), (1.15, CEIL - 0.2), (1.0, CEIL - 0.34), (0.05, CEIL - 0.4)], K.neon("#fff2d0" if warm else "#e6e2ff", 1.0), 52)
        L.build(shadows=False)


def lights(warm):
    key = "#ffeccc" if warm else "#fff0e6"
    k = K.area((0.8, 6.5, CEIL - 1.6), key, 600.0 if warm else 600.0, size=8.0)
    k.data.specular_factor = 0.2
    for y, e in ((-2.5, 200.0), (27.0, 330.0), (37.0, 330.0)):
        a = K.area((0.0, y, CEIL - 1.6), key, e * (1.25 if warm else 1.0), size=7.0)
        a.data.use_shadow, a.data.specular_factor = False, 0.1
    for s, c in ((-1, "#ffb45c" if warm else "#6a7cff"), (1, "#ffcf7a" if warm else "#a06cff")):  # 무대 커튼 물들임
        a = K.area((s * 5.0, -6.4, CEIL - 1.6), c, 260.0, size=4.0)
        a.data.use_shadow, a.data.specular_factor = False, 0.0
    K.front_fill("#fff2e4" if warm else "#ffeee0", 0.92 if warm else 0.95).data.specular_factor = 0.1
    S.sun(0.4, 14.0, 180.0, "#ffe8d4" if warm else "#e8e0ff", 20.0, False).data.specular_factor = 0.0
