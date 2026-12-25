# -*- coding: utf-8 -*-
"""36편 "밤마다 한 명이 가짜로 바뀌는 대피소" 세트B(식량 창고·승강기) 공용 부품 + 룩 (engine_ext, 2026-12).
전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음). 벽 글씨 글꼴은 엔진의 Black Han Sans (OFL).

render/ 에 복사해서 setlib/fk_store·fk_lift 가 import 한다. import 되면 LOOKS 에 룩을 등록한다 (22~31편 부품 재사용).
룩: fk_store_full / fk_store_low (뒤에 +dark, +lift, +broken 을 겹쳐 붙일 수 있음) / fk_lift_go
반짝임 방지: 콘크리트 얼룩은 크고 부드럽게 재질 안에서만, 붙는 부품은 0.05 이상 띄우거나 파묻음, 반투명 재질 없음.
"""
import math
import os

import bpy

import gp_kitc as K
import sets as S
from dr_kitb import _Door as Shape
from dr_kitb import drive
from gp_kitb import beam
from hp_kit import light

M, glow, ball, cyl, loft, oval, rbox = K.M, K.glow, K.ball, K.cyl, K.loft, K.oval, K.rbox
SB, Batch, Nodes, capsule, bev, cut, wall_open = K.SB, K.Batch, K.Nodes, K.capsule, K.bev, K.cut, K.wall_open
area, front_fill, cached = K.area, K.front_fill, K.cached
_DOF = ((18.0, 0.0), (10.0, 2.5), (5.5, 5.0))
FONT = os.path.join(S.ROOT, "assets", "fonts", "BlackHanSans-Regular.ttf")
TAU = 2 * math.pi
TR = 0.035                                                              # 글자 사이 조금 더 띄움 (em)


def _in(**k):
    d = dict(sat=1.08, contrast=0.06, bloom=0.34, bloom_threshold=0.92, bloom_size=0.55, haze=None, dof=_DOF, night=True, no_stars=True,
             sun=dict(energy=0.0, elev=50.0, az=0.0, color="#ffffff", angle=3.0),
             sky=[(0.0, "#2a3448"), (1.0, "#1c2436")], clouds=[(0.5, "#2a3448"), (0.75, "#303a50")])
    d.update(k)
    return d


GRADE = (0.002, 0.003, 0.008)
for _n in ("full", "low"):
    S.LOOKS["fk_store_" + _n] = _in(fk=_n, exposure=0.16, lift=GRADE, ambient=dict(color="#a9b9d6", strength=0.56))
S.LOOKS["fk_lift_go"] = _in(fk="go", exposure=0.08, sat=1.0, lift=(0.008, 0.004, 0.0), ambient=dict(color="#e2c4a0", strength=0.6))


def concrete(nm, a, b, c):
    """차가운 콘크리트: 크고 부드러운 얼룩 두 겹."""
    def mk(name):
        n = Nodes(name, 0.95, 0.06)
        return n.done(n.mix(0.4, n.blotch(a, b, 0.16), n.blotch(a, c, 0.07)))
    return cached(nm, mk)


def mats():
    return dict(wall=concrete("fk_wall", "#8593a6", "#76849a", "#93a0b0"), floor=concrete("fk_floor", "#75808f", "#687384", "#838d9a"),
                ceil=concrete("fk_ceil", "#76849a", "#6a778c", "#8390a4"), slab=concrete("fk_slab", "#98a5b6", "#8996a9", "#a5b1c0"),
                trim=M("fk_trim", "#647187", 0.9, spec=0.08), dark=M("fk_dark", "#2f3a4e", 0.95, spec=0.03), iron=M("fk_iron", "#4f6076", 0.55, spec=0.35),
                iron2=M("fk_iron2", "#6d8098", 0.5, spec=0.4), snow=M("fk_snow", "#dfe9f6", 0.95, spec=0.05), wood=M("fk_wood", "#b98a5a", 0.8, spec=0.1),
                wood2=M("fk_wood2", "#96693f", 0.85, spec=0.08), wood3=M("fk_wood3", "#cb9c68", 0.8, spec=0.1), can=M("fk_canm", "#c3cad2", 0.4, spec=0.45),
                orange=M("fk_orange", "#e8893a", 0.7, spec=0.15), cream=M("fk_cream", "#fff1d4", 0.8, spec=0.1),
                brass=M("fk_brass", "#c9a164", 0.45, spec=0.4), brass2=M("fk_brass2", "#a57c48", 0.5, spec=0.35), brass3=M("fk_brass3", "#e3bf80", 0.42, spec=0.45))


def inst(me, x, y, z, yaw=0.0, s=1.0, rx=0.0, ry=0.0):
    ob = S._link(bpy.data.objects.new(me.name, me))
    ob.location, ob.rotation_euler, ob.scale = (x, y, z), (math.radians(rx), math.radians(ry), math.radians(yaw)), (s, s, s)
    return ob


def box(d, x0, x1, y0, y1, z0, z1, m, bevel=0.05):
    d.prism([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], y0, y1, m, bevel)


def disc(d, x, z, r, y0, y1, m, n=30, bevel=0.03):
    d.prism([(x + r * math.cos(TAU * i / n), z + r * math.sin(TAU * i / n)) for i in range(n)], y0, y1, m, bevel)


def crate_mesh(m):
    """통조림 상자 (폭 2.1, 깊이 1.7, 높이 1.8): 널판 앞면, 굵은 모서리, 감빛 띠에 크림색 동그라미. 원점 = 바닥 가운데, 앞 +y."""
    d = Shape()
    box(d, -0.94, 0.94, -0.78, 0.72, 0.05, 1.69, m["wood"], 0.03)
    for i in range(3):
        box(d, -0.98, 0.98, 0.68, 0.79, 0.1 + 0.56 * i, 0.58 + 0.56 * i, m["wood3"] if i % 2 else m["wood"], 0.04)
    for s in (-1, 1):
        box(d, s * 0.9 - 0.15, s * 0.9 + 0.15, 0.6, 0.88, 0.0, 1.8, m["wood2"], 0.05)
        box(d, s * 0.9 - 0.15, s * 0.9 + 0.15, -0.85, -0.6, 0.0, 1.8, m["wood2"], 0.05)
    for z in (0.13, 1.66):
        for s in (-1, 1):
            box(d, s * 0.92 - 0.08, s * 0.92 + 0.08, -0.62, 0.62, z - 0.09, z + 0.09, m["wood2"], 0.04)
    box(d, -0.74, 0.74, 0.7, 0.86, 0.5, 1.3, m["orange"], 0.04)
    disc(d, 0.0, 0.9, 0.29, 0.8, 0.94, m["cream"])
    return d.done("fk_crate")


def can_mesh(m):
    """통조림: 통통한 원통 (반지름 0.45, 높이 1.05), 감빛 띠에 크림색 동그라미 하나, 은회색 뚜껑. 앞 +y."""
    d = Shape()
    d.lathe([(0.0, 0.0), (0.38, 0.0), (0.43, 0.05), (0.43, 0.16), (0.40, 0.18), (0.40, 0.87), (0.43, 0.89), (0.43, 1.0), (0.38, 1.05), (0.35, 0.99), (0.0, 0.99)], 1.0, m["can"], 32)
    d.lathe([(0.0, 0.2), (0.45, 0.2), (0.455, 0.23), (0.455, 0.82), (0.45, 0.85), (0.0, 0.85)], 1.0, m["orange"], 32)
    disc(d, 0.0, 0.525, 0.22, 0.38, 0.51, m["cream"], 26, 0.03)
    return d.done("fk_can")


def chalk():
    """흰 분필: 살짝 고르지 않은 밝기 (크고 부드러운 얼룩만), 어두워도 읽히게 조금 스스로 밝음."""
    def mk(nm):
        n = Nodes(nm, 0.95, 0.03)
        mt = n.done(n.blotch("#f6f8fb", "#d9e2ec", 0.9))
        b = next(x for x in mt.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
        b.inputs["Emission Color"].default_value = (0.86, 0.9, 1.0, 1.0)
        b.inputs["Emission Strength"].default_value = 0.2
        return mt
    return cached("fk_chalk", mk)


def writing(body, x, y, z, size, k=0):
    """벽 글씨 한 줄 (벽에서 0.05 뜬 도톰한 글자). 글자마다 아주 조금씩 기울고 오르내려 손으로 쓴 느낌."""
    from PIL import ImageFont
    f = ImageFont.truetype(FONT, 200)
    w = lambda t: f.getlength(t) / 200.0                                                                     # noqa: E731
    total = w(body) + TR * (len(body) - 1)
    out = []
    for i, ch in enumerate(body):
        if ch == " ":
            continue
        cu = bpy.data.curves.new("fk_ch", "FONT")
        cu.body, cu.size, cu.extrude = ch, size, 0.025
        cu.font = bpy.data.fonts.load(FONT, check_existing=True)
        cu.materials.append(chalk())
        ob = S._link(bpy.data.objects.new("fk_ch", cu))
        u = (w(body[:i]) + TR * i - total / 2) * size * SCALE()
        q = (i * 7 + k * 5) % 5 - 2
        ob.location = (x - u, y + 0.05, z - 0.36 * size + 0.018 * q)
        ob.rotation_euler = (math.radians(90), math.radians(0.9 * ((i * 3 + k) % 3 - 1)), math.radians(180))
        ob.visible_shadow = False
        out.append(ob)
    return out


_SC = {}


def SCALE():
    """블렌더 글자 크기 1 이 글꼴 em 의 몇 배인지 (실제로 재서 맞춤)."""
    if not _SC:
        from PIL import ImageFont
        cu = bpy.data.curves.new("fk_m", "FONT")
        cu.body, cu.font = "밤마다한명이", bpy.data.fonts.load(FONT, check_existing=True)
        ob = S._link(bpy.data.objects.new("fk_m", cu))
        bpy.context.view_layer.update()
        a = ob.dimensions.x
        bpy.data.objects.remove(ob)
        b = ImageFont.truetype(FONT, 200).getbbox("밤마다한명이")
        _SC["s"] = a / ((b[2] - b[0]) / 200.0)
    return _SC["s"]


def crack_mat():
    """금 속 어둠: 빛을 거의 받지 않는 짙은 남색 (옆면이 밝게 떠 보이지 않게)."""
    return cached("fk_crackd", lambda nm: S.mat(nm, "#0d1420", 1.0, emit=0.0, spec=0.0))


def crack(name, pts, w, m, z, up=False, branches=()):
    """천장(또는 판 밑면)의 굵은 금. pts [(x, y)], z 면 높이: 면 아래로 0.05 만 나온 얇은 판이라 떠 보이지 않음."""
    d = Shape()

    def one(P, w0, tail):
        n = len(P)
        L, R = [], []
        for i, (x, y) in enumerate(P):
            a, b = P[max(0, i - 1)], P[min(n - 1, i + 1)]
            dx, dy = b[0] - a[0], b[1] - a[1]
            q = math.hypot(dx, dy)
            t = i / (n - 1)
            h = 0.5 * w0 * ((1 - t) ** 0.7 if tail else math.sin(math.pi * min(0.985, max(0.015, t))) ** 0.55) * (1.0 if i % 2 else 0.72) + 0.015
            L.append((x - dy / q * h, y + dx / q * h))
            R.append((x + dy / q * h, y - dx / q * h))
        d.prism(L + R[::-1], z - 0.05, z + 0.04, crack_mat(), 0.0)
    one(pts, w, False)
    for P, q in branches:
        one(P, q, True)
    me = d.done(name)
    for v in me.vertices:
        c = v.co.copy()
        v.co = (c.x, c.z, c.y)
    me.flip_normals()
    me.update()
    ob = S._link(bpy.data.objects.new(name, me))
    ob.visible_shadow = False
    return ob


def lantern(x, y, z, top, power, col="#ffc978", shadow=True):
    """매달린 노란 등불: 쇠 갓, 통통한 유리알 (불투명하게 빛남), 굵은 줄."""
    m = mats()
    G = SB("fk_lantern")
    loft(G, [oval(x, y, z + h, r, r, 32) for r, h in ((0.86, 0.28), (0.9, 0.34), (0.52, 0.78), (0.24, 0.98), (0.02, 1.02))], m["iron"], True, True)
    capsule(G, (x, y, z + 0.9), (x, y, top), 0.08, m["trim"], 14)
    G.build(shadows=False)
    G = SB("fk_lbulb")
    ball(G, (x, y, z), 0.5, 0.5, 0.56, glow("#ffdf96", 2.0), 32, 18)
    G.build(shadows=False)
    if power:
        light((x, y, z - 0.1), col, power, 0.5, shadow)


def back_fill(color, energy):
    ob = S.sun(energy, 14.0, 180.0, color, 20.0, False)
    ob.data.specular_factor = 0.0
    return ob


def top_key(color, energy, elev=62.0, az=22.0, angle=6.0):
    """인물 발밑 그림자용 위쪽 빛: 이미 놓인 세트 물건은 가리지 않고 나중에 들어오는 인물과 소품만 그림자를 만든다. build() 끝에서 부를 것."""
    ob = S.sun(energy, elev, az, color, angle, True)
    ob.data.specular_factor = 0.0
    col = bpy.data.collections.new("fk_noblock")
    for o in list(bpy.context.scene.objects):
        if o.type in ("MESH", "FONT"):
            col.objects.link(o)
    for c in col.collection_objects:
        c.light_linking.link_state = "EXCLUDE"
    ob.light_linking.blocker_collection = col
    return ob
