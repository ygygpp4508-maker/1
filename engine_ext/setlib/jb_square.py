"""jb_square: 21편 마을 광장 (engine_ext 2026-12, 전부 직접 모델링, 오리지널 디자인).

배치 (y 카메라 쪽 +, 바닥 z=0, 캐릭터 키 약 5. 기본 카메라에서 화면 왼쪽이 +x)
- 바닥 [-26..26, -32..18] 큰 판석 (한 변 2.7, 줄눈 0.3).
- 시계탑: 앞면 y=-24, x -5..5, 몸통 높이 36 (종루 30.75..35.3, 지붕 꼭대기 43.8). 문자판 중심 (0,-23.8,24) 지름 9 (테 포함), 문자판 아래 돌 선반
  윗면 z=18.6 (y -24..-22.6, x -5.6..5.6). 바늘 빈 물체 clock_hour / clock_min, 종 빈 물체 bell (0,-25.7,35.1). 탑 문 (0,-24) 폭 4 높이 6 (키 tower_open).
- 빵집 앞면 x=-18 (y -14..-4), 대장간 앞면 x=18 (y -14..-4), 집 4채 + 카메라 뒤 2채. 우물 (-9,6) 지름 3. 등불 기둥 (±12,-18) (±12,6).
- 광장 가운데 (0,-4) 는 비움.
"""
import math
import random

import jb_kit as J
import sets as S
import tw_kit as K


def clock_face(lk, cx, y, cz):
    """문자판 + 눈금 12 + 바늘 (빈 물체 clock_hour, clock_min). 앞(+y)에서 보고 시계 방향."""
    ivory = J.glow("#ffe6b0", 1.15) if J.jb(lk, "lamp") > 0 else J.M("jb_dial", "#f8efd8", 0.55)
    brass = J.M("jb_brass", "#d8a83c", 0.35, spec=0.6)
    ink = J.M("jb_ink", "#2e2a38", 0.5)
    F = K.Batch("jb_dial")
    J.cyl(F, (cx, y - 0.5, cz), (0, 1, 0), 4.2, 0.5, ivory, sides=64)                 # 앞면 y
    J.ring_y(F, cx, cz, 4.0, 4.5, y - 0.4, y + 0.3, brass, 64)
    for k in range(12):
        big = k % 3 == 0
        J.bar_y(F, cx, cz, 2.75 if big else 3.1, 3.72, 0.5 if big else 0.3, 30.0 * k, y - 0.1, y + 0.08, ink)
    F.build()
    m0 = J.clock_minutes(lk)
    e_h, e_m = J.empty("clock_hour", (cx, y, cz)), J.empty("clock_min", (cx, y, cz))
    H = K.Batch("clock_hour_mesh")
    J.prism_y(H, [(-0.2, -0.7), (0.2, -0.7), (0.34, 1.7), (0.0, 2.5), (-0.34, 1.7)], 0.16, 0.28, ink)
    J.parent(H.build(), e_h)
    H = K.Batch("clock_min_mesh")
    J.prism_y(H, [(-0.15, -0.9), (0.15, -0.9), (0.24, 2.9), (0.0, 3.7), (-0.24, 2.9)], 0.36, 0.48, ink)
    J.cyl(H, (0, -0.1, 0), (0, 1, 0), 0.42, 0.72, brass, sides=24)
    J.parent(H.build(), e_m)

    def ang(minutes):
        return -math.radians(minutes / 720.0 * 360.0), -math.radians(minutes / 60.0 * 360.0)
    stop, start = J.key_frame(lk, "clock_stop"), J.key_frame(lk, "clock_start")
    spin, run = lk.get("clock_spin"), lk.get("clock_run")

    def tick(sec):                                                                # 초마다 째깍 (1초에 분침 2도, 끝에 살짝 튕김)
        n, u = int(sec), sec - int(sec)
        return (n + J.smooth(u / 0.16) + 0.12 * math.sin(min(1.0, u / 0.4) * math.pi) * (u > 0.1)) / 3.0

    def minutes(f):
        if stop is not None:                                                      # F 에서 덜컥 멈추고 떨림. 멈춘 뒤 시각이 m0
            if f <= stop:
                return m0 + tick(f / 24.0) - tick(stop / 24.0)
            t = f - stop
            return m0 + 0.6 * math.exp(-t / 7.0) * math.sin(t * 1.4)
        if start is not None:
            return m0 if f < start else m0 + tick((f - start) / 24.0)
        if spin:
            return m0 + f / 24.0 * 40.0
        return m0 + tick(f / 24.0) if run else m0
    if stop is not None or start is not None or spin or run:
        J.key_rot_y(e_h, lambda f: ang(minutes(f))[0])
        J.key_rot_y(e_m, lambda f: ang(minutes(f))[1], step=1)
    else:
        e_h.rotation_euler[1], e_m.rotation_euler[1] = ang(m0)


def bell(lk, loc):
    """큰 종 (빈 물체 bell, 위 끝이 회전축). bell_swing: 처음부터, bell_swing_<F>: F 부터 커지며 흔들림."""
    gold = J.M("jb_bell", "#e0ac3e", 0.3, spec=0.7)
    dark = J.M("jb_bell_dark", "#8a6420", 0.45, spec=0.5)
    B = K.SB("jb_bell")
    prof = [(0.0, 2.0), (0.08, 1.95), (0.2, 1.62), (0.45, 1.3), (0.75, 1.12), (0.92, 0.85), (1.0, 0.25)]

    def r(u):
        for (a, ra), (b, rb) in zip(prof, prof[1:]):
            if u <= b + 1e-9:
                return ra + (rb - ra) * (u - a) / (b - a)
        return prof[-1][1]
    K.lathe(B, 0, 0, -3.6, -0.6, r, gold, sides=40, rings=26)
    K.lathe(B, 0, 0, -3.3, -2.95, lambda u: r((0.3 + 0.35 * u) / 3.0) + 0.07, dark, sides=40, rings=3)     # 아래 굵은 띠
    J.ball(B, (0, 0, -3.62), 0.45, 0.45, 0.45, dark, 16, 10)
    obs = B.build()
    Y = K.Batch("jb_bell_yoke")
    Y.box((0, 0, -0.35), (2.6, 0.7, 0.7), J.M("jb_yoke", "#6e4a30", 0.7))
    e = J.empty("bell", loc)
    J.parent(obs + Y.build(), e)
    f0 = 1 if lk.get("bell_swing") else J.key_frame(lk, "bell_swing")
    if f0 is not None:
        def a(f):
            t = max(0.0, (f - f0) / 24.0)
            return math.radians(17.0) * min(1.0, 0.35 + t / 1.2) * math.sin(2 * math.pi * t / 1.7)
        J.key_rot_y(e, a)


def tower(lk, rng):
    stone = J.noise("jb_tw_stone", "#c4b8a4", "#b8ab96", scale=0.35, rough=0.92, bump=0.006)
    acc = [J.M("jb_tw_acc%d" % i, c, 0.92) for i, c in enumerate(("#d0c5b2", "#b0a38e", "#bcb09c"))]
    trim = J.noise("jb_tw_trim", "#8f8474", "#857a6a", scale=0.6, rough=0.85, bump=0.006)
    roof = [J.M("jb_tw_roof%d" % i, c, 0.65) for i, c in enumerate(("#3f6f8c", "#376480"))]
    wood = J.noise("jb_tw_wood", "#7a5232", "#6c482c", scale=1.2, rough=0.7)
    brass = J.M("jb_brass", "#d8a83c", 0.35, spec=0.6)
    B = K.Batch("jb_tower")
    B.box((0, -29, 8.88), (10.0, 10.0, 17.94), stone)                                  # 아래 몸통 (앞면 -24)
    B.box((0, -29.02, 24.05), (10.0, 10.0, 12.3), stone)                                # 시계 층 (z 17.9..30.2)
    for sd in (-1, 1):
        B.box((sd * 4.15, -29, 0.6), (2.6, 10.9, 1.4), trim)                             # 밑돌 (문 자리는 비움)
    B.box((0, -29.2, 18.2), (11.2, 13.2, 0.8), trim)                                   # 돌 선반 (윗면 18.6, 앞 끝 -22.6)
    for sx in (-3.6, 0.0, 3.6):
        B.box((sx, -23.7, 17.35), (0.9, 1.4, 1.1), trim)                                # 선반 받침돌
    B.box((0, -29.2, 30.3), (11.4, 11.0, 0.9), trim)                                     # 종루 바닥 (윗면 30.75)
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.box((sx * 4.3, -29 + sy * 4.3, 33.0), (1.5, 1.5, 5.0), stone)               # 종루 기둥
        B.box((sx * 4.3, -29, 31.2), (0.7, 7.4, 1.1), trim)                              # 낮은 난간벽
    B.box((0, -33.3, 31.2), (7.4, 0.7, 1.1), trim)
    B.box((0, -29, 35.7), (11.2, 11.2, 0.9), trim)                                     # 지붕 받침 (윗면 36.15)
    B.box((0, -25.7, 35.0), (8.0, 0.8, 0.9), wood)                                        # 종 매다는 들보

    def skip(x, z, hw, hh):                                                             # 문 둘레 비움
        return abs(x) - hw < 3.3 and z - hh < 9.2
    J.accent_stones(B, -4.7, 4.7, 1.8, 16.4, -24.0, acc, rng, 13, skip=skip)
    for sd in (-1, 1):                                                                  # 옆면 돌
        for k in range(9):
            B.box((sd * 5.0, -32.2 + (k % 3) * 3.1 + rng.uniform(-0.3, 0.3), 3.2 + k * 1.6), (0.2, rng.uniform(1.6, 2.3), 1.1), acc[k % 3])
        B.box((sd * 4.99, -29, 24.0), (0.24, 3.0, 5.0), J.pane_mat(lk))
        B.box((sd * 5.0, -29, 21.35), (0.6, 3.8, 0.5), trim)
        B.box((sd * 5.0, -29, 26.65), (0.6, 3.8, 0.5), trim)
    # 뾰족 지붕 (네모 뿔, 3단으로 겹친 굵은 기와)
    z, w = 36.0, 12.6
    for i, (h, w1) in enumerate(((2.7, 8.6), (2.5, 4.9), (2.4, 0.5))):
        B.cone((0, -29, z), w / math.sqrt(2), w1 / math.sqrt(2), h, roof[i % 2], sides=4, rot=math.pi / 4)
        z += h - 0.25
        w = w1 + 0.9
    B.build()
    Sm = K.SB("jb_tower_ball")
    J.ball(Sm, (0, -29, 43.3), 0.55, 0.55, 0.55, brass, 20, 12)
    Sm.build()
    # 탑 문: 아치 + 두 짝 문
    D = K.Batch("jb_tower_door")
    K.arch(D, 0.0, -23.9, 4.0, 4.0, 0.75, trim, depth=1.0, sides=12)
    opened = bool(lk.get("tower_open"))

    def leaf_pts(x0, x1):                                                               # 아치 모양 문짝 반쪽
        pts = [(x0, 0.06), (x1, 0.06)]
        n = 10
        for k in range(n + 1):
            x = x1 + (x0 - x1) * k / n
            pts.append((x, 4.0 + math.sqrt(max(0.0, 1.95 ** 2 - x * x))))
        return pts
    if opened:
        inside = J.glow("#e8924a", 0.85) if J.jb(lk, "win") > 0 else J.M("jb_tw_in", "#2a211c", 0.95)
        J.prism_y(D, leaf_pts(-1.95, 1.95), -24.3, -23.93, inside)
    D.build()
    for sd in (-1, 1):
        L = K.Batch("jb_tower_leaf")
        pts = leaf_pts(-1.95, -0.05) if sd < 0 else leaf_pts(0.05, 1.95)
        J.prism_y(L, [(x - sd * 1.95, zz) for (x, zz) in pts], -0.14, 0.14, wood)
        for zz in (1.3, 3.6):
            L.box((-sd * 0.95, 0.0, zz), (1.7, 0.42, 0.4), J.M("jb_iron", "#3c4048", 0.45, spec=0.5))
        J.cyl(L, (-sd * 1.62, 0.12, 2.5), (0, 1, 0), 0.17, 0.24, brass, sides=16)
        e = J.empty("tower_door_%s" % ("L" if sd < 0 else "R"), (sd * 1.95, -23.3 if opened else -23.75, 0.0))
        J.parent(L.build(), e)
        if opened:
            e.rotation_euler[2] = math.radians(-sd * 108.0)
    clock_face(lk, 0.0, -23.8, 24.0)
    bell(lk, (0.0, -25.7, 35.1))                                                           # 앞쪽에 매달아 아래에서도 보임


def blade_sign(B, x, y, z, sd, kind, wood, iron):
    """벽에서 튀어나온 간판 (판이 ±y 를 봄). sd: 벽에서 나오는 x 방향."""
    B.box((x + sd * 1.6, y, z + 1.75), (3.6, 0.3, 0.3), iron)
    for u in (0.75, 2.75):
        B.box((x + sd * u, y, z + 1.45), (0.2, 0.2, 0.5), iron)
    cx = x + sd * 1.75
    B.box((cx, y, z), (3.0, 0.34, 2.6), wood)
    B.box((cx, y, z), (2.5, 0.46, 2.1), J.M("jb_sign_in", "#f6e8c8", 0.7))
    if kind == "bread":
        Sg = K.SB("jb_sign_icon")
        crust, cut = J.M("jb_bread", "#c67a30", 0.6), J.M("jb_bread_cut", "#f8dca0", 0.7)
        J.ball(Sg, (cx, y, z - 0.05), 1.08, 0.52, 0.7, crust, 28, 14)
        for k in (-1, 0, 1):
            J.ball(Sg, (cx + k * 0.5, y, z + 0.08), 0.14, 0.58 if k == 0 else 0.53, 0.42, cut, 14, 10)
        Sg.build()
    else:
        A = K.Batch("jb_sign_icon")
        J.prism_y(A, [(cx - 0.95, z + 0.62), (cx - 0.55, z + 0.1), (cx - 0.3, z + 0.02), (cx - 0.28, z - 0.38), (cx - 0.68, z - 0.78),
                      (cx + 0.68, z - 0.78), (cx + 0.32, z - 0.38), (cx + 0.36, z + 0.02), (cx + 0.92, z + 0.08), (cx + 0.92, z + 0.62)],
                  y - 0.36, y + 0.36, J.M("jb_anvil", "#4a5260", 0.4, spec=0.6))
        A.build()


def build(rng, lk):
    rng = random.Random(2101)
    lp = []
    # ---------------- 땅: 바깥 풀밭 + 큰 판석 광장
    S.plane("jb_ground", -160, -160, 160, 120, -0.12, J.noise("jb_grass", "#7cae58", "#6c9e4c", scale=0.07, rough=0.95, bump=0.0))
    G = K.Batch("jb_floor")
    G.box((0, -7, -0.32), (52.6, 54.6, 0.5), J.M("jb_grout", "#9c8f7c", 0.95))             # 줄눈 (윗면 -0.07)
    mats = [J.noise("jb_slab%d" % i, a, b, scale=0.5, rough=0.88, bump=0.004) for i, (a, b) in
            enumerate((("#cfc2aa", "#c6b8a0"), ("#c8baa2", "#beb098"), ("#d4c8b2", "#cbbea8"), ("#c4b7a2", "#bbad97")))]
    J.slabs(G, -25.5, 25.5, -31.5, 19.5, mats, rng, pitch=3.0, gap=0.3)
    G.build()
    tower(lk, rng)
    # ---------------- 집들
    red, red2 = "#c8543e", "#b84a36"
    wood = J.noise("jb_sign_wood", "#7a5232", "#6c482c", scale=1.2, rough=0.7)
    iron = J.M("jb_iron", "#3c4048", 0.45, spec=0.5)
    win = J.jb(lk, "win")
    # 빵집: 앞면 x=-18, 정면 +x. 노란 벽 + 붉은 지붕, 굵은 줄 차양과 빵 진열대
    B, f = J.house("jb_bakery", lk, "#f4d9a4", red, red2, door_x=-2.6, d=9.0, h=6.8, chimney=-1)
    cw = [J.M("jb_awn_a", "#e8705a", 0.8), J.M("jb_awn_b", "#fbf0dc", 0.8)]
    for k in range(5):                                                                  # 차양 (폭 0.96 굵은 줄, 줄끼리 높이 0.05 다름)
        x0, dz = -0.1 + k * 0.96, 0.05 * (k % 2)
        J.poly(B, cw[k % 2], [(x0, f - 0.1, 6.05 + dz), (x0 + 0.96, f - 0.1, 6.05 + dz), (x0 + 0.96, f + 2.0, 5.2 + dz), (x0, f + 2.0, 5.2 + dz),
                              (x0, f - 0.1, 5.75 + dz), (x0 + 0.96, f - 0.1, 5.75 + dz), (x0 + 0.96, f + 2.0, 4.9 + dz), (x0, f + 2.0, 4.9 + dz)],
               [(0, 1, 2, 3), (7, 6, 5, 4), (6, 7, 3, 2), (4, 5, 1, 0), (5, 6, 2, 1), (7, 4, 0, 3)])
    B.box((2.3, f + 0.75, 0.85), (4.2, 1.5, 1.8), wood)                                    # 진열대
    B.box((2.3, f + 0.8, 1.82), (4.5, 1.76, 0.22), J.M("jb_cloth", "#fbf4e6", 0.8))
    J.put_house(B, f, -18, -9, -90)
    Bn = K.SB("jb_breads")
    for k in range(4):
        J.ball(Bn, (k * 1.0 + 0.8, f + 0.85, 2.14), 0.42, 0.6, 0.34, J.M("jb_bread%d" % (k % 2), ("#d08a3c", "#e0a452")[k % 2], 0.6), 18, 10)
    J.place(Bn, -18 - f, -9, -90)
    Bn.build()
    X = K.Batch("jb_signs")
    blade_sign(X, -18.0, -7.2, 7.5, 1, "bread", wood, iron)
    blade_sign(X, 18.0, -7.2, 7.5, -1, "anvil", wood, iron)
    X.build()
    # 대장간: 앞면 x=18, 정면 -x. 돌빛 벽 + 짙은 지붕, 열린 작업장에 화덕 불빛
    B, f = J.house("jb_smithy", lk, "#c9beb0", "#5c6470", "#525a66", trim="#5a4232", d=9.0, h=6.8, opening=True)
    B.box((0, f + 0.0, 2.8), (7.6, 0.2, 5.6), J.M("jb_forge_in", "#2c2420", 0.95))             # 작업장 안 (어두운 불투명 판, 앞면 f+0.1)
    tm = J.noise("jb_trim_5a4232", "#5a4232", "#4f3a2c", scale=1.2, rough=0.7, bump=0.01)
    for sx in (-1, 1):
        B.box((sx * 3.95, f + 0.1, 2.9), (0.6, 0.7, 5.8), tm)
    B.box((0, f + 0.14, 5.85), (8.9, 0.9, 0.6), tm)
    stn = J.M("jb_forge", "#7c746a", 0.9)
    anv = J.M("jb_anvil", "#4a5260", 0.4, spec=0.6)
    B.box((-1.7, f + 0.6, 1.2), (3.0, 1.7, 2.4), stn)                                         # 화덕
    B.box((-1.7, f + 0.55, 4.2), (2.4, 1.1, 1.5), stn)
    B.box((-1.7, f + 0.66, 2.46), (2.2, 1.2, 0.3), J.glow("#ff7a2c", 2.6))
    J.cyl(B, (1.9, f + 1.0, 0), (0, 0, 1), 0.62, 1.2, wood, sides=16)                             # 모루 받침 통나무
    B.box((1.9, f + 1.0, 1.42), (0.7, 0.6, 0.5), anv)
    B.box((1.9, f + 1.0, 1.82), (1.7, 0.72, 0.42), anv)
    J.put_house(B, f, 18, -9, 90)
    J.light((16.2, -8.0, 3.4), "#ff9a4c", 130.0 * (1.0 + win), 0.6)
    houses = (("jb_h3", "#e4c8d0", "#5f8f6a", "#54825f", "#7a5a40", -20, 4.6, -90, 9.0, 6.4, "#6a7e9a", 1),
              ("jb_h4", "#cfe0e4", "#d88a3e", "#c87c34", "#6e4a30", 20, 4.6, 90, 9.0, 7.0, "#4e7a6a", -1),
              ("jb_h5", "#f0e6d0", "#6a6aa8", "#5e5e9a", "#6e4a30", -14.4, -27, 0, 10.0, 7.4, "#8a5a36", 1),
              ("jb_h6", "#e8d0b0", "#a8485a", "#983f50", "#5a4232", 14.4, -27, 0, 10.0, 6.6, "#5a7a4a", -1),
              ("jb_h7", "#dfe4cc", "#4f7f94", "#467488", "#6e4a30", -11, 24, 180, 10.0, 6.8, "#8a5a36", 1),
              ("jb_h8", "#f2d8c0", "#8a6a4a", "#7c5e42", "#5a4232", 11, 24, 180, 10.0, 7.2, "#6a4a7a", -1))
    for (nm, wall, r1, r2, tr, x, y, yaw, w, h, dc, ch) in houses:
        B, f = J.house(nm, lk, wall, r1, r2, trim=tr, w=w, h=h, door_c=dc, chimney=ch)
        J.put_house(B, f, x, y, yaw)
    # ---------------- 우물 (-9, 6) 지름 3
    W = K.Batch("jb_well")
    st = J.noise("jb_well_stone", "#a89e90", "#9a9082", scale=0.7, rough=0.9, bump=0.006)
    K.ring_wall(W, 1.12, 1.5, -0.1, 1.7, st, sides=32)
    K.ring_wall(W, 1.0, 1.66, 1.62, 1.98, J.M("jb_well_rim", "#c0b6a6", 0.85), sides=32)
    W.cone((0, 0, 0.2), 1.2, 1.2, 0.8, J.M("jb_water", "#3a7fa8", 0.15, spec=0.7), sides=32)
    for sx in (-1, 1):
        W.box((sx * 1.33, 0, 2.7), (0.3, 0.36, 4.7), wood)
    J.cyl(W, (-1.6, 0, 4.0), (1, 0, 0), 0.2, 3.2, wood, sides=14)
    J.cyl(W, (0, 0, 2.7), (0, 0, 1), 0.1, 1.3, J.M("jb_rope", "#d8c08a", 0.9), sides=12)
    W.cone((0, 0, 2.05), 0.36, 0.46, 0.75, J.M("jb_bucket", "#a87444", 0.7), sides=18)
    J.prism_y(W, [(-2.1, 4.9), (2.1, 4.9), (0, 6.3)], -1.35, 1.35, J.M("jb_roof_c8543e", red, 0.75))
    J.place(W, -9, 6, 0)
    W.build()
    # ---------------- 등불 기둥 4개
    L = K.Batch("jb_lamps")
    for (x, y) in ((-12, -18), (12, -18), (-12, 6), (12, 6)):
        J.lamp_post(L, x, y, lk, lp)
    L.build()
    # ---------------- 나무·나무통 (가장자리만)
    T = K.SB("jb_trees")
    bark = J.M("jb_bark", "#6a4a34", 0.9)
    leaf = [J.M("jb_leaf%d" % i, c, 0.9, spec=0.1) for i, c in enumerate(("#6aa848", "#5c9a40", "#7ab652"))]
    for (x, y, s) in ((-23.5, -20, 1.0), (23.5, -20, 1.05), (-24, 14.5, 0.9), (24, 14.5, 0.95), (-30, -34, 1.3), (31, -36, 1.35), (-34, 2, 1.2),
                      (35, 0, 1.2), (-7.4, -40, 1.2), (8, -42, 1.25), (0, 34, 1.3), (-24, 32, 1.2), (25, 33, 1.25)):
        J.cyl(T, (x, y, -0.2), (0, 0, 1), 0.55 * s, 6.5 * s, bark, sides=14, r1=0.4 * s)
        for j in range(5):
            a = j * 1.57 + x
            r = 1.5 * s if j else 0.0
            J.ball(T, (x + math.cos(a) * r, y + math.sin(a) * r, (7.0 + (1.3 if j == 0 else (j % 2) * 0.5)) * s), 2.3 * s, 2.3 * s, 2.0 * s, leaf[j % 3], 22, 13)
    T.build()
    P = K.Batch("jb_barrels")
    brl, hoop = J.M("jb_barrel", "#a06c3e", 0.7), J.M("jb_hoop", "#5a4a40", 0.5)
    for (x, y) in ((-16.6, -15.6), (16.4, -2.6), (17.2, -15.4)):
        P.cone((x, y, 0), 0.72, 0.88, 0.95, brl, sides=20)
        P.cone((x, y, 0.95), 0.88, 0.72, 0.95, brl, sides=20)
        P.cone((x, y, 0.78), 0.95, 0.95, 0.34, hoop, sides=20)
    P.build()
    # ---------------- 먼 언덕 + 언덕 위 작은 왕궁
    Hl = K.SB("jb_hills")
    hc = [J.M("jb_hill%d" % i, c, 0.95, spec=0.05) for i, c in enumerate(("#6fa45a", "#7eb066", "#639650"))]
    for k in range(9):
        J.ball(Hl, (-112 + k * 28 + rng.uniform(-5, 5), -98 + rng.uniform(-7, 7), -8), rng.uniform(22, 30), 18, rng.uniform(17, 25), hc[k % 3], 36, 18)
    for k in range(6):
        J.ball(Hl, (-90 + k * 36, 84, -8), 26, 16, 19, hc[k % 3], 36, 18)
    for sd in (-1, 1):
        for k in range(4):
            J.ball(Hl, (sd * 92, -62 + k * 36, -8), 18, 24, 18 + 3 * (k % 2), hc[(k + 1) % 3], 36, 18)
    Hl.build()
    if J.jb(lk, "lamp") > 0:                                                             # 밤: 큰 달과 굵은 별 (발광 불투명 덩어리)
        N = K.SB("jb_moon")
        J.ball(N, (70, -260, 128), 13, 13, 13, J.glow("#fff0c4", 1.2), 40, 20)
        st = J.glow("#e8ecff", 1.0)
        for (x, z, r) in ((-96, 150, 1.2), (-70, 104, 0.9), (-52, 172, 1.1), (-34, 128, 0.9), (-14, 184, 1.2), (12, 150, 0.9), (34, 190, 1.1),
                          (44, 112, 0.9), (104, 170, 1.2), (118, 120, 0.9), (-120, 112, 1.1), (150, 146, 1.0), (-150, 168, 1.0)):
            J.ball(N, (x, -250, z), r * 1.4, r * 1.4, r * 1.4, st, 14, 8)
        for ob in N.build():
            ob.visible_shadow = False
    C = K.Batch("jb_palace")
    cw2, cr = J.M("jb_pal_wall", "#efe6d6", 0.85), J.M("jb_pal_roof", "#7a5aa0", 0.7)
    C.box((29, -88, 12), (16, 8, 32), cw2)
    for (x, h) in ((20, 22), (38, 22), (29, 29)):
        C.cone((x, -86, -4), 3.0, 3.0, h + 13, cw2, sides=24)
        C.cone((x, -86, 9 + h - 0.2), 3.8, 0.1, 6.5, cr, sides=24)
    C.build()
    # ---------------- 빛
    for (x, y, z, e) in lp:
        J.light((x, y, z), "#ffb765", e, 0.6)
    J.area((0, 26, 15), J.jb(lk, "fillc", "#ffffff"), 1500.0 * J.jb(lk, "fill", 0.6), size=30.0, rot=(math.radians(62), 0.0, math.radians(180)))
    if J.jb(lk, "lamp") > 0:                                                             # 밤: 탑을 아래에서 비추는 따뜻한 빛
        J.light((0, -17, 9), "#ffb870", 420.0 * J.jb(lk, "lamp"), 2.0)
        J.light((0, -18, 25), "#ffd9a0", 260.0 * J.jb(lk, "lamp"), 2.0)
        J.light((0, -21.5, 32.5), "#ffd9a0", 200.0 * J.jb(lk, "lamp"), 1.0)                  # 종
