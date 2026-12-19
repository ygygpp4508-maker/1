"""sp_hall: 14편 정거장 "하늘섬 7호" 중앙 광장. 뒤(-y) 벽 가운데 큰 포인트 전광판(순위 5줄, 이름·점수 칸은 비워 둠:
장면에서 글씨 소품으로 채움), 전광판 양옆 큰 둥근 창, 좌우 벽에 둥근 창 4개씩 (창밖 별·성운, 오른쪽 멀리 주황 가스 행성,
뒤 창 멀리 작은 파란 지구). 흰 기둥 4개, 산소 보급소(왼쪽 앞), 산소 탱크 더미(오른쪽 뒤), 벤치·화분, 앞(+y) 벽 탑승구 통로.
배우 무대: x ±13, y -12..18 (가운데 바닥 문양 (0, 3)). 룩: sp_day / sp_dark (정전: 붉은 비상등, 전광판만 켜짐).
(engine_ext 2026-12, 직접 모델링)
"""
import math

import sets as S
import sp_kit as K
from sets import Batch, plane


def build(rng, lk):
    alarm = bool(lk.get("alarm"))
    plane("sph_floor", -29, -17, 29, 23, 0.0, K.floor_mat())
    lp = []
    # ---------------- 벽 (각각 따로: 카메라가 벽 뒤로 가면 그 벽만 숨김)
    Bb = Batch("sph_wall_back")
    K.window_wall(Bb, (-28, -17, -0.2), (1, 0, 0), (0, 1, 0), 56.0, 20.2, 1.0, [(9.0, 10.2, 4.2), (47.0, 10.2, 4.2)],
                  K.hull(), frame_m=K.trim())
    Bl = Batch("sph_wall_l")
    wins = [(6.0, 9.2, 3.2), (15.5, 9.2, 3.2), (25.0, 9.2, 3.2), (34.5, 9.2, 3.2)]
    K.window_wall(Bl, (-29, -17, -0.2), (0, 1, 0), (1, 0, 0), 40.0, 20.2, 1.0, wins, K.hull(), frame_m=K.trim())
    Br = Batch("sph_wall_r")
    K.window_wall(Br, (29, -17, -0.2), (0, 1, 0), (-1, 0, 0), 40.0, 20.2, 1.0, wins, K.hull(), frame_m=K.trim())
    # 벽 아래 걸레받이 띠 (벽 안쪽 면에서 0.25 튀어나옴, 벽에 파묻힌 상자)
    for (B, o, u, n, L) in ((Bb, (-28, -16, 0), (1, 0, 0), (0, 1, 0), 56.0), (Bl, (-28, -17, 0), (0, 1, 0), (1, 0, 0), 40.0),
                            (Br, (28, -17, 0), (0, 1, 0), (-1, 0, 0), 40.0)):
        c = (o[0] + u[0] * L / 2 + n[0] * 0.05, o[1] + u[1] * L / 2 + n[1] * 0.05, 0.45)
        sz = (abs(u[0]) * L + abs(n[0]) * 0.5, abs(u[1]) * L + abs(n[1]) * 0.5, 1.1)
        B.box(c, sz, K.orange())
        c2 = (o[0] + u[0] * L / 2 + n[0] * 0.02, o[1] + u[1] * L / 2 + n[1] * 0.02, 16.4)
        sz2 = (abs(u[0]) * L + abs(n[0]) * 0.36, abs(u[1]) * L + abs(n[1]) * 0.36, 0.3)
        B.box(c2, sz2, K.glow(lk))                                               # 위쪽 청록 띠 조명
    # 앞 벽 (+y, 탑승구 통로 쪽): 가운데 문 구멍 10 x 12
    Bf = Batch("sph_wall_f")
    hw = K.hull()
    Bf.box((-16.5, 22.5, 9.9), (23.0, 1.0, 20.2), hw)
    Bf.box((16.5, 22.5, 9.9), (23.0, 1.0, 20.2), hw)
    Bf.box((0, 22.5, 16.0), (10.0, 1.0, 8.0), hw)
    Bf.box((0, 21.85, 12.3), (11.6, 0.5, 0.8), K.orange())                       # 문틀 (벽 안으로 파묻힘)
    for sx in (-1, 1):
        Bf.box((sx * 5.3, 21.85, 6.0), (0.8, 0.5, 12.6), K.orange())
    plane("sph_corr_floor", -5.0, 23.0, 5.0, 36.0, 0.0, K.floor_dark())           # 탑승구로 가는 통로
    for sx in (-1, 1):
        Bf.box((sx * 5.5, 29.5, 6.0), (1.0, 13.0, 12.4), hw)
        Bf.box((sx * 4.9, 29.5, 9.5), (0.3, 13.0, 0.3), K.glow(lk))
    Bf.box((0, 29.5, 12.4), (12.0, 13.0, 0.8), hw)
    Bf.box((0, 36.5, 6.0), (12.0, 1.0, 12.4), K.hull_dark())
    Bf.box((0, 35.9, 6.0), (6.0, 0.4, 9.0), K.orange())
    fobs = Bf.build()
    S.cutaway(fobs, (0, 22.0, 0), (0, -1, 0))
    # ---------------- 천장 + 조명 판
    Bc = Batch("sph_ceil")
    Bc.box((0, 3.0, 20.4), (58.0, 40.0, 0.8), K.hull())
    for x in (-14, 0, 14):
        for y in (-9, 3, 15):
            Bc.box((x, y, 19.8), (7.0, 4.0, 0.2), K.glow(lk, "#f4fbff", 1.2, off="#3a3e46"))
    Bc_obs = Bc.build(shadows=False)
    S.cutaway(Bc_obs, (0, 0, 20.0), (0, 0, -1))
    # ---------------- 포인트 전광판 (카메라가 +y 에서 보므로 +x 가 화면 왼쪽: 순위 숫자는 +x 쪽)
    D = Batch("sph_board")
    D.box((0, -15.6, 11.0), (26.0, 1.4, 12.6), K.dark())                         # 틀 (벽에 파묻힘)
    D.box((0, -15.1, 17.7), (27.0, 1.6, 0.9), K.orange())                         # 위 주황 차양
    scr = K.emit_mat("sph_scr", "#0a1830", 1.0)
    D.box((0, -14.9, 11.0), (24.4, 0.1, 11.0), scr)                               # 화면 (앞면 y -14.85)
    head = K.emit_mat("sph_head", "#ff8a3a", 2.2)
    D.box((0, -14.84, 15.4), (23.6, 0.12, 1.6), head)                             # 머리띠 (화면에 파묻힘, 앞면 -14.78)
    rows = []
    rank_cols = ("#ffcf4a", "#cfd8e6", "#e09a5a", "#5a8ac8", "#5a8ac8")
    for i in range(5):
        z = 13.4 - i * 1.85
        D.box((10.4, -14.84, z), (1.5, 0.12, 1.4), K.emit_mat("sph_rank%d" % i, rank_cols[i], 2.0))
        D.box((3.6, -14.84, z), (11.0, 0.12, 1.4), K.emit_mat("sph_name", "#18345e", 1.4))
        D.box((-6.9, -14.84, z), (8.8, 0.12, 1.4), K.emit_mat("sph_pts", "#1f4678", 1.4))
        rows.append(z)
    D.build(shadows=False)
    K.text("포인트 순위", (0, -14.7, 15.4), 1.15, "#ffffff", emit=2.4)
    for i, z in enumerate(rows):
        K.text(str(i + 1), (10.4, -14.7, z), 1.1, "#1a1a22" if i < 3 else "#ffffff", emit=0.0 if i < 3 else 2.0)
    K.text("하늘섬 7호", (0, -15.9, 19.0), 1.1, "#ff8a3a", emit=0.0)
    # ---------------- 기둥, 화분, 벤치
    B = Batch("sph_dress")
    for (x, y) in ((-17.5, -8.5), (17.5, -8.5), (-17.5, 12.0), (17.5, 12.0)):
        K.column(B, x, y, 20.2, r=0.95, lk=lk)
    for (x, y) in ((-17.5, -4.6), (17.5, -4.6), (-17.5, 8.1), (17.5, 8.1)):
        K.planter(B, x, y)
    K.bench(B, -25.0, -2.0, 90.0, w=5.0)
    K.bench(B, 25.0, 4.0, -90.0, w=5.0)
    # 가운데 바닥 문양: 동그란 판 (바닥에 파묻혀 위로 0.04 / 0.07) + 주황 화살 넷
    B.cone((0, 3.0, -0.1), 6.0, 6.0, 0.14, K.trim(), sides=64)
    B.cone((0, 3.0, -0.1), 5.2, 5.2, 0.17, K.M("sph_disc", "#e6ebf1", 0.4), sides=64)
    for k in range(4):
        a = math.radians(45 + 90 * k)
        cx, cy = math.cos(a) * 3.3, 3.0 + math.sin(a) * 3.3
        K.prism(B, [(-0.9, -0.5), (0.9, -0.5), (0.0, 0.9)], (cx, cy, 0), (math.cos(a + math.pi / 2), math.sin(a + math.pi / 2), 0),
                (math.cos(a), math.sin(a), 0), (0, 0, 1), -0.1, 0.1, K.orange())
    B.cone((0, 3.0, -0.1), 1.0, 1.0, 0.2, K.glow(lk, "#4ff0de", 2.5), sides=40)
    # 탑승구로 가는 청록 바닥 띠
    for sx in (-1, 1):
        B.box((sx * 5.6, 14.5, -0.03), (0.4, 15.0, 0.14), K.glow(lk, "#4ff0de", 2.5))
    # 산소 보급소 (왼쪽 앞): 카운터 + 뒤 선반 탱크 + 간판
    B.box((-22.0, 13.5, 0.9), (2.0, 8.0, 2.0), K.hull())
    B.box((-22.0, 13.5, 1.95), (2.4, 8.4, 0.2), K.orange())
    for k in range(5):
        K.o2_tank(B, -26.4, 10.0 + k * 1.7, h=3.0, r=0.6)
    B.box((-26.2, 13.5, 4.75), (0.4, 9.0, 1.1), K.dark())                      # 간판 (창 아래)
    # 산소 탱크 더미 (오른쪽 뒤, 회장이 사들인 탱크)
    for i in range(4):
        for j in range(3):
            K.o2_tank(B, 20.5 + i * 1.5, -13.6 + j * 1.6, h=3.4 - 0.2 * j, r=0.62)
    B.box((23.0, -10.0, 0.25), (7.4, 0.3, 0.7), K.orange())
    # 비상등 (정전 룩에서만 붉게)
    for (x, y, nx, ny) in ((-28.0, -6.0, 1, 0), (-28.0, 13.0, 1, 0), (28.0, -6.0, -1, 0), (28.0, 13.0, -1, 0),
                           (-14.0, -16.0, 0, 1), (14.0, -16.0, 0, 1)):
        K.alarm_lamp(B, x, y, 14.4, nx, ny, lk, lp)
    B.build()
    for (Bw, p, nrm) in ((Bb, (0, -16, 0), (0, 1, 0)), (Bl, (-28, 0, 0), (1, 0, 0)), (Br, (28, 0, 0), (-1, 0, 0))):
        S.cutaway(Bw.build(), p, nrm)
    K.text("산소", (-25.9, 13.5, 4.75), 0.85, "#4ff0de", emit=0.0 if alarm else 3.0, yaw=-90)
    # ---------------- 창밖: 별, 성운, 오른쪽 가스 행성, 뒤쪽 멀리 작은 지구
    ld = (-0.7, 0.5, 0.4)
    K.star_dome(seed=1.0)
    K.planet((900, -520, 260), 150, light_dir=ld)
    K.moon_body((-640, -120, 160), 40, light_dir=ld)
    K.earth((-380, -1500, 420), 46, light_dir=ld)
    # ---------------- 조명
    if alarm:
        K.lights(lp, color=(1.0, 0.16, 0.12), radius=0.8)
        K.lights([(0, -11.5, 11.0, 450.0)], color=(0.45, 0.6, 1.0), radius=4.0)           # 전광판 빛
        K.fill_lights([(0, 20, 8, 160), (-10, 6, 15, 120), (10, 6, 15, 120)], color=(0.62, 0.5, 0.9))
        K.lights([(0, 2, 18, 500.0)], color=(1.0, 0.25, 0.2), radius=2.0, shadow=True)
    else:
        K.lights([(x, y, 15.5, 800.0) for x in (-14, 0, 14) for y in (-9, 3, 15)], color=(1.0, 0.98, 0.95), radius=3.0)
        K.lights([(4, 6, 16.5, 1600.0)], color=(1.0, 0.97, 0.92), radius=2.0, shadow=True)
        K.lights([(0, -11.5, 11.0, 250.0)], color=(0.5, 0.7, 1.0), radius=4.0)
        K.fill_lights([(0, 21, 7, 500), (-12, 14, 9, 250), (12, 14, 9, 250)])
