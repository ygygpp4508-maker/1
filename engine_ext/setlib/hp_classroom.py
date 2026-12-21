"""hp_classroom: 20편 학교 교실 (engine_ext 2026-12, 전부 직접 모델링, 오리지널 디자인).

배치 (x 오른쪽 +, y 카메라 쪽 +, 바닥 z=0, 캐릭터 키 약 5)
- 바닥 [-12..12, -12..12] (폭 2 나무 널), 벽 안쪽 면 x=±12, y=±12, 천장 11.5.
- 앞 벽 y=-12: 큰 초록 칠판 중심 (0,-11.9) 폭 12 높이 4, z 3..7 (칠판 앞면 y=-11.78, 글씨 판은 y=-11.7 보다 앞에),
  굵은 나무 테두리 + 분필 받침, 위에 둥근 시계 (0,-11.8, 9.2). 교탁 (0,-9) (윗면 3.0, 폭 3.2).
- 학생 책상 4열 x 4행: 열 x = -6,-2,2,6 / 행 y = -5,-1,3,7 (윗면 2.3), 의자는 책상 +y 쪽 1.4 (앉는 판 윗면 1.38).
  다온 (2,3) 의자 (2,4.4) / 소리 (-2,3) / 은결 (-2,-5).
- 왼쪽 창 벽 x=-12: 큰 창 3개 (y -9.5..-4.5, -2.5..2.5, 4.5..9.5, z 2.8..9.6), 굵은 창틀 + 십자 창살, 유리 없음 (햇살이 바닥에 창 모양).
- 오른쪽 벽 x=12: 앞쪽 미닫이 문 (y -8.5, 폭 3.4), 뒤쪽 문 (y 8.5). 뒤 벽 y=12: 게시판 (큰 종이들) + 낮은 사물함.
- 천장: 굵은 조명 판 6개 (발광 불투명). 벽·천장은 카메라가 바깥으로 가면 숨김 (cutaway).
룩: hp_class (오전 햇살, 기본) / hp_class_noon (쪽지 시험 낮) / hp_class_eve (회상, 해 질 녘 텅 빈 교실).
"""
import math
import random

import hp_kit as H
import tw_kit as K
import sets as S


def build(rng, lk):
    rng = random.Random(2001)
    W = 12.0
    CEIL = 11.5
    dm = H.desk_mats()
    planks = [H.noise("hp_cl_pl%d" % i, a, b, scale=1.4, rough=0.6, bump=0.008) for i, (a, b) in
              enumerate((("#b07a4a", "#a47044"), ("#bc8654", "#ae7a4a"), ("#a8744a", "#9c6a40"), ("#b88050", "#ac7648")))]
    plaster = H.noise("hp_cl_plaster", "#efe6d4", "#e6dcc8", scale=0.6, rough=0.9, bump=0.004)
    wains = H.noise("hp_cl_wains", "#8a5e3c", "#7e5636", scale=1.2, rough=0.7)
    trim = H.M("hp_cl_trim", "#f6f2ea", 0.6)
    frame = H.M("hp_cl_frame", "#f2efe8", 0.5)
    board = H.noise("hp_cl_board", "#2e5c48", "#2a5442", scale=0.7, rough=0.92, bump=0.002)
    boardwood = H.noise("hp_cl_bwood", "#8a5a36", "#7e5232", scale=1.4, rough=0.6)
    # ---------------- 바닥
    S.plane("hp_cl_under", -40.0, -40.0, 40.0, 40.0, -9.0, H.M("hp_cl_ground", "#6a9a52", 0.95))  # 창 밖 아래 (2층 교실)
    B = K.Batch("hp_cl_floor")
    H.plank_floor(B, -W - 0.5, W + 0.5, -W - 0.5, W + 0.5, planks, rng, w=2.0, lmin=6.0, lmax=12.0)
    B.box((0.0, 0.0, -0.75), (W * 2 + 1.0, W * 2 + 1.0, 1.0), planks[0])           # 널 아래 받침 (널 바닥면 -0.4 보다 아래 위로 파묻힘)
    B.build()
    # ---------------- 앞 벽 y=-12 (칠판)
    F = K.Batch("hp_cl_wall_front")
    F.box((0.0, -W - 0.4, CEIL / 2), (W * 2 + 1.6, 0.8, CEIL + 1.0), plaster)        # 벽 면 y=-12
    F.box((0.0, -W + 0.06, 1.1), (W * 2 - 0.2, 0.2, 2.2), wains)                       # 징두리 판 (앞면 -11.84)
    F.box((0.0, -W + 0.1, 2.26), (W * 2 - 0.1, 0.3, 0.16), trim)                       # 징두리 위 몰딩 (앞면 -11.75)
    F.box((0.0, -11.9, 5.0), (12.0, 0.24, 4.0), board)                                  # 칠판 (앞면 -11.78)
    for sd in (-1, 1):
        F.box((sd * 6.2, -11.86, 5.0), (0.5, 0.46, 4.7), boardwood)                     # 좌우 테두리 (앞면 -11.65, 위아래 테두리보다 0.03 앞)
    F.box((0.0, -11.86, 7.2), (12.7, 0.36, 0.44), boardwood)                          # 위 테두리
    F.box((0.0, -11.86, 2.8), (12.7, 0.36, 0.44), boardwood)                          # 아래 테두리
    F.box((0.0, -11.62, 3.04), (12.4, 0.44, 0.18), boardwood)                          # 분필 받침 (윗면 3.13)
    for (x, c) in ((-3.0, "#f8f4ec"), (-2.4, "#f4d860"), (2.8, "#f8f4ec")):
        K.cyl(F, (x - 0.22, -11.55, 3.15), (1, 0, 0), 0.07, 0.44, H.M("hp_chalk_" + c.strip("#"), c, 0.9), sides=8)   # 분필 (굵게)
    F.box((4.6, -11.5, 3.2), (0.9, 0.36, 0.26), H.M("hp_eraser", "#3a4a6a", 0.8))        # 칠판 지우개
    # 시계 (굵은 테, 굵은 바늘)
    K.cyl(F, (0.0, -12.0, 9.2), (0, 1, 0), 0.75, 0.3, H.M("hp_clock_rim", "#3a3e48", 0.4), sides=28)
    K.cyl(F, (0.0, -11.75, 9.2), (0, 1, 0), 0.62, 0.1, H.M("hp_clock_face", "#fbf8f0", 0.5), sides=28)
    hand = H.M("hp_clock_hand", "#1e2028", 0.5)
    F.box((0.18, -11.6, 9.32), (0.4, 0.06, 0.08), hand, yaw=0.0)
    F.box((0.0, -11.5, 9.42), (0.08, 0.06, 0.48), hand)
    K.ball(F, (0.0, -11.5, 9.2), 0.08, 0.08, 0.08, hand, 10, 6)
    # 앞 벽 오른쪽 위 스피커 상자
    F.box((9.0, -11.6, 9.4), (1.4, 0.8, 1.0), H.M("hp_speaker", "#d8d2c4", 0.6))
    F.box((9.0, -11.18, 9.4), (1.0, 0.06, 0.6), H.M("hp_speaker_f", "#5a5650", 0.8))
    obs = F.build()
    S.cutaway(obs, (0.0, -W + 0.3, 0.0), (0.0, 1.0, 0.0))
    # 교탁 (0,-9): 나무 상자 + 윗판
    T = K.Batch("hp_cl_lectern")
    T.box((0.0, -9.0, 1.45), (3.0, 1.5, 2.9), boardwood)
    T.box((0.0, -9.0, 2.94), (3.3, 1.8, 0.14), H.noise("hp_lect_top", "#a06a40", "#94603a", scale=1.4, rough=0.5))   # 윗면 3.01
    T.box((0.0, -8.2, 1.45), (2.4, 0.16, 2.2), H.noise("hp_lect_panel", "#a87448", "#9c6a42", scale=1.4, rough=0.6))  # 앞판 (+y 학생 쪽, 앞면 -8.12)
    T.box((0.0, -8.08, 2.0), (1.2, 0.1, 0.8), H.M("hp_lect_badge", "#e0c060", 0.4))     # 둥근 모서리 아닌 큰 명판 (글씨 없음)
    T.build()
    # ---------------- 왼쪽 창 벽 x=-12
    L = K.Batch("hp_cl_wall_left")
    wins = ((-9.5, -4.5), (-2.5, 2.5), (4.5, 9.5))
    z0, z1 = 2.8, 9.6
    L.box((-W - 0.4, 0.0, z0 / 2), (0.8, W * 2 + 1.4, z0), plaster)                  # 창 아래 벽
    L.box((-W - 0.4, 0.0, (z1 + CEIL + 0.4) / 2), (0.8, W * 2 + 1.4, CEIL + 0.4 - z1), plaster)   # 창 위 벽
    edges = [-W - 0.7] + [v for w in wins for v in w] + [W + 0.7]
    for k in range(0, len(edges), 2):
        ya, yb = edges[k], edges[k + 1]
        L.box((-W - 0.4, (ya + yb) / 2, (z0 + z1) / 2), (0.8, yb - ya, z1 - z0), plaster)   # 창 사이 벽 기둥
    L.box((-W + 0.06, 0.0, 1.12), (0.2, W * 2 - 0.2, 2.24), wains)                   # 옆벽 징두리는 앞벽보다 0.04 높음 (모서리 면 겹침 없음)
    L.box((-W + 0.1, 0.0, 2.32), (0.3, W * 2 - 0.1, 0.2), trim)
    for (ya, yb) in wins:
        H.window_frame(L, -W - 0.3, (ya + yb) / 2, z0, yb - ya, z1 - z0, frame, axis="y", t=0.34, depth=0.66)
        L.box((-W + 0.12, (ya + yb) / 2, z0 + 0.17), (0.5, yb - ya + 0.5, 0.14), trim)     # 창턱 (방 안쪽으로 나옴)
    obs = L.build()
    S.cutaway(obs, (-W + 0.3, 0.0, 0.0), (1.0, 0.0, 0.0))
    # 창 밖: 나무 꼭대기들과 건너편 건물 (멀리, 큰 덩어리)
    O = K.SB("hp_cl_outside")
    leaf = [H.M("hp_cl_leaf%d" % i, c, 0.9, spec=0.1) for i, c in enumerate(("#4e8e3e", "#5a9c46", "#447e36"))]
    for k, y in enumerate((-14.0, -6.0, 2.0, 10.0, 18.0)):
        x = -24.0 - (k % 2) * 6.0
        K.cyl(O, (x, y, -9.0), (0, 0, 1), 0.6, 12.0, H.M("hp_cl_bark", "#5a4232", 0.9), sides=8)
        for j in range(4):
            a = j * 1.7 + k
            K.ball(O, (x + math.cos(a) * 1.6, y + math.sin(a) * 1.8, 4.0 + j * 0.9), 3.0, 3.0, 2.6, leaf[(j + k) % 3], 14, 8)
    O.build()
    Bd = K.Batch("hp_cl_far_bld")
    Bd.box((-60.0, 0.0, 6.0), (10.0, 70.0, 30.0), H.M("hp_cl_far", "#e4d8c4", 0.8))
    for yy in range(-30, 31, 6):
        for zz in (2.0, 8.0, 14.0):
            Bd.box((-54.9, float(yy), zz), (0.3, 3.2, 2.6), H.M("hp_cl_farwin", "#7aa0c4", 0.4))
    Bd.build()
    # ---------------- 오른쪽 벽 x=12 (문 2개)
    R = K.Batch("hp_cl_wall_right")
    doors = ((-8.5, 3.4), (8.5, 3.4))
    edges = [-W - 0.7] + [v for (c, w) in doors for v in (c - w / 2, c + w / 2)] + [W + 0.7]
    for k in range(0, len(edges), 2):
        ya, yb = edges[k], edges[k + 1]
        R.box((W + 0.4, (ya + yb) / 2, (CEIL + 0.4) / 2), (0.8, yb - ya, CEIL + 0.4), plaster)
    door_m = H.noise("hp_cl_door", "#b48a5c", "#a87e52", scale=1.4, rough=0.6)
    for (c, w) in doors:
        R.box((W + 0.4, c, (7.2 + CEIL + 0.4) / 2), (0.8, w, CEIL + 0.4 - 7.2), plaster)          # 문 위 벽
        R.box((W + 0.1, c, 3.6), (0.24, w - 0.1, 7.2), door_m)                                     # 문짝 (닫힘, 앞면 11.98)
        R.box((W - 0.06, c, 5.4), (0.14, w - 1.4, 1.6), H.M("hp_cl_doorwin", "#a8c4d8", 0.3))     # 문 작은 창 (불투명 하늘빛 판)
        for sd in (-1, 1):
            R.box((W - 0.02, c + sd * (w / 2 + 0.1), 3.7), (0.3, 0.3, 7.4), frame)                 # 문틀 기둥
        R.box((W - 0.02, c, 7.35), (0.42, w + 0.5, 0.3), frame)
        R.box((W - 0.12, c - w / 2 + 0.5, 3.4), (0.16, 0.16, 0.7), H.M("hp_cl_knob", "#c8c0a8", 0.3))
    for (ya, yb) in ((-W, -10.4), (-6.6, 6.6), (10.4, W)):
        R.box((W - 0.06, (ya + yb) / 2, 1.12), (0.2, yb - ya - 0.2, 2.24), wains)
    R.box((W - 0.1, 0.0, 2.32), (0.3, 12.9, 0.2), trim)
    # 오른쪽 벽 시간표 판 (큰 색 칸만, 글씨 없음)
    R.box((W - 0.08, 0.0, 5.6), (0.16, 6.0, 3.6), H.M("hp_cl_cork", "#c49a64", 0.9))
    for k, c in enumerate(("#f2c84a", "#8ec8e8", "#f29a8a", "#a8d88a", "#f4f0e4", "#c8a8e0")):
        R.box((W - 0.22, -2.0 + (k % 3) * 2.0, 6.5 - (k // 3) * 1.8), (0.06, 1.6, 1.4), H.M("hp_paper_" + c.strip("#"), c, 0.85))
    obs = R.build()
    S.cutaway(obs, (W - 0.3, 0.0, 0.0), (-1.0, 0.0, 0.0))
    # ---------------- 뒤 벽 y=12 (게시판 + 사물함)
    Bk = K.Batch("hp_cl_wall_back")
    Bk.box((0.0, W + 0.4, CEIL / 2), (W * 2 + 1.6, 0.8, CEIL + 1.0), plaster)
    Bk.box((0.0, W - 0.5, 4.75), (14.0, 0.2, 4.5), H.M("hp_cl_cork2", "#c8955c", 0.9))      # 게시판 (앞면 11.4)
    for sd in (-1, 1):
        Bk.box((sd * 7.15, W - 0.5, 4.75), (0.4, 0.46, 4.7), boardwood)
    for zz in (2.65, 7.0):
        Bk.box((0.0, W - 0.5, zz), (14.5, 0.36, 0.34), boardwood)
    papers = ("#f6f2e6", "#f2c84a", "#8ec8e8", "#f6f2e6", "#f29a8a", "#a8d88a", "#f6f2e6", "#f4b870")
    for k in range(8):
        x = -5.4 + (k % 4) * 3.6 + rng.uniform(-0.2, 0.2)
        z = 5.8 - (k // 4) * 2.1 + rng.uniform(-0.15, 0.15)
        Bk.box((x, W - 0.64, z), (2.4, 0.06, 1.6), H.M("hp_paper_" + papers[k].strip("#"), papers[k], 0.85), yaw=0.0)
        Bk.box((x, W - 0.71, z + 0.6), (0.3, 0.08, 0.3), H.M("hp_pin_" + str(k % 3), ("#d84a3a", "#3a7ad8", "#e8c040")[k % 3], 0.4))
    # 낮은 사물함 (뒤 벽 밑, 큰 칸 문)
    Bk.box((0.0, W - 0.9, 1.1), (20.0, 1.8, 2.2), H.M("hp_cl_locker", "#9aaab8", 0.5))
    for k in range(10):
        Bk.box((-9.0 + k * 2.0, W - 1.84, 1.1), (1.8, 0.1, 1.9), H.M("hp_cl_lockd%d" % (k % 2), ("#a8b8c8", "#b4c4d2")[k % 2], 0.45))
        Bk.box((-9.0 + k * 2.0 + 0.6, W - 1.94, 1.3), (0.14, 0.1, 0.5), H.M("hp_cl_knob", "#c8c0a8", 0.3))
    Bk.box((0.0, W - 0.9, 2.26), (20.2, 1.9, 0.12), H.noise("hp_lect_top", "#a06a40", "#94603a", scale=1.4, rough=0.5))
    for (x, c) in ((-7.0, "#4a8a5a"), (7.5, "#4a8a5a")):                                   # 사물함 위 화분
        K.lathe(Bk, x, W - 0.9, 2.32, 3.1, lambda u: 0.42 + 0.1 * u, H.M("hp_pot", "#c87a4a", 0.7), 14, 4)
        for j in range(4):
            K.ball(Bk, (x + math.cos(j * 1.6) * 0.3, W - 0.9 + math.sin(j * 1.6) * 0.25, 3.5 + j * 0.15), 0.42, 0.42, 0.5,
                   H.M("hp_cl_plant", c, 0.85, spec=0.1), 12, 7)
    obs = Bk.build()
    S.cutaway(obs, (0.0, W - 0.3, 0.0), (0.0, -1.0, 0.0))
    # ---------------- 천장 + 조명 판
    C = K.Batch("hp_cl_ceil")
    C.box((0.0, 0.0, CEIL + 0.4), (W * 2 + 1.6, W * 2 + 1.6, 0.8), H.M("hp_cl_ceilm", "#f2eee6", 0.9))
    on = lk["name"] == "hp_class_noon"
    panel = H.glow("#fff8ea", 3.0 if on else (0.7 if lk.get("lamps_dim") else 1.6)) if not lk.get("lamps_off") else H.M("hp_cl_lamp_off", "#e8e6e0", 0.5)
    for x in (-5.0, 5.0):
        for y in (-6.5, 0.0, 6.5):
            C.box((x, y, CEIL - 0.2), (2.0, 4.4, 0.4), H.M("hp_cl_lamp_box", "#d8d4cc", 0.5))   # 조명 틀 (천장 속에서 시작)
            C.box((x, y, CEIL - 0.42), (1.6, 4.0, 0.1), panel)                                 # 발광 판 (틀 아래 0.02 나옴)
    for x in (-8.0, 0.0, 8.0):
        C.box((x, 0.0, CEIL - 0.3), (0.6, W * 2, 0.6), H.M("hp_cl_beam", "#e6e0d4", 0.8))     # 천장 보 (조명과 안 겹치는 x)
    obs = C.build()
    S.cutaway(obs, (0.0, 0.0, CEIL - 0.6), (0.0, 0.0, -1.0))
    # ---------------- 책상 4 x 4
    D = K.Batch("hp_cl_desks")
    for x in (-6.0, -2.0, 2.0, 6.0):
        for y in (-5.0, -1.0, 3.0, 7.0):
            H.desk(D, x, y, dm)
    D.build()
    # 책상 위 소품 몇 개 (큰 책·필통, 다온·소리·은결 자리는 비움 — 소품 창의 시험지가 놓일 자리)
    P = K.Batch("hp_cl_desk_dress")
    bookc = ("#d8544a", "#4a7ad8", "#e8b440", "#5aa86a")
    k = 0
    for x in (-6.0, -2.0, 2.0, 6.0):
        for y in (-5.0, -1.0, 3.0, 7.0):
            if (x, y) in ((2.0, 3.0), (-2.0, 3.0), (-2.0, -5.0)) or rng.random() < 0.4:
                continue
            P.box((x + rng.uniform(-0.6, 0.6), y + rng.uniform(-0.2, 0.2), 2.7), (1.1, 0.8, 0.2),
                  H.M("hp_book%d" % (k % 4), bookc[k % 4], 0.7), yaw=rng.uniform(-15, 15))
            k += 1
    # 가방 (의자 옆 바닥, 큰 둥근 덩어리)
    P.build()
    G = K.SB("hp_cl_bags")
    for (x, y, c) in ((-6.9, 4.6, "#3a5a8a"), (5.1, -3.4, "#8a3a4a"), (-1.1, 8.6, "#4a6a4a"), (6.9, 4.6, "#5a4a7a")):
        K.ball(G, (x, y, 0.55), 0.45, 0.32, 0.6, H.M("hp_bag_" + c.strip("#"), c, 0.75), 14, 8)
    G.build()
    # ---------------- 빛 (햇살은 룩의 해, 방 안 채움 빛은 그림자 없음)
    fc, fe = lk.get("fill", "#fff2dc"), lk.get("fill_e", 1.0)
    for x in (-5.0, 5.0):
        for y in (-6.5, 6.5):
            H.area((x, y, CEIL - 0.8), fc, 300.0 * fe, size=5.0)
    H.area((0.0, 9.0, 6.0), "#fff4e4", 260.0 * fe, size=8.0, rot=(math.radians(90), 0.0, math.radians(180)))   # 칠판 쪽을 보는 정면 채움
