# -*- coding: utf-8 -*-
"""26편 "졸업 사진 속 모르는 아이" 세트A 공용 부품 + 룩 (engine_ext, 2026-12). 전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음).

완전 오리지널. 실제 학교·건물의 디자인을 따르지 않음. 글씨·로고 없음. 24편 엔진(mu_kitc, dr_kita, dr_kitb) 위에 얹음.
render/ 에 복사해서 setlib/gp_steps.py, gp_class.py 가 import 한다. import 되면 LOOKS 에 룩을 등록한다.

룩: gp_steps_day(맑은 겨울 낮) gp_steps_night(푸른 밤) gp_steps_snow(30년 전 함박눈, 바랜 색) gp_class_day gp_class_sunset
눈 쌓임은 재질에서 '위를 보는 면'만 하얗게 바꿈 (겹친 판 없음). 반투명 재질·가는 선·작은 점 없음.
"""
import math

import dr_kitb as D
import mu_kitc as K
import sets as S

M, glow, ball, cyl, loft, rbox, Batch, SB, Nodes = K.M, K.glow, K.ball, K.cyl, K.loft, K.rbox, K.Batch, K.SB, K.Nodes
Shape, outline = D._Door, D._outline
_DOF = ((18.0, 0.0), (10.0, 2.5), (5.5, 5.0))

S.LOOKS["gp_steps_day"] = dict(
    exposure=0.02, sat=1.08, contrast=0.05, lift=(0.0, 0.0, 0.002),
    bloom=0.24, bloom_threshold=0.95, bloom_size=0.5,
    haze=dict(color="#dbe9f4", start=70.0, scale=240.0, max=0.72), dof=_DOF,
    sun=dict(energy=2.9, elev=42.0, az=36.0, color="#fff0d8", angle=2.0),
    ambient=dict(color="#b8c8ec", strength=0.72), steps="day",
    sky=[(0.0, "#e4f1f8"), (0.08, "#bfe0f6"), (0.3, "#74b6ee"), (0.8, "#3f8ade")],
    clouds=[(0.5, "#e2ebf4"), (0.75, "#ffffff")])
S.LOOKS["gp_steps_night"] = dict(
    exposure=0.34, sat=1.1, contrast=0.06, lift=(0.0, 0.003, 0.016),
    bloom=0.42, bloom_threshold=0.88, bloom_size=0.6,
    haze=dict(color="#36529a", start=70.0, scale=230.0, max=0.72), dof=_DOF,
    sun=dict(energy=2.0, elev=44.0, az=32.0, color="#cddcff", angle=3.0),
    ambient=dict(color="#6078c0", strength=0.76), steps="night", night=True, no_stars=True, lights=1.0,
    sky=[(0.0, "#3c5aa4"), (0.1, "#2b4488"), (0.35, "#1a2c62"), (1.0, "#0d1740")],
    clouds=[(0.5, "#243a76"), (0.75, "#30498a")])
S.LOOKS["gp_steps_snow"] = dict(
    exposure=0.02, sat=0.80, contrast=0.02, lift=(0.026, 0.018, 0.008),
    bloom=0.24, bloom_threshold=0.95, bloom_size=0.6,
    haze=dict(color="#e2e2e6", start=34.0, scale=110.0, max=0.86), dof=_DOF,
    sun=dict(energy=1.9, elev=50.0, az=34.0, color="#fff2e2", angle=9.0),
    ambient=dict(color="#c4cadc", strength=0.74), steps="snow", no_stars=True,
    sky=[(0.0, "#e8e6e6"), (0.12, "#d8dae0"), (0.4, "#c2c8d4"), (1.0, "#aab4c6")],
    clouds=[(0.5, "#ccd0d8"), (0.75, "#eeeef0")])
S.LOOKS["gp_class_day"] = dict(
    exposure=0.08, sat=1.07, contrast=0.05, lift=(0.006, 0.003, 0.0),
    bloom=0.28, bloom_threshold=0.94, bloom_size=0.55, haze=None, dof=_DOF,
    sun=dict(energy=3.2, elev=37.0, az=158.0, color="#fff0d2", angle=2.0),
    ambient=dict(color="#d6dcea", strength=0.72), klass="day",
    sky=[(0.0, "#eaf5fa"), (0.1, "#c4e6f8"), (0.35, "#86c6f0"), (0.8, "#569ee4")],
    clouds=[(0.5, "#e6eff6"), (0.75, "#ffffff")])
S.LOOKS["gp_class_sunset"] = dict(
    exposure=0.12, sat=1.07, contrast=0.05, lift=(0.012, 0.004, 0.0),
    bloom=0.4, bloom_threshold=0.88, bloom_size=0.6, haze=None, dof=_DOF,
    sun=dict(energy=3.8, elev=26.0, az=156.0, color="#ffab62", angle=2.5),
    ambient=dict(color="#d2aeb4", strength=0.66), klass="sunset",
    sky=[(0.0, "#ffe09a"), (0.1, "#ffbe78"), (0.26, "#f7946e"), (0.5, "#c878a0"), (1.0, "#6c5ca4")],
    clouds=[(0.5, "#f4a084"), (0.75, "#ffe0b4")])


# ------------------------------------------------------------------ 재질 (눈 쌓임 지원)
SNOW = False


def begin(snow):
    global SNOW
    SNOW = snow


def finish(n, col, edge=(0.42, 0.62)):
    """눈 룩이면 위를 보는 면을 하얗게."""
    if SNOW:
        g = n.nt.nodes.new("ShaderNodeNewGeometry")
        sp = n.nt.nodes.new("ShaderNodeSeparateXYZ")
        n.nt.links.new(g.outputs["Normal"], sp.inputs[0])
        r = n.nt.nodes.new("ShaderNodeMapRange")
        r.interpolation_type = "SMOOTHSTEP"
        r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = edge
        n.nt.links.new(sp.outputs["Z"], r.inputs["Value"])
        col = n.mix(r.outputs["Result"], col, "#f3f5f9")
    return n.done(col)


def P(name, color, rough=0.7, spec=0.25):
    def mk(nm):
        n = Nodes(nm, rough, spec)
        return finish(n, n.mix(0.0, color, color))
    return K.cached(name, mk)


def brick(name="gp_brick", cols=("#b8604c", "#ae5746", "#c26c56"), mortar="#d0927e", w=2.2, h=0.95, g=0.12):
    """붉은 큰 벽돌: x+y 로 세어 어느 쪽 벽에도 맞음. 줄눈은 굵고 대비가 낮음."""
    def mk(nm):
        n = Nodes(nm, 0.92, 0.12)
        v = n.math("DIVIDE", n.math("ADD", n.z, 0.03), h)
        row = n.math("FLOOR", v)
        u = n.math("ADD", n.math("DIVIDE", n.math("ADD", n.math("ADD", n.x, n.y), 0.37), w), n.math("MULTIPLY", n.math("FLOORED_MODULO", row, 2.0), 0.5))
        k = n.math("ADD", n.math("FLOOR", u), n.math("MULTIPLY", row, 3.0))
        a = n.math("GREATER_THAN", n.math("FLOORED_MODULO", k, 5.0), 2.5)
        b = n.math("LESS_THAN", n.math("FLOORED_MODULO", k, 7.0), 1.5)
        col = n.mix(b, n.mix(a, cols[0], cols[1]), cols[2])
        for q, s in ((u, w), (v, h)):
            f = n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FLOORED_MODULO", q, 1.0), 0.5))
            col = n.mix(n.math("GREATER_THAN", f, 0.5 - g / s / 2), col, mortar)
        return finish(n, col)
    return K.cached(name, mk)


def slab(name, c1, c2, seam, w=3.25):
    """돌계단: 큰 얼룩 + 굵은 세로 이음(대비 낮게)."""
    def mk(nm):
        n = Nodes(nm, 0.88, 0.15)
        col = n.blotch(c1, c2, 0.22)
        f = n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FLOORED_MODULO", n.math("DIVIDE", n.x, w), 1.0), 0.5))
        return finish(n, n.mix(n.math("GREATER_THAN", f, 0.5 - 0.05 / w), col, seam))
    return K.cached(name, mk)


def yard_mat(name="gp_yard"):
    """앞마당 한 장: 큰 포장돌, |x| 18.5 밖은 겨울 잔디 (재질 안에서 섞음)."""
    def mk(nm):
        n = Nodes(nm, 0.92, 0.12)
        if SNOW:
            return n.done(n.blotch("#f1f3f8", "#e4e9f2", 0.09))
        t = 4.0
        a = n.math("ADD", n.math("FLOOR", n.math("DIVIDE", n.x, t)), n.math("FLOOR", n.math("DIVIDE", n.y, t)))
        col = n.mix(n.math("GREATER_THAN", n.math("FLOORED_MODULO", a, 2.0), 0.5), "#d8cdbf", "#cec2b4")
        for q in (n.x, n.y):
            f = n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FLOORED_MODULO", n.math("DIVIDE", q, t), 1.0), 0.5))
            col = n.mix(n.math("GREATER_THAN", f, 0.5 - 0.07 / t), col, "#bfb2a4")
        ax = n.math("ABSOLUTE", n.x)
        far = n.math("MAXIMUM", n.math("GREATER_THAN", ax, 18.5), n.math("GREATER_THAN", n.y, 60.0))
        col = n.mix(far, col, n.blotch("#b9b878", "#a9ae6c", 0.10))
        return n.done(col)
    return K.cached(name, mk)


# ------------------------------------------------------------------ 모양
def place(sh, name, loc=(0, 0, 0), yaw=0.0, smooth=False):
    import bpy
    ob = S._link(bpy.data.objects.new(name, sh.done(name)))
    ob.location, ob.rotation_euler = loc, (0.0, 0.0, math.radians(yaw))
    if smooth:
        for p in ob.data.polygons:
            p.use_smooth = True
    return ob


def window(B, x, y, z0, w, h, glass, frame, bars=1, cross=0.55, sill=True):
    """벽(앞 +y, 벽면 y)에 붙은 창: 튀어나온 돌 테두리, 안쪽 유리판, 굵은 창살."""
    t = 0.42
    zc = z0 + h / 2
    B.box((x, y + 0.02, zc), (w + 0.1, 0.24, h + 0.1), glass)                     # 유리 (벽에서 0.14)
    for zz, hh in ((z0 - t / 2, t), (z0 + h + t / 2, t)):
        B.box((x, y + 0.14, zz), (w + 2 * t, 0.68, hh), frame)
    for s in (-1, 1):
        B.box((x + s * (w / 2 + t / 2), y + 0.12, zc), (t, 0.64, h), frame)
    for k in range(bars):
        B.box((x - w / 2 + w * (k + 1) / (bars + 1), y + 0.1, zc), (0.2, 0.36, h), frame)
    if cross:
        B.box((x, y + 0.08, z0 + h * cross), (w, 0.34, 0.2), frame)
    if sill:
        B.box((x, y + 0.24, z0 - t - 0.12), (w + 2 * t + 0.5, 0.96, 0.32), frame)


def bare_tree(B, x, y, s, rng, m, snowm=None):
    """잎 진 겨울나무: 굵은 줄기와 가지 두 단계 (가는 잔가지 없음)."""
    from mathutils import Vector

    def limb(p, d, L, r, lv):
        q = p + d * L
        cyl(B, tuple(p), tuple(d), r, L, m, sides=12, r1=r * 0.62)
        ball(B, tuple(q), r * 0.66, r * 0.66, r * 0.66, m, 12, 8)
        if snowm and lv:
            ball(B, tuple(q + Vector((0, 0, r * 0.6))), r * 2.1, r * 1.9, r * 1.2, snowm, 16, 9)
        if lv < 2:
            n = 4 if lv == 0 else 3
            a0 = rng.uniform(0, 6.28)
            for k in range(n):
                a = a0 + 2 * math.pi * k / n + rng.uniform(-0.3, 0.3)
                nd = (d * 0.75 + Vector((math.cos(a), math.sin(a), 0.35)) * (0.62 if lv == 0 else 0.55)).normalized()
                limb(p + d * L * (0.97 if k else 0.99), nd, L * rng.uniform(0.55, 0.72), r * 0.62, lv + 1)
    limb(Vector((x, y, -0.3)), Vector((rng.uniform(-0.06, 0.06), rng.uniform(-0.05, 0.05), 1.0)).normalized(), 5.0 * s, 0.52 * s, 0)


def fir(B, x, y, z, s, cols, trunk):
    """둥근 층이 진 상록수."""
    cyl(B, (x, y, z - 0.3), (0, 0, 1), 0.4 * s, 2.0 * s, trunk, sides=12)
    for k, (z0, r, h) in enumerate(((1.3, 2.5, 3.4), (3.3, 2.0, 3.0), (5.1, 1.45, 2.9))):
        rings = [K.oval(x, y, z + s * (z0 + h * t), r * s * q, r * s * q, 24) for t, q in ((0.0, 0.72), (0.04, 0.95), (0.12, 1.0), (0.4, 0.72), (0.75, 0.32), (0.97, 0.07), (1.0, 0.01))]
        loft(B, rings, cols[k % len(cols)])


def shrub(B, x, y, z, s, m):
    ball(B, (x, y, z + s * 0.62), s, s * 0.95, s * 0.9, m, 24, 13)


def bell(sh, m, s=1.0):
    """낡은 큰 종 (바닥 z 0 에서 위로 4.0*s)."""
    prof = ((0.0, 0.35), (1.35, 0.3), (1.78, 0.0), (1.9, 0.12), (1.72, 0.5), (1.42, 1.1), (1.22, 1.9), (1.12, 2.6), (0.86, 3.05), (0.4, 3.25), (0.32, 3.7), (0.0, 3.8))
    sh.lathe([(r * s, z * s) for r, z in prof], 1.0, m, 40)
