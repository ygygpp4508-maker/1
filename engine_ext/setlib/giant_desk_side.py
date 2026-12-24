"""giant_desk_side: 거인의 방, 모래시계를 옆으로 눕혀 놓은 모습 (7편 결말: 모래가 더 이상 흐르지 않음).
giant_desk 와 같은 방, 모래시계(유리·틀·모래·작은 마을)만 y 축으로 90도 눕힘. 룩: giant_room / sand_dawn."""
import importlib.util
import math
import os

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))


def build(rng, lk):
    spec = importlib.util.spec_from_file_location("setlib_giant_desk", os.path.join(HERE, "giant_desk.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    before = set(bpy.data.objects)
    mod.build(rng, lk)
    piv = bpy.data.objects.new("sd_hgpivot", None)
    bpy.context.scene.collection.objects.link(piv)
    keep = ("sd_hg", "sd_minivillage")
    for ob in set(bpy.data.objects) - before:
        if ob is not piv and ob.name.startswith(keep) and ob.parent is None:
            ob.parent = piv
            if ob.name.startswith("sd_hgfall"):     # 눕히면 모래가 더 이상 흐르지 않음
                ob.hide_render = True
    piv.location = (0, 0, 26.4)                 # 나무 판 반지름만큼 띄워 책상에 눕힘
    piv.rotation_euler = (0, math.radians(90), 0)
    for ob in piv.children:
        ob.location.z -= 29.5                    # 모래시계 가운데(높이 약 29.5)를 회전축에
