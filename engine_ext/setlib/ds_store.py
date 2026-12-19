"""ds_store: 12편 백화점 "메리델" 1층 (오리지널 세트, 실제 브랜드 없음). 카메라는 대개 +y 쪽에서 -y 를 본다.

배치 (엔진 좌표, 1 = 1 stud, 사람 키 약 5, 바닥 z 0):
- 배우 무대: x -12..12, y -10..10 비운 광택 대리석 바닥 (가운데 금색 원형 무늬, 둘레 진한 띠)
- 정문: y -14 벽 가운데 회전문 (0, -14) 지름 4 + 양옆 유리 여닫이문 (x ±2..±4). 나머지 정면은 통유리
  (아래 z 0.6..10, 위 고창 13..28). 밖은 인도 y -14..-22, 차도 -22..-36, 건너편 건물 y -44
- 왼쪽 신발 매장 WALKRIN: 벽 선반 x -16 (y -6..4), 낮은 진열대 x -13.5
- 오른쪽 화장품 ORIVELLE / CASSELINE: x 12..18 (y -8..8), 뒤쪽 명품 AMBRELA / LUSSEN: x ±7..±12, y 12..16
- 계산대: 가운데 (8, 6), 길이 4 (x 6..10), 윗면 z 2.9. 화면 소품(pos_ban) 자리 (8, 6, 2.9) 비워 둠
- 에스컬레이터 2대: x -3 / +3, y 14 (z 0) -> y 28 (z 9, 2층)
- 천장 LED 화면 자리: 가운데 (0, 13, 9), 16 x 5.4 비워 둠 (위 z 12.2 에 거는 트러스만). 화면이 -y 를 봄
- 샹들리에: (0, -2) z 15..20 (머리 위로 안 지나감). 2층 z 9, 3층 z 18, 지붕 천창 z 30
- 기둥: x ±15, y -12 / 12 / 24 (무대 밖)
벽(좌우 x ±22, 뒤 y 34)과 지붕은 cutaway, 정면 유리벽은 cutaway 아님(거리 쪽에서 봐도 보임).
룩: ds_day (기본), ds_dark (정전, LED 화면 빛만), ds_night (퇴근 후 일부 조명). (engine_ext 2026-12)
"""
import math

import ds_kit as D
import sets as S
from sets import Batch, mat, emit_mat, plane, cutaway, occluder

X0, X1, YF, YB = -22.0, 22.0, -14.0, 34.0         # 실내: 좌우 벽, 정문 벽, 뒤 벽
H2, H3, HR = 9.0, 18.0, 30.0                       # 2층, 3층, 지붕
MZ = 15.0                                          # 옆 메자닌 안쪽 가장자리 |x|
MB = 28.0                                          # 뒤 메자닌 앞 가장자리 y
COUNTER = (8.0, 6.0, 2.9)


def build(rng, lk):
    md = D.mode(lk)
    day, night, dark = md == "day", md == "night", md == "dark"
    L = float(lk.get("lights", 1.0))
    gold, chrome = D.gold(), D.chrome()
    floor = D.marble()
    dkm = D.marble_dark()
    plaster = mat("ds_plaster", "#efe6da", 0.8)
    wood = mat("ds_wood", "#8a5c3c", 0.45)
    white = mat("ds_white", "#f6f4f0", 0.25, spec=0.6)
    black = mat("ds_black", "#1c1c20", 0.35)
    glass = D.glass()
    down = D.lamp("ds_down", "#fff4e0", 6.0, lk, dim=3.0)              # 천장 다운라이트
    shelf_glow = D.lamp("ds_shelf", "#fff0d8", 2.2, lk, dim=1.6)        # 진열장 불 (퇴근 후에도 켜 둠)
    strip = D.lamp("ds_strip", "#ffe2b0", 3.0, lk)                      # 간접 조명 띠

    # ---------------------------------------------------------------- floor
    plane("ds_floor", X0, YF, X1, YB, 0.0, floor)
    F = Batch("ds_inlay")
    for g in range(int(X0) + 4, int(X1), 4):                                       # 줄눈 (4칸 타일)
        F.box((g, (YF + YB) / 2, 0.006), (0.05, YB - YF, 0.012), mat("ds_grout", "#cfc6ba", 0.3))
    for g in range(int(YF) + 4, int(YB), 4):
        F.box((0, g, 0.008), (X1 - X0, 0.05, 0.016), mat("ds_grout", "#cfc6ba", 0.3))   # 세로 줄눈보다 4mm 높게 (교차점 겹침 방지)
    for (cx, cy, sx, sy) in ((0, -10.6, 25.6, 0.7), (0, 10.6, 25.6, 0.7), (-12.6, 0, 0.7, 21.9), (12.6, 0, 0.7, 21.9)):
        F.box((cx, cy, 0.015), (sx, sy, 0.03), dkm)                                # 무대 둘레 진한 띠
    F.cone((0, 0, 0.0), 4.6, 4.6, 0.03, dkm, sides=64)                             # 가운데 원형 무늬
    F.cone((0, 0, 0.0), 4.25, 4.25, 0.05, gold, sides=64)
    F.cone((0, 0, 0.0), 4.0, 4.0, 0.07, D.marble("ds_marble_in", "#f6f1ea", "#e4ddd2", rough=0.1), sides=64)
    for k in range(8):                                                              # 8방 별 무늬
        a = math.radians(22.5 + 45 * k)
        F.box((1.9 * math.cos(a), 1.9 * math.sin(a), 0.08 + 0.006 * (k % 2)), (3.4, 0.22, 0.02), gold, math.degrees(a))  # 이웃 빛살 높이 엇갈림
    F.build(shadows=False)

    # ---------------------------------------------------------------- walls (cutaway) + roof
    def wall_group(name, center, size, p, n, extra=None):
        B = Batch(name)
        cx, cy = center
        B.box((cx, cy, 1.0), (size[0], size[1], 2.0), dkm)
        B.box((cx, cy, 2.0 + (HR - 2.0) / 2), (size[0], size[1], HR - 2.0), plaster)
        if extra:
            extra(B)
        cutaway(B.build(), p, n)

    win_up = D.lamp("ds_upwin", "#f0d8b4", 0.9, lk, dim=0.7)                          # 위층 매장 진열창 (은은하게)
    frame = mat("ds_upframe", "#3a3430", 0.5)

    def side_panels(sx):
        def f(B):
            x = sx * (X1 - 0.3)
            for zz in (H2 + 6.2, H3 + 6.2):                                          # 위층 매장 진열창: 난간 뒤로 겹쳐 보이지 않게 높이 올림
                for y in range(-8, 32, 8):
                    B.box((x, y, zz), (0.14, 6.4, 3.0), frame)
                    B.box((x - sx * 0.06, y, zz), (0.1, 6.0, 2.6), win_up if not dark else black)
        return f

    def back_panels(B):
        for zz in (H2 + 6.2, H3 + 6.2):
            for x in range(-16, 17, 8):
                B.box((x, YB - 0.3, zz), (6.4, 0.14, 3.0), frame)
                B.box((x, YB - 0.36, zz), (6.0, 0.1, 2.6), win_up if not dark else black)
        B.box((0, YB - 0.3, 4.5), (14.0, 0.12, 6.0), wood)                       # 2층 아래 안쪽 벽 (에스컬레이터 뒤)

    wall_group("ds_left", (X0 - 0.3, (YF + YB) / 2), (0.6, YB - YF), (X0, 0, 0), (1, 0, 0), side_panels(-1))
    wall_group("ds_right", (X1 + 0.3, (YF + YB) / 2), (0.6, YB - YF), (X1, 0, 0), (-1, 0, 0), side_panels(1))
    wall_group("ds_back", (0, YB + 0.3), (X1 - X0, 0.6), (0, YB, 0), (0, -1, 0), back_panels)
    R = Batch("ds_roof")
    R.box((0, (YF + YB) / 2, HR + 0.4), (X1 - X0 + 2, YB - YF + 2, 0.8), plaster)
    R.box((0, 2.0, HR - 0.05), (16.0, 24.0, 0.1), emit_mat("ds_sky", "#eaf4ff", 2.2) if day else
          emit_mat("ds_sky_n", "#1a2040", 0.6))                                    # 천창
    for x in range(-8, 9, 4):
        R.box((x, 2.0, HR - 0.2), (0.25, 23.9, 0.3), gold)
    for y in range(-10, 15, 4):
        R.box((0, y, HR - 0.22), (15.9, 0.25, 0.3), gold)                          # 교차부 겹침 방지로 살짝 낮춤
    cutaway(R.build(shadows=False), (0, 0, HR), (0, 0, -1))

    # ---------------------------------------------------------------- mezzanines (2F, 3F) + columns
    M = Batch("ds_mezz")
    G = Batch("ds_glass_rails")       # 유리는 그림자 없이
    for z in (H2, H3):
        for sx in (-1, 1):
            xc = sx * (MZ + X1) / 2
            M.box((xc, (YF + YB) / 2, z - 0.4), (X1 - MZ, YB - YF, 0.8), plaster)       # 옆 바닥판
            M.box((sx * MZ, (YF + 0.03 + MB) / 2, z - 0.4), (0.3, MB - YF - 0.03, 0.85), gold)        # 금색 테
            G.box((sx * (MZ + 0.15), (YF + MB) / 2, z + 0.55), (0.06, MB - YF - 0.1, 1.08), glass)   # 유리 난간
            M.box((sx * (MZ + 0.15), (YF + 0.03 + MB) / 2, z + 1.15), (0.18, MB - YF - 0.03, 0.12), gold)
        M.box((0, (MB + YB) / 2, z - 0.4), (2 * MZ, YB - MB, 0.8), plaster)              # 뒤 바닥판
        M.box((0, MB, z - 0.4), (2 * MZ + 0.3, 0.3, 0.85), gold)
        for (a, b) in ((-MZ, -4.0), (4.0, MZ)) if z == H2 else ((-MZ, MZ),):            # 2층은 에스컬레이터 자리 틔움
            G.box(((a + b) / 2, MB - 0.15, z + 0.55), (b - a - 0.04, 0.06, 1.08), glass)
            M.box(((a + b) / 2, MB - 0.15, z + 1.15), (b - a, 0.18, 0.12), gold)
        for sx in (-1, 1):                                                               # 메자닌 밑 다운라이트
            for y in range(-10, 33, 4):
                M.cone((sx * (MZ + 3.5), y, z - 0.82), 0.35, 0.35, 0.02, down, sides=16)
    M.build()
    G.build(shadows=False)
    C = Batch("ds_cols")
    for sx in (-1, 1):
        for y in (-12.0, 12.0, 24.0):
            D.column(C, sx * MZ, y, HR, r=0.85)
    C.build()

    # ---------------------------------------------------------------- front: glass storefront + doors (not cutaway)
    Fw = Batch("ds_front")
    Fg = Batch("ds_front_glass")
    for (a, b) in ((X0 - 18, -4.0), (4.0, X1 + 18)):
        Fw.box(((a + b) / 2, YF, 0.3), (b - a, 0.8, 0.6), dkm)                         # 받침
        Fg.box(((a + b) / 2, YF, 5.3), (b - a - 0.04, 0.06, 9.36), glass)
        x = a
        while x <= b + 0.01:                                                           # 창살
            Fw.box((x, YF, 5.3), (0.18, 0.3, 9.4), chrome)
            x += 3.0
    Fw.box((0, YF, 11.5), (X1 - X0 + 36, 0.8, 3.0), dkm)                                # 간판 띠
    Fw.box((0, YF - 0.42, 10.1), (X1 - X0 + 35.9, 0.1, 0.12), gold)
    Fw.box((0, YF - 0.42, 12.9), (X1 - X0 + 35.9, 0.1, 0.12), gold)
    Fw.box((0, YF + 0.42, 10.1), (X1 - X0, 0.1, 0.12), gold)
    Fg.box((0, YF, 20.5), (X1 - X0 - 0.06, 0.06, 14.96), glass)                                 # 위 고창
    x = X0
    while x <= X1 + 0.01:
        Fw.box((x, YF, 20.5), (0.25, 0.4, 15.0), chrome)
        x += 4.0
    Fw.box((0, YF, 21.0), (X1 - X0, 0.4, 0.25), chrome)
    Fw.box((0, YF, 29.06), (X1 - X0 + 36, 0.8, 2.12), dkm)
    for sx in (-1, 1):                                                                  # 이웃 건물 벽 (거리 쪽)
        Fw.box((sx * (X1 + 18.62), YF + 6.02, 15.0), (36.0, 12.0, 30.0), mat("ds_nb%d" % sx, "#cfc4b6" if sx < 0 else "#b8bcc4", 0.8))
    # 여닫이 유리문 (x ±2..±4) + 문틀
    for sx in (-1, 1):
        Fw.box((sx * 3.0, YF, 6.6), (2.2, 0.64, 0.3), chrome)
        Fw.box((sx * 4.0, YF, 3.3), (0.22, 0.6, 6.6), chrome)
        Fg.box((sx * 3.0, YF, 3.25), (1.9, 0.08, 6.3), glass)
        Fw.box((sx * 2.25, YF - 0.12, 3.2), (0.07, 0.12, 1.8), gold)                   # 손잡이
        Fw.box((sx * 2.25, YF + 0.12, 3.2), (0.07, 0.12, 1.8), gold)
    Fw.box((0, YF, 8.35), (8.0, 0.6, 3.5), dkm)                                         # 문 위 벽
    # 회전문: 원통 유리 + 위아래 원판 + 날개 4장
    Fw.cone((0, YF, 0.0), 2.1, 2.1, 0.08, chrome, sides=40)
    Fw.cone((0, YF, 6.56), 2.25, 2.25, 0.5, chrome, sides=40)
    Fw.cone((0, YF, 0.08), 0.16, 0.16, 6.5, chrome, sides=12)
    for k in range(4):
        a = math.radians(45 + 90 * k + 12)
        Fg.box((1.0 * math.cos(a), YF + 1.0 * math.sin(a), 3.3), (1.96, 0.06, 6.34), glass, math.degrees(a))
        Fw.box((2.0 * math.cos(a), YF + 2.0 * math.sin(a), 3.3), (0.08, 0.08, 6.4), chrome, math.degrees(a))
    for k in range(28):                                                                 # 원통 유리 (문 열린 쪽 ±x 는 비움)
        a = 2 * math.pi * (k + 0.5) / 28
        if abs(math.cos(a)) > 0.72:
            continue
        Fg.box((2.08 * math.cos(a), YF + 2.08 * math.sin(a), 3.3), (0.48, 0.05, 6.34), glass, math.degrees(a) + 90)
    # 바깥 캐노피 + 간판 (거리에서 읽힘)
    Fw.box((0, YF - 2.4, 7.3), (12.0, 4.4, 0.4), dkm)
    Fw.box((0, YF - 4.6, 7.3), (12.2, 0.12, 0.5), gold)
    for sx in (-1, 1):
        Fw.box((sx * 5.6, YF - 4.3, 7.0), (0.06, 0.06, 0.4), chrome)
    Fw.build()
    Fg.build(shadows=False)
    D.text("MERIDEL", (0, YF - 0.5, 11.5), 2.2, "#e8c98a", emit=2.5 if not dark else 0.0, yaw=0.0)
    D.text("백화점", (13.0, YF - 0.5, 11.5), 1.1, "#e8c98a", emit=1.5 if not dark else 0.0, yaw=0.0)
    D.text("MERIDEL", (0, YF + 0.5, 11.5), 1.4, "#b89a5c", yaw=180.0)               # 안쪽에서도 금색 글자

    # ---------------------------------------------------------------- street outside (y < -14)
    plane("ds_walk", -200, -22, 200, YF, 0.0, S._noise_mat("ds_walk", "#b9b2aa", "#c6bfb6", scale=6.0, rough=0.85))
    plane("ds_road", -200, -36, 200, -22, -0.25, S._noise_mat("ds_road", "#3a3b40", "#43444a", scale=18.0, rough=0.9))
    plane("ds_walk2", -200, -44, 200, -36, 0.0, S._noise_mat("ds_walk2", "#b0aaa2", "#bcb5ac", scale=6.0, rough=0.85))
    plane("ds_far", -600, -600, 600, -44, 0.0, mat("ds_far_g", "#8a8680", 0.9))
    plane("ds_side", -600, YF, 600, 600, -0.02, mat("ds_side_g", "#8a8680", 0.9))
    O = Batch("ds_street")
    O.box((0, -22.0, -0.1), (400, 0.4, 0.3), mat("ds_curb", "#d6d2cc", 0.8))
    O.box((0, -36.0, -0.1), (400, 0.4, 0.3), mat("ds_curb", "#d6d2cc", 0.8))
    paint = mat("ds_paint", "#f2f0ea", 0.7)
    for x in range(-120, 121, 8):
        O.box((x, -29.0, -0.24), (4.0, 0.3, 0.02), paint)
    for x in range(-6, 7, 2):                                                           # 횡단보도
        O.box((x + 30, -29.0, -0.24), (1.0, 13.0, 0.02), paint)
    lamps = []
    for x in (-30, -12, 12, 30):                                                        # 가로등
        O.cone((x, -21.0, 0), 0.22, 0.16, 9.0, black, sides=10)
        O.box((x, -22.0, 9.0), (0.3, 2.4, 0.25), black)
        O.box((x, -23.0, 8.75), (0.8, 0.9, 0.3), D.lamp("ds_slamp", "#fff4dc", 1.5, lk, dim=6.0) if not dark else black)
        lamps.append((x, -23.0, 8.2))
    leaf = mat("ds_leaf", "#4e7a44", 0.85)
    for x in (-21, -3 - 18, 21, 40, -40):                                               # 화단 나무
        O.box((x, -19.0, 0.5), (2.6, 2.6, 1.0), dkm)
        O.cone((x, -19.0, 1.0), 0.25, 0.2, 3.0, wood, sides=8)
        O.cone((x, -19.0, 3.4), 1.9, 1.2, 1.8, leaf, sides=10)
        O.cone((x, -19.0, 5.2), 1.3, 0.2, 1.8, leaf, sides=10)
    for (x, col) in ((-18, "#d0453a"), (22, "#e8e6e2"), (-48, "#2a4a8a")):              # 차
        cm = mat("ds_car_%s" % col.strip("#"), col, 0.3, spec=0.6)
        O.box((x, -32.5, 0.95), (9.0, 3.6, 1.6), cm)
        O.box((x - 0.4, -32.5, 2.3), (5.2, 3.3, 1.3), D.glass("ds_carwin", "#20283a", 0.85))
        for dx in (-3.0, 3.0):
            for dy in (-1.7, 1.7):
                O.cone((x + dx, -32.5 + dy * 1.0 - 0.05 * dy, 0.0), 0.8, 0.8, 0.4, black, sides=14)
    win = (emit_mat("ds_bwin", "#ffd9a0", 1.6) if not day else mat("ds_bwin_d", "#8fb4d8", 0.15, spec=0.8))
    for k, x in enumerate(range(-90, 91, 20)):                                          # 건너편 건물
        h = 30 + (k * 37) % 26
        col = ("#c9bfb2", "#9aa4b0", "#d8cfc2", "#a89c90", "#b4b8bc")[k % 5]
        O.box((x, -54.0, h / 2), (18.5, 18.0, h), mat("ds_bld%d" % k, col, 0.85))
        for z in range(4, int(h) - 2, 5):
            for wx in (-5.5, 0.0, 5.5):
                if dark and rng.random() < 0.8:
                    continue
                if night and rng.random() < 0.45:
                    continue
                O.box((x + wx, -44.95, z), (3.2, 0.1, 2.6), win)
        O.box((x, -44.9, 2.2), (14.0, 0.15, 3.6), D.glass("ds_shopwin", "#2a3036", 0.8))
    O.build()

    # ---------------------------------------------------------------- left: shoe store WALKRIN (x -16..-12, y -6..4)
    S1 = Batch("ds_shoes")
    S1.box((-16.4, -1.0, 3.4), (0.8, 10.6, 6.8), wood)                                 # 벽 선반 몸체
    S1.box((-16.0, -1.0, 7.1), (1.6, 11.0, 0.6), dkm)
    S1.box((-15.98, -1.0, 3.4), (0.04, 10.0, 6.2), mat("ds_shoe_back", "#efe2cf", 0.6))
    shoe_cols = ("#1e1e22", "#f2f0ec", "#a0522d", "#c8102e", "#d9c7a8", "#2f4f6f", "#e8b4b8", "#3c5a3a")
    for z in (0.9, 2.1, 3.3, 4.5, 5.7):
        S1.box((-15.6, -1.0, z), (1.0, 9.96, 0.08), glass)
        S1.box((-15.15, -1.0, z - 0.06), (0.05, 10.0, 0.05), shelf_glow)                # 선반 앞 불빛 줄
        for y in (-5.0, -3.0, -1.0, 1.0, 3.0):
            c = shoe_cols[rng.randrange(len(shoe_cols))]
            sm = mat("ds_shoe_%s" % c.strip("#"), c, 0.4)
            for dy in (-0.28, 0.28):
                S1.box((-15.5, y + dy, z + 0.13), (0.85, 0.32, 0.18), sm)               # 밑창+몸
                S1.box((-15.65, y + dy, z + 0.33), (0.45, 0.28, 0.25), sm)              # 발목
    for (y, h) in ((-3.8, 1.2), (1.6, 0.9)):                                            # 낮은 진열대 (층 받침)
        S1.box((-13.6, y, h / 2), (2.2, 3.0, h), white)
        S1.box((-13.6, y, h + 0.03), (2.3, 3.1, 0.06), gold)
        S1.box((-14.0, y + 0.8, h + 0.56), (1.2, 1.2, 1.0), white)
        for (dy, dz, c) in ((-1.1, 0.0, "#f2f0ec"), (0.8, 1.06, "#c8102e"), (-0.1, 0.0, "#1e1e22")):   # 신발끼리 겹치지 않게
            sm = mat("ds_shoe_%s" % c.strip("#"), c, 0.4)
            for k in (-0.25, 0.25):
                S1.box((-13.3, y + dy + k, h + dz + 0.15), (0.9, 0.3, 0.2), sm, 10.0)
    S1.cone((-12.7, -0.9, 0), 0.7, 0.7, 0.9, mat("ds_pouf", "#8b6f9e", 0.8), sides=20)    # 신어 보는 의자
    shoes_obj = S1.build()
    occluder(shoes_obj)
    D.text("WALKRIN", (-15.15, -1.0, 7.1), 0.8, "#f2e4c4", emit=1.2 if not dark else 0.0, yaw=90.0)

    # ---------------------------------------------------------------- right: cosmetics ORIVELLE / CASSELINE (x 12..18, y -8..8)
    S2 = Batch("ds_beauty")
    for (y, name, accent) in ((-4.5, "ORIVELLE", "#f3c6d0"), (4.0, "CASSELINE", "#cfe0f4")):
        am = mat("ds_acc_%s" % accent.strip("#"), accent, 0.4)
        S2.box((18.6, y, 3.6), (0.6, 7.0, 7.2), am)                                     # 뒤 판
        S2.box((18.18, y, 7.5), (1.36, 7.4, 0.8), white)
        for z in (1.6, 2.8, 4.0, 5.2):
            S2.box((18.0, y, z), (0.8, 6.0, 0.06), glass)
            S2.box((17.62, y, z - 0.05), (0.04, 6.0, 0.04), shelf_glow)
            for k in range(9):
                c = ("#d8a0a8", "#f4e8d8", "#b04050", "#e8c890", "#c0c8d8")[(k + int(z)) % 5]
                bm = mat("ds_btl_%s" % c.strip("#"), c, 0.2, spec=0.7)
                yy = y - 2.6 + k * 0.65
                S2.cone((18.0, yy, z + 0.03), 0.16, 0.16, 0.45, bm, sides=10)
                S2.cone((18.0, yy, z + 0.48), 0.07, 0.07, 0.14, gold, sides=8)
        S2.box((14.6, y, 1.3), (2.0, 4.4, 2.6), white)                                  # 섬 진열대
        S2.box((14.6, y, 2.62), (2.1, 4.5, 0.04), gold)
        S2.box((14.6, y, 3.0), (1.9, 4.3, 0.7), glass)                                  # 유리 덮개
        S2.box((14.6, y, 3.36), (1.95, 4.35, 0.03), chrome)
        for k in range(5):
            S2.cone((14.6, y - 1.6 + k * 0.8, 2.66), 0.18, 0.15, 0.4, am, sides=10)
        S2.box((13.5, y, 0.12), (0.06, 4.5, 0.24), strip)
    shops2 = S2.build()
    occluder(shops2)
    D.text("ORIVELLE", (17.7, -4.5, 7.5), 0.7, "#6a3e4a", yaw=-90.0)
    D.text("CASSELINE", (17.7, 4.0, 7.5), 0.66, "#2e4a6a", yaw=-90.0)

    # ---------------------------------------------------------------- back: luxury AMBRELA / LUSSEN (x ±7..±12, y 12..16)
    S3 = Batch("ds_lux")
    lux_wall = mat("ds_luxwall", "#8c7a66", 0.5)
    for (sx, name) in ((-1, "AMBRELA"), (1, "LUSSEN")):
        xc = sx * 9.5
        S3.box((xc, 16.4, 4.0), (6.0, 0.6, 8.0), lux_wall)                                    # 매장 뒷벽
        S3.box((xc - 3.2, 14.2, 4.0), (0.5, 4.8, 8.0), lux_wall)                              # 옆 날개벽
        S3.box((xc + 3.2, 14.2, 4.0), (0.5, 4.8, 8.0), lux_wall)
        S3.box((xc, 12.0, 7.42), (7.0, 0.5, 1.2), dkm)                                    # 간판 보
        S3.box((xc, 11.74, 6.75), (6.9, 0.04, 0.06), gold)
        S3.box((xc, 11.74, 8.05), (6.9, 0.04, 0.06), gold)
        for dx in (-1.6, 1.6):                                                          # 받침대 + 가방
            S3.box((xc + dx, 14.0, 0.8), (1.4, 1.4, 1.6), white)
            S3.box((xc + dx, 14.0, 1.62), (1.5, 1.5, 0.04), gold)
            bag = mat("ds_bag%d%d" % (sx, int(dx)), ("#7a1f2b", "#d9c3a0", "#1e1e22", "#3a5a4a")[(sx + 1 + (dx > 0)) % 4], 0.35)
            S3.box((xc + dx, 14.0, 2.15), (1.0, 0.45, 0.85), bag)
            S3.box((xc + dx, 14.0, 2.75), (0.6, 0.06, 0.06), gold)
            S3.box((xc + dx, 14.0, 0.03), (1.45, 1.45, 0.05), strip)
        # 마네킹 (머리 없는 드레스 폼)
        S3.cone((xc, 15.4, 0), 0.5, 0.5, 0.08, gold, sides=16)
        S3.cone((xc, 15.4, 0.08), 0.06, 0.06, 2.0, gold, sides=8)
        S3.cone((xc, 15.4, 2.0), 0.9, 0.45, 1.5, mat("ds_dress%d" % sx, "#2a2a30" if sx < 0 else "#c8b090", 0.6), sides=18)
        S3.cone((xc, 15.4, 3.5), 0.45, 0.55, 0.6, mat("ds_dress%d" % sx, "#2a2a30" if sx < 0 else "#c8b090", 0.6), sides=18)
        S3.cone((xc, 15.4, 4.1), 0.55, 0.15, 0.5, mat("ds_form", "#e8e0d4", 0.6), sides=18)
        S3.box((xc, 16.06, 4.6), (5.2, 0.05, 0.08), strip)
    lux = S3.build()
    occluder(lux)
    D.text("AMBRELA", (-9.5, 11.7, 7.4), 0.7, "#e8c98a", emit=1.0 if not dark else 0.0, yaw=0.0)
    D.text("LUSSEN", (9.5, 11.7, 7.4), 0.7, "#e8c98a", emit=1.0 if not dark else 0.0, yaw=0.0)

    # ---------------------------------------------------------------- counter (8, 6), length 4, top z 2.9
    cx, cy, ct = COUNTER
    K = Batch("ds_counter")
    K.box((cx, cy, (ct - 0.1) / 2), (4.0, 1.4, ct - 0.1), wood)
    K.box((cx, cy - 0.72, (ct - 0.1) / 2), (4.0, 0.05, ct - 0.4), white)               # 앞판 (무대 쪽 -y)
    K.box((cx, cy - 0.76, ct - 0.5), (4.0, 0.04, 0.08), gold)
    K.box((cx, cy, ct - 0.05), (4.3, 1.6, 0.1), D.marble("ds_ctop", "#2e2b2a", "#3c3836", rough=0.15))
    K.box((cx, cy - 0.74, 0.12), (3.96, 0.04, 0.12), strip)
    K.box((cx + 1.6, cy + 0.2, ct + 0.12), (0.5, 0.5, 0.14), black)                    # 카드 단말기 (오른쪽 끝)
    K.box((cx - 1.7, cy + 0.3, ct + 0.06), (0.4, 0.6, 0.02), mat("ds_bagstack", "#e8ddc8", 0.7))
    cnt = K.build()
    occluder(cnt)

    # ---------------------------------------------------------------- escalators (x -3 up, +3 down), y 14 -> 28, z 0 -> 9
    E = Batch("ds_esc")
    EG = Batch("ds_esc_glass")
    y0, y1, zt = 14.0, MB, H2
    rail = mat("ds_rubber", "#141416", 0.4)
    step = mat("ds_step", "#5a5c62", 0.35)
    for ex in (-3.0, 3.0):
        E.box((ex, y0 - 1.4, 0.04), (2.8, 2.8, 0.08), chrome)                          # 아래 승강장
        E.box((ex, y1 + 0.6, zt + 0.04), (2.8, 1.2, 0.08), chrome)
        n = 22
        for k in range(n):                                                              # 계단
            t0, t1 = k / n, (k + 1) / n
            ya, yb = y0 + (y1 - y0) * t0, y0 + (y1 - y0) * t1
            E.box((ex, (ya + yb) / 2, zt * t1 - 0.04), (2.2, yb - ya, 0.08), step)
            E.box((ex, ya + 0.02, zt * (t0 + t1) / 2), (2.2, 0.04, zt * (t1 - t0)), step)
        D.slab(E, (ex, y0 - 0.3, -0.6), (ex, y1 + 0.3, zt - 0.6), 3.0, 1.0, chrome)      # 밑 몸통
        for sx in (-1, 1):
            D.slab(EG, (ex + sx * 1.25, y0 - 0.6, 0.55), (ex + sx * 1.25, y1 + 0.4, zt + 0.55), 0.08, 1.1, glass)
            D.slab(E, (ex + sx * 1.25, y0 - 0.9, 1.15), (ex + sx * 1.25, y1 + 0.7, zt + 1.15), 0.14, 0.12, rail)
            D.slab(E, (ex + sx * 1.25, y0 - 0.6, 0.06), (ex + sx * 1.25, y1 + 0.2, zt + 0.06), 0.2, 0.12, chrome)
            E.box((ex + sx * 1.25, y0 - 0.9, 0.6), (0.2, 0.6, 1.2), chrome)
    E.box((0, (y0 + y1) / 2, 0.02), (2.4, y1 - y0, 0.04), dkm)                         # 사이 화단
    for k in range(5):
        E.cone((0, y0 + 1.5 + k * 2.6, 0.04), 0.55, 0.45, 0.9, white, sides=12)
        E.cone((0, y0 + 1.5 + k * 2.6, 0.9), 0.75, 0.2, 1.4, mat("ds_leaf_in", "#5b8a4c", 0.8), sides=10)
    esc = E.build() + EG.build(shadows=False)
    occluder(esc)

    # ---------------------------------------------------------------- LED screen mount (screen area left empty)
    T = Batch("ds_truss")
    T.box((0, 13.0, 12.2), (17.0, 0.5, 0.5), black)
    T.box((0, 13.0, 12.6), (17.0, 0.25, 0.25), chrome)
    for x in (-7.5, 7.5):
        T.box((x, 13.0, (12.6 + HR - 0.12) / 2), (0.06, 0.06, HR - 12.72), chrome)
    T.build()

    # ---------------------------------------------------------------- chandelier over the stage (z 15..20)
    Ch = Batch("ds_chand")
    cxz = (0.0, -2.0)
    crys = D.lamp("ds_crys", "#fff6e4", 5.0, lk, dim=2.0) if not dark else mat("ds_crys_off", "#9aa0b0", 0.1, spec=0.9)
    Ch.box((cxz[0], cxz[1], (20.0 + HR - 0.12) / 2), (0.08, 0.08, HR - 20.12), chrome)
    Ch.cone((cxz[0], cxz[1], 19.6), 0.5, 0.2, 0.5, gold, sides=16)
    for (r, z, n) in ((4.2, 16.0, 36), (3.1, 17.4, 28), (2.0, 18.6, 20), (1.0, 19.5, 12)):
        for k in range(n):
            a = 2 * math.pi * k / n
            Ch.box((cxz[0] + r * math.cos(a), cxz[1] + r * math.sin(a), z + 0.12), (2 * math.pi * r / n * 1.05, 0.12, 0.12),
                   gold, math.degrees(a) + 90)
            L_ = 0.9 if k % 2 else 1.5
            Ch.cone((cxz[0] + r * math.cos(a), cxz[1] + r * math.sin(a), z - L_), 0.07, 0.16, L_, crys, sides=6)
        for k in range(6):
            a = 2 * math.pi * k / 6
            Ch.box((cxz[0] + r / 2 * math.cos(a), cxz[1] + r / 2 * math.sin(a), z + 0.12), (r, 0.08, 0.08), gold, math.degrees(a))
    Ch.cone((cxz[0], cxz[1], 15.0), 0.3, 0.6, 4.7, gold, sides=12)
    Ch.build(shadows=False)

    # ---------------------------------------------------------------- lights
    if day:
        D.light((0, 2, HR - 1.0), "#fff6ea", 4200.0 * L, kind="AREA", size=(16.0, 24.0), shadow=False)    # 천창 빛
        for sx in (-1, 1):
            D.light((sx * 18.5, 0, H2 - 1.0), "#fff2e0", 1400.0 * L, kind="AREA", size=(5.0, 30.0), shadow=False)
        D.light((0, -12, 8.0), "#ffffff", 700.0 * L, kind="AREA", size=(30.0, 3.0), shadow=False,
                rot=(math.radians(-30), 0, 0))
        S.point((0, -2, 15.0), "#fff2dc", 900.0 * L, 0.6)                              # 샹들리에 빛
    elif night:
        D.light((0, -2, 14.0), "#ffe6c4", 2600.0, kind="SPOT", radius=0.15, spot=70.0)          # 샹들리에 밑 한 줄기
        for (x, y) in ((-14.5, -1.0), (15.0, -0.3), (-9.5, 13.0), (9.5, 13.0), (8.0, 6.0)):     # 진열장, 계산대 위 불
            D.light((x, y, 8.0), "#ffe0b8", 650.0, kind="SPOT", radius=0.12, spot=55.0)
        for x, y, z in lamps:
            S.point((x, y, z), "#ffd8a0", 700.0, 0.3)
        D.light((0, -6, 12.0), "#7a88c8", 600.0, kind="AREA", size=(24.0, 20.0), shadow=False)
    else:   # dark: 정전, LED 화면 빛 + 비상구 등
        D.light((0, 12.6, 9.0), "#a8c4ff", 2600.0, kind="AREA", size=(16.0, 5.4), shadow=False,
                rot=(math.radians(-90), 0, 0))                                             # 화면 면광 (부드러운 채움)
        D.light((0, 12.4, 9.0), "#c4d6ff", 3200.0, kind="SPOT", radius=0.2, spot=95.0,
                rot=(math.radians(-112), 0, 0))                                            # 또렷한 그림자용
        ex = emit_mat("ds_exit", "#3aff7a", 3.0)
        X = Batch("ds_exit")
        for (x, y, yaw) in ((-6.5, YF + 0.5, 0.0), (6.5, YF + 0.5, 0.0), (-X1 + 0.5, 20.0, 90.0)):
            X.box((x, y, 7.5), (1.6, 0.1, 0.6), ex, yaw)
        X.build(shadows=False)
        for (x, y) in ((-6.5, YF + 1.5), (6.5, YF + 1.5)):
            S.point((x, y, 7.2), "#3aff7a", 60.0, 0.2)
