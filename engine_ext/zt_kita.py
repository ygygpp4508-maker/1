# -*- coding: utf-8 -*-
"""42편 "답을 다 아는데 0점 맞는 아이" 세트A(시험장 zt_hall, 다락방 zt_room) 공용 부품 + 룩 (engine_ext, 2026-12).

전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음, 글씨는 한글만, 지어낸 구름 위 시험 탑).
render/ 에 복사해서 setlib/zt_hall, zt_room 이 import 한다. import 되면 LOOKS 에 룩을 등록한다. (29편 yg_kita, 36편 fk_kita·fk_kitc, 38편 kk_kita 필요)

룩: zt_hall_day zt_hall_dark zt_hall_warm / zt_room_night
반짝임 방지: 붙는 부품은 0.04 이상 띄우거나 파묻음. 가는 선·촘촘한 격자·작은 점·반투명 재질 없음 (창에 유리면 없음).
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
shape, spot = A.shape, A.spot

_DOF = ((18.0, 0.0), (10.0, 2.5), (5.5, 5.0))
_OFF = dict(energy=0.0, elev=60.0, az=-30.0, color="#ffffff", angle=1.0, shadow=False)
MILK, MILK2, SKY, SKY2, SKY3, GOLD, GOLD2, PAPER = "#ece2d0", "#d8cbb4", "#8fc3e6", "#6aa6d4", "#b9dcf2", "#e9b949", "#bd8a34", "#fff6e0"


def _look(name, **kw):
    d = dict(exposure=0.0, sat=1.08, contrast=0.05, lift=(0.003, 0.003, 0.004), bloom=0.26, bloom_threshold=0.95, bloom_size=0.55,
             haze=None, dof=_DOF, sun=dict(_OFF), no_stars=True)
    d.update(kw)
    S.LOOKS[name] = d


_look("zt_hall_day", zt="day", exposure=0.17, ambient=dict(color="#d6d8e0", strength=0.68),
      sky=[(-0.2, "#cfeaf8"), (0.0, "#bfe4f8"), (0.12, "#8fcdf4"), (0.4, "#58aeec"), (1.0, "#3a8ade")], clouds=[(0.6, "#d4eaf8"), (0.85, "#f4fafd")])
_look("zt_hall_dark", zt="dark", exposure=0.34, sat=1.10, lift=(0.0, 0.002, 0.009), ambient=dict(color="#989cac", strength=0.60),
      sky=[(-0.2, "#8794ae"), (0.0, "#7d8ba8"), (0.12, "#64749a"), (0.4, "#4a5a82"), (1.0, "#38466c")], clouds=[(0.45, "#58688e"), (0.75, "#8492b0")])
_look("zt_hall_warm", zt="warm", exposure=0.16, sat=1.1, lift=(0.010, 0.004, 0.0), bloom=0.36, bloom_threshold=0.9, ambient=dict(color="#d0b0b0", strength=0.62),
      sky=[(-0.2, "#ffdca4"), (0.0, "#ffd094"), (0.12, "#ffac84"), (0.4, "#e88a9c"), (1.0, "#9a7cc0")], clouds=[(0.55, "#ffb894"), (0.8, "#ffe2c0")])
_look("zt_room_night", zt="night", exposure=0.12, lift=(0.004, 0.002, 0.007), bloom=0.38, bloom_threshold=0.9, ambient=dict(color="#7480b0", strength=0.52),
      sky=[(-0.2, "#5a6cb0"), (0.0, "#4a5ca4"), (0.12, "#34468c"), (0.4, "#202e6a"), (1.0, "#182252")], clouds=[(0.6, "#3c4e94"), (0.85, "#5668a8")])


def P(color, rough=0.85, spec=0.12):
    return M("zt_" + color[1:] + ("" if rough == 0.85 else "_%d" % round(rough * 100)), color, rough, spec=spec)


def au():
    return P(GOLD, 0.45, 0.42)


def milk():
    return P(MILK, 0.85, 0.1)


def slab(B, c, w, h, t, m, r=0.12, e=0.05, face="y+"):
    plate(B, c, w, h, t, m, r, e, face)


def arch(half, z0, spr, seg=24, up=8):
    """아치 바깥선 (u, z): 오른쪽 아래 -> 위 -> 왼쪽 아래."""
    st = [z0 + (spr - z0) * i / up for i in range(up)]
    return [(half, z) for z in st] + [(half * math.cos(math.pi * i / seg), spr + half * math.sin(math.pi * i / seg)) for i in range(seg + 1)] + [(-half, z) for z in st[::-1]]


def star_pts(r, q=0.5, soft=3):
    """끝이 둥근 다섯 갈래 별 (u, v)."""
    raw = []
    for i in range(10):
        a = math.pi / 2 + math.pi / 5 * i
        raw.append(((r if i % 2 == 0 else r * q) * math.cos(a), (r if i % 2 == 0 else r * q) * math.sin(a)))
    out = []
    for i, p in enumerate(raw):
        a, b = raw[i - 1], raw[(i + 1) % 10]
        k = 0.3 if i % 2 == 0 else 0.16
        p0, p1 = [tuple(p[j] + (o[j] - p[j]) * k for j in (0, 1)) for o in (a, b)]
        for t in [n / soft for n in range(soft + 1)]:
            out.append(tuple((1 - t) ** 2 * p0[j] + 2 * t * (1 - t) * p[j] + t * t * p1[j] for j in (0, 1)))
    return out


def star(B, c, r, t, m, face="y+", e=None):
    """도톰한 별 판 (가장자리만 살짝 둥글게, 앞면은 반듯하게)."""
    f = W._map(face, c)
    e = min(0.07, t * 0.35, r * 0.12) if e is None else e
    pts = star_pts(r)
    loft(B, [[f(u * q, v * q, n) for u, v in pts] for q, n in ((1 - 1.6 * e / r, 0.0), (1.0, e), (1.0, t - e), (1 - 1.6 * e / r, t))], m)


def text(body, x, y, z, size, col, yaw=0.0, ext=0.04):
    """도톰한 한글 글자 (앞 +y)."""
    cu = bpy.data.curves.new("zt_ch", "FONT")
    cu.body, cu.size, cu.extrude, cu.align_x, cu.align_y, cu.font = body, size, ext, "CENTER", "CENTER", bpy.data.fonts.load(A.FONT, check_existing=True)
    cu.materials.append(P(col, 0.85, 0.08))
    ob = S._link(bpy.data.objects.new("zt_ch", cu))
    ob.location, ob.rotation_euler, ob.visible_shadow = (x, y, z), (math.radians(90), 0, math.radians(180 + yaw)), False
    return ob


def grid(B, rows, m):
    vs, fs = B.parts.setdefault(m, ([], []))
    o, n = len(vs), len(rows[0])
    for r in rows:
        vs.extend(r)
    for i in range(len(rows) - 1):
        for j in range(n - 1):
            a = o + i * n + j
            fs.append((a, a + 1, a + 1 + n, a + n))


# ------------------------------------------------------------------ 모서리가 둥근 방 (둘레 길 s: 뒤 가운데에서 시작, +x 쪽으로 한 바퀴)
class Room:
    def __init__(self, hw, yb, yf, rc, top):
        self.hw, self.yb, self.yf, self.rc, self.top = hw, yb, yf, rc, top
        self.cy, self.flat, self.arc, self.side = (yb + yf) / 2, hw - rc, math.pi / 2 * rc, (yf - yb) - 2 * rc
        self.len = 4 * self.flat + 4 * self.arc + 2 * self.side

    def at(self, s, k=0.0):
        """둘레 길이 s, 벽에서 안쪽으로 k -> (x, y, 안쪽 방향 nx, ny)"""
        f, a, d, hw, yb, yf, rc = self.flat, self.arc, self.side, self.hw, self.yb, self.yf, self.rc
        s %= self.len
        for L, p, q in ((f, (0.0, yb), (1, 0)), (a, (f, yb + rc), -90.0), (d, (hw, yb + rc), (0, 1)), (a, (f, yf - rc), 0.0), (2 * f, (f, yf), (-1, 0)),
                        (a, (-f, yf - rc), 90.0), (d, (-hw, yf - rc), (0, -1)), (a, (-f, yb + rc), 180.0), (f + 1e-6, (-f, yb), (1, 0))):
            if s <= L:
                if isinstance(q, tuple):
                    return p[0] + q[0] * s - q[1] * k, p[1] + q[1] * s + q[0] * k, -q[1], q[0]
                t = math.radians(q + 90.0 * s / L)
                return p[0] + (rc - k) * math.cos(t), p[1] + (rc - k) * math.sin(t), -math.cos(t), -math.sin(t)
            s -= L
        return self.at(0.0, k)

    def s_side(self, y):
        """+x 옆벽의 y 자리. -x 쪽은 len 에서 뺀 값."""
        return self.flat + self.arc + (y - self.yb - self.rc)

    def yaw(self, s):
        _, _, nx, ny = self.at(s)
        return math.degrees(math.atan2(-nx, ny))

    def p(self, s, k, z):
        return self.at(s, k)[:2] + (z,)

    def sweep(self, B, sec, s0, s1, m, step=0.35):
        n = max(2, int((s1 - s0) / step))
        loft(B, [[self.p(s0 + (s1 - s0) * i / n, k, z) for k, z in sec] for i in range(n + 1)], m)

    def wall(self, B, m, holes):
        """holes: [(가운데 s, 반폭, z0, 아치 시작 z)] s 순서. 창구멍마다 아치로 뚫린 벽."""
        T = self.top + 0.1
        zs = [-0.4, 1.0, 3.0, 6.0, 9.0, T]

        def flat(a, b):
            n = max(1, int((b - a) / 0.6))
            ss = [a + (b - a) * i / n for i in range(n + 1)]
            grid(B, [[self.p(s, 0, z) for s in ss] for z in zs], m)
        cur = None
        hs = sorted(holes)
        cur = hs[-1][0] + hs[-1][1] - self.len
        for c, h, z0, spr in hs:
            flat(cur, c - h)
            n = 12
            ss = [c - h + 2 * h * i / n for i in range(n + 1)]
            grid(B, [[self.p(s, 0, z) for s in ss] for z in (-0.4, z0)], m)
            a = [q for q in arch(h, z0, spr, 24, 1)][1:-1]
            grid(B, [[self.p(c + u, 0, z) for u, z in a], [self.p(c + u, 0, T) for u, _ in a]], m)
            cur = c + h

    def seams(self, B, holes, m):
        """창구멍과 벽 조각의 이음 뒤를 막아 빛이 새지 않게."""
        for c, h, z0, spr in holes:
            for e in (-1, 1):
                s = c + e * (h + 0.32)
                self.sweep(B, [(-0.35, -0.4), (-0.12, -0.4), (-0.12, self.top), (-0.35, self.top)], s - 0.32, s + 0.32, m)

    def dome(self, B, h, m, cone=False, n=14):
        rows = []
        for j in range(n + 1):
            t = math.radians(88.0 * j / n)
            c, z = (1 - 0.985 * j / n, self.top + h * j / n) if cone else (math.cos(t), self.top + h * math.sin(t))
            rows.append([(self.at(self.len * i / 160)[0] * c, self.cy + (self.at(self.len * i / 160)[1] - self.cy) * c, z) for i in range(161)])
        grid(B, rows, m)

    def rib(self, B, s, h, r, m, cone=False):
        x, y, _, _ = self.at(s, 0.05)
        pts = []
        for j in range(13):
            t = math.radians(84.0 * j / 12)
            c, z = (1 - 0.95 * j / 12, self.top + h * 0.95 * j / 12) if cone else (math.cos(t), self.top + h * math.sin(t))
            pts.append((x * c, self.cy + (y - self.cy) * c, z - 0.02))
        tube(B, pts, r, m, 16, 2)

    def window(self, c, h, z0, spr, bars=True, sill=True):
        """아치 창틀 + 굵은 살 (유리면 없음)."""
        B = SB("zt_win")
        o = arch(h, z0, spr)
        grid(B, [[self.p(c + u, k, z) for u, z in o + o[:1]] for k in (0.05, -0.85)], P(MILK2))
        tube(B, [self.p(c + u, 0.08, z) for u, z in arch(h + 0.2, z0 - 0.1, spr)], 0.28, milk(), 16, 2)
        tube(B, [self.p(c + u, 0.34, z) for u, z in arch(h + 0.2, z0, spr)], 0.11, au(), 14, 2)
        if sill:
            self.sweep(B, [(-0.9, z0 - 0.3), (0.55, z0 - 0.3), (0.62, z0 - 0.22), (0.62, z0 - 0.02), (0.55, z0 + 0.06), (-0.9, z0 + 0.06)], c - h - 0.5, c + h + 0.5, milk(), 0.3)
        if bars:
            capsule(B, self.p(c, -0.5, z0), self.p(c, -0.5, spr + h), 0.13, milk(), 14)
            for z in (z0 + (spr - z0) * 0.5, spr):
                tube(B, [self.p(c - h + 2 * h * i / 8, -0.5, z) for i in range(9)], 0.13, milk(), 14, 2)
        done(B, 50)

    def put(self, B, s, k=0.0, ang=45):
        x, y, _, _ = self.at(s, k)
        return done(B, ang, (x, y, 0.0), self.yaw(s))

    def column(self, B, s, r=0.5, k=0.18, band=SKY2):
        x, y, _, _ = self.at(s, k)
        T, m = self.top, milk()
        lathe(B, x, y, curve([(r * 1.7, -0.05), (r * 1.7, 0.6), (r * 1.4, 0.8), (r * 1.2, 1.05)], 3), m, 30)
        lathe(B, x, y, curve([(r * 1.14, 0.95), (r * 1.1, 4.0), (r * 1.02, 7.5), (r * 0.96, T - 1.9)], 5), m, 30)
        lathe(B, x, y, curve([(r * 0.96, T - 2.05), (r * 1.3, T - 1.9), (r * 1.1, T - 1.7), (r * 1.35, T - 1.35), (r * 1.8, T - 1.0), (r * 1.85, T - 0.6)], 4), m, 30)
        torus(B, (x, y, 1.12), r * 1.22, 0.1, au(), "z", 30, 12)
        torus(B, (x, y, T - 1.78), r * 1.2, 0.11, au(), "z", 30, 12)


# ------------------------------------------------------------------ 재질
def wall_mat(name, c1, c2, c3, z0, z1, scale=0.14):
    def mk(nm):
        n = K.Nodes(nm, 0.92, 0.06)
        return n.done(n.mix(PK.D.ramp01(n, n.z, z0, z1), n.blotch(c1, c2, scale), c3))
    return K.cached(name, mk)


def hall_floor():
    """우유색 큰 판돌 + 가운데(0,5) 하늘색 큰 별 상감 (재질 안의 색만)."""
    def mk(nm):
        n = K.Nodes(nm, 0.72, 0.14)
        mm = n.math
        ramp = lambda v, a, b: PK.D.ramp01(n, v, a, b)                                      # noqa: E731
        cell = lambda v: mm("FLOOR", mm("DIVIDE", mm("ADD", v, 42.0), 4.0))                  # noqa: E731
        col = n.mix(mm("FLOORED_MODULO", mm("ADD", cell(n.x), cell(n.y)), 2.0), "#dccdb0", "#d0c0a2")
        for v in (n.x, n.y):
            f = mm("ABSOLUTE", mm("SUBTRACT", mm("FLOORED_MODULO", mm("DIVIDE", mm("ADD", v, 42.0), 4.0), 1.0), 0.5))
            col = n.mix(ramp(f, 0.483, 0.49), col, "#b09f86")
        dy = mm("SUBTRACT", 5.0, n.y)
        r = mm("SQRT", mm("ADD", mm("MULTIPLY", n.x, n.x), mm("MULTIPLY", dy, dy)))
        for e, c in ((6.4, "#d9ab4c"), (6.05, "#7fb4dc"), (5.2, "#d9ab4c"), (4.95, "#d8c8aa")):
            col = n.mix(ramp(r, e - 0.03, e + 0.03), c, col)
        q = math.pi / 5
        a = mm("ABSOLUTE", mm("SUBTRACT", mm("FLOORED_MODULO", mm("ADD", mm("ARCTAN2", n.x, dy), q), 2 * q), q))
        R0, R1 = 4.5, 2.25
        bx, by = R1 * math.cos(q), R1 * math.sin(q)
        nx, ny = by, R0 - bx
        L = math.hypot(nx, ny)
        d = mm("SUBTRACT", mm("ADD", mm("MULTIPLY", mm("MULTIPLY", r, mm("COSINE", a)), nx / L), mm("MULTIPLY", mm("MULTIPLY", r, mm("SINE", a)), ny / L)), R0 * nx / L)
        col = n.mix(ramp(d, -0.03, 0.03), "#d9ab4c", col)
        col = n.mix(ramp(d, -0.27, -0.21), "#7fb4dc", col)
        return n.done(col)
    return K.cached("zt_hallfl", mk)


def plank_floor(name, c, line):
    def mk(nm):
        n = K.Nodes(nm, 0.75, 0.12)
        mm = n.math
        u = mm("DIVIDE", mm("ADD", n.x, 41.0), 1.9)
        i = mm("FLOOR", u)
        col = n.mix(mm("FLOORED_MODULO", i, 2.0), c[0], c[1])
        col = n.mix(mm("MULTIPLY", mm("LESS_THAN", mm("FLOORED_MODULO", i, 3.0), 0.5), 0.6), col, c[2])
        f = mm("ABSOLUTE", mm("SUBTRACT", mm("FLOORED_MODULO", u, 1.0), 0.5))
        return n.done(n.mix(PK.D.ramp01(n, f, 0.466, 0.478), col, line))
    return K.cached(name, mk)


# ------------------------------------------------------------------ 소품처럼 쓰는 살림
CRAYON = ("#f0846c", "#f2c14e", "#7cc2a4", "#8fa8e6")


def desk(B, x, y, yaw, i=0, sheet=True):
    """1인용 책상과 걸상. 앉는 아이는 +y 쪽에 앉아 -y 를 봄 (yaw 0)."""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    q = lambda u, v, z: (x + u * c - v * s, y + u * s + v * c, z)                            # noqa: E731
    top, leg = P("#c99a68", 0.7, 0.15), P(SKY2, 0.7, 0.18)
    plate(B, q(0, 0, 1.92), 2.0, 1.3, 0.2, top, 0.22, 0.07, "z+", yaw)
    plate(B, q(0, 0, 1.5), 1.6, 0.95, 0.44, P(MILK2, 0.8), 0.1, 0.05, "z+", yaw)
    for a in (-0.74, 0.74):
        for b in (-0.4, 0.4):
            capsule(B, q(a, b, 0.08), q(a, b, 1.75), 0.1, leg, 14)
    if sheet:
        plate(B, q(-0.1, 0.02, 2.13), 0.76, 0.95, 0.05, P("#9fcbea", 0.95, 0.03), 0.05, 0.02, "z+", yaw + 6)
        plate(B, q(-0.1, 0.02, 2.17), 0.62, 0.81, 0.055, P(PAPER, 0.95, 0.03), 0.04, 0.02, "z+", yaw + 6)
        capsule(B, q(0.52, -0.25, 2.2), q(0.66, 0.3, 2.2), 0.06, P(CRAYON[i % 4], 0.8), 12)
    cyl(B, q(0, 1.3, 1.02), (0, 0, 1), 0.52, 0.2, top, sides=30)
    for k in range(3):
        a = 2.1 * k + 0.5
        capsule(B, q(0.32 * math.cos(a), 1.3 + 0.32 * math.sin(a), 1.02), q(0.42 * math.cos(a), 1.3 + 0.42 * math.sin(a), 0.06), 0.085, leg, 12)


def hang_star(B, x, y, z, r, col, yaw, ztop):
    """천장에 매달린 큰 종이별 (접힌 결 없이 도톰한 판)."""
    H = SB("zt_star")
    star(H, (0, -0.14, 0), r, 0.28, P(col, 0.92, 0.04))
    done(H, 30, (x, y, z), yaw)
    capsule(B, (x, y, z + r * 0.86), (x, y, ztop + 4.0), 0.05, P("#c8bba2"), 10)


def books(B, x, y, z, seq, yaw=0.0):
    """눕혀 쌓은 책 더미: seq = [(폭, 깊이, 두께, 색)...]"""
    for i, (w, d, t, col) in enumerate(seq):
        a = yaw + (7, -9, 4, -5, 10)[i % 5]
        plate(B, (x, y, z), w, d, t, P(col), 0.06, 0.04, "z+", a)
        plate(B, (x + 0.05 * math.cos(math.radians(a)), y + 0.05 * math.sin(math.radians(a)), z + 0.06), w + 0.02, d - 0.12, t - 0.12, P(PAPER), 0.04, 0.02, "z+", a)
        z += t + 0.005
    return z


def cloud_sea(k, rng, back, z=-6.0, cols=None):
    """창밖 구름: 아래로 깔린 구름 바다 + 떠 있는 뭉게구름."""
    top, low = {"day": ("#f4f9fd", "#8fc2e4"), "dark": ("#a4b0c8", "#66769a"), "warm": ("#ffecd0", "#e88e84"), "night": ("#7c8ccc", "#34468e")}[k]
    m = YG.cloud_mat("zt_cl_" + k, top, low)
    B = SB("zt_cl")
    for y, n, s in ((-24, 7, 5.0), (-44, 8, 7.5), (-78, 9, 12.0)):
        for i in range(n):
            x = (i - (n - 1) / 2) * s * 2.5 + rng.uniform(-2, 2)
            YG.cloud(B, x, y + rng.uniform(-3, 3), z - s * 0.35 + (y + 24) * -0.02 + rng.uniform(-0.8, 0.8), s, m, rng)
            if back:
                YG.cloud(B, x, 44 - y + rng.uniform(-3, 3) - 12, z - s * 0.35 + rng.uniform(-0.8, 0.8), s, m, rng)
    for sg in (-1, 1):
        for i in range(5):
            YG.cloud(B, sg * (34 + 6 * (i % 2)), -8 + 11 * i, z - 1 + rng.uniform(-1, 1), 6.0, m, rng)
    for x, y, zz, s in ((-13.0, -46, 12.0, 2.5), (12.5, -52, 15.0, 2.9), (-20.0, -60, 20.0, 3.2), (24.0, -64, 11.0, 3.2), (3.5, -70, 20.0, 2.6)):
        YG.cloud(B, x, y, zz, s, m, rng)
    for ob in B.build(shadows=False):
        ob.visible_shadow = False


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
