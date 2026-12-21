"""tw_hall: 19편 탑 안 돌 복도 방 (engine_ext 2026-12, 전부 직접 모델링, 오리지널 디자인).
1층 함정 방, 7층 이끼 방, 오르는 길 몽타주에 룩만 바꿔 씀 (tw_dungeon 횃불 주황 / tw_moss 이끼 초록).

배치 (x 오른쪽 +, y 카메라 쪽 +, 바닥 z=0, 캐릭터 키 약 5)
- 복도 폭 12 (벽 안쪽 면 x=±6), 바닥 [-6..6, -28..10], 복도는 -y 로 뻗음. 시작 자리 (0, 8).
- 바닥: 큰 돌판 1.78 (간격 2.0, 줄눈 0.22 넓게, 가는 격자 없음). 판 중심 x = -4,-2,0,2,4, y = -16..10 (짝수).
  벽 쪽 x 5..6 은 낮은 굽돌 (윗면 0.12).
- 함정 돌: 가운데 (0, -2) 크기 1.78, 색이 조금 다름 (오브젝트 tw_trap_stone, 창 묶음 소품 spear_trap 이 여기서 솟음).
- 계단: y -17 에서 시작, 한 단 깊이 1.0 높이 0.5, 9단, 끝 (0, -26) 윗면 4.5. 층계참 y -26..-30 (윗면 4.5), 뒤 벽 y=-30 에 아치 통로 (폭 4.4).
- 앞 벽 y=12 에 아치 통로 (폭 5, 들어온 길). 천장 높이 13 (굵은 들보 z 11.6~12.6).
- 벽 기둥 (벽에서 0.7 나옴) y = 6, -2, -10, -18 에 횃불 (높이 4.6). 카메라가 벽·천장 바깥으로 가면 그 벽은 숨김 (cutaway).
- tw_moss (키 moss): 벽 아래 이끼 덩어리, 천장에서 늘어진 굵은 덩굴, 빛나는 버섯 무더기, 판석 틈 이끼 덩어리.
룩: tw_dungeon (기본) / tw_moss.
"""
import math
import random

import tw_kit as K
import sets as S
from sets import plane


def build(rng, lk):
    rng = random.Random(1902)
    moss = bool(lk.get("moss"))
    lp = []
    if moss:
        sl = [K.noise("tw_slab_m%d" % i, a, b, scale=1.1, rough=0.88, bump=0.03) for i, (a, b) in
              enumerate((("#7a8270", "#6e7664"), ("#848a76", "#787e6a"), ("#6e7666", "#646c5c")))]
        wm = [K.noise("tw_wblock_m%d" % i, a, b, scale=0.9, rough=0.9, bump=0.03) for i, (a, b) in
              enumerate((("#5e6a58", "#56624e"), ("#687262", "#5e6858"), ("#54604e", "#4c5846")))]
        trap = K.noise("tw_trap_m", "#8e8a70", "#848064", scale=1.1, rough=0.85, bump=0.03)
    else:
        sl = [K.noise("tw_slab_d%d" % i, a, b, scale=1.1, rough=0.88, bump=0.03) for i, (a, b) in
              enumerate((("#8a847a", "#7e786e"), ("#948e82", "#888276"), ("#7e786e", "#726c62")))]
        wm = [K.noise("tw_wblock_d%d" % i, a, b, scale=0.9, rough=0.9, bump=0.03) for i, (a, b) in
              enumerate((("#7a7268", "#70685e"), ("#847c70", "#7a7266"), ("#6e665c", "#645c52")))]
        trap = K.noise("tw_trap_d", "#9a8a70", "#908064", scale=1.1, rough=0.85, bump=0.03)
    dark = K.M("tw_mortar", "#24201c", 0.95)
    # ---------------- 바닥: 줄눈 바닥 (z -0.12) + 돌판
    plane("twh_mortar", -8.0, -32.0, 8.0, 16.0, -0.12, dark)
    B = K.Batch("twh_floor")
    K.slab_floor(B, -5.0, 5.0, -17.0, 11.0, sl, rng, pitch=2.0, gap=0.22, skip=lambda x, y: abs(x) < 0.1 and abs(y + 2.0) < 0.1)
    B.build()
    TB = K.Batch("tw_trap_stone")
    TB.box((0.0, -2.0, -0.25), (1.78, 1.78, 0.5), trap)
    TB.build()
    G = K.Batch("twh_curb")
    for sd in (-1, 1):
        G.box((sd * 5.5, -3.0, -0.1), (0.9, 28.0, 0.44), sl[1])         # 굽돌 (윗면 0.12)
    # 계단 (벽 속까지 폭 12.6) + 층계참
    for k in range(9):
        y1 = -17.0 - k * 1.0
        top = 0.5 * (k + 1)
        G.box((0.0, y1 - 0.5, top / 2 - 0.1), (12.6, 1.0, top + 0.2), sl[k % 3])
    G.box((0.0, -28.25, 2.2), (12.6, 4.5, 4.6), sl[0])                 # 층계참 윗면 4.5 (y -26..-30.5)
    G.box((0.0, 11.5, -0.06), (12.6, 0.96, 0.2), sl[2])                 # 앞 문턱돌 (윗면 0.04)
    G.build()
    # ---------------- 벽 (양옆은 cutaway 그룹 따로)
    for sd in (-1, 1):
        W = K.Batch("twh_wall_%s" % ("R" if sd > 0 else "L"))
        K.block_wall(W, -31.0, 13.0, sd * 6.0, -0.2, 13.4, wm, rng, face=-sd, depth=1.2, bh=1.7, axis="y",
                     skip=[(yy, 0.81) for yy in (6.0, -2.0, -10.0, -18.0)])
        for yy in (6.0, -2.0, -10.0, -18.0):
            W.box((sd * 5.55, yy, 6.4), (1.3, 1.62, 13.0), wm[0])          # 벽 기둥 (벽면 6.0 에서 0.75 나옴)
            if yy > -15:
                W.box((sd * 5.45, yy, 0.25), (1.6, 2.14, 0.7), wm[2])      # 기둥 밑돌 (계단 위 기둥은 없음)
            W.box((sd * 5.45, yy, 11.0), (1.6, 2.0, 0.5), wm[2])          # 기둥 머리
            if yy > -15:
                K.wall_torch(W, sd * 4.9, yy, 4.6, -sd, 0, lk, lp)
            else:
                K.wall_torch(W, sd * 4.9, yy, 4.6 + 3.0, -sd, 0, lk, lp)  # 계단 위 기둥: 더 높이
        obs = W.build()
        S.cutaway(obs, (sd * 5.8, 0.0, 0.0), (-sd, 0.0, 0.0))
    # 뒤 벽 y=-30 (층계참 위 아치 통로) / 앞 벽 y=12 (들어온 아치)
    for (yw, face, w_open, base, nm) in ((-30.5, 1, 4.4, 4.5, "back"), (12.0, -1, 5.0, 0.0, "front")):
        W = K.Batch("twh_wall_" + nm)
        hop = 3.6 if nm == "back" else 5.0
        top = base + hop + w_open / 2 + 1.2
        for sd in (-1, 1):
            xa, xb = (w_open / 2 + 1.0, 5.9) if sd > 0 else (-5.9, -(w_open / 2 + 1.0))
            K.block_wall(W, xa, xb, yw, base - 0.2, 13.3, wm, rng, face=face, depth=1.2, bh=1.55)   # 줄 높이를 옆벽과 다르게   # 윗면 13.3 (옆벽 13.4 와 다름)
        K.block_wall(W, -w_open / 2 - 1.0, w_open / 2 + 1.0, yw, top, 13.3, wm, rng, face=face, depth=1.2, bh=1.55)
        K.arch(W, 0.0, yw - face * 0.3, w_open, hop, 1.0, wm[2], depth=1.6, sides=12, z0=base)
        # 아치 안쪽 어두운 통로 (짧은 상자, 아치 돌과 교차)
        ty = yw - face * 3.0
        for sd in (-1, 1):
            W.box((sd * (w_open / 2 + 0.5), ty, base + 4.1), (0.9, 4.4, 8.2), dark)     # 안쪽 면이 아치 기둥보다 0.05 바깥
        W.box((0.0, ty, base + hop + w_open / 2 + 0.7), (w_open + 0.4, 4.3, 1.0), dark)
        W.box((0.0, yw - face * 5.3, base + 4.05), (w_open + 0.4, 0.6, 8.5), K.M("tw_tunnel", "#14110e", 0.95))
        W.box((0.0, ty, base - 0.25), (w_open + 0.4, 4.4, 0.5), dark if nm == "back" else sl[0])
        obs = W.build()
        S.cutaway(obs, (0.0, yw - face * 0.9, 0.0), (0.0, face, 0.0))
    # ---------------- 천장 + 들보
    C = K.Batch("twh_ceil")
    C.box((0.0, -9.0, 13.6), (13.4, 43.6, 0.8), K.M("tw_ceil", "#3a342e", 0.95))
    beam = K.noise("tw_beam", "#5a4232", "#4e3a2c", scale=1.5, rough=0.8)
    for yy in (6.0, -2.0, -10.0, -18.0, -26.0):
        C.box((0.0, yy, 12.4), (12.2, 1.2, 1.2), beam)
        for sd in (-1, 1):
            C.box((sd * 5.35, yy, 11.3), (1.0, 1.0, 1.4), beam)           # 받침 (기둥 면보다 0.05 안쪽으로 나옴)
    for xx in (-3.0, 3.0):
        C.box((xx, -9.0, 12.95), (0.8, 42.8, 0.5), beam)                  # 세로 들보 (가로 들보 위)
    obs = C.build()
    S.cutaway(obs, (0.0, 0.0, 12.0), (0.0, 0.0, -1.0))
    # ---------------- 소품: 부서진 항아리·돌 부스러기 (벽 쪽), 이끼
    D = K.SB("twh_dress")
    rub = K.noise("tw_rubble", "#6e685e", "#625c52", scale=1.2)
    pot = K.M("tw_pot", "#a0643e", 0.7)
    for (x, y) in ((-4.6, 9.0), (4.5, 3.6), (-4.4, -7.0), (4.6, -13.0)):
        K.lathe(D, x, y, -0.02, 1.2, lambda u: 0.32 + 0.28 * math.sin(math.pi * min(1.0, u * 1.1)) - 0.12 * u, pot, 14, 8)
    for k in range(10):
        x = rng.choice((-1, 1)) * rng.uniform(4.3, 4.9)
        y = rng.uniform(-15.0, 10.0)
        K.lump(D, (x, y, 0.12), rng.uniform(0.3, 0.5), rng.uniform(0.3, 0.5), 0.26, rub, rng, 10, 6, 0.15)
    if moss:
        mm = [K.M("tw_moss%d" % i, c, 0.95, spec=0.1) for i, c in enumerate(("#3e7a34", "#4a8a3a", "#346a2e"))]
        for k in range(46):                                         # 벽 아래 이끼 둔덕
            sd = rng.choice((-1, 1))
            y = rng.uniform(-16.0, 11.0)
            K.ball(D, (sd * rng.uniform(5.0, 5.4), y, rng.uniform(0.0, 0.25)), rng.uniform(0.6, 1.0), rng.uniform(0.9, 1.5),
                   rng.uniform(0.35, 0.6), mm[k % 3], 12, 7)
        for k in range(26):                                         # 벽 위쪽 이끼 덩어리 (벽면에 파묻힘)
            sd = rng.choice((-1, 1))
            K.ball(D, (sd * 6.05, rng.uniform(-28.0, 11.0), rng.uniform(3.0, 12.0)), 0.45, rng.uniform(0.8, 1.6), rng.uniform(0.5, 1.0),
                   mm[k % 3], 12, 7)
        for k in range(14):                                         # 판석 틈 이끼 (줄눈 위 둥근 덩어리)
            x = rng.choice((-3.0, -1.0, 1.0, 3.0))
            y = rng.choice(range(-15, 11, 2)) + 0.0
            if abs(x) < 1.5 and abs(y + 2.0) < 2.5:
                continue
            K.ball(D, (x, y, -0.05), 0.42, 0.42, 0.2, mm[k % 3], 10, 6)
        vine = K.M("tw_vine", "#2e5a28", 0.9)
        for k in range(16):                                         # 천장에서 늘어진 굵은 덩굴 (끝에 잎 덩어리)
            sd = rng.choice((-1, 1))
            x, y = sd * rng.uniform(3.8, 5.2), rng.uniform(-24.0, 3.0)     # 입구 쪽 (카메라 자리) 은 비움
            L = rng.uniform(2.5, 5.0)
            K.cyl(D, (x, y, 12.9), (rng.uniform(-0.1, 0.1), rng.uniform(-0.1, 0.1), -1.0), 0.14, L, vine, sides=6, r1=0.09)
            K.ball(D, (x, y, 12.9 - L), 0.32, 0.32, 0.42, mm[k % 3], 10, 6)
        mush_cap = K.glow("#7affc8", 2.2)
        mush_st = K.M("tw_mush_stem", "#d8e8c8", 0.7)
        for k in range(9):                                          # 빛 버섯 무더기 (굵은 줄기 + 둥근 갓)
            sd = rng.choice((-1, 1))
            x0, y0 = sd * rng.uniform(4.6, 5.0), rng.uniform(-15.0, 10.0)
            for j in range(3):
                x, y = x0 + rng.uniform(-0.3, 0.3), y0 + rng.uniform(-0.5, 0.5)
                h = rng.uniform(0.5, 1.1)
                K.cyl(D, (x, y, -0.05), (0, 0, 1), 0.1, h, mush_st, sides=8)
                K.ball(D, (x, y, h - 0.02), rng.uniform(0.28, 0.42), 0.36, 0.2, mush_cap, 12, 6)
            if k % 3 == 0:
                lp.append((x0 - sd * 0.6, y0, 1.2, 40.0))
    D.build()
    # ---------------- 빛
    tc = lk.get("torch_light", (1.0, 0.62, 0.3))
    K.lights([p for p in lp if p[3] > 50], tc, radius=0.35)
    K.lights([p for p in lp if p[3] <= 50], (0.45, 1.0, 0.75), radius=0.5)
    for yy in (6.0, -6.0, -18.0):                                   # 부드러운 채움 (그림자 없음)
        K.light((0.0, yy, 10.0), "#ffd0a0" if not moss else "#b0f0b0", 160.0, 4.0)
    K.light((0.0, -33.0, 8.5), "#ffb070" if not moss else "#a0f0a0", 120.0, 1.0)     # 뒤 통로 안 빛
