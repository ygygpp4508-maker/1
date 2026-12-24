# -*- coding: utf-8 -*-
"""mg_gym: 축제 준비 중인 강당 (32편 engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 뒤: 높이 1.6 나무 무대 (앞 끝 y -13, 뒤 y -21), 짙은 초록 막, 나무 틀 (폭 18, 높이 13.4). 무대 디딤계단은 x ±6.6, y -13..-11.2.
- 무대 위: 종이로 만든 달과 구름, 언덕 (축제 배경). 윗 벽에 둥근 창.
- 옆벽 x ±12.4, 높은 아치 창 z 8.6..17.2. 천장 z 22, 들보 아랫면 z 20.9 (y -11, -1, 9, 19...). 별의 밧줄은 y -1 들보에 닿음.
- 무대 앞 바닥 [-10..10, -8..20] 비움. 앞벽 y 28 (카메라가 넘어가면 숨음, 바닥·옆벽은 y 46 까지).
룩: mg_gym_day, mg_gym_dim, mg_gym_fest.
"""
import math

import mg_kitc as H

W, K, M = H.W, H.K, H.M
YS, YB, SW, SH = -13.0, -21.0, 9.0, 13.4


def stage(m, mood):
    K.rbox("mg_stg", (0.0, (YS + YB) / 2 - 0.3, 0.62), (2 * H.X - 0.1, YS - YB - 0.4, 1.6), m["beam2"], bevel=0.05)
    B = K.Batch("mg_stgt")
    B.box((0.0, (YS + YB) / 2, 1.4), (2 * H.X - 0.06, YS - YB, 0.4), m["stage"])
    B.build()
    for s in (-1, 1):
        for i, (d, z) in enumerate(((0.9, 1.07), (1.8, 0.54))):
            K.rbox("mg_stp", (s * 6.6, YS + d / 2 - 0.05, z / 2), (3.6, d + 0.1, z), m["beam"], bevel=0.06)
    # 무대 틀이 있는 벽
    B = K.Batch("mg_prosc")
    for s in (-1, 1):
        B.box((s * (SW + H.X + 0.6) / 2, YS - 1.4, (SH + 1.6) / 2), (H.X + 0.6 - SW, 1.0, SH - 1.6), m["wall"])
    B.build(shadows=False)
    z0, z1, c, r = SH, H.CEIL + 0.3, 17.7, 2.3                                                       # 위 벽: 둥근 창 구멍
    B = K.Batch("mg_prw")
    n = 48
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        p, q = (r * math.cos(a0), c + r * math.sin(a0)), (r * math.cos(a1), c + r * math.sin(a1))

        def out(a):                                                                                # 네모 바깥선 위의 점
            dx, dz = math.cos(a), math.sin(a)
            t = min((r + 1.2) / abs(dx) if abs(dx) > 1e-6 else 1e9, ((z1 - c) if dz > 0 else (c - z0)) / abs(dz) if abs(dz) > 1e-6 else 1e9)
            return (t * dx, c + t * dz)
        o0, o1 = out(a0), out(a1)
        W.loft(B, [[(x, y, z) for x, z in (q, p, o0, o1)] for y in (YS - 0.9, YS - 1.9)], m["wall"])
    B.build(shadows=False)
    B = K.Batch("mg_prw2")
    for s in (-1, 1):
        w = H.X + 0.6 - (r + 1.2)
        B.box((s * (r + 1.2 + w / 2), YS - 1.4, (z0 + z1) / 2), (w, 1.0, z1 - z0), m["wall"])
        B.box((s * (r + 0.6), YS - 1.45, z1 - 0.3), (1.6, 0.9, 1.0), m["wall"])
        B.box((s * (r + 0.6), YS - 1.45, z0 + 0.6), (1.6, 0.9, 1.0), m["wall"])
    B.build(shadows=False)
    G = K.SB("mg_rwin")
    W.torus(G, (0.0, YS - 0.95, c), r + 0.05, 0.34, m["white"], "y", 64, 14)
    for a in (0.0, math.pi / 2):
        K.capsule(G, (-r * math.cos(a), YS - 1.2, c - r * math.sin(a)), (r * math.cos(a), YS - 1.2, c + r * math.sin(a)), 0.17, m["white"], 14)
    G.build(shadows=False)
    # 나무 틀 + 막
    B = K.Batch("mg_pfr")
    for s in (-1, 1):
        B.box((s * (SW + 0.35), YS - 0.75, SH / 2 + 0.75), (1.1, 0.75, SH - 1.5), m["trim"])
    B.box((0.0, YS - 0.7, SH + 0.4), (2 * SW + 2.6, 0.9, 1.1), m["trim"])
    B.box((0.0, YS - 0.66, SH + 1.1), (2 * SW + 3.4, 1.05, 0.4), m["gold"])
    K.bev(B.build(shadows=False), 0.08)
    G = K.SB("mg_cur")
    H.GP.curtain(G, "x", YB + 0.9, -H.X + 0.1, H.X - 0.1, 1.5, 15.0, m["drape"], 0.5)                     # 뒤 막
    for s in (-1, 1):
        H.GP.curtain(G, "x", YS - 2.6, min(s * 6.6, s * (SW + 0.4)), max(s * 6.6, s * (SW + 0.4)), 1.55, 14.4, m["side"], 0.42)
        K.capsule(G, (s * 6.12, YS - 2.36, 1.72), (s * 6.12, YS - 2.36, 14.0), 0.2, m["gold"], 18)          # 옆 커튼 안쪽 금빛 단 (언덕이 커튼 뒤로 들어가 보이게)
    G.build(shadows=False)
    B = K.Batch("mg_val")                                                                           # 물결 모양 위 막
    n = 6
    for i in range(n):
        x0 = -SW + 2 * SW * i / n
        w = 2 * SW / n
        pts = [(x0, SH + 0.1)] + [(x0 + w * k / 12, SH - 1.0 - 1.0 * math.sin(math.pi * k / 12)) for k in range(13)] + [(x0 + w, SH + 0.1)]
        W.loft(B, [[(x, y, z) for x, z in pts][::-1] for y in (YS - 1.7, YS - 1.45)], m["drape"] if i % 2 else m["drape2"])
        gp = [(x0 + w * k / 12, SH - 1.0 - 1.0 * math.sin(math.pi * k / 12)) for k in range(13)]
        W.loft(B, [[(x, YS - 1.6, z - 0.06), (x, YS - 1.34, z - 0.06), (x, YS - 1.34, z + 0.26), (x, YS - 1.6, z + 0.26)][::-1] for x, z in gp], m["gold"])
    B.build(shadows=False)


def paper_sky(m, mood):
    """무대 위 종이 배경: 초승달, 구름, 언덕, 종이 등."""
    y = YB + 2.4
    B = K.Batch("mg_paper")
    mn = H.glow("#ffd98a", 1.15) if mood == "fest" else M("mg_moon", "#f6d88c", 0.85, spec=0.08)
    o = [(-1.7 * math.cos(a), 1.7 * math.sin(a)) for a in (math.radians(-125 + 250 * k / 30) for k in range(31))]
    i = [(-1.35 * math.cos(a) - 0.95 + 1.35 * 0.55, 1.38 * math.sin(a)) for a in (math.radians(-112 + 224 * k / 30) for k in range(31))]
    i = [(p[0] + 0.55, p[1]) for p in i]
    for a in range(30):
        q = [o[a], o[a + 1], i[a + 1], i[a]]
        ar = sum(q[t][0] * q[(t + 1) % 4][1] - q[(t + 1) % 4][0] * q[t][1] for t in range(4))
        q = q if ar > 0 else q[::-1]
        W.loft(B, [[(-2.7 + px, yy, 9.0 + pz) for px, pz in q][::-1] for yy in (y, y + 0.3)], mn)
    B.build(shadows=False)
    G = K.SB("mg_cl")
    cw = M("mg_cloud", "#f4efe2", 0.9, spec=0.05)
    for x, z, s, yy in ((2.7, 8.4, 1.0, y), (0.0, 10.5, 0.68, y - 0.6), (-3.1, 5.8, 0.75, y + 0.4)):
        for dx, dz, r in ((0.0, 0.0, 1.0), (-1.15, -0.25, 0.7), (1.15, -0.22, 0.74), (0.5, 0.45, 0.72)):
            W.ball(G, (x + dx * s, yy + 0.02 * dx, z + dz * s), r * s, 0.26, r * s * 0.86, cw, 32, 18)
    G.build(shadows=False)
    B = K.Batch("mg_flat")                                                                          # 종이 언덕 두 겹
    for yy, c, f in ((y + 0.9, "#7fb28a", lambda x: 3.6 + 0.9 * math.sin(x * 0.55 + 0.6)), (y + 1.7, "#5f9a72", lambda x: 2.7 + 0.6 * math.sin(x * 0.62 + 2.6))):
        xs = [-H.X - 0.2 + (2 * H.X + 0.4) * k / 56 for k in range(57)]
        W.loft(B, [[(x, yy, 1.55), (x, yy + 0.25, 1.55), (x, yy + 0.25, f(x)), (x, yy, f(x))][::-1] for x in xs], M("mg_hl" + c[1:], c, 0.9, spec=0.05))
    B.build(shadows=False)
    G = K.SB("mg_lan")
    for x, z, r, c in ((-5.0, 11.0, 0.72, "#e8663c"), (5.2, 11.0, 0.72, "#f6c445"), (2.0, 11.4, 0.6, "#f3a0a8")):
        H.lantern(G, x, YS - 3.4, z, r, c, mood == "fest", m, 13.6)
    G.build(shadows=False)


def build(rng, lk):
    mood = lk.get("mg", "day")
    mood = mood if mood in ("day", "dim", "fest") else "day"
    fest = mood == "fest"
    m = H.mats()
    H.hall(m, mood, YB, 46.0, 28.0)
    B = K.Batch("mg_back")
    B.box((0.0, YB - 0.5, 7.5), (2 * H.X + 2.0, 1.0, 16.0), m["drape2"])
    B.build(shadows=False)
    stage(m, mood)
    paper_sky(m, mood)
    # 색 깃발 줄: 별(0,-1, z 12)과 밧줄을 가리지 않게 앞뒤로
    for y, z, sag, i0 in ((-9.6, 16.5, 2.0, 0), (6.4, 19.6, 1.5, 2), (13.4, 19.8, 1.5, 4), (21.6, 19.8, 1.5, 1), (32.0, 19.8, 1.5, 3)):
        H.swag(H.X - 0.1, -H.X + 0.1, y, z, sag, i0, 11, 1.5, 1.9, bulbs=fest)
    G = K.SB("mg_bals")
    H.balloons(G, 11.1, -9.8, 1.0, 0)
    H.balloons(G, -11.1, -10.0, 1.0, 2)
    G.build()
    for x, y, yaw, s, k in ((-11.1, -7.0, 12.0, 0.95, 0), (11.15, -6.6, -10.0, 0.95, 3), (11.2, 9.0, 6.0, 0.95, 1), (-11.2, 12.0, -8.0, 0.95, 2)):
        H.carton(x, y, yaw, m, s, k)
    # 앞벽 (반대로 볼 때): 문 두 짝과 창
    with K.cut((0.0, 28.0, 0.0), (0.0, -1.0, 0.0)):
        h = [(-6.6, 3.4, 12.0, 18.6, True), (0.0, 3.4, 12.0, 18.6, True), (6.6, 3.4, 12.0, 18.6, True)]
        H.wall("mg_front", "x", 28.0, -1, -H.X - 0.6, H.X + 0.6, H.CEIL + 0.3, h, m["wall"])
        B = K.Batch("mg_ffr")
        for c, w, za, zb, _ in h:
            H.frame(B, "x", 28.0, -1, c, w, za, zb, m["white"], m["trim"])
        B.box((0.0, 27.9, 4.75), (9.6, 0.5, 9.7), m["trim"])
        B.box((0.0, 27.99, 1.95), (2 * H.X - 0.4, 0.3, 4.3), m["green"])
        for s in (-1, 1):
            B.box((s * 2.0, 27.6, 4.45), (3.86, 0.3, 8.9), m["green"])
            B.box((s * 2.0, 27.44, 6.2), (2.2, 0.2, 3.0), M("mg_dglass", "#c4e0e6", 0.35, spec=0.4))
            B.box((s * 0.5, 27.38, 4.2), (0.26, 0.3, 1.5), m["gold"])
        B.build(shadows=False)
    H.lighting(mood)
    # 무대 불빛
    if fest:
        K.light((0.0, YS - 3.0, 11.5), "#ffd6a0", 480.0, 1.2)
        for y in (-7.0, 8.0):
            for x in (-7.5, 7.5):
                K.light((x, y, 15.5), "#ffdcaa", 260.0, 1.0)
    else:
        K.area((0.0, YS - 1.0, 12.8), "#fff0d8" if mood == "day" else "#b4c4e4", 520.0 if mood == "day" else 170.0, size=8.0, rot=(math.radians(-24), 0.0, 0.0))
