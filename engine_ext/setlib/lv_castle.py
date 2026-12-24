# -*- coding: utf-8 -*-
"""lv_castle: 마왕성 앞마당 (32편 engine_ext 2026-12, 전부 직접 모델링, 지어낸 양식, 글씨·문장 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5). 빈 무대 [-9..9, -8..18] (우리 자리 빼고)
- 성벽 앞면 y -16, 높이 12. 성문 가운데 폭 7.2, 꼭대기 높이 8.8. 기본은 닫힘, 룩에 +gate_open 을 붙이면 안쪽으로 활짝 열림.
- 우리: 가운데 (6,-4), x 4..8, y -6..-2, 창살 높이 5.9. 앞(+y) 문자리 x 4.7..7.1 은 열려 있고 문짝은 화면 왼쪽 바깥으로 젖혀짐.
- 화로 (±4.6,-12.6), 가시덤불은 x ±11 바깥과 성벽 아래. 옆담 x ±17, 앞담 y 38 (카메라가 뒤로 가면 숨음).
룩: lv_castle_dusk
"""
import math

import lv_kitd as V
import yg_kita as YG

K, W, M, C = V.K, V.W, V.M, V.K.C


def crenel(B, x0, x1, y, z, m, axis="x", w=1.7, t=1.0):
    """굵은 성가퀴 (뾰족하게 깎은 머리)."""
    n = max(1, int(round((x1 - x0) / 3.0)))
    p = (x1 - x0) / n
    for i in range(n):
        c = x0 + p * (i + 0.5)
        P = [(-w / 2, -0.3), (w / 2, -0.3), (w / 2, 1.1), (0.0, 1.8), (-w / 2, 1.1)]
        if axis == "x":
            K.loft(B, [[(c + a, yy, z + b) for a, b in P][::-1] for yy in (y - t / 2, y + t / 2)], m)
        else:
            K.loft(B, [[(xx, c + a, z + b) for a, b in P] for xx in (y - t / 2, y + t / 2)], m)


def leaf(name, s, opened, wood, iron, gold):
    """성문 한 짝 (s=+1: +x 쪽). 경첩 쪽을 원점으로 만들고 놓음."""
    half = [(x, z) for x, z in V.arch_pts(4.1, 5.0, 9.6) if x <= 1e-6]                      # -x 쪽 반
    pts = [(x + 4.1, z) for x, z in half]                                                    # 경첩 0 .. 가운데 4.1
    pts = [(0.0, 0.08)] + pts + [(4.04, 9.5), (4.04, 0.08)]
    pts = [p for i, p in enumerate(pts) if i == 0 or math.dist(p, pts[i - 1]) > 0.02]
    pts = [(min(x, 4.04), z) for x, z in pts]
    pts = pts[::-1] if s < 0 else [(-x, z) for x, z in pts]                                  # 반시계로
    e = V.bpy.data.objects.new(name, None)
    V.S._link(e)
    C.profile(name + "b", pts, 0.5, wood, bevel=0.05, parent=e)
    d = -s
    for z in (1.5, 4.4):
        K.rbox(name + "i", (d * 2.3, 0.0, z), (3.1, 0.74, 0.5), iron, bevel=0.08, parent=e)
        for x in (1.35, 2.3, 3.25):
            for yy in (-1, 1):
                B = K.SB(name + "g")
                K.ball(B, (d * x, yy * 0.38, z), 0.17, 0.12, 0.17, gold, 20, 12)
                for o in B.build():
                    o.parent = e
    if opened:
        e.location = (s * 4.2, -18.95, 0.0)
        e.rotation_euler = (0.0, 0.0, math.radians(s * 96.0))
    else:
        e.location = (s * 4.1, -18.75, 0.0)


def cage(iron, trim):
    x0, x1, y0, y1, h = 4.0, 8.0, -6.0, -2.0, 5.9
    d0, d1 = 4.7, 7.1                                                                       # 문자리
    B = K.Batch("lv_c_cagef")
    for x in (x0, x1):
        for y in (y0, y1):
            B.box((x, y, h / 2), (0.46, 0.46, h + 0.4), trim)
    for z in (0.12, h):
        hh = 0.4 if z < 1 else 0.44
        B.box((6.0, y0, z), (3.7, 0.36, hh), trim)
        for x in (x0, x1):
            B.box((x, -4.0, z), (0.36, 3.7, hh), trim)
    B.box((6.0, y1, h), (3.7, 0.36, 0.44), trim)
    K.bev(B.build(), 0.05)
    B = K.Batch("lv_c_cagebar")
    bar = lambda x, y: W.cyl(B, (x, y, -0.1), (0, 0, 1), 0.15, h + 0.1, iron, sides=20)      # noqa: E731
    for k in range(1, 5):
        bar(x0 + 0.8 * k, y0)
        bar(x0, y0 + 0.8 * k)
        bar(x1, y0 + 0.8 * k)
    bar(d0 - 0.12, y1)
    bar(d1 + 0.12, y1)
    K.smooth(B.build(), 40)
    B = K.Batch("lv_c_cagetop")                                                             # 네모뿔 지붕
    sq = lambda a, z: [(6.0 - a, -4.0 - a, z), (6.0 + a, -4.0 - a, z), (6.0 + a, -4.0 + a, z), (6.0 - a, -4.0 + a, z)]     # noqa: E731
    K.loft(B, [sq(2.1, h + 0.16), sq(2.46, h + 0.22), sq(2.46, h + 0.5), sq(1.3, h + 1.15), sq(0.32, h + 2.0)], trim)
    K.bev(B.build(), 0.06)
    B = K.SB("lv_c_cagek")
    K.ball(B, (6.0, -4.0, h + 2.2), 0.42, 0.42, 0.42, M("lv_c_gold", "#c88a48", 0.42, spec=0.5), 28, 16)
    B.build()
    # 열린 문짝: 경첩 (7.3, -1.7) 에서 바깥(화면 왼쪽 앞)으로
    a = math.radians(38.0)
    u = (math.cos(a), math.sin(a))
    hx, hy, w = 7.34, -1.56, 2.2
    P = lambda t: (hx + u[0] * t, hy + u[1] * t)                                            # noqa: E731
    B = K.Batch("lv_c_cdoorf")
    for z in (0.42, 2.9, 5.35):
        q = P(w / 2)
        B.box((q[0], q[1], z), (w - 0.1, 0.34, 0.36), trim, math.degrees(a))
    K.bev(B.build(), 0.05)
    B = K.Batch("lv_c_cdoorb")
    for t in (0.0, w / 3, 2 * w / 3, w):
        q = P(t)
        W.cyl(B, (q[0], q[1], 0.16), (0, 0, 1), 0.19 if t in (0.0, w) else 0.14, 5.45, iron, sides=20)
    K.smooth(B.build(), 40)


def build(rng, lk):
    opened = bool(lk.get("gate_open"))
    cs = ("#43364f", "#493b57", "#3e3149")
    wall = W.slabs("lv_c_wall", cs, "#30263b", 4.6, 2.5, 0.16, "xz")
    wally = W.slabs("lv_c_wally", cs, "#30263b", 4.6, 2.5, 0.16, "yz")
    trim, tw = M("lv_c_trim", "#6d5a80", 0.8, spec=0.2), M("lv_c_tower", "#42354f", 0.88, spec=0.15)
    cap, iron, gold = M("lv_c_cap", "#7c2f44", 0.7, spec=0.25), M("lv_c_iron", "#7f7796", 0.45, spec=0.5), M("lv_c_gold", "#c88a48", 0.42, spec=0.5)
    win = K.glow("#ff8a4a", 1.7)
    # ---------------- 땅
    floor = W.slabs("lv_c_floor", ("#84728e", "#8b7995", "#7e6c88"), "#6d5c78", 4.0, 4.0, 0.16, "xy", 0.92, (1.3, 0.0))
    V.S.plane("lv_c_yard", -17.0, -17.0, 17.0, 38.0, 0.0, floor)
    f = lambda x, y: (0.0 if abs(x) < 17.5 and -46 < y < 60 else -0.5 + 0.7 * math.sin(x * 0.08) * math.sin(y * 0.06)) - 0.08                     # noqa: E731
    K.grid_mesh("lv_c_ground", K.steps((-170, -18, 8), (-18, 18, 4), (18, 170, 8)), K.steps((-170, -46, 8), (-46, 62, 4), (62, 170, 8)), f, M("lv_c_dirt", "#6e4a5c", 0.95, spec=0.05))
    # ---------------- 성벽과 성문
    H = 12.0
    A = V.arch_pts(3.7, 5.0, 8.9)
    C.profile("lv_c_gatew", [(5.4, -0.4), (5.4, H), (-5.4, H), (-5.4, -0.4), (-3.7, -0.4)] + A + [(3.7, -0.4)], 2.4, wall, bevel=0.04, loc=(0.0, -17.2, 0.0))
    B = K.Batch("lv_c_wallb")
    for s in (-1, 1):
        B.box((s * 14.2, -17.2, H / 2 - 0.7), (17.5, 2.2, H + 0.6), wall)
    B.build()
    B = K.Batch("lv_c_cren")
    for s in (-1, 1):
        crenel(B, min(s * 9.6, s * 22.5), max(s * 9.6, s * 22.5), -16.55, H - 0.4, trim, t=1.3)
    crenel(B, -4.6, 4.6, -16.45, H, trim, t=1.3)
    K.bev(B.build(), 0.06)
    K.rbox("lv_c_cord", (0.0, -15.96, 10.4), (9.6, 0.5, 0.6), trim, bevel=0.1)
    B = K.Batch("lv_c_archf")                                                              # 아치 테
    P = [(-3.7, -0.3)] + A + [(3.7, -0.3)]
    rings = []
    for i, (x, z) in enumerate(P):
        a, b = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]
        tx, tz = b[0] - a[0], b[1] - a[1]
        q = math.hypot(tx, tz)
        nx, nz = -tz / q, tx / q
        if abs(x) < 1e-6:
            nx, nz = 0.0, 1.25
        rings.append([(x + nx * o, yy, z + nz * o) for o, yy in ((-0.12, -15.55), (0.75, -15.55), (0.75, -16.3), (-0.12, -16.3))])
    K.loft(B, rings, trim)
    K.bev(B.build(), 0.07)
    wood = K.planks("lv_c_door", ("#5e3040", "#66364a", "#582c3c"), 0.88, 0.75, seam="#43222f")
    for s in (-1, 1):
        leaf("lv_c_leaf%d" % s, s, opened, wood, iron, gold)
    if opened:                                                                             # 문 안: 안뜰 길과 불빛
        V.S.plane("lv_c_in", -7.0, -40.0, 7.0, -17.02, 0.0, floor)
        K.light((0.0, -24.0, 5.5), "#ffb070", 900.0, 1.2)
        B = K.Batch("lv_c_hall")                                                           # 안뜰 끝의 불 켜진 문
        for w, z1, zt, y, m in ((3.0, 4.4, 7.6, -40.2, trim), (2.3, 4.2, 6.8, -40.05, K.glow("#ff9a54", 1.2))):
            K.loft(B, [[(x, yy, z) for x, z in [(-w, -0.3)] + V.arch_pts(w, z1, zt) + [(w, -0.3)]] for yy in (y, y - 0.8)], m)
        B.build()
    # ---------------- 탑
    for s in (-1, 1):
        V.tower("lv_c_t%d" % s, s * 7.5, -16.6, 2.5, 15.0, 8.5, tw, cap, trim, win, gold, wins=((0.0, 0.6),))
        V.tower("lv_c_s%d" % s, s * 23.5, -17.0, 3.2, 17.5, 10.0, tw, cap, trim, win, gold, wins=((-s * 40.0, 0.62),))
    V.tower("lv_c_k0", 0.6, -50.0, 5.0, 28.0, 15.0, tw, cap, trim, win, gold, 40, ((-24.0, 0.7), (24.0, 0.7)))
    V.tower("lv_c_k1", 11.5, -38.0, 3.2, 21.0, 11.0, tw, cap, trim, win, gold, wins=((-12.0, 0.68),))
    V.tower("lv_c_k2", -10.0, -37.0, 3.4, 18.0, 11.0, tw, cap, trim, win, gold, wins=((10.0, 0.67),))
    V.tower("lv_c_k3", -20.0, -46.0, 3.8, 25.0, 13.0, tw, cap, trim, win, gold, wins=((14.0, 0.67),))
    V.tower("lv_c_k4", 22.0, -48.0, 3.8, 23.0, 13.0, tw, cap, trim, win, gold, wins=((-14.0, 0.67),))
    B = K.Batch("lv_c_keep")
    B.box((0.5, -44.0, 8.0), (38.0, 7.0, 17.0), tw)
    B.build()
    # ---------------- 옆담, 앞담
    for s in (-1, 1):
        with K.cut((s * 17.0, 0.0, 0.0), (-s, 0.0, 0.0)):
            B = K.Batch("lv_c_side%d" % s)
            B.box((s * 17.8, 10.9, 3.6), (1.8, 54.0, 8.0), wally)
            crenel(B, -15.4, 37.0, s * 17.8, 7.6, trim, "y")
            K.bev(B.build(), 0.06)
    with K.cut((0.0, 38.0, 0.0), (0.0, -1.0, 0.0)):
        B = K.Batch("lv_c_front")
        for s in (-1, 1):
            B.box((s * 13.0, 38.9, 3.3), (14.0, 1.8, 7.4), wall)
            crenel(B, min(s * 9.0, s * 19.0), max(s * 9.0, s * 19.0), 38.9, 7.0, trim)
        K.bev(B.build(), 0.06)
        for s in (-1, 1):
            V.tower("lv_c_f%d" % s, s * 7.2, 39.0, 1.9, 10.0, 6.0, tw, cap, trim, win, gold, wins=((180.0, 0.6),))
    # ---------------- 우리, 화로, 가시덤불
    cage(iron, trim)
    for s in (-1, 1):
        V.brazier(s * 4.6, -12.6, 1.0, 260.0)
    th, tip = M("lv_c_thorn", "#4f3a52", 0.8, spec=0.18), M("lv_c_tip", "#a0607a", 0.65, spec=0.25)
    for i, (x, y, s) in enumerate(((11.8, -12.6, 1.5), (-11.4, -12.4, 1.6), (-13.6, -8.0, 1.2), (14.0, -7.2, 1.3), (13.6, 1.5, 1.2), (-13.4, 4.0, 1.35),
                                   (-13.8, 14.0, 1.2), (13.8, 12.0, 1.3), (13.0, 26.0, 1.4), (-13.0, 28.0, 1.4), (11.5, 34.0, 1.3), (-11.5, 34.4, 1.3))):
        V.bramble("lv_c_br%d" % i, x, y, s, th, tip, rng)
    # ---------------- 뾰족한 산과 큰 저녁 해
    for i, (yb, h0, amp, c) in enumerate(((-120.0, 24.0, 13.0, "#6a3048"), (-190.0, 42.0, 22.0, "#8a3c4c"))):
        m = M("lv_c_mt%d" % i, c, 0.98, spec=0.02)
        YG.ridge("lv_c_mb%d" % i, yb, h0, amp, 0.8 + 2.1 * i, m, -260.0, 260.0)
        YG.ridge("lv_c_mf%d" % i, -yb + 20.0, h0, amp, 3.7 + 1.7 * i, m, -260.0, 260.0, back=-1.0)
    G = K.SB("lv_c_sun")
    K.ball(G, (-270.0, -900.0, 250.0), 84.0, 4.0, 84.0, W.sky_glow("lv_c_sunm", "#ffb070", 1.15), 64, 32)
    G.build(shadows=False)
    K.front_fill("#f4d8e4", 0.55)
