# -*- coding: utf-8 -*-
"""lg_room: 35편 지한의 방 (engine_ext 2026-12, 전부 직접 모델링, 오리지널, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 방 x -8.6..8.6, 뒤 벽 앞면 y=-6, 앞 벽 y=22, 천장 z 10.6.
- 버튼 자리: 뒤 벽 가운데 (0,-6) z 4.0. x -2.7..2.7, z 0.5..9.4 는 깨끗한 빈 벽 (양옆에 세로 불빛 기둥 x ±2.95).
- 침대: 화면 왼쪽 뒤 x 3.1..8.5, y -5.7..-3.3, 앉는 면 1.5 (SEATS "bed" = (4.7,-3.75)). 베개는 +x 쪽.
- 책상과 큰 모니터: 화면 오른쪽 뒤 x -8.2..-3.2, y -5.7..-3.9, 윗면 2.6. 의자 (-6.1,-2.4).
- 문: 오른쪽 벽 x -8.6, 가운데 y 3.0. 큰 창: 왼쪽 벽 x 8.6, y -1..8, z 2.2..8.0, 밖은 도시.
- 앞 무대 [-5..5, -4..14] 비움 (침대 앞 가장자리만 x 3.1..5, y -3.3 까지 나옴).
룩: lg_room_night(기본) / lg_room_red / lg_room_off / lg_room_real.
"""
import math
import random

from mathutils import Matrix

import lg_kita as K
import sets as S

P = K.P
X, YB, YF, H = 8.6, -6.0, 22.0, 10.6
WY, WA, WZ0, WZ1 = 3.5, 4.5, 2.2, 8.0                                                               # 창: 가운데 y, 반폭, 아래, 위
PAL = {                                                                                          # 벽, 옆 판, 천장, 몰딩, 가구 밝은 쪽, 가구 어두운 쪽
    "night": ("#6a68a6", "#54528e", "#4c4a82", "#3a3a68", "#e6e4f4", "#3c3e66"),
    "real": ("#f4ead6", "#bfe0e6", "#fbf6ea", "#d8a878", "#fdf6e8", "#c08a5c")}
C1, C2, LIME = "#38e0e0", "#ff5cc0", "#b6ff3c"


def neon(c, mode, e=1.25):
    """네온 불빛: 밤에는 제 색, 경보에는 빨강, 꺼지면 어두운 관."""
    if mode == "off":
        return P("dead", "#5a5e88", 0.5, 0.25)
    return K.glow("#ff4a58" if mode == "red" else c, e)


def shell(mode, c):
    wall, side, ceil, trim = P("wall" + mode[:4], c[0], 0.95, 0.04), P("side" + mode[:4], c[1], 0.95, 0.04), P("ceil" + mode[:4], c[2], 0.95, 0.03), P("trim" + mode[:4], c[3], 0.7, 0.12)
    real = mode == "real"
    rings = ((4.3, "#5cb0d8"), (3.7, "#f6ecd2"), (2.9, "#7cc4e0"), (1.6, "#ffd27a")) if real else ((4.3, "#b6ff3c"), (4.0, "#34366a"), (2.9, "#4c4e90"), (1.7, "#34366a"))
    if mode in ("off", "red"):
        rings = ((4.3, "#86b84c"),) + rings[1:]
    fl = K.floor_mat("lg_floor_" + mode, ("#d8a874", "#c89662") if real else ("#4a4c80", "#54568c"), "#a87848" if real else "#383a68", rings, (0.0, 3.6))
    K.grid_mesh("lg_floor", [-X - 0.8, 0, X + 0.8], [YB - 0.8, 6, 14, YF + 0.8], lambda x, y: 0.0, fl)
    sh = K.Shape()
    K.box(sh, -X - 0.8, X + 0.8, YB - 0.8, YB, -0.3, H + 0.6, wall, 0.0)                          # 뒤 벽 (가운데는 빈 벽)
    for s in (-1, 1):                                                                                # 양옆 덧판
        a, b = sorted((s * 3.2, s * (X + 0.02)))
        K.box(sh, a, b, YB - 0.3, YB + 0.28, 0.0, H + 0.1, side, 0.05)
        K.box(sh, a - 0.02, b + 0.02, YB - 0.2, YB + 0.42, 0.0, 0.5, trim, 0.05)
    K.box(sh, -3.2, 3.2, YB - 0.2, YB + 0.16, 0.0, 0.42, trim, 0.04)
    K.link(sh, "lg_backwall")
    sh = K.Shape()
    K.box(sh, -X - 0.8, X + 0.8, YB - 0.8, YF + 0.8, H, H + 0.6, ceil, 0.0)                          # 천장
    for y in (-1.6, 9.0, 14.6, 20.2):
        K.box(sh, -X - 0.1, X + 0.1, y - 0.35, y + 0.35, H - 0.42, H + 0.2, trim, 0.06)
    K.link(sh, "lg_ceiling")
    with K.cut((0.0, YF - 0.3, 0.0), (0.0, -1.0, 0.0)):                                              # 앞 벽: 옷장, 책장
        front_wall(mode, wall, trim, c)
    # 옆벽: 창 구멍이 있는 왼쪽, 문이 있는 오른쪽. 안쪽(+y')을 보게 만들어 돌림. 지역 x = 세계 y - WY
    with K.cut((X - 0.3, 0.0, 0.0), (-1.0, 0.0, 0.0)):
        sh, a0, a1 = K.Shape(), YB - 0.8 - WY, YF + 0.8 - WY
        for x0, x1, z0, z1 in ((a0, -WA, -0.3, H + 0.6), (WA, a1, -0.3, H + 0.6), (-WA, WA, -0.3, WZ0), (-WA, WA, WZ1, H + 0.6)):
            K.box(sh, x0, x1, -0.8, 0.0, z0, z1, wall, 0.0)
        for x0, x1 in ((a0 + 0.8, a1 - 0.8),):
            K.box(sh, x0, x1, -0.1, 0.16, 0.0, 0.5, trim, 0.04)
        q = lambda e: K.rrect(0.0, (WZ0 + WZ1) / 2, WA + e, (WZ1 - WZ0) / 2 + e, 0.35 + max(e, 0.0))           # noqa: E731
        sh.ring(q(0.36), q(-0.06), -0.5, 0.24, trim, 0.06)
        K.box(sh, -0.14, 0.14, -0.42, -0.12, WZ0, WZ1, trim, 0.04)
        K.box(sh, -WA - 1.15, WA + 1.15, -0.1, 0.95, WZ0 - 0.62, WZ0 - 0.32, P("sill" + mode[:4], c[4], 0.7), 0.06)
        K.link(sh, "lg_leftwall", X, WY, math.pi / 2)
        if mode == "real":
            B = K.SB("lg_curtain")
            for s in (-1, 1):
                for k in range(4):
                    yy = WY + s * (WA + 0.75 - 0.44 * k)
                    K.loft(B, [K.oval(X - 0.52, yy, z, 0.20 * r, 0.30 * r, 18) for z, r in ((1.1, 0.8), (1.2, 1.0), (4.0, 0.92), (8.3, 1.0), (8.45, 0.7))], P("curt%d" % (k % 2), ("#ffe0a0", "#ffd488")[k % 2], 0.95, 0.03))
            K.cyl(B, (X - 0.52, WY - WA - 1.2, 8.55), (0, 1, 0), 0.13, 2 * WA + 2.4, P("rod", "#b98a5a", 0.6), sides=16)
            B.build()
    with K.cut((-X + 0.3, 0.0, 0.0), (1.0, 0.0, 0.0)):
        sh = K.Shape()
        K.box(sh, YB - 0.8, YF + 0.8, -0.8, 0.0, -0.3, H + 0.6, wall, 0.0)
        for x0, x1 in ((YB, 1.05), (4.95, YF)):
            K.box(sh, x0, x1, -0.1, 0.16, 0.0, 0.5, trim, 0.04)
        d0, d1 = P("roomdoor" + mode[:4], "#e8a468" if real else "#7a7cc0", 0.7, 0.15), P("roomdoor2" + mode[:4], "#f2c08a" if real else "#8e90d0", 0.7, 0.15)
        q = lambda e, z: K.rrect(3.0, 3.35 + z, 1.55 + e, 3.35 + e, 0.32)                              # noqa: E731
        sh.ring(q(0.34, -0.07), q(0.0, -0.07), -0.2, 0.30, trim, 0.05)
        sh.prism(q(0.02, -0.07), -0.2, 0.12, d0, 0.0)
        for z, b in ((1.95, 1.1), (4.9, 1.25)):
            sh.prism(K.rrect(3.0, z, 1.05, b, 0.25), 0.0, 0.24, d1, 0.06)
        sh.sphere((1.92, 0.36, 3.2), 0.2, P("brass", "#e8bc58", 0.35, 0.45))
        me = sh.done("lg_rightwall")                                                                # 지역 x = 세계 y 가 되게 뒤집음
        me.transform(Matrix(((0, 1, 0, -X), (1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1))))
        me.flip_normals()
        S._link(S.bpy.data.objects.new("lg_rightwall", me))


def front_wall(mode, wall, trim, c):
    """반대쪽(+y) 벽: 큰 옷장, 낮은 책장, 벽 장식. 앞면이 -y 를 봄."""
    sh, real = K.Shape(), mode == "real"
    li, dk = P("fl" + mode[:4], c[4], 0.75), P("fd" + mode[:4], c[5], 0.75)
    K.box(sh, -X - 0.8, X + 0.8, -0.8, 0.0, -0.3, H + 0.6, wall, 0.0)
    K.box(sh, -X, X, -0.1, 0.16, 0.0, 0.5, trim, 0.04)
    K.box(sh, 2.6, 8.0, 0.0, 2.0, 0.0, 7.4, li, 0.1)                                                 # 옷장
    for k, x in enumerate((2.85, 5.38)):
        K.box(sh, x, x + 2.38, 1.8, 2.14, 0.4, 7.1, P("ward" + mode[:4], "#9ed0dc" if real else "#8486c8", 0.75), 0.08)
        sh.sphere((x + (2.05 if k == 0 else 0.33), 2.24, 3.7), 0.17, P("brass", "#e8bc58", 0.35, 0.45))
    K.box(sh, -7.8, -1.4, 0.0, 1.5, 0.0, 0.3, dk, 0.05)                                              # 책장
    for z in (0.3, 2.35):
        for x in (-7.8, -4.75, -1.7):
            K.box(sh, x, x + 0.3, 0.0, 1.46, z, z + 1.8, dk, 0.04)
        K.box(sh, -7.8, -1.4, 0.0, 1.5, z + 1.8, z + 2.05, dk, 0.05)
    K.box(sh, -7.6, -1.6, 0.0, 0.3, 0.2, 4.3, P("fdin" + mode[:4], "#9a6c46" if real else "#30325a", 0.9), 0.0)
    cs = ("#ff7a6a", "#ffd060", "#58c0a8", "#6a9ce8", "#f4a0c0")
    k = 0
    for z in (0.36, 2.41):
        for x0 in (-7.35, -4.3):
            x = x0
            for w, h in ((0.42, 1.35), (0.5, 1.2), (0.4, 1.4), (0.55, 1.1)):
                K.box(sh, x, x + w - 0.04, 0.4, 1.28, z, z + h, P("book%d" % (k % 5), cs[k % 5], 0.85), 0.05)
                x, k = x + w, k + 1 + (k % 3 == 0)
    sh.prism(K.star(-4.6, 7.0, 1.25), 0.0, 0.26, P("dstar", "#ffd23f", 0.8) if real else neon("#ffd23f", mode, 1.1), 0.08)
    ob = K.link(sh, "lg_frontwall", 0.0, YF, math.pi)
    return ob


def lights(mode):
    """불빛 기둥, 천장 고리 등, 네온 그림."""
    real = mode == "real"
    G = K.SB("lg_strips")
    for s, col in ((1, C1), (-1, C2)):
        if real:
            K.cyl(G, (s * 2.95, YB + 0.14, 0.4), (0, 0, 1), 0.16, H - 0.6, P("trimreal", PAL["real"][3], 0.7, 0.12), sides=20)
        else:
            K.cyl(G, (s * 2.95, YB + 0.18, 0.5), (0, 0, 1), 0.13, H - 0.9, neon(col, mode, 1.15), sides=20)
    c = (0.0, 3.7, H - 0.28)
    K.hoop(G, c, (0, 0, 1), 2.5, 0.24, K.glow("#fff0d0", 1.1) if real else neon("#d8ccff", mode, 1.1), 64, 14)
    if not real:                                                                                      # 별과 초승달, 고리 행성 (왼쪽 벽과 오른쪽 벽)
        y = YB + 0.46
        K.tube(G, [(x, y, z) for x, z in K.star(4.55, 8.0, 0.92, 0.52, 0.12)], 0.10, neon("#ffd23f", mode, 1.2), closed=True)
        K.hoop(G, (-4.7, y, 8.05), (0, 1, 0), 0.72, 0.10, neon(C2, mode, 1.2), 40, 12)
        K.tube(G, [(-4.7 + 1.35 * math.cos(t) * math.cos(0.35) - 0.36 * math.sin(t) * math.sin(0.35), y + 0.22, 8.05 + 1.35 * math.cos(t) * math.sin(0.35) + 0.36 * math.sin(t) * math.cos(0.35)) for t in (K.TAU * k / 28 for k in range(28))], 0.075, neon(C1, mode, 1.2), closed=True)
    G.build(shadows=False)


def bed(mode, c):
    real, sh = mode == "real", K.Shape()
    li, dk = P("fl" + mode[:4], c[4], 0.75), P("fd" + mode[:4], c[5], 0.75)
    K.box(sh, 3.1, 8.5, -5.65, -3.38, 0.12, 0.85, dk, 0.1)
    K.box(sh, 8.0, 8.52, -5.7, -3.3, 0.0, 3.0, li, 0.12)                                              # 머리판
    K.box(sh, 2.95, 3.35, -5.7, -3.3, 0.0, 1.25, li, 0.12)
    K.box(sh, 3.36, 8.0, -5.6, -3.42, 0.8, 1.36, P("mattress", "#f6f2ea", 0.95, 0.04), 0.16)
    a, b = ("#ff9a6a", "#ffd890") if real else ("#4a50a0", LIME if mode == "night" else "#90b860")
    K.box(sh, 3.40, 6.55, -5.66, -3.34, 1.0, 1.50, P("quilt" + a[1:], a, 0.95, 0.04), 0.18)               # 이불 (윗면 1.5)
    K.box(sh, 6.2, 6.85, -5.70, -3.30, 0.98, 1.56, P("quilt" + b[1:], b, 0.95, 0.04), 0.2)
    ob = K.link(sh, "lg_bed")
    B = K.SB("lg_pillow")
    K.ball(B, (7.4, -4.5, 1.62), 0.52, 0.92, 0.34, P("pillow", "#fffaf0" if real else "#dcd8f4", 0.95, 0.04), 30, 16)
    if not real:
        K.ball(B, (7.55, -5.1, 2.0), 0.34, 0.42, 0.42, P("cushion", "#ff8cc8", 0.95, 0.04), 24, 14)
    B.build()
    return ob


def shelf(mode, c):
    """침대 위 선반: 밤에는 트로피가 가득(늘 이기는 도시), 진짜 방에는 조개와 배와 화분."""
    real, sh, B = mode == "real", K.Shape(), K.SB("lg_toys")
    dk, y = P("fd" + mode[:4], c[5], 0.75), -5.05
    K.box(sh, 3.5, 8.3, YB + 0.2, -4.45, 5.3, 5.58, P("fl" + mode[:4], c[4], 0.75), 0.06)
    if not real:
        g, g2 = P("gold", "#f4c04c", 0.3, 0.5), P("gold2", "#ffd878", 0.3, 0.5)
        for x, s in ((3.98, 0.9), (4.95, 1.12), (5.95, 0.95), (6.9, 1.1), (7.75, 0.85)):
            K.loft(B, [K.oval(x, y, 5.6 + z * s, r * s, r * s, 26) for z, r in ((0.0, 0.36), (0.22, 0.36), (0.26, 0.28))], P("tbase", "#33355e", 0.6, 0.2))
            K.loft(B, [K.oval(x, y, 5.6 + z * s, r * s, r * s, 26) for z, r in ((0.24, 0.2), (0.4, 0.1), (0.6, 0.1), (0.72, 0.26), (1.0, 0.40), (1.35, 0.44), (1.4, 0.40), (1.36, 0.34))], g)
            for q in (-1, 1):
                K.hoop(B, (x + q * 0.42 * s, y, 5.6 + 1.02 * s), (0, 1, 0), 0.19 * s, 0.065 * s, g2, 22, 10)
    else:
        w, r = P("hull", "#f4ecd8", 0.8), P("hull2", "#e86a5a", 0.8)
        K.loft(B, [K.oval(4.5, y, 5.6 + z, a, b, 28) for z, a, b in ((0.0, 0.5, 0.16), (0.12, 0.62, 0.24), (0.42, 0.82, 0.32), (0.44, 0.74, 0.26))], r)      # 장난감 배
        K.cyl(B, (4.5, y, 6.0), (0, 0, 1), 0.06, 1.5, dk, sides=12)
        K.loft(B, [[(4.56 + u, y + v, z) for u, v in ((0.0, 0.05), (e, 0.05), (e, -0.05), (0.0, -0.05))] for z, e in ((6.25, 0.72), (6.8, 0.42), (7.35, 0.06))], w)
        for k in range(3):                                                                             # 조개와 돌
            K.ball(B, (5.7 + 0.42 * k, y + 0.06 * (k % 2), 5.72 + 0.03 * k), 0.2, 0.18, 0.15, P("shell%d" % k, ("#ffc4b0", "#cfe4ea", "#ffe2a8")[k], 0.8), 18, 10)
        K.loft(B, [K.oval(7.5, y, 5.6 + z, a, a, 26) for z, a in ((0.0, 0.26), (0.5, 0.38), (0.52, 0.42), (0.64, 0.42), (0.65, 0.32))], P("pot", "#e08a60", 0.85))
        for k in range(7):
            a = K.TAU * k / 7
            K.ball(B, (7.5 + 0.26 * math.cos(a), y + 0.2 * math.sin(a), 6.45 + 0.16 * (k % 3)), 0.24, 0.22, 0.3, P("plant%d" % (k % 2), ("#5cb868", "#74c870")[k % 2], 0.95, 0.04), 16, 10)
    K.link(sh, "lg_shelf")
    B.build()


def desk(mode, c):
    real, sh, B, G = mode == "real", K.Shape(), K.SB("lg_desk2"), K.SB("lg_screen")
    li, dk = P("fl" + mode[:4], c[4], 0.75), P("fd" + mode[:4], c[5], 0.75)
    K.box(sh, -8.25, -3.2, -5.68, -3.9, 2.32, 2.6, li, 0.07)
    K.box(sh, -3.62, -3.3, -5.6, -4.0, 0.0, 2.36, dk, 0.05)
    K.box(sh, -8.2, -6.6, -5.6, -4.0, 0.0, 2.36, dk, 0.07)
    for z in (0.18, 1.24):
        K.box(sh, -8.05, -6.75, -4.2, -3.92, z, z + 0.94, li, 0.06)
        sh.sphere((-7.4, -3.86, z + 0.5), 0.12, P("brass", "#e8bc58", 0.35, 0.45))
    mx, mz, my = -5.35, 4.5, -5.15
    if not real:
        body = P("monitor", "#24264a", 0.5, 0.3)
        sh.prism(K.rrect(mx, mz, 1.98, 1.32, 0.22), my - 0.16, my + 0.16, body, 0.07)
        K.box(sh, mx - 0.22, mx + 0.22, my - 0.3, my - 0.05, 2.6, 4.0, body, 0.05)
        K.box(sh, mx - 0.85, mx + 0.85, my - 0.45, my + 0.45, 2.56, 2.76, body, 0.06)
        scr = {"night": K.glow("#3a4cc8", 0.95), "red": K.glow("#ff3b4e", 1.05), "off": P("scroff", "#1c2040", 0.3, 0.4)}[mode]
        sh.prism(K.rrect(mx, mz, 1.8, 1.14, 0.14), my + 0.05, my + 0.21, scr, 0.0)
        y0, y1 = my + 0.15, my + 0.27
        if mode == "night":                                                                             # 게임 화면: 언덕, 달, 별
            sh.prism([(mx - 1.7, mz - 1.04)] + [(mx + 1.7, mz - 1.04)] + [(mx + u, mz - 0.35 + 0.28 * math.sin(2.3 * u + 0.6)) for u in (1.7 - 3.4 * i / 16 for i in range(17))], y0, y1, K.glow("#38d8b8", 0.95), 0.0)
            sh.prism([(mx + 0.95 + 0.38 * math.cos(K.TAU * i / 28), mz + 0.52 + 0.38 * math.sin(K.TAU * i / 28)) for i in range(28)], y0, y1, K.glow("#ffe27a", 1.0), 0.0)
            sh.prism(K.star(mx - 0.75, mz + 0.42, 0.42), y0, y1, K.glow(LIME, 1.0), 0.0)
        elif mode == "red":                                                                              # 큰 느낌표
            w = K.glow("#fff0e8", 1.05)
            sh.prism([(mx - 0.13, mz - 0.22), (mx + 0.13, mz - 0.22), (mx + 0.24, mz + 0.82), (mx - 0.24, mz + 0.82)], y0, y1, w, 0.0)
            sh.prism([(mx + 0.2 * math.cos(K.TAU * i / 24), mz - 0.62 + 0.2 * math.sin(K.TAU * i / 24)) for i in range(24)], y0, y1, w, 0.0)
        K.box(sh, mx - 1.0, mx + 0.75, -4.55, -4.08, 2.56, 2.74, P("keyb", "#34366a", 0.6, 0.2), 0.05)
        K.box(sh, mx - 0.88, mx + 0.63, -4.46, -4.17, 2.6, 2.80, neon(LIME, mode, 0.9), 0.04)
        K.box(sh, -8.1, -7.5, -5.5, -4.2, 2.6, 4.3, P("pcbox", "#34366a", 0.6, 0.2), 0.08)               # 본체와 불빛
        sh.ring([(-7.8 + 0.23 * math.cos(K.TAU * i / 28), 3.65 + 0.23 * math.sin(K.TAU * i / 28)) for i in range(28)], [(-7.8 + 0.12 * math.cos(K.TAU * i / 28), 3.65 + 0.12 * math.sin(K.TAU * i / 28)) for i in range(28)], -4.3, -4.13, neon(C1, mode, 1.1), 0.0)
        K.cyl(B, (-3.75, -4.7, 2.6), (0, 0, 1), 0.2, 0.55, P("mug", LIME if mode == "night" else "#90b860", 0.6, 0.2), sides=24)
    else:
        for k, (w, h, col) in enumerate(((1.5, 0.26, "#6a9ce8"), (1.35, 0.24, "#ffd060"), (1.42, 0.28, "#ff7a6a"))):  # 쌓인 책
            z = 2.6 + (0.0, 0.26, 0.50)[k]
            K.box(sh, -4.9 + 0.06 * k, -4.9 + 0.06 * k + w, -5.4, -4.5, z, z + h - 0.01, P("rb%d" % k, col, 0.85), 0.05)
        K.box(sh, -6.75, -5.35, -4.95, -4.05, 2.58, 2.70, P("note", "#fff6dc", 0.9), 0.03)                 # 공책과 필통
        K.loft(B, [K.oval(-7.6, -4.9, 2.6 + z, a, a, 26) for z, a in ((0.0, 0.42), (0.12, 0.42), (0.16, 0.12))], P("lampb", "#58b0a8", 0.6, 0.2))
        K.cyl(B, (-7.6, -4.9, 2.7), (0.22, 0.1, 1.0), 0.09, 1.7, P("lampb", "#58b0a8", 0.6, 0.2), sides=14)
        K.loft(B, [K.oval(-7.2, -4.72, z, a, a, 28) for z, a in ((4.0, 0.62), (4.04, 0.66), (4.62, 0.30), (4.72, 0.16))], P("lampb", "#58b0a8", 0.6, 0.2))
        K.cyl(B, (-3.75, -4.7, 2.6), (0, 0, 1), 0.24, 0.6, P("cup", "#fff0d8", 0.8), sides=24)
        for k, col in enumerate(("#ffd23f", "#ff7a6a", "#5aa8e0")):                                        # 컵에 꽂힌 크레파스
            K.cyl(B, (-3.75 + 0.1 * (k - 1), -4.7 + 0.05 * (k % 2), 2.7), (0.12 * (k - 1), 0.05, 1.0), 0.075, 0.95, P("cray%d" % k, col, 0.85), sides=14)
        family(sh)
    K.link(sh, "lg_desk")
    B.build()
    G.build()
    chair(mode, c)


def family(sh):
    """진짜 방 벽의 가족 그림: 크레파스로 그린 듯한 굵은 색 덩이 (글자 없음)."""
    cx, cz, y = -5.35, 6.1, YB + 0.28
    sh.prism(K.rrect(cx, cz, 1.95, 1.42, 0.14), y - 0.1, y + 0.16, P("frame2", "#b9845a", 0.75), 0.06)
    sh.prism(K.rrect(cx, cz, 1.68, 1.16, 0.08), y, y + 0.23, P("paper", "#fffaf0", 0.95, 0.03), 0.0)
    a, b = y + 0.12, y + 0.29
    disc = lambda x, z, r, q=22: [(cx + x + r * math.cos(K.TAU * i / q), cz + z + r * math.sin(K.TAU * i / q)) for i in range(q)]          # noqa: E731
    sh.prism([(cx - 1.55, cz - 1.05), (cx + 1.55, cz - 1.05), (cx + 1.55, cz - 0.70), (cx + 0.4, cz - 0.62), (cx - 0.6, cz - 0.72), (cx - 1.55, cz - 0.64)], a, b, P("cg", "#7ccc6c", 0.95), 0.0)
    sh.prism(disc(1.2, 0.72, 0.28), a, b, P("cs", "#ffb83c", 0.95), 0.0)
    for x, h, r, body, hair in ((-0.95, 0.62, 0.25, "#e8a878", "#7a6478"), (-0.05, 0.5, 0.23, "#a8d84c", "#b9a2e8"), (0.75, 0.3, 0.2, "#ffd23f", "#b9a2e8")):   # 엄마, 지한, 루아
        n = body[1:]
        sh.prism([(cx + x - 0.27, cz - 0.62), (cx + x + 0.27, cz - 0.62), (cx + x + 0.15, cz - 0.62 + h), (cx + x - 0.15, cz - 0.62 + h)], a + 0.05, b + 0.05, P("cb" + n, body, 0.95), 0.0)
        z = -0.62 + h + r * 0.8
        sh.prism(disc(x, z + 0.07, r + 0.07), a + 0.05, b + 0.045, P("ch" + hair[1:], hair, 0.95), 0.0)
        sh.prism(disc(x, z - 0.04, r * 0.82), a + 0.1, b + 0.09, P("cf", "#ffdcb8", 0.95), 0.0)


def chair(mode, c):
    x, y, yaw = -6.1, -2.4, 2.72
    sh, B = K.Shape(), K.SB("lg_chair2")
    if mode == "real":
        a, b = P("chairw", "#c08a5c", 0.75), P("chairc", "#6ab8c8", 0.9, 0.05)
    else:
        a, b = P("chaird", "#2e3058", 0.7, 0.15), P("chairl", LIME if mode == "night" else "#90b860", 0.8, 0.1)
    K.box(sh, -0.92, 0.92, -0.85, 0.9, 1.3, 1.68, a, 0.12)
    K.box(sh, -0.62, 0.62, -0.6, 0.94, 1.4, 1.76, b, 0.1)
    sh.prism(K.rrect(0.0, 3.05, 0.86, 1.32, 0.34), -1.12, -0.78, a, 0.1)
    sh.prism(K.rrect(0.0, 3.05, 0.5, 0.96, 0.24), -0.95, -0.70, b, 0.06)
    K.cyl(B, (0, 0, 0.3), (0, 0, 1), 0.15, 1.1, a, sides=18)
    for k in range(5):
        t = K.TAU * k / 5 + 0.3
        K.cyl(B, (0, 0, 0.36), (math.cos(t), math.sin(t), -0.16), 0.12, 0.95, a, sides=14, r1=0.09)
        K.ball(B, (0.95 * math.cos(t), 0.95 * math.sin(t), 0.17), 0.17, 0.17, 0.17, a, 18, 10)
    K.link(sh, "lg_chair", x, y, yaw)
    for o in B.build():
        o.location, o.rotation_euler = (x, y, 0), (0, 0, yaw)


def beanbag(mode):
    B = K.SB("lg_bean")
    m = P("bean" + mode[:4], "#ff9a7a" if mode == "real" else "#7a6cd0", 0.95, 0.04)
    x, y = 6.9, 9.8
    K.loft(B, [K.rnd(x + 0.22 * z, y, z, r, 36, (0.4, 1.0), 0.03) for z, r in ((0.0, 1.15), (0.12, 1.32), (0.5, 1.42), (1.0, 1.25), (1.5, 0.92), (1.95, 0.55), (2.15, 0.25), (2.2, 0.02))], m)
    B.build()


def city(mode, rng):
    """창밖 네온 도시 (창 앞에서 볼 때의 지역 좌표: x 오른쪽, -y 가 먼 쪽). 큼직한 창과 간판 그림만."""
    sh, G = K.Shape(), K.Shape()
    night = {"night": ("#4a44a0", "#3c3a8c", "#5a4cac"), "red": ("#54204a", "#441a40", "#642850"), "off": ("#22306c", "#1c285c", "#2a3a7c")}[mode]
    cols = (C1, C2, "#ffd23f", LIME, "#8c7cff")
    k = 0
    for d, xs in ((26.0, (-34, -23, -11.5, 0.5, 13, 25, 36)), (46.0, (-52, -37, -21, -6, 10, 27, 43, 58)), (78.0, (-80, -58, -34, -10, 14, 40, 66, 90))):
        for x in xs:
            w, h = rng.uniform(3.8, 5.0) * (d / 26.0) ** 0.7, rng.uniform(4.0, 11.0) + (d - 26.0) * 0.22
            if d == 26.0:
                h = rng.uniform(0.5, 6.5)
            b = P("tower%s%d" % (mode, k % 3), night[k % 3], 0.8, 0.1)
            K.box(sh, x - w, x + w, -d - 6.0, -d, -30.0, h, b, 0.3)
            K.box(sh, x - w * 0.55, x + w * 0.55, -d - 5.0, -d - 1.0, h - 0.2, h + 0.09 * d, b, 0.25)
            c = cols[k % 5]
            t = k % 3
            if t == 0 or d < 30 and t == 2:                                                                                  # 큰 창 네 개
                for i in range(2):
                    for j in range(3):
                        u, v = x + (i - 0.5) * w * 0.86, h - (0.55 + j * 0.95) * w * 0.8
                        G.prism(K.rrect(u, v, w * 0.27, w * 0.24, w * 0.06), -d - 0.2, -d + 0.35, neon("#ffd890" if (i + j + k) % 2 else c, mode, 0.95), 0.0)
            elif t == 1:                                                                                # 세로 불빛 띠와 별 간판
                for s in (-1, 1):
                    K.box(G, x + s * w * 0.72 - 0.09 * w, x + s * w * 0.72 + 0.09 * w, -d - 0.2, -d + 0.35, h - 3.4 * w, h - 0.35 * w, neon(c, mode, 1.05), 0.0)
                G.prism(K.star(x, h - 1.15 * w, w * 0.48), -d - 0.2, -d + 0.4, neon(cols[(k + 2) % 5], mode, 1.05), 0.0)
            else:                                                                                       # 가로 띠
                for j in range(3):
                    K.box(G, x - w * 0.7, x + w * 0.7, -d - 0.2, -d + 0.35, h - (0.6 + 0.85 * j) * w - 0.13 * w, h - (0.6 + 0.85 * j) * w + 0.13 * w, neon(cols[(k + j) % 5], mode, 0.95), 0.0)
            K.box(G, x - w * 1.05, x + w * 1.05, -d - 0.3, -d + 0.45, h - 0.16 * w, h + 0.02 * w, neon(cols[(k + 3) % 5], mode, 0.95), 0.0)
            k += 1
    for q, n in ((sh, "lg_city"), (G, "lg_cityneon")):
        ob = K.link(q, n, X, WY, math.pi / 2)
        ob.visible_shadow = False


def seaside(rng):
    """진짜 집의 창밖: 작은 바닷가 도시와 아침 바다."""
    sh, B = K.Shape(), K.SB("lg_seaside")
    sea = K.grid_mesh("lg_sea", K.steps((60, 700, 80)), K.steps((-600, 600, 100)), lambda x, y: -9.0, P("sea", "#5cc0dc", 0.6, 0.2))
    sea.visible_shadow = False
    K.grid_mesh("lg_shore", [9.6, 30, 62], K.steps((-120, 120, 12)), lambda x, y: -8.6, P("shore", "#f2dca4", 0.95, 0.03)).visible_shadow = False
    RF, WL = ("#f08a68", "#5ca8c8", "#ffc85c", "#7cc49a", "#e88aa0"), ("#fff6e4", "#fdeccc", "#eef4f2")
    k = 0
    for d, xs in ((22.0, (-27, -18, -8.5, 1.0, 10, 19, 28)), (36.0, (-42, -31, -20, -9, 3, 14, 25, 37))):
        for x in xs:
            w, h = rng.uniform(2.6, 3.4), rng.uniform(-2.6, 0.2) - (1.2 if d > 30 else 0.0)
            K.box(sh, x - w, x + w, -d - 5.0, -d, -9.0, h, P("hw%d" % (k % 3), WL[k % 3], 0.95, 0.03), 0.1)
            sh.prism([(x - w - 0.5, h - 0.05), (x + w + 0.5, h - 0.05), (x, h + 0.75 * w)], -d - 5.5, -d + 0.5, P("hr%d" % (k % 5), RF[k % 5], 0.85), 0.1)
            for s in (-1, 1):
                sh.prism(K.rrect(x + s * w * 0.48, h - 1.7, w * 0.24, 0.72, 0.12), -d - 0.2, -d + 0.2, P("hg", "#8ccce4", 0.4, 0.3), 0.0)
            k += 1
    ob = K.link(sh, "lg_town", X, WY, math.pi / 2)
    ob.visible_shadow = False
    lh = (X + 74.0, WY + 16.0)                                                                       # 등대와 배
    K.loft(B, [K.oval(lh[0], lh[1], z, r, r, 26) for z, r in ((-9.0, 9.0), (-7.4, 7.0), (-6.6, 3.0))], P("rockr", "#a8a498", 0.95, 0.03))
    for i in range(4):
        K.loft(B, [K.oval(lh[0], lh[1], -7.0 + 3.4 * i + z, r - 0.18 * i, r - 0.18 * i, 26) for z, r in ((0.0, 2.1), (3.4, 1.92))], P("lh%d" % (i % 2), ("#fff8ec", "#f07860")[i % 2], 0.85))
    K.loft(B, [K.oval(lh[0], lh[1], 6.6 + z, r, r, 26) for z, r in ((0.0, 2.0), (0.4, 2.0), (0.42, 1.0), (2.2, 1.0), (2.25, 1.6), (3.6, 0.1))], P("lhtop", "#5c88a8", 0.8))
    for x, y, s in ((92, -22, 1.0), (120, 2, 1.2)):
        K.loft(B, [K.oval(X + x, WY + y, -9.0 + z * s, a * s, b * s, 24) for z, a, b in ((0.0, 1.0, 3.0), (1.6, 1.5, 4.2), (1.7, 1.3, 3.9))], P("boat", "#fffaf0", 0.85))
        K.loft(B, [[(X + x + u, WY + y + v * s, -7.2 * 1.0 + z * s) for u, v in ((0.2, 0.0), (0.2, q), (-0.2, q), (-0.2, 0.0))] for z, q in ((0.6, 3.4), (4.0, 1.8), (7.5, 0.1))], P("sail", "#ffb87c", 0.9))
    for o in B.build():
        o.visible_shadow = False
    cm, C = K.cloud_mat("lg_cl_real", "#ffffff", "#e8eef0"), K.SB("lg_clouds")
    for y, z, s in ((-170, 150, 34), (60, 210, 40), (280, 130, 34)):
        for u, v, q in ((0, 0.3, 1.0), (-1.05, 0.1, 0.74), (1.1, 0.12, 0.78), (0.5, 0.65, 0.7)):
            K.ball(C, (600, y + u * s, z + v * s), q * s * 0.6, q * s, q * s * 0.75, cm, 30, 16)
    C.build(shadows=False)


def stars(rng):
    """불 꺼진 뒤 창밖에 보이는 큰 별과 달."""
    G = K.SB("lg_heaven")
    K.ball(G, (800.0, 150.0, 250.0), 6.0, 46.0, 46.0, K.sky_glow("lg_moon", "#fff4d0", 1.05), 48, 24)
    m, pts = K.sky_glow("lg_star", "#fff4d8", 1.4), []
    while len(pts) < 46:
        a, e = rng.uniform(-0.95, 0.95), rng.uniform(0.14, 0.75)
        p = (820 * math.cos(e) * math.cos(a), 820 * math.cos(e) * math.sin(a), 820 * math.sin(e))
        if math.dist(p, (800, 150, 250)) < 110 or any(math.dist(p, q) < 70 for q in pts):
            continue
        pts.append(p)
        r = rng.choice((5.0, 6.5, 8.5))
        K.ball(G, p, r, r, r, m, 16, 10)
    G.build(shadows=False)


def build(rng, lk):
    rng = random.Random(3501)
    mode = lk.get("room", "night")
    c = PAL["real" if mode == "real" else "night"]
    shell(mode, c)
    lights(mode)
    bed(mode, c)
    shelf(mode, c)
    desk(mode, c)
    beanbag(mode)
    if mode == "real":
        seaside(rng)
    else:
        city(mode, rng)
    if mode == "off":
        stars(rng)
    # ---------------- 빛: 얼굴은 늘 자연스러운 살색 (앞은 따뜻한 흰빛, 색 불빛은 옆과 뒤에서만)
    key = {"night": ("#fff0e2", 900.0), "red": ("#ffe6da", 820.0), "off": ("#dfe6ff", 420.0), "real": ("#fff4e2", 620.0)}[mode]
    L = K.KC.light((2.6, 13.0, 9.4), key[0], key[1], 1.6)
    L.data.use_shadow = True
    side = {"night": (("#7cc8f0", 170.0), (C2, 240.0), ("#b07cff", 520.0)), "red": (("#ff5060", 260.0), ("#ff5060", 260.0), ("#ff4058", 620.0)),
            "off": (("#8ca8ff", 60.0), ("#8ca8ff", 60.0), ("#a4bcff", 260.0)), "real": (("#ffffff", 60.0), ("#ffffff", 60.0), ("#fff0cc", 320.0))}[mode]
    K.lamp((3.4, -4.2, 6.2), side[0][0], side[0][1], 1.2)
    K.lamp((-3.4, -4.2, 6.2), side[1][0], side[1][1], 1.2)
    K.lamp((7.4, WY, 5.2), side[2][0], side[2][1], 1.8)
    if mode == "off":
        K.lamp((0.0, -4.4, 4.2), "#ffd76a", 260.0, 1.0)                                                # 버튼 빛
    if mode in ("night", "real"):
        K.lamp((6.6, -3.6, 4.4), "#ffc890", 150.0 if mode == "night" else 40.0, 0.9)                    # 침대맡 따뜻한 빛
    if mode in ("night", "red"):
        K.lamp((-5.3, -3.4, 4.6), "#6c8cff" if mode == "night" else "#ff5060", 120.0, 0.8)
    K.front_fill(*{"night": ("#fff0e4", 0.62), "red": ("#fff0e8", 0.60), "off": ("#f4ecf0", 0.56), "real": ("#fff6e8", 0.46)}[mode])
