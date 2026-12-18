"""ilcm_town: 5편 아파트 동네 길 (일상 배경).

배우는 보도 위 (x ±25, y -2..4). 뒤(-y): 2차선 도로(횡단보도), 건너편 상가 한 줄 (편의점·분식·세탁소·꽃집,
간판 한글), 그 뒤 아파트 단지. 앞(+y): 낮은 화단 + 놀이터 + 아파트. 가로등, 전봇대와 전깃줄.
룩: ilcm_day(기본), ilcm_rain, ilcm_sunset, ilcm_night. (engine_ext 2026-12)
"""
import math

import ilcm_kit as K
import sets as S
import sets_school as SS
from sets import Batch, plane


def build(rng, lk):
    night = bool(lk.get("night"))
    plane("ilt_grass", -900, -900, 900, 900, 0.0, S.grass_mat("ilt_grass"))
    concrete, asphalt = S.concrete_mat("ilt_concrete", "#cfcad2"), S.asphalt_mat("ilt_asphalt")
    G = Batch("ilt_ground")
    G.box((0, 1.0, 0.1), (900, 8.0, 0.2), concrete)                                  # 보도 y -3..5
    for k in range(-80, 81):
        G.box((k * 3.0, 1.0, 0.205), (0.1, 8.0, 0.01), K.M("joint", "#aaa5b0", 0.9))
    G.box((0, -3.2, 0.14), (900, 0.5, 0.28), K.M("curb", "#e4e0e8", 0.8))
    G.box((0, -11.0, 0.03), (900, 15.0, 0.06), asphalt)                              # 도로 y -18.5..-3.5
    yel, wht = K.M("yline", "#f2c230", 0.6), K.M("wline", "#f6f6f4", 0.55)
    G.box((0, -10.8, 0.065), (900, 0.22, 0.02), yel)
    G.box((0, -11.2, 0.065), (900, 0.22, 0.02), yel)
    for k in range(10):                                                              # 횡단보도 (x 18)
        G.box((18.0 + (k - 4.5) * 1.5, -11.0, 0.07), (0.8, 13.0, 0.02), wht)
    G.box((0, -21.0, 0.1), (900, 5.0, 0.2), concrete)                                # 건너편 보도
    G.box((0, 12.0, 0.03), (900, 14.0, 0.06), S.grass_mat("ilt_lawn"))
    G.build(shadows=False)

    B = Batch("ilt_shops")
    shops = [(-36, "세탁소", "#5a8fd6"), (-22, "분식", "#e2583e"), (-6, "편의점", "#2fae6a"), (10, "꽃집", "#f28bb2"),
             (26, "문구점", "#f2b53a"), (42, "학원", "#7a6ad6")]
    for x, name, col in shops:
        B.box((x, -29.5, 4.0), (15.6, 12.0, 8.0), K.M("shop_wall", "#f2eee6", 0.85))
        B.box((x, -23.4, 2.6), (13.0, 0.3, 4.6), K.M("shop_glass", "#bfe0f2", 0.15) if not night else K.M("shop_glow", "#ffeab0", emit=2.0))
        B.box((x, -23.2, 6.3), (15.0, 0.5, 2.0), K.M("sign_" + col, col, 0.5))
        B.box((x, -22.6, 5.0), (14.0, 1.8, 0.2), K.M("awning_" + col, col, 0.6))
        B.box((x, -29.5, 8.2), (15.8, 12.2, 0.4), K.M("shop_roof", "#c9c3b8", 0.8))
    B.build()
    for x, name, col in shops:
        SS.text(name, (x, -22.85, 6.3), 1.3, "#ffffff")
    # 아파트 단지 (뒤, 앞), 놀이터, 화단, 가로등, 전봇대 + 전깃줄
    A = Batch("ilt_apts")
    for i, x in enumerate((-90, -45, 0, 45, 90)):
        K.apartment(A, x + rng.uniform(-3, 3), -62, 0, floors=13 + (i % 3) * 2, num="%d동" % (101 + i), night=night, rng=rng)
    for i, x in enumerate((-70, -20, 30, 80)):
        K.apartment(A, x, 60, 180, floors=14, num="%d동" % (201 + i), night=night, rng=rng)
    A.build()
    T = Batch("ilt_misc")
    for x in range(-60, 61, 10):                                                     # 화단 (보도 뒤 낮은 회양목)
        T.box((x, 7.5, 0.4), (8.0, 1.0, 0.8), K.M("hedge", "#3f8a44", 0.85))
    for x in range(-70, 71, 22):
        K.street_lamp(T, x, -2.6, 180, night)
    pole, wire = K.M("pole", "#9a9690", 0.8), K.M("wire", "#2a2a2a", 0.6)
    for x in range(-90, 91, 30):
        T.box((x, -19.5, 6.5), (0.5, 0.5, 13.0), pole)
        T.box((x, -19.5, 12.0), (0.2, 2.6, 0.25), pole)
    for dy in (-1.0, 0.0, 1.0):
        T.box((0, -19.5 + dy, 11.6), (180, 0.06, 0.06), wire)
    play = K.M("play_red", "#e2583e", 0.5)                                            # 놀이터 (앞쪽)
    T.box((-12, 30, 0.15), (18, 12, 0.3), K.M("sand", "#e8d4a0", 0.95))
    for sx in (-1, 1):
        T.box((-12 + sx * 3, 30, 2.5), (0.3, 0.3, 5.0), play)
    T.box((-12, 30, 5.0), (6.6, 0.3, 0.3), play)
    T.box((-6, 28, 1.6), (1.5, 6, 0.2), K.M("slide", "#f2c230", 0.4))
    for i in range(14):
        K.round_tree(T, -80 + i * 12 + rng.uniform(-2, 2), 16.0 + rng.uniform(0, 2), rng.uniform(0.9, 1.2), rng)
    for i in range(60):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(140, 280)
        K.round_tree(T, math.cos(a) * r, math.sin(a) * r, rng.uniform(1.8, 2.6), rng)
    T.build()
