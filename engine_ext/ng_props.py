# -*- coding: utf-8 -*-
"""9편 소품 (proplib 확장, 전부 직접 모델링). render/ 에 복사하면 kingdom_props 훅이 BUILDERS / SIZES 에 더한다.

- chalk_N: 게시판 분필 숫자 (N), chalk_strike: 숫자 위에 긋는 줄
- gomusin: 툇마루에 가지런한 고무신 한 켤레, gomusin_one: 한 짝
- jar_tipped: 엎어진 물동이 + 흘러 번진 물, durebak: 우물 두레박 + 줄 (흔들림은 path 로)
- slide_door: 안방 미닫이 문짝 (창호지, path 로 옆으로 밀림)
- fog_burst: 문틈으로 쏟아지는 안개 덩어리 (path 의 7번째 값 scale 로 커짐)
- fog_ghost: 사람 키만 한 안개 기둥 (사람 모양으로 일렁임)
- steam: 가마솥 김
"""
import math

import bpy

WOOD = "#7a5233"
CHALK = "#ece6d6"


def _text(k, body, size, loc, color=CHALK, font="NanumPenScript-Regular.ttf"):
    import ng_kit as N
    ob = N.text_obj(k.name + "_t", body, (0, 0, 0), size, 0, color, font=font)
    ob.parent = k.root
    ob.location = loc
    ob.rotation_euler = (math.radians(90), 0, math.radians(180))
    return ob


def _chalk(n):
    def f(k):
        _text(k, str(n), 1.1, (0, 0, 0))
    return f


def chalk_strike(k):
    k.box((1.1, 0.03, 0.08), (0, 0, 0.1), CHALK, rot=(0, -25, 0), rough=1.0, bevel=0.0)


def gomusin(k):
    for sx in (-0.32, 0.32):
        k.box((0.5, 1.2, 0.3), (sx, 0, 0.15), "#e8e6e0", rough=0.35, bevel=0.12)
        k.box((0.36, 0.7, 0.2), (sx, 0.12, 0.26), "#2a2826", rough=0.9, bevel=0.06)
        k.box((0.34, 0.22, 0.22), (sx, -0.5, 0.24), "#e8e6e0", rough=0.35, bevel=0.1)


def gomusin_one(k):
    k.box((0.5, 1.2, 0.3), (0, 0, 0.15), "#e8e6e0", rot=(0, 0, 30), rough=0.35, bevel=0.12)
    k.box((0.36, 0.7, 0.2), (0.06, 0.1, 0.26), "#2a2826", rot=(0, 0, 30), rough=0.9, bevel=0.06)


def jar_tipped(k):
    """옆으로 쓰러진 옹기 물동이 (주둥이가 로컬 -y), 흘러 번진 물."""
    k.sphere(0.8, (0, 0, 0.74), "#5a3420", scale=(1.0, 1.15, 0.92), rough=0.3)
    k.cyl(0.46, 0.34, (0, -0.95, 0.74), "#5a3420", rot=(90, 0, 0), sides=20, rough=0.3)
    k.torus(0.46, 0.07, (0, -1.12, 0.74), "#4a2a18", rot=(90, 0, 0), rough=0.35)
    k.cyl(0.38, 0.05, (0, -1.13, 0.74), "#0c0806", rot=(90, 0, 0), sides=20, rough=1.0)
    k.cyl(1.6, 0.02, (0.3, -2.3, 0.01), "#1a1e22", sides=20, rough=0.05)          # 흘러 번진 물 (젖은 땅)
    k.cyl(1.0, 0.02, (-0.4, -3.3, 0.012), "#1a1e22", sides=16, rough=0.05)


def footprints(k):
    """젖은 맨발 자국 (로컬 +y 로 이어짐, 길이 약 7)."""
    for j in range(8):
        x = 0.35 if j % 2 else -0.35
        y = j * 0.9
        k.cyl(0.22, 0.015, (x, y, 0.008), "#14181c", sides=12, rough=0.05)
        k.cyl(0.16, 0.015, (x, y + 0.36, 0.008), "#14181c", sides=10, rough=0.05)
        for q in range(4):
            k.cyl(0.05, 0.015, (x - 0.12 + q * 0.08, y + 0.6, 0.008), "#14181c", sides=6, rough=0.05)


def durebak(k):
    k.cyl(0.03, 3.4, (0, 0, 1.7), "#b8a47a", sides=6, rough=0.9)
    k.cyl(0.42, 0.6, (0, 0, -0.2), "#7a5a3a", r2=0.5, sides=14, rough=0.7)
    k.torus(0.44, 0.04, (0, 0, 0.1), "#3a3028", rough=0.6)


def slide_door(k):
    """안방 미닫이 문짝 한 짝 (폭 2.4, 높이 6.3, 창살 격자). 원점 = 문짝 아래 가운데."""
    import ng_kit as N
    import sets as S
    m = N.hanji_door("ng_hanji_slide", "#d8cfb8")
    me = bpy.data.meshes.new("slide_paper")
    w, h = 2.36, 6.2
    me.from_pydata([(-w / 2, 0, 0.1), (w / 2, 0, 0.1), (w / 2, 0, 0.1 + h), (-w / 2, 0, 0.1 + h)], [], [(0, 1, 2, 3)])
    me.materials.append(m)
    ob = bpy.data.objects.new("slide_paper", me)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = k.root
    for g in range(1, 7):
        k.box((w, 0.12, 0.07), (0, 0, 0.1 + g * h / 7), "#4a3020", rough=0.8, bevel=0.0)
    for g in (-1, 0, 1):
        k.box((0.07, 0.12, h), (g * w / 4, 0, 0.1 + h / 2), "#4a3020", rough=0.8, bevel=0.0)
    for sx in (-1, 1):
        k.box((0.14, 0.16, h + 0.1), (sx * w / 2, 0, 0.1 + h / 2), "#4a3020", rough=0.8, bevel=0.0)
    for z in (0.1, h + 0.1):
        k.box((w, 0.16, 0.14), (0, 0, z), "#4a3020", rough=0.8, bevel=0.0)


def _fog(k, w, h, density, seed, yaw=0.0, flat=False, color="#9aa8bc", emit=0.45, scale=0.08):
    import ng_kit as N
    ob = N.fog_card(k.name + "_f%d" % int(seed * 10), (0, 0, 0), w, h, yaw, color, density, scale=scale, seed=seed,
                    emit=emit, flat=flat)
    ob.parent = k.root
    return ob


def fog_burst(k):
    """문틈에서 쏟아져 퍼지는 안개 (여러 겹 판). scale 1 일 때 폭 6, 높이 5."""
    for j in range(6):
        ob = _fog(k, 6.0, 5.0, 0.75, 3.1 + j * 1.7, yaw=(0, 90, 45, -45, 20, -70)[j], scale=0.12)
        ob.location = ((j % 3 - 1) * 0.6, (j // 3 - 0.5) * 0.8, 0)
    ob = _fog(k, 9.0, 9.0, 0.6, 7.7, flat=True, scale=0.1)
    ob.location = (0, 0, 0.4)


def fog_ghost(k):
    """사람 키만 한 안개 기둥: 가운데가 짙고 위가 머리처럼 둥글게 (좁은 판 여러 장을 십자로)."""
    for j, (w, h, z, d) in enumerate(((1.6, 4.2, 0.0, 0.85), (1.1, 1.6, 4.0, 0.8), (2.6, 3.0, 0.4, 0.45))):
        for yaw in (0, 60, 120):
            ob = _fog(k, w, h, d, 5.0 + j * 3 + yaw / 100, yaw=yaw, color="#a8b4c8", emit=0.4, scale=0.25)
            ob.location = (0, 0, z)


def steam(k):
    for j in range(3):
        ob = _fog(k, 1.6, 3.2, 0.55, 2.0 + j, yaw=j * 60, color="#e8eaec", emit=0.9, scale=0.3)
        ob.location = (0, 0, 0)


BUILDERS = dict(footprints=footprints, chalk_strike=chalk_strike, gomusin=gomusin, gomusin_one=gomusin_one, jar_tipped=jar_tipped,
                durebak=durebak, slide_door=slide_door, fog_burst=fog_burst, fog_ghost=fog_ghost, steam=steam)
for _n in (6, 7, 8):
    BUILDERS["chalk_%d" % _n] = _chalk(_n)

SIZES = {
    "footprints": dict(size=(1.2, 7.4, 0.05)),
    "chalk_strike": dict(size=(1.1, 0.1, 0.3)),
    "gomusin": dict(size=(1.4, 1.4, 0.4)),
    "gomusin_one": dict(size=(0.8, 1.2, 0.4)),
    "jar_tipped": dict(size=(2.0, 2.0, 1.5)),
    "durebak": dict(size=(1.0, 1.0, 3.6)),
    "slide_door": dict(size=(2.4, 0.2, 6.4)),
    "fog_burst": dict(size=(6.0, 6.0, 5.0)),
    "fog_ghost": dict(size=(2.6, 2.6, 5.6)),
    "steam": dict(size=(1.6, 1.6, 3.2)),
}
for _n in (6, 7, 8):
    SIZES["chalk_%d" % _n] = dict(size=(0.9, 0.1, 1.4))
