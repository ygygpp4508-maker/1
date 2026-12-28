# -*- coding: utf-8 -*-
"""39편 "방패만 100개 든 기사" 세트A(돌다리) 공용 부품 + 룩 (engine_ext, 2026-12).
전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음). 완전 오리지널, 글씨·문장·실제 건물 없음.

render/ 에 복사해서 setlib/sd_bridge 가 import 한다. import 되면 LOOKS 에 룩을 등록한다. (29편 yg_kita, 31편 kw_kita, 36편 fk_kita·fk_kitc 필요)
룩: sd_bridge_day sd_bridge_eve sd_bridge_night sd_bridge_storm sd_bridge_dawn sd_bridge_morn
움직임(폭포·깃발·모닥불 빛)은 프레임 식 드라이버, 48프레임 반복. storm 은 고정 조명.
반짝임 방지: 붙는 부품은 0.06 이상 띄우거나 파묻음. 가는 선·작은 점·반투명 재질 없음.
"""
import math

import fk_kita as A
import fk_kitc as F
import sets as S
import yg_kita as Y

K, W, D = F.K, F.W, F.D
M, glow, SB, Batch, drive, plate, ss = K.M, K.glow, K.SB, K.Batch, K.drive, A.plate, K.ss

_DOF = ((18.0, 0.0), (10.0, 2.5), (5.5, 5.0))


def _look(name, sky, clouds, **kw):
    lk = dict(exposure=0.02, sat=1.1, contrast=0.05, lift=(0.004, 0.002, 0.002), bloom=0.24, bloom_threshold=0.94, bloom_size=0.5, dof=_DOF)
    lk.update(kw, sky=sky, clouds=clouds, sd=name)
    S.LOOKS["sd_bridge_" + name] = lk


_look("day", [(-0.2, "#e6f5fa"), (0.0, "#def2fa"), (0.1, "#b2dff7"), (0.35, "#70baf0"), (1.0, "#4292e0")], [(0.58, "#dcedf8"), (0.82, "#f6fbfd")],
      haze=dict(color="#cfe6f2", start=45.0, scale=190.0, max=0.7), sun=dict(energy=2.5, elev=47.0, az=-34.0, color="#fff0d6", angle=2.5),
      ambient=dict(color="#b8ceee", strength=0.7))
_look("morn", [(-0.2, "#fdf4e0"), (0.0, "#fbf3e0"), (0.1, "#d8ecee"), (0.35, "#98d0ee"), (1.0, "#66b0e6")], [(0.6, "#f6ecdc"), (0.85, "#fffaf0")],
      exposure=0.04, haze=dict(color="#e8ecdf", start=58.0, scale=190.0, max=0.72), sun=dict(energy=2.65, elev=31.0, az=38.0, color="#ffe8bc", angle=3.0),
      ambient=dict(color="#bccdea", strength=0.74))
_look("eve", [(-0.2, "#ffd9a8"), (0.0, "#ffcf9c"), (0.1, "#fbb488"), (0.3, "#f09c7c"), (0.6, "#cc8c94"), (1.0, "#8c80ac")], [(0.55, "#f0a48c"), (0.8, "#ffd0a4")],
      exposure=0.06, bloom=0.32, lift=(0.008, 0.002, 0.004), haze=dict(color="#f2b894", start=42.0, scale=170.0, max=0.7),
      sun=dict(energy=2.3, elev=26.0, az=-46.0, color="#ffbe80", angle=4.0), ambient=dict(color="#c6a8ae", strength=0.7))
_look("night", [(-0.2, "#5a4c94"), (0.0, "#51468e"), (0.12, "#3b3678"), (0.4, "#26265c"), (1.0, "#161a40")], [(0.55, "#37346e"), (0.8, "#4c4684")],
      exposure=0.24, sat=1.08, contrast=0.06, lift=(0.004, 0.001, 0.016), bloom=0.42, bloom_threshold=0.86, bloom_size=0.6, night=True, no_stars=True, lights=1.0,
      haze=dict(color="#443f7e", start=35.0, scale=130.0, max=0.78), sun=dict(energy=1.05, elev=48.0, az=36.0, color="#b8c4ff", angle=5.0),
      ambient=dict(color="#6a68b0", strength=0.56))
_look("storm", [(-0.2, "#e08a5c"), (0.0, "#c87a5c"), (0.1, "#8a5f66"), (0.3, "#575060"), (0.6, "#413f50"), (1.0, "#33333f")], [(0.4, "#4a4654"), (0.7, "#7c6468")],
      exposure=0.14, sat=1.06, contrast=0.07, lift=(0.008, 0.002, 0.008), bloom=0.34, bloom_threshold=0.9, bloom_size=0.6, no_stars=True, lights=1.0,
      haze=dict(color="#7c626c", start=38.0, scale=140.0, max=0.74), sun=dict(energy=1.7, elev=34.0, az=-40.0, color="#ffb27c", angle=7.0),
      ambient=dict(color="#8a86a8", strength=0.68))
_look("dawn", [(-0.2, "#ffe6c0"), (0.0, "#ffdcb8"), (0.1, "#ffc2b4"), (0.3, "#eab0cc"), (0.6, "#b9a8dc"), (1.0, "#8c9ad6")], [(0.55, "#fbbcc0"), (0.8, "#ffe4c8")],
      exposure=0.07, bloom=0.36, bloom_threshold=0.9, bloom_size=0.62, lift=(0.008, 0.003, 0.008), haze=dict(color="#fbd0c4", start=36.0, scale=150.0, max=0.74),
      sun=dict(energy=2.3, elev=22.0, az=42.0, color="#ffcf9a", angle=4.0), ambient=dict(color="#c4b0e0", strength=0.76))

STONE, STONE2, CREAM, BRASS, RED, SUNF, NAVY, MUST = "#cdbfa6", "#b7aa95", "#efe0c0", "#c9984a", "#e2603c", "#ffc53a", "#33457a", "#d0a13c"


def P(color, rough=0.85, spec=0.12):
    return M("sd_" + color[1:] + ("" if rough == 0.85 else "_%d" % round(rough * 100)), color, rough, spec=spec)


def brass():
    return P(BRASS, 0.42, 0.5)


def iron():
    return P("#5c5f6a", 0.5, 0.4)


def arch_pts(w, h, n=18):
    """아치 (u, z): 바닥 z 0, 폭 w, 전체 높이 h. 바깥에서 봐서 반시계."""
    r = w / 2
    return [(r, 0.0)] + [(r * math.cos(math.pi * i / n), h - r + r * math.sin(math.pi * i / n)) for i in range(n + 1)] + [(-r, 0.0)]


def on_round(B, cx, cy, R, az, z, pts, n0, n1, m):
    """둥근 벽에 붙는 판. az 0 = +y, + 는 +x 쪽. pts = (u, z)."""
    a = math.radians(az)
    d, t = (math.sin(a), math.cos(a)), (math.cos(a), -math.sin(a))
    K.loft(B, [[(cx + d[0] * (R + n) + t[0] * u, cy + d[1] * (R + n) + t[1] * u, z + v) for u, v in pts][::-1] for n in (n0, n1)], m)


def cone_roof(B, x, y, z, r, h, m, layers=3):
    """처마가 살짝 들린 고깔지붕, 층층이."""
    for i in range(layers):
        t0, t1 = i / layers, (i + 1) / layers + (0.1 if i < layers - 1 else 0.0)
        a, b = r * (1 - t0) ** 1.15 * 1.02 + 0.05, r * (1 - min(1.0, t1)) ** 1.15 * 0.96 + 0.05
        z0, z1 = z + h * t0, z + h * min(1.0, t1)
        W.lathe(B, x, y, [(a * 0.8, z0 + 0.1), (a, z0 - 0.12), (a * 1.03, z0 + 0.06), (a * 0.98, z0 + 0.26)] + W.curve([(a * 0.9, z0 + 0.5), (a * 0.52 + b * 0.42, z0 + (z1 - z0) * 0.55), (b, z1)], 4), m, 48)


def pennant(x, y, z, s, ph, m):
    """탑 꼭대기 산호색 삼각 깃발: 물결 모양으로 굳힌 도톰한 천이 깃대 둘레로 살랑임."""
    B = SB("sd_pole")
    K.capsule(B, (x, y, z - 0.6), (x, y, z + 2.9 * s), 0.11 * s, brass(), 14)
    K.ball(B, (x, y, z + 3.0 * s), 0.24 * s, 0.24 * s, 0.24 * s, brass(), 18, 11)
    B.build()
    B = SB("sd_penn")
    rows = []
    for i in range(17):
        t = i / 16
        yy, h = 0.34 * s * math.sin(t * 5.2 + ph) * t, 0.85 * s * (1 - t) + 0.05
        rows.append([(t * 3.2 * s, yy + q * 0.07 * s, c * h) for q, c in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    K.loft(B, rows, m)
    for o in K.smooth(B.build(), 40):
        o.location = (x, y, z + 2.0 * s)
        drive(o, "rotation_euler", "0.35+0.16*sin(frame*2*pi/48+%.2f)" % ph, 2)


# ------------------------------------------------------------------ 땅과 골짜기
Y0, Y1 = -35.0, 46.0                                                                       # 골짜기 양쪽 절벽


def height(x, y):
    ax = abs(x)
    if y < 12:
        e = Y0 + 0.9 * math.sin(x * 0.35) * ss((ax - 10) / 4)
        up = ss((e + 0.4 - y) / 2.6)
        top = 9.0 * ss((ax - 10.4) / 2.2) * (1 + 0.12 * math.sin(x * 0.21 + 1)) + 24.0 * ss((-43.0 - y) / 48.0) + 6.0 * ss((ax - 24) / 30.0)
    else:
        e = Y1 + 0.9 * math.sin(x * 0.31 + 1) * ss((ax - 10) / 4)
        up = ss((y - e - 0.2) / 2.6)
        top = 7.0 * ss((y - 75.0) / 50.0) + 5.0 * ss((ax - 26.0) / 22.0) * (1 + 0.2 * math.sin(y * 0.11))
    return -36.0 + (36.0 - 0.12 + top) * up


def land():
    g = F.slope_mat("sd_land", "#a08c7c", "#86b860", 0.45, 0.62)
    xs = K.steps((-300, -60, 20), (-60, -26, 3.4), (-26, 26, 0.9), (26, 60, 3.4), (60, 300, 20))
    ys = K.steps((-320, -104, 20), (-104, -40, 2.6), (-40, -31, 0.45), (-31, 41, 8), (41, 51, 0.5), (51, 100, 3.5), (100, 320, 20))
    K.grid_mesh("sd_land", xs, ys, height, g)
    B = Batch("sd_river")
    B.box((0, 5.5, -35.6), (620, 76, 1.0), P("#5aa8c8", 0.4, 0.4))
    B.build()
    st = P("#a6978a", 0.92)                                                                 # 절벽에 박힌 둥근 바위
    gr = F.leaf_mat("sd_bush", "#4f8a4c", "#8fc968")
    B = SB("sd_rocks")
    for x, y, z, r, q in ((17.6, -36.3, 6.2, 1.9, 0.75), (20.6, -36.6, 4.0, 2.4, 0.7), (16.6, -35.9, 2.4, 1.5, 0.8), (24.6, -36.6, 5.6, 2.2, 0.8), (18.6, -35.7, 0.2, 2.2, 0.7),
                          (-17.9, -36.3, 5.8, 2.0, 0.75), (-21.2, -36.6, 4.2, 2.3, 0.7), (-16.7, -35.9, 2.2, 1.5, 0.8), (-25.0, -36.6, 5.8, 2.2, 0.8), (-19.2, -35.7, 0.0, 2.3, 0.7)):
        K.ball(B, (x, y, z), r * 1.25, r * 0.8, r * q, st, 34, 19)
    for x, y, z, r in ((15.6, -34.6, 9.2, 1.2), (-15.7, -34.4, 9.2, 1.25), (18.4, -34.8, 9.6, 1.5), (-18.8, -34.8, 9.6, 1.5), (10.4, -37.4, 3.6, 1.3), (-10.4, -37.4, 3.6, 1.3)):
        for a, b, q in ((0, 0, 1), (0.8, 0.2, 0.75), (-0.8, 0.1, 0.7)):
            K.ball(B, (x + a * r, y + b, z + 0.1 * q), r * q, r * q, r * 0.9 * q, gr, 26, 15)
    B.build()
    F.ring_of_mountains("sd_mt", F.slope_mat("sd_mtm", "#7f9bb0", "#93b88c", 0.62, 0.86), 1.15)


# ------------------------------------------------------------------ 다리
def bridge():
    deck = W.slabs("sd_deck", ("#cfc2aa", "#c4b69d", "#bcb19c"), "#a39680", 3.2, 2.3, 0.13)
    side = W.slabs("sd_side", ("#c2b49c", "#b8aa93", "#aea28e"), "#978b78", 3.0, 1.25, 0.12, uv="yz")
    cap = P("#d8ccb4", 0.9)
    L, c = 80.0, 5.5
    B = Batch("sd_br")
    B.box((0, c, -1.1), (17.6, L, 2.2), deck)
    B.build()
    B = Batch("sd_brs")
    for sx in (-1, 1):
        B.box((sx * 8.95, c, -0.8), (1.0, L, 4.7), side)
    for y in (-19.0, 5.5, 30.0):                                                            # 교각
        B.box((0, y, -19.5), (15.6, 4.6, 36.0), side)
    K.bev(B.build(), 0.06)
    B = Batch("sd_brc")
    for sx in (-1, 1):
        plate(B, (sx * 8.95, c, 1.5), 1.36, L, 0.4, cap, 0.14, 0.1)
        plate(B, (sx * 8.4, c, -0.2), 0.36, L, 0.42, P(STONE2, 0.92), 0.08, 0.06)             # 난간 밑 턱
    for sx in (-1, 1):
        for i in range(9):
            y = -26.5 + 8.0 * i
            W.lathe(B, sx * 8.95, y, W.curve([(0.98, -0.3), (0.98, 0.3), (0.84, 0.5), (0.8, 2.0), (0.98, 2.2), (0.98, 2.5), (0.7, 2.62)], 3), cap, 36)
            K.ball(B, (sx * 8.95, y, 2.98), 0.62, 0.62, 0.6, P(STONE2, 0.92), 32, 18)
    K.smooth(B.build(), 40)


# ------------------------------------------------------------------ 성문
GY = -34.0                                                                                 # 성문 앞면 y


def sunflower(B, x, y, z, s):
    """벽에 붙는 통통한 해바라기 장식 (+y 를 봄)."""
    ye, br = P(SUNF, 0.8), P("#8a5636", 0.9)
    for i in range(12):
        a = 2 * math.pi * i / 12
        c, q = math.cos(a), math.sin(a)
        rows = []
        for t, w in ((0.42, 0.1), (0.6, 0.2), (0.82, 0.24), (1.0, 0.17), (1.12, 0.03)):
            rows.append([(x + s * (c * t - q * u), y + v * s, z + s * (q * t + c * u)) for u, v in ((-w, 0.0), (-w * 0.6, 0.12), (w * 0.6, 0.12), (w, 0.0), (0, -0.1))])
        K.loft(B, rows, ye)
    K.ball(B, (x, y + 0.02 * s, z), 0.52 * s, 0.26 * s, 0.52 * s, br, 32, 18)


def gatehouse(lit, y=GY):
    """성문. 아래 좌표는 문 앞면 y -20 기준으로 짓고 통째로 y 로 옮김."""
    before = set(S.bpy.data.objects)
    _gate(lit)
    e = S._link(S.bpy.data.objects.new("sd_gate", None))
    e.location = (0.0, y + 20.0, 0.0)
    for o in set(S.bpy.data.objects) - before - {e}:
        o.parent = e


def _gate(lit):
    wall = W.slabs("sd_wall", ("#dccdaf", "#d2c2a4", "#cabb9f"), "#b3a58b", 2.6, 1.3, 0.12, uv="xz")
    cr, st, br, ir, wd, wd2 = P("#e3d6ba", 0.9), P(STONE2, 0.92), brass(), iron(), P("#8c5f3e", 0.8), P("#7a5034", 0.8)
    roof, gl = P(RED, 0.65, 0.18), glow("#ffcf70", 1.0) if lit else P("#6d8fa6", 0.4, 0.4)
    B = Batch("sd_gw")
    B.box((0, -21.4, 5.4), (15.0, 2.8, 11.6), wall)
    B.build()
    B = Batch("sd_gc")
    plate(B, (0, -21.4, 11.1), 15.0, 3.9, 0.7, cr, 0.2, 0.1)
    for i in range(5):
        plate(B, (-4.2 + 2.1 * i, -20.0, 11.7), 1.25, 0.9, 1.35, cr, 0.16, 0.1)
    K.smooth(B.build(), 40)
    B = Batch("sd_ga")
    for w, h, y1, m in ((8.6, 9.0, -19.55, cr), (7.2, 8.25, -19.4, st), (6.4, 7.8, -19.25, wd)):
        K.loft(B, [[(u, y, v - 0.1) for u, v in arch_pts(w, h, 30)][::-1] for y in (-21.0, y1)], m)
    K.bev(B.build(), 0.06)
    B = Batch("sd_gd")                                                                       # 문짝 널판, 쇠띠
    for i in range(6):
        x = -2.6 + 1.04 * i
        top = 4.5 + math.sqrt(max(0.0, 3.0 ** 2 - (abs(x) + 0.4) ** 2))
        plate(B, (x, -19.4, top / 2 + 0.1), 0.92, top, 0.34, wd2 if i % 2 else P("#94653f", 0.8), 0.08, 0.06, "y+")
    for z in (1.5, 4.3):
        for sx in (-1, 1):
            plate(B, (sx * 1.52, -19.3, z), 2.7, 0.5, 0.42, ir, 0.12, 0.06, "y+")
            for k in range(3):
                K.ball(B, (sx * (0.55 + 0.95 * k), -18.86, z), 0.14, 0.1, 0.14, br, 16, 10)
    K.smooth(B.build(), 40)
    B = SB("sd_gr")
    for sx in (-1, 1):
        W.torus(B, (sx * 0.62, -18.74, 2.85), 0.34, 0.085, br, "y", 32, 10)
        K.ball(B, (sx * 0.62, -18.9, 3.2), 0.16, 0.2, 0.16, br, 18, 11)
    sunflower(B, 0, -19.94, 10.05, 0.85)
    B.build()
    B = Batch("sd_gt")
    for sx in (-1, 1):
        x, y = sx * 7.4, -20.6
        W.lathe(B, x, y, [(3.1, -0.3), (3.1, 1.2), (2.82, 1.7), (2.75, 1.9), (2.75, 13.0), (3.1, 13.5), (3.35, 14.0), (3.35, 14.9), (2.6, 14.95)], cr, 56)
        for z in (5.0, 12.5):
            W.torus(B, (x, y, z), 2.77, 0.17, st, "z", 56, 12)
        cone_roof(B, x, y, 15.1, 4.0, 7.2, roof)
        for az, z in ((0, 7.4), (sx * -38, 2.3), (sx * 40, 9.4)):
            on_round(B, x, y, 2.75, az, z, arch_pts(1.7, 2.9), -0.5, 0.2, st)
            on_round(B, x, y, 2.75, az, z + 0.26, arch_pts(1.12, 2.36), -0.4, 0.3, gl)
    K.smooth(B.build(), 40)
    ye = P(SUNF, 0.92, 0.06)
    for sx, ph in ((1, 0.4), (-1, 2.2)):
        pennant(sx * 7.4, -20.6, 21.9, 1.1, ph, ye)
        x, y, z = sx * 3.95 * 1.12, -19.4, 5.2                                              # 문 옆 등
        B = SB("sd_lamp")
        K.capsule(B, (x, y - 0.8, z + 1.0), (x, y + 0.45, z + 1.0), 0.1, ir, 14)
        K.capsule(B, (x, y + 0.45, z + 1.0), (x, y + 0.45, z + 0.62), 0.07, ir, 12)
        W.lathe(B, x, y + 0.45, [(0.08, z + 0.7), (0.42, z + 0.52), (0.46, z + 0.42), (0.1, z + 0.4)], ir, 28)
        K.ball(B, (x, y + 0.45, z + 0.12), 0.34, 0.34, 0.38, glow("#ffd27a", 1.8) if lit else P("#f2e2b4", 0.4, 0.3), 26, 15)
        B.build(shadows=False)
        if lit:
            K.light((x, y + 1.3, z), "#ffc070", 70.0, 0.6)


def waterfall(x, y, z, k):
    """절벽 위에서 골짜기로 떨어지는 굵은 물줄기. 재질 안의 결이 아래로 흐름 (48프레임 반복)."""
    c = dict(night=("#5d74bc", "#7e94d6", "#a9baee"), storm=("#7f93ac", "#a2b2c4", "#cfd6dc"), eve=("#8fb0cc", "#c4c8d6", "#f4e4da"),
             dawn=("#92b8da", "#c8cfe6", "#fbeae6")).get(k, ("#6fb8dc", "#a6d8ee", "#eef9fd"))
    m = Y.pour_mat("sd_fall_" + k, c, (-24.0, -33.0), c[2])
    path = [(-9.0, 0.3), (-3.2, 0.34), (-1.4, 0.3), (-0.4, 0.0), (0.3, -0.9), (0.75, -2.4), (1.1, -5.0), (1.4, -10.0), (1.6, -18.0), (1.8, -28.0), (1.9, -44.5)]
    B = SB("sd_fall")
    n = 24
    rows = []
    for q, (dy, dz) in enumerate(path):
        w = 1.5 + 0.35 * ss(q / 8)
        fr, bk = [], []
        for i in range(n + 1):
            u = -1 + 2 * i / n
            b = (0.34 + 0.16 * math.cos(u * 9.4)) * math.sqrt(max(0.0, 1 - u ** 4)) + 0.02
            f = min(1.0, q / 4)
            fr.append((x + u * w, y + dy + b * f, z + dz + b * (1 - f)))
            bk.append((x + u * w, y + dy - 0.6 * f, z + dz - 0.6 * (1 - f)))
        rows.append(fr + bk[::-1])
    K.loft(B, rows, m)
    K.smooth(B.build(), 60)


# ------------------------------------------------------------------ 멀리 보이는 것
def hill_village(lit, rng):
    walls, roofs = ("#fbeed2", "#f7e0c0", "#fff3dc", "#f4d9b8"), ("#e2603c", "#ea7a46", "#d9553a", "#ef8a52")
    for i, (x, y, yaw, w, d, h) in enumerate(((-3.2, -60, 10, 7.6, 6.4, 5.4), (6.2, -66, -14, 7.6, 6.4, 5.8), (-12.5, -67, 18, 7.6, 6.4, 5.6), (15.6, -63, -20, 7.6, 6.4, 5.4),
                                              (0.6, -76, 0, 7.8, 6.6, 6.4), (-8.4, -81, 12, 7.6, 6.4, 5.6), (10.6, -80, -10, 7.6, 6.4, 5.8), (22.0, -74, -24, 7.6, 6.4, 5.8), (-21.0, -75, 22, 7.6, 6.4, 5.8))):
        F.cottage("sd_h%d" % i, x, y, height(x, y + d / 2) - 0.1, yaw, w, d, h, walls[i % 4], roofs[i % 4], ("#8f6748", "#c98f3c", "#7fa866")[i % 3])
    if lit:                                                                                # 밤에는 집 창에 불빛
        old = M("fk_c_wgl", "#8fc4de", 0.35, spec=0.4)
        for o in S.bpy.data.objects:
            if o.name.startswith("sd_h"):
                for q in getattr(o, "material_slots", ()):
                    if q.material == old:
                        q.material = glow("#ffcf70", 1.0)
    wd = P("#8a644c", 0.9)
    G = [F.leaf_mat("sd_leaf%d" % i, a, b) for i, (a, b) in enumerate((("#4c8c50", "#8cc868"), ("#458450", "#7cbc62"), ("#569658", "#9cd272")))]
    for i, (x, y, s) in enumerate(((-18.5, -44, 1.3), (19.0, -45, 1.35), (1.8, -55, 1.0), (-9.0, -57, 1.1), (11.0, -56, 1.1), (-27, -58, 1.6), (28, -60, 1.6), (4.5, -90, 1.5), (-16, -92, 1.6),
                                   (18.5, 56, 1.4), (-18.0, 58, 1.4), (-29, 66, 1.6), (30, 70, 1.7))):
        F.round_tree("sd_tree%d" % i, x, y, height(x, y) - 0.1, s, wd, G, rng)


def camp(lit):
    """다리 건너(+y) 적군 쪽: 남색·겨자색 둥근 천막과 깃발."""
    nv, mu, cr = P(NAVY, 0.92, 0.06), P(MUST, 0.92, 0.06), P("#f0e2c4", 0.92, 0.06)
    dk = glow("#ffbe6a", 1.1) if lit else P("#25305a", 0.95, 0.04)
    B = Batch("sd_camp")
    spots = ((-11.0, 62.0, 1.0), (10.5, 64.0, 1.05), (0.0, 78.0, 1.3), (-23.0, 74.0, 1.2), (22.5, 77.0, 1.2), (-12.0, 90.0, 1.4), (13.0, 92.0, 1.4))
    for i, (x, y, s) in enumerate(spots):
        z = height(x, y) - 0.2
        a, b = (nv, mu) if i % 3 != 1 else (mu, nv)
        W.lathe(B, x, y, [(4.3 * s, z - 0.5), (4.1 * s, z + 3.2 * s), (4.6 * s, z + 3.1 * s), (4.62 * s, z + 3.5 * s)] + W.curve([(4.2 * s, z + 3.9 * s), (2.2 * s, z + 5.6 * s), (0.9 * s, z + 7.2 * s), (0.12, z + 8.4 * s)], 4), a, 48)
        W.torus(B, (x, y, z + 3.3 * s), 4.55 * s, 0.24 * s, b, "z", 48, 12)
        on_round(B, x, y, 4.15 * s, 180, z + 0.1, arch_pts(3.0 * s, 3.0 * s), -0.5, 0.22, cr)
        on_round(B, x, y, 4.15 * s, 180, z + 0.1, arch_pts(2.3 * s, 2.6 * s), -0.4, 0.36, dk)
    K.smooth(B.build(), 40)
    for i in (0, 1, 2):
        x, y, s = spots[i]
        pennant(x, y, height(x, y) + 8.2 * s, 1.1, 1.3 * i, mu if i != 1 else nv)


# ------------------------------------------------------------------ 빛
def light(k):
    """얼굴 채움 빛 + 반대로 볼 때의 채움 빛 (룩마다)."""
    c, e, c2, e2 = dict(day=("#fff4e4", 0.55, "#fff0dc", 0.85), morn=("#fff0dc", 0.6, "#fff0dc", 0.85), eve=("#ffe0c4", 0.8, "#ffd8bc", 0.8),
                        night=("#ecd0d8", 0.7, "#c0a8d8", 1.0), storm=("#ffe0cc", 1.0, "#e8c8c0", 0.85), dawn=("#ffe8dc", 0.8, "#ffdcd0", 0.85))[k]
    K.front_fill(c, e)
    S.sun(e2, 16.0, 180.0, c2, 20.0, False).data.specular_factor = 0.0
    if k == "night":                                                                       # 화면 왼쪽 아래 앞의 모닥불
        L = K.light((5.6, 9.0, 1.4), "#ff9c4a", 1150.0, 1.0)
        drive(L.data, "energy", "1150*(1+0.05*sin(frame*2*pi*2/48)+0.03*sin(frame*2*pi*5/48+1))")
