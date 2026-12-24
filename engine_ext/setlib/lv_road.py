# -*- coding: utf-8 -*-
"""lv_road: 32편 가을 들길 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 가운데 흙길이 y 방향으로 뻗음. 무대 [-7..7, -6..18] 비움 (평평, z 0).
- 억새 무리: |x| 7.6 바깥과 y -8 뒤 (높이 3~5, 48 반복으로 살랑임). 이정표 (5.4, -4.2): 글자 없는 화살 모양 판 두 장.
- 뒤로 황금 들판, 단풍나무, 겹겹 언덕, 낮게 걸린 큰 해.
룩: lv_road_sun(쓸쓸한 노을) / lv_road_warm(다정한 금빛)
"""
import math
import random

import lv_kitb as W
import sets as S

K, M = W.K, W.M


def road_x(y):
    """길 가운데: 무대 안에서는 곧고 뒤로 갈수록 휘어짐."""
    return 5.0 * W.ss((-y - 10.0) / 40.0) * math.sin((-y - 10.0) * 0.055) if y < -10 else -4.0 * W.ss((y - 22.0) / 40.0) * math.sin((y - 22.0) * 0.05) if y > 22 else 0.0


def ground_z(x, y):
    d = abs(x - road_x(y))
    side = W.ss((d - 8.5) / 16.0)
    far = W.ss((abs(y - 6.0) - 16.0) / 40.0)
    return side * (0.9 + 0.8 * math.sin(x * 0.11 + y * 0.07)) + far * W.ss((d - 4.5) / 9.0) * 1.2 * (1 + math.sin(y * 0.09 + x * 0.05))


def ground(warm):
    c = (("#d8b45c", "#c89c4e"), ("#c08c4e", "#ae7c48"), ("#ecca9a", "#dfb888")) if warm else (("#c8965a", "#b6844e"), ("#a86e50", "#98624a"), ("#dcae90", "#cc9c80"))
    xs = W.steps((-300, -60, 24), (-60, -14, 2.3), (-14, 14, 0.7), (14, 60, 2.3), (60, 300, 24))
    ys = W.steps((-330, -70, 20), (-70, 80, 2.0), (80, 330, 25))
    n = K.Nodes("lv_rd_g%d" % warm, 0.95, 0.06)
    at = n.nt.nodes.new("ShaderNodeAttribute")
    at.attribute_name = "road"
    d = n.math("ADD", at.outputs["Fac"], n.math("MULTIPLY", n.math("SINE", n.math("MULTIPLY", n.y, 0.7)), 0.14))
    col = n.mix(W.ramp01(n, n.math("ABSOLUTE", n.y), 40.0, 120.0), n.blotch(c[0][0], c[0][1], 0.07), n.blotch(c[1][0], c[0][0], 0.02))
    col = n.mix(W.ramp01(n, d, 4.1, 3.7), col, n.blotch(c[1][0], c[1][1], 0.15))
    col = n.mix(W.ramp01(n, d, 3.7, 3.3), col, n.blotch(c[2][0], c[2][1], 0.14))
    ob = W.grid_mesh("lv_rd_ground", xs, ys, ground_z, n.done(col))
    a = ob.data.attributes.new("road", "FLOAT", "POINT")
    a.data.foreach_set("value", [min(60.0, abs(v.co.x - road_x(v.co.y))) for v in ob.data.vertices])


def silver_grass(warm, rng):
    """억새: 넓은 잎 포기 + 굵은 줄기 + 통통한 은빛 이삭. 메시 셋을 여러 번 놓고 천천히 살랑임."""
    st = M("lv_sg_s%d" % warm, "#c8a468" if warm else "#b48c64", 0.9, spec=0.05)
    lf = M("lv_sg_l%d" % warm, "#c4a854" if warm else "#a88454", 0.9, spec=0.06)
    pl = [M("lv_sg_p%d%d" % (warm, i), c, 0.95, spec=0.04) for i, c in enumerate(("#fff2d8", "#f6e2be") if warm else ("#fbdcc8", "#ecc4b4"))]
    ms = []
    for v in range(3):
        G = W.Geo()
        for k in range(7):
            a = 2 * math.pi * k / 7 + v
            r, h = 0.3 + 0.25 * (k % 2), 2.7 + 0.5 * ((k * 2 + v) % 3)
            c, q = math.cos(a), math.sin(a)
            p = lambda t: (c * (r + 0.75 * t * t), q * (r + 0.75 * t * t), h * t)                             # noqa: E731
            W.tube(G, [(c * r * 0.6, q * r * 0.6, -0.3)] + [p(t) for t in (0.3, 0.6, 0.85, 1.0)], 0.06, st, 10)
            e = p(1.0)
            tip = [(e[0] + c * 0.1 * s, e[1] + q * 0.1 * s, e[2] - 0.12 + 1.5 * s / 5) if s < 3 else (e[0] + c * (0.1 * s + 0.07 * (s - 2) ** 2), e[1] + q * (0.1 * s + 0.07 * (s - 2) ** 2), e[2] - 0.12 + 1.5 * s / 5 - 0.03 * (s - 2) ** 2) for s in range(6)]
            W.tube(G, tip, lambda t: 0.05 + 0.2 * math.sin(math.pi * min(1.0, 0.1 + 0.86 * t)) ** 0.8, pl[k % 2], 14)
        for k in range(9):
            W.U.leaf(G, (0.12 * math.cos(k), 0.12 * math.sin(k), -0.25), 0.7 * k + v, 2.7 + 0.4 * (k % 3), 0.2, 80, 12, lf, None, 0.3, 8, 0.0, True)
        ms.append(G.mesh("lv_sgrass%d%d" % (warm, v)))
    spots = []
    for s in (-1, 1):
        y = -30.0
        while y < 46.0:
            spots.append((s * rng.uniform(8.4, 10.0), y + rng.uniform(-0.6, 0.6), rng.uniform(0.85, 1.15)))
            spots.append((s * rng.uniform(11.4, 14.0), y + 1.2 + rng.uniform(-0.6, 0.6), rng.uniform(1.05, 1.35)))
            y += 2.7
    for y in (-11.0, -14.0, -18.0, -23.0, -29.0, -36.0):                                                     # 뒤쪽: 길 양옆 가까이
        for s in (-1, 1):
            spots.append((road_x(y) + s * rng.uniform(5.2, 6.6), y, rng.uniform(0.85, 1.1)))
    for x, y in ((5.6, 40.0), (-9.0, 44.0), (3.5, 52.0), (-12.0, 54.0)):
        spots.append((x, y, 1.2))
    for i, (x, y, s) in enumerate(spots):
        if x > 0 and abs(x - 9) < 2.2 and -7.5 < y < -1.5:
            x += 1.6                                                                                         # 이정표 옆은 조금 비켜 줌
        ob = W.put(ms[i % 3], x, y, ground_z(x, y), rng.uniform(0, 6.28), s)
        W.drive(ob, "rotation_euler", "0.035+0.045*sin(2*pi*frame/48+%.2f)" % (0.16 * x - 0.22 * y), 1)
        W.drive(ob, "rotation_euler", "0.02*sin(2*pi*frame/48+%.2f)" % (0.3 * y), 0)


def signpost():
    """이정표: 굵은 나무 기둥, 글자 없는 화살 모양 판 두 장 (작은 집 그림, 산 그림)."""
    import bpy
    x, y = 5.4, -4.2
    w, l, c = M("lv_sp_w", "#7c5236", 0.85, spec=0.1), M("lv_sp_l", "#c89562", 0.8, spec=0.12), M("lv_sp_c", "#7a4632", 0.8, spec=0.1)
    G = K.SB("lv_sp_post")
    K.loft(G, [K.oval(x, y, z, r, r, 28) for r, z in ((0.34, -0.4), (0.32, 0.4), (0.27, 5.3), (0.2, 5.56), (0.02, 5.64))], w)
    for a in range(5):
        K.ball(G, (x + 0.55 * math.cos(1.3 * a), y + 0.5 * math.sin(1.3 * a), 0.05), 0.36, 0.32, 0.26, M("lv_sp_st", "#a89a92", 0.95, spec=0.05), 20, 11)
    G.build()
    for i, (z, s, yaw) in enumerate(((4.55, 1, -8.0), (3.35, -1, 7.0))):
        d = W.Shape()
        q = lambda P: [(s * u, v) for u, v in P][::s]                                                        # noqa: E731
        d.prism(q([(-1.25, -0.44), (1.05, -0.44), (1.72, 0.0), (1.05, 0.44), (-1.25, 0.44)]), 0.2, 0.44, l, bevel=0.06)
        ic = [(-0.3, -0.24), (0.3, -0.24), (0.3, 0.06), (0.42, 0.06), (0.0, 0.32), (-0.42, 0.06), (-0.3, 0.06)] if i == 0 else [(-0.55, -0.24), (0.55, -0.24), (0.2, 0.16), (0.08, 0.02), (-0.16, 0.3)]
        d.prism([(u + s * 0.2, v) for u, v in ic], 0.3, 0.51, c, bevel=0.02)
        ob = S._link(bpy.data.objects.new("lv_sp_b%d" % i, d.done("lv_sp_b%d" % i)))
        ob.location, ob.rotation_euler = (x, y, z), (0.0, math.radians(3 * s), math.radians(yaw))


def fence(rng):
    w = M("lv_fn", "#8e6446", 0.88, spec=0.08)
    G = K.SB("lv_fence")
    for s, y0 in ((-1, -5.0), (1, 8.0)):
        for k in range(4):
            x, y = s * 7.55, y0 + 3.4 * k
            K.capsule(G, (x, y, -0.3), (x + 0.04 * (-1) ** k, y, 1.75), 0.2, w, 20)
            if k < 3:
                for z in (0.75, 1.38):
                    K.capsule(G, (x, y, z), (x, y + 3.4, z + 0.05 * (-1) ** k), 0.12, w, 16)
    G.build()


def far(warm, rng):
    tm = M("lv_rt_t", "#7a5240", 0.92, spec=0.06)
    ms = [M("lv_rt%d%d" % (warm, i), c, 0.95, spec=0.05) for i, c in enumerate(("#e88a3c", "#d8683c", "#f0b044", "#c85a44") if warm else ("#c8683c", "#b05040", "#d88a48", "#9c4a4c"))]
    G = K.SB("lv_rtree")
    for i, (x, y, s) in enumerate(((13.5, -24.0, 1.5), (-15.0, -19.0, 1.7), (21.0, -36.0, 1.6), (-10.5, -42.0, 1.4), (-24.0, -40.0, 1.8), (18.0, -6.0, 1.5), (-19.5, 6.0, 1.7), (19.0, 24.0, 1.6), (-18.0, 30.0, 1.7),
                                    (12.0, 58.0, 1.6), (-15.0, 64.0, 1.8), (26.0, 70.0, 1.9), (9.0, -62.0, 1.5), (-28.0, 66.0, 1.8))):
        W.round_tree(G, x, y, ground_z(x, y) - 0.1, s, ms[i % 4], tm)
    G.build()
    G = K.SB("lv_rhill")
    hc = ("#d8a458", "#cc8c54", "#c08878", "#b48ca4") if warm else ("#b87850", "#a4644e", "#8f5a68", "#7c5a84")
    hm = [M("lv_rh%d%d" % (warm, i), c, 0.97, spec=0.03) for i, c in enumerate(hc)]
    for x, y, r, h, i in ((-46.0, -120.0, 60.0, 13.0, 0), (44.0, -130.0, 64.0, 17.0, 1), (-60.0, -200.0, 90.0, 30.0, 2), (52.0, -215.0, 96.0, 36.0, 2), (0.0, -290.0, 150.0, 44.0, 3),
                          (50.0, 140.0, 66.0, 15.0, 0), (-48.0, 150.0, 66.0, 18.0, 1), (0.0, 230.0, 130.0, 34.0, 2)):
        K.ball(G, (x, y, -3.0), r, r * 0.42, h, hm[i], 64, 28)
    G.build(shadows=False)
    G = K.SB("lv_rsun")
    x, z, r = (-58.0, 178.0, 46.0) if warm else (52.0, 150.0, 56.0)
    K.ball(G, (x, -900.0, z), r, 4.0, r, W.sky_glow("lv_rsun%d" % warm, "#fff3c0" if warm else "#ffd08a", 1.25), 64, 32)
    G.build(shadows=False)


def build(rng, lk):
    warm = int(lk.get("lv") == "warm")
    rng = random.Random(3203)
    ground(warm)
    signpost()
    fence(rng)
    silver_grass(warm, rng)
    far(warm, rng)
    W.back_fill("#ffe0cc" if warm else "#ffcfc4", 0.7)
