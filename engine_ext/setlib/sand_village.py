"""sand_village: 모래시계 아래칸 안의 원형 사막 마을 '모래골' (7편). 룩: sand_day / sand_dusk / sand_night.

가운데(BULB, 0,-30)로 하늘 목에서 가는 모래 기둥이 떨어져 모래 더미가 쌓임. 원점 근처는 광장(무대, 기념비).
둥근 흙집·네모 흙집 링, 자갈 골목, 야자수, 항아리, 등불, 유리벽 가장자리로 갈수록 모래 언덕. 하늘은 휜 유리.
(engine_ext, 2026-12)"""
import math

from mathutils import Vector, noise

import sand_kit as K


def build(rng, lk):
    m = K.mats()
    bx, by = K.BULB
    night = "night" in lk.get("name", "")

    def ground_h(x, y):
        d = math.hypot(x - bx, y - by)
        base = 0.25 * noise.noise(Vector((x * 0.05, y * 0.05, 0.3)))
        rim = max(0.0, d - 52.0) / 22.0                     # 유리벽 쪽으로 모래 언덕
        dune = rim * rim * 7.0 * (0.7 + 0.5 * noise.noise(Vector((x * 0.03, y * 0.03, 1.7))))
        pile = 0.0
        dp = math.hypot(x - bx, y - by)                     # 가운데 모래 더미
        if dp < 16.0:
            pile = 7.5 * (1.0 - dp / 16.0) ** 1.6
        plaza = math.hypot(x, y - 2.0)
        if plaza < 18.0:                                    # 광장은 평평하게
            base *= plaza / 18.0
        return base + dune + pile

    g = K.terrain("sd_ground", 110.0, 220, ground_h, m["sand"])
    g.location = (0, by, 0)
    # terrain() 은 원점 중심이라 by 만큼 옮긴 좌표로 다시 계산
    me = g.data
    for v in me.vertices:
        v.co.z = ground_h(v.co.x, v.co.y + by)
    me.update()

    # 유리 (아래칸 + 윗칸), 윗칸 모래 (천장처럼 보임)
    K.hourglass_glass(bx, by, m["glass"], top=True)
    K.hourglass_frame(bx, by, m)
    top_prof = [(0.0, K.NECK_Z + 4.0)]
    for i in range(1, 13):
        z = K.NECK_Z + 4.0 + i * 3.0
        top_prof.append((K.bulb_radius(2 * K.NECK_Z - z) - 0.4, z + 2.0 * (1 - i / 12)))
    top_prof.append((0.0, K.NECK_Z + 50.0))
    K.lathe("sd_topsand", top_prof, m["sand_dark"], sides=64, loc=(bx, by, 0), cap_top=False, cap_bottom=False).visible_shadow = False

    # 떨어지는 모래 줄기 + 흩날리는 알갱이 (sand_dawn: 모래시계가 옆으로 눕혀져 모래가 멈춤 -> 줄기 없음)
    if lk.get("name") != "sand_dawn":
        K.lathe("sd_fall", [(0.26, 6.0), (0.2, 30.0), (0.17, 80.0), (0.2, K.NECK_Z + 4.0)], m["fall"], sides=16,
                loc=(bx, by, 0), cap_top=False, cap_bottom=False)
        M = K.Merge("sd_grains")
        for i in range(1600):
            z = rng.uniform(5.5, K.NECK_Z)
            spread = 0.25 + 2.2 * max(0.0, (14.0 - z) / 14.0) + 0.15 * rng.random()
            a = rng.uniform(0, 2 * math.pi)
            M.pebble((bx + spread * math.cos(a), by + spread * math.sin(a), z), rng.uniform(0.03, 0.07), m["fall"],
                     squash=1.0, seed=i)
        M.build(shadows=False)


    # 광장: 둥근 자갈 바닥 + 기념비
    C = K.Merge("sd_cobbles")
    for i in range(4200):
        rr = 17.0 * math.sqrt(rng.random())
        a = rng.uniform(0, 2 * math.pi)
        x, y = rr * math.cos(a), 2.0 + rr * math.sin(a)
        C.pebble((x, y, ground_h(x, y) - 0.04), rng.uniform(0.3, 0.46), m["cobble"], squash=0.42, seed=i,
                 yaw=rng.uniform(0, 3.14))
    # 골목 (광장 -> 바깥 링 사이 방사형 길 4갈래)
    for k, ang in enumerate((-2.3, -0.9, 0.6, 2.4)):
        for j in range(260):
            t = rng.random()
            d = 17.0 + t * 32.0
            w = rng.uniform(-2.2, 2.2)
            x = d * math.cos(ang) - w * math.sin(ang)
            y = 2.0 + d * math.sin(ang) + w * math.cos(ang)
            if math.hypot(x - bx, y - by) < 17.0:
                continue
            C.pebble((x, y, ground_h(x, y) - 0.04), rng.uniform(0.35, 0.55), m["cobble"], squash=0.3,
                     seed=9000 + k * 300 + j, yaw=rng.uniform(0, 3.14))
    C.build()
    K.monument(m, -9.0, -12.0, "제 999번째\n뒤집힘", yaw=12.0)

    # 집 링: 광장 주변 + 바깥쪽 (+y 카메라 쪽 무대는 비움)
    idx = 0
    for ring_r, n, a0 in ((26.0, 11, 0.1), (40.0, 16, 0.25), (53.0, 18, 0.0)):
        for k in range(n):
            a = a0 + 2 * math.pi * k / n
            x, y = bx + ring_r * math.cos(a), by + ring_r * math.sin(a)
            if y > -8.0 and abs(x) < 26.0:                  # 카메라 앞 무대
                continue
            if any(abs(((a - pa + math.pi) % (2 * math.pi)) - math.pi) < 0.16 for pa in (-2.3, -0.9, 0.6, 2.4)) \
                    and ring_r < 50:
                continue
            face = math.degrees(math.atan2(by - y, bx - x)) + rng.uniform(-15, 15)   # 가운데를 봄
            z0 = ground_h(x, y)
            if (k + idx) % 3 == 2:
                K.flat_house(m, x, y, rng.uniform(7, 9), rng.uniform(7, 10), rng.uniform(6.5, 9.5), face, rng, idx)
            else:
                K.round_house(m, x, y, rng.uniform(3.6, 5.0), rng.uniform(5.2, 7.0), face, rng, idx)
            idx += 1
            if rng.random() < 0.6:
                K.pot(m, x + rng.uniform(-5, 5), y + rng.uniform(-5, 5), rng.uniform(0.8, 1.3))

    # 야자수
    P = K.Merge("sd_palms")
    for k, (x, y) in enumerate(((-21, -2), (19, -6), (-30, -38), (28, -44), (-12, -58), (14, -62), (-44, -16),
                                (42, -12), (24, 8.5), (-26, 10))):
        P_h = rng.uniform(11, 15)
        K.palm(P, x, y, P_h, rng, m["trunk"], m["leaf"], lean=(rng.uniform(-0.15, 0.15), rng.uniform(-0.15, 0.15)))
    for ob in P.build():
        ob.modifiers.new("sub", "SUBSURF").levels = 1

    # 등불
    for x, y in ((-17, 12), (17, 12), (-18, -8), (18, -10)):
        K.lamp_post(m, x, y, light_on=night, energy=260.0 if night else 0.0)
    if lk.get("name") == "sand_dawn":        # 진짜 해: 유리 하늘 너머 커다란 아침 해 (창가 햇빛)
        sun = K.lathe("sd_realsun", [(0, 0), (26, 0), (26, 1), (0, 1)], K.emit_mat("sd_realsunm", "#fff2c8", 9.0), 64)
        sun.location = (-40, -300, 95)
        sun.rotation_euler = (1.5708, 0, 0)
        sun.visible_shadow = False
        halo = K.lathe("sd_sunhalo", [(26, 0), (60, 0), (60, 0.5), (26, 0.5)],
                       K.emit_mat("sd_halom", "#ffd890", 1.2, alpha=0.35), 64)
        halo.location = (-40, -301, 95)
        halo.rotation_euler = (1.5708, 0, 0)
        halo.visible_shadow = False
    if night:
        for x, y in ((-24, -10), (22, -14), (0, -55), (-40, -40), (40, -40)):
            K.light((x, y, 6.0), "#ff9e4a", 900.0, radius=1.5)
