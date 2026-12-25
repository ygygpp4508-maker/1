# -*- coding: utf-8 -*-
"""rs_class: 35편 로봇 학교의 미래 교실 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 방: 벽 x ±8.6, 뒤 벽 y -7.5, 앞(반대쪽) 벽 y 27, 천장 z 11.2.
- 뒤 벽 칠판 화면: 가운데 (0,-7.5), 폭 9.0, z 3.4..8.6. 앞면 y -7.0. 스피커 (±6.6, z 8.2).
- 책걸상 여섯 벌: 서로 마주 보듯 안쪽과 카메라 쪽을 비스듬히 봄. SEATS s0..s2 화면 왼쪽(뒤에서 앞), s3..s5 화면 오른쪽. 앉는 면 1.0, 책상 윗면 2.68.
- 가운데 [-2.0..2.0, -6..25] 비어 있음 (교탁 없음).
룩: rs_class_day / rs_class_red.
"""
import math

import rs_kitb as K

P, lit = K.P, K.lit
W, YB, YF, H = 8.6, -7.5, 27.0, 11.2
SEATS = [(5.0, -3.6, 50.0), (5.5, 0.8, 50.0), (6.0, 5.2, 50.0), (-5.0, -3.6, -50.0), (-5.5, 0.8, -50.0), (-6.0, 5.2, -50.0)]


def board(mode, trim):
    sh = K.Shape()
    red = mode == "red"
    sh.prism(K.rrect(0, 6.0, 9.8, 6.0, 0.8), -0.2, 0.32, trim, 0.12)
    sh.prism(K.rrect(0, 6.0, 9.0, 5.2, 0.5), 0.0, 0.44, K.glow("#a81c30", 0.75) if red else K.glow("#1f6c7c", 0.8), 0.0)
    y = 0.44
    if red:                                                                                 # 큰 느낌표와 굵은 테두리
        w = K.glow("#ffe2d8", 1.1)
        sh.prism([(-0.26, 5.35), (0.26, 5.35), (0.44, 7.75), (0.2, 7.95), (-0.2, 7.95), (-0.44, 7.75)], 0.3, 0.6, w, 0.0)
        sh.prism(K.disc(0, 4.55, 0.36), 0.3, 0.6, w, 0.0)
        for s in (-1, 1):
            for k in range(2):
                sh.prism([(s * (1.7 + 1.1 * k), 4.6), (s * (2.2 + 1.1 * k), 4.6), (s * (2.9 + 1.1 * k), 6.1), (s * (2.2 + 1.1 * k), 7.6), (s * (1.7 + 1.1 * k), 7.6), (s * (2.4 + 1.1 * k), 6.1)][::s], 0.3, 0.55, K.glow("#ff6a5c", 1.0), 0.0)
    else:
        w = K.glow("#eafff6", 0.95)
        K.robot_face(sh, 0.0, 5.9, 1.15, y, w, K.glow(K.MT, 1.1))                            # 가운데 웃는 로봇, 옆에 톱니·번개·하트·별
        K.flat_pic(sh, "gear", 2.75, 6.7, 0.75, y, K.glow(K.YL, 1.0), hole=K.glow("#1f6c7c", 0.8))
        K.flat_pic(sh, "bolt", 3.2, 4.8, 0.7, y, K.glow(K.OR, 1.0))
        K.flat_pic(sh, "heart", -2.8, 6.75, 0.72, y, K.glow(K.PK, 1.0))
        K.flat_pic(sh, "star", -3.1, 4.85, 0.68, y, K.glow(K.CY, 1.0))
    K.box(sh, -4.4, 4.4, 0.1, 0.8, 2.78, 3.0, trim, 0.06)                                      # 분필 받침
    for i, c in enumerate(("#ff8a5c", "#5cc8c0", "#ffd45c")):
        K.box(sh, 2.0 - 1.0 * i, 2.6 - 1.0 * i, 0.45, 0.68, 2.96, 3.16, P("chk%d" % i, c), 0.05)
    for s in (-1, 1):
        K.speaker(sh, s * 6.7, 8.1, 1.0, trim)
    K.robot_face(sh, 6.7, 4.9, 0.85, 0.0, P("po1", K.OR, 0.7), P("poe", "#fff0c8", 0.6))          # 벽 그림 둘
    K.robot_face(sh, -6.7, 4.9, 0.85, 0.0, P("po2", "#a88ee4", 0.7), P("poe", "#fff0c8", 0.6))
    o = K.link(sh, "rs_board", (0, YB, 0))
    o.visible_shadow = False


def build(rng, lk):
    mode = lk.get("rs", "day")
    K.MODE[0] = mode
    red = mode == "red"
    fl = K.floor_mat("rs_floor_class_" + mode, ("#8a86b8", "#7f7bb0") if red else ("#cfc8f0", "#c0b8e8"), "#6c689c" if red else "#a49cd4",
                     (0.0, 3.0, ((3.3, "#5cb8b0" if red else "#7fdcc8"), (2.95, "#c8c0a8" if red else "#fff2d2"), (1.7, "#c87c48" if red else "#ffb25c"))))
    c = dict(wall="#8c86c4", low="#4e5494", trim="#a8a4cc", ceil="#7a76b0", strip=K.MT) if red else dict(wall="#b4b4f2", low="#6a74cc", trim="#f0ecfa", ceil="#c4c4f0", strip=K.MT)
    wall, low, trim = K.shell(W, YB, YF, H, c, fl)
    board(mode, trim)
    ym = (YB + YF) / 2
    sh = K.Shape()                                                                          # 왼쪽 벽: 둥근 창 넷
    for y in (-3.4, 3.4, 11.0, 18.6):
        K.window(sh, y - ym, 6.3, 1.9, trim)
    K.wall_L(sh, "rs_winL", W, ym)
    sh = K.Shape()                                                                          # 오른쪽 벽: 문, 사물함, 둥근 창
    K.window(sh, ym + 3.4, 6.3, 1.9, trim)
    K.window(sh, ym - 11.6, 6.3, 1.9, trim)
    K.door(sh, ym - 4.0, trim, "#5cc0c4")
    K.door(sh, ym - 19.5, trim, "#5cc0c4")
    K.wall_R(sh, "rs_doorR", W, ym)
    for k, (x, y, yaw) in enumerate(SEATS):
        K.class_seat(k, x, y, math.radians(yaw), ("#ff9a5c", "#5cc8c0", "#ffcf5c", "#ff8aac", "#8c9cf0", "#8cd070")[k], ("bolt", "star", "gear", "heart", "gear", "star")[k])
    # ---------------- 앞(반대쪽) 벽: 사물함과 그림 (문처럼 앞 = 지역 +y, yaw 180)
    with K.K.cut((0.0, YF - 0.2, 0.0), (0.0, -1.0, 0.0)):
        sh = K.Shape()
        for i in range(6):
            x = -6.0 + 2.4 * i
            col = ("#ff9a5c", "#5cc8c0", "#ffcf5c", "#ff8aac", "#8c9cf0", "#8cd070")[i]
            K.box(sh, x - 1.1, x + 1.1, -0.1, 1.2, 0.1, 4.2, P("ch_" + col[1:], col, 0.65, 0.22), 0.1)
            K.flat_pic(sh, ("bolt", "star", "gear", "heart", "drop", "star")[i], x, 2.9, 0.45, 1.2, P("dpic", "#fff6e2", 0.7))
            K.box(sh, x - 0.3, x + 0.3, 1.1, 1.36, 1.6, 1.8, trim, 0.05)
        sh.prism(K.rrect(0, 7.3, 9.4, 3.8, 0.5), -0.1, 0.3, trim, 0.1)
        sh.prism(K.rrect(0, 7.3, 8.8, 3.2, 0.4), 0.0, 0.4, P("cork", "#e8b884", 0.9), 0.0)
        for i, (x, k, cc) in enumerate(((-3.0, "heart", K.PK), (-1.0, "star", K.YL), (1.0, "gear", K.CY), (3.0, "bolt", K.OR))):
            sh.prism(K.rrect(x, 7.3, 1.6, 2.1, 0.12), 0.3, 0.5, P("paper", "#fffaf0", 0.9), 0.0)
            K.flat_pic(sh, k, x, 7.3, 0.55, 0.5, P("pp%d" % i, cc, 0.8))
        K.link(sh, "rs_front", (0, YF, 0), math.pi)
    # ---------------- 빛
    K.key((2.8, 14.0, 9.0), (0.0, 0.0, 2.6), "#fff0e2" if not red else "#fff4ec", 900.0 if not red else 1000.0)
    K.down((0.0, -3.0, 8.6), "#fff0d0" if not red else "#ff4a50", 320.0 if not red else 170.0, 1.5)
    K.lamp((6.4, 1.0, 7.0), "#c8f0ff" if not red else "#ff5058", 150.0 if not red else 110.0, 1.2)
    K.lamp((-6.4, 1.0, 7.0), "#ffe4c0" if not red else "#ff5058", 150.0 if not red else 110.0, 1.2)
    K.down((0.0, 18.0, 8.6), "#fff0d8" if not red else "#ff6a60", 240.0, 1.5)
    K.K.front_fill("#fff4e8" if not red else "#fffaf4", 0.5 if not red else 0.95).data.specular_factor = 0.0
    bk = K.S.sun(0.5, 24.0, 180.0, "#fff2e6", 20.0, False)
    bk.name, bk.data.specular_factor = "rs_back", 0.0
