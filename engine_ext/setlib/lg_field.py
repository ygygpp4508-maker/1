# -*- coding: utf-8 -*-
"""lg_field: 43편 괴물이 내려온 넓은 유채꽃 들판 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z 0)
- 앞 무대 [-10..10, -6..18] 평평한 풀밭, 비움. 낮은 꽃띠 y -8.6 (높이 약 1, 가운데 |x| < 3 은 길).
- 괴물 자리 (0,-30): x ±20, y -50..-11 은 평평한 노란 꽃잎 깔린 땅, 비움. 그 뒤와 양옆은 유채꽃.
- 뒤 푸른 보라 산줄기 셋 (y -150, -240, -340). 반대쪽(+y) y 112 에 마을 성벽, 가운데로 흙길.
룩: lg_field_day / lg_field_storm / lg_field_gold.
"""
import math
import random

import sets as S
import lg_kitb as Z

K, P = Z.K, Z.P


def out(x, y):
    return math.hypot(max(0.0, abs(x) - 24.0), max(0.0, -54.0 - y, y - 30.0))


def zf(x, y):
    d = out(x, y)
    r = 1.0 - Z.ss((9.0 - abs(x)) / 5.0) if y > 30 else 1.0                                    # 마을 길은 완만하게
    return 7.0 * Z.ss(d / 120.0) + 1.5 * Z.ss(d / 26.0) * r * math.sin(x * 0.055 + 0.8) * math.cos(y * 0.05)


def path_x(y):
    return 2.4 * math.sin((y - 20.0) * 0.055) * Z.ss((y - 20.0) / 30.0)


def ground():
    n = Z.Nodes("lg_fl_ground", 0.95, 0.04)
    at = lambda nm: (lambda q: (setattr(q, "attribute_name", nm), q.outputs["Fac"])[1])(n.nt.nodes.new("ShaderNodeAttribute"))      # noqa: E731
    col = n.mix(0.5, n.blotch("#74b648", "#94ce5c", 0.13), n.blotch("#7cbc4e", "#a4d868", 0.05))
    yel = n.mix(0.5, n.blotch("#ecc83c", "#ffdc58", 0.16), n.blotch("#d8c448", "#ffe068", 0.06))
    col = n.mix(Z.V.ramp01(n, at("lg_yel"), 0.36, 0.64), col, yel)
    col = n.mix(Z.V.ramp01(n, at("lg_path"), 0.4, 0.6), col, n.blotch("#dcc08c", "#e8d0a0", 0.2))
    xs = Z.steps((-440, -80, 24), (-80, -26, 3.0), (-26, 26, 0.65), (26, 80, 3.0), (80, 440, 24))
    ys = Z.steps((-440, -110, 20), (-110, -56, 3.0), (-56, 34, 0.65), (34, 130, 2.0), (130, 440, 24))
    ob = Z.grid_mesh("lg_fl_ground", xs, ys, zf, n.done(col))
    me = ob.data

    def yv(x, y):
        w = 1.3 * math.sin(0.55 * x + 0.9 * math.sin(0.4 * y)) + 0.9 * math.sin(0.62 * y + 1.0)
        if y > 20:
            return max(Z.ss((abs(x) - 10.9 + 0.25 * w) / 1.6) * (1 - Z.ss((y - 24) / 6)), Z.ss((abs(x - path_x(y)) - 3.6) / 2.0) * Z.ss((y - 26.0 + 0.5 * w) / 2.4))
        a = Z.ss((abs(x) - 10.9 + 0.25 * w) / 1.6)
        b = Z.ss((-9.6 - y + 0.5 * w) / 2.4)
        q = 0.5 + 0.5 * math.sin(0.33 * x + 1.4 * math.sin(0.16 * y)) * math.sin(0.3 * y + 0.7)      # 괴물 자리: 풀과 꽃잎이 큼직하게 얼룩짐
        return max(a, b * (1.0 if out(x, y) > 0 or abs(x) > 21 else 0.62 + 0.38 * Z.ss((q - 0.1) / 0.5)))

    def pv(x, y):
        return (1.0 - Z.ss((abs(x - path_x(y)) - 2.0 * Z.ss((y - 21.0) / 6.0) ** 0.5) / 1.1)) * Z.ss((y - 21.0) / 2.5) if y > 21 else 0.0
    for nm, f in (("lg_yel", yv), ("lg_path", pv)):
        a = me.attributes.new(nm, "FLOAT", "POINT")
        a.data.foreach_set("value", [f(v.co.x, v.co.y) for v in me.vertices])


def flowers(rng):
    near = [Z.Stamp("lg_rn%d" % i, Z.rape_near(40 + i)) for i in range(4)]
    far = [Z.Stamp("lg_rf%d" % i, Z.rape_far(60 + i)) for i in range(3)]
    lite = [Z.Stamp("lg_rl%d" % i, Z.rape_far(70 + i, True)) for i in range(3)]
    one = [Z.merged("lg_rn_one%d" % i, [q], [(0, 0, 0, 0, 1.0, 0.0)]) for i, q in enumerate(near)]      # 살랑이는 포기는 한 물체로
    back = []
    for s in (-1, 1):                                                                        # 무대 양옆: 안쪽 두 줄은 자세한 꽃, 바깥은 덤불
        for r in range(2):
            for k in range(20):
                x, y = 11.9 + 1.5 * r + rng.uniform(-0.25, 0.25), -9.4 + 1.8 * k + 0.9 * (r % 2) + rng.uniform(-0.3, 0.3)
                ob = S._link(one[(k * 3 + r) % 4].copy())
                ob.location, q = (s * x, y, 0.0), rng.uniform(0.88, 1.12)
                ob.scale, ob.rotation_euler = (q, q, q), (0, 0, rng.uniform(-0.6, 0.6))
                Z.drive(ob, "rotation_euler", "%.4f*sin(frame*2*pi/48+%.3f)" % (math.radians(2.2), 0.35 * s * x + 0.2 * y), 1)
        for r in range(3):
            for k in range(13):
                back.append((s * (15.6 + 2.5 * r + rng.uniform(-0.3, 0.3)), -9.6 + 2.9 * k + 1.4 * (r % 2) + rng.uniform(-0.3, 0.3), 0.0))
    for ob in one:
        S.bpy.data.objects.remove(ob, do_unlink=True)
    sp = [(s * (3.3 + 0.27 * j + 0.72 * k + rng.uniform(-0.12, 0.12)), -8.1 - 0.75 * j + rng.uniform(-0.12, 0.12), 0.0) for s in (-1, 1) for j in range(3) for k in range(12)]
    Z.scatter("lg_rn_band", near, sp, rng, 0.42, 0.52)
    sp, big = [], []
    for y, st in ((-52.5, 2.7), (-55.5, 2.8), (-59.5, 3.0), (-64.5, 3.2), (-71.0, 3.5), (-80.0, 4.0), (-92.0, 4.8), (-108.0, 6.0)):       # 뒤쪽 꽃밭 고랑
        w = 26 + 0.42 * (-y)
        for k in range(int(2 * w / st) + 1):
            x = -w + st * k + rng.uniform(-0.5, 0.5)
            big.append((x, y + rng.uniform(-0.5, 0.5), zf(x, y) - 0.1, st / 2.7))
    for s in (-1, 1):                                                                        # 괴물 자리 양옆
        for r in range(4):
            for k in range(14):
                x, y = 22.6 + 2.9 * r + rng.uniform(-0.4, 0.4), -12.5 - 2.9 * k + 1.4 * (r % 2)
                sp.append((s * x, y, zf(x, y)))
    for r, y in enumerate((29.0, 32.0, 35.5, 39.5, 44.5, 51.0, 59.0, 69.0, 81.0, 94.0)):         # 반대쪽 꽃밭 (길 양옆)
        w = 24 + 0.4 * y
        st = 2.7 + 0.25 * r
        for s in (-1, 1):
            for k in range(int((w - 4.8) / st) + 1):
                x = path_x(y) + s * (5.4 + st * k + rng.uniform(-0.3, 0.3))
                big.append((x, y + rng.uniform(-0.5, 0.5), zf(x, y) - 0.1, st / 2.7))
    fine = [q for q in big if -57.0 < q[1] < 37.0]                                           # 앞의 두세 줄만 매끈한 덤불
    Z.scatter("lg_rf_near", far, fine, rng, 0.95, 1.25)
    Z.scatter("lg_rf_far", lite, [q for q in big if q not in fine] + sp, rng, 0.95, 1.25)
    Z.scatter("lg_rf_side", far, back, rng, 0.95, 1.25)
    for q in near + far + lite:
        q.close()


def town(t):
    """멀리 보이는 마을 성벽 (앞이 -y): 크림색 돌벽, 고깔 지붕 탑, 안쪽 지붕들."""
    Y0 = 112.0
    st, st2, dk = P("#ecdcc0", 0.9, 0.06), P("#d8c4a4", 0.9, 0.06), P("#8a6a54", 0.9, 0.06)
    rf = [P(c, 0.85, 0.08) for c in ("#e0785c", "#5c98b8", "#e8a84c")]
    z0 = min(zf(x, Y0) for x in range(-60, 61, 4)) - 2.0
    zt = zf(0, Y0) + 11.0
    sh = Z.Shape()
    Z.box(sh, -64, 64, -1.6, 1.6, z0, zt, st, 0.2)
    Z.box(sh, -64.5, 64.5, -2.1, 2.1, zt - 1.6, zt, st2, 0.2)
    for k in range(-15, 16):
        Z.box(sh, k * 4.2 - 1.2, k * 4.2 + 1.2, -2.0, 2.0, zt - 0.2, zt + 2.0, st, 0.25)
    zg = zf(0, Y0 - 3)
    sh.prism(Z.arch(0, 4.6, zg + 4.6, 20, z0), 1.4, 2.7, st2, 0.15)
    sh.prism(Z.arch(0, 3.6, zg + 4.4, 20, z0), 1.4, 3.0, dk, 0.1)
    Z.link(sh, "lg_fl_wall", (0, Y0, 0), 180)
    B = Z.SB("lg_fl_tw")
    wn = Z.sky_glow("lg_win_" + t, "#ffe0a0", {"day": 0.9, "storm": 1.05, "gold": 1.15}[t])
    for i, (x, r, h) in enumerate(((-8.5, 3.0, 17), (8.5, 3.0, 17), (-31, 3.6, 20), (31, 3.6, 20), (-56, 3.8, 18), (56, 3.8, 18))):
        zz = zf(0, Y0) + h
        Z.W.lathe(B, x, Y0, [(r, z0), (r, zz - 2.6), (r * 1.18, zz - 2.0), (r * 1.18, zz), (r * 0.9, zz + 0.1)], st, 48)
        Z.W.lathe(B, x, Y0, [(r * 0.9, zz - 0.1), (r * 1.36, zz - 0.06), (r * 1.38, zz + 0.2), (r * 0.8, zz + r * 1.3), (r * 0.36, zz + r * 2.3), (0.06, zz + r * 3.0)], rf[i // 2 % 3], 48)
        Z.ball(B, (x, Y0, zz + r * 3.05), 0.5, 0.5, 0.5, P("#e8b53a", 0.5, 0.35), 24, 16)
        Z.ball(B, (x, Y0 - r * 0.98, zz - 4.6), 0.7, 0.35, 1.15, wn, 28, 18)
    Z.A.done(B, 45)
    rng = random.Random(7)
    sh = Z.Shape()
    for k, x in enumerate((-48, -40, -23, -16, -2.5, 3.5, 16.5, 23.5, 40, 49)):                  # 성벽 너머 지붕들
        w, h, y = rng.uniform(3.2, 4.2), rng.uniform(4.0, 5.4), -(8 + 5 * (k % 3))
        b = zt + rng.uniform(-0.5, 2.6) + 1.2 * (k % 3)
        Z.box(sh, x - w + 0.4, x + w - 0.4, y - 3, y + 2.6, z0, b + 0.2, st, 0.1)
        sh.prism([(x - w - 0.5, b), (x + w + 0.5, b), (x, b + h)], y - 3.4, y + 3.2, rf[(k * 2 + 1) % 3], 0.2)
    Z.link(sh, "lg_fl_roof", (0, Y0, 0), 180)
    B = Z.SB("lg_fl_tree")                                                                    # 성벽 앞 둥근 나무
    for i, (x, y, s) in enumerate(((-17, 104, 1.5), (-22.5, 106, 1.2), (17.5, 104, 1.6), (24, 105, 1.2), (-43, 105, 1.6), (43, 104, 1.5), (66, 104, 1.8), (-66, 104, 1.8))):
        z = zf(x, y)
        Z.capsule(B, (x, y, z - 1), (x, y, z + 3 * s), 0.42 * s, P("#94694a", 0.9, 0.06), 18)
        for dx, dy, dz, r in ((0, 0, 4.4, 2.2), (1.5, -0.3, 3.5, 1.5), (-1.45, -0.2, 3.7, 1.5), (0.2, -0.2, 6.0, 1.4)):
            Z.ball(B, (x + dx * s, y + dy * s, z + dz * s), r * s, r * s, r * 0.92 * s, P(("#6cae50", "#7cbc5c", "#5e9e48")[(i + int(dz)) % 3], 0.95, 0.04), 30, 16)
    Z.A.done(B, 60)


def scenery(t, rng):
    h = Z.MOUNT[t]
    for i, (y, tops, b) in enumerate(((-165.0, ((-58, 34, 24), (30, 30, 26), (84, 40, 28), (-130, 38, 40), (170, 36, 40)), 15.0), (-250.0, ((-16, 74, 30), (62, 62, 28), (-96, 70, 34), (150, 74, 40), (-190, 70, 40)), 24.0),
                                      (-350.0, ((44, 124, 36), (-64, 108, 36), (150, 118, 50), (-190, 112, 50)), 36.0))):
        Z.KA.peaks("lg_pk%d" % i, y, tops, b, P(h[i], 0.95, 0.03), 1.0)
    for i, (y, tops, b) in enumerate(((190.0, ((-60, 40, 40), (80, 44, 44), (-170, 40, 50), (190, 42, 50)), 20.0), (290.0, ((10, 74, 44), (-120, 80, 46), (140, 78, 50)), 30.0))):
        Z.KA.peaks("lg_pkb%d" % i, y, tops, b, P(h[i + 1], 0.95, 0.03), -1.0)
    B = Z.SB("lg_cl")
    cm = Z.YG.cloud_mat("lg_cl_" + t, *Z.CLOUD[t])
    sp = [(-135, -640, 250, 38), (120, -680, 315, 44), (-20, -700, 440, 42), (-330, -520, 260, 46), (340, -540, 270, 46), (110, 640, 250, 42), (-130, 660, 300, 46), (0, 700, 420, 42), (640, 60, 250, 44), (-640, 40, 250, 44)]
    for x, y, z, s in sp:
        Z.YG.cloud(B, x, y, z, s, cm, rng)
    if t == "storm":                                                                          # 낮게 겹친 큰 먹구름: 둥근 뭉치만
        for x, y, z, s in ((30, -660, 265, 62), (-250, -640, 330, 66), (240, -650, 390, 64), (-90, -690, 390, 66), (70, -710, 520, 74), (-190, -700, 540, 70), (-40, 680, 340, 62), (190, 660, 400, 64), (-250, 650, 410, 64)):
            for k in range(13):
                u = (k - 6) / 6
                q = s * (0.62 - 0.26 * u * u) * rng.uniform(0.9, 1.12)
                Z.ball(B, (x + 2.1 * s * u, y + rng.uniform(-0.3, 0.3) * s, z + s * (0.32 * (k % 2) * (1 - u * u) + rng.uniform(-0.06, 0.06))), q, q * 0.8, q * 0.74, cm, 36, 20)
    B.build(shadows=False)
    Z.fills(t)


def build(rng, lk):
    t = lk.get("lg", "day")
    rng = random.Random(4301)
    ground()
    flowers(rng)
    town(t)
    scenery(t, rng)
