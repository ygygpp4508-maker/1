# -*- coding: utf-8 -*-
"""43편 "레벨 1만 뽑는 길드" 세트A(새싹 길드 앞마당 lg_yard) 공용 부품 + 룩 (engine_ext, 2026-12).

전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음, 글씨는 한글과 숫자만, 지어낸 동화풍 모험가 나라).
render/ 에 복사해서 setlib/lg_yard 가 import 한다. import 되면 LOOKS 에 룩을 등록한다. (29편 yg_kita, 36편 fk_kita·fk_kitc, 38편 kk_kita 필요)

룩: lg_yard_day lg_yard_dusk lg_yard_fest
떡잎 모양은 leaf2() 하나로 통일 (깃발, 간판, 벽보).
반짝임 방지: 붙는 부품은 0.04 이상 띄우거나 파묻음. 가는 선·촘촘한 격자·작은 점·반투명 재질 없음.
"""
import math

import bpy

import fk_kita as W
import fk_kitc as F
import kk_kita as A
import sets as S
import yg_kita as YG

PK, K = W.PK, W.K
M, glow, SB, ball, cyl, loft = W.M, W.glow, W.SB, W.ball, W.cyl, W.loft
lathe, curve, tube, torus, capsule, plate, done = W.lathe, W.curve, W.tube, W.torus, W.capsule, W.plate, W.done
shape, spot, drive = A.shape, A.spot, F.drive

LIME, LIME2, LIME3, STEM = "#8cc63f", "#a9d95c", "#6fa52f", "#5e9a34"
CREAM, CREAM2, WOOD, WOOD2, WOOD3, INK = "#f3e7c8", "#e2d0a6", "#a9784c", "#8a5f3c", "#c4935f", "#27406e"
_DOF = ((18.0, 0.0), (10.0, 2.5), (5.5, 5.0))


def _look(name, **kw):
    d = dict(exposure=0.02, sat=1.09, contrast=0.05, lift=(0.004, 0.002, 0.0), bloom=0.24, bloom_threshold=0.94, bloom_size=0.5, dof=_DOF, no_stars=True)
    d.update(kw)
    S.LOOKS[name] = d


_look("lg_yard_day", lg="day", haze=dict(color="#d4ecf4", start=70.0, scale=380.0, max=0.55),
      sun=dict(energy=2.4, elev=46.0, az=38.0, color="#fff0d2", angle=2.5), ambient=dict(color="#bccfec", strength=0.7),
      sky=[(-0.2, "#e4f5fa"), (0.0, "#d8f1fa"), (0.1, "#aaddf7"), (0.35, "#66b7f0"), (1.0, "#3e8ee0")], clouds=[(0.6, "#dcedf8"), (0.85, "#f4fafd")])
_look("lg_yard_dusk", lg="dusk", exposure=0.06, sat=1.08, lift=(0.010, 0.004, 0.002), bloom=0.34, bloom_threshold=0.9, bloom_size=0.6,
      haze=dict(color="#fbb48c", start=55.0, scale=330.0, max=0.6), sun=dict(energy=2.2, elev=27.0, az=46.0, color="#ffc89c", angle=2.2),
      ambient=dict(color="#b898b8", strength=0.74), sky=[(-0.2, "#ffd49a"), (0.0, "#ffcc8c"), (0.08, "#ffae7c"), (0.22, "#f28c84"), (0.45, "#b8749c"), (1.0, "#6c5296")],
      clouds=[(0.55, "#f49c88"), (0.8, "#ffd0a8")])
_look("lg_yard_fest", lg="fest", night=True, exposure=0.16, sat=1.1, lift=(0.006, 0.001, 0.010), bloom=0.42, bloom_threshold=0.9, bloom_size=0.58,
      haze=dict(color="#4c4a94", start=60.0, scale=330.0, max=0.58), sun=dict(energy=0.7, elev=48.0, az=-38.0, color="#b4b0ff", angle=4.0),
      ambient=dict(color="#7a74b8", strength=0.62), sky=[(-0.2, "#6c66b4"), (0.0, "#5c5aaa"), (0.2, "#3c408e"), (0.5, "#242a68"), (1.0, "#141844")],
      clouds=[(0.5, "#40448e"), (0.78, "#5654a4")])


def P(color, rough=0.85, spec=0.12):
    return M("lg_" + color[1:] + ("" if rough == 0.85 else "_%d" % round(rough * 100)), color, rough, spec=spec)


def text(body, x, y, z, size, col, yaw=0.0, ext=0.04, roll=0.0):
    """도톰한 한글 글자 (앞 +y)."""
    cu = bpy.data.curves.new("lg_ch", "FONT")
    cu.body, cu.size, cu.extrude, cu.align_x, cu.align_y, cu.font = body, size, ext, "CENTER", "CENTER", bpy.data.fonts.load(A.FONT, check_existing=True)
    cu.materials.append(P(col, 0.85, 0.08))
    ob = S._link(bpy.data.objects.new("lg_ch", cu))
    ob.location, ob.rotation_euler, ob.visible_shadow = (x, y, z), (math.radians(90), math.radians(roll), math.radians(180 + yaw)), False
    return ob


# ------------------------------------------------------------------ 떡잎 (이야기의 단서: 모두 같은 모양)
def leaf_pts(L, w, ang, n=30):
    """끝이 둥근 잎 한 장 (u, v). 밑(0,0)에서 ang 도(위 90) 쪽으로 길이 L, 가장 넓은 폭 w."""
    a = math.radians(ang)
    out = []
    for i in range(n):
        t = 2 * math.pi * i / n
        s = 0.5 - 0.5 * math.cos(t)
        r = w / 2 * math.sin(t) * (0.55 + 0.62 * s)
        out.append((L * s * math.cos(a) - r * math.sin(a), L * s * math.sin(a) + r * math.cos(a)))
    return out


def leaf2(B, c, s, t, face="y+", col=LIME, stem=STEM):
    """떡잎 두 장 (V 모양). c = 줄기와 잎이 만나는 곳, 잎 길이 s, 두께 t. 폭 약 1.9 s, 높이 약 1.45 s."""
    f = W._map(face, c)
    tube(B, [f(0.05 * s, -0.62 * s, t * 0.4), f(0.0, -0.3 * s, t * 0.4), f(0.0, 0.08 * s, t * 0.4)], 0.085 * s, P(stem), 14, 4)
    for g in (1, -1):
        p = leaf_pts(s, 0.6 * s, 90 - g * 45)
        shape(B, f(0, 0, 0.0 if g > 0 else 0.0), p, t, P(col), face, min(0.05, t * 0.4))


# ------------------------------------------------------------------ 재질
def plank_mat(name, axis, cols, line, w=0.95):
    """굵은 널빤지: 널마다 색이 조금 다르고 이음은 넓고 부드러운 어두운 띠."""
    def mk(nm):
        n = K.Nodes(nm, 0.9, 0.08)
        mm = n.math
        u = mm("DIVIDE", mm("ADD", {"x": n.x, "y": n.y, "z": n.z}[axis], 60.0), w)
        i = mm("FLOOR", u)
        q = mm("FLOORED_MODULO", mm("MULTIPLY", i, 7.0), 5.0)
        col = n.mix(mm("MULTIPLY", q, 0.25), cols[0], cols[1])
        f = mm("ABSOLUTE", mm("SUBTRACT", mm("FLOORED_MODULO", u, 1.0), 0.5))
        return n.done(n.mix(PK.D.ramp01(n, f, 0.44, 0.48), col, line))
    return K.cached(name, mk)


def path_x(y):
    return 3.4 * math.sin((y - 18.0) * 0.062) * K.ss((y - 18.0) / 18.0)


def height(x, y):
    r = math.hypot(x * 0.92, y - 4.0)
    hill = K.ss((r - 22.0) / 42.0) * (4.6 + 1.7 * math.sin(x * 0.07 + 0.6) + 1.4 * math.sin(y * 0.075 + x * 0.03))
    lane = 1.0 - 0.75 * K.ss((9.0 - abs(x - path_x(y))) / 7.0) * K.ss((y - 14.0) / 10.0)
    return hill * lane * (1.0 if y < 4 else 0.75) + 6.0 * K.ss((-40.0 - y) / 70.0) + 4.0 * K.ss((abs(x) - 60.0) / 80.0)


def ground_mat():
    def mk(nm):
        n = K.Nodes(nm, 0.94, 0.06)
        mm = n.math
        r = lambda v, a, b: PK.D.ramp01(n, v, a, b)                                          # noqa: E731
        col = n.mix(0.45, n.blotch("#98cc58", "#7fba4a", 0.045), n.blotch("#a8d566", "#84c052", 0.016))
        px = mm("MULTIPLY", mm("SINE", mm("MULTIPLY", mm("SUBTRACT", n.y, 18.0), 0.062)), mm("MULTIPLY", r(n.y, 18.0, 36.0), 3.4))
        wob = mm("MULTIPLY", mm("SINE", mm("MULTIPLY", n.y, 0.33)), 0.35)
        d = mm("ADD", mm("ABSOLUTE", mm("SUBTRACT", n.x, px)), wob)
        # 마당: 가운데 (0, 4) 의 둥근 흙마당 + 문과 바깥으로 이어지는 길
        ex, ey = mm("DIVIDE", n.x, 7.4), mm("DIVIDE", mm("SUBTRACT", n.y, 4.5), 9.0)
        a = mm("ARCTAN2", ex, ey)
        e = mm("ADD", mm("SQRT", mm("ADD", mm("MULTIPLY", ex, ex), mm("MULTIPLY", ey, ey))), mm("MULTIPLY", mm("SINE", mm("MULTIPLY", a, 5.0)), 0.03))
        k = mm("MAXIMUM", r(e, 1.02, 0.94), mm("MULTIPLY", r(d, 2.9, 2.3), r(n.y, -13.0, -11.0)))
        dirt = n.blotch("#dcc191", "#d2b482", 0.07)
        return n.done(n.mix(mm("MULTIPLY", k, 0.92), col, dirt))
    return K.cached("lg_gnd", mk)


# ------------------------------------------------------------------ 작은 살림
def hay_round(B, x, y, z, r, w, yaw=0.0):
    """눕힌 둥근 건초 (축은 yaw 방향의 가로)."""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    m, m2, rp = P("#e3bd5c", 0.95, 0.04), P("#cda044", 0.95, 0.04), P("#8a5f3c", 0.9, 0.06)
    prof = [(-w / 2, 0.02), (-w / 2, r * 0.8), (-w / 2 + 0.12, r * 0.95), (-w / 2 + 0.3, r), (w / 2 - 0.3, r), (w / 2 - 0.12, r * 0.95), (w / 2, r * 0.8), (w / 2, 0.02)]
    rg = []
    for a, q in prof:
        rg.append([(x + a * c - q * math.cos(t) * s, y + a * s + q * math.cos(t) * c, z + r + q * math.sin(t)) for t in [2 * math.pi * i / 40 for i in range(40)]])
    loft(B, rg, m)
    for g in (-1, 1):                                     # 말린 결: 굵은 고리 둘
        for q in (0.68, 0.34):
            p = [(x + g * (w / 2 + 0.0) * c - r * q * math.cos(t) * s, y + g * (w / 2 + 0.0) * s + r * q * math.cos(t) * c, z + r + r * q * math.sin(t)) for t in [2 * math.pi * i / 32 for i in range(33)]]
            tube(B, p, 0.07 * r + 0.02, m2, 10, 2)
        p = [(x + g * w * 0.24 * c - (r + 0.02) * math.cos(t) * s, y + g * w * 0.24 * s + (r + 0.02) * math.cos(t) * c, z + r + (r + 0.02) * math.sin(t)) for t in [2 * math.pi * i / 40 for i in range(41)]]
        tube(B, p, 0.08, rp, 10, 2)


def hay_bale(B, x, y, z, w, d, h, yaw=0.0):
    """네모 건초 더미 (모서리 둥글고 끈 둘)."""
    m, rp = P("#e8c566", 0.95, 0.04), P("#8a5f3c", 0.9, 0.06)
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    plate(B, (x, y, z), w, d, h, m, 0.22, 0.16, "z+", yaw)
    for u in (-w * 0.25, w * 0.25):
        q = [(u, v, zz) for v, zz in ((-d / 2, 0.16), (-d / 2, h - 0.16), (-d / 2 + 0.16, h), (d / 2 - 0.16, h), (d / 2, h - 0.16), (d / 2, 0.16))]
        tube(B, [(x + a * c - b * s, y + a * s + b * c, z + e) for a, b, e in q], 0.075, rp, 10, 2)


def straw_wisps(B, pts, rng):
    """건초에서 삐져나온 굵은 짚 몇 가닥."""
    m = P("#f0d27c", 0.95, 0.04)
    for x, y, z in pts:
        for i in range(4):
            a, e = rng.uniform(0, 6.28), rng.uniform(0.3, 1.1)
            L = rng.uniform(0.35, 0.6)
            capsule(B, (x, y, z - 0.1), (x + L * math.cos(a) * math.cos(e), y + L * math.sin(a) * math.cos(e), z + L * math.sin(e)), 0.055, m, 8)


def barrel(B, x, y, z, r, h, col=WOOD3):
    lathe(B, x, y, curve([(0.02, z), (r * 0.84, z), (r * 0.97, z + h * 0.3), (r, z + h * 0.5), (r * 0.97, z + h * 0.7), (r * 0.84, z + h), (r * 0.72, z + h), (r * 0.7, z + h - 0.18), (0.02, z + h - 0.18)], 3), P(col, 0.8, 0.12), 32)
    for k in (0.2, 0.8):
        torus(B, (x, y, z + h * k), r * 0.95, 0.07, P("#7c8590", 0.55, 0.3), "z", 32, 10)


def fence(B, pts, rng, h=1.75):
    """낮고 조금 삐뚤빼뚤한 나무 울타리. pts = 말뚝 자리."""
    wd, wd2 = P("#d9c39a", 0.88, 0.08), P("#c6ab7c", 0.88, 0.08)
    tops = []
    for x, y in pts:
        z, a, b = height(x, y), rng.uniform(-0.09, 0.09), rng.uniform(-0.09, 0.09)
        H = h * rng.uniform(0.94, 1.08)
        capsule(B, (x, y, z - 0.4), (x + a, y + b, z + H), 0.2, wd, 16)
        tops.append((x, y, z, a, b, H))
    for (x0, y0, z0, a0, b0, h0), (x1, y1, z1, a1, b1, h1) in zip(tops, tops[1:]):
        if math.hypot(x1 - x0, y1 - y0) > 3.6:
            continue                                      # 드나드는 틈
        for q in (0.36, 0.72):
            j = rng.uniform(-0.05, 0.05)
            capsule(B, (x0 + a0 * q, y0 + b0 * q, z0 + h * q + j), (x1 + a1 * q, y1 + b1 * q, z1 + h * q - j), 0.115, wd2, 12)


def lantern(B, G, x, y, z, s, col, e=1.25):
    """잔치 종이 등불: 통통한 둥근 등 + 나무 뚜껑과 술 (z = 매단 곳)."""
    wd = P(WOOD2, 0.8, 0.12)
    capsule(B, (x, y, z), (x, y, z - 0.42 * s), 0.05, wd, 8)
    lathe(B, x, y, curve([(0.03, z - 0.36 * s), (0.36 * s, z - 0.4 * s), (0.38 * s, z - 0.56 * s), (0.02, z - 0.58 * s)], 2), wd, 24)
    lathe(G, x, y, curve([(0.3 * s, z - 0.54 * s), (0.66 * s, z - 0.8 * s), (0.78 * s, z - 1.18 * s), (0.66 * s, z - 1.56 * s), (0.3 * s, z - 1.82 * s)], 5), glow(col, e), 32)
    lathe(B, x, y, curve([(0.02, z - 1.78 * s), (0.36 * s, z - 1.78 * s), (0.34 * s, z - 1.95 * s), (0.02, z - 1.97 * s)], 2), wd, 24)
    capsule(B, (x, y, z - 1.95 * s), (x, y, z - 2.4 * s), 0.08 * s, P("#d9534a", 0.9, 0.05), 10)


def string(p0, p1, sag, n=14):
    return [(p0[0] + (p1[0] - p0[0]) * i / n, p0[1] + (p1[1] - p0[1]) * i / n, p0[2] + (p1[2] - p0[2]) * i / n - sag * (1 - (2 * i / n - 1) ** 2)) for i in range(n + 1)]


# ------------------------------------------------------------------ 빛
def only_people(lamps, name):
    """이 빛들은 인물·소품에만 닿음 (지금까지 만든 세트는 뺌)."""
    col = bpy.data.collections.new(name)
    for o in bpy.data.objects:
        if o.type in ("MESH", "FONT", "CURVE"):
            col.objects.link(o)
    for fl in lamps:
        fl.data.specular_factor = 0.0
        fl.light_linking.receiver_collection = col
    for c in col.collection_objects:
        c.light_linking.link_state = "EXCLUDE"


def soft(ob, spec=0.0):
    ob.data.specular_factor = spec
    return ob
