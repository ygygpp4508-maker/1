# -*- coding: utf-8 -*-
"""sv_ice: 33편 산골집 얼음 창고 안 (engine_ext 2026-12, 전부 직접 모델링, 오리지널, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 앞 무대 [-6..6, -3..15] 평평한 z=0 돌바닥, 비움. 방 안쪽 크기 x ±9.4, y -9.4..24.
- 뒤 가운데 두꺼운 나무문 (0,-9.4) 폭 4.6 높이 7. 오른쪽(화면) 위 작은 창 (-6.2,-9.4, z 8.2).
- 양옆과 뒤 구석에 큰 네모 얼음 덩이, 통나무 들보에 고드름, 등불 둘. 반대쪽(+y)은 얼음 덩이와 선반이 있는 돌벽.
룩: sv_ice_in(기본, 문 닫힘) / sv_ice_open(문이 바깥으로 열려 여름 산이 보임).
"""
import math
import random

from mathutils import Matrix

import sv_kita as K
import sets as S

P = K.P
X, Y0, Y1, ZW, ZR = 9.4, -9.4, 24.0, 11.0, 15.2
DW, DH = 2.5, 7.2


def floor_mat():
    """서리 내린 큰 판석: 재질 안의 색만."""
    def mk(nm):
        n = K.Nodes(nm, 0.6, 0.3)
        w = n.math("MULTIPLY", n.math("SUBTRACT", K.noise01(n, 0.35), 0.5), 0.5)
        v = n.math("DIVIDE", n.math("ADD", n.y, w), 2.8)
        row = n.math("FLOOR", v)
        u = n.math("ADD", n.math("DIVIDE", n.math("ADD", n.x, w), 3.6), n.math("MULTIPLY", n.math("FLOORED_MODULO", row, 2.0), 0.5))
        k = n.math("ADD", n.math("MULTIPLY", n.math("FLOOR", u), 2.0), n.math("MULTIPLY", row, 3.0))
        col = n.mix(n.math("DIVIDE", n.math("FLOORED_MODULO", k, 5.0), 4.0), "#8ca6cc", "#a2b9da")
        col = n.mix(n.math("MULTIPLY", K.noise01(n, 0.14), 0.5), col, "#7e98c4")
        for q, s in ((u, 3.6), (v, 2.8)):
            f = n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FLOORED_MODULO", q, 1.0), 0.5))
            col = n.mix(n.math("MULTIPLY", K.ramp01(n, f, 0.5 - 0.17 / s, 0.5 - 0.07 / s), 0.5), col, "#66809f")
        return n.done(col)
    return K.cached("sv_floor", mk)


def shell(rng):
    """돌 아랫벽 + 통나무 윗벽 + 널 지붕."""
    ms, wd, end = K.rocks("i", ("#8592b2", "#7885a8", "#94a0bc")), [P("log%d" % i, c, 0.85) for i, c in enumerate(("#8c6a58", "#7d5d4e", "#987564"))], P("logend", "#c9a27c", 0.85)
    B = K.SB("sv_stones")
    K.stone_wall(B, (-X, Y0 - 0.2), (-DW - 0.4, Y0 - 0.2), 4.0, 0.55, ms, rng)
    K.stone_wall(B, (DW + 0.4, Y0 - 0.2), (X, Y0 - 0.2), 4.0, 0.55, ms, rng)
    K.stone_wall(B, (-X - 0.2, Y0), (-X - 0.2, Y1), 4.0, 0.55, ms, rng)
    K.stone_wall(B, (X + 0.2, Y0), (X + 0.2, Y1), 4.0, 0.55, ms, rng)
    K.stone_wall(B, (-X, Y1 + 0.2), (X, Y1 + 0.2), 4.0, 0.55, ms, rng)
    B.build()
    L = K.SB("sv_logs")
    z, i = 4.65, 0
    while z < ZR - 0.6:
        m, h = wd[i % 3], X + 0.3 + 0.05 * (i % 3) if z < ZW else (X + 0.3) * (ZR + 0.2 - z) / (ZR - ZW)
        for y in (Y0 - 0.45, Y1 + 0.45):
            if y < 0 and z < DH + 0.5:
                K.log(L, (-h, y, z), (-DW - 0.5, y, z), 0.72, m)
                K.log(L, (DW + 0.5, y, z), (h, y, z), 0.72, m)
            elif y < 0 and 7.0 < z < 9.6:                                                          # 작은 창 자리
                K.log(L, (-h, y, z), (-7.3, y, z), 0.72, m)
                K.log(L, (-5.1, y, z), (h, y, z), 0.72, m)
            else:
                K.log(L, (-h, y, z), (h, y, z), 0.72, m)
        if z < ZW:
            for s in (-1, 1):
                K.log(L, (s * (X + 0.45), Y0 - 0.4 - 0.05 * (i % 3), z), (s * (X + 0.45), Y1 + 0.4 + 0.05 * (i % 3), z), 0.70, m)
        z, i = z + 1.32, i + 1
    for x in (-X - 0.1, X + 0.1):                                                                  # 구석 기둥
        for y in (Y0 - 0.1, Y1 + 0.1):
            K.log(L, (x, y, -0.2), (x, y, ZW + 0.4), 0.8, wd[1])
    for k, y in enumerate((-5.6, 1.2, 8.0, 14.8, 21.0)):                                           # 들보와 서까래
        K.log(L, (-X - 0.2, y, ZW - 0.1), (X + 0.2, y, ZW - 0.1), 0.52, wd[2])
        for s in (-1, 1):
            K.log(L, (s * (X + 0.6), y, ZW - 0.1), (0.0, y, ZR - 0.45), 0.36, wd[k % 2])
        K.log(L, (0, y, ZW), (0, y, ZR - 0.4), 0.3, wd[1])
    K.log(L, (0, Y0 - 0.4, ZR - 0.35), (0, Y1 + 0.4, ZR - 0.35), 0.45, wd[1])
    L.build()
    # 뒤를 막는 판 (빛이 새지 않게) 과 지붕 널
    sh, dark = K.Shape(), P("wallback", "#5a5064", 0.95, 0.03)
    for a, b, c, d in ((-X - 1.6, -DW - 0.3, -0.5, DH + 0.2), (DW + 0.3, X + 1.6, -0.5, DH + 0.2), (-X - 1.6, -7.2, DH + 0.2, 9.5), (-5.2, X + 1.6, DH + 0.2, 9.5), (-X - 1.6, X + 1.6, 9.5, ZR + 1.0)):
        sh.prism([(a, c), (b, c), (b, d), (a, d)], Y0 - 1.35, Y0 - 0.75, dark, 0.0)
    sh.prism([(-X - 1.6, -0.5), (X + 1.6, -0.5), (X + 1.6, ZR + 1.0), (-X - 1.6, ZR + 1.0)], Y1 + 0.75, Y1 + 1.35, dark, 0.0)
    for s in (-1, 1):
        a, b = sorted((s * (X + 0.75), s * (X + 1.35)))
        sh.prism([(a, -0.5), (b, -0.5), (b, ZW + 1.0), (a, ZW + 1.0)], Y0 - 1.3, Y1 + 1.3, dark, 0.0)
    S._link(S.bpy.data.objects.new("sv_wallback", sh.done("sv_wallback")))
    pl = K.KC.planks("sv_roofp", ("#7c5f58", "#6e534e", "#876a62"), 1.7, 0.9, axis="y")
    for s in (-1, 1):
        k = (ZR - ZW) / (X + 0.6)
        ob = K.grid_mesh("sv_roof%d" % (s > 0), sorted((0.0, s * (X + 1.6))), [Y0 - 1.4, Y1 + 1.4], lambda x, y: ZR - k * abs(x) + 0.05, pl, smooth=False)
        ob.modifiers.new("t", "SOLIDIFY").thickness = -0.4


def door(opened):
    wd = P("frame", "#6e4e40", 0.85)
    B = K.SB("sv_doorframe")
    for s in (-1, 1):
        K.log(B, (s * (DW + 0.35), Y0 - 0.2, -0.2), (s * (DW + 0.35), Y0 - 0.2, DH + 0.5), 0.55, wd)
    K.log(B, (-DW - 1.3, Y0 - 0.1, DH + 0.45), (DW + 1.3, Y0 - 0.1, DH + 0.45), 0.6, wd, P("logend", "#c9a27c", 0.85))
    B.build()
    sh = K.Shape()
    sh.prism([(-DW + 0.2, 0.12), (DW - 0.2, 0.12), (DW - 0.2, DH - 0.12), (-DW + 0.2, DH - 0.12)], -0.24, 0.24, P("doorin", "#6e4430", 0.9), 0.0)
    K.plank_door(sh, 2 * DW - 0.2, DH - 0.05, 0.04, 0.0)
    me = sh.done("sv_door")
    if opened:                                                                                     # 경첩은 화면 왼쪽(+x), 바깥으로
        me.transform(Matrix.Translation((-DW + 0.12, 0, 0)))
    ob = S._link(S.bpy.data.objects.new("sv_door", me))
    ob.location, ob.rotation_euler = ((DW - 0.12, Y0 - 0.95, 0), (0, 0, math.radians(82))) if opened else ((0, Y0 - 0.45, 0), (0, 0, 0))


def window():
    sh, wd = K.Shape(), P("frame", "#6e4e40", 0.85)
    box = lambda a, b, r: [(-6.2 - a - r, 8.25 - b - r), (-6.2 + a + r, 8.25 - b - r), (-6.2 + a + r, 8.25 + b + r), (-6.2 - a - r, 8.25 + b + r)]      # noqa: E731
    sh.ring(box(0.95, 0.95, 0.42), box(0.95, 0.95, 0.0), Y0 - 1.3, Y0 + 0.5, wd, 0.08)
    sh.prism([(-6.32, 7.2), (-6.08, 7.2), (-6.08, 9.3), (-6.32, 9.3)], Y0 - 0.5, Y0 - 0.2, wd, 0.04)
    sh.prism([(-7.2, 8.13), (-5.2, 8.13), (-5.2, 8.37), (-7.2, 8.37)], Y0 - 0.56, Y0 - 0.14, wd, 0.04)
    S._link(S.bpy.data.objects.new("sv_window", sh.done("sv_window")))


def outside():
    """문과 창밖: 여름 풀밭, 나무, 초록 산, 하늘."""
    n = K.Nodes("sv_outgrass", 0.95, 0.05)
    g = K.grid_mesh("sv_ground", K.steps((-160, 160, 8)), K.steps((-200, -11, 7)), lambda x, y: -0.15 + 5.0 * K.ss((-y - 40.0) / 80.0), n.done(n.blotch("#7cc254", "#94d264", 0.08)))
    g.visible_shadow = False
    B = K.SB("sv_outtrees")
    leaf = [P("leaf%d" % i, c, 0.95, 0.04) for i, c in enumerate(("#7ad070", "#90de80", "#6cc468"))]
    for i, (x, y, s) in enumerate(((4.6, -34.0, 0.7), (-5.0, -40.0, 0.8), (9.5, -40.0, 1.1), (-11.0, -34.0, 1.0), (-16.0, -40.0, 1.2), (7.4, -58.0, 0.85), (-9.5, -62.0, 0.9))):
        z = -0.15 + 5.0 * K.ss((-y - 40.0) / 80.0)
        K.cyl(B, (x, y, z - 0.3), (0, 0, 1), 0.42 * s, 3.4 * s, P("bark", "#8c6448", 0.9), sides=14)
        for dx, dz, q in ((0, 4.8, 2.0), (-1.3, 3.8, 1.35), (1.3, 3.9, 1.4)):
            K.ball(B, (x + dx * s, y, z + dz * s), q * s, q * s, q * s * 0.9, leaf[(i + int(dx > 0)) % 3], 26, 14)
    B.build()
    for i, (y, h, a, s, c) in enumerate(((-120, 8, 3, 1.3, "#7ccc6c"), (-190, 19, 9, 2.9, "#84cc98"), (-280, 33, 12, 4.4, "#9cd0cc"))):
        K.ridge("sv_ridge%d" % i, y, h, a, s, P("oridge%d" % i, c, 0.95, 0.03), depth=90.0)


def build(rng, lk):
    rng = random.Random(3301)
    opened = lk.get("ice") == "open"
    K.grid_mesh("sv_icefloor", [-11, 0, 11], [Y0 - 1.3, 0, 12, 25.4], lambda x, y: 0.0, floor_mat())
    shell(rng)
    door(opened)
    window()
    outside()
    # ---------------- 얼음 덩이: 뒤 구석과 양옆에 쌓음
    B = K.SB("sv_ice")
    for i, (x, y, z, a, b, c, w) in enumerate((
            (5.0, -7.0, 0, 1.55, 1.35, 1.35, 0.06), (7.9, -6.9, 0, 1.25, 1.5, 1.7, -0.05), (5.2, -7.1, 2.7, 1.25, 1.1, 1.1, -0.12), (5.0, -7.2, 4.9, 0.95, 0.95, 0.85, 0.15), (-5.0, -7.2, 2.5, 1.2, 1.05, 1.0, 0.1), (0.2, 22.2, 0, 1.2, 1.2, 1.5, 0.06), (3.1, 22.1, 2.3, 1.15, 1.05, 1.0, 0.1), (5.0, 22.0, 4.9, 1.0, 0.95, 0.85, -0.12), (-7.4, 21.8, 3.2, 1.1, 1.1, 1.0, -0.1), (7.8, -3.4, 0, 1.3, 1.5, 1.2, 0.05), (7.9, -7.0, 3.4, 1.05, 1.15, 1.0, 0.1),
            (-5.1, -7.1, 0, 1.6, 1.3, 1.25, -0.06), (-8.0, -6.9, 0, 1.2, 1.55, 1.6, 0.05), (-7.9, -3.3, 0, 1.25, 1.6, 1.45, -0.06), (-7.8, -3.4, 2.9, 1.05, 1.2, 1.05, 0.14),
            (8.0, 2.2, 0, 1.15, 1.7, 1.5, 0.03), (8.0, 6.2, 0, 1.15, 1.6, 1.15, -0.04), (8.0, 2.4, 3.0, 0.95, 1.2, 1.0, 0.1), (-8.0, 7.6, 0, 1.15, 1.7, 1.5, 0.04), (-8.0, 11.6, 0, 1.15, 1.6, 1.2, 0.0), (-8.0, 7.8, 3.0, 0.95, 1.15, 1.0, -0.1),
            (8.0, 14.4, 0, 1.15, 1.7, 1.4, 0.02), (6.6, 21.8, 0, 1.7, 1.4, 1.4, 0.05), (3.0, 22.0, 0, 1.5, 1.3, 1.15, -0.05), (6.4, 21.9, 2.8, 1.3, 1.1, 1.05, -0.08), (-7.6, 21.6, 0, 1.4, 1.5, 1.6, 0.04))):
        K.ice_block(B, x, y, z, a, b, c, w, i % 2)
    # ---------------- 고드름: 들보와 벽
    for y in (-5.6, 1.2, 8.0, 14.8, 21.0):
        for x in (-8.3, -7.1, -6.2, -5.2, -4.0, -2.9, 2.6, 3.5, 5.2, 6.2, 7.1, 8.4):
            if rng.random() < 0.86:
                K.icicle(B, x + rng.uniform(-0.3, 0.3), y, ZW - 0.45, rng.uniform(0.9, 2.3) * (1.0 if abs(x) > 5 else 0.75), rng.uniform(0.2, 0.34), rng.randint(0, 1))
    B.build()
    B = K.SB("sv_drifts")
    for x, y, a, b, h in ((8.6, -8.4, 1.8, 1.4, 0.9), (-8.6, -8.5, 1.7, 1.3, 0.8), (6.4, -5.0, 1.0, 0.7, 0.42), (-6.3, -5.0, 1.1, 0.7, 0.45), (8.4, 9.6, 1.3, 1.6, 0.7), (-8.5, 4.0, 1.2, 1.4, 0.6), (-8.4, 15.2, 1.3, 1.7, 0.8), (0.0, 23.2, 2.6, 1.0, 0.7), (8.6, 18.4, 1.3, 1.6, 0.7)):
        K.drift(B, x, y, 0, a, b, h)
    B.build()
    # ---------------- 뭉치의 살림: 선반, 나무통, 당근 상자, 썰매
    sh, wd, wd2 = K.Shape(), P("shelf", K.WOOD[0], 0.8), P("shelf2", K.WOOD[1], 0.8)
    for y0, y1, z in ((-1.2, 3.6, 5.6), (16.0, 20.4, 5.6)):                                        # 옆벽 선반 (화면 오른쪽)
        sh.prism([(-X + 0.1, z), (-X + 1.6, z), (-X + 1.6, z + 0.26), (-X + 0.1, z + 0.26)], y0, y1, wd, 0.05)
        for y in (y0 + 0.5, y1 - 0.8):
            sh.prism([(-X + 0.1, z - 1.0), (-X + 0.45, z - 1.0), (-X + 1.35, z - 0.06), (-X + 0.1, z - 0.06)], y, y + 0.3, wd2, 0.04)
    S._link(S.bpy.data.objects.new("sv_shelf", sh.done("sv_shelf")))
    G = K.SB("sv_goods")
    for i, (y, c) in enumerate(((-0.5, "#d86a58"), (0.7, "#e8b450"), (1.9, "#5a9c8c"), (3.0, "#d86a58"), (16.8, "#5a9c8c"), (18.0, "#e8b450"), (19.4, "#d86a58"))):
        K.loft(G, [K.oval(-X + 0.85, y, 5.88 + z, r, r, 24) for z, r in ((0.0, 0.36), (0.06, 0.42), (0.7, 0.42), (0.8, 0.36))], P("jar" + c.strip("#"), c, 0.4, 0.35))
        K.loft(G, [K.oval(-X + 0.85, y, 5.88 + z, r, r, 24) for z, r in ((0.78, 0.3), (0.8, 0.4), (0.96, 0.4), (1.0, 0.32))], P("lid", "#f2e6cc", 0.7))
    for x, y, s in ((8.2, -0.6, 1.1), (-8.0, 0.6, 1.15), (-4.6, 21.6, 1.2)):
        K.loft(G, [K.oval(x, y, h * s, r * s, r * s, 28) for h, r in ((0.0, 0.52), (0.3, 0.62), (0.8, 0.68), (1.3, 0.62), (1.62, 0.52), (1.62, 0.43), (1.5, 0.41))], wd2)
        for h, r in ((0.26, 0.64), (1.26, 0.66)):
            K.loft(G, [K.oval(x, y, (h + d) * s, q * s, q * s, 28) for d, q in ((0.0, r - 0.05), (0.02, r + 0.03), (0.16, r + 0.03), (0.18, r - 0.05))], P("iron", "#59607a", 0.5, 0.35))
        for a in (0.3, 2.2, 4.4):                                                                  # 통 속 당근
            c = (x + 0.2 * s * math.cos(a), y + 0.2 * s * math.sin(a), 1.35 * s)
            K.loft(G, [K.oval(c[0] + 0.12 * t * math.cos(a), c[1] + 0.12 * t * math.sin(a), c[2] + 0.75 * t, r, r, 14) for t, r in ((0.0, 0.17), (0.7, 0.2), (0.95, 0.16), (1.0, 0.05))], P("carrot", "#ff8c3a", 0.6))
            K.ball(G, (c[0] + 0.12 * math.cos(a), c[1] + 0.12 * math.sin(a), c[2] + 0.92), 0.16, 0.16, 0.24, P("leaf1", "#6cc464", 0.95, 0.04), 14, 8)
    G.build()
    # ---------------- 빛
    K.hang_lantern(4.3, -4.0, 7.7, ZW + 1.6, 420.0)
    K.hang_lantern(-4.6, 4.6, 8.2, ZW + 1.4, 380.0)
    K.hang_lantern(4.0, 17.2, 7.9, ZW + 1.4, 380.0)
    K.lamp((0.0, -5.0, 9.0), "#8cc4ff", 520.0, 2.0)
    K.lamp((0.0, 10.0, 10.0), "#a4ccff", 420.0, 2.0)
    if opened:
        K.lamp((0.0, -7.4, 4.6), "#ffeec4", 520.0, 1.6)
    K.front_fill("#fff0e2", 0.62 if not opened else 0.7)
    b = S.sun(0.5, 30.0, 180.0, "#a4c8ff", 20.0, False)
    b.name, b.data.specular_factor = "sv_back", 0.0
