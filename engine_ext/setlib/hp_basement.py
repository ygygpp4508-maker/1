"""hp_basement: 20편 학교 지하 창고 (engine_ext 2026-12, 전부 직접 모델링, 오리지널 디자인).

배치 (x 오른쪽 +, y 카메라 쪽 +, 바닥 z=0, 캐릭터 키 약 5)
- 바닥 [-8..8, -14..8] (큰 콘크리트 판 1.78, 넓은 줄눈), 벽 안쪽 면 x=±8, 뒤 벽 y=-14, 천장 높이 26 (위는 어둠에 잠김, 굵은 파이프·보).
- 돌계단: +y 쪽 위 (0, 20, 윗면 7.2) 에서 (0, 8) 바닥까지 내려옴. 폭 6 (x -3..3), 한 단 깊이 1.0 높이 0.6, 12단.
  계단 꼭대기 층계참 y 20..24, 뒤 벽 y=24 에 위층 문 (따뜻한 흰빛 발광 문틈). 계단 양옆 굵은 쇠 난간.
- 괴물이 일어나는 자리 (0, -6): 반지름 4 안은 비움 (금 간 둥근 콘크리트 판 윗면 0.05, 둘레 부서진 덩어리).
- 뒤 벽 y=-14 철문: 문틀 통로 폭 5 (x -2.5..2.5) 높이 7. 문짝 오브젝트 hp_iron_door (경첩 x=-2.5, y=-14, z축 회전),
  키 door_open 이면 -100도 (안쪽 -y 로 열림, 문 뒤 붉은 빛 통로).
- 양옆 벽 쪽 높은 쇠 선반 (윗단 z 12) + 쌓인 시험지 상자, 바닥에 흩어진 시험지 묶음 (가운데 비움).
- 빨간 비상등: 벽 (±7.7, -9 / -1 / 5, z 6) + 철문 위 (0,-13.6, 8.2) + 천장 매달린 등 (0,-6, 15). 계단 위 문빛 (흰빛 약하게).
룩: hp_basement (빨간 빛, 기본). 키 door_open.
"""
import math
import random

import hp_kit as H
import tw_kit as K
import sets as S


def build(rng, lk):
    rng = random.Random(2002)
    CEIL = 26.0
    red = lk.get("red", "#ff2a1c")
    redl = lk.get("red_light", (1.0, 0.16, 0.1))
    conc = [H.noise("hp_bs_slab%d" % i, a, b, scale=1.0, rough=0.9, bump=0.02) for i, (a, b) in
            enumerate((("#8a8680", "#7e7a74"), ("#94908a", "#88847e"), ("#7e7a74", "#726e68")))]
    wallm = [H.noise("hp_bs_wall%d" % i, a, b, scale=0.8, rough=0.92, bump=0.02) for i, (a, b) in
             enumerate((("#6e6a66", "#64605c"), ("#787470", "#6e6a66"), ("#66625e", "#5c5854")))]
    dark = H.M("hp_bs_mortar", "#1e1c1a", 0.95)
    iron = H.M("hp_bs_iron", "#4a4e56", 0.45, spec=0.5)
    rust = H.noise("hp_bs_rust", "#6a4a3a", "#5a4034", scale=1.2, rough=0.7)
    # ---------------- 바닥
    S.plane("hp_bs_mortar", -10.0, -16.0, 10.0, 26.0, -0.12, dark)
    B = K.Batch("hp_bs_floor")
    K.slab_floor(B, -8.0, 8.0, -14.0, 24.0, conc, rng, pitch=2.0, gap=0.22,
                 skip=lambda x, y: math.hypot(x, y + 6.0) < 3.6)
    B.build()
    # 괴물 자리: 둥근 콘크리트 판 (윗면 0.05) + 둘레 큰 금 (넓은 어두운 홈 = 판 사이 틈) + 부서진 덩어리
    Cr = K.SB("hp_bs_crack")
    disc_m = H.noise("hp_bs_disc", "#5e5a56", "#54504c", scale=0.8, rough=0.92, bump=0.03)
    for k in range(6):                                                   # 6 조각 부채꼴 (조각 사이 0.16 틈)
        a0, a1 = k * math.pi / 3 + 0.04, (k + 1) * math.pi / 3 - 0.04
        vs, fs = Cr.parts.setdefault(disc_m, ([], []))
        o = len(vs)
        n = 6
        ring = [(0.12 * math.cos((a0 + a1) / 2), 0.12 * math.sin((a0 + a1) / 2))]
        ring += [(3.3 * math.cos(a0 + (a1 - a0) * j / n), 3.3 * math.sin(a0 + (a1 - a0) * j / n)) for j in range(n + 1)]
        top = 0.05 + 0.03 * (k % 3)
        for (x, y) in ring:
            vs.append((x, y - 6.0, -0.3))
            vs.append((x, y - 6.0, top))
        m = len(ring)
        fs.append(tuple(o + 2 * i + 1 for i in range(m)))                     # 윗면
        fs.append(tuple(o + 2 * i for i in reversed(range(m))))               # 아랫면
        for i in range(m):
            j = (i + 1) % m
            fs.append((o + 2 * i, o + 2 * j, o + 2 * j + 1, o + 2 * i + 1))
    for k in range(9):
        a = k * 2 * math.pi / 9 + 0.2
        r = rng.uniform(3.6, 4.2)
        K.lump(Cr, (r * math.cos(a), -6.0 + r * math.sin(a), 0.1), rng.uniform(0.35, 0.6), rng.uniform(0.35, 0.6), 0.28,
               conc[k % 3], rng, 9, 6, 0.18)
    Cr.build()
    # ---------------- 벽 (양옆, 뒤, 계단 뒤)
    for sd in (-1, 1):
        W = K.Batch("hp_bs_wall_%s" % ("R" if sd > 0 else "L"))
        K.block_wall(W, -15.0, 25.0, sd * 8.0, -0.2, CEIL, wallm, rng, face=-sd, depth=1.2, bh=2.2, bw=(3.2, 5.0), axis="y",
                     skip=[(yy, 0.81) for yy in (-9.0, -1.0, 5.0, 13.0)])
        for yy in (-9.0, -1.0, 5.0, 13.0):
            W.box((sd * 7.55, yy, (CEIL + 0.3) / 2), (1.3, 1.62, CEIL + 0.3), wallm[0])           # 벽 기둥 (0.45 나옴)
        obs = W.build()
        S.cutaway(obs, (sd * 7.7, 0.0, 0.0), (-sd, 0.0, 0.0))
    # 뒤 벽 y=-14 (철문 통로 폭 5, 높이 7)
    W = K.Batch("hp_bs_wall_back")
    for sd in (-1, 1):
        xa, xb = (3.4, 7.9) if sd > 0 else (-7.9, -3.4)
        K.block_wall(W, xa, xb, -14.0, -0.2, CEIL, wallm, rng, face=1, depth=1.2, bh=2.0, bw=(2.6, 4.0))
    K.block_wall(W, -3.4, 3.4, -14.0, 8.0, CEIL, wallm, rng, face=1, depth=1.2, bh=2.0, bw=(2.6, 4.0))
    for sd in (-1, 1):
        W.box((sd * 2.95, -13.85, 3.85), (0.9, 1.1, 7.9), iron)                    # 문틀 기둥 (안쪽 면 x=±2.5)
    W.box((0.0, -13.85, 7.4), (7.0, 1.2, 1.0), iron)                              # 문틀 위 (아랫면 6.9)
    for k in range(4):
        W.box((-2.2 + k * 1.47, -13.2, 7.4), (0.3, 0.06, 0.3), H.M("hp_bs_rivet", "#62666e", 0.4))   # 큰 리벳 4개 (틀 앞면에서 0.03 띄움)
    # 문 뒤 통로 (붉은 빛)
    for sd in (-1, 1):
        W.box((sd * 3.0, -17.5, 4.0), (1.0, 6.0, 8.0), dark)
    W.box((0.0, -17.5, 7.9), (5.4, 6.0, 0.8), dark)
    W.box((0.0, -20.3, 3.8), (5.4, 0.6, 7.6), H.glow("#a01008", 1.6))
    W.box((0.0, -17.5, -0.25), (5.4, 6.0, 0.5), conc[2])
    obs = W.build()
    S.cutaway(obs, (0.0, -13.7, 0.0), (0.0, 1.0, 0.0))
    # 철문 문짝 (경첩 x=-2.5, y=-14.3 에서 +x 로 4.9)
    Dr = K.Batch("hp_iron_door")
    Dr.box((2.45, 0.0, 3.43), (4.86, 0.36, 6.82), rust)
    for zz in (1.2, 3.4, 5.6):
        Dr.box((2.45, 0.22, zz), (4.5, 0.12, 0.42), iron)                          # 가로 띠 (앞면 0.28)
    Dr.box((4.3, 0.36, 3.2), (0.24, 0.22, 1.1), H.M("hp_bs_handle", "#2a2c30", 0.4))
    Dr.box((2.45, 0.24, 6.3), (1.6, 0.1, 0.5), H.glow(red, 2.0))                    # 문 위 붉은 표시 (글씨 없음)
    dob = Dr.build()
    for ob in dob:
        ob.location = (-2.5, -14.3, 0.0)
        ob.name = "hp_iron_door"
        if lk.get("door_open"):
            ob.rotation_euler = (0.0, 0.0, math.radians(-100.0))
    # ---------------- 계단 (위 +y 에서 내려옴): 12단, 깊이 1.0, 높이 0.6 -> 꼭대기 (0,20) 윗면 7.2
    St = K.Batch("hp_bs_stairs")
    for k in range(12):
        y0 = 8.0 + k * 1.0
        top = 0.6 * (k + 1)
        St.box((0.0, y0 + 0.5, top / 2 - 0.1), (6.0, 1.0, top + 0.2), conc[k % 3])
        St.box((0.0, y0 + 0.06, top + 0.02), (6.1, 0.2, 0.12), H.M("hp_bs_nosing", "#a8a49c", 0.6))   # 디딤 앞 모서리 (윗면 0.08 높음)
        for sd in (-1, 1):
            St.box((sd * 3.4, y0 + 0.5, (top + 0.3) / 2), (0.8, 1.0, top + 0.7), wallm[1])   # 계단 옆 턱벽 (계단보다 0.4 높게 한 단씩)
    St.box((0.0, 22.25, 3.5), (6.0, 4.5, 7.4), conc[0])                             # 층계참 (윗면 7.2, y 20..24.5)
    # 난간: 굵은 기둥 + 기울어진 손잡이
    for sd in (-1, 1):
        for k in range(0, 13, 3):
            y = 8.3 + k * 1.0
            z = 0.6 * max(k, 0.5) + 0.04
            St.box((sd * 3.4, y, z + 1.6), (0.22, 0.22, 3.3), iron)
        a = math.atan2(7.2, 12.0)
        L = math.hypot(12.0, 7.2) + 0.6
        K.cyl(St, (sd * 3.4, 8.0, 3.25), (0.0, math.cos(a), math.sin(a)), 0.16, L, iron, sides=10)
    obs = St.build()
    # 계단 위 뒤 벽 (y=24.5) + 위층 문 (흰빛 문틈)
    Up = K.Batch("hp_bs_wall_up")
    Up.box((0.0, 25.0, CEIL / 2), (16.4, 1.0, CEIL + 0.4), wallm[2])
    Up.box((0.0, 24.45, 10.2), (3.2, 0.2, 6.0), H.glow("#fff0d8", 2.2))               # 열린 문틈 빛 (y 24.35 앞면)
    for sd in (-1, 1):
        Up.box((sd * 1.85, 24.4, 10.4), (0.5, 0.5, 6.4), iron)
    Up.box((0.0, 24.4, 13.5), (4.2, 0.6, 0.5), iron)
    obs = Up.build()
    S.cutaway(obs, (0.0, 24.4, 0.0), (0.0, -1.0, 0.0))
    # ---------------- 천장 (높이 26, 어둠 속): 판 + 굵은 보 + 파이프
    C = K.Batch("hp_bs_ceil")
    C.box((0.0, 5.0, CEIL + 0.5), (17.6, 42.0, 1.0), H.M("hp_bs_ceilm", "#2a2826", 0.95))
    for yy in (-9.0, -1.0, 5.0, 13.0, 21.0):
        C.box((0.0, yy, CEIL - 0.7), (16.2, 1.2, 1.4), wallm[2])
    for (x, z, r) in ((-5.0, CEIL - 2.4, 0.45), (5.6, CEIL - 2.8, 0.35), (-6.6, 16.0, 0.3)):
        K.cyl(C, (x, -15.0, z), (0, 1, 0), r, 40.0, H.M("hp_bs_pipe", "#5a5e62", 0.5), sides=12)
    obs = C.build()
    S.cutaway(obs, (0.0, 0.0, CEIL - 1.5), (0.0, 0.0, -1.0))
    # 매달린 등 (괴물 자리 위, 높이 15): 굵은 줄 + 쇠 갓 + 빨간 발광 전구
    Hl = K.Batch("hp_bs_hang")
    K.cyl(Hl, (0.0, -6.0, 15.6), (0, 0, 1), 0.07, CEIL - 15.6, iron, sides=6)
    Hl.cone((0.0, -6.0, 14.9), 1.0, 0.25, 0.8, iron, sides=14)
    Hl.build()
    Hb = K.SB("hp_bs_bulb")
    K.ball(Hb, (0.0, -6.0, 14.75), 0.36, 0.36, 0.4, H.glow(red, 5.0), 14, 8)
    Hb.build()
    # ---------------- 선반 + 시험지 상자
    Sh = K.Batch("hp_bs_shelves")
    box_m = [H.noise("hp_bs_box%d" % i, a, b, scale=1.2, rough=0.85) for i, (a, b) in
             enumerate((("#b08a5a", "#a47e50"), ("#c09868", "#b48c5c"), ("#9a7848", "#8e6e42")))]
    paper = H.M("hp_bs_paper", "#ece6d6", 0.85)
    paper2 = H.M("hp_bs_paper2", "#e2dac6", 0.85)
    for sd in (-1, 1):
        for (ya, yb) in ((-13.2, -9.9), (-8.1, -1.9), (-0.1, 4.1)):
            x = sd * 6.6
            for yy in (ya + 0.15, yb - 0.15):
                for xx in (x - 0.75, x + 0.75):
                    Sh.box((xx, yy, 6.4), (0.18, 0.18, 12.8), iron)                   # 선반 기둥
            for zz in (0.4, 4.4, 8.4, 12.4):
                Sh.box((x, (ya + yb) / 2, zz), (1.8, yb - ya - 0.04, 0.16), iron)    # 선반 판 (기둥 바깥 면보다 0.06 큼)
                n = max(1, int((yb - ya) / 1.7))
                if zz > 12.0:
                    continue
                for j in range(n):
                    if rng.random() < 0.15:
                        continue
                    by = ya + (j + 0.5) * (yb - ya) / n
                    h = rng.uniform(1.6, 2.6)
                    w = (yb - ya) / n - 0.3
                    Sh.box((x, by, zz + 0.08 + h / 2), (1.3, w, h), box_m[(j + int(zz)) % 3], yaw=rng.uniform(-3, 3))
                    if rng.random() < 0.55:                                            # 상자 위로 삐져나온 시험지 묶음
                        Sh.box((x - sd * 0.1, by, zz + 0.08 + h + 0.1), (1.0, w - 0.3, 0.26), paper)
    # 바닥 상자 더미 (앞쪽 모서리, 계단 옆)
    for (x, y, s, z) in ((-5.6, 6.0, 2.0, 0.0), (-5.4, 6.1, 1.6, 2.2), (5.8, 6.4, 2.2, 0.0), (4.9, 3.8, 1.5, 0.0),
                         (-6.0, -12.4, 1.8, 0.0), (5.9, -12.0, 2.0, 0.0), (6.0, -12.1, 1.5, 2.2)):
        Sh.box((x, y, z + s / 2), (s, s * 0.9, s), box_m[int(x * 3) % 3], yaw=rng.uniform(-12, 12))
        Sh.box((x, y, z + s + 0.1), (s * 0.7, s * 0.6, 0.2), paper2, yaw=rng.uniform(-20, 20))
    Sh.build()
    # 흩어진 시험지 (두꺼운 판, 층마다 0.06 높이 차, 괴물 자리·계단 길은 비움)
    Pp = K.Batch("hp_bs_papers")
    k = 0
    put = []
    while k < 26:
        x, y = rng.uniform(-6.5, 6.5), rng.uniform(-13.0, 7.0)
        if math.hypot(x, y + 6.0) < 4.6 or (abs(x) < 3.4 and y > 3.0) or abs(x) < 1.6:
            continue
        if any(math.hypot(x - a, y - b) < 1.6 for (a, b) in put):            # 서로 안 겹치게
            continue
        put.append((x, y))
        Pp.box((x, y, 0.035 + 0.06 * (k % 3)), (0.9, 1.2, 0.05), paper if k % 2 else paper2, yaw=rng.uniform(0, 180))
        k += 1
    Pp.build()
    # ---------------- 빨간 비상등 (벽 쇠 상자 + 발광 불투명 덮개)
    E = K.Batch("hp_bs_lamps")
    lp = []
    for sd in (-1, 1):
        for yy in (-9.0, -1.0, 5.0):
            E.box((sd * 6.75, yy, 6.0), (0.5, 0.9, 0.7), iron)                        # 기둥 앞면 6.9 에 붙임 (속으로 파묻힘)
            E.box((sd * 6.48, yy, 6.0), (0.12, 0.7, 0.5), H.glow(red, 5.0))
            lp.append((sd * 5.6, yy, 6.0, 140.0))
    E.box((0.0, -13.2, 8.4), (1.2, 0.5, 0.6), iron)
    E.box((0.0, -12.9, 8.4), (0.9, 0.12, 0.4), H.glow(red, 5.0))
    lp.append((0.0, -12.0, 8.4, 160.0))
    E.build()
    # ---------------- 빛
    K.lights(lp, redl, radius=0.35)
    H.light((0.0, -6.0, 14.2), redl, 600.0, 0.4)                                     # 매달린 등
    H.light((0.0, -19.0, 3.8), redl, 160.0, 1.0)                                     # 문 뒤 통로
    H.light((0.0, 22.0, 10.0), "#ffe8c8", 260.0, 1.2)                                # 위층 문빛 (계단 위)
    H.area((0.0, 8.0, 12.0), "#ff8070", 280.0, size=10.0)                            # 낮은 붉은 채움 (그림자 없음)
    H.area((0.0, -8.0, 12.0), "#ff6050", 220.0, size=10.0)
