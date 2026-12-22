# -*- coding: utf-8 -*-
"""25편 "하루 먼저 오는 신문" 세트A 공용 부품 + 룩 (engine_ext, 2026-12). 전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음).

완전 오리지널 장난감 같은 도시. 실제 도시·게임·영화의 장소나 상표를 따르지 않음. 글씨·로고 없음.
render/ 에 복사해서 setlib/nw_plaza·nw_alley·nw_roof 가 import 한다. import 되면 LOOKS 에 룩을 등록한다. 24편 엔진 위에 얹음.

룩: nw_plaza_day / _gold(오후 5시) / _dusk(6시 직전) / _morning, nw_alley_dawn / _rain / _day, nw_roof_day
반짝임 방지: 바닥 무늬는 재질 안의 색, 붙는 부품은 0.04 이상 띄움, 반투명 재질·가는 선 없음. 깃발 흔들림은 프레임 식(48프레임 반복).
"""
import math

import bpy
from mathutils import Vector

import cl_kit as C
import dr_kita as A
import dr_kitb as D
import sets as S

M, glow, ball, cyl, loft, oval, Nodes = C.M, C.glow, C.ball, C.cyl, C.loft, C.oval, C._Nodes
Batch, SB, light, area = C.Batch, C.SB, C.light, C.area
cached, front_fill, drive, smooth01 = A.cached, A.front_fill, D.drive, D.smooth01
_DOF = ((18.0, 0.0), (10.0, 2.5), (5.5, 5.0))


def _look(name, **k):
    d = dict(exposure=0.04, sat=1.1, contrast=0.05, lift=(0.0, 0.0, 0.0), bloom=0.24, bloom_threshold=0.94, bloom_size=0.5, dof=_DOF, no_stars=True)
    d.update(k)
    S.LOOKS[name] = d


_DAYSKY = dict(sky=[(0.0, "#def2f8"), (0.08, "#b2e0f6"), (0.3, "#66b4f0"), (0.8, "#3488e0")], clouds=[(0.5, "#dce9f2"), (0.75, "#ffffff")])
_look("nw_plaza_day", nw="day", lit=0.0,
      haze=dict(color="#d4eaf4", start=60.0, scale=210.0, max=0.75),
      sun=dict(energy=2.9, elev=50.0, az=36.0, color="#fff2da", angle=2.0), ambient=dict(color="#b8cbee", strength=0.7), **_DAYSKY)
_look("nw_plaza_gold", nw="gold", lit=0.12, exposure=0.06, lift=(0.008, 0.003, 0.0), bloom=0.34, bloom_threshold=0.9, bloom_size=0.6,
      haze=dict(color="#ffe0aa", start=55.0, scale=190.0, max=0.74),
      sun=dict(energy=2.9, elev=32.0, az=48.0, color="#ffd693", angle=2.5), ambient=dict(color="#c4b6d8", strength=0.7),
      sky=[(0.0, "#fff0c0"), (0.08, "#ffdf9c"), (0.26, "#f8cc9c"), (0.5, "#a9c0dc"), (1.0, "#6a9cd8")], clouds=[(0.5, "#fbd8a4"), (0.75, "#fff4d8")])
_look("nw_plaza_dusk", nw="dusk", lit=0.5, lights=1.0, exposure=0.16, sat=1.03, lift=(0.01, 0.002, 0.004), bloom=0.4, bloom_threshold=0.88, bloom_size=0.6,
      haze=dict(color="#f78c62", start=50.0, scale=180.0, max=0.74),
      sun=dict(energy=2.5, elev=25.0, az=54.0, color="#ff9f6a", angle=2.5), ambient=dict(color="#a68cc8", strength=0.76),
      sky=[(0.0, "#ffb45e"), (0.07, "#fa7c4c"), (0.2, "#e4545a"), (0.45, "#9a4688"), (1.0, "#443a80")], clouds=[(0.5, "#d85a62"), (0.75, "#ffb07c")])
_look("nw_plaza_morning", nw="day", lit=0.0, exposure=0.06, lift=(0.004, 0.003, 0.0), bloom=0.3, bloom_threshold=0.92,
      haze=dict(color="#fdf0da", start=55.0, scale=190.0, max=0.74),
      sun=dict(energy=2.8, elev=36.0, az=-42.0, color="#ffecc8", angle=2.0), ambient=dict(color="#bccdf0", strength=0.72),
      sky=[(0.0, "#fff6dc"), (0.08, "#dff0f0"), (0.28, "#92d0f4"), (0.8, "#4c9ee6")], clouds=[(0.5, "#f4ece2"), (0.75, "#ffffff")])
_look("nw_alley_dawn", nw="dawn", lit=0.2, lights=1.0, exposure=0.3, sat=1.08, lift=(0.0, 0.004, 0.014), bloom=0.42, bloom_threshold=0.86, bloom_size=0.6,
      haze=dict(color="#7f9cd0", start=26.0, scale=95.0, max=0.78),
      sun=dict(energy=1.7, elev=46.0, az=16.0, color="#c6d8ff", angle=4.0), ambient=dict(color="#6c88cc", strength=0.76),
      sky=[(0.0, "#f4cfc0"), (0.07, "#bdb6da"), (0.22, "#7f9cd4"), (0.5, "#4a6cb4"), (1.0, "#2c4a92")], clouds=[(0.5, "#7088c0"), (0.75, "#c0bce0")])
_look("nw_alley_rain", nw="rain", lit=0.14, exposure=0.16, sat=1.04, lift=(0.0, 0.003, 0.006), bloom=0.24,
      haze=dict(color="#a4b2c0", start=26.0, scale=85.0, max=0.82),
      sun=dict(energy=1.5, elev=62.0, az=14.0, color="#eef2f6", angle=10.0), ambient=dict(color="#a2b2c8", strength=0.82),
      sky=[(0.0, "#b4c0ca"), (0.1, "#9aa8b6"), (0.35, "#788898"), (1.0, "#5c6a7c")], clouds=[(0.34, "#66747f"), (0.5, "#8896a4"), (0.7, "#a8b4be")])
_look("nw_alley_day", nw="day", lit=0.0, exposure=0.06, lift=(0.004, 0.002, 0.0),
      haze=dict(color="#dcecee", start=40.0, scale=150.0, max=0.75),
      sun=dict(energy=2.9, elev=46.0, az=22.0, color="#fff0d2", angle=2.0), ambient=dict(color="#bccaea", strength=0.74), **_DAYSKY)
_look("nw_roof_day", nw="day", lit=0.0,
      haze=dict(color="#d8ecf4", start=50.0, scale=170.0, max=0.78),
      sun=dict(energy=2.9, elev=46.0, az=36.0, color="#fff1d6", angle=2.0), ambient=dict(color="#b8cbee", strength=0.7), **_DAYSKY)

# (벽, 테두리, 지붕·포인트)
PAL = (("#f29a7e", "#fff1dc", "#3f8f96"), ("#8fd2bc", "#fdf6e6", "#e5695a"), ("#f8d67e", "#fff8e8", "#4a78b8"), ("#9cc8ee", "#fdf6e8", "#f08a4c"),
       ("#c3ade6", "#fff4e4", "#5a9e72"), ("#f7e6c6", "#e58a6a", "#c65a62"), ("#f4aebc", "#fff4e8", "#6a6cb4"), ("#6fb8b4", "#fdf0d8", "#f2b544"))


# ------------------------------------------------------------------ 재질
def glass_mat():
    """불투명 유리: 굵은 사선 반사 띠 (재질 안의 색)."""
    def mk(nm):
        n = Nodes(nm, 0.25, 0.5)
        q = n.math("FLOORED_MODULO", n.math("ADD", n.math("ADD", n.x, n.y), n.z), 5.2)
        col = n.mix(n.math("LESS_THAN", q, 1.5), "#6fa6cc", "#a4d2ea")
        n.nt.links.new(col, n.b.inputs["Emission Color"])
        n.b.inputs["Emission Strength"].default_value = 0.12
        return n.done(col)
    return cached("nw_glass", mk)


def paving(name, c1, c2, grout, tile=4.0, off=(0.0, 0.0), rough=0.85, extra=None, gw=0.15):
    """큰 돌판 바닥. extra(n, 색) 로 재질 안에서 무늬를 더 얹음."""
    def mk(nm):
        n = Nodes(nm, rough, 0.25)
        u = n.math("DIVIDE", n.math("SUBTRACT", n.x, off[0]), tile)
        v = n.math("DIVIDE", n.math("SUBTRACT", n.y, off[1]), tile)
        u = n.math("ADD", u, n.math("MULTIPLY", n.math("FLOORED_MODULO", n.math("FLOOR", v), 2.0), 0.5))      # 한 줄씩 어긋남
        par = n.math("FLOORED_MODULO", n.math("ADD", n.math("FLOOR", u), n.math("MULTIPLY", n.math("FLOOR", v), 2.0)), 3.0)
        col = n.mix(n.math("GREATER_THAN", par, 1.5), c1, c2)
        for w in (u, v):
            f = n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FLOORED_MODULO", w, 1.0), 0.5))
            col = n.mix(n.math("GREATER_THAN", f, 0.5 - gw / tile / 2), col, grout)
        return n.done(extra(n, col) if extra else col)
    return cached(name, mk)


# ------------------------------------------------------------------ 모양
def finish(obs, bevel=0.05, shadow=True):
    """각진 덩어리 마무리: 면 방향 정리, 모서리 둥글림, 곡면은 매끈하게."""
    import bmesh
    for ob in obs:
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        bm.to_mesh(ob.data)
        bm.free()
        ob.data.polygons.foreach_set("use_smooth", [True] * len(ob.data.polygons))
        if bevel:
            md = ob.modifiers.new("bevel", "BEVEL")
            md.width, md.segments, md.limit_method, md.angle_limit, md.harden_normals = bevel, 2, "ANGLE", math.radians(38), True
        else:
            ob.modifiers.new("es", "EDGE_SPLIT").split_angle = math.radians(38)
        if not shadow:
            ob.visible_shadow = False
    return obs


class Face:
    """건물 앞면 좌표: u 앞면을 따라, o 밖으로, z 위로. d 는 밖을 보는 축 방향."""

    def __init__(self, B, x, y, d, z=0.0):
        self.B, self.x, self.y, self.d, self.z = B, x, y, d, z
        self.t = (d[1], -d[0])

    def P(self, u, o, z):
        return (self.x + self.t[0] * u + self.d[0] * o, self.y + self.t[1] * u + self.d[1] * o, self.z + z)

    def box(self, u, w, o0, o1, z0, z1, m):
        a, b = self.P(u - w / 2, o0, z0), self.P(u + w / 2, o1, z1)
        self.B.box(tuple((p + q) / 2 for p, q in zip(a, b)), tuple(abs(q - p) for p, q in zip(a, b)), m)

    def _add(self, vs, fs, m):
        V, Fs = self.B.parts.setdefault(m, ([], []))
        o = len(V)
        V += [self.P(*v) for v in vs]
        Fs += [tuple(o + i for i in f) for f in fs]

    def prism(self, pts, o0, o1, m):
        """(u, z) 다각형을 밖으로 밀어낸 덩어리."""
        n = len(pts)
        self._add([(u, o0, z) for u, z in pts] + [(u, o1, z) for u, z in pts],
                  [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], m)

    def ring(self, a, b, o0, o1, m, closed=True):
        """두 (u, z) 선 사이를 채운 띠. closed=False 면 열린 띠 (지붕 껍질)."""
        n = len(a)
        vs = [(u, o, z) for o in (o0, o1) for L in (a, b) for u, z in L]
        fs = []
        for i in range(n if closed else n - 1):
            j = (i + 1) % n
            fs += [(i, j, n + j, n + i), (2 * n + i, 2 * n + j, 3 * n + j, 3 * n + i), (i, j, 2 * n + j, 2 * n + i), (n + i, n + j, 3 * n + j, 3 * n + i)]
        if not closed:
            for i in (0, n - 1):
                fs.append((i, n + i, 3 * n + i, 2 * n + i))
        self._add(vs, fs, m)

    def slab(self, oz, u0, u1, m):
        """(o, z) 옆모습을 앞면을 따라 밀어낸 덩어리 (차양)."""
        n = len(oz)
        self._add([(u0, o, z) for o, z in oz] + [(u1, o, z) for o, z in oz],
                  [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], m)

    def ball(self, G, u, o, z, r, m, k=1.0):
        ball(G, self.P(u, o, z), r, r, r * k, m, 16, 9)


def shape(kind, u, z, w, h, g=0.0, n=14):
    """창·문 테두리 점. (u, z) 는 바닥 가운데, g 만큼 바깥으로 키움."""
    a, z0, z1 = w / 2 + g, z - g, z + h + g
    if kind == "round":
        r, c = h / 2 + g, z + h / 2
        return [(u + r * math.cos(2 * math.pi * i / 28), c + r * math.sin(2 * math.pi * i / 28)) for i in range(28)]
    r = a if kind == "arch" else 0.45 + g
    out = [(u - a, z0), (u + a, z0)]
    for c, t0 in ((u + a - r, 0.0), (u - a + r, math.pi / 2)):
        out += [(c + r * math.cos(t0 + math.pi / 2 * i / n), z1 - r + r * math.sin(t0 + math.pi / 2 * i / n)) for i in range(n + 1)]
    if kind == "arch":                                      # 꼭대기에서 겹친 점 하나 뺌
        out.pop(2 + n)
    return out


def window(F, G, u, z, w, h, kind, trim, on, rng, extra=None, accent=None):
    g = glow("#ffd68a", 1.25) if on else glass_mat()
    F.prism(shape(kind, u, z, w, h, 0.06), -0.3, 0.07, g)
    F.ring(shape(kind, u, z, w, h, 0.3), shape(kind, u, z, w, h, 0.0), -0.2, 0.24, trim)
    F.box(u, 0.17, -0.12, 0.17, z + 0.1, z + h - 0.06, trim)
    F.box(u, w - 0.06, -0.16, 0.12, z + h * 0.52, z + h * 0.52 + 0.17, trim)
    if kind == "round":
        return
    F.box(u, w + 1.0, -0.24, 0.5, z - 0.5, z - 0.2, trim)
    if extra == "flower":                                   # 창턱 화분: 굵은 꽃 덩어리
        F.box(u, w + 0.3, 0.08, 0.88, z - 0.26, z + 0.32, accent)
        leaf = M("nw_leaf0", "#5cae5c", 0.9, spec=0.1)
        fl = M("nw_fl%d" % rng.randint(0, 2), "#ffffff", 0.8)
        n = 3
        for i in range(n):
            q = u + (i - (n - 1) / 2) * (w * 0.36)
            F.ball(G, q, 0.48, z + 0.46, 0.42, leaf, 0.85)
            F.ball(G, q + 0.08, 0.72, z + 0.78, 0.24, fl)
    elif extra == "shutter":
        for s in (-1, 1):
            F.box(u + s * (w / 2 + 0.3 + 0.46), 0.8, -0.1, 0.15, z - 0.05, z + h - 0.1, accent)


def init_mats():
    for i, c in enumerate(("#f6c23e", "#f0708a", "#fff6ea")):
        M("nw_fl%d" % i, c, 0.8, spec=0.1)
    for i, c in enumerate(("#5cae5c", "#74c06a", "#4a9a56")):
        M("nw_leaf%d" % i, c, 0.9, spec=0.1)


def icon(F, u, z, o, k, m):
    """글씨 없는 간판 그림: 별·하트·물방울·빵·꽃."""
    if k == 0:
        pts = [((0.62 if i % 2 == 0 else 0.29) * math.sin(math.pi * i / 5), (0.62 if i % 2 == 0 else 0.29) * math.cos(math.pi * i / 5)) for i in range(10)]
    elif k == 1:
        pts = [(0.036 * 16 * math.sin(t) ** 3, 0.036 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) + 0.08) for t in (2 * math.pi * i / 30 for i in range(30))]
    elif k == 2:
        pts = [(0.44 * math.cos(t) * (1.0 if math.sin(t) < 0 else math.cos(t) ** 0 * (1 - math.sin(t)) ** 0.7), 0.44 * math.sin(t) * (1 if math.sin(t) < 0 else 1.7) - 0.14) for t in (2 * math.pi * i / 28 for i in range(28))]
    elif k == 3:
        pts = shape("arch", 0.0, -0.45, 1.0, 0.9)
    else:
        pts = [((0.44 + 0.15 * math.cos(5 * t)) * math.cos(t), (0.44 + 0.15 * math.cos(5 * t)) * math.sin(t)) for t in (2 * math.pi * i / 40 for i in range(40))]
    F.prism([(u + a, z + b) for a, b in pts], o - 0.1, o + 0.12, m)


def shopfront(F, w, pal, rng, on, k):
    """1층 가게: 진열창 + 문 + 굵은 줄무늬 차양 + 그림 간판."""
    wall, trim, acc = pal
    s = 1 if k % 2 else -1
    F.box(0.0, w - 0.5, -0.3, 0.12, 0.0, 0.95, acc)                       # 밑단
    ww = w * 0.48
    wu = -s * (w * 0.5 - ww * 0.5 - 0.95)
    F.prism(shape("rect", wu, 1.35, ww, 2.7, 0.06), -0.36, 0.07, glow("#ffe2a4", 1.1) if on else glass_mat())
    F.ring(shape("rect", wu, 1.35, ww, 2.7, 0.3), shape("rect", wu, 1.35, ww, 2.7), -0.24, 0.26, trim)
    F.box(wu, 0.2, -0.14, 0.18, 1.4, 4.0, trim)
    door(F, s * (w * 0.5 - 2.0), -0.12, trim, acc, 4.12)
    n = max(3, int(round((w - 0.7) / 1.25)))
    if n % 2 == 0:
        n += 1
    sw = (w - 0.7) / n
    pts = [(0.0, 5.45), (0.9, 5.2), (1.6, 4.85), (2.1, 4.4)]
    low = [(o - 0.05, z - 0.2) for o, z in reversed(pts)]
    white = M("nw_awn_w", "#fff6e8", 0.8)
    for i in range(n):
        u0 = -(w - 0.7) / 2 + i * sw
        m = acc if i % 2 == 0 else white
        F.slab([(-0.2, 5.45)] + pts + low + [(-0.2, 5.2)], u0, u0 + sw, m)
        F.prism([(u0 + sw / 2 + sw * 0.49 * math.cos(t), 4.36 + 0.46 * math.sin(t)) for t in (math.pi + math.pi * j / 12 for j in range(13))], 1.96, 2.12, m)
    c = (0.0, 6.35)
    F.prism([(c[0] + 1.0 * math.cos(t), c[1] + 1.0 * math.sin(t)) for t in (2 * math.pi * j / 36 for j in range(36))], -0.2, 0.42, acc)
    F.prism([(c[0] + 0.82 * math.cos(t), c[1] + 0.82 * math.sin(t)) for t in (2 * math.pi * j / 36 for j in range(36))], 0.1, 0.5, white)
    icon(F, c[0], c[1], 0.54, k % 5, acc)


def door(F, u, z, trim, col, h=4.6, w=2.3):
    F.ring(shape("arch", u, z, w, h, 0.34), shape("arch", u, z, w, h), -0.22, 0.36, trim)
    F.prism(shape("arch", u, z, w, h, 0.05), -0.32, 0.17, col)
    F.prism(shape("round", u, z + h * 0.62, 1.0, 1.0, 0.16), -0.1, 0.24, trim)
    F.prism(shape("round", u, z + h * 0.62, 1.0, 1.0), -0.14, 0.3, glass_mat())
    F.prism(shape("round", u + w * 0.33, z + h * 0.36, 0.3, 0.3), 0.0, 0.38, M("nw_brass", "#e8b640", 0.35, spec=0.5))


def top_line(kind, w, h):
    """지붕 선 (왼쪽에서 오른쪽, (u, z)), h 는 벽 높이."""
    a = w / 2
    if kind == "loaf":
        r = min(a * 0.62, 3.2)
        L = [(-a + r - r * math.cos(t), h - r + r * math.sin(t)) for t in (math.pi / 2 * i / 10 for i in range(11))]
        return L + [(-u, z) for u, z in reversed(L)]
    if kind == "arch":
        return [(-a * math.cos(t), h + w * 0.26 * math.sin(t)) for t in (math.pi * i / 22 for i in range(23))]
    if kind == "shed":
        return [(-a, h), (a, h + w * 0.3)]
    if kind == "shedr":
        return [(-a, h + w * 0.3), (a, h)]
    if kind == "gable":
        return [(-a, h), (0.0, h + w * 0.36), (a, h)]
    if kind == "twin":
        return [(-a + w * i / 32, h + w * 0.17 * abs(math.sin(2 * math.pi * i / 32)) ** 0.8) for i in range(33)]
    return [(-a, h), (a, h)]


def _offset(L, q):
    out = []
    for i, p in enumerate(L):
        a, b = L[max(0, i - 1)], L[min(len(L) - 1, i + 1)]
        dx, dz = b[0] - a[0], b[1] - a[1]
        k = math.hypot(dx, dz)
        out.append((p[0] - dz / k * q, p[1] + dx / k * q))
    return out


_SEQ = [0]


def building(B, G, x, y, d, w, dep, h, top, pal, rng, lk, z=0.0, ground="shop", win="arch", sides=(1, 1), k=0, back=False, door_z=0.0, door_u=0.0, extras=True):
    """장난감 같은 도시 건물. (x, y) 앞면 가운데, d 앞 방향, w 폭, dep 깊이, h 벽 높이.
    top: loaf(둥근 어깨) arch(둥근 지붕) shed/shedr(한쪽 경사) twin(물결 두 개) gable(맞배) flat(옥상 정원·물탱크)."""
    _SEQ[0] += 1                                                          # 이웃 건물끼리 처마 끝 면이 같은 평면에 놓이지 않게 조금씩 다르게
    jit = 0.05 * (_SEQ[0] % 5)
    F = Face(B, x, y, d, z)
    wall = M("nw_w_" + pal[0][1:], pal[0], 0.88, spec=0.12)
    trim = M("nw_t_" + pal[1][1:], pal[1], 0.7, spec=0.2)
    acc = M("nw_a_" + pal[2][1:], pal[2], 0.65, spec=0.2)
    L = top_line(top, w, h)
    lit = lk.get("lit", 0.0)
    F.prism([(-w / 2, -0.4), (w / 2, -0.4)] + list(reversed(L)), -dep, 0.0, wall)
    if top == "flat":
        for (u, ww, o0, o1) in ((0.0, w + 0.7, -0.3, 0.3 + jit), (0.0, w + 0.7, -dep - 0.3 - jit, -dep + 0.3)):
            F.box(u, ww, o0, o1, h - 0.5, h + 0.75, acc)
        for s in (-1, 1):
            F.box(s * (w / 2 - 0.02), 0.6, -dep + 0.25, -0.25, h - 0.46, h + 0.69, acc)
        if extras:
            roof_top(F, G, w, dep, h, k, rng, trim, acc)
    else:
        lo, hi = (0.12, 0.55) if top != "twin" else (0.1, 0.45)
        E = list(L)
        if top in ("shed", "shedr", "gable", "twin"):                             # 처마를 조금 내밈
            for i, j in ((0, 1), (-1, -2)):
                ux, uz = L[i][0] - L[j][0], L[i][1] - L[j][1]
                q = 0.35 / math.hypot(ux, uz)
                E[i] = (L[i][0] + ux * q, L[i][1] + uz * q)
        if top == "gable":                                                # 꺾인 곳 두께 맞춤
            c = _offset(E, 1.0)
            s = 1.0 / math.cos(math.atan(0.72))
            up = [c0 for c0 in _offset(E, hi)]
            dn = [c0 for c0 in _offset(E, -lo)]
            up[1], dn[1] = (0.0, E[1][1] + hi * s), (0.0, E[1][1] - lo * s)
        else:
            up, dn = _offset(E, hi), _offset(E, -lo)
        F.ring(up, dn, -dep - 0.3 - jit, 0.5 + jit, acc, closed=False)
        if extras and k % 3 == 1:                                         # 굵은 굴뚝
            u = w * (0.24 if top != "shed" else -0.2)
            zt = max(q for _, q in L)
            F.box(u, 1.3, -dep * 0.62 - 0.65, -dep * 0.62 + 0.65, h - 0.5, zt + 1.9, trim)
            F.box(u, 1.7, -dep * 0.62 - 0.85, -dep * 0.62 + 0.85, zt + 1.75, zt + 2.2, acc)

    def ztop(u):
        for (a, za), (b, zb) in zip(L, L[1:]):
            if a - 1e-6 <= u <= b + 1e-6 and b > a:
                return za + (zb - za) * (u - a) / (b - a)
        return h
    z0 = 1.2
    if ground == "shop":
        shopfront(F, w, (wall, trim, acc), rng, rng.random() < lit * 1.4, k)
        z0 = 8.1
    elif ground == "house":
        z0 = house_front(F, G, w, trim, acc, rng, lit, k, door_z, door_u, win)
    if ground and h > 9:                                                  # 층 띠
        F.box(0.0, w + 0.24, -dep - 0.12, 0.16, z0 - 1.0, z0 - 0.66, trim)
    ww, wh = (2.1, 2.7) if win != "round" else (2.3, 2.3)
    ex = (None, "flower", "shutter")[k % 3]

    def rows(f, span, zfrom, limit, extra):
        n = max(1, int((span - 1.2) // 3.7))
        pitch = (span - 0.4) / n
        zz = zfrom
        while zz + wh + 0.5 < limit(0.0) + 1.5:
            for i in range(n):
                u = (i - (n - 1) / 2) * pitch
                if zz + wh + 0.7 > min(limit(u - ww / 2 - 0.3), limit(u + ww / 2 + 0.3)):
                    continue
                e = extra if (extra != "flower" or (i + int(zz)) % 2 == 0) else None
                window(f, G, u, zz, ww, wh, win, trim, rng.random() < lit, rng, None if extra == "shutter" and pitch < 4.4 else e, acc)
            zz += 4.5
        return zz
    zz = rows(F, w, z0, ztop, ex)
    if ztop(0.0) - zz > 2.9 and top != "twin":                            # 꼭대기 빈 벽에 둥근 다락 창
        window(F, G, 0.0, zz - 0.1, 1.9, 1.9, "round", trim, rng.random() < lit, rng)
    for s, on in zip((-1, 1), sides):                                     # 옆면 창
        if on:
            p = F.P(s * w / 2, -dep / 2, 0.0)
            zs = L[0][1] if s < 0 else L[-1][1]
            rows(Face(B, p[0], p[1], (F.t[0] * s, F.t[1] * s), z), dep, z0 if ground else 1.2, lambda u, zs=zs: zs, None)
    if back:
        p = F.P(0.0, -dep, 0.0)
        rows(Face(B, p[0], p[1], (-d[0], -d[1]), z), w, z0 if ground else 1.2, lambda u: ztop(-u), None)
    return F


def house_front(F, G, w, trim, acc, rng, lit, k, dz, du, win):
    """2층집 1층: 계단 위 문 + 문 위 둥근 차양 + 큰 창."""
    stone = M("nw_step", "#d8cfc2", 0.88, spec=0.15)
    F.box(du, 4.0, -0.3, 1.9, -0.3, dz * 0.5, stone)
    F.box(du, 3.5, -0.34, 1.1, -0.34, dz, stone)
    door(F, du, dz - 0.12, trim, acc, 4.62)
    F.slab([(-0.2, dz + 5.75), (0.7, dz + 5.62), (1.35, dz + 5.2), (1.35, dz + 4.98), (0.65, dz + 5.36), (-0.2, dz + 5.5)], du - 1.9, du + 1.9, acc)
    F.ball(G, du + 1.75, 0.34, dz + 3.7, 0.3, glow("#ffcf7a", 1.7) if lit > 0.1 and k % 2 == 0 else M("nw_bulb", "#fff2d4", 0.4), 1.1)
    for s in (-1, 1):
        a, b = du + s * 2.2, s * w / 2
        if abs(b - a) > 3.3:
            window(F, G, (a + b) / 2, 1.9, 2.3, 2.7, "rect", trim, rng.random() < lit, rng, "flower", acc)
    return dz + 7.3


def roof_top(F, G, w, dep, h, k, rng, trim, acc):
    """평지붕 위: 둥근 물탱크 / 옥상 정원 / 작은 다락."""
    c = F.P(w * 0.18, -dep * 0.5, h)
    if k % 3 == 0:
        r = min(w, dep) * 0.2
        tm = M("nw_tank", "#e9eef0", 0.5)
        for a in range(4):
            q = math.pi / 4 + a * math.pi / 2
            cyl(G, (c[0] + r * 0.62 * math.cos(q), c[1] + r * 0.62 * math.sin(q), c[2] - 0.2), (0, 0, 1), 0.2, 1.5, trim, sides=12)
        loft(G, [oval(c[0], c[1], c[2] + z, q, q, 32) for q, z in ((r * 0.9, 1.1), (r, 1.25), (r, 1.25 + r * 1.3), (r * 0.8, 1.25 + r * 1.75), (r * 0.3, 1.25 + r * 1.95))], tm)
        loft(G, [oval(c[0], c[1], c[2] + z, q, q, 32) for q, z in ((r + 0.1, 1.25 + r * 0.55), (r + 0.14, 1.3 + r * 0.55), (r + 0.14, 1.2 + r * 0.95), (r + 0.1, 1.25 + r * 0.95))], acc)
    elif k % 3 == 1:
        n = max(2, int(w / 2.4))
        for i in range(n):
            tree(G, *F.P((i - (n - 1) / 2) * 2.1, -dep * 0.4, h), 0.55 + 0.12 * (i % 2), i + k)
    else:
        F.box(-w * 0.12, w * 0.42, -dep * 0.75, -dep * 0.28, h - 0.3, h + 3.0, trim)
        F.box(-w * 0.12, w * 0.42 + 0.7, -dep * 0.75 - 0.35, -dep * 0.28 + 0.35, h + 2.9, h + 3.4, acc)


def tree(G, x, y, z, s, k=0, shape_=0):
    """동글동글한 가로수."""
    m = M("nw_leaf%d" % (k % 3), "#5cae5c", 0.9, spec=0.1)
    loft(G, [oval(x, y, z + h * s, r * s, r * s, 16) for r, h in ((0.5, -0.2), (0.38, 0.4), (0.3, 1.4), (0.34, 3.4))], M("nw_bark", "#8a644a", 0.9))
    for dx, dy, dz, r in ((0, 0, 4.9, 1.9), (1.25, 0.3, 4.1, 1.35), (-1.25, 0.2, 4.2, 1.4), (0.1, -1.0, 4.1, 1.35), (0.0, 1.0, 4.3, 1.3), (0.15, 0.1, 6.3, 1.25)):
        ball(G, (x + dx * s, y + dy * s, z + dz * s), r * s, r * s, r * s * 0.95, m, 22, 12)


def bush(G, x, y, z, s, k=0, flowers=True):
    m = M("nw_leaf%d" % (k % 3), "#5cae5c", 0.9, spec=0.1)
    for i, (dx, dy, r) in enumerate(((0, 0, 1.0), (0.8, 0.1, 0.7), (-0.8, 0.05, 0.74))):
        ball(G, (x + dx * s, y + dy * s, z + r * s * 0.55), r * s, r * s, r * s * 0.9, m, 20, 11)
    if flowers:
        for dx, dz in ((-0.62, 1.15), (0.2, 1.38), (0.86, 1.02)):
            for sy in (-1, 1):
                ball(G, (x + dx * s, y + sy * 0.45 * s, z + dz * s), 0.2 * s, 0.2 * s, 0.2 * s, M("nw_fl%d" % (k % 3), "#fff", 0.8), 12, 7)


def pot(G, x, y, z, s, k=0):
    """둥근 화분 + 꽃 덩어리."""
    pm = M("nw_pot%d" % (k % 3), ("#e07a54", "#f2e6cc", "#5a9ab0")[k % 3], 0.6)
    loft(G, [oval(x, y, z + h * s, r * s, r * s, 24) for r, h in ((0.55, -0.04), (0.72, 0.35), (0.82, 1.0), (0.92, 1.05), (0.92, 1.25), (0.7, 1.28))], pm)
    bush(G, x, y, z + 1.1 * s, 0.72 * s, k)


def lamp(G, x, y, on, h=8.6, arms=((0.0, 1.0),)):
    """둥근 등이 달린 굵은 가로등. 등 자리 목록을 돌려줌."""
    pm = M("nw_post", "#35646e", 0.5, spec=0.3)
    loft(G, [oval(x, y, z, r, r, 24) for r, z in ((0.62, -0.05), (0.62, 0.3), (0.4, 0.55), (0.24, 1.1), (0.19, h - 0.3), (0.3, h), (0.05, h + 0.35))], pm)
    out = []
    for ax, ay in arms:
        pts = [(x + ax * q, y + ay * q, z) for q, z in ((0.0, h - 0.9), (0.7, h - 0.35), (1.35, h - 0.4))]
        for a, b in zip(pts, pts[1:]):
            A.capsule(G, a, b, 0.13, pm, 14)
        hx, hy, hz = pts[-1]
        loft(G, [oval(hx, hy, z, r, r, 24) for r, z in ((0.62, hz - 0.28), (0.6, hz - 0.12), (0.2, hz + 0.18), (0.05, hz + 0.2))], pm)
        ball(G, (hx, hy, hz - 0.62), 0.55, 0.55, 0.55, glow("#ffcf7a", 1.7) if on else M("nw_bulb", "#fff2d4", 0.4), 22, 13)
        out.append((hx, hy, hz - 1.5))
    return out


def bunting(name, a, b, sag, phase=0, cols=None):
    """굵은 삼각기 줄. 줄 양 끝을 축으로 통째로 천천히 흔들림 (48프레임 반복)."""
    a, b = Vector(a), Vector(b)
    v = b - a
    L = v.length
    B = SB(name)
    rope = M("nw_rope", "#fff4e0", 0.8)
    zt = lambda q: -4 * sag * q * (1 - q)                     # noqa: E731
    n = 20
    loft(B, [[(L * i / n, 0.09 * math.cos(t), zt(i / n) + 0.09 * math.sin(t)) for t in (2 * math.pi * j / 10 for j in range(10))] for i in range(n + 1)], rope)
    F = Batch(name + "_f")
    cols = cols or ("#f0604e", "#f8c33c", "#3fa6a0", "#fff4e4", "#4a7fd0", "#ee7fa4")
    m = int((L - 0.8) / 1.85)
    for i in range(m):
        q = (i + 0.5) / m
        x, z = L * q, zt(q)
        s = -4 * sag * (1 - 2 * q) / L
        P = [(x - 0.72, z - 0.72 * s), (x + 0.72, z + 0.72 * s), (x + 0.10, z - 1.75), (x - 0.10, z - 1.75)]
        vs, fs = F.parts.setdefault(M("nw_flag%d" % (i % len(cols)) + cols[i % len(cols)][1:], cols[i % len(cols)], 0.8, spec=0.1), ([], []))
        o = len(vs)
        vs += [(p[0], y, p[1]) for y in (-0.06, 0.06) for p in P]
        fs += [tuple(o + j for j in f) for f in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0))]
    obs = B.build() + finish(F.build(), 0.0)
    for ob in obs:
        ob.visible_shadow = False                             # 가는 줄 그림자가 바닥에서 지글거리지 않게
        ob.location = a
        ob.rotation_euler = (0.0, -math.asin(v.z / L), math.atan2(v.y, v.x))
        drive(ob, "rotation_euler", "%.4f*sin(frame*2*pi/48+%.3f)" % (math.radians(5.0), phase), 0)
    return obs


def hills(name, cx, cy, r0, r1, base, amp, color, seed=0.0, z0=-1.0):
    """도시를 둘러싼 먼 언덕 고리 한 장."""
    n, m = 160, 6
    vs, fs = [], []
    for j in range(m + 1):
        t = j / m
        for i in range(n):
            a = 2 * math.pi * i / n
            hh = base + amp * (0.5 * math.sin(3 * a + seed) + 0.32 * math.sin(7 * a + 2.1 * seed) + 0.18 * math.sin(13 * a + seed * 3.7))
            r = r0 + (r1 - r0) * t
            vs.append((cx + r * math.cos(a), cy + r * math.sin(a), z0 + hh * smooth01(t)))
    for j in range(m):
        for i in range(n):
            k = (i + 1) % n
            fs.append((j * n + i, (j + 1) * n + i, (j + 1) * n + k, j * n + k))
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    me.materials.append(M(name, color, 0.95, spec=0.05))
    me.polygons.foreach_set("use_smooth", [True] * len(fs))
    ob = S._link(bpy.data.objects.new(name, me))
    ob.visible_shadow = False
    return ob


def place(obs, x, y, yaw, z=0.0):
    for ob in obs:
        ob.location = (x, y, z)
        ob.rotation_euler = (0.0, 0.0, math.radians(yaw))
    return obs


def stall(x, y, yaw, k):
    """축제 천막 가게 (앞 +y, 폭 6): 물결 천막 + 판매대 + 큼직한 물건. 글씨 없음."""
    col = ("#ee6350", "#3f9fa8", "#f3b233", "#8a72cc")[k % 4]
    cm, wm = M("nw_a_" + col[1:], col, 0.75, spec=0.1), M("nw_awn_w", "#fff6e8", 0.8)
    wood, wood2 = M("nw_wood", "#c99258", 0.8), M("nw_wood2", "#a8733f", 0.8)
    B, G = Batch("nw_stall"), SB("nw_stall_s")
    B.box((0, 0.9, 1.05), (5.6, 1.7, 2.1), wood)
    B.box((0, 0.9, 2.2), (6.0, 2.1, 0.28), wood2)
    n = 7
    for i in range(n):                                        # 판매대 앞 줄무늬 천 + 둥근 단
        u = (i - (n - 1) / 2) * 0.8
        m = cm if i % 2 == 0 else wm
        B.box((u, 1.86, 1.72), (0.8, 0.14, 0.7), m)
        F = Face(B, 0.0, 0.0, (0, 1))
        F.prism([(u + 0.395 * math.cos(t), 1.37 + 0.4 * math.sin(t)) for t in (math.pi + math.pi * j / 10 for j in range(11))], 1.79, 1.93, m)
    for sx in (-1, 1):
        for sy in (-1.5, 2.0):
            cyl(G, (sx * 2.85, sy, -0.05), (0, 0, 1), 0.17, 5.9, wm, sides=16)
    seg = 24                                                  # 천막: 굵은 줄무늬 원뿔형 지붕 (둥근 네모)
    prof = ((3.75, 2.75, 5.45), (3.7, 2.7, 5.75), (2.5, 1.8, 6.6), (1.2, 0.9, 7.7), (0.25, 0.2, 8.6))
    for i in range(seg):
        m = cm if (i // 2) % 2 == 0 else wm
        rows = []
        for rx, ry, z in prof:
            R = oval(0.0, 0.25, z, rx, ry, seg * 4, 3.6)
            rows.append([R[(i * 4 + j) % (seg * 4)] for j in range(5)])
        vs, fs = G.parts.setdefault(m, ([], []))
        o = len(vs)
        for r in rows:
            vs += r
        for a in range(len(rows) - 1):
            for j in range(4):
                fs.append((o + a * 5 + j, o + a * 5 + j + 1, o + a * 5 + j + 6, o + a * 5 + j + 5))
    loft(G, [oval(0.0, 0.25, z, rx, ry, 96, 3.6) for rx, ry, z in ((3.6, 2.6, 5.5), (3.6, 2.6, 5.56))], M("nw_tent_in", "#e8cfa8", 0.9))
    ball(G, (0, 0.25, 8.75), 0.42, 0.42, 0.42, M("nw_brass", "#e8b640", 0.35, spec=0.5), 18, 10)
    if k % 4 == 0:                                            # 과일
        for t, c in ((-1.7, "#ee5a48"), (0.0, "#f7a13a"), (1.7, "#8cc84c")):
            B.box((t, 0.95, 2.6), (1.5, 1.5, 0.6), wood2)
            for i in range(4):
                ball(G, (t - 0.33 + 0.66 * (i % 2), 0.62 + 0.66 * (i // 2), 3.0), 0.36, 0.36, 0.34, M("nw_fr_" + c[1:], c, 0.5), 16, 9)
            ball(G, (t, 0.95, 3.45), 0.36, 0.36, 0.34, M("nw_fr_" + c[1:], c, 0.5), 16, 9)
    elif k % 4 == 1:                                          # 빵
        bm = M("nw_bread", "#e0a052", 0.8)
        for i in range(5):
            ball(G, (-2.2 + 1.1 * i, 1.0, 2.62), 0.5, 0.75, 0.42, bm, 20, 11)
    elif k % 4 == 2:                                          # 꽃 화분
        for i in range(3):
            pot(G, -1.8 + 1.8 * i, 0.95, 2.34, 0.72, i)
    else:                                                     # 단지와 사탕 병
        for i, c in enumerate(("#ee7fa4", "#5cb0d8", "#f8c33c", "#8fd07c")):
            loft(G, [oval(-2.0 + 1.33 * i, 0.95, 2.32 + z, r, r, 24) for r, z in ((0.42, 0.0), (0.52, 0.15), (0.52, 0.95), (0.36, 1.15))], M("nw_jar%d" % i, c, 0.35, spec=0.4))
            loft(G, [oval(-2.0 + 1.33 * i, 0.95, 2.32 + z, r, r, 24) for r, z in ((0.44, 1.12), (0.44, 1.36), (0.1, 1.46))], wood2)
    place(finish(B.build(), 0.05), x, y, yaw)
    place(G.build(), x, y, yaw)


def bench(B, x, y, along="x", c="#f0a24c"):
    """굵은 널 벤치 (앞 +y 또는 안쪽)."""
    w, leg = M("nw_bench_" + c[1:], c, 0.7), M("nw_post", "#35646e", 0.5, spec=0.3)
    sz = (lambda a, b, h: (a, b, h)) if along == "x" else (lambda a, b, h: (b, a, h))
    at = (lambda a, b, h: (x + a, y + b, h)) if along == "x" else (lambda a, b, h: (x + b, y + a, h))
    for s in (-1, 1):
        B.box(at(s * 1.5, 0, 0.62), sz(0.4, 1.2, 1.3), leg)
    for b in (-0.4, 0.4):
        B.box(at(0, b, 1.38), sz(4.2, 0.68, 0.28), w)


def far_city(B, spots, rng, lit=0.0, z=0.0):
    """먼 건물 덩어리 (큰 창 몇 개만)."""
    kinds = ("loaf", "flat", "arch", "shed", "twin")
    g = glow("#ffd68a", 1.1)
    for i, (x, y, w, h, d) in enumerate(spots):
        pal = PAL[(i * 3 + 1) % 8]
        F = Face(B, x, y, d, z)
        L = top_line(kinds[i % 5], w, h)
        R = list(L)
        if kinds[i % 5] in ("flat", "shed", "twin"):                      # 벽과 지붕 끝이 같은 면에 놓이지 않게
            R[0], R[-1] = (L[0][0] - 0.5, L[0][1]), (L[-1][0] + 0.5, L[-1][1])
        F.prism([(-w / 2, -0.4), (w / 2, -0.4)] + list(reversed(L)), -9.0, 0.0, M("nw_w_" + pal[0][1:], pal[0], 0.88, spec=0.12))
        F.ring(_offset(R, 0.7), _offset(R, -0.15), -9.4, 0.6, M("nw_a_" + pal[2][1:], pal[2], 0.65, spec=0.2), closed=False)
        n = max(2, int(w // 5))
        top = h - (5.4 if kinds[i % 5] == "loaf" else 3.2)                  # 위층부터 내려오며 큰 창 두 줄
        for a in range(n):
            for b in range(min(3, int((top - 1.0) // 5.5) + 1)):
                m = g if rng.random() < lit else glass_mat()
                F.box((a - (n - 1) / 2) * w / (n + 0.2), 2.4, -0.3, 0.15, top - 0.8 - b * 5.5, top + 2.2 - b * 5.5, m)


def shadowless(obs):
    for o in obs:
        o.visible_shadow = False


