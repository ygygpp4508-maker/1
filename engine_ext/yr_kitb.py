# -*- coding: utf-8 -*-
"""41편 "범인이 탐정을 고용했다" 세트B(탐정 사무실 yr_office, 눈 광장 yr_square) 공용 부품 + 룩 (engine_ext, 2026-12).
전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음). 지어낸 눈 마을, 실제 상표·문장 없음. 간판 글자만 엔진의 OFL 글꼴.

render/ 에 복사해서 setlib/yr_office, setlib/yr_square 가 import 한다. import 되면 LOOKS 에 룩을 등록한다. (kk_kitb, sv_kita, gp_kitc 필요)
룩: yr_office_morn _warm / yr_square_night _eve _dawn _morn
소품: yr_fire, yr_crowd, yr_crowd_gasp (kingdom_props 끝에서 BUILDERS / SIZES 에 합침)
움직임은 프레임 식 드라이버 (48프레임 반복). 붙는 부품은 0.06 이상 띄우거나 파묻음. 가는 선·반투명 재질 없음.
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
SNOW = "#dce8f8"
_OFF = dict(energy=0.0, elev=60.0, az=-30.0, color="#ffffff", angle=1.0, shadow=False)


# ------------------------------------------------------------------ 룩
def _look(name, tone, **k):
    d = dict(sat=1.08, contrast=0.05, lift=(0.004, 0.002, 0.002), bloom=0.26, bloom_threshold=0.94, bloom_size=0.5, dof=J._DOF, yr=tone, no_stars=True)
    d.update(k)
    S.LOOKS[name] = d


def _sun(e, el, az, c, a=2.5):
    return dict(energy=e, elev=el, az=az, color=c, angle=a)


_look("yr_office_morn", "morn", exposure=0.14, haze=None, sun=dict(_OFF), ambient=dict(color="#d6c8c4", strength=0.62),
      sky=[(-0.2, "#e8f2fc"), (0.0, "#dcecfa"), (0.12, "#b4d8f6"), (1.0, "#7cb8ee")], clouds=[(0.6, "#dcecfa"), (0.85, "#f4fafe")])
_look("yr_office_warm", "warm", exposure=0.16, sat=1.12, lift=(0.010, 0.004, 0.002), bloom=0.34, bloom_threshold=0.9, haze=None, sun=dict(_OFF), ambient=dict(color="#d8ac94", strength=0.58),
      sky=[(-0.2, "#ffd8a8"), (0.0, "#ffc898"), (0.12, "#f0a0a0"), (0.4, "#a884bc"), (1.0, "#6468ac")], clouds=[(0.6, "#f4b0a4"), (0.85, "#ffd8b8")])
_look("yr_square_night", "night", night=True, exposure=0.2, sat=1.08, lift=(0.003, 0.001, 0.012), bloom=0.38, bloom_threshold=0.88, bloom_size=0.56,
      haze=dict(color="#5a55a4", start=50.0, scale=300.0, max=0.6), sun=_sun(1.0, 48.0, -40.0, "#b8bcff", 4.0), ambient=dict(color="#7c7cc8", strength=0.66),
      sky=[(-0.2, "#7a6cc0"), (0.0, "#6a60b8"), (0.18, "#444498"), (0.5, "#282a6c"), (1.0, "#161846")], clouds=[(0.5, "#4a4898"), (0.78, "#625cb0")])
_look("yr_square_eve", "eve", exposure=0.1, sat=1.06, lift=(0.012, 0.004, 0.002), bloom=0.3, bloom_threshold=0.9, haze=dict(color="#f4a88c", start=50.0, scale=280.0, max=0.6),
      sun=_sun(2.1, 28.0, 46.0, "#ffb88c", 3.0), ambient=dict(color="#b49cc8", strength=0.76), sky=J._EVE, clouds=[(0.55, "#f0907c"), (0.8, "#ffc8a0")])
_look("yr_square_dawn", "dawn", exposure=0.06, sat=1.06, lift=(0.010, 0.005, 0.004), bloom=0.3, bloom_threshold=0.9, bloom_size=0.6, haze=dict(color="#ffd0b8", start=50.0, scale=300.0, max=0.6),
      sun=_sun(2.0, 28.0, 44.0, "#ffd0a0", 3.0), ambient=dict(color="#bcb0d8", strength=0.76),
      sky=[(-0.2, "#fff0c4"), (0.0, "#ffe6b0"), (0.08, "#ffcaa0"), (0.22, "#f8a8ac"), (0.5, "#c090c4"), (1.0, "#7c84c8")], clouds=[(0.55, "#ffc0b0"), (0.8, "#fff0d8")])
_look("yr_square_morn", "day", exposure=-0.02, sat=1.1, haze=dict(color="#dceaf6", start=60.0, scale=330.0, max=0.58), sun=_sun(2.0, 42.0, 40.0, "#fff0d4"),
      ambient=dict(color="#b4c8ea", strength=0.7), sky=J._DAY, clouds=J._DAYC)

CLOUD = {"day": ("#ffffff", "#cbe0f2"), "eve": ("#ffd8bc", "#dc8c90"), "dawn": ("#fff0dc", "#f0b0b4"), "night": ("#6a68b0", "#464690")}
MOUNT = {"day": ("#bcd2ee", "#cadcf2", "#d8e6f6"), "eve": ("#c08ca4", "#d09ca4", "#e4aca4"), "dawn": ("#d0a8c0", "#e0b8c0", "#f0c8c0"), "night": ("#5a5ca4", "#6664ac", "#726cb4")}
FILL = {"day": ("#fff2e4", 0.35), "eve": ("#ffe0cc", 0.75), "dawn": ("#ffe8d8", 0.62), "night": ("#ffe0cc", 0.95)}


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


def snow_mat():
    """푸른 기 도는 눈 (하얗게 날아가지 않게)."""
    def mk(nm):
        n = Nodes(nm, 0.95, 0.04)
        return n.done(n.mix(0.5, n.blotch("#d4e2f6", "#c2d4ee", 0.08), n.blotch("#dae6f8", "#c8d8f0", 0.03)))
    return V.cached("yr_snow", mk)


def drift(B, x, y, z, rx, ry, h):
    loft(B, [K.oval(x, y, z + h * t, rx * q, ry * q, 36) for t, q in ((-0.4, 1.02), (0.0, 1.0), (0.3, 0.92), (0.6, 0.74), (0.85, 0.46), (0.97, 0.2), (1.0, 0.02))], snow_mat())


def light(kind, loc, to, col, energy, r=1.5, angle=140.0, blend=1.0, shadow=False):
    """SPOT / POINT 빛. 반짝임 얼룩이 없게 광택은 거의 끔."""
    ld = bpy.data.lights.new("yr_" + kind, kind)
    ld.energy, ld.color, ld.shadow_soft_size, ld.use_shadow, ld.specular_factor = energy, S.hexcol(col)[:3], r, shadow, 0.08
    if kind == "SPOT":
        ld.spot_size, ld.spot_blend = math.radians(angle), blend
    ob = S._link(bpy.data.objects.new("yr_" + kind, ld))
    ob.location = loc
    if to is not None:
        ob.rotation_euler = (Vector(to) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return ob


def fill(col, e):
    f = K.front_fill(col, e)
    f.data.specular_factor = 0.0
    return f


def text(body, x, y, z, size, col, yaw=0.0, parent=None):
    """도톰한 한글 글자 (앞 +y)."""
    import kk_kita as KA
    cu = bpy.data.curves.new("yr_ch", "FONT")
    cu.body, cu.size, cu.extrude, cu.align_x, cu.align_y, cu.font = body, size, 0.04, "CENTER", "CENTER", bpy.data.fonts.load(KA.FONT, check_existing=True)
    cu.materials.append(P(col, 0.85, 0.08))
    ob = S._link(bpy.data.objects.new("yr_ch", cu))
    ob.location, ob.rotation_euler, ob.visible_shadow = (x, y, z), (math.radians(90), 0, math.radians(180 + yaw)), False
    if parent:
        ob.parent = parent
    return ob


# ------------------------------------------------------------------ 바깥 땅과 먼 산
def ground(name, zf, c1, c2, d1, d2, dirt):
    """땅 한 장. dirt(x, y): 1 이면 흙, 0 이면 풀 (꼭짓점 값, 경계는 도톰하게 뚜렷함)."""
    n = Nodes(name, 0.95, 0.05)
    at = n.nt.nodes.new("ShaderNodeAttribute")
    at.attribute_name = "yr_dirt"
    col = n.mix(V.ramp01(n, at.outputs["Fac"], 0.42, 0.58), n.blotch(c1, c2, 0.07), n.blotch(d1, d2, 0.12))
    ob = grid_mesh(name, steps((-420, -60, 24), (-60, -20, 3.0), (-20, 20, 0.5), (20, 60, 3.0), (60, 420, 24)), steps((-420, -60, 20), (-60, -34, 2.0), (-34, 20, 0.5), (20, 60, 2.5), (60, 420, 24)), zf, n.done(col))
    a = ob.data.attributes.new("yr_dirt", "FLOAT", "POINT")
    a.data.foreach_set("value", [dirt(v.co.x, v.co.y) for v in ob.data.vertices])
    return ob


def scenery(t, rng, base=6.0):
    """먼 산 세 겹, 구름, 빛."""
    import kk_kita as KA
    h = MOUNT[t]
    for i, (y, tops, b) in enumerate(((-150.0, ((-52, 20, 26), (40, 24, 30), (120, 26, 40), (-140, 28, 40)), base), (-240.0, ((-20, 44, 26), (64, 54, 30), (-104, 56, 36), (170, 50, 44)), base + 8),
                                      (-340.0, ((26, 84, 32), (-62, 74, 36), (150, 90, 50), (-190, 84, 50)), base + 14))):
        KA.peaks("yr_pk%d" % i, y, tops, b, P(h[i], 0.95, 0.03), 1.0)
    for i, (y, tops, b) in enumerate(((130.0, ((-40, 18, 30), (50, 22, 34), (150, 20, 40), (-150, 24, 40)), base), (230.0, ((10, 46, 34), (-90, 52, 36), (110, 50, 40)), base + 8))):
        KA.peaks("yr_pkb%d" % i, y, tops, b, P(h[i], 0.95, 0.03), -1.0)
    B = SB("yr_cl")
    cm = YG.cloud_mat("yr_cl_" + t, *CLOUD[t])
    sp = [(-120, -640, 215, 36), (105, -680, 270, 42), (0, -700, 365, 40), (-330, -520, 230, 46), (340, -540, 240, 46), (120, 640, 200, 42), (-130, 660, 260, 44), (640, 60, 230, 44), (-640, 40, 230, 44)]
    if t == "night":                                                   # 달을 가리는 구름은 뺌
        sp = [q for q in sp if q[:2] not in ((-120, -640), (0, -700))] + [(-250, -660, 190, 34)]
    for x, y, z, s in sp:
        YG.cloud(B, x, y, z, s, cm, rng)
    B.build(shadows=False)
    f = K.front_fill(*FILL[t])
    f.data.specular_factor = 0.0
    b = S.sun(0.7, 24.0, 180.0, FILL[t][0], 20.0, False)                      # 반대 샷에서 얼굴이 어둡지 않게
    b.name, b.data.specular_factor = "yr_back", 0.0



# ------------------------------------------------------------------ 벽난로 불
def fire(name, x, y, z, s, parent=None):
    """통통한 만화 불꽃 다섯과 장작 셋 (폭 약 2.2 s, 높이 약 2.1 s, 앞 +y). 48프레임에 느릿하게 너울."""
    out = []
    B = SB(name + "w")
    wd, en = P("#7c4c34", 0.88, 0.06), P("#d8a878", 0.88, 0.06)
    for (a, b, r) in (((-1.0, 0.25, 0.24), (1.0, 0.25, 0.24), 0.24), ((-0.95, -0.35, 0.24), (0.95, -0.35, 0.24), 0.24), ((-0.75, 0.0, 0.58), (0.8, -0.06, 0.62), 0.22)):
        d = 1 if b[0] > a[0] else -1
        K.cyl(B, a, (b[0] - a[0], b[1] - a[1], b[2] - a[2]), r, math.dist(a, b), wd, sides=26)
        for q, k in ((a, -d), (b, d)):
            ball(B, q, 0.07, r * 0.78, r * 0.78, en, 22, 14)
    out += A.done(B, 45)
    for i, (u, v, h, q) in enumerate(((0.0, -0.12, 0.62, 0.72), (-0.55, 0.0, 0.5, 0.5), (0.56, 0.02, 0.5, 0.54), (-0.22, 0.3, 0.42, 0.4), (0.3, 0.32, 0.42, 0.36))):
        for k, (w, dy, c, e) in enumerate(((1.0, 0.0, ("#ff7a34", "#ff6a30")[i % 2], 1.0), (0.62, 0.52, "#ffc84c", 1.1), (0.3, 0.86, "#fff0b0", 1.15))):
            F = SB("%sf%d%d" % (name, i, k))
            prof = ((-0.12, 0.3), (0.0, 0.62), (0.22, 0.88), (0.5, 0.98), (0.82, 0.88), (1.2, 0.66), (1.6, 0.42), (2.0, 0.2), (2.3, 0.04))
            ln = 0.3 * (1 if i % 2 else -1)
            loft(F, [K.oval(ln * w * (max(0.0, t) / 2.3) ** 1.6 + 0.1 * w * math.sin(2.4 * t + i), dy, t * w, r * w, r * w * 0.8, 36) for t, r in prof], sky_glow("yr_fl%d%d" % (k, i % 2 if k == 0 else 0), c, e))
            for o in F.build(shadows=False):
                o.location, o.scale = (u, v, h), (q, q, q)
                drive(o, "scale", "%.3f*(1+0.10*sin(frame*2*pi*%d/48+%.2f))" % (q, 1 + i % 2, 1.7 * i), 2)
                drive(o, "rotation_euler", "0.07*sin(frame*2*pi/48+%.2f)" % (1.1 * i), 1)
                out.append(o)
    rt = parent
    if rt is None:
        rt = S._link(bpy.data.objects.new(name, None))
        rt.location, rt.scale = (x, y, z), (s, s, s)
    for o in out:
        o.parent = rt
    return out


# ------------------------------------------------------------------ 마을 사람 무리
COAT = ("#c8605a", "#5a86b4", "#d8a040", "#6a9a78", "#9470ac", "#d08464", "#4c7c90", "#b85c80")
TRIM = ("#f4e4c4", "#e8b53a", "#d8604c", "#f4e4c4", "#8cc0d8")
SKIN = ("#f2c49c", "#e0a87c", "#f7d2b0")
HAIR = ("#4a342c", "#8a5a38", "#2e2a34", "#b47c44", "#9c9490")


def folk(B, x, y, s, i, gasp, yaw=0.0):
    """둥근 겨울옷 마을 사람 (점 눈, 키 약 3.7 s, 앞 +y). gasp 이면 두 손을 볼에 대고 입을 벌림."""
    a = math.radians(yaw)
    f, r = (-math.sin(a), math.cos(a)), (math.cos(a), math.sin(a))
    at = lambda u, v, w: (x + (u * r[0] + v * f[0]) * s, y + (u * r[1] + v * f[1]) * s, w * s)      # noqa: E731
    c, tr, boot = P(COAT[i * 3 % 8], 0.92, 0.05), P(TRIM[(i * 2 + i // 5) % 5], 0.92, 0.05), P("#6e4a3a", 0.85, 0.1)
    sk, hr, mit = P(SKIN[i % 3], 0.8, 0.1), P(HAIR[i * 3 % 5], 0.8, 0.1), P(TRIM[(i * 2 + 1 + i // 5) % 5], 0.92, 0.05)
    for k in (-1, 1):
        ball(B, at(0.33 * k, 0.1, 0.2), 0.31 * s, 0.4 * s, 0.24 * s, boot, 32, 20)
        capsule(B, at(0.32 * k, 0.0, 0.25), at(0.32 * k, 0.0, 0.7), 0.24 * s, boot, 22)
    W.lathe(B, x, y, [(q * s, z * s) for q, z in ((0.3, 0.5), (0.74, 0.5), (0.84, 0.62), (0.86, 0.95), (0.82, 1.4), (0.68, 1.95), (0.45, 2.3), (0.15, 2.4))], c, 46)
    hoop(B, (x, y, 0.6 * s), (0, 0, 1), 0.76 * s, 0.13 * s, tr, 46, 12)                                 # 털 단
    hoop(B, (x, y, 2.24 * s), (0, 0, 1), 0.42 * s, 0.2 * s, mit, 40, 14)                                # 목도리
    capsule(B, at(0.3, 0.5, 2.12), at(0.36, 0.86, 1.45), 0.14 * s, mit, 20)
    hz = 2.86
    ball(B, at(0, 0, hz), 0.6 * s, 0.6 * s, 0.58 * s, sk, 56, 34)
    kind = i % 4
    ball(B, at(0, -0.14, hz + 0.12), 0.63 * s, 0.63 * s, 0.56 * s, hr, 56, 34)
    if kind == 2:                                                                               # 올림머리와 귀마개
        ball(B, at(0, -0.12, hz + 0.72), 0.27 * s, 0.27 * s, 0.25 * s, hr, 32, 20)
        for k in (-1, 1):
            ball(B, at(0.64 * k, -0.02, hz), 0.15 * s, 0.24 * s, 0.24 * s, tr, 28, 18)
    else:                                                                                       # 털모자
        W.lathe(B, *at(0, -0.09, 0)[:2], [(q * s, (hz + z) * s) for q, z in ((0.5, 0.26), (0.68, 0.3), (0.66, 0.5), (0.54, 0.74), (0.32, 0.93), (0.05, 1.0))], c if kind else mit, 48)
        hoop(B, at(0, -0.09, hz + 0.33), (0, 0, 1), 0.63 * s, 0.13 * s, tr, 48, 12)
        ball(B, at(0, -0.09, hz + 1.05), 0.2 * s, 0.2 * s, 0.2 * s, tr, 28, 18)
    ink = P("#2c2630", 0.5, 0.2)
    for k in (-1, 1):
        q = 1.25 if gasp else 1.0
        ball(B, at(0.22 * k, 0.56, hz + (0.03 if gasp else 0.0)), 0.08 * s * q, 0.06 * s, 0.105 * s * q, ink, 24, 16)
        if gasp:
            capsule(B, at(0.72 * k, 0.12, 1.85), at(0.77 * k, 0.5, 2.2), 0.2 * s, c, 22)
            ball(B, at(0.68 * k, 0.5, 2.54), 0.22 * s, 0.2 * s, 0.24 * s, mit, 28, 18)
        else:
            capsule(B, at(0.68 * k, 0.05, 1.85), at(0.84 * k, 0.16, 1.2), 0.21 * s, c, 22)
            ball(B, at(0.86 * k, 0.18, 1.0), 0.22 * s, 0.22 * s, 0.23 * s, mit, 28, 18)
    if gasp:
        ball(B, at(0, 0.565, hz - 0.27), 0.12 * s, 0.06 * s, 0.15 * s, P("#8c3c44", 0.8), 26, 16)


def crowd(name, gasp, parent=None):
    """열여섯 명, 세 줄 (맨 앞줄 y 0, 뒤로 -y). 여섯 무리가 다른 박자로 숨쉼 (발은 바닥)."""
    out, s, spots = [], 1.08, []
    for j, n in enumerate((5, 6, 5)):
        for k in range(n):
            spots.append(((k - (n - 1) / 2) * 2.25, -2.0 * j + 0.12 * ((k * 5 + j) % 3 - 1)))
    for g in range(6):
        B = SB("%s%d" % (name, g))
        for i, (x, y) in enumerate(spots):
            if (i * 5 + i // 7) % 6 == g:
                folk(B, x, y, s * (1 + 0.05 * ((i * 11) % 3 - 1)), i, gasp, 1.2 * x)
        for o in B.build(shadows=True):
            drive(o, "scale", "1+%.3f*sin(%d*frame*2*pi/48+%.2f)" % ((0.022, 2, TAU * g / 6) if gasp else (0.014, 1, TAU * g / 6)), 2)
            if parent:
                o.parent = parent
            out.append(o)
    return out


BUILDERS = {"yr_fire": lambda k: fire("yr_p_fire", 0, 0, 0, 1.0, k.root), "yr_crowd": lambda k: crowd("yr_p_cr", False, k.root), "yr_crowd_gasp": lambda k: crowd("yr_p_cg", True, k.root)}
SIZES = {"yr_fire": dict(size=(2.3, 1.6, 2.3)), "yr_crowd": dict(size=(13.4, 6.0, 4.4)), "yr_crowd_gasp": dict(size=(13.4, 6.0, 4.4))}
