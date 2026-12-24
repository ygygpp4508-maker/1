# -*- coding: utf-8 -*-
"""kw_tomb: 하람왕의 돌무덤 방 (31편 engine_ext 2026-12, 전부 직접 모델링, 지어낸 양식, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 방 x -10..10, y -11..26, 벽 높이 7.4 위로 둥근 돌천장 (가운데 z 12.6). 빈 무대 [-6..6, -3..14] ((0,0) 은 돌관 소품 자리).
- 뒷벽 가운데: 해·산 무늬가 있는 돌문 (폭 4.6, 높이 6.6). dark = 살짝 열린 틈으로 푸른 달빛, open = 옆으로 밀려 바깥 햇살.
- 양옆: 텅 빈 보물 받침대 (x ±7.7, y -5.4, 0.6, 6.6, 12.6), 뚜껑 열린 빈 궤짝 (±5.4, -8.2). 옆벽·뒷벽 횃불 (불꽃 48프레임 반복).
- 반대 샷: y 26 벽. 카메라가 벽 뒤로 가면 그 벽은 숨음.
룩: kw_tomb_dark, kw_tomb_open.
"""
import math

import kw_kita as W

K, M = W.K, W.M
X, YB, YE, HW, HT = 10.0, -11.0, 26.0, 7.4, 12.6


def arc(q, n=28, r=0.0):
    """천장 단면 (왼쪽 벽 위 → 꼭대기 → 오른쪽)."""
    return ((X + r) * math.cos(math.pi * q / n), HW + (HT - HW + r) * math.sin(math.pi * q / n))


def pedestal(x, y, stone, trim, cush, gold):
    K.rbox("kw_ped0", (x, y, 0.22), (2.5, 2.5, 0.56), stone, bevel=0.1)
    K.rbox("kw_ped1", (x, y, 1.25), (1.65, 1.65, 1.7), trim, bevel=0.1)
    K.rbox("kw_ped2", (x, y, 2.24), (2.2, 2.2, 0.42), stone, bevel=0.1)
    B = K.SB("kw_cush")                                                                    # 눌린 자국만 남은 빈 방석
    pr = [(0.66, 2.4), (0.9, 2.5), (0.93, 2.68), (0.8, 2.82), (0.55, 2.8), (0.3, 2.68), (0.04, 2.65)]
    W.loft(B, [W.oval(x, y, z, r, r, 40, 4.0) for r, z in pr], cush)
    for sx in (-1, 1):
        for sy in (-1, 1):
            W.ball(B, (x + sx * 0.82, y + sy * 0.82, 2.62), 0.13, 0.13, 0.13, gold, 16, 10)
    B.build()


def chest(x, y, yaw, wood, band, inner):
    """뚜껑이 뒤로 젖혀진 빈 궤짝 (안이 텅 빈 것이 보임)."""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    T = lambda u, v, z: (x + u * c - v * s, y + u * s + v * c, z)                          # noqa: E731
    w, d, h, t = 3.0, 2.0, 1.5, 0.22
    B = K.Batch("kw_chest")
    B.box(T(0, 0, 0.16), (w, d, 0.32), wood, yaw)
    B.box(T(0, d / 2 - t / 2, h / 2), (w, t, h), wood, yaw)
    B.box(T(0, -d / 2 + t / 2, h / 2), (w, t, h), wood, yaw)
    for k in (-1, 1):
        B.box(T(k * (w / 2 - t / 2), 0, h / 2), (t, d - 0.02, h - 0.01), wood, yaw)
    B.box(T(0, 0, 0.36), (w - 2 * t - 0.02, d - 2 * t - 0.02, 0.16), inner, yaw)
    K.bev(B.build(), 0.04)
    B = K.Batch("kw_chestb")
    for k in (-1, 1):
        B.box(T(k * 0.92, d / 2 + 0.02, h / 2), (0.32, 0.14, h + 0.08), band, yaw)
        B.box(T(k * (w / 2 + 0.01), 0, h - 0.09), (0.12, d + 0.16, 0.3), band, yaw)
    K.bev(B.build(), 0.03)
    B = K.Batch("kw_chestl")                                                               # 둥근 뚜껑: 뒤로 넘어가 서 있음
    n = 14
    for (r, m, e) in ((1.02, wood, 0.0), (1.09, band, 1.0)):
        for (u0, u1) in (((-w / 2, w / 2),) if not e else ((-1.08, -0.76), (0.76, 1.08))):
            rg = []
            for u in (u0, u1):
                pts = [(r * math.cos(math.pi * k / n), max(0.1 * e, 0.62 * r * math.sin(math.pi * k / n))) for k in range(n + 1)]   # 띠의 평평한 면은 뚜껑 속에 묻음
                rg.append([T(u, -d / 2 - 0.27 - q * 0.96 - p * 0.22, h + 0.9 + p * 0.96 - q * 0.22) for p, q in pts])
            W.loft(B, rg, m)
    K.smooth(B.build(), 30)


def outside():
    """열린 문밖: 무덤이 언덕 위라 땅이 아래로 내려가고, 건너편 밝은 언덕의 모랫길과 구름 뜬 하늘이 보임 (땅은 문 아래 1/3)."""
    ease = lambda a, b, v: (lambda q: q * q * (3 - 2 * q))(min(1.0, max(0.0, (v - a) / (b - a))))      # noqa: E731
    top = lambda x: -1.7 + 1.1 * math.sin(x * 0.11 + 0.9)                                             # noqa: E731

    def h(x, y):
        d = -y
        if d < 36:
            return -0.12 - 8.4 * ease(13.0, 32.0, d)
        if d < 78:
            return -8.52 + (top(x) + 8.52) * ease(36.0, 78.0, d)
        return top(x) - 9.0 * ease(80.0, 112.0, d)
    ys = [-11.6 - 1.6 * i for i in range(64)][::-1]
    K.grid_mesh("kw_t_out", [-72.0 + 3.0 * i for i in range(49)], ys, h, M("kw_t_grass", "#a6d468", 0.95, spec=0.05))
    # 모랫길: 땅보다 0.12 위에 얹은 도톰한 띠
    mid = lambda y: 0.2 + 3.4 * math.sin((-y - 12.0) * 0.085) * ease(12.0, 34.0, -y)                   # noqa: E731
    B = K.SB("kw_t_path")
    vs, fs = B.parts.setdefault(M("kw_t_sand", "#f4d89c", 0.95, spec=0.05), ([], []))
    yy, us = [-11.7 - 0.8 * i for i in range(84)], (-1.0, -0.9, -0.45, 0.0, 0.45, 0.9, 1.0)
    for y in yy:
        w = 1.5 + 0.35 * math.sin(y * 0.21)
        for u in us:
            x = mid(y) + u * w
            vs.append((x, y, h(x, y) + (0.12 if abs(u) < 1 else -0.2)))
    n = len(us)
    for j in range(len(yy) - 1):
        for i in range(n - 1):
            p = j * n + i
            fs.append((p, p + n, p + n + 1, p + 1))
    B.build()
    # 뒤쪽 낮은 언덕
    G = K.SB("kw_t_hill")
    for (x, y, r, z, c) in ((-34.0, -150.0, 46.0, -2.6, "#8fcb86"), (30.0, -165.0, 52.0, -1.6, "#9ad49a"), (0.0, -190.0, 90.0, -3.4, "#a8d8b4")):
        W.ball(G, (x, y, z - 14.0), r, 14.0, 14.0, M("kw_t_hill" + c[1:], c, 0.95, spec=0.05), 56, 28)
    G.build(shadows=False)
    # 뭉게구름
    G = K.SB("kw_t_cloud")
    m = W.sky_glow("kw_t_cloudm", "#ffffff", 1.0)
    for (x, z, s) in ((9.0, 14.0, 1.0), (-15.0, 25.0, 0.8), (-40.0, 10.0, 1.2), (42.0, 27.0, 1.2), (74.0, 12.0, 1.3), (-78.0, 26.0, 1.4)):
        for dx, dz, r in ((0.0, 0.0, 4.6), (-5.4, -1.3, 3.3), (5.6, -1.2, 3.5), (2.6, 2.6, 3.4), (-9.0, -2.4, 2.0), (9.4, -2.4, 2.1)):
            W.ball(G, (x + dx * s, -330.0 + dx * 0.3, z + dz * s), r * s, r * s * 0.6, r * s * 0.86, m, 32, 20)
    G.build(shadows=False)


def build(rng, lk):
    dark = lk.get("kw", "dark") == "dark"
    cs = ("#8a84a6", "#827c9e", "#958eae")
    seam = "#5f5a7c"
    stone, trim = M("kw_t_stone", "#9a93b2", 0.9, spec=0.15), M("kw_t_trim", "#7d7698", 0.9, spec=0.15)
    gold = M("kw_t_gold", "#d2a04e", 0.42, spec=0.55)
    cush = M("kw_t_cush", "#8c4a78", 0.9, spec=0.1)
    floor = W.slabs("kw_t_floor", ("#7f7898", "#777090", "#8880a0"), "#5a5474", 3.2, 2.6, 0.14, "xy")
    # ---------------- 바닥 + 남색 길
    B = K.Batch("kw_t_floor")
    B.box((0.0, (YB + YE) / 2 - 1.0, -0.4), (2 * X + 1.2, YE - YB + 3.2, 0.8), floor)
    B.build()
    K.rbox("kw_t_rug", (0.0, 7.4, 0.02), (4.4, 34.0, 0.14), M("kw_t_ruge", "#b98c4c", 0.9, spec=0.1), bevel=0.05)
    K.rbox("kw_t_rug2", (0.0, 7.4, 0.07), (3.7, 33.4, 0.16), M("kw_t_rugm", "#5a588c", 0.95, spec=0.05), bevel=0.05)
    # ---------------- 벽
    wx = W.slabs("kw_t_wx", cs, seam, 3.4, 1.85, 0.15, "xz", off=(0.0, 0.0))
    wy = W.slabs("kw_t_wy", cs, seam, 3.4, 1.85, 0.15, "yz", off=(0.0, 0.0))
    dw, dh = 2.3, 6.6
    B = K.Batch("kw_t_back")
    for sx in (-1, 1):
        B.box((sx * (dw + (X + 0.6 - dw) / 2), YB - 0.5, HT / 2 + 0.4), (X + 0.6 - dw, 1.0, HT + 0.8), wx)
    B.box((0.0, YB - 0.5, (dh + HT + 0.8) / 2), (2 * dw, 1.0, HT + 0.8 - dh), wx)
    B.build()
    for sx in (-1, 1):
        with K.cut((sx * X, 0.0, 0.0), (-sx, 0.0, 0.0)):
            B = K.Batch("kw_t_side")
            B.box((sx * (X + 0.5), (YB + YE) / 2, HW / 2), (1.0, YE - YB + 1.0, HW), wy)
            B.build()
            K.rbox("kw_t_kick", (sx * (X - 0.1), (YB + YE) / 2, 0.3), (0.5, YE - YB - 0.2, 0.9), trim, bevel=0.12)
            K.rbox("kw_t_corn", (sx * (X - 0.12), (YB + YE) / 2, HW - 0.1), (0.6, YE - YB - 0.2, 0.6), trim, bevel=0.12)
            for y in (-8.4, -2.4, 3.6, 9.6, 15.6, 21.6):                                        # 천장 갈비를 받치는 돌기둥
                K.rbox("kw_t_col", (sx * (X - 0.36), y, HW / 2 - 0.1), (0.96, 1.3, HW - 0.4), stone, bevel=0.14)
                K.rbox("kw_t_cap", (sx * (X - 0.44), y, HW - 0.12), (1.3, 1.7, 0.72), stone, bevel=0.14)
    # ---------------- 둥근 천장 (굵은 돌 켜 + 돌 갈비)
    B = K.SB("kw_t_vault")
    vm = K.planks("kw_t_vm", ("#6f6890", "#676088", "#776f98"), 2.0, 0.9, axis="y", seam="#4d4870")
    vs, fs = B.parts.setdefault(vm, ([], []))
    n, ys = 28, [YB - 0.6, (YB + YE) / 2, YE + 0.6]
    for y in ys:
        for q in range(n + 1):
            a, z = arc(q, n)
            vs.append((a, y, z))
    for j in range(2):
        for q in range(n):
            p = j * (n + 1) + q
            fs.append((p, p + 1, p + n + 2, p + n + 1))
    B.build()
    for y in (-8.4, -2.4, 3.6, 9.6, 15.6, 21.6):
        B = K.Batch("kw_t_rib")
        k = 9                                                                              # 쐐기돌 9개
        for i in range(k):
            pts = [arc(28 * (i + 0.035 + 0.93 * e / 4) / k, 28, 0.3) for e in range(5)] + [arc(28 * (i + 0.965 - 0.93 * e / 4) / k, 28, -0.75) for e in range(5)]
            W.loft(B, [[(a, yy, z) for a, z in pts] for yy in (y - 0.55, y + 0.55)], stone if i != 4 else trim)
        K.bev(B.build(), 0.07)
    # ---------------- 돌문
    B = K.Batch("kw_t_frame")
    for sx in (-1, 1):
        for i in range(4):
            B.box((sx * (dw + 0.5), YB + 0.22, 0.86 + 1.72 * i), (1.3, 0.8, 1.64), stone)
    B.box((0.0, YB + 0.3, dh + 0.72), (8.0, 0.96, 1.3), stone)
    B.box((0.0, YB + 0.2, dh + 1.66), (6.6, 0.7, 0.56), trim)
    K.bev(B.build(), 0.1)
    G = K.Batch("kw_t_sun")
    W.sun_mountain(G, 0.0, YB + 0.02, 9.95, 0.92, gold)
    K.smooth(G.build(), 35)
    K.rbox("kw_t_step", (0.0, YB + 1.0, 0.14), (5.8, 1.5, 0.5), trim, bevel=0.1)
    sx0 = -1.15 if dark else -4.9                                                           # 옆으로 밀리는 문짝 (화면 오른쪽으로)
    dy = YB - 1.45
    K.rbox("kw_t_door", (sx0, dy, dh / 2 + 0.1), (4.9, 0.8, dh + 0.5), M("kw_t_doorm", "#a49cba", 0.9, spec=0.15), bevel=0.14)
    if dark:
        G = K.Batch("kw_t_dsun")
        W.cyl(G, (sx0, dy + 0.3, 3.7), (0, 1, 0), 1.25, 0.3, gold, sides=48)
        W.torus(G, (sx0, dy + 0.46, 3.7), 1.7, 0.12, gold, "y", 52, 10)
        K.smooth(G.build(), 35)
    # 바깥
    if dark:
        B = K.Batch("kw_t_out")
        B.box((0.0, -30.0, -0.55), (60.0, 34.0, 0.9), M("kw_t_grass", "#4c5a9a", 0.95, spec=0.05))
        B.build()
        G = K.SB("kw_t_hill")
        for (x, y, r, h, c) in ((9.0, -52.0, 20.0, 9.0, "#434f92"), (-12.0, -58.0, 22.0, 11.0, "#3c478a"), (2.0, -70.0, 30.0, 13.0, "#35407e")):
            W.ball(G, (x, y, -2.0), r, 9.0, h, M("kw_t_hill" + c[1:], c, 0.95, spec=0.05), 48, 24)
        G.build(shadows=False)
    else:
        outside()
    if not dark:                                                                            # 바닥에 떨어지는 햇살
        K.area((0.0, YB - 1.0, 4.4), "#fff0c4", 900.0, size=4.6, rot=(math.radians(64), 0.0, 0.0))
        K.light((0.0, YB + 2.0, 3.6), "#fff0cc", 240.0, 1.4)
    else:
        K.light((1.7, YB + 0.9, 3.2), "#8fb0ff", 90.0, 0.8)
    # ---------------- 빈 받침대와 궤짝
    for x in (-7.7, 7.7):
        for y in (-5.4, 0.6, 6.6, 12.6):
            pedestal(x, y, stone, trim, cush, gold)
    wood, band, inner = M("kw_t_wood", "#8a5638", 0.65, spec=0.25), M("kw_t_band", "#b98a48", 0.42, spec=0.5), M("kw_t_inner", "#4a2c40", 0.95, spec=0.03)
    chest(5.5, -8.3, -14.0, wood, band, inner)
    chest(-5.5, -8.3, 14.0, wood, band, inner)
    # ---------------- 횃불
    e = 170.0 if dark else 110.0
    for sx in (-1, 1):
        with K.cut((sx * X, 0.0, 0.0), (-sx, 0.0, 0.0)):
            for y in (-5.4, 6.6, 18.6):
                W.torch(sx * X, y, 5.7, -sx, 0.0, 1.0, e)
        W.torch(sx * 4.55, YB, 5.5, 0.0, 1.0, 0.95, e * 0.75)
    # ---------------- 앞벽 (반대 샷)
    with K.cut((0.0, YE, 0.0), (0.0, -1.0, 0.0)):
        B = K.Batch("kw_t_front")
        B.box((0.0, YE + 0.5, HT / 2 + 0.4), (2 * X + 1.2, 1.0, HT + 0.8), wx)
        B.build()
        K.rbox("kw_t_fkick", (0.0, YE - 0.1, 0.3), (2 * X - 0.4, 0.5, 0.9), trim, bevel=0.12)
        G = K.Batch("kw_t_fsun")
        W.sun_mountain(G, 0.0, YE - 0.02, 6.6, 1.7, gold, -1)
        K.smooth(G.build(), 35)
        for x in (-6.4, 6.4):
            W.torch(x, YE, 5.7, 0.0, -1.0, 1.0, e * 0.7)
    # ---------------- 빛: 인물이 또렷하게
    K.front_fill("#d8d0ff" if dark else "#fff0e0", 0.62 if dark else 0.8)
    K.area((0.0, 8.0, 11.0), "#c8b8ff" if dark else "#ffeccc", 420.0 if dark else 520.0, size=11.0)
    K.area((0.0, 20.0, 11.0), "#c8b8ff" if dark else "#ffeccc", 260.0 if dark else 330.0, size=10.0)
    key = W.S.sun(1.25, 46.0, 34.0, "#ffd2a4" if dark else "#ffe8cc", 5.0, True)
    key.name = "kw_t_key"
