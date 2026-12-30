# -*- coding: utf-8 -*-
"""43편 "레벨 1만 뽑는 길드" 세트B(유채꽃 들판 lg_field, 칠십 년 전 숲 lg_forest) 공용 부품 + 룩 + 무리 (engine_ext, 2026-12).
전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음). 지어낸 동화풍 나라, 실제 상표·건물·캐릭터 없음, 글자 없음.

render/ 에 복사해서 setlib/lg_field, setlib/lg_forest 가 import 한다. import 되면 LOOKS 에 룩을 등록한다. (kk_kita, kk_kitb, sv_kita, gp_kitc 필요)
룩: lg_field_day _storm _gold / lg_forest_old _dark
소품: lg_queue, lg_army (kingdom_props 끝에서 BUILDERS / SIZES 에 합침)
움직임은 프레임 식 드라이버 (48프레임 반복). 모든 인물의 배는 평평함(네모난 옷판). 붙는 부품은 0.06 이상 띄우거나 파묻음.
"""
import math
import random

import bpy
from mathutils import Vector

import gp_kitc as G
import kk_kita as KA
import kk_kitb as J
import sets as S
import sv_kita as V
import yg_kita as YG

K, W, A = J.K, J.W, J.A
P, M, SB, drive = J.P, J.M, J.SB, J.drive
Shape, stone, hoop, grid_mesh, steps, ss, Nodes, Stamp = V.Shape, V.stone, V.hoop, V.grid_mesh, V.steps, V.ss, V.Nodes, YG.Stamp
loft, ball, capsule, sky_glow = K.loft, K.ball, K.capsule, V.sky_glow
TAU = 2 * math.pi
LEAFC, STEMC = "#8cc63f", "#5e9a34"


# ------------------------------------------------------------------ 룩
def _look(name, tone, **k):
    d = dict(sat=1.08, contrast=0.05, lift=(0.002, 0.003, 0.004), bloom=0.24, bloom_threshold=0.95, bloom_size=0.5, dof=J._DOF, lg=tone, no_stars=True)
    d.update(k)
    S.LOOKS[name] = d


def _sun(e, el, az, c, a=2.5):
    return dict(energy=e, elev=el, az=az, color=c, angle=a)


_look("lg_field_day", "day", exposure=-0.04, sat=1.1, haze=dict(color="#d8e6fa", start=70.0, scale=380.0, max=0.5), sun=_sun(2.3, 46.0, 38.0, "#fff0d0"),
      ambient=dict(color="#b8cbea", strength=0.66), sky=J._DAY, clouds=J._DAYC)
_look("lg_field_storm", "storm", exposure=0.06, sat=1.04, lift=(0.002, 0.002, 0.008), haze=dict(color="#8c90b8", start=60.0, scale=300.0, max=0.6), sun=_sun(1.5, 42.0, 34.0, "#ffeeda", 7.0),
      ambient=dict(color="#a8a8cc", strength=0.66), sky=[(-0.2, "#b4b0cc"), (0.0, "#a8a6c8"), (0.12, "#8486b2"), (0.4, "#5e6296"), (1.0, "#454a7c")], clouds=[(0.45, "#6c70a4"), (0.75, "#9a9cc4")])
_look("lg_field_gold", "gold", exposure=0.04, sat=1.08, lift=(0.010, 0.005, 0.002), bloom=0.32, bloom_threshold=0.9, bloom_size=0.6, haze=dict(color="#ffd8b0", start=60.0, scale=330.0, max=0.55),
      sun=_sun(2.1, 30.0, 44.0, "#ffd096", 3.0), ambient=dict(color="#c8b4cc", strength=0.74),
      sky=[(-0.2, "#fff0c8"), (0.0, "#ffe4ac"), (0.1, "#ffcc8c"), (0.26, "#f8b09c"), (0.55, "#c4a4cc"), (1.0, "#8498d0")], clouds=[(0.55, "#ffd0a4"), (0.8, "#fff0d0")])
_look("lg_forest_old", "old", exposure=0.1, sat=1.04, lift=(0.014, 0.008, 0.004), bloom=0.36, bloom_threshold=0.88, bloom_size=0.65, haze=dict(color="#ffd2b4", start=20.0, scale=80.0, max=0.76),
      sun=_sun(2.0, 40.0, 40.0, "#ffe0b4", 4.0), ambient=dict(color="#dcc0c0", strength=0.78),
      sky=[(-0.2, "#ffe6cc"), (0.0, "#ffdcc0"), (0.15, "#ffccb0"), (0.45, "#f8bcb4"), (1.0, "#dcb4cc")], clouds=[(0.55, "#ffd8c0"), (0.8, "#fff0e0")])
_look("lg_forest_dark", "dark", exposure=0.12, sat=1.04, lift=(0.004, 0.002, 0.010), bloom=0.3, bloom_threshold=0.92, bloom_size=0.55, haze=dict(color="#4c4a80", start=18.0, scale=80.0, max=0.75),
      sun=_sun(0.9, 44.0, -36.0, "#c0c8ff", 4.0), ambient=dict(color="#7c80b8", strength=0.6),
      sky=[(-0.2, "#5c5490"), (0.0, "#585090"), (0.15, "#444480"), (0.5, "#30346a"), (1.0, "#242a58")], clouds=[(0.5, "#444680"), (0.8, "#5c5c98")])
CLOUD = {"day": ("#ffffff", "#c8def4"), "storm": ("#b4b4d4", "#6a6c9c"), "gold": ("#fff0d4", "#f4b89c")}
MOUNT = {"day": ("#8f96d6", "#a6b0e4", "#c0caf0"), "storm": ("#5c609c", "#6c70a8", "#8084b4"), "gold": ("#a88cc0", "#c49cbc", "#e4b4b4")}
FILL = {"day": ("#fff2e4", 0.35), "storm": ("#ffeada", 0.85), "gold": ("#ffe8d0", 0.6), "old": ("#fff0e0", 1.0), "dark": ("#ffe8d8", 0.75)}


# ------------------------------------------------------------------ 공용 부품
def box(sh, x0, x1, y0, y1, z0, z1, m, bv=0.06):
    sh.prism([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], y0, y1, m, bv)


def link(sh, name, loc=(0, 0, 0), yaw=0.0):
    ob = S._link(bpy.data.objects.new(name, sh.done(name)))
    ob.location, ob.rotation_euler = loc, (0, 0, math.radians(yaw))
    return ob


def arch(cx, q, z, n=16, z0=0.0):
    return [(cx - q, z0), (cx + q, z0), (cx + q, z)] + [(cx + q * math.cos(math.pi * k / n), z + q * math.sin(math.pi * k / n)) for k in range(1, n)] + [(cx - q, z)]


def tube(B, pts, rad, m, n=24):
    """점들을 따라가는 관. rad 는 점마다 반지름."""
    ps, sec, u = [Vector(p) for p in pts], [], None
    for i, p in enumerate(ps):
        t = (ps[min(i + 1, len(ps) - 1)] - ps[max(i - 1, 0)]).normalized()
        u = t.orthogonal().normalized() if u is None else (u - t * u.dot(t)).normalized()
        w = t.cross(u)
        sec.append([tuple(p + rad[i] * (math.cos(TAU * k / n) * u + math.sin(TAU * k / n) * w)) for k in range(n)])
    loft(B, sec, m)


def light(kind, loc, to, col, energy, r=1.5, angle=140.0, blend=1.0, shadow=False):
    ld = bpy.data.lights.new("lg_" + kind, kind)
    ld.energy, ld.color, ld.shadow_soft_size, ld.use_shadow, ld.specular_factor = energy, S.hexcol(col)[:3], r, shadow, 0.08
    if kind == "SPOT":
        ld.spot_size, ld.spot_blend = math.radians(angle), blend
    ob = S._link(bpy.data.objects.new("lg_" + kind, ld))
    ob.location = loc
    if to is not None:
        ob.rotation_euler = (Vector(to) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return ob


def fills(t, back=0.7):
    f = K.front_fill(*FILL[t])
    f.data.specular_factor = 0.0
    b = S.sun(back, 24.0, 180.0, FILL[t][0], 20.0, False)                                    # 반대 샷에서 얼굴이 어둡지 않게
    b.name, b.data.specular_factor = "lg_back", 0.0


def slab(B, secs, m, n=56, e=0.36, at=None):
    """납작한 옷판: 모서리만 둥근 네모 단면 [(높이, 반폭, 반두께, 앞뒤 자리)] 을 이어 붙임. 배가 나오지 않음."""
    sp = lambda v: math.copysign(abs(v) ** e, v)                                             # noqa: E731
    at = at or (lambda u, v, w: (u, v, w))
    loft(B, [[at(hx * sp(math.cos(TAU * (k + 0.5) / n)), y0 + hy * sp(math.sin(TAU * (k + 0.5) / n)), z) for k in range(n)] for z, hx, hy, y0 in secs], m)


def leaf(B, p, d, up, L, w, m, t=0.09, n=24):
    """끝이 둥근 떡잎 한 장: p 에서 d 쪽으로 길이 L, 넓이 w. up 은 잎 윗면 쪽."""
    p, d = Vector(p), Vector(d).normalized()
    s = d.cross(Vector(up)).normalized()
    nn = s.cross(d)
    sec = []
    for u, q in ((0.0, 0.16), (0.12, 0.34), (0.3, 0.72), (0.5, 0.97), (0.68, 1.0), (0.83, 0.82), (0.94, 0.5), (0.995, 0.12)):
        c = p + d * (L * u) + nn * (0.16 * L * math.sin(math.pi * u * 0.8))
        sec.append([tuple(c + s * (w * q * math.cos(TAU * k / n)) + nn * (t * max(q, 0.35) * math.sin(TAU * k / n) + 0.10 * w * q * math.cos(TAU * k / n) ** 2)) for k in range(n)])
    loft(B, sec, m)


def sprout(B, x, y, z, s, yaw=0.0):
    """떡잎: 연두 잎 두 장이 V 로 벌어진 새싹 (높이 약 1.5 s)."""
    c, r = math.cos(yaw), math.sin(yaw)
    tube(B, [(x, y, z - 0.15 * s), (x + 0.02 * s, y, z + 0.35 * s), (x, y, z + 0.78 * s)], [0.11 * s, 0.09 * s, 0.09 * s], P(STEMC, 0.8, 0.1), 18)
    for k in (-1, 1):
        leaf(B, (x, y, z + 0.72 * s), (k * c * 0.8, k * r * 0.8, 0.62), (-k * c * 0.62, -k * r * 0.62, 0.8), 0.98 * s, 0.33 * s, P(LEAFC, 0.75, 0.12), 0.08 * s)


# ------------------------------------------------------------------ 유채꽃
YEL = ("#ffd83a", "#ffe25c", "#f8c828")


def rape_near(seed):
    """가까운 유채꽃 한 포기 (폭 약 1.7, 높이 약 2.6): 굵은 줄기 셋, 넓은 잎, 네 잎 꽃이 둥글게 모인 송이."""
    def fn(B):
        rng = random.Random(seed)
        gm, gl = P("#6aa83e", 0.9, 0.06), (P("#78b848", 0.92, 0.05), P("#88c654", 0.92, 0.05))
        ym = [P(c, 0.85, 0.08) for c in YEL]
        for k in range(4):
            a = TAU * k / 4 + rng.uniform(-0.3, 0.3) + 0.5
            h = rng.uniform(1.7, 2.35) if k else 2.45
            r = 0.52 if k else 0.05
            top = Vector((r * 1.25 * math.cos(a), r * 1.1 * math.sin(a), h))
            tube(B, [(0.3 * r * math.cos(a), 0.3 * r * math.sin(a), -0.15), (0.75 * r * math.cos(a), 0.7 * r * math.sin(a), h * 0.5), tuple(top)], [0.09, 0.08, 0.07], gm, 8)
            for j in range(2):
                b = a + 2.2 * j + rng.uniform(-0.4, 0.4)
                leaf(B, (0.6 * r * math.cos(a), 0.6 * r * math.sin(a), h * (0.12 + 0.24 * j)), (math.cos(b), math.sin(b), 0.75), (-math.cos(b), -math.sin(b), 1.2), 0.95 - 0.2 * j, 0.24, gl[(k + j) % 2], 0.06, 12)
            for j in range(9):                                                                # 둥근 꽃송이
                zz = 1 - 1.35 * (j + 0.5) / 9
                q, b = math.sqrt(max(0.0, 1 - zz * zz)), j * 2.39996 + k
                n = Vector((math.cos(b) * q, math.sin(b) * q, zz))
                c = top + Vector((n.x * 0.32, n.y * 0.32, n.z * 0.3 + 0.12))
                u = n.orthogonal().normalized()
                v = n.cross(u)
                sec = []                                                                      # 네 잎 꽃 한 송이: 네 갈래로 볼록한 단추 모양
                for q2, h2 in ((0.8, -0.05), (1.0, 0.03), (0.72, 0.105), (0.26, 0.085)):
                    sec.append([tuple(c + (u * math.cos(e) + v * math.sin(e)) * (0.185 * q2 * (1 + 0.2 * math.cos(4 * e))) + n * h2) for e in (TAU * i / 16 + 0.0 for i in range(16))])
                loft(B, sec, ym[(j + k) % 2], False, True)
                ball(B, tuple(c + n * 0.095), 0.055, 0.055, 0.05, ym[2], 8, 5)
            ball(B, tuple(top + Vector((0, 0, 0.1))), 0.28, 0.28, 0.26, ym[2], 14, 8)
    return fn


def rape_far(seed, lite=False):
    """먼 유채꽃 덤불 (폭 약 3.4, 높이 약 2.2): 초록 밑동 위로 노란 뭉치. lite 는 더 멀리 있는 것."""
    n, g, r2 = (7, 10, 6) if lite else (9, 14, 8)
    def fn(B):
        rng = random.Random(seed)
        ym = [P(c, 0.92, 0.05) for c in YEL]
        ball(B, (0, 0, 0.45), 1.75, 1.15, 0.95, P("#78b044", 0.95, 0.04), *((14, 7) if lite else (20, 10)))
        for j in range(n):
            a, q = j * 2.39996, math.sqrt((j + 0.3) / n)
            r = rng.uniform(0.47, 0.62) * (1.12 if lite else 1.0)
            ball(B, (1.35 * q * math.cos(a), 0.85 * q * math.sin(a), 1.75 - 0.62 * q * q + rng.uniform(-0.1, 0.12)), r, r, r * 0.82, ym[j % 3 if j % 4 else 0], g, r2)
    return fn


def merged(name, st, places):
    """본(Stamp)을 여러 자리에 복사해 한 덩이 메시로 합침 (물체 수를 줄여 빨리 그려지게). places [(본 번호, x, y, z, 크기, yaw)]."""
    import numpy as np
    src = []
    for q in st:
        vs, fs, mi, o = [], [], [], 0
        for ob in q.obs:
            me = ob.data
            vs += [tuple(ob.matrix_basis @ v.co) for v in me.vertices]
            fs += [tuple(i + o for i in p.vertices) for p in me.polygons]
            mi += [me.materials[p.material_index] for p in me.polygons]
            o += len(me.vertices)
        src.append((np.array(vs), fs, mi))
    mats = list(dict.fromkeys(m for _, _, mi in src for m in mi))
    ix = {m: i for i, m in enumerate(mats)}
    V2, F2, M2, o = [], [], [], 0
    for k, x, y, z, s, a in places:
        vs, fs, mi = src[k]
        c, d = math.cos(a) * s, math.sin(a) * s
        V2.append(np.stack([x + vs[:, 0] * c - vs[:, 1] * d, y + vs[:, 0] * d + vs[:, 1] * c, z + vs[:, 2] * s], 1))
        F2 += [tuple(i + o for i in f) for f in fs]
        M2 += [ix[m] for m in mi]
        o += len(vs)
    me = bpy.data.meshes.new(name)
    me.from_pydata(np.concatenate(V2).tolist(), [], F2)
    for m in mats:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", M2)
    me.polygons.foreach_set("use_smooth", [True] * len(F2))
    me.update()
    return S._link(bpy.data.objects.new(name, me))


def scatter(name, st, spots, rng, s0=0.85, s1=1.15):
    """자리마다 본을 번갈아 놓고 한 덩이로 합침. spots [(x, y, z[, 크기])]."""
    return merged(name, st, [(i * 7 % len(st), p[0], p[1], p[2], (p[3] if len(p) > 3 else 1.0) * rng.uniform(s0, s1), rng.uniform(-0.6, 0.6)) for i, p in enumerate(spots)])


# ------------------------------------------------------------------ 단순한 사람 (키 약 3.9, 발 원점, 앞 +y, 배는 평평한 판)
SKIN = ("#efbe96", "#d0946a", "#f0c8a4")
HAIR = ("#5a3a2c", "#c07840", "#3a3440", "#e0b060", "#8c4a38", "#a89c98", "#6c5a88")


def face(B, hz, mood, ink, mouth):
    for k in (-1, 1):
        ball(B, (0.21 * k, 0.535, hz + 0.02), 0.078, 0.055, 0.108, ink, 24, 16)
    if mood == "open":
        ball(B, (0, 0.505, hz - 0.235), 0.17, 0.06, 0.085, mouth, 30, 18)
    else:
        ps = [(0.12 * math.cos(math.pi * k / 8), 0.553, hz - 0.17 - 0.07 * math.sin(math.pi * k / 8)) for k in range(9)]
        for a, b in zip(ps, ps[1:]):
            capsule(B, a, b, 0.03, mouth, 12)


def hairdo(B, hz, kind, m):
    """결이 보이는 머리: 뒤통수 + 굵은 가닥. 앞머리 끝은 눈썹 위."""
    ball(B, (0, -0.12, hz + 0.1), 0.62, 0.6, 0.57, m, 54, 32)
    for j in range(7):                                                                        # 앞머리 가닥
        u = (j - 3) / 3
        capsule(B, (0.1 * u, 0.12, hz + 0.62), (0.5 * u, 0.44 - 0.2 * u * u, hz + 0.33 - 0.06 * abs(u)), 0.12, m, 18)
    if kind == 0:                                                                             # 위로 뻗친 층
        for j in range(8):
            a = TAU * j / 8
            capsule(B, (0.3 * math.cos(a), -0.12 + 0.3 * math.sin(a), hz + 0.45), (0.5 * math.cos(a + 0.3), -0.16 + 0.48 * math.sin(a + 0.3), hz + 0.68), 0.13, m, 18)
    elif kind == 1:                                                                           # 긴 머리
        for j in range(7):
            a = math.pi * (1.0 + j / 6)
            capsule(B, (0.5 * math.cos(a), -0.1 + 0.45 * math.sin(a), hz + 0.1), (0.52 * math.cos(a), -0.12 + 0.46 * math.sin(a), hz - 0.72), 0.17, m, 20)
    elif kind == 2:                                                                           # 묶은 머리
        ball(B, (0, -0.68, hz + 0.34), 0.2, 0.2, 0.2, m, 26, 16)
        tube(B, [(0, -0.72, hz + 0.34), (0, -0.98, hz + 0.1), (0, -0.98, hz - 0.4), (0, -0.88, hz - 0.72)], [0.18, 0.24, 0.19, 0.04], m, 22)
    elif kind == 3:                                                                           # 올림머리
        ball(B, (0, -0.14, hz + 0.76), 0.27, 0.27, 0.25, m, 32, 20)
        hoop(B, (0, -0.14, hz + 0.6), (0, 0, 1), 0.2, 0.08, m, 32, 12)


def group(objs, name, parent, loc=(0, 0, 0)):
    """부품들을 한 점(관절)에 묶음."""
    e = S._link(bpy.data.objects.new(name, None))
    e.location, e.parent = loc, parent
    for o in objs:
        o.parent = e
    return e


COAT = ("#e88c6c", "#6cacd0", "#f0c45c", "#b094d0", "#78b89c", "#e09cb8", "#5c88b8", "#d87864")
PANT = ("#7c6454", "#54648c", "#8c7050", "#5c7c74", "#84607c")


def queuer(name, i, parent, x, y, yaw, s):
    """줄 선 사람: 배낭, 망토, 모자, 보따리가 저마다 다름."""
    B = SB(name)
    c, pn, sk = P(COAT[i * 3 % 8], 0.92, 0.05), P(PANT[i * 2 % 5], 0.92, 0.05), P(SKIN[(i * 2 + i // 4) % 3], 0.8, 0.1)
    hr, boot, belt, lea = P(HAIR[(i * 4 + i // 7) % 7], 0.75, 0.14), P("#6c4a3c", 0.82, 0.1), P("#7a5238", 0.8, 0.12), P("#b07c4c", 0.85, 0.1)
    for k in (-1, 1):
        ball(B, (0.27 * k, 0.1, 0.17), 0.23, 0.36, 0.19, boot, 32, 20)
        capsule(B, (0.27 * k, 0.0, 0.32), (0.25 * k, 0.0, 1.1), 0.21, pn, 24)
        hoop(B, (0.27 * k, 0.0, 0.46), (0, 0, 1), 0.2, 0.08, boot, 32, 12)
    slab(B, [(0.92, 0.5, 0.31, 0), (0.98, 0.56, 0.34, 0), (1.4, 0.53, 0.34, 0), (1.9, 0.55, 0.34, 0), (2.2, 0.54, 0.33, 0), (2.36, 0.42, 0.28, 0), (2.44, 0.2, 0.18, 0)], c)
    slab(B, [(1.32, 0.58, 0.38, 0), (1.35, 0.61, 0.41, 0), (1.49, 0.61, 0.41, 0), (1.52, 0.58, 0.38, 0)], belt)
    hz = 2.94
    ball(B, (0, 0, hz), 0.56, 0.56, 0.55, sk, 56, 34)
    kind = i % 4
    hat = (i * 5 + i // 5) % 4
    if hat == 0:                                                                              # 챙 넓은 모자
        ball(B, (0, -0.12, hz + 0.02), 0.6, 0.57, 0.5, hr, 48, 28)
        W.lathe(B, 0, -0.06, [(0.5, hz + 0.32), (0.98, hz + 0.27), (1.04, hz + 0.33), (0.96, hz + 0.4), (0.58, hz + 0.43), (0.52, hz + 0.78), (0.36, hz + 0.92), (0.03, hz + 0.95)], lea, 52)
        hoop(B, (0, -0.06, hz + 0.5), (0, 0, 1), 0.54, 0.09, P(COAT[(i + 2) % 8], 0.9, 0.05), 48, 12)
    elif hat == 1:                                                                            # 두건
        ball(B, (0, -0.13, hz + 0.1), 0.66, 0.63, 0.6, P(COAT[(i + 5) % 8], 0.92, 0.05), 52, 30)
        slab(B, [(2.26, 0.5, 0.36, -0.02), (2.36, 0.56, 0.42, -0.02), (2.5, 0.44, 0.38, -0.03)], P(COAT[(i + 5) % 8], 0.92, 0.05))
    else:
        hairdo(B, hz, (i + i // 4) % 4, hr)
    if hat != 1:
        hoop(B, (0, 0, 2.38), (0, 0, 1), 0.3, 0.12, P("#f4e8cc", 0.92, 0.05), 40, 12)
    face(B, hz, "open" if i % 3 == 0 else "smile", P("#2c2630", 0.5, 0.2), P("#8c3c44", 0.8, 0.08))
    if kind in (0, 2):                                                                        # 배낭과 침낭
        stone(B, (0, -0.68, 1.78), 0.46, 0.3, 0.5, lea, 0.45, 0.0, 28, 14)
        capsule(B, (-0.46, -0.66, 2.42), (0.46, -0.66, 2.42), 0.2, P(COAT[(i + 3) % 8], 0.92, 0.05), 24)
        for k in (-1, 1):
            tube(B, [(0.36 * k, -0.45, 2.3), (0.36 * k, 0.0, 2.45), (0.35 * k, 0.33, 2.16), (0.37 * k, 0.37, 1.74), (0.5 * k, 0.24, 1.5)], [0.075] * 5, belt, 14)
    elif kind == 1:                                                                           # 망토
        cm = P(COAT[(i + 4) % 8], 0.92, 0.05)
        slab(B, [(0.72, 0.72, 0.1, -0.62), (0.8, 0.74, 0.12, -0.6), (1.6, 0.62, 0.12, -0.52), (2.2, 0.5, 0.12, -0.42), (2.36, 0.4, 0.1, -0.36)], cm)
    wave = i % 4 == 3 or i in (0, 6)
    for k in (-1, 1):
        if k == 1 and wave:
            continue
        capsule(B, (0.6 * k, 0.0, 2.14), (0.8 * k, 0.08, 1.6), 0.18, c, 22)
        capsule(B, (0.8 * k, 0.08, 1.6), (0.76 * k, 0.4, 1.3), 0.16, c, 22)
        ball(B, (0.75 * k, 0.52, 1.23), 0.18, 0.19, 0.18, sk, 28, 18)
    if kind == 3:                                                                             # 손에 든 보따리
        ball(B, (-0.78, 0.56, 0.78), 0.34, 0.32, 0.32, P(COAT[(i + 6) % 8], 0.92, 0.05), 32, 20)
        capsule(B, (-0.77, 0.54, 1.0), (-0.75, 0.52, 1.24), 0.09, P(COAT[(i + 6) % 8], 0.92, 0.05), 16)
    root = group(B.build(shadows=True), name, parent, (x, y, 0))
    root.scale = (s, s, s)
    root.rotation_euler[2] = math.radians(yaw)
    drive(root, "rotation_euler", "%.4f*sin(%d*frame*2*pi/48+%.2f)" % (math.radians(2.0), 1 + i % 2, 1.7 * i), 1)
    if wave:                                                                                  # "저요!" 흔드는 팔
        H = SB(name + "a")
        capsule(H, (0, 0, 0), (0.3, 0.06, 0.6), 0.18, c, 22)
        capsule(H, (0.3, 0.06, 0.6), (0.26, 0.12, 1.2), 0.155, c, 22)
        ball(H, (0.25, 0.13, 1.38), 0.2, 0.17, 0.22, sk, 28, 18)
        e = group(H.build(shadows=True), name + "a", root, (0.58, 0.0, 2.12))
        drive(e, "rotation_euler", "0.10+0.20*sin(3*frame*2*pi/48+%.2f)" % (1.3 * i), 1)


def queue(name, parent):
    """길드 문 앞의 뱀처럼 굽은 줄 (맨 앞사람이 y 0, 뒤로 -y 8). 모두 줄 앞쪽을 보며 얼굴은 +y 쪽."""
    pts = []
    for r, y in enumerate((0.0, -2.65, -5.3, -8.0)):                                          # 줄 네 겹, 끝은 둥글게 돌아감
        d = 1 if r % 2 == 0 else -1
        pts += [(d * x, y) for x in (-4.5, -2.0, 1.0, 4.0, 5.4)]
        if r < 3:
            pts += [(d * 6.0, y - 1.32)]
    ln = [0.0]
    for a, b in zip(pts, pts[1:]):
        ln.append(ln[-1] + math.dist(a, b))
    for i in range(16):
        q = (ln[-1] - 1.2) * i / 15
        j = max(k for k in range(len(pts) - 1) if ln[k] <= q)
        u = (q - ln[j]) / (ln[j + 1] - ln[j])
        a, b = pts[j], pts[j + 1]
        dx = (a[0] - b[0]) / (ln[j + 1] - ln[j])                                              # 앞사람 쪽
        queuer("%s%d" % (name, i), i, parent, a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, -34.0 * dx, 1.04 + 0.06 * ((i * 7) % 3 - 1))


ARM = (("#e8b53a", "#b83a48"), ("#a8bcd8", "#3c64a8"), ("#d88c50", "#f0e0bc"), ("#e8b53a", "#5c4c90"), ("#88b8a8", "#d8785c"))


def soldier(name, i, parent, x, y, s):
    """달리는 용사: 뭉툭한 장난감 갑옷과 무기, 뒤에는 망토와 둥근 방패."""
    c1, c2 = ARM[(i * 2 + i // 5) % 5]
    m, t, sk = P(c1, 0.42, 0.4), P(c2, 0.9, 0.06), P(SKIN[(i * 2 + i // 3) % 3], 0.8, 0.1)
    dk, cr, wd = P("#5c4a48", 0.8, 0.12), P("#f2e6c8", 0.85, 0.08), P("#a8744c", 0.82, 0.1)
    ph, kind = 2.4 * i, (i + i // 4) % 4
    root = group([], name, parent, (x, y, 0))
    root.scale = (s, s, s)
    w = "3*frame*2*pi/48+%.2f" % ph
    drive(root, "location", "0.16*abs(sin(%s))*%.2f" % (w, s), 2)
    B = SB(name + "b")                                                                       # 몸통: 평평한 갑옷판
    slab(B, [(0.98, 0.5, 0.32, 0), (1.04, 0.58, 0.38, 0), (1.42, 0.55, 0.36, 0)], t)
    slab(B, [(1.34, 0.54, 0.36, 0), (1.4, 0.58, 0.4, 0), (1.9, 0.6, 0.4, 0), (2.2, 0.6, 0.39, 0), (2.36, 0.46, 0.32, 0), (2.44, 0.22, 0.2, 0)], m)
    slab(B, [(1.3, 0.6, 0.42, 0), (1.33, 0.64, 0.46, 0), (1.47, 0.64, 0.46, 0), (1.5, 0.6, 0.42, 0)], dk)
    for k in (-1, 1):
        ball(B, (0.68 * k, 0.0, 2.2), 0.3, 0.33, 0.25, m, 36, 22)
    hz = 2.94
    ball(B, (0, 0, hz), 0.56, 0.56, 0.55, sk, 56, 34)
    face(B, hz, "open", P("#2c2630", 0.5, 0.2), P("#8c3c44", 0.8, 0.08))
    if i % 3 != 2:                                                                            # 둥근 투구와 술
        loft(B, [[(0.02 + q * 0.66 * math.cos(TAU * k / 52), -0.06 + q * 0.65 * math.sin(TAU * k / 52), hz + z) for k in range(52)] for q, z in ((0.9, 0.2), (1.0, 0.22), (1.0, 0.32), (0.94, 0.44), (0.76, 0.62), (0.45, 0.76), (0.04, 0.81))], m)
        ball(B, (0, -0.2, hz + 0.02), 0.6, 0.5, 0.44, m, 44, 26)
        for j in range(5):
            a = math.pi * (0.42 + 0.14 * j)
            ball(B, (0, -0.1 + 0.72 * math.cos(a), hz + 0.16 + 0.76 * math.sin(a)), 0.14, 0.2, 0.19, t, 26, 16)
    else:
        hairdo(B, hz, (i // 3) % 4, P(HAIR[(i * 4) % 7], 0.75, 0.14))
    if kind == 1:                                                                             # 등에 멘 둥근 방패
        for q, y0, y1, mm in ((0.74, -0.86, -0.66, m), (0.58, -0.96, -0.7, t), (0.24, -1.08, -0.8, m)):
            tube(B, [(0, y1, 1.75), (0, y0 + 0.06, 1.75), (0, y0, 1.75)], [q * 0.98, q, q * 0.9], mm, 48)
    body = group(B.build(shadows=True), name + "b", root)
    body.rotation_euler[0] = math.radians(-9)
    if kind != 1:                                                                             # 펄럭이는 망토
        C = SB(name + "c")
        slab(C, [(-1.72, 0.84, 0.09, -0.5), (-1.64, 0.88, 0.11, -0.48), (-0.9, 0.74, 0.11, -0.24), (-0.2, 0.54, 0.11, -0.04), (0.02, 0.44, 0.09, 0.0)], t)
        e = group(C.build(shadows=True), name + "c", body, (0, -0.48, 2.3))
        drive(e, "rotation_euler", "-0.30+0.12*sin(%s*1.0+0.8)" % w, 0)
    for k in (-1, 1):                                                                         # 다리: 허벅지와 종아리
        L = SB(name + "l")
        capsule(L, (0, 0, 0), (0, 0, -0.46), 0.18, dk, 24)
        th = group(L.build(shadows=True), name + "t", root, (0.27 * k, 0, 1.12))
        L = SB(name + "s")
        capsule(L, (0, 0, 0), (0, 0, -0.4), 0.235, m, 24)
        ball(L, (0, 0.1, -0.52), 0.22, 0.34, 0.18, m, 32, 20)
        sh = group(L.build(shadows=True), name + "s", th, (0, 0, -0.5))
        q = 0.0 if k > 0 else math.pi
        drive(th, "rotation_euler", "0.18+0.72*sin(%s+%.3f)" % (w, q), 0)
        drive(sh, "rotation_euler", "-0.62+0.5*sin(%s+%.3f)" % (w, q + 1.2 - math.pi / 2), 0)
    for k in (-1, 1):                                                                         # 팔
        R = SB(name + "r")
        up = k == 1 and kind != 1
        if up:                                                                                # 무기를 번쩍 든 팔
            capsule(R, (0, 0, 0), (0.34, 0.1, 0.42), 0.16, t, 22)
            capsule(R, (0.34, 0.1, 0.42), (0.3, 0.2, 0.95), 0.215, m, 22)
            ball(R, (0.3, 0.22, 1.12), 0.2, 0.2, 0.2, dk, 28, 18)
            if kind == 0:                                                                     # 뭉툭한 칼
                capsule(R, (0.3, 0.22, 0.9), (0.3, 0.22, 1.34), 0.09, wd, 18)
                slab(R, [(1.36, 0.34, 0.09, 0.22), (1.39, 0.38, 0.13, 0.22), (1.5, 0.38, 0.13, 0.22), (1.53, 0.34, 0.09, 0.22)], m, 36, 0.6, lambda u, v, q: (u + 0.3, v, q))
                slab(R, [(1.48, 0.2, 0.08, 0.22), (2.7, 0.22, 0.09, 0.22), (2.86, 0.19, 0.08, 0.22), (2.96, 0.1, 0.05, 0.22)], cr, 36, 0.7, lambda u, v, q: (u + 0.3, v, q))
            elif kind == 2:                                                                   # 끝이 동그란 창
                capsule(R, (0.3, 0.22, -0.3), (0.3, 0.22, 2.6), 0.09, wd, 18)
                ball(R, (0.3, 0.22, 2.8), 0.27, 0.27, 0.31, cr, 32, 20)
                hoop(R, (0.3, 0.22, 2.5), (0, 0, 1), 0.13, 0.09, t, 28, 12)
            else:                                                                             # 삼각 깃발
                capsule(R, (0.3, 0.22, 0.4), (0.3, 0.22, 2.9), 0.085, wd, 18)
                ball(R, (0.3, 0.22, 2.98), 0.15, 0.15, 0.15, m, 24, 16)
                loft(R, [[(0.3 - u, 0.22 + 0.07 * math.cos(TAU * j / 20) * (1 if q > 0.1 else 0.6), 2.36 + q * math.sin(TAU * j / 20)) for j in range(20)] for u, q in ((-0.02, 0.44), (0.1, 0.46), (0.7, 0.28), (1.2, 0.1), (1.3, 0.03))], t)
            ex = "0.05+0.10*sin(%s)" % w
        else:
            capsule(R, (0, 0, 0), (0.16 * k, -0.12, -0.5), 0.16, t, 22)
            capsule(R, (0.16 * k, -0.12, -0.5), (0.14 * k, 0.34, -0.66), 0.215, m, 22)
            ball(R, (0.13 * k, 0.48, -0.68), 0.2, 0.2, 0.2, dk, 28, 18)
            ex = "0.62*sin(%s+%.3f)" % (w, math.pi if k > 0 else 0.0)
        e = group(R.build(shadows=True), name + "r", body, (0.66 * k, 0.0, 2.16))
        drive(e, "rotation_euler", ex, 0)


def army(name, parent):
    """달리는 용사 열여섯, 세 줄 (맨 앞줄 y 0, 뒤 두 줄 -y). 제자리에서 뜀."""
    n = 0
    for j, c in enumerate((5, 6, 5)):
        for k in range(c):
            soldier("%s%d" % (name, n), n, parent, (k - (c - 1) / 2) * 2.45, -2.1 * j + 0.22 * ((k * 5 + j) % 3 - 1), 1.05 + 0.05 * ((n * 11) % 3 - 1))
            n += 1


BUILDERS = {"lg_queue": lambda k: queue("lg_p_qu", k.root), "lg_army": lambda k: army("lg_p_ar", k.root)}
SIZES = {"lg_queue": dict(size=(13.4, 9.4, 5.0)), "lg_army": dict(size=(14.2, 5.6, 6.2))}
