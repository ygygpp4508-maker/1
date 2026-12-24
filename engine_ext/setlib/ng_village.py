"""ng_village: 9편 안개 마을의 밤 (종루 광장, 돌담 골목, 게시판, 옆집, 우물, 초롱, 마을 어귀 강과 대나무 숲).

배우 무대는 원점 둘레 흙 마당 (x ±16, y ±12). 종루는 뒤(-y 16), 게시판은 왼쪽 (-10, -2),
우물은 오른쪽 뒤 (13, -9), 옆집(할아버지 집)은 오른쪽 (22, 4, 정면 -x). 앞(+y)으로 돌담 골목이 y 60 까지 이어지고
그 끝에 강(y 70)과 강 건너 대나무 숲. 룩: ng_night (기본), ng_mist(아침). (engine_ext 2026-12)
"""
import math

import ng_kit as N
import sets as S
import sj_kit as J
from sets import Batch, plane


def build(rng, lk):
    night = bool(lk.get("night"))
    dirt = S._noise_mat("ng_dirt", "#6e6658", "#7c7262", scale=14.0, rough=0.95, bump=0.2)
    grass = S._noise_mat("ng_grass", "#3e5034", "#4a5e3c", scale=16.0, rough=0.95, bump=0.15)
    plane("ngv_grass", -600, -600, 600, 600, 0.0, grass)
    G = Batch("ngv_ground")
    G.box((0, 0, 0.04), (40, 34, 0.08), dirt)
    G.box((0, 36, 0.035), (9, 44, 0.07), dirt)                                 # 골목
    G.box((0, -40, 0.035), (6, 50, 0.07), dirt)
    G.box((-34, 2, 0.035), (32, 5, 0.07), dirt)
    G.box((34, 2, 0.035), (32, 5, 0.07), dirt)
    G.build(shadows=False)

    B = Batch("ngv_town")
    N.bell_tower(B, 0, -17)
    N.notice_board(B, -10, -2.5, 0)
    N.well(B, 13, -9)
    # 옆집 (할아버지 집): 정면이 -x (마당 쪽). 툇마루 + 창호지 문
    J.hanok(B, 24, 4, 90, 11, 8, "choga", night, True, rng)
    # 마당을 둘러싼 집들 (초가, 기와 섞어서). 정면은 마당 쪽.
    homes = [(-26, 4, -90, 12, 8, "choga", True), (-24, -16, -120, 10, 7, "giwa", False), (24, -18, 120, 11, 8, "choga", False),
             (-18, 24, -90, 10, 7, "choga", False), (18, 26, 90, 10, 7, "giwa", True), (-17, 46, -90, 10, 7, "choga", True),
             (17, 48, 90, 11, 8, "choga", False), (-46, 6, -90, 12, 8, "choga", False), (46, 8, 90, 11, 8, "choga", True),
             (-44, -22, -90, 10, 7, "choga", False), (44, -26, 90, 10, 7, "choga", False), (0, -38, 0, 12, 8, "giwa", False)]
    for (x, y, yaw, w, d, kind, lit) in homes:
        J.hanok(B, x, y, yaw, w, d, kind, night, lit, rng)
    # 돌담 (골목 양옆 + 마당 테두리)
    for (a, b_, c, d_) in ((-5.5, 14, -5.5, 62), (5.5, 14, 5.5, 62), (-20, 14, -5.5, 14), (5.5, 14, 17, 14),
                           (-20, -12, -20, 12), (17, -14, 17, -1), (17, 9, 17, 14), (-12, -26, 12, -26)):
        J.stone_wall(B, a, b_, c, d_, 2.4, rng)
    # 이끼 (돌담 위 군데군데)
    moss = J.M("ng_moss", "#3e5a30", 0.95)
    for k in range(26):
        side = -5.5 if k % 2 else 5.5
        B.box((side, 15 + k * 1.8, 2.75), (1.2, rng.uniform(0.6, 1.2), 0.2), moss)
    # 장독대, 빨랫줄, 나무
    J.jangdok(B, -14, 9, rng, n=6)
    N.pine(B, -13, -13, 1.6)
    for (x, y, s) in ((26, -6, 1.0), (-30, 18, 1.1), (30, 30, 1.0), (-28, -30, 1.2), (12, 34, 0.8)):
        N.pine(B, x, y, s)
    # 초롱 기둥 (따뜻한 빛은 마당에 몇 개만)
    lp = [N.lantern_post(B, -16, 6), N.lantern_post(B, 9, 12), N.lantern_post(B, -4, 30, lit=night), N.lantern_post(B, 8.5, -6)]
    # 마을 어귀: 강 + 강 건너 대나무 숲
    water = J.M("ng_river", "#1a2a36", 0.08)
    B.box((0, 74, -0.2), (400, 14, 0.5), water)
    for k in range(40):
        B.box((-200 + k * 10 + rng.uniform(-2, 2), 67, 0.25), (rng.uniform(1.2, 2.2), 1.2, 0.5), J.M("dol2", "#b0aa9c", 0.95))
    J.bridge(B, 0, 74, 16.0, 4.0)
    N.bamboo_grove(B, rng, -60, 60, 84, 110, n=120)
    # 숲과 산
    for i in range(80):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(70, 200)
        x, y = r * math.cos(a), r * math.sin(a)
        if y > 60:
            continue
        N.pine(B, x, y, rng.uniform(1.3, 2.4))
    hill = J.M("ng_hill", "#28362c", 0.95)
    for (x, y, r, h) in ((-140, -60, 70, 30), (150, -70, 80, 34), (-120, -150, 80, 46), (130, -160, 90, 50),
                         (-170, 140, 70, 26), (170, 150, 70, 28)):
        B.cone((x, y, -1), r, r * 0.35, h, hill, sides=11, rot=rng.uniform(0, 1))
    B.build()
    R = Batch("ngv_far")
    J.far_ranges(R, rng, y=-420, night=True)
    J.far_ranges(R, rng, y=420, n=8, night=True)
    R.build(shadows=False)
    # 게시판 제목 (분필 글씨). 숫자는 beat 마다 소품 (board_6, board_7 ...)
    N.text_obj("ngv_board_t", "올해 사라진 사람", (-10, -2.3, 4.2), 0.5, 180, "#e8e2d2")
    N.text_obj("ngv_board_r", "1. 종이 울리면 불을 끄고 문을 잠근다\n2. 밖에서 이름을 불러도 대답하지 않는다",
               (-10, -2.3, 2.15), 0.2, 180, "#d8d0bc")
    if night:
        N.moon()
        N.lights([p + (150.0,) for p in lp])
        N.lights([(-6, 10, 12, 260), (8, -2, 12, 200), (20, 4, 10, 160), (0, 30, 12, 160)], color=(0.6, 0.7, 1.0),
                 radius=6.0, shadow=False)
        N.lights([(24 - 6.2, 4, 3.4, 120)], color=(1.0, 0.7, 0.4), radius=1.0)       # 옆집 창호지 불빛
    N.fog_field(rng, -40, 40, -30, 60, n=16, hmin=3.0, hmax=7.0, density=0.42 if night else 0.5,
                color="#7c8aa2" if night else "#c4cad0", emit=0.35 if night else 0.6)
