# -*- coding: utf-8 -*-
"""17편 "들어온 손님은 7명, 나간 손님은 6명" (편의점 알바의 밤샘 추리) 소품. 전부 직접 모델링 (2026-12, 상업용 OK).

game_props.py 와 같은 방식: kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (cv_props_install.py).
바닥 z = 0, 앞 = +y (카메라 쪽), 캐릭터 키 약 5. 글씨는 Black Han Sans (OFL, 상업용 OK).
가게 이름은 가상의 "24 밤별마트". 실제 편의점 브랜드·경찰 휘장·실제 차종과 닮지 않은 창작 소품이다.

반짝임(z-fighting) 방지: 같은 방향 면은 0.04 이상 떨어뜨림. 판 위 글씨·장식은 판 앞면에서 0.06 띄움(또는 판에 반쯤 묻음).
감싸는 띠는 0.06 크게. 가는 선·촘촘한 격자·작은 점 무늬 없음. 반투명 재질 없음. 바닥에 깔리는 효과 없음.

손 소품 (hand=True): 바닥 z 0, 가운데 x/y 0 기준 (engine 기본 손 자리), 앞(+y) = 몸에서 먼 쪽.
- cup_ramen_hand (뚜껑 닫힌 컵라면), receipt_hand, hot_pack, barcode_scanner, phone / phone_cv, umbrella_yellow (손잡이 = 원점, +y 쪽이 우산 끝)
  * 엔진의 held "phone" 은 엔진 자체 상자 폰을 쓴다. 이 폰을 손에 들리려면 "phone_cv" 를 쓴다.
놓는 소품:
- cup_ramen (뚜껑 반쯤 열림, 김 덩어리 3개가 3초 주기로 천천히 오름: 물체 이름 cv_steam*), cup_ramen_closed
- chopsticks_wrapped, receipt_flat (바닥에 눕힌 영수증, 컵라면 밑), hot_pack_stack (핫팩 3개 눕혀 쌓음)
- receipt / receipt_hl : 공중에 떠서 +y 를 보는 세운 영수증 (가로 1.6, 세로 2.5, 가운데 원점). _hl = "핫팩 3" 줄 노란 형광펜
- pos_register, cctv_monitor (화면 = 물체 이름 "cctv_screen", UV 0..1, 앞에서 보면 똑바로; 4분할 십자 틀은 화면 앞 0.06),
  cctv_cam (원점 = 천장 붙는 점, 아래로 매달림, 렌즈 +y), emergency_button / emergency_button_on (원점 = 판 뒷면 가운데, 벽에 붙음, 앞 +y)
- hot_water_dispenser, drink_box, drink_box_stack (높이 약 3.5)
- store_cooler_door (닫힘) / store_cooler_door_open (안쪽으로 70도, -y 쪽): 원점 = 경첩 아래 끝, 문짝이 +x 로 2.6
- door_bell (원점 = 벽 붙는 점, 종은 "door_bell_swing" 빈 물체 아래 → x 축으로 돌리면 흔들림)
- car / car_b (둥근 블록 승용차, 길이 10 = x, 폭 4.5), car_broken (+y 쪽 앞 옆유리 깨짐, 바닥에 큰 조각 4개)
- police_car (하양·남색, 지붕 경광등, 옆·뒤 글자 "경찰"), police_light_on (경광등 빨강·파랑이 1초 주기로 부드럽게 번갈아 밝아짐)
- dog_small (갈색 작은 강아지, 머리 +y), leash (원점 = 할아버지 손 높이 z 2.6, 끝 = (2.4, 0, 1.2) 강아지 목줄 자리)
- timer_3min (지름 2, 가운데 원점, +y 를 봄. 바늘 = 빈 물체 "timer_hand" 의 rotation_euler.y, 시계 방향 = 음수)
- counter_7_6 ("IN 7 / OUT 6") / counter_7_7 ("IN 7 / OUT 7", 초록): 가로 6, 가운데 원점, +y 를 봄
"""
import math
import random

import game_props as G

_mesh, _seg, _tube, _prism, _lathe, _group, _round_rect, _plate = (G._mesh, G._seg, G._tube, G._prism, G._lathe,
                                                                    G._group, G._round_rect, G._plate)

# ------------------------------------------------------------------ 색
INK = "#1c1d22"
PAPER = "#f4f2ec"
CUP = "#f3eee2"
CUP_RED = "#d8432a"
CUP_ORG = "#f08a24"
LID = "#ece8de"
BROTH = "#c46f2c"
NOODLE = "#f0cf78"
ORANGE = "#ff7a1a"
HL = "#ffe94a"
CHAR = "#2b2f36"
CHAR2 = "#41464f"
LIME = "#8fdc4e"
STEEL = "#c3c9d0"
STEEL2 = "#9aa2ab"
CARD = "#c79a62"
CARD_DK = "#8d6538"
TAPE = "#d9b37a"
GLASS = "#23303d"
NAVY = "#1d2c5c"
WHITE = "#f3f5f8"
RED = "#e23a3a"
BLUE = "#2f6bff"
BROWN = "#9a6a3e"
MUZZLE = "#dcb68c"
YELLOW = "#ffd23a"
GOLD = "#d4a537"


# ------------------------------------------------------------------ 도우미
def _txt(k, body, loc, size, color, emit=0.0, rot=None, yaw=0.0, extrude=0.01, align="CENTER"):
    """글씨. 기본은 +y 를 봄 (yaw 로 돌림). rot=(rx, ry, rz) 를 주면 그 회전 (위를 보는 글씨: (0, 0, 180))."""
    ob = G._text(k, body, loc, size, color, emit=emit, yaw=yaw, extrude=extrude, align=align)
    if rot is not None:
        ob.rotation_euler = tuple(math.radians(a) for a in rot)
    return ob


def _bev(ob, w, seg=3):
    md = ob.modifiers.new("bevel", "BEVEL")
    md.width = w
    md.segments = seg
    md.limit_method = "ANGLE"
    md.harden_normals = True
    return ob


def _fcurves(idb):
    ad = idb.animation_data
    if ad is None or ad.action is None:
        return []
    act = ad.action
    try:
        return list(act.fcurves)
    except AttributeError:
        pass
    out = []
    try:
        from bpy_extras import anim_utils
        cb = anim_utils.action_get_channelbag_for_slot(act, ad.action_slot)
        if cb is not None:
            return list(cb.fcurves)
    except Exception:
        pass
    for layer in act.layers:
        for strip in layer.strips:
            for cb in strip.channelbags:
                out += list(cb.fcurves)
    return out


def _loop(idb, interp="BEZIER"):
    """키프레임을 끝없이 되풀이 (CYCLES)."""
    for fc in _fcurves(idb):
        for kp in fc.keyframe_points:
            kp.interpolation = interp
        if not any(m.type == "CYCLES" for m in fc.modifiers):
            fc.modifiers.new("CYCLES")


def _uv_quad(k, name, w, h, y, color, emit=0.6, cz=0.0):
    """+y 를 보는 사각 면 (UV 0..1, 앞에서 보면 똑바로). 연출에서 재질/이미지를 바꿔 덮을 수 있게 이름을 붙임."""
    import bpy
    import proplib
    me = bpy.data.meshes.new(name)
    me.from_pydata([(w / 2, y, cz - h / 2), (-w / 2, y, cz - h / 2), (-w / 2, y, cz + h / 2), (w / 2, y, cz + h / 2)], [],
                   [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="UVMap")
    for li, (u, v) in zip(range(4), ((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[li].uv = (u, v)
    me.materials.append(proplib._m(color, 0.5, emit))
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = k.root
    return ob


def _pivot(k, name, loc, fn, rot=(0, 0, 0)):
    """fn 이 만드는 부품을 이름 붙은 빈 물체(name) 아래에 묶음 (연출에서 돌리는 바늘·종·문)."""
    piv = _group(k, fn, loc, rot)
    piv.name = name
    return piv


# ------------------------------------------------------------------ 컵라면
def _cup(k, lid="half"):
    """컵 몸통 (바닥 지름 0.6, 위 지름 0.9, 높이 0.72) + 빨강·주황 띠. lid: half / closed / none."""
    prof = [(0.0, 0.0), (0.29, 0.0), (0.31, 0.03), (0.42, 0.66), (0.455, 0.69), (0.455, 0.72), (0.42, 0.72),
            (0.395, 0.64), (0.355, 0.5), (0.0, 0.5)]
    _lathe(k, prof, CUP, sides=40, rough=0.55)
    # 띠: 몸통 바깥 0.035 (같은 기울기로 감쌈)
    for (z0, z1, col) in ((0.1, 0.3, CUP_ORG), (0.3, 0.56, CUP_RED)):
        def r_at(z):
            return 0.31 + (0.42 - 0.31) * (z - 0.03) / 0.63 + 0.035
        _lathe(k, [(r_at(z0) - 0.03, z0), (r_at(z0), z0), (r_at(z1), z1), (r_at(z1) - 0.03, z1)], col, sides=40,
               rough=0.5)
    if lid == "closed":
        k.cyl(0.47, 0.05, (0, 0, 0.745), LID, sides=40, rough=0.45, bevel=0.0)              # 윗면 0.77 (테두리 0.72 + 0.05)
        k.cyl(0.26, 0.03, (0, 0, 0.8), CUP_ORG, sides=32, rough=0.5, bevel=0.0)            # 뚜껑 무늬 원 (윗면 0.815)
        _prism(k, [(0.40, -0.12), (0.62, -0.1), (0.62, 0.1), (0.40, 0.12)], 0.03, LID, "xy", 0.81)  # 뜯는 탭
        _txt(k, "라면", (0, 0, 0.865), 0.22, WHITE, rot=(0, 0, 180), extrude=0.01)
    elif lid == "half":
        # 뒤쪽 반 (y < 0) 은 덮인 채, 앞쪽 반은 경첩(x 축)에서 뒤로 젖혀 섬
        half = [(0.47 * math.cos(math.radians(a)), -0.47 * math.sin(math.radians(a))) for a in range(0, 181, 10)]
        _prism(k, half, 0.05, LID, "xy", 0.745, rough=0.45)
        _prism(k, [(0.26 * math.cos(math.radians(a)), -0.26 * math.sin(math.radians(a)) - 0.05)
                   for a in range(0, 181, 15)], 0.03, CUP_ORG, "xy", 0.8, rough=0.5)

        def flap(kk):
            fl = [(0.47 * math.cos(math.radians(a)), 0.47 * math.sin(math.radians(a))) for a in range(0, 181, 10)]
            _prism(kk, fl, 0.03, "#d5d8dc", "xy", 0.0, rough=0.35)                           # 은박 안쪽
            _prism(kk, [(-0.1, 0.45), (0.1, 0.45), (0.12, 0.62), (-0.12, 0.62)], 0.03, "#d5d8dc", "xy", 0.0)  # 탭
        _group(k, flap, (0, 0.0, 0.755), rot=(112, 0, 0))
        # 안: 국물 + 면 (앞쪽 반이 보임)
        k.cyl(0.39, 0.06, (0, 0, 0.6), BROTH, sides=40, rough=0.35, bevel=0.0)
        rnd = random.Random(17)
        for i in range(4):
            y0 = 0.06 + i * 0.07
            pts = [(-0.3 + 0.6 * t / 6, y0 + 0.05 * math.sin(t * 1.7 + i), 0.645) for t in range(7)]
            pts = [p for p in pts if p[0] ** 2 + p[1] ** 2 < 0.33 ** 2]
            if len(pts) >= 3:
                _tube(k, pts, 0.032, NOODLE, sides=8, rough=0.5)
        for (x, y, c) in ((-0.15, 0.2, "#5fbf4a"), (0.12, 0.1, "#5fbf4a"), (0.05, 0.28, "#e8743a")):
            k.box((0.11, 0.11, 0.05), (x, y, 0.66), c, rot=(0, 0, rnd.uniform(0, 90)), bevel=0.015)


def _steam(k):
    """불투명한 부드러운 흰 김 덩어리 3개: 3초(72프레임) 주기로 천천히 오르며 커졌다 작아짐 (끝에서 크기 0 → 이음매 없음)."""
    import bpy
    P = 72
    for i, (x, y, r, ph) in enumerate(((-0.08, 0.16, 0.15, 0), (0.12, 0.2, 0.12, 24), (0.0, 0.08, 0.13, 48))):
        import bmesh
        bm = bmesh.new()                                   # 몽글몽글한 구름 덩어리: 구 3개를 한 메시로
        for (ox, oz, rr) in ((0.0, 0.0, 1.0), (-0.75, -0.25, 0.72), (0.7, -0.2, 0.66)):
            t = bmesh.new()
            bmesh.ops.create_uvsphere(t, u_segments=20, v_segments=12, radius=r * rr)
            bmesh.ops.scale(t, vec=(1.0, 0.9, 0.8), verts=t.verts)
            bmesh.ops.translate(t, vec=(ox * r, 0.0, oz * r), verts=t.verts)
            me = bpy.data.meshes.new("tmp_steam")
            t.to_mesh(me)
            t.free()
            bm.from_mesh(me)
            bpy.data.meshes.remove(me)
        ob = k._ob(bm, "#f2f4f6", (x, y, 0.95), (0, 0, 0), 0.95, 0.35, 0.0, True)
        ob.name = "cv_steam%d" % i
        for (t, z, s, dx) in ((0.0, 0.82, 0.02, 0.0), (0.3, 1.1, 1.0, 0.04), (0.65, 1.45, 0.9, -0.03),
                              (1.0, 1.8, 0.02, 0.0)):
            f = 1 + ph + t * P
            ob.location = (x + dx, y, z)
            ob.scale = (s, s, s)
            ob.keyframe_insert("location", frame=f)
            ob.keyframe_insert("scale", frame=f)
        _loop(ob)


def cup_ramen(k):
    """창가 테이블의 컵라면 (뚜껑 반쯤 젖힘, 국물·면, 김 덩어리 3개가 천천히 오름). 지름 0.95, 높이 0.8 (뚜껑 1.2)."""
    _cup(k, "half")
    _steam(k)


def cup_ramen_closed(k):
    """뚜껑 닫힌 컵라면 (뚜껑 위 흰 글씨 '라면')."""
    _cup(k, "closed")


def cup_ramen_hand(k):
    """손에 드는 뚜껑 닫힌 컵라면."""
    _cup(k, "closed")


def chopsticks_wrapped(k):
    """종이 포장된 나무젓가락 (눕힘, 길이 x 1.7): 흰 종이 + 빨간 띠, 한쪽 끝에 나무 끝 둘."""
    k.box((1.5, 0.22, 0.12), (0, 0, 0.062), PAPER, rough=0.8, bevel=0.03)
    k.box((0.2, 0.28, 0.18), (-0.42, 0, 0.062), CUP_RED, rough=0.7, bevel=0.03)
    for sy in (-1, 1):
        k.box((0.4, 0.06, 0.04), (0.82, sy * 0.035, 0.062), "#e1c08a", rough=0.75, bevel=0.012)


# ------------------------------------------------------------------ 영수증
_LINES = (("24 밤별마트", None, 0.27, 0.95), ("02:51", None, 0.22, 0.6), ("컵라면", "1", 0.24, 0.22),
          ("핫팩", "3", 0.24, -0.14), ("합계", "4,900", 0.25, -0.6), ("감사합니다", None, 0.15, -0.95))


def _receipt_board(k, hl=False):
    """+y 를 보는 세운 영수증 (가로 1.6, 세로 2.5, 가운데 원점). 아래 끝은 톱니 모양."""
    W, top, bot = 1.6, 1.2, -1.25
    pts = [(-W / 2, top), (W / 2, top), (W / 2, bot + 0.08)]
    n = 8
    for i in range(n):
        x0 = W / 2 - W * (i + 0.5) / n
        pts.append((x0, bot))
        pts.append((W / 2 - W * (i + 1) / n, bot + 0.08))
    _prism(k, pts, 0.03, PAPER, "xz", 0.0, rough=0.85)
    ty = 0.015 + (0.11 if hl else 0.06)
    for (left, right, s, z) in _LINES:
        if right is None:
            _txt(k, left, (0, ty, z), s, INK, extrude=0.006)
        else:
            _txt(k, left, (W / 2 - 0.18, ty, z), s, INK, extrude=0.006, align="LEFT")
            _txt(k, right, (-W / 2 + 0.18, ty, z), s, INK, extrude=0.006, align="RIGHT")
    for z in (0.4, -0.38):                                                     # 구분 띠 (굵게)
        k.box((1.3, 0.012, 0.07), (0, ty, z), "#8a8c92", rough=0.8, bevel=0.0)
    if hl:                                                                     # 형광펜: 종이 앞 0.06, 글씨는 그 앞 0.05
        stroke = [(0.72, -0.31), (-0.7, -0.29), (-0.76, -0.14), (-0.7, 0.01), (0.7, 0.03), (0.76, -0.12)]
        _prism(k, stroke, 0.012, HL, "xz", 0.015 + 0.06, rough=0.7, emit=0.4)


def receipt(k):
    """떠 있는 영수증 판 (+y 를 봄): 24 밤별마트 / 02:51 / 컵라면 1 / 핫팩 3 / 합계 4,900."""
    _receipt_board(k, False)


def receipt_hl(k):
    """같은 영수증, '핫팩 3' 줄에 노란 형광펜."""
    _receipt_board(k, True)


def receipt_hand(k):
    """손에 든 영수증 (0.75배, 아래 끝을 쥠, 글씨는 +y 쪽)."""
    _group(k, lambda kk: _receipt_board(kk, False), (0, 0, 1.25 * 0.75), scale=0.75)


def receipt_flat(k):
    """테이블 위에 눕힌 영수증 (컵라면 밑, 글씨 위를 봄, 윗줄이 -y 쪽)."""
    _group(k, lambda kk: _receipt_board(kk, False), (0, 0, 0.016), rot=(90, 0, 0))


# ------------------------------------------------------------------ 핫팩
def _hot_pack(k, cz=0.65, faces=(1, -1)):
    """흰 비닐 핫팩 (1.0 x 0.18 x 1.3), 위 끝 0.25 는 주황 봉합부 (몸통과 맞닿기만, 겹치지 않음), 앞뒤 '핫팩' + 불꽃."""
    k.box((1.0, 0.18, 1.05), (0, 0, cz - 0.125), "#f6f6f2", rough=0.45, bevel=0.07)
    k.box((1.0, 0.18, 0.25), (0, 0, cz + 0.525), ORANGE, rough=0.5, bevel=0.05)
    for yaw, sy in ((0.0, 1), (180.0, -1)):
        if sy not in faces:
            continue
        _txt(k, "핫팩", (0, sy * 0.15, cz + 0.08), 0.4, ORANGE, yaw=yaw, extrude=0.012)
        fl = [(0.0, cz - 0.55), (0.13, cz - 0.47), (0.16, cz - 0.35), (0.06, cz - 0.25), (0.02, cz - 0.32),
              (-0.04, cz - 0.22), (-0.15, cz - 0.35), (-0.13, cz - 0.47)]
        _prism(k, fl, 0.024, "#ff4a1a", "xz", sy * 0.115, rough=0.5)


def hot_pack(k):
    """손에 드는 핫팩."""
    _hot_pack(k)


def hot_pack_stack(k):
    """계산대 위 핫팩 3개 (눕혀 쌓음, 글씨 위를 봄)."""
    for i, yaw in enumerate((0.0, 7.0, -5.0)):                  # 아래 둘은 글씨 없이 (윗면이 가려짐), 맞닿게 쌓음
        _group(k, lambda kk, i=i: _hot_pack(kk, 0.0, (1,) if i == 2 else ()), (0.05 * i, -0.03 * i, 0.09 + i * 0.185),
               rot=(90, 0, yaw))


# ------------------------------------------------------------------ 바코드 스캐너
def barcode_scanner(k):
    """손 바코드 스캐너 (권총 모양, 짙은 회색 + 연두 띠, 앞(+y) 빨간 창). 손잡이 바닥 z 0."""
    k.box((0.3, 0.36, 0.9), (0, -0.05, 0.45), CHAR, rot=(-14, 0, 0), rough=0.5, bevel=0.1)
    k.box((0.4, 1.15, 0.44), (0, 0.22, 1.0), CHAR, rough=0.45, bevel=0.14)
    k.box((0.2, 0.7, 0.1), (0, 0.18, 1.23), LIME, rough=0.5, bevel=0.03)                # 윗면 띠 (0.06 위)
    k.box((0.3, 0.1, 0.3), (0, 0.79, 1.0), "#ff3a3a", rough=0.2, emit=2.5, bevel=0.03)  # 앞 창 (0.06 앞)
    k.box((0.14, 0.22, 0.26), (0, 0.24, 0.72), LIME, rot=(-14, 0, 0), rough=0.5, bevel=0.04)  # 방아쇠
    k.box((0.36, 0.34, 0.1), (0, -0.16, 0.03), CHAR2, rough=0.6, bevel=0.03)          # 손잡이 밑 마개


# ------------------------------------------------------------------ 폰
def phone(k):
    """손 휴대폰 (0.62 x 0.1 x 1.12, 아래 끝 z 0): 화면은 -y (든 사람 쪽), 뒤(+y)엔 카메라 둥근 판."""
    _plate(k, 0.62, 1.12, 0.1, "#1d2026", 0.0, 0.0, 0.56, r=0.1, rough=0.35)
    _plate(k, 0.52, 1.0, 0.04, "#7cc9ff", 0.0, -0.07, 0.56, r=0.07, rough=0.3, emit=1.1)
    _plate(k, 0.4, 0.24, 0.04, WHITE, 0.0, -0.12, 0.78, r=0.06, rough=0.4, emit=1.2)     # 통화 카드
    k.cyl(0.08, 0.04, (0, -0.12, 0.3), "#3ad16a", rot=(90, 0, 0), sides=20, emit=1.5, bevel=0.0)  # 통화 버튼
    k.cyl(0.11, 0.04, (0.14, 0.08, 0.95), "#2a2d34", rot=(90, 0, 0), sides=20, bevel=0.0)
    k.cyl(0.06, 0.04, (0.14, 0.12, 0.95), "#0e0f12", rot=(90, 0, 0), sides=16, rough=0.1, bevel=0.0)


phone_cv = phone


# ------------------------------------------------------------------ 포스기
def pos_register(k):
    """계산대 위 포스기 (폭 1.7, 높이 1.9): 돈통 받침 + 비스듬한 화면(+y 를 봄) + 굵은 키 9개 + 카드 단말기."""
    k.box((1.7, 1.4, 0.45), (0, 0, 0.225), CHAR2, rough=0.5, bevel=0.06)
    k.box((1.5, 0.1, 0.16), (0, 0.69, 0.2), CHAR, rough=0.4, bevel=0.03)                # 돈통 손잡이 홈 (0.04 앞)
    k.box((0.9, 0.62, 0.14), (-0.25, 0.32, 0.47), CHAR, rough=0.5, bevel=0.04)           # 키 판 (위 0.06)
    for i in range(3):
        for j in range(3):
            k.box((0.2, 0.15, 0.08), (-0.52 + i * 0.27, 0.13 + j * 0.2, 0.55), "#e9ebee", rough=0.5, bevel=0.025)
    k.box((0.36, 0.5, 0.26), (0.55, 0.32, 0.55), "#30343b", rough=0.4, bevel=0.05)        # 카드 단말기
    k.box((0.2, 0.08, 0.12), (0.55, 0.59, 0.6), "#4fd18a", emit=1.2, bevel=0.02)
    k.cyl(0.09, 0.55, (0, -0.35, 0.72), CHAR, sides=16)                                   # 화면 기둥

    def screen(kk):
        kk.box((1.4, 0.14, 0.95), (0, 0, 0), CHAR, rough=0.4, bevel=0.06)
        kk.box((1.22, 0.06, 0.78), (0, 0.08, 0), "#bfe9ff", rough=0.4, emit=1.0, bevel=0.0)  # 화면 (0.03 앞)
        kk.box((1.1, 0.06, 0.16), (0, 0.14, 0.25), "#3aa66a", emit=1.2, bevel=0.0)          # 윗 띠 (0.04 더 앞)
        for z in (0.0, -0.2):
            kk.box((0.8, 0.06, 0.1), (-0.12, 0.14, z), WHITE, emit=1.2, bevel=0.0)
    _group(k, screen, (0, -0.35, 1.38), rot=(12, 0, 0))


# ------------------------------------------------------------------ CCTV
def cctv_monitor(k):
    """CCTV 모니터 (폭 2.2, 높이 2.05): 받침 + 몸통 + 화면 'cctv_screen' (UV, 연출에서 이미지로 덮음) + 4분할 십자 틀."""
    k.box((1.0, 0.75, 0.08), (0, -0.05, 0.04), CHAR, rough=0.5, bevel=0.03)
    k.box((0.3, 0.26, 0.5), (0, -0.05, 0.33), CHAR, rough=0.5, bevel=0.04)
    k.box((2.2, 0.5, 1.6), (0, 0, 1.25), "#25282e", rough=0.45, bevel=0.08)
    _uv_quad(k, "cctv_screen", 1.96, 1.36, 0.25 + 0.04, "#56655f", emit=0.8, cz=1.25)
    # 십자 틀 (한 덩어리, 화면 앞 0.06)
    a, b, w, h = 0.05, 0.05, 0.98, 0.68
    cross = [(a, b), (a, h), (-a, h), (-a, b), (-w, b), (-w, -b), (-a, -b), (-a, -h), (a, -h), (a, -b), (w, -b), (w, b)]
    _prism(k, [(x, z + 1.25) for x, z in cross], 0.06, "#25282e", "xz", 0.33, rough=0.45)
    k.sphere(0.045, (-0.98, 0.26, 0.51), "#ff2e2e", scale=(1, 0.6, 1), emit=3.0)               # 녹화 불


def cctv_cam(k):
    """천장 CCTV 카메라 (원점 = 천장 붙는 점, 아래로 매달림, 렌즈는 +y 로 25도 내려다봄)."""
    k.cyl(0.3, 0.08, (0, 0, -0.04), "#e3e6ea", sides=24, rough=0.5)
    k.box((0.14, 0.14, 0.5), (0, 0, -0.3), "#c9cdd2", rough=0.5, bevel=0.03)

    def cam(kk):
        kk.box((0.5, 1.0, 0.46), (0, 0.15, 0), "#eef0f2", rough=0.45, bevel=0.1)
        kk.box((0.6, 1.08, 0.08), (0, 0.2, 0.27), "#c9cdd2", rough=0.45, bevel=0.03)          # 차양 (윗면 0.04 위)
        kk.cyl(0.17, 0.12, (0, 0.67, 0), "#15171b", rot=(90, 0, 0), sides=24, rough=0.15)      # 렌즈 (0.06 앞)
        kk.cyl(0.09, 0.04, (0, 0.76, 0), "#2a4a6a", rot=(90, 0, 0), sides=20, rough=0.05, bevel=0.0)
        kk.sphere(0.045, (0.17, 0.66, 0.14), "#ff2e2e", emit=3.0)
    _group(k, cam, (0, 0, -0.68), rot=(-25, 0, 0))


# ------------------------------------------------------------------ 비상벨
def _ebutton(k, on=False):
    k.box((0.9, 0.08, 1.12), (0, 0.04, 0), YELLOW, rough=0.45, bevel=0.04)
    k.cyl(0.32, 0.1, (0, 0.12, -0.1), "#2a2c31", rot=(90, 0, 0), sides=32, rough=0.4)
    if on:
        k.sphere(0.25, (0, 0.17, -0.1), "#ff3030", scale=(1, 0.32, 1), rough=0.2, emit=3.0)
    else:
        k.sphere(0.25, (0, 0.17, -0.1), "#e02424", scale=(1, 0.6, 1), rough=0.2, emit=0.3)
    _txt(k, "비상벨", (0, 0.08 + 0.06, 0.4), 0.18, INK, extrude=0.01)


def emergency_button(k):
    """계산대 밑 비상벨 (원점 = 판 뒷면 가운데, 앞 +y): 노란 판 + 검은 받침 + 빨간 둥근 버튼 + '비상벨'."""
    _ebutton(k, False)


def emergency_button_on(k):
    """눌린 비상벨 (버튼이 들어가고 빨갛게 빛남)."""
    _ebutton(k, True)


# ------------------------------------------------------------------ 온수기
def hot_water_dispenser(k):
    """창가 테이블 위 온수기 (1.2 x 1.0 x 1.8): 흰 몸통, 앞 검은 판에 '온수', 빨강·파랑 버튼, 꼭지, 받침."""
    k.box((1.2, 1.0, 1.7), (0, 0, 0.85), "#eceff2", rough=0.4, bevel=0.1)
    k.box((1.06, 0.86, 0.12), (0, 0, 1.73), "#c9ced4", rough=0.35, bevel=0.04)
    k.box((1.0, 0.1, 0.62), (0, 0.52, 1.22), "#22262c", rough=0.35, bevel=0.03)
    _txt(k, "온수", (0, 0.57 + 0.06, 1.36), 0.28, "#ff6a3a", emit=1.5, extrude=0.01)
    for x, c in ((0.22, "#e5483b"), (-0.22, "#3b7be5")):
        k.cyl(0.09, 0.08, (x, 0.6, 1.05), c, rot=(90, 0, 0), sides=20, emit=0.6, bevel=0.0)
    k.box((0.3, 0.36, 0.2), (0, 0.6, 0.78), "#30343b", rough=0.4, bevel=0.05)              # 꼭지
    k.cyl(0.06, 0.16, (0, 0.68, 0.62), "#9aa2ab", sides=14, rough=0.3)
    k.box((0.86, 0.5, 0.1), (0, 0.66, 0.05), "#30343b", rough=0.5, bevel=0.03)             # 받침
    k.box((0.7, 0.36, 0.06), (0, 0.66, 0.11), "#4a4f57", rough=0.4, bevel=0.0)


# ------------------------------------------------------------------ 음료 상자
def _dbox(k, loc=(0, 0, 0), yaw=0.0, h=0.85, tape=True, faces=(1, -1)):
    def b(kk):
        kk.box((1.6, 1.1, h), (0, 0, h / 2), CARD, rough=0.85, bevel=0.04)
        if tape:
            kk.box((0.32, 1.2, 0.06), (0, 0, h + 0.01), TAPE, rough=0.6, bevel=0.01)      # 테이프 (위 0.04)
        for sy, yaw2 in ((1, 0.0), (-1, 180.0)):
            if sy not in faces:
                continue
            for dx in (-0.16, 0.16):
                _prism(kk, [(x * 1.2 + 0.45 * sy + dx, z * 1.0 + h * 0.2) for x, z in
                            [(-0.1, 0.0), (0.1, 0.0), (0.1, 0.38), (0.07, 0.45), (0.04, 0.56), (-0.04, 0.56),
                             (-0.07, 0.45), (-0.1, 0.38)]], 0.03, CARD_DK, "xz", sy * (0.55 + 0.045), rough=0.8)
            _txt(kk, "음료", (-0.35 * sy, sy * (0.55 + 0.06), h * 0.48), 0.3, CARD_DK, yaw=yaw2, extrude=0.01)
    _group(k, b, loc, rot=(0, 0, yaw))


def drink_box(k):
    """음료 상자 하나 (1.6 x 1.1 x 0.85): 골판지, 테이프, 앞뒤에 병 그림 둘 + '음료'."""
    _dbox(k)


def drink_box_stack(k):
    """냉장 창고 음료 상자 더미 (폭 3.3, 깊이 2.3, 높이 약 3.5): 3단 x 2열 x 앞뒤 2줄 + 맨 위 1개, 조금씩 비뚤게."""
    rnd = random.Random(7)
    h = 0.85
    for row in range(3):
        for col in (-1, 1):
            for dep in (-1, 1):
                _dbox(k, (col * 0.84 + rnd.uniform(-0.03, 0.03), dep * 0.6, row * h), rnd.uniform(-1.5, 1.5), h,
                      tape=row == 2, faces=(dep,))
    _dbox(k, (0.3, 0.3, 3 * h + 0.04), 6.0, h)                 # 맨 위 상자는 아래 테이프 위에 얹힘


# ------------------------------------------------------------------ 냉장 창고 문
def _cooler_leaf(k):
    W, H, T = 2.6, 6.6, 0.3
    k.box((W, T, H), (W / 2, 0, H / 2), STEEL, rough=0.35, bevel=0.05)
    k.box((W - 0.2, T + 0.1, 0.8), (W / 2, 0, 0.45), STEEL2, rough=0.4, bevel=0.03)          # 발판 (앞뒤 0.05)
    for sy, yaw in ((1, 0.0), (-1, 180.0)):
        y = sy * (T / 2)
        for z in (2.4, 4.0):
            k.box((0.12, 0.2, 0.12), (W - 0.35, y + sy * 0.1, z), STEEL2, bevel=0.03)
        _tube(k, [(W - 0.35, y + sy * 0.22, 2.3), (W - 0.35, y + sy * 0.22, 4.1)], 0.075, "#6d747d", sides=14,
              rough=0.3)
        k.box((1.7, 0.06, 0.5), (W / 2, y + sy * 0.02, 5.2), "#f6f7f9", rough=0.5, bevel=0.02)  # 표지판 (0.05 앞)
        _txt(k, "냉장 창고", (W / 2 + 0.0, y + sy * (0.05 + 0.06), 5.2), 0.3, "#2357b8", yaw=yaw, extrude=0.01)
        if sy > 0:
            k.box((1.7, 0.06, 0.36), (W / 2, y + 0.02, 4.6), "#d93a3a", rough=0.5, bevel=0.02)
            _txt(k, "직원 외 출입 금지", (W / 2, y + 0.11, 4.6), 0.18, WHITE, extrude=0.01)
    for z in (1.1, 5.6):
        k.cyl(0.1, 0.5, (0.0, 0.0, z), "#6d747d", sides=16, rough=0.3)


def store_cooler_door(k):
    """냉장 창고 문 (닫힘). 원점 = 경첩 아래 끝, 문짝이 +x 로 2.6, 높이 6.6, 두께 0.3."""
    _cooler_leaf(k)


def store_cooler_door_open(k):
    """냉장 창고 문 (같은 경첩 자리에서 안쪽(-y)으로 70도 열림)."""
    _group(k, _cooler_leaf, (0, 0, 0), rot=(0, 0, -70))


# ------------------------------------------------------------------ 문 종
def door_bell(k):
    """문 위 작은 종 (원점 = 벽 붙는 점, 팔이 +y 로 0.45). 종은 'door_bell_swing' 아래 (x 축 회전으로 흔들림)."""
    k.box((0.3, 0.06, 0.3), (0, 0.03, 0), "#6a5a3a", rough=0.5, bevel=0.02)
    _tube(k, [(0, 0.05, 0.0), (0, 0.2, 0.08), (0, 0.38, 0.1), (0, 0.48, 0.04)], 0.035, "#6a5a3a", sides=10)

    def bell(kk):
        _lathe(kk, [(0.0, -0.02), (0.05, -0.04), (0.12, -0.1), (0.15, -0.3), (0.21, -0.42), (0.22, -0.46),
                    (0.17, -0.44), (0.0, -0.44)], GOLD, sides=28, rough=0.25)
        kk.sphere(0.06, (0, 0, -0.5), "#8a6a2a", rough=0.3)
        kk.cyl(0.02, 0.1, (0, 0, -0.45), "#8a6a2a", sides=8, bevel=0.0)
    _pivot(k, "door_bell_swing", (0, 0.48, 0.0), bell)


# ------------------------------------------------------------------ 자동차
def _car(k, body="#4f6d8a", broken=False, police=False, light_on=False):
    """둥근 블록 승용차: 길이 10 (x, 앞 = +x), 폭 4.4, 높이 약 4.0. 어떤 실제 차종도 본뜨지 않음."""
    lower = "#f3f5f8" if police else body
    k.box((10.0, 4.4, 1.8), (0, 0, 1.45), lower, rough=0.35, bevel=0.45)
    cab = [(-3.2, 2.2), (2.6, 2.2), (1.6, 3.95), (-2.6, 3.95)]
    _bev(_prism(k, cab, 3.9, lower, "xz", 0.0, rough=0.35), 0.3)
    # 옆 유리 (양쪽 따로, 옆면 0.06 앞)
    fw = [(0.15, 2.55), (2.05, 2.55), (1.35, 3.62), (0.15, 3.62)]
    rw = [(-2.65, 2.55), (-0.15, 2.55), (-0.15, 3.62), (-2.25, 3.62)]
    for sy in (1, -1):
        for poly, is_front in ((fw, True), (rw, False)):
            if broken and sy > 0 and is_front:
                _prism(k, poly, 0.1, "#0b0d10", "xz", sy * 1.97, rough=0.9)          # 깨진 창 안 (어두운 차 안)
                shards = [[(0.15, 2.55), (1.0, 2.55), (0.6, 2.95), (0.15, 3.1)],
                          [(2.05, 2.55), (1.35, 2.55), (1.55, 2.85)],
                          [(0.15, 3.62), (0.9, 3.62), (0.4, 3.3)],
                          [(1.35, 3.62), (1.05, 3.62), (1.62, 3.2)]]
                for sh in shards:
                    _prism(k, sh, 0.05, "#a9bccb", "xz", sy * 2.06, rough=0.15)
            else:
                _prism(k, poly, 0.1, GLASS, "xz", sy * 1.97, rough=0.12)
    # 앞·뒤 유리 (기운 면 위 0.06)
    for (cx, cz, ang, L, nrm) in ((2.1, 3.075, -29.7, 1.35, (0.868, 0.496)), (-2.9, 3.075, 18.9, 1.2, (-0.946, 0.324))):
        k.box((0.1, 3.2, L), (cx + nrm[0] * 0.03, 0, cz + nrm[1] * 0.03), GLASS, rot=(0, ang, 0), rough=0.12,
              bevel=0.03)
    # 바퀴
    for x in (-3.3, 3.3):
        for sy in (1, -1):
            k.cyl(0.9, 0.6, (x, sy * 1.95, 0.9), "#1a1b1e", rot=(90, 0, 0), sides=28, rough=0.8, bevel=0.08)
            k.cyl(0.45, 0.1, (x, sy * 2.27, 0.9), "#aeb5bd", rot=(90, 0, 0), sides=24, rough=0.3, bevel=0.02)
    # 범퍼·등·그릴·손잡이·거울
    for sx in (1, -1):
        k.box((0.4, 4.2, 0.5), (sx * 5.0, 0, 0.8), "#2c2f35", rough=0.5, bevel=0.12)
        for sy in (1, -1):
            col, em = ("#f4efc8", 0.3) if sx > 0 else ("#d8222c", 0.5)
            k.box((0.14, 0.9, 0.42), (sx * 5.02, sy * 1.45, 1.85), col, rough=0.2, emit=em, bevel=0.04)
    for sy in (1, -1):
        k.box((0.45, 0.5, 0.3), (2.3, sy * 2.15, 2.55), "#2c2f35", rough=0.4, bevel=0.08)       # 거울
        for x in (() if police else (0.7, -1.7)):
            k.box((0.5, 0.12, 0.14), (x, sy * 2.24, 1.72), "#2c2f35", rough=0.4, bevel=0.04)   # 문 손잡이
    k.box((0.12, 1.5, 0.35), (5.02, 0, 1.7), "#2c2f35", rough=0.5, bevel=0.04)
    if police:
        for sy, yaw in ((1, 0.0), (-1, 180.0)):
            k.box((4.2, 0.12, 0.4), (0.0, sy * 2.24, 0.86), NAVY, rough=0.4, bevel=0.03)
            _txt(k, "경찰", (-0.3, sy * (2.2 + 0.07), 1.52), 0.86, NAVY, yaw=yaw, extrude=0.012)
        _txt(k, "경찰", (-5.0 - 0.07, 0, 1.45), 0.4, NAVY, yaw=90.0, extrude=0.012)
        _police_bar(k, light_on)


def _police_bar(k, on):
    """지붕 경광등: 받침 + 빨강(+y)·파랑(-y) 덮개. on: 1초 주기로 부드럽게 번갈아 밝아짐 (깜빡임 아님)."""
    import sets as S
    k.box((0.7, 2.9, 0.16), (-0.5, 0, 4.03), "#2c2f35", rough=0.4, bevel=0.04)
    for sy, col, ph in ((1, "#ff2a3a", 0), (-1, "#2a6bff", 12)):
        ob = k.box((0.55, 1.2, 0.36), (-0.5, sy * 0.68, 4.27), col, rough=0.25, bevel=0.08)
        m = S.mat("cv_pl_%s_%d" % (col.strip("#"), int(on)), col, 0.25, 0.4)
        ob.data.materials[0] = m
        if on:
            b = m.node_tree.nodes["Principled BSDF"]
            sock = b.inputs["Emission Strength"]
            for i in range(5):
                f = 1 + ph + i * 6
                sock.default_value = 1.0 + 7.0 * (0.5 + 0.5 * math.cos(math.pi * i / 2))
                sock.keyframe_insert("default_value", frame=f)
            _loop(m.node_tree)


def car(k):
    """주차된 승용차 (슬레이트 블루)."""
    _car(k, "#4f6d8a")


def car_b(k):
    """주차된 승용차 (짙은 자주)."""
    _car(k, "#7a3a4a")


def car_broken(k):
    """옆 유리 깨진 같은 차 (+y 쪽 앞 옆유리: 어두운 차 안 + 큰 유리 조각 4개, 차 옆 바닥에 큰 조각 4개)."""
    _car(k, "#4f6d8a", broken=True)
    rnd = random.Random(5)
    for (x, y, s) in ((0.3, 3.0, 0.8), (1.8, 3.4, 0.65), (-0.9, 3.6, 0.6), (0.9, 4.2, 0.72)):
        n = 3 if s < 0.7 else 4
        pts = [(x + s * math.cos(a) * rnd.uniform(0.6, 1.0), y + s * 0.7 * math.sin(a) * rnd.uniform(0.6, 1.0))
               for a in sorted(rnd.uniform(0, 2 * math.pi) for _ in range(n))]
        _prism(k, pts, 0.05, "#c4d6e4", "xy", 0.035, rough=0.12)


def police_car(k):
    """경찰차 (하양 몸통, 남색 띠, 옆·뒤 남색 글자 '경찰', 지붕 경광등 꺼짐)."""
    _car(k, police=True)


def police_light_on(k):
    """경찰차, 경광등 켜짐 (빨강·파랑이 1초 주기로 부드럽게 번갈아 밝아짐)."""
    _car(k, police=True, light_on=True)


# ------------------------------------------------------------------ 강아지·목줄
def dog_small(k):
    """할아버지 강아지 (갈색, 길이 2.0, 높이 1.9, 머리 +y): 둥근 몸, 늘어진 귀, 말린 꼬리, 빨간 목걸이."""
    k.sphere(0.5, (0, 0, 0.95), BROWN, scale=(0.82, 1.4, 0.78), rough=0.8)
    k.sphere(0.32, (0, 0.18, 0.85), MUZZLE, scale=(0.9, 1.5, 0.9), rough=0.8)             # 배 (밝은 털)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.cyl(0.12, 0.62, (sx * 0.24, sy * 0.4, 0.33), BROWN, sides=14, rough=0.8)
            k.sphere(0.14, (sx * 0.24, sy * 0.4 + 0.05, 0.08), MUZZLE, scale=(1, 1.3, 0.6), rough=0.8)
    k.sphere(0.42, (0, 0.75, 1.45), BROWN, rough=0.8)
    k.sphere(0.2, (0, 1.12, 1.33), MUZZLE, scale=(1.0, 1.15, 0.8), rough=0.8)
    k.sphere(0.075, (0, 1.36, 1.4), "#15120f", rough=0.2)
    for sx in (-1, 1):
        k.sphere(0.07, (sx * 0.17, 1.1, 1.56), "#15120f", rough=0.1)
        k.sphere(0.022, (sx * 0.17 - 0.02, 1.165, 1.59), WHITE, emit=2.0)
        k.sphere(0.3, (sx * 0.38, 0.68, 1.4), "#6e4524", scale=(0.4, 0.75, 1.0), rough=0.8)   # 귀
    _tube(k, [(0, -0.62, 1.05), (0, -0.82, 1.3), (0, -0.82, 1.55), (0, -0.68, 1.66)], [0.1, 0.09, 0.07, 0.04],
          BROWN, sides=12, rough=0.8)
    k.torus(0.31, 0.06, (0, 0.52, 1.24), "#d23a3a", rot=(62, 0, 0), seg=28, ring=8, rough=0.5)
    k.cyl(0.07, 0.03, (0, 0.72, 0.96), GOLD, rot=(90 - 28, 0, 0), sides=16, rough=0.3, bevel=0.0)


def leash(k):
    """목줄 (빨간 끈): 원점 위 z 2.6 (할아버지 손) → (2.4, 0, 1.2) (강아지 목걸이), 가운데가 처짐. 끝에 쇠고리."""
    pts = []
    for i in range(13):
        t = i / 12
        pts.append((2.4 * t, 0.0, 2.6 - 1.4 * t - 0.35 * math.sin(math.pi * t)))
    _tube(k, pts, 0.06, "#c23a3a", sides=10, rough=0.6, flat=0.55, up=(0, 1, 0))
    k.torus(0.08, 0.025, (2.4, 0, 1.2), "#9aa2ab", rot=(90, 0, 0), seg=16, ring=6, rough=0.3)


# ------------------------------------------------------------------ 떠 있는 UI
def timer_3min(k):
    """떠 있는 둥근 3분 타이머 (지름 2, 가운데 원점, +y 를 봄). 바늘 = 'timer_hand' (rotation_euler.y, 시계 방향 = 음수)."""
    k.cyl(1.0, 0.12, (0, 0, 0), "#fbfaf4", rot=(90, 0, 0), sides=48, rough=0.5, emit=0.5, bevel=0.0)
    k.torus(1.0, 0.11, (0, 0, 0), ORANGE, rot=(90, 0, 0), seg=48, ring=12, rough=0.4, emit=0.8)
    k.cyl(0.13, 0.16, (0, 0, 1.2), ORANGE, sides=20, rough=0.4, emit=0.8)
    k.box((0.42, 0.16, 0.1), (0, 0, 1.31), ORANGE, rough=0.4, emit=0.8, bevel=0.04)
    for i in range(12):
        a = math.radians(i * 30)
        big = i % 3 == 0
        k.box((0.1 if big else 0.08, 0.06, 0.2 if big else 0.13), (0.78 * math.sin(a), 0.07, 0.78 * math.cos(a)),
              "#3a3a44", rot=(0, math.degrees(a), 0), bevel=0.0)
    _txt(k, "3분", (0, 0.06 + 0.04, -0.42), 0.3, ORANGE, emit=0.8, extrude=0.008)

    def hand(kk):
        kk.box((0.1, 0.05, 0.7), (0, 0.15, 0.3), "#2b2b33", bevel=0.02)
        kk.cyl(0.1, 0.06, (0, 0.2, 0), ORANGE, rot=(90, 0, 0), sides=20, emit=0.8, bevel=0.0)
    _pivot(k, "timer_hand", (0, 0, 0), hand)


def _counter(k, out_n):
    """떠 있는 숫자판 (가로 6, 높이 3.6, 가운데 원점, +y 를 봄)."""
    _plate(k, 6.0, 3.6, 0.12, "#2fd0ff", 0.0, -0.06, 0.0, r=0.5, emit=1.2)
    _plate(k, 5.7, 3.3, 0.12, "#0f1626", 0.0, 0.0, 0.0, r=0.4, rough=0.4)
    col = "#ff4d5a" if out_n != 7 else "#4dff88"
    _txt(k, "IN 7", (0, 0.06 + 0.06, 0.75), 1.15, "#4dff88", emit=3.0, extrude=0.015)
    _txt(k, "OUT %d" % out_n, (0, 0.06 + 0.06, -0.8), 1.15, col, emit=3.0, extrude=0.015)


def counter_7_6(k):
    """떠 있는 숫자판 'IN 7 / OUT 6' (IN 초록, OUT 빨강)."""
    _counter(k, 6)


def counter_7_7(k):
    """떠 있는 숫자판 'IN 7 / OUT 7' (둘 다 초록)."""
    _counter(k, 7)


# ------------------------------------------------------------------ 노란 우산
def umbrella_yellow(k):
    """접은 노란 우산 (손잡이 = 원점, 우산 끝 +y 로 3.4): 갈색 J 손잡이, 8각 주름 덮개, 끈 + 단추, 쇠 끝."""
    k.cyl(0.09, 0.65, (0, -0.12, 0), "#6a4326", rot=(90, 0, 0), sides=14, rough=0.6)
    _tube(k, [(0, -0.42, 0), (0, -0.62, 0.04), (0, -0.74, 0.2), (0, -0.7, 0.38), (0, -0.56, 0.44)], 0.085,
          "#6a4326", sides=14, rough=0.6)
    k.cyl(0.05, 0.45, (0, 0.4, 0), "#9aa2ab", rot=(90, 0, 0), sides=10, rough=0.3)

    def canopy(kk):
        ob = _lathe(kk, [(0.0, 0.55), (0.12, 0.6), (0.25, 0.9), (0.27, 1.5), (0.22, 2.4), (0.13, 2.95), (0.06, 3.15),
                         (0.0, 3.2)], YELLOW, sides=8, rough=0.55)
        for p in ob.data.polygons:
            p.use_smooth = False
        kk.torus(0.29, 0.055, (0, 0, 1.75), "#e0a81a", seg=20, ring=8, rough=0.5)
        kk.sphere(0.07, (0.33, 0, 1.75), "#e0a81a", rough=0.4)
        kk.cyl(0.035, 0.3, (0, 0, 3.3), "#9aa2ab", sides=10, rough=0.3, bevel=0.0)
    _group(k, canopy, (0, 0, 0), rot=(-90, 0, 0))


# ------------------------------------------------------------------ 목록
NAMES = ("cup_ramen cup_ramen_closed cup_ramen_hand chopsticks_wrapped receipt receipt_hl receipt_hand receipt_flat "
         "hot_pack hot_pack_stack barcode_scanner phone phone_cv pos_register cctv_monitor cctv_cam emergency_button "
         "emergency_button_on hot_water_dispenser drink_box drink_box_stack store_cooler_door store_cooler_door_open "
         "door_bell car car_b car_broken police_car police_light_on dog_small leash timer_3min counter_7_6 counter_7_7 "
         "umbrella_yellow").split()
BUILDERS = {n: G._clean(globals()[n]) for n in NAMES}

_HAND = dict(hand=True)
SIZES = {
    "cup_ramen": dict(size=(0.95, 0.95, 1.25)), "cup_ramen_closed": dict(size=(0.95, 0.95, 0.85)),
    "cup_ramen_hand": dict(size=(0.95, 0.95, 0.85), **_HAND), "chopsticks_wrapped": dict(size=(1.7, 0.3, 0.12)),
    "receipt": dict(size=(1.6, 0.2, 2.5)), "receipt_hl": dict(size=(1.6, 0.2, 2.5)),
    "receipt_hand": dict(size=(1.2, 0.15, 1.9), **_HAND), "receipt_flat": dict(size=(1.6, 2.5, 0.1)),
    "hot_pack": dict(size=(1.1, 0.3, 1.3), **_HAND), "hot_pack_stack": dict(size=(1.3, 1.5, 0.7)),
    "barcode_scanner": dict(size=(0.4, 1.2, 1.25), **_HAND),
    "phone": dict(size=(0.62, 0.2, 1.12), **_HAND), "phone_cv": dict(size=(0.62, 0.2, 1.12), **_HAND),
    "pos_register": dict(size=(1.7, 1.5, 1.95)), "cctv_monitor": dict(size=(2.2, 0.8, 2.05)),
    "cctv_cam": dict(size=(0.6, 1.3, 1.3)), "emergency_button": dict(size=(0.9, 0.3, 1.12)),
    "emergency_button_on": dict(size=(0.9, 0.3, 1.12)), "hot_water_dispenser": dict(size=(1.2, 1.3, 1.8)),
    "drink_box": dict(size=(1.6, 1.2, 0.9)), "drink_box_stack": dict(size=(3.5, 2.4, 3.5)),
    "store_cooler_door": dict(size=(2.6, 0.6, 6.6)), "store_cooler_door_open": dict(size=(1.4, 2.6, 6.6)),
    "door_bell": dict(size=(0.45, 0.7, 0.7)),
    "car": dict(size=(10.4, 4.8, 4.0)), "car_b": dict(size=(10.4, 4.8, 4.0)), "car_broken": dict(size=(10.4, 8.6, 4.0)),
    "police_car": dict(size=(10.4, 4.8, 4.45)), "police_light_on": dict(size=(10.4, 4.8, 4.45)),
    "dog_small": dict(size=(1.0, 2.1, 1.9)), "leash": dict(size=(2.5, 0.2, 2.7)),
    "timer_3min": dict(size=(2.2, 0.3, 2.7)), "counter_7_6": dict(size=(6.0, 0.3, 3.6)),
    "counter_7_7": dict(size=(6.0, 0.3, 3.6)),
    "umbrella_yellow": dict(size=(0.6, 4.4, 0.6), hand=True, grip=(0.0, 0.0, -1.9), hold_rot=(-90.0, 0.0, 0.0)),
}
