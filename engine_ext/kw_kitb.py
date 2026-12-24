# -*- coding: utf-8 -*-
"""31편 "무덤에서 깨어난 왕의 첫 출근" 세트B(편의점) 공용 부품 + 룩 (engine_ext, 2026-12). 전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음).

완전 오리지널 가게 "등불" : 짙은 자두색 + 크림 + 등불 호박색, 상징은 작은 등불 그림. 글자·로고·줄무늬 간판 없음. 실제 편의점 상표의 색 조합을 쓰지 않음.
render/ 에 복사해서 setlib/kw_store·kw_street 가 import 한다. import 되면 LOOKS 에 룩을 등록한다 (26~29편 부품 재사용).

룩: kw_store_day / kw_store_night / kw_store_off(불 꺼짐, 푸른 달빛) / kw_store_relight(어두운 가게, 벽 등불 없음, 앞쪽 등불 자리만 은은한 온기) / kw_store_glow(다시 켜진 호박빛)
    kw_street_day / kw_street_night / kw_street_off / kw_street_dawn
등불: 세트A 의 kw_lamp_part.py 를 그대로 쓴다 (kw_past 처마 등불과 같은 모양). 간판 그림도 그 옆모습.
반짝임 방지: 붙는 부품은 0.06 이상 띄우거나 파묻음, 바닥 무늬는 재질 안에서만, 반투명 재질·가는 줄·촘촘한 격자 없음.
"""
import math

import gp_kitc as K
import kw_lamp_part as L
import mu_kita as D
import pk_kita as P
import sets as S
from dr_kitb import _Door as Shape

M, glow, ball, cyl, loft, oval, rbox = K.M, K.glow, K.ball, K.cyl, K.loft, K.oval, K.rbox
SB, Batch, Nodes, capsule, cached = K.SB, K.Batch, K.Nodes, K.capsule, K.cached
ss, ramp01, sky_glow = K.ss, D.ramp01, D.sky_glow
PLUM, PLUM_D, CREAM, AMBER = "#6b3a5b", "#4c2942", "#f6ead0", "#ffb648"
_DOF = ((18.0, 0.0), (10.0, 2.5), (5.5, 5.0))

_DAY = dict(sky=[(0.0, "#fdf3dc"), (0.07, "#d4ecf6"), (0.28, "#84c6f2"), (0.8, "#4a9ae2")], clouds=[(0.5, "#e6eef4"), (0.75, "#ffffff")])
_NIGHT = dict(sky=[(-0.2, "#3c5aa6"), (0.0, "#36539e"), (0.12, "#264084"), (0.38, "#17295e"), (1.0, "#0c163c")],
              clouds=[(0.5, "#22397a"), (0.75, "#304c92")])
_OFF = dict(sky=[(-0.2, "#4668b6"), (0.0, "#4062ae"), (0.12, "#2c4c96"), (0.38, "#1a306c"), (1.0, "#0c1744")],
            clouds=[(0.5, "#28448a"), (0.75, "#3858a0")])
_DAWN = dict(sky=[(0.0, "#fff0c4"), (0.06, "#ffd6b0"), (0.18, "#f4bcc8"), (0.42, "#a8b8ec"), (1.0, "#6a98e0")],
             clouds=[(0.5, "#f2bcc0"), (0.75, "#fff0dc")])


def _in(**k):
    d = dict(sat=1.08, contrast=0.05, bloom=0.28, bloom_threshold=0.93, bloom_size=0.5, haze=None, dof=_DOF)
    d.update(k)
    return d


S.LOOKS["kw_store_day"] = _in(kw="day", exposure=0.1, lift=(0.004, 0.002, 0.0), sun=dict(energy=0.0, elev=40.0, az=150.0, color="#ffffff", angle=3.0),
                              ambient=dict(color="#e4dcdc", strength=0.66), **_DAY)
S.LOOKS["kw_store_night"] = _in(kw="night", exposure=0.1, lift=(0.004, 0.002, 0.002), sun=dict(energy=0.0, elev=40.0, az=150.0, color="#ffffff", angle=3.0),
                                ambient=dict(color="#dccdd0", strength=0.62), night=True, no_stars=True, **_NIGHT)
S.LOOKS["kw_store_off"] = _in(kw="off", exposure=0.3, sat=1.04, contrast=0.07, lift=(0.0, 0.003, 0.014), bloom=0.36, bloom_threshold=0.9,
                              sun=dict(energy=0.0, elev=40.0, az=150.0, color="#c4d4ff", angle=3.0),
                              ambient=dict(color="#5a74b8", strength=0.5), night=True, no_stars=True, **_OFF)
S.LOOKS["kw_store_relight"] = _in(kw="relight", exposure=0.26, sat=1.06, contrast=0.07, lift=(0.004, 0.002, 0.008), bloom=0.4, bloom_threshold=0.88,
                                  sun=dict(energy=0.0, elev=40.0, az=150.0, color="#c4d4ff", angle=3.0),
                                  ambient=dict(color="#5a74b8", strength=0.42), night=True, no_stars=True, **_OFF)
S.LOOKS["kw_store_glow"] = _in(kw="glow", exposure=0.12, lift=(0.010, 0.004, 0.0), bloom=0.42, bloom_threshold=0.88, bloom_size=0.6,
                               sun=dict(energy=0.0, elev=40.0, az=150.0, color="#ffffff", angle=3.0),
                               ambient=dict(color="#dcae8c", strength=0.6), night=True, no_stars=True, **_NIGHT)


S.LOOKS["kw_street_day"] = _in(kw="day", exposure=0.03, sat=1.1, lift=(0.004, 0.002, 0.0), bloom=0.26, bloom_threshold=0.94,
                               haze=dict(color="#dcecf4", start=80.0, scale=290.0, max=0.7), sun=dict(energy=2.9, elev=46.0, az=36.0, color="#fff0d4", angle=2.0),
                               ambient=dict(color="#b8cef0", strength=0.72), **_DAY)
_nh = dict(night=True, no_stars=True, sun=dict(energy=1.1, elev=50.0, az=-34.0, color="#d4deff", angle=3.0))
S.LOOKS["kw_street_night"] = _in(kw="night", exposure=0.26, sat=1.1, contrast=0.06, lift=(0.0, 0.003, 0.012), bloom=0.44, bloom_threshold=0.86, bloom_size=0.62,
                                 haze=dict(color="#3c5ca8", start=60.0, scale=230.0, max=0.72), ambient=dict(color="#6078bc", strength=0.6), **_nh, **_NIGHT)
_nh = dict(_nh, sun=dict(energy=1.9, elev=48.0, az=-34.0, color="#dbe4ff", angle=3.0))
S.LOOKS["kw_street_off"] = _in(kw="off", exposure=0.32, sat=1.06, contrast=0.06, lift=(0.0, 0.003, 0.014), bloom=0.38, bloom_threshold=0.88, bloom_size=0.6,
                               haze=dict(color="#4668b2", start=60.0, scale=230.0, max=0.74), ambient=dict(color="#667ec4", strength=0.7), **_nh, **_OFF)
S.LOOKS["kw_street_dawn"] = _in(kw="dawn", exposure=0.08, sat=1.1, lift=(0.006, 0.002, 0.003), bloom=0.34, bloom_threshold=0.91, bloom_size=0.6,
                                haze=dict(color="#fbd8cc", start=65.0, scale=250.0, max=0.72), sun=dict(energy=2.5, elev=30.0, az=48.0, color="#ffdcb4", angle=2.5),
                                ambient=dict(color="#b8b8e4", strength=0.74), **_DAWN)


# ------------------------------------------------------------------ 등불
def lamp(x, y, z, s=1.0, on=True, shine=60.0):
    """매달린 낡은 등불 (세트A 의 kw_lamp_part 와 같은 것). z = 고리 맨 위, 아래로 2.06 * s."""
    r = L.lamp("kw_l", x, y, z, s=s, on=on)
    if on and shine:
        L.shine(r, shine)
    return r


def _arc(cx, cz, r, a0, a1, n):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cz + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


def picto(name, x, y, z, s, yaw=0.0, on=True, disc=True, e=1.5, mat=None):
    """가게 상징: 둥근 크림 판 위의 작은 등불 그림 (판 반지름 s). yaw 0 이면 앞이 +y. (x, y) 는 벽 면 자리."""
    import bpy
    d = Shape()
    plum, cream = M("kw_plum", PLUM, 0.55), M("kw_cream", CREAM, 0.6)
    am = glow(AMBER, e) if on else M("kw_amber_off", "#8a7488", 0.6)
    if mat:                                                                                                  # 한 가지 색 표시 (의자 등받이)
        plum, am = mat, M("kw_plum_d", PLUM_D, 0.6)
    q = lambda pts: [(a * s, b * s) for a, b in pts]                                                        # noqa: E731
    if disc:
        d.ring(q(_arc(0, 0, 1.0, 0, 352.5, 47)), q(_arc(0, 0, 0.84, 0, 352.5, 47)), -0.1, 0.24, plum, bevel=0.05)
        d.prism(q(_arc(0, 0, 0.88, 0, 352.5, 47)), -0.1, 0.12, cream, bevel=0.0)
    f0, f1 = (0.06, 0.24) if disc else (0.0, 0.13)
    d.prism(q([(-0.42, -0.66), (0.42, -0.66), (0.42, -0.5), (-0.42, -0.5)]), f0, f1, plum, bevel=0.03)      # 바닥판
    for a in (-1, 1):
        d.prism(q([(a * 0.29 - 0.05, -0.54), (a * 0.29 + 0.05, -0.54), (a * 0.29 + 0.05, 0.2), (a * 0.29 - 0.05, 0.2)]), f0, f1 - 0.05, plum, bevel=0.0)
    d.prism(q([(-0.54, 0.24), (-0.4, 0.16), (0.4, 0.16), (0.54, 0.24), (0.3, 0.34), (0.1, 0.5), (-0.1, 0.5), (-0.3, 0.34)]), f0, f1, plum, bevel=0.03)
    d.ring(q(_arc(0, 0.6, 0.14, 0, 345, 23)), q(_arc(0, 0.6, 0.065, 0, 345, 23)), f0, f1 - 0.05, plum, bevel=0.0)
    d.prism(q([(0.0, 0.1), (-0.1, -0.06), (-0.17, -0.24), (-0.13, -0.38), (0.0, -0.44), (0.13, -0.38), (0.17, -0.24), (0.1, -0.06)]), f0, f1, am, bevel=0.03)   # 불꽃
    ob = S._link(bpy.data.objects.new(name, d.done(name)))
    ob.location, ob.rotation_euler = (x, y, z), (0.0, 0.0, math.radians(yaw))
    return ob


# ------------------------------------------------------------------ 상품 (글자 없는 큰 덩어리 색 포장)
GOODS = ("#8c4a74", "#f0a848", "#e07a62", "#7fae94", "#f3dfb4", "#5c88a8", "#d890a4", "#b8c46c", "#a06a48")


def goods(B, G, at, w, h, d, kind, i):
    """포장 하나. at(u, v, z): 선반 길이 방향 u, 앞으로 v. B 상자용 Batch, G 둥근 것용 SB. yaw90 이면 at 이 돌려 줌."""
    c, c2 = GOODS[i % len(GOODS)], GOODS[(i * 4 + 3) % len(GOODS)]
    if c2 == c:
        c2 = CREAM
    m, m2 = M("kw_gd_" + c[1:], c, 0.6), M("kw_gd_" + c2[1:], c2, 0.6)
    (x, y, z), sw = at(0.0, 0.0, 0.0), at.swap
    sz = lambda a, b, hh: (b, a, hh) if sw else (a, b, hh)                                                   # noqa: E731
    if kind == 0:                                                                                            # 상자 + 굵은 색 띠
        B.box((x, y, z + h / 2 - 0.02), sz(w, d, h), m)
        B.box((x, y, z + h * 0.42), sz(w + 0.12, d + 0.12, h * 0.34), m2)
    elif kind == 1:                                                                                          # 통통한 봉지
        r = []
        for q, t in ((0.62, 0.0), (0.9, 0.1), (1.0, 0.34), (0.98, 0.62), (0.86, 0.84), (0.8, 0.95), (0.84, 1.0)):
            ring = []
            for k in range(28):
                a = 2 * math.pi * k / 28
                e = (abs(math.cos(a)) ** 3.4 + abs(math.sin(a)) ** 3.4) ** (-1 / 3.4)
                th = d * 0.46 * (1.0 - 0.72 * ss((t - 0.55) / 0.4))
                u, v = w / 2 * q * e * math.cos(a), th * e * math.sin(a)
                ring.append((x + (v if sw else u), y + (-u if sw else v), z - 0.02 + h * t))
            r.append(ring)
        loft(G, r[:3], m)
        loft(G, r[2:], m2)
    else:                                                                                                    # 둥근 통 + 뚜껑
        R = min(w, d) * 0.47
        loft(G, [oval(x, y, z + t * h, q * R, q * R, 30) for q, t in ((0.9, -0.02), (1.0, 0.05), (1.0, 0.8), (0.9, 0.84))], m)
        loft(G, [oval(x, y, z + t * h, q * R, q * R, 30) for q, t in ((0.8, 0.8), (1.08, 0.82), (1.08, 0.97), (0.96, 1.0))], m2)


class Row:
    """선반 좌표. s=0: 벽이 뒤(+y 를 봄), 길이는 x / s=±1: 벽이 x=s*X, 길이는 y."""

    def __init__(self, x, y, z, swap):
        self.p, self.swap = (x, y, z), swap

    def __call__(self, u, v, w):
        return (self.p[0] + (v if self.swap else u), self.p[1] + (u if self.swap else v), self.p[2] + w)


def fill_shelf(B, G, a0, a1, c, z, depth, hmax, swap, rng, seed):
    """a0..a1 을 폭 0.8~1.15 포장으로 채움 (사이 0.12 이상). c: 선반 깊이 가운데 자리."""
    a, k = a0 + 0.1, seed
    while a < a1 - 0.7:
        w = min(rng.choice((0.82, 0.95, 1.1)), a1 - 0.1 - a)
        kind = k % 3
        h = hmax * rng.uniform(0.8, 0.98)
        p = (c, a + w / 2, z) if swap else (a + w / 2, c, z)
        goods(B, G, Row(*p, swap), w, h, depth, kind, k * 2)
        a, k = a + w + rng.uniform(0.13, 0.18), k + 1


# ------------------------------------------------------------------ 빛과 바깥 풍경
def spot(at, to, deg, power, col, soft=0.8):
    """둥근 달빛 한 줄기."""
    import bpy
    from mathutils import Vector
    ld = bpy.data.lights.new("kw_beam", "SPOT")
    ld.energy, ld.color, ld.spot_size, ld.spot_blend, ld.shadow_soft_size = power, S.hexcol(col)[:3], math.radians(deg), 0.8, soft
    ob = S._link(bpy.data.objects.new("kw_beam", ld))
    ob.location = at
    ob.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    return ob


def moon(x, y, z, r):
    G = SB("kw_moon")
    ball(G, (x, y, z), r, r * 0.15, r, sky_glow("kw_moon", "#fff4cf", 1.25), 64, 32)
    G.build(shadows=False)


def F(name, c, day, inside):
    """멀리 있는 것의 재질. inside: 가게 안에서 볼 때는 햇빛이 없으므로 낮에 스스로 밝음."""
    if inside and day:
        return cached(name + "_e", lambda nm: S.mat(nm, c, 0.95, emit=0.55, spec=0.02))
    return M(name, c, 0.95, spec=0.05)


def trees(name, spots, z, day=True, inside=False):
    """둥근 덩어리 나무 (멀리)."""
    G = SB(name)
    k = "d" if day else "n"
    ms = [F("kw_tr_%s%d" % (k, i), c, day, inside) for i, c in enumerate(("#6fae5e", "#80bb68", "#5f9f58") if day else ("#3d6478", "#466f82", "#37596e"))]
    tm = M("kw_trk_" + k, "#8a6444" if day else "#454e70", 0.9, spec=0.05)
    for i, (x, y, s) in enumerate(spots):
        cyl(G, (x, y, z - 0.3), (0, 0, 1), 0.42 * s, 2.8 * s, tm, sides=20)
        m = ms[i % 3]
        ball(G, (x, y, z + 4.0 * s), 2.1 * s, 2.0 * s, 1.9 * s, m, 32, 18)
        ball(G, (x + 1.3 * s, y + 0.3 * s, z + 3.2 * s), 1.4 * s, 1.3 * s, 1.2 * s, m, 28, 15)
        ball(G, (x - 1.3 * s, y + 0.2 * s, z + 3.4 * s), 1.3 * s, 1.3 * s, 1.15 * s, m, 28, 15)
        ball(G, (x + 0.2 * s, y, z + 5.6 * s), 1.2 * s, 1.2 * s, 1.05 * s, m, 28, 15)
    G.build(shadows=False)


def houses(name, spots, z, day=True, s=1.0, lit=None, inside=False):
    """낮은 집: 크림 벽, 둥근 모임지붕, 큰 창 하나둘. spots [(x, y, yaw[, z])] yaw 0 이면 앞이 +y."""
    lit = (not day) if lit is None else lit
    k = "d" if day else "n"
    B = Batch(name)
    wl = [F("kw_hw_%s%d" % (k, i), c, day, inside) for i, c in enumerate(("#f2e2c6", "#ead2b8", "#f0d8c8") if day else ("#7482b4", "#6c79ac", "#7f88b6"))]
    rf = [F("kw_hr_%s%d" % (k, i), c, day, inside) for i, c in enumerate(("#a86a62", "#6f8a9a", "#8a6a8a") if day else ("#48497e", "#3f4a80", "#51487e"))]
    win = glow("#ffce78", 1.7) if lit else M("kw_hwin_" + k, "#7d9cb4", 0.5)
    for i, sp in enumerate(spots):
        x, y, yaw = sp[:3]
        gz = sp[3] if len(sp) > 3 else z
        w, d, h = (8.0 + 1.6 * (i % 3)) * s, 6.6 * s, (4.6 + 1.1 * ((i * 2) % 3)) * s
        c, v = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        L = lambda a, b, q: (x + a * c - b * v, y + a * v + b * c, gz + q)                                   # noqa: E731
        B.box(L(0, 0, h / 2 - 1), (w, d, h + 2), wl[i % 3], yaw)
        vs, fs = B.parts.setdefault(rf[i % 3], ([], []))
        o, a, b, t = len(vs), w / 2 + 0.7 * s, d / 2 + 0.7 * s, w * 0.24
        vs += [L(-a, -b, h - 0.3), L(a, -b, h - 0.3), L(a, b, h - 0.3), L(-a, b, h - 0.3), L(-t, 0, h + 2.6 * s), L(t, 0, h + 2.6 * s)]
        fs += [(o, o + 1, o + 5, o + 4), (o + 2, o + 3, o + 4, o + 5), (o, o + 4, o + 3), (o + 1, o + 2, o + 5), (o + 3, o + 2, o + 1, o)]
        for e in ((-0.24, 0.24) if i % 3 else (0.16,)):
            B.box(L(e * w, d / 2 + 0.04, h * 0.5), (1.9 * s, 0.4, 1.9 * s), win, yaw)
    B.build(shadows=False)


def hills(name, spots, day=True, cols=None, inside=False):
    """멀리 겹친 둥근 산. spots [(x, y, 반지름, 높이)]."""
    G = SB(name)
    cols = cols or (("#7fae84", "#8fb8a4", "#a4c4c4") if day else ("#34548c", "#3a5c98", "#4468a6"))
    ms = [F("kw_hill_" + c[1:], c, day, inside) for c in cols]
    for i, (x, y, r, h) in enumerate(spots):
        ball(G, (x, y, -3.0), r, r * 0.45, h, ms[i % 3], 64, 28)
    G.build(shadows=False)
