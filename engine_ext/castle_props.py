# -*- coding: utf-8 -*-
"""11편 "매일 밤 지도가 바뀌는 성" 소품 (전부 직접 모델링·그림, 2026-12).

kingdom_props 끝에 BUILDERS/SIZES 를 합쳐 proplib 에서 쓴다. 그림 판은 +y 쪽(카메라 쪽)에서 바로 읽힌다.
"""
import math
import os
import random

TEX = os.environ.get("CS_TEX", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "cs_tex"))
GOLD = "#c9a24a"
DARKW = "#4a2e1c"


def _img_panel(k, img, w, h, loc=(0, 0, 0), emit=0.0, rough=0.85, yaw=0.0):
    import bpy
    import castle_kit as CK
    me = bpy.data.meshes.new("cs_pan")
    me.from_pydata([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for li, (u, v) in enumerate(((1, 0), (0, 0), (0, 1), (1, 1))):      # +y 에서 보면 -x 가 오른쪽
        uv.data[li].uv = (u, v)
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(CK.image_mat("cs_img_%s_%d" % (img, int(emit * 10)), os.path.join(TEX, img + ".png"), emit, rough))
    ob = bpy.data.objects.new("cs_pan", me)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = k.root
    ob.location = loc
    ob.rotation_euler = (0, 0, math.radians(yaw))
    return ob


def castle_map(k, img="map_a", glow=False):
    """벽에 거는 큰 양피지 지도 (15 x 10, 가운데 z 0, 앞면 +y). glow: 자정에 다시 그려질 때 금빛으로 빛남."""
    W, H = 14.0, 9.4
    k.box((W + 1.0, 0.35, H + 1.0), (0, -0.2, 0), DARKW, rough=0.6)                       # 나무 틀
    k.box((W + 0.4, 0.4, H + 0.4), (0, -0.12, 0), GOLD, rough=0.35)
    for sx in (-1, 1):                                                                       # 위아래 말린 두루마리 봉
        k.cyl(0.32, W + 1.6, (0, 0.15, sx * (H / 2 + 0.35)), DARKW, rot=(0, 90, 0), rough=0.6)
        for ex in (-1, 1):
            k.sphere(0.42, (ex * (W / 2 + 0.95), 0.15, sx * (H / 2 + 0.35)), GOLD, rough=0.3)
    _img_panel(k, img, W, H, (0, 0.16, 0), emit=0.45 if glow else 0.08, rough=0.9)


def quill(k, s=1.0, ink=True):
    """깃펜: 흰 깃털 + 금 펜촉 (펜촉 끝 y -0.9*s, 깃털 끝 y +1.6*s)."""
    k.cyl(0.05 * s, 2.6 * s, (0, 0.35 * s, 0), "#e8e4dc", rot=(90, 0, 0), rough=0.6)
    for i in range(14):
        t = i / 13
        y = -0.1 * s + t * 1.7 * s
        w = (0.1 + 0.32 * math.sin(math.pi * min(1, t * 1.1))) * s
        th = (0.03 if i % 2 == 0 else 0.05) * s          # 이웃 깃털 조각 앞뒷면이 같은 평면에 겹쳐 반짝이지 않게 (11편)
        k.box((w, 0.13 * s, th), (w / 2 + 0.03 * s, y, 0), "#f4f1ea", rot=(0, 0, -18), rough=0.8, bevel=0.0)
        k.box((w * 0.8, 0.13 * s, th - 0.005 * s), (-w * 0.4 - 0.03 * s, y, 0), "#ece8e0", rot=(0, 0, 18), rough=0.8, bevel=0.0)
    k.cyl(0.06 * s, 0.4 * s, (0, -0.75 * s, 0), GOLD, rot=(90, 0, 0), r2=0.01 * s, rough=0.3)
    if ink:
        k.sphere(0.035 * s, (0, -0.96 * s, 0), "#1a1430", rough=0.2)


def candle_h(k):
    """손에 드는 작은 등불 (11편 수정: 늘어뜨린 손 아래로 매달려 외투와 겹치지 않음). 손잡이 고리가 위(z 0.45)."""
    k.box((0.06, 0.06, 0.3), (0, 0, 0.42), GOLD, rough=0.35)                                 # 손잡이
    k.cyl(0.3, 0.1, (0, 0, 0.25), GOLD, rough=0.35)                                           # 뚜껑
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box((0.06, 0.06, 0.7), (sx * 0.22, sy * 0.22, -0.15), GOLD, rough=0.35)        # 기둥
    k.box((0.4, 0.4, 0.55), (0, 0, -0.15), "#ffd9a0", emit=1.2, rough=0.6, bevel=0.0)       # 빛나는 유리
    k.box((0.52, 0.52, 0.1), (0, 0, -0.5), GOLD, rough=0.35)                                  # 바닥


def cs_slab(k):
    """움직이는 복도 벽 판 (폭 12, 두께 1.4, 높이 12; 바닥 z 0). 촛대 둘 + 액자 하나."""
    import castle_kit as CK  # noqa: F401
    k.box((12.0, 1.4, 12.0), (0, 0, 6.0), "#7d756d", rough=0.95, bevel=0.06)
    for z in (3.0, 6.0, 9.0):                                                               # 돌 줄눈
        k.box((12.04, 1.44, 0.12), (0, 0, z), "#5a534d", rough=0.95, bevel=0.0)
    for x in (-3.0, 0.0, 3.0):
        for z, off in ((1.5, 0), (4.5, 1.5), (7.5, 0), (10.5, 1.5)):
            k.box((0.12, 1.44, 3.0), (x + off, 0, z), "#5a534d", rough=0.95, bevel=0.0)
    k.box((12.4, 1.6, 0.6), (0, 0, 0.3), "#4e4843", rough=0.95)
    k.box((12.4, 1.6, 0.5), (0, 0, 12.0), "#4e4843", rough=0.95)
    for x in (-4.0, 4.0):                                                                   # 촛대 (+y 면)
        k.box((0.3, 0.6, 0.3), (x, 0.95, 5.0), "#2e2c30", rough=0.5)
        k.cyl(0.08, 0.45, (x, 1.2, 5.35), "#f2e8d4", rough=0.8)
        k.cyl(0.06, 0.2, (x, 1.2, 5.7), "#ffb050", r2=0.0, emit=9.0, bevel=0.0)
    k.box((3.0, 0.2, 3.8), (0, 0.8, 6.6), GOLD, rough=0.35)
    k.box((2.5, 0.25, 3.3), (0, 0.85, 6.6), "#2e3a2c", rough=0.8)


def floor_tile(k):
    """함정 방 바닥 돌판 (2 x 2 x 0.7, 윗면 z 0)."""
    rnd = random.Random(int(k.root.name[-3:].strip(".") or 0) if k.root.name[-3:].strip(".").isdigit() else 3)
    k.box((1.96, 1.96, 0.7), (0, 0, -0.35), "#6e6862", rough=0.95, bevel=0.06)
    k.box((1.5, 0.05, 0.02), (rnd.uniform(-0.2, 0.2), rnd.uniform(-0.6, 0.6), 0.005), "#4a4540", rot=(0, 0, rnd.uniform(-40, 40)),
          rough=1.0, bevel=0.0)


def home_door(k, img="alley_taeo", state="open", col="#7a4a2a"):
    """홀 벽에 새로 생긴 작은 나무문 (폭 3.6, 높이 6.4; 바닥 z 0, 앞면 +y). open: 문짝이 안쪽으로 열려 눈 골목이 보임."""
    k.box((4.6, 0.8, 0.5), (0, 0, 6.75), "#6e6862", rough=0.9)                              # 돌 테두리
    for sx in (-1, 1):
        k.box((0.5, 0.8, 7.0), (sx * 2.05, 0, 3.5), "#6e6862", rough=0.9)
    k.box((4.0, 0.9, 0.15), (0, 0.05, 0.08), "#5a534d", rough=0.9)
    if state == "closed":
        k.box((3.6, 0.3, 6.4), (0, 0, 3.2), col, rough=0.75)
        for x in (-1.2, 0.0, 1.2):
            k.box((0.06, 0.34, 6.3), (x, 0, 3.2), "#3a2416", rough=0.8, bevel=0.0)
        for z in (1.2, 5.2):
            k.box((3.5, 0.36, 0.25), (0, 0, z), "#2e2c30", rough=0.5)
        k.sphere(0.16, (1.25, 0.25, 3.2), GOLD, rough=0.3)
        return
    _img_panel(k, img, 3.6, 6.4, (0, -0.3, 3.2), emit=1.6, rough=1.0)                    # 문 너머 골목 (스스로 빛남)
    k.box((4.2, 2.0, 0.3), (0, -1.2, 0.02), "#eef2fa", rough=0.85)                          # 문턱 안으로 쌓인 눈
    k.box((3.6, 0.3, 6.4), (-1.6, -1.6, 3.2), col, rot=(0, 0, -100), rough=0.75)            # 안쪽으로 열린 문짝
    k.sphere(0.6, (0, 0.6, 0.4), "#ffd9a0", emit=0.0, rough=1.0) if False else None


def portrait(k, img="pt_old0"):
    """금 액자 초상화 (3.0 x 3.8, 가운데 z 0, 앞면 +y)."""
    k.box((3.4, 0.3, 4.2), (0, -0.1, 0), GOLD, rough=0.35)
    k.box((3.0, 0.32, 3.8), (0, -0.08, 0), "#7a5a24", rough=0.5)
    _img_panel(k, img, 2.7, 3.42, (0, 0.14, 0), emit=0.05, rough=0.9)
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.sphere(0.2, (sx * 1.6, 0.1, sz * 2.0), GOLD, rough=0.3)


def clock_hand(k, length=7.0, w=0.5):
    """시계 바늘: 회전축이 root (y 축 회전은 path pitch 로 못 하므로 세워서 roll 대신 yaw... -> 판 앞에 수평으로 눕혀 씀).
    바늘은 +z 방향으로 길이 length (축에서 위로)."""
    k.box((w, 0.2, length), (0, 0, length / 2 - 0.6), "#1e1a16", rough=0.4)
    k.cyl(w * 0.9, 0.3, (0, 0, length - 0.4), "#1e1a16", rot=(90, 0, 0), sides=3, rough=0.4)
    k.cyl(0.6, 0.4, (0, 0.05, 0), GOLD, rot=(90, 0, 0), rough=0.3)


def gear(k, r=3.0, teeth=18, th=0.6, col="#8a6a3a"):
    """수평 톱니바퀴 (yaw 로 돈다, 가운데 z 0)."""
    k.cyl(r, th, (0, 0, 0), col, sides=48, rough=0.45)
    k.cyl(r * 0.35, th + 0.2, (0, 0, 0), "#5a4424", sides=24, rough=0.45)
    for i in range(teeth):
        a = 2 * math.pi * i / teeth
        k.box((0.55, 0.7, th), (math.cos(a) * (r + 0.3), math.sin(a) * (r + 0.3), 0), col, rot=(0, 0, math.degrees(a)),
              rough=0.45, bevel=0.02)
    for i in range(5):
        a = 2 * math.pi * i / 5
        k.box((r * 0.55, 0.4, th * 0.8), (math.cos(a) * r * 0.62, math.sin(a) * r * 0.62, 0), "#5a4424",
              rot=(0, 0, math.degrees(a)), rough=0.45, bevel=0.0)


def bell(k):
    """종 (높이 5, 매단 점 z 0, 아래로)."""
    k.cyl(2.6, 4.0, (0, 0, -3.0), "#b08a3a", r2=1.3, sides=40, rough=0.35)
    k.cyl(2.8, 0.4, (0, 0, -4.9), "#9a7630", sides=40, rough=0.35)
    k.cyl(1.4, 0.8, (0, 0, -0.8), "#9a7630", sides=32, rough=0.35)
    k.box((0.5, 0.5, 1.0), (0, 0, -0.2), "#2e2c30", rough=0.5)
    k.sphere(0.6, (0, 0, -4.6), "#2e2c30", rough=0.5)


def keeper_shadow(k, arm="down"):
    """성지기 그림자 (키 약 11): 바닥까지 끌리는 검푸른 두건 망토, 얼굴 자리는 어둠 + 희미한 눈 두 개, 긴 팔과 큰 깃펜.
    arm: down / draw (깃펜을 들어 지도에 그음) / reach (손을 내밂)."""
    cloak, edge = "#1c1c34", "#2c2c52"
    k.cyl(2.6, 8.5, (0, 0, 4.25), cloak, r2=1.3, sides=32, rough=0.95)
    for i in range(10):                                                                     # 너덜한 아랫자락
        a = 2 * math.pi * i / 10
        k.box((1.0, 0.3, 1.2), (math.cos(a) * 2.45, math.sin(a) * 2.45, 0.5), edge, rot=(0, 0, math.degrees(a) + 90),
              rough=0.95, bevel=0.0)
    k.cyl(1.5, 1.6, (0, 0, 8.6), cloak, r2=1.15, sides=28, rough=0.95)                       # 어깨
    k.sphere(1.25, (0, 0.05, 10.0), cloak, scale=(1.0, 1.0, 1.15), rough=0.95)              # 두건
    k.cyl(0.55, 1.3, (0, 0.1, 11.2), cloak, r2=0.05, sides=16, rough=0.95)                  # 두건 끝
    k.sphere(0.85, (0, 0.85, 9.85), "#02020a", scale=(0.85, 0.55, 1.0), rough=1.0)             # 얼굴 어둠
    for sx in (-1, 1):
        k.sphere(0.13, (sx * 0.3, 1.33, 10.0), "#ffe8b0", emit=7.0, scale=(1.0, 0.5, 0.7))     # 희미한 눈
    for sx in (-1, 1):
        if arm == "draw" and sx > 0:
            k.cyl(0.42, 4.4, (1.9, 1.3, 9.6), cloak, rot=(-60, 0, -40), r2=0.32, sides=12, rough=0.95)
            k.sphere(0.4, (3.3, 2.7, 10.9), "#2a2a40", rough=0.9)
            continue
        if arm == "reach" and sx > 0:
            k.cyl(0.42, 4.2, (1.6, 1.9, 7.8), cloak, rot=(-80, 0, -20), r2=0.32, sides=12, rough=0.95)
            k.sphere(0.4, (2.3, 3.9, 7.6), "#2a2a40", rough=0.9)
            continue
        k.cyl(0.42, 4.6, (sx * 1.85, 0.2, 6.6), cloak, rot=(0, sx * 12, 0), r2=0.32, sides=12, rough=0.95)
        k.sphere(0.4, (sx * 2.3, 0.2, 4.3), "#2a2a40", rough=0.9)
    # 깃펜 (오른손)
    import proplib
    q = proplib.Kit("cs_kq")
    quill(q, 1.8)
    q.root.parent = k.root
    if arm == "draw":
        q.root.location = (3.35, 2.9, 10.9)
        q.root.rotation_euler = (math.radians(-30), 0, math.radians(-150))
    elif arm == "reach":
        q.root.location = (-2.3, 0.6, 4.6)
        q.root.rotation_euler = (math.radians(-80), 0, math.radians(10))
    else:
        q.root.location = (2.35, 0.6, 4.6)
        q.root.rotation_euler = (math.radians(-80), 0, math.radians(-10))


def footprints(k, n=26):
    """눈 위 발자국 두 줄 (멀어지며 -y 쪽으로). 시작 y 0."""
    for j, x0 in enumerate((-0.9, 0.9)):
        for i in range(n):
            x = x0 + (0.32 if i % 2 else -0.32) + math.sin(i * 0.35 + j) * 0.25
            y = -i * 1.25
            k.box((0.42, 0.78, 0.08), (x, y, 0.05), "#8d9cc2", rough=1.0, bevel=0.04)


def snowfall(k, n=220, w=24.0, d=14.0, h=16.0, seed=5):
    """눈송이 구름 (path 로 아래로 흘려 씀)."""
    rnd = random.Random(seed)
    for _ in range(n):
        k.sphere(rnd.uniform(0.05, 0.11), (rnd.uniform(-w / 2, w / 2), rnd.uniform(-d / 2, d / 2), rnd.uniform(0, h)),
                 "#ffffff", emit=1.5, rough=1.0)


def ink_spark(k, n=40, seed=3):
    """지도 위를 달리는 금빛 잉크 불꽃 (자정 다시 그리기)."""
    rnd = random.Random(seed)
    for _ in range(n):
        k.sphere(rnd.uniform(0.06, 0.16), (rnd.uniform(-7, 7), 0.4, rnd.uniform(-4.6, 4.6)), "#ffd56a", emit=9.0)


def stair_flight(k, steps=10, w=6.0, rise=0.8, run=1.2, col="#7c7570"):
    """돌계단 한 줄 (아래 끝 y 0 에서 -y 로 올라감) + 난간."""
    for i in range(steps):
        k.box((w, run, rise * (i + 1)), (0, -run * i - run / 2, rise * (i + 1) / 2), col, rough=0.95, bevel=0.03)
    for sx in (-1, 1):
        for i in range(0, steps, 2):
            k.box((0.18, 0.18, 2.4), (sx * (w / 2 - 0.2), -run * i - run / 2, rise * (i + 1) + 1.2), "#2e2c30", rough=0.5)
        L = math.hypot(run * steps, rise * steps)
        k.box((0.24, L, 0.2), (sx * (w / 2 - 0.2), -run * steps / 2, rise * steps / 2 + 2.4),
              "#2e2c30", rot=(math.degrees(math.atan2(rise, run)), 0, 0), rough=0.5)


BUILDERS = {"castle_map_" + c: (lambda c: (lambda k: castle_map(k, "map_" + c)))(c) for c in "abcde"}
BUILDERS.update({"castle_map_glow_" + c: (lambda c: (lambda k: castle_map(k, "map_" + c, glow=True)))(c) for c in "abcde"})
BUILDERS.update({
    "quill": lambda k: quill(k, 0.55), "quill_big": lambda k: quill(k, 1.8), "candle_h": candle_h, "cs_slab": cs_slab,
    "floor_tile": floor_tile, "home_door": home_door, "home_door_b": lambda k: home_door(k, "alley_b", col="#3a4a6a"),
    "home_door_closed": lambda k: home_door(k, state="closed"),
    "clock_hand_h": lambda k: clock_hand(k, 5.0, 0.6), "clock_hand_m": lambda k: clock_hand(k, 7.5, 0.4),
    "gear": gear, "gear_s": lambda k: gear(k, 1.8, 12, 0.5, "#9a7a40"), "bell": bell,
    "keeper": keeper_shadow, "keeper_draw": lambda k: keeper_shadow(k, "draw"),
    "keeper_reach": lambda k: keeper_shadow(k, "reach"),
    "footprints": footprints, "snowfall": snowfall, "ink_spark": ink_spark, "stair_flight": stair_flight,
})
for _p in ("pt_keeper", "pt_old0", "pt_old1", "pt_old2", "pt_old3"):
    BUILDERS["portrait_" + _p[3:]] = (lambda p: (lambda k: portrait(k, p)))(_p)
    BUILDERS["portrait_" + _p[3:] + "_look"] = (lambda p: (lambda k: portrait(k, p + "_look")))(_p)

SIZES = {n: dict(size=(16.0, 1.0, 11.0)) for n in BUILDERS if n.startswith("castle_map")}
SIZES.update({
    "quill": dict(size=(0.4, 1.6, 0.1), hand=True, grip=(0.0, 0.0, -1.0), hold_rot=(-90.0, 0.0, 0.0)),
    "candle_h": dict(size=(0.7, 0.7, 1.6), hand=True, grip=(0.0, 0.0, -1.05), hold_rot=(0.0, 0.0, 0.0)),
    "quill_big": dict(size=(1.2, 4.6, 0.3)), "cs_slab": dict(size=(12.4, 1.6, 12.4)), "floor_tile": dict(size=(2.0, 2.0, 0.7)),
    "home_door": dict(size=(4.6, 1.0, 7.0)), "home_door_b": dict(size=(4.6, 1.0, 7.0)),
    "home_door_closed": dict(size=(4.6, 1.0, 7.0)), "clock_hand_h": dict(size=(0.6, 0.3, 5.0)),
    "clock_hand_m": dict(size=(0.4, 0.3, 7.5)), "gear": dict(size=(7.0, 7.0, 0.6)), "gear_s": dict(size=(4.4, 4.4, 0.5)),
    "bell": dict(size=(5.6, 5.6, 5.0)), "keeper": dict(size=(5.6, 5.6, 11.5)), "keeper_draw": dict(size=(5.6, 5.6, 11.5)),
    "keeper_reach": dict(size=(5.6, 5.6, 11.5)), "footprints": dict(size=(3.0, 33.0, 0.1)),
    "snowfall": dict(size=(24.0, 14.0, 16.0)), "ink_spark": dict(size=(14.0, 1.0, 9.4)),
    "stair_flight": dict(size=(6.0, 12.0, 10.0)),
})
for _n in BUILDERS:
    if _n.startswith("portrait_"):
        SIZES[_n] = dict(size=(3.4, 0.4, 4.2))


def clock_hands(k, hh=11, mm=59):
    """시계 바늘 한 쌍 (판 앞, 세운 평면 x-z, 가운데 root). y 축 회전은 path 로 못 해서 시각별로 따로 만든다."""
    def hand(L, w, ang, col="#1e1a16", y=0.15, th=0.25):
        a = math.radians(ang)
        cx, cz = math.sin(a) * (L / 2 - 0.5), math.cos(a) * (L / 2 - 0.5)
        k.box((w, th, L), (cx, y, cz), col, rot=(0, ang, 0), rough=0.4)
        tx, tz = math.sin(a) * (L - 0.6), math.cos(a) * (L - 0.6)
        k.box((w * 2.2, th - 0.04, w * 2.2), (tx, y, tz), col, rot=(0, ang + 45, 0), rough=0.4)
    hand(7.6, 0.38, mm * 6.0, y=0.24, th=0.2)        # 분침은 시침보다 앞 (12시에 겹쳐도 면이 같은 평면에 안 놓임, 11편)
    hand(5.0, 0.6, (hh % 12) * 30.0 + mm * 0.5, y=0.08, th=0.22)
    k.cyl(0.7, 0.5, (0, 0.3, 0), GOLD, rot=(90, 0, 0), rough=0.3)


def castle_far(k, lit=True):
    """멀리 보이는 성 (폭 약 60, 높이 50, 앞면 +y): 뾰족 지붕 탑 여럿, 성벽, 불 켜진 창."""
    st, roof = "#5a5660", "#2a2a40"
    win = "#ffc874"
    k.box((50, 8, 14), (0, 0, 7), st, rough=0.95)
    for x in (-20, -8, 4, 18):
        k.box((1.6, 8.2, 2.0), (x, 0, 15), st, rough=0.95)
    towers = [(-26, 0, 6, 30), (-14, -6, 7, 40), (0, -10, 9, 50), (14, -6, 7, 38), (26, 0, 6, 28)]
    for (x, y, r, h) in towers:
        k.cyl(r, h, (x, y, h / 2), st, sides=12, rough=0.95)
        k.cyl(r * 1.25, h * 0.45, (x, y, h + h * 0.22), roof, r2=0.0, sides=12, rough=0.8)
        for j in range(int(h / 9)):
            k.box((1.2, 0.4, 2.0), (x, y + r + 0.05, 5 + j * 8.5), win if lit else "#22222a", emit=3.0 if lit else 0.0,
                  rough=0.5)
    k.box((8, 0.6, 10), (0, 4.1, 5), "#2a1e16", rough=0.8)                                  # 성문
    for (x, y, r, h) in towers:
        k.cyl(r * 1.26, 1.2, (x, y, h + 0.4), "#e8eef8", sides=12, rough=0.9)               # 지붕 아래 눈


BUILDERS.update({"clock_hands_1159": lambda k: clock_hands(k, 11, 59), "clock_hands_1200": lambda k: clock_hands(k, 0, 0),
                 "castle_far": castle_far})
SIZES.update({"clock_hands_1159": dict(size=(9.0, 0.6, 9.0)), "clock_hands_1200": dict(size=(9.0, 0.6, 9.0)),
              "castle_far": dict(size=(60.0, 30.0, 62.0))})
