# -*- coding: utf-8 -*-
"""16편 "저주로 고양이가 된 전설의 검사" 고양이 호떡 (전부 직접 모델링, 2026-12, 상업용 OK).

뚱뚱한 회갈색 줄무늬 고양이. 블록풍이지만 둥글둥글(타원체 몸·머리, 세모 귀), 노란 눈, 왼쪽 귀 끝이 살짝 잘린 흉터.
기존 작품(영화·애니·게임)의 고양이 디자인을 따르지 않은 창작 디자인.

kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (cat_creature_install.py).
바닥 z = 0, 앞 = +y (카메라 쪽 기본), 1 스터드 = 캐릭터 키의 약 1/5. 앉은 키 약 1.4 (귀 끝 1.6), 선 길이 약 2.2 (꼬리 빼고 2.0).

자세 (모두 같은 몸·색):
  cat_sit / cat_sit_talk   앉음 / 입 벌림 (말하는 장면은 둘을 번갈아 보이게)
  cat_curl                 동그랗게 말아 잠 (눈 감음)
  cat_stand                네 발로 섬
  cat_leap                 뛰어오르는 자세 (뒷발 끝이 z≈0)
  cat_down                 옆으로 쓰러짐, 눈 찡그림 (바닥 효과 없음)
  cat_wet                  빗속에 엎드려 쓰러진 마른 모습 (털이 처지고 젖은 색, 귀 처짐)
  cat_glow                 앉음 + 은빛 털 + 몸 둘레 은빛 고리
  cat_cursed               앉음 + 검은 저주 띠가 몸을 감음
  cat_shoulder / cat_shoulder_glow   어깨에 올라탄 자세 (배 깔고 엎드림, 앞발·꼬리가 아래로) / 은빛
  curse_ribbon             풀려 날아가는 검은 저주 띠 조각 (41줄)

반짝임(z-fighting) 방지: 부품은 서로 비스듬히 파고들게만 붙이고(같은 방향 평행 면 없음), 귀 안쪽 분홍판처럼
나란한 면은 0.05 띄운다. 줄무늬는 한 메시 안에서 면마다 재질을 바꿔 칠해(덧판 없음) 겹치는 면이 없다.
반투명 재질 없음. 쓰러진 자세에도 바닥에 그림자 얼룩·먼지 고리 같은 효과를 만들지 않는다.
"""
import math

S_CAT = 0.82                                    # 설계 단위 -> 스터드

PAL = {
    "normal": dict(base="#8C7C6B", stripe="#4E4339", belly="#DCCFB8", paw="#E4D9C6", nose="#D98C8C", inner="#D9A0A0",
                   eye="#F2C02E", eye_emit=0.35, emit=0.0),
    "wet": dict(base="#5F5447", stripe="#3A3129", belly="#9C907E", paw="#A89C8A", nose="#B87878", inner="#A87878",
                eye="#D8AC2A", eye_emit=0.2, emit=0.0),
    "glow": dict(base="#DCE5EF", stripe="#9DB0C6", belly="#F4F8FC", paw="#F4F8FC", nose="#E8B8C0", inner="#E8C4CC",
                 eye="#CDEBFF", eye_emit=1.1, emit=0.35, pupil="#3A6A9A"),
}
PUPIL = "#16120F"
MOUTH = "#4A1A1E"
TONGUE = "#E07A8A"
LINE = "#2A221C"
SILVER = "#E6F0FF"
CURSE = "#1A1222"
CURSE_EDGE = "#5A2A8A"


# ------------------------------------------------------------------ 묶음 (부품을 빈 객체 아래로 모아 위치·회전)
class Group:
    """with Group(k, loc, rot): ... 안에서 만든 부품을 새 빈 객체(loc, rot 도) 아래로 옮긴다. 중첩 가능."""

    def __init__(self, k, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0):
        self.k, self.loc, self.rot, self.scale = k, loc, rot, scale

    def __enter__(self):
        self.before = set(o.name for o in self.k.root.children)
        return self

    def __exit__(self, *a):
        import bpy
        new = [o for o in self.k.root.children if o.name not in self.before]
        piv = bpy.data.objects.new(self.k.name + "_grp", None)
        bpy.context.scene.collection.objects.link(piv)
        piv.parent = self.k.root
        piv.location = self.loc
        piv.rotation_euler = tuple(math.radians(v) for v in self.rot)
        piv.scale = (self.scale,) * 3
        for o in new:
            loc = o.location.copy()
            o.parent = piv
            o.location = loc
        self.piv = piv


def _mats(ob, colors, emit=0.0, rough=0.7):
    import proplib
    for c in colors:
        e = emit if isinstance(emit, (int, float)) else emit.get(c, 0.0)
        ob.data.materials.append(proplib._m(c, rough, e))


_FUR = {}


def fur_mat(pal, region):
    """부드러운 털 무늬 재질 (애니메이션 고양이처럼 경계가 매끈한 줄무늬, 면 단위 칠하기 없음).
    Generated 좌표(-1..1 단위 타원체)로 줄무늬·배 크림색을 셰이더에서 그려 블럭/계단 무늬가 생기지 않는다."""
    import bpy
    import sets as S
    key = (id(pal), region)
    if key in _FUR:
        try:
            _FUR[key].name
            return _FUR[key]
        except ReferenceError:
            pass
    m = bpy.data.materials.new("ct_fur_%s_%s" % (pal["base"].strip("#"), region))
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    L = nt.links.new
    b.inputs["Roughness"].default_value = 0.8
    try:
        b.inputs["Specular IOR Level"].default_value = 0.25
    except KeyError:
        pass
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    vm = nt.nodes.new("ShaderNodeVectorMath")
    vm.operation = "MULTIPLY_ADD"
    vm.inputs[1].default_value = (2, 2, 2)
    vm.inputs[2].default_value = (-1, -1, -1)
    L(tc.outputs["Generated"], vm.inputs[0])
    L(vm.outputs[0], sep.inputs[0])
    U, V, W = sep.outputs[0], sep.outputs[1], sep.outputs[2]

    def mth(op, a, b2=None):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation = op
        for i, x in enumerate((a, b2)):
            if x is None:
                continue
            if isinstance(x, (int, float)):
                n.inputs[i].default_value = x
            else:
                L(x, n.inputs[i])
        return n.outputs[0]

    def ss(x, a, b2):                                   # 부드러운 계단 0..1 (a>b 면 반대)
        n = nt.nodes.new("ShaderNodeMapRange")
        n.interpolation_type = "SMOOTHSTEP"
        n.clamp = True
        L(x, n.inputs["Value"])
        n.inputs["From Min"].default_value = a
        n.inputs["From Max"].default_value = b2
        return n.outputs[0]

    def mul(*xs):
        o = xs[0]
        for x in xs[1:]:
            o = mth("MULTIPLY", o, x)
        return o

    def mix(fac, c1, c2):
        n = nt.nodes.new("ShaderNodeMix")
        n.data_type = "RGBA"
        L(fac, n.inputs["Factor"])
        for sock, c in ((n.inputs[6], c1), (n.inputs[7], c2)):
            if isinstance(c, str):
                sock.default_value = S.hexcol(c)
            else:
                L(c, sock)
        return n.outputs[2]

    zero = mth("MULTIPLY", U, 0.0)
    stripe, belly = zero, zero
    if region == "body":
        belly = mth("MAXIMUM", ss(W, -0.3, -0.52), mul(ss(V, 0.42, 0.62), ss(W, 0.35, 0.15)))
        wav = mth("SINE", mth("ADD", mth("MULTIPLY", V, 7.5), mth("MULTIPLY", mth("SINE", mth("MULTIPLY", U, 3.0)), 0.5)))
        stripe = mul(ss(wav, 0.35, 0.6), ss(W, -0.2, 0.05), ss(V, 0.25, -0.05))       # 등·옆구리에만 (가슴엔 없음)
    elif region == "haunch":
        belly = ss(W, -0.45, -0.6)
        stripe = ss(mth("SINE", mth("ADD", mth("MULTIPLY", W, 6.0), mth("MULTIPLY", V, 1.5))), 0.45, 0.65)
    elif region == "head":
        belly = mul(ss(V, 0.45, 0.62), ss(W, 0.02, -0.12))
        fore = mul(ss(W, 0.38, 0.52), ss(V, -0.3, -0.12), ss(mth("ABSOLUTE", U), 0.42, 0.3),
                   ss(mth("SINE", mth("MULTIPLY", U, 11.0)), 0.2, 0.5))
        cheek = mul(ss(mth("ABSOLUTE", U), 0.7, 0.82), ss(W, -0.35, -0.2), ss(V, 0.6, 0.3),
                    ss(mth("SINE", mth("ADD", mth("MULTIPLY", W, 8.0), 1.0)), 0.45, 0.7))
        stripe = fore
    elif region == "belly":
        belly = mth("ADD", zero, 1.0)
    col = mix(belly, mix(stripe, pal["base"], pal["stripe"]), pal["belly"])
    L(col, b.inputs["Base Color"])
    if pal["emit"]:
        L(col, b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = pal["emit"]
    _FUR[key] = m
    return m


def ell(k, c, r, pal, region="body", rot=(0, 0, 0), seg=(40, 22)):
    """털 무늬 타원체 (매끈한 셰이더 무늬). region: body / head / haunch / plain / belly."""
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg[0], v_segments=seg[1], radius=1.0)
    bmesh.ops.scale(bm, vec=r, verts=bm.verts)
    ob = k._ob(bm, pal["base"], c, rot, 0.75, pal["emit"], 0.0, True)
    ob.data.materials[0] = fur_mat(pal, region)
    return ob


def tube(k, pts, r, color, stripe=None, sides=12, flat=1.0, emit=0.0, every=2, twist=0.0, cap=True):
    """점들을 잇는 관 (끝 둥글게). r: 숫자 또는 r(t). stripe 색이 있으면 every 고리마다 줄무늬. flat<1 이면 납작한 띠."""
    import bmesh
    from mathutils import Vector
    P = [Vector(p) for p in pts]
    n = len(P)
    bm = bmesh.new()
    rings = []
    up = Vector((0, 0, 1))
    for i, p in enumerate(P):
        t = (P[min(n - 1, i + 1)] - P[max(0, i - 1)]).normalized()
        a = t.cross(up) if abs(t.dot(up)) < 0.95 else t.cross(Vector((1, 0, 0)))
        a.normalize()
        b = t.cross(a)
        tw = twist * i / max(1, n - 1)
        a, b = a * math.cos(tw) + b * math.sin(tw), b * math.cos(tw) - a * math.sin(tw)
        rr = r(i / (n - 1)) if callable(r) else r
        ring = []
        for j in range(sides):
            ang = 2 * math.pi * j / sides
            ring.append(bm.verts.new(p + a * (math.cos(ang) * rr) + b * (math.sin(ang) * rr * flat)))
        rings.append(ring)
    faces = []
    for i in range(n - 1):
        for j in range(sides):
            f = bm.faces.new((rings[i][j], rings[i + 1][j], rings[i + 1][(j + 1) % sides], rings[i][(j + 1) % sides]))
            if stripe and (i // every) % 2 == 1:
                f.material_index = 1
            faces.append(f)
    if cap:
        for i, sgn in ((0, -1), (n - 1, 1)):
            c = bm.verts.new(P[i] + (P[i] - P[i - sgn if 0 <= i - sgn < n else i]) * 0.0)
            t = (P[min(n - 1, i + 1)] - P[max(0, i - 1)]).normalized() * sgn
            rr = r(i / (n - 1)) if callable(r) else r
            c.co = P[i] + t * rr * 0.8
            for j in range(sides):
                a, b2 = rings[i][j], rings[i][(j + 1) % sides]
                f = bm.faces.new((a, b2, c) if sgn > 0 else (b2, a, c))
                if stripe and ((i // every) % 2 == 1):
                    f.material_index = 1
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = k._ob(bm, color, (0, 0, 0), (0, 0, 0), 0.75, emit, 0.0, True)
    if stripe:
        _mats(ob, [stripe], emit=emit, rough=0.75)
    return ob


def prism(k, pts2d, depth, loc, color, rot=(0, 0, 0), emit=0.0, rough=0.7):
    """x-z 평면 다각형을 y 로 depth 만큼 두께를 준 판 (y 가운데 0)."""
    import bmesh
    bm = bmesh.new()
    f0 = [bm.verts.new((x, -depth / 2, z)) for x, z in pts2d]
    f1 = [bm.verts.new((x, depth / 2, z)) for x, z in pts2d]
    bm.faces.new(f0[::-1])
    bm.faces.new(f1)
    m = len(pts2d)
    for i in range(m):
        bm.faces.new((f0[i], f0[(i + 1) % m], f1[(i + 1) % m], f1[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return k._ob(bm, color, loc, rot, rough, emit, min(0.02, depth * 0.3), False)


# ------------------------------------------------------------------ 머리 (가운데 0, 앞 +y, 반지름 0.5/0.43/0.43)
HR = (0.5, 0.43, 0.43)


def _surf_y(x, z):
    q = 1 - (x / HR[0]) ** 2 - (z / HR[2]) ** 2
    return HR[1] * math.sqrt(max(q, 0.0))


def head(k, pal, eyes="open", talk=False, ears="up", scar=True):
    ell(k, (0, 0, 0), HR, pal, "head")
    # 볼 (통통한 뺨, 크림색 아래쪽만 보임)
    for sx in (-1, 1):
        ell(k, (sx * 0.3, 0.12, -0.18), (0.24, 0.22, 0.18), pal, "plain", seg=(16, 10))
    # 주둥이 두 볼록 + 코
    for sx in (-1, 1):
        x, z = sx * 0.075, -0.12
        ell(k, (x, _surf_y(x, z) - 0.05, z), (0.12, 0.1, 0.095), pal, "belly", seg=(16, 10))
    k.sphere(0.055, (0, _surf_y(0, -0.02) + 0.06, -0.02), pal["nose"], scale=(1.25, 0.8, 0.75), rough=0.4)
    if talk:                                                                # 벌린 입 + 혀
        z = -0.25
        y = _surf_y(0, z)
        k.sphere(0.11, (0, y - 0.01, z), MOUTH, scale=(1.0, 0.75, 0.85), rough=0.6)
        k.sphere(0.06, (0, y + 0.045, z - 0.04), TONGUE, scale=(1.1, 0.7, 0.6), rough=0.5)
    # 눈 (애니메이션 고양이: 크고 둥근 눈, 큰 반사광 + 작은 반사광)
    for sx in (-1, 1):
        x, z = sx * 0.2, 0.08
        y = _surf_y(x, z)
        if eyes in ("open", "glow", "sad", "wide"):
            sc = 1.12 if eyes == "wide" else 1.0
            k.sphere(0.13 * sc, (x, y - 0.045, z), pal["eye"], scale=(1.0, 0.6, 1.12), rough=0.2, emit=pal["eye_emit"])
            k.sphere(0.06 * sc, (x, y + 0.012, z - 0.005), pal.get("pupil", PUPIL), scale=(0.95, 0.5, 1.55), rough=0.15)
            k.sphere(0.034, (x - sx * 0.035, y + 0.04, z + 0.05), "#FFFFFF", scale=(1.0, 0.6, 1.0), rough=0.1, emit=0.6)
            k.sphere(0.016, (x + sx * 0.04, y + 0.035, z - 0.06), "#FFFFFF", scale=(1.0, 0.6, 1.0), rough=0.1, emit=0.6)
            if eyes == "sad":                                               # 처진 눈썹 (매끈한 선)
                _arc(k, x, z + 0.19, 0.1, sx * 0.05, 0.0)
        elif eyes == "closed":                                              # 잠: 아래로 굽은 선 ‿
            _arc(k, x, z - 0.01, 0.13, 0.0, -0.05)
        elif eyes == "squint":                                              # 찡그림 > <
            _vee(k, x, z, sx)
    # 귀 (밑이 넓고 두툼한 세모 귀, 밑동이 머리 속으로 파묻혀 자연스럽게 이어짐. 안쪽 분홍은 앞면 기울기를 따라 살짝 앞)
    for sx in (-1, 1):
        if ears == "up":
            rot = (-6, sx * -22, 0)
            pos = (sx * 0.27, -0.03, 0.22)
        elif ears == "flat":
            rot = (-38, sx * -45, 0)
            pos = (sx * 0.29, -0.05, 0.2)
        else:                                                               # droop: 옆으로 처짐
            rot = (-12, sx * -58, 0)
            pos = (sx * 0.31, -0.04, 0.2)
        with Group(k, pos, rot):
            _ear(k, 0.23, 0.4, 0.24, (0, 0, 0), pal["base"], pal["emit"])
            _ear(k, 0.15, 0.29, 0.06, (0, 0.1, 0.08), pal["inner"], 0.0, rot=(17.4, 0, 0))


def _ear(k, w, h, d, loc, color, emit, rot=(0, 0, 0)):
    """둥근 세모 귀: 밑변 반폭 w, 높이 h, 두께 d (원뿔을 납작하게)."""
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=20, radius1=1.0, radius2=0.06, depth=1.0)
    bmesh.ops.scale(bm, vec=(w, d / 2, h), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(0, 0, h / 2), verts=bm.verts)
    return k._ob(bm, color, loc, rot, 0.75, emit, 0.0, True)


def _arc(k, x, z, w, tilt, bend):
    """얼굴 표면 위 매끈한 선 (닫힌 눈·눈썹). bend<0 이면 아래로 굽음."""
    pts = []
    for i in range(9):
        t = i / 8 * 2 - 1
        xx = x + t * w / 2
        zz = z + tilt * t + bend * (1 - t * t)
        pts.append((xx, _surf_y(xx, zz) + 0.012, zz))
    tube(k, pts, 0.02, LINE, sides=8, cap=True)


def _vee(k, x, z, sx):
    """찡그린 눈 > < (끝이 둥근 매끈한 선 두 개)."""
    for j in (-1, 1):
        pts = []
        for i in range(6):
            t = i / 5
            xx = x - sx * 0.07 + sx * 0.14 * t
            zz = z + j * 0.055 * (1 - t)
            pts.append((xx, _surf_y(xx, zz) + 0.012, zz))
        tube(k, pts, 0.02, LINE, sides=8, cap=True)


def leg(k, pal, base, L=0.54, r=0.15, rot=(0, 0, 0)):
    """base(어깨/엉덩이)에서 아래로 L, 끝에 크림색 발."""
    with Group(k, base, rot):
        tube(k, [(0, 0, 0), (0, 0, -L * 0.5), (0, 0, -L + 0.05)], r, pal["base"], sides=14, emit=pal["emit"])
        k.sphere(0.12, (0, 0.05, -L + 0.0), pal["paw"], scale=(1.4, 1.75, 0.82), rough=0.7, emit=pal["emit"])


def tail(k, pal, pts, r0=0.13, r1=0.09):
    from mathutils import Vector
    import math as _m
    P = [Vector(p) for p in pts]
    dense = []
    for i in range(len(P) - 1):                                             # 부드럽게 (Catmull-Rom)
        p0, p1, p2, p3 = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for s in range(6):
            t = s / 6
            dense.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                                + (-p0 + 3 * p1 - 3 * p2 + p3) * t * t * t))
    dense.append(P[-1])
    tube(k, [tuple(p) for p in dense], lambda t: r0 + (r1 - r0) * t, pal["base"], stripe=pal["stripe"], sides=14,
         emit=pal["emit"], every=3)


# ------------------------------------------------------------------ 자세
def _finish(k, rot=(0, 0, 0), loc=(0, 0, 0)):
    """설계 단위로 만든 부품 전부를 S_CAT 배로 줄이고 (회전 후) 위치 맞춤."""
    import bpy
    kids = list(k.root.children)
    piv = bpy.data.objects.new(k.name + "_cat", None)
    bpy.context.scene.collection.objects.link(piv)
    piv.parent = k.root
    piv.scale = (S_CAT,) * 3
    piv.rotation_euler = tuple(math.radians(v) for v in rot)
    piv.location = tuple(v * S_CAT for v in loc)
    for o in kids:
        l = o.location.copy()
        o.parent = piv
        o.location = l
    _smooth_all(k.root)


def _smooth_all(root):
    """모든 부품 매끈하게: 부드러운 음영 + 서브디비전 (블럭·각진 면 없음)."""
    stack = list(root.children)
    while stack:
        o = stack.pop()
        stack.extend(o.children)
        if o.type != "MESH":
            continue
        for p in o.data.polygons:
            p.use_smooth = True
        for md in list(o.modifiers):
            if md.type == "BEVEL":
                o.modifiers.remove(md)
        md = o.modifiers.new("smooth", "SUBSURF")
        md.levels = 1
        md.render_levels = 2


def _sit_body(k, pal, eyes="open", talk=False, tail_on=True):
    ell(k, (0, -0.1, 0.6), (0.64, 0.6, 0.6), pal, "body", rot=(-12, 0, 0))
    for sx in (-1, 1):
        ell(k, (sx * 0.38, -0.2, 0.32), (0.32, 0.5, 0.3), pal, "haunch", seg=(18, 12))
        k.sphere(0.12, (sx * 0.4, 0.28, 0.08), pal["paw"], scale=(1.3, 1.9, 0.68), rough=0.7, emit=pal["emit"])   # 뒷발
        leg(k, pal, (sx * 0.24, 0.32, 0.72), L=0.64, r=0.14)
    with Group(k, (0, 0.2, 1.25), (4, 0, 0)):
        head(k, pal, eyes=eyes, talk=talk)
    if tail_on:
        tail(k, pal, [(0.25, -0.62, 0.2), (0.62, -0.42, 0.125), (0.8, 0.0, 0.125), (0.66, 0.45, 0.125),
                      (0.3, 0.66, 0.125)], r0=0.12, r1=0.1)


def cat_sit(k):
    _sit_body(k, PAL["normal"])
    _finish(k)


def cat_sit_talk(k):
    _sit_body(k, PAL["normal"], talk=True)
    _finish(k)


def _stand(k, pal, eyes="open", talk=False, tail_pts=None, legs=None, ears="up", head_rot=(0, 0, 0)):
    ell(k, (0, 0, 0.85), (0.62, 1.0, 0.55), pal, "body")
    legs = legs or {}
    for sx in (-1, 1):
        leg(k, pal, (sx * 0.32, 0.62, 0.62), rot=legs.get("front", (0, 0, 0)))
        leg(k, pal, (sx * 0.32, -0.6, 0.62), rot=legs.get("back", (0, 0, 0)))
    with Group(k, (0, 1.02, 1.25), head_rot):
        head(k, pal, eyes=eyes, talk=talk, ears=ears)
    tail(k, pal, tail_pts or [(0, -0.92, 0.98), (0, -1.22, 1.15), (0, -1.36, 1.5), (0, -1.28, 1.8), (0, -1.12, 1.92)])


def cat_stand(k):
    _stand(k, PAL["normal"])
    _finish(k)


def cat_leap(k):
    _stand(k, PAL["normal"], eyes="wide", legs=dict(front=(72, 0, 0), back=(-68, 0, 0)),
           tail_pts=[(0, -0.92, 0.95), (0, -1.35, 1.0), (0, -1.75, 1.1), (0, -2.1, 1.28)], ears="flat", head_rot=(-12, 0, 0))
    _finish(k, rot=(20, 0, 0), loc=(0, 0, 0.02))


def cat_down(k):
    _stand(k, PAL["normal"], eyes="squint", legs=dict(front=(18, 0, 0), back=(-14, 0, 0)), ears="flat",
           tail_pts=[(0, -0.92, 0.85), (0, -1.35, 0.78), (0, -1.75, 0.66), (0, -2.05, 0.6)])
    _finish(k, rot=(0, 90, 0), loc=(-0.85, 0, 0.63))      # 오른쪽 옆구리(+x)가 바닥. 바닥 효과 없음.


def cat_curl(k):
    pal = PAL["normal"]
    ell(k, (0, 0, 0.42), (0.8, 0.72, 0.42), pal, "body")
    for sx in (-1, 1):
        k.sphere(0.12, (sx * 0.24, 0.66, 0.1), pal["paw"], scale=(1.3, 1.5, 0.8), rough=0.7)
    with Group(k, (0.12, 0.58, 0.47), (-14, 0, 18)):
        head(k, pal, eyes="closed", ears="up")
    tail(k, pal, [(-0.55, -0.55, 0.16), (-0.86, -0.05, 0.12), (-0.7, 0.5, 0.12), (-0.3, 0.86, 0.12), (0.2, 0.9, 0.12)],
         r0=0.12, r1=0.1)
    _finish(k)


def cat_wet(k):
    pal = PAL["wet"]
    ell(k, (0, 0, 0.4), (0.5, 0.95, 0.38), pal, "body")                    # 마른 몸 (털이 처짐)
    for sx in (-1, 1):
        leg(k, pal, (sx * 0.3, 0.62, 0.17), L=0.5, r=0.12, rot=(-84, 0, sx * -8))        # 앞발 앞으로 뻗음
        leg(k, pal, (sx * 0.34, -0.62, 0.17), L=0.46, r=0.12, rot=(84, 0, sx * 14))       # 뒷발 뒤로
        for j in range(4):                                                  # 처진 털 뭉치 (아래로 뾰족)
            y = -0.55 + j * 0.36
            k.cyl(0.07, 0.2, (sx * 0.43, y, 0.2), pal["base"], rot=(0, sx * -25, 0), r2=0.0, sides=8, bevel=0.0)
    with Group(k, (0, 1.02, 0.4), (-8, 0, 0), scale=0.92):
        head(k, pal, eyes="sad", ears="droop")
        for sx in (-1, 0, 1):
            k.cyl(0.05, 0.16, (sx * 0.15, 0.25, -0.38), pal["belly"], r2=0.0, rot=(180, 0, 0), sides=8, bevel=0.0)
    tail(k, pal, [(0, -0.92, 0.32), (0.08, -1.35, 0.11), (0.2, -1.8, 0.1), (0.3, -2.1, 0.1)], r0=0.1, r1=0.07)
    _finish(k)


def _rings(k, c, specs, color=SILVER, emit=1.8):
    for R, rot in specs:
        k.torus(R, 0.045, c, color, rot=rot, seg=48, ring=8, rough=0.3, emit=emit)


def _sparks(k, pts, color=SILVER, emit=2.0, r=0.07):
    for p in pts:
        k.sphere(r, p, color, scale=(0.5, 0.5, 1.6), emit=emit, rough=0.3)
        k.sphere(r, p, color, scale=(1.6, 0.5, 0.5), emit=emit, rough=0.3)


def cat_glow(k):
    _sit_body(k, PAL["glow"], eyes="glow")
    _rings(k, (0, -0.05, 0.75), [(1.08, (14, 0, 0)), (1.18, (-10, 22, 0)), (1.0, (6, -24, 0))])
    _sparks(k, [(-0.95, 0.3, 1.5), (0.9, -0.2, 1.7), (0.7, 0.6, 0.3), (-0.8, -0.5, 0.5), (0.2, -0.7, 1.9)])
    _finish(k)


def cat_cursed(k):
    pal = PAL["normal"]
    _sit_body(k, pal, eyes="squint")
    # 검은 저주 띠: 몸을 비스듬히 두 번 감은 납작한 띠 (몸 표면에서 0.08 이상 밖)
    for ph, z0, z1, R in ((0.0, 0.15, 1.15, 0.92), (math.pi, 0.35, 1.0, 1.0)):
        pts = []
        for i in range(40):
            t = i / 39
            a = ph + t * 2.4 * math.pi
            z = z0 + (z1 - z0) * t
            pts.append((math.cos(a) * R, math.sin(a) * R * 0.92 - 0.05, z + 0.08 * math.sin(a * 2)))
        tube(k, pts, 0.11, CURSE, sides=10, flat=0.28, emit=0.0, cap=True)
    # 머리 앞 고리 하나 (목)
    k.torus(0.56, 0.06, (0, 0.06, 1.02), CURSE, rot=(12, 0, 0), seg=40, ring=8, rough=0.6)
    _sparks(k, [(-0.9, 0.2, 1.3), (0.95, -0.3, 0.9), (0.4, 0.8, 1.6)], color=CURSE_EDGE, emit=1.2, r=0.06)
    _finish(k)


def curse_ribbon(k):
    """풀려 날아가는 저주 띠 조각들 (위로·밖으로 흩어짐). 원점 근처 지름 약 3."""
    import random
    rnd = random.Random(16)
    for i in range(7):
        a = 2 * math.pi * i / 7 + rnd.uniform(-0.3, 0.3)
        r0 = rnd.uniform(0.3, 0.8)
        z0 = rnd.uniform(0.4, 1.8)
        pts = []
        for j in range(14):
            t = j / 13
            rr = r0 + t * 0.9
            pts.append((math.cos(a + t * 0.9) * rr, math.sin(a + t * 0.9) * rr, z0 + t * 0.7 + 0.12 * math.sin(t * 9 + i)))
        tube(k, pts, lambda t: 0.1 * (1 - 0.65 * t), CURSE, sides=10, flat=0.3, cap=True, twist=1.2)
    _sparks(k, [(rnd.uniform(-1.4, 1.4), rnd.uniform(-1.4, 1.4), rnd.uniform(0.3, 2.6)) for _ in range(8)],
            color=CURSE_EDGE, emit=1.4, r=0.06)
    _finish(k)


def _shoulder(k, pal, eyes="open"):
    ell(k, (0, 0, 0.36), (0.55, 0.85, 0.38), pal, "body")
    for sx in (-1, 1):
        leg(k, pal, (sx * 0.3, 0.55, 0.22), L=0.42, r=0.12, rot=(8, 0, 0))          # 앞발이 어깨 앞으로 늘어짐
        k.sphere(0.12, (sx * 0.38, -0.5, 0.06), pal["paw"], scale=(1.2, 1.6, 0.7), rough=0.7, emit=pal["emit"])
    with Group(k, (0, 0.86, 0.66), (6, 0, 0)):
        head(k, pal, eyes=eyes)
    tail(k, pal, [(0, -0.8, 0.32), (0.02, -1.02, 0.05), (0.05, -1.04, -0.4), (0.1, -0.95, -0.8)], r0=0.12, r1=0.09)


def cat_shoulder(k):
    _shoulder(k, PAL["normal"])
    _finish(k)


def cat_shoulder_glow(k):
    _shoulder(k, PAL["glow"], eyes="glow")
    _rings(k, (0, 0, 0.4), [(1.05, (8, 0, 0)), (0.98, (-6, 18, 0))])
    _sparks(k, [(-0.8, 0.4, 1.0), (0.85, -0.3, 1.2), (0.3, 0.9, 1.3)])
    _finish(k)


NAMES = ("cat_sit cat_sit_talk cat_curl cat_stand cat_leap cat_down cat_wet cat_glow cat_cursed curse_ribbon "
         "cat_shoulder cat_shoulder_glow").split()
BUILDERS = {n: globals()[n] for n in NAMES}
_s = S_CAT
SIZES = {
    "cat_sit": dict(size=(1.4 * _s, 1.6 * _s, 2.0 * _s)),
    "cat_sit_talk": dict(size=(1.4 * _s, 1.6 * _s, 2.0 * _s)),
    "cat_curl": dict(size=(1.8 * _s, 1.9 * _s, 1.1 * _s)),
    "cat_stand": dict(size=(1.3 * _s, 3.5 * _s, 2.0 * _s)),
    "cat_leap": dict(size=(1.3 * _s, 4.0 * _s, 2.4 * _s)),
    "cat_down": dict(size=(2.0 * _s, 3.6 * _s, 1.3 * _s)),
    "cat_wet": dict(size=(1.3 * _s, 3.8 * _s, 1.1 * _s)),
    "cat_glow": dict(size=(2.4 * _s, 2.4 * _s, 2.2 * _s)),
    "cat_cursed": dict(size=(2.1 * _s, 2.1 * _s, 2.0 * _s)),
    "curse_ribbon": dict(size=(3.4 * _s, 3.4 * _s, 3.4 * _s)),
    "cat_shoulder": dict(size=(1.2 * _s, 2.6 * _s, 1.6 * _s)),
    "cat_shoulder_glow": dict(size=(2.2 * _s, 2.6 * _s, 1.8 * _s)),
}
