# -*- coding: utf-8 -*-
"""36편 새 판 "한 명이 가짜인 대피소" 새세트: 이미 있는 fk_hall / fk_out 에 얹는 새 룩 네 가지 (engine_ext, 2026-12).
전부 코드로 직접 만듦 (상업용 OK, 외부 에셋 없음). fk_ 파일은 고치지 않고, 세트를 지은 뒤 빛·불·눈만 바꾼다.

render/ 에 복사하면 sets.py 끝에서 import 되어 LOOKS 를 등록하고 sets.build 를 감싼다 (fk2 열쇠가 없는 룩은 그대로 지나감).
룩: fk_hall_dark fk_hall_red (세트 fk_hall) / fk_out_dawn fk_out_far (세트 fk_out)
반짝임 방지: 새 빛은 모두 크고 부드럽고, 반투명 재질·가는 선 없음. 움직임은 48프레임 반복.
"""
import copy
import math
import re

import bpy

import fk_kita as A
import fk_kitc as F
import sets as S

K = F.K


def look(name, base, **kw):
    lk = copy.deepcopy(S.LOOKS[base])
    lk.update(kw)
    S.LOOKS[name] = lk


look("fk_hall_dark", "fk_hall_night", fk2="dark", exposure=0.16, sat=1.1, contrast=0.08, lift=(0.0, 0.002, 0.014),
     ambient=dict(color="#3f58a8", strength=0.42))
look("fk_hall_red", "fk_hall_night", fk2="red", exposure=0.16, sat=1.08, contrast=0.07, lift=(0.003, 0.002, 0.014),
     ambient=dict(color="#465694", strength=0.42))
look("fk_out_dawn", "fk_out_night", fk2="dawn", night=False, exposure=0.06, sat=1.08, contrast=0.04, lift=(0.004, 0.002, 0.008),
     bloom=0.28, bloom_threshold=0.92, haze=dict(color="#f0c6cf", start=36.0, scale=170.0, max=0.72),
     sun=dict(energy=2.0, elev=24.0, az=48.0, color="#ffd9c0", angle=4.0), ambient=dict(color="#b9b6e0", strength=0.8),
     sky=[(-0.2, "#ffdccb"), (0.0, "#ffd3c4"), (0.1, "#fbbcc4"), (0.28, "#e3aecf"), (0.55, "#b3a6da"), (1.0, "#8496d2")],
     clouds=[(0.6, "#f7c3cd"), (0.85, "#ffe0d6")])
look("fk_out_far", "fk_out_night", fk2="far", exposure=0.2, haze=dict(color="#2c3f66", start=45.0, scale=170.0, max=0.8),
     sun=dict(energy=1.15, elev=46.0, az=36.0, color="#c4d4ff", angle=5.0), ambient=dict(color="#6a7fb4", strength=0.56))


# ------------------------------------------------------------------ 도우미
BEFORE = set()                                                                             # 세트를 짓기 전부터 있던 물체 이름


def new():
    """이 세트가 만든 물체 (지금 남아 있는 것만)."""
    return [o for o in bpy.data.objects if o.name not in BEFORE]


def named(*heads):
    return [o for o in new() if o.name.startswith(heads)]


def lights():
    """세트가 켠 빛 (룩의 해·달은 빼고)."""
    return [o for o in new() if o.type == "LIGHT" and not (o.name.startswith("sun") and o.data.use_shadow)]


def drop(obs):
    for o in obs:
        bpy.data.objects.remove(o, do_unlink=True)


def swap(obs, old, new):
    """재질 old 를 쓰는 칸만 new 로 바꿈 (다른 물체와 같이 쓰는 재질은 그대로 둠)."""
    for o in obs:
        for s in getattr(o, "material_slots", ()):
            if s.material == old:
                s.material = new


def pulse(ob, amp):
    """빛 세기가 48프레임에 한 번 천천히 오르내림."""
    F.drive(ob.data, "energy", "%.2f*(1+%.3f*sin(frame*2*pi/48-pi/2))" % (ob.data.energy, amp))


# ------------------------------------------------------------------ 큰방
def cold_stove():
    """난로 끄기: 불꽃 없애고 문 안은 식은 재 색."""
    drop(named("fk_fl0", "fk_fl1", "fk_fl2"))
    swap(named("fk_stove"), A.glow("#ff9a3a", 1.5), A.P("#2b2a31", 0.95, 0.04))


def hall_dark(lk):
    """앞쪽 노란 등불 하나 + 둘레 짙은 남색. +out 이면 등불까지 꺼짐."""
    out = lk.get("out")
    K.area((0.0, 4.0, 10.4), "#5673cc", 210.0 if not out else 260.0, size=10.0)
    K.front_fill("#8ea6e6" if out else "#ffd9a4", 1.0 if out else 0.38, 8.0)
    if not out:
        L = K.light((1.8, 10.5, 4.6), "#ffbe5c", 1250.0, 1.0)                                   # 등불 (카메라 옆, 살짝 화면 왼쪽)
        F.drive(L.data, "energy", "1250*(1+0.03*sin(frame*2*pi*2/48)+0.02*sin(frame*2*pi*3/48+1))")


def hall_red(lk):
    """무전기 빨간 등 + 창 쪽 희미한 달빛. 무전기 자리: 기본 화면 왼쪽, +right 오른쪽, +mid 가운데 뒤."""
    K.area((0.0, 2.0, 10.4), "#7f98dc", 200.0, size=10.0)
    K.front_fill("#b4bdec", 0.8, 10.0)
    p = (-4.2, 5.5, 3.4) if lk.get("right") else (0.0, -1.0, 3.8) if lk.get("mid") else (4.2, 5.5, 3.4)
    pulse(K.light(p, "#ff2d20", 620.0, 0.8), 0.14)


# ------------------------------------------------------------------ 바깥
def out_dawn(lk):
    drop(named("fk_c_fl") + lights())
    swap(named("fk_c_smk"), F.M("fk_c_smoke", "#a9b2c4", 0.95, spec=0.02), F.M("fk2_smoke", "#f0d3d6", 0.95, spec=0.02))
    swap(named("fk_c_win"), F.glow("#ffcc62", 2.0), F.glow("#ffd68a", 1.2))
    K.front_fill("#ffe6e2", 0.7)


FAR = -62.0                                                                                # 대피소를 뒤로 민 거리


def out_far(lk):
    import importlib.util
    import os
    sp = importlib.util.spec_from_file_location("fk2_out", os.path.join(os.path.dirname(os.path.abspath(__file__)), "setlib", "fk_out.py"))
    O = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(O)
    ss = K.ss

    def height(x, y):
        """fk_out 의 땅에서 돔 둘레 눈만 뒤로 옮김."""
        ax = abs(x)
        h = 5.2 * ss((ax - 8.5) / 15.0) * (1.0 + 0.22 * math.sin(y * 0.16 + (0.5 if x > 0 else 2.2))) * (1 - 0.35 * ss((y - 12.0) / 16.0))
        d = math.hypot(x, y - FAR + 9.0)
        h = max(h, 2.7 * math.exp(-((d - 8.2) / 2.3) ** 2) * ss((ax - 2.7) / 2.8))
        return h + 4.5 * ss((-20.0 - y) / 40.0) - 2.0 * ss((y - 34.0) / 40.0)
    g = named("fk_c_ognd")
    m = g[0].data.materials[0]
    drop(g + [o for o in named("fk_c_fl") if int(re.match(r"fk_c_fl(\d+)", o.name).group(1)) >= 16])          # 눈송이 40 -> 16
    K.grid_mesh("fk2_ognd", K.steps((-170, -30, 7), (-30, 30, 0.9), (30, 170, 7)), K.steps((-170, -86, 7), (-86, 34, 0.9), (34, 170, 7)), height, m)
    drop(lights())
    E = S._link(bpy.data.objects.new("fk2_far", None))
    E.location = (0.0, FAR, height(0.0, FAR))
    for o in named("fk_c_dome", "fk_c_rib", "fk_c_win", "fk_c_porch", "fk_c_door", "fk_c_wheel", "fk_c_chim", "fk_c_smk"):
        o.parent = E
    swap(named("fk_c_win"), F.glow("#ffcc62", 2.0), F.glow("#ffc04c", 3.4))
    for az in (-37, 37):                                                                     # 창 앞 눈에 번지는 따뜻한 빛
        p, n = F.dome_pt(az, 27, 8.0)
        K.light((p[0] + 2.2 * n[0], p[1] + 2.2 * n[1] + FAR, p[2] + E.location[2]), "#ffb648", 420.0, 0.8).data.use_shadow = False
    K.front_fill("#c4d2ff", 0.65)


POST = dict(dark=hall_dark, red=hall_red, dawn=out_dawn, far=out_far)
_build = S.build


def build(name, scene, look=None):
    lk = look or S.look_for(name)
    k = lk.get("fk2")
    if k not in POST:
        return _build(name, scene, look)
    if k in ("dark", "red") and name != "fk_hall" or k in ("dawn", "far") and name != "fk_out":
        raise ValueError("fk2 look %s: wrong set %s" % (lk.get("name"), name))
    BEFORE.clear()
    BEFORE.update(o.name for o in bpy.data.objects)
    r = _build(name, scene, lk)
    if k in ("dark", "red"):
        cold_stove()
        drop(lights())
        S.sun(0.4, 12.0, 180.0, "#8496d0", 20.0, False).data.specular_factor = 0.0          # 앞 벽(반대 샷) 채움
    POST[k](lk)
    return r


if not getattr(S.build, "fk2", False):
    build.fk2 = True
    S.build = build
