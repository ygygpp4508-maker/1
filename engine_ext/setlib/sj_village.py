"""sj_village: 4편 산골 마을 (마당 광장, 초가·기와집, 돌담길, 느티나무 서낭당, 제단, 장승, 계단식 논, 개울과 나무다리, 장독대).

배우는 원점 주변 흙 마당 (x ±20, y ±14). 뒤(-y)는 밭과 비탈 -> 멀리 산지기(뒷산, 비트에서 몬스터로 배치)가 엎드린 자리
(y -100 근처)를 비워 둠. 앞(+y)은 장승이 선 마을 어귀, 개울, 다리. 양옆은 집과 돌담, 계단식 논.
룩: sj_dawn (기본, 새벽 안개), sj_overcast, day, sj_storm, sj_sunset, sj_bluenight. (engine_ext 2026-12)
"""
import math

import maze_kit as MK
import sets as S
import sj_kit as J
from sets import Batch, plane


def build(rng, lk):
    night = bool(lk.get("night")) or lk.get("name") == "night"
    dirt, grass, field = J.ground_mats(night)
    plane("sjv_grass", -900, -900, 900, 900, 0.0, grass)
    G = Batch("sjv_ground")
    G.box((0, 0, 0.04), (46, 34, 0.08), dirt)                                   # 마당
    G.box((0, 40, 0.035), (7, 60, 0.07), dirt)                                  # 마을 어귀 길
    G.box((0, -40, 0.035), (5, 50, 0.07), dirt)                                 # 뒷산으로 가는 길
    G.box((-30, 6, 0.035), (16, 4, 0.07), dirt)
    G.box((30, 6, 0.035), (16, 4, 0.07), dirt)
    G.build(shadows=False)

    B = Batch("sjv_town")
    # 집: (x, y, yaw, w, d, kind, lit)
    homes = [(-34, -4, 90, 12, 8, "choga", True), (-36, 22, 90, 11, 8, "choga", False), (34, -2, -90, 12, 8, "giwa", True),
             (36, 22, -90, 11, 8, "choga", True), (-18, 30, 180, 10, 7, "choga", False), (19, 31, 180, 11, 8, "choga", True),
             (-58, 6, 90, 12, 8, "choga", False), (58, 8, -90, 12, 8, "choga", True), (-56, 34, 90, 10, 7, "choga", True),
             (60, 36, -90, 10, 7, "choga", False), (-24, -26, 0, 10, 7, "choga", True), (26, -27, 0, 11, 8, "choga", False)]
    for (x, y, yaw, w, d, kind, lit) in homes:
        J.hanok(B, x, y, yaw, w, d, kind, night, lit, rng)
    # 촌장 집 (큰 기와집 + 높은 담 + 창고), 마당 오른쪽 뒤
    J.hanok(B, 44, -24, -30, 15, 9, "giwa", night, True, rng, big=True)
    J.hanok(B, 56, -10, -100, 8, 6, "giwa", night, False, rng)                   # 창고 (호박석)
    J.stone_wall(B, 34, -36, 64, -36, 2.8, rng)
    J.stone_wall(B, 64, -36, 66, 2, 2.8, rng)
    # 돌담길
    for (a, b, c, d_) in ((-27, -14, -27, 12), (27, -14, 27, 12), (-44, 14, -27, 14), (27, 14, 44, 14),
                          (-12, 24, -4, 24), (4, 24, 12, 24), (-44, -14, -27, -14), (27, -14, 40, -14)):
        J.stone_wall(B, a, b, c, d_, 2.2, rng)
    # 서낭당 느티나무 + 제단 (돌 3단)
    J.zelkova(B, -15, -10, 1.15, rng)
    stone = J.M("jedan", "#a8a49a", 0.95)
    for k, (w, d) in enumerate(((7.0, 4.6), (5.4, 3.4), (3.8, 2.2))):
        B.box((0, -9.5, 0.35 + k * 0.7), (w, d, 0.7), stone)
    # 장승 한 쌍 (마을 어귀)
    J.jangseung(B, -5.2, 44, 180, True)
    J.jangseung(B, 5.2, 44, 180, False)
    pass  # 오색 천 줄 제거: J.flag_line(B, -5.2, 44, 5.2, 44, z=6.2, sag=0.8)
    # 개울 + 나무다리
    J.stream(B, -200, 200, 58, 5.0)
    J.bridge(B, 0, 58, 8.0, 5.0)
    # 장독대, 빨래줄, 오색 천 줄
    J.jangdok(B, 22, 18, rng)
    J.jangdok(B, -22, -20, rng, n=5)
    J.laundry(B, -48, 18, -40, 3.4)
    pass  # 오색 천 줄 제거: J.flag_line(B, -20, -14, 20, -14, z=8.5)
    pass  # 오색 천 줄 제거: J.flag_line(B, -20, 12, 20, 12, z=8.0)
    for (x, y) in ((-20, -14), (20, -14), (-20, 12), (20, 12)):
        B.box((x, y, 4.3), (0.3, 0.3, 8.6), J.M("post", "#7a5233", 0.8))
    # 계단식 논 (양옆 비탈) + 밭
    J.terraces(B, -80, -20, 90, steps=5, w=40, d=7)
    J.terraces(B, 82, -22, -90, steps=5, w=40, d=7)
    J.terraces(B, -70, 60, 180, steps=3, w=30, d=6)
    for k in range(6):                                                          # 뒷밭 고랑
        B.box((-18 + k * 7.2, -48, 0.25), (5.0, 26, 0.5), J.M("bat", "#7a5a3a", 0.95))
        B.box((-18 + k * 7.2, -48, 0.6), (3.6, 24, 0.4), J.M("bat_g", "#6aa040", 0.9))
    # 나무: 소나무 숲 (양옆 언덕) + 마을 사이 나무
    for i in range(70):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(95, 220)
        x, y = r * math.cos(a), r * math.sin(a)
        if -60 < x < 60 and y < -60:
            continue                                                            # 산지기 자리 비움
        J.pine(B, x, y, rng.uniform(1.4, 2.6), dark=bool(i % 3 == 0))
    for (x, y, s) in ((-46, -16, 1.2), (46, 14, 1.1), (-10, 40, 1.0), (12, 46, 1.1), (-64, 22, 1.3), (66, 22, 1.2),
                      (-30, 46, 1.2), (34, 48, 1.1), (-8, -28, 0.9)):
        J.pine(B, x, y, s)
    # 양옆 낮은 언덕 (마을을 감싸는 산자락)
    hill = J.M("hill", "#5a8a46", 0.95)
    for (x, y, r, h) in ((-150, -60, 70, 26), (150, -70, 80, 30), (-170, 60, 60, 20), (170, 60, 70, 22), (-120, -150, 80, 40),
                         (130, -160, 90, 44)):
        B.cone((x, y, -1), r, r * 0.35, h, hill, sides=11, rot=rng.uniform(0, 1))
    B.build()
    R = Batch("sjv_far")
    J.far_ranges(R, rng, y=-460, night=night)
    J.far_ranges(R, rng, y=480, n=8, night=night)
    R.build(shadows=False)
    if night:
        pts = [(x, y, 3.2, 0, 1) for (x, y) in ((-6, -12), (6, -12), (-20, 10), (20, 10))]
        MK.lanterns(pts, True, energy=260.0)
        MK.fill_lights([(-8, 14, 9, 300), (8, 14, 9, 300), (0, -4, 10, 200)])
