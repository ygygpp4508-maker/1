# -*- coding: utf-8 -*-
"""9편 "대답하면 안 되는 밤" 안개 마을 공용 부품 (engine_ext, 2026-12). 전부 코드로 직접 모델링 (상업용 OK).

render/ 에 복사해서 setlib/ng_*.py 가 import 한다. import 되면 LOOKS 에 ng_ 룩을 등록한다.
- 룩: ng_night(안개 낀 달밤), ng_mist(흐린 새벽 안개 아침), ng_dusk(해 질 녘), ng_room(방 안 달빛), ng_morning(부엌 아침)
  그림자 가장자리 또렷하게(해/달 각도 0.8도), 배경 흐림 최소, 블룸 낮게 (코르소 규칙).
- 안개 카드: 노이즈로 일렁이는 반투명 판 (시간에 따라 흘러감, 키프레임 직선 외삽)
- 종루, 우물, 게시판, 대나무 숲, 초롱 기둥, 창호지 문(뒤에서 빛 받으면 그림자가 비침)
"""
import math

import bpy

import sets as S
import sj_kit as J
from sets import Batch, emit_mat, mat

# ------------------------------------------------------------------ 룩
_DOF = ((18.0, 0.0), (10.0, 0.6), (5.5, 1.2))
S.LOOKS["ng_night"] = dict(       # 안개 낀 달밤: 푸른 달빛 + 짙은 회청색 안개, 따뜻한 초롱 몇 개
    exposure=0.55, sat=0.92, contrast=0.08, lift=(0.0, 0.004, 0.014),
    bloom=0.3, bloom_threshold=0.9, bloom_size=0.5,
    haze=dict(color="#2c3a4e", start=10.0, scale=38.0, max=0.9),
    dof=_DOF,
    sun=dict(energy=1.5, elev=38.0, az=35.0, color="#a8bcff", angle=0.8),
    ambient=dict(color="#4a5a82", strength=0.55), night=True, no_stars=True,
    sky=[(0.0, "#3a4862"), (0.3, "#2c3a50"), (0.6, "#1a2436"), (1.0, "#0c1220")],
    clouds=[(0.4, "#1a2232"), (0.8, "#2a3448")])
S.LOOKS["ng_mist"] = dict(        # 흐린 아침 안개: 창백한 회색, 낮은 대비
    exposure=0.05, sat=0.78, contrast=0.04, lift=(0.01, 0.012, 0.016),
    bloom=0.2, bloom_threshold=0.93, bloom_size=0.5,
    haze=dict(color="#b8c0c8", start=14.0, scale=60.0, max=0.85),
    dof=_DOF,
    sun=dict(energy=1.6, elev=30.0, az=-40.0, color="#e8eef4", angle=0.8),
    ambient=dict(color="#aab4c4", strength=0.8),
    sky=[(0.0, "#c8ced4"), (0.2, "#b0b8c2"), (1.0, "#8a94a2")],
    clouds=[(0.4, "#a4acb6"), (0.8, "#d0d4da")])
S.LOOKS["ng_dusk"] = dict(        # 해가 꺼져 가는 저녁: 보랏빛 하늘, 붉은 해 낮게
    exposure=0.2, sat=0.95, contrast=0.07, lift=(0.008, 0.0, 0.01),
    bloom=0.3, bloom_threshold=0.9, bloom_size=0.5,
    haze=dict(color="#5a4a62", start=14.0, scale=50.0, max=0.85),
    dof=_DOF,
    sun=dict(energy=2.0, elev=8.0, az=-70.0, color="#ff9a6a", angle=0.8),
    ambient=dict(color="#6a5a8a", strength=0.55),
    sky=[(0.0, "#d8806a"), (0.06, "#a85a6a"), (0.25, "#5a3e6a"), (0.6, "#2a2240"), (1.0, "#12101e")],
    clouds=[(0.4, "#6a4a62"), (0.8, "#c87a6a")])
S.LOOKS["ng_room"] = dict(        # 불 끈 방: 창호지로 드는 차가운 달빛 + 아주 약한 채움
    exposure=0.6, sat=0.9, contrast=0.08, lift=(0.0, 0.004, 0.014),
    bloom=0.3, bloom_threshold=0.9, bloom_size=0.5, haze=None,
    dof=((16.0, 0.0), (10.0, 0.6), (5.5, 1.2)),
    sun=dict(energy=0.0, elev=40.0, az=30.0, color="#a8bcff", angle=0.8, shadow=False),
    ambient=dict(color="#3e4c74", strength=0.5), lights=1.0, night=True, no_stars=True,
    sky=[(0.0, "#2a364a"), (0.15, "#1a2436"), (0.5, "#0e1420"), (1.0, "#070a12")],
    clouds=[(0.4, "#1a2232"), (0.8, "#2a3448")])
S.LOOKS["ng_morning"] = dict(     # 아침 부엌/마당: 차분한 회색빛 아침 햇살
    exposure=0.15, sat=0.9, contrast=0.05, lift=(0.006, 0.006, 0.01),
    bloom=0.22, bloom_threshold=0.92, bloom_size=0.5,
    haze=dict(color="#c4c8cc", start=25.0, scale=90.0, max=0.7),
    dof=_DOF,
    sun=dict(energy=2.2, elev=24.0, az=-55.0, color="#fff0dc", angle=0.8),
    ambient=dict(color="#b4bccc", strength=0.7),
    sky=[(0.0, "#e4e6e8"), (0.2, "#c8d0d8"), (1.0, "#9aa8b8")],
    clouds=[(0.4, "#c0c6cc"), (0.8, "#eceef0")])

M = J.M

# ------------------------------------------------------------------ 재질


def _nodes(name, rough=0.8):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    return m, nt, b


def hanji_door(name="ng_hanji", color="#efe6d0", glow=0.0, glow_color="#9fb4ff", trans=0.8):
    """창호지: 앞은 은은한 종이색, 뒤에서 오는 빛을 받아 비침(반투명). glow 는 뒤 불빛(방에 불 켠 집)."""
    m, nt, b = _nodes(name, 0.75)
    b.inputs["Base Color"].default_value = S.hexcol(color)
    out = nt.nodes["Material Output"]
    tr = nt.nodes.new("ShaderNodeBsdfTranslucent")
    tr.inputs["Color"].default_value = S.hexcol(color)
    mix = nt.nodes.new("ShaderNodeMixShader")
    mix.inputs[0].default_value = trans
    nt.links.new(b.outputs[0], mix.inputs[1])
    nt.links.new(tr.outputs[0], mix.inputs[2])
    if glow:
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = S.hexcol(glow_color)
        em.inputs["Strength"].default_value = glow
        add = nt.nodes.new("ShaderNodeAddShader")
        nt.links.new(mix.outputs[0], add.inputs[0])
        nt.links.new(em.outputs[0], add.inputs[1])
        nt.links.new(add.outputs[0], out.inputs["Surface"])
    else:
        nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return m


def fog_mat(name, color="#9aa8bc", density=0.55, scale=0.06, speed=0.6, seed=0.0, fps=24, soft_edge=True, emit=0.25):
    """흘러가는 안개 판: 노이즈 알파 x 위아래/옆 가장자리 페이드. 노이즈 좌표가 시간에 따라 움직임 (직선 외삽)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    mp.inputs["Scale"].default_value = (scale, scale, scale * 1.6)
    # 시간에 따라 흐름: 1프레임과 1001프레임에 키, 직선 외삽
    for f, k in ((1, 0.0), (1001, 1000.0)):
        mp.inputs["Location"].default_value = (seed + k * speed / fps * 0.5, seed * 0.7, k * speed / fps * 0.12)
        mp.inputs["Location"].keyframe_insert("default_value", frame=f)
    noi = nt.nodes.new("ShaderNodeTexNoise")
    noi.noise_dimensions = "4D"
    noi.inputs["Scale"].default_value = 3.0
    noi.inputs["Detail"].default_value = 4.0
    noi.inputs["Roughness"].default_value = 0.55
    for f, k in ((1, seed), (1001, seed + 1000.0 * speed / fps * 0.25)):
        noi.inputs["W"].default_value = k
        noi.inputs["W"].keyframe_insert("default_value", frame=f)
    nt.links.new(mp.outputs[0], noi.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.38
    ramp.color_ramp.elements[1].position = 0.75
    nt.links.new(noi.outputs["Fac"], ramp.inputs["Fac"])
    a = ramp.outputs["Color"]
    if soft_edge:                               # UV 가장자리로 갈수록 0 (판 테두리가 안 보이게)
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["UV"], sep.inputs[0])
        prod = None
        for ax in ("X", "Y"):
            g = nt.nodes.new("ShaderNodeMath")
            g.operation = "PINGPONG"            # 0..0.5..0 삼각형
            g.inputs[1].default_value = 0.5
            nt.links.new(sep.outputs[ax], g.inputs[0])
            s = nt.nodes.new("ShaderNodeMapRange")
            s.inputs["From Min"].default_value = 0.0
            s.inputs["From Max"].default_value = 0.3
            nt.links.new(g.outputs[0], s.inputs["Value"])
            sm = nt.nodes.new("ShaderNodeMath")
            sm.operation = "MULTIPLY"
            nt.links.new(s.outputs[0], sm.inputs[0])
            nt.links.new(s.outputs[0], sm.inputs[1])
            if prod is None:
                prod = sm.outputs[0]
            else:
                mm = nt.nodes.new("ShaderNodeMath")
                mm.operation = "MULTIPLY"
                nt.links.new(prod, mm.inputs[0])
                nt.links.new(sm.outputs[0], mm.inputs[1])
                prod = mm.outputs[0]
        bw = nt.nodes.new("ShaderNodeRGBToBW")
        nt.links.new(a, bw.inputs[0])
        mm = nt.nodes.new("ShaderNodeMath")
        mm.operation = "MULTIPLY"
        nt.links.new(bw.outputs[0], mm.inputs[0])
        nt.links.new(prod, mm.inputs[1])
        a = mm.outputs[0]
    dn = nt.nodes.new("ShaderNodeMath")
    dn.operation = "MULTIPLY"
    nt.links.new(a, dn.inputs[0])
    dn.inputs[1].default_value = density
    m["fog_density"] = density
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    sh = nt.nodes.new("ShaderNodeBsdfDiffuse")
    sh.inputs["Color"].default_value = S.hexcol(color)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = S.hexcol(color)
    em.inputs["Strength"].default_value = emit
    ad = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(sh.outputs[0], ad.inputs[0])
    nt.links.new(em.outputs[0], ad.inputs[1])
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(dn.outputs[0], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(ad.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        pass
    m["no_haze"] = True
    return m


def fog_card(name, loc, w, h, yaw=0.0, color="#8e9cb2", density=0.5, scale=0.06, speed=0.6, seed=0.0, emit=0.25,
             flat=False):
    """세운 안개 판 (yaw 방향을 바라봄). flat=True 면 땅에 깐 안개(낮게 깔린 안개)."""
    me = bpy.data.meshes.new(name)
    if flat:
        vs = [(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)]
    else:
        vs = [(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, h), (-w / 2, 0, h)]
    me.from_pydata(vs, [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="UVMap")
    for li, (u, v) in zip(range(4), ((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[li].uv = (u, v)
    me.materials.append(fog_mat(name + "_m", color, density, scale, speed, seed, emit=emit))
    ob = S._link(bpy.data.objects.new(name, me))
    ob.location = loc
    ob.rotation_euler = (0, 0, math.radians(yaw))
    ob.visible_shadow = False
    try:
        ob.visible_volume_scatter = False
    except Exception:
        pass
    return ob


def fog_field(rng, x0, x1, y0, y1, n=10, hmin=3.0, hmax=7.0, density=0.45, color="#8e9cb2", z=0.0, layers=True,
              emit=0.25):
    """여러 겹 안개 판 (카메라가 어느 쪽에서 봐도 겹겹이 보이게 x/y 두 방향)."""
    obs = []
    for i in range(n):
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        yaw = rng.choice((0.0, 90.0)) + rng.uniform(-15, 15)
        w = rng.uniform(14, 26)
        obs.append(fog_card("ng_fog%d" % i, (x, y, z), w, rng.uniform(hmin, hmax), yaw, color, density * rng.uniform(0.7, 1.1),
                            seed=rng.uniform(0, 50), emit=emit))
    if layers:                                   # 바닥에 깔린 안개 두 겹
        for k, zz in enumerate((0.5, 1.4)):
            obs.append(fog_card("ng_fogfloor%d" % k, ((x0 + x1) / 2, (y0 + y1) / 2, zz), x1 - x0 + 30, y1 - y0 + 30, 0, color,
                                density * 0.6, scale=0.04, seed=11 + 7 * k, flat=True, emit=emit))
    return obs


# ------------------------------------------------------------------ 구조물


def bell_tower(B, x, y, yaw=0.0):
    """종루: 돌 기단 + 기둥 4개 + 기와 지붕 + 청동 종 + 당목(종 치는 통나무). 높이 약 12."""
    L = J.Local(B, x, y, yaw)
    stone = M("ng_tstone", "#8e8a82", 0.95)
    post = M("ng_tpost", "#5a3a26", 0.8)
    red = M("ng_tred", "#7a2a22", 0.8)
    L.box(0, 0, 0.5, 8.4, 8.4, 1.0, stone)
    L.box(0, 0, 1.15, 7.4, 7.4, 0.3, M("ng_tstone2", "#a29e94", 0.95))
    for sx in (-1, 1):
        for sy in (-1, 1):
            L.box(sx * 3.0, sy * 3.0, 5.9, 0.6, 0.6, 9.2, post)
            L.box(sx * 3.0, sy * 3.0, 1.45, 1.0, 1.0, 0.3, stone)              # 주춧돌
    for sy in (-3.0, 3.0):
        L.box(0, sy, 10.2, 7.0, 0.5, 0.6, red)
        L.box(0, sy, 10.9, 7.4, 0.45, 0.45, post)
    for sx in (-3.0, 3.0):
        L.box(sx, 0, 10.2, 0.5, 7.0, 0.6, red)
    L.box(0, 0, 10.6, 0.5, 6.6, 0.45, post)                                     # 종 거는 들보
    tile = M("giwa", "#4a4f58", 0.6)
    tile2 = M("giwa2", "#3a3e46", 0.6)
    z = 11.2
    for (s, h) in ((10.6, 0.5), (9.6, 0.7), (8.0, 0.8), (6.0, 0.8), (3.8, 0.7), (1.6, 0.6)):
        L.box(0, 0, z + h / 2, s, s, h, tile if h > 0.55 else tile2)
        z += h * 0.9
    for sx in (-1, 1):
        for sy in (-1, 1):
            L.box(sx * 5.0, sy * 5.0, 11.6, 0.9, 0.9, 0.5, tile2)
    bronze = M("ng_bronze", "#4e5a46", 0.45)
    L.cone(0, 0, 5.6, 1.55, 1.25, 3.6, bronze, sides=20)
    L.cone(0, 0, 9.2, 1.25, 0.5, 0.9, bronze, sides=20)
    L.box(0, 0, 10.2, 0.4, 0.4, 0.9, M("ng_tiron", "#2a2c30", 0.5))
    for z0 in (6.2, 8.4):                                                       # 종 띠
        L.cone(0, 0, z0, 1.56 - (z0 - 5.6) * 0.083, 1.56 - (z0 - 5.6) * 0.083, 0.15, M("ng_bronze2", "#6a7258", 0.4), sides=20)
    # 당목 (줄에 매단 통나무)
    log = M("ng_log", "#6a4a32", 0.85)
    L.box(-2.6, 0, 6.6, 0.0001 + 2.4, 0.7, 0.7, log)
    for dx in (-3.4, -1.8):
        L.box(dx, 0, 8.6, 0.06, 0.06, 4.0, M("ng_rope", "#a8946a", 0.95))
    return z


def well(B, x, y, yaw=0.0):
    """우물: 돌 테두리(원통) + 나무 틀 + 지붕 + 도르래. 두레박/줄은 따로 소품 (흔들림)."""
    L = J.Local(B, x, y, yaw)
    stone = [M("dol1", "#9a958a", 0.95), M("dol2", "#b0aa9c", 0.95), M("dol3", "#857f74", 0.95)]
    for row in range(3):
        for k in range(14):
            a = 2 * math.pi * (k + 0.5 * (row % 2)) / 14
            X, Y = L.p(2.1 * math.cos(a), 2.1 * math.sin(a))
            B.box((X, Y, 0.35 + row * 0.62), (1.0, 0.75, 0.6), stone[(k + row) % 3], yaw=math.degrees(a) + yaw + 90)
    B.cone((x, y, 0.05), 1.7, 1.7, 1.8, M("ng_wellin", "#0c0e12", 1.0), sides=20)     # 안쪽 어둠
    B.cone((x, y, 1.6), 1.75, 1.75, 0.05, M("ng_water", "#0a1018", 0.08), sides=20)
    post = M("post", "#7a5233", 0.8)
    for sx in (-1, 1):
        L.box(sx * 2.6, 0, 3.0, 0.4, 0.4, 6.0, post)
    L.box(0, 0, 5.4, 5.8, 0.35, 0.35, post)
    L.cone(0, 0, 5.2, 0.35, 0.35, 0.5, M("ng_pulley", "#4a3424", 0.7), sides=12)
    tile2 = M("giwa2", "#3a3e46", 0.6)
    L.box(0, 0, 6.2, 6.6, 3.6, 0.35, tile2)
    L.box(0, 0, 6.55, 5.4, 2.2, 0.35, M("giwa", "#4a4f58", 0.6))
    L.box(0, 0, 6.85, 5.6, 0.6, 0.3, tile2)


def notice_board(B, x, y, yaw=0.0):
    """마을 게시판 (나무 판 + 지붕 + 두 다리). 글씨는 board_text() 로 (beat 마다 숫자가 바뀌는 건 소품)."""
    L = J.Local(B, x, y, yaw)
    post = M("post", "#7a5233", 0.8)
    for sx in (-1, 1):
        L.box(sx * 2.4, 0, 2.6, 0.4, 0.4, 5.2, post)
    L.box(0, 0.05, 3.2, 4.6, 0.25, 2.8, M("ng_board", "#4a3a2e", 0.95))      # 검은 칠판 같은 판
    L.box(0, 0.0, 4.75, 5.4, 0.4, 0.3, post)
    L.box(0, 0.0, 1.7, 5.0, 0.3, 0.2, post)
    L.box(0, 0, 5.2, 6.0, 1.4, 0.3, M("giwa2", "#3a3e46", 0.6))


def text_obj(name, body, loc, size, yaw=0.0, color="#efe8d8", font="NanumPenScript-Regular.ttf", emit=0.0,
             extrude=0.01, align="CENTER", rot_x=90.0):
    """글자 메시 (판 앞에 세운 글자). yaw 0 이면 -y 쪽에서 읽힘."""
    import os
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    fdir = os.environ.get("NG_FONTS", "/tmp/fonts")
    try:
        cu.font = bpy.data.fonts.load(os.path.join(fdir, font))
    except Exception:
        pass
    cu.size = size
    cu.align_x = align
    cu.align_y = "CENTER"
    cu.extrude = extrude
    ob = S._link(bpy.data.objects.new(name, cu))
    ob.location = loc
    ob.rotation_euler = (math.radians(rot_x), 0, math.radians(yaw))
    ob.data.materials.append(mat(name + "_m", color, 0.9, emit=emit))
    return ob


def bamboo_grove(B, rng, x0, x1, y0, y1, n=60, h=(14, 22)):
    """대나무 숲: 마디 있는 초록 줄기 + 위쪽 잎 뭉치 (어둡게)."""
    stem = M("ng_bamboo", "#4e6a3a", 0.6)
    stem2 = M("ng_bamboo2", "#5e7a42", 0.6)
    node = M("ng_bnode", "#3a5028", 0.7)
    leaf = M("ng_bleaf", "#2e4a26", 0.9)
    leaf2 = M("ng_bleaf2", "#3a5a2e", 0.9)
    for i in range(n):
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        H = rng.uniform(*h)
        r = rng.uniform(0.22, 0.34)
        lean = rng.uniform(-0.05, 0.05)
        segs = int(H / 1.6)
        for s in range(segs):
            z0 = s * 1.6
            B.cone((x + lean * z0, y, z0), r, r * 0.97, 1.55, stem if i % 2 else stem2, sides=8)
            B.cone((x + lean * z0, y, z0 + 1.52), r * 1.08, r * 1.08, 0.08, node, sides=8)
        for k in range(5):
            zz = H * rng.uniform(0.55, 0.95)
            a = rng.uniform(0, 2 * math.pi)
            B.box((x + lean * zz + math.cos(a) * 1.0, y + math.sin(a) * 1.0, zz), (rng.uniform(1.6, 2.6), 0.5, 0.25),
                  leaf if k % 2 else leaf2, yaw=math.degrees(a))


def lantern_post(B, x, y, lit=True, h=4.2):
    """초롱 기둥 (나무 기둥 + 종이 초롱). 불빛은 lantern_lights() 로."""
    post = M("post", "#7a5233", 0.8)
    B.box((x, y, h / 2), (0.3, 0.3, h), post)
    B.box((x + 0.6, y, h - 0.1), (1.3, 0.2, 0.2), post)
    glow = M("ng_lantern", "#e8a060", 0.6, emit=(1.6 if lit else 0.0)) if lit else M("ng_lantern_off", "#d8c8a8", 0.8)
    B.cone((x + 1.1, y, h - 1.4), 0.38, 0.45, 0.5, glow, sides=10)
    B.cone((x + 1.1, y, h - 0.9), 0.45, 0.38, 0.5, glow, sides=10)
    B.box((x + 1.1, y, h - 0.35), (0.5, 0.5, 0.12), M("ng_lant_cap", "#2a2420", 0.7))
    B.box((x + 1.1, y, h - 1.48), (0.5, 0.5, 0.1), M("ng_lant_cap", "#2a2420", 0.7))
    return (x + 1.1, y, h - 1.0)


def lights(pts, color=(1.0, 0.68, 0.36), energy=160.0, radius=0.25, shadow=True):
    out = []
    for p in pts:
        L = bpy.data.lights.new("ng_light", "POINT")
        L.energy = energy if len(p) < 4 else p[3]
        L.color = color
        L.shadow_soft_size = radius
        L.use_shadow = shadow
        ob = S._link(bpy.data.objects.new("ng_light", L))
        ob.location = p[:3]
        out.append(ob)
    return out


def moon(loc=(-80, -260, 110), r=9.0):
    """하늘의 달 (흐릿한 원반, 안개 너머). 원점을 바라보는 원판."""
    from mathutils import Vector
    B = Batch("ng_moon")
    B.cone((0, 0, 0), r, r, 0.4, emit_mat("ng_moon", "#d8e0f4", 1.6), sides=32)
    obs = B.build(shadows=False)
    q = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat("Z", "Y")
    for o in obs:
        o.rotation_mode = "QUATERNION"
        o.rotation_quaternion = q
        o.location = loc
    return obs


def pine(B, x, y, s=1.0):
    """어두운 밤 소나무 (채도 낮은 짙은 초록)."""
    trunk = M("ng_pine_trunk", "#4a3426", 0.9)
    leaf = M("ng_pine_leaf", "#1e3226", 0.92)
    leaf2 = M("ng_pine_leaf2", "#243a2c", 0.92)
    B.cone((x, y, 0), 0.35 * s, 0.28 * s, 2.4 * s, trunk, 6)
    for j, (r, h) in enumerate(((2.2, 2.4), (1.7, 2.2), (1.1, 2.0))):
        B.cone((x, y, (1.8 + j * 1.7) * s), r * s, 0.2 * s, h * s, leaf if j % 2 else leaf2, 7, j * 0.5)


def futon(B, x, y, yaw=0.0, color="#b8463a", w=3.0, l=6.0):
    """이불 + 요 + 베개 (바닥에 깐 잠자리). 머리 쪽이 로컬 -y."""
    L = J.Local(B, x, y, yaw)
    L.box(0, 0, 0.12, w + 0.4, l + 0.2, 0.24, M("ng_yo", "#e8e0cc", 0.95))
    L.box(0, 0.5, 0.38, w, l - 1.6, 0.34, M("ng_ibul_" + color, color, 0.9))
    L.box(0, 0.5, 0.56, w - 0.3, l - 1.9, 0.06, M("ng_ibul2_" + color, color, 0.85))
    L.box(0, -l / 2 + 0.6, 0.42, 1.6, 0.8, 0.5, M("ng_pillow", "#e4dac2", 0.95))
