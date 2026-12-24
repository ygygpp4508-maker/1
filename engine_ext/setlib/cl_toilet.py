"""cl_toilet: 22편 헌터 협회 화장실, 결말 개그 (engine_ext 2026-12, 전부 직접 모델링).

배치 (x 오른쪽 +, y 카메라 쪽 +, 바닥 z=0, 캐릭터 키 약 5)
- 바닥 [-14..14, -10..10], 뒤 벽 안쪽 면 y=-9.5, 옆 벽 x=±14, 앞 벽 y=10, 천장 11. 타일 한 칸 2.5 (무늬는 재질 안).
- 변기 6개: x = -10,-6,-2,2,6,10. 물통 y -9.4..-8.1, 변기 앞 끝 y=-5.1, 앉는 테 윗면 z 1.72, 구멍 중심 y=-6.55. 뚜껑은 열려 있음.
  무릎 꿇고 닦는 자리: (변기 x, -3.6), -y 를 봄.
- 세면대: 오른쪽 벽, y -2..7, 윗면 2.9, 세면기 3개 (y -0.5, 2.5, 5.5), 거울(불투명 하늘빛 판). 왼쪽 벽 높은 창 2개.
룩: cl_toilet. 카메라가 벽 밖이면 그 벽과 붙은 것이 숨는다.
"""
import math
import random

import cl_kit as C
import sets as S

X, Y0, Y1, CEIL = 14.0, -9.5, 10.0, 11.0


def toilet(B, H, x):
    """둥글고 통통한 변기 (오리지널). B: 매끈, H: 각진 부품."""
    por = C.M("cl_por", "#fbfcfe", 0.18, spec=0.55)
    seat = C.M("cl_seat", "#eef3f8", 0.28, spec=0.5)
    cy = -6.6
    O = lambda ry, rx, z, dy=0.0: C.oval(x, cy + dy, z, rx, ry, 40, 2.3)      # noqa: E731
    C.loft(B, [O(1.0, 0.72, -0.05, -0.45), O(0.98, 0.7, 0.2, -0.45), O(0.86, 0.58, 0.55, -0.4), O(1.05, 0.78, 0.95, -0.15), O(1.36, 1.02, 1.35),
               O(1.42, 1.06, 1.52), O(1.36, 1.0, 1.58), O(0.98, 0.7, 1.58, 0.05), O(0.86, 0.6, 1.3, 0.05), O(0.5, 0.36, 0.95, 0.0), O(0.05, 0.05, 0.9)], por, True, True)
    C.loft(B, [O(0.72, 0.5, 1.12, 0.03), O(0.05, 0.05, 1.13, 0.03)], C.M("cl_water", "#8fd4f0", 0.1, spec=0.6), False, True)      # 물 (불투명)
    C.loft(B, [O(ry, rx, z, 0.03) for ry, rx, z in ((1.0, 0.72, 1.54), (1.48, 1.12, 1.54), (1.53, 1.16, 1.63), (1.46, 1.1, 1.72), (1.02, 0.74, 1.72), (0.97, 0.69, 1.64), (1.0, 0.72, 1.54))], seat, False, False)
    lid = []                                                                 # 열린 뚜껑: 물통 앞에 비스듬히 선 타원 판
    for (k, d) in ((0.94, 0.0), (1.0, 0.05), (1.0, 0.13), (0.94, 0.18)):
        lid.append([(px, -7.78 + d - 0.12 * (pz - 1.7), pz) for px, pz in
                    ((x + 1.12 * k * (p[0]), 3.02 + 1.34 * k * p[1]) for p in ((q[0], q[1]) for q in C.oval(0, 0, 0, 1.0, 1.0, 40, 2.3)))])
    C.loft(B, [list(reversed(r)) for r in lid], seat, True, True)
    C.rbox("cl_tank", (x, -8.78, 2.85), (2.5, 1.3, 2.5), por, bevel=0.2)
    C.rbox("cl_tanklid", (x, -8.76, 4.2), (2.75, 1.5, 0.34), por, bevel=0.13)
    C.rbox("cl_tankneck", (x, -8.3, 1.1), (1.3, 1.6, 1.5), por, bevel=0.2)
    C.cyl(H, (x, -8.76, 4.3), (0, 0, 1), 0.3, 0.2, C.M("cl_chrome", "#a8c0d0", 0.25, spec=0.7), sides=24)


def build(rng, lk):
    rng = random.Random(2204)
    t1, t2, gr = "#8fd0ee", "#a2daf3", "#f4fafd"
    wxz = C.tile_mat("cl_tl_xz", t1, t2, gr, 2.5, "xz", off=(1.25, 0.6))
    wyz = C.tile_mat("cl_tl_yz", t1, t2, gr, 2.5, "yz", off=(0.0, 0.6))
    white = C.M("cl_tl_white", "#f6f9fb", 0.6)
    band = C.M("cl_tl_band", "#3f9cc8", 0.4)
    chrome = C.M("cl_chrome", "#a8c0d0", 0.25, spec=0.7)
    F = C.Batch("cl_tl_floor")
    F.box((0.0, 0.0, -0.5), (30.0, 22.0, 1.0), C.tile_mat("cl_tl_xy", "#d9e6ec", "#c3d9e4", "#a4c0ce", 2.5, "xy", off=(1.25, 0.0), rough=0.28))
    F.build()

    def wall(name, axis, pos, n, w):
        """타일 벽 (z 0..8.1) + 파란 띠 + 흰 윗벽. n: 안쪽 방향."""
        B = C.Batch(name)

        def put(out, z, h, m, wd=w):
            t = 1.0 + out
            c = pos - n * (1.0 - out) / 2
            B.box((0.0, c, z) if axis == "x" else (c, 0.25, z), (wd, t, h) if axis == "x" else (t, wd, h), m)
        put(0.0, 3.95, 8.3, wxz if axis == "x" else wyz)
        put(0.0, 9.65, 3.1, white)
        put(0.12, 8.1, 0.6, band, w - 0.3)
        put(0.12, 0.25, 0.7, band, w - 0.3)
        return B
    # ---------------- 뒤 벽 + 변기 6개
    before = set(C.bpy.data.objects)
    B = wall("cl_tl_back", "x", Y0, 1, 30.0)
    obs = B.build()
    T, Hd = C.SB("cl_toilets"), C.Batch("cl_toilet_hw")
    for x in (-10.0, -6.0, -2.0, 2.0, 6.0, 10.0):
        toilet(T, Hd, x)
    T.build()
    Hd.build()
    S.cutaway([o for o in C.bpy.data.objects if o not in before], (0.0, Y0 + 0.3, 0.0), (0.0, 1.0, 0.0))
    # ---------------- 오른쪽 벽 + 세면대
    before = set(C.bpy.data.objects)
    wall("cl_tl_right", "y", X, -1, 19.4).build()
    B = C.Batch("cl_tl_sink")
    B.box((12.9, 2.5, 1.35), (1.9, 8.6, 2.5), band)
    B.box((12.75, 2.5, 2.74), (2.6, 9.2, 0.32), white)
    for y in (-0.5, 2.5, 5.5):
        C.rbox("cl_mirror_f", (13.95, y, 5.9), (0.4, 2.7, 3.6), white, bevel=0.12)
        C.rbox("cl_mirror", (13.86, y, 5.9), (0.4, 2.2, 3.1), C.M("cl_mirror_m", "#d6eefa", 0.12, spec=0.7), bevel=0.05)
        C.cyl(B, (13.6, y, 2.8), (0, 0, 1), 0.13, 1.1, chrome, sides=14)
        C.cyl(B, (13.68, y, 3.82), (-1, 0, -0.12), 0.12, 0.85, chrome, sides=14)
    B.build()
    N = C.SB("cl_tl_basin")
    for y in (-0.5, 2.5, 5.5):
        C.loft(N, [C.oval(12.6, y, z, rx, ry, 36, 2.4) for rx, ry, z in ((0.85, 1.05, 2.8), (1.0, 1.2, 3.12), (0.92, 1.12, 3.2), (0.82, 1.02, 3.12), (0.6, 0.8, 2.96), (0.04, 0.04, 2.94))],
               C.M("cl_por", "#fbfcfe", 0.18, spec=0.55), True, True)
    N.build()
    C.rbox("cl_soap", (12.3, 4.0, 3.3), (0.5, 0.5, 0.8), C.M("cl_soap", "#f2b84a", 0.4), bevel=0.12)
    S.cutaway([o for o in C.bpy.data.objects if o not in before], (X - 0.5, 0.0, 0.0), (-1.0, 0.0, 0.0))
    # ---------------- 왼쪽 벽 (높은 창 2개는 밝은 불투명 판)
    before = set(C.bpy.data.objects)
    wall("cl_tl_left", "y", -X, 1, 19.4).build()
    for y in (-3.5, 3.5):
        C.rbox("cl_win_f", (-13.95, y, 6.2), (0.5, 4.4, 2.9), white, bevel=0.1)
        C.rbox("cl_win", (-13.85, y, 6.2), (0.5, 3.8, 2.3), C.glow("#e4f6ff", 1.3), bevel=0.04)
    S.cutaway([o for o in C.bpy.data.objects if o not in before], (-X + 0.5, 0.0, 0.0), (1.0, 0.0, 0.0))
    # ---------------- 앞 벽 (문)
    B = wall("cl_tl_front", "x", Y1, -1, 30.0)
    B.box((-6.0, Y1 - 0.2, 3.7), (4.4, 0.6, 7.5), white)
    B.box((-6.0, Y1 - 0.3, 3.5), (3.6, 0.6, 7.0), band)
    C.cyl(B, (-4.7, Y1 - 0.5, 3.5), (0, -1, 0), 0.24, 0.4, chrome, sides=18)
    S.cutaway(B.build(), (0.0, Y1 - 0.8, 0.0), (0.0, -1.0, 0.0))
    # ---------------- 천장 + 넓은 조명 판
    B = C.Batch("cl_tl_ceil")
    B.box((0.0, 0.25, CEIL + 0.5), (30.0, 21.4, 1.0), C.M("cl_tl_ceilm", "#f8fafb", 0.9))
    for x in (-8.0, 0.0, 8.0):
        B.box((x, 0.0, CEIL - 0.1), (4.6, 7.0, 0.4), white)
        B.box((x, 0.0, CEIL - 0.18), (4.0, 6.4, 0.4), C.glow("#f8fcff", 2.0))
    S.cutaway(B.build(), (0.0, 0.0, CEIL - 0.6), (0.0, 0.0, -1.0))
    # ---------------- 빛 (주 조명만 그림자)
    key = C.area((-3.0, 4.0, 10.4), "#fff8ec", 520.0, size=6.0, rot=(math.radians(-18), 0.0, 0.0))
    key.data.use_shadow = True
    C.area((0.0, 9.0, 6.0), "#eef8ff", 170.0, size=10.0, rot=(math.radians(82), 0.0, math.radians(180)))
    C.light((0.0, -4.0, 8.0), "#ffffff", 90.0, 2.0)
