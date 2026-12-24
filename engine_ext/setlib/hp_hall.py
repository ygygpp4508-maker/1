"""hp_hall: 20편 학교 강당 시험장 (engine_ext 2026-12, 전부 직접 모델링, 오리지널 디자인).

배치 (x 오른쪽 +, y 카메라 쪽 +, 바닥 z=0, 캐릭터 키 약 5)
- 바닥 [-20..20, -24..16] 넓은 나무 널, 벽 안쪽 면 x=±20, 뒤 벽 y=16, 무대 뒤 벽 y=-24, 천장 높이 26 (굵은 들보 아랫면 23.4).
- 무대 [-14..14, -24..-14] 높이 2 (앞 끝 y=-14). 무대 계단 2개: x=±11.5 (폭 3), y -14..-11.6, 3단 (0.67씩).
  무대 뒤 굵은 주름 커튼 (불투명 짙은 남보라), 양옆 커튼 x=±13, 위 가림막 (z 15..18). 무대 위 큰 현수막 판 (0,-23.3, 12.5) 폭 16 높이 3
  (빈 크림색 판, 앞면 y=-23.0, 글씨는 소품 chalk_text 를 y=-22.9 보다 앞에).
- 시험 책상 4열 x 5행: 열 x = -9,-3,3,9 / 행 y = -8,-3,2,7,12 (윗면 2.3), 의자 책상 +y 쪽 1.4 (앉는 면 1.55, -y 를 봄, SEATS hp_hall h<열>_<행>).
  x=0 가운데 통로 비움.
- 괴물 서는 자리 (0,-10) (키 약 16), 다온 (0,-2), 은결 무릎 (0,1.5). 이 줄 x -1.6..1.6 은 비움.
- 높은 창: 양옆 벽 z 12..20, y = -8, 0, 8 (폭 5), 굵은 창틀 (유리 없음). 아래 벽 z 0..4 나무 판.
- 천장: 굵은 들보 + 큰 둥근 등 6개 (발광 불투명, hp_hall_dark 에서 꺼짐).
룩: hp_hall (시험 시작, 차분한 낮, 기본) / hp_hall_dark (위기, 어둡고 푸르스름한 긴장감) / hp_hall_bright (막대가 깨진 뒤 금빛 햇살).
"""
import math
import random

import hp_kit as H
import tw_kit as K
import sets as S


def build(rng, lk):
    rng = random.Random(2003)
    X0, X1, Y0, Y1 = -20.0, 20.0, -24.0, 16.0
    CEIL = 26.0
    mode = lk.get("hall", "day")
    dm = H.desk_mats()
    planks = [H.noise("hp_hl_pl%d" % i, a, b, scale=1.4, rough=0.45, bump=0.006) for i, (a, b) in
              enumerate((("#c48a50", "#b88048"), ("#cc945a", "#c08a50"), ("#ba824c", "#ae7844"), ("#c8905a", "#bc8650")))]
    plaster = H.noise("hp_hl_plaster", "#e8e2d6", "#ded8ca", scale=0.5, rough=0.9, bump=0.004)
    wains = H.noise("hp_hl_wains", "#8a5e3c", "#7e5636", scale=1.2, rough=0.6)
    frame = H.M("hp_hl_frame", "#f2efe8", 0.5)
    beam = H.noise("hp_hl_beam", "#7a5638", "#6e4e32", scale=1.4, rough=0.7)
    curtain_c = {"day": "#3a3a78", "dark": "#262a4a", "bright": "#4a3a8a"}[mode]
    curtain = H.M("hp_hl_curtain_" + mode, curtain_c, 0.85, spec=0.15)
    gold = H.M("hp_hl_gold", "#d8b04a", 0.35, spec=0.6)
    # ---------------- 바닥
    B = K.Batch("hp_hl_floor")
    H.plank_floor(B, X0 - 1.0, X1 + 1.0, -14.5, Y1 + 1.0, planks, rng, w=2.0, lmin=8.0, lmax=14.0)
    B.box((0.0, (Y0 + Y1) / 2, -0.75), (X1 - X0 + 2.0, Y1 - Y0 + 2.0, 1.0), planks[0])
    B.build()
    # ---------------- 무대 (높이 2) + 계단 2개
    St = K.Batch("hp_hl_stage")
    stage_top = [H.noise("hp_hl_stg%d" % i, a, b, scale=1.4, rough=0.45) for i, (a, b) in
                 enumerate((("#a8703e", "#9c6838"), ("#b07844", "#a46e3e")))]
    H.plank_floor(St, -14.0, 14.0, -24.5, -14.0, stage_top, rng, w=2.0, z_top=2.0, lmin=6.0, lmax=10.0)
    St.box((0.0, -19.35, 0.9), (27.8, 10.3, 1.8), H.M("hp_hl_stage_core", "#3a2a20", 0.9))     # 속 (널 아래)
    St.box((0.0, -14.1, 0.95), (28.2, 0.3, 1.9), H.noise("hp_hl_stage_front", "#5a3a26", "#523422", scale=1.2, rough=0.6))   # 앞판 (앞면 -13.95)
    St.box((0.0, -13.88, 1.95), (28.6, 0.5, 0.2), gold)                                       # 무대 앞 금빛 테 (윗면 2.05)
    for sd in (-1, 1):
        for k in range(3):
            top = 2.0 * (k + 1) / 3
            y_end = -11.6 - 0.8 * k                                                            # 단마다 자기 디딤 칸만 (옆면 겹침 없음)
            y_start = y_end - 0.8 if k < 2 else -13.95
            St.box((sd * 11.5, (y_start + y_end) / 2, top / 2), (3.0, y_end - y_start, top), stage_top[k % 2])
        St.box((sd * 13.2, -12.8, 1.4), (0.3, 2.4, 2.8), H.M("hp_hl_stairrail", "#5a5e66", 0.4))   # 계단 바깥 손잡이 벽
    St.build()
    # ---------------- 커튼 (굵은 주름: 사인 물결 벽, 불투명)
    def curtain_wall(name, x0, x1, y, z0, z1, amp=0.35, period=1.6, depth=0.3):
        C = K.SB(name)
        vs, fs = C.parts.setdefault(curtain, ([], []))
        n = max(8, int((x1 - x0) / period * 8))
        o = len(vs)
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n
            dy = amp * math.sin(2 * math.pi * (x - x0) / period)
            for (yy, zz) in ((y + dy, z0), (y + dy, z1), (y + dy - depth, z1), (y + dy - depth, z0)):
                vs.append((x, yy, zz))
        for i in range(n):
            p, q = o + 4 * i, o + 4 * (i + 1)
            fs += [(p + 1, q + 1, q, p), (q + 3, q + 2, p + 2, p + 3), (p + 2, q + 2, q + 1, p + 1), (q, q + 3, p + 3, p)]   # 면 방향: 바깥쪽
        fs.append((o + 3, o + 2, o + 1, o))
        fs.append((o + 4 * n, o + 4 * n + 1, o + 4 * n + 2, o + 4 * n + 3))
        return C.build()
    curtain_wall("hp_hl_curtain_back", -14.5, 14.5, -22.6, 1.9, 22.0)
    for sd in (-1, 1):
        xa, xb = (10.6, 14.6) if sd > 0 else (-14.6, -10.6)
        curtain_wall("hp_hl_curtain_side", xa, xb, -14.9, 1.9, 22.25, amp=0.4, period=1.3)
    curtain_wall("hp_hl_valance", -14.75, 14.75, -14.0, 17.0, 22.35, amp=0.25, period=1.8)
    # 현수막 판 (빈 크림색, 금 테두리)
    Bn = K.Batch("hp_hl_banner")
    Bn.box((0.0, -21.6, 12.5), (16.0, 0.3, 3.0), H.M("hp_hl_banner_m", "#f4ecd8", 0.7))        # 앞면 y=-21.45 (커튼 주름 앞 끝 -22.25 보다 앞)
    for sd in (-1, 1):
        Bn.box((sd * 8.15, -21.6, 12.5), (0.36, 0.56, 3.2), gold)
    for zz in (10.85, 14.15):
        Bn.box((0.0, -21.6, zz), (16.4, 0.44, 0.3), gold)
    # 무대 위 교탁 (0,-19)
    Bn.box((0.0, -19.0, 3.5), (2.6, 1.4, 3.0), H.noise("hp_hl_pod", "#7a4e30", "#6e462c", scale=1.3, rough=0.6))
    Bn.box((0.0, -19.0, 5.06), (2.9, 1.7, 0.12), gold)
    Bn.build()
    # ---------------- 벽: 양옆 (높은 창), 뒤 (y=16, 문), 무대 뒤 (y=-24)
    wins = (-8.0, 0.0, 8.0)
    wz0, wz1 = 12.0, 20.0
    for sd in (-1, 1):
        W = K.Batch("hp_hl_wall_%s" % ("R" if sd > 0 else "L"))
        xw = sd * (X1 + 0.5)
        W.box((xw, (Y0 + Y1) / 2, wz0 / 2), (1.0, Y1 - Y0 + 2.0, wz0), plaster)
        W.box((xw, (Y0 + Y1) / 2, (wz1 + CEIL + 1.0) / 2), (1.0, Y1 - Y0 + 2.0, CEIL + 1.0 - wz1), plaster)
        edges = [Y0 - 1.0] + [v for c in wins for v in (c - 2.5, c + 2.5)] + [Y1 + 1.0]
        for k in range(0, len(edges), 2):
            W.box((xw, (edges[k] + edges[k + 1]) / 2, (wz0 + wz1) / 2), (1.0, edges[k + 1] - edges[k], wz1 - wz0 + 0.2), plaster)
        for c in wins:
            H.window_frame(W, sd * (X1 + 0.35), c, wz0, 5.0, wz1 - wz0, frame, axis="y", t=0.4, depth=0.8)
            W.box((sd * (X1 - 0.15), c, wz0 + 0.06), (0.5, 5.6, 0.16), frame)
        W.box((sd * (X1 - 0.12), (-14.0 + Y1) / 2, 2.02), (0.24, Y1 + 14.0 - 0.4, 4.04), wains)   # 징두리 (무대 앞 부분만, 뒤 벽보다 0.04 높음)
        W.box((sd * (X1 - 0.18), (-14.0 + Y1) / 2, 4.14), (0.36, Y1 + 14.0 - 0.3, 0.2), frame)
        for yy in (-12.0, -4.0, 4.0, 12.0):
            W.box((sd * (X1 - 0.35), yy, CEIL / 2), (0.7, 1.4, CEIL), plaster)                    # 벽 기둥 (창 사이)
        obs = W.build()
        S.cutaway(obs, (sd * (X1 - 0.5), 0.0, 0.0), (-sd, 0.0, 0.0))
    W = K.Batch("hp_hl_wall_back")
    W.box((0.0, Y1 + 0.5, CEIL / 2), (X1 - X0 + 2.0, 1.0, CEIL + 1.0), plaster)
    W.box((0.0, Y1 - 0.12, 2.0), (X1 - X0 - 0.4, 0.24, 4.0), wains)
    W.box((0.0, Y1 - 0.18, 4.08), (X1 - X0 - 0.3, 0.36, 0.2), frame)
    door_m = H.noise("hp_hl_door", "#7a5234", "#6e4a2e", scale=1.3, rough=0.6)
    for x in (-10.0, 10.0):
        W.box((x, Y1 - 0.32, 3.6), (4.0, 0.2, 7.2), door_m)                                     # 큰 두 짝 문 (닫힘)
        W.box((x, Y1 - 0.42, 3.6), (0.24, 0.1, 6.6), H.M("hp_hl_doorgap", "#3a281c", 0.8))
        W.box((x, Y1 - 0.4, 7.45), (4.6, 0.6, 0.5), frame)
        for sd in (-1, 1):
            W.box((x + sd * 2.25, Y1 - 0.4, 3.7), (0.5, 0.5, 7.4), frame)
    W.box((0.0, Y1 - 0.25, 15.0), (10.0, 0.5, 5.0), H.M("hp_hl_scoreboard", "#2a3a34", 0.6))  # 뒤 벽 위 큰 점수판 (빈 판)
    W.box((0.0, Y1 - 0.3, 15.0), (10.6, 0.3, 5.6), H.M("hp_hl_sb_frame", "#4a4e56", 0.4))
    obs = W.build()
    S.cutaway(obs, (0.0, Y1 - 0.5, 0.0), (0.0, -1.0, 0.0))
    W = K.Batch("hp_hl_wall_stage")
    W.box((0.0, Y0 - 0.5, CEIL / 2), (X1 - X0 + 2.0, 1.0, CEIL + 1.0), plaster)
    for sd in (-1, 1):                                                                         # 무대 옆 벽 (프로시니엄 기둥)
        W.box((sd * 17.3, -15.0, CEIL / 2), (5.4, 1.6, CEIL), plaster)
        W.box((sd * 14.85, -14.6, 11.0), (0.6, 1.2, 22.0), gold)
    W.box((0.0, -15.0, 24.0), (29.6, 1.5, 4.0), plaster)                                       # 무대 위 벽 (아랫면 22)
    W.box((0.0, -14.35, 22.6), (30.2, 0.5, 0.5), gold)
    for sd in (-1, 1):                                                                         # 무대 옆 (바닥 높이) 스피커 상자
        W.box((sd * 17.2, -13.0, 2.0), (2.4, 1.8, 4.0), H.M("hp_hl_spk", "#2a2c32", 0.5))
    obs = W.build()
    S.cutaway(obs, (0.0, Y0 + 0.5, 0.0), (0.0, 1.0, 0.0))
    # ---------------- 천장 + 들보 + 큰 둥근 등
    C = K.Batch("hp_hl_ceil")
    C.box((0.0, (Y0 + Y1) / 2, CEIL + 0.5), (X1 - X0 + 2.0, Y1 - Y0 + 2.0, 1.0), H.M("hp_hl_ceilm", "#e6e0d4", 0.9))
    for yy in (-12.0, -4.0, 4.0, 12.0):
        C.box((0.0, yy, CEIL - 1.3), (X1 - X0, 1.2, 2.6), beam)                                # 가로 들보 (아랫면 23.4)
    for xx in (-10.0, 0.0, 10.0):
        C.box((xx, (Y0 + Y1) / 2, CEIL - 0.6), (0.9, Y1 - Y0, 1.2), beam)
    lamp_on = mode != "dark"
    lampm = H.glow("#fff4dc" if mode == "day" else "#ffe0a0", 3.0) if lamp_on else H.M("hp_hl_lamp_off", "#5a5450", 0.6)
    lamp_pts = []
    for xx in (-10.0, 10.0):
        for yy in (-8.0, 0.0, 8.0):
            K.cyl(C, (xx, yy, CEIL - 2.6), (0, 0, 1), 0.06, 2.6, H.M("hp_hl_cord", "#2a2a2a", 0.6), sides=6)
            C.cone((xx, yy, CEIL - 4.4), 1.5, 0.5, 1.8, H.M("hp_hl_shade", "#3e4248", 0.45), sides=20)
            C.cone((xx, yy, CEIL - 4.5), 1.3, 1.3, 0.14, lampm, sides=20)                        # 발광 판 (갓 아래 0.04 나옴)
            lamp_pts.append((xx, yy, CEIL - 5.4))
    obs = C.build()
    S.cutaway(obs, (0.0, 0.0, CEIL - 1.0), (0.0, 0.0, -1.0))
    # ---------------- 시험 책상 4 x 5 (+ 책상마다 큰 번호표 판)
    D = K.Batch("hp_hl_desks")
    for x in (-9.0, -3.0, 3.0, 9.0):
        for y in (-8.0, -3.0, 2.0, 7.0, 12.0):
            H.desk(D, x, y, dm)
    D.build()
    # 창 밖 (먼 나무 꼭대기·하늘만: 창이 높아서 땅은 안 보임)
    O = K.SB("hp_hl_outside")
    leaf = [H.M("hp_hl_leaf%d" % i, c, 0.9, spec=0.1) for i, c in enumerate(("#4e8e3e", "#5a9c46", "#447e36"))]
    if mode != "dark":
        for sd in (-1, 1):
            for k, y in enumerate((-14.0, -4.0, 6.0, 14.0)):
                x = sd * (40.0 + (k % 2) * 8.0)
                for j in range(3):
                    K.ball(O, (x + j * 1.5 * sd, y + j * 2.0, 13.0 + j * 1.2), 4.0, 4.0, 3.4, leaf[(j + k) % 3], 14, 8)
        O.build()
    # ---------------- 빛
    if mode == "day":
        for (x, y, z) in lamp_pts:
            H.light((x, y, z), "#fff2dc", 260.0, 1.0)
        H.area((0.0, -2.0, 21.0), "#fff4e4", 1400.0, size=24.0)
        H.area((0.0, 14.0, 9.0), "#fff4e4", 600.0, size=14.0, rot=(math.radians(90), 0.0, math.radians(180)))
    elif mode == "bright":
        gl = lk.get("gold_light", (1.0, 0.82, 0.45))
        for (x, y, z) in lamp_pts:
            H.light((x, y, z), gl, 420.0, 1.2)
        H.area((0.0, -2.0, 21.0), "#ffe6b0", 1800.0, size=24.0)
        H.area((0.0, 14.0, 9.0), "#ffe8c0", 700.0, size=14.0, rot=(math.radians(90), 0.0, math.radians(180)))
        H.light((0.0, -12.0, 10.0), gl, 900.0, 3.0)
    else:   # dark: 어둡고 푸르스름한 긴장감 — 높은 창에서 차가운 빛줄기 느낌 + 낮은 남색 채움 (붉은 빛 없음)
        cl = lk.get("cold_light", (0.55, 0.7, 1.0))
        for sd in (-1, 1):
            for c in wins:
                H.light((sd * 17.5, c, 16.0), cl, 420.0, 2.0)
        H.light((0.0, -12.0, 12.0), cl, 700.0, 3.0)
        H.area((0.0, 2.0, 20.0), "#6a88c0", 650.0, size=24.0)
        H.area((0.0, 14.0, 6.0), "#4a6090", 260.0, size=14.0, rot=(math.radians(90), 0.0, math.radians(180)))
        Rg = K.Batch("hp_hl_coldglow")                                                         # 창 밖 먹구름 남색 (창틀 너머 발광 판)
        for sd in (-1, 1):
            Rg.box((sd * 24.0, -2.0, 16.0), (0.4, 40.0, 14.0), H.glow("#3a4c6c", 1.0))
        Rg.build()
