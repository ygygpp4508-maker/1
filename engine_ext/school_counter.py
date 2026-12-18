# -*- coding: utf-8 -*-
"""8편: 머리 위 "친구 N명" 글자 (blender_render.py 가 불러 씀).

bake 프레임의 actors[name]["fr"] = [N, state], ["top"] = 머리 꼭대기 z.
state: g 초록 / f 가짜(초록인데 가끔 회색 지직) / x 회색 / r 빨강.
글자마다 검정 테두리(곡선 offset 으로 두껍게 한 뒷판)를 붙여 어느 배경에서도 읽히게 함. 카메라를 바라봄.
"""
import math
import os

import bpy

import sets as S

FONT = os.path.join(S.ROOT, "assets", "fonts", "BlackHanSans-Regular.ttf")
COL = {"g": "#5cf08a", "x": "#a9adb5", "r": "#ff5a5a", "f": "#5cf08a"}
_font = [None]
OBJ = {}          # (name, N, colorkey) -> root empty
NAMES = []
_mats = {}


def _mat(key):
    if key in _mats:
        return _mats[key]
    m = bpy.data.materials.new("hbc_" + key)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    c = S.hexcol(COL.get(key, "#111111") if key != "k" else "#0b0b0f")
    em.inputs["Color"].default_value = c
    em.inputs["Strength"].default_value = 1.6 if key == "g" else (1.0 if key != "k" else 0.0)
    nt.links.new(em.outputs[0], out.inputs[0])
    _mats[key] = m
    return m


def _text(body, mat, offset=0.0, z=0.0):
    if _font[0] is None:
        _font[0] = bpy.data.fonts.load(FONT, check_existing=True)
    cu = bpy.data.curves.new("hbc_t", "FONT")
    cu.body = body
    cu.font = _font[0]
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    cu.size = 1.0
    cu.offset = offset
    cu.extrude = 0.0
    cu.resolution_u = 6
    ob = bpy.data.objects.new("hbc_t", cu)
    bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(mat)
    ob.location = (0, 0, z)
    ob.visible_shadow = False
    try:
        ob.visible_diffuse = ob.visible_glossy = False
    except Exception:
        pass
    return ob


def _make(name, n, key):
    k = (name, n, key)
    if k in OBJ:
        return OBJ[k]
    root = bpy.data.objects.new("hbc_%s_%d_%s" % (name, n, key), None)
    bpy.context.scene.collection.objects.link(root)
    body = "친구 %d명" % n
    front = _text(body, _mat(key), 0.0, 0.0)
    back = _text(body, _mat("k"), 0.075, 0.0)
    front.parent = root
    back.parent = root
    front.location = (0, 0, 0.0)
    back.location = (0, -0.03, 0.0)       # 뒤쪽 (root 의 +y 가 카메라 쪽)
    front.rotation_euler = back.rotation_euler = (math.radians(90), 0, math.radians(180))
    for o in (root, front, back):
        o.hide_render = True
    OBJ[k] = (root, [front, back])
    return OBJ[k]


def build(frames, rigs):
    names = set()
    for fr in frames:
        for name, st in fr["actors"].items():
            if "fr" in st:
                names.add(name)
                n, s = st["fr"]
                _make(name, n, "x" if s == "x" else ("r" if s == "r" else "g"))
                if s == "f":
                    _make(name, n, "x")
    NAMES[:] = sorted(names)


def _flick(t):
    """가짜 친구 숫자: 1.6초마다 0.22초 정도 회색으로 지직."""
    u = (t * 0.62) % 1.0
    return 0.55 < u < 0.69 or 0.73 < u < 0.77


def update(fr, t):
    for (name, n, key), (root, objs) in OBJ.items():
        for o in [root] + objs:
            o.hide_render = True
    cam = fr["cam"]["pos"]
    placed = []
    for name in NAMES:
        st = fr["actors"].get(name)
        if not st or "fr" not in st or not st.get("vis", True):
            continue
        n, s = st["fr"]
        key = {"x": "x", "r": "r"}.get(s, "g")
        jx = 0.0
        if s == "f" and _flick(t):
            key = "x"
            jx = 0.08 * math.sin(t * 90.0)
        root, objs = OBJ.get((name, n, key), (None, None))
        if root is None:
            continue
        x, y, _z = st["loc"]
        sc = st.get("tall", 1.0)
        dx, dy = cam[0] - x, cam[1] - y
        dist = math.sqrt(dx * dx + dy * dy + (cam[2] - st.get("top", 6.0)) ** 2)
        size = max(0.32, min(2.4, 0.042 * dist)) * max(0.85, sc) ** 0.25      # 화면에서 늘 비슷한 크기
        z = st.get("top", 6.0) + 0.55 * size
        yaw = math.atan2(dy, dx) - math.pi / 2          # 글자 앞면(-y)이 카메라를 향하게
        placed.append([dist, x + jx, y, z, size, yaw, root, objs])
    # 겹침 방지: 화면에서 겹치는 숫자는 먼 쪽을 위로 올린다
    placed.sort(key=lambda p: p[0])
    cx, cy, cz = cam
    done = []
    for p in placed:
        dist, x, y, z, size, yaw, root, objs = p
        for _ in range(4):
            hit = False
            for q in done:
                dq = q[0]
                rx, ry = math.cos(yaw), math.sin(yaw)     # 화면 가로 방향
                u1 = ((x - cx) * rx + (y - cy) * ry) / max(dist, 0.1)
                u2 = ((q[1] - cx) * rx + (q[2] - cy) * ry) / max(dq, 0.1)
                v1, v2 = (z - cz) / max(dist, 0.1), (q[3] - cz) / max(dq, 0.1)
                w = 1.9 * (size / max(dist, 0.1) + q[4] / max(dq, 0.1))
                h = 0.55 * (size / max(dist, 0.1) + q[4] / max(dq, 0.1))
                if abs(u1 - u2) < w and abs(v1 - v2) < h:
                    z = cz + (v2 + 1.05 * h) * dist
                    hit = True
            if not hit:
                break
        done.append((dist, x, y, z, size))
        root.location = (x, y, z)
        root.rotation_euler = (0, 0, yaw)
        root.scale = (size,) * 3
        for o in [root] + objs:
            o.hide_render = False
