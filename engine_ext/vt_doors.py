# -*- coding: utf-8 -*-
"""40편 금고의 큰 문 소품 다섯 가지 (직접 모델링, 상업용 OK, 글씨 없음).

원점 = 문구멍 가운데 바닥. 세트 vt_vault 에서는 (0, -8, 0) 에 yaw 0 으로 놓으면 딱 맞음. 앞(방 안쪽) = +y, 앞에서 보면 +x 가 화면 왼쪽.
문은 화면 왼쪽 경첩을 축으로 바깥(-y)으로 열린다. 손잡이 바퀴는 가운데 z 4.6, 폭 2.6. 장면 첫 프레임 = 1.
vt_door(닫힘) vt_door_spin(바퀴만 1→16 한 바퀴) vt_door_open(1→36 끼이익 열림) vt_door_opened(열린 채) vt_door_shut(1→10 쾅)
"""
import math

import bpy

import vt_kita as V

SB, P = V.SB, V.P
HINGE = (4.55, -1.42)                                  # 경첩 (x, y)
OPEN = 97.0                                             # 다 열린 각도


def _empty(name, parent, loc):
    e = V.S._link(bpy.data.objects.new(name, None))
    e.parent, e.location = parent, loc
    return e


def _put(B, parent, off, ang=45):
    for o in V.done(B, ang):
        o.parent = parent
        o.location = tuple(-v for v in off)


def _slab(B, k, y0, y1, z0, m, e=0.1):
    """문구멍 모양 판 (k 만큼 크게), y0(뒤) .. y1(앞)."""
    V.shape(B, (0.0, y0, 0.0), [(-x, z) for x, z in V.door_out(k, z0)], y1 - y0, m, "y+", e)


def _wheel(piv):
    """놋쇠 손잡이 바퀴 (원점 = 바퀴 가운데, 축 = y)."""
    B = SB("vt_wheel")
    b, b2 = V.br(), V.br2()
    V.torus(B, (0, 0.62, 0), 1.13, 0.17, b, "y", 64, 16)
    for i in range(5):
        a = 2 * math.pi * i / 5 + math.pi / 2
        c, s = math.cos(a), math.sin(a)
        V.capsule(B, (0.2 * c, 0.6, 0.2 * s), (1.1 * c, 0.62, 1.1 * s), 0.115, b, 14)
        V.ball(B, (1.13 * c, 0.68, 1.13 * s), 0.25, 0.25, 0.25, b2 if i else P("#c8503c", 0.45, 0.35), 22, 14)     # 붉은 구슬 하나: 도는 것이 보이게
    V.cyl(B, (0, 0.0, 0), (0, 1, 0), 0.24, 0.62, b2, sides=28)
    V.cyl(B, (0, 0.42, 0), (0, 1, 0), 0.42, 0.34, b, sides=36)
    V.ball(B, (0, 0.78, 0), 0.26, 0.16, 0.26, b2, 24, 14)
    _put(B, piv, (0, 0, 0))


def _door(k):
    """문 전체. (경첩 축, 바퀴 축) 을 돌려줌."""
    piv = _empty("vt_hinge", k.root, (HINGE[0], HINGE[1], 0.0))
    st, st2, st3 = P("#2c747a", 0.45, 0.35), P("#1d525a", 0.5, 0.3), P("#37868a", 0.45, 0.35)
    B = SB("vt_door")
    _slab(B, 0.42, -1.72, -1.06, 0.06, st2)                                  # 벽 뒤를 덮는 넓은 판 (틈으로 빛이 새지 않게)
    _slab(B, -0.16, -1.2, -0.12, 0.08, st)                                   # 문구멍에 끼는 두꺼운 몸
    inner = [(-x, z) for x, z in V.door_out(-0.95, 0.95)]
    V.shape(B, (0, -0.2, 0), inner, 0.24, st3, "y+", 0.08)                    # 앞 판
    rim = [(-x, 0.0, z) for x, z in V.door_out(-0.55, 0.55)]
    V.tube(B, V.along([(0.0, -0.1, 0.55)] + [(x, -0.1, z) for x, _, z in rim] + [(0.0, -0.1, 0.55)], 0.75), 0.17, V.br(), 16, 4)               # 놋쇠 테
    for x, z in V.along([(-x, z) for x, z in V.door_out(-1.35, 1.35)] + [(-(V.DW / 2 - 1.35), 1.35)], 1.5)[:-1]:
        V.ball(B, (x, 0.05, z), 0.2, 0.17, 0.2, V.br2(), 18, 11)
    V.cyl(B, (0, -0.05, 4.6), (0, 1, 0), 1.95, 0.2, st, sides=72)              # 바퀴 뒤 둥근 판
    V.torus(B, (0, 0.13, 4.6), 1.9, 0.13, V.br(), "y", 72, 12)
    V.cyl(B, (0, 0.0, 4.6), (0, 1, 0), 0.62, 0.28, V.br2(), sides=40)
    for s, z in ((-1, 8.2), (1, 8.2), (-1, 1.95), (1, 1.95)):                 # 굵은 빗장 막대
        x = s * 1.2
        V.capsule(B, (x - 0.75, 0.16, z), (x + 0.75, 0.16, z), 0.2, V.br(), 16)
        V.plate(B, (x, 0.0, z), 0.5, 0.8, 0.44, st2, 0.1, 0.06, "y+")
    # 바깥쪽 면 (열렸을 때와 복도에서 볼 때)
    V.shape(B, (0, -1.66, 0), [(-x, z) for x, z in V.door_out(-0.8, 0.9)], 0.2, st, "y-", 0.07)
    V.torus(B, (0, -1.88, 4.6), 1.0, 0.16, V.br(), "y", 56, 14)
    V.cyl(B, (0, -1.8, 4.6), (0, -1, 0), 0.5, 0.24, V.br2(), sides=36)
    for z in (1.9, 5.2, 8.5):                                              # 경첩
        V.cyl(B, (HINGE[0], HINGE[1], z - 0.6), (0, 0, 1), 0.3, 1.2, V.br2(), sides=26)
    _put(B, piv, (HINGE[0], HINGE[1], 0.0))
    wp = _empty("vt_wheelp", piv, (-HINGE[0], 0.12 - HINGE[1], 4.6))
    _wheel(wp)
    return piv, wp


def _keys(ob, ax, seq, interp="LINEAR"):
    for f, a in seq:
        ob.rotation_euler[ax] = math.radians(a)
        ob.keyframe_insert("rotation_euler", index=ax, frame=f)
    ad = ob.animation_data.action
    try:
        cs = ad.fcurves
    except AttributeError:
        cs = ad.layers[0].strips[0].channelbag(ob.animation_data.action_slot).fcurves
    for c in cs:
        for p in c.keyframe_points:
            p.interpolation = interp


def _ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def vt_door(k):
    """닫힌 큰 문."""
    _door(k)


def vt_door_spin(k):
    """닫힌 채 바퀴만 1→16 에 한 바퀴 돌고 살짝 되튄 뒤 멈춤."""
    _, w = _door(k)
    _keys(w, 1, [(f, 366.0 * _ease((f - 1) / 13)) for f in range(1, 15)] + [(15, 363.0), (16, 360.0)])


def vt_door_open(k):
    """1→36 에 바깥으로 끼이익: 처음엔 뻑뻑하게 조금, 그다음 스르르."""
    p, _ = _door(k)
    _keys(p, 2, [(f, 7.0 * _ease((f - 1) / 9) + (OPEN - 7.0) * _ease((f - 9) / 27)) for f in range(1, 37)])


def vt_door_opened(k):
    """다 열린 채 멈춤."""
    p, _ = _door(k)
    p.rotation_euler[2] = math.radians(OPEN)


def vt_door_shut(k):
    """열린 문이 1→10 에 쾅 닫힘 (10 에 닿고 그대로)."""
    p, _ = _door(k)
    _keys(p, 2, [(f, OPEN * (1 - ((f - 1) / 9) ** 1.9)) for f in range(1, 11)])


BUILDERS = {f.__name__: f for f in (vt_door, vt_door_spin, vt_door_open, vt_door_opened, vt_door_shut)}
SIZES = {n: dict(size=(8.8, 2.4, 10.9)) for n in BUILDERS}
