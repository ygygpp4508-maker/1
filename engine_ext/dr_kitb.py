# -*- coding: utf-8 -*-
"""23편 "세상의 모든 문이 뒤섞인 날" 세트B 공용 부품 + 룩 (engine_ext, 2026-12). 전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음).

완전 오리지널. 실제 게임·애니·영화의 장소·문 디자인을 따르지 않음. 글씨 없음.
render/ 에 복사해서 setlib/dr_hub.py, dr_sea.py, dr_cloud.py 가 import 한다. import 되면 LOOKS 에 아래 룩을 등록한다.

룩
- dr_hub_day    문 광장: 파스텔 하늘, 신비롭고 밝게
- dr_hub_dusk   문 광장: 노을 보랏빛, 긴장
- dr_hub_night  문 광장: 깊은 남색 + 문틈에서 새는 금빛, 인물 또렷
- dr_sea_day / dr_sea_sunset  바닷가
- dr_cloud_day  구름 위

움직임은 모두 '프레임 번호' 드라이버(간단한 식)라서 어느 장면에서 몇 프레임을 렌더해도 이어진다 (키프레임 없음).
반짝임 방지: 붙는 부품은 0.04 이상 띄우거나 파묻음, 가는 선·작은 점 무늬·반투명 재질 없음.
"""
import math

import bmesh
import bpy

import cl_kit as C
import sets as S

M, glow, ball, cyl, light, area, loft = C.M, C.glow, C.ball, C.cyl, C.light, C.area, C.loft
Batch, SB, star, Nodes = C.Batch, C.SB, C.star, C._Nodes

_DOF = ((18.0, 0.0), (10.0, 2.5), (5.5, 5.0))

S.LOOKS["dr_hub_day"] = dict(
    exposure=0.0, sat=1.1, contrast=0.05, lift=(0.0, 0.0, 0.004),
    bloom=0.28, bloom_threshold=0.92, bloom_size=0.55,
    haze=dict(color="#fbe6f0", start=60.0, scale=240.0, max=0.97), dof=_DOF,
    sun=dict(energy=2.5, elev=50.0, az=34.0, color="#fff0dc", angle=2.5),
    ambient=dict(color="#c4bff0", strength=0.7), hub="day",
    sky=[(0.0, "#fbe6f0"), (0.1, "#f0d4f0"), (0.28, "#c4c8f6"), (0.6, "#8fc4f2"), (1.0, "#6aa8ec")],
    clouds=[(0.5, "#f2dcf0"), (0.75, "#ffffff")])
S.LOOKS["dr_hub_dusk"] = dict(
    exposure=0.18, sat=1.12, contrast=0.06, lift=(0.008, 0.0, 0.01),
    bloom=0.4, bloom_threshold=0.86, bloom_size=0.6,
    haze=dict(color="#ffb08c", start=60.0, scale=240.0, max=0.97), dof=_DOF,
    sun=dict(energy=2.5, elev=30.0, az=52.0, color="#ffb48a", angle=2.5),
    ambient=dict(color="#9a7cd0", strength=0.78), hub="dusk",
    sky=[(0.0, "#ffb08c"), (0.08, "#f58a92"), (0.24, "#b865b4"), (0.5, "#6c48a4"), (1.0, "#38297a")],
    clouds=[(0.5, "#b0629c"), (0.75, "#ffb49c")])
S.LOOKS["dr_hub_night"] = dict(
    exposure=0.32, sat=1.1, contrast=0.06, lift=(0.0, 0.002, 0.016),
    bloom=0.46, bloom_threshold=0.86, bloom_size=0.6,
    haze=dict(color="#3c4c9c", start=55.0, scale=230.0, max=0.97), dof=_DOF,
    sun=dict(energy=1.8, elev=46.0, az=30.0, color="#ccd8ff", angle=3.0),
    ambient=dict(color="#6474c0", strength=0.78), hub="night", night=True, no_stars=True,
    sky=[(0.0, "#3c4c9c"), (0.12, "#28367e"), (0.4, "#17215c"), (1.0, "#0c1340")],
    clouds=[(0.5, "#24306e"), (0.75, "#34428a")])
S.LOOKS["dr_sea_day"] = dict(
    exposure=0.04, sat=1.1, contrast=0.05, lift=(0.0, 0.0, 0.0),
    bloom=0.26, bloom_threshold=0.92, bloom_size=0.5,
    haze=dict(color="#d2ecf6", start=70.0, scale=260.0, max=0.75), dof=_DOF,
    sun=dict(energy=2.9, elev=52.0, az=34.0, color="#fff2da", angle=2.0),
    ambient=dict(color="#b4cdf0", strength=0.7), sea="day",
    sky=[(0.0, "#dcf2f8"), (0.08, "#b0def6"), (0.3, "#66b4f0"), (0.8, "#3488e0")],
    clouds=[(0.5, "#d8e8f2"), (0.75, "#ffffff")])
S.LOOKS["dr_sea_sunset"] = dict(
    exposure=0.12, sat=1.04, contrast=0.05, lift=(0.004, 0.002, 0.0),
    bloom=0.42, bloom_threshold=0.86, bloom_size=0.62,
    haze=dict(color="#ffc08c", start=70.0, scale=240.0, max=0.7), dof=_DOF,
    sun=dict(energy=2.3, elev=28.0, az=58.0, color="#ffd9b8", angle=2.5),
    ambient=dict(color="#b4a4dc", strength=0.75), sea="sunset",
    sky=[(0.0, "#ffd890"), (0.07, "#ffb274"), (0.22, "#f28482"), (0.5, "#a86cb0"), (1.0, "#54509c")],
    clouds=[(0.5, "#ee9890"), (0.75, "#ffdcb0")])
S.LOOKS["dr_cloud_day"] = dict(
    exposure=-0.04, sat=1.1, contrast=0.05, lift=(0.0, 0.0, 0.0),
    bloom=0.24, bloom_threshold=0.95, bloom_size=0.5,
    haze=dict(color="#dff0fb", start=70.0, scale=230.0, max=0.7), dof=_DOF,
    sun=dict(energy=2.4, elev=46.0, az=40.0, color="#fff0d8", angle=2.5),
    ambient=dict(color="#a8c4f4", strength=0.68),
    sky=[(0.0, "#e2f3fc"), (0.08, "#bfe4fa"), (0.3, "#74bcf4"), (0.8, "#3e92e6")],
    clouds=[(0.5, "#dcebf6"), (0.75, "#ffffff")])


def smooth01(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ 움직임 (프레임 드라이버)
def drive(owner, path, expr, index=-1):
    """owner.path 를 프레임 식으로 움직임. 식에는 frame, sin, cos, pi 와 숫자만 (파이썬 실행 없이 계산되는 간단한 식)."""
    fc = owner.driver_add(path, index) if index >= 0 else owner.driver_add(path)
    fc.driver.type = "SCRIPTED"
    fc.driver.expression = expr
    return fc


# ------------------------------------------------------------------ 구름
def cloud_mats(kind="day"):
    cols = {"day": ("#ffffff", "#f4eefa", "#e9e6f8"), "dusk": ("#f6c0c4", "#e6a0bc", "#c88cc0"),
            "night": ("#6478c0", "#5568b0", "#4658a0"), "sky": ("#ffffff", "#f4f8fe", "#e8f1fc")}[kind]
    return [M("dr_cloud_%s%d" % (kind, i), c, 0.95, spec=0.05) for i, c in enumerate(cols)]


def puff(B, x, y, z, s, mats, rng, n=6, flat=0.6):
    """둥근 덩어리 여럿이 파묻혀 뭉친 폭신한 구름 (한 덩어리는 한 색)."""
    m = mats[rng.randint(0, len(mats) - 1)]
    ball(B, (x, y, z), s * 1.25, s * 1.05, s * flat, m, 28, 14)
    for k in range(n):
        a = 2 * math.pi * (k + rng.uniform(-0.25, 0.25)) / n
        r = s * rng.uniform(0.55, 0.8)
        d = s * rng.uniform(0.85, 1.15)
        ball(B, (x + math.cos(a) * d * 1.25, y + math.sin(a) * d, z + rng.uniform(-0.2, 0.12) * s), r * 1.15, r, r * (flat + 0.12), m, 24, 12)


# ------------------------------------------------------------------ 문
DOOR_COLORS = ("#4a86d8", "#e2574f", "#4faa62", "#f2c13e", "#a9713f", "#f3f0ea", "#ef8a5a", "#38a8a4", "#8b6fd0", "#ee86aa", "#7cc6ea", "#9ccf6a")
FRAME_COLORS = ("#fbf6ec", "#8a5a34", "#e8d2a0", "#5b5f8c")


def _outline(w, z0, h, arched, n=16):
    """문 모양 테두리 점 (x, z), 반시계. arched 면 윗부분이 반원."""
    r = w / 2
    if arched:
        zc = h - r
        return [(-r, z0), (r, z0)] + [(r * math.cos(math.pi * k / n), zc + r * math.sin(math.pi * k / n)) for k in range(n + 1)]
    top = [(r - 2 * r * k / n, h) for k in range(n + 1)]                  # 점 수를 아치와 같게
    return [(-r, z0), (r, z0)] + top


class _Door:
    """부품마다 따로 만든 뒤 (모서리 둥글림, 자리 옮김) 한 메시로 모은다."""

    def __init__(self):
        self.vs, self.fs, self.fm, self.mats = [], [], [], []

    def _add(self, bm, m, xf=None, bevel=0.0):
        if bevel > 0:
            es = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > 0.7]
            bmesh.ops.bevel(bm, geom=es, offset=bevel, segments=3, affect="EDGES", profile=0.5, clamp_overlap=True)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        if m not in self.mats:
            self.mats.append(m)
        bm.verts.index_update()
        o = len(self.vs)
        self.vs += [tuple(xf(v.co) if xf else v.co) for v in bm.verts]
        for f in bm.faces:
            self.fs.append([o + v.index for v in f.verts])
            self.fm.append(self.mats.index(m))
        bm.free()

    def prism(self, pts, y0, y1, m, bevel=0.06, xf=None):
        bm = bmesh.new()
        a = [bm.verts.new((x, y0, z)) for x, z in pts]
        b = [bm.verts.new((x, y1, z)) for x, z in pts]
        n = len(pts)
        bm.faces.new(a)
        bm.faces.new(list(reversed(b)))
        for i in range(n):
            bm.faces.new((a[(i + 1) % n], a[i], b[i], b[(i + 1) % n]))
        self._add(bm, m, xf, bevel)

    def ring(self, outer, inner, y0, y1, m, bevel=0.07):
        bm = bmesh.new()
        V = [[bm.verts.new((x, y, z)) for x, z in pts] for pts, y in ((outer, y0), (outer, y1), (inner, y0), (inner, y1))]
        n = len(outer)
        for i in range(n):
            j = (i + 1) % n
            for q in ((V[0][j], V[0][i], V[1][i], V[1][j]), (V[2][i], V[2][j], V[3][j], V[3][i]),
                      (V[1][j], V[1][i], V[3][i], V[3][j]), (V[0][i], V[0][j], V[2][j], V[2][i])):
                bm.faces.new(q)
        self._add(bm, m, None, bevel)

    def sphere(self, c, r, m, xf=None):
        bm = bmesh.new()
        for v in bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=r)["verts"]:
            v.co = (v.co.x + c[0], v.co.y + c[1], v.co.z + c[2])
        self._add(bm, m, xf)

    def lathe(self, prof, sy, m, seg=28):
        """(반지름, z) 옆모습을 돌린 덩어리 (양 끝 반지름 0). sy: y 납작함."""
        bm = bmesh.new()
        rows = [[bm.verts.new((r * math.cos(2 * math.pi * k / seg), r * sy * math.sin(2 * math.pi * k / seg), z)) for k in range(seg if r else 1)] for r, z in prof]
        for A, B in zip(rows, rows[1:]):
            for k in range(seg):
                j = (k + 1) % seg
                bm.faces.new((A[0], B[k], B[j]) if len(A) == 1 else (A[k], A[j], B[0]) if len(B) == 1 else (A[k], A[j], B[j], B[k]))
        self._add(bm, m)

    def done(self, name):
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.vs, [], self.fs)
        for m in self.mats:
            me.materials.append(m)
        me.polygons.foreach_set("material_index", self.fm)
        me.update()
        return me


def _box_pts(x0, x1, z0, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def door_mesh(name, color, frame, light_mat, arched=False, style=0, ajar=0.0, island=None):
    """배경 문 하나 (물체 하나, 폭 4.4 높이 7.6, 원점 바닥 가운데, 앞 +y). 문짝 둘레 0.2 틈으로 뒤의 빛판이 보임.
    ajar: 열린 각도(도, 앞으로). style 0 판 두 개, 1 둥근 창, 2 가로 띠 세 개. island: 밑에 둥근 돌섬 재질 (떠 있는 문)."""
    D = _Door()
    fm = M("dr_dframe_" + frame[1:], frame, 0.6)
    dm = M("dr_dleaf_" + color[1:], color, 0.55)
    c = S.hexcol(color)
    pm = bpy.data.materials.get("dr_dpan_" + color[1:]) or S.mat("dr_dpan_" + color[1:], tuple(v * 0.72 for v in c[:3]) + (1.0,), 0.55)
    gold = M("dr_dgold", "#e8b23a", 0.35, spec=0.5)
    D.ring(_outline(4.4, 0.0, 7.6, arched), _outline(3.4, 0.24, 7.1, arched), -0.3, 0.3, fm)
    D.prism(_outline(3.7, 0.12, 7.25, arched), -0.22, -0.14, light_mat, bevel=0.0)      # 빛판 (틀 속에 파묻힘)
    D.prism(_outline(3.9, 0.08, 7.35, arched), -0.26, -0.18, fm, bevel=0.0)             # 뒤 막음판
    hx, a = -1.5, math.radians(ajar)

    def xf(v):                                                                        # 경첩(-x 쪽, 앞면)을 축으로 앞으로 열림
        x, y = v.x - hx, v.y - 0.1
        return (hx + x * math.cos(a) - y * math.sin(a), 0.1 + x * math.sin(a) + y * math.cos(a), v.z)
    f = xf if ajar else None
    D.prism(_outline(3.0, 0.44, 6.9, arched), -0.06, 0.12, dm, bevel=0.05, xf=f)
    if style == 2:
        for z in (1.5, 3.3, 5.1):
            D.prism(_box_pts(-1.15, 1.15, z - 0.45, z + 0.45), 0.04, 0.2, pm, bevel=0.05, xf=f)
    else:
        D.prism(_box_pts(-1.05, 1.05, 0.95, 2.95), 0.04, 0.2, pm, bevel=0.05, xf=f)
        if style == 1:
            circ = lambda r: [(r * math.cos(2 * math.pi * k / 24), 4.95 + r * math.sin(2 * math.pi * k / 24)) for k in range(24)]  # noqa: E731
            D.prism(circ(0.98), 0.04, 0.2, fm, bevel=0.04, xf=f)
            D.prism(circ(0.68), 0.1, 0.28, light_mat, bevel=0.03, xf=f)
        else:
            D.prism(_box_pts(-1.05, 1.05, 4.0, 5.6 if arched else 6.2), 0.04, 0.2, pm, bevel=0.05, xf=f)
    D.sphere((1.22, 0.36, 3.45), 0.25, gold, xf=f)
    D.sphere((1.22, 0.16, 3.45), 0.17, gold, xf=f)
    if island:
        D.lathe(((0.0, 0.1), (2.7, 0.1), (2.95, -0.15), (2.95, -0.5), (2.5, -0.85), (1.5, -1.7), (0.6, -2.4), (0.0, -2.6)), 0.8, island)
    me = D.done(name)
    for p in me.polygons:
        p.use_smooth = me.materials[p.material_index] in (gold, island)
    return me


def put_door(name, x, y, z, yaw, s, bob=None, **k):
    """문을 세움. yaw 0 이면 앞이 +y. bob=(폭, 주기 프레임, 위상): 천천히 떠다님."""
    ob = S._link(bpy.data.objects.new(name, door_mesh(name, **k)))
    ob.location, ob.scale = (x, y, z), (s, s, s)
    ob.rotation_euler = (0.0, 0.0, math.radians(yaw))
    if bob:
        drive(ob, "location", "%.4f+%.3f*sin(frame*2*pi/%d+%.3f)" % (z, bob[0], bob[1], bob[2]), 2)
    return ob


# ------------------------------------------------------------------ 땅
def grid_mesh(name, xs, ys, hfn, material, smooth=True):
    """간격이 자유로운 격자 지형 한 장."""
    me = bpy.data.meshes.new(name)
    n = len(xs)
    f = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(len(ys) - 1) for i in range(n - 1)]
    me.from_pydata([(x, y, hfn(x, y)) for y in ys for x in xs], [], f)
    me.materials.append(material)
    for p in me.polygons:
        p.use_smooth = smooth
    return S._link(bpy.data.objects.new(name, me))


def steps(*spans):
    """((시작, 끝, 간격), ...) 를 이어 붙인 좌표 목록."""
    out = []
    for a, b, d in spans:
        n = max(1, int(round((b - a) / d)))
        out += [a + (b - a) * k / n for k in range(n)]
    return out + [spans[-1][1]]


def rock(B, x, y, z, s, material, rng, n=3):
    for k in range(n):
        a = rng.uniform(0, 6.28)
        r = s * rng.uniform(0.6, 1.0)
        C.K.lump(B, (x + math.cos(a) * s * 0.7, y + math.sin(a) * s * 0.6, z), r * 1.15, r, r * rng.uniform(0.7, 0.95), material, rng, 16, 10, 0.06)
