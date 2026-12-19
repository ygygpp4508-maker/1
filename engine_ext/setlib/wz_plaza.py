"""wz_plaza: 10편 루멘홀로우 마을 광장 (자갈 원형 광장, 팔각 분수, 기울어진 상점들, 떠 있는 등불).

배우 무대는 원점 둘레 자갈 광장 (반지름 약 18). 분수는 뒤(-y 12). 상점이 반지름 26 둘레로 광장을 감싸고,
그 뒤로 집들이 반지름 60 까지. 각인의 탑은 왼쪽 뒤 (-48, -50), 학원은 멀리 뒤 절벽 위 (20, -150).
앞(+y 110)은 안개 계곡과 돌다리. 룩: wz_dusk (기본), wz_night, wz_doom(금 간 달), wz_gold(각성), wz_dawn.
(engine_ext 2026-12)
"""
import math

import ng_kit as N
import sets as S
import wz_kit as Z
from sets import Batch, plane


def build(rng, lk):
    night = bool(lk.get("night"))
    doom = bool(lk.get("doom"))
    grass = S._noise_mat("wz_grass", "#3e4a3a", "#4a5844", scale=16.0, rough=0.95, bump=0.15)
    plane("wzp_grass", -700, -700, 700, 700, 0.0, grass)
    G = Batch("wzp_ground")
    cob = Z.cobble()
    G.cone((0, 0, 0.0), 30, 30, 0.08, cob, sides=40)
    for k in range(6):                                                         # 광장에서 뻗은 자갈길
        a = 2 * math.pi * k / 6 + 0.26
        G.box((math.cos(a) * 55, math.sin(a) * 55, 0.04), (60, 6, 0.08), cob, math.degrees(a))
    ring = Z.M("wz_ring", "#5e5850", 0.9)
    for r in (7.0, 7.6):
        for k in range(40):
            a = 2 * math.pi * k / 40
            G.box((math.cos(a) * r, math.sin(a) * r, 0.09), (1.15, 0.28, 0.02), ring, math.degrees(a) + 90)
    G.build(shadows=False)

    B = Batch("wzp_town")
    Z.fountain(B, 0, -12)
    walls = ["#c8b89a", "#b8a890", "#d4c4a4", "#a89880", "#c4ae8e", "#9a8c7c"]
    roofs = ["#3a3550", "#4a2e3a", "#2e3a4a", "#3e3a2e", "#36304a"]
    signs = ["#6a2a6a", "#2a5a6a", "#8a5a1a", None, "#2a6a3a", None]
    lights = []
    for k in range(18):                                                        # 광장을 감싼 상점 (정면이 광장 쪽)
        a = math.radians(-90 + k * 20 + rng.uniform(-2, 2))
        if abs(math.degrees(a) - 90) < 16:                                    # 앞쪽(카메라 쪽 +y) 길은 비워 둠
            continue
        r = 27 + rng.uniform(-1.5, 1.5)
        x, y = math.cos(a) * r, math.sin(a) * r
        yaw = math.degrees(a) - 90
        lit = rng.random() < 0.8
        p = Z.shop(B, x, y, yaw, w=rng.uniform(7.5, 9), d=5.5, h=rng.uniform(4.5, 5.8), lean=rng.uniform(-0.5, 0.5),
                   wall=walls[k % 6], roof=roofs[k % 5], lit=lit, night=night, sign=signs[k % 6])
        if lit and night:
            lights.append(p + (60.0,))
    for k in range(60):                                                        # 뒤쪽 집들
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(38, 90)
        x, y = math.cos(a) * r, math.sin(a) * r
        if y > 60 or (abs(x + 48) < 14 and abs(y + 50) < 14):
            continue
        Z.shop(B, x, y, math.degrees(a) - 90, w=rng.uniform(6, 9), d=6, h=rng.uniform(4.5, 6.5),
               lean=rng.uniform(-0.6, 0.6), wall=walls[k % 6], roof=roofs[k % 5], lit=rng.random() < 0.6, night=night)
    Z.stone_tower(B, -48, -50, night=night)
    Z.props_ring(B, rng, night)
    Z.academy(B, rng, 20, -150, base_z=26.0, night=night)
    Z.valley_and_bridge(B, rng, night=night)
    for (x, y, s) in ((-38, 20, 1.3), (40, 24, 1.4), (-60, -10, 1.6), (62, -30, 1.5), (-30, -80, 1.8), (55, -90, 1.6),
                      (-80, 40, 1.4), (85, 30, 1.5)):
        N.pine(B, x, y, s)
    lit_l = not doom
    LB = B if not doom else Batch("wzp_unused")   # (코르소) 꺼진 등불이 달 앞에 검은 반점처럼 떠 보여서 doom 에선 빼 둠 (난수 순서는 유지)
    lp = Z.lantern_field(LB, rng, -24, 24, -24, 20, 22, night=night or doom, lit=lit_l,
                         avoid=lambda x, y: abs(x) < 4 and abs(y + 12) < 5)
    lp += Z.lantern_field(LB, rng, -70, 70, -80, 60, 30, zmin=9, zmax=18, night=night or doom, lit=lit_l,
                          avoid=lambda x, y: math.hypot(x, y) < 26)
    B.build()
    R = Batch("wzp_far")
    Z.far_peaks(R, rng, night=night)
    R.build(shadows=False)
    if night:
        if not lk.get("no_moon"):
            Z.big_moon(cracked=doom)
        if lit_l:
            N.lights([p + (90.0,) for p in lp[:10]], radius=0.3)
        N.lights(lights, color=(1.0, 0.72, 0.4), radius=1.0, shadow=False)
        N.lights([(-8, 8, 14, 260), (10, -4, 14, 200)], color=(0.6, 0.65, 1.0) if not doom else (0.6, 0.45, 1.0),
                 radius=6.0, shadow=False)
    N.fog_field(rng, -120, 120, 95, 160, n=14, hmin=4.0, hmax=10.0, density=0.5,
                color="#6a6488" if night else "#c8b8c8", emit=0.35 if night else 0.6)
