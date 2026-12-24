# -*- coding: utf-8 -*-
"""dr_ice: 23편 남극 (engine_ext 2026-12, 전부 직접 모델링, 글씨·국기 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0)
- 눈밭 [-34..34, -40..24] 는 걷는 바닥 (가운데 [-12..12,-14..16] 완전히 평평 z=0), 그 밖은 낮은 눈 둔덕, 멀리 지평선까지 눈.
- 푸른 얼음판은 눈밭 재질 안의 색 (두께 0, 가장자리 부드러움): 가운데 앞 (3,5), 오른쪽 (-17,-9), 뒤 (4,-24).
- 빨간 기지: 가운데 (16,-18), 굵은 다리 위 컨테이너 2칸 (x 9.5..23, 앞 면 y=-15.2), 노란 창, 문 앞 계단. 룩 dr_ice_storm 에서는 창·등이 빛남.
- 큰 빙산 4개: y -70..-120. 문 소품 자리: (0,-8,0) 을 추천.
룩: dr_ice_day, dr_ice_storm (눈송이는 소품 dr_snow).
"""
import math
import random

import cl_kit as C
import dr_kita as D
import sets as S

PATCH = ((3.0, 5.0, 7.5, 4.0), (-17.0, -9.0, 8.0, 5.0), (4.0, -24.0, 12.0, 5.0), (24.0, 6.0, 7.0, 4.5), (-22.0, 12.0, 6.0, 4.0))


def snow_mat(storm):
    def make(name):
        n = D.Nodes(name, 0.75, 0.25)
        col = n.blotch("#eef5fb" if not storm else "#e4eefa", "#dfecf8" if not storm else "#d2e2f4", 0.06)
        nz = n.nt.nodes.new("ShaderNodeTexNoise")                       # 얼음판 가장자리를 구불구불하게 (큰 굴곡만)
        nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 0.22, 0.5
        n.nt.links.new(n.pos, nz.inputs["Vector"])
        wob = n.math("MULTIPLY", n.math("SUBTRACT", nz.outputs["Fac"], 0.5), 1.1)
        best = None
        for (cx, cy, rx, ry) in PATCH:
            dx, dy = n.math("DIVIDE", n.math("SUBTRACT", n.x, cx), rx), n.math("DIVIDE", n.math("SUBTRACT", n.y, cy), ry)
            r = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", dx, dx), n.math("MULTIPLY", dy, dy)))
            best = r if best is None else n.math("MINIMUM", best, r)
        r = n.math("ADD", best, wob)

        def step(edge, soft):
            mr = n.nt.nodes.new("ShaderNodeMapRange")
            mr.interpolation_type = "SMOOTHSTEP"
            mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = edge, edge - soft
            n.nt.links.new(r, mr.inputs["Value"])
            return mr.outputs["Result"]
        ice = step(1.0, 0.1)
        col = n.mix(ice, col, "#bfe4f5")
        col = n.mix(step(0.8, 0.45), col, "#98d0ee")
        rough = n.math("SUBTRACT", 0.8, n.math("MULTIPLY", ice, 0.45))
        n.nt.links.new(rough, n.b.inputs["Roughness"])
        return n.done(col)
    return make


def height(mounds):
    def fn(x, y):
        h = 0.0
        for (cx, cy, rx, ry, a) in mounds:
            d = math.hypot((x - cx) / rx, (y - cy) / ry)
            if d < 1.0:
                h = D.smax(h, a * (0.5 + 0.5 * math.cos(math.pi * d)), 0.8)
        k = D.ss((max(abs(x) - 12.0, y - 16.0, -14.0 - y)) / 5.0)          # 가운데는 완전히 평평
        return h * k
    return fn


def berg(B, cx, cy, r, h, rng, mats, lean=0.0, peaks=1):
    """각진 큰 빙산: 옆면은 푸른 기, 윗면은 흰 눈 모자."""
    n = 9
    ph = [rng.uniform(0.82, 1.18) for _ in range(n)]

    def ring(k, z, dx=0.0):
        return [(cx + dx + k * r * ph[i] * math.cos(2 * math.pi * i / n), cy + k * r * 0.7 * ph[(i + 3) % n] * math.sin(2 * math.pi * i / n),
                 z * (1.0 + (0.0 if z < 1 else 0.13 * math.sin(i * 2.3 + ph[0] * 9)))) for i in range(n)]
    C.loft(B, [ring(1.12, -1.5), ring(1.0, h * 0.1), ring(0.94, h * 0.2)], mats[2], False, False)
    C.loft(B, [ring(0.94, h * 0.2), ring(0.84, h * 0.48, lean * 0.4), ring(0.62, h * 0.78, lean)], mats[1], False, False)
    C.loft(B, [ring(0.66, h * 0.76, lean), ring(0.5, h * 0.93, lean * 1.2), ring(0.18, h, lean * 1.3)], mats[0], True, True)


def base(storm):
    red, red2 = D.M("dr_ib_red", "#d8453c", 0.5), D.M("dr_ib_red2", "#b8352f", 0.55)
    dark, white = D.M("dr_ib_dark", "#3a4450", 0.5), D.M("dr_ib_white", "#f4f8fb", 0.7)
    win = D.glow("#ffd36a", 3.2 if storm else 1.25)
    snow = D.M("dr_ib_snow", "#f2f8fd", 0.8, spec=0.2)

    def module(x0, x1, y0, y1, z0, z1):
        cx, cy, w, d = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
        C.rbox("dr_ib", (cx, cy, (z0 + z1) / 2), (w, d, z1 - z0), red, bevel=0.22, seg=4)
        for x in (x0 + 0.5, x1 - 0.5):                                # 굵은 세로 테
            C.rbox("dr_ibr", (x, cy, (z0 + z1) / 2), (0.55, d + 0.28, z1 - z0 + 0.28), red2, bevel=0.12)
        C.rbox("dr_ibs", (cx, cy, z1 + 0.22), (w - 1.7, d - 0.3, 0.62), snow, bevel=0.28, seg=4)
        for x in (x0 + 1.2, x1 - 1.2):
            for y in (y0 + 0.8, y1 - 0.8):
                B.box((x, y, z0 / 2 - 0.1), (0.6, 0.6, z0 + 0.4), dark)

    B = C.Batch("dr_ib_part")
    module(9.6, 17.4, -20.4, -15.4, 1.4, 6.2)
    module(17.9, 23.4, -21.6, -16.6, 1.4, 5.4)
    B.box((17.65, -18.6, 3.2), (1.2, 2.6, 2.8), dark)                      # 이음 통로
    for x in (11.7, 15.6):
        C.rbox("dr_ibwf", (x, -15.36, 4.2), (1.9, 0.36, 1.7), white, bevel=0.1)
        C.rbox("dr_ibw", (x, -15.26, 4.2), (1.45, 0.36, 1.25), win, bevel=0.06)
    C.rbox("dr_ibwf", (21.4, -16.56, 3.7), (2.1, 0.36, 1.6), white, bevel=0.1)
    C.rbox("dr_ibw", (21.4, -16.46, 3.7), (1.65, 0.36, 1.15), win, bevel=0.06)
    C.rbox("dr_ibwf", (9.62, -17.9, 4.2), (0.36, 1.9, 1.7), white, bevel=0.1)     # 가운데 무대 쪽 창
    C.rbox("dr_ibw", (9.52, -17.9, 4.2), (0.36, 1.45, 1.25), win, bevel=0.06)
    C.rbox("dr_ibd", (13.65, -15.34, 3.35), (1.5, 0.36, 3.3), white, bevel=0.1)   # 문
    for k in range(3):
        B.box((13.65, -14.75 + k * 0.7, 1.32 - 0.5 * k - 0.35), (2.0, 0.66, 0.9), dark)
    G = D.SB("dr_ib_round")
    D.ball(G, (14.05, -15.08, 3.3), 0.13, 0.13, 0.13, D.M("dr_ib_gold", "#e4b94e", 0.35), 14, 8)
    D.cyl(G, (21.0, -19.4, 5.4), (0, 0, 1), 0.2, 4.2, dark, sides=14)      # 굵은 안테나 + 둥근 접시
    D.ball(G, (21.0, -19.4, 9.7), 0.42, 0.42, 0.42, D.glow("#ff7a50", 3.0) if storm else D.M("dr_ib_tip", "#f28a3c", 0.4), 18, 10)
    D.cyl(G, (11.6, -18.6, 6.4), (0, 0, 1), 0.2, 1.6, dark, sides=14)
    D.cyl(G, (11.6, -18.5, 8.2), (0.25, 0.8, 0.55), 0.35, 0.75, white, sides=36, r1=1.35)
    G.build()
    B.build()


def build(rng, lk):
    rng = random.Random(2303)
    storm = lk.get("ice") == "storm"
    m = D.cached("dr_ice_snow" + ("_s" if storm else ""), snow_mat(storm))
    far = D.M("dr_ice_far" + ("_s" if storm else ""), "#e6f0f9" if not storm else "#dbe8f7", 0.85, spec=0.2)
    S.plane("dr_ice_farp", -1600, -1600, 1600, 1600, -0.7, far)
    mounds = [(-24, -20, 13, 8, 2.6), (-32, 2, 12, 14, 3.2), (33, -6, 12, 12, 2.8), (27, -34, 16, 9, 3.2), (-9, -38, 17, 8, 2.4),
              (-38, -36, 18, 12, 4.4), (30, 18, 12, 9, 2.2), (-26, 24, 13, 8, 2.0), (9, 30, 17, 8, 1.6), (48, -26, 16, 18, 4.6),
              (12, -50, 20, 9, 3.0), (-52, -8, 15, 22, 5.0), (-20, -58, 24, 11, 3.8), (52, 12, 15, 20, 4.2), (40, -58, 24, 12, 4.4)]
    D.terrain("dr_ice_ground", height(mounds), -80, 80, -84, 56, 1.25, m)
    # ---------------- 빙산
    B = C.Batch("dr_berg")
    mats = [D.M("dr_bg0", "#f4f9fd", 0.7), D.M("dr_bg1", "#b4dcf2", 0.55), D.M("dr_bg2", "#7fc0e6", 0.5)]
    berg(B, -30.0, -88.0, 21.0, 27.0, rng, mats, 3.0)
    berg(B, -58.0, -104.0, 20.0, 19.0, rng, mats, -2.0)
    berg(B, 14.0, -112.0, 19.0, 21.0, rng, mats, -3.0)
    berg(B, 52.0, -96.0, 23.0, 32.0, rng, mats, 2.0)
    B.build()
    # ---------------- 둥근 눈덩이·얼음 바위 (가운데는 비움)
    G = D.SB("dr_ice_lumps")
    sn = D.M("dr_ib_snow", "#f2f8fd", 0.8, spec=0.2)
    for (x, y, r) in ((-13.5, -15.5, 1.3), (-15.6, -14.6, 0.9), (15.0, 7.5, 1.1), (-16.5, 5.5, 1.2), (-18.4, 6.4, 0.8), (18.0, -9.0, 1.0)):
        D.ball(G, (x, y, 0.1), r * 1.3, r * 1.1, r * 0.85, sn, 28, 15)
    G.build()
    B = C.Batch("dr_ice_shards")
    for (x, y, s) in ((-20.0, -17.0, 1.5), (-13.2, -20.5, 1.0), (24.5, -8.5, 1.3)):
        for k, (dx, dy, h, r) in enumerate(((0, 0, 3.0, 0.9), (1.2, 0.3, 1.9, 0.7), (-1.0, 0.5, 1.5, 0.65))):
            D.cyl(B, (x + dx * s, y + dy * s, -0.4), (0.1 * (k - 1), 0.06, 1.0), r * s, h * s, mats[1 if k else 2], sides=6, r1=r * s * 0.35)
    B.build()
    base(storm)
    # ---------------- 빛
    if storm:
        for (x, y) in ((11.7, -13.6), (15.6, -13.6), (21.4, -14.8)):
            D.light((x, y, 4.0), "#ffc860", 260.0, 0.8)
        D.area((0.0, 22.0, 11.0), "#dce8ff", 1700.0, size=20.0, rot=(math.radians(64), 0.0, math.radians(180)))
        D.area((0.0, -26.0, 16.0), "#7cb0ff", 1500.0, size=18.0, rot=(math.radians(52), 0.0, 0.0))
