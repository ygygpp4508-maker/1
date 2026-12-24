# -*- coding: utf-8 -*-
"""8편 "키가 친구 수만큼 자라는 학교" 공통 부품 (한빛중학교). 전부 코드로 직접 모델링한 자체 제작 (상업용 OK).

코르소 요청: 지형지물 디테일 위주. -> 상자마다 작은 베벨(모서리 하이라이트), 창틀·창살·문손잡이·몰딩 같은 작은 부품,
절차적 재질(보도블록 줄눈, 흙 운동장 얼룩, 리놀륨 광택, 콘크리트 얼룩), 한글 간판.
render/ 에 복사해서 setlib/hb_*.py 가 불러 쓴다. 1 스터드 = 캐릭터 키의 약 1/5 (약 32cm).
"""
import math
import random

import bpy
from mathutils import Vector, noise

import sand_kit as K
import sets as S
from sets import Batch, emit_mat, mat

FONT = K.FONT


def bev(obs, w=0.05, seg=2):
    for ob in obs if isinstance(obs, (list, tuple)) else [obs]:
        md = ob.modifiers.new("bev", "BEVEL")
        md.width = w
        md.segments = seg
        md.limit_method = "ANGLE"
        try:
            md.harden_normals = False
        except Exception:
            pass
    return obs


def build(B, w=0.05):
    return bev(B.build(), w)


# ------------------------------------------------------------------ materials
def tile_mat(name, c1, c2, grout, tile=(2.0, 1.0), rough=0.6, bump=0.25, jitter=0.12):
    """보도블록 / 바닥 타일: 벽돌 텍스처로 줄눈 + 블록마다 색 변화 + 얼룩."""
    m, nt, b = K._principled(name, rough)
    co = K._coord(nt)
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Brick Width"].default_value = tile[0]
    br.inputs["Row Height"].default_value = tile[1]
    br.inputs["Mortar Size"].default_value = 0.04
    br.inputs["Color1"].default_value = S.hexcol(c1)
    br.inputs["Color2"].default_value = S.hexcol(c2)
    br.inputs["Mortar"].default_value = S.hexcol(grout)
    br.offset = 0.5
    nt.links.new(co, br.inputs["Vector"])
    dirt = K._noise(nt, co, 0.15, 4.0)
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.blend_type = "MULTIPLY"
    mx.inputs[0].default_value = jitter * 2
    nt.links.new(br.outputs["Color"], mx.inputs[6])
    nt.links.new(K._ramp(nt, dirt, [(0.3, "#b8b4ae"), (0.7, "#ffffff")]), mx.inputs[7])
    nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    K._bump(nt, b, br.outputs["Fac"], bump, 0.03)
    return m


def floor_mat(name="hb_floor", c1="#d9d2c3", c2="#cfc7b6"):
    """복도/급식실 리놀륨: 큰 타일 + 반질반질 (거칠기 낮게)."""
    return tile_mat(name, c1, c2, "#b4ac9c", tile=(3.0, 3.0), rough=0.28, bump=0.08, jitter=0.06)


def concrete_mat(name="hb_conc", c1="#c9c6c0", c2="#b5b1aa", scale=0.3):
    m, nt, b = K._principled(name, 0.88)
    co = K._coord(nt)
    n = K._noise(nt, co, scale, 5.0, 0.6)
    nt.links.new(K._ramp(nt, n, [(0.3, c2), (0.7, c1)]), b.inputs["Base Color"])
    K._bump(nt, b, K._noise(nt, co, 6.0, 6.0, 0.7), 0.12, 0.02)
    return m


def paint_mat(name, c, rough=0.55, var=0.06):
    """칠한 벽/철: 아주 약한 얼룩만."""
    m, nt, b = K._principled(name, rough)
    co = K._coord(nt)
    n = K._noise(nt, co, 0.5, 3.0)
    col = S.hexcol(c)
    dark = "#%02x%02x%02x" % tuple(int(255 * max(0, min(1, v ** (1 / 2.2) * (1 - var)))) for v in col[:3])
    nt.links.new(K._ramp(nt, n, [(0.3, dark), (0.7, c)]), b.inputs["Base Color"])
    return m


def dirt_mat(name="hb_dirt", c1="#b89874", c2="#c9ad88"):
    """흙 운동장: 큰 얼룩 + 발자국 같은 작은 요철 + 고운 모래."""
    m, nt, b = K._principled(name, 0.95)
    co = K._coord(nt)
    big = K._noise(nt, co, 0.03, 3.0)
    col = K._ramp(nt, big, [(0.35, c1), (0.65, c2)])
    grain = K._noise(nt, co, 8.0, 2.0)
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.blend_type = "MULTIPLY"
    mx.inputs[0].default_value = 0.2
    nt.links.new(col, mx.inputs[6])
    nt.links.new(K._ramp(nt, grain, [(0.35, "#b0a898"), (0.65, "#ffffff")]), mx.inputs[7])
    nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    K._bump(nt, b, K._noise(nt, co, 1.2, 4.0), 0.25, 0.05)
    return m


def glass_win(name="hb_glass", tint="#bcdcf2", emit=0.35):
    """창유리: 하늘을 비춘 듯 약하게 빛나는 청색 (안이 보이지 않는 건물 창)."""
    m, nt, b = K._principled(name, 0.08)
    b.inputs["Base Color"].default_value = S.hexcol(tint)
    b.inputs["Metallic"].default_value = 0.3
    try:
        b.inputs["Emission Color"].default_value = S.hexcol(tint)
        b.inputs["Emission Strength"].default_value = emit
    except KeyError:
        pass
    return m


_MC = {}


def mats():
    if _MC:
        return _MC
    _MC.update(
        wall=paint_mat("hb_wall", "#f1ece0"), wall2=paint_mat("hb_wall2", "#e8dfcf"),
        low=paint_mat("hb_low", "#7fae96", 0.5), low2=paint_mat("hb_low2", "#6d93b8", 0.5),
        trim=paint_mat("hb_trim", "#ffffff", 0.4), conc=concrete_mat(), conc2=concrete_mat("hb_conc2", "#a9a6a0", "#98948d"),
        brick=S._brick_mat("hb_brick", "#b0624c", "#a05a46", "#d8cfc6"),
        granite=K.stone_mat("hb_granite", "#9a9a9e", "#b8b8bc", 0.25),
        metal=paint_mat("hb_metal", "#8b939c", 0.35), steel=paint_mat("hb_steel", "#c4cad0", 0.25),
        green_m=paint_mat("hb_greenmetal", "#3f7a52", 0.45), dark=mat("hb_dark", "#24272c", 0.7),
        wood=K.wood_mat("hb_wood", "#a8743e", "#c48b50", 1.0), wood_dk=K.wood_mat("hb_wood_dk", "#6b4426", "#80532f", 1.4),
        glass=glass_win(), glass_in=glass_win("hb_glass_in", "#bfd9ea", 0.3),
        leaf=K.leaf_mat("hb_leaf", "#3f7a2e", "#6fa548"), leaf2=K.leaf_mat("hb_leaf2", "#55902f", "#8ac04a"),
        trunk=K.wood_mat("hb_trunk", "#5e4630", "#7a5c40", 4.0),
        pave=tile_mat("hb_pave", "#c9c3b8", "#b9b2a6", "#9c968c", tile=(1.6, 0.8)),
        pave_red=tile_mat("hb_pave_red", "#b8705a", "#a8644f", "#8c7d72", tile=(1.6, 0.8)),
        asphalt=S.asphalt_mat("hb_asphalt"), grass=S.grass_mat("hb_grass"),
        floor=floor_mat(), dirt=dirt_mat(), line=mat("hb_line", "#f6f6f2", 0.8),
        black=mat("hb_black", "#15171b", 0.5), red=mat("hb_red", "#d23c3c", 0.5), yellow=mat("hb_yellow", "#f2c230", 0.5),
        board=mat("hb_board", "#2f5a46", 0.85), cork=K.clay_mat("hb_cork", "#b98c5a"),
        fluo=emit_mat("hb_fluo", "#fffaf0", 2.2), paper=mat("hb_paper", "#f8f6f0", 0.9),
        soil=K.clay_mat("hb_soil", "#6a4a32"),
    )
    _MC["post"] = [mat("hb_post%d" % i, c, 0.7) for i, c in enumerate(("#f4a7a7", "#a7d3f4", "#fde68a", "#b5e3b0",
                                                                        "#d8b4fe", "#fdba74"))]
    _MC["book"] = [mat("hb_book%d" % i, c, 0.7) for i, c in enumerate(("#c0392b", "#2e6da4", "#e0b33a", "#3a8f5c",
                                                                        "#7d4fa8", "#d9824a", "#2c3e50", "#e8e2d0",
                                                                        "#8c2f4f", "#4aa3a3"))]
    _MC["flower"] = [mat("hb_fl%d" % i, c, 0.6) for i, c in enumerate(("#f26b9a", "#f8a5c2", "#ffffff", "#e84a6a"))]
    return _MC


def text(body, loc, size, color, rot=(90, 0, 180), extrude=0.04, emit=0.0):
    m = emit_mat("hb_t_" + color, color, emit) if emit else mat("hb_t_" + color, color, 0.6)
    return K.text(body, loc, size, m, rot=rot, extrude=extrude)


# ------------------------------------------------------------------ pieces
def window(B, m, x, y, z, w, h, face=1, bars=2, frame="#e9edf1", sill=True, glass=None):
    """창문 하나 (창틀 + 가운데 창살 + 유리 + 창턱). face: +1 = 앞면이 +y."""
    g = glass or m["glass"]
    t = 0.18
    B.box((x, y, z), (w, 0.06, h), g)
    fm = m.get("_frame_" + frame) or m.setdefault("_frame_" + frame, mat("hb_frame_" + frame, frame, 0.4))
    for sx in (-1, 1):
        B.box((x + sx * (w / 2 - t / 2), y + face * 0.08, z), (t, 0.22, h), fm)
    for sz in (-1, 1):
        B.box((x, y + face * 0.08, z + sz * (h / 2 - t / 2)), (w, 0.22, t), fm)
    for k in range(1, bars):
        B.box((x - w / 2 + w * k / bars, y + face * 0.1, z), (0.1, 0.18, h), fm)
    B.box((x, y + face * 0.1, z + h * 0.08), (w, 0.16, 0.08), fm)              # 미닫이 가로대
    if sill:
        B.box((x, y + face * 0.35, z - h / 2 - 0.12), (w + 0.5, 0.7, 0.2), m["conc"])


def building(m, rng, x0, x1, y, floors=4, fh=11.0, face=1, clock=True, name="한빛중학교", banner=None, scale=1.0):
    before = set(bpy.data.objects)
    obs = _building(m, rng, x0, x1, y, floors, fh, face, clock, name, banner)
    if scale != 1.0:                       # 건물 전체를 앞면 가운데 바닥 기준으로 키움 (8편: 3미터 일진보다 건물이 충분히 커 보이게)
        piv = Vector(((x0 + x1) / 2, y, 0.0))
        for ob in set(bpy.data.objects) - before:
            if ob.parent is None:
                ob.location = piv + (ob.location - piv) * scale
                ob.scale = ob.scale * scale
    return obs


def _building(m, rng, x0, x1, y, floors, fh, face, clock, name, banner):
    """4층 학교 본관 (앞면 y, face 방향). 층마다 창 줄, 층 사이 띠, 가운데 계단탑 + 시계 + 교표, 옥상 난간."""
    B = Batch("hb_build")
    W = x1 - x0
    cx = (x0 + x1) / 2
    D = 18.0
    H = floors * fh
    yb = y - face * D / 2
    B.box((cx, yb, H / 2), (W, D, H), m["wall"])
    for f in range(floors + 1):                                                 # 층 띠
        B.box((cx, y + face * 0.25, f * fh + 0.4), (W + 0.4, 0.5, 0.8), m["trim"] if f else m["conc2"])
    B.box((cx, y + face * 0.2, 1.6), (W, 0.4, 3.2), m["brick"])                 # 1층 아래 벽돌 띠
    for f in range(floors):
        zc = f * fh + fh * 0.55
        x = x0 + 4.0
        while x < x1 - 4.0:
            if abs(x - cx) > 9.5:
                window(B, m, x, y + face * 0.02, zc, 6.0, fh * 0.55, face, bars=2)
            x += 7.2
    # 가운데 계단탑 (조금 튀어나오고 더 높음)
    tw = 16.0
    B.box((cx, y + face * 1.5, (H + 8) / 2), (tw, 3.0 + D * 0, H + 8), m["wall2"])
    for f in range(floors):
        window(B, m, cx, y + face * 3.02, f * fh + fh * 0.55, 4.0, fh * 0.6, face, bars=1)
    B.box((cx, y + face * 1.5, H + 8.4), (tw + 0.6, 3.6, 0.8), m["trim"])
    # 옥상 난간
    B.box((cx, y + face * 0.0, H + 1.2), (W, 0.5, 2.4), m["wall2"])
    B.box((cx, yb - face * D / 2, H + 1.2), (W, 0.5, 2.4), m["wall2"])
    # 현관 캐노피 + 유리문
    B.box((cx, y + face * 6.0, fh * 0.42), (14.0, 9.0, 0.7), m["trim"])
    for sx in (-1, 1):
        B.box((cx + sx * 6.5, y + face * 9.8, fh * 0.21), (0.8, 0.8, fh * 0.42), m["steel"])
    for k in range(4):
        B.box((cx - 4.5 + k * 3.0, y + face * 3.1, 3.4), (2.7, 0.1, 6.6), m["glass_in"])
        B.box((cx - 4.5 + k * 3.0 + 1.38, y + face * 3.15, 3.4), (0.14, 0.2, 6.8), m["steel"])
    B.box((cx, y + face * 3.15, 6.85), (12.4, 0.25, 0.3), m["steel"])
    for k in range(3):                                                          # 현관 계단
        B.box((cx, y + face * (4.0 + 1.2 * (2 - k)), 0.25 + k * 0.4), (13.0, 1.2 + 2.4 * 0, 0.5 + 0.8 * k), m["granite"])
    obs = build(B, 0.04)
    if clock:
        cz = H + 3.0
        c0 = K.lathe("hb_clock", [(0, 0), (2.4, 0), (2.4, 0.35), (2.1, 0.5), (0, 0.5)], m["trim"], 40)
        c0.location = (cx, y + face * 3.05, cz)
        c0.rotation_euler = (math.radians(-90 * face), 0, 0)
        face_m = mat("hb_clockface", "#fbfbf6", 0.4)
        f = K.lathe("hb_clockf", [(0, 0), (2.0, 0), (2.0, 0.05), (0, 0.05)], face_m, 40)
        f.location = (cx, y + face * 3.55, cz)
        f.rotation_euler = (math.radians(-90 * face), 0, 0)
        H2 = Batch("hb_hands")
        for k in range(12):
            a = 2 * math.pi * k / 12
            H2.box((cx + 1.7 * math.cos(a), y + face * 3.62, cz + 1.7 * math.sin(a)), (0.16, 0.05, 0.16), m["black"])
        H2.box((cx + 0.45, y + face * 3.66, cz + 0.25), (1.0, 0.05, 0.14), m["black"], yaw=0)
        H2.box((cx - 0.05, y + face * 3.68, cz + 0.65), (0.12, 0.05, 1.4), m["black"])
        H2.build()
    if name:
        text(name, (cx, y + face * 3.1, H - 1.0 + 0 * fh), 2.2, "#2a4a8a",
             rot=(90, 0, 0 if face < 0 else 180)).location.y = y + face * 3.08
    if banner:
        # 가로 현수막: 흰 천 + 빨간 테두리, 글자는 천 안에 (창문 위에 글자만 떠 있지 않게)
        bm = K.cloth_mat("hb_banner", "#fdfcf6")
        bw, bh = W * 0.3, fh * 0.78
        bx, bz = cx + W * 0.28, fh * 2.5
        K.blob_box("hb_bannerf", (bx, y + face * 1.1, bz), (bw + 0.8, 0.1, bh + 0.8), mat("hb_bannerr", "#c0392b", 0.6),
                   round_=0.05, wobble=0.0, levels=0)
        K.blob_box("hb_banner", (bx, y + face * 1.18, bz), (bw, 0.12, bh), bm, round_=0.05, wobble=0.0, levels=0)
        for sx in (-1, 1):                                                       # 매단 끈
            B2 = Batch("hb_bannerrope")
            B2.box((bx + sx * (bw / 2 + 0.2), y + face * 1.1, bz + bh / 2 + 0.9), (0.12, 0.12, 1.6), m["dark"])
            B2.build()
        sz = min(bh * 0.36, bw / max(len(banner[0]), len(banner[1])) * 0.95)
        t = text("\n".join(banner), (bx, y + face * 1.3, bz), sz, "#c0392b", rot=(90, 0, 0 if face < 0 else 180))
        t.data.space_line = 1.05
        t.data.align_y = "CENTER"
    return obs


def tree(M, x, y, h, rng, m, kind="round"):
    """둥근 가로수/교정 나무: 굵은 줄기 + 가지 + 잎 덩어리 여러 개 (찌그러진 구)."""
    trunk = m["trunk"]
    th = h * 0.45
    M.add(*_cyl((x, y, 0), 0.45 * h / 12, 0.3 * h / 12, th, 8), trunk)
    leaf = m["leaf"] if rng.random() < 0.6 else m["leaf2"]
    n = 7
    for i in range(n):
        a = 2 * math.pi * i / n + rng.uniform(-0.3, 0.3)
        rr = h * 0.18 * rng.uniform(0.6, 1.0)
        c = (x + math.cos(a) * rr, y + math.sin(a) * rr, th + h * 0.2 + rng.uniform(-0.6, 1.2) * h * 0.08)
        M.pebble(c, h * rng.uniform(0.17, 0.23), leaf, squash=0.75, seed=int(x * 13 + y * 7 + i), yaw=a)
    M.pebble((x, y, th + h * 0.38), h * 0.22, leaf, squash=0.8, seed=int(x + y))


def shrub(M, x, y, s, rng, m, flowers=True):
    M.pebble((x, y, s * 0.35), s, m["leaf"], squash=0.6, seed=int(x * 31 + y * 17))
    if flowers:
        for k in range(10):
            a = rng.uniform(0, 6.28)
            r = s * rng.uniform(0.3, 0.9)
            M.pebble((x + math.cos(a) * r, y + math.sin(a) * r, s * 0.35 + s * 0.45 * rng.uniform(0.5, 1.0)),
                     s * 0.12, m["flower"][k % 4], squash=0.7, seed=k)


def _cyl(c, r0, r1, h, sides=10):
    vs, fs = [], []
    for z, r in ((0, r0), (h, r1)):
        for k in range(sides):
            a = 2 * math.pi * k / sides
            vs.append((c[0] + r * math.cos(a), c[1] + r * math.sin(a), c[2] + z))
    for k in range(sides):
        k2 = (k + 1) % sides
        fs.append((k, k2, sides + k2, sides + k))
    fs.append(tuple(sides + k for k in range(sides)))
    return vs, fs


def cyl(B_or_M, c, r, h, material, sides=12):
    if isinstance(B_or_M, K.Merge):
        B_or_M.add(*_cyl(c, r, r, h, sides), material)
    else:
        B_or_M.cone(c, r, r, h, material, sides=sides)


def fence(B, m, x0, x1, y, h=3.6, gap=0.6, wall_h=1.2):
    """낮은 벽돌 담 + 위에 철 울타리 (세로 살 + 위아래 가로대)."""
    L = x1 - x0
    B.box(((x0 + x1) / 2, y, wall_h / 2), (L, 0.8, wall_h), m["brick"])
    B.box(((x0 + x1) / 2, y, wall_h + 0.08), (L + 0.1, 1.0, 0.16), m["conc"])
    x = x0 + 0.2
    while x < x1:
        B.box((x, y, wall_h + (h - wall_h) / 2), (0.09, 0.09, h - wall_h), m["green_m"])
        x += gap
    for z in (wall_h + 0.5, h - 0.2):
        B.box(((x0 + x1) / 2, y, z), (L, 0.12, 0.12), m["green_m"])
    x = x0
    while x <= x1:
        B.box((x, y, (h + 0.4) / 2), (0.6, 0.6, h + 0.4), m["brick"])
        B.box((x, y, h + 0.45), (0.8, 0.8, 0.15), m["conc"])
        x += 8.0


def bench(B, m, x, y, yaw=0.0, L=5.0):
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def P(dx, dy):
        return x + dx * c - dy * s, y + dx * s + dy * c
    for k in range(3):
        px, py = P(0, -0.35 + 0.35 * k)
        B.box((px, py, 1.6), (L, 0.3, 0.12), m["wood"], yaw)
    for sx in (-1, 1):
        px, py = P(sx * (L / 2 - 0.4), 0)
        B.box((px, py, 0.8), (0.15, 1.1, 1.6), m["metal"], yaw)


def sky_city(B, m, rng, y=-160, x0=-220, x1=220, h=(20, 70), face=1):
    """멀리 보이는 아파트 단지/건물 실루엣 (창 줄 무늬)."""
    x = x0
    cols = [mat("hb_far%d" % i, c, 0.9) for i, c in enumerate(("#d9dde4", "#cfd5de", "#e3e0da", "#c6ccd6"))]
    win = mat("hb_farwin", "#8fa3bd", 0.9)
    while x < x1:
        w = rng.uniform(14, 26)
        hh = rng.uniform(*h)
        yy = y + rng.uniform(-10, 10)
        B.box((x + w / 2, yy, hh / 2), (w, 10, hh), cols[rng.randrange(4)])
        for zz in range(3, int(hh) - 2, 4):
            B.box((x + w / 2, yy + face * 5.05, zz), (w - 2, 0.1, 1.2), win)
        x += w + rng.uniform(2, 8)


def mountains(rng, y=-420, z0=0.0):
    m = K.leaf_mat("hb_mtn", "#6f8fa0", "#86a3b2")
    for i, (x, w, h) in enumerate(((-300, 260, 70), (-60, 300, 95), (220, 280, 80), (420, 220, 60))):
        K.lathe("hb_mtn%d" % i, [(w * 0.5, 0), (w * 0.32, h * 0.5), (w * 0.12, h * 0.9), (0, h)], m, 24,
                loc=(x, y + rng.uniform(-30, 30), z0), wobble=6.0, seed=i).visible_shadow = False


def ceiling_lights(B, m, x0, x1, y0, y1, z, step=8.0):
    x = x0 + step / 2
    while x < x1:
        y = y0 + (y1 - y0) / 2
        B.box((x, y, z - 0.1), (5.0, 1.0, 0.18), m["fluo"])
        B.box((x, y, z + 0.02), (5.3, 1.3, 0.12), m["trim"])
        x += step
