# -*- coding: utf-8 -*-
"""fk_hall: 눈보라 속 둥근 콘크리트 대피소의 큰방 (36편 engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5). 빈 무대 [-6..6, -3..14]
- 뒤쪽은 반원 (중심 (0,-2), 반지름 10) 에 둥근 천장 (높이 12), 옆벽은 x ±10 으로 앞까지. 굵은 갈빗대가 천장 가운데로 모임.
- 가운데 뒤 (0,-6): 무쇠 난로와 연통. 화면 왼쪽 뒤와 왼쪽 벽: 이층 침대 둘. 화면 오른쪽 뒤: 창고로 가는 철문.
- 난로와 철문 사이 벽 위: 작은 둥근 창 (밖은 눈보라). 천장 뒤쪽에 굵은 금 하나. (0, 0.6, 8.4) 에 매달린 노란 등불.
- +table: 식탁 가운데 (0,1), 폭 8 깊이 2.2 윗면 z 2.2, 뒤쪽 긴 의자.
룩: fk_hall_day, fk_hall_eve, fk_hall_night.
"""
import math

import fk_kita as W

K, P, S = W.K, W.P, W.S


def floor_mat(name):
    """콘크리트 바닥 + 가운데 낡은 둥근 깔개 (재질 안의 색만)."""
    def mk(nm):
        n = K.Nodes(nm, 0.92, 0.08)
        mm = n.math
        sn = lambda v, k, p: mm("SINE", mm("ADD", mm("MULTIPLY", v, k), p))                          # noqa: E731
        ramp = lambda v, a, b: W.PK.D.ramp01(n, v, a, b)                                             # noqa: E731
        q = mm("ADD", mm("MULTIPLY", sn(n.x, 0.42, 0.6), sn(n.y, 0.36, 1.4)), mm("MULTIPLY", sn(n.x, 0.13, 2.0), 0.6))
        col = n.mix(ramp(q, -0.5, 0.8), "#7f8d9b", "#909dab")
        for v, w, o in ((n.x, 5.0, 2.5), (n.y, 5.0, 1.0)):                                           # 넓은 판 이음매
            f = mm("ABSOLUTE", mm("SUBTRACT", mm("FLOORED_MODULO", mm("DIVIDE", mm("ADD", v, o), w), 1.0), 0.5))
            col = n.mix(ramp(f, 0.482, 0.488), col, "#6c7988")
        u, v = mm("DIVIDE", n.x, 6.6), mm("DIVIDE", mm("SUBTRACT", n.y, 3.2), 5.4)
        r = mm("SQRT", mm("ADD", mm("MULTIPLY", u, u), mm("MULTIPLY", v, v)))
        for edge, c in ((1.0, "#5a4a5c"), (0.93, "#c98a5a"), (0.80, "#8a4f4c"), (0.52, "#d8c09a"), (0.45, "#7a4648")):
            col = n.mix(ramp(r, edge - 0.006, edge + 0.006), c, col)
        return n.done(col)
    return K.cached(name, mk)


def build(rng, lk):
    k = lk.get("fk", "day")
    F = K.Batch("fk_floor")
    F.box((0.0, 7.5, -0.5), (24.0, 44.0, 1.0), floor_mat("fk_floorm"))
    F.build()
    W.shell(K.cached("fk_conc", lambda nm: K.C.noise(nm, W.CONC, "#8696a6", scale=0.22, rough=0.94)))
    B = W.SB("fk_ribs")
    rm = P(W.CONC2, 0.92)
    for a in (-66, -25, 22, 68):
        W.rib(B, W.u_ang(a), rm, r0=0.6)
    for y in (4.0, 11.0, 18.0, 25.0):
        for s in (-1, 1):
            W.rib(B, W.u_y(y, s), rm)
    W.cyl(B, (0, W.CY, W.TOP - 0.62), (0, 0, 1), 1.75, 0.8, rm, sides=56)
    W.cyl(B, (0, W.CY, W.TOP - 0.76), (0, 0, 1), 1.25, 0.6, P(W.BAND, 0.7), sides=48)
    W.done(B, 40)
    dr = W.u_ang(-45.0)
    B = W.SB("fk_band")
    for a, b in ((0.0, dr - 2.5), (dr + 2.5, W.UEND)):
        W.band(B, a, b, -0.1, 2.3, 0.12, P(W.BAND, 0.85))
        W.band(B, a, b, 2.24, 2.52, 0.26, P("#c08a4a", 0.7))
    W.pipe(B, dr + 2.9, W.UEND - 1, 4.5, 0.62, 0.24, P("#8a6a58", 0.5, 0.35), P(W.STEEL, 0.5, 0.35))
    W.pipe(B, 1.0, W.u_y(6.4, 1), 4.5, 0.62, 0.24, P("#8a6a58", 0.5, 0.35), P(W.STEEL, 0.5, 0.35))
    # 천장의 굵은 금: 밝은 깨진 가장자리 위에 어두운 틈
    path = ((31, 1.5, 0.16), (36, 2.9, 0.2), (26, 3.8, 0.26), (35, 5.0, 0.24), (29, 6.1, 0.26), (37, 7.1, 0.2), (33, 8.0, 0.13), (36, 8.7, 0.04))
    br = ((29, 6.0, 0.17), (21, 6.7, 0.15), (19, 7.6, 0.11), (14, 8.3, 0.04))
    W.ribbon(B, [(a, r, w + 0.16) for a, r, w in path], P("#b9c4ce", 0.95), 0.07)
    W.ribbon(B, [(a, r, w + 0.13) for a, r, w in br], P("#b9c4ce", 0.95), 0.11)
    W.ribbon(B, path, P("#2c3440", 0.95, 0.03), 0.16)
    W.ribbon(B, br, P("#2c3440", 0.95, 0.03), 0.20)
    ua = W.u_ang
    W.frost(B, [(ua(-3), 3.6, 0.8, 0.62), (ua(-23), 3.3, 0.55, 0.5), (ua(16), 3.4, 0.9, 0.55), (ua(70), 3.7, 0.8, 0.7), (ua(-68), 3.3, 0.75, 0.6),
                (W.u_y(5.2, 1), 3.4, 0.9, 0.6), (W.u_y(8.8, -1), 3.5, 0.8, 0.6), (W.u_y(12.6, 1), 3.4, 1.0, 0.65), (W.u_y(13.0, -1), 3.3, 0.9, 0.55)])
    W.done(B, 45)
    # ---------------- 가구
    x, y, yaw = W.spot_u(dr, 0.75)
    W.steel_door(x, y, yaw)
    x, y, yaw = W.spot_u(ua(-13.5), 0.95)
    W.storm_window(x, y, 5.75, yaw, k)
    W.stove(0.0, -6.0, k)
    W.hang_lamp(0.0, 0.6, 8.4, k)
    W.bunk("fk_bunka", 5.35, -7.55, 44.0, (("#2f7f86", "#e9dcc0"), ("#b5533f", "#e8c27a")))
    W.bunk("fk_bunkb", 7.95, 1.0, 90.0, (("#d9a23c", "#f0e4c8"), ("#6d6a9c", "#d8d4e4")), open_low=True)
    x, y, yaw = W.spot_u(ua(13.5), 0.0)                                                       # 외투 걸이 (난로와 침대 사이)
    B = W.SB("fk_coats")
    W.plate(B, (0, 0.12, 5.6), 3.3, 0.42, 0.22, P(W.WOOD, 0.75), 0.12, 0.05, "y+")
    for i, (q, c, c2, L) in enumerate(((1.0, "#b5533f", "#f0e4c8", 2.5), (-0.85, "#d9a23c", "#8a5a3a", 2.2))):
        K.capsule(B, (q, 0.3, 5.6), (q, 0.62, 5.68), 0.08, P("#c79a4a", 0.45, 0.45), 12)
        W.coat(B, q, 5.5, c, c2, L)
    W.done(B, 45, (x, y, 0.0), yaw)
    B = W.SB("fk_stuff")
    for i, (px, pz) in enumerate(((2.75, 0.32), (3.35, 0.32), (3.05, 0.83))):                       # 장작
        W.cyl(B, (px - 0.1, -5.9 - 0.05 * i, pz), (0.12, 1, 0), 0.29, 1.5, P(W.WOOD2, 0.95), sides=22)
        W.cyl(B, (px + 0.075, -4.45 - 0.05 * i, pz), (0.12, 1, 0), 0.22, 0.06, P("#dcb888", 0.9), sides=22)
    W.lathe(B, -2.9, -6.4, W.curve([(0.55, 0.0), (0.62, 0.1), (0.75, 1.15), (0.8, 1.2), (0.7, 1.2), (0.62, 0.85), (0.05, 0.8)], 2), P(W.STEEL, 0.5, 0.35), 36)      # 석탄 통
    for i in range(7):
        a = 2.4 * i
        W.ball(B, (-2.9 + 0.36 * (i > 0) * math.cos(a), -6.4 + 0.36 * (i > 0) * math.sin(a), 1.05 + 0.14 * (i == 0)), 0.27, 0.26, 0.24, P("#2e333c", 0.8), 14, 9)
    # 화면 오른쪽 벽: 선반(통조림·라디오·그릇), 나무 상자, 물통
    sx = -9.15
    for z in (2.9, 5.0):
        W.plate(B, (sx - 0.05, 2.0, z), 1.5, 5.0, 0.24, P(W.WOOD, 0.75), 0.08, 0.05)
    for yy in (-0.35, 2.0, 4.35):
        W.plate(B, (sx - 0.05, yy, 0.0), 1.36, 0.24, 6.2, P(W.WOOD2, 0.8), 0.06, 0.04)
    W.plate(B, (sx - 0.05, 2.0, 0.75), 1.5, 5.0, 0.24, P(W.WOOD, 0.75), 0.08, 0.05)
    for i in range(3):
        W.can(B, sx + 0.1, 0.35 + 0.85 * i * 0.95, 3.14, 1.0, -90)
    W.crate(B, sx, 3.2, 0.99, 1.2, 1.8, 1.3)
    for i, c in enumerate(("#c0573f", "#e8d6ae", "#2f7f86")):
        W.lathe(B, sx + 0.05, 0.75, W.curve([(0.24, 0.99 + 0.22 * i), (0.5, 1.12 + 0.22 * i), (0.6, 1.42 + 0.22 * i), (0.52, 1.42 + 0.22 * i), (0.05, 1.2 + 0.22 * i)], 3), P(c, 0.5, 0.3), 32)
    W.plate(B, (sx, 3.2, 3.14), 0.9, 1.6, 1.15, P("#a5503c", 0.6, 0.2), 0.16, 0.08)                      # 라디오 (상표 없음)
    W.cyl(B, (sx + 0.42, 2.85, 3.72), (1, 0, 0), 0.36, 0.1, P(W.CREAM), sides=32)
    W.cyl(B, (sx + 0.42, 3.62, 3.85), (1, 0, 0), 0.15, 0.14, P("#c79a4a", 0.45, 0.45), sides=22)
    K.capsule(B, (sx - 0.1, 3.75, 4.2), (sx - 0.1, 3.95, 4.8), 0.05, P(W.LID, 0.4, 0.5), 10)
    for i, c in enumerate(("#6d6a9c", "#d9a23c", "#e8d6ae")):                                       # 개어 둔 담요
        W.plate(B, (sx, 1.0, 5.22 + 0.32 * i), 1.15, 1.7, 0.36, P(c, 0.95, 0.05), 0.2, 0.13)
    W.lathe(B, sx, 3.3, W.curve([(0.42, 5.24), (0.5, 5.4), (0.5, 5.9), (0.42, 6.05), (0.3, 6.08), (0.3, 6.2), (0.05, 6.22)], 2), P("#dfe6ea", 0.4, 0.4), 32)
    W.crate(B, -8.6, 7.3, 0.0, 2.0, 2.4, 1.8, 6)
    W.crate(B, -8.7, 7.2, 1.84, 1.6, 1.9, 1.4, -8)
    W.can(B, -8.4, 6.9, 3.27, 1.0, -70)
    W.can(B, -8.7, 7.7, 3.27, 1.0, -100)
    W.lathe(B, -8.6, 10.2, W.curve([(0.95, 0.0), (1.05, 0.1), (1.2, 1.4), (1.05, 2.7), (0.95, 2.8), (0.05, 2.8)], 4), P("#4f7d8c", 0.6, 0.25), 44)   # 물통
    for z, r in ((0.62, 1.135), (2.15, 1.14)):
        W.torus(B, (-8.6, 10.2, z), r, 0.1, P(W.STEEL, 0.5, 0.35), "z", 44, 10)
    # 화면 왼쪽 앞: 큰 궤짝과 방석, 화초 대신 삽과 썰매
    W.crate(B, 8.5, 6.9, 0.0, 2.2, 2.6, 1.9, -5)
    W.plate(B, (8.5, 6.9, 1.88), 1.9, 2.2, 0.36, P("#b5533f", 0.95, 0.05), 0.4, 0.16, yaw=-5)
    W.crate(B, 8.7, 10.0, 0.0, 2.0, 2.0, 2.6, 7)
    W.lathe(B, 8.7, 10.0, W.curve([(0.5, 2.64), (0.62, 2.7), (0.62, 3.5), (0.5, 3.6), (0.05, 3.62)], 2), P("#c79a4a", 0.5, 0.35), 32)
    W.done(B, 45)
    # 빨랫줄: 침대와 난로 뒤 사이가 아니라 화면 왼쪽 위, 장갑·양말·목도리
    p0, p1 = (9.1, 4.0, 7.9), (7.06, -7.74, 7.9)
    B = W.SB("fk_line")
    f = lambda t: tuple(a + (b - a) * t for a, b in zip(p0, p1))                                     # noqa: E731
    pts = [(f(i / 12)[0], f(i / 12)[1], 7.9 - 0.6 * 4 * (i / 12) * (1 - i / 12)) for i in range(13)]
    for a, b in zip(pts, pts[1:]):
        K.capsule(B, a, b, 0.07, P("#e6dcc4", 0.95), 10)
    for q in (p0, p1):
        W.ball(B, q, 0.24, 0.24, 0.24, P("#c79a4a", 0.45, 0.45), 18, 11)
    W.done(B)
    dx, dy = (p1[0] - p0[0]) / math.dist(p0, p1), (p1[1] - p0[1]) / math.dist(p0, p1)
    yw = math.degrees(math.atan2(dy, dx))
    for i, (t, c, kind) in enumerate(((0.2, "#c0573f", 0), (0.33, "#c0573f", 0), (0.5, "#e8d6ae", 1), (0.66, "#2f7f86", 0), (0.79, "#d9a23c", 0))):
        G = W.SB("fk_wash%d" % i)
        m = P(c, 0.95, 0.05)
        if kind:
            W.plate(G, (0, -0.1, -1.0), 0.9, 2.1, 0.2, m, 0.12, 0.08, "y+")
            W.plate(G, (0, -0.16, -1.5), 0.93, 0.3, 0.32, P("#b5533f", 0.95, 0.05), 0.08, 0.05, "y+")
        else:
            K.capsule(G, (0, 0, -0.2), (0, 0, -0.95), 0.27, m, 18)
            K.capsule(G, (0, 0, -0.95), (0.42, 0, -1.08), 0.26, m, 18)
            W.torus(G, (0, 0, -0.18), 0.23, 0.11, P(W.CREAM, 0.95), "z", 24, 10)
        z = 7.9 - 0.6 * 4 * t * (1 - t)
        for o in W.done(G, 50):
            o.location, o.rotation_euler = (*f(t)[:2], z), (0, 0, math.radians(yw))
            W.drive(o, "rotation_euler", "0.05*sin(frame*2*pi/48+%.2f)" % (1.1 * i), 0)
    # ---------------- 앞 벽 (반대로 볼 때): 바깥으로 나가는 둥근 문
    with K.cut((0.0, W.YF - 1.2, 0.0), (0.0, -1.0, 0.0)):
        B = W.SB("fk_front")
        q = W.prof(-0.3)
        ring = [(r, z) for r, z in q] + [(-r, z) for r, z in q[::-1][1:]]
        W.loft(B, [[(x, W.YF + 0.4, z) for x, z in ring], [(x, W.YF, z) for x, z in ring]], P(W.CONC, 0.94))
        W.cyl(B, (0, W.YF + 0.2, 4.0), (0, -1, 0), 4.1, 1.0, P(W.BAND, 0.7), sides=64)
        W.cyl(B, (0, W.YF, 4.0), (0, -1, 0), 3.5, 1.15, P("#6f8796", 0.5, 0.35), sides=64)
        W.torus(B, (0, W.YF - 1.45, 4.0), 1.3, 0.17, P("#c79a4a", 0.45, 0.45), "y", 48, 12)
        for i in range(3):
            a = math.pi * i / 3 + 0.4
            K.capsule(B, (1.28 * math.cos(a), W.YF - 1.45, 4 + 1.28 * math.sin(a)), (-1.28 * math.cos(a), W.YF - 1.45, 4 - 1.28 * math.sin(a)), 0.12, P("#c79a4a", 0.45, 0.45), 12)
        W.cyl(B, (0, W.YF - 1.0, 4.0), (0, -1, 0), 0.4, 0.62, P(W.IRON, 0.6, 0.3), sides=28)
        W.done(B)
    if lk.get("table"):
        W.table()
    # ---------------- 빛
    if k == "day":
        K.area((0.0, 2.0, 10.6), "#dbe8f6", 520.0, size=9.0).data.use_shadow = True
        K.area((0.0, 17.0, 10.4), "#dbe8f6", 520.0, size=9.0)
        K.front_fill("#fbf3ea", 1.5)
        x, y, yaw = W.spot_u(ua(-13.5), 1.6)
        K.light((x, y, 5.75), "#dcecff", 160.0, 0.9).data.use_shadow = False
    elif k == "eve":
        K.area((0.0, 14.0, 10.4), "#6f86c8", 260.0, size=9.0)
        K.front_fill("#ffe2c0", 1.3, 10.0)
    else:
        K.area((0.0, 6.0, 10.4), "#6f8ad0", 300.0, size=10.0)
        K.front_fill("#ffdcbc", 1.35, 8.0)
    S.sun(0.5, 12.0, 180.0, {"day": "#e6eef8", "eve": "#c0b4c8", "night": "#94a4d4"}[k], 20.0, False).data.specular_factor = 0.0      # 앞 벽(반대 샷) 채움
