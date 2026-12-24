# -*- coding: utf-8 -*-
"""sv_beach: 33편 노을 바다 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 캐릭터 키 약 5)
- 모래: y -4..26 완전히 평평 z=0. 앞 무대 [-9..9, -4..18] 비어 있음. y -4 부터 바다로 천천히 낮아짐.
- 물가 선 평균 y -6, 48프레임마다 한 번 y -4.6 까지 밀려왔다 -7.6 까지 물러남. 가운데 |x| < 8 은 수평선까지 비어 있음.
- 해는 수평선 가운데 (x 0). 등대는 화면 오른쪽 멀리 (-41, -200). 바위는 |x| > 12.
- 반대 샷(-y 에서 +y 를 봄): y 27 부터 모래 언덕과 굵은 풀, 그 위로 하늘.
룩: sv_beach_sun / sv_beach_dusk / sv_beach_day.
"""
import math
import random

import sv_kitc as K

D, SS = K.D, K.ss
ROCKS = ((-14.6, -8.6, 2.2), (-19.0, -4.5, 3.2), (-23.5, -11.0, 3.6), (15.4, -10.5, 2.5), (20.0, -5.5, 3.3), (25.5, -13.0, 3.8), (-16.5, -22.0, 1.7), (18.5, -27.0, 2.0))


def ground(x, y):
    """땅 높이. 무대와 y -4..26 (|x| < 22) 은 정확히 0."""
    z = K.slope(y - K.wob(x) * SS((-4.0 - y) / 2.0)) if y < -4.0 else 0.0
    z += 2.4 * SS((abs(x) - 23.0) / 20.0) * SS((y + 2.0) / 12.0)
    d = SS((y - 27.0 - 2.0 * math.sin(x * 0.13 + 0.6)) / 13.0)
    return z + d * (4.4 + 1.5 * math.sin(x * 0.12 + 1.9) + 0.7 * math.sin(x * 0.23 + y * 0.08))


def shoal(x, y):
    """물 깊이 계산용 땅: 물속 바위 둘레에 거품이 생기게 살짝 올림."""
    g = ground(x, y)
    for (cx, cy, s) in ROCKS:
        d = math.hypot((x - cx) / 1.4, (y - cy) / 1.25)
        if d < s * 2.0:
            g = max(g, 0.1 - 0.42 * max(0.0, d - s * 0.98))
    return g


def build(rng, lk):
    rng = random.Random(3301)
    mode = lk.get("sea", "sun")
    # ---------------- 모래
    n = K.Nodes("sv_sand", 0.9, 0.12)
    dry = n.blotch("#f2d9ae", "#ebcd9c", 0.08)
    e = n.math("ADD", n.y, n.math("ADD", n.math("MULTIPLY", n.math("SINE", n.math("MULTIPLY", n.x, 0.35)), 0.2), 0.0))
    wet = n.math("MULTIPLY", K.ramp01(n, e, -3.6, -4.9), K.ramp01(n, n.z, 0.6, 0.2))
    K.K.grid_mesh("sv_sand", K.K.steps((-400, -60, 20), (-60, 60, 1.5), (60, 400, 20)),
                  K.K.steps((-46, -4, 0.7), (-4, 26, 3.0), (26, 48, 1.5), (48, 60, 4), (60, 300, 40)), ground, n.done(n.mix(wet, dry, "#cfa67c")))
    K.sea(mode, shoal)
    # ---------------- 바위
    R = K.SB("sv_rocks")
    rk = D.C.noise("sv_rock", "#a89a9e", "#94889a", scale=0.3, rough=0.92)
    for (x, y, s) in ROCKS + ((-27.0, 6.0, 3.0), (28.0, 9.0, 3.2), (-31.0, -4.0, 4.2), (33.0, -4.0, 4.4)):
        D.rock(R, x, y, max(ground(x, y), -0.5) + 0.1 * s, s, rk, rng, 4)
    R.build()
    # ---------------- 모래 언덕의 풀
    G = K.SB("sv_grass")
    gm = [K.M("sv_grass%d" % i, c, 0.92, spec=0.06) for i, c in enumerate(("#8fbf6a", "#a9cc78", "#78ad62"))]
    for row, (y0, s0, step) in enumerate(((31.0, 1.25, 5.2), (35.5, 1.6, 4.6), (40.5, 1.9, 4.4), (46.0, 2.1, 4.8))):
        for i in range(-10, 11):
            x = i * step + rng.uniform(-1.4, 1.4) + (row % 2) * step * 0.5
            y = y0 + rng.uniform(-1.5, 1.5)
            if row == 0 and rng.random() < 0.4:
                continue
            K.grass(G, x, y, ground(x, y), s0 * rng.uniform(0.8, 1.25), rng, gm[rng.randint(0, 2)])
    for (x, y, s) in ((-21.0, 13.0, 1.3), (-24.5, 16.0, 1.7), (22.0, 15.0, 1.4), (26.0, 18.5, 1.8), (-26.0, 22.0, 1.8), (25.0, 24.0, 1.7), (30.0, 2.0, 1.6), (-32.0, 9.0, 1.8)):
        K.grass(G, x, y, ground(x, y), s, rng, gm[rng.randint(0, 2)])
    G.build()
    # ---------------- 떠내려온 통나무, 조개, 불가사리 (무대 밖)
    B = K.SB("sv_bits")
    wd, end = K.M("sv_drift", "#c09c7e", 0.9, spec=0.08), K.M("sv_drift2", "#e2c6a4", 0.9, spec=0.08)
    for (x0, y0, x1, y1, r) in ((-12.4, 6.5, -17.4, 8.4, 0.5), (12.6, 12.4, 17.8, 10.6, 0.55)):
        K.capsule(B, (x0, y0, r * 0.75), (x1, y1, r * 0.95), r, wd, 24)
        t = 0.62
        K.capsule(B, (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r), (x0 + (x1 - x0) * (t + 0.12), y0 + (y1 - y0) * t + 0.9, r + 1.0), r * 0.4, end, 18)
    for k, (x, y, r) in enumerate(((-10.6, 1.6, 0.6), (10.8, 4.6, 0.66), (11.6, -2.0, 0.55), (-11.4, 13.0, 0.6))):
        K.shell(B, x, y, 0.0, r, K.M("sv_sh%d" % (k % 2), ("#ffc4b4", "#fff0dc")[k % 2], 0.6, spec=0.2), 1.3 * k)
    for x, y, a in ((11.0, 8.2, 0.3), (-11.2, -1.4, 0.9)):
        K.starfish(B, x, y, 0.0, 0.62, K.M("sv_star", "#f48a68", 0.85, spec=0.08), a)
    B.build()
    # ---------------- 등대 곶과 먼 언덕
    H = K.SB("sv_cape")
    hr, hg = K.M("sv_cape_r", "#a08a98", 0.95, spec=0.05), K.M("sv_cape_g", "#7fae72", 0.95, spec=0.05)
    for (x, y, rx, ry, rz, m) in ((-46.0, -202.0, 19.0, 12.0, 6.5, hr), (-62.0, -206.0, 24.0, 15.0, 10.5, hr), (-34.0, -199.0, 9.0, 8.0, 3.2, hr), (-84.0, -212.0, 30.0, 18.0, 15.0, hr),
                                  (-49.0, -204.0, 16.0, 9.5, 8.0, hg), (-66.0, -208.0, 21.0, 12.0, 12.4, hg), (-88.0, -214.0, 27.0, 15.0, 17.2, hg),
                                  (92.0, -300.0, 44.0, 20.0, 11.0, hg), (142.0, -300.0, 52.0, 22.0, 19.0, hg)):
        K.ball(H, (x, y, -0.6), rx, ry, rz, m, 48, 26)
    H.build(shadows=False)
    K.lighthouse(-41.0, -199.0, 6.0, 1.0, int(mode != "day"))
    # ---------------- 해와 구름
    G = K.SB("sv_sky")
    if mode == "sun":
        K.ball(G, (0.0, -1000.0, 40.0), 112.0, 4.0, 112.0, K.sky_glow("sv_sun_s", "#ffe294", 1.2), 96, 48)
        lo, hi = "#f58a86", "#ffd2a0"
    elif mode == "dusk":
        K.ball(G, (0.0, -1000.0, -62.0), 112.0, 4.0, 112.0, K.sky_glow("sv_sun_d", "#ffbe84", 1.1), 96, 48)
        lo, hi = "#8a62b0", "#ee92a6"
    else:
        lo, hi = "#d8ebf8", "#ffffff"
    m = K.cloud_mat("sv_cloud_" + mode, lo, hi)
    for (x, y, z, s, k) in ((-190, -900, 215, 40, 6), (175, -900, 250, 46, 7), (-20, -950, 385, 50, 7), (230, -900, 105, 30, 6), (-260, -880, 95, 28, 6), (-330, -820, 330, 56, 7), (380, -800, 380, 58, 7),
                            (-160, 900, 210, 44, 7), (190, 900, 270, 50, 7), (20, 950, 420, 52, 7), (-420, 800, 330, 56, 7), (430, 800, 190, 44, 6), (900, -60, 230, 54, 7), (-900, 40, 260, 56, 7)):
        if abs(y) < 100:
            continue
        K.cloud(G, x, y, z, s, m, rng, k, 0.72)
    G.build(shadows=False)
    # ---------------- 채움 빛 (인물 앞쪽, 그림자 없음)
    if mode == "day":
        K.K.front_fill("#fff4e4", 0.35)
    else:
        K.K.front_fill(*{"sun": ("#ffdccb", 1.75), "dusk": ("#ecd8f4", 1.6)}[mode])
    b = {"day": ("#eaf4ff", 1.0), "dusk": ("#ffc4c8", 0.8), "sun": ("#ffd8b8", 0.3)}[mode]                # 바다 쪽에서 되비치는 빛 (반대 샷 얼굴이 어둡지 않게)
    bk = K.S.sun(b[1], 22.0, 180.0, b[0], 20.0, False)
    bk.name, bk.data.specular_factor = "sv_back", 0.0
