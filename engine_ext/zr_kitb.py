# -*- coding: utf-8 -*-
"""37편 "측정기가 고장 난 줄 알았다" 세트B(등대 방, 바닷가 절벽) 공용 부품 + 룩 (engine_ext, 2026-12).
전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음). 완전 오리지널, 글씨·상표 없음.
render/ 에 복사해서 setlib/zr_light, setlib/zr_cliff 가 import 한다. import 되면 LOOKS 에 룩을 등록한다 (sv_kita, gp_kitc, mu_kitc 부품 재사용).

룩: zr_light_night / zr_light_flash (둘 다 +table 가능), zr_cliff_eve / _fog / _clear / _dark
반짝임 방지: 부품은 0.04 이상 띄우거나 파묻음, 무늬는 큼직하게 재질 안의 색만, 반투명 재질·가는 선 없음.
"""
import math

import bpy
from mathutils import Vector

import gp_kitc as K
import mu_kitc as MU
import sets as S
import sv_kita as A

M, glow, ball, loft, oval = K.M, K.glow, K.ball, K.loft, K.oval
SB, Nodes, capsule, ss, Shape, rope = K.SB, K.Nodes, K.capsule, K.ss, A.Shape, A.rope
ramp01, drive, hoop, stone, grid_mesh, steps = A.ramp01, A.drive, A.hoop, A.stone, K.grid_mesh, K.steps
cloud, cloud_mat, sky_glow, tuft, ocean = A.cloud, A.cloud_mat, A.sky_glow, A.tuft, MU.ocean
_DOF = ((18.0, 0.0), (10.0, 2.5), (5.5, 5.0))
_NOSUN = dict(energy=0.0, elev=60.0, az=-30.0, color="#ffffff", angle=1.0, shadow=False)
TAU = 2 * math.pi


def _look(**kw):
    d = dict(sat=1.08, contrast=0.06, lift=(0.004, 0.003, 0.006), bloom=0.3, bloom_threshold=0.93, bloom_size=0.55, haze=None, dof=_DOF, sun=dict(_NOSUN), no_stars=True)
    d.update(kw)
    return d


# ------------------------------------------------------------------ 룩
S.LOOKS["zr_light_night"] = _look(
    exposure=0.3, lift=(0.010, 0.005, 0.008), ambient=dict(color="#c8a8b4", strength=0.66), zr="night",
    sky=[(0.0, "#3c549c"), (0.08, "#2c4088"), (0.3, "#1c2a64"), (1.0, "#141c48")], clouds=[(0.6, "#34488c"), (0.85, "#4860a4")])
S.LOOKS["zr_light_flash"] = _look(
    exposure=0.12, bloom=0.42, bloom_threshold=0.9, ambient=dict(color="#dce8f6", strength=0.82), zr="flash",
    sky=[(0.0, "#f6fdff"), (0.1, "#d4f0fc"), (0.35, "#a4dcfa"), (1.0, "#78c4f4")], clouds=[(0.6, "#e8f6fc"), (0.85, "#ffffff")])
S.LOOKS["zr_cliff_eve"] = _look(
    exposure=0.12, sat=1.1, bloom=0.36, haze=dict(color="#e89aa0", start=70.0, scale=330.0, max=0.6),
    sun=dict(energy=2.1, elev=30.0, az=62.0, color="#ffc890", angle=3.0), ambient=dict(color="#c0a8dc", strength=0.76), zr="eve",
    sky=[(0.0, "#ffdc96"), (0.06, "#ffbe80"), (0.17, "#fa967e"), (0.36, "#d87ca2"), (0.65, "#9870b8"), (1.0, "#6460ac")],
    clouds=[(0.62, "#f09890"), (0.85, "#ffcaa4")])
S.LOOKS["zr_cliff_fog"] = _look(
    exposure=0.02, sat=1.0, bloom=0.2, haze=dict(color="#ccd2da", start=26.0, scale=70.0, max=0.9),
    sun=dict(energy=1.3, elev=55.0, az=36.0, color="#f4f2ee", angle=9.0), ambient=dict(color="#bcc6d6", strength=0.82), zr="fog",
    sky=[(0.0, "#ced4dc"), (0.2, "#c2cad4"), (1.0, "#aab4c2")], clouds=[(0.5, "#c4ccd6"), (0.8, "#d8dee4")])
S.LOOKS["zr_cliff_clear"] = _look(
    exposure=0.0, sat=1.12, bloom=0.22, bloom_threshold=0.96, haze=dict(color="#c4e8f8", start=90.0, scale=380.0, max=0.55),
    sun=dict(energy=3.0, elev=48.0, az=36.0, color="#fff2d6", angle=2.0), ambient=dict(color="#b4d0f2", strength=0.74), zr="clear",
    sky=[(0.0, "#c6ecfa"), (0.08, "#92d6f8"), (0.3, "#48aef2"), (1.0, "#1f7ce0")], clouds=[(0.97, "#48aef2"), (1.0, "#48aef2")])
S.LOOKS["zr_cliff_dark"] = _look(
    exposure=0.1, sat=1.08, bloom=0.3, haze=dict(color="#9c80b4", start=70.0, scale=300.0, max=0.62),
    sun=dict(energy=1.7, elev=42.0, az=40.0, color="#ffe0d0", angle=4.0), ambient=dict(color="#a498d0", strength=0.78), zr="dark",
    sky=[(0.0, "#e2a8b8"), (0.08, "#bc86b4"), (0.26, "#7e62a4"), (0.6, "#54488c"), (1.0, "#3e3a78")], clouds=[(0.62, "#74589c"), (0.85, "#9870b0")])


def P(name, color, rough=0.85, spec=0.12):
    return M("zr_" + name, color, rough, spec=spec)


def lamp(loc, col, energy, r=1.0, shadow=False):
    L = A.lamp(loc, col, energy, r)
    L.data.use_shadow = shadow
    L.data.specular_factor = 0.15
    return L


def down(loc, col, energy, r=1.5):
    """천장에서 아래로만 비추는 빛 (천장에 하얀 얼룩이 생기지 않음)."""
    ld = bpy.data.lights.new("zr_down", "SPOT")
    ld.energy, ld.color, ld.spot_size, ld.spot_blend, ld.shadow_soft_size = energy, S.hexcol(col)[:3], math.radians(150), 1.0, r
    ld.use_shadow, ld.specular_factor = False, 0.1
    ob = S._link(bpy.data.objects.new("zr_down", ld))
    ob.location = loc
    return ob


def key(loc, to, col, energy, r=1.6):
    """얼굴을 비추는 큰 빛 (그림자 있음, 천장은 안 비춤)."""
    ob = down(loc, col, energy, r)
    ob.name, ob.data.name = "zr_key", "zr_key"
    ob.data.use_shadow, ob.data.spot_size, ob.data.spot_blend = True, math.radians(120), 0.6
    ob.rotation_euler = (Vector(to) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return ob


def box(sh, x0, x1, y0, y1, z0, z1, m, bv=0.06):
    sh.prism(rect(x0, x1, z0, z1), y0, y1, m, bv)


def link(sh, name, loc=(0, 0, 0), yaw=0.0):
    ob = S._link(bpy.data.objects.new(name, sh.done(name)))
    ob.location, ob.rotation_euler = loc, (0, 0, yaw)
    return ob


def rect(x0, x1, z0, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def rrect(cx, cz, w, h, r, n=5):
    """모서리가 둥근 네모 (x, z), 반시계."""
    q = []
    for k, (sx, sz) in enumerate(((1, -1), (1, 1), (-1, 1), (-1, -1))):
        for i in range(n + 1):
            a = -math.pi / 2 + math.pi / 2 * (k + i / n)
            q.append((cx + sx * (w / 2 - r) + r * math.cos(a), cz + sz * (h / 2 - r) + r * math.sin(a)))
    return q


def disc(cx, cz, rx, rz=None, n=32, a0=0.0, a1=TAU):
    rz = rx if rz is None else rz
    full = abs(a1 - a0 - TAU) < 1e-6
    return [(cx + rx * math.cos(a0 + (a1 - a0) * k / n), cz + rz * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n if full else n + 1)]


def star(cx, cz, r, q=0.5):
    return [(cx + r * (1 if k % 2 == 0 else q) * math.sin(TAU * k / 10) * -1, cz + r * (1 if k % 2 == 0 else q) * math.cos(TAU * k / 10)) for k in range(10)]

def heart(cx, cz, r, n=36):
    q = []
    for k in range(n):
        t = TAU * k / n
        q.append((cx - r * math.sin(t) ** 3, cz + r * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16))
    return q


def surface(name, rows, mat, close=True, smooth=True):
    """점 고리들(rows)을 이은 면 하나. close: 고리를 닫음."""
    n = len(rows[0])
    vs = [p for r in rows for p in r]
    fs = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(rows) - 1) for j in range(n if close else n - 1)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = smooth
    me.update()
    return S._link(bpy.data.objects.new(name, me))


def ring(name, rows, mat):
    """가운데가 뚫린 고리 (단면을 끝까지 이어 닫음). 단면이 꺾인 곳은 각지게."""
    ob = surface(name, rows + rows[:1], mat)
    md = ob.modifiers.new("e", "EDGE_SPLIT")
    md.split_angle = math.radians(40)
    ob.visible_shadow = False
    return ob


def no_sky_clouds():
    """하늘에 그려지는 옅은 구름 무늬를 끔 (구름 하나 없는 하늘)."""
    w = bpy.context.scene.world
    for nd in (w.node_tree.nodes if w else ()):
        if nd.type == "VALTORGB" and len(nd.color_ramp.elements) == 2 and abs(nd.color_ramp.elements[0].position - 0.48) < 1e-3 and abs(nd.color_ramp.elements[1].position - 0.62) < 1e-3:
            nd.color_ramp.elements[1].color = (0, 0, 0, 1)


def front_fill(col, e):
    L = K.front_fill(col, e)
    L.data.specular_factor = 0.0
    return L


def back_fill(col, e):
    """반대 샷에서 얼굴이 어둡지 않게."""
    bk = S.sun(e, 24.0, 180.0, col, 20.0, False)
    bk.name, bk.data.specular_factor = "zr_back", 0.0
