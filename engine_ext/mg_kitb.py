# -*- coding: utf-8 -*-
"""32편 "1분 뒤가 보이는 안경" 세트B(긴 복도·복도 끝 계단) 공용 부품 + 룩 (engine_ext, 2026-12). 전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음).

완전 오리지널. 실제 학교나 작품 속 장소를 따르지 않음. 글씨·숫자·로고 없음.
render/ 에 복사해서 setlib/mg_hall·mg_stairs 가 import 한다. import 되면 LOOKS 에 룩을 등록한다 (22~31편 부품 재사용).

룩: mg_hall_day / mg_stairs_day (맑은 오후, 창으로 드는 햇살)
색: 크림 벽 + 이끼 초록 허리벽 + 꿀빛 나무. 붙는 부품은 0.06 이상 띄우거나 파묻음, 반투명 재질 없음 (유리는 뚫림이나 불투명한 옅은 색).
"""
import math

import gp_kitc as K
import sets as S
from dr_kitb import _Door as Shape
from gp_kitb import beam as _beam

M, glow, ball, cyl, loft, oval, rbox = K.M, K.glow, K.ball, K.cyl, K.loft, K.oval, K.rbox
SB, Batch, capsule, bev, cut, wall_open, window_frame = K.SB, K.Batch, K.capsule, K.bev, K.cut, K.wall_open, K.window_frame
planks, area, front_fill, pot_plant = K.K.planks, K.area, K.front_fill, K.pot_plant
_DOF = ((18.0, 0.0), (10.0, 2.5), (5.5, 5.0))
CREAM, MOSS, HONEY, GOLD, CORAL = "#f3e9d6", "#4e7a5a", "#c98d52", "#f6c445", "#e8663c"


def _day(**k):
    d = dict(exposure=0.08, sat=1.09, contrast=0.05, lift=(0.005, 0.003, 0.0), bloom=0.28, bloom_threshold=0.94, bloom_size=0.5, haze=None, dof=_DOF,
             ambient=dict(color="#dfe0e6", strength=0.62),
             sky=[(0.0, "#eef7f8"), (0.08, "#c8e8f6"), (0.3, "#84c6f0"), (0.8, "#4c9ae2")], clouds=[(0.5, "#e8f0f6"), (0.75, "#ffffff")])
    d.update(k)
    return d


S.LOOKS["mg_hall_day"] = _day(sun=dict(energy=3.4, elev=56.0, az=-78.0, color="#ffe6b8", angle=1.2))
S.LOOKS["mg_stairs_day"] = _day(sun=dict(energy=3.0, elev=31.0, az=-146.0, color="#ffe6b8", angle=1.2))


def mats():
    return dict(wall=M("mg_wall", CREAM, 0.92, spec=0.08), low=M("mg_low", "#6c9676", 0.85, spec=0.1), rail=M("mg_rail", "#d9a468", 0.6, spec=0.2),
                white=M("mg_white", "#fbf6ea", 0.7, spec=0.15), wood=M("mg_wood", HONEY, 0.62, spec=0.2), wood2=M("mg_wood2", "#a9713f", 0.7, spec=0.15),
                moss=M("mg_moss", MOSS, 0.8, spec=0.12), glass=M("mg_glass", "#bfe0ec", 0.4, spec=0.4), shine=M("mg_shine", "#eefafc", 0.4, spec=0.4),
                ceil=M("mg_ceil", "#eee6d8", 0.95, spec=0.05), base=M("mg_base", "#7a6350", 0.8, spec=0.1))


def class_door(x, y, s, m, slide=0.0):
    """교실 미닫이 두 짝: 초록 문틀, 꿀빛 문짝, 불투명한 옅은 유리에 빛줄 두 개, 위에 둥근 표지(별·나뭇잎 그림). s: 벽 쪽 부호."""
    F = Batch("mg_door")
    for q in (-1, 1):
        F.box((x - s * 0.02, y + q * 2.92, 3.75), (0.86, 0.44, 7.7), m["moss"])
    F.box((x - s * 0.02, y, 7.55), (0.96, 6.4, 0.5), m["moss"])
    F.box((x - s * 0.02, y, 0.06), (0.62, 5.5, 0.16), m["base"])
    bev(F.build(), 0.07)
    for q in (-1, 1):
        cy, dx = y + q * 1.36, 0.1 if q < 0 else 0.22
        rbox("mg_leaf", (x - s * dx, cy, 3.72), (0.26, 2.84, 7.2), m["wood"], bevel=0.08)
        rbox("mg_lglass", (x - s * (dx + 0.12), cy, 5.05), (0.18, 1.86, 2.7), m["white"], bevel=0.06)
        rbox("mg_lgl2", (x - s * (dx + 0.18), cy, 5.05), (0.2, 1.42, 2.26), m["glass"], bevel=0.05)
        B = Batch("mg_lsh")
        for k, w in ((-0.12, 0.2), (0.24, 0.12)):
            _beam(B, (x - s * (dx + 0.27), cy + k - 0.26, 4.35), (x - s * (dx + 0.27), cy + k + 0.26, 5.75), 0.06, w, m["shine"])
        if B.parts:
            B.build(shadows=False)
        rbox("mg_lpan", (x - s * (dx + 0.12), cy, 1.7), (0.16, 1.86, 2.3), m["rail"], bevel=0.06)
        rbox("mg_lhd", (x - s * (dx + 0.2), cy - q * 1.12, 3.5), (0.2, 0.24, 1.0), m["base"], bevel=0.07)


def notice(x, y, z, s, w, h, k, m, rng):
    """게시판: 굵은 나무 틀, 이끼빛 판, 큼직한 색종이 그림 (글씨 없음: 산과 해, 꽃, 별, 물결 띠)."""
    pal = ("#f6c445", "#e8785a", "#7fb8dc", "#f2b8b0", "#fff4dc", "#8cc08a", "#b79ad8")
    P = [M("mg_pp%d" % i, c, 0.92, spec=0.04) for i, c in enumerate(pal)]
    rbox("mg_bd", (x - s * 0.06, y, z), (0.36, w, h), m["rail"], bevel=0.1)
    rbox("mg_bd2", (x - s * 0.16, y, z), (0.28, w - 0.5, h - 0.5), M("mg_felt%d" % (k % 2), ("#5e8a68", "#c79a72")[k % 2], 0.95, spec=0.03), bevel=0.04)
    d = Shape()

    def sheet(u, v, a, b, c, t=0.0):                                                                         # 종이 한 장 (살짝 기울임)
        ct, st = math.cos(t), math.sin(t)
        d.prism([(u + p * ct - q * st, v + p * st + q * ct) for p, q in ((-a, -b), (a, -b), (a, b), (-a, b))], 0.0, 0.1, P[c], bevel=0.03)

    def disc(u, v, r, c, y0=0.06, y1=0.18, n=28, r2=None):
        n2 = n if r2 is None else 10
        d.prism([(u + (r if (r2 is None or i % 2 == 0) else r2) * math.cos(2 * math.pi * i / n2 + 1.571), v + (r if (r2 is None or i % 2 == 0) else r2) * math.sin(2 * math.pi * i / n2 + 1.571)) for i in range(n2)], y0, y1, P[c], bevel=0.03)
    n = max(3, int((w - 0.8) / 1.75))
    for i in range(n):
        u, v, t = (i - (n - 1) / 2) * (w - 0.7) / n, (0.1, -0.12)[i % 2], (0.05, -0.06, 0.03)[(i + k) % 3]
        c = (k * 2 + i * 3) % 7
        a, b = 0.68, min(0.86, h / 2 - 0.55)
        sheet(u, v, a, b, 4 if c in (0, 3, 6) else c, t)
        g = (i + k) % 4
        if g == 0:                                                                                           # 산과 해
            d.prism([(u - 0.5, v - 0.5), (u + 0.5, v - 0.5), (u + 0.14, v + 0.12), (u - 0.02, v - 0.1), (u - 0.2, v + 0.22)], 0.06, 0.18, P[5 if c != 5 else 1], bevel=0.03)
            disc(u + 0.3, v + 0.4, 0.2, 0)
        elif g == 1:                                                                                         # 꽃
            for j in range(5):
                disc(u + 0.27 * math.cos(1.257 * j + 1.571), v + 0.27 * math.sin(1.257 * j + 1.571), 0.2, 3 if c != 3 else 1, 0.06, 0.18 + 0.045 * (j % 2), 18)
            disc(u, v, 0.18, 0, 0.1, 0.3, 18)
        elif g == 2:                                                                                         # 별
            disc(u, v, 0.48, 0 if c in (1, 2, 5) else 1, 0.06, 0.18, 10, 0.22)
        else:                                                                                                # 큰 물방울 셋
            for j, (p, q, r) in enumerate(((-0.24, -0.25, 0.24), (0.26, 0.0, 0.2), (-0.12, 0.36, 0.18))):
                disc(u + p, v + q, r, (2, 6, 1)[(j + (c == 2)) % 3], 0.06, 0.18, 20)
    ob = S._link(__import__("bpy").data.objects.new("mg_papers", d.done("mg_papers")))
    ob.location, ob.rotation_euler = (x - s * 0.3, y, z), (0.0, 0.0, s * math.pi / 2)                      # +y(앞) 이 방 안쪽을 보게


def garland(y, x0, x1, z, sag, n=9):
    """축제 준비: 천장에 가로로 늘어진 굵은 색 삼각 깃발 줄."""
    import bpy
    d = Shape()
    c = [M("mg_flag%d" % i, q, 0.92, spec=0.04) for i, q in enumerate((GOLD, CORAL, "#6aa67a", "#7fb8dc", "#fff4dc"))]
    f = lambda t: z - sag * 4 * t * (1 - t)                                                                 # noqa: E731
    w = (x1 - x0) / n
    for i in range(n):
        t0, t1 = (i + 0.08) / n, (i + 0.92) / n
        a, b = (x0 + t0 * n * w, f(t0) + 0.04), (x0 + t1 * n * w, f(t1) + 0.04)
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 1.15)
        d.prism([m, b, a], -0.06, 0.06, c[i % 5], bevel=0.03)
    ob = S._link(bpy.data.objects.new("mg_garland_set", d.done("mg_garland_set")))
    ob.location, ob.visible_shadow = (0.0, y, 0.0), False
    G = SB("mg_gline")
    for i in range(18):
        a, b = i / 18, (i + 1) / 18
        capsule(G, (x0 + (x1 - x0) * a, y, f(a) + 0.06), (x0 + (x1 - x0) * b, y, f(b) + 0.06), 0.1, M("mg_line", "#fff8ea", 0.9, spec=0.05), 12)
    G.build(shadows=False)


def trees(name, spots, shadows=False):
    """창밖 둥근 나무."""
    G = SB(name)
    ms = [M("mg_tree%d" % i, c, 0.95, spec=0.05) for i, c in enumerate(("#6fb05e", "#86c070", "#5c9c58"))]
    for i, (x, y, z, r) in enumerate(spots):
        m = ms[i % 3]
        ball(G, (x, y, z), r, r, r * 0.92, m, 30, 16)
        ball(G, (x + 0.5 * r, y + 0.62 * r, z - 0.32 * r), r * 0.7, r * 0.7, r * 0.64, m, 26, 14)
        ball(G, (x - 0.4 * r, y - 0.7 * r, z - 0.26 * r), r * 0.66, r * 0.66, r * 0.6, m, 26, 14)
    G.build(shadows=shadows)


def back_fill(color, energy):
    """반대 샷(+y 를 볼 때)에서 얼굴이 어둡지 않게: -y 쪽에서 오는 그림자 없는 약한 빛."""
    ob = S.sun(energy, 14.0, 180.0, color, 20.0, False)
    ob.data.specular_factor = 0.0
    return ob


def top_key(color, energy, elev=62.0, az=22.0, angle=6.0):
    """인물 발밑 그림자용 위쪽 빛. 지금까지 놓인 세트 물건은 이 빛을 가리지 않고(그림자 연결에서 제외),
    나중에 들어오는 인물과 소품만 그림자를 만든다. build() 의 맨 끝에서 부를 것."""
    import bpy
    ob = S.sun(energy, elev, az, color, angle, True)
    ob.data.specular_factor = 0.0
    col = bpy.data.collections.new("mg_noblock")
    for o in list(bpy.context.scene.objects):
        if o.type == "MESH":
            col.objects.link(o)
    for c in col.collection_objects:
        c.light_linking.link_state = "EXCLUDE"
    ob.light_linking.blocker_collection = col
    return ob
