"""neon_street: 2099 제타 시티 네온 거리 (6편). 젖은 아스팔트, 횡단보도, 뒤로 네온 빌딩 숲, 공중 자기부상 레일,
멀리 금빛 벨로라 타워. 룩: neon (밤, 기본) / neon_dawn (새벽). 메타데이터 neon_street.json. (engine_ext, 2026-12)"""
import cyber_kit as C
import sets as S
from sets import Batch, mat, emit_mat, plane


def street(rng, lk, signs=True, rail_y=-9.0):
    m = C.backdrop(rng, lk)
    plane("ns_road", -900, -900, 900, 900, 0.0, m["wet"])
    G = Batch("ns_ground")
    G.box((0, -14.0, 0.15), (400, 6.0, 0.3), m["walk"])                 # 뒤 보도
    G.box((0, 40.0, 0.15), (400, 6.0, 0.3), m["walk"])
    G.box((0, -10.9, 0.2), (400, 0.3, 0.4), m["trim"])
    lane = emit_mat("ns_lane", "#2ef2ff", 1.2)
    for x in range(-200, 200, 8):
        if abs(x) > 8:
            G.box((x, 14.0, 0.02), (4.0, 0.3, 0.04), lane)
    stripe = mat("ns_stripe", "#7d8396", 0.5)
    for k in range(-5, 6):                                                # 횡단보도
        G.box((k * 1.6, 6.0, 0.03), (0.9, 10.0, 0.04), stripe)
    G.build(shadows=False)
    B = Batch("ns_dress")
    C.rail(B, m, rail_y, 17.0)
    for x in range(-60, 61, 20):
        C.street_lamp(B, m, x, -12.0, 1)
    if signs:
        for i, x in enumerate(range(-70, 71, 9)):
            if abs(x) < 3:
                continue
            if i % 2:
                C.neon_sign(B, m, x, -15.6, 7.5 + (i % 3) * 2.5, 1.4, 6.0, i)
            else:
                C.neon_sign(B, m, x, -15.6, 12.0, 5.5, 1.6, i)
        C.holo_billboard(B, m, -28, -14.0, 24.0, 14, 8, 2)
        C.holo_billboard(B, m, 34, -14.0, 26.0, 12, 7, 1)
    B.build()
    for x, word, ci in ((-27, "제타 시티", 1), (-9, "24시", 0), (18, "라멘", 3), (34, "점수 상점", 2)):
        C.text(word, (x, -15.3, 16.5 if abs(x) < 25 else 25.5), 2.2, C.NEON[ci], emit=8.0)
    dawn = lk.get("name") == "neon_dawn"
    if not dawn:
        for x, c in ((-18, "#ff3fa4"), (0, "#2ef2ff"), (18, "#a45bff"), (-40, "#2ef2ff"), (40, "#ff3fa4")):
            C.light((x, -10.0, 6.0), c, 900.0, radius=3.0)
        C.neon_fills([(-7, 14, 8, 700), (7, 14, 8, 700), (0, 4, 10, 300)])
    else:
        C.neon_fills([(-7, 14, 8, 300), (7, 14, 8, 300)], color=(1.0, 0.85, 0.75))
    return m


def build(rng, lk):
    m = street(rng, lk)
    B = Batch("ns_extra")
    for (x, y) in ((-12, -12.5), (12, -12.5)):                            # 홀로그램 버스 정류장 기둥
        B.box((x, y, 2.5), (0.4, 0.4, 5.0), m["metal"])
        B.box((x, y, 5.1), (3.0, 1.6, 0.2), m["glass"])
    B.build()
