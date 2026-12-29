# -*- coding: utf-8 -*-
"""42편 "답을 다 아는데 0점 맞는 아이" 세트B(기계 속 zt_core, 옥상 잔치 광장 zt_plaza) 공용 부품 + 룩 + 무리 (engine_ext, 2026-12).
전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음). 지어낸 구름 위 시험 탑, 실제 상표·건물·기계 없음, 글자 없음.

render/ 에 복사해서 setlib/zt_core, setlib/zt_plaza 가 import 한다. import 되면 LOOKS 에 룩을 등록한다. (kk_kitb, sv_kita, gp_kitc 필요)
룩: zt_core_dim _glow / zt_plaza_day _gold
소품: zt_crowd, zt_crowd_gasp, zt_crowd_laugh, zt_kids (kingdom_props 끝에서 BUILDERS / SIZES 에 합침)
움직임은 프레임 식 드라이버 (무리는 48프레임 반복). 붙는 부품은 0.06 이상 띄우거나 파묻음. 가는 선·반투명 재질 없음.
"""
import math

import bpy
from mathutils import Vector

import gp_kitc as G
import kk_kitb as J
import sets as S
import sv_kita as V
import yg_kita as YG

K, W, A = J.K, J.W, J.A
P, M, SB, drive = J.P, J.M, J.SB, J.drive
Shape, stone, hoop, grid_mesh, steps, ss, Nodes = V.Shape, V.stone, V.hoop, V.grid_mesh, V.steps, V.ss, V.Nodes
loft, ball, capsule, sky_glow = K.loft, K.ball, K.capsule, V.sky_glow
TAU = 2 * math.pi
COPPER, COPPER2, GOLD, TEAL = "#c77b4a", "#a8623c", "#e9b949", "#2fa79b"
_OFF = dict(energy=0.0, elev=60.0, az=-30.0, color="#ffffff", angle=1.0, shadow=False)


# ------------------------------------------------------------------ 룩
def _look(name, tone, **k):
    d = dict(sat=1.08, contrast=0.05, lift=(0.002, 0.004, 0.004), bloom=0.28, bloom_threshold=0.94, bloom_size=0.5, dof=J._DOF, zt=tone, no_stars=True)
    d.update(k)
    S.LOOKS[name] = d


def _sun(e, el, az, c, a=2.5):
    return dict(energy=e, elev=el, az=az, color=c, angle=a)


_look("zt_core_dim", "dim", exposure=0.1, haze=None, sun=dict(_OFF), ambient=dict(color="#8cc4c4", strength=0.42), sky=[(-0.2, "#123638"), (1.0, "#123638")], clouds=[(0.6, "#123638"), (0.85, "#123638")])
_look("zt_core_glow", "glow", exposure=0.16, sat=1.1, lift=(0.008, 0.004, 0.002), bloom=0.36, bloom_threshold=0.9, haze=None, sun=dict(_OFF), ambient=dict(color="#d8d0c8", strength=0.62),
      sky=[(-0.2, "#5a4038"), (1.0, "#5a4038")], clouds=[(0.6, "#5a4038"), (0.85, "#5a4038")])
_look("zt_plaza_day", "day", exposure=-0.04, sat=1.1, haze=dict(color="#dcecfa", start=60.0, scale=330.0, max=0.5), sun=_sun(2.0, 44.0, 40.0, "#fff0d4"),
      ambient=dict(color="#b8cdea", strength=0.66), sky=J._DAY, clouds=J._DAYC)
_look("zt_plaza_gold", "gold", exposure=0.06, sat=1.08, lift=(0.010, 0.005, 0.002), bloom=0.32, bloom_threshold=0.9, bloom_size=0.6, haze=dict(color="#ffd8a8", start=60.0, scale=320.0, max=0.55),
      sun=_sun(2.0, 30.0, 44.0, "#ffd096", 3.0), ambient=dict(color="#c8b4c8", strength=0.74),
      sky=[(-0.2, "#fff0c4"), (0.0, "#ffe4a8"), (0.1, "#ffcc88"), (0.26, "#f8b098"), (0.55, "#c0a0c8"), (1.0, "#7c98d0")], clouds=[(0.55, "#ffd0a4"), (0.8, "#fff0d0")])
CLOUD = {"day": ("#ffffff", "#c8def4"), "gold": ("#fff0d4", "#f4b89c")}
FILL = {"day": ("#fff2e4", 0.35), "gold": ("#ffe8d0", 0.6)}


# ------------------------------------------------------------------ 공용 부품
def box(sh, x0, x1, y0, y1, z0, z1, m, bv=0.06):
    sh.prism([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], y0, y1, m, bv)


def link(sh, name, loc=(0, 0, 0), yaw=0.0):
    ob = S._link(bpy.data.objects.new(name, sh.done(name)))
    ob.location, ob.rotation_euler = loc, (0, 0, math.radians(yaw))
    return ob


def disc(cx, cz, r, n=40):
    return [(cx + r * math.cos(TAU * k / n), cz + r * math.sin(TAU * k / n)) for k in range(n)]


def arch(cx, q, z, n=16, z0=0.0):
    """아래가 네모, 위가 반원인 문 모양 (반폭 q, 네모 높이 z)."""
    return [(cx - q, z0), (cx + q, z0), (cx + q, z)] + [(cx + q * math.cos(math.pi * k / n), z + q * math.sin(math.pi * k / n)) for k in range(1, n)] + [(cx - q, z)]


def light(kind, loc, to, col, energy, r=1.5, angle=140.0, blend=1.0, shadow=False):
    """SPOT / POINT 빛. 반짝임 얼룩이 없게 광택은 거의 끔."""
    ld = bpy.data.lights.new("zt_" + kind, kind)
    ld.energy, ld.color, ld.shadow_soft_size, ld.use_shadow, ld.specular_factor = energy, S.hexcol(col)[:3], r, shadow, 0.08
    if kind == "SPOT":
        ld.spot_size, ld.spot_blend = math.radians(angle), blend
    ob = S._link(bpy.data.objects.new("zt_" + kind, ld))
    ob.location = loc
    if to is not None:
        ob.rotation_euler = (Vector(to) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return ob


def fill(col, e):
    f = K.front_fill(col, e)
    f.data.specular_factor = 0.0
    return f


def star(cx, cz, r, q=0.52, n=5, a0=math.pi / 2):
    """끝이 둥근 다섯 갈래 별 (x, z) 점."""
    c = [(cx + r * (1 if k % 2 == 0 else q) * math.cos(a0 + math.pi * k / n), cz + r * (1 if k % 2 == 0 else q) * math.sin(a0 + math.pi * k / n)) for k in range(2 * n)]
    out = []
    for k in range(2 * n):
        a, b, d = c[k - 1], c[k], c[(k + 1) % (2 * n)]
        t = 0.26 if k % 2 == 0 else 0.12
        p, e = [(b[i] + (a[i] - b[i]) * t) for i in (0, 1)], [(b[i] + (d[i] - b[i]) * t) for i in (0, 1)]
        for j in range(6):
            u = j / 5
            out.append(tuple((1 - u) ** 2 * p[i] + 2 * u * (1 - u) * b[i] + u * u * e[i] for i in (0, 1)))
    return out


def tube(B, pts, rad, m, n=32):
    """점들을 따라가는 관. rad 는 점마다 반지름."""
    ps = [Vector(p) for p in pts]
    sec, u = [], None
    for i, p in enumerate(ps):
        t = (ps[min(i + 1, len(ps) - 1)] - ps[max(i - 1, 0)]).normalized()
        u = t.orthogonal().normalized() if u is None else (u - t * u.dot(t)).normalized()
        w = t.cross(u)
        sec.append([tuple(p + rad[i] * (math.cos(TAU * k / n) * u + math.sin(TAU * k / n) * w)) for k in range(n)])
    loft(B, sec, m)


def bell(B, at, d, s, m, inner, stem=0.24):
    """나팔 입: at 이 입구 가운데, d 는 소리가 나가는 쪽, 반지름 s."""
    at, d = Vector(at), Vector(d).normalized()
    pr = ((-1.5, stem / s), (-1.1, stem / s * 1.08), (-0.75, 0.36), (-0.45, 0.52), (-0.2, 0.74), (-0.05, 0.94), (0.03, 1.0), (0.09, 0.98), (0.1, 0.9))
    tube(B, [at + d * (t * s) for t, _ in pr], [r * s for _, r in pr], m, 40)
    pr = ((0.13, 0.86), (0.02, 0.76), (-0.16, 0.56), (-0.3, 0.3), (-0.34, 0.04))
    tube(B, [at + d * (t * s) for t, _ in pr], [r * s for _, r in pr], inner, 40)


def gear(name, x, y, z, r, n, phase, turn, m, m2, m3):
    """통통한 톱니바퀴 (앞 +y, 두께 0.6). turn: 48프레임에 지나는 톱니 수 (부호가 방향)."""
    p = TAU / n
    o = []
    for k in range(n):
        for a, q in ((-0.33, r - 0.2), (-0.17, r + 0.2), (0.17, r + 0.2), (0.33, r - 0.2)):
            t = phase + (k + a) * p
            o.append((q * math.cos(t), q * math.sin(t)))
    sh = Shape()
    sh.prism(o, -0.3, 0.3, m, 0.06)
    sh.prism(disc(0, 0, r - 0.42, 56), 0.1, 0.4, m2, 0.05)
    sh.prism(disc(0, 0, r * 0.62, 56), 0.2, 0.52, m, 0.06)
    sh.prism(disc(0, 0, r * 0.26, 40), 0.3, 0.72, m3, 0.08)
    for k in range(5):
        a = TAU * k / 5 + 0.3
        sh.prism(disc(0.44 * r * math.cos(a), 0.44 * r * math.sin(a), 0.105 * r, 40), 0.3, 0.74, m3, 0.09)
    ob = link(sh, name, (x, y, z))
    drive(ob, "rotation_euler", "%.6f*frame" % (-turn * p / 48), 1)
    return ob


# ------------------------------------------------------------------ 구경꾼 무리
COAT = ("#f0a890", "#7cb8d8", "#f2cc6c", "#8cc49c", "#b8a0d4", "#e88c7c", "#5c9cb0", "#e8a4c0")
TRIM = ("#fff0d4", "#e9b949", "#5a88c0", "#fff0d4", "#d8685c")
SKIN = ("#f2c49c", "#d89c70", "#f7d2b0")
HAIR = ("#4a342c", "#a06840", "#2e2a34", "#d8a050", "#b0a4a0", "#8c4434")


def arc(B, at, cx, cz, w, h, y, r, m, up=1, n=9):
    """얼굴에 붙는 굵은 곡선 (웃는 눈, 웃는 입)."""
    ps = [at(cx + w * math.cos(math.pi * k / n), y, cz + up * h * math.sin(math.pi * k / n)) for k in range(n + 1)]
    for a, b in zip(ps, ps[1:]):
        capsule(B, a, b, r, m, 12)


def folk(B, x, y, s, i, mood, yaw=0.0):
    """잔칫날 옷을 입은 둥근 구경꾼 (점 눈, 키 약 3.7 s, 앞 +y). mood: calm / gasp / laugh."""
    a = math.radians(yaw)
    f, r = (-math.sin(a), math.cos(a)), (math.cos(a), math.sin(a))
    at = lambda u, v, w: (x + (u * r[0] + v * f[0]) * s, y + (u * r[1] + v * f[1]) * s, w * s)      # noqa: E731
    c, tr, boot = P(COAT[i * 3 % 8], 0.92, 0.05), P(TRIM[(i * 2 + i // 5) % 5], 0.92, 0.05), P("#7c5844", 0.85, 0.1)
    sk, hr = P(SKIN[(i * 2 + i // 4) % 3], 0.8, 0.1), P(HAIR[(i * 5 + i // 6) % 6], 0.8, 0.1)
    for k in (-1, 1):
        ball(B, at(0.31 * k, 0.1, 0.17), 0.27 * s, 0.38 * s, 0.2 * s, boot, 32, 20)
        capsule(B, at(0.3 * k, 0.0, 0.2), at(0.3 * k, 0.0, 0.7), 0.19 * s, sk, 22)
    W.lathe(B, x, y, [(q * s, z * s) for q, z in ((0.3, 0.52), (0.72, 0.52), (0.8, 0.62), (0.77, 0.95), (0.7, 1.4), (0.6, 1.9), (0.42, 2.24), (0.15, 2.34))], c, 46)
    hoop(B, (x, y, 0.66 * s), (0, 0, 1), 0.73 * s, 0.09 * s, tr, 46, 12)
    hoop(B, (x, y, 2.2 * s), (0, 0, 1), 0.36 * s, 0.13 * s, tr, 40, 12)
    hz = 2.82
    ball(B, at(0, 0, hz), 0.6 * s, 0.6 * s, 0.58 * s, sk, 56, 34)
    ball(B, at(0, -0.13, hz + 0.13), 0.635 * s, 0.63 * s, 0.56 * s, hr, 56, 34)
    kind = (i * 3 + i // 5) % 5
    if kind == 0:                                                                               # 챙 넓은 모자
        W.lathe(B, *at(0, -0.08, 0)[:2], [(q * s, (hz + z) * s) for q, z in ((0.5, 0.34), (1.0, 0.3), (1.06, 0.36), (0.98, 0.43), (0.6, 0.45), (0.56, 0.74), (0.4, 0.88), (0.04, 0.92))], P("#ecd08c", 0.92, 0.05), 52)
        hoop(B, at(0, -0.08, hz + 0.52), (0, 0, 1), 0.56 * s, 0.1 * s, tr, 48, 12)
    elif kind == 1:                                                                             # 올림머리
        ball(B, at(0, -0.12, hz + 0.76), 0.28 * s, 0.28 * s, 0.26 * s, hr, 32, 20)
        hoop(B, at(0, -0.12, hz + 0.58), (0, 0, 1), 0.2 * s, 0.09 * s, tr, 32, 12)
    elif kind == 2:                                                                             # 동글납작 모자
        ball(B, at(0.05, -0.1, hz + 0.52), 0.68 * s, 0.66 * s, 0.24 * s, tr, 48, 24)
        ball(B, at(0.05, -0.1, hz + 0.8), 0.1 * s, 0.1 * s, 0.1 * s, c, 24, 16)
    elif kind == 3:                                                                             # 양갈래
        for k in (-1, 1):
            ball(B, at(0.7 * k, -0.1, hz + 0.16), 0.25 * s, 0.25 * s, 0.3 * s, hr, 32, 20)
    else:                                                                                       # 곱슬 머리
        for q in range(9):
            t = TAU * q / 9
            ball(B, at(0.42 * math.cos(t), -0.14 + 0.36 * math.sin(t), hz + 0.5), 0.25 * s, 0.25 * s, 0.22 * s, hr, 24, 16)
        ball(B, at(0, -0.12, hz + 0.68), 0.3 * s, 0.3 * s, 0.2 * s, hr, 26, 16)
    ink, mouth = P("#2c2630", 0.5, 0.2), P("#8c3c44", 0.8, 0.08)
    for k in (-1, 1):
        if mood == "laugh":
            arc(B, at, 0.23 * k, hz + 0.0, 0.1, 0.1, 0.575, 0.036 * s, ink)
        else:
            q = 1.25 if mood == "gasp" else 1.0
            ball(B, at(0.22 * k, 0.56, hz + (0.03 if mood == "gasp" else 0.0)), 0.08 * s * q, 0.06 * s, 0.105 * s * q, ink, 24, 16)
        if mood == "gasp":
            el, ha = (0.76, 0.5, 2.16), (0.67, 0.5, 2.5)
        elif mood == "laugh":                                                                   # 배를 잡고 웃음
            el, ha = (0.9, 0.42, 1.5), (0.42, 0.8, 1.36)
        else:
            el, ha = (0.82, 0.14, 1.3), (0.84, 0.18, 1.02)
        capsule(B, at(0.62 * k, 0.04, 1.86), at(el[0] * k, el[1], el[2]), 0.19 * s, c, 22)
        if mood == "laugh":
            capsule(B, at(el[0] * k, el[1], el[2]), at(0.55 * k, 0.74, 1.38), 0.18 * s, c, 22)
        ball(B, at(ha[0] * k, ha[1], ha[2]), 0.2 * s, 0.2 * s, 0.21 * s, sk, 28, 18)
    if mood == "gasp":
        ball(B, at(0, 0.565, hz - 0.27), 0.12 * s, 0.06 * s, 0.15 * s, mouth, 26, 16)
    elif mood == "laugh":
        ball(B, at(0, 0.55, hz - 0.23), 0.2 * s, 0.075 * s, 0.15 * s, mouth, 30, 18)
    else:
        arc(B, at, 0.0, hz - 0.19, 0.11, 0.07, 0.575, 0.03 * s, mouth, -1)


def crowd(name, mood, parent=None):
    """열여섯 명, 세 줄 (맨 앞줄 y 0, 뒤로 -y). 여섯 무리가 다른 박자로 숨쉼 (발은 바닥)."""
    out, s, spots = [], 1.06, []
    for j, n in enumerate((5, 6, 5)):
        for k in range(n):
            spots.append(((k - (n - 1) / 2) * 2.3, -1.75 * j + 0.1 * ((k * 5 + j) % 3 - 1)))
    for g in range(6):
        B = SB("%s%d" % (name, g))
        for i, (x, y) in enumerate(spots):
            if (i * 5 + i // 7) % 6 == g:
                folk(B, x, y, s * (1 + 0.05 * ((i * 11) % 3 - 1)), i, mood, 1.2 * x)
        amp, w = {"calm": (0.014, 1), "gasp": (0.022, 2), "laugh": (0.034, 4)}[mood]
        for o in B.build(shadows=True):
            drive(o, "scale", "1+%.3f*sin(%d*frame*2*pi/48+%.2f)" % (amp, w, TAU * g / 6), 2)
            if parent:
                o.parent = parent
            out.append(o)
    return out


# ------------------------------------------------------------------ 나팔관에 속삭이는 아이들
KHAIR = ("#8a4a34", "#e0a848", "#3c3448", "#d87058", "#5c9c8c", "#c8a0d0", "#6a4a3a", "#f0c878", "#7088b8", "#a85c74", "#44302c", "#d89060")


def kid(B, x, y, z0, s, i):
    """제복 입은 아이가 긴 의자에 앉음 (앉은 키 약 2.9 s, 앞 +y, 의자 윗면 z0 + 0.8)."""
    at = lambda u, v, w: (x + u * s, y + v * s, z0 + 0.8 + w * s)                              # noqa: E731
    cr, sky, nv, sk = P("#f6e8c8", 0.92, 0.05), P("#7cc0e8", 0.9, 0.06), P("#34487c", 0.9, 0.06), P(SKIN[(i * 2 + i // 3) % 3], 0.8, 0.1)
    hr, boot = P(KHAIR[i % 12], 0.8, 0.1), P("#6c4a3c", 0.8, 0.12)
    for k in (-1, 1):
        capsule(B, at(0.26 * k, 0.1, 0.2), at(0.28 * k, 0.72, 0.2), 0.22 * s, nv, 24)
        capsule(B, at(0.28 * k, 0.78, 0.16), (x + 0.28 * k * s, y + 0.82 * s, z0 + 0.34), 0.15 * s, sk, 22)
        ball(B, (x + 0.29 * k * s, y + 0.92 * s, z0 + 0.17), 0.2 * s, 0.32 * s, 0.17 * s, boot, 28, 18)
    W.lathe(B, x, y, [(q * s, z0 + 0.8 + z * s) for q, z in ((0.2, 0.0), (0.5, 0.02), (0.56, 0.14), (0.54, 0.5), (0.46, 0.9), (0.34, 1.16), (0.12, 1.24))], cr, 44)
    hoop(B, at(0, 0, 1.12), (0, 0, 1), 0.31 * s, 0.13 * s, sky, 40, 12)
    hz = 1.72
    ball(B, at(0, 0, hz), 0.56 * s, 0.56 * s, 0.54 * s, sk, 54, 32)
    ball(B, at(0, -0.12, hz + 0.12), 0.595 * s, 0.59 * s, 0.53 * s, hr, 54, 32)
    kind = (i * 2 + i // 6) % 5
    if kind == 0:
        ball(B, at(0, -0.12, hz + 0.72), 0.23 * s, 0.23 * s, 0.22 * s, hr, 30, 18)
    elif kind == 1:
        for k in (-1, 1):
            ball(B, at(0.62 * k, -0.08, hz - 0.12), 0.2 * s, 0.2 * s, 0.3 * s, hr, 30, 18)
    elif kind == 2:
        for q in range(8):
            t = TAU * q / 8
            ball(B, at(0.38 * math.cos(t), -0.12 + 0.34 * math.sin(t), hz + 0.46), 0.22 * s, 0.22 * s, 0.2 * s, hr, 24, 16)
        ball(B, at(0, -0.12, hz + 0.6), 0.28 * s, 0.28 * s, 0.18 * s, hr, 24, 16)
    elif kind == 3:
        for u, h in ((-0.2, 0.62), (0.05, 0.7), (0.28, 0.6)):
            ball(B, at(u, -0.08, hz + h), 0.17 * s, 0.17 * s, 0.17 * s, hr, 24, 16)
    else:
        ball(B, at(0, -0.3, hz - 0.2), 0.6 * s, 0.4 * s, 0.5 * s, hr, 40, 24)
    ink = P("#2c2630", 0.5, 0.2)
    for k in (-1, 1):
        ball(B, at(0.2 * k, 0.525, hz + 0.05), 0.072 * s, 0.055 * s, 0.095 * s, ink, 24, 16)
        capsule(B, at(0.46 * k, 0.04, 0.92), at(0.56 * k, 0.42, 0.62), 0.16 * s, cr, 22)          # 두 손으로 나팔을 잡음
        capsule(B, at(0.56 * k, 0.42, 0.62), at(0.42 * k, 0.78, 0.86), 0.15 * s, cr, 22)
        ball(B, at(0.37 * k, 0.88, 0.94), 0.15 * s, 0.15 * s, 0.16 * s, sk, 26, 16)
    ball(B, at(0, 0.53, hz - 0.2), 0.075 * s, 0.05 * s, 0.085 * s, P("#8c3c44", 0.8, 0.08), 22, 14)
    return at


def kids(name, parent=None):
    """열두 명이 두 줄로 앉아 구리 나팔관에 속삭임. 앞줄 y 0, 뒷줄 y -2.7 (단 0.9)."""
    out = []
    cp, cp2, dk, wd = P(COPPER, 0.42, 0.45), P(COPPER2, 0.5, 0.35), P("#1f5a5c", 0.9, 0.05), P("#8a5a48", 0.8, 0.12)
    sh = Shape()
    for y, z in ((0.0, 0.0), (-2.7, 0.9)):
        box(sh, -5.6, 5.6, y - 0.55, y + 0.5, z + 0.5, z + 0.8, wd, 0.08)                         # 긴 의자
        for u in (-5.0, 0.0, 5.0):
            box(sh, u - 0.25, u + 0.25, y - 0.4, y + 0.3, z, z + 0.55, wd, 0.05)
    box(sh, -5.9, 5.9, -3.9, -1.32, 0.0, 0.9, P("#2c6c6c", 0.85, 0.08), 0.1)                     # 뒷줄 단
    for o in (link(sh, name + "_b"),):
        out.append(o)
    B = SB(name + "_p")
    seats = [((k - 2.5) * 1.86, y, z, 6 * j + k) for j, (y, z) in enumerate(((0.0, 0.0), (-2.7, 0.9))) for k in range(6)]
    for x, y, z, i in seats:                                                                     # 바닥에서 올라온 나팔관
        yy = y + 1.42
        zz = z + 1.52
        px = x + 0.93                                                                         # 관은 아이들 사이에서 올라와 입 앞으로 휨
        a, b, c = Vector((px, yy, z + 0.55)), Vector((px - 0.02, yy + 0.05, zz - 0.35)), Vector((x, yy - 0.13, zz - 0.17))
        q = Vector((x, yy + 0.25, zz - 0.72))
        cv = [(1 - u) ** 3 * a + 3 * u * (1 - u) ** 2 * b + 3 * u * u * (1 - u) * q + u ** 3 * c for u in (k / 14 for k in range(15))]
        tube(B, [Vector((px, yy, z - 0.02))] + cv, [0.12] * 16, cp2, 24)
        bell(B, (x, yy - 0.36, zz + 0.2), (0, -0.62, 0.78), 0.36, cp, dk, 0.13)
        W.lathe(B, px, yy, [(0.3, z - 0.02), (0.3, z + 0.12), (0.15, z + 0.2)], cp2, 28)
    out += A.done(B, 45)
    for g in range(4):
        B = SB("%s%d" % (name, g))
        S2 = Shape()
        for x, y, z, i in seats:
            if (i * 3 + i // 6) % 4 == g:
                at = kid(B, x, y, z, 1.0, i)
                c = at(0, 0, 0)
                S2.prism([(c[0] + u, c[2] + 0.72 + w) for u, w in star(0, 0, 0.15)], c[1] + 0.4, c[1] + 0.58, P(GOLD, 0.5, 0.35), 0.03)
        obs = list(B.build(shadows=True)) + [link(S2, "%ss%d" % (name, g))]
        for o in obs:
            drive(o, "scale", "1+0.012*sin(2*frame*2*pi/48+%.2f)" % (TAU * g / 4), 2)
            out.append(o)
    if parent:
        for o in out:
            o.parent = parent
    return out


BUILDERS = {"zt_crowd": lambda k: crowd("zt_p_cr", "calm", k.root), "zt_crowd_gasp": lambda k: crowd("zt_p_cg", "gasp", k.root), "zt_crowd_laugh": lambda k: crowd("zt_p_cl", "laugh", k.root),
            "zt_kids": lambda k: kids("zt_p_kd", k.root)}
SIZES = {"zt_crowd": dict(size=(13.4, 5.0, 4.4)), "zt_crowd_gasp": dict(size=(13.4, 5.0, 4.4)), "zt_crowd_laugh": dict(size=(13.4, 5.0, 4.4)), "zt_kids": dict(size=(11.8, 5.8, 4.4))}
