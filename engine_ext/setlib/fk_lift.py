# -*- coding: utf-8 -*-
"""fk_lift: 36편 내려가는 승강기 안 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 놋쇠 방: x ±3.3, y -2.6..15, 천장 9. 뒤(y -2.6)에 닫힌 두 짝 문 (폭 4, 높이 6.8). 문마다 둥근 창, 빛줄이 위로 지나감 (48 반복, 내려가는 느낌).
- 문 위 (z 7.75) 반달 층 표시판: 굵은 화살표가 1→72 프레임에 위에서 아래로 돌고 멈춤. 천장에 둥근 등.
룩: fk_lift_go
"""
import math

import bpy

import fk_kitb as W
import sets as S

X, YB, YE, CEIL = 3.3, -2.6, 15.0, 9.0


def door(m):
    n = 40
    circ = lambda x, z, r: [(x + r * math.cos(W.TAU * i / n), z + r * math.sin(W.TAU * i / n)) for i in range(n)]      # noqa: E731
    d = W.Shape()
    for s in (-1, 1):
        cx, wz, r = s * 1.0, 5.4, 0.6
        # 둥근 구멍이 난 문짝: 네모 테두리 점을 원과 같은 각도로 맞춘 고리
        out = []
        hw, up, dn = 0.97, 6.8 - wz, wz - 0.02
        cor = [math.atan2(up, hw) % W.TAU, math.atan2(up, -hw) % W.TAU, math.atan2(-dn, -hw) % W.TAU, math.atan2(-dn, hw) % W.TAU]
        ang = sorted([W.TAU * i / n for i in range(n) if min(abs(W.TAU * i / n - v) for v in cor) > 0.03] + cor)
        for a in ang:
            c, q = math.cos(a), math.sin(a)
            t = min(hw / abs(c) if abs(c) > 1e-6 else 1e9, (up / q) if q > 1e-6 else ((dn / -q) if q < -1e-6 else 1e9))
            out.append((cx + c * t, wz + q * t))
        d.ring(out, [(cx + r * math.cos(a), wz + r * math.sin(a)) for a in ang], -0.2, 0.12, m["brass"], 0.0)
        d.ring(circ(cx, wz, r + 0.2), circ(cx, wz, r - 0.03), 0.02, 0.26, m["brass3"], 0.05)
        W.box(d, cx - 0.66, cx + 0.66, 0.05, 0.2, 0.6, 3.5, m["brass2"], 0.05)
        W.box(d, cx - 0.5, cx + 0.5, 0.1, 0.27, 0.8, 3.3, m["brass"], 0.05)
        W.box(d, cx - s * 0.78 - 0.09, cx - s * 0.78 + 0.09, 0.05, 0.34, 3.0, 4.2, m["cream"], 0.06)
    ob = S._link(bpy.data.objects.new("fk_ldoor", d.done("fk_ldoor")))
    ob.location = (0.0, YB - 0.25, 0.0)
    B = W.Batch("fk_shaft")                                                                                   # 창 뒤 통로: 남색 벽과 위로 지나가는 빛줄
    B.box((0.0, YB - 1.3, 5.4), (4.6, 0.2, 2.6), m["dark"])
    B.build(shadows=False)
    g = W.glow("#ffd88c", 1.6)
    for k in range(3):
        r = W.rbox("fk_band", (0.0, YB - 0.95, 5.4), (4.4, 0.16, 0.42), g, bevel=0.07)
        W.drive(r, "location", "5.4-2.4+(((frame/48.0)+%.4f)%%1.0)*4.8" % (k / 3.0), 2)


def dial(m):
    cz, y = 7.62, YB
    n = 28
    arc = lambda r: [(r * math.cos(math.pi * i / n), cz + r * math.sin(math.pi * i / n)) for i in range(n + 1)]        # noqa: E731
    d = W.Shape()
    d.prism([(1.3, cz - 0.16)] + arc(1.3) + [(-1.3, cz - 0.16)], -0.1, 0.16, m["brass2"], 0.05)
    d.prism([(1.12, cz - 0.04)] + arc(1.12) + [(-1.12, cz - 0.04)], 0.0, 0.24, m["cream"], 0.04)
    for a in (22, 56, 90, 124, 158):
        W.disc(d, 0.88 * math.cos(math.radians(a)), cz + 0.88 * math.sin(math.radians(a)), 0.11, 0.1, 0.31, m["orange"] if a == 158 else m["brass2"], 20)
    ob = S._link(bpy.data.objects.new("fk_dial", d.done("fk_dial")))
    ob.location = (0.0, y, 0.0)
    d = W.Shape()
    d.prism([(-0.09, 0.0), (0.09, 0.0), (0.09, 0.4), (0.24, 0.4), (0.0, 0.74), (-0.24, 0.4), (-0.09, 0.4)], 0.0, 0.12, W.M("fk_needle", "#c8402f", 0.6, spec=0.2), 0.03)
    W.disc(d, 0.0, 0.0, 0.19, -0.04, 0.18, m["brass3"], 22)
    a = S._link(bpy.data.objects.new("fk_arrow", d.done("fk_arrow")))
    a.location = (0.0, y + 0.36, cz + 0.08)
    W.drive(a, "rotation_euler", "%.4f+%.4f*(3*min(1,max(0,(frame-1)/71.0))**2-2*min(1,max(0,(frame-1)/71.0))**3)" % (math.radians(62), math.radians(-124)), 1)


def build(rng, lk):
    m = W.mats()
    ym = (YB + YE) / 2
    F = W.Batch("fk_lf")
    F.box((0.0, ym, -0.5), (2 * X + 1.0, YE - YB + 1.6, 1.0), W.concrete("fk_lfloor", "#7c6250", "#705846", "#886c58"))
    F.build()
    B = W.Batch("fk_lback")
    W.wall_open(B, "x", YB, 1, -X - 0.4, X + 0.4, CEIL + 0.1, [(0.0, 4.0, 0.0, 6.8)], m["brass"])
    B.build()
    for s in (-1, 1):
        W.rbox("fk_jamb", (s * 2.15, YB + 0.02, 3.5), (0.42, 0.5, 7.2), m["brass3"], bevel=0.09)
    W.rbox("fk_lint", (0.0, YB + 0.04, 6.95), (4.9, 0.6, 0.42), m["brass3"], bevel=0.09)
    door(m)
    dial(m)
    for s in (-1, 1):
        with W.cut((s * (X - 0.3), 0.0, 0.0), (-s, 0.0, 0.0)):
            B = W.Batch("fk_lside%d" % (s + 1))
            W.wall_open(B, "y", s * X, -s, YB - 0.44, YE + 0.4, CEIL + 0.1, [], m["brass"])
            B.build()
            for i in range(5):
                y = -0.7 + 3.5 * i
                W.rbox("fk_lp", (s * (X - 0.03), y, 6.1), (0.24, 2.9, 3.6), m["brass3"], bevel=0.1)
                W.rbox("fk_lp2", (s * (X - 0.1), y, 6.1), (0.24, 2.4, 3.1), m["brass"], bevel=0.1)
                W.rbox("fk_lp3", (s * (X - 0.03), y, 1.8), (0.24, 2.9, 2.6), m["brass2"], bevel=0.1)
            G = W.SB("fk_lrail")
            W.capsule(G, (s * (X - 0.42), YB + 0.6, 3.68), (s * (X - 0.42), YE - 0.5, 3.68), 0.17, m["cream"], 20)
            for i in range(6):
                W.capsule(G, (s * (X - 0.42), -1.2 + 3.1 * i, 3.68), (s * (X + 0.1), -1.2 + 3.1 * i, 3.68), 0.11, m["brass3"], 14)
            G.build()
    with W.cut((0.0, YE - 0.2, 0.0), (0.0, -1.0, 0.0)):
        B = W.Batch("fk_lfront")
        B.box((0.0, YE + 0.25, CEIL / 2), (2 * X + 0.9, 0.5, CEIL + 0.3), m["brass"])
        B.build()
        W.rbox("fk_lfp", (0.0, YE - 0.04, 5.0), (4.8, 0.24, 5.4), m["brass3"], bevel=0.1)
        W.rbox("fk_lfp2", (0.0, YE - 0.12, 5.0), (4.2, 0.24, 4.8), m["brass"], bevel=0.1)
    with W.cut((0.0, 0.0, CEIL - 0.1), (0.0, 0.0, -1.0)):
        B = W.Batch("fk_lceil")
        B.box((0.0, ym, CEIL + 0.3), (2 * X + 0.94, YE - YB + 0.94, 0.6), m["brass2"])
        B.build()
        G = W.SB("fk_lamp")
        for y in (1.2, 8.4):
            W.loft(G, [W.oval(0.0, y, CEIL + h, r, r, 40) for r, h in ((1.4, 0.1), (1.4, -0.12), (1.3, -0.24), (1.02, -0.24))], m["brass3"], True, True)
            W.ball(G, (0.0, y, CEIL - 0.18), 1.04, 1.04, 0.36, W.glow("#ffedb8", 1.6), 40, 18)
        G.build(shadows=False)
    for y in (1.2, 8.4):
        W.area((0.0, y, CEIL - 0.9), "#ffd9a0", 210.0, size=2.6)
    W.front_fill("#fff0dc", 0.6)
    W.back_fill("#ffe6c4", 0.4)
    W.top_key("#ffeccc", 0.7)
