# -*- coding: utf-8 -*-
"""22편 먹물 모양 엔진 (cl_props.py 가 씀): 거리장(SDF)을 부드럽게 이어 붙여 매끈한 한 덩어리 메시를 만든다.

- 몸 전체가 이음매 없는 메시 하나라 부품끼리 면이 겹치지 않는다 (z-fighting 없음).
- flip(): 프레임마다 다른 메시를 지오메트리 노드로 한 장씩 골라 보여 준다. 고르는 번호는 물체의 키프레임이라
  shift_keys / props 의 delay 로 늦출 수 있고, 엔진이 키를 LINEAR 로 바꾸거나 모션 블러를 켜도 겹쳐 보이지 않는다.
- 만든 모양은 /tmp/cl_ink_cache 에 저장해 다음 렌더부터는 바로 읽는다.
"""
import hashlib
import inspect
import math
import os
import tempfile

import numpy as np

CACHE = os.path.join(tempfile.gettempdir(), "cl_ink_cache")


def ss(x, a, b):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def smin(a, b, k):
    h = np.maximum(k - np.abs(a - b), 0.0) / k
    return np.minimum(a, b) - h * h * k * 0.25


def cap(P, a, b, ra, rb):
    """끝 반지름이 다른 캡슐."""
    a, b = np.asarray(a, np.float32), np.asarray(b, np.float32)
    ab = b - a
    t = np.clip(((P - a) @ ab) / max(float(ab @ ab), 1e-9), 0, 1)
    d = P - a - t[..., None] * ab
    return np.sqrt((d * d).sum(-1)) - (ra + t * (rb - ra))


def ell(P, c, r):
    q = (P - np.asarray(c, np.float32)) / np.asarray(r, np.float32)
    k0 = np.sqrt((q * q).sum(-1)) + 1e-6
    q2 = q / np.asarray(r, np.float32)
    k1 = np.sqrt((q2 * q2).sum(-1)) + 1e-6
    return k0 * (k0 - 1.0) / k1


def field(prims, P):
    """prims: ("cap", a, b, ra, rb, k) / ("ell", c, r, k). k = 이어 붙는 부드러움."""
    d = None
    for p in prims:
        e = cap(P, *p[1:5]) if p[0] == "cap" else ell(P, *p[1:3])
        d = e if d is None else smin(d, e, p[-1])
    return d


def nets(fn, lo, hi, cell):
    """거리장 fn(P) 의 0 면을 사각 메시로 (surface nets). 상자 밖으로 나간 쪽(바닥 밑)은 열린 채로 둔다. -> (V, F)"""
    cell = np.broadcast_to(np.asarray(cell, np.float32), (3,))
    ax = [np.arange(lo[i], hi[i] + cell[i], cell[i], dtype=np.float32) for i in range(3)]
    G = np.stack(np.meshgrid(*ax, indexing="ij"), -1)
    D = fn(G).astype(np.float32)
    N = D.shape
    ins = D < 0
    C = tuple(n - 1 for n in N)
    acc, cnt = np.zeros(C + (3,), np.float32), np.zeros(C, np.float32)
    corners = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]

    def cs(A, o):
        return A[o[0]:o[0] + C[0], o[1]:o[1] + C[1], o[2]:o[2] + C[2]]
    for o in corners:
        for x in range(3):
            if o[x]:
                continue
            q = list(o)
            q[x] = 1
            a, b = cs(D, o), cs(D, q)
            m = (a < 0) != (b < 0)
            t = np.where(m, a / np.where(m, a - b, 1), 0)
            for y in range(3):
                acc[..., y] += m * (o[y] + (t if y == x else 0))
            cnt += m
    act = cnt > 0
    idx = -np.ones(C, np.int64)
    idx[act] = np.arange(int(act.sum()))
    ijk = np.argwhere(act)
    V = np.asarray(lo, np.float32) + (ijk + acc[act] / cnt[act][:, None]) * cell
    F = []
    for x in range(3):
        y, z = (x + 1) % 3, (x + 2) % 3
        sl0, sl1 = [slice(None)] * 3, [slice(None)] * 3
        sl0[x], sl1[x] = slice(0, -1), slice(1, None)
        a, b = ins[tuple(sl0)], ins[tuple(sl1)]
        e = np.argwhere(a != b)
        e = e[(e[:, y] > 0) & (e[:, z] > 0) & (e[:, y] < C[y]) & (e[:, z] < C[z])]
        if not len(e):
            continue
        fl = a[tuple(e.T)]

        def g(dy, dz):
            q = e.copy()
            q[:, y] -= dy
            q[:, z] -= dz
            return idx[tuple(q.T)]
        Q = np.stack([g(1, 1), g(0, 1), g(0, 0), g(1, 0)], 1)
        Q[~fl] = Q[~fl][:, ::-1]
        F.append(Q)
    F = np.concatenate(F) if F else np.zeros((0, 4), np.int64)
    # 0 면 위로 한 번 더 붙임 (매끈하게)
    h = float(cell.min()) * 0.5
    if len(V):
        d = fn(V)
        g_ = np.stack([fn(V + np.eye(3, dtype=np.float32)[i] * h) - fn(V - np.eye(3, dtype=np.float32)[i] * h) for i in range(3)], 1) / (2 * h)
        st = d[:, None] * g_ / np.maximum((g_ * g_).sum(1), 0.05)[:, None]
        V = V - np.clip(st, -cell * 0.5, cell * 0.5)
    return V, F


def ellipsoid(c, r, n=None, u=24, v=14, roll=0.0):
    """납작한 눈·입·점: 가운데 c, 반지름 r=(가로, 두께, 세로), n = 바깥 방향 (+y 가 기본). -> (V, F)"""
    V, F = [], []
    for j in range(v + 1):
        b = math.pi * j / v
        for i in range(u):
            a = 2 * math.pi * i / u
            V.append((math.sin(b) * math.cos(a), math.cos(b), math.sin(b) * math.sin(a)))
    for j in range(v):
        for i in range(u):
            F.append((j * u + i, j * u + (i + 1) % u, (j + 1) * u + (i + 1) % u, (j + 1) * u + i))
    V = np.asarray(V, np.float32) * np.asarray(r, np.float32)
    if roll:                                                        # 정면에서 기울임 (도)
        q = math.radians(roll)
        V = np.stack([V[:, 0] * math.cos(q) - V[:, 2] * math.sin(q), V[:, 1], V[:, 0] * math.sin(q) + V[:, 2] * math.cos(q)], 1)
    if n is not None:
        y = np.asarray(n, np.float32) / np.linalg.norm(n)
        x = np.cross(y, (0, 0, 1.0))
        x /= np.linalg.norm(x)
        z = np.cross(x, y)
        V = V @ np.stack([x, y, z]).astype(np.float32)
    return V + np.asarray(c, np.float32), np.asarray(F, np.int64)


def join(parts):
    """[(V, F, mat, A)] -> 한 메시 (V, F, mat 번호, A = 색 속성 rgb: r 보랏빛 테, g 물, b 밝음)."""
    Vs, Fs, Ms, As, n = [], [], [], [], 0
    for V, F, m, A in parts:
        Vs.append(V)
        Fs.append(F + n)
        Ms.append(np.full(len(F), m, np.int32))
        As.append(np.zeros((len(V), 3), np.float32) if A is None else A.astype(np.float32))
        n += len(V)
    return np.concatenate(Vs).astype(np.float32), np.concatenate(Fs).astype(np.int32), np.concatenate(Ms), np.concatenate(As)


def pmap(fn, n):
    """fn(0..n-1) 을 스레드로 나눠 계산 (numpy 는 스레드에서 동시에 돎)."""
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(min(4, os.cpu_count() or 1)) as ex:
        return list(ex.map(fn, range(n)))


def cached(key, fn, deps=()):
    """key(문자열)로 저장해 두고 다시 쓰는 계산. fn() -> [메시 (V, F, M, A)]. fn·deps 의 코드가 바뀌면 다시 계산."""
    src = "".join(inspect.getsource(f) for f in (field, cap, ell, smin, nets, ellipsoid, join, fn) + tuple(deps))
    h = hashlib.md5((src + key).encode()).hexdigest()[:16]
    p = os.path.join(CACHE, h + ".npz")
    try:
        z = np.load(p)
        return [tuple(z["%s%d" % (c, i)] for c in "VFMA") for i in range(int(z["n"]))]
    except Exception:
        pass
    fr = fn()
    os.makedirs(CACHE, exist_ok=True)
    tmp = "%s.%d.tmp.npz" % (p, os.getpid())
    np.savez(tmp, n=len(fr), **{"%s%d" % (c, i): a for i, m in enumerate(fr) for c, a in zip("VFMA", m)})
    os.replace(tmp, p)
    return fr


# ------------------------------------------------------------------ Blender 쪽
def _hex(c):
    import sets as S
    return S.hexcol(c)


def ink_mat(name="ink", ink="#1a1030", rim="#8a4dff", water="#86dcff", light="#ffffff", sheen="#452a85", rough=0.14):
    """먹물 재질 (불투명): 가장자리로 갈수록 보랏빛 윤기, 속성 clA (r 보라 테, g 맑은 물, b 밝음) 로 색이 바뀜."""
    import bpy
    import proplib
    key = ("cl_" + name, rough, 0.0)
    if key in proplib._MATS:
        return proplib._MATS[key]
    m = bpy.data.materials.new("cl_" + name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    at = nt.nodes.new("ShaderNodeAttribute")
    at.attribute_name = "clA"
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(at.outputs["Color"], sep.inputs[0])
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    rmp = nt.nodes.new("ShaderNodeMapRange")                       # 가장자리 보랏빛 (완만하게)
    rmp.interpolation_type = "SMOOTHSTEP"
    rmp.inputs["From Min"].default_value, rmp.inputs["From Max"].default_value = 0.25, 1.0
    rmp.inputs["To Max"].default_value = 0.75
    nt.links.new(lw.outputs["Facing"], rmp.inputs["Value"])
    mx = nt.nodes.new("ShaderNodeMath")
    mx.operation = "MAXIMUM"
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    xyz = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Normal"], xyz.inputs[0])

    def rng(val, a, b, lo, hi):
        n = nt.nodes.new("ShaderNodeMapRange")
        n.interpolation_type = "SMOOTHSTEP"
        for s_, v_ in (("From Min", a), ("From Max", b), ("To Min", lo), ("To Max", hi)):
            n.inputs[s_].default_value = v_
        nt.links.new(val, n.inputs["Value"])
        return n.outputs["Result"]
    fl = nt.nodes.new("ShaderNodeMath")                             # 바닥처럼 평평한 윗면은 보랏빛 윤기를 줄임 (비스듬히 봐도 먹색)
    fl.operation = "MULTIPLY"
    nt.links.new(rmp.outputs["Result"], fl.inputs[0])
    nt.links.new(rng(xyz.outputs[2], 0.75, 0.97, 1.0, 0.12), fl.inputs[1])
    nt.links.new(fl.outputs[0], mx.inputs[0])
    nt.links.new(sep.outputs[0], mx.inputs[1])

    def mix(fac, a, c):
        n = nt.nodes.new("ShaderNodeMix")
        n.data_type = "RGBA"
        nt.links.new(fac, n.inputs[0])
        for sock, v in ((n.inputs[6], a), (n.inputs[7], c)):
            if isinstance(v, str):
                sock.default_value = _hex(v)
            else:
                nt.links.new(v, sock)
        return n.outputs[2]
    dt = nt.nodes.new("ShaderNodeVectorMath")                       # 왼쪽 위에서 비치는 부드러운 윤기 (둥근 덩어리감)
    dt.operation = "DOT_PRODUCT"
    dt.inputs[1].default_value = (0.42, 0.55, 0.72)
    nt.links.new(geo.outputs["Normal"], dt.inputs[0])
    gm = nt.nodes.new("ShaderNodeMath")
    gm.operation = "MULTIPLY"
    nt.links.new(rng(dt.outputs["Value"], 0.45, 1.0, 0.0, 0.8), gm.inputs[0])
    nt.links.new(rng(xyz.outputs[2], 0.9, 0.99, 1.0, 0.25), gm.inputs[1])
    gl = gm.outputs[0]
    col = mix(sep.outputs[2], mix(sep.outputs[1], mix(mx.outputs[0], mix(gl, ink, sheen), rim), water), light)
    nt.links.new(col, b.inputs["Base Color"])
    nt.links.new(col, b.inputs["Emission Color"])
    es = nt.nodes.new("ShaderNodeMath")                              # 은은한 자체 빛: 밤 장면에서도 형태가 보이게
    es.operation = "MULTIPLY_ADD"
    nt.links.new(sep.outputs[2], es.inputs[0])
    es.inputs[1].default_value, es.inputs[2].default_value = 2.5, 0.28
    nt.links.new(es.outputs[0], b.inputs["Emission Strength"])
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.5
    proplib._MATS[key] = m
    return m


def mesh_ob(k, meshes, mats, name):
    """메시 (또는 여러 메시를 잇고 점마다 번호 fr)를 k.root 아래 물체로."""
    import bpy
    V, F, M, A, R = [], [], [], [], []
    n = 0
    for i, (v, f, m, a) in enumerate(meshes):
        V.append(v), F.append(f + n), M.append(m), A.append(a), R.append(np.full(len(v), i, np.int32))
        n += len(v)
    V, F, M, A, R = (np.concatenate(x) for x in (V, F, M, A, R))
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(V))
    me.vertices.foreach_set("co", V.astype(np.float32).ravel())
    me.loops.add(F.size)
    me.loops.foreach_set("vertex_index", F.astype(np.int32).ravel())
    me.polygons.add(len(F))
    me.polygons.foreach_set("loop_start", np.arange(0, F.size, 4, dtype=np.int32))
    for m in mats:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", M.astype(np.int32))
    me.update(calc_edges=True)
    me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
    at = me.attributes.new("clA", "FLOAT_COLOR", "POINT")
    at.data.foreach_set("color", np.concatenate([A, np.ones((len(A), 1))], 1).astype(np.float32).ravel())
    if len(meshes) > 1:
        fr = me.attributes.new("fr", "INT", "POINT")
        fr.data.foreach_set("value", R)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = k.root
    return ob


def flip(k, meshes, mats, name, f0=1, loop=0):
    """프레임 f0 부터 메시를 한 장씩 (앞은 첫 장, 끝난 뒤는 마지막 장 그대로). loop > 0 이면 그 프레임 주기로 반복."""
    import bpy
    ob = mesh_ob(k, meshes, mats, name)
    if len(meshes) < 2:
        return ob
    ng = bpy.data.node_groups.get("cl_flip")
    if ng is None:
        ng = bpy.data.node_groups.new("cl_flip", "GeometryNodeTree")
        ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
        ng.interface.new_socket("Frame", in_out="INPUT", socket_type="NodeSocketFloat")
        ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
        gi, go = ng.nodes.new("NodeGroupInput"), ng.nodes.new("NodeGroupOutput")
        na = ng.nodes.new("GeometryNodeInputNamedAttribute")
        na.data_type = "INT"
        na.inputs["Name"].default_value = "fr"
        rd = ng.nodes.new("ShaderNodeMath")
        rd.operation = "ROUND"
        ng.links.new(gi.outputs[1], rd.inputs[0])
        cm = ng.nodes.new("ShaderNodeMath")
        cm.operation = "COMPARE"
        cm.inputs[2].default_value = 0.4
        ng.links.new(rd.outputs[0], cm.inputs[0])
        ng.links.new(na.outputs["Attribute"], cm.inputs[1])
        inv = ng.nodes.new("ShaderNodeMath")
        inv.operation = "SUBTRACT"
        inv.inputs[0].default_value = 1.0
        ng.links.new(cm.outputs[0], inv.inputs[1])
        dl = ng.nodes.new("GeometryNodeDeleteGeometry")
        dl.domain = "POINT"
        ng.links.new(gi.outputs[0], dl.inputs[0])
        ng.links.new(inv.outputs[0], dl.inputs["Selection"])
        ng.links.new(dl.outputs[0], go.inputs[0])
    md = ob.modifiers.new("flip", "NODES")
    md.node_group = ng
    sid = [s.identifier for s in ng.interface.items_tree if s.name == "Frame"][0]
    path = 'modifiers["flip"].properties.inputs.%s.value' % sid
    import tw_props as T
    n = len(meshes)
    sock = getattr(md.properties.inputs, sid)                       # Blender 5 의 지오메트리 노드 입력 자리
    for f, v in ((f0, 0.0), (f0 + (loop or n - 1), float(loop or n - 1))):
        sock.value = v
        ob.keyframe_insert(path, frame=f)
    T._interp(ob, "LINEAR", cyc=bool(loop))
    return ob


def sway(ob, disp, n=48):
    """제자리 숨쉬기: 모양 키 둘을 sin, sin2 로 흔듦 (n 프레임 주기, 1프레임째 = 원래 모양). disp(V, i) -> 움직인 만큼."""
    me = ob.data
    V = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", V)
    V = V.reshape(-1, 3)
    ob.shape_key_add(name="Basis")
    for i in range(2):
        kb = ob.shape_key_add(name="sw%d" % i)
        kb.slider_min, kb.slider_max = -1.0, 1.0
        kb.data.foreach_set("co", (V + disp(V, i)).astype(np.float32).ravel())
        for j in range(0, 25):
            f = 1 + j * n / 24.0
            kb.value = math.sin(2 * math.pi * (i + 1) * j / 24.0)
            kb.keyframe_insert("value", frame=f)
    import tw_props as T
    T._interp(me.shape_keys, "LINEAR", cyc=True)
