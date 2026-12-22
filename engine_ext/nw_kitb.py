# -*- coding: utf-8 -*-
"""25편 "하루 먼저 오는 신문" 세트B 공용 부품 + 룩 (engine_ext, 2026-12). 전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음).

완전 오리지널. 실제 학교·신문사·시계탑·상표의 디자인을 따르지 않음. 글씨·숫자 없음.
render/ 에 복사해서 setlib/nw_room·nw_lunch·nw_club·nw_top·nw_press 가 import 한다. import 되면 LOOKS 에 룩을 등록한다.

룩: nw_room_dawn nw_room_day / nw_lunch_day / nw_club_day / nw_top_dusk (nw_top_dusk_hole: 바닥 가운데 8x8 이 뚫린 것) /
    nw_press_dark nw_press_dawn
움직임(톱니)은 프레임 번호 드라이버라 어느 프레임부터 렌더해도 이어진다 (48프레임 반복).
반짝임 방지: 바닥·벽돌 무늬는 재질 안에서 색만 바꿈. 붙는 부품은 0.04 이상 띄우거나 파묻음. 반투명 재질 없음.
"""
import math

import bpy

import mu_kitc as K
import sets as S

M, glow, ball, cyl, light, area, loft, oval, rbox = K.M, K.glow, K.ball, K.cyl, K.light, K.area, K.loft, K.oval, K.rbox
Batch, SB, Nodes, tile_mat, window_frame = K.Batch, K.SB, K.Nodes, K.tile_mat, K.window_frame
cached, front_fill, ceil_mat, cut, wall_open, capsule, pot_plant = K.cached, K.front_fill, K.ceil_mat, K.cut, K.wall_open, K.capsule, K.pot_plant
planks, brick_mat, smooth, bev, out_trees, drive = K.planks, K.brick_mat, K.smooth, K.bev, K.out_trees, K.drive

_DOF = ((18.0, 0.0), (10.0, 2.5), (5.5, 5.0))
_DAY = dict(sky=[(0.0, "#eaf5fa"), (0.1, "#c4e6f8"), (0.35, "#86c6f0"), (0.8, "#569ee4")], clouds=[(0.5, "#e6eff6"), (0.75, "#ffffff")])

S.LOOKS["nw_room_dawn"] = dict(
    exposure=0.26, sat=1.08, contrast=0.05, lift=(0.0, 0.003, 0.012),
    bloom=0.4, bloom_threshold=0.87, bloom_size=0.6, haze=None, dof=_DOF,
    sun=dict(energy=0.9, elev=26.0, az=150.0, color="#b8ccff", angle=4.0),
    ambient=dict(color="#7e92c8", strength=0.66), room="dawn", night=True, no_stars=True, lights=1.0,
    sky=[(-0.2, "#c8a8c0"), (0.0, "#e8b8b4"), (0.1, "#a8a4d4"), (0.3, "#5f7cc0"), (1.0, "#2c4488")],
    clouds=[(0.5, "#7c88c4"), (0.75, "#d8b0c4")])
S.LOOKS["nw_room_day"] = dict(
    exposure=0.1, sat=1.07, contrast=0.05, lift=(0.006, 0.003, 0.0),
    bloom=0.3, bloom_threshold=0.93, bloom_size=0.55, haze=None, dof=_DOF,
    sun=dict(energy=3.4, elev=36.0, az=152.0, color="#ffe6bc", angle=2.0),
    ambient=dict(color="#d6dcea", strength=0.72), room="day", **_DAY)
S.LOOKS["nw_lunch_day"] = dict(
    exposure=0.08, sat=1.08, contrast=0.05, lift=(0.004, 0.002, 0.0),
    bloom=0.28, bloom_threshold=0.94, bloom_size=0.55, haze=None, dof=_DOF,
    sun=dict(energy=3.3, elev=36.0, az=76.0, color="#ffe8c0", angle=2.0),
    ambient=dict(color="#d6dcea", strength=0.72), **_DAY)
S.LOOKS["nw_club_day"] = dict(
    exposure=0.1, sat=1.07, contrast=0.05, lift=(0.008, 0.003, 0.0),
    bloom=0.3, bloom_threshold=0.93, bloom_size=0.55, haze=None, dof=_DOF,
    sun=dict(energy=3.4, elev=32.0, az=72.0, color="#ffdfae", angle=2.0),
    ambient=dict(color="#d2d4e4", strength=0.7), **_DAY)
S.LOOKS["nw_top_dusk"] = dict(
    exposure=0.2, sat=1.08, contrast=0.06, lift=(0.01, 0.002, 0.006),
    bloom=0.36, bloom_threshold=0.9, bloom_size=0.6, haze=None, dof=_DOF,
    sun=dict(energy=3.2, elev=24.0, az=172.0, color="#ffb070", angle=2.0),
    ambient=dict(color="#a48cc0", strength=0.62), lights=1.0,
    sky=[(0.0, "#ffc890"), (0.08, "#ff9c74"), (0.25, "#d8708c"), (0.5, "#8c58a4"), (1.0, "#443c88")],
    clouds=[(0.5, "#d07890"), (0.75, "#ffc8a0")])
S.LOOKS["nw_top_dusk_hole"] = dict(S.LOOKS["nw_top_dusk"], hole=True)
S.LOOKS["nw_press_dark"] = dict(
    exposure=0.34, sat=1.06, contrast=0.06, lift=(0.004, 0.004, 0.012),
    bloom=0.34, bloom_threshold=0.9, bloom_size=0.6, haze=None, dof=_DOF,
    sun=dict(energy=0.0, elev=60.0, az=-30.0, color="#ffffff", angle=1.0, shadow=False),
    ambient=dict(color="#7480a8", strength=0.6), press="dark", lights=1.0, night=True, no_stars=True,
    sky=[(0.0, "#6c80c0"), (0.5, "#4c62a8"), (1.0, "#3c5098")], clouds=[(0.5, "#4c62a8"), (0.75, "#7488c4")])
S.LOOKS["nw_press_dawn"] = dict(
    exposure=0.2, sat=1.08, contrast=0.05, lift=(0.01, 0.005, 0.0),
    bloom=0.36, bloom_threshold=0.9, bloom_size=0.6, haze=None, dof=_DOF,
    sun=dict(energy=0.0, elev=60.0, az=-30.0, color="#ffffff", angle=1.0, shadow=False),
    ambient=dict(color="#c4b0a8", strength=0.68), press="dawn", lights=1.0,
    sky=[(0.0, "#ffe8c0"), (0.5, "#ffe0b0"), (1.0, "#bcdcf4")], clouds=[(0.5, "#ffe8c8"), (0.75, "#ffffff")])


# ------------------------------------------------------------------ 재질
def uv_brick(name, cols, mortar, w=2.0, h=0.9, g=0.1):
    """큰 벽돌: UV (u = 가로, v = 세로, 스터드 단위) 를 따라감. 둥근 천장도 고른 크기."""
    def mk(nm):
        n = Nodes(nm, 0.92, 0.12)
        uv = n.nt.nodes.new("ShaderNodeUVMap")
        sp = n.nt.nodes.new("ShaderNodeSeparateXYZ")
        n.nt.links.new(uv.outputs["UV"], sp.inputs[0])
        v = n.math("DIVIDE", sp.outputs["Y"], h)
        row = n.math("FLOOR", v)
        u = n.math("ADD", n.math("DIVIDE", sp.outputs["X"], w), n.math("MULTIPLY", n.math("FLOORED_MODULO", row, 2.0), 0.5))
        k = n.math("ADD", n.math("FLOOR", u), n.math("MULTIPLY", row, 3.0))
        a = n.math("GREATER_THAN", n.math("FLOORED_MODULO", k, 5.0), 2.5)
        b = n.math("LESS_THAN", n.math("FLOORED_MODULO", k, 7.0), 1.5)
        col = n.mix(b, n.mix(a, cols[0], cols[1]), cols[2])
        for q, s in ((u, w), (v, h)):
            f = n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FLOORED_MODULO", q, 1.0), 0.5))
            col = n.mix(n.math("GREATER_THAN", f, 0.5 - g / s / 2), col, mortar)
        return n.done(col)
    return cached(name, mk)


def uv_grid(name, P, U, m, skip=None, smooth_=True):
    """점 격자 P[j][i] 와 UV 격자 U[j][i] 로 만든 한 장. skip(j, i) 가 참인 칸은 비움."""
    n = len(P[0])
    fs = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(len(P) - 1) for i in range(n - 1) if not (skip and skip(j, i))]
    me = bpy.data.meshes.new(name)
    me.from_pydata([p for r in P for p in r], [], fs)
    me.materials.append(m)
    uv = [q for r in U for q in r]
    lay = me.uv_layers.new(name="UVMap")
    for lp in me.loops:
        lay.data[lp.index].uv = uv[lp.vertex_index]
    me.polygons.foreach_set("use_smooth", [smooth_] * len(fs))
    me.update()
    return S._link(bpy.data.objects.new(name, me))


# ------------------------------------------------------------------ 신문
PAPER = ("#ece4d0", "#ddd3ba", "#cfc4a8", "#e4dac4")


def paper(i):
    return M("nw_paper%d" % (i % 4), PAPER[i % 4], 0.92, spec=0.08)


def print_marks(B, x, y, z, w, d, yaw=0.0, t=0.05):
    """신문 윗면: 굵은 제목 줄, 사진, 굵은 회색 본문 줄 (글씨 없음). z 는 종이 윗면."""
    ink, gray, pic = M("nw_ink", "#4a4a52", 0.9), M("nw_gray", "#a39d90", 0.9), M("nw_pic", "#7f8a96", 0.9)
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def put(u, v, su, sv, m):                                                      # 윗면이 +y 에서 볼 때 바로 (제목은 뒤쪽 -y)
        B.box((x + u * c - v * s, y + u * s + v * c, z + t / 2 - 0.03), (su, sv, t + 0.06), m, yaw)
    put(0.0, -d * 0.36, w * 0.8, d * 0.13, ink)
    put(w * 0.2, d * 0.07, w * 0.4, d * 0.46, pic)
    for k in range(3):
        put(-w * 0.21, -d * 0.1 + k * d * 0.18, w * 0.36, d * 0.09, gray)


def bundle(B, x, y, z, w=2.2, d=1.6, h=0.6, i=0, yaw=0.0, strap="#b5794a", marks=False):
    """끈으로 묶은 신문 묶음 (아랫면 z). 끈은 0.05 튀어나온 굵은 띠."""
    if h > 0.3:                                                                     # 켜켜이 쌓인 느낌: 크기가 조금씩 다른 세 겹
        for k, g in enumerate((0.0, 0.1, 0.02)):
            B.box((x, y, z + h * (k + 0.5) / 3), (w - 0.1 + g, d - 0.1 + g, h / 3), paper(i + (k == 1)), yaw)
    else:
        B.box((x, y, z + h / 2), (w, d, h), paper(i), yaw)
    if strap:
        B.box((x, y, z + h / 2), (0.2, d + 0.12, h - 0.16), M("nw_strap_" + strap[1:], strap, 0.85), yaw)
    elif marks:
        print_marks(B, x, y, z + h, w, d, yaw)


# ------------------------------------------------------------------ 톱니바퀴
MOD = 0.325                                                                        # 이빨 하나의 크기 (반지름 = 이빨 수 * MOD / 2)


def gear(name, c, teeth, m, axis="y", thick=0.6, phase=0.0, spin=0, spokes=5, hub=None):
    """굵은 톱니. axis 'y': 정면을 봄 / 'x': 옆벽. phase: 이빨 하나가 놓일 각도(라디안, 평면 안).
    spin: 48프레임 동안 돌아가는 이빨 칸 수 (부호 = 방향) → 항상 이음매 없이 반복."""
    R = teeth * MOD / 2
    ro, ri, rin = R + MOD * 0.72, R - MOD * 0.85, R * 0.72
    prof = ((-0.36, ri), (-0.17, ro), (0.17, ro), (0.36, ri))                         # 이빨 한 칸 안의 (각도 비율, 반지름)
    out, inn = [], []
    for t in range(teeth):
        for u, r in prof:
            a = 2 * math.pi * (t + u) / teeth
            out.append((r * math.cos(a), r * math.sin(a)))
            inn.append((rin * math.cos(a), rin * math.sin(a)))
    n, h = len(out), thick / 2
    vs = [(x, -h, z) for x, z in out] + [(x, h, z) for x, z in out] + [(x, -h, z) for x, z in inn] + [(x, h, z) for x, z in inn]
    fs = []
    for k in range(n):
        q = (k + 1) % n
        fs += [(k, q, n + q, n + k), (2 * n + q, 2 * n + k, 3 * n + k, 3 * n + q), (n + k, n + q, 3 * n + q, 3 * n + k), (q, k, 2 * n + k, 2 * n + q)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], [tuple(reversed(f)) for f in fs])
    me.materials.append(m)
    me.update()
    root = S._link(bpy.data.objects.new(name, me))
    md = root.modifiers.new("bevel", "BEVEL")
    md.width, md.segments, md.limit_method = 0.05, 2, "ANGLE"
    B = Batch(name + "_in")
    L = rin + 0.08
    for k in range(spokes):                                                          # 바퀴살: 테보다 얇음, 끝은 테 속에 묻힘
        a = 2 * math.pi * k / spokes
        o = bpy.data.objects.new(name + "_sp", bpy.data.meshes.new(name + "_sp"))
        w = max(0.3, R * 0.13)
        X, Y, Z = L / 2, thick * 0.3, w / 2
        o.data.from_pydata([(sx * X, sy * Y, sz * Z) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)], [],
                           [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
        o.data.materials.append(m)
        S._link(o)
        o.location, o.rotation_euler, o.parent = (math.cos(a) * L / 2, 0.0, math.sin(a) * L / 2), (0.0, -a, 0.0), root
    cyl(B, (0.0, -h - 0.12, 0.0), (0, 1, 0), max(0.42, R * 0.24), thick + 0.24, m, sides=32)
    cyl(B, (0.0, -h - 0.26, 0.0), (0, 1, 0), max(0.2, R * 0.1), thick + 0.52, hub or M("nw_axle", "#4c4a56", 0.4, spec=0.5), sides=24)
    for o in smooth(B.build()):
        o.parent = root
    root.location = c
    sgn = 1.0
    if axis == "x":
        root.rotation_mode = "ZYX"                                                   # 먼저 제자리 회전(y), 그 다음 옆으로 돌림(z)
        root.rotation_mode = "XYZ"
        root.rotation_euler[2] = math.radians(90)
    root.rotation_euler[1] = -phase
    if spin:
        drive(root, "rotation_euler", "%.6f-(%d)*frame*2*pi/%d/48" % (-phase, spin, teeth), 1)
    return root, sgn


def mesh_pair(c, t1, t2, ang):
    """t1 이빨 톱니(중심 c=(x,z), 접점 방향 ang 에 이빨)와 맞물리는 t2 톱니의 (중심, phase)."""
    d = (t1 + t2) * MOD / 2 + 0.04
    return (c[0] + d * math.cos(ang), c[1] + d * math.sin(ang)), ang + math.pi + math.pi / t2


def frame_pic(x, y, z, w, h, c, axis="x", n=1, wood="#b98652"):
    """벽에 거는 사진·그림 (굵은 틀 + 단순한 언덕과 해)."""
    fr = M("nw_fr_" + wood[1:], wood, 0.55)
    q = lambda u, o, v: (x + u, y + n * o, z + v) if axis == "x" else (x + n * o, y + u, z + v)          # noqa: E731
    s = lambda a, t, b: (a, t, b) if axis == "x" else (t, a, b)                                          # noqa: E731
    rbox("nw_fr", q(0, 0.05, 0), s(w, 0.3, h), fr, bevel=0.05)
    rbox("nw_frp", q(0, 0.14, 0), s(w - 0.34, 0.24, h - 0.34), M("nw_pc_" + c[0][1:], c[0], 0.85), bevel=0.02)
    rbox("nw_frh", q(0, 0.2, -h * 0.33 + 0.2), s(w - 0.5, 0.24, h * 0.34 - 0.06), M("nw_pc_" + c[1][1:], c[1], 0.85), bevel=0.02)
    rbox("nw_frs", q(w * 0.17, 0.2, h * 0.17), s(h * 0.22, 0.24, h * 0.22), M("nw_pc_" + c[2][1:], c[2], 0.85), bevel=0.04)


def spot(loc, color, energy, deg, blend=0.35, radius=0.6, shadow=True, target=None):
    """아래(또는 target)를 비추는 조명."""
    from mathutils import Vector
    L = bpy.data.lights.new("nw_spot", "SPOT")
    L.energy, L.color, L.spot_size, L.spot_blend = energy, S.hexcol(color)[:3], math.radians(deg), blend
    L.shadow_soft_size, L.use_shadow = radius, shadow
    ob = S._link(bpy.data.objects.new("nw_spot", L))
    ob.location = loc
    if target:
        ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return ob
