# -*- coding: utf-8 -*-
"""rs_gate: 35편 로봇 학교 교문 앞 (engine_ext 2026-12, 전부 직접 모델링, 오리지널, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 교문: 기둥 (±4.7, -4), 사이 폭 7.4, 높이 6. 위 간판 판의 앞면 가운데 (0, -3.0, 7.6), 폭 8.2 높이 2.6 (소품 rs_sign 자리, 비어 있음).
- 학교: 앞면 y=-24, 로봇 얼굴 모양 (1.1배, 눈 z 17.6). 양옆과 카메라 뒤에 네온 건물, 둥근 가로수.
- 앞 무대 [-6..6, 0..18] 비움.
룩: rs_gate_eve(기본, 초저녁 네온) / rs_gate_day(맑은 아침, 깃발과 풍선).
"""
import math
import random

import rs_kita as K
import sets as S

P = K.P
SIGN = (0.0, -3.0, 7.6)


def gate(mode):
    day, sh, G, B = mode == "day", K.Shape(), K.Shape(), K.SB("rs_gate_r")
    body, trim, cap = P("gb" + mode, "#fdf4e2" if day else "#d4d0f0", 0.8, 0.08), P("gt" + mode, "#5cc4c0" if day else "#5a68bc", 0.75, 0.1), P("gc" + mode, "#ff9a3c" if day else "#f09a5c", 0.7, 0.1)
    for s in (-1, 1):
        x = s * 4.7
        sh.prism(K.rrect(x, 3.6, 1.0, 4.2, 0.3), -5.0, -3.1, body, 0.12)
        K.box(sh, x - 1.25, x + 1.25, -5.25, -2.85, -0.3, 0.9, trim, 0.12)
        G.prism(K.rrect(x, 3.6, 0.42, 1.9, 0.4), -3.4, -2.95, K.neon("#6fe3c4" if s > 0 else "#ff9ac0", mode, 1.05), 0.0)
        ball_z = 9.55
        K.cyl(B, (x, -4.05, 7.6), (0, 0, 1), 0.7, 1.35, trim, sides=28)
        K.ball(B, (x, -4.05, ball_z + 0.1), 0.95, 0.95, 0.95, K.glow("#ffd98a", 1.1) if not day else P("lampday", "#ffe9b8", 0.6), 34, 18)
        for k in range(2):                                                                              # 낮은 담과 둥근 덤불
            x0, x1 = sorted((s * (5.8 + 8.0 * k), s * (13.6 + 8.0 * k)))
            K.box(sh, x0, x1, -4.75, -3.45, -0.3, 2.3, body, 0.12)
            K.box(sh, x0 - 0.1, x1 + 0.1, -4.95, -3.25, 2.2, 2.65, trim, 0.1)
        for k in range(1 if day else 0, 6):                                                              # 낮에는 풍선 화분 자리를 비움
            r = (1.05, 0.85, 1.15)[k % 3]
            K.ball(B, (s * (7.2 + 2.1 * k + (0.45 if day else 0.0)), -2.0 + 0.15 * (k % 2), 0.55 * r), r, 0.9 * r, r, P("bush%s%d" % (mode, k % 2), (("#58b868", "#7ccc70") if day else ("#3c9890", "#54b0a0"))[k % 2], 0.95, 0.03), 30, 16)
        # 안으로 활짝 열린 문짝
        x0, x1 = sorted((s * 3.62, s * 3.32))
        for z0, z1 in ((0.35, 1.0), (4.4, 5.0)):
            K.box(sh, x0, x1, -8.2, -4.7, z0, z1, cap, 0.06)
        for y in (-8.2, -7.05, -5.9):
            K.box(sh, x0 + 0.05, x1 - 0.05, y, y + 0.42, 0.9, 4.5, cap, 0.05)
    # 간판 판: 앞면 y=-3.0
    sh.prism(K.rrect(0.0, SIGN[2], 4.45, 1.62, 0.5), -4.7, -3.2, trim, 0.1)
    sh.prism(K.rrect(0.0, SIGN[2], 4.1, 1.3, 0.34), -3.6, SIGN[1], P("plate" + mode, "#fff8e8" if day else "#3a3f80", 0.8, 0.08), 0.0)
    K.link(sh, "rs_gate_b")
    K.link(G, "rs_gate_g")
    B.build()


def party(mode):
    """마지막 장면: 굵은 줄의 깃발과 풍선."""
    sh, B = K.Shape(), K.SB("rs_party")
    cs = ("#ff7a6a", "#ffd23f", "#5cc88c", "#5aa8f0", "#ff9a3c", "#b08cf0")
    k = 0
    for (x0, z0, x1, z1, y, sag, n) in ((4.9, 9.3, 15.5, 12.0, -3.2, 1.3, 7), (-4.9, 9.3, -15.5, 12.0, -3.2, 1.3, 7), (-11.0, 17.6, 11.0, 17.6, -9.0, 1.4, 13)):
        q = lambda t: (x0 + (x1 - x0) * t, z0 + (z1 - z0) * t - 4 * sag * t * (1 - t))                      # noqa: E731,B023
        K.tube(B, [(q(i / 16)[0], y, q(i / 16)[1]) for i in range(17)], 0.075, P("rope", "#fff6e4", 0.9), 10)
        for i in range(n):
            x, z = q((i + 0.5) / n)
            sh.prism([(x - 0.55, z - 0.02), (x, z - 1.25), (x + 0.55, z - 0.02)], y - 0.05, y + 0.05, P("flag%d" % (k % 6), cs[k % 6], 0.9, 0.04), 0.0)
            k += 1
    for s in (-1, 1):
        for i, (dx, dy, dz, r) in enumerate(((0.0, 0.0, 6.9, 0.85), (0.95, 0.1, 6.1, 0.75), (-0.9, 0.2, 5.9, 0.78), (0.1, 0.55, 5.2, 0.7))):
            x, y = s * 7.6, -1.6
            m = P("bal%d" % ((i + (s > 0) * 2) % 6), cs[(i + (s > 0) * 2) % 6], 0.35, 0.35)
            K.ball(B, (x + dx, y + dy, dz), r, r, 1.15 * r, m, 32, 18)
            K.loft(B, [K.oval(x + dx, y + dy, dz - 1.15 * r - 0.16 + z, a, a, 14) for z, a in ((0.0, 0.13), (0.2, 0.05))], m)
            a, b = (x, y, 1.9), (x + dx, y + dy, dz - 1.15 * r - 0.1)
            K.tube(B, [a, b], 0.05, P("rope", "#fff6e4", 0.9), 8)
        K.loft(B, [K.oval(s * 7.6, -1.6, z, r, r, 26) for z, r in ((0.0, 0.55), (1.6, 0.7), (1.75, 0.8), (1.95, 0.8), (1.96, 0.5))], P("tub", "#ff9a3c", 0.8))
    K.link(sh, "rs_flags")
    B.build()


def build(rng, lk):
    rng = random.Random(3502)
    mode = lk.get("room", "eve")
    day = mode == "day"
    m = K.plaza_mat("rs_plaza_" + mode, "#f0e4cc" if day else "#8c88c4", "#a4d88c" if day else "#5c6cac", "#ffb45c" if day else "#e09a70", "#d4c4a8" if day else "#7470b0")
    K.grid_mesh("rs_ground", [-260, -60, -20, 0, 20, 60, 260], [-260, -60, -20, 0, 20, 60, 260], lambda x, y: 0.0, m)
    gate(mode)
    K.put(K.school("rs_school", mode), 0.0, -24.0, 0.0, 0.0, 1.1)
    B = K.SB("rs_trees")
    for i, (x, y, s) in enumerate(((8.6, -8.5, 1.15), (-8.6, -8.5, 1.15), (12.6, -14.0, 1.3), (-12.6, -14.0, 1.3), (9.4, 4.0, 1.1), (-9.4, 4.0, 1.1), (10.2, 13.0, 1.2), (-10.2, 13.0, 1.2), (9.6, 25.0, 1.2), (-9.6, 25.0, 1.2))):
        K.leaf_tree(B, x, y, s, mode, i)
    B.build()
    k = 0
    for x, y, w, h in ((19.5, -26, 4.4, 19), (28, -20, 4.6, 24), (24, -44, 6.0, 33), (12, -52, 5.6, 29), (-3, -56, 6.0, 31), (-15, -50, 5.8, 35), (-26, -42, 6.0, 28), (-19.5, -26, 4.4, 22), (-28, -19, 4.8, 18),
                       (24, -5, 4.6, 17), (25, 8, 4.8, 23), (24, 21, 4.6, 18), (-24, -5, 4.6, 21), (-25, 8, 4.8, 16), (-24, 21, 4.6, 22),
                       (22, 38, 5.0, 20), (11.5, 43, 5.0, 25), (0, 46, 5.2, 19), (-11.5, 43, 5.0, 23), (-22, 38, 5.0, 18), (38, 30, 6, 32), (-38, 30, 6, 30), (40, 0, 6, 34), (-40, 0, 6, 31), (6, 62, 6.4, 36), (-8, 64, 6.4, 33)):
        yaw = 0.0 if y < -15 else (math.pi if y > 30 and abs(x) < 25 else (math.pi / 2 if x < 0 else -math.pi / 2))
        K.put(K.tower("rs_tw%02d" % k, w, h, k * 2 + k // 3, mode, rng), x, y, 0.0, -yaw if abs(yaw) < 3 else yaw, 1.0, abs(x) > 30 or y < 0)
        k += 1
    cm, C = K.cloud_mat("rs_cl_" + mode, "#ffffff" if day else "#ffb8b0", "#e4eef4" if day else "#a874b8"), K.SB("rs_clouds")
    for x, y, z, s in ((-150, -420, 190, 34), (130, -430, 230, 38), (30, -440, 300, 30), (120, 430, 210, 36), (-140, 420, 240, 34)):
        for u, v, q in ((0, 0.3, 1.0), (-1.05, 0.1, 0.74), (1.1, 0.12, 0.78), (0.5, 0.65, 0.7)):
            K.ball(C, (x + u * s, y, z + v * s), q * s, q * s * 0.6, q * s * 0.75, cm, 30, 16)
    C.build(shadows=False)
    if day:
        party(mode)
    else:
        K.lamp((5.4, 0.6, 7.4), "#ffd08c", 150.0, 1.0)
        K.lamp((-5.4, 0.6, 7.4), "#ffd08c", 150.0, 1.0)
        K.lamp((0.0, -20.0, 9.0), "#ffd8a0", 900.0, 2.0)
        L = K.KC.light((3.0, 15.0, 10.0), "#fff0e0", 700.0, 2.0)
        L.data.use_shadow = False
    K.front_fill(*(("#fff6ea", 0.42) if day else ("#fff0e2", 0.66)))
