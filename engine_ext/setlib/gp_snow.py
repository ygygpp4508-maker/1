# -*- coding: utf-8 -*-
"""gp_snow: 26편 30년 전 눈길 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 눈길 x -6..6, y -60..45 완전히 평평 (z=0). 바퀴 자국 두 줄은 재질 안의 색. 길 밖은 눈둔덕 (높이 0.9 까지).
- 양옆 x ±9 너머 낮은 지붕 마을 집, 앞에 낮은 돌담(눈 덮임), 둥근 눈나무. 길 끝 언덕 위로 멀리 종탑 (-7,-118).
- 가로등 하나 (6.9,-9). 눈사람 (-7.7,-8.6).
- 눈송이는 세트에 없음: 소품 gp_snowfall 을 (0,0,0) 에 놓음.
룩: gp_snow_day.
"""
import math
import random

import gp_kitc as K


def gz(x, y):
    a = abs(x)
    z = 0.9 * K.ss((a - 6.3) / 2.4) * (0.8 + 0.2 * math.sin(y * 0.35 + x)) if a > 6.3 else 0.0
    far = K.ss((-y - 62.0) / 60.0)
    return z + far * (9.0 + 3.0 * math.sin(x * 0.045 + 0.8)) + K.ss((a - 26.0) / 50.0) * 7.0 + K.ss((y - 48.0) / 30.0) * 8.0


def roof(B, x, y, z, w, d, h, yaw, snow, eave):
    """박공 지붕: 처마 판 + 그 위 두꺼운 눈 (둥근 모서리는 bevel). 용마루는 길이 방향(d)."""
    c, s = math.cos(yaw), math.sin(yaw)

    def prism(hw, hd, z0, t, m, lift):
        """지붕 두 면을 두께 t 로."""
        vs, fs = B.parts.setdefault(m, ([], []))
        o = len(vs)
        pr = [(-hw, z0 + lift), (0.0, z0 + h + lift), (hw, z0 + lift), (hw, z0 + lift + t), (0.0, z0 + h + lift + t), (-hw, z0 + lift + t)]
        for yy in (-hd, hd):
            for (u, zz) in pr:
                vs.append((x + u * c - yy * s, y + u * s + yy * c, zz))
        fs += [(o, o + 5, o + 4, o + 1), (o + 1, o + 4, o + 3, o + 2), (o + 6, o + 7, o + 10, o + 11), (o + 7, o + 8, o + 9, o + 10)]
        fs += [(o + i, o + (i + 1) % 6, o + 6 + (i + 1) % 6, o + 6 + i) for i in range(6)]
    prism(w / 2 + 0.7, d / 2 + 0.6, z, 0.3, eave, 0.0)
    prism(w / 2 + 0.62, d / 2 + 0.66, z, 0.62, snow, 0.24)


def build(rng, lk):
    rng = random.Random(2603)

    def mk(nm):
        n = K.Nodes(nm, 0.9, 0.12)
        col = n.blotch("#f6f7fa", "#e9edf5", 0.09)
        wob = n.math("MULTIPLY", n.math("SINE", n.math("MULTIPLY", n.y, 0.16)), 0.35)
        ax = n.math("ABSOLUTE", n.math("SUBTRACT", n.math("ABSOLUTE", n.math("SUBTRACT", n.x, wob)), 2.6))      # 바퀴 자국 (부드러운 가장자리)
        r = n.nt.nodes.new("ShaderNodeMapRange")
        r.interpolation_type = "SMOOTHSTEP"
        r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = 0.85, 0.35
        r.inputs["To Max"].default_value = 0.75
        n.nt.links.new(ax, r.inputs["Value"])
        return n.done(n.mix(r.outputs["Result"], col, "#d3dbea"))
    snow = K.cached("gp_sn_ground", mk)
    cap = K.M("gp_sn_cap", "#f8f9fc", 0.9, spec=0.1)
    K.grid_mesh("gp_sn_ground", K.steps((-260, -70, 19), (-70, -6, 1.6), (-6, 6, 3), (6, 70, 1.6), (70, 260, 19)),
                K.steps((-240, -130, 22), (-130, 50, 2.0), (50, 90, 5), (90, 200, 22)), gz, snow)
    # ---------------- 집 (양옆)
    B, G, W = K.Batch("gp_sn_house"), K.SB("gp_sn_round"), K.Batch("gp_sn_flat")
    walls = ("#d9b48c", "#c98f78", "#a9b4b8", "#d8c49c", "#b79a8c", "#c8a684")
    eave, wood = K.M("gp_sn_eave", "#6e5348", 0.85), K.M("gp_sn_wood", "#8a674e", 0.8)
    frame, warm = K.M("gp_sn_frame", "#f3e8d4", 0.7), K.glow("#ffd48c", 1.5)
    stone = K.noise("gp_sn_stone", "#a59c98", "#978e8c", scale=0.5, rough=0.92)
    i = 0
    for s in (-1, 1):
        for k in range(9):
            y = 30.0 - k * 11.0 + (4.0 if s > 0 else 0.0) + rng.uniform(-0.8, 0.8)
            d, w, h = rng.uniform(6.6, 7.8), rng.uniform(5.8, 6.6), rng.uniform(3.7, 4.6)
            x = s * (8.9 + w / 2 + rng.uniform(-0.1, 0.5))
            z = gz(x, y)
            B.box((x, y, z + h / 2 - 0.8), (w, d, h + 1.6), K.M("gp_sn_wl%d" % (i % 6), walls[i % 6], 0.92, spec=0.08))
            roof(W, x, y, z + h - 0.1, w, d, 2.2, 0.0, cap, eave)
            fx = x - s * w / 2                                                                    # 길 쪽 벽: 문과 창
            dy = -d * 0.24 if i % 2 else d * 0.24
            B.box((fx - s * 0.02, y + dy, z + 1.5), (0.24, 1.7, 3.2), frame)
            B.box((fx - s * 0.1, y + dy, z + 1.4), (0.24, 1.3, 2.9), wood)
            B.box((fx - s * 0.02, y - dy, z + 2.4), (0.24, 2.1, 1.7), frame)
            B.box((fx - s * 0.1, y - dy, z + 2.4), (0.24, 1.6, 1.2), warm)
            fy = y + d / 2                                                                        # 카메라 쪽 벽 창
            B.box((x, fy + 0.02, z + 2.4), (2.3, 0.24, 1.8), frame)
            B.box((x, fy + 0.1, z + 2.4), (1.8, 0.24, 1.3), warm if i % 3 else K.M("gp_sn_win", "#7c8ba4", 0.4))
            if i % 2 == 0:                                                                        # 굴뚝
                B.box((x + s * 1.3, y - d * 0.2, z + h + 1.9), (0.95, 0.95, 2.6), stone)
                B.box((x + s * 1.3, y - d * 0.2, z + h + 3.3), (1.25, 1.25, 0.5), cap)
            # 집 앞 낮은 돌담 + 쌓인 눈
            K.rbox("gp_sn_wall", (s * 7.35, y, 0.75), (0.7, d - 1.2, 1.4), stone, bevel=0.12)
            K.rbox("gp_sn_wallc", (s * 7.35, y, 1.56), (1.05, d - 0.9, 0.5), cap, bevel=0.22, seg=4)
            i += 1
    K.bev(B.build(), 0.06)
    K.bev(W.build(), 0.13, 3)
    # ---------------- 눈나무
    bark = K.M("gp_sn_bark", "#6f5a50", 0.95)
    pine, pine2 = K.M("gp_sn_pine", "#6f9484", 0.95, spec=0.05), K.M("gp_sn_pine2", "#7ea292", 0.95, spec=0.05)
    trees = [(8.6, 28.5 - 11.0 * j, 0.95) for j in (0, 2, 3, 5, 7)] + [(-8.6, 24.5 - 11.0 * j, 0.95) for j in (1, 2, 4, 6, 7)] + [(9.0, -66.0, 1.3), (-9.5, -68.0, 1.4)]      # 집 사이 빈 자리
    trees += [(sx * rng.uniform(12, 46), rng.uniform(-104, -72), rng.uniform(1.2, 1.8)) for sx in (-1, 1) for _ in range(9)]
    for n, (x, y, q) in enumerate(trees):                                                       # 층층이 둥근 나무 + 층마다 눈 모자
        z = gz(x, y)
        K.cyl(G, (x, y, z - 0.4), (0, 0, 1), 0.28 * q, 1.9 * q, bark, sides=16)
        for (r, h0, h1) in ((1.75, 1.2, 3.4), (1.4, 2.7, 4.7), (1.0, 4.1, 6.0)):
            g = [K.oval(x, y, z + (h0 + (h1 - h0) * t) * q, rr * r * q, rr * r * q, 30) for t, rr in ((0.0, 0.8), (0.06, 0.97), (0.16, 1.0), (0.5, 0.66), (0.85, 0.26), (1.0, 0.06))]
            K.loft(G, g, pine if n % 2 else pine2)
            c = [K.oval(x, y, z + (h0 + (h1 - h0) * t) * q + 0.13, (rr * r + 0.05) * q, (rr * r + 0.05) * q, 30) for t, rr in ((0.36, 0.8), (0.4, 0.83), (0.5, 0.7), (0.85, 0.3), (1.0, 0.08))]
            K.loft(G, c, cap)
    # ---------------- 눈사람
    sx, sy = -7.7, -8.6
    sz = gz(sx, sy)
    for r, z in ((1.15, 0.9), (0.85, 2.35), (0.62, 3.45)):
        K.ball(G, (sx, sy, sz + z), r, r, r * 0.95, cap, 32, 18)
    coal, red = K.M("gp_sn_coal", "#3a3440", 0.6), K.M("gp_sn_red", "#c8564e", 0.9)
    for q in (-1, 1):
        K.ball(G, (sx + q * 0.22, sy + 0.56, sz + 3.58), 0.09, 0.07, 0.1, coal, 14, 8)
    for z in (2.1, 2.6):
        K.ball(G, (sx, sy + 0.83, sz + z), 0.11, 0.08, 0.11, coal, 14, 8)
    K.loft(G, [K.oval(sx, sy, sz + 2.98 + 0.17 * math.sin(a), 0.56 + 0.17 * math.cos(a), 0.56 + 0.17 * math.cos(a), 30) for a in [j * math.pi / 5 - math.pi / 2 for j in range(6)]], red)
    K.capsule(G, (sx, sy + 0.5, sz + 3.4), (sx, sy + 1.0, sz + 3.36), 0.09, K.M("gp_sn_nose", "#ee9a4c", 0.7), 14)
    # ---------------- 가로등 (꺼진 옛 등, 위에 눈)
    pm = K.M("gp_sn_post", "#4c5464", 0.5)
    lx, ly = 6.9, -9.0
    K.loft(G, [K.oval(lx, ly, z, r, r, 28) for r, z in ((0.45, -0.1), (0.45, 0.5), (0.24, 0.9), (0.17, 1.2), (0.15, 7.6))], pm)
    K.loft(G, [K.oval(lx, ly, z, r, r, 32) for r, z in ((0.3, 7.5), (0.62, 7.75), (0.62, 7.9), (0.3, 7.95))], pm)
    K.loft(G, [K.oval(lx, ly, z, r, r, 32) for r, z in ((0.44, 7.85), (0.56, 8.9), (0.4, 8.95))], K.glow("#ffe6b0", 1.8))
    K.loft(G, [K.oval(lx, ly, z, r, r, 32) for r, z in ((0.8, 8.85), (0.76, 9.0), (0.2, 9.5), (0.08, 9.55))], pm)
    K.loft(G, [K.oval(lx, ly, z, r, r, 32) for r, z in ((0.72, 9.08), (0.78, 9.2), (0.5, 9.62), (0.12, 9.86))], cap)
    G.build()
    # ---------------- 멀리 언덕 위 학교 종탑
    tx, ty = -7.0, -118.0
    tz = gz(tx, ty)
    B = K.Batch("gp_sn_tower")
    br, br2 = K.M("gp_sn_brick", "#a8675a", 0.92), K.M("gp_sn_trim", "#dcc8b8", 0.85)
    B.box((tx, ty, tz + 9.0), (6.4, 6.4, 22.0), br)
    B.box((tx, ty, tz + 20.2), (7.4, 7.4, 0.9), br2)
    for a in (-1, 1):
        for b in (-1, 1):
            B.box((tx + a * 2.5, ty + b * 2.5, tz + 22.6), (1.3, 1.3, 4.6), br)
    B.box((tx, ty, tz + 25.2), (7.4, 7.4, 0.9), br2)
    B.cone((tx, ty, tz + 25.6), 5.2, 0.4, 5.4, cap, sides=4, rot=math.pi / 4)
    B.box((tx + 15.0, ty - 1.0, tz + 3.6), (24.0, 7.0, 10.0), br)
    B.box((tx + 15.0, ty - 1.0, tz + 9.0), (25.0, 8.0, 1.2), cap)
    for k in range(4):                                                                              # 큰 창
        B.box((tx + 8.0 + k * 5.0, ty + 2.55, tz + 4.6), (2.6, 0.4, 3.4), K.M("gp_sn_far", "#8d96aa", 0.6))
    B.build()
    # ---------------- 빛
    K.front_fill("#f4f0ee", 0.5)
