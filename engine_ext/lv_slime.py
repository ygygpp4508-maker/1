# -*- coding: utf-8 -*-
"""32편 "레벨이 거꾸로 내려가는 용사" 마스코트 아기 슬라임. 전부 직접 모델링 (2026-12, 상업용 OK, 글자 없음).
완전 오리지널: 새싹이 하나 돋은 복숭앗빛 찹쌀떡. 뾰족한 물방울 모양, 크게 웃는 입, 흰 동그란 눈은 쓰지 않음.

kw_props2.py 와 같은 방식: kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (lv_slime_install.py).
원점 = 바닥 가운데, 앞 = +y (카메라 쪽), 앞에서 보면 +x 가 화면 왼쪽. 키프레임은 장면 첫 프레임 = 1 기준.
말랑한 움직임은 물체의 위치·회전·크기 키만 쓴다 (모양 키는 props 의 delay / shift_keys 가 늦추지 못함).
반짝임(z-fighting) 방지: 얼굴 부품은 몸 면에서 볼록하게 솟아 가장자리가 몸 속으로 들어감. 반투명 재질 없음.
"""
import math

import game_props as G
import tw_props as T

_tube, _mesh, _pivot, _keys = G._tube, G._mesh, T._pivot, T._keys
TAU = 2 * math.pi

# ------------------------------------------------------------------ 색
PEACH_DK, PEACH, PEACH_LT = "#ff8a5e", "#ffa878", "#ffbf98"
BLUSH, BEAN, SHINE = "#ff7f8c", "#2b1d22", "#fffdf6"
MOUTH, TONGUE, BROW = "#8c3440", "#ff8f94", "#7a3d33"
LEAF, LEAF_LT, STEM = "#6fbf4a", "#93d765", "#5aa23e"
GOLD, GOLD_HI = "#ffc93f", "#ffe08a"

# ------------------------------------------------------------------ 몸 치수 (폭 1.8 기준)
RX, RY, ZC, HU, HD = 0.90, 0.82, 0.42, 0.72, 0.40           # 반지름 x, y, 가장 넓은 높이, 위·아래 높이


def _lin(h):
    c = [int(h[i:i + 2], 16) / 255.0 for i in (1, 3, 5)]
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c) + (1.0,)


def _g(x, s):
    return math.exp(-(x / s) ** 2)


def _smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ 몸
def _surf(a, t, puff=0.0, grow=0.0):
    """몸 면: a = 앞(+y)에서 +x 쪽으로 도는 각, t = -90(바닥)..90(꼭대기) 도. puff 볼 부풀림, grow 바깥으로 키움."""
    c, s = math.cos(t), math.sin(t)
    if s >= 0:
        r, z = c ** 0.90, ZC + (HU + grow) * s ** 1.04
    else:                                                    # 바닥은 찹쌀떡처럼 납작하게 눌림
        r, z = c ** 0.52, ZC - HD * (-s) ** 0.80
    z -= 0.055 * _g(r, 0.17) if s > 0 else 0.0               # 새싹 자리의 옴폭한 곳
    x, y = (RX + grow) * r * math.sin(a), (RY + grow) * r * math.cos(a)
    if puff and y > 0:
        b = puff * (_g(x - 0.52, 0.27) + _g(x + 0.52, 0.27)) * _g(z - 0.42, 0.24)
        x, y = x + 0.75 * b * (1 if x > 0 else -1), y + b
    return x, y, z


def _shell(puff=0.0, grow=0.0, na=96, nt=56):
    V = [(0, 0, _surf(0, -math.pi / 2, puff, grow)[2])]
    for j in range(1, nt):
        t = -math.pi / 2 + math.pi * j / nt
        V += [_surf(TAU * i / na, t, puff, grow) for i in range(na)]
    V.append((0, 0, _surf(0, math.pi / 2, puff, grow)[2]))
    F = [(0, 1 + (i + 1) % na, 1 + i) for i in range(na)]
    for j in range(nt - 2):
        b = 1 + j * na
        F += [(b + i, b + (i + 1) % na, b + na + (i + 1) % na, b + na + i) for i in range(na)]
    b, e = 1 + (nt - 2) * na, len(V) - 1
    F += [(b + i, b + (i + 1) % na, e) for i in range(na)]
    return V, F


def _mochi_mat():
    """아래는 짙고 위는 뽀얀 복숭앗빛, 부드러운 광 (불투명)."""
    import bpy
    m = bpy.data.materials.new("lv_slime_body")
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    p.inputs["Roughness"].default_value = 0.36
    p.inputs["Specular IOR Level"].default_value = 0.4
    tc, sp, rp = (nt.nodes.new("ShaderNode" + n) for n in ("TexCoord", "SeparateXYZ", "ValToRGB"))
    e = rp.color_ramp.elements
    e[0].position, e[0].color = 0.05, _lin(PEACH_DK)
    e[1].position, e[1].color = 0.98, _lin(PEACH_LT)
    e.new(0.42).color = _lin(PEACH)
    nt.links.new(tc.outputs["Generated"], sp.inputs[0])
    nt.links.new(sp.outputs["Z"], rp.inputs[0])
    nt.links.new(rp.outputs[0], p.inputs["Base Color"])
    return m


def _rim_mat():
    """금빛 테: 앞면을 지우고 뒷면만 그리는 껍데기라 어느 쪽에서 봐도 몸 둘레에 고른 테로 보임."""
    import bpy
    m = bpy.data.materials.new("lv_slime_rim")
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = _lin(GOLD)
    p.inputs["Roughness"].default_value = 0.8
    p.inputs["Emission Color"].default_value = _lin(GOLD)
    p.inputs["Emission Strength"].default_value = 0.75
    m.use_backface_culling = True
    return m


class _Face:
    """몸 면 위의 자리를 앞에서 찾아 부품을 붙이는 도우미."""

    def __init__(self, puff, fk):
        from mathutils.bvhtree import BVHTree
        self.tree = BVHTree.FromPolygons(*_shell(puff))
        self.fk = fk                                         # 이목구비 배율

    def at(self, x, z):
        from mathutils import Vector
        p, n, _, _ = self.tree.ray_cast(Vector((x, 5, z)), Vector((0, -1, 0)))
        return p, (n if n.y > 0 else -n)

    def pivot(self, k, name, x, z, fn, sink=0.0):
        p, n = self.at(x, z)
        r = n.to_track_quat("Y", "Z").to_euler()
        return _pivot(k, name, tuple(p - n * sink), fn, rot=tuple(math.degrees(v) for v in r))

    def patch(self, k, x0, z0, w, h, up, color, rough=0.6, shape=None):
        """면에 붙은 볼록한 무늬 (반폭 w, 반높이 h). 가장자리는 몸 속으로 들어감."""
        na, nr = 40, 8
        V, F = [], []
        for j in range(nr + 1):
            q = j / nr
            for i in range(na):
                a = TAU * i / na
                ux, uz = shape(a) if shape else (math.cos(a), math.sin(a))
                p, n = self.at(x0 + w * q * ux, z0 + h * q * uz)
                V.append(tuple(p + n * (up * (1 - q ** 4) - 0.03 * q ** 4)))
        F = [(j * na + i, j * na + (i + 1) % na, (j + 1) * na + (i + 1) % na, (j + 1) * na + i) for j in range(1, nr) for i in range(na)]
        F += [(0, na + i, na + (i + 1) % na) for i in range(na)]
        return _mesh(k, V, F, color, rough)

    def line(self, k, pts, r, color, up=0.012):
        """면을 따라가는 도톰한 선 (둥근 끝)."""
        n = 6 * (len(pts) - 1)
        Q = []
        for i in range(n + 1):
            u = i / n * (len(pts) - 1)
            j = min(int(u), len(pts) - 2)
            p = [pts[max(0, min(len(pts) - 1, j + d))] for d in (-1, 0, 1, 2)]
            f = u - j
            Q.append([0.5 * (2 * p[1][c] + (p[2][c] - p[0][c]) * f + (2 * p[0][c] - 5 * p[1][c] + 4 * p[2][c] - p[3][c]) * f * f
                             + (3 * p[1][c] - p[0][c] - 3 * p[2][c] + p[3][c]) * f ** 3) for c in (0, 1)])
        P = []
        for x, z in Q:
            p, m = self.at(x, z)
            P.append(tuple(p + m * up))
        R = [r * max(0.25, min(1.0, math.sqrt(max(0.0, 1 - (1 - min(1.0, min(i, n - i) / 2.5)) ** 2)))) for i in range(n + 1)]
        return _tube(k, P, R, color, sides=14, rough=0.5)


# ------------------------------------------------------------------ 이목구비
EX, EZ = 0.30, 0.565


def _bean(k, s, brave=False):
    """까만 콩 눈 (원점 = 몸 면, 앞 +y)."""
    w, h = (0.098, 0.128) if not brave else (0.106, 0.124)
    k.sphere(1.0, (0, 0.012 * s, 0), BEAN, scale=(w * s, 0.062 * s, h * s), rough=0.22)

    def shine(q):
        q.sphere(1.0, (0.034 * s, 0.060 * s, 0.050 * s), SHINE, scale=(0.034 * s, 0.022 * s, 0.038 * s), rough=0.3, emit=0.35)
        q.sphere(1.0, (-0.036 * s, 0.058 * s, -0.048 * s), SHINE, scale=(0.017 * s, 0.014 * s, 0.019 * s), rough=0.3, emit=0.35)
    _pivot(k, "shine", (0, 0, 0), shine)


def _face(k, F, mood):
    """표정을 붙이고 깜빡일 눈 마디를 돌려줌."""
    s, eyes = F.fk, []
    for sx in (1, -1):
        X = sx * EX
        if mood == "happy":                                  # 반달눈
            F.line(k, [(X - 0.115 * s, EZ - 0.045 * s), (X - 0.065 * s, EZ + 0.035 * s), (X, EZ + 0.062 * s), (X + 0.065 * s, EZ + 0.035 * s), (X + 0.115 * s, EZ - 0.045 * s)], 0.031 * s, BEAN)
        else:
            eyes.append(F.pivot(k, "eye", X, EZ, lambda q: _bean(q, s, mood == "brave")))
        F.patch(k, sx * 0.555, 0.40, 0.125, 0.078, 0.052 * s, BLUSH, 0.7)
        if mood == "angry":                                  # 안쪽이 내려간 짧은 눈썹
            F.line(k, [(X - sx * 0.12 * s, EZ + 0.150 * s), (X, EZ + 0.190 * s), (X + sx * 0.11 * s, EZ + 0.245 * s)], 0.031 * s, BROW, 0.018)
        elif mood == "brave":
            F.line(k, [(X - sx * 0.12 * s, EZ + 0.172 * s), (X, EZ + 0.205 * s), (X + sx * 0.12 * s, EZ + 0.215 * s)], 0.034 * s, BROW, 0.018)
    M = 0.405
    if mood in ("happy", "leap"):                            # 작게 벌린 입 (아래가 둥근 반달)
        w, h = (0.105, 0.115) if mood == "happy" else (0.085, 0.105)

        def half(a):
            c, d = math.cos(a), math.sin(a)
            return (abs(c) ** 0.8 * (1 if c > 0 else -1), 0.38 * abs(d) ** 0.7 if d > 0 else -abs(d) ** 1.0)
        F.patch(k, 0, M + 0.02, w * s, h * s, 0.030, MOUTH, 0.6, half)
        F.patch(k, 0, M - 0.030 * s, 0.6 * w * s, 0.030 * s, 0.056, TONGUE, 0.6)
    elif mood == "angry":                                    # 뾰로통한 입
        F.line(k, [(-0.058 * s, M - 0.012), (0, M + 0.030 * s), (0.058 * s, M - 0.012)], 0.025 * s, MOUTH)
    elif mood == "brave":                                    # 앙다문 입
        F.line(k, [(-0.075 * s, M + 0.012 * s), (0, M - 0.002), (0.075 * s, M + 0.012 * s)], 0.027 * s, MOUTH)
    else:
        F.line(k, [(-0.064 * s, M + 0.026 * s), (-0.034 * s, M - 0.010 * s), (0, M - 0.022 * s), (0.034 * s, M - 0.010 * s), (0.064 * s, M + 0.026 * s)], 0.024 * s, MOUTH)
    return eyes


# ------------------------------------------------------------------ 새싹
def _leaf(k, L, W, color):
    """도톰한 둥근 잎 (뿌리 = 원점, +x 로 뻗고 끝이 살짝 처짐)."""
    ns, nq = 18, 16
    V, F = [], []
    for i in range(ns + 1):
        u = i / ns
        w = W * math.sin(math.pi * min(1.0, 0.04 + 0.96 * u) ** 0.85) ** 0.75 if 0 < i < ns else 0.004
        x, z = L * u, 0.34 * L * math.sin(1.9 * u)
        for j in range(nq):
            a = TAU * j / nq
            y = w * math.cos(a)
            V.append((x, y, z + 0.034 * (w / W) * math.sin(a) + 0.22 * y * y / W))
    F = [(i * nq + j, i * nq + (j + 1) % nq, (i + 1) * nq + (j + 1) % nq, (i + 1) * nq + j) for i in range(ns) for j in range(nq)]
    F += [tuple(range(nq))[::-1], tuple(range(ns * nq, (ns + 1) * nq))]
    return _mesh(k, V, F, color, 0.5)


def _sprout(k):
    """줄기 하나에 잎 두 장 (크기가 조금 다름). 원점 = 뿌리."""
    _tube(k, [(0, 0, -0.06), (0.004, 0, 0.04), (0.014, 0, 0.12), (0.010, 0, 0.185)], [0.040, 0.034, 0.030, 0.026], STEM, sides=14, rough=0.55)
    _pivot(k, "leafL", (0.006, 0, 0.165), lambda q: _leaf(q, 0.31, 0.105, LEAF_LT), rot=(0, 0, 14))
    _pivot(k, "leafR", (0.012, 0, 0.165), lambda q: _leaf(q, 0.24, 0.085, LEAF), rot=(0, 0, 192))


# ------------------------------------------------------------------ 움직임
def _shear(s):
    """밑은 바닥에 붙인 채 위를 옆(+x)으로 s 만큼 미는 변형을 회전-크기-회전 두 마디로 (s = 0 근처에서도 매끈)."""
    d = s / 2.0
    phi = math.atan2(d, 1.0)
    return phi, (1 + d, 1.0, 1 - d)


def _slime(k, mood, pose, N, loop=True, size=1.0, fk=1.0, puff=0.0, blinks=(), rim=False):
    """pose(f) -> dict(z 뜬 높이, q 세로 배율 - 1, s 옆 쏠림, yaw, bud 새싹 기울기, bow 새싹 앞뒤)."""
    top = _surf(0, math.pi / 2)[2]
    H = {}

    def body(q):
        V, F = _shell(puff)
        ob = _mesh(q, V, F, PEACH, 0.36)
        ob.data.materials.clear()
        ob.data.materials.append(_mochi_mat())
        H["eyes"] = _face(q, _Face(puff, fk), mood)
        H["bud"] = _pivot(q, "bud", (0, 0, top), lambda c: _pivot(c, "bud_in", (0, 0, 0), _sprout, scale=1.22))
        if rim:
            V, F = _shell(puff, 0.06)
            r = _mesh(q, V, F, GOLD, 0.8)
            r.name = "rim_shell"
            r.data.flip_normals()
            r.data.materials.clear()
            r.data.materials.append(_rim_mat())
            H["rim"] = r

    def inner(q):
        H["in"] = _pivot(q, "squash", (0, 0, 0), body)

    def outer(q):
        H["out"] = _pivot(q, "shear", (0, 0, 0), inner)
    H["top"] = _pivot(k, "slime", (0, 0, 0), outer, scale=size)

    fr = list(range(1, N + 2)) if loop else list(range(1, N + 1))
    K = {a: [] for a in ("loc", "yaw", "or", "os", "is", "bud")}
    for f in fr:
        g = (f - 1) % N + 1 if loop else f
        p = dict(z=0.0, q=0.0, s=0.0, yaw=0.0, bud=0.0, bow=0.0)
        p.update(pose(g))
        phi, so = _shear(p["s"])
        zs = 1 + p["q"]
        w = zs ** -0.5                                       # 눌리면 옆으로 퍼짐 (부피 유지)
        K["loc"].append((f, (0, 0, p["z"] * size)))
        K["yaw"].append((f, (0, 0, math.radians(p["yaw"]))))
        K["or"].append((f, (0, phi + math.pi / 4, 0)))
        K["os"].append((f, so))
        K["is"].append((f, (w, w, zs)))
        K["bud"].append((f, (math.radians(p["bow"]), math.radians(p["bud"]), 0)))
    H["in"].rotation_euler = (0, -math.pi / 4, 0)
    for ob, attr, key in ((H["top"], "location", "loc"), (H["top"], "rotation_euler", "yaw"), (H["out"], "rotation_euler", "or"),
                          (H["out"], "scale", "os"), (H["in"], "scale", "is"), (H["bud"], "rotation_euler", "bud")):
        _keys(ob, attr, K[key], "LINEAR", cyc=loop)
    if blinks:
        for e in H["eyes"]:
            sq = {1: 1.0, N + 1: 1.0}
            for b in blinks:
                sq.update({b: 1.0, b + 1: 0.5, b + 2: 0.2, b + 3: 0.2, b + 4: 0.6, b + 5: 1.0})
            _keys(e, "scale", [(f, (1 + 0.12 * (1 - v), 1, v)) for f, v in sorted(sq.items())], "LINEAR", cyc=loop)
            for c in e.children:                             # 감는 동안 눈 속 흰 빛은 지움
                if c.name.startswith("shine"):
                    _keys(c, "scale", [(f, (max(0.0, (v - 0.5) * 2),) * 3) for f, v in sorted(sq.items())], "LINEAR", cyc=loop)


def _w(f, N, n=1, ph=0.0):
    return math.sin(TAU * (n * (f - 1) / N + ph))


def _idle(f, a=1.0):
    return dict(q=a * (0.055 * _w(f, 48, 2) + 0.018 * _w(f, 48, 4, 0.2)), s=a * 0.05 * _w(f, 48, 1), bud=a * 7 * _w(f, 48, 1, -0.10), bow=a * 4 * _w(f, 48, 2, -0.15))


def lv_slime(k):
    """말랑말랑 숨 쉬듯 출렁 (폭 1.8, 몸 높이 1.14, 새싹까지 약 1.45). 48 반복, 한 번 깜빡."""
    _slime(k, "idle", _idle, 48, blinks=(30,))


def lv_slime_hop(k):
    """제자리 통통 (24 반복, 최고 높이 0.85, 공중 5~16, 바닥에 닿는 프레임 17)."""
    def pose(f):
        if f <= 5:                                           # 웅크림 -> 튀어 오름
            u = (f - 1) / 4.0
            q, z = -0.10 - 0.16 * math.sin(math.pi * min(1.0, u * 1.1)) + 0.30 * _smooth((u - 0.55) / 0.45), 0.0
        elif f <= 16:
            u = (f - 5) / 12.0
            z, q = 0.85 * 4 * u * (1 - u), 0.20 - 0.26 * math.sin(math.pi * u) ** 0.8 + 0.06 * u
        else:                                                # 폭 눌렸다가 되돌아옴
            z, q = 0.0, (0.10, -0.20, -0.29, -0.20, -0.02, 0.07, 0.03, -0.05)[f - 17]
        v = math.cos(math.pi * (f - 5) / 12.0) if 5 <= f <= 17 else 0.0
        return dict(z=z, q=q, bow=-10 * v, bud=5 * _w(f, 24, 1, -0.1))
    _slime(k, "idle", pose, 24)


def lv_slime_happy(k):
    """반달눈으로 좌우로 흔들흔들 (48 반복, 두 번 왕복)."""
    def pose(f):
        return dict(s=0.24 * _w(f, 48, 2), q=0.055 * _w(f, 48, 4, -0.25) - 0.01, yaw=7 * _w(f, 48, 2, -0.04), bud=16 * _w(f, 48, 2, -0.12), bow=5 * _w(f, 48, 4))
    _slime(k, "happy", pose, 48)


def lv_slime_angry(k):
    """볼을 부풀리고 찡그림 (48 반복): 빵빵해졌다가 부르르."""
    def pose(f):
        u = (f - 1) / 48.0
        big = _smooth(u / 0.35) * (1 - _smooth((u - 0.80) / 0.20))
        tr = _smooth((u - 0.36) / 0.08) * (1 - _smooth((u - 0.70) / 0.08))
        return dict(q=0.10 * big - 0.05 * (1 - big), s=0.045 * tr * math.sin(TAU * (f - 1) / 6.0), bud=9 * tr * math.sin(TAU * (f - 2) / 6.0), bow=6 * big)
    _slime(k, "angry", pose, 48, puff=0.13)


def lv_slime_leap(k):
    """1->16 납작하게 웅크렸다가(5~6) 길쭉하게 펴며 뜀(8~9 가장 길쭉), 뒤로는 살짝 길쭉한 채 멈춤. 높이 이동은 장면이 7 프레임부터."""
    Q = [0.0, -0.10, -0.26, -0.40, -0.47, -0.45, -0.05, 0.42, 0.50, 0.44, 0.35, 0.27, 0.21, 0.17, 0.15, 0.15]
    B = [0, 3, 7, 11, 13, 12, -10, -22, -20, -13, -7, -2, 1, 2, 1, 0]
    _slime(k, "leap", lambda f: dict(q=Q[f - 1], bow=B[f - 1]), 16, loop=False)


def _brave_pose(f):
    return dict(q=0.035 + 0.035 * _w(f, 48, 2), s=0.02 * _w(f, 48, 1), bud=4 * _w(f, 48, 1, -0.1), bow=-4 + 3 * _w(f, 48, 2, -0.1))


def lv_slime_brave(k):
    """결연한 눈 + 몸 둘레의 은은한 금빛 테 (48 반복)."""
    _slime(k, "brave", _brave_pose, 48, rim=True, blinks=(34,))


def lv_slime_sit(k):
    """어깨 위에 얹는 작은 슬라임 (폭 1.0, 이목구비 조금 크게). 48 반복, 움직임 작게."""
    _slime(k, "idle", lambda f: _idle(f, 0.7), 48, size=1.0 / 1.8, fk=1.15, blinks=(18,))


def lv_slime_big(k):
    """클로즈업용 (폭 5, 몸 높이 3.2). 48 반복."""
    _slime(k, "idle", lambda f: _idle(f, 0.75), 48, size=5.0 / 1.8, blinks=(30,))


def lv_slime_big_brave(k):
    """클로즈업용 결연한 얼굴 (폭 5) + 금빛 테. 48 반복."""
    _slime(k, "brave", _brave_pose, 48, size=5.0 / 1.8, rim=True, blinks=(34,))


NAMES = "lv_slime lv_slime_hop lv_slime_happy lv_slime_angry lv_slime_leap lv_slime_brave lv_slime_sit lv_slime_big lv_slime_big_brave".split()


def _build(name):
    fn = G._clean(globals()[name])

    def b(k):
        fn(k)
        for o in k.root.children_recursive:
            if o.name.startswith("rim_shell"):               # 빛 테는 그림자를 만들지 않음
                o.visible_shadow = False
    b.__doc__ = fn.__doc__
    return b


BUILDERS = {n: _build(n) for n in NAMES}
SIZES = {
    "lv_slime": dict(size=(1.8, 1.64, 1.45)), "lv_slime_hop": dict(size=(1.8, 1.64, 2.3)), "lv_slime_happy": dict(size=(2.1, 1.64, 1.45)),
    "lv_slime_angry": dict(size=(1.95, 1.75, 1.5)), "lv_slime_leap": dict(size=(2.45, 2.2, 2.1)), "lv_slime_brave": dict(size=(1.95, 1.8, 1.5)),
    "lv_slime_sit": dict(size=(1.0, 0.92, 0.81)), "lv_slime_big": dict(size=(5.0, 4.6, 4.05)), "lv_slime_big_brave": dict(size=(5.4, 5.0, 4.2)),
}
