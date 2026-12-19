# -*- coding: utf-8 -*-
"""12편 백화점 "메리델(MERIDEL)" 공용 부품 + 룩 (engine_ext, 2026-12). 전부 코드로 직접 모델링 (상업용 OK).

실제 브랜드 이름·로고 없음: 매장 이름(ORIVELLE, CASSELINE, AMBRELA, WALKRIN, MERIDEL)은 모두 지어낸 이름.
render/ 에 복사해서 setlib/ds_store.py 가 import 한다. import 되면 LOOKS 에 ds_ 룩 3개를 등록한다.
그림자 가장자리 또렷하게 (해 각도 0.8도, 조명 반경 작게), 배경 흐림 최소 (dof 표 낮게), 블룸 낮게 (코르소 규칙).

룩 플래그 ds_mode: "day" (밝은 매장 조명), "dark" (정전: 화면 빛만), "night" (퇴근 후 일부 조명)
"""
import math

import bpy

import sets as S
from sets import emit_mat, mat

_DOF = ((18.0, 0.0), (10.0, 0.35), (5.5, 0.7))      # 다른 편보다 더 낮게: 배경 흐림 최소

S.LOOKS["ds_day"] = dict(          # 밝은 매장 조명: 따뜻한 흰빛 + 천창으로 드는 햇빛
    exposure=-0.12, sat=1.04, contrast=0.06, lift=(0.0, 0.0, 0.0),
    bloom=0.16, bloom_threshold=0.95, bloom_size=0.45, haze=None,
    dof=_DOF,
    sun=dict(energy=2.1, elev=52.0, az=-30.0, color="#fff2dc", angle=0.8),
    ambient=dict(color="#f2ecff", strength=0.6), lights=1.0, ds_mode="day",
    sky=[(0.0, "#e8f3ff"), (0.1, "#c4e2ff"), (1.0, "#6aa2e6")], clouds=[(0.5, "#ffffff"), (0.75, "#f4f8ff")])
S.LOOKS["ds_dark"] = dict(         # 정전: 매장 불 다 꺼짐, 천장 LED 화면 빛 + 비상구 초록 불만
    exposure=0.6, sat=0.95, contrast=0.1, lift=(0.0, 0.002, 0.012),
    bloom=0.35, bloom_threshold=0.85, bloom_size=0.55, haze=None,
    dof=_DOF,
    sun=dict(energy=0.0, elev=60.0, az=-20.0, color="#c8d4ff", angle=0.8, shadow=False),
    ambient=dict(color="#28304a", strength=0.35), lights=0.0, night=True, no_stars=True, ds_mode="dark",
    sky=[(0.0, "#1a2036"), (0.3, "#10142a"), (1.0, "#05060f")], clouds=[(0.5, "#0e1020"), (0.75, "#161a2e")])
S.LOOKS["ds_night"] = dict(        # 퇴근 후: 진열장 불과 몇 줄 천장등만, 창밖은 밤거리 가로등
    exposure=0.45, sat=1.0, contrast=0.08, lift=(0.0, 0.0, 0.01),
    bloom=0.3, bloom_threshold=0.88, bloom_size=0.5, haze=None,
    dof=_DOF,
    sun=dict(energy=0.0, elev=60.0, az=-20.0, color="#b8c4ff", angle=0.8, shadow=False),
    ambient=dict(color="#3e4670", strength=0.45), lights=0.45, night=True, no_stars=True, ds_mode="night",
    sky=[(0.0, "#2a2e52"), (0.3, "#1a1e3e"), (0.6, "#0e1028"), (1.0, "#060714")],
    clouds=[(0.4, "#1a1e38"), (0.8, "#262a4a")])


def mode(lk):
    return lk.get("ds_mode", "day")


# ------------------------------------------------------------------ materials


def marble(name="ds_marble", c1="#e4dacb", c2="#c9bfb1", rough=0.14):
    """광나는 크림색 대리석 (결 노이즈, 반사 살짝)."""
    return S._noise_mat(name, c1, c2, scale=3.0, rough=rough, bump=0.0, detail=6.0)


def marble_dark():
    return S._noise_mat("ds_marble_dk", "#3a3634", "#4a4542", scale=3.0, rough=0.15, bump=0.0, detail=6.0)


def gold():
    return mat("ds_gold", "#c9a35a", 0.28, spec=0.6)


def chrome():
    return mat("ds_chrome", "#b8bcc4", 0.18, spec=0.7)


def glass(name="ds_glass", tint="#d8ecf2", alpha=0.18):
    """유리: 거의 투명 + 옅은 반사빛 (그림자 안 드리우게 Batch.build(shadows=False) 로)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    gl = nt.nodes.new("ShaderNodeBsdfPrincipled")
    gl.inputs["Base Color"].default_value = S.hexcol(tint)
    gl.inputs["Roughness"].default_value = 0.05
    mix = nt.nodes.new("ShaderNodeMixShader")
    mix.inputs[0].default_value = alpha
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(gl.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        pass
    m["no_haze"] = True
    return m


def lamp(name, color, on_strength, lk, dim=None):
    """조명 재질: day 는 on_strength, night 는 dim (없으면 꺼짐), dark 는 꺼짐."""
    md = mode(lk)
    s = on_strength if md == "day" else (dim if (md == "night" and dim) else 0.0)
    if s <= 0:
        return mat(name + "_off", "#6a6a70", 0.4)
    return emit_mat(name, color, s)


# ------------------------------------------------------------------ geometry helpers


def slab(B, p0, p1, width, thick, material):
    """p0 -> p1 로 기운 판 (에스컬레이터 난간·경사면). 폭은 수평 직각 방향, 두께는 판 법선 방향."""
    x0, y0, z0 = p0
    x1, y1, z1 = p1
    dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
    L = math.sqrt(dx * dx + dy * dy + dz * dz)
    ux, uy, uz = dx / L, dy / L, dz / L
    hl = math.hypot(dx, dy) or 1.0
    wx, wy, wz = -dy / hl, dx / hl, 0.0                              # 수평 폭 방향
    nx, ny, nz = uy * wz - uz * wy, uz * wx - ux * wz, ux * wy - uy * wx  # 법선
    if nz < 0:
        nx, ny, nz = -nx, -ny, -nz
    vs, fs = B.parts.setdefault(material, ([], []))
    o = len(vs)
    for t in (0, 1):
        for sw in (-1, 1):
            for sn in (-1, 1):
                vs.append((x0 + dx * t + wx * sw * width / 2 + nx * sn * thick / 2,
                           y0 + dy * t + wy * sw * width / 2 + ny * sn * thick / 2,
                           z0 + dz * t + wz * sw * width / 2 + nz * sn * thick / 2))
    # 정점 순서: (t,sw,sn) -> t*4 + (sw>0)*2 + (sn>0)
    for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
        fs.append(tuple(o + i for i in f))


def column(B, x, y, h, r=0.9, shaft=None, trim=None):
    """대리석 원기둥 + 금색 띠 받침·머리."""
    shaft = shaft or marble("ds_col", "#f4efe8", "#e2dbd0", rough=0.18)
    trim = trim or gold()
    B.cone((x, y, 0), r * 1.35, r * 1.35, 0.5, trim, sides=20)
    B.cone((x, y, 0.5), r * 1.2, r * 1.05, 0.35, shaft, sides=20)
    B.cone((x, y, 0.85), r, r, h - 1.7, shaft, sides=20)
    B.cone((x, y, h - 0.85), r * 1.05, r * 1.3, 0.45, shaft, sides=20)
    B.cone((x, y, h - 0.4), r * 1.4, r * 1.4, 0.4, trim, sides=20)


def text(body, loc, size, color, emit=0.0, yaw=0.0, extrude=0.04):
    """글자 메시 (Black Han Sans, OFL). yaw 0 이면 -y 쪽에서 읽힘 (글자 정면이 -y)."""
    import os
    cu = bpy.data.curves.new("ds_txt", "FONT")
    cu.body = body
    cu.size = size
    cu.extrude = extrude
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    for f in (os.path.join(S.ROOT, "assets", "fonts", "BlackHanSans-Regular.ttf"), "/tmp/fonts/BlackHanSans-Regular.ttf"):
        if os.path.exists(f):
            cu.font = bpy.data.fonts.load(f, check_existing=True)
            break
    ob = S._link(bpy.data.objects.new("ds_txt", cu))
    ob.location = loc
    ob.rotation_euler = (math.radians(90), 0, math.radians(yaw))
    ob.data.materials.append(emit_mat("ds_txt_" + color.strip("#"), color, emit) if emit
                             else mat("ds_txtm_" + color.strip("#"), color, 0.35, spec=0.6))
    return ob


def light(loc, color, energy, radius=0.3, shadow=True, kind="POINT", rot=None, size=None, spot=None):
    L = bpy.data.lights.new("ds_light", kind)
    L.energy = energy
    L.color = tuple(S.hexcol(color)[:3])
    if kind == "AREA":
        L.shape = "RECTANGLE"
        L.size, L.size_y = size
    else:
        L.shadow_soft_size = radius
    if kind == "SPOT" and spot:
        L.spot_size = math.radians(spot)
        L.spot_blend = 0.25
    L.use_shadow = shadow
    ob = S._link(bpy.data.objects.new("ds_light", L))
    ob.location = loc
    if rot:
        ob.rotation_euler = rot
    return ob
