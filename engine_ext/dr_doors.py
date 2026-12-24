# -*- coding: utf-8 -*-
"""23편 "세상의 모든 문이 뒤섞인 날" 문 소품. 전부 직접 모델링·직접 그림 (2026-12, 상업용 OK, 완전 오리지널).

cl_props.py 와 같은 방식: kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (dr_doors_install.py).
바닥 z = 0, 앞 = +y (카메라 쪽), 앞에서 보면 +x 가 화면 왼쪽. 문틀 바깥 4.4 x 7.6 x 0.6, 경첩 -x (화면 오른쪽), 앞으로 110도 열림.
키프레임은 장면 첫 프레임 = 1 기준. 늦추려면 props 의 delay 또는 shift_keys(root, n).

이름: dr_door_<색>[_open|_wide|_shut[_<세계>]] , dr_door_<색>_lock / _locked
      dr_fridge[_open|_wide|_shut_<세계>], dr_wardrobe[_open|_wide|_shut_<세계>]
      색 white blue red green yellow wood / 세계 ice desert sea cloud home bath storm light none
      (세계를 안 붙이면 light, none 은 판이 없는 뚫린 문: 사람이 지나갈 수 있음)
반짝임 방지: 같은 방향 면은 0.04 이상 띄움. 가는 선·반투명 없음.
"""
import math
import os

import game_props as G
import tw_props as T

_tube, _prism, _plate, _round_rect, _lathe, _mesh = G._tube, G._prism, G._plate, G._round_rect, G._lathe, G._mesh
_keys, _pivot = T._keys, T._pivot
shift_keys = T.shift_keys

WDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dr_worlds")
WORLDS = "ice desert sea cloud home bath storm light none".split()
STATES = "open wide shut".split()
OPEN_DEG = 110.0

GOLD, GOLD_HI, GOLD_DK = "#ffbf2e", "#ffd968", "#d08c1c"
IRON, IRON_DK = "#5d6884", "#3c445c"
#        문틀, 문짝, 도드라진 판
COLORS = {
    "white": ("#dfe7ee", "#ffffff", "#eef4f9"),
    "blue": ("#2f5fae", "#4a8cec", "#6ba6f7"),
    "red": ("#a8323a", "#e5484d", "#f26a68"),
    "green": ("#2f7d4f", "#46b06e", "#69c98a"),
    "yellow": ("#d39a1e", "#ffd042", "#ffe07a"),
    "wood": ("#7a4a26", "#b97a45", "#cf9159"),
}


# ------------------------------------------------------------------ 도우미
def _ring(k, outer, inner, y0, y1, color, rough=0.5, back=None):
    """정면(+y)에 구멍이 난 판. outer / inner: 점 수가 같은 (x, z) 고리. back 을 주면 구멍이 y = back 에서 막힌 상자."""
    n = len(outer)
    V = [(x, y0, z) for x, z in outer] + [(x, y1, z) for x, z in outer] + [(x, y1, z) for x, z in inner]
    V += [(x, y0 if back is None else back, z) for x, z in inner]
    F = []
    for i in range(n):
        j = (i + 1) % n
        F += [(i, j, n + j, n + i), (n + i, n + j, 2 * n + j, 2 * n + i), (2 * n + i, 2 * n + j, 3 * n + j, 3 * n + i)]
        if back is None:
            F.append((3 * n + i, 3 * n + j, j, i))
    if back is not None:
        F += [tuple(range(n)), tuple(range(3 * n, 4 * n))]
    ob = _mesh(k, V, F, color, rough, 0.0, smooth=False)
    return ob


def _bev(ob, w=0.05, seg=3):
    md = ob.modifiers.new("bevel", "BEVEL")
    md.width, md.segments, md.limit_method = w, seg, "ANGLE"
    md.angle_limit = math.radians(40)
    return ob


def _rect(x, z0, z1):
    return [(x, z0), (x, z1), (-x, z1), (-x, z0)]


def _world_mat(world):
    import bpy
    name = "dr_world_" + world
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0, 0, 0, 1)
    b.inputs["Roughness"].default_value = 1.0
    b.inputs["Specular IOR Level"].default_value = 0.0
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = bpy.data.images.load(os.path.join(WDIR, world + ".png"), check_existing=True)
    tx.extension = "EXTEND"
    nt.links.new(tx.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 1.0
    return m


def _world(k, world, w, h, y, zc):
    """폭 w 높이 h 의 그림판 (빛나는 불투명, +y 를 봄). 그림은 찌그러지지 않게 가운데를 잘라 씀."""
    import bpy
    me = bpy.data.meshes.new("dr_world")
    a, b = w / 2, h / 2
    me.from_pydata([(a, y, zc - b), (-a, y, zc - b), (-a, y, zc + b), (a, y, zc + b)], [], [(0, 1, 2, 3)])
    ar = (w / h) / (1400.0 / 2048.0)
    du, dv = (ar / 2, 0.5) if ar <= 1 else (0.5, 0.5 / ar)
    uv = me.uv_layers.new(name="UVMap")
    for i, c in enumerate(((0.5 - du, 0.5 - dv), (0.5 + du, 0.5 - dv), (0.5 + du, 0.5 + dv), (0.5 - du, 0.5 + dv))):
        uv.data[i].uv = c
    me.materials.append(_world_mat(world))
    me.update()
    ob = bpy.data.objects.new("dr_world", me)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = k.root
    ob.visible_shadow = False
    return ob


def _swing(p, state, deg):
    """경첩 회전. open 1->14 부드럽게, shut 1->8 점점 빨라지다 딱 닫힘 (튕김 없음), wide 열린 채."""
    if state == "open":
        q = [(1 + i, (0, 0, deg * (lambda t: t * t * t * (t * (6 * t - 15) + 10))(i / 13.0))) for i in range(14)]
    elif state == "shut":
        q = [(1 + i, (0, 0, deg * (1 - (i / 7.0) ** 2.2))) for i in range(8)]
    else:
        p.rotation_euler = (0, 0, math.radians(deg if state == "wide" else 0.0))
        return
    _keys(p, "rotation_euler", q, "LINEAR", deg=True)


def _knob(k, x, y, z, s=1.0, d=1):
    """둥근 금색 손잡이 (d = 1 앞, -1 뒤)."""
    ob = _lathe(k, [(0.0, 0.0), (0.27, 0.0), (0.29, 0.05), (0.24, 0.1), (0.1, 0.14), (0.1, 0.24), (0.19, 0.3), (0.265, 0.42), (0.27, 0.52), (0.21, 0.65),
                    (0.1, 0.715), (0.0, 0.73)], GOLD, sides=36, rough=0.22, scale=(s, s, s))
    ob.location = (x, y, z)
    ob.rotation_euler = (math.radians(-90 * d), 0, 0)
    return ob


# ------------------------------------------------------------------ 문
LW, LZ0, LZ1 = 3.42, 0.14, 7.11             # 문짝 폭, 아래·위
HX, HY = -1.71, 0.24                        # 경첩 자리 (문짝 앞면)


def _panels(kk, color, col, y, th):
    """색마다 다른 도드라진 무늬 (문짝 앞면 y 에서 th/2 만큼 나옴). 경첩 기준 x 0..LW."""
    c = LW / 2

    def pl(w, h, cx, cz, r):
        _bev(_plate(kk, w, h, th, col, c + cx, y, cz, r, rough=0.45), 0.05, 2)
    if color == "white":
        pl(2.3, 2.5, 0, 5.3, 0.16)
        pl(2.3, 1.9, 0, 1.75, 0.16)
    elif color == "blue":
        for sx in (-1, 1):
            pl(1.08, 2.4, sx * 0.71, 5.35, 0.14)
            pl(1.08, 1.8, sx * 0.71, 1.75, 0.14)
    elif color == "red":                                             # 위가 둥근 판
        n = 16
        pts = [(c + 1.15 * math.cos(math.pi * i / n), 5.35 + 1.15 * math.sin(math.pi * i / n)) for i in range(n + 1)]
        _bev(_prism(kk, [(c + 1.15, 4.1)] + pts + [(c - 1.15, 4.1)], th, col, "xz", y, rough=0.45), 0.05, 2)
        pl(2.3, 1.9, 0, 1.75, 0.16)
    elif color == "green":                                           # 둥근 판
        ob = kk.cyl(1.05, th, (c, y, 5.4), col, rot=(90, 0, 0), sides=64, rough=0.45, bevel=0.05)
        ob.name = "round"
        pl(2.3, 1.9, 0, 1.75, 0.3)
    elif color == "yellow":                                          # 가로 판 셋
        for cz in (1.4, 4.75, 6.2):
            pl(2.4, 1.05 if cz > 2 else 1.5, 0, cz, 0.3)
    else:                                                            # 나무: 굵은 세로 널 셋
        for sx in (-1, 0, 1):
            pl(0.94, 6.2, sx * 1.08, 3.62, 0.08)


def _leaf(kk, color):
    fr, lf, pn = COLORS[color]
    _bev(_prism(kk, _rect_x(0.0, LW, LZ0, LZ1), 0.28, lf, "xz", -0.14, rough=0.45), 0.04, 2)
    _panels(kk, color, pn, 0.0, 0.14)                                # 앞면 +0.07
    if color != "white":                                             # 흰 문 뒷면은 민무늬 (눈밭 역광에서 판 테두리에 흰 점이 생김)
        _panels(kk, color, pn, -0.28, 0.14)                          # 뒷면 -0.35
    if color == "wood":                                              # 굵은 쇠띠
        for z in (1.35, 5.9):
            _bev(_prism(kk, _rect_x(0.1, 2.75, z - 0.2, z + 0.2), 0.1, IRON, "xz", 0.08, rough=0.4), 0.03, 2)
    _knob(kk, LW - 0.36, 0.0 if color != "wood" else 0.06, 3.42)
    _knob(kk, LW - 0.36, -0.28 if color != "wood" else -0.34, 3.42, d=-1)


def _rect_x(x0, x1, z0, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def _door(k, color, state="", world=None):
    fr, lf, pn = COLORS[color]
    _bev(_ring(k, _rect(2.2, 0.0, 7.6), _rect(1.75, 0.1, 7.15), -0.3, 0.3, fr), 0.06)
    _ring(k, _rect(2.1, 0.04, 7.5), _rect(1.6, 0.2, 6.98), -0.46, -0.14, fr)      # 문짝이 닿는 턱 (틈으로 빛이 안 샘)
    if world != "none":
        if world:
            _world(k, world, 3.3, 6.9, -0.38, 3.59)
        k.box((4.0, 0.16, 7.36), (0, -0.52, 3.78), fr, bevel=0.0)
    p = _pivot(k, "dr_leaf", (HX, HY, 0), lambda kk: _leaf(kk, color))
    _swing(p, state, OPEN_DEG)
    return p


# ------------------------------------------------------------------ 자물쇠
def _padlock(kk):
    """굵은 금색 자물쇠 (원점 = 몸통 가운데, 폭 1.5)."""
    _bev(_plate(kk, 1.5, 1.3, 0.5, GOLD, 0, 0, 0, 0.28, rough=0.25), 0.09, 3)
    _bev(_plate(kk, 1.16, 0.96, 0.12, GOLD_HI, 0, 0.26, 0, 0.2, rough=0.3), 0.04, 2)
    kk.cyl(0.17, 0.12, (0, 0.32, 0.12), "#4a2f10", rot=(90, 0, 0), sides=32, bevel=0.02)
    _prism(kk, [(-0.07, 0.1), (0.07, 0.1), (0.13, -0.3), (-0.13, -0.3)], 0.12, "#4a2f10", "xz", 0.37)


def _shackle(kk):
    pts = [(0.46, 0, 0.3), (0.46, 0, 0.85)] + [(0.46 * math.cos(math.pi * i / 12), 0, 0.95 + 0.46 * math.sin(math.pi * i / 12)) for i in range(13)]
    _tube(kk, pts + [(-0.46, 0, 0.85), (-0.46, 0, 0.3)], 0.135, "#dfe5ee", sides=20, rough=0.2)


def _bar(kk):
    """가로 빗장 + 문틀 양쪽 걸쇠 (원점 = 빗장 가운데)."""
    _bev(_plate(kk, 4.7, 0.62, 0.3, IRON, 0, 0, 0, 0.12, rough=0.35), 0.05, 2)
    for s in (-1, 1):
        _bev(_plate(kk, 0.5, 1.05, 0.5, GOLD_DK, s * 1.97, 0.02, 0, 0.12, rough=0.3), 0.06, 2)


LOCK_Z = 4.55


def _door_lock(k, color, anim):
    _door(k, color)
    b = _pivot(k, "dr_bar", (0, 0.52, LOCK_Z), _bar)
    p = _pivot(k, "dr_padlock", (0, 1.0, LOCK_Z - 0.95), _padlock)
    s = _pivot(k, "dr_shackle", (0, 1.0, LOCK_Z - 0.95), _shackle)
    if not anim:
        return
    # 1->4 빗장이 옆에서 밀려 들어오고, 2->5 자물쇠가 나타나, 5->8 고리가 철컥 내려옴
    _keys(b, "scale", [(1, (0, 1, 1)), (2, (0.4, 1, 1)), (3, (0.8, 1, 1)), (4, (1, 1, 1))], "LINEAR")
    _keys(b, "location", [(1, (2.3, 0.52, LOCK_Z)), (2, (1.4, 0.52, LOCK_Z)), (3, (0.46, 0.52, LOCK_Z)), (4, (0, 0.52, LOCK_Z))], "LINEAR")
    z = LOCK_Z - 0.95
    for o, up in ((p, 0.0), (s, 0.42)):
        _keys(o, "scale", [(1, (0, 0, 0)), (2, (0, 0, 0)), (3, (0.5,) * 3), (4, (0.88,) * 3), (5, (1, 1, 1))], "LINEAR")
        _keys(o, "location", [(1, (0, 1.0, z + up)), (6, (0, 1.0, z + up)), (7, (0, 1.0, z + up * 0.6)), (8, (0, 1.0, z))], "LINEAR")


# ------------------------------------------------------------------ 냉장고
FY, FY_DK, FY_LT = "#ffe9a3", "#efcf74", "#fff4cc"


def _fridge(k, state="", world=None):
    n = 8
    body = _ring(k, _round_rect(3.4, 6.7, 0.5, n, 0, 3.65), _round_rect(2.86, 6.16, 0.3, n, 0, 3.65), -1.5, 1.0, FY, 0.35, back=0.6)
    _bev(body, 0.12, 4)
    if world and world != "none":
        _world(k, world, 2.82, 6.12, 0.66, 3.65)
    for sx in (-1, 1):
        for y in (-1.1, 0.6):
            k.cyl(0.24, 0.36, (sx * 1.15, y, 0.18), IRON, sides=28)

    def leaf(kk):
        ob = _prism(kk, _round_rect(3.34, 6.64, 0.48, n, 1.67, 3.65), 0.42, FY, "xz", -0.21, rough=0.35)
        _bev(ob, 0.14, 4)
        _bev(_plate(kk, 2.7, 0.16, 0.12, FY_DK, 1.67, 0.0, 5.0, 0.07, rough=0.4), 0.03, 2)       # 위 칸 금
        for z, h in ((5.75, 0.75), (3.7, 1.7)):                                                 # 굵은 손잡이
            _tube(kk, [(2.86, -0.06, z - h / 2), (2.86, 0.24, z - h / 2 + 0.1), (2.86, 0.24, z + h / 2 - 0.1), (2.86, -0.06, z + h / 2)], 0.115, "#e8edf3",
                  sides=20, rough=0.2)
        _bev(_plate(kk, 0.8, 0.3, 0.14, "#ff8f7a", 0.85, 0.01, 6.1, 0.14, rough=0.4), 0.04, 2)    # 동그란 이름표 (글씨 없음)
        _bev(_plate(kk, 2.6, 5.7, 0.12, FY_LT, 1.67, -0.42, 3.65, 0.3, rough=0.5), 0.04, 2)       # 문 안쪽
    p = _pivot(k, "dr_leaf", (-1.67, 1.5, 0), leaf)
    _swing(p, state, OPEN_DEG)


# ------------------------------------------------------------------ 옷장
def _wardrobe(k, state="", world=None):
    w0, w1, w2 = "#8a5530", "#b8743f", "#d1935a"
    _bev(_ring(k, _rect(2.4, 0.4, 7.2), _rect(2.12, 0.72, 6.92), -1.5, 0.7, w0, 0.55, back=0.3), 0.05)
    if world and world != "none":
        _world(k, world, 4.2, 6.16, 0.36, 3.82)
    k.box((5.0, 2.7, 0.4), (0, -0.25, 7.4), w0, bevel=0.1)
    k.box((4.6, 2.4, 0.3), (0, -0.4, 0.33), "#6f4123", bevel=0.05)
    for sx in (-1, 1):
        for y in (-1.2, 0.5):
            k.sphere(0.26, (sx * 2.0, y, 0.24), GOLD_DK, rough=0.35)
    for s in (-1, 1):
        def leaf(kk, s=s):                                         # 경첩에서 안쪽(-s)으로 폭 2.3
            q = lambda a, b: (min(-s * a, -s * b), max(-s * a, -s * b))
            _bev(_prism(kk, _rect_x(*q(0.02, 2.3), 0.52, 7.1), 0.3, w1, "xz", -0.15, rough=0.5), 0.05, 2)
            for y in (0.0, -0.3):
                _bev(_plate(kk, 1.5, 3.2, 0.14, w2, -s * 1.12, y, 5.05, 0.3, rough=0.5), 0.05, 2)
                _bev(_plate(kk, 1.5, 1.9, 0.14, w2, -s * 1.12, y, 1.95, 0.3, rough=0.5), 0.05, 2)
            _knob(kk, -s * 2.06, 0.0, 3.65, 0.72)
        p = _pivot(k, "dr_leaf", (s * 2.33, 1.08, 0), leaf)
        _swing(p, state, -s * OPEN_DEG)


# ------------------------------------------------------------------ 열쇠
def _key_shape(kk, L=40.0):
    """거대한 열쇠 (길이 L, x 방향, 원점 가운데, 머리 +x = 화면 왼쪽). 머리 고리 안에 작은 문 모양."""
    s = L / 40.0
    R = lambda *v: tuple(a * s for a in v)
    kk.torus(5.0 * s, 1.15 * s, R(13.85, 0, 0), GOLD, rot=(90, 0, 0), seg=96, ring=24, rough=0.22, emit=0.12)
    n = 16                                                         # 고리 안 문 모양 (굵은 아치)
    arch = [(1.9 * math.cos(math.pi * i / n), 0.6 + 1.9 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    pts = [(1.9, -4.4)] + arch + [(-1.9, -4.4)]
    pts = [((13.85 + b) * s, a * s) for a, b in pts]                # 문이 열쇠 끝 쪽을 바닥으로
    _bev(_prism(kk, pts, 1.3 * s, GOLD_HI, "xz", 0.0, rough=0.28, emit=0.12), 0.18 * s, 3)
    for y in (-0.75, 0.75):
        kk.sphere(0.5 * s, R(12.9, y, 1.05), GOLD_DK, rough=0.3)
    prof = [(0.0, -19.9), (0.75, -19.9), (1.05, -19.5), (1.05, 4.6), (1.75, 5.0), (1.95, 5.6), (1.75, 6.2), (1.3, 6.5), (1.3, 7.1), (1.8, 7.5), (1.8, 8.2),
            (1.2, 8.7), (0.95, 9.4), (0.0, 9.4)]
    ob = _lathe(kk, [(r * s, z * s) for r, z in prof], GOLD, sides=48, rough=0.22, emit=0.12)
    ob.rotation_euler = (0, math.radians(90), 0)
    for x, w, h in ((-18.0, 1.7, 5.2), (-15.2, 1.7, 3.8), (-12.4, 1.7, 5.2)):                       # 이빨 셋
        _bev(_prism(kk, _rect_x((x - w / 2) * s, (x + w / 2) * s, -h * s, -0.3 * s), 1.5 * s, GOLD, "xz", 0.0, rough=0.22, emit=0.12), 0.2 * s, 3)
    kk.torus(1.15 * s, 0.42 * s, R(-10.2, 0, 0), GOLD_DK, rot=(0, 90, 0), seg=48, ring=16, rough=0.3)


TILT = 28.0


def _giant(k):
    """기울인 축(tilt) 아래에 긴 축으로 도는 열쇠(spin)."""
    spin = []

    def tilt(kk):
        spin.append(_pivot(kk, "dr_key_spin", (0, 0, 0), _key_shape))
    t = _pivot(k, "dr_key_tilt", (0, 0, 0), tilt)
    spin[0].parent = t
    t.rotation_euler = (0, math.radians(-TILT), 0)
    return t, spin[0]


def dr_key_giant(k):
    """하늘의 거대한 금빛 열쇠 (길이 40, 비스듬히): 긴 축을 중심으로 천천히 돎 (96프레임 반복)."""
    _, sp = _giant(k)
    _keys(sp, "rotation_euler", [(1, (0, 0, 0)), (97, (360, 0, 0))], "LINEAR", cyc=True, deg=True)


def dr_key_still(k):
    """멈춘 거대한 열쇠."""
    _giant(k)


def dr_key_turn(k):
    """거대한 열쇠가 1->16 에 90도 돌며 철컥 (천천히 시작해 딱 멈춤)."""
    _, sp = _giant(k)
    _keys(sp, "rotation_euler", [(1 + i, (90 * (i / 15.0) ** 2.4, 0, 0)) for i in range(16)], "LINEAR", deg=True)


def dr_key_appear(k):
    """구름을 가르며 거대한 열쇠가 나타남 (1->30). 끝 모습 = dr_key_still = dr_key_giant 의 1프레임."""
    t, _ = _giant(k)
    ez = lambda a: a * a * (3 - 2 * a)
    cl = lambda a: min(1.0, max(0.0, a))
    q, r = [], []
    for f in range(1, 31):
        u = ez(cl((f - 12) / 18.0))                                 # 구름에 다 가려진 뒤에 커지기 시작
        q.append((f, (u,) * 3))
        r.append((f, (0, -2 * (1 - u), 0)))
    _keys(t, "scale", q, "LINEAR")
    _keys(t, "location", r, "LINEAR")
    puffs = ((0, 0, 4.6), (4.6, 0.6, 3.8), (-1.4, 3.0, 3.6), (3.6, 3.6, 3.0), (8.4, -0.4, 3.0), (2.6, -2.8, 3.2), (6.6, -2.4, 2.6))
    for s in (-1, 1):
        def puff(kk, s=s):
            for i, (x, z, rr) in enumerate(puffs):
                kk.sphere(rr, (s * x, 1.0 * (i % 3), z), "#ffffff", rough=0.95, emit=0.12)
        p = _pivot(k, "dr_cloud", (s * 2.0, 6.0, 0), puff)
        L, S = [], []
        for f in range(1, 31):
            a = ez(cl((f - 1) / 7.0))
            b = ez(cl((f - 9) / 21.0))
            v = a * (1 - b)
            L.append((f, (s * (2.0 + 21.0 * b), 6.0, 2.0 * b)))
            S.append((f, (v,) * 3))
        _keys(p, "location", L, "LINEAR")
        _keys(p, "scale", S, "LINEAR")


def dr_keyring(k):
    """문지기의 열쇠 꾸러미 (손 소품): 굵은 금색 고리 + 열쇠 5개. 원점 = 쥐는 자리(고리 위), 아래로 늘어짐."""
    k.torus(0.8, 0.11, (0, 0, -0.72), GOLD, rot=(90, 0, 0), seg=64, ring=16, rough=0.22)
    cols = ("#ffd968", "#7fc4ee", "#ff9a8a", "#8ed6a2", "#d9b3ff")
    for i in range(5):
        a = (i - 2) * 24.0

        def key(kk, c=cols[i]):
            kk.torus(0.24, 0.085, (0, 0, -0.2), c, rot=(90, 0, 0), seg=40, ring=14, rough=0.25)
            _lathe(kk, [(0.0, -1.42), (0.07, -1.42), (0.095, -1.38), (0.095, -0.36), (0.0, -0.36)], c, sides=20, rough=0.25)
            for z in (-1.28, -1.0):
                kk.box((0.24, 0.13, 0.15), (0.16, 0, z), c, rough=0.25, bevel=0.03)
        r = math.radians(a)
        _pivot(k, "dr_key_%d" % i, (-0.8 * math.sin(r), (i - 2) * 0.2, -0.72 - 0.8 * math.cos(r) + 0.06), key, rot=(0, a * 0.75, 0))


# ------------------------------------------------------------------ 손잡이 클로즈업
def dr_handle(k):
    """손잡이 클로즈업용 (지름 3, 원점 = 문 면에 닿는 가운데, +y 로 나옴)."""
    ob = _lathe(k, [(0.0, 0.0), (1.42, 0.0), (1.5, 0.08), (1.5, 0.22), (1.36, 0.34), (1.0, 0.4), (0.62, 0.56), (0.5, 0.8), (0.5, 1.15), (0.72, 1.42),
                    (1.1, 1.7), (1.36, 2.05), (1.44, 2.45), (1.34, 2.85), (1.05, 3.18), (0.6, 3.38), (0.0, 3.45)], GOLD, sides=72, rough=0.2)
    ob.rotation_euler = (math.radians(-90), 0, 0)


def dr_handle_door(k):
    """손잡이 클로즈업 + 흰 문짝 면 (폭 14, 높이 14, 원점 = 문 면 가운데)."""
    dr_handle(k)
    k.box((14.0, 0.6, 14.0), (0, -0.24, 0), COLORS["white"][1], rough=0.45, bevel=0.1)
    _bev(_plate(k, 7.5, 3.4, 0.3, COLORS["white"][2], 1.6, 0.06, 4.7, 0.4, rough=0.45), 0.12, 3)
    _bev(_plate(k, 7.5, 3.4, 0.3, COLORS["white"][2], 1.6, 0.06, -4.7, 0.4, rough=0.45), 0.12, 3)


# ------------------------------------------------------------------ 목록
BUILDERS, SIZES = {}, {}


def _reg(name, fn, size, doc, shadow=True, **kw):
    fn = G._clean(fn)

    def b(k):
        fn(k)
        if not shadow:
            for o in k.root.children_recursive:
                o.visible_shadow = False
    b.__doc__ = doc
    BUILDERS[name] = b
    SIZES[name] = dict(size=size, **kw)


def _variants(base, fn, size, doc, *a):
    _reg(base, lambda k: fn(k, *a), size, doc + " (닫힘)")
    for st in STATES:
        for w in [None] + WORLDS:
            _reg("%s_%s%s" % (base, st, "_" + w if w else ""), lambda k, st=st, w=w: fn(k, *a, st, w or "light"), size, "%s %s %s" % (doc, st, w or "light"))


_DS = (4.4, 0.6, 7.6)
for _c in COLORS:
    _variants("dr_door_" + _c, _door, _DS, "문 " + _c, _c)
    _reg("dr_door_%s_lock" % _c, lambda k, c=_c: _door_lock(k, c, True), _DS, "빗장과 금색 자물쇠가 1->8 에 철컥")
    _reg("dr_door_%s_locked" % _c, lambda k, c=_c: _door_lock(k, c, False), _DS, "자물쇠가 채워진 문")
_variants("dr_fridge", _fridge, (3.4, 3.0, 7.0), "옅은 노란 냉장고")
_variants("dr_wardrobe", _wardrobe, (5.0, 2.7, 7.6), "나무 옷장")
_KS = (38.0, 12.0, 26.0)
for _f in (dr_key_giant, dr_key_still, dr_key_appear, dr_key_turn):
    _reg(_f.__name__, _f, _KS, _f.__doc__, shadow=False)
_reg("dr_keyring", dr_keyring, (1.9, 1.2, 3.0), dr_keyring.__doc__, hand=True, grip=(0.0, 0.0, -1.75), hold_rot=(-90.0, 0.0, 0.0))
_reg("dr_handle", dr_handle, (3.0, 3.45, 3.0), dr_handle.__doc__)
_reg("dr_handle_door", dr_handle_door, (14.0, 4.0, 14.0), dr_handle_door.__doc__)
