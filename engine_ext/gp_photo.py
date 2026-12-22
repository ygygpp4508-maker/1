# -*- coding: utf-8 -*-
"""26편 "졸업 사진 속 모르는 아이" 사진 소품. 그림은 make_gp_photos.py 로 직접 렌더 (2026-12, 상업용 OK, 전부 오리지널).

gp_pic_<그림>  큰 사진판 (그림 9 x 6 + 흰 테 0.35, 원점 = 바닥 가운데, +y 를 봄, 뒤는 흰 종이)
gp_zoom_<그림> 같은 크기, 그 애(new2 는 꼬마 사진사, new 는 담임) 둘레를 크게 찍은 그림
gp_ph_<그림>   손 소품 (폭 2.2). 앞면이 든 사람 쪽(-y), 뒤는 흰색.

반짝임 방지: 그림과 흰 테가 한 면을 나눠 가짐(겹친 면 없음). 재질은 얼굴처럼 자체 밝기가 대부분이라 센 빛에도 하얗게 날아가지 않음.
"""
import os

import game_props as G

PDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "gp_photos")
PICS = "a b c d point wave gone new new2".split()
W, H, B = 9.0, 6.0, 0.35
PAPER = "#f3f0e8"


def _mat(img):
    """그림 재질: 자체 밝기 0.8 + 주변 빛 조금."""
    import bpy
    import proplib
    key = ("gp_photo", img)
    if key in proplib._MATS:
        return proplib._MATS[key]
    m = bpy.data.materials.new("gp_photo_" + img)
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = bpy.data.images.load(os.path.join(PDIR, img + ".jpg"), check_existing=True)
    tx.extension = "EXTEND"
    mx = nt.nodes.new("ShaderNodeVectorMath")
    mx.operation = "SCALE"
    mx.inputs["Scale"].default_value = 0.12
    nt.links.new(tx.outputs["Color"], mx.inputs[0])
    nt.links.new(mx.outputs[0], b.inputs["Base Color"])
    nt.links.new(tx.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 0.8
    b.inputs["Roughness"].default_value = 1.0
    b.inputs["Specular IOR Level"].default_value = 0.0
    proplib._MATS[key] = m
    return m


def _photo(k, img, s=1.0, d=1, th=0.12):
    """사진 한 장 (바닥 z 0). d = 1 앞면 +y, -1 앞면 -y. s = 크기 배율, th = 두께."""
    import bpy
    w, h, b, t = W * s / 2, H * s, B * s, th / 2
    xs, zs = (-w - b, -w, w, w + b), (0.0, b, b + h, h + 2 * b)
    V = [(d * x, d * t, z) for z in zs for x in xs]                             # 앞면 4 x 4 점
    n = len(V)
    V += [(d * x, -d * t, z) for z in (zs[0], zs[3]) for x in (xs[0], xs[3])]   # 뒷면 네 귀
    F, M = [], []
    for j in range(3):
        for i in range(3):
            a = j * 4 + i
            F.append((a + 1, a, a + 4, a + 5))
            M.append(1 if i == j == 1 else 0)
    F.append((n, n + 1, n + 3, n + 2))
    F += [(0, 1, 2, 3, n + 1, n), (15, 14, 13, 12, n + 2, n + 3), (3, 7, 11, 15, n + 3, n + 1), (12, 8, 4, 0, n, n + 2)]
    M += [2 if d < 0 else 0] + [0] * 4
    ob = G._mesh(k, V, F, PAPER, 0.9, 0.12, smooth=False, mats=M, extra=((PAPER, 0.9, 0.0),) * (2 if d < 0 else 1))
    ob.data.materials[1] = _mat(img)
    if d < 0:
        ob.data.materials[2] = _mat("gp_back")
    uv = ob.data.uv_layers.new(name="UVMap")
    for p in ob.data.polygons:
        if p.material_index == 1:
            for li in p.loop_indices:
                c = ob.data.vertices[ob.data.loops[li].vertex_index].co
                # +y 에서 보면 +x 가 화면 왼쪽
                uv.data[li].uv = (0.5 - d * c.x / (2 * w), (c.z - b) / h)
        if p.material_index == 2:                       # 뒷면 (반대쪽에서 보므로 좌우를 뒤집음)
            for li in p.loop_indices:
                c = ob.data.vertices[ob.data.loops[li].vertex_index].co
                uv.data[li].uv = (0.5 + d * c.x / (2 * (w + b)), c.z / (h + 2 * b))
    return ob


BUILDERS, SIZES = {}, {}


def _reg(name, fn, size, **kw):
    def b(k):
        fn(k)
    b.__doc__ = name
    BUILDERS[name] = b
    SIZES[name] = dict(size=size, **kw)


for _p in PICS:
    for _z in ("pic", "zoom"):
        _reg("gp_%s_%s" % (_z, _p), lambda k, i="gp_%s_%s" % (_z, _p): _photo(k, i), (9.7, 0.12, 6.7))
HS = 2.2 / (W + 2 * B)
for _p in PICS:
    _reg("gp_ph_" + _p, lambda k, i="gp_pic_" + _p: _photo(k, i, HS, -1, 0.06), (2.2, 0.06, 6.7 * HS), hand=True,
         grip=(0.25, 0.42, -0.8), hold_rot=(-90.0, 0.0, 0.0))
