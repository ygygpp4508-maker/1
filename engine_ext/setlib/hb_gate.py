"""hb_gate: 한빛중학교 교문과 앞마당 (8편). 카메라는 +y(길 쪽)에서 -y(학교 쪽)를 봄.
교문 기둥 x=±7 (y=0), 담장 + 철 울타리, 보도블록 앞마당, 화단(철쭉), 은행·느티나무, 자전거 거치대, 벤치, 국기 게양대,
y=-48 에 4층 본관(시계탑, 현관 캐노피, 현수막). 길 쪽 +y: 보도, 횡단보도, 차도. 룩: hb_morning. (engine_ext, 2026-12)"""
import math

import school_kit as H
import sand_kit as K
import sets as S
from sets import Batch, plane


def build(rng, lk):
    m = H.mats()
    plane("hb_g_yard", -200, -58, 200, -0.4, 0.0, m["pave"])
    plane("hb_g_side", -200, 0.4, 200, 9.0, 0.02, m["pave_red"])
    plane("hb_g_road", -400, 9.0, 400, 60.0, -0.05, m["asphalt"])
    plane("hb_g_far", -600, -600, 600, -58, -0.02, m["grass"])
    B = Batch("hb_g")
    # 교문 기둥 (화강암 마감 + 위 덮개) + 이름판
    for sx in (-1, 1):
        B.box((sx * 7.5, 0, 4.5), (2.4, 2.4, 9.0), m["granite"])
        B.box((sx * 7.5, 0, 9.15), (2.8, 2.8, 0.3), m["conc"])
        B.box((sx * 7.5, 0, 0.25), (2.6, 2.6, 0.5), m["conc2"])
    B.box((-7.5, 1.22, 4.6), (1.5, 0.06, 6.0), H.mat("hb_plate", "#f6f1e4", 0.4))
    # 미닫이 철문 (오른쪽으로 열려 담 앞에 겹쳐 있음)
    for k in range(2):
        gx = 13.0 + k * 0.0
        B.box((gx, 1.2 + 0.25 * k, 2.0), (10.0, 0.2, 0.18), m["steel"])
        B.box((gx, 1.2 + 0.25 * k, 0.4), (10.0, 0.2, 0.18), m["steel"])
        for j in range(21):
            B.box((gx - 5 + j * 0.5, 1.2 + 0.25 * k, 1.2), (0.08, 0.08, 1.8), m["steel"])
        B.cone((gx - 4.6, 1.2 + 0.25 * k, 0.0), 0.18, 0.18, 0.25, m["dark"], sides=10)
    B.box((12.5, 1.25, 0.03), (16.0, 0.12, 0.06), m["metal"])                     # 바닥 레일
    H.fence(B, m, -60, -8.6, 0.0)
    H.fence(B, m, 8.6, 60, 0.0)
    # 앞마당: 가운데 길 양옆 화단 (경계석 + 흙 + 철쭉), 나무
    M = K.Merge("hb_g_plants")
    for sx in (-1, 1):
        for (y0, y1) in ((-6, -18), (-24, -36)):
            xa, xb = sx * 9.0, sx * 26.0
            B.box(((xa + xb) / 2, (y0 + y1) / 2, 0.35), (abs(xb - xa), abs(y1 - y0), 0.7), m["granite"])
            B.box(((xa + xb) / 2, (y0 + y1) / 2, 0.72), (abs(xb - xa) - 0.8, abs(y1 - y0) - 0.8, 0.08), m["soil"])
            yy = y0 - 2.5
            while yy > y1 + 1.5:
                xx = xa + sx * 2.0
                while abs(xx) < abs(xb) - 1.5:
                    H.shrub(M, xx + rng.uniform(-0.4, 0.4), yy + rng.uniform(-0.4, 0.4), rng.uniform(1.0, 1.4), rng, m)
                    xx += sx * 2.6
                yy -= 4.5
            H.tree(M, sx * 17.5, (y0 + y1) / 2, rng.uniform(14, 17), rng, m)
    for x in (-40, -32, 32, 40):                                                   # 담 안쪽 큰 나무
        H.tree(M, x + rng.uniform(-1, 1), -4.0, rng.uniform(16, 20), rng, m)
    for x in range(-90, 91, 16):                                                   # 길가 가로수
        if abs(x) > 14:
            H.tree(M, x + 4, 6.5, rng.uniform(13, 16), rng, m)
            B.box((x + 4, 6.5, 0.04), (2.4, 2.4, 0.08), m["dark"])
    for ob in M.build():
        K.subsurf(ob, 1)
    # 자전거 거치대 + 자전거 몇 대 (왼쪽)
    for k in range(8):
        x = -44 + k * 1.6
        B.box((x, -9.0, 1.0), (0.12, 1.6, 0.12), m["steel"])
        B.box((x, -9.8, 0.5), (0.12, 0.12, 1.0), m["steel"])
        B.box((x, -8.2, 0.5), (0.12, 0.12, 1.0), m["steel"])
    for k, c in enumerate(("#d23c3c", "#2e6da4", "#3a8f5c")):
        bx = -43.2 + k * 3.2
        cm = H.mat("hb_bike%d" % k, c, 0.4)
        for dy in (-1.1, 1.1):
            r = K.lathe("hb_wheel", [(0.62, -0.06), (0.75, -0.06), (0.75, 0.06), (0.62, 0.06)], m["black"], 24,
                        cap_top=False, cap_bottom=False)
            r.location = (bx, -9.0 + dy, 0.75)
            r.rotation_euler = (0, math.radians(90), 0)
        B.box((bx, -9.0, 1.15), (0.1, 2.0, 0.1), cm)
        B.box((bx, -9.4, 1.5), (0.1, 0.1, 0.8), cm)
        B.box((bx, -8.3, 1.7), (0.9, 0.1, 0.08), m["dark"])
    # 벤치, 국기 게양대(깃발 없이 봉 3개 + 받침), 시계
    H.bench(B, m, 34, -20, 90)
    H.bench(B, m, -34, -28, 90)
    for k in range(3):
        x = 30 + k * 4.0
        H.cyl(B, (x, -40, 0), 0.18, 22.0 - 2 * abs(k - 1), m["steel"])
        B.cone((x, -40, 22.0 - 2 * abs(k - 1)), 0.35, 0.0, 0.5, m["yellow"], sides=12)
    B.box((34, -40, 0.3), (12, 3, 0.6), m["granite"])
    # 길 쪽: 연석, 횡단보도, 차선, 학교 앞 표지 (노란 어린이 보호구역 대신 학교 앞 글씨)
    B.box((0, 9.0, 0.12), (800, 0.5, 0.3), m["granite"])
    for k in range(9):
        B.box((-8 + k * 2.0, 22.0, -0.03), (1.1, 12.0, 0.03), m["line"])
    B.box((0, 35.0, -0.03), (800, 0.35, 0.03), m["yellow"])
    for x in range(-200, 201, 12):
        B.box((x, 47.0, -0.03), (6, 0.3, 0.03), m["line"])
    H.cyl(B, (-12, 8.0, 0), 0.1, 6.0, m["steel"])
    B.box((-12, 8.0, 6.4), (2.4, 0.1, 1.2), H.mat("hb_signbg", "#2a64c8", 0.4))
    H.build(B, 0.04)
    H.text("한빛중학교", (-7.5, 1.27, 4.6), 1.1, "#1f2a44", rot=(90, 0, 180)).data.body = "한\n빛\n중\n학\n교"
    H.text("학교 앞 천천히", (-12, 8.06, 6.4), 0.62, "#ffffff", rot=(90, 0, 180))
    # 본관 + 뒤 배경
    H.building(m, rng, -70, 70, -60.0, floors=4, face=1, banner=("꿈이 자라는", "한빛중학교"), scale=1.7)
    F = Batch("hb_g_far")
    H.sky_city(F, m, rng, y=-190)
    F.build()
    H.mountains(rng)
