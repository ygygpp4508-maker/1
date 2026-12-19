# -*- coding: utf-8 -*-
"""10편 보스 '망각의 군주 노크투른' (직접 모델링, 2026-12).

creatures.build("nocturn[:absorb|:grip|:break]") 로 만든다. 정면 +y, scale 1 에서 키 약 10 (발 없이 떠 있음, 망토 끝 z≈1).
- 찢어진 밤하늘 망토 (안쪽은 빈 우주: 별빛과 보라 소용돌이)
- 금 간 흰 도자기 가면, 눈구멍 속 보라 빛, 금 사이로 검은 연기
- 부러진 지팡이 수십 개로 된 가시 왕관
- 소매에서 나온 그림자 손가락 6개, 손바닥 한가운데 주문을 빨아들이는 눈 모양 구멍
- 주변을 도는 꺼진 등불 조각과 재
pose: float (기본, 팔을 살짝 벌림) / absorb (두 손바닥을 앞으로) / grip (손을 움켜쥠: 등불 끄기) / break (가면이 갈라짐)
"""
import math
import random

NAVY = "#1b1f3b"
NAVY2 = "#252a4f"
NAVY3 = "#12142a"
VOID = "#05060f"
PURPLE = "#8a5cff"
PURPLE2 = "#c9a8ff"
MASK = "#ede8df"
CRACK = "#0b0b10"
SHADOW = "#0e0f1c"
STAR = "#e9f0ff"


def _seg(k, p0, p1, r0, r1, color, rough=0.6, emit=0.0, sides=8):
    from mathutils import Vector
    a, b = Vector(p0), Vector(p1)
    d = b - a
    q = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_euler()
    return k.cyl(r0, d.length, tuple((a + b) / 2), color, rot=tuple(math.degrees(v) for v in q), r2=r1, sides=sides,
                 rough=rough, emit=emit, bevel=0.0)


def _parent(objs, piv):
    for o in objs:
        loc = o.location.copy()
        o.parent = piv
        o.location = loc


def nocturn(k, pose="float"):
    import bpy
    rnd = random.Random(11)
    # ------------------------------------------------------------ 망토 (찢어진 띠를 원뿔꼴로 둘러 세움)
    n = 34
    for i in range(n):
        a = 2 * math.pi * i / n
        front = math.cos(a - math.pi / 2)            # +y 쪽이 1
        if front > 0.93:                             # 정면은 벌어져 안쪽 우주가 보임
            continue
        L = rnd.uniform(5.2, 6.6) - (0.8 if front > 0.6 else 0.0)
        top_r, bot_r = 1.15, 2.6 + rnd.uniform(-0.2, 0.35)
        zt = 7.3
        zb = zt - L
        x0, y0 = math.cos(a) * top_r, math.sin(a) * top_r
        x1, y1 = math.cos(a) * bot_r, math.sin(a) * bot_r
        mid = ((x0 + x1) / 2, (y0 + y1) / 2, (zt + zb) / 2)
        tilt = math.degrees(math.atan2(bot_r - top_r, L))
        col = (NAVY, NAVY2, NAVY3)[i % 3]
        k.box((0.62, 0.09, L), mid, col, rot=(tilt, 0, math.degrees(a) - 90), rough=0.85, bevel=0.0)
        for j in range(rnd.randint(1, 2)):                                                  # 해진 끝 조각
            k.box((0.22, 0.07, rnd.uniform(0.4, 0.9)), (x1 + math.cos(a) * 0.12 + rnd.uniform(-0.15, 0.15),
                  y1 + math.sin(a) * 0.12, zb - 0.2 - 0.3 * j), col, rot=(tilt + rnd.uniform(-10, 10), 0,
                  math.degrees(a) - 90 + rnd.uniform(-20, 20)), rough=0.85, bevel=0.0)
        if rnd.random() < 0.35:                                                             # 망토에 박힌 작은 별
            k.sphere(0.04, (mid[0] * 1.08, mid[1] * 1.08, mid[2] + rnd.uniform(-1, 1)), STAR, emit=6.0)
    # 망토 안쪽: 빈 우주
    k.cyl(1.9, 5.6, (0, -0.15, 4.4), VOID, r2=1.0, sides=24, rough=1.0)
    for _ in range(70):
        zz = rnd.uniform(2.0, 7.0)
        rr = 1.0 + (7.0 - zz) * 0.17
        a = rnd.uniform(math.pi / 2 - 0.55, math.pi / 2 + 0.55)
        k.sphere(rnd.uniform(0.018, 0.05), (math.cos(a) * rr * rnd.uniform(0.3, 1.0), 1.0 + rnd.uniform(-0.2, 0.6),
                 zz), rnd.choice((STAR, STAR, PURPLE2, "#9fd8ff")), emit=rnd.uniform(6, 14))
    for j in range(3):                                                                      # 보라 소용돌이
        k.torus(0.45 + 0.3 * j, 0.018, (0.0, 1.05 + 0.05 * j, 4.6 - 0.4 * j), PURPLE, rot=(80, 15 * j, 20 * j),
                emit=6.0 - j)
    k.sphere(0.25, (0.0, 1.05, 4.6), PURPLE2, emit=4.0)
    # ------------------------------------------------------------ 어깨와 두건
    for sx in (-1, 1):
        k.sphere(0.8, (sx * 1.2, 0.0, 7.25), NAVY2, scale=(1.05, 0.9, 0.42), rough=0.85)
    k.sphere(1.05, (0.0, -0.3, 8.6), NAVY3, scale=(1.0, 0.9, 1.3), rough=0.9)                # 두건 (가면을 감쌈)
    # ------------------------------------------------------------ 가면
    head = bpy.data.objects.new("nocturn_head", None)
    bpy.context.scene.collection.objects.link(head)
    head.parent = k.root
    head.location = (0.0, 0.55, 8.5)
    hp = [k.cyl(0.62, 0.5, (0, 0.0, 0), VOID, rot=(90, 0, 0), sides=20, rough=1.0)]             # 가면 뒤 어둠
    split = 0.16 if pose == "break" else 0.0
    MX, MY, MZ, MC = 0.574, 0.224, 0.735, 0.28                                                  # 가면 타원체 반지름 / 중심 y

    def surf(x, z, off=0.006):                                                                # 가면 앞면 위의 점
        t = 1.0 - (x / MX) ** 2 - (z / MZ) ** 2
        return (x, MC + MY * math.sqrt(max(t, 0.0)) + off, z)

    def line(pts, r, color, emit=0.0):                                                        # 표면을 따라 이어진 선
        for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
            hp.append(_seg(k, surf(x0, z0), surf(x1, z1), r, r * 0.9, color, rough=0.6, emit=emit))
            hp.append(k.sphere(r * 0.95, surf(x1, z1), color, rough=0.6, emit=emit))

    if split:                                                                                 # break: 두 쪽으로 벌어짐
        for sx in (-1, 1):
            hp.append(k.sphere(0.7, (sx * split, MC, 0.0), MASK, scale=(0.82, 0.32, 1.05), rough=0.22))
    else:                                                                                     # 한 장짜리 매끈한 가면
        hp.append(k.sphere(0.7, (0.0, MC, 0.0), MASK, scale=(0.82, 0.32, 1.05), rough=0.22))
    for sx in (-1, 1):                                                                        # 아몬드 눈구멍 + 보랏빛 눈동자
        ex, ez = sx * 0.24 + sx * split, 0.1
        hp.append(k.sphere(0.13, surf(ex, ez, -0.035), CRACK, scale=(1.25, 0.45, 0.62), rough=1.0))
        hp.append(k.sphere(0.05, surf(ex, ez, -0.01), "#8a4cff", scale=(1.0, 0.6, 1.0), emit=2.5))
    line([(-0.13, -0.41), (0.13, -0.41)], 0.012, CRACK)       # 가는 입
    c = split
    line([(0.10 + c, 0.70), (0.17 + c, 0.52), (0.12 + c, 0.38), (0.2 + c, 0.25)], 0.014, CRACK)  # 깔끔한 금 한 줄
    line([(0.17 + c, 0.52), (0.31 + c, 0.57)], 0.011, CRACK)
    if pose == "break":
        hp.append(k.box((0.06, 0.06, 1.4), (0.0, 0.48, 0.0), "#fff3c4", emit=20.0, bevel=0.0))    # 갈라진 틈의 금빛
    # 부러진 지팡이 가시 왕관
    woods = ("#f1ece2", "#2b2320", "#8a3f2a", "#8b6a44", "#9a8462", "#4a4a52")
    for i in range(16):
        a = math.pi * (0.05 + 0.9 * i / 15)
        ln = rnd.uniform(0.7, 1.5)
        lean = rnd.uniform(15, 35)
        base = (math.cos(a) * 0.55, -0.3 + math.sin(a) * -0.05, 0.85)
        tipx = base[0] + math.cos(a) * math.sin(math.radians(lean)) * ln
        tip = (tipx, base[1] - 0.1, base[2] + ln * math.cos(math.radians(lean)))
        hp.append(_seg(k, base, tip, 0.045, 0.03, woods[i % len(woods)], rough=0.7))
        hp.append(_seg(k, tip, (tip[0] + 0.02, tip[1], tip[2] + 0.09), 0.03, 0.003, woods[i % len(woods)]))   # 부러진 끝
        if i % 4 == 1:
            hp.append(k.sphere(0.035, (tip[0], tip[1] + 0.03, tip[2] - 0.15), "#6b6b7a", rough=0.4))      # 꺼진 보석
    hp.append(k.torus(0.6, 0.05, (0, -0.3, 0.88), "#2a2a33", rot=(0, 0, 0), rough=0.5))               # 왕관 띠
    _parent(hp, head)
    # ------------------------------------------------------------ 팔 (어깨 피벗) + 그림자 손
    for sx, nm in ((-1, "L"), (1, "R")):
        piv = bpy.data.objects.new("nocturn_arm_" + nm, None)
        bpy.context.scene.collection.objects.link(piv)
        piv.parent = k.root
        piv.location = (sx * 1.7, 0.1, 7.2)
        parts = [_seg(k, (0, 0, 0), (sx * 0.4, 0.2, -2.4), 0.5, 0.62, NAVY2, rough=0.85, sides=12)]     # 넓은 소매
        for j in range(5):                                                                     # 소매 끝 찢어진 띠
            a = 2 * math.pi * j / 5
            parts.append(k.box((0.3, 0.06, 0.8), (sx * 0.4 + math.cos(a) * 0.55, 0.2 + math.sin(a) * 0.55, -2.8),
                               NAVY, rot=(0, 0, math.degrees(a)), rough=0.85, bevel=0.0))
        parts.append(_seg(k, (sx * 0.4, 0.2, -2.3), (sx * 0.45, 0.35, -3.1), 0.22, 0.2, SHADOW, rough=0.9))  # 손목
        hc = (sx * 0.45, 0.45, -3.4)
        parts.append(k.sphere(0.36, hc, SHADOW, scale=(1.0, 0.45, 1.1), rough=0.9))               # 손바닥
        parts.append(k.torus(0.13, 0.025, (hc[0], hc[1] + 0.17, hc[2]), PURPLE, rot=(90, 0, 0), emit=10.0))
        parts.append(k.sphere(0.09, (hc[0], hc[1] + 0.15, hc[2]), VOID, scale=(1.0, 0.4, 1.4)))   # 눈 모양 구멍
        parts.append(k.sphere(0.04, (hc[0], hc[1] + 0.19, hc[2]), PURPLE2, emit=18.0))
        curl = {"grip": 75, "absorb": 5}.get(pose, 25)
        for f in range(6):                                                                     # 손가락 6개
            ang = math.radians(-55 + f * 22)
            b0 = (hc[0] + math.sin(ang) * 0.3, hc[1], hc[2] - math.cos(ang) * 0.3)
            dirx, dirz = math.sin(ang), -math.cos(ang)
            L1, L2 = 0.75, 0.65
            b1 = (b0[0] + dirx * L1, b0[1] + 0.05, b0[2] + dirz * L1)
            c = math.radians(curl)
            b2 = (b1[0] + dirx * L2 * math.cos(c), b1[1] + L2 * math.sin(c), b1[2] + dirz * L2 * math.cos(c))
            parts.append(_seg(k, b0, b1, 0.07, 0.05, SHADOW, rough=0.9, sides=6))
            parts.append(k.sphere(0.055, b1, SHADOW, rough=0.9))
            parts.append(_seg(k, b1, b2, 0.05, 0.008, SHADOW, rough=0.9, sides=6))
        _parent(parts, piv)
        if pose == "absorb":
            piv.rotation_euler = (math.radians(80), math.radians(-sx * 10), 0)
        elif pose == "grip":
            piv.rotation_euler = (math.radians(45), math.radians(-sx * 35), 0)
        else:
            piv.rotation_euler = (math.radians(18), math.radians(-sx * 38), 0)
    # ------------------------------------------------------------ 주변을 도는 꺼진 등불 조각과 재
    for i in range(16):
        a = 2 * math.pi * i / 16 + rnd.uniform(-0.2, 0.2)
        r = rnd.uniform(3.2, 4.4)
        z = rnd.uniform(2.0, 9.0)
        if i % 3 == 0:
            k.box((0.28, 0.28, 0.36), (math.cos(a) * r, math.sin(a) * r, z), "#3b3326",
                  rot=(rnd.uniform(0, 60), rnd.uniform(0, 60), 0), rough=0.6, bevel=0.03)          # 꺼진 등불 조각
            k.box((0.18, 0.18, 0.2), (math.cos(a) * r, math.sin(a) * r, z), "#6a5a3a", rough=0.5, bevel=0.0)
        else:
            k.box((0.1, 0.1, 0.1), (math.cos(a) * r, math.sin(a) * r, z), "#4a4a52",
                  rot=(rnd.uniform(0, 90), rnd.uniform(0, 90), 0), rough=1.0, bevel=0.0)           # 재
