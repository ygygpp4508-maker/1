"""hp_field: 20편 학교 노을 운동장 (engine_ext 2026-12, 전부 직접 모델링, 오리지널 디자인).

배치 (x 오른쪽 +, y 카메라 쪽 +, 바닥 z=0, 캐릭터 키 약 5)
- 바닥 [-30..30, -30..20] 흙 운동장 (큰 얼룩 노이즈, 가는 선 없음).
- 흙 트랙: 가운데 (0,-3) 타원 띠, 바깥 반지름 x 22 / y 14, 폭 4 (붉은 흙, 가장자리는 바닥 속으로 부드럽게 잠김). 안쪽은 풀빛 흙.
- 학교 건물: 앞면 y=-26, x -28..28, 3층 (층 높이 5, 지붕 15.6), 굵은 창틀 창, 가운데 현관 (x -3..3) + 시계탑 (0,-28, 꼭대기 23).
- 다온·은결·소리 서는 자리 (-2,4) (0,4) (2,4).
- 나무: (-26,-18) (26,-18) (-27,10) (27,8) (-22,17). 철봉 3개 (높이 3.2/4.0/4.8): x 14..20, y 10. 둘레 낮은 담 + 먼 언덕.
룩: hp_field (노을).
"""
import math
import random

import hp_kit as H
import tw_kit as K
import sets as S


def _ring_band(B, cx, cy, ax, ay, w, material, n=96, h=0.06, sink=-0.05):
    """타원 띠: 가운데 높이 h, 안·바깥 가장자리는 sink (바닥 아래) 로 부드럽게 잠김 (가는 선·겹친 면 없음)."""
    vs, fs = B.parts.setdefault(material, ([], []))
    o = len(vs)
    prof = ((-w / 2 - 0.3, sink), (-w / 2 + 0.3, h), (w / 2 - 0.3, h), (w / 2 + 0.3, sink))
    for k in range(n):
        a = 2 * math.pi * k / n
        c, s = math.cos(a), math.sin(a)
        for (d, z) in prof:
            vs.append((cx + (ax + d) * c, cy + (ay + d) * s, z))
    m = len(prof)
    for k in range(n):
        p, q = o + m * k, o + m * ((k + 1) % n)
        for i in range(m - 1):
            fs.append((p + i, q + i, q + i + 1, p + i + 1))


def build(rng, lk):
    rng = random.Random(2004)
    # ---------------- 땅 (흙 운동장 + 바깥 풀밭)
    gm = K.ground_mat("hp_fd_ground", "#b48a62", "#a87e58",
                      zones=(("r_lt", 0.0, -3.0, 11.0, 15.0, ("#9a9a62", "#8e8e58")),), scale=0.06, rough=0.95, streak=2.0)
    S.plane("hp_fd_ground", -120.0, -120.0, 120.0, 80.0, 0.0, gm)
    T = K.Batch("hp_fd_track")
    _ring_band(T, 0.0, -3.0, 20.0, 12.0, 4.0, H.noise("hp_fd_track_m", "#b8644a", "#ac5c44", scale=0.5, rough=0.95, bump=0.01))
    T.build()
    # ---------------- 학교 건물 (앞면 y=-26)
    Bd = K.Batch("hp_fd_school")
    wallm = H.noise("hp_fd_wall", "#efe2cc", "#e6d8c0", scale=0.4, rough=0.85)
    trim = H.M("hp_fd_trim", "#c86a4a", 0.7)
    frame = H.M("hp_fd_frame", "#f8f6f0", 0.5)
    winm = H.M("hp_fd_win", "#3a4a64", 0.3, spec=0.6)                   # 창 안 (어두운 불투명 판)
    winlit = H.glow("#ffc890", 1.2)
    Bd.box((0.0, -32.0, 7.6), (60.0, 12.0, 15.2), wallm)                 # 몸통 (앞면 -26)
    Bd.box((0.0, -32.0, 15.5), (61.0, 13.0, 0.8), trim)                 # 지붕 테 (윗면 15.9)
    for fl in range(3):
        z = 0.2 + fl * 5.0
        Bd.box((0.0, -25.8, z + 0.1), (60.4, 0.6, 0.4), trim if fl else H.M("hp_fd_base", "#8a7a6a", 0.8))   # 층 띠
        for i in range(-6, 7):
            x = i * 4.4
            if abs(x) < 3.5:
                continue
            Bd.box((x, -25.95, z + 2.6), (2.9, 0.2, 2.7), winlit if (fl * 7 + i) % 5 == 0 else winm)      # 창 안 판 (앞면 -25.85)
            H.window_frame(Bd, x, -25.75, z + 1.15, 2.8, 2.9, frame, axis="x", t=0.32, depth=0.4)
    # 현관 + 시계탑
    Bd.box((0.0, -24.5, 3.3), (7.0, 3.0, 0.5), trim)                    # 현관 차양 (z 3.05..3.55)
    for sd in (-1, 1):
        Bd.box((sd * 3.2, -23.4, 1.5), (0.5, 0.5, 3.1), frame)
    Bd.box((0.0, -26.0, 1.5), (5.0, 0.3, 3.0), H.M("hp_fd_door", "#4a5a74", 0.4))
    Bd.box((0.0, -28.0, 19.0), (6.0, 6.0, 8.0), wallm)                  # 시계탑 (z 15..23)
    Bd.box((0.0, -28.0, 23.2), (6.8, 6.8, 0.5), trim)
    K.hip_roof(Bd, 0.0, -28.0, 23.45, 6.6, 6.6, 3.0, trim)
    K.cyl(Bd, (0.0, -25.1, 19.5), (0, 1, 0), 2.0, 0.3, H.M("hp_fd_clock_rim", "#3a3e48", 0.4), sides=28)
    K.cyl(Bd, (0.0, -24.85, 19.5), (0, 1, 0), 1.7, 0.1, H.M("hp_fd_clock", "#fbf6e8", 0.5), sides=28)
    hand = H.M("hp_fd_hand", "#1e2028", 0.5)
    Bd.box((0.55, -24.7, 19.6), (1.1, 0.06, 0.2), hand)
    Bd.box((0.0, -24.6, 20.1), (0.2, 0.06, 1.2), hand)
    Bd.build()
    # 국기봉 대신 둥근 화단 (현관 앞)
    Fl = K.SB("hp_fd_bed")
    for sd in (-1, 1):
        K.cyl(Fl, (sd * 8.0, -21.0, -0.1), (0, 0, 1), 2.4, 0.8, H.M("hp_fd_bed_rim", "#9a8a7a", 0.8), sides=24)
        for j in range(5):
            a = j * 1.3
            K.ball(Fl, (sd * 8.0 + math.cos(a) * 1.0, -21.0 + math.sin(a) * 1.0, 0.9), 0.9, 0.9, 0.6,
                   H.M("hp_fd_flower%d" % (j % 3), ("#e86a6a", "#f2c04a", "#5a9a4a")[j % 3], 0.85, spec=0.1), 12, 7)
    Fl.build()
    # ---------------- 나무
    Tr = K.SB("hp_fd_trees")
    bark = H.M("hp_fd_bark", "#5a4232", 0.9)
    leaf = [H.M("hp_fd_leaf%d" % i, c, 0.9, spec=0.1) for i, c in enumerate(("#4e8a3e", "#5a9644", "#447a36"))]
    for (x, y, s) in ((-26.0, -18.0, 1.0), (26.0, -18.0, 1.1), (-27.0, 10.0, 0.95), (27.0, 8.0, 1.0), (-22.0, 17.0, 0.9)):
        K.cyl(Tr, (x, y, -0.2), (0, 0, 1), 0.6 * s, 8.0 * s, bark, sides=10, r1=0.42 * s)
        for j in range(6):
            a = j * 1.05 + x
            r = 1.8 * s if j else 0.0
            K.ball(Tr, (x + math.cos(a) * r, y + math.sin(a) * r, (8.0 + (j % 3) * 1.2) * s), 3.0 * s, 3.0 * s, 2.6 * s,
                   leaf[j % 3], 14, 8)
    Tr.build()
    # ---------------- 철봉 (3개, 높이 다름)
    Br = K.Batch("hp_fd_bars")
    post = H.M("hp_fd_post", "#4a7ab8", 0.45)
    steel = H.M("hp_fd_steel", "#c8ccd2", 0.3, spec=0.6)
    for k, h in enumerate((3.2, 4.0, 4.8)):
        x0 = 14.0 + k * 2.2
        Br.box((x0, 10.0, h / 2), (0.3, 0.3, h + 0.1), post)
        if k == 2:
            Br.box((x0 + 2.2, 10.0, h / 2), (0.3, 0.3, h + 0.1), post)
        K.cyl(Br, (x0 - 0.02, 10.0, h - 0.2), (1, 0, 0), 0.12, 2.24, steel, sides=12)
    Br.build()
    # ---------------- 둘레 담 (낮은 담, x=±34, y=22) + 먼 언덕
    Wl = K.Batch("hp_fd_wall")
    wm = H.M("hp_fd_fence", "#c8b8a4", 0.8)
    for sd in (-1, 1):
        Wl.box((sd * 34.0, -6.2, 0.9), (0.8, 55.6, 1.8), wm)
    Wl.box((0.0, 22.0, 0.93), (68.6, 0.8, 1.86), wm)
    Wl.build()
    Hl = K.SB("hp_fd_hills")
    hill = [H.M("hp_fd_hill%d" % i, c, 0.95, spec=0.05) for i, c in enumerate(("#5a6a5a", "#6a7062", "#4e5e52"))]
    for k in range(9):
        x = -90.0 + k * 22.0 + rng.uniform(-5, 5)
        K.ball(Hl, (x, -70.0 + rng.uniform(-6, 6), -6.0), rng.uniform(18, 26), 14.0, rng.uniform(14, 22), hill[k % 3], 18, 9)
    for k in range(5):
        x = -60.0 + k * 30.0
        K.ball(Hl, (x, 60.0, -6.0), 20.0, 12.0, 14.0, hill[k % 3], 18, 9)
    Hl.build()
    # 노을 쪽 채움 빛 (그림자 없음)
    H.area((0.0, 30.0, 14.0), "#ffb888", 900.0, size=30.0, rot=(math.radians(60), 0.0, math.radians(180)))
