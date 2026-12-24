# -*- coding: utf-8 -*-
"""32편 "레벨이 거꾸로 내려가는 용사" 세트B(협곡·늪·들길) 공용 부품 + 룩 (engine_ext, 2026-12). 전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음).

완전 오리지널. 실제 게임·애니·영화의 장소를 따르지 않음. 글씨·로고 없음.
render/ 에 복사해서 setlib/lv_gorge·lv_swamp·lv_road 가 import 한다. import 되면 LOOKS 에 룩을 등록한다 (24~29편 부품 재사용).

룩: lv_gorge_day / lv_swamp_day / lv_road_sun(쓸쓸한 노을) lv_road_warm(다정한 금빛)
움직임(폭포·반딧불·억새)은 프레임 번호 드라이버라 어느 프레임부터 렌더해도 이어진다 (48프레임 반복).
반짝임 방지: 바닥 무늬는 재질 안에서만, 붙는 부품은 0.06 이상 띄우거나 파묻음, 반투명 재질·가는 줄기 없음.
"""
import math

import gp_kitc as K
import mu_kita as D
import mu_kitb as U
import sets as S
from dr_kitb import _Door as Shape
from dr_kitb import drive, steps

M, glow, ball, cyl, loft, oval, rbox = K.M, K.glow, K.ball, K.cyl, K.loft, K.oval, K.rbox
SB, Batch, Nodes, capsule, cached, grid_mesh = K.SB, K.Batch, K.Nodes, K.capsule, K.cached, K.grid_mesh
ss, ramp01, sky_glow = K.ss, D.ramp01, D.sky_glow
Geo, put, tube, orb = U.Geo, U.put, U.tube, U.orb
_DOF = ((18.0, 0.0), (10.0, 2.5), (5.5, 5.0))

S.LOOKS["lv_gorge_day"] = dict(
    exposure=0.03, sat=1.1, contrast=0.05, lift=(0.006, 0.002, 0.0),
    bloom=0.26, bloom_threshold=0.94, bloom_size=0.5,
    haze=dict(color="#f6d8cc", start=50.0, scale=190.0, max=0.66), dof=_DOF,
    sun=dict(energy=2.9, elev=48.0, az=38.0, color="#fff0d2", angle=2.0),
    ambient=dict(color="#c2c8ec", strength=0.72),
    sky=[(-0.2, "#f8dccb"), (0.0, "#fbe6d2"), (0.08, "#cfe6f2"), (0.28, "#7cc0ee"), (0.8, "#4292e0")],
    clouds=[(0.5, "#f0eef0"), (0.75, "#ffffff")])
S.LOOKS["lv_swamp_day"] = dict(
    exposure=0.2, sat=1.1, contrast=0.06, lift=(0.008, 0.002, 0.014),
    bloom=0.42, bloom_threshold=0.86, bloom_size=0.62,
    haze=dict(color="#8a74ae", start=26.0, scale=85.0, max=0.86), dof=_DOF,
    sun=dict(energy=1.9, elev=50.0, az=30.0, color="#f2e4ff", angle=5.0),
    ambient=dict(color="#8f82c4", strength=0.72), no_stars=True,
    sky=[(-0.2, "#8a74ae"), (0.0, "#8a74ae"), (0.12, "#7a66a4"), (0.4, "#584a8a"), (1.0, "#3a326a")],
    clouds=[(0.5, "#66568f"), (0.75, "#8472ac")])
S.LOOKS["lv_road_sun"] = dict(
    exposure=0.14, sat=1.06, contrast=0.06, lift=(0.008, 0.002, 0.006),
    bloom=0.38, bloom_threshold=0.9, bloom_size=0.6,
    haze=dict(color="#e89a86", start=60.0, scale=220.0, max=0.72), dof=_DOF,
    sun=dict(energy=2.3, elev=28.0, az=50.0, color="#ffc6a0", angle=2.5),
    ambient=dict(color="#a896cc", strength=0.74), lv="sun",
    sky=[(-0.2, "#f0a07c"), (0.0, "#ffc08a"), (0.07, "#f89a78"), (0.2, "#d87484"), (0.45, "#8a5c9c"), (1.0, "#40407e")],
    clouds=[(0.5, "#a8648c"), (0.75, "#f09a88")])
S.LOOKS["lv_road_warm"] = dict(
    exposure=0.06, sat=1.1, contrast=0.05, lift=(0.008, 0.004, 0.0),
    bloom=0.34, bloom_threshold=0.92, bloom_size=0.58,
    haze=dict(color="#fbdca4", start=65.0, scale=240.0, max=0.72), dof=_DOF,
    sun=dict(energy=2.8, elev=36.0, az=44.0, color="#ffe2ac", angle=2.0),
    ambient=dict(color="#d0c4dc", strength=0.74), lv="warm",
    sky=[(-0.2, "#fbdca4"), (0.0, "#fff0bc"), (0.08, "#ffdc9c"), (0.24, "#f8c69a"), (0.5, "#a8c0dc"), (1.0, "#6a9cd8")],
    clouds=[(0.5, "#f6cf9e"), (0.75, "#fff4d8")])


# ------------------------------------------------------------------ 바위
def red_rock(kind=0):
    """붉은 협곡 바위: 넓고 부드러운 가로 결."""
    c = ((("#c8684c", "#dc8a62", "#b85a48"), 5.2), (("#d07a5a", "#e09a72", "#c46a54"), 6.0), (("#d8937c", "#e4ac8e", "#cc846e"), 7.5))[kind]
    return U.strata_mat("lv_rock%d" % kind, c[0], c[1], warp=0.5)


def mesa(B, x, y, rx, ry, z0, z1, m, rng, top=None, step=2.3, n=56):
    """층층이 쌓인 둥근 바위 기둥 한 덩어리 (층마다 살짝 들고 남)."""
    ph = [rng.uniform(0, 6.28) for _ in range(4)]
    am = [rng.uniform(0.05, 0.1), rng.uniform(0.03, 0.06), rng.uniform(0.02, 0.035)]
    k = max(2, int((z1 - z0) / step))
    rings = []

    def ring(q, z):
        out = []
        for j in range(n):
            a = 2 * math.pi * j / n
            w = q * (1 + am[0] * math.sin(2 * a + ph[0]) + am[1] * math.sin(3 * a + ph[1]) + am[2] * math.sin(5 * a + ph[2]))
            e = (abs(math.cos(a)) ** 3 + abs(math.sin(a)) ** 3) ** (-1 / 3)
            out.append((x + rx * w * e * math.cos(a), y + ry * w * e * math.sin(a), z))
        return out
    hs = [rng.choice((0.55, 0.8, 1.15, 1.6)) for _ in range(k)]                                             # 층 두께가 제각각
    z = z0
    for i in range(k):
        h = hs[i] * (z1 - z0) / sum(hs)
        q = 1.0 + 0.16 * (1 - i / k) + (0.045 if i % 2 else -0.045) + rng.uniform(-0.025, 0.025)
        e = min(0.4, 0.22 * h)
        rings += [ring(q * 0.965, z + 0.02), ring(q, z + e), ring(q * 0.985, z + h - e), ring(q * 0.95, z + h - 0.02)]
        z += h
    q *= 0.95
    rings += [ring(q * 0.86, z1 + 0.16), ring(q * 0.5, z1 + 0.34), ring(0.02, z1 + 0.4)]
    loft(B, rings, m)
    if top:
        g = [ring(q * 0.93, z1 - 0.3), ring(q * 0.97, z1 + 0.15), ring(q * 0.92, z1 + 0.5), ring(q * 0.55, z1 + 0.8), ring(0.02, z1 + 0.88)]
        loft(B, g, top)


def bushes(name, spots, cols, z=0.0, shadows=True):
    """둥근 덤불. spots [(x, y, 크기[, z])]."""
    G = SB(name)
    ms = [M("%s_%d" % (name, i), c, 0.95, spec=0.05) for i, c in enumerate(cols)]
    for i, sp in enumerate(spots):
        x, y, r = sp[:3]
        gz = sp[3] if len(sp) > 3 else z
        m = ms[i % len(ms)]
        for dx, dy, q in ((0, 0, 1.0), (0.85, 0.15, 0.7), (-0.8, 0.2, 0.66), (0.1, 0.55, 0.6)):
            ball(G, (x + dx * r, y + dy * r, gz + r * q * 0.5), r * q, r * q * 0.92, r * q * 0.86, m, 28, 15)
    G.build(shadows=shadows)


def round_tree(G, x, y, z, s, m, tm):
    cyl(G, (x, y, z - 0.4), (0, 0, 1), 0.36 * s, 3.0 * s, tm, sides=20)
    for dx, dz, r in ((0, 4.2, 1.9), (1.25, 3.5, 1.3), (-1.2, 3.6, 1.25), (0.2, 5.6, 1.2)):
        ball(G, (x + dx * s, y + 0.1 * dx * s, z + dz * s), r * s, r * s * 0.95, r * s * 0.86, m, 30, 16)


# ------------------------------------------------------------------ 폭포
def waterfall(name, x, y, w, z0, z1, cols=("#9ad4ea", "#d0eff7", "#ffffff"), bow=1.0):
    """굵은 물결이 흘러내리는 폭포 한 장 (불투명). 물결은 재질 안에서 아래로 흐름 (48프레임에 한 무늬, 이음매 없음).
    아래쪽엔 커졌다 작아지는 둥근 물보라."""
    xs = [x + w * (i / 40 - 0.5) for i in range(41)]
    n = Nodes(name, 0.4, 0.3)
    v = n.nt.nodes.new("ShaderNodeValue")
    drive(v.outputs[0], "default_value", "2*pi*frame/48")
    z = n.math("MULTIPLY", n.z, 2 * math.pi / 19.0)
    u = n.math("SUBTRACT", n.x, x)

    def wave(kx, ph, q):
        """세로로 긴 물결: 위상이 내려가며 흐름. q: 48프레임에 지나가는 무늬 수(정수)."""
        bend = n.math("MULTIPLY", n.math("SINE", n.math("ADD", n.math("MULTIPLY", u, kx), ph)), 1.5)
        return n.math("SINE", n.math("ADD", n.math("ADD", z, bend), n.math("MULTIPLY", v.outputs[0], q)))
    a = n.math("ADD", n.math("MULTIPLY", wave(1.1, 0.3, 2.0), 0.55), n.math("MULTIPLY", wave(1.9, 2.0, 3.0), 0.45))
    col = n.mix(ramp01(n, a, -0.75, 0.1), cols[0], cols[1])
    col = n.mix(ramp01(n, a, 0.2, 0.75), col, cols[2])
    col = n.mix(ramp01(n, n.z, z0 + 7.0, z0 + 1.0), col, cols[2])
    mat = n.done(col)
    zs = [z0 + (z1 - z0) * j / 40 for j in range(41)]

    def P(i, j):
        t = 1 - j / 40
        c = 2 * i / 40 - 1
        lip = max(0.0, 1 - (z1 - zs[j]) / 2.2)
        return (xs[i], y + bow * (1 - c * c) * 0.8 + 1.6 * t ** 0.6 - 3.2 * lip * lip + 0.22 * math.sin(xs[i] * 2.1), zs[j])
    import bpy
    me = bpy.data.meshes.new(name)
    me.from_pydata([P(i, j) for j in range(41) for i in range(41)], [], [(j * 41 + i + 1, j * 41 + i, (j + 1) * 41 + i, (j + 1) * 41 + i + 1) for j in range(40) for i in range(40)])
    me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = True
    S._link(bpy.data.objects.new(name, me))
    fm = M("lv_foam", "#ffffff", 0.95, spec=0.03)
    for i in range(9):
        r = 1.5 + 0.5 * ((i * 5) % 3)
        G = SB("%s_f%d" % (name, i))
        ball(G, (0, 0, 0), r, r, r * 0.8, fm, 28, 15)
        for o in G.build(shadows=False):
            o.location = (x + w * 0.62 * (i / 4 - 1), y + 2.6 + 0.8 * (i % 2), z0 + 0.6)
            for k in range(3):
                drive(o, "scale", "1+0.16*sin(2*pi*frame/48*%d+%.2f)" % (1 + i % 2, 1.9 * i), k)


def fog(name, x0, x1, y0, y1, z, col, amp=1.2, st=4.0, emit=0.0):
    """두꺼운 안개 바다: 불투명한 부드러운 구름 면 한 장."""
    def mk(nm):
        return S.mat(nm, col, 1.0, emit=emit, spec=0.0)
    f = lambda x, y: z + amp * (math.sin(x * 0.21 + 0.6 * math.sin(y * 0.13)) * math.cos(y * 0.17 + 0.5) + 0.5 * math.sin(x * 0.37 + y * 0.29))      # noqa: E731
    ob = grid_mesh(name, steps((x0, x1, st)), steps((y0, y1, st)), f, cached(name, mk))
    ob.visible_shadow = False
    return ob


def back_fill(color, energy):
    """반대 샷(+y 를 볼 때)에서 얼굴이 어둡지 않게: -y 쪽에서 오는 그림자 없는 약한 빛."""
    ob = S.sun(energy, 16.0, 180.0, color, 20.0, False)
    ob.data.specular_factor = 0.0
    return ob
