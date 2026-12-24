# -*- coding: utf-8 -*-
"""14편 "지구행 마지막 우주선, 좌석은 하나" 공용 부품 (engine_ext, 2026-12). 전부 코드로 직접 모델링 (상업용 OK).

정거장 "하늘섬 7호": 흰 선체 + 주황 띠 + 청록 조명, 둥근 창 밖은 별과 성운. 실존 작품(스타워즈 등)의 모양을 따르지 않은
오리지널 구성 (회색 기계 장식 덩어리·육각 창·X자 날개 같은 것 쓰지 않음: 둥글고 하얀 생활 정거장).
render/ 에 복사해서 setlib/sp_*.py 가 import 한다. import 되면 LOOKS 에 sp_ 룩을 등록한다.

반짝임(깜빡임) 방지 규칙:
- 면이 같은 평면에서 겹치는 곳 없음: 붙이는 부품은 0.04 이상 띄우거나, 아예 몸통 안으로 파묻어 교차시킨다.
- 바닥에 서는 것은 z -0.1 부터 시작해 바닥면과 겹치는 아랫면이 없게 한다.
- 별은 화면에서 2~5px 크기의 부드러운 점 (아주 작은 점은 카메라가 움직일 때 깜빡여서 쓰지 않음), 가는 선·촘촘한 격자 무늬 없음.
"""
import math

import bmesh
import bpy

import sets as S
from sets import Batch

_DOF = ((18.0, 0.0), (10.0, 0.5), (5.5, 1.0))
_SPACE_SKY = [(0.0, "#04050c"), (1.0, "#04050c")]
_SPACE_CL = [(0.5, "#04050c"), (0.75, "#04050c")]

S.LOOKS["sp_day"] = dict(          # 밝은 정거장 실내: 하얀 천장 조명, 청록 띠 조명, 창밖은 별
    exposure=0.1, sat=1.04, contrast=0.06, lift=(0.0, 0.0, 0.0),
    bloom=0.24, bloom_threshold=0.9, bloom_size=0.5, haze=None, dof=_DOF,
    sun=dict(energy=0.0, elev=60.0, az=-30.0, color="#ffffff", angle=0.8, shadow=False),
    ambient=dict(color="#e6eaee", strength=0.5), lights=1.0, sky=_SPACE_SKY, clouds=_SPACE_CL)
S.LOOKS["sp_dark"] = dict(         # 정전: 조명 꺼짐, 붉은 비상등만, 전광판은 켜져 있음
    exposure=0.55, sat=1.0, contrast=0.09, lift=(0.004, 0.0, 0.008),
    bloom=0.34, bloom_threshold=0.85, bloom_size=0.55, haze=None, dof=_DOF,
    sun=dict(energy=0.0, elev=60.0, az=-30.0, color="#ffffff", angle=0.8, shadow=False),
    ambient=dict(color="#3a2a40", strength=0.55), lights=0.25, alarm=True, sky=_SPACE_SKY, clouds=_SPACE_CL)
S.LOOKS["sp_space"] = dict(        # 우주: 옆에서 오는 하얀 별빛(해), 어두운 남색 주변광
    exposure=0.1, sat=1.05, contrast=0.08, lift=(0.0, 0.002, 0.008),
    bloom=0.3, bloom_threshold=0.88, bloom_size=0.55, haze=None, dof=_DOF,
    sun=dict(energy=4.2, elev=22.0, az=-120.0, color="#fff4e6", angle=1.4),
    ambient=dict(color="#34405e", strength=0.4), lights=1.0, sky=_SPACE_SKY, clouds=_SPACE_CL)
S.LOOKS["sp_earth"] = dict(S.LOOKS["sp_space"], earth=True,       # 마지막: 창밖/화면 가득 파란 지구
                           ambient=dict(color="#4a6a9a", strength=0.5))

def M(name, color, rough=0.6):
    """같은 이름 재질은 한 번만 만든다 (Batch 가 재질별로 한 메시)."""
    m = bpy.data.materials.get(name)
    return m if m is not None else S.mat(name, color, rough)


def _cached(name, fn):
    m = bpy.data.materials.get(name)
    return m if m is not None else fn()


def emit_mat(name, color, strength=1.0):
    m = bpy.data.materials.get(name)
    return m if m is not None else S.emit_mat(name, color, strength)


# 색
HULL = "#eeefef"
HULL2 = "#e4e6e8"
TRIM = "#8f99a6"
DARK = "#262b35"
ORANGE = "#ff8a3a"
TEAL = "#4ff0de"
RED = "#ff2a24"


def hull():
    return _cached("sp_hull", lambda: S._noise_mat("sp_hull", HULL, HULL2, scale=6.0, rough=0.62, bump=0.02, detail=2.0))


def hull_dark():
    return _cached("sp_hulld", lambda: S._noise_mat("sp_hulld", "#3a414e", "#424a58", scale=6.0, rough=0.5, bump=0.02, detail=2.0))


def floor_mat():
    return _cached("sp_floor", lambda: S._noise_mat("sp_floor", "#c2c5c8", "#cbcdd0", scale=5.0, rough=0.5, bump=0.01, detail=2.0))


def floor_dark():
    return _cached("sp_floord", lambda: S._noise_mat("sp_floord", "#5a616c", "#626a76", scale=5.0, rough=0.55, bump=0.01, detail=2.0))


def trim():
    return M("sp_trim", TRIM, 0.4)


def dark():
    return M("sp_dark", DARK, 0.45)


def orange():
    return M("sp_orange", ORANGE, 0.5)


def glow(lk, color=TEAL, strength=4.0, off="#2a3a40"):
    """조명 띠: sp_dark(정전) 에서는 꺼진 색."""
    if lk.get("alarm"):
        return M("sp_off_%s" % off.strip("#"), off, 0.4)
    return emit_mat("sp_glow_%s_%d" % (color.strip("#"), int(strength * 10)), color, strength)


def red_lamp(lk):
    return emit_mat("sp_red_on", RED, 6.0) if lk.get("alarm") else M("sp_red_off", "#6a2a2a", 0.4)


# ------------------------------------------------------------------ 기하 도우미 (Batch 에 직접 면 추가)

def _P(o, u, v, n, a, b, t):
    return (o[0] + u[0] * a + v[0] * b + n[0] * t, o[1] + u[1] * a + v[1] * b + n[1] * t,
            o[2] + u[2] * a + v[2] * b + n[2] * t)


def poly_ring(B, outer, inner, o, u, v, n, t0, t1, material, sides=True):
    """구멍 뚫린 판: outer/inner 는 (a,b) 2D 점 목록 (개수 같음). 평면 o + a*u + b*v, 두께 방향 n (t0..t1)."""
    vs, fs = B.parts.setdefault(material, ([], []))
    base, N = len(vs), len(outer)
    for t in (t0, t1):
        for (a, b) in outer:
            vs.append(_P(o, u, v, n, a, b, t))
        for (a, b) in inner:
            vs.append(_P(o, u, v, n, a, b, t))
    fo, fi, bo, bi = base, base + N, base + 2 * N, base + 3 * N
    for k in range(N):
        k2 = (k + 1) % N
        fs.append((fo + k, fo + k2, fi + k2, fi + k))
        fs.append((bo + k, bi + k, bi + k2, bo + k2))
        fs.append((fi + k, fi + k2, bi + k2, bi + k))
        if sides:
            fs.append((fo + k, bo + k, bo + k2, fo + k2))


def prism(B, pts, o, u, v, n, t0, t1, material):
    """볼록 다각형 기둥: pts (a,b) 를 n 방향으로 t0..t1 만큼 밀어냄."""
    vs, fs = B.parts.setdefault(material, ([], []))
    base, N = len(vs), len(pts)
    for t in (t0, t1):
        for (a, b) in pts:
            vs.append(_P(o, u, v, n, a, b, t))
    fs.append(tuple(base + k for k in range(N)))
    fs.append(tuple(base + N + k for k in reversed(range(N))))
    for k in range(N):
        k2 = (k + 1) % N
        fs.append((base + k, base + k2, base + N + k2, base + N + k))


def quad(B, p0, p1, p2, p3, material):
    vs, fs = B.parts.setdefault(material, ([], []))
    o = len(vs)
    vs.extend([p0, p1, p2, p3])
    fs.append((o, o + 1, o + 2, o + 3))


def circle(cx, cy, r, n=48, a0=0.0):
    return [(cx + r * math.cos(a0 + 2 * math.pi * k / n), cy + r * math.sin(a0 + 2 * math.pi * k / n)) for k in range(n)]


def rect_circle(w, h, cx, cy, r, n=48):
    """가운데 (0,0) 크기 w x h 사각형 + 그 안의 원 (cx,cy,r): 같은 개수의 바깥/안쪽 점 (사각 모서리 포함)."""
    angs = {round(2 * math.pi * k / n, 9) for k in range(n)}
    for (x, y) in ((w / 2, h / 2), (-w / 2, h / 2), (-w / 2, -h / 2), (w / 2, -h / 2)):
        angs.add(round(math.atan2(y - cy, x - cx) % (2 * math.pi), 9))
    outer, inner = [], []
    for a in sorted(angs):
        c, s = math.cos(a), math.sin(a)
        ts = []
        if c > 1e-9:
            ts.append((w / 2 - cx) / c)
        if c < -1e-9:
            ts.append((-w / 2 - cx) / c)
        if s > 1e-9:
            ts.append((h / 2 - cy) / s)
        if s < -1e-9:
            ts.append((-h / 2 - cy) / s)
        t = min(ts)
        outer.append((cx + c * t, cy + s * t))
        inner.append((cx + c * r, cy + s * r))
    return outer, inner


def rounded_rect(w, h, cx=0.0, cy=0.0, p=5.0, n=96):
    """둥근 사각 테두리 점 (초타원, sq_pts 와 같은 각도라서 구멍과 짝이 맞음)."""
    return sq_pts(w / 2, h / 2, cx, cy, p, n)


def _sq_t(c, s, a, b, p):
    return (abs(c / a) ** p + abs(s / b) ** p) ** (-1.0 / p)


def sq_pts(a, b, cx=0.0, cy=0.0, p=5.0, n=96):
    """둥근 사각 (초타원 |x/a|^p + |y/b|^p = 1): 가운데에서 같은 각도 n 개의 점."""
    out = []
    for k in range(n):
        ang = 2 * math.pi * (k + 0.5) / n
        c, s = math.cos(ang), math.sin(ang)
        t = _sq_t(c, s, a, b, p)
        out.append((cx + c * t, cy + s * t))
    return out


def rect_sq_hole(w, h, a, b, cx=0.0, cy=0.0, p=5.0, n=96):
    """가운데 (0,0) w x h 사각 판 + (cx,cy) 둘레 둥근 사각 구멍 (반폭 a, 반높이 b): 같은 개수의 바깥/안쪽 점."""
    angs = {round(2 * math.pi * (k + 0.5) / n, 9) for k in range(n)}
    for (x, y) in ((w / 2, h / 2), (-w / 2, h / 2), (-w / 2, -h / 2), (w / 2, -h / 2)):
        angs.add(round(math.atan2(y - cy, x - cx) % (2 * math.pi), 9))
    outer, inner = [], []
    for ang in sorted(angs):
        c, s = math.cos(ang), math.sin(ang)
        ts = []
        if c > 1e-9:
            ts.append((w / 2 - cx) / c)
        if c < -1e-9:
            ts.append((-w / 2 - cx) / c)
        if s > 1e-9:
            ts.append((h / 2 - cy) / s)
        if s < -1e-9:
            ts.append((-h / 2 - cy) / s)
        t = min(ts)
        outer.append((cx + c * t, cy + s * t))
        ti = _sq_t(c, s, a, b, p)
        inner.append((cx + c * ti, cy + s * ti))
    return outer, inner


def window_wall(B, o, u, n, length, height, thick, wins, material, frame_m=None, glass_m=None, ring_w=0.55,
                ring_out=0.35):
    """둥근 창이 뚫린 벽. o: 벽 바깥쪽 아래 끝점, u: 벽 길이 방향, n: 방 안쪽 방향, 위는 +z.
    wins: (창 중심 u, 창 중심 z, 반지름) 목록 (u 순서대로). 벽 면은 t=0(바깥)..thick(안쪽).
    frame_m: 안쪽에 튀어나온 둥근 창틀 (안쪽 반지름이 구멍보다 0.15 작아 면이 겹치지 않음)."""
    v = (0.0, 0.0, 1.0)
    edges = [0.0]
    for i in range(len(wins) - 1):
        edges.append((wins[i][0] + wins[i + 1][0]) / 2)
    edges.append(length)
    for i, (wu, wz, r) in enumerate(wins):
        a0, a1 = edges[i], edges[i + 1]
        cw = a1 - a0
        co = (o[0] + u[0] * (a0 + cw / 2), o[1] + u[1] * (a0 + cw / 2), o[2] + height / 2)
        outer, inner = rect_circle(cw, height, wu - (a0 + cw / 2), wz - height / 2, r)
        poly_ring(B, outer, inner, co, u, v, n, 0.0, thick, material)
        if frame_m is not None:
            cc = (o[0] + u[0] * wu, o[1] + u[1] * wu, o[2] + wz)
            poly_ring(B, circle(0, 0, r + ring_w), circle(0, 0, r - 0.15), cc, u, v, n, thick - 0.2, thick + ring_out,
                      frame_m)
            poly_ring(B, circle(0, 0, r + ring_w), circle(0, 0, r - 0.15), cc, u, v, n, -ring_out, 0.2, frame_m)
        if glass_m is not None:
            cc = (o[0] + u[0] * wu, o[1] + u[1] * wu, o[2] + wz)
            prism(B, circle(0, 0, r - 0.05), cc, u, v, n, thick * 0.45, thick * 0.55, glass_m)


# ------------------------------------------------------------------ 우주 배경

def _nodes_mat(name):
    m = bpy.data.materials.get(name)
    if m is not None:
        return m, None
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m["no_haze"] = True
    nt = m.node_tree
    nt.nodes.clear()
    return m, nt


def _sphere(name, loc, r, mat_, segs=64, rings=32, shadows=False):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=r)
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat_)
    ob = S._link(bpy.data.objects.new(name, me))
    ob.location = loc
    if not shadows:
        ob.visible_shadow = False
    return ob


def star_dome(r=1900.0, seed=0.0, nebula=1.0, neb_cols=("#3a1a5a", "#1a4a6a", "#7a2a5a")):
    """별 하늘 구 (카메라를 둘러쌈): 2~5px 의 부드러운 별 두 층 + 낮은 주파수 성운. 깜빡이는 아주 작은 점 없음."""
    m, nt = _nodes_mat("sp_stars_%d" % int(seed))
    if nt is not None:
        L = nt.links.new
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nrm = nt.nodes.new("ShaderNodeVectorMath")
        nrm.operation = "NORMALIZE"
        L(tc.outputs["Object"], nrm.inputs[0])
        off = nt.nodes.new("ShaderNodeVectorMath")
        off.operation = "ADD"
        L(nrm.outputs[0], off.inputs[0])
        off.inputs[1].default_value = (seed * 3.1, seed * 1.7, seed * 2.3)
        dirv = off.outputs[0]

        def mth(op, a, b=None, c=None):
            nn = nt.nodes.new("ShaderNodeMath")
            nn.operation = op
            for i, x in enumerate((a, b, c)):
                if x is None:
                    continue
                if isinstance(x, (int, float)):
                    nn.inputs[i].default_value = x
                else:
                    L(x, nn.inputs[i])
            return nn.outputs[0]

        def layer(scale, rad, keep, gain):
            vo = nt.nodes.new("ShaderNodeTexVoronoi")
            vo.voronoi_dimensions = "3D"
            vo.inputs["Scale"].default_value = scale
            vo.inputs["Randomness"].default_value = 0.85
            L(dirv, vo.inputs["Vector"])
            mr = nt.nodes.new("ShaderNodeMapRange")
            mr.interpolation_type = "SMOOTHSTEP"
            L(vo.outputs["Distance"], mr.inputs["Value"])
            mr.inputs["From Min"].default_value = rad
            mr.inputs["From Max"].default_value = rad * 0.25
            sc = nt.nodes.new("ShaderNodeSeparateColor")
            L(vo.outputs["Color"], sc.inputs[0])
            k = mth("GREATER_THAN", sc.outputs[0], keep)
            b = mth("MULTIPLY_ADD", sc.outputs[1], gain, gain * 0.35)
            return mth("MULTIPLY", mth("MULTIPLY", mr.outputs["Result"], k), b), sc.outputs[2]

        s1, tint1 = layer(45.0, 0.17, 0.35, 2.6)          # 잔별 (약 2~3px)
        s2, _ = layer(14.0, 0.09, 0.8, 6.0)               # 밝은 별 (약 4~5px)
        stars = mth("ADD", s1, s2)
        # 별 색: 흰색 ~ 옅은 파랑 ~ 옅은 노랑
        tr = nt.nodes.new("ShaderNodeValToRGB")
        els = tr.color_ramp.elements
        els[0].position, els[0].color = 0.0, S.hexcol("#bcd4ff")
        els[1].position, els[1].color = 1.0, S.hexcol("#fff0d8")
        e3 = els.new(0.5)
        e3.color = S.hexcol("#ffffff")
        L(tint1, tr.inputs[0])
        scol = nt.nodes.new("ShaderNodeMix")
        scol.data_type = "RGBA"
        scol.blend_type = "MULTIPLY"
        scol.inputs[0].default_value = 1.0
        L(tr.outputs[0], scol.inputs[6])
        L(stars, scol.inputs[7])
        # 성운: 부드러운 큰 구름 (마스크 x 색 램프)
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.noise_dimensions = "3D"
        nz.inputs["Scale"].default_value = 1.6
        nz.inputs["Detail"].default_value = 5.0
        nz.inputs["Roughness"].default_value = 0.55
        L(dirv, nz.inputs["Vector"])
        mk = nt.nodes.new("ShaderNodeTexNoise")
        mk.noise_dimensions = "3D"
        mk.inputs["Scale"].default_value = 0.55
        mk.inputs["Detail"].default_value = 2.0
        L(dirv, mk.inputs["Vector"])
        mr2 = nt.nodes.new("ShaderNodeMapRange")
        mr2.interpolation_type = "SMOOTHSTEP"
        L(mk.outputs["Fac"], mr2.inputs["Value"])
        mr2.inputs["From Min"].default_value = 0.5
        mr2.inputs["From Max"].default_value = 0.72
        nr = nt.nodes.new("ShaderNodeValToRGB")
        els = nr.color_ramp.elements
        els[0].position, els[0].color = 0.35, S.hexcol(neb_cols[0])
        els[1].position, els[1].color = 0.75, S.hexcol(neb_cols[2])
        e3 = els.new(0.55)
        e3.color = S.hexcol(neb_cols[1])
        L(nz.outputs["Fac"], nr.inputs[0])
        nd = nt.nodes.new("ShaderNodeMapRange")
        L(nz.outputs["Fac"], nd.inputs["Value"])
        nd.inputs["From Min"].default_value = 0.38
        nd.inputs["From Max"].default_value = 0.7
        dens = mth("MULTIPLY", mth("MULTIPLY", nd.outputs["Result"], mr2.outputs["Result"]), nebula * 0.8)
        base = nt.nodes.new("ShaderNodeMix")
        base.data_type = "RGBA"
        L(dens, base.inputs[0])
        base.inputs[6].default_value = S.hexcol("#03040a")
        L(nr.outputs[0], base.inputs[7])
        add = nt.nodes.new("ShaderNodeMix")
        add.data_type = "RGBA"
        add.blend_type = "ADD"
        add.inputs[0].default_value = 1.0
        L(base.outputs[2], add.inputs[6])
        L(scol.outputs[2], add.inputs[7])
        em = nt.nodes.new("ShaderNodeEmission")
        L(add.outputs[2], em.inputs["Color"])
        em.inputs["Strength"].default_value = 1.0
        L(em.outputs[0], out.inputs["Surface"])
    ob = _sphere("sp_stars", (0, 0, 0), r, m, segs=96, rings=48)
    try:
        ob.visible_diffuse = False
        ob.visible_glossy = False
    except Exception:
        pass
    return ob


def _lit_body(name, albedo_socket_fn, light_dir, rim_col=None, rim=0.0):
    """스스로 빛나는 천체 재질: 정해진 빛 방향으로 낮/밤 경계 (해 유무와 상관없이 같은 모양)."""
    m, nt = _nodes_mat(name)
    if nt is None:
        return m
    L = nt.links.new
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    dt = nt.nodes.new("ShaderNodeVectorMath")
    dt.operation = "DOT_PRODUCT"
    L(geo.outputs["Normal"], dt.inputs[0])
    lv = list(light_dir)
    ln = math.sqrt(sum(c * c for c in lv))
    dt.inputs[1].default_value = tuple(c / ln for c in lv)
    sh = nt.nodes.new("ShaderNodeMapRange")
    sh.interpolation_type = "SMOOTHSTEP"
    L(dt.outputs["Value"], sh.inputs["Value"])
    sh.inputs["From Min"].default_value = -0.12
    sh.inputs["From Max"].default_value = 0.5
    sh.inputs["To Min"].default_value = 0.025
    sh.inputs["To Max"].default_value = 1.15
    alb = albedo_socket_fn(nt)
    mul = nt.nodes.new("ShaderNodeMix")
    mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    mul.inputs[0].default_value = 1.0
    L(alb, mul.inputs[6])
    L(sh.outputs["Result"], mul.inputs[7])
    col = mul.outputs[2]
    if rim_col and rim > 0:
        lw = nt.nodes.new("ShaderNodeLayerWeight")
        lw.inputs["Blend"].default_value = 0.35
        rr = nt.nodes.new("ShaderNodeMath")
        rr.operation = "POWER"
        L(lw.outputs["Facing"], rr.inputs[0])
        rr.inputs[1].default_value = 2.5
        r2 = nt.nodes.new("ShaderNodeMath")
        r2.operation = "MULTIPLY"
        L(rr.outputs[0], r2.inputs[0])
        L(sh.outputs["Result"], r2.inputs[1])
        r3 = nt.nodes.new("ShaderNodeMath")
        r3.operation = "MULTIPLY"
        L(r2.outputs[0], r3.inputs[0])
        r3.inputs[1].default_value = rim
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.blend_type = "ADD"
        L(r3.outputs[0], mx.inputs[0])
        L(col, mx.inputs[6])
        mx.inputs[7].default_value = S.hexcol(rim_col)
        col = mx.outputs[2]
    em = nt.nodes.new("ShaderNodeEmission")
    L(col, em.inputs["Color"])
    L(em.outputs[0], out.inputs["Surface"])
    return m


def _halo(name, loc, r, color, light_dir, strength=1.6, power=3.0):
    """대기 빛 테두리: 조금 큰 구, 가장자리만 빛나고 가운데는 투명 (BLENDED 한 겹)."""
    m, nt = _nodes_mat(name)
    if nt is not None:
        L = nt.links.new
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        lw = nt.nodes.new("ShaderNodeLayerWeight")
        lw.inputs["Blend"].default_value = 0.5
        # 가장자리 페이드: facing 이 1(테두리)에서 0 으로 떨어지게 → 둥근 띠
        inv = nt.nodes.new("ShaderNodeMath")
        inv.operation = "SUBTRACT"
        inv.inputs[0].default_value = 1.0
        L(lw.outputs["Facing"], inv.inputs[1])
        a = nt.nodes.new("ShaderNodeMapRange")
        a.interpolation_type = "SMOOTHSTEP"
        L(inv.outputs[0], a.inputs["Value"])
        a.inputs["From Min"].default_value = 0.0
        a.inputs["From Max"].default_value = 0.45
        b = nt.nodes.new("ShaderNodeMath")
        b.operation = "POWER"
        L(lw.outputs["Facing"], b.inputs[0])
        b.inputs[1].default_value = power
        al = nt.nodes.new("ShaderNodeMath")
        al.operation = "MULTIPLY"
        L(a.outputs["Result"], al.inputs[0])
        L(b.outputs[0], al.inputs[1])
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        dt = nt.nodes.new("ShaderNodeVectorMath")
        dt.operation = "DOT_PRODUCT"
        L(geo.outputs["Normal"], dt.inputs[0])
        lv = list(light_dir)
        ln = math.sqrt(sum(c * c for c in lv))
        dt.inputs[1].default_value = tuple(c / ln for c in lv)
        sh = nt.nodes.new("ShaderNodeMapRange")
        sh.interpolation_type = "SMOOTHSTEP"
        L(dt.outputs["Value"], sh.inputs["Value"])
        sh.inputs["From Min"].default_value = -0.35
        sh.inputs["From Max"].default_value = 0.4
        sh.inputs["To Min"].default_value = 0.08
        al2 = nt.nodes.new("ShaderNodeMath")
        al2.operation = "MULTIPLY"
        L(al.outputs[0], al2.inputs[0])
        L(sh.outputs["Result"], al2.inputs[1])
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = S.hexcol(color)
        em.inputs["Strength"].default_value = strength
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mx = nt.nodes.new("ShaderNodeMixShader")
        L(al2.outputs[0], mx.inputs[0])
        L(tr.outputs[0], mx.inputs[1])
        L(em.outputs[0], mx.inputs[2])
        L(mx.outputs[0], out.inputs["Surface"])
        for attr, val in (("surface_render_method", "BLENDED"), ("blend_method", "BLEND"), ("use_backface_culling", True),
                          ("show_transparent_back", False)):
            try:
                setattr(m, attr, val)
            except Exception:
                pass
    return _sphere(name, loc, r, m, segs=96, rings=48)


def earth(loc, r, light_dir=(-0.8, 0.45, 0.35), spin=0.0):
    """파란 지구 (오리지널 대륙 모양: 노이즈로 만든 가상의 대륙 + 구름 + 극지방 얼음 + 대기 빛 테두리)."""
    def alb(nt):
        L = nt.links.new
        tc = nt.nodes.new("ShaderNodeTexCoord")
        rot = nt.nodes.new("ShaderNodeVectorRotate")
        rot.rotation_type = "Z_AXIS"
        rot.inputs["Angle"].default_value = spin
        L(tc.outputs["Object"], rot.inputs["Vector"])
        nrm = nt.nodes.new("ShaderNodeVectorMath")
        nrm.operation = "NORMALIZE"
        L(rot.outputs[0], nrm.inputs[0])
        land = nt.nodes.new("ShaderNodeTexNoise")
        land.noise_dimensions = "3D"
        land.inputs["Scale"].default_value = 1.4
        land.inputs["Detail"].default_value = 6.0
        land.inputs["Roughness"].default_value = 0.55
        L(nrm.outputs[0], land.inputs["Vector"])
        lr = nt.nodes.new("ShaderNodeValToRGB")
        e = lr.color_ramp.elements
        e[0].position, e[0].color = 0.0, S.hexcol("#123c8a")
        e[1].position, e[1].color = 1.0, S.hexcol("#b8a678")
        for p, c in ((0.5, "#1f5fb8"), (0.555, "#2f7fd0"), (0.565, "#4e8a3e"), (0.66, "#5a8a40"), (0.74, "#9a8a5a")):
            x = e.new(p)
            x.color = S.hexcol(c)
        L(land.outputs["Fac"], lr.inputs[0])
        cl = nt.nodes.new("ShaderNodeTexNoise")
        cl.noise_dimensions = "3D"
        cl.inputs["Scale"].default_value = 3.2
        cl.inputs["Detail"].default_value = 4.0
        cl.inputs["Roughness"].default_value = 0.5
        cl.inputs["Distortion"].default_value = 0.6
        L(nrm.outputs[0], cl.inputs["Vector"])
        cm = nt.nodes.new("ShaderNodeMapRange")
        cm.interpolation_type = "SMOOTHSTEP"
        L(cl.outputs["Fac"], cm.inputs["Value"])
        cm.inputs["From Min"].default_value = 0.52
        cm.inputs["From Max"].default_value = 0.7
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        L(nrm.outputs[0], sep.inputs[0])
        ab = nt.nodes.new("ShaderNodeMath")
        ab.operation = "ABSOLUTE"
        L(sep.outputs["Z"], ab.inputs[0])
        ice = nt.nodes.new("ShaderNodeMapRange")
        ice.interpolation_type = "SMOOTHSTEP"
        L(ab.outputs[0], ice.inputs["Value"])
        ice.inputs["From Min"].default_value = 0.86
        ice.inputs["From Max"].default_value = 0.92
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        L(ice.outputs["Result"], mx.inputs[0])
        L(lr.outputs[0], mx.inputs[6])
        mx.inputs[7].default_value = S.hexcol("#eef4fa")
        mx2 = nt.nodes.new("ShaderNodeMix")
        mx2.data_type = "RGBA"
        cmm = nt.nodes.new("ShaderNodeMath")
        cmm.operation = "MULTIPLY"
        L(cm.outputs["Result"], cmm.inputs[0])
        cmm.inputs[1].default_value = 0.85
        L(cmm.outputs[0], mx2.inputs[0])
        L(mx.outputs[2], mx2.inputs[6])
        mx2.inputs[7].default_value = S.hexcol("#f4f8fc")
        return mx2.outputs[2]
    m = _lit_body("sp_earth", alb, light_dir, rim_col="#6ab4ff", rim=0.9)
    ob = _sphere("sp_earth", loc, r, m, segs=128, rings=64)
    halo = _halo("sp_earth_halo", loc, r * 1.035, "#5aa8ff", light_dir, strength=1.8)
    return ob, halo


def planet(loc, r, cols=("#c8784a", "#e8b07a", "#a85a4a", "#f0d0a0"), light_dir=(-0.8, 0.45, 0.35), name="sp_planet",
           band=1.3, tilt=0.25):
    """줄무늬 가스 행성 (부드러운 띠, 가는 줄 없음)."""
    def alb(nt):
        L = nt.links.new
        tc = nt.nodes.new("ShaderNodeTexCoord")
        rot = nt.nodes.new("ShaderNodeVectorRotate")
        rot.rotation_type = "X_AXIS"
        rot.inputs["Angle"].default_value = tilt
        L(tc.outputs["Object"], rot.inputs["Vector"])
        nrm = nt.nodes.new("ShaderNodeVectorMath")
        nrm.operation = "NORMALIZE"
        L(rot.outputs[0], nrm.inputs[0])
        wv = nt.nodes.new("ShaderNodeTexWave")
        wv.wave_type = "BANDS"
        wv.bands_direction = "Z"
        wv.inputs["Scale"].default_value = band
        wv.inputs["Distortion"].default_value = 1.2
        wv.inputs["Detail"].default_value = 1.0
        wv.inputs["Detail Scale"].default_value = 1.0
        L(nrm.outputs[0], wv.inputs["Vector"])
        rp = nt.nodes.new("ShaderNodeValToRGB")
        e = rp.color_ramp.elements
        e[0].position, e[0].color = 0.0, S.hexcol(cols[0])
        e[1].position, e[1].color = 1.0, S.hexcol(cols[3])
        x = e.new(0.35)
        x.color = S.hexcol(cols[1])
        x = e.new(0.7)
        x.color = S.hexcol(cols[2])
        L(wv.outputs["Fac"], rp.inputs[0])
        return rp.outputs[0]
    m = _lit_body(name, alb, light_dir, rim_col=cols[3], rim=0.25)
    return _sphere(name, loc, r, m, segs=96, rings=48)


def moon_body(loc, r, light_dir=(-0.8, 0.45, 0.35), name="sp_moon"):
    def alb(nt):
        L = nt.links.new
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 2.5
        nz.inputs["Detail"].default_value = 4.0
        L(tc.outputs["Object"], nz.inputs["Vector"])
        rp = nt.nodes.new("ShaderNodeValToRGB")
        e = rp.color_ramp.elements
        e[0].position, e[0].color = 0.35, S.hexcol("#7a7c88")
        e[1].position, e[1].color = 0.7, S.hexcol("#c8c8d0")
        L(nz.outputs["Fac"], rp.inputs[0])
        return rp.outputs[0]
    m = _lit_body(name, alb, light_dir)
    return _sphere(name, loc, r, m, segs=64, rings=32)


def asteroid(name, loc, r, seed, mat_=None, rot=(0.0, 0.0, 0.0)):
    """울퉁불퉁한 운석 (찌그러진 이십면체, 매끈한 음영)."""
    import random as _r
    rng = _r.Random(seed)
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r)
    sx, sy, sz = rng.uniform(0.8, 1.25), rng.uniform(0.75, 1.15), rng.uniform(0.65, 1.0)
    for vtx in bm.verts:
        k = 1.0 + rng.uniform(-0.14, 0.14)
        vtx.co.x *= sx * k
        vtx.co.y *= sy * k
        vtx.co.z *= sz * k
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat_ or _cached("sp_rock", lambda: S._noise_mat("sp_rock", "#5e5650", "#6e645c", scale=2.5, rough=0.95, bump=0.3)))
    ob = S._link(bpy.data.objects.new(name, me))
    ob.location = loc
    ob.rotation_euler = rot
    return ob


def sky_dressing(lk, seed=0.0, earth_far=None, planet_at=None, light_dir=(-0.8, 0.45, 0.35)):
    """별 하늘 + (룩이 earth 면) 큰 지구 / 아니면 earth_far 위치의 작은 지구 + 옵션 가스 행성."""
    star_dome(seed=seed)
    if lk.get("earth"):
        earth((60.0, -900.0, -40.0), 420.0, light_dir)
    elif earth_far is not None:
        earth(earth_far[:3], earth_far[3], light_dir)
    if planet_at is not None:
        planet(planet_at[:3], planet_at[3], light_dir=light_dir)


# ------------------------------------------------------------------ 정거장 부품

def column(B, x, y, h, r=0.9, lk=None):
    """하얀 원기둥 + 주황 띠 두 개 + 아래위 받침 (받침은 기둥보다 커서 면이 안 겹침)."""
    B.cone((x, y, -0.1), r, r, h + 0.2, hull(), sides=28)
    for z in (3.0, h - 3.0):
        B.cone((x, y, z), r + 0.08, r + 0.08, 0.6, orange(), sides=28)
    B.cone((x, y, -0.1), r + 0.45, r + 0.3, 0.6, trim(), sides=28)
    B.cone((x, y, h - 0.6), r + 0.3, r + 0.5, 0.7, trim(), sides=28)
    if lk is not None:
        B.cone((x, y, 5.6), r + 0.06, r + 0.06, 0.18, glow(lk), sides=28)


def bench(B, x, y, yaw=0.0, w=4.0):
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def P(lx, ly, lz):
        return (x + lx * c - ly * s, y + lx * s + ly * c, lz)
    B.box(P(0, 0, 1.15), (w, 1.4, 0.3), M("sp_bench", "#f2f4f7", 0.35), yaw)
    B.box(P(0, 0.62, 1.9), (w, 0.25, 1.2), M("sp_bench", "#f2f4f7", 0.35), yaw)
    for lx in (-w / 2 + 0.5, w / 2 - 0.5):
        B.box(P(lx, 0, 0.45), (0.3, 1.0, 1.1), trim(), yaw)


def planter(B, x, y, r=1.4, h=1.2):
    """수경 재배 화분: 흰 화분 + 동그란 초록 덤불 (둥근 잎 덩어리, 가는 잎 없음)."""
    B.cone((x, y, -0.1), r, r * 1.1, h + 0.1, hull(), sides=24)
    B.cone((x, y, h - 0.02), r * 1.12, r * 1.12, 0.2, orange(), sides=24)
    B.cone((x, y, h - 0.1), r * 0.95, r * 0.95, 0.14, M("sp_soil", "#3a2e26", 0.95), sides=24)
    lf = _cached("sp_leaf", lambda: S._noise_mat("sp_leaf", "#3f8a4a", "#4c9a52", scale=4.0, rough=0.8, bump=0.1))
    for (dx, dy, rr, hh) in ((0, 0, 0.9, 1.9), (0.55, 0.3, 0.6, 1.3), (-0.5, -0.35, 0.65, 1.4)):
        B.cone((x + dx, y + dy, h + 0.02), rr * 0.4, rr, hh * 0.5, lf, sides=10)
        B.cone((x + dx, y + dy, h + 0.02 + hh * 0.5 - 0.02), rr, rr * 0.25, hh * 0.5, lf, sides=10)


def o2_tank(B, x, y, h=3.2, r=0.55, lk=None):
    """산소 탱크: 흰 몸통, 청록 띠, 둥근 머리, 은색 밸브."""
    B.cone((x, y, -0.1), r, r, h, hull(), sides=20)
    B.cone((x, y, h - 0.1 - 0.01), r, r * 0.55, 0.5, hull(), sides=20)
    B.cone((x, y, h * 0.55), r + 0.06, r + 0.06, 0.45, M("sp_o2band", "#2fb8b0", 0.45), sides=20)
    B.cone((x, y, h + 0.35), 0.16, 0.16, 0.4, trim(), sides=10)
    B.box((x, y, h + 0.85), (0.6, 0.16, 0.16), trim())


def alarm_lamp(B, x, y, z, nx, ny, lk, lp=None):
    """벽 비상등: 어두운 받침 + 붉은 렌즈 (정전 룩에서만 켜짐). (nx, ny): 벽에서 방 쪽 방향."""
    yaw = math.degrees(math.atan2(ny, nx)) - 90.0
    B.box((x + nx * 0.2, y + ny * 0.2, z), (1.4, 0.5, 0.9), dark(), yaw)
    B.box((x + nx * 0.55, y + ny * 0.55, z), (1.0, 0.4, 0.55), red_lamp(lk), yaw)
    if lp is not None and lk.get("alarm"):
        lp.append((x + nx * 1.4, y + ny * 1.4, z, 260.0))


def shuttle(name, loc, yaw=0.0, s=1.0, engines_on=False):
    """셔틀 "하늘새": 통통한 흰 몸통 + 주황 띠 + 청록 조종창 띠 + 짧은 날개 + 엔진 둘 (오리지널 모양).
    로컬 +y 가 앞(코). 길이 약 26*s. 반환: 오브젝트 목록 (부모 빈 오브젝트 하나 아래)."""
    root = S._link(bpy.data.objects.new(name, None))
    root.location = loc
    root.rotation_euler = (0, 0, math.radians(yaw))
    root.scale = (s, s, s)
    B = Batch(name + "_body")
    hl, og, dk = hull(), orange(), dark()
    gl = M("sp_visor", "#1a5a68", 0.12)
    # 몸통을 세워서 만든 뒤 눕힘 (로컬 z = 앞)
    prof = ((0.0, 3.2), (2.0, 3.9), (8.0, 4.2), (14.0, 4.1), (18.0, 3.6), (21.0, 2.7), (23.0, 1.6), (24.0, 0.6))
    for i in range(len(prof) - 1):
        z0, r0 = prof[i]
        z1, r1 = prof[i + 1]
        B.cone((0, 0, z0), r0, r1, z1 - z0, hl, sides=32)
    B.cone((0, 0, 24.0), 0.6, 0.0, 0.5, hl, sides=32)
    B.cone((0, 0, 9.0), 4.27, 4.27, 1.2, og, sides=32)                    # 주황 띠
    B.cone((0, 0, 18.4), 3.6, 2.95, 2.2, gl, sides=32)                  # 조종창 띠 (몸통보다 살짝 큼)
    B.cone((0, 0, -1.6), 2.6, 3.25, 1.7, dk, sides=32)                    # 뒤 덮개
    eng = []
    for sx in (-1, 1):                                                   # 엔진 둘
        B.cone((sx * 4.6, 0.6, -2.0), 1.5, 1.5, 8.0, hl, sides=20)
        B.cone((sx * 4.6, 0.6, 5.9), 1.5, 0.6, 1.9, hl, sides=20)
        B.cone((sx * 4.6, 0.6, -2.6), 1.15, 1.45, 0.7, dk, sides=20)
        B.cone((sx * 4.6, 0.6, 1.0), 1.56, 1.56, 0.6, og, sides=20)
        eng.append((sx * 4.6, 0.6, -2.7))
    B.cone((0, 0, -2.2), 1.6, 2.0, 0.7, dk, sides=24)                    # 가운데 노즐
    # 짧은 날개 (몸통에 파묻힘)
    for sx in (-1, 1):
        prism(B, [(0.0, 2.0), (sx * 8.5, 4.5), (sx * 9.2, 8.0), (0.0, 12.0)], (0, -0.9, 0), (1, 0, 0), (0, 0, 1),
              (0, 1, 0), 0.0, 0.5, hl)
        prism(B, [(sx * 8.5, 4.5), (sx * 9.25, 4.6), (sx * 9.95, 8.0), (sx * 9.2, 8.0)], (0, -0.95, 0), (1, 0, 0),
              (0, 0, 1), (0, 1, 0), 0.0, 0.6, og)
    obs = B.build()
    G = Batch(name + "_glow")
    nz = emit_mat("sp_engine_on", "#9fe8ff", 8.0) if engines_on else M("sp_engine_off", "#1a1e26", 0.4)
    for (x, y, z) in eng:
        G.cone((x, y, z - 0.05), 1.05, 1.05, 0.1, nz, sides=20)
    G.cone((0, 0, -2.25), 1.5, 1.5, 0.1, nz, sides=24)
    obs += G.build(shadows=False)
    for o in obs:
        o.parent = root
        o.rotation_euler = (math.radians(-90), 0, 0)   # 세워 만든 로컬 z(코) -> 루트의 +y
    return root, obs


def fill_lights(points, color=(0.95, 0.97, 1.0), radius=6.0):
    """그림자 없는 보조광 (x, y, z, energy): 얼굴이 읽히게."""
    for (x, y, z, e) in points:
        L = bpy.data.lights.new("sp_fill", "POINT")
        L.energy = e
        L.color = color
        L.shadow_soft_size = radius
        L.use_shadow = False
        ob = S._link(bpy.data.objects.new("sp_fill", L))
        ob.location = (x, y, z)


def lights(pts, color=(1.0, 1.0, 1.0), radius=1.0, shadow=False):
    import ng_kit as N
    return N.lights(pts, color=color, radius=radius, shadow=shadow)


def text(body, loc, size, color, emit=3.0, yaw=0.0, extrude=0.04):
    import cyber_kit as C
    return C.text(body, loc, size, color, emit=emit, yaw=yaw, extrude=extrude)


# 14편 연출용 룩 변형 (build_clip.py)
S.LOOKS["sp_space_off"] = dict(S.LOOKS["sp_space"], engines_off=True)       # 도킹만 하고 엔진 꺼짐
S.LOOKS["sp_space_rocks"] = dict(S.LOOKS["sp_space"], rocks=True)           # 운석 지대
S.LOOKS["sp_cp_rocks"] = dict(S.LOOKS["sp_space"], rocks=True)              # 조종석 창밖 운석
S.LOOKS["sp_dock_red"] = dict(S.LOOKS["sp_day"], scanner_red=True)          # 탑승 거부: 인식기 빨강
# 정전 장면이 너무 어두워 인물이 안 보이던 것 (14편 시험 렌더): 주변광과 남은 조명을 올림
S.LOOKS["sp_dark"].update(exposure=0.85, lights=0.5, ambient=dict(color="#5a4058", strength=0.95))
