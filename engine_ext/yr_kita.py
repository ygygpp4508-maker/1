# -*- coding: utf-8 -*-
"""41편 "범인이 탐정을 고용했다" 세트A(작은 원형 전시실 yr_museum) 공용 부품 + 룩 (engine_ext, 2026-12).

전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음, 글씨·상표 없음, 지어낸 박물관과 그림).
render/ 에 복사해서 setlib/yr_museum 이 import 한다. import 되면 LOOKS 에 룩을 등록한다. (36편 fk_kita·fk_kitc, 38편 kk_kita 필요)

룩: yr_museum_night yr_museum_dark yr_museum_pre yr_museum_dawn yr_museum_warm
반짝임 방지: 붙는 부품은 0.04 이상 띄우거나 파묻음. 가는 선·촘촘한 격자·작은 점·반투명 재질 없음 (창에 유리면 없음).
"""
import math

import fk_kita as W
import fk_kitc as F
import kk_kita as A
import sets as S

PK, K = W.PK, W.K
M, glow, SB, ball, cyl, loft = W.M, W.glow, W.SB, W.ball, W.cyl, W.loft
lathe, curve, tube, torus, capsule, plate, done = W.lathe, W.curve, W.tube, W.torus, W.capsule, W.plate, W.done
shape, spot = A.shape, A.spot

HW, YB, YF, RC = 10.0, -8.0, 28.0, 6.0             # 방 반폭, 뒤벽 y, 앞벽 y, 모서리 둥글기
CY = (YB + YF) / 2
TOP, DOME = 12.6, 5.6                              # 벽 높이, 돔 높이
SILL, WW, WH = 1.4, 6.0, 9.0                       # 창턱 z, 창 폭, 창 높이
SPR = SILL + WH - WW / 2                           # 아치가 시작하는 높이
FLAT = HW - RC                                     # 뒤벽 가운데 평평한 반폭 4
_DOF = ((18.0, 0.0), (10.0, 2.5), (5.5, 5.0))
_OFF = dict(energy=0.0, elev=60.0, az=-30.0, color="#ffffff", angle=1.0, shadow=False)

PLUM, PLUM2, PLUM3, CREAM, CREAM2, GOLD, GOLD2, OAK = "#6e3f66", "#553052", "#8a5580", "#efdfc0", "#d9c39c", "#d9a748", "#ad7d34", "#8a5a3c"


def _look(name, **kw):
    d = dict(exposure=0.16, sat=1.08, contrast=0.05, lift=(0.004, 0.002, 0.005), bloom=0.36, bloom_threshold=0.9, bloom_size=0.58,
             haze=None, dof=_DOF, sun=dict(_OFF), no_stars=True)
    d.update(kw)
    S.LOOKS[name] = d


_look("yr_museum_night", yr="night", ambient=dict(color="#8c86a8", strength=0.56),
      sky=[(0.0, "#3a4a8c"), (0.12, "#2a3674"), (0.4, "#1a2456"), (1.0, "#141a44")], clouds=[(0.6, "#33437e"), (0.85, "#485a96")])
_look("yr_museum_dark", yr="dark", exposure=0.1, sat=1.05, lift=(0.0, 0.002, 0.01), ambient=dict(color="#5c64a0", strength=0.5),
      sky=[(0.0, "#2c3a78"), (0.12, "#202c62"), (0.4, "#141c48"), (1.0, "#101638")], clouds=[(0.6, "#283668"), (0.85, "#384880")])
_look("yr_museum_pre", yr="pre", exposure=0.13, sat=1.04, lift=(0.002, 0.003, 0.012), bloom=0.3, ambient=dict(color="#8890c4", strength=0.62),
      sky=[(0.0, "#c08cb8"), (0.1, "#8c78c0"), (0.3, "#5c62b0"), (1.0, "#363e88")], clouds=[(0.6, "#9c84c0"), (0.85, "#d0a4c4")])
_look("yr_museum_dawn", yr="dawn", exposure=0.12, lift=(0.008, 0.003, 0.002), bloom=0.42, ambient=dict(color="#c4a4b0", strength=0.62),
      sky=[(0.0, "#ffd49c"), (0.1, "#ffb488"), (0.3, "#f09a98"), (1.0, "#a48cc4")], clouds=[(0.55, "#ffbc94"), (0.8, "#ffe4c0")])
_look("yr_museum_warm", yr="warm", exposure=0.16, sat=1.1, lift=(0.008, 0.004, 0.0), bloom=0.42, ambient=dict(color="#b89c94", strength=0.62),
      sky=[(0.0, "#5a5a9c"), (0.12, "#434a8a"), (0.4, "#2c3470"), (1.0, "#1e2658")], clouds=[(0.6, "#4c5490"), (0.85, "#666ca4")])


def P(color, rough=0.85, spec=0.12):
    return M("yr_" + color[1:] + ("" if rough == 0.85 else "_%d" % round(rough * 100)), color, rough, spec=spec)


def au():
    return P(GOLD, 0.45, 0.45)


def cr():
    return P(CREAM, 0.7, 0.18)


def slab(B, c, w, h, t, m, r=0.12, e=0.05, face="y+"):
    plate(B, c, w, h, t, m, r, e, face)


# ------------------------------------------------------------------ 방 둘레 길 (뒤 가운데에서 시작, +x 쪽으로 한 바퀴)
_ARC = math.pi / 2 * RC
_SIDE = (YF - YB) - 2 * RC
LEN = 4 * FLAT + 4 * _ARC + 2 * _SIDE


def at(s, k=0.0):
    """둘레 길이 s, 벽에서 안쪽으로 k. -> (x, y, 안쪽 방향 nx, ny)"""
    s %= LEN
    seg = ((FLAT, "l", (0.0, YB), (1, 0)), (_ARC, "c", (FLAT, YB + RC), -90.0), (_SIDE, "l", (HW, YB + RC), (0, 1)), (_ARC, "c", (FLAT, YF - RC), 0.0),
           (2 * FLAT, "l", (FLAT, YF), (-1, 0)), (_ARC, "c", (-FLAT, YF - RC), 90.0), (_SIDE, "l", (-HW, YF - RC), (0, -1)), (_ARC, "c", (-FLAT, YB + RC), 180.0),
           (FLAT + 1e-6, "l", (-FLAT, YB), (1, 0)))
    for L, t, p, d in seg:
        if s <= L:
            if t == "l":
                nx, ny = -d[1], d[0]
                return p[0] + d[0] * s + nx * k, p[1] + d[1] * s + ny * k, nx, ny
            a = math.radians(d + 90.0 * s / L)
            return p[0] + (RC - k) * math.cos(a), p[1] + (RC - k) * math.sin(a), -math.cos(a), -math.sin(a)
        s -= L
    return at(0.0, k)


def yaw_of(nx, ny):
    """앞(+y) 을 벽 안쪽 방향으로 돌리는 각도."""
    return math.degrees(math.atan2(-nx, ny))


S_CORNER = FLAT + _ARC / 2                          # 뒤 모서리 가운데
S_SIDE = lambda y: FLAT + _ARC + (y - YB - RC)      # 옆벽(+x) 의 y 자리      # noqa: E731


def sweep(B, sec, s0, s1, m, step=0.35):
    """단면 [(안쪽 k, z)...] 을 벽을 따라 민다."""
    n = max(2, int((s1 - s0) / step))
    rg = []
    for i in range(n + 1):
        s = s0 + (s1 - s0) * i / n
        rg.append([at(s, k)[:2] + (z,) for k, z in sec])
    loft(B, rg, m)


def _grid(B, rows, m):
    vs, fs = B.parts.setdefault(m, ([], []))
    o, n = len(vs), len(rows[0])
    for r in rows:
        vs.extend(r)
    for i in range(len(rows) - 1):
        for j in range(n - 1):
            a = o + i * n + j
            fs.append((a, a + 1, a + 1 + n, a + n))


# ------------------------------------------------------------------ 재질
def wall_mat():
    def mk(nm):
        n = K.Nodes(nm, 0.9, 0.08)
        col = n.blotch(PLUM, "#653a5f", 0.14)
        col = n.mix(PK.D.ramp01(n, n.z, 6.0, 15.0), col, "#533052")
        return n.done(col)
    return K.cached("yr_wall", mk)


def dome_mat():
    def mk(nm):
        n = K.Nodes(nm, 0.92, 0.06)
        return n.done(n.mix(PK.D.ramp01(n, n.z, TOP, TOP + DOME), "#5a4478", "#3a3466"))
    return K.cached("yr_dome", mk)


def floor_mat():
    """큰 널판 나무 바닥 (폭 2.0, 앞뒤로 길게) + 가운데 받침대 자리의 둥근 상감 (재질 안의 색만)."""
    def mk(nm):
        n = K.Nodes(nm, 0.55, 0.22)
        mm = n.math
        ramp = lambda v, a, b: PK.D.ramp01(n, v, a, b)                                      # noqa: E731
        w = 2.0
        u = mm("DIVIDE", mm("ADD", n.x, 41.0), w)
        i = mm("FLOOR", u)
        col = n.mix(mm("FLOORED_MODULO", i, 2.0), "#b08558", "#a47a4f")
        col = n.mix(mm("MULTIPLY", mm("LESS_THAN", mm("FLOORED_MODULO", i, 3.0), 0.5), 0.6), col, "#ba9064")
        f = mm("ABSOLUTE", mm("SUBTRACT", mm("FLOORED_MODULO", u, 1.0), 0.5))
        col = n.mix(ramp(f, 0.468, 0.48), col, "#74543a")
        v = mm("ADD", mm("DIVIDE", mm("ADD", n.y, 40.0), 11.0), mm("MULTIPLY", mm("FLOORED_MODULO", i, 3.0), 0.37))          # 널판 이음
        g = mm("ABSOLUTE", mm("SUBTRACT", mm("FLOORED_MODULO", v, 1.0), 0.5))
        col = n.mix(ramp(g, 0.4935, 0.4958), col, "#74543a")
        dy = mm("ADD", n.y, 3.0)
        r = mm("SQRT", mm("ADD", mm("MULTIPLY", n.x, n.x), mm("MULTIPLY", dy, dy)))
        for e, c in ((3.5, "#e0c692"), (3.2, "#70415f"), (2.35, "#e0c692"), (2.1, "#84506f")):
            col = n.mix(ramp(r, e - 0.03, e + 0.03), c, col)
        return n.done(col)
    return K.cached("yr_floor", mk)


# ------------------------------------------------------------------ 껍데기: 벽, 창, 돔
def arch(half, z0, spr, seg=24, up=1):
    """아치 창 바깥선 (x, z): 오른쪽 아래 -> 위 -> 왼쪽 아래. up = 곧은 부분을 나누는 수."""
    st = [z0 + (spr - z0) * i / up for i in range(up)]
    return [(half, z) for z in st] + [(half * math.cos(math.pi * i / seg), spr + half * math.sin(math.pi * i / seg)) for i in range(seg + 1)] + [(-half, z) for z in st[::-1]]


def shell():
    B = SB("yr_wall")
    m = wall_mat()
    ss = [FLAT + (LEN - 2 * FLAT) * i / 150 for i in range(151)]
    _grid(B, [[at(s)[:2] + (z,) for s in ss] for z in (-0.4, 1.0, 3.0, 6.0, 9.0, TOP + 0.1)], m)
    h = WW / 2                                                                              # 뒤벽 가운데: 창구멍
    q = lambda *p: _grid(B, [[(x, YB, z) for x, z in r] for r in p], m)                      # noqa: E731
    for s in (-1, 1):
        q([(s * h, -0.4), (s * h, SILL), (s * h, SPR), (s * h, TOP + 0.1)], [(s * FLAT, -0.4), (s * FLAT, SILL), (s * FLAT, SPR), (s * FLAT, TOP + 0.1)])
    q([(-h, -0.4), (h, -0.4)], [(-h, SILL), (h, SILL)])
    a = arch(h, SILL, SPR)[1:-1]
    q(a, [(x, TOP + 0.1) for x, _ in a])
    K.smooth(B.build(), 40)
    B = SB("yr_seal")                                                                      # 평평한 벽과 둥근 벽의 이음 뒤를 막아 빛이 새지 않게
    for s in (-1, 1):
        slab(B, (s * FLAT, YB - 0.6, TOP / 2), 1.3, TOP + 1.0, 0.35, P(PLUM2), 0.05, 0.02)
    done(B)
    B = SB("yr_reveal")
    o = arch(h, SILL, SPR)
    o.append(o[0])
    _grid(B, [[(x, y, z) for x, z in o] for y in (YB + 0.05, YB - 0.95)], cr())
    K.smooth(B.build(), 40)
    # 돔: 둘레를 가운데로 오므리며 올림
    B = SB("yr_dome")
    rows = []
    for j in range(15):
        t = math.radians(88.0 * j / 14)
        rows.append([(at(LEN * i / 160)[0] * math.cos(t), CY + (at(LEN * i / 160)[1] - CY) * math.cos(t), TOP + DOME * math.sin(t)) for i in range(161)])
    _grid(B, rows, dome_mat())
    K.smooth(B.build(), 60)
    B = SB("yr_cap")
    cyl(B, (0, CY, TOP + DOME - 0.06), (0, 0, 1), 1.6, 0.4, au(), sides=40)
    done(B)


def dome_z(y):
    c = min(1.0, abs(y - CY) / (YF - CY))
    return TOP + DOME * math.sqrt(1 - c * c)


def rib(B, s, m):
    x, y, nx, ny = at(s, 0.05)
    pts = []
    for j in range(13):
        t = math.radians(84.0 * j / 12)
        pts.append((x * math.cos(t), CY + (y - CY) * math.cos(t), TOP + DOME * math.sin(t) - 0.02))
    tube(B, pts, 0.24, m, 16, 3)


def trims():
    """허리 몰딩, 걸레받이, 위 처마 돌림띠."""
    B = SB("yr_trim")
    a, b = FLAT - 0.12, LEN - FLAT + 0.12
    sweep(B, [(-0.1, -0.05), (0.24, -0.05), (0.24, 0.62), (0.14, 0.78), (-0.1, 0.78)], 0.0, LEN, P(PLUM2, 0.7, 0.15))
    for s0, s1 in ((WW / 2 + 0.3, DOOR0), (DOOR1, LEN - WW / 2 - 0.3)):
        sweep(B, [(-0.1, 2.3), (0.16, 2.3), (0.26, 2.42), (0.26, 2.58), (0.14, 2.7), (-0.1, 2.7)], s0, s1, cr())
    sweep(B, [(-0.1, TOP - 0.95), (0.2, TOP - 0.95), (0.32, TOP - 0.7), (0.62, TOP - 0.3), (0.72, TOP - 0.12), (0.72, TOP + 0.14), (-0.1, TOP + 0.14)], 0.0, LEN, cr())
    sweep(B, [(-0.1, TOP - 1.42), (0.16, TOP - 1.42), (0.22, TOP - 1.34), (0.16, TOP - 1.22), (-0.1, TOP - 1.22)], 0.0, LEN, au())
    done(B, 35)


DOOR0, DOOR1 = LEN / 2 - 3.1, LEN / 2 + 3.1         # 앞벽 가운데 문 자리


def window():
    """아치 창틀과 굵은 살 (유리면 없음)."""
    B = SB("yr_win")
    m = cr()
    h = WW / 2
    o = arch(h + 0.28, SILL, SPR, 24, 9)
    tube(B, [(x, YB + 0.1, z) for x, z in o], 0.36, m, 18, 2)
    tube(B, [(x, YB + 0.42, z) for x, z in arch(h + 0.3, SILL + 0.1, SPR, 24, 9)], 0.13, au(), 14, 2)
    slab(B, (0, YB - 0.3, SILL - 0.18), WW + 1.7, 0.42, 1.0, m, 0.1, 0.07)
    y, r, r2 = YB - 0.55, 0.13, 1.25
    for x in (-r2, r2):
        capsule(B, (x, y, SILL), (x, y, SPR), r, m, 14)
    for z in (SILL + 0.1, SILL + 3.0, SPR):
        capsule(B, (-h, y, z), (h, y, z), r, m, 14)
    tube(B, [(r2 * math.cos(math.pi * i / 16), y, SPR + r2 * math.sin(math.pi * i / 16)) for i in range(17)], r, m, 14, 2)
    for t in (36, 72, 108, 144):
        a = math.radians(t)
        capsule(B, (r2 * math.cos(a), y, SPR + r2 * math.sin(a)), ((h + 0.14) * math.cos(a), y, SPR + (h + 0.14) * math.sin(a)), r, m, 14)
    done(B, 50)


def column(B, s):
    """벽에 반쯤 박힌 크림색 기둥."""
    x, y, _, _ = at(s, 0.22)
    m = cr()
    lathe(B, x, y, curve([(0.86, -0.05), (0.86, 0.7), (0.74, 0.86), (0.76, 1.02), (0.6, 1.2)], 3), m, 32)
    lathe(B, x, y, curve([(0.6, 1.1), (0.58, 4.0), (0.54, 7.5), (0.5, TOP - 2.2)], 5), m, 32)
    lathe(B, x, y, curve([(0.5, TOP - 2.35), (0.66, TOP - 2.2), (0.54, TOP - 2.05), (0.62, TOP - 1.7), (0.86, TOP - 1.3), (0.9, TOP - 0.9)], 4), m, 32)
    torus(B, (x, y, TOP - 2.12), 0.58, 0.12, au(), "z", 32, 12)


# ------------------------------------------------------------------ 살림 (각자 원점 앞 +y 로 만들고 벽에 붙임)
def put(B, s, k=0.0):
    x, y, nx, ny = at(s, k)
    return done(B, 45, (x, y, 0.0), yaw_of(nx, ny))


def painting(s, z, w, h, kind):
    """큼직한 금테 그림. z 는 아래쪽 높이. 그림은 두께 있는 판을 겹침."""
    B = SB("yr_pic")
    c = z + h / 2
    slab(B, (0, -0.25, c), w + 0.95, h + 0.95, 0.5, P(GOLD2, 0.5, 0.4), 0.3, 0.14)
    slab(B, (0, 0.2, c), w + 0.5, h + 0.5, 0.22, au(), 0.22, 0.09)
    slab(B, (0, 0.34, c), w, h, 0.16, P({"moon": "#43508e", "sun": "#f2b98a", "hill": "#a9d3dc", "vase": "#d9c7a4", "house": "#8f7fb4"}[kind], 0.95, 0.03), 0.1, 0.03)
    y = 0.44

    def hill(pts, col, lift):
        shape(B, (0, y, z), [(-u * (w / 2 - 0.12), v * h) for u, v in [(-1, 0.05), (1, 0.05)] + pts[::-1]], 0.08 + lift, P(col, 0.95, 0.03), "y+", 0.02)
    disc = lambda u, v, r, col, l=0.08: cyl(B, (-u * w / 2, y - 0.04, z + v * h), (0, 1, 0), r, 0.04 + l, P(col, 0.95, 0.03), sides=36)     # noqa: E731
    if kind == "moon":
        disc(0.4, 0.74, 0.15 * w, "#f6e2a4")
        hill([(-1, 0.42), (-0.5, 0.62), (-0.1, 0.4), (0.3, 0.5), (1, 0.32)], "#8a9cd0", 0.06)
        hill([(-1, 0.26), (-0.3, 0.2), (0.4, 0.34), (1, 0.24)], "#dbe4f4", 0.13)
    elif kind == "sun":
        disc(-0.1, 0.5, 0.24 * w, "#fbe6a2")
        hill([(-1, 0.4), (-0.4, 0.3), (0.2, 0.42), (1, 0.34)], "#c8697a", 0.09)
        hill([(-1, 0.2), (0.0, 0.26), (1, 0.18)], "#7d4a78", 0.16)
    elif kind == "hill":
        disc(0.45, 0.76, 0.11 * w, "#fff3cc")
        hill([(-1, 0.34), (-0.5, 0.52), (0.1, 0.36), (0.6, 0.46), (1, 0.38)], "#6fa98f", 0.07)
        hill([(-1, 0.22), (0.2, 0.3), (1, 0.2)], "#e7c765", 0.14)
    elif kind == "vase":
        hill([(-1, 0.22), (1, 0.22)], "#a8684c", 0.05)
        shape(B, (0, y, z), [(-0.17 * w, 0.14 * h), (0.17 * w, 0.14 * h), (0.22 * w, 0.3 * h), (0.1 * w, 0.42 * h), (0.12 * w, 0.48 * h), (-0.12 * w, 0.48 * h), (-0.1 * w, 0.42 * h), (-0.22 * w, 0.3 * h)], 0.2, P("#5b7fb0", 0.9, 0.05), "y+", 0.03)
        for u, v, col in ((-0.38, 0.62, "#e88a72"), (0.36, 0.64, "#f0c25c"), (0.0, 0.76, "#f4ead0")):
            disc(u, v, 0.135 * w, col, 0.26)
            disc(u, v, 0.055 * w, "#8a5a3c", 0.33)
    else:
        disc(0.5, 0.78, 0.1 * w, "#f8e8b0")
        shape(B, (0, y, z), [(-0.24 * w, 0.2 * h), (0.24 * w, 0.2 * h), (0.24 * w, 0.46 * h), (-0.24 * w, 0.46 * h)], 0.14, P("#f0d9ae", 0.95, 0.03), "y+", 0.02)
        shape(B, (0, y, z), [(-0.34 * w, 0.44 * h), (0.34 * w, 0.44 * h), (0.0, 0.7 * h)], 0.22, P("#c65f5a", 0.95, 0.03), "y+", 0.02)
        hill([(-1, 0.24), (0, 0.3), (1, 0.22)], "#e4ebf6", 0.3)
    put(B, s)


def case(s, kind, w=2.7):
    """큼직한 진열장: 아래 장 + 기둥 넷 + 지붕 (유리면 없음). 안에 전시품 하나."""
    B = SB("yr_case")
    d, y0 = 1.5, 0.3
    ym = y0 + d / 2
    slab(B, (0, y0, 0.85), w, 1.75, d, P(OAK, 0.6, 0.2), 0.1, 0.07)
    slab(B, (0, y0 + d - 0.05, 0.9), w - 0.7, 1.0, 0.14, P("#a06c48", 0.6, 0.2), 0.12, 0.05)
    plate(B, (0, ym, 1.7), w + 0.24, d + 0.24, 0.24, cr(), 0.14, 0.07, "z+")
    plate(B, (0, ym, 1.9), w - 0.5, d - 0.5, 0.12, P(PLUM3, 0.95, 0.05), 0.12, 0.04, "z+")
    for a in (-1, 1):
        for b in (-1, 1):
            cyl(B, (a * (w / 2 - 0.12), ym + b * (d / 2 - 0.12), 1.85), (0, 0, 1), 0.1, 2.3, au(), sides=16)
    plate(B, (0, ym, 4.1), w + 0.24, d + 0.24, 0.26, cr(), 0.14, 0.07, "z+")
    ball(B, (0, ym, 4.5), 0.24, 0.24, 0.24, au(), 22, 14)
    z = 2.0
    if kind == "vase":
        lathe(B, 0, ym, curve([(0.28, z), (0.55, z + 0.5), (0.5, z + 0.95), (0.2, z + 1.25), (0.3, z + 1.5)], 5), P("#4f86a8", 0.5, 0.35), 34)
        torus(B, (0, ym, z + 0.72), 0.555, 0.07, P("#f0e2c0", 0.6, 0.2), "z", 34, 10)
    elif kind == "crown":
        lathe(B, 0, ym, curve([(0.62, z), (0.66, z + 0.3), (0.5, z + 0.42), (0.03, z + 0.44)], 4), P("#a64a5e", 0.95, 0.05), 34)
        torus(B, (0, ym, z + 0.66), 0.5, 0.13, au(), "z", 36, 14)
        for i in range(6):
            a = math.pi / 3 * i + 0.52
            capsule(B, (0.5 * math.cos(a), ym + 0.5 * math.sin(a), z + 0.66), (0.54 * math.cos(a), ym + 0.54 * math.sin(a), z + 1.12), 0.09, au(), 12)
            ball(B, (0.55 * math.cos(a), ym + 0.55 * math.sin(a), z + 1.2), 0.13, 0.13, 0.13, P("#e8dcc0", 0.5, 0.3), 16, 10)
    elif kind == "bell":
        lathe(B, 0, ym, curve([(0.7, z + 0.1), (0.62, z + 0.3), (0.45, z + 0.6), (0.4, z + 1.1), (0.2, z + 1.35), (0.02, z + 1.4)], 5), au(), 36)
        torus(B, (0, ym, z + 0.14), 0.68, 0.09, P(GOLD2, 0.5, 0.4), "z", 36, 12)
        ball(B, (0, ym, z + 1.5), 0.16, 0.16, 0.16, P(GOLD2, 0.5, 0.4), 18, 12)
    else:                                                                                  # 옛 시계
        slab(B, (0, ym - 0.25, z + 0.16), 1.2, 0.32, 0.5, P("#7a4630", 0.6, 0.2), 0.08, 0.05)
        cyl(B, (0, ym - 0.22, z + 0.88), (0, 1, 0), 0.66, 0.44, P("#7a4630", 0.6, 0.2), sides=40)
        cyl(B, (0, ym + 0.18, z + 0.88), (0, 1, 0), 0.52, 0.1, P("#f4ead0", 0.8, 0.1), sides=40)
        for a, L in ((60, 0.36), (170, 0.24)):
            t = math.radians(a)
            capsule(B, (0, ym + 0.33, z + 0.88), (L * math.cos(t), ym + 0.33, z + 0.88 + L * math.sin(t)), 0.05, P("#4a2c34", 0.8), 10)
    put(B, s)


def lantern(B, G, x, y, z, s, on):
    """꿀빛 둥근 등 (통통한 유리알 + 금색 갓). 가운데 (x, y, z)."""
    g = {2: ("#ffc45c", 1.55), 1: ("#e09a44", 0.8)}
    lathe(G, x, y, curve([(0.05, z - 0.58 * s), (0.38 * s, z - 0.46 * s), (0.56 * s, z), (0.42 * s, z + 0.4 * s), (0.2 * s, z + 0.52 * s)], 5), glow(*g[on]) if on else P("#e8dcc4", 0.5, 0.3), 34)
    lathe(B, x, y, curve([(0.5 * s, z + 0.36 * s), (0.52 * s, z + 0.46 * s), (0.28 * s, z + 0.74 * s), (0.1 * s, z + 0.92 * s), (0.02, z + 0.94 * s)], 3), au(), 30)
    ball(B, (x, y, z - 0.62 * s), 0.15 * s, 0.15 * s, 0.13 * s, au(), 18, 11)


def sconce(B, G, s, z, on):
    """기둥에 달린 등."""
    x0, y0, nx, ny = at(s, 0.7)
    x1, y1, _, _ = at(s, 1.55)
    ball(B, (x0, y0, z + 0.9), 0.26, 0.26, 0.3, au(), 20, 12)
    tube(B, [(x0, y0, z + 0.9), ((x0 + x1) / 2, (y0 + y1) / 2, z + 1.25), (x1, y1, z + 1.12), (x1, y1, z + 0.8)], 0.1, au(), 14, 6)
    lantern(B, G, x1, y1, z, 0.85, on)
    return x1, y1


def chandelier(B, G, y, z, on):
    """굵은 고리에 등 여섯."""
    capsule(B, (0, y, z + 2.1), (0, y, dome_z(y) + 0.2), 0.12, au(), 14)
    ball(B, (0, y, z + 2.1), 0.34, 0.34, 0.34, au(), 24, 14)
    torus(B, (0, y, z + 0.95), 2.0, 0.17, au(), "z", 64, 14)
    for i in range(6):
        a = math.pi / 3 * i + math.pi / 6
        p = (2.0 * math.cos(a), y + 2.0 * math.sin(a))
        if i % 2 == 0:
            capsule(B, (0, y, z + 2.1), (p[0], p[1], z + 0.98), 0.1, au(), 12)
        lantern(B, G, p[0], p[1], z, 0.8, on)


def door():
    """앞벽 가운데의 두 짝 아치 문 (반대로 볼 때). 안쪽은 -y."""
    B = SB("yr_door")
    y = YF
    wd = P("#8c5638", 0.6, 0.2)
    o = arch(2.7, -0.1, 5.2)
    shape(B, (0, y + 0.1, 0), [(-u, v) for u, v in o], 0.3, P("#5e3826", 0.7, 0.15), "y-", 0.04)
    for s in (-1, 1):
        half = [(s * 0.07, 0.05), (s * 0.07, 7.72)] + [(s * 2.52 * math.sin(math.pi / 2 * i / 14), 5.2 + 2.52 * math.cos(math.pi / 2 * i / 14)) for i in range(1, 15)] + [(s * 2.52, 0.05)]
        shape(B, (0, y - 0.1, 0), half, 0.26, wd, "y-", 0.06)
        for z0, h in ((0.6, 1.9), (3.0, 2.0)):
            slab(B, (s * 1.3, y - 0.3, z0 + h / 2), 1.6, h, 0.16, P("#a06a48", 0.6, 0.2), 0.14, 0.06, "y-")
        ball(B, (s * 0.42, y - 0.5, 2.75), 0.2, 0.2, 0.2, au(), 20, 12)
    tube(B, [(x, y - 0.12, z) for x, z in arch(2.95, -0.1, 5.2, 24, 8)], 0.34, cr(), 18, 2)
    done(B, 45)


# ------------------------------------------------------------------ 창밖
OUT = {"night": ("#4a5c9c", "#b4c6ee", "#8ea4d8", "#33507a", 1.3), "dark": ("#384878", "#8298c8", "#6c82b6", "#263c62", 0.9), "pre": ("#6a66a4", "#ccc0ea", "#a79fd4", "#4a5488", 0.9),
       "dawn": ("#a06c8c", "#ffd8c4", "#ecc0c4", "#6f7a88", 0.0), "warm": ("#54609c", "#b4c0e6", "#98a6d8", "#3c5480", 1.4)}


def mt_mat(k, i, rock, snow, x, h):
    """둥근 동화풍 눈 산: 위쪽 절반은 눈, 경계는 크게 물결침 (재질 안의 색만)."""
    def mk(nm):
        n = K.Nodes(nm, 0.95, 0.03)
        mm = n.math
        w = mm("ADD", mm("MULTIPLY", mm("SINE", mm("MULTIPLY", n.x, 0.62)), 2.0), mm("MULTIPLY", mm("SINE", mm("ADD", mm("MULTIPLY", n.x, 0.27), float(i))), 2.6))
        return n.done(n.mix(PK.D.ramp01(n, mm("ADD", n.z, w), h * 0.56, h * 0.56 + 0.7), rock, snow))
    return K.cached("yr_mt_%s%d" % (k, i), mk)


def outside(k, rng):
    """눈 산, 눈 언덕, 눈 덮인 집 셋, 전나무."""
    rock, snow, ground, leaf, win = OUT[k]
    MB = SB("yr_mt")
    for i, (x, y, r, h) in enumerate(((15, -130, 30, 35), (-13, -138, 34, 31), (3, -152, 26, 25), (42, -140, 34, 28), (-44, -136, 36, 33), (72, -132, 36, 26), (-76, -130, 38, 27))):
        lathe(MB, x, y, curve([(r * 1.15, -8.0), (r * 0.8, h * 0.16), (r * 0.44, h * 0.5), (r * 0.17, h * 0.84), (r * 0.06, h * 0.97), (0.05, h)], 6), mt_mat(k, i, rock, snow, x, h), 56)
    obs = done(MB, 60)
    B, G = SB("yr_out"), SB("yr_outs")
    gm, sm = P(ground, 0.95, 0.03), P(snow, 0.95, 0.03)
    rows = []
    for j in range(16):
        y = -9.4 - 6.0 * j
        rows.append([(x, y, -1.4 - 0.05 * (-9.4 - y) + 0.8 * math.sin(x * 0.12 + j * 0.5) * min(1.0, j / 3)) for x in range(-64, 65, 4)])
    _grid(B, rows, gm)
    for x, y, s, wall, yaw in ((4.6, -36, 1.0, "#a5718c", 14), (-5.4, -40, 1.15, "#7d74a4", -12), (0.2, -56, 1.1, "#98768c", 4)):
        H = SB("yr_house")
        plate(H, (0, 0, -2.6), 5.0 * s, 4.4 * s, 5.4 * s, P(wall), 0.3, 0.12, "z+")
        z = -2.6 + 5.3 * s
        shape(H, (0, -2.7 * s, z), [(-3.1 * s, -0.2), (3.1 * s, -0.2), (0, 2.9 * s)], 5.4 * s, sm, "y+", 0.3)
        if win:
            for u in (-1.2, 1.2):
                slab(H, (u * s, 2.2 * s - 0.06, z - 2.2 * s), 1.2 * s, 1.5 * s, 0.2, glow("#ffc860", win), 0.3 * s, 0.06)
        obs += done(H, 40, (x, y, -1.0), yaw)
    lf, wd = F.leaf_mat("yr_leaf_" + k, K_dark(leaf), leaf), P("#4a3a44")
    for x, y, s in ((9.0, -24, 0.9), (-9.6, -26, 1.0), (12.0, -40, 1.2), (-13.0, -44, 1.2), (6.4, -62, 1.3), (-7.4, -66, 1.3)):
        F.fir(B, G, x, y, -2.4 - 0.03 * (-y - 9), s, wd, lf, sm, rng)
    obs += done(B, 60) + done(G, 60)
    if k == "dawn":                                                                       # 산 사이로 막 떠오르는 해
        T = SB("yr_sunb")
        ball(T, (-1.0, -165, 27.0), 6.4, 0.6, 6.4, glow("#fff0c4", 1.5), 48, 28)
        T.build(shadows=False)
    if k in ("night", "dark", "warm"):
        T = SB("yr_star")
        ball(T, (11.0, -192, 41.0), 4.3, 0.6, 4.3, glow("#ffeebc", 1.15), 40, 24)
        for x, z, r in ((-13.6, 38.0, 0.62), (-5.2, 33.5, 0.5), (0.8, 40.5, 0.6), (-9.8, 28.5, 0.46), (13.6, 37.0, 0.55), (2.6, 32.6, 0.42)):
            ball(T, (x * 1.4, -192, 5 + (z - 5) * 1.4), r * 1.4, 0.3, r * 1.4, glow("#fff2cc", 1.1), 18, 12)
        T.build(shadows=False)
    return obs


def K_dark(c, f=0.62):
    return "#" + "".join("%02x" % int(int(c[i:i + 2], 16) * f) for i in (1, 3, 5))


# ------------------------------------------------------------------ 빛
def lights(k, lamps):
    def top(c, e):
        for i, y in enumerate((3.0, 17.0)):
            a = K.area((0.0, y, 12.0), c, e * (1.0 if i == 0 else 0.85), size=8.0)
            a.data.use_shadow = i == 0
            a.data.specular_factor = 0.0                                            # 바닥에 하얀 얼룩이 비치지 않게
    fill, back = {"night": (("#ffdcb8", 1.45), ("#ecd0d8", 0.95)), "dark": (("#eee2ec", 1.2), ("#b8c0f0", 0.85)), "pre": (("#ece4f4", 1.2), ("#c4c0f0", 1.0)),
                  "dawn": (("#ffeadc", 1.15), ("#ffd4bc", 0.9)), "warm": (("#ffecd0", 1.35), ("#ffd8b0", 1.05))}[k]
    top(*{"night": ("#ffce94", 460.0), "dark": ("#7c8cd4", 220.0), "pre": ("#a0a4e8", 400.0), "dawn": ("#ffd4bc", 380.0), "warm": ("#ffd490", 680.0)}[k])
    K.front_fill(fill[0], fill[1], 12.0).data.specular_factor = 0.0
    S.sun(back[1], 12.0, 180.0, back[0], 20.0, False).data.specular_factor = 0.0
    e = {"night": 260.0, "warm": 300.0, "dark": 60.0}.get(k, 0.0)
    if e:
        for x, y in lamps:
            K.light((x, y + (0.9 if y < 0 else -0.9), 6.9), "#ffb04c", e, 0.9).data.use_shadow = False
    # 창에서 드는 빛: 창틀과 살의 그림자가 바닥에 부드럽게 떨어짐
    c, e, el = {"night": ("#8ca8f4", 0.9, 36.0), "dark": ("#7c98f0", 1.1, 34.0), "pre": ("#a498f0", 0.9, 30.0), "dawn": ("#ff9c5c", 4.6, 27.0), "warm": ("#a0acec", 0.5, 36.0)}[k]
    S.sun(e, el, 176.0, c, 1.6, True).data.specular_factor = 0.03
    if k in ("dark", "pre"):                                                                     # 인물·소품에만 닿는 꿀빛: 방은 어둡게 두고 얼굴은 또렷하게
        import bpy
        fl = K.front_fill("#ffb870", {"dark": 0.8, "pre": 0.6}[k], 12.0)
        fl.data.specular_factor = 0.0
        col = bpy.data.collections.new("yr_dark_set")
        for o in bpy.data.objects:
            if o.type in ("MESH", "FONT", "CURVE"):
                col.objects.link(o)
        fl.light_linking.receiver_collection = col
        for c in col.collection_objects:
            c.light_linking.link_state = "EXCLUDE"
