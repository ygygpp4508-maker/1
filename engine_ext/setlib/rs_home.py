# -*- coding: utf-8 -*-
"""rs_home: 35편 은찬의 작은 방 (engine_ext 2026-12, 전부 직접 모델링, 오리지널, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 방 x -7.4..7.4, 뒤 벽 앞면 y=-6, 앞 벽 y=22, 천장 z 10.2.
- 창: 뒤 벽 가운데 (2.3, -6) z 5.8, 폭 5.2 높이 4.4. 밖에 로봇 얼굴 학교와 네온 도시.
- 침대: 화면 오른쪽 뒤 x -7.3..-2.7, y -5.7..-3.2, 앉는 면 1.5 (SEATS "bed" = (-4.9,-3.35)).
- 만들기 자리: 화면 왼쪽 뒤에 쌓인 골판지 상자, 바닥에 테이프, 가위, 크레파스, 오린 골판지 (모두 y < -0.8).
- 앞 무대 [-5..5, -0.6..14] 비움.
룩: rs_home_eve.
"""
import math
import random

from mathutils import Matrix

import rs_kita as K
import sets as S

P = K.P
X, YB, YF, H = 7.4, -6.0, 22.0, 10.2
WX, WZ, WA, WB = 2.3, 5.8, 2.6, 2.2                                                                   # 창 가운데 x z, 반폭, 반높이
CARD, CARD2, CARD3 = "#d8a468", "#c48c50", "#e8bc84"


def shell():
    wall, side, ceil, trim, wood = P("hw", "#e8c8a0", 0.95, 0.03), P("hs", "#5a9aa0", 0.95, 0.03), P("hc", "#f0dcc0", 0.95, 0.03), P("ht", "#a8683c", 0.8, 0.08), P("hwood", "#c08850", 0.8, 0.08)
    fl = K.floor_mat("rs_floor_home", ("#c48a58", "#b67c4c"), "#93602f", ((4.4, "#ff9a3c"), (4.0, "#f6e6c8"), (2.9, "#58a8a4"), (1.6, "#f6e6c8")), (0.0, 4.4))
    K.grid_mesh("rs_floor", [-X - 0.8, 0, X + 0.8], [YB - 0.8, 6, 14, YF + 0.8], lambda x, y: 0.0, fl)
    sh = K.Shape()
    for x0, x1, z0, z1 in ((-X - 0.8, WX - WA, -0.3, H + 0.6), (WX + WA, X + 0.8, -0.3, H + 0.6), (WX - WA, WX + WA, -0.3, WZ - WB), (WX - WA, WX + WA, WZ + WB, H + 0.6)):
        K.box(sh, x0, x1, YB - 0.8, YB, z0, z1, wall, 0.0)
    q = lambda e: K.rrect(WX, WZ, WA + e, WB + e, 0.3 + max(e, 0.0))                                       # noqa: E731
    sh.ring(q(0.34), q(-0.06), YB - 0.5, YB + 0.24, trim, 0.06)
    K.box(sh, WX - 0.13, WX + 0.13, YB - 0.42, YB - 0.1, WZ - WB, WZ + WB, trim, 0.04)
    K.box(sh, WX - WA - 0.6, WX + WA + 0.6, YB - 0.1, YB + 0.8, WZ - WB - 0.62, WZ - WB - 0.3, wood, 0.06)
    K.box(sh, -X, X, YB - 0.1, YB + 0.18, 0.0, 0.5, trim, 0.04)
    K.link(sh, "rs_backwall")
    B = K.SB("rs_curtain")
    for s in (-1, 1):
        for k in range(3):
            x = WX + s * (WA + 0.62 - 0.40 * k)
            K.loft(B, [K.oval(x, YB + 0.52, z, 0.27 * r, 0.19 * r, 18) for z, r in ((3.75, 0.8), (3.85, 1.0), (6.0, 0.92), (8.55, 1.0), (8.7, 0.7))], P("cur%d" % (k % 2), ("#ff9a3c", "#ffae58")[k % 2], 0.95, 0.03))
    K.cyl(B, (WX - WA - 1.0, YB + 0.52, 8.8), (1, 0, 0), 0.13, 2 * WA + 2.0, wood, sides=16)
    B.build()
    sh = K.Shape()
    K.box(sh, -X - 0.7, X + 0.7, YB - 0.7, YF + 0.7, H, H + 0.5, ceil, 0.0)
    for y in (-2.4, 3.6, 9.6, 15.6, 21.0):
        K.box(sh, -X - 0.1, X + 0.1, y - 0.32, y + 0.32, H - 0.5, H + 0.2, wood, 0.06)
    K.link(sh, "rs_ceiling")
    for s in (-1, 1):
        with K.cut((s * (X - 0.3), 0.0, 0.0), (-s, 0.0, 0.0)):
            sh = K.Shape()                                                                            # 지역 x = 세계 y, 앞면(+y) = 방 안쪽
            K.box(sh, YB - 0.75, YF + 0.75, -0.8, 0.0, -0.3, H + 0.55, side, 0.0)
            K.box(sh, YB, YF, -0.1, 0.18, 0.0, 0.5, trim, 0.04)
            if s < 0:                                                                                 # 문
                r = lambda e: K.rrect(5.0, 3.2, 1.5 + e, 3.3 + e, 0.3)                                  # noqa: E731
                sh.ring(r(0.34), r(0.0), -0.2, 0.30, trim, 0.05)
                sh.prism(r(0.02), -0.2, 0.12, P("hdoor", "#f0b070", 0.75), 0.0)
                for z, b in ((1.85, 1.05), (4.7, 1.2)):
                    sh.prism(K.rrect(5.0, z, 1.0, b, 0.25), 0.0, 0.24, P("hdoor2", "#f8c48c", 0.75), 0.06)
                sh.sphere((3.95, 0.36, 3.1), 0.2, P("brass", "#e8bc58", 0.35, 0.45))
            else:                                                                                     # 크레파스 그림 두 장
                picture(sh, 1.6, 5.6)
            K.box(sh, 10.5, 16.5, 0.0, 1.5, 0.0, 6.2, wood, 0.1)                                         # 낮은 옷장
            for k in range(2):
                K.box(sh, 10.75 + 2.86 * k, 13.36 + 2.86 * k, 1.3, 1.64, 0.35, 5.9, P("hdoor2", "#f8c48c", 0.75), 0.07)
            nm = "rs_sidewall%d" % (s > 0)
            me = sh.done(nm)
            if s > 0:
                me.transform(Matrix(((0, -1, 0, X), (1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1))))
            else:
                me.transform(Matrix(((0, 1, 0, -X), (1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1))))
                me.flip_normals()
            S._link(S.bpy.data.objects.new(nm, me))
    with K.cut((0.0, YF - 0.3, 0.0), (0.0, -1.0, 0.0)):
        sh = K.Shape()
        K.box(sh, -X - 0.75, X + 0.75, -0.8, 0.0, -0.3, H + 0.55, wall, 0.0)
        K.box(sh, -X, X, -0.1, 0.18, 0.0, 0.5, trim, 0.04)
        K.box(sh, -5.2, 5.2, 0.0, 1.4, 5.0, 5.3, wood, 0.06)
        cs = ("#ff7a6a", "#ffd060", "#58c0a8", "#6a9ce8")
        for k in range(9):
            K.box(sh, -4.8 + 0.55 * k, -4.33 + 0.55 * k, 0.2, 1.1, 5.32, 6.5 + 0.18 * (k % 3), P("hb%d" % (k % 4), cs[k % 4], 0.85), 0.05)
        K.link(sh, "rs_frontwall", 0.0, YF, math.pi)


def picture(sh, cx, cz):
    """로봇과 아이가 손잡은 크레파스 그림 (글자 없음)."""
    sh.prism(K.rrect(cx, cz, 1.75, 1.35, 0.12), -0.05, 0.10, P("paper", "#fffaf0", 0.95, 0.03), 0.0)
    a, b = 0.05, 0.16
    K.box(sh, cx - 1.5, cx + 1.5, a, b, cz - 1.12, cz - 0.8, P("cg", "#7ccc6c", 0.95), 0.0)
    for x, c in ((-0.65, "#6fe3c4"), (0.65, "#ff9a3c")):
        K.box(sh, cx + x - 0.32, cx + x + 0.32, a + 0.04, b + 0.04, cz - 0.84, cz - 0.02, P("cp" + c[1:], c, 0.95), 0.0)
    sh.prism(K.rrect(cx - 0.65, cz + 0.42, 0.44, 0.36, 0.1), a + 0.04, b + 0.04, P("cp2", "#8890b8", 0.95), 0.0)
    sh.prism(K.circle(cx + 0.65, cz + 0.42, 0.40, 24), a + 0.04, b + 0.04, P("cf", "#ffdcb8", 0.95), 0.0)


def bed():
    sh, B = K.Shape(), K.SB("rs_pillow")
    wood, dk = P("hwood", "#c08850", 0.8, 0.08), P("ht", "#a8683c", 0.8, 0.08)
    K.box(sh, -7.0, -3.0, -5.6, -3.28, 0.14, 0.85, dk, 0.1)
    K.box(sh, -7.34, -6.86, -5.68, -3.2, 0.0, 3.0, wood, 0.12)
    K.box(sh, -3.1, -2.68, -5.68, -3.2, 0.0, 1.3, wood, 0.12)
    K.box(sh, -6.84, -3.14, -5.56, -3.32, 0.8, 1.36, P("mattress", "#fbf4e6", 0.95, 0.03), 0.16)
    K.box(sh, -5.5, -3.18, -5.62, -3.24, 1.0, 1.5, P("quilt", "#3f8f98", 0.95, 0.03), 0.18)
    K.box(sh, -5.85, -5.2, -5.65, -3.21, 0.98, 1.56, P("quilt2", "#ffd890", 0.95, 0.03), 0.2)
    K.ball(B, (-6.3, -4.45, 1.62), 0.46, 0.9, 0.32, P("pillow", "#fffaf0", 0.95, 0.03), 30, 16)
    K.link(sh, "rs_bed")
    sh = K.Shape()                                                                                 # 선반과 장난감 로봇
    K.box(sh, -6.9, -2.9, YB - 0.1, -4.75, 5.0, 5.28, wood, 0.06)
    for x, c, w, h in ((-6.1, "#6fe3c4", 0.42, 0.9), (-4.9, "#ff9a3c", 0.5, 1.1), (-3.7, "#8c9cf0", 0.4, 0.8)):
        m, d = P("toy" + c[1:], c, 0.7, 0.1), P("toyd", "#2c3260", 0.5, 0.2)
        K.box(sh, x - w, x + w, -5.55, -5.0, 5.28, 5.28 + h, m, 0.08)
        K.box(sh, x - 0.8 * w, x + 0.8 * w, -5.52, -4.98, 5.34 + h, 5.34 + h + 1.3 * w, m, 0.08)
        K.box(sh, x - 0.6 * w, x + 0.6 * w, -5.1, -4.9, 5.42 + h, 5.26 + h + 1.3 * w, d, 0.03)
        for s in (-1, 1):
            sh.sphere((x + 0.27 * s * w / 0.45, -4.88, 5.34 + h + 0.65 * w), 0.09, P("toye", "#fff0a8", 0.5))
        K.cyl(B, (x, -5.25, 5.3 + h + 1.3 * w), (0, 0, 1), 0.06, 0.35, d, sides=12)
        K.ball(B, (x, -5.25, 5.72 + h + 1.3 * w), 0.13, 0.13, 0.13, P("toyb", "#ff7a6a", 0.6), 16, 10)
    K.link(sh, "rs_shelf")
    B.build()


def carton(name, x, y, z, w, d, h, yaw, open_=False):
    """골판지 상자 (테이프 띠, 열린 것은 날개 넷)."""
    sh, a, b, t = K.Shape(), P("card", CARD, 0.95, 0.02), P("card2", CARD2, 0.95, 0.02), P("tape", "#c8d0dc", 0.5, 0.25)
    if not open_:
        K.box(sh, -w, w, -d, d, 0.0, h, a, 0.05)
        K.box(sh, -0.22, 0.22, -d - 0.05, d + 0.05, h * 0.62, h + 0.05, t, 0.0)
    else:
        K.box(sh, -w, w, -d, d, 0.0, h - 0.25, a, 0.05)
        for x0, x1, y0, y1 in ((-w, w, d - 0.16, d), (-w, w, -d, -d + 0.16), (-w, -w + 0.16, -d + 0.1, d - 0.1), (w - 0.16, w, -d + 0.1, d - 0.1)):
            K.box(sh, x0 + 0.01, x1 - 0.01, y0 + 0.01, y1 - 0.01, h - 0.5, h, b, 0.0)
        for s in (-1, 1):                                                                            # 옆으로 젖힌 날개
            sh.prism([(s * w, h - 0.08), (s * (w + 0.75), h - 0.42), (s * (w + 0.70), h - 0.54), (s * (w - 0.04), h - 0.22)][::-s], -d + 0.12, d - 0.12, P("card3", CARD3, 0.95, 0.02), 0.0)
    return K.link(sh, name, x, y, yaw, z)


def craft():
    """상자 더미와 만들기 도구."""
    carton("rs_box0", 5.75, -4.35, 0.0, 1.35, 1.1, 2.2, 0.0)
    carton("rs_box1", 5.95, -4.45, 2.21, 1.05, 0.9, 1.25, 0.12)
    carton("rs_box2", 3.05, -4.55, 0.0, 1.0, 0.85, 1.5, -0.12, True)
    carton("rs_box3", 6.2, -0.9, 0.0, 0.9, 0.85, 1.3, 0.25, True)
    sh, B = K.Shape(), K.SB("rs_tools")
    # 오린 골판지 (바닥에 누움): 세워서 만든 뒤 눕힘
    cut = K.Shape()
    cut.ring(K.rrect(0.0, 0.0, 1.05, 0.85, 0.08), K.rrect(0.0, 0.0, 0.62, 0.46, 0.08), 0.0, 0.10, P("card", CARD, 0.95, 0.02), 0.0)
    o = K.link(cut, "rs_cutout", 0.9, -2.9, 0.0, 0.10)
    o.rotation_euler = (-math.pi / 2, 0.0, 0.35)
    o.location = (0.9, -2.9, 0.11)
    # 테이프 두 개
    tp, core = P("tapeg", "#b8c4d4", 0.45, 0.3), P("core", CARD3, 0.95, 0.02)
    for i, (x, y, r) in enumerate(((-1.0, -2.3, 0.52), (3.6, -2.0, 0.44))):
        q = K.Shape()                                                                              # 세워서 만든 고리를 눕힘
        q.ring(K.circle(0.0, 0.0, r), K.circle(0.0, 0.0, 0.70 * r), 0.0, 0.42, tp, 0.04)
        q.ring(K.circle(0.0, 0.0, 0.74 * r), K.circle(0.0, 0.0, 0.58 * r), 0.0, 0.47, core, 0.03)
        o = K.link(q, "rs_taperoll%d" % i, x, y, 0.0, 0.48)
        o.rotation_euler = (math.pi / 2, 0.0, 0.0)
    # 가위
    st, hd = P("steel", "#c4ccd8", 0.35, 0.5), P("scis", "#ff7a4c", 0.6, 0.2)
    for s, z in ((1, 0.08), (-1, 0.17)):
        c, d = math.cos(0.5 + 0.22 * s), math.sin(0.5 + 0.22 * s)
        px, py = -2.15, -1.7
        K.capsule(B, (px - 0.1 * c, py - 0.1 * d, z), (px + 0.85 * c, py + 0.85 * d, z), 0.075, st, 14)
        K.hoop(B, (px - 0.52 * c, py - 0.52 * d, z), (0, 0, 1), 0.24, 0.075, hd, 26, 10)
        K.capsule(B, (px, py, z), (px - 0.28 * c, py - 0.28 * d, z), 0.075, hd, 14)
    # 크레파스
    for i, (x, y, a, col) in enumerate(((2.3, -1.9, 0.3, "#ff6a5a"), (1.05, -1.2, -0.45, "#ffd23f"), (2.75, -1.25, 1.1, "#4a90e8"), (-0.2, -1.4, 0.9, "#54c070"), (4.5, -1.5, -0.2, "#ff9a3c"))):
        u, v = math.cos(a), math.sin(a)
        m = P("cr%d" % i, col, 0.85, 0.05)
        K.cyl(B, (x, y, 0.13), (u, v, 0), 0.13, 0.85, m, sides=20)
        K.cyl(B, (x + 0.85 * u, y + 0.85 * v, 0.13), (u, v, 0), 0.12, 0.2, m, sides=20, r1=0.05)
    # 스탠드
    lb = P("lampb", "#58a8a4", 0.6, 0.2)
    K.link(sh, "rs_tool_s")
    K.loft(B, [K.oval(-1.55, -5.1, z, a, a, 28) for z, a in ((0.0, 0.5), (0.14, 0.5), (0.2, 0.14))], lb)
    K.cyl(B, (-1.55, -5.1, 0.12), (0, 0, 1), 0.1, 3.5, lb, sides=16)
    K.loft(B, [K.oval(-1.55, -5.1, z, a, a, 32) for z, a in ((3.4, 0.3), (3.4, 0.82), (4.5, 0.5), (4.5, 0.2))], K.glow("#ffdc9c", 1.0))
    B.build()


def outside(rng):
    m = P("outg", "#4c5aa0", 0.95, 0.03)
    K.grid_mesh("rs_outg", [-300, 0, 300], [-300, -9.5], lambda x, y: -14.0, m).visible_shadow = False
    K.put(K.school("rs_school", "eve"), 7.2, -58.0, -6.2, -0.10, 0.72, False)
    k = 1
    for x, y, w, h in ((21, -60, 4.0, 17), (29, -66, 4.4, 25), (-7, -62, 4.2, 18), (-16, -60, 4.4, 24), (14, -88, 5.4, 34), (1, -90, 5.6, 32), (34, -90, 6, 40), (-14, -92, 6, 38), (-28, -80, 6, 34), (46, -80, 6, 30)):
        K.put(K.tower("rs_tw%02d" % k, w, h, k * 2 + k // 3, "eve", rng), x, y, -14.0, 0.0, 1.0, False)
        k += 1


def build(rng, lk):
    rng = random.Random(3503)
    shell()
    bed()
    craft()
    outside(rng)
    B = K.SB("rs_pend")                                                                            # 천장 등
    K.cyl(B, (0.0, 2.2, 8.9), (0, 0, 1), 0.08, 1.4, P("ht", "#a8683c", 0.8, 0.08), sides=14)
    K.loft(B, [K.oval(0.0, 2.2, z, a, a, 36) for z, a in ((8.2, 0.4), (8.2, 1.15), (8.75, 0.8), (9.05, 0.2))], K.glow("#ffe4b0", 1.0))
    B.build(shadows=False)
    L = K.KC.light((2.6, 12.5, 9.0), "#ffeed8", 760.0, 1.6)
    L.data.use_shadow = True
    K.lamp((-1.55, -4.0, 4.3), "#ffca84", 200.0, 0.8)
    K.lamp((4.6, -2.8, 6.0), "#ffd4a0", 220.0, 1.0)
    K.lamp((WX, -4.6, 6.2), "#f0a0c0", 60.0, 1.2)
    K.front_fill("#fff2e2", 0.50)
