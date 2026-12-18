# -*- coding: utf-8 -*-
"""8편 한빛중학교 소품 (kingdom_props.py 끝에서 BUILDERS / SIZES 에 합쳐짐). 전부 직접 모델링.

builder(k): bpy 오브젝트를 만들고 k.root 에 붙인다.
"""
import math
import random

try:
    import bpy
    import sand_kit as K
    import school_kit as H
    import sets as S
except ImportError:
    bpy = K = H = S = None

_MATS = {}


def _m():
    if not _MATS:
        _MATS.update(H.mats())
        _MATS["rope"] = K.cloth_mat("hb_rope", "#d8c49a", "#bfa97c")
        _MATS["ribbon"] = K.cloth_mat("hb_ribbon", "#d23c3c", "#b8323a")
        _MATS["rice"] = K.stone_mat("hb_rice", "#f4f1e8", "#ffffff", 0.3)
        _MATS["soup"] = S.mat("hb_soup", "#5a6a3a", 0.2)
        _MATS["kimchi"] = K.clay_mat("hb_kimchi", "#d9482e")
        _MATS["meat"] = K.clay_mat("hb_meat", "#b8502a")
        _MATS["veg"] = K.leaf_mat("hb_veg", "#5a9a3a", "#7ab84a")
        _MATS["milk"] = S.mat("hb_milk", "#f7f7f2", 0.5)
        _MATS["milkblue"] = S.mat("hb_milkblue", "#3a7ac8", 0.5)
        _MATS["silver"] = K.brass_mat("hb_silver", "#d0d4d8")
    return _MATS


def _adopt(k, fn):
    before = set(bpy.data.objects)
    fn()
    for ob in set(bpy.data.objects) - before:
        if ob.parent is None and ob is not k.root:
            ob.parent = k.root


def lunch_tray(k):
    """급식 식판: 스테인리스 칸막이 식판 + 밥, 국, 반찬 셋, 우유팩."""
    m = _m()

    def f():
        K.blob_box("hb_tray", (0, 0, 0.1), (2.2, 1.6, 0.2), m["silver"], round_=0.08, wobble=0.0, levels=0)
        for (x, y, w, d) in ((-0.55, 0.35, 0.9, 0.7), (0.55, 0.35, 0.9, 0.7), (-0.7, -0.4, 0.6, 0.6),
                             (0.0, -0.4, 0.6, 0.6), (0.7, -0.4, 0.6, 0.6)):
            K.blob_box("hb_trayw", (x, y, 0.22), (w, d, 0.05), m["steel"], round_=0.02, wobble=0.0, levels=0)
        M = K.Merge("hb_food")
        M.pebble((-0.55, 0.35, 0.26), 0.36, m["rice"], squash=0.5, seed=1)
        K.blob_box("hb_soupb", (0.55, 0.35, 0.24), (0.8, 0.6, 0.06), m["soup"], round_=0.03, wobble=0.0, levels=0)
        for i, (x, mt) in enumerate(((-0.7, "kimchi"), (0.0, "meat"), (0.7, "veg"))):
            for j in range(4):
                M.pebble((x + 0.12 * math.cos(j * 1.6), -0.4 + 0.12 * math.sin(j * 1.6), 0.27), 0.12, m[mt], 0.5, seed=i * 9 + j)
        M.build()
        K.blob_box("hb_milkc", (0.85, 0.9, 0.45), (0.35, 0.35, 0.6), m["milk"], round_=0.02, wobble=0.0, levels=0)
        K.blob_box("hb_milkband", (0.85, 0.9, 0.45), (0.37, 0.37, 0.18), m["milkblue"], round_=0.02, wobble=0.0, levels=0)
    _adopt(k, f)


def milk(k):
    m = _m()

    def f():
        K.blob_box("hb_milkc", (0, 0, 0.35), (0.45, 0.45, 0.7), m["milk"], round_=0.02, wobble=0.0, levels=0)
        K.blob_box("hb_milkband", (0, 0, 0.35), (0.47, 0.47, 0.22), m["milkblue"], round_=0.02, wobble=0.0, levels=0)
        K.lathe("hb_milktop", [(0.0, 0.7), (0.22, 0.7), (0.0, 0.9)], m["milk"], 4, loc=(0, 0, 0)).rotation_euler = (0, 0, math.radians(45))
    _adopt(k, f)


def sketchbook(k):
    m = _m()

    def f():
        K.blob_box("hb_sk", (0, 0, 0.06), (1.6, 1.2, 0.12), S.mat("hb_skcover", "#2a64c8", 0.6), round_=0.03, wobble=0.0, levels=0)
        K.blob_box("hb_skp", (0, 0, 0.13), (1.5, 1.1, 0.04), m["paper"], round_=0.01, wobble=0.0, levels=0)
        B = S.Batch("hb_draw")
        for i in range(6):
            B.box((-0.4 + 0.15 * i, 0.1 * math.sin(i), 0.16), (0.12, 0.5, 0.01), m["black"], 20 * i)
        B.build()
    _adopt(k, f)


def tug_rope(k):
    """줄다리기 밧줄: 굵게 꼬인 밧줄 (x 방향 44 스터드) + 가운데 빨간 리본. 높이는 손 높이 (z 2.4)."""
    m = _m()

    def f():
        n, L, r = 240, 44.0, 0.28
        for strand in range(3):
            vs, fs = [], []
            sides = 8
            for i in range(n + 1):
                x = -L / 2 + L * i / n
                a = x * 1.6 + strand * 2.094
                cy, cz = 0.13 * math.cos(a), 2.4 + 0.13 * math.sin(a) - 0.12 * (1 - (2 * x / L) ** 2) * 0
                for s in range(sides):
                    b = 2 * math.pi * s / sides
                    vs.append((x, cy + r * 0.6 * math.cos(b), cz + r * 0.6 * math.sin(b)))
            for i in range(n):
                for s in range(sides):
                    s2 = (s + 1) % sides
                    fs.append((i * sides + s, i * sides + s2, (i + 1) * sides + s2, (i + 1) * sides + s))
            ob = K._mesh_ob("hb_rope%d" % strand, vs, fs, m["rope"])
        K.blob_box("hb_ribbon", (0, 0, 2.0), (0.5, 0.12, 1.2), m["ribbon"], round_=0.04, wobble=0.05, levels=0)
        K.blob_box("hb_ribbonk", (0, 0, 2.45), (0.6, 0.7, 0.5), m["ribbon"], round_=0.1, wobble=0.05, levels=0)
    _adopt(k, f)


def whistle_big(k):
    """인서트용 호루라기 (크게): 은색 몸통 + 끈."""
    m = _m()

    def f():
        w = K.lathe("hb_wh", [(0, -0.9), (0.8, -0.9), (0.95, -0.4), (0.95, 0.4), (0.8, 0.9), (0, 0.9)], m["silver"], 32)
        w.location = (0, 0, 1.0)
        w.rotation_euler = (math.radians(90), 0, 0)
        K.blob_box("hb_whm", (1.2, 0, 1.4), (1.6, 0.9, 0.6), m["silver"], round_=0.15, wobble=0.0, levels=0)
        K.blob_box("hb_whcord", (-1.2, 0, 1.0), (1.4, 0.12, 0.12), m["red"], round_=0.05, wobble=0.02, levels=0)
    _adopt(k, f)


def soccer(k):
    m = _m()

    def f():
        K.lathe("hb_ball", [(0, -0.6), (0.42, -0.42), (0.6, 0), (0.42, 0.42), (0, 0.6)], S.mat("hb_ballw", "#f6f6f2", 0.4),
                16, loc=(0, 0, 0.6))
        M = K.Merge("hb_ballp")
        for i in range(6):
            a = i * 1.05
            M.pebble((0.55 * math.cos(a), 0.55 * math.sin(a), 0.6 + 0.1 * (i % 2)), 0.16, m["black"], squash=0.3, seed=i)
        M.pebble((0, 0, 1.18), 0.16, m["black"], squash=0.3)
        M.build()
    _adopt(k, f)


BUILDERS = {"lunch_tray": lunch_tray, "milk": milk, "sketchbook": sketchbook, "tug_rope": tug_rope,
            "whistle_big": whistle_big, "soccer": soccer}
SIZES = {"lunch_tray": dict(size=(2.2, 1.6, 0.6), hand=True), "milk": dict(size=(0.5, 0.5, 0.9)),
         "sketchbook": dict(size=(1.6, 1.2, 0.2), hand=True), "tug_rope": dict(size=(44.0, 0.6, 2.8)),
         "whistle_big": dict(size=(3.6, 2.0, 2.0)), "soccer": dict(size=(1.2, 1.2, 1.2))}
