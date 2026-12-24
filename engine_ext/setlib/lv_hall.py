# -*- coding: utf-8 -*-
"""lv_hall: 마왕성 안 큰 방 (32편 engine_ext 2026-12, 전부 직접 모델링, 지어낸 양식, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 뒤: 계단 다섯 칸 (앞 끝 y -6.4, 한 칸 높이 0.55) 위 단 z 2.75, 거대한 돌 옥좌 (0, -12), 앉는 면 z 4.25. SEATS "throne".
- 뒷벽 y -20: 옥좌 위 천장 가까이 갈라진 둥근 창 (가운데 z 21.6, 반지름 4.2), 양옆 긴 붉은 깃발.
- 단 양옆 큰 기둥 한 쌍 (±8.95, -9) 과 뾰족한 돌 아치.
- 양옆: 돌기둥 줄 x ±12.6 (안쪽 끝 10.85), 기둥 사이 화로 x ±11.6. 옆 복도와 긴 창. 뾰족 천장 꼭대기 z 28.
- 무대 [-10..10, -6..20] 비움. 앞벽 y 36 (카메라가 넘어가면 숨음, 바닥·기둥은 y 58 까지 이어짐).
룩: lv_hall_dark, lv_hall_gold, lv_hall_dawn.
"""
import math

import lv_kitc as H

W, K, M = H.W, H.K, H.M
YB = -20.0
SH, N = 0.55, 5


def dais(m):
    """단 다섯 칸: 앞과 옆으로 둘러 내려오는 넓은 계단 + 가운데 융단."""
    for i in range(N):
        yf, hx, z = -6.4 - 0.85 * i, 7.1 - 0.28 * i, SH * (i + 1)
        K.rbox("lv_step", (0.0, (yf + YB) / 2, z - 0.4), (2 * hx, yf - YB, 0.8), m["cap"] if i % 2 else m["col"], bevel=0.09)
    B = K.Batch("lv_srug")
    for w, d, mt in ((6.0, 0.07, m["gold"]), (5.2, 0.14, m["rug"])):
        for i in range(N):                                                              # 디딤면과 앞면을 따라 꺾이는 융단
            yf, z = -6.4 - 0.85 * i, SH * (i + 1)
            back = yf - 0.86 if i < N - 1 else -10.6 - (0.0 if w > 5.5 else -0.4)
            B.box((0.0, (yf + d + back) / 2, z + d / 2 - 0.05), (w, yf + d - back, d + 0.1), mt)
            B.box((0.0, yf + d / 2 - 0.05, z - SH / 2), (w, d + 0.1, SH + 0.02), mt)
    B.build(shadows=False)


def throne(m, mood):
    """거대한 돌 옥좌: 넓은 앉는 돌, 두꺼운 팔걸이, 불꽃처럼 솟은 세 겹 등받이, 굵은 불씨 띠."""
    z0 = SH * N
    dk, lt = M("lv_thr", "#54405f", 0.6, spec=0.4), M("lv_thr2", "#79608a", 0.6, spec=0.4)
    em = H.glow({"gold": "#ffa838", "dawn": "#e8926a"}.get(mood, "#ff5c34"), {"gold": 1.6, "dawn": 0.9}.get(mood, 1.9))
    K.rbox("lv_t0", (0.0, -12.9, z0 + 0.25), (7.6, 5.2, 0.6), lt, bevel=0.12)
    K.rbox("lv_t1", (0.0, -12.5, z0 + 0.75), (4.6, 3.6, 1.3), dk, bevel=0.16)
    K.rbox("lv_t2", (0.0, -12.3, z0 + 1.38), (3.9, 3.1, 0.24), m["red"], bevel=0.1)
    for sx in (-1, 1):
        K.rbox("lv_arm", (sx * 2.85, -12.6, z0 + 1.55), (1.3, 4.0, 2.9), dk, bevel=0.2)
        K.rbox("lv_armt", (sx * 2.85, -12.45, z0 + 3.15), (1.65, 4.3, 0.55), lt, bevel=0.18)
        B = K.SB("lv_armb")
        W.ball(B, (sx * 2.85, -10.5, z0 + 3.35), 0.72, 0.62, 0.72, lt, 32, 20)
        B.build()
    # 등받이: 뒤에서 앞으로 세 겹 (바깥일수록 낮고 넓음)
    B = K.Batch("lv_tback")

    def slab(pts, y0, y1, mt):
        W.loft(B, [[(a, y, z0 + b) for a, b in pts][::-1] for y in (y0, y1)], mt)
    side = lambda s, c: [(s * a, b) for a, b in c][::(1 if s > 0 else -1)]              # noqa: E731
    for s in (-1, 1):
        slab(side(s, [(1.5, 0.2), (5.0, 0.2), (5.3, 4.2), (6.1, 8.4), (4.7, 6.9), (4.3, 9.0), (1.5, 9.0)]), -16.3, -15.0, dk)
        slab(side(s, [(1.2, 0.3), (3.9, 0.3), (4.0, 6.0), (4.5, 11.8), (3.1, 9.7), (1.2, 10.4)]), -15.8, -14.5, lt)
    slab([(-2.7, 0.4), (2.7, 0.4), (2.8, 8.0), (2.1, 10.6), (0.0, 14.6), (-2.1, 10.6), (-2.8, 8.0)], -15.3, -14.0, dk)
    slab([(-1.95, 1.0), (1.95, 1.0), (2.0, 7.4), (1.4, 8.6), (0.0, 9.6), (-1.4, 8.6), (-2.0, 7.4)], -14.6, -13.8, m["red"])
    H.flame_mark(B, 0.0, -13.94, z0 + 10.2, 1.15, em, 1, 0.16)
    K.bev(B.build(), 0.12)
    B = K.Batch("lv_ember")                                                             # 굵은 불씨 띠
    for s in (-1, 1):
        B.box((s * 3.35, -14.44, z0 + 5.6), (0.34, 0.3, 6.0), em)
        B.box((s * 2.85, -10.42, z0 + 1.55), (0.36, 0.3, 1.7), em)
    B.build(shadows=False)


def rose(m, mood):
    """갈라진 둥근 창: 두꺼운 돌 고리 두 겹, 여덟 갈래 굵은 창살, 큰 금 세 줄, 깨져 나간 두 조각."""
    x, y, z, R = 0.0, YB, 21.6, 4.2
    pane, pane2, hole = {"dark": (("#8c3452", 1.0), ("#a8445a", 1.0), ("#f08a72", 1.25)), "gold": (("#f6a63c", 1.1), ("#ffc268", 1.12), ("#ffe6b4", 1.3)),
                         "dawn": (("#ffbe8c", 1.06), ("#ffd2a4", 1.1), ("#fff0dc", 1.35))}[mood]
    B = K.Batch("lv_rose")
    W.cyl(B, (x, y - 0.5, z), (0, 1, 0), R + 1.35, 1.1, m["trim"], sides=72)
    sec = 8
    for i in range(sec):                                                                 # 창 조각
        a0, a1 = 2 * math.pi * i / sec, 2 * math.pi * (i + 1) / sec
        for r0, r1, k in ((0.0, 2.05, 0), (2.05, R + 0.1, 1)):
            c = hole if (i, k) in ((1, 1), (6, 1), (2, 0)) else (pane if (i + k) % 2 else pane2)
            am = [a0 + (a1 - a0) * j / 8 for j in range(9)]
            pts = ([(r1 * math.cos(a), r1 * math.sin(a)) for a in am] + ([(r0 * math.cos(a), r0 * math.sin(a)) for a in am[::-1]] if r0 else [(0.0, 0.0)]))
            W.loft(B, [[(x + p, yy, z + q) for p, q in pts][::-1] for yy in (y + 0.3, y + 0.7)], H.sky_glow("lv_pane_%s_%s" % (mood, c[0][1:]), *c))
    B.build(shadows=False)
    B = K.SB("lv_rosef")
    W.torus(B, (x, y + 0.66, z), R + 0.55, 0.62, m["cap"], "y", 72, 16)
    W.torus(B, (x, y + 0.72, z), 2.05, 0.26, m["cap"], "y", 56, 12)
    for i in range(sec):
        a = 2 * math.pi * i / sec
        K.capsule(B, (x + 0.3 * math.cos(a), y + 0.74, z + 0.3 * math.sin(a)), (x + (R + 0.2) * math.cos(a), y + 0.74, z + (R + 0.2) * math.sin(a)), 0.2, m["cap"], 14)
    W.ball(B, (x, y + 0.8, z), 0.62, 0.36, 0.62, m["gold"], 32, 16)
    B.build(shadows=False)
    ck = M("lv_crack", "#2c2033", 0.9, spec=0.05)                                        # 창에서 벽으로 번진 굵은 금
    B = K.Batch("lv_crack")
    for ln in (((1.0, 1.4), (2.0, 2.0), (2.6, 3.3), (3.9, 3.9), (4.9, 5.0)), ((-2.2, -0.6), (-3.1, -1.6), (-3.4, -2.7), (-4.6, -3.6), (-5.2, -5.4)), ((1.6, -1.5), (2.7, -1.9), (3.2, -3.0), (4.4, -3.3), (5.3, -4.4))):
        k = len(ln)
        wd = [0.12, 0.26, 0.32, 0.24, 0.03]
        L = [(p[0], p[1] + wd[j]) for j, p in enumerate(ln)]
        Q = [(p[0] + 0.1, p[1] - wd[j]) for j, p in enumerate(ln)]
        for j in range(k - 1):
            q = [L[j], Q[j], Q[j + 1], L[j + 1]]
            ar = sum(q[t][0] * q[(t + 1) % 4][1] - q[(t + 1) % 4][0] * q[t][1] for t in range(4))
            q = q if ar > 0 else q[::-1]
            W.loft(B, [[(x + a, yy, z + b) for a, b in q][::-1] for yy in (y - 0.2, y + 0.98 if j < 2 else y + 1.4 if j == 2 else y + 0.16)], ck)
    B.build(shadows=False)


def chancel(m):
    """옥좌 앞 양옆 큰 기둥 한 쌍과 그 위 뾰족한 돌 아치 (세로 화면에서도 기둥이 보이게)."""
    x, y, h = 8.95, -9.0, 14.6
    for sx in (-1, 1):
        H.column(sx * x, y, m, h)

    def cv(r):
        out = []
        for k in range(49):
            q = k / 48
            t, s = min(q, 1 - q) * math.pi, (1 if q <= 0.5 else -1)
            out.append((s * (x + r) * math.cos(t) ** 0.86, h + 0.3 + (8.6 + r) * math.sin(t) ** 1.08))
        return out
    B = K.Batch("lv_chan")
    for r0, r1, d, mt in ((-0.75, 0.75, 0.75, m["cap"]), (0.62, 1.35, 0.55, m["trim"])):
        W.loft(B, [[(o[0], y - d, o[1]), (o[0], y + d, o[1]), (i[0], y + d, i[1]), (i[0], y - d, i[1])] for o, i in zip(cv(r1), cv(r0))], mt)
    B.box((0.0, y, h + 9.0), (1.9, 1.9, 2.0), m["col"])
    B.build(shadows=False)


def build(rng, lk):
    mood = lk.get("lv", "dark")
    mood = mood if mood in ("dark", "gold", "dawn") else "dark"
    m, md = H.mats(), H.MOOD[mood]
    cols = [-15.6, -7.6, 0.4, 8.4, 16.4, 24.4, 32.4, 40.4, 48.4]
    H.nave(m, mood, YB, 58.0, cols, 36.0)
    B = K.Batch("lv_back")
    B.box((0.0, YB - 0.5, 14.5), (2 * H.WX + 1.0, 1.0, 30.0), m["wx"])
    B.build(shadows=False)
    K.rbox("lv_bband", (0.0, YB + 0.1, H.COLH + 0.9), (2 * H.CX, 0.7, 0.7), m["cap"], bevel=0.1)
    dais(m)
    chancel(m)
    throne(m, mood)
    rose(m, mood)
    for sx in (-1, 1):
        H.banner(sx * 8.2, YB + 0.12, 14.2, 3.0, 10.0, m)
        H.candles(sx * 5.2, -10.9, SH * N, 1.0, m, md["fire"] * 0.8)
        for y in (-3.6, 4.4, 12.4, 20.4, 28.4):
            H.brazier(sx * 12.3, y, 3.9, 1.05, m, md["fire"] if y in (-3.6, 4.4, 20.4) else 0.0)
    # 앞벽 큰 문 (반대로 볼 때)
    with K.cut((0.0, 36.0, 0.0), (0.0, -1.0, 0.0)):
        B = K.Batch("lv_fdoor")
        for g, d, mt in ((1.0, 0.3, m["cap"]), (0.0, 0.5, m["trim"])):
            o = H.door_arch(9.0 + 2 * g, 13.0 + g)
            W.loft(B, [[(a, 36.0 - q, b) for a, b in o] for q in (-0.2, d)], mt)
        B.box((0.0, 35.42, 6.3), (0.4, 0.3, 12.6), m["gold"])
        for sx in (-1, 1):
            H.flame_mark(B, sx * 2.2, 35.44, 5.6, 1.3, m["gold"], -1, 0.16)
        B.build(shadows=False)
        for sx in (-1, 1):
            H.banner(sx * 8.6, 35.88, 14.2, 3.0, 10.0, m, -1)
    # 빛
    H.lighting(mood)
    if mood == "dark":
        K.light((0.0, -9.2, 9.5), "#ff9a70", 260.0, 1.2)                                  # 옥좌에 앉은 얼굴
        K.light((0.0, -18.0, 15.0), "#d84a5a", 420.0, 1.5)
    elif mood == "gold":
        K.light((0.0, -9.2, 9.5), "#ffd684", 320.0, 1.2)
        K.light((0.0, -17.6, 15.5), "#ffcc66", 900.0, 1.8)
        H.spot((0.0, -18.0, 21.0), (0.0, 7.0, 0.0), 46.0, 9000.0, "#ffd070", 2.0)
    else:
        K.light((0.0, -9.2, 9.5), "#ffe0c0", 240.0, 1.2)
        K.light((0.0, -17.4, 17.0), "#ffd8a8", 500.0, 1.8)
        H.spot((0.0, -18.0, 21.4), (1.6, 6.0, 0.0), 24.0, 26000.0, "#ffdca8", 0.5)        # 창에서 바닥으로 떨어지는 아침 햇살
