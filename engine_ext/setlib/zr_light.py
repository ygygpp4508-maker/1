# -*- coding: utf-8 -*-
"""zr_light: 37편 등대 꼭대기 방 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0)
- 둥근 방: 가운데 (0, 8.2), 반지름 14.5. 벽 높이 10.6, 천장은 가운데로 갈수록 높은 고깔(가운데 13.4).
- 뒤 가운데 둥근 창: 가운데 (0, -6.3), z 5.5, 반지름 3. 밖은 바다와 하늘.
- 화면 왼쪽 침대 x 5.0..7.7, y -3.9..2.0 (이불 윗면 z 1.75, 베개는 뒤쪽). 화면 오른쪽 책장 (-6.0, -3.5), 난로 (-6.6, 0.9).
- 앞 무대 [-5..5, -3..14] 비어 있음. 룩 +table: (0, 1) 둥근 나무 탁자 (폭 4, 깊이 2, 윗면 z 2.2).
룩: zr_light_night / zr_light_flash.
"""
import math

import zr_kitb as K

P, TAU = K.P, K.TAU
CY, R, H, TIP = 8.2, 14.5, 10.6, 13.4
WZ, WR = 5.5, 3.0


def yw(x, r=R):
    return CY - math.sqrt(r * r - x * x)


def stone_mat(day):
    """큰 돌벽: 돌마다 조금씩 다른 색, 굵고 부드러운 줄눈 (모두 색만)."""
    n = K.Nodes("zr_stone_%d" % day, 0.92, 0.06)
    m = n.math
    u = m("MULTIPLY", m("ARCTAN2", n.x, m("SUBTRACT", CY, n.y)), R)
    v = m("DIVIDE", n.z, 1.52)
    row = m("FLOOR", v)
    w = m("ADD", m("DIVIDE", u, 3.1), m("MULTIPLY", m("FLOORED_MODULO", row, 2.0), 0.5))
    k = m("FLOORED_MODULO", m("ADD", m("MULTIPLY", m("FLOOR", w), 3.0), m("MULTIPLY", row, 2.0)), 5.0)
    c = ("#e6d6c4", "#dac8b8", "#eee0cc") if day else ("#c4ae9c", "#b6a092", "#d0baa4")
    col = n.mix(m("GREATER_THAN", k, 1.5), c[0], c[1])
    col = n.mix(m("GREATER_THAN", k, 3.5), col, c[2])
    for q, s in ((v, 1.52), (w, 3.1)):
        f = m("ABSOLUTE", m("SUBTRACT", m("FLOORED_MODULO", q, 1.0), 0.5))
        col = n.mix(K.ramp01(n, f, 0.5 - 0.11 / s, 0.5 - 0.04 / s), col, "#bca898" if day else "#94807c")
    return n.done(col)


def wall(mat):
    """둥근 벽 한 겹 + 창 구멍. 뒤쪽 조각은 네모를 창 둘레 고리로 메움. 앞쪽 절반은 카메라가 밖에 있으면 숨김."""
    q = 4.4
    a0 = math.asin(q / R)
    arc = lambda a, z: (R * math.sin(a), CY - R * math.cos(a), z)                       # noqa: E731
    obs = [K.surface("zr_wall_s%d" % i, [[arc(a0 + (b - a0) * k / 40, z) if s > 0 else arc(-(a0 + (b - a0) * k / 40), z) for k in range(41)] for z in (-0.2, 3.0, 7.0, H + 0.2)], mat, False)
           for i, (s, b) in enumerate(((1, 2.0), (-1, 2.0)))]
    N, z0, z1 = 96, -0.2, H + 0.2
    rows = []
    for t in (0.0, 0.25, 0.5, 0.75, 1.0):
        row = []
        for j in range(N):
            a = TAU * j / N
            cx, cz = WR * math.cos(a), WZ + WR * math.sin(a)
            dx, dz = math.cos(a), math.sin(a)
            g = min(q / abs(dx) if abs(dx) > 1e-9 else 1e9, ((z1 - WZ) if dz > 0 else (WZ - z0)) / abs(dz) if abs(dz) > 1e-9 else 1e9)
            x, z = cx + (dx * g - cx) * t, cz + (WZ + dz * g - cz) * t
            row.append((x, yw(x), z))
        rows.append(row)
    obs.append(K.surface("zr_wall_w", rows, mat))
    for sx in (-1, 1):                                                                 # 네모의 네 귀퉁이 메움
        for zc in (z0, z1):
            sg = 1 if zc > WZ else -1
            pa = [p for p in rows[-1] if p[0] * sx >= 0 and (p[2] - WZ) * sg >= 0]
            pa.sort(key=lambda p: math.atan2(abs(p[2] - WZ), abs(p[0])))
            c = (sx * q, yw(q), zc)
            K.surface("zr_wall_c", [pa, [c] * len(pa)], mat, False)
    with K.K.cut((0.0, CY + R - 0.6, 0.0), (0.0, -1.0, 0.0)):
        f = K.surface("zr_wall_f", [[arc(2.0 + (TAU - 4.0) * k / 40, z) for k in range(41)] for z in (-0.2, H + 0.2)], mat, False)
    obs.append(f)
    for o in obs:
        o.visible_shadow = False


def outside(mode):
    """창밖: 바다, 달이나 해, 별이나 구름 (먼 그림)."""
    day = mode == "flash"
    n = K.Nodes("zr_wsea_" + mode, 0.9, 0.0)
    t = K.ramp01(n, n.y, -900.0, -60.0)
    c = ("#bfeaf8", "#62c0e8") if day else ("#3e5aa4", "#1e2e6c")
    col = n.mix(t, c[0], c[1])
    n.nt.links.new(col, n.b.inputs["Emission Color"])
    n.b.inputs["Emission Strength"].default_value = 0.55
    o = K.grid_mesh("zr_wsea", [-1500, 0, 1500], [-2000, -900, -300, -60, -9], lambda x, y: -30.0, n.done(col))
    o.visible_shadow = False
    B = K.SB("zr_wsky")
    mx, mz, mr = -56.0, 80.0, 18.0                                                    # 방 가운데 카메라에서 창 오른쪽 위에 보임
    if day:
        K.ball(B, (mx, -900, mz), mr * 1.15, 4, mr * 1.15, K.sky_glow("zr_wsun", "#fff2b4", 1.5), 64, 32)
        import random
        rng = random.Random(371)
        cm = K.cloud_mat("zr_wcl", "#ffffff", "#cfe8f6")
        for x, z, s in ((78, 62, 17), (-112, 46, 15), (30, 170, 18), (190, 120, 24), (-220, 130, 26)):
            K.cloud(B, x, -860, z, s, cm, rng)
    else:
        K.ball(B, (mx, -900, mz), mr, 4, mr, K.sky_glow("zr_wmoon", "#fff4cc", 1.1), 64, 32)
        st = K.sky_glow("zr_wstar", "#fff0c0", 1.3)
        for x, z, r in ((62, 110, 6), (14, 92, 5), (92, 62, 5), (26, 160, 7), (-104, 66, 5), (-128, 140, 6), (118, 168, 6), (-50, 120, 5), (190, 100, 6), (-200, 90, 6)):
            K.ball(B, (x, -890, z), r * 0.8, 2, r * 0.8, st, 20, 12)
        glit = K.sky_glow("zr_wglit", "#b8c4e8", 0.75)                                    # 바다 위 굵은 달빛 띠 셋
        for y, w in ((-560, 26), (-380, 15), (-270, 8.5)):
            x = mx * (18 - y) / 918.0
            K.ball(B, (x, y, -29.6), w, w * 0.62, 0.3, glit, 40, 8)
    B.build(shadows=False)


def window(wood, brass):
    y = yw(0)
    K.ring("zr_window", [[(r * math.cos(TAU * j / 64), yw(r * math.cos(TAU * j / 64)) + d, WZ + r * math.sin(TAU * j / 64)) for j in range(64)] for r, d in
               ((WR - 0.12, -1.0), (WR - 0.12, 0.32), (WR - 0.04, 0.42), (WR + 0.46, 0.42), (WR + 0.56, 0.32), (WR + 0.56, -0.2))], wood)
    K.ring("zr_windowb", [[(r * math.cos(TAU * j / 64), yw(r * math.cos(TAU * j / 64)) + d, WZ + r * math.sin(TAU * j / 64)) for j in range(64)] for r, d in
               ((WR + 0.1, 0.38), (WR + 0.12, 0.5), (WR + 0.3, 0.5), (WR + 0.32, 0.38))], brass)
    sh = K.Shape()
    K.box(sh, -0.13, 0.13, y - 0.3, y - 0.04, WZ - WR, WZ + WR, wood, 0.05)
    K.box(sh, -WR, WR, y - 0.24, y - 0.1, WZ - 0.13, WZ + 0.13, wood, 0.05)
    K.link(sh, "zr_wbar").visible_shadow = False


def bed(wood, day):
    sh = K.Shape()
    x0, x1, y0, y1 = 5.0, 7.7, -3.9, 2.0
    K.box(sh, x0, x1, y0, y0 + 0.35, 0.0, 3.5, wood, 0.12)                                 # 머리판(뒤), 발판(앞)
    K.box(sh, x0, x1, y1 - 0.35, y1, 0.0, 2.1, wood, 0.12)
    K.box(sh, x0 + 0.08, x1 - 0.08, y0 + 0.2, y1 - 0.2, 0.45, 1.05, wood, 0.05)
    K.box(sh, x0 + 0.16, x1 - 0.16, y0 + 0.38, y1 - 0.4, 0.95, 1.52, P("sheet", "#fff4e0", 0.9, 0.04), 0.18)
    K.link(sh, "zr_bed")
    cx = (x0 + x1) / 2
    B = K.SB("zr_quilt")
    q = P("quilt", "#5c86c8", 0.92, 0.05)
    K.stone(B, (cx, y1 - 2.15, 1.27), 1.36, 1.72, 0.48, q, 0.32, 0.0, 40, 18)              # 통통한 이불, 접힌 깃, 베개
    K.stone(B, (cx, y1 - 3.72, 1.42), 1.38, 0.36, 0.42, P("quilt2", "#ffe2a8", 0.92, 0.05), 0.4, 0.0, 40, 16)
    K.stone(B, (cx, y0 + 1.1, 1.78), 0.98, 0.52, 0.34, P("pillow", "#fffaf0", 0.92, 0.04), 0.55, 0.0, 36, 16)
    B.build()


def bookshelf(wood, wood2):
    sh = K.Shape()
    w, h, d = 1.35, 6.4, 1.15                                                             # 반폭, 높이, 깊이 (앞 = 지역 +y)
    K.box(sh, -w + 0.05, w - 0.05, -0.02, 0.2, 0.05, h - 0.05, wood2, 0.0)
    for s in (-1, 1):
        K.box(sh, s * w - 0.13, s * w + 0.13, 0.0, d, 0.0, h - 0.1, wood, 0.05)
    for z in (0.35, 2.3, 4.2, h):
        K.box(sh, -w - (0.2 if z == h else 0.0), w + (0.2 if z == h else 0.0), 0.04, d + (0.12 if z == h else -0.06), z - 0.22, z, wood, 0.05)
    cols = ("#e87a64", "#5c9cc4", "#f0c060", "#7cb088", "#b48ac4", "#f4e0bc")
    for z, items in ((0.35, ((-0.98, 0.36, 1.35, 1), (-0.58, 0.32, 1.15, 2), (-0.2, 0.36, 1.42, 4), (0.62, 0.4, 0.95, 5))),
                     (2.3, ((-0.98, 0.36, 1.3, 0), (0.24, 0.34, 1.2, 3), (0.62, 0.34, 1.38, 1), (0.98, 0.32, 1.1, 2))),
                     (4.2, ((-0.98, 0.34, 1.35, 3), (-0.6, 0.34, 1.5, 0), (-0.22, 0.34, 1.2, 5)))):
        for x, bw, bh, c in items:
            K.box(sh, x - bw / 2 + 0.02, x + bw / 2 - 0.02, 0.24, 0.92, z - 0.03, z + bh, P("book%d" % c, cols[c], 0.8), 0.05)
    K.link(sh, "zr_shelf", (-6.0, -3.75, 0.0), math.radians(-32))


def stove(day):
    x, y = -6.6, 0.9
    B = K.SB("zr_stove")
    iron, lt = P("iron", "#5a5470", 0.55, 0.3), P("iron2", "#77708c", 0.5, 0.32)
    K.loft(B, [K.oval(x, y, z, r, r, 40) for z, r in ((0.5, 0.5), (0.52, 0.9), (0.9, 1.12), (1.7, 1.2), (2.4, 1.02), (2.7, 0.86), (2.72, 0.4))], iron)
    for z, r in ((0.62, 1.04), (2.5, 1.06)):
        K.loft(B, [K.oval(x, y, z + q, k, k, 40) for q, k in ((-0.1, r - 0.1), (-0.08, r + 0.04), (0.08, r + 0.04), (0.1, r - 0.1))], lt)
    for k in range(3):
        a = TAU * k / 3 + 0.5
        K.capsule(B, (x + 0.7 * math.cos(a), y + 0.7 * math.sin(a), 0.65), (x + 0.95 * math.cos(a), y + 0.95 * math.sin(a), 0.12), 0.14, iron, 14)
    K.loft(B, [K.oval(x, y - 0.2, z, 0.34, 0.34, 26) for z in (2.6, 11.9)], iron)
    K.loft(B, [K.oval(x, y - 0.2, 6.0 + q, k, k, 26) for q, k in ((-0.16, 0.3), (-0.14, 0.46), (0.14, 0.46), (0.16, 0.3))], lt)
    B.build()
    sh = K.Shape()                                                                        # 앞 불구멍 (방 가운데를 봄)
    sh.prism(K.rrect(0, 1.5, 1.24, 1.0, 0.3), 0.8, 1.3, lt, 0.05)
    sh.prism(K.rrect(0, 1.5, 0.9, 0.66, 0.2), 1.0, 1.36, K.glow("#ffb050", 1.15) if not day else K.glow("#ffb868", 0.9), 0.0)
    K.link(sh, "zr_stovef", (x, y, 0), math.radians(-42))


def table(wood, wood2):
    B = K.SB("zr_table")
    K.loft(B, [K.oval(0, 1, z, a, b, 56) for z, a, b in ((1.92, 1.4, 0.55), (1.92, 1.9, 0.92), (1.98, 2.0, 1.0), (2.14, 2.0, 1.0), (2.2, 1.94, 0.95), (2.2, 0.02, 0.02))], wood)
    K.loft(B, [K.oval(0, 1, z, r, r, 30) for z, r in ((0.2, 0.5), (0.5, 0.34), (1.0, 0.3), (1.6, 0.4), (1.96, 0.7))], wood2)
    for sx, sy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        K.capsule(B, (0.12 * sx, 1 + 0.08 * sy, 0.45), (1.05 * sx, 1 + 0.5 * sy, 0.16), 0.15, wood2, 16)
    B.build()


def build(rng, lk):
    mode = lk.get("zr", "night")
    day = mode == "flash"
    wood, wood2, brass = P("wood", "#a8744c", 0.75, 0.16), P("wood2", "#8a5c40", 0.8, 0.12), P("brass", "#d8a850", 0.4, 0.45)
    fl = K.K.rug_floor("zr_lfloor_" + mode, ("#d0a070", "#c49264", "#d8aa7a") if day else ("#a87850", "#9c6c48", "#b0805a"), 1.7, (0.0, 2.6), ((3.7, "#e88a74"), (3.3, "#fff0d4"), (2.6, "#6c9ccc")), 0.7)
    K.surface("zr_lfloor", [[(r * math.sin(TAU * j / 72), CY - r * math.cos(TAU * j / 72), 0.0) for j in range(72)] for r in (R + 0.5, 7.0, 0.01)], fl, True, False)
    wall(stone_mat(int(day)))
    outside(mode)
    window(wood, brass)
    # ---------------- 천장: 고깔 + 굵은 들보
    ce = P("lceil%d" % day, "#e2c8a8" if day else "#b08c74", 0.92, 0.04)
    obs = [K.surface("zr_lceil", [[(r * math.sin(TAU * j / 72), CY - r * math.cos(TAU * j / 72), z) for j in range(72)] for r, z in ((R + 0.4, H - 0.1), (0.01, TIP))], ce)]
    B = K.SB("zr_beams")
    for k in range(10):
        a = TAU * (k + 0.5) / 10
        p = [(r * math.sin(a), CY - r * math.cos(a), H - 0.12 + (TIP - H) * (1 - r / R) - 0.1) for r in (R, 0.9)]
        K.capsule(B, p[0], p[1], 0.32, wood2, 14)
    K.loft(B, [K.oval(0, CY, z, r, r, 30) for z, r in ((TIP - 0.75, 0.4), (TIP - 0.7, 1.25), (TIP + 0.1, 1.25))], wood)
    K.ring("zr_rim", [[((R - d) * math.sin(TAU * j / 96), CY - (R - d) * math.cos(TAU * j / 96), z) for j in range(96)] for d, z in ((-0.1, H - 0.72), (0.34, H - 0.72), (0.42, H - 0.64), (0.42, H - 0.2), (0.34, H - 0.1), (-0.1, H - 0.1))], wood)
    K.ring("zr_rim", [[((R - d) * math.sin(TAU * j / 96), CY - (R - d) * math.cos(TAU * j / 96), z) for j in range(96)] for d, z in ((-0.1, -0.1), (0.3, -0.1), (0.3, 0.42), (0.2, 0.52), (-0.1, 0.52))], wood)
    obs += B.build(shadows=False)
    for o in obs:
        o.visible_shadow = False
    bed(wood, day)
    bookshelf(wood, wood2)
    stove(day)
    if lk.get("table"):
        table(wood, wood2)
    # ---------------- 벽 장식: 구명 고리, 매단 등불
    B = K.SB("zr_buoy")
    x = 6.7
    a = math.asin(x / R)
    c, nn = K.Vector((x, yw(x), 6.6)), K.Vector((-math.sin(a), math.cos(a), 0))
    K.hoop(B, tuple(c + nn * 0.42), tuple(nn), 0.95, 0.3, P("cream", "#fff0d8", 0.8), 48, 18)
    u = K.Vector((math.cos(a), math.sin(a), 0))
    for k in range(4):
        t = TAU * (k + 0.5) / 4
        d = u * math.cos(t) + K.Vector((0, 0, 1)) * math.sin(t)
        s = (u * -math.sin(t) + K.Vector((0, 0, 1)) * math.cos(t)) * 0.2
        p = c + nn * 0.42 + d * 0.95
        K.capsule(B, tuple(p - s), tuple(p + s), 0.345, P("coral", "#ee7a64", 0.8), 22)
    B.build()
    K.A.hang_lantern(-3.9, -2.6, 8.4, 11.6, 0.0)
    K.A.hang_lantern(4.2, -2.4, 8.7, 11.6, 0.0)
    # ---------------- 빛
    if day:
        K.key((2.5, 15.0, 9.2), (0, 0, 2.6), "#fff6ea", 1000.0)
        K.down((0, -3.4, 8.8), "#f2faff", 420.0, 1.8)
        K.lamp((0, -4.6, 5.6), "#e8f6ff", 260.0, 1.6)
        K.front_fill("#fff8ee", 0.6)
        K.back_fill("#f0f8ff", 0.8)
    else:
        K.key((2.5, 15.0, 9.2), (0, 0, 2.6), "#ffd49a", 1700.0)
        K.down((0, -2.4, 8.6), "#ffc06c", 520.0, 1.6)
        K.lamp((-5.0, 2.4, 2.4), "#ff9c50", 90.0, 0.7)
        K.lamp((4.6, 0.0, 6.6), "#ffc880", 220.0, 1.2)
        K.front_fill("#ffe6c4", 0.6)
        K.back_fill("#c8d0ff", 0.45)
    K.down((0.0, 15.0, 9.0), "#fff0dc" if day else "#ffcc88", 420.0, 1.6)
