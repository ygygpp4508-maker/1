# -*- coding: utf-8 -*-
"""rs_cafe: 35편 로봇 학교의 급식실 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 방: 벽 x ±9.4, 뒤 벽 y -13, 앞(반대쪽) 벽 y 27, 천장 z 12.
- 배식대: x -7..7, 앞면 y -8.4, 윗면 z 2.7. 주는 사람 자리 없음(통이 바로 뒤).
- 앞 식탁: 앉는 자리 SEATS t0..t3 = x 5.55, 1.85, -1.85, -5.55 / y -0.6 (화면 왼쪽부터, 모두 카메라를 봄). 상판 y 0.32..1.9, 윗면 z 2.68.
- 뒤 식탁: SEATS t4..t7 같은 x / y -5.6. 상판 y -4.68..-3.1.
- 앉는 면 1.0. 앞 무대 [-6..6, 2.4..25], 두 식탁 사이 길 y -2.6..-1.8.
룩: rs_cafe_day(기름) / rs_cafe_rice(진짜 밥과 과일).
"""
import math

import rs_kitb as K

P, lit = K.P, K.lit
W, YB, YF, H = 9.4, -13.0, 27.0, 12.0
XS = (5.55, 1.85, -1.85, -5.55)


def counter(rice, trim):
    sh = K.Shape()
    fr = P("cnt_r", "#ffb870", 0.65, 0.2) if rice else P("cnt", "#5c70cc", 0.6, 0.25)
    K.box(sh, -7.0, 7.0, -10.6, -8.5, 0.0, 2.5, fr, 0.08)
    K.box(sh, -7.2, 7.2, -10.7, -8.3, 2.42, 2.7, P("dtop", "#fff0d4", 0.55, 0.22), 0.1)
    K.box(sh, -7.05, 7.05, -8.7, -8.36, 0.02, 0.4, trim, 0.05)
    for i in range(5):
        x = 5.2 - 2.6 * i
        sh.prism(K.rrect(x, 1.42, 1.9, 1.4, 0.3), -8.6, -8.4, P("cntp_r", "#fff0d4", 0.7) if rice else P("cntp", "#7c90e4", 0.6, 0.2), 0.0)
        K.flat_pic(sh, ("heart", "star") [i % 2] if rice else ("drop", "gear")[i % 2], x, 1.42, 0.48, -8.4, P("cpi%d%d" % (rice, i % 2), (("#ff7a5c", "#8cc860") if rice else (K.YL, K.MT))[i % 2], 0.6))
    # 위쪽 차양 띠와 빛
    K.box(sh, -7.4, 7.4, -10.4, -8.7, 9.5, 10.2, P("cnp_r", "#ff8f5c", 0.7) if rice else P("cnp", "#5c70cc", 0.6, 0.25), 0.12)
    K.box(sh, -7.2, 7.2, -8.82, -8.58, 9.66, 10.0, K.glow("#ffe0a0", 1.05) if rice else K.glow(K.MT, 1.0), 0.0)
    for x in (-7.1, 7.1):
        K.box(sh, x - 0.2, x + 0.2, -10.2, -9.7, 2.5, 9.7, trim, 0.06)
    K.link(sh, "rs_counter")


def oil(trim):
    for x, r, h, c, f in ((4.6, 1.75, 5.2, "#ffb03c", "drop"), (0.0, 2.05, 6.1, "#5cc8c0", "bolt"), (-4.6, 1.75, 5.2, "#ff8a7a", "drop")):
        K.oil_drum(x, -11.1, r, 2.4, h, c, f)
        K.faucet(x, -11.1 + r, 3.75)
    B = K.SB("rs_cups")
    for i, x in enumerate((6.1, 4.6, 2.4, 1.6, 0.0, -1.8, -2.6, -4.6, -6.1)):
        K.cup(B, x, -8.95 if i in (1, 4, 7) else -8.85, 2.69, 1.15, ("#fff0e0", "#ffcf5c", "#8c9cf0")[i % 3], True)
    B.build()


def rice_bar(trim):
    K.rice_cooker(3.9, -9.75, 2.68, 1.25, "#fff4e8")
    K.rice_cooker(-3.9, -9.75, 2.68, 1.25, "#ff9a7a")
    B = K.SB("rs_pot")                                                                       # 가운데 국솥
    m = P("ptm", "#8c9cc8", 0.4, 0.45)
    K.loft(B, [K.oval(0, -9.6, 2.68 + h, r, r, 44) for h, r in ((0, 0.95), (0.08, 1.1), (1.35, 1.18), (1.5, 1.28), (1.6, 1.22), (1.5, 1.06), (1.25, 1.04))], m)
    K.ball(B, (0, -9.6, 3.98), 1.05, 1.05, 0.14, P("soup", "#f0a04c", 0.5, 0.25), 36, 14)
    for a, b, c in ((-0.45, 0.2, "#8cc860"), (0.3, 0.35, "#ff8a4c"), (0.5, -0.1, "#8cc860"), (-0.15, -0.2, "#ff8a4c"), (0.0, 0.6, "#fff4e0")):
        K.ball(B, (a, -9.6 + b, 4.12), 0.17, 0.17, 0.1, P("vg" + c[1:], c, 0.7), 18, 10)
    for s in (-1, 1):
        K.rope(B, [(s * 1.12, -9.85, 3.85), (s * 1.48, -9.75, 3.85), (s * 1.48, -9.45, 3.85), (s * 1.12, -9.35, 3.85)], 0.1, m, 12)
    B.build()
    K.steam("rs_potst", 0.0, -9.6, 4.4, 1.2, 4, 0.05)
    K.fruit_box(6.0, -9.1, 2.68, "apple")
    K.fruit_box(-6.0, -9.1, 2.68, "orange")
    K.fruit_box(1.95, -8.95, 2.68, "banana")
    K.fruit_box(-1.95, -8.95, 2.68, "apple")


def build(rng, lk):
    mode = lk.get("rs", "day")
    K.MODE[0] = mode
    rice = mode == "rice"
    fl = K.floor_mat("rs_floor_cafe_" + mode, ("#f0dcc0", "#e8cfae") if rice else ("#c4e4e8", "#b2d8e0"), "#d0b088" if rice else "#92bcc8", None, 3.0)
    c = dict(wall="#ffd9a8", low="#e89a64", trim="#fff4e2", ceil="#fff0da", strip=K.YL) if rice else dict(wall="#a4dcdc", low="#4e9cb4", trim="#eef4fa", ceil="#b8d8e8", strip=K.YL)
    wall, low, trim = K.shell(W, YB, YF, H, c, fl)
    ym = (YB + YF) / 2
    sh = K.Shape()
    for y in (-8.0, 0.0, 8.0, 16.0):
        K.window(sh, y - ym, 6.8, 2.0, trim)
    K.wall_L(sh, "rs_winL", W, ym)
    sh = K.Shape()
    for y in (-8.0, 8.0):
        K.window(sh, ym - y, 6.8, 2.0, trim)
    K.door(sh, ym - 0.6, trim, "#ff9a5c" if rice else "#7c8ce4")
    K.door(sh, ym - 17.0, trim, "#ff9a5c" if rice else "#7c8ce4")
    K.wall_R(sh, "rs_doorR", W, ym)
    counter(rice, trim)
    (rice_bar if rice else oil)(trim)
    cols = ("#ff9a5c", "#ffcf5c", "#5cc8c0", "#ff8aac") if rice else ("#ffcf5c", "#ff9a5c", "#8c9cf0", "#5cc8c0")
    K.table(-0.6, 4, XS, cols, "rs_tableA")
    K.table(-5.6, 4, XS, cols[2:] + cols[:2], "rs_tableB")
    # 앞 벽 (반대쪽): 큰 그림 셋과 퇴식대
    with K.K.cut((0.0, YF - 0.2, 0.0), (0.0, -1.0, 0.0)):
        sh = K.Shape()
        for i, (x, k, cc) in enumerate(((5.0, "heart", K.PK), (0.0, "star", K.YL), (-5.0, "drop" if not rice else "heart", K.CY if not rice else K.OR))):
            sh.prism(K.rrect(x, 7.0, 3.6, 3.6, 0.6), -0.1, 0.3, trim, 0.1)
            sh.prism(K.rrect(x, 7.0, 3.0, 3.0, 0.45), 0.0, 0.4, P("frp%d" % i, ("#8c7ce0", "#5c98dc", "#5cb8a8")[i], 0.8), 0.0)
            K.flat_pic(sh, k, x, 7.0, 0.95, 0.4, P("frk%d%s" % (i, k), cc, 0.7))
        K.box(sh, -6.5, 6.5, -0.1, 1.6, 0.0, 2.4, P("cntp", "#7c90e4", 0.6, 0.2) if not rice else P("cnt_r", "#ffb870", 0.65, 0.2), 0.1)
        K.box(sh, -6.7, 6.7, -0.1, 1.75, 2.34, 2.62, P("dtop", "#fff0d4", 0.55, 0.22), 0.08)
        K.link(sh, "rs_front", (0, YF, 0), math.pi)
    # ---------------- 빛
    w = "#ffe6c4" if rice else "#fff0e2"
    K.key((2.8, 14.0, 9.0), (0.0, 0.0, 2.6), w, 1000.0)
    K.down((0.0, -6.0, 9.2), "#ffd49a" if rice else "#fff0d0", 420.0, 1.6)
    for s in (-1, 1):
        K.lamp((s * 6.8, 1.0, 7.5), "#ffd8a8" if rice else ("#c8f0ff" if s > 0 else "#ffe4c0"), 170.0, 1.2)
    K.down((0.0, 18.0, 9.2), "#fff0d8", 240.0, 1.5)
    K.K.front_fill("#fff4e8", 0.5).data.specular_factor = 0.0
    bk = K.S.sun(0.5, 24.0, 180.0, "#fff2e6", 20.0, False)
    bk.name, bk.data.specular_factor = "rs_back", 0.0
