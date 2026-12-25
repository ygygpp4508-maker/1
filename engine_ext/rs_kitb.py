# -*- coding: utf-8 -*-
"""35편 "인간은 나 하나뿐인 로봇 학교" 세트B(교실, 급식실) 공용 부품 + 룩 (engine_ext, 2026-12).
전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음). 완전 오리지널, 글씨·상표 없음 (그림만).
render/ 에 복사해서 setlib/rs_class, setlib/rs_cafe 가 import 한다. import 되면 LOOKS 에 룩을 등록한다 (sv_kita, gp_kitc 부품 재사용).

룩: rs_class_day / rs_class_red(무서운 방송) / rs_cafe_day / rs_cafe_rice(진짜 밥이 나오는 마지막)
반짝임 방지: 부품은 0.04 이상 띄우거나 파묻음, 창과 무늬는 큼직하고 적게, 반투명 재질·가는 선 없음. 바닥 무늬는 재질 안의 색만.
"""
import math

import bpy
from mathutils import Vector

import gp_kitc as K
import sets as S
import sv_kita as A

M, glow, ball, loft, oval = K.M, K.glow, K.ball, K.loft, K.oval
SB, Nodes, capsule, ss, Shape, rope = K.SB, K.Nodes, K.capsule, K.ss, A.Shape, A.rope
ramp01, drive = A.ramp01, A.drive
_DOF = ((18.0, 0.0), (10.0, 2.5), (5.5, 5.0))
_NOSUN = dict(energy=0.0, elev=60.0, az=-30.0, color="#ffffff", angle=1.0, shadow=False)
TAU = 2 * math.pi


def _look(**kw):
    d = dict(sat=1.08, contrast=0.09, lift=(0.004, 0.003, 0.006), bloom=0.26, bloom_threshold=0.95, bloom_size=0.5, haze=None, dof=_DOF,
             sun=dict(_NOSUN), no_stars=True, sky=[(0.0, "#d8ecfa"), (0.3, "#8fd0f4"), (1.0, "#56a8ea")], clouds=[(0.55, "#eef4f6"), (0.8, "#ffffff")])
    d.update(kw)
    return d


S.LOOKS["rs_class_day"] = _look(exposure=0.1, ambient=dict(color="#d4d2f0", strength=0.74), rs="day")
S.LOOKS["rs_class_red"] = _look(exposure=0.12, contrast=0.07, lift=(0.008, 0.0, 0.004), ambient=dict(color="#b4a4c0", strength=0.58), rs="red",
                                sky=[(0.0, "#982844"), (0.3, "#501a3c"), (1.0, "#1a0c24")], clouds=[(0.55, "#6c2040"), (0.8, "#a03450")])
S.LOOKS["rs_cafe_day"] = _look(exposure=0.1, ambient=dict(color="#d2dcee", strength=0.74), rs="day")
S.LOOKS["rs_cafe_rice"] = _look(exposure=0.1, ambient=dict(color="#f0dcc8", strength=0.76), rs="rice", lift=(0.008, 0.004, 0.0))

MT, OR, YL, CY, PK, RD = "#6fe3c4", "#ff9a3c", "#ffd45c", "#5cd4f0", "#ff8ab4", "#ff3b4e"
MODE = ["day"]


def P(name, color, rough=0.8, spec=0.14):
    return M("rs_" + name, color, rough, spec=spec)


def lit(col, e=1.0):
    """빛나는 띠와 화면: 경보 룩에서는 빨강."""
    return glow(RD if MODE[0] == "red" else col, e)


def lamp(loc, col, energy, r=1.0, shadow=False):
    L = A.lamp(loc, col, energy, r)
    L.data.use_shadow = shadow
    L.data.specular_factor = 0.15
    return L


def down(loc, col, energy, r=1.5):
    """천장에서 아래로만 비추는 빛 (천장에 하얀 얼룩이 생기지 않음)."""
    ld = bpy.data.lights.new("rs_down", "SPOT")
    ld.energy, ld.color, ld.spot_size, ld.spot_blend, ld.shadow_soft_size = energy, S.hexcol(col)[:3], math.radians(150), 1.0, r
    ld.use_shadow, ld.specular_factor = False, 0.1
    ob = S._link(bpy.data.objects.new("rs_down", ld))
    ob.location = loc
    return ob


def key(loc, to, col, energy, r=1.6):
    """얼굴을 비추는 큰 빛 (그림자 있음, 천장은 안 비춤)."""
    ob = down(loc, col, energy, r)
    ob.name, ob.data.name = "rs_key", "rs_key"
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


def bolt(cx, cz, r):
    """번개 (반시계)."""
    return [(cx + a * r, cz + b * r) for a, b in ((-0.15, -1.0), (0.6, 0.18), (0.12, 0.18), (0.42, 1.0), (-0.5, -0.14), (0.02, -0.14))]


def drop(cx, cz, r):
    return [(cx + 0.72 * r * math.sin(t) * -1 * (1 if True else 0), cz - 0.3 * r + 0.72 * r * -math.cos(t)) for t in (-2.35 + 4.7 * k / 22 for k in range(23))] [::-1] + [(cx, cz + r)]


def gear(cx, cz, r, n=8):
    q = []
    for k in range(n):
        for a, b in ((-0.30, 0.78), (-0.17, 1.0), (0.17, 1.0), (0.30, 0.78)):
            t = TAU * (k + a) / n
            q.append((cx + r * b * math.cos(t), cz + r * b * math.sin(t)))
    return q


def flat_pic(sh, kind, cx, cz, r, y, m, t=0.12, hole=None):
    """벽에 붙는 도톰한 그림. hole: 가운데 다른 색 동그라미 재질."""
    f = {"heart": heart, "bolt": bolt, "drop": drop, "gear": gear, "star": star}[kind]
    sh.prism(f(cx, cz, r), y - 0.06, y + t, m, 0.0)
    if hole:
        sh.prism(disc(cx, cz, r * 0.36), y - 0.06, y + t + 0.08, hole, 0.0)


def robot_face(sh, cx, cz, r, y, c, eye):
    """단순한 둥근네모 로봇 얼굴 그림."""
    sh.prism(rrect(cx, cz, 2 * r, 1.6 * r, 0.45 * r), y - 0.06, y + 0.12, c, 0.0)
    sh.prism(rrect(cx, cz, 1.5 * r, 1.0 * r, 0.3 * r), y - 0.06, y + 0.2, P("fscr", "#28305e", 0.5, 0.3), 0.0)
    for s in (-1, 1):
        sh.prism(disc(cx + s * 0.36 * r, cz, 0.17 * r, 0.24 * r, 20), y, y + 0.28, eye, 0.0)
    sh.prism(rect(cx - 0.07 * r, cx + 0.07 * r, cz + 0.7 * r, cz + 1.1 * r), y - 0.04, y + 0.08, c, 0.0)
    sh.prism(disc(cx, cz + 1.18 * r, 0.17 * r, None, 18), y - 0.06, y + 0.14, eye, 0.0)


def floor_mat(name, cols, seam, rug, size=2.6):
    """큰 타일 두 색 + 둥근 깔개 (모두 재질 안의 색)."""
    n = Nodes(name, 0.5, 0.3)
    u, v = n.math("DIVIDE", n.math("ADD", n.x, size / 2), size), n.math("DIVIDE", n.y, size)
    k = n.math("FLOORED_MODULO", n.math("ADD", n.math("FLOOR", u), n.math("FLOOR", v)), 2.0)
    col = n.mix(n.math("GREATER_THAN", k, 0.5), cols[0], cols[1])
    for q in (u, v):
        f = n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FLOORED_MODULO", q, 1.0), 0.5))
        col = n.mix(ramp01(n, f, 0.5 - 0.075 / size, 0.5 - 0.03 / size), col, seam)
    if rug:
        dx, dy = n.math("SUBTRACT", n.x, rug[0]), n.math("SUBTRACT", n.y, rug[1])
        r = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", dx, dx), n.math("MULTIPLY", dy, dy)))
        for R, c in rug[2]:
            col = n.mix(ramp01(n, r, R + 0.05, R - 0.05), col, c)
    return n.done(col)


# ------------------------------------------------------------------ 방 껍데기
def shell(W, YB, YF, H, c, fl):
    """닫힌 방: 바닥, 네 벽(아래쪽 짙은 띠, 빛 띠), 천장과 큰 등. c: wall, low, trim, ceil, strip 색."""
    K.grid_mesh("rs_floor", [-W - 0.6, 0, W + 0.6], [YB - 0.6, 0, 10, YF + 0.6], lambda x, y: 0.0, fl)
    wall, low, trim, ceil = P("wall_" + c["wall"][1:], c["wall"], 0.9, 0.06), P("low_" + c["low"][1:], c["low"], 0.85, 0.1), P("trim_" + c["trim"][1:], c["trim"], 0.7, 0.2), P("ceil_" + c["ceil"][1:], c["ceil"], 0.92, 0.04)
    obs = []

    def side(L, name):
        sh = Shape()
        box(sh, -L - 0.5, L + 0.5, -0.6, 0.0, -0.3, H + 0.4, wall, 0.0)
        box(sh, -L - 0.3, L + 0.3, -0.3, 0.14, -0.2, 2.1, low, 0.04)
        box(sh, -L - 0.3, L + 0.3, -0.3, 0.26, 2.02, 2.32, trim, 0.06)
        box(sh, -L - 0.3, L + 0.3, -0.3, 0.3, -0.2, 0.36, trim, 0.06)
        box(sh, -L - 0.3, L + 0.3, -0.3, 0.32, H - 1.0, H - 0.72, lit(c["strip"], 1.0), 0.0)
        box(sh, -L - 0.3, L + 0.3, -0.3, 0.5, H - 0.62, H + 0.2, trim, 0.08)
        return sh
    obs.append(link(side(W, "b"), "rs_wall_b", (0, YB, 0)))
    L, ym = (YF - YB) / 2, (YF + YB) / 2
    obs.append(link(side(L, "l"), "rs_wall_l", (W, ym, 0), math.pi / 2))
    obs.append(link(side(L, "r"), "rs_wall_r", (-W, ym, 0), -math.pi / 2))
    with K.cut((0.0, YF - 0.2, 0.0), (0.0, -1.0, 0.0)):
        obs.append(link(side(W, "f"), "rs_wall_f", (0, YF, 0), math.pi))
    sh = Shape()
    box(sh, -W - 0.6, W + 0.6, YB - 0.6, YF + 0.6, H, H + 0.5, ceil, 0.0)
    obs.append(link(sh, "rs_ceil"))
    sh = Shape()                                                                            # 큰 둥근 천장등
    n = 3
    for i in range(n):
        y = YB + (YF - YB) * (i + 0.45) / n
        for x in (-W * 0.42, W * 0.42):
            box(sh, x - 2.1, x + 2.1, y - 0.95, y + 0.95, H - 0.22, H + 0.1, trim, 0.1)
            box(sh, x - 1.75, x + 1.75, y - 0.6, y + 0.6, H - 0.32, H, glow("#ff6a6a", 0.9) if MODE[0] == "red" else glow("#fff2d0", 1.15), 0.05)
    obs.append(link(sh, "rs_ceil_l"))
    for o in obs:
        o.visible_shadow = False
    return wall, low, trim


def wall_L(sh, name, W, ym):
    """왼쪽 벽(+x) 앞에 거는 것. 지역 x = 세계 y - ym, 지역 +y 가 방 안쪽."""
    ob = link(sh, name, (W, ym, 0), math.pi / 2)
    ob.visible_shadow = False
    return ob


def wall_R(sh, name, W, ym):
    """오른쪽 벽(-x). 지역 x = ym - 세계 y."""
    ob = link(sh, name, (-W, ym, 0), -math.pi / 2)
    ob.visible_shadow = False
    return ob


def window(sh, cx, cz, r, trim):
    """둥근 창과 창밖 도시 그림 (큼직한 건물 셋)."""
    red = MODE[0] == "red"
    sh.prism(disc(cx, cz, r + 0.34, None, 40), -0.2, 0.34, trim, 0.08)
    sh.prism(disc(cx, cz, r, None, 40), -0.1, 0.42, glow("#8c2c50", 0.8) if red else glow("#9fe0f6", 0.85), 0.0)
    c = ("#5c2048", "#6c2850", "#4c1c40") if red else ("#8c9cec", "#7ec4e6", "#a88ee4")
    for i, (x, w, h) in enumerate(((-0.5, 0.42, 0.35), (0.05, 0.5, 0.72), (0.56, 0.36, 0.18))):
        zb = cz - math.sqrt(max(0.05, r * r * 0.9 - (abs(x) * r + w * r / 2) ** 2))
        sh.prism(rrect(cx + x * r, (zb + cz + h * r * 0.6) / 2, w * r, cz + h * r * 0.6 - zb, 0.14), 0.3, 0.5 + 0.05 * i, P("ct%s%d" % (MODE[0], i), c[i], 0.9), 0.0)
        sh.prism(rrect(cx + x * r, cz + h * r * 0.6 - 0.42, w * r * 0.55, 0.26, 0.1), 0.4, 0.58 + 0.05 * i, lit(YL, 1.0), 0.0)
    if not red:
        sh.prism(disc(cx + 0.45 * r, cz + 0.58 * r, 0.2 * r, None, 22), 0.3, 0.5, glow("#fff4c0", 1.1), 0.0)


def door(sh, cx, trim, col):
    """미닫이 문 (둥근 창 하나)."""
    sh.prism(rrect(cx, 3.6, 4.2, 7.6, 0.7), -0.2, 0.4, trim, 0.08)
    sh.prism(rrect(cx, 3.45, 3.4, 7.0, 0.5), -0.1, 0.52, P("door_" + col[1:], col, 0.7, 0.2), 0.05)
    sh.prism(disc(cx, 4.9, 0.85, None, 30), 0.3, 0.62, trim, 0.04)
    sh.prism(disc(cx, 4.9, 0.6, None, 30), 0.3, 0.7, lit("#bfeaf6", 0.8), 0.0)
    sh.prism(rrect(cx - 1.2, 3.1, 0.3, 1.3, 0.14), 0.3, 0.72, lit(YL, 0.9), 0.0)


def speaker(sh, cx, cz, s, trim):
    """벽 스피커. 경보 룩에서는 빨갛게 켜짐."""
    red = MODE[0] == "red"
    sh.prism(rrect(cx, cz, 2.0 * s, 1.7 * s, 0.4 * s), -0.1, 0.62, P("spk", "#4a5296", 0.65, 0.25), 0.12)
    sh.prism(disc(cx, cz, 0.68 * s, None, 32), 0.4, 0.74, lit(MT, 1.1) if red else P("spkr", MT, 0.6, 0.2), 0.0)
    sh.prism(disc(cx, cz, 0.52 * s, None, 32), 0.4, 0.82, P("spkd", "#2c3264", 0.7, 0.2), 0.0)
    sh.prism(disc(cx, cz, 0.22 * s, None, 24), 0.5, 0.92, glow("#ff7a6a", 1.2) if red else P("spkc", "#7c86cc", 0.6, 0.2), 0.05)


# ------------------------------------------------------------------ 책걸상
SEAT_H, TOP = 1.0, 2.68


def chair(sh, x, col, y=0.0):
    c, leg = P("ch_" + col[1:], col, 0.65, 0.22), P("leg", "#7c86c4", 0.5, 0.35)
    box(sh, x - 0.82, x + 0.82, y - 0.78, y + 0.72, SEAT_H - 0.24, SEAT_H - 0.02, c, 0.1)
    sh.prism(rrect(x, 2.15, 1.6, 1.25, 0.35), y - 1.02, y - 0.8, c, 0.08)
    for s in (-1, 1):
        box(sh, x + s * 0.5 - 0.1, x + s * 0.5 + 0.1, y - 0.98, y - 0.82, 0.7, 1.75, leg, 0.03)
    box(sh, x - 0.22, x + 0.22, y - 0.24, y + 0.2, 0.1, SEAT_H - 0.15, leg, 0.06)
    box(sh, x - 0.72, x + 0.72, y - 0.62, y + 0.58, 0.02, 0.2, leg, 0.07)


def class_seat(k, x, y, yaw, col, pic):
    """책상 + 의자 한 벌. 앉는 자리 = 원점, 앞 = 지역 +y."""
    sh = Shape()
    chair(sh, 0.0, col)
    top, leg = P("dtop", "#fff0d4", 0.55, 0.22), P("leg", "#7c86c4", 0.5, 0.35)
    m = P("ch_" + col[1:], col, 0.65, 0.22)
    box(sh, -1.85, 1.85, 0.92, 2.42, TOP - 0.2, TOP, top, 0.08)
    for s in (-1, 1):
        box(sh, s * 1.68 - 0.11, s * 1.68 + 0.11, 1.06, 2.26, 0.05, TOP - 0.12, leg, 0.05)
    box(sh, -1.62, 1.62, 2.1, 2.22, 0.5, TOP - 0.14, m, 0.0)                                  # 앞 가림판과 그림
    flat_pic(sh, pic, 0.0, 1.5, 0.5, 2.24, P("dpic", "#fff6e2", 0.7))
    if k % 2 == 0:                                                                            # 책 두 권
        box(sh, 1.0, 1.6, 1.35, 2.15, TOP - 0.03, TOP + 0.14, P("bk1", "#ff9a3c", 0.75), 0.04)
        box(sh, 1.05, 1.57, 1.42, 2.1, TOP + 0.1, TOP + 0.27, P("bk2", "#5cc8c0", 0.75), 0.04)
    else:                                                                                     # 필기판
        sh.prism(rrect(-1.2, TOP + 0.36, 0.95, 0.72, 0.14), 1.95, 2.08, leg, 0.03)
        sh.prism(rrect(-1.2, TOP + 0.36, 0.74, 0.5, 0.1), 1.86, 2.0, lit(CY, 0.8), 0.0)
    link(sh, "rs_seat%d" % k, (x, y, 0.0), yaw)


# ------------------------------------------------------------------ 급식실
def steam(name, x, y, z, s=1.0, n=4, ph0=0.0):
    sm = P("steam", "#fbf6f2", 0.95, 0.02)
    for k in range(n):
        F = SB("%s%d" % (name, k))
        ball(F, (0, 0, 0), 0.3 * s, 0.26 * s, 0.28 * s, sm, 22, 13)
        ball(F, (0.17 * s, 0.02, 0.12 * s), 0.2 * s, 0.18 * s, 0.2 * s, sm, 18, 11)
        for o in F.build(shadows=False):
            ph = "((frame/48+%.2f)%%1)" % (k / n + ph0)
            o.location = (x, y, z)
            drive(o, "location", "%.2f+%.2f*%s" % (z, 1.8 * s, ph), 2)
            drive(o, "location", "%.2f+%.2f*sin(%s*6.283+%d)" % (x, 0.14 * s, ph, k), 0)
            for ax in range(3):
                drive(o, "scale", "0.04+0.96*sin(3.1416*%s)" % ph, ax)


def oil_drum(x, y, r, z0, h, col, face):
    """커다란 기름 통: 배가 부른 둥근 통, 굵은 테 둘, 앞에 물방울 표시와 꼭지."""
    B = SB("rs_drum")
    m, band = P("drum_" + col[1:], col, 0.45, 0.35), P("dband", "#4c5698", 0.5, 0.35)
    loft(B, [oval(x, y, z0 + h * t, r * k, r * k, 44) for t, k in ((0, 0.82), (0.02, 0.9), (0.1, 0.96), (0.5, 1.0), (0.9, 0.96), (0.98, 0.9), (1.0, 0.82), (1.02, 0.4))], m)
    for t in (0.2, 0.8):
        loft(B, [oval(x, y, z0 + h * t + q, r * k, r * k, 44) for q, k in ((-0.2, 0.9), (-0.17, 1.05), (0.17, 1.05), (0.2, 0.9))], band)
    loft(B, [oval(x, y, z0 + h * q, r * k, r * k, 30) for q, k in ((1.0, 0.3), (1.06, 0.3), (1.07, 0.2))], band)
    B.build()
    sh = Shape()
    yf = y + r
    sh.prism(disc(x, z0 + h * 0.62, r * 0.52, None, 36), yf - 0.3, yf + 0.12, P("dlab", "#fff0d4", 0.7), 0.05)
    if face == "drop":
        sh.prism(drop(x, z0 + h * 0.62, r * 0.36), yf, yf + 0.24, P("oil", "#2a2440", 0.35, 0.5), 0.0)
        sh.prism(disc(x + 0.1 * r, z0 + h * 0.57, r * 0.06, r * 0.1, 16), yf, yf + 0.32, P("dlab", "#fff0d4", 0.7), 0.0)
    else:
        flat_pic(sh, "bolt", x, z0 + h * 0.62, r * 0.36, yf + 0.12, P("dbolt", OR, 0.6))
    link(sh, "rs_drumf")


def faucet(x, y, z):
    """통 앞 꼭지: 굵은 관이 앞으로 나와 아래로 꺾임, 둥근 손잡이."""
    B = SB("rs_tap")
    m, h = P("tap", "#ffd45c", 0.35, 0.5), P("taph", "#ff6a5c", 0.5, 0.3)
    rope(B, [(x, y - 0.3, z), (x, y + 0.45, z), (x, y + 0.68, z - 0.08), (x, y + 0.74, z - 0.3), (x, y + 0.74, z - 0.62)], 0.15, m, 16)
    loft(B, [oval(x, y + 0.74, z - 0.62 + q, r, r, 22) for q, r in ((-0.1, 0.12), (-0.1, 0.2), (0.06, 0.2), (0.08, 0.14))], m)
    capsule(B, (x, y + 0.35, z + 0.1), (x, y + 0.35, z + 0.42), 0.08, m, 12)
    capsule(B, (x - 0.3, y + 0.35, z + 0.45), (x + 0.3, y + 0.35, z + 0.45), 0.12, h, 14)
    B.build()


def cup(B, x, y, z, s, col, oil=True):
    m = P("cup_" + col[1:], col, 0.5, 0.3)
    loft(B, [oval(x, y, z + h * s, r * s, r * s, 26) for h, r in ((0, 0.2), (0.04, 0.24), (0.62, 0.3), (0.66, 0.28), (0.62, 0.24), (0.5, 0.23))], m)
    if oil:
        ball(B, (x, y, z + 0.53 * s), 0.245 * s, 0.245 * s, 0.05 * s, P("oil", "#2a2440", 0.35, 0.5), 24, 10)


def rice_cooker(x, y, z, s, col):
    """진짜 밥솥: 둥근 몸, 열린 뚜껑, 수북한 밥."""
    B = SB("rs_cooker")
    m, w = P("ck_" + col[1:], col, 0.45, 0.32), P("rice", "#fffaf0", 0.9, 0.06)
    loft(B, [oval(x, y, z + h * s, r * s, r * s, 44) for h, r in ((0, 0.8), (0.05, 0.98), (0.3, 1.16), (0.9, 1.22), (1.35, 1.16), (1.45, 1.1), (1.42, 0.98), (1.2, 0.95))], m)
    ball(B, (x, y, z + 1.32 * s), 0.98 * s, 0.98 * s, 0.42 * s, w, 40, 20)
    for i in range(16):                                                                       # 밥알 덩어리 (통통하게)
        a, q = 2.4 * i, 0.82 * math.sqrt((i + 0.5) / 16)
        ball(B, (x + q * s * math.cos(a), y + q * s * math.sin(a), z + (1.36 + 0.34 * math.sqrt(max(0.0, 1 - q * q))) * s), 0.19 * s, 0.15 * s, 0.13 * s, w, 14, 9)
    loft(B, [oval(x, y, z + (0.62 + q) * s, r * s, r * s, 44) for q, r in ((-0.1, 1.15), (-0.08, 1.26), (0.08, 1.27), (0.1, 1.16))], P("ckb", "#ffd9a0", 0.5, 0.3))
    B.build()
    sh = Shape()                                                                              # 뒤로 젖혀 세운 뚜껑
    sh.prism(disc(x, z + 2.35 * s, 1.12 * s, 0.98 * s, 40), y - 1.25 * s, y - 1.0 * s, m, 0.1)
    sh.prism(disc(x, z + 2.35 * s, 0.86 * s, 0.74 * s, 36), y - 1.1 * s, y - 0.93 * s, P("cklid", "#e8ecf4", 0.4, 0.4), 0.0)
    box(sh, x - 0.4 * s, x + 0.4 * s, y - 1.2 * s, y - 0.98 * s, z + 1.0 * s, z + 1.6 * s, m, 0.05)
    sh.prism(rrect(x, z + 0.62 * s, 0.9 * s, 0.5 * s, 0.16 * s), y + 0.9 * s, y + 1.36 * s, P("fscr", "#28305e", 0.5, 0.3), 0.04)
    sh.prism(heart(x, z + 0.62 * s, 0.16 * s), y + 1.2 * s, y + 1.43 * s, lit(OR, 1.1), 0.0)
    link(sh, "rs_cookerf")
    steam("rs_ckst%d_" % int(x * 10), x, y, z + 1.95 * s, 1.0 * s, 4, 0.1 * abs(x))


def fruit_box(x, y, z, kind):
    """나무 상자에 담긴 과일."""
    sh = Shape()
    wd = P("crate", "#c88850", 0.8)
    box(sh, x - 0.95, x + 0.95, y - 0.6, y - 0.45, z, z + 0.62, wd, 0.04)
    box(sh, x - 0.95, x + 0.95, y + 0.45, y + 0.6, z, z + 0.62, wd, 0.04)
    for s in (-1, 1):
        box(sh, x + s * 0.82 - 0.08, x + s * 0.82 + 0.08, y - 0.5, y + 0.5, z + 0.02, z + 0.56, wd, 0.03)
    box(sh, x - 0.85, x + 0.85, y - 0.5, y + 0.5, z + 0.02, z + 0.12, wd, 0.0)
    link(sh, "rs_fbox")
    B = SB("rs_fruit")
    st = P("stem", "#6a8a3c", 0.8)
    if kind == "banana":
        m = P("banana", "#ffd84a", 0.6, 0.2)
        for i in range(5):
            u = -0.56 + 0.28 * i
            rope(B, [(x + u + 0.18 * (t - 0.5), y - 0.34 + 0.72 * t, z + 0.5 + 0.42 * math.sin(math.pi * (0.12 + 0.76 * t))) for t in (j / 8 for j in range(9))], 0.13, m, 14)
        return B.build()
    c = {"apple": "#f0523e", "orange": "#ff9a2c"}[kind]
    m = P("fr_" + kind, c, 0.45, 0.3)
    for i, (a, b, h) in enumerate(((-0.5, -0.16, 0.44), (0.02, -0.2, 0.46), (0.54, -0.14, 0.44), (-0.26, 0.2, 0.5), (0.28, 0.2, 0.5), (-0.24, -0.02, 0.86), (0.26, 0.0, 0.88))):
        ball(B, (x + a, y + b, z + h), 0.28, 0.27, 0.26, m, 24, 15)
        capsule(B, (x + a, y + b, z + h + 0.22), (x + a + 0.05, y + b, z + h + 0.35), 0.035, st, 10)
    B.build()


def table(y, n, xs, cols, name):
    """긴 식탁 (뒤쪽에 카메라를 보고 앉는 의자). 앉는 자리 y, 상판 y+0.92..y+2.5."""
    sh = Shape()
    top, leg = P("dtop", "#fff0d4", 0.55, 0.22), P("leg", "#7c86c4", 0.5, 0.35)
    X = max(abs(x) for x in xs) + 1.8
    box(sh, -X, X, y + 0.92, y + 2.5, TOP - 0.24, TOP, top, 0.1)
    box(sh, -X + 0.12, X - 0.12, y + 1.0, y + 2.42, TOP - 0.36, TOP - 0.14, P("tedge", MT, 0.6, 0.2), 0.0)
    box(sh, -X + 0.4, X - 0.4, y + 2.12, y + 2.26, 0.5, TOP - 0.2, P("skirt", "#6c7cd8", 0.65, 0.2), 0.0)      # 앞 가림판 (다리를 가림)
    for k in range(4):
        x = (1.5 - k) * 3.7
        flat_pic(sh, ("star", "bolt", "heart", "gear")[k], x, 1.45, 0.42, y + 2.26, P("dpic", "#fff6e2", 0.7))
    for x in (-X + 0.7, 0.0, X - 0.7):
        box(sh, x - 0.2, x + 0.2, y + 1.94, y + 2.18, 0.1, TOP - 0.2, leg, 0.05)
        box(sh, x - 0.45, x + 0.45, y + 1.3, y + 2.4, 0.02, 0.22, leg, 0.07)
    for i, x in enumerate(xs):
        chair(sh, x, cols[i % len(cols)], y)
    link(sh, name)
