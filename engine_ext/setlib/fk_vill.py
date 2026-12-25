# -*- coding: utf-8 -*-
"""fk_vill: 봄이 온 땅 위 마을 (36편 engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 긴 나무 식탁: 가운데 (0,0), 폭 9, 깊이 2.4, 윗면 z 2.2 (비어 있음). 뒤쪽 긴 의자 y -2.0, 앉는 면 1.2.
  SEATS v0..v5: x 3.75, 2.25, 0.75, -0.75, -2.25, -3.75 (v0 이 화면 왼쪽), y -1.9, +y 를 봄.
- 앞 무대 [-7..7, 2..16] 비움. 작은 집들은 y -13 뒤와 x ±15 바깥, 빨랫줄은 화면 왼쪽 뒤 (6..13,-8.5), 꽃나무 (-8.5,-7) 등.
룩: fk_vill_day, fk_vill_morn
"""
import math

import fk_kitc as F
import yg_kita as YG

K, W, M, ss = F.K, F.W, F.M, F.K.ss


def path_x(y):
    return 2.2 * math.sin((y + 4.0) * 0.12) * ss((-4.0 - y) / 6.0)


def height(x, y):
    r = math.hypot(x * 0.95, y - 3.0)
    hill = ss((r - 17.0) / 34.0) * (6.5 + 1.8 * math.sin(x * 0.07 + 1.0) + 1.5 * math.sin(y * 0.08 + x * 0.03))
    return hill * (1.0 if y < 0 else 0.6) + 9.0 * ss((-34.0 - y) / 50.0)


def ground():
    def mk(nm):
        n = K.Nodes(nm, 0.94, 0.06)
        r = lambda v, a, b: F.D.ramp01(n, v, a, b)                                          # noqa: E731
        col = n.blotch("#9ccc62", "#88be55", 0.05)
        wob = n.math("MULTIPLY", n.math("SINE", n.math("MULTIPLY", n.y, 0.37)), 0.3)
        px = n.math("MULTIPLY", n.math("SINE", n.math("MULTIPLY", n.math("ADD", n.y, 4.0), 0.12)), n.math("MULTIPLY", r(n.y, -4.0, -10.0), 2.2))
        d = n.math("ADD", n.math("ABSOLUTE", n.math("SUBTRACT", n.x, px)), wob)
        return n.done(n.mix(r(d, 3.2, 2.7), col, "#e0c594"))                                  # 흙길 (부드러운 경계)
    return K.cached("fk_c_vgnd", mk)


def table():
    top, leg = K.planks("fk_c_ttop", ("#c98f58", "#d29a62", "#c08650"), 0.62, 0.6, axis="y", seam="#a06c40"), M("fk_c_tleg", "#a06c42", 0.7, spec=0.2)
    K.rbox("fk_c_table", (0.0, 0.0, 2.06), (9.0, 2.4, 0.28), top, bevel=0.09)
    B = K.Batch("fk_c_tlegs")
    for x in (-3.9, 3.9):
        for y in (-0.75, 0.75):
            B.box((x, y, 0.92), (0.42, 0.42, 2.04), leg)
        B.box((x, 0.0, 1.72), (0.28, 1.6, 0.34), leg)
        B.box((x, 0.0, 0.42), (0.26, 1.3, 0.3), leg)
    K.bev(B.build(), 0.06)
    K.rbox("fk_c_bench", (0.0, -2.05, 1.08), (9.4, 1.0, 0.24), top, bevel=0.08)
    B = K.Batch("fk_c_blegs")
    for x in (-4.2, 0.0, 4.2):
        B.box((x, -2.05, 0.42), (0.34, 0.72, 1.14), leg)
    K.bev(B.build(), 0.06)


def laundry():
    """빨랫줄: 기둥 둘, 굵은 줄, 색 천 다섯 장 (살짝 흔들림)."""
    wd, rp = M("fk_c_tleg", "#a06c42", 0.7, spec=0.2), M("fk_c_rope", "#f2e6cc", 0.85)
    x0, x1, y, zt = 6.2, 13.4, -8.5, 5.4
    B = K.SB("fk_c_lpost")
    for x in (x0, x1):
        z = height(x, y)
        K.capsule(B, (x, y, z - 0.4), (x, y, zt + 0.5), 0.2, wd, 18)
        K.capsule(B, (x, y - 0.8, zt + 0.1), (x, y + 0.8, zt + 0.1), 0.13, wd, 14)
    sag = lambda t: zt - 0.5 * (1 - (2 * t - 1) ** 2)                                       # noqa: E731
    W.tube(B, [(x0 + (x1 - x0) * i / 8, y, sag(i / 8)) for i in range(9)], 0.07, rp, 10, 4)
    B.build()
    for i, (t, w, h, c) in enumerate(((0.13, 1.2, 1.9, "#f4eee0"), (0.32, 1.1, 1.5, "#ef8f7a"), (0.5, 1.3, 2.1, "#8cc6e4"), (0.69, 1.05, 1.5, "#f6cf5c"), (0.87, 1.2, 1.9, "#f4eee0"))):
        B = K.Batch("fk_c_cl%d" % i)
        n = 8
        rows = []
        for k in range(n + 1):
            u = -w / 2 + w * k / n
            v = 0.07 * math.sin(2 * math.pi * k / n * 1.5 + i)
            rows.append([(u, v - 0.05, -h), (u, v + 0.05, -h), (u, 0.12, 0.12), (u, -0.12, 0.12)])
        K.loft(B, rows, M("fk_c_cloth" + c[1:], c, 0.9, spec=0.05))
        for o in K.smooth(B.build(), 50):
            o.location = (x0 + (x1 - x0) * t, y, sag(t))
            F.drive(o, "rotation_euler", "0.07*sin(2*pi*frame/48+%.2f)+0.03*sin(4*pi*frame/48+%.2f)" % (0.8 * i, 1.7 * i), 0)


def build(rng, lk):
    morn = lk.get("fk") == "morn"
    K.grid_mesh("fk_c_vg", K.steps((-190, -40, 8), (-40, 40, 1.6), (40, 190, 8)), K.steps((-190, -60, 8), (-60, 44, 1.6), (44, 190, 8)), height, ground())
    table()
    laundry()
    for i, (x, y, yaw, w, d, h, wl, rf, dr) in enumerate((
            (-9.8, -17.0, -20, 8.4, 6.5, 5.0, "#f8ecd4", "#e8735a", "#4f8f8a"), (9.6, -19.5, 18, 8.8, 6.5, 5.2, "#f4e2c8", "#5aa3c8", "#b8654a"), (-1.5, -31.0, 4, 8.6, 6.5, 5.2, "#fbf0dc", "#f0b646", "#6a8f4e"),
            (-18.5, -30.0, -24, 8.4, 6.5, 5.0, "#f3dfc6", "#7fb56a", "#c0704e"), (17.5, -34.0, 20, 8.6, 6.5, 5.2, "#f8ecd4", "#d98ab0", "#4f7f9a"), (-19.0, -5.0, -62, 8.2, 6.2, 4.8, "#fbf0dc", "#6fa8d0", "#c98a3c"),
            (20.0, -3.0, 64, 8.2, 6.2, 4.8, "#f3dfc6", "#ee9a5a", "#5a8f6e"), (-11.0, 38.0, 168, 8.4, 6.5, 5.0, "#f8ecd4", "#9a86c8", "#b8654a"), (11.5, 40.0, 192, 8.6, 6.5, 5.2, "#f4e2c8", "#e8735a", "#4f8f8a"))):
        F.cottage("fk_c_h%d" % i, x, y, height(x, y), yaw, w, d, h, wl, rf, dr)
    F.smoke(9.6 + 2.9, -20.2, height(9.6, -19.5) + 11.0, 0.7, "#eef2f6", 4, 3.4, -1.2)
    wd = M("fk_c_bark", "#8a6450", 0.9, spec=0.06)
    pk = [F.leaf_mat("fk_c_pk%d" % i, *c) for i, c in enumerate((("#e08aa6", "#ffc6d4"), ("#e99ab2", "#ffd4de"), ("#d97e9e", "#fbb8ca")))]
    gn = [F.leaf_mat("fk_c_gn%d" % i, *c) for i, c in enumerate((("#5c9a48", "#a4d46c"), ("#6aa650", "#b2dc78")))]
    for i, (x, y, s, c) in enumerate(((-8.8, -7.0, 1.05, pk), (13.5, -13.5, 1.15, pk), (-3.8, -23.5, 1.1, pk), (3.6, -25.0, 1.0, gn), (-15.0, 4.0, 1.1, gn), (15.0, 7.5, 1.1, pk), (-14.5, 19.0, 1.1, pk),
                                      (14.5, 22.0, 1.15, gn), (-26.0, -20.0, 1.4, gn), (27.0, -22.0, 1.4, pk), (0.5, 44.0, 1.2, pk), (-28.0, 30.0, 1.4, gn), (27.0, 32.0, 1.4, pk))):
        F.round_tree("fk_c_tr%d" % i, x, y, height(x, y), s, wd, c, rng)
    gr = M("fk_c_stem", "#5fa544", 0.8, spec=0.1)
    ps = [M("fk_c_petal", "#ffd23c", 0.7, spec=0.12), M("fk_c_petal2", "#ff9db4", 0.7, spec=0.12), M("fk_c_petal3", "#fff6e6", 0.7, spec=0.12)]
    ht = M("fk_c_heart", "#ee9a2c", 0.7, spec=0.12)
    B = K.SB("fk_c_vfl")
    n = 0
    while n < 60:
        x, y = rng.uniform(-17, 17), rng.uniform(-14, 24)
        if (abs(x) < 7.6 and y > -4.5) or abs(x - path_x(y)) < 4.0:
            continue
        n += 1
        F.flower(B, x, y, height(x, y), rng.uniform(0.75, 1.05), gr, ps[n % 3], ht, rng)
    B.build()
    B = K.Batch("fk_c_fence")                                                             # 낮은 울타리 (굵은 말뚝)
    fw = M("fk_c_fw", "#f6ecd8", 0.8, spec=0.12)
    for s in (-1, 1):
        for k in range(7):
            x, y = s * 11.6, 10.0 + 2.0 * k
            B.box((x, y, height(x, y) + 0.8), (0.34, 0.5, 2.0), fw)
        for z in (0.75, 1.35):
            B.box((s * 11.6, 16.0, z + 0.05), (0.2, 12.9, 0.28), fw)
    K.bev(B.build(), 0.08)
    mc = ("#a4cc8e", "#aed0b0", "#b8d6cc") if not morn else ("#a9bfa8", "#b6c6be", "#c2cdd2")
    for i, (yb, h0, amp) in enumerate(((-120.0, 22.0, 7.0), (-175.0, 34.0, 10.0), (-235.0, 50.0, 14.0))):
        m = M("fk_c_vmt%d" % i, mc[i], 0.98, spec=0.02)
        YG.ridge("fk_c_vb%d" % i, yb, h0, amp, 1.1 + 2.1 * i, m, -280.0, 280.0)
        YG.ridge("fk_c_vf%d" % i, -yb + 20.0, h0 * 0.8, amp, 3.9 + 1.7 * i, m, -280.0, 280.0, back=-1.0)
    C = K.SB("fk_c_clouds")
    cm = YG.cloud_mat("fk_c_cloudm" if morn else "fk_c_cloudd", "#fff4e8" if morn else "#ffffff", "#dcd4e0" if morn else "#cfe2f2")
    for x, y, z, s in ((-150.0, -640.0, 240.0, 42.0), (125.0, -680.0, 300.0, 46.0), (340.0, -560.0, 220.0, 44.0), (-380.0, -520.0, 280.0, 48.0), (130.0, 640.0, 230.0, 44.0), (-170.0, 660.0, 280.0, 46.0)):
        YG.cloud(C, x, y, z, s, cm, rng)
    C.build(shadows=False)
    K.front_fill("#fff2e0" if not morn else "#eef0fb", 0.45)
