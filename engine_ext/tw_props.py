# -*- coding: utf-8 -*-
"""19편 "죽으면 레벨 1로 돌아가는 탑 (999번 죽은 소년)" 소품. 전부 직접 모델링 (2026-12, 상업용 OK).
완전 오리지널 판타지 탑. 실제 게임의 인물·로고·UI·몬스터 디자인을 닮지 않은 창작 소품. 글씨는 Black Han Sans (OFL).

gr_props.py 와 같은 방식: kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (tw_props_install.py).
바닥 z = 0, 앞 = +y (카메라 쪽), 캐릭터 키 약 5. (앞에서 보면 +x 가 화면 왼쪽.)

반짝임(z-fighting) 방지: 같은 방향 면은 0.04 이상 띄움, 판 위 글씨는 판 앞면에서 0.06 띄움.
가는 선·촘촘한 격자·작은 점 무늬 없음. 반투명 재질 없음 (빛·수정·불은 밝은 발광 불투명 재질).
바닥에 닿는 부품은 둥근 몸이 바닥을 뚫고 들어가거나(교차) 바닥 위로 띄움: 바닥과 같은 높이의 평평한 윗면 없음.

움직임 (키프레임은 장면 첫 프레임 = 1 기준, 연출은 show/hide 로 변형을 바꿔 끼우거나 shift_keys(root, n) 로 늦춤):
- 손 소품: sword_wood, sword_leon, staff_mia, shield_bor (원점 = 쥐는 자리, 칼·지팡이는 +y 로 뻗음).
- scabbard_leon: 허리 칼집 (원점 = 허리 매는 자리, 뒤(-y)로 뻗고 끝이 25도 아래, 손잡이 +y). scabbard_leon_empty.
- UI 판: lv_1 lv_87 lv_1000 death_999 death_1000 floor_1 floor_7 floor_50 floor_100 (가운데 원점, +y 를 봄, 두께 0.3).
  register_panel("글씨", edge="#..") -> BUILDERS["panel_<글씨>"]. hp_bar (골렘 체력 100%), hp_bar_70 / _40 / _10 / _0,
  register_hp(비율 0..1) -> BUILDERS["hp_bar_<퍼센트>"]. 체력 막대 가로 9.
- spear_trap (창 숨음: 쇠 받침만 보임), spear_trap_up (솟은 상태), spear_trap_rise (1->4프레임 솟고 6프레임에 멈춤).
  쇠 받침 1.7 x 1.7, 윗면 z 0.16. 빈 물체 spear_trap_lift.
- slime (기본), slime_squash (납작), slime_hop (24프레임 주기 통통 뛰기, 빈 물체 slime_body).
- fire_pillar (다 솟은 불기둥, 높이 9), fire_pillar_rise (1->7프레임 솟고 계속 일렁임), fire_pillar_low (바닥 불씨만 = 경고).
  빈 물체 fire_core.
- golem_steel (키 12, +y 를 봄, 빈 물체 golem_head / golem_arm_L / golem_arm_R, 등 뒤 weak_stone),
  golem_steel_punch (오른 주먹을 바닥에 내려침, 등 뒤 약점 돌이 밝게 빛남), golem_steel_raise (오른 주먹을 높이 듦),
  golem_steel_cracked (약점 돌 금 가고 눈빛 흐림, 무릎 꿇음 직전), golem_broken (무너진 조각 더미),
  weak_stone_crack (약점 돌만, 1->14프레임 조각이 튀며 깨짐. 원점 = 돌 가운데).
- crystal_knight (키 14, +y 를 봄, 빈 물체 knight_head / knight_arm_L / knight_arm_R, 몸에 금빛 숫자 조각),
  crystal_knight_reach (한 손을 앞으로 뻗음), crystal_knight_kneel (무릎 꿇고 고개 숙임), stone_doll (힘 잃은 돌 인형, 키 1).
- heart_crystal (높이 6, 원점 = 아래 끝: 받침 윗면에 놓음, 24프레임 주기 맥박. 빈 물체 heart_pulse), heart_crystal_still,
  heart_shatter (1->30프레임 조각이 사방으로 터지며 작아져 사라짐), level_orb (금빛 구슬 지름 1, 원점 = 가운데),
  level_orb_stream (금빛 구슬 30개가 원점에서 +y 로 10 흘러감, 48프레임 반복).
- door_top (100층 돌문 닫힘, 폭 12 높이 20, 원점 = 문 아래 가운데, 문짝 앞면 y +0.6, 뒷면 -0.6),
  door_top_open (활짝 열림 + 문 안쪽 금빛 발광 면), door_top_opening (1->72프레임 열림). 빈 물체 door_top_L / door_top_R (경첩 x = ±6).
- door_plaza (광장 탑 아치 문짝 닫힘, 폭 8 높이 10), door_plaza_open, door_plaza_opening (1->48프레임). 빈 물체 door_plaza_L/R.
- torch (벽 횃불: 원점 = 벽면, 벽은 y = 0, 횃불은 +y 로 나옴), torch_stand (바닥에 세우는 횃불대, 높이 3.4).
- notice_board ("탑 도전자 모집" 게시판, 폭 4.4 높이 4.2), banner_guild (레온 길드 깃발, 높이 8).
"""
import math
import random

import game_props as G

_mesh, _seg, _tube, _prism, _lathe, _group, _round_rect, _plate, _blade = (
    G._mesh, G._seg, G._tube, G._prism, G._lathe, G._group, G._round_rect, G._plate, G._blade)

# ------------------------------------------------------------------ 색
WOOD = "#b9844e"
WOOD_LT = "#d2a46a"
WOOD_DK = "#6a4426"
LEATHER = "#6b4428"
LEATHER_DK = "#4a2e1a"
STEEL = "#cdd4dc"
STEEL2 = "#8d97a3"
STEEL_DK = "#4b525c"
IRON = "#3d4149"
IRON2 = "#5a5f68"
GOLD = "#ffb83a"
GOLD_HI = "#ffe48a"
GOLD_DK = "#c8891e"
BLUE = "#1f3f8f"
BLUE_DK = "#152c66"
TEAL = "#3ff2d6"
TEAL_DK = "#1aa892"
RED = "#e23a3a"
RED_EYE = "#ff3a2a"
WEAK = "#43c8ff"
SLIME_G = "#5ad44a"
SLIME_HI = "#9cf07c"
SLIME_DK = "#2f8f2a"
FIRE_Y = "#ffe36a"
FIRE_O = "#ff8a1e"
FIRE_R = "#e8431a"
SCORCH = "#2a1a14"
STONE = "#8a8780"
STONE_LT = "#a9a59c"
STONE_DK = "#5d5a55"
GOLEM = "#6f7884"
GOLEM_LT = "#97a1ad"
GOLEM_DK = "#454c56"
CRYS = "#9fdcff"
CRYS_LT = "#d6f2ff"
CRYS_DK = "#5d8fd6"
HEART = "#ff5a7a"
HEART_HI = "#ffc0cc"
UI_BG = "#141a2a"
INK = "#1c1d22"
WHITE = "#ffffff"
PAPER = "#efe2c2"


# ------------------------------------------------------------------ 도우미
def _txt(k, body, loc, size, color, emit=0.0, yaw=0.0, extrude=0.02, align="CENTER"):
    return G._text(k, body, loc, size, color, emit=emit, yaw=yaw, extrude=extrude, align=align)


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


def _interp(idb, interp="BEZIER", cyc=False):
    for fc in _fcurves(idb):
        for kp in fc.keyframe_points:
            kp.interpolation = interp
        if cyc and not any(m.type == "CYCLES" for m in fc.modifiers):
            fc.modifiers.new("CYCLES")


def _keys(ob, attr, seq, interp="BEZIER", cyc=False, deg=False):
    """seq = [(frame, value tuple)] -> 키프레임. deg: rotation 값을 도 단위로 받음."""
    for f, v in seq:
        if deg:
            v = tuple(math.radians(a) for a in v)
        setattr(ob, attr, v)
        ob.keyframe_insert(attr, frame=f)
    _interp(ob, interp, cyc)


def shift_keys(root, n):
    """root 아래 모든 키프레임을 n 프레임 늦춤 (연출에서 함정·문이 움직이는 때를 맞출 때)."""
    for o in [root] + list(root.children_recursive):
        for fc in _fcurves(o):
            for kp in fc.keyframe_points:
                kp.co.x += n
                kp.handle_left.x += n
                kp.handle_right.x += n


def _pivot(k, name, loc, fn, rot=(0, 0, 0), scale=1.0):
    piv = _group(k, fn, loc, rot, scale)
    piv.name = name
    return piv


def _gem(k, r, h_up, h_dn, color, loc=(0, 0, 0), sides=6, emit=0.0, rough=0.15, rot=(0, 0, 0), scale=(1, 1, 1)):
    """각진 보석 (위 뾰족 h_up, 아래 뾰족 h_dn, 허리 반지름 r): 평면 음영 (각진 면이 빛을 받음)."""
    prof = [(0.0, -h_dn), (r * 0.82, -h_dn * 0.25), (r, 0.0), (r * 0.78, h_up * 0.45), (0.0, h_up)]
    ob = _lathe(k, prof, color, sides=sides, rough=rough, emit=emit, scale=scale)
    for p in ob.data.polygons:
        p.use_smooth = False
    ob.location = loc
    ob.rotation_euler = tuple(math.radians(a) for a in rot)
    return ob


def _rock(k, r, loc, color, seed, squash=(1, 1, 1), rough=0.85, emit=0.0, sub=1):
    """울퉁불퉁 돌 덩어리 (아이코스피어를 흔든 것, 평면 음영)."""
    import bmesh
    from mathutils import Vector
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    rnd = random.Random(seed)
    for v in bm.verts:
        v.co = Vector((v.co.x * squash[0], v.co.y * squash[1], v.co.z * squash[2])) * rnd.uniform(0.88, 1.08)
    return k._ob(bm, color, loc, (0, 0, 0), rough, emit, 0.0, False)


# ================================================================== 손 무기
def sword_wood(k):
    """시우의 낡은 나무 검 (날 +y 2.5, 손잡이 -y): 밝은 나무 날 (끝 쪽에 이 빠진 홈 하나), 막대 가드, 갈색 천 감은 손잡이.
    가는 나뭇결 선 없음 (날은 마름모 단면이라 가운데 등줄기만 빛을 받음)."""
    y0, L, w, th = 0.16, 2.5, 0.46, 0.2
    _blade(k, y0, L, w, th, WOOD_LT, 0.5, 0.88, rough=0.8)
    k.sphere(0.12, (0.2, 1.7, 0.0), WOOD_DK, scale=(1.0, 1.4, 1.4), rough=0.9)         # 이 빠진 자국 (날 가장자리에 박힘)
    k.box((0.86, 0.2, 0.26), (0, 0.06, 0), WOOD_DK, rough=0.8, bevel=0.07)
    k.cyl(0.11, 0.78, (0, -0.4, 0), LEATHER, rot=(90, 0, 0), sides=14, rough=0.9)
    for i in range(3):                                                        # 천 감은 띠 (손잡이 밖으로 0.05)
        k.torus(0.12, 0.045, (0, -0.16 - i * 0.24, 0), LEATHER_DK, rot=(90, 0, 0), seg=16, ring=6, rough=0.9)
    k.sphere(0.15, (0, -0.86, 0), WOOD_DK, rough=0.8)


def sword_leon(k):
    """레온의 긴 은색 검 (날 +y 3.7): 곧은 은빛 날, 끝이 휜 금색 가드, 짙은 파란 손잡이 + 금 띠, 금 꼭지에 푸른 보석."""
    _blade(k, 0.22, 3.7, 0.4, 0.12, STEEL, 0.55, 0.86, rough=0.18)
    _tube(k, [(-0.78, 0.22, 0.0), (-0.5, 0.1, 0.0), (0.0, 0.06, 0.0), (0.5, 0.1, 0.0), (0.78, 0.22, 0.0)],
          [0.07, 0.11, 0.14, 0.11, 0.07], GOLD, sides=12, rough=0.3)
    for sx in (-1, 1):
        k.sphere(0.12, (sx * 0.8, 0.25, 0.0), GOLD, rough=0.3)
    k.sphere(0.13, (0, 0.08, 0.0), "#3a7bff", scale=(1, 0.8, 1.25), rough=0.15, emit=1.5)   # 가드 가운데 보석
    k.cyl(0.11, 1.0, (0, -0.5, 0), BLUE_DK, rot=(90, 0, 0), sides=16, rough=0.7)
    for i in range(3):
        k.torus(0.12, 0.045, (0, -0.2 - i * 0.3, 0), GOLD_DK, rot=(90, 0, 0), seg=16, ring=6, rough=0.35)
    k.sphere(0.19, (0, -1.08, 0), GOLD, rough=0.3)
    k.sphere(0.1, (0, -1.24, 0), "#3a7bff", rough=0.15, emit=1.5)


def _sheath_leon(k, with_sword):
    def body(kk):
        _tube(kk, [(0, -0.05, 0), (0, -1.9, 0), (0, -3.85, 0)], [0.24, 0.22, 0.18], BLUE_DK, sides=14, rough=0.5,
              flat=0.5, up=(1, 0, 0))
        kk.torus(0.24, 0.055, (0, -0.25, 0), GOLD, rot=(90, 0, 0), seg=18, ring=6, rough=0.3)
        kk.torus(0.22, 0.055, (0, -1.4, 0), GOLD_DK, rot=(90, 0, 0), seg=18, ring=6, rough=0.4)
        kk.sphere(0.2, (0, -3.85, 0), GOLD, scale=(0.6, 0.9, 1.0), rough=0.3)
        if with_sword:
            _tube(kk, [(-0.78, 0.2, 0.0), (-0.5, 0.08, 0.0), (0.0, 0.04, 0.0), (0.5, 0.08, 0.0), (0.78, 0.2, 0.0)],
                  [0.07, 0.11, 0.14, 0.11, 0.07], GOLD, sides=12, rough=0.3)
            kk.cyl(0.11, 1.0, (0, 0.6, 0), BLUE_DK, rot=(90, 0, 0), sides=16, rough=0.7)
            for i in range(3):
                kk.torus(0.12, 0.045, (0, 0.3 + i * 0.3, 0), GOLD_DK, rot=(90, 0, 0), seg=16, ring=6, rough=0.35)
            kk.sphere(0.19, (0, 1.18, 0), GOLD, rough=0.3)
    _group(k, body, (0, 0, 0), rot=(-25, 0, 0))


def scabbard_leon(k):
    """레온 허리 칼집 (칼 꽂힘): 짙은 파란 가죽 + 금 고리. 원점 = 허리 매는 자리, 뒤(-y)로 뻗고 끝이 25도 아래."""
    _sheath_leon(k, True)


def scabbard_leon_empty(k):
    """레온 빈 칼집 (칼을 뽑은 뒤)."""
    _sheath_leon(k, False)


def staff_mia(k):
    """미아의 나무 지팡이 (원점 = 쥐는 자리, 끝 +y 3.6, 아래 -y 1.6): 굽은 나무 자루, 끝의 나무 갈퀴 넷이 청록 발광 돌을 감쌈."""
    pts = [(0, -1.6, 0), (0.03, -0.6, 0), (0, 0.6, 0), (-0.04, 1.8, 0), (0.0, 2.8, 0.02)]
    _tube(k, pts, [0.09, 0.1, 0.11, 0.12, 0.15], WOOD_DK, sides=12, rough=0.8)
    k.sphere(0.13, (0, -1.6, 0), GOLD_DK, scale=(1, 1.2, 1), rough=0.35)                   # 쇠 끝
    for i in range(3):                                                                  # 손잡이 감은 가죽
        k.torus(0.125, 0.045, (0, -0.25 + i * 0.25, 0), LEATHER, rot=(90, 0, 0), seg=16, ring=6, rough=0.85)
    k.torus(0.16, 0.05, (0, 2.7, 0.02), GOLD, rot=(90, 0, 0), seg=18, ring=6, rough=0.3)  # 금 고리
    for i in range(4):                                                                  # 갈퀴 (돌을 감싸 안쪽으로 휨)
        a = math.radians(45 + 90 * i)
        cx, cz = math.cos(a), math.sin(a)
        _tube(k, [(cx * 0.1, 2.8, 0.02 + cz * 0.1), (cx * 0.42, 3.1, 0.02 + cz * 0.42), (cx * 0.44, 3.5, 0.02 + cz * 0.44),
                  (cx * 0.2, 3.85, 0.02 + cz * 0.2)], [0.08, 0.075, 0.06, 0.035], WOOD_DK, sides=8, rough=0.8)
    _gem(k, 0.3, 0.42, 0.42, TEAL, (0, 3.33, 0.02), sides=6, emit=3.0, rot=(-90, 0, 0))
    k.sphere(0.16, (0, 3.33, 0.02), "#b8fff2", emit=4.0)                                 # 돌 속 밝은 심 (돌에 묻힘)


def shield_bor(k):
    """보르의 둥근 큰 방패 (지름 3.2, 서 있음: 앞면 +y). 원점 = 뒤 손잡이 (방패 판 뒷면에서 0.35 뒤).
    나무판 + 쇠 테두리 + 굵은 쇠띠 둘 + 가운데 둥근 쇠 돌기 + 오리지널 곰 발톱 세 줄 문양 (굵은 금속 판)."""
    def face(kk):
        kk.cyl(1.6, 0.24, (0, 0, 0), WOOD, rot=(90, 0, 0), sides=40, rough=0.8, bevel=0.04)          # 판: y -0.12..0.12
        kk.torus(1.6, 0.13, (0, 0, 0), STEEL2, rot=(90, 0, 0), seg=48, ring=10, rough=0.35)          # 테두리
        for ang, yy in ((35, 0.17), (-35, 0.21)):                                                    # 쇠띠 (판 앞, 서로 0.04 어긋남)
            kk.box((0.34, 0.1, 2.9), (0, yy, 0), IRON2, rot=(0, ang, 0), rough=0.45, bevel=0.04)
        kk.sphere(0.5, (0, 0.18, 0), STEEL, scale=(1, 0.6, 1), rough=0.25)                         # 가운데 돌기
        for i in range(3):                                                                           # 발톱 세 줄 (쇠띠보다 앞 0.06)
            x = (i - 1) * 0.42
            _prism(kk, [(x - 0.12, 0.6), (x + 0.12, 0.6), (x + 0.05, 1.25), (x, 1.32), (x - 0.05, 1.25)], 0.06,
                   GOLD_DK, "xz", 0.33, rough=0.4)
        for sx in (-1, 1):                                                                           # 뒤 손잡이 받침
            kk.box((0.2, 0.3, 0.3), (sx * 0.45, -0.27, 0), IRON, bevel=0.05)
        _tube(kk, [(-0.45, -0.32, 0), (-0.2, -0.45, 0), (0.2, -0.45, 0), (0.45, -0.32, 0)], 0.08, LEATHER_DK,
              sides=8, rough=0.9)
    _group(k, face, (0, 0.45, 0))


# ================================================================== 떠 있는 UI 판
def _panel(k, lines, edge, fill=UI_BG, w=None, h=None, icon=None):
    """둥근 모서리 판 (발광 테두리 + 어두운 안판) + 굵은 글씨 줄들. lines = [(글씨, 크기, 색, z)]. 가운데 원점."""
    if w is None:
        n = max(len(t) for t, *_ in lines)
        sz = max(s for _, s, *_ in lines)
        w = max(3.2, n * sz * 0.78 + 1.2 + (1.3 if icon else 0.0))
    if h is None:
        h = max(1.8, sum(s for _, s, *_ in lines) * 1.25 + 0.7)
    _plate(k, w, h, 0.12, edge, 0.0, -0.06, 0.0, r=min(0.55, h * 0.3), rough=0.4, emit=1.8)
    _plate(k, w - 0.3, h - 0.3, 0.12, fill, 0.0, 0.0, 0.0, r=min(0.45, h * 0.25), rough=0.5)
    fy = 0.06 + 0.06 + 0.02
    xo = -0.55 if icon else 0.0                                        # 아이콘이 왼쪽(+x)에 있으면 글씨는 오른쪽으로
    for (t, s, c, z) in lines:
        _txt(k, t, (xo, fy, z), s, c, emit=2.6, extrude=0.02)
    if icon:
        icon(k, w / 2 - 0.95, fy)
    return w, h


def _icon_star(k, x, fy):
    _prism(k, G._star_pts(x, 0.0, 0.55, 0.24), 0.04, GOLD, "xz", fy, emit=2.5)


def _icon_skull(k, x, fy):
    """굵은 해골 (오리지널 단순 모양): 둥근 머리 + 턱 + 큰 눈구멍 둘 (각 층 0.06 앞으로)."""
    k.sphere(0.5, (x, fy + 0.02, 0.12), "#f4eee2", scale=(1.0, 0.18, 0.92), rough=0.5, emit=0.6)
    k.box((0.56, 0.1, 0.34), (x, fy + 0.02, -0.38), "#f4eee2", rough=0.5, emit=0.6, bevel=0.06)
    for sx in (-1, 1):
        k.sphere(0.15, (x + sx * 0.2, fy + 0.11, 0.1), INK, scale=(1.0, 0.25, 1.15), rough=0.6)
    k.box((0.1, 0.06, 0.14), (x, fy + 0.11, -0.12), INK, rough=0.6, bevel=0.02)


def lv_1(k):
    """레벨 판 'Lv.1' (회색빛 파란 테두리: 초보자)."""
    _panel(k, [("Lv.1", 1.25, "#e6ecf5", -0.05)], "#8fa6c4")


def lv_87(k):
    """레벨 판 'Lv.87' (파란 테두리 + 별: 길드장)."""
    _panel(k, [("Lv.87", 1.25, "#ffffff", -0.05)], "#3f8cff", icon=_icon_star)


def lv_1000(k):
    """레벨 판 'Lv.1000' (밝은 금빛 테두리 + 별, 글씨도 금빛)."""
    _panel(k, [("Lv.1000", 1.35, GOLD_HI, -0.05)], GOLD, fill="#2a1d08", icon=_icon_star)


def death_999(k):
    """사망 횟수 판 '사망 999' (빨간 테두리 + 해골)."""
    _panel(k, [("사망 999", 1.15, "#ffdede", -0.05)], RED, fill="#2a0e12", icon=_icon_skull)


def death_1000(k):
    """사망 횟수 판 '사망 1000' (빨강보다 밝은 금빛 섞인 테두리 + 해골: 천 번째)."""
    _panel(k, [("사망 1000", 1.15, GOLD_HI, -0.05)], "#ff6a2a", fill="#2a0e12", icon=_icon_skull)


def _floor(k, n):
    _panel(k, [("%d층" % n, 1.5, "#ffffff", -0.05)], "#c9b27a", fill="#22201c")


def floor_1(k):
    """층 표시판 '1층'."""
    _floor(k, 1)


def floor_7(k):
    """층 표시판 '7층'."""
    _floor(k, 7)


def floor_50(k):
    """층 표시판 '50층' (보스 층: 붉은 테두리)."""
    _panel(k, [("50층", 1.5, "#ffffff", -0.05)], "#ff5a3a", fill="#2a1210")


def floor_100(k):
    """층 표시판 '100층' (꼭대기: 금빛 테두리)."""
    _panel(k, [("100층", 1.5, GOLD_HI, -0.05)], GOLD, fill="#2a1d08")


def _hp(k, ratio, name="강철 골렘"):
    """보스 체력 막대 (가로 9, 높이 1): 이름 글씨 위, 어두운 홈 안에 빨간 채움 (오른쪽(-x)이 줄어듦: 앞에서 보면 왼쪽부터 참)."""
    ratio = max(0.0, min(1.0, ratio))
    W, H = 9.0, 1.0
    _plate(k, W, H, 0.12, "#e8d8b0", 0.0, -0.06, 0.0, r=0.4, rough=0.4, emit=1.2)          # 테두리 (밝은 금빛 흰색)
    _plate(k, W - 0.24, H - 0.24, 0.12, "#1a0d0d", 0.0, 0.0, 0.0, r=0.3, rough=0.5)        # 홈
    if ratio > 0.01:
        fw = (W - 0.5) * ratio
        x0 = (W - 0.5) / 2                                                           # 앞에서 보면 왼쪽 = +x
        _plate(k, fw, H - 0.5, 0.08, "#ff3434", x0 - fw / 2, 0.12, 0.0, r=min(0.18, fw / 2 - 0.01), rough=0.4,
               emit=2.4)
    _txt(k, name, (0, 0.06, 1.1), 0.85, "#ffffff", emit=2.0, extrude=0.03)


def hp_bar(k):
    """골렘 체력 막대 100%."""
    _hp(k, 1.0)


def hp_bar_70(k):
    """골렘 체력 막대 70%."""
    _hp(k, 0.7)


def hp_bar_40(k):
    """골렘 체력 막대 40%."""
    _hp(k, 0.4)


def hp_bar_10(k):
    """골렘 체력 막대 10%."""
    _hp(k, 0.1)


def hp_bar_0(k):
    """골렘 체력 막대 0% (빈 막대)."""
    _hp(k, 0.0)


# ================================================================== 함정·몬스터
def _spear_trap(k, lift):
    """쇠 받침 (1.7 각, 윗면 z 0.16) + 창 9자루 (빈 물체 spear_trap_lift 가 z 로 오르내림, lift 0 숨음 / 1 솟음)."""
    k.box((1.7, 1.7, 0.16), (0, 0, 0.08 - 0.0), IRON, rough=0.55, bevel=0.05)
    for i in range(3):
        for j in range(3):
            k.cyl(0.17, 0.08, ((i - 1) * 0.5, (j - 1) * 0.5, 0.2), INK, sides=16, rough=0.7, bevel=0.02)   # 구멍 테 (받침 위 0.04)

    def spears(kk):
        rnd = random.Random(7)
        for i in range(3):
            for j in range(3):
                x, y = (i - 1) * 0.5, (j - 1) * 0.5
                h = 2.4 + rnd.uniform(-0.25, 0.25) + (0.25 if (i, j) == (1, 1) else 0.0)
                kk.cyl(0.075, h, (x, y, h / 2 - 0.2), STEEL_DK, sides=10, rough=0.4, bevel=0.0)
                kk.cyl(0.17, 0.55, (x, y, h - 0.2 + 0.27), STEEL, r2=0.0, sides=4, rough=0.2, bevel=0.0,
                       rot=(0, 0, 45))
    piv = _pivot(k, "spear_trap_lift", (0, 0, 0), spears)
    down, up = -3.1, 0.0
    if lift == "rise":
        _keys(piv, "location", [(1, (0, 0, down)), (4, (0, 0, up + 0.25)), (6, (0, 0, up))], "LINEAR")
    else:
        piv.location.z = up if lift else down


def spear_trap(k):
    """창 함정 (창 숨음: 쇠 받침과 구멍만 보임)."""
    _spear_trap(k, 0)


def spear_trap_up(k):
    """창 함정 (창 9자루가 솟아오른 상태, 높이 약 2.8)."""
    _spear_trap(k, 1)


def spear_trap_rise(k):
    """창 함정 솟음: 1프레임 숨음 -> 4프레임 솟아 살짝 넘침 -> 6프레임 멈춤 (2.8)."""
    _spear_trap(k, "rise")


def _slime(k, sq=1.0):
    def body(kk):
        prof = [(0.0, 0.0), (0.9, 0.0), (1.2, 0.18), (1.28, 0.5), (1.2, 0.9), (1.0, 1.28), (0.7, 1.6), (0.36, 1.8),
                (0.0, 1.86)]
        _lathe(kk, prof, SLIME_G, sides=36, rough=0.18)
        kk.sphere(0.36, (-0.38, 0.62, 1.45), SLIME_HI, scale=(1.0, 0.8, 0.55), rough=0.12, emit=0.4)   # 윗면 하이라이트 혹
        kk.sphere(0.95, (0, 0, 0.05), SLIME_DK, scale=(1.32, 1.32, 0.12), rough=0.3)                   # 바닥 테 (z 0 밑으로 박힘)
        for sx in (-1, 1):                                                           # 동그란 눈 + 빛점
            kk.sphere(0.2, (sx * 0.4, 1.04, 0.95), INK, scale=(0.85, 0.45, 1.15), rough=0.2)
            kk.sphere(0.07, (sx * 0.4 + 0.05, 1.13, 1.03), WHITE, scale=(1, 0.5, 1), emit=2.5)
        _tube(kk, [(-0.2, 1.12, 0.6), (-0.07, 1.17, 0.52), (0.07, 1.17, 0.52), (0.2, 1.12, 0.6)], 0.05, SLIME_DK,
              sides=8)                                                                 # 웃는 입
    return _pivot(k, "slime_body", (0, 0, 0), body)


def slime(k):
    """초록 젤리 슬라임 (불투명, 폭 2.6, 높이 1.9): 물방울 몸, 윗면 밝은 혹, 동그란 눈, 웃는 입."""
    _slime(k)


def slime_squash(k):
    """납작해진 슬라임 (뛰기 전 / 밟힘): 폭 1.35배, 높이 0.6배."""
    b = _slime(k)
    b.scale = (1.35, 1.35, 0.6)


def slime_hop(k):
    """통통 뛰는 슬라임 (24프레임 주기 반복): 납작 -> 쭉 늘며 1.6 뜀 -> 착지 납작."""
    b = _slime(k)
    _keys(b, "scale", [(1, (1.3, 1.3, 0.68)), (5, (0.86, 0.86, 1.24)), (11, (0.95, 0.95, 1.06)),
                       (17, (0.88, 0.88, 1.2)), (21, (1.3, 1.3, 0.68)), (25, (1.3, 1.3, 0.68))], cyc=True)
    _keys(b, "location", [(1, (0, 0, 0)), (5, (0, 0, 0.3)), (11, (0, 0, 1.6)), (17, (0, 0, 0.3)),
                          (21, (0, 0, 0)), (25, (0, 0, 0))], cyc=True)


def _fire(k, lv):
    """불기둥: 바닥 그을린 둥근 테 (토러스, 평평한 윗면 없음) + 빈 물체 fire_core 아래 굵은 불 덩어리 기둥 (높이 9)."""
    k.torus(1.55, 0.22, (0, 0, 0.1), SCORCH, seg=36, ring=8, rough=0.9)
    for i in range(8):                                                                 # 테 위 불씨
        a = 2 * math.pi * i / 8
        k.sphere(0.24, (1.55 * math.cos(a), 1.55 * math.sin(a), 0.3), FIRE_O, scale=(1, 1, 1.3), emit=5.0)

    def core(kk):
        rnd = random.Random(11)
        for i in range(9):                                                             # 기둥: 아래 굵고 위로 가늘어짐
            t = i / 8
            z = 0.4 + t * 8.0
            r = 1.3 * (1 - 0.6 * t)
            for j in range(3):
                a = 2 * math.pi * (j / 3 + t * 0.7)
                off = r * 0.45
                kk.sphere(r * 0.8, (off * math.cos(a), off * math.sin(a), z), (FIRE_R, FIRE_O, FIRE_R)[j],
                          scale=(1, 1, 1.35), emit=2.6)
            kk.sphere(r * 0.6, (0, 0, z + 0.2), FIRE_Y, scale=(1, 1, 1.4), emit=4.0)
        for i in range(6):                                                             # 위로 튀는 혀
            a = 2 * math.pi * i / 6 + 0.3
            b = (0.5 * math.cos(a), 0.5 * math.sin(a), 7.0)
            _tube(kk, [b, (b[0] * 1.6, b[1] * 1.6, 7.9 + rnd.uniform(0, 0.4)), (b[0] * 0.8, b[1] * 0.8, 9.0 + rnd.uniform(0, 0.5))],
                  [0.36, 0.22, 0.02], FIRE_O, sides=8, emit=3.0)
    piv = _pivot(k, "fire_core", (0, 0, 0), core)
    if lv == "low":                                                    # 불기둥이 바닥 밑에 숨고 끝 불꽃만 살짝 (납작하게 누르지 않음: 면 겹침 없음)
        piv.location.z = -8.7
    elif lv == "rise":                                                 # 바닥 밑(-9.5)에서 솟아오름 (세트 바닥이 아래를 가림)
        _keys(piv, "location", [(1, (0, 0, -9.5)), (5, (0, 0, 0.5)), (7, (0, 0, 0.0))], "LINEAR")
        _keys(piv, "scale", [(1, (0.7, 0.7, 1.0)), (5, (1.08, 1.08, 1.05)), (7, (1.0, 1.0, 1.0))], "LINEAR")
        _keys(piv, "rotation_euler", [(1, (0, 0, 0)), (241, (0, 0, 600))], "LINEAR", deg=True)


def fire_pillar(k):
    """다 솟은 불기둥 (높이 9, 지름 3)."""
    _fire(k, 1)


def fire_pillar_rise(k):
    """불기둥 솟음: 1프레임 바닥 밑 -> 5프레임 넘쳐 솟음 -> 7프레임 멈춤, 이후 천천히 돌며 일렁임 (바닥 밑 부분은 세트 바닥이 가림)."""
    _fire(k, "rise")


def fire_pillar_low(k):
    """불기둥 직전 경고: 그을린 테 + 테 위 불씨 + 바닥에서 살짝 나온 불꽃 끝 (나머지는 바닥 밑)."""
    _fire(k, "low")


# ================================================================== 강철 골렘 (키 12)
def _golem(k, pose):
    _group(k, lambda kk: _golem_body(kk, pose), (0, 0, 0), scale=0.9)


def _golem_body(k, pose):
    """강철 골렘: 둥근 쇠판 몸 (겹쳐 박힌 납작 구들), 굵은 팔다리, 투구 머리에 붉은 눈 둘, 등 뒤 푸른 약점 돌 (weak_stone).
    pose: idle / punch (오른 주먹 바닥) / raise (오른 주먹 높이) / cracked (약점 돌 깨지고 눈 흐림, 상체 숙임)."""
    eye_e = 1.2 if pose == "cracked" else 8.0
    weak_e = 9.0 if pose == "punch" else (0.8 if pose == "cracked" else 4.0)
    lean = {"punch": 35, "cracked": 16}.get(pose, 0)
    drop = {"punch": 1.5, "cracked": 0.6}.get(pose, 0.0)
    ext = 0.8 if pose == "punch" else 0.0

    # 다리 (골반 높이 4.6)
    for sx in (-1, 1):
        hip = (sx * 1.25, 0, 4.6 - drop)
        knee = (sx * 1.45, 0.35 + (0.6 if drop else 0), 2.4 - drop * 0.5)
        ank = (sx * 1.5, 0.05, 0.75)
        _tube(k, [hip, knee], [0.95, 0.8], GOLEM_DK, sides=16, rough=0.5)
        _tube(k, [knee, ank], [0.8, 0.7], GOLEM_DK, sides=16, rough=0.5)
        k.sphere(0.95, knee, GOLEM, scale=(1, 1.05, 1), rough=0.4)                         # 무릎 쇠판
        k.sphere(1.15, (sx * 1.5, 0.35, 0.45), GOLEM, scale=(1.0, 1.4, 0.55), rough=0.45)  # 발 (바닥을 뚫고 박힘)
    k.sphere(1.6, (0, 0, 4.7 - drop), GOLEM_DK, scale=(1.3, 0.9, 0.7), rough=0.5)         # 골반

    def upper(kk):
        # 상체: 원점 = 허리 (z 0), 숙임은 그룹 회전
        kk.sphere(2.7, (0, 0, 2.6), GOLEM, scale=(1.15, 0.85, 1.0), rough=0.42)            # 몸통
        kk.sphere(2.0, (0, 0.95, 3.0), GOLEM_LT, scale=(1.2, 0.5, 0.95), rough=0.35)       # 가슴판 (몸통에 박힘)
        kk.sphere(1.3, (0, 1.2, 1.2), GOLEM_DK, scale=(1.3, 0.45, 0.7), rough=0.5)         # 배판
        for sx in (-1, 1):                                                                 # 굵은 리벳 (가슴판에 반쯤 박힘)
            for zz in (2.2, 3.6):
                kk.sphere(0.24, (sx * 1.25, 1.83, zz), GOLEM_DK, rough=0.4)
        kk.cyl(0.95, 0.9, (0, 0, 5.2), GOLEM_DK, sides=20, rough=0.5)                     # 목
        # 등 뒤 약점 돌 (쇠 테 + 푸른 발광 돌)
        kk.torus(0.95, 0.22, (0, -2.08, 2.9), GOLEM_DK, rot=(90, 0, 0), seg=28, ring=8, rough=0.45)
        if pose == "cracked":
            for i in range(3):
                a = math.radians(90 + 120 * i)
                g = _gem(kk, 0.42, 0.55, 0.45, "#2a6f99", (0.28 * math.cos(a), -2.25, 2.9 + 0.28 * math.sin(a)),
                         sides=5, emit=weak_e, rot=(90, 0, i * 40))
                g.name = "weak_stone"
            kk.sphere(0.55, (0, -1.95, 2.9), INK, scale=(1, 0.5, 1), rough=0.9)            # 깨진 틈 속 어둠
        else:
            g = _gem(kk, 0.82, 0.75, 0.75, WEAK, (0, -2.2, 2.9), sides=6, emit=weak_e, rot=(90, 0, 0),
                     scale=(1, 1, 0.75))
            g.name = "weak_stone"
            kk.sphere(0.4, (0, -2.6, 2.9), "#d8f6ff", emit=weak_e * 1.5, scale=(1, 0.6, 1))   # 돌 심 (돌 앞으로 반쯤 나옴)

        def head(kh):
            kh.sphere(1.35, (0, 0.2, 1.1), GOLEM, scale=(1.05, 1.0, 0.95), rough=0.4)         # 투구
            kh.box((2.0, 0.6, 0.55), (0, 1.25, 1.1), INK, rough=0.7, bevel=0.2)               # 눈 홈 (투구에 박힘)
            for sx in (-1, 1):
                kh.sphere(0.24, (sx * 0.5, 1.5, 1.12), RED_EYE, scale=(1.3, 0.6, 0.85), emit=eye_e)
            kh.sphere(1.0, (0, 0.35, 2.15), GOLEM_LT, scale=(0.4, 1.15, 0.45), rough=0.35)   # 정수리 볏 (굵은 쇠판)
            kh.sphere(0.85, (0, 0.95, 0.25), GOLEM_DK, scale=(1.0, 0.6, 0.5), rough=0.45)    # 턱판
        hp = {"punch": (-18, 0, 0), "cracked": (-24, 0, 0), "raise": (8, 0, -10)}.get(pose, (0, 0, 0))
        _pivot(kk, "golem_head", (0, 0.2, 5.5), head, rot=hp)

        def arm(ka, sx):
            ka.sphere(1.35, (0, 0, 0), GOLEM_LT, scale=(1.05, 1.0, 0.95), rough=0.38)        # 어깨 쇠판
            _tube(ka, [(sx * 0.4, 0, -0.5), (sx * 0.5, 0.1, -2.6)], [0.75, 0.68], GOLEM_DK, sides=14, rough=0.5)
            ka.sphere(0.8, (sx * 0.5, 0.1, -2.7), GOLEM, rough=0.42)                          # 팔꿈치
            e = ext if sx < 0 else 0.0
            _tube(ka, [(sx * 0.5, 0.1, -2.8), (sx * 0.5, 0.3, -4.6 - e)], [0.75, 0.9], GOLEM_DK, sides=14, rough=0.5)
            ka.sphere(1.15, (sx * 0.5, 0.35, -5.3 - e), GOLEM, scale=(1.05, 1.0, 1.0), rough=0.4)  # 주먹
            ka.sphere(0.95, (sx * 0.5, 0.95, -5.3 - e), GOLEM_LT, scale=(1.0, 0.45, 0.75), rough=0.35)  # 주먹 덮개판
        # 팔 각도 (x: 앞으로 듦 +, y: 옆으로 벌림)
        rL, rR = (8, -6, 0), (8, 6, 0)
        if pose == "punch":
            rR = (45, 8, 0)
            rL = (20, -12, 0)
        elif pose == "raise":
            rR = (160, 14, 0)
            rL = (16, -10, 0)
        elif pose == "cracked":
            rL, rR = (30, -8, 0), (30, 8, 0)
        _pivot(kk, "golem_arm_L", (2.9, 0, 3.9), lambda ka: arm(ka, 1), rot=rL)
        _pivot(kk, "golem_arm_R", (-2.9, 0, 3.9), lambda ka: arm(ka, -1), rot=rR)
    _pivot(k, "golem_upper", (0, 0, 5.0 - drop), upper, rot=(-lean, 0, 0))


def golem_steel(k):
    """강철 골렘 보스 (키 약 12, +y 를 봄): 서서 노려봄. 등 뒤 약점 돌이 은은히 빛남."""
    _golem(k, "idle")


def golem_steel_punch(k):
    """골렘이 오른 주먹을 바닥에 내려친 자세 (상체 앞으로 숙임, 주먹이 앞 바닥에 닿음). 등 뒤 약점 돌이 밝게 빛나며 드러남."""
    _golem(k, "punch")


def golem_steel_raise(k):
    """골렘이 오른 주먹을 머리 위로 높이 든 자세 (내려치기 직전)."""
    _golem(k, "raise")


def golem_steel_cracked(k):
    """약점 돌이 깨진 골렘 (돌 조각 셋, 눈빛 흐림, 상체 숙임, 팔 늘어짐): 무너지기 직전."""
    _golem(k, "cracked")


def golem_broken(k):
    """무너진 골렘 조각 더미 (폭 약 10): 투구 머리, 몸통 판, 팔·다리 토막, 주먹이 흩어져 바닥에 박힘. 눈빛 꺼짐."""
    rnd = random.Random(5)
    k.sphere(2.6, (0, -0.5, 0.6), GOLEM, scale=(1.2, 0.9, 0.55), rough=0.45)               # 몸통 (바닥에 박힘)
    k.sphere(1.9, (0.3, 0.4, 1.1), GOLEM_LT, scale=(1.2, 0.5, 0.9), rough=0.35)            # 가슴판
    k.torus(0.95, 0.22, (0, -1.9, 1.4), GOLEM_DK, rot=(60, 0, 0), seg=28, ring=8, rough=0.45)  # 빈 약점 돌 테
    k.sphere(1.35, (-3.0, 1.8, 0.75), GOLEM, scale=(1.05, 1.0, 0.95), rough=0.4)           # 투구 머리 (굴러 옆으로)
    k.box((1.4, 0.55, 0.5), (-2.55, 2.85, 0.95), INK, rot=(0, -30, 25), rough=0.7, bevel=0.18)
    for (x, y, rz, L, r) in ((3.4, 0.8, 30, 3.4, 0.75), (-1.2, -3.2, -70, 3.0, 0.8), (4.2, -2.4, 80, 3.2, 0.85),
                             (-4.4, -1.4, 10, 2.8, 0.7)):
        a = math.radians(rz)
        p0 = (x - math.cos(a) * L / 2, y - math.sin(a) * L / 2, r * 0.55)
        p1 = (x + math.cos(a) * L / 2, y + math.sin(a) * L / 2, r * 0.6)
        _tube(k, [p0, p1], [r, r * 0.9], GOLEM_DK, sides=14, rough=0.5)
        k.sphere(r * 1.15, p1, GOLEM, rough=0.42)
    k.sphere(1.15, (2.2, 3.0, 0.7), GOLEM, rough=0.4)                                      # 주먹
    k.sphere(1.15, (-4.6, 2.9, 0.65), GOLEM, scale=(1.0, 1.4, 0.55), rough=0.45)          # 발
    for i in range(14):                                                                    # 쇠판 조각
        a = rnd.uniform(0, 2 * math.pi)
        d = rnd.uniform(2.5, 5.5)
        s = rnd.uniform(0.35, 0.7)
        _rock(k, s, (d * math.cos(a), d * math.sin(a), s * 0.25), (GOLEM, GOLEM_LT, GOLEM_DK)[i % 3], 100 + i,
              squash=(1.3, 1.0, 0.5), rough=0.45)
    for sx in (-1, 1):                                                                     # 꺼진 눈
        k.sphere(0.2, (-3.0 + sx * 0.3, 2.85 + 0.1, 0.95 + sx * 0.25), "#5a1a16", scale=(1.2, 0.6, 0.8))


def weak_stone_crack(k):
    """약점 돌 깨짐 (돌만, 지름 1.6, 원점 = 돌 가운데, 앞 +y = 골렘 등 바깥쪽): 1~4프레임 밝게 번쩍,
    5~14프레임 조각 6개가 사방으로 튀며 작아져 사라짐. 골렘 등 약점 돌 자리에 겹쳐 씀 (golem_steel_cracked 로 바꾸기 직전)."""
    rnd = random.Random(23)
    for i in range(6):
        a = 2 * math.pi * i / 6 + 0.3

        def shard(kk, a=a, i=i):
            _gem(kk, 0.42, 0.55, 0.4, WEAK, (0, 0, 0), sides=5, emit=6.0, rot=(rnd.uniform(0, 90), 0, i * 50))
        piv = _pivot(k, "weak_shard_%d" % i, (0.32 * math.cos(a), 0, 0.32 * math.sin(a)), shard)
        out = (3.2 * math.cos(a), rnd.uniform(1.5, 3.0), 3.2 * math.sin(a) - 1.0)
        p0 = (0.32 * math.cos(a), 0, 0.32 * math.sin(a))
        _keys(piv, "location", [(1, p0), (4, p0), (14, out)], "LINEAR")
        _keys(piv, "scale", [(1, (1, 1, 1)), (4, (1.1, 1.1, 1.1)), (14, (0.0, 0.0, 0.0))], "LINEAR")
        _keys(piv, "rotation_euler", [(4, (0, 0, 0)), (14, (rnd.uniform(-200, 200), rnd.uniform(-200, 200), 0))],
              "LINEAR", deg=True)

    def flash(kk):
        kk.sphere(0.6, (0, 0, 0), "#e8fbff", emit=12.0)
    fp = _pivot(k, "weak_flash", (0, 0, 0), flash)
    _keys(fp, "scale", [(1, (0.6, 0.6, 0.6)), (4, (1.5, 1.5, 1.5)), (8, (0.0, 0.0, 0.0))], "LINEAR")


# ================================================================== 탑의 주인: 수정 기사 (키 14)
_NUMS = ("1", "0", "7", "9", "3", "8", "5", "2", "4", "6")


def _numbers(k, spots, seed):
    """몸에 박힌 금빛 숫자 조각 (굵은 글씨, 크기 1.0~1.3, 표면 밖으로 튀어나옴)."""
    rnd = random.Random(seed)
    for i, (p, yaw) in enumerate(spots):
        _txt(k, _NUMS[(i + seed) % 10], p, rnd.uniform(1.0, 1.3), GOLD, emit=2.2, yaw=yaw, extrude=0.1)


def _knight(k, pose):
    _group(k, lambda kk: _knight_body(kk, pose), (0, 0, 0), scale=0.92)


def _knight_body(k, pose):
    """수정 갑옷 거인 기사: 각진 수정 판 갑옷 (평면 음영, 불투명 발광 약하게), 가슴·어깨·투구에 금빛 숫자 조각, 큰 수정 검.
    pose: idle (검 끝을 바닥에 대고 두 손을 손잡이에) / reach (오른손을 앞으로 뻗음) / kneel (무릎 꿇고 고개 숙임, 빛 흐림)."""
    dim = pose == "kneel"
    ce = 0.15 if dim else 0.4
    drop = 3.0 if dim else 0.0
    # 다리
    for sx in (-1, 1):
        if dim and sx < 0:                                                                 # 오른 무릎 꿇음 (바닥에 무릎)
            hip, knee, ank = (sx * 1.3, 0, 6.2 - drop), (sx * 1.4, 1.6, 1.0), (sx * 1.4, -1.6, 0.6)
        elif dim:
            hip, knee, ank = (sx * 1.3, 0, 6.2 - drop), (sx * 1.4, 2.4, 3.3), (sx * 1.4, 2.4, 0.7)
        else:
            hip, knee, ank = (sx * 1.3, 0, 6.2), (sx * 1.4, 0.2, 3.4), (sx * 1.45, 0.0, 0.8)
        _tube(k, [hip, knee], [0.95, 0.8], CRYS_DK, sides=8, rough=0.2, emit=ce * 0.3)
        _tube(k, [knee, ank], [0.85, 0.75], CRYS_DK, sides=8, rough=0.2, emit=ce * 0.3)
        _gem(k, 1.2, 1.0, 0.8, CRYS, (knee[0], knee[1] + 0.35, knee[2]), sides=6, emit=ce, rot=(90, 0, 0))              # 무릎 수정
        _gem(k, 1.25, 1.6, 0.7, CRYS, (hip[0] * 1.1, 0.35, hip[2] - 1.2), sides=6, emit=ce * 0.6,
             rot=(180, 0, 0), scale=(1, 0.85, 1))                                           # 허벅지 판
        f = (ank[0], ank[1] + 0.5, 0.45)
        k.sphere(1.0, f, CRYS_DK, scale=(1.0, 1.5, 0.55), rough=0.25, emit=ce * 0.3)       # 발 (바닥에 박힘)
    _gem(k, 2.0, 1.2, 1.6, CRYS_DK, (0, 0, 6.3 - drop), sides=8, emit=ce * 0.4, scale=(1, 0.75, 1))   # 허리

    def upper(kk):
        _gem(kk, 2.9, 3.6, 1.4, CRYS, (0, 0, 2.0), sides=8, emit=ce * 0.6, scale=(1.0, 0.68, 1.0))  # 몸통
        _gem(kk, 2.1, 2.2, 1.0, CRYS_LT, (0, 1.4, 2.6), sides=6, emit=ce * 0.8, scale=(1.0, 0.45, 1.0))  # 가슴판 (몸통에 박힘)
        _numbers(kk, [((0.6, 2.25, 2.9), 0), ((-0.7, 2.3, 2.4), 0), ((0.0, 2.15, 1.9), 0),
                      ((1.7, 1.2, 2.2), -30), ((-1.8, 1.15, 3.0), 30)], 3)
        kk.cyl(0.9, 1.0, (0, 0, 5.4), CRYS_DK, sides=8, rough=0.2, emit=ce * 0.3)          # 목

        def head(kh):
            _gem(kh, 1.55, 1.9, 1.0, CRYS, (0, 0, 1.2), sides=6, emit=ce, scale=(1, 0.95, 1))   # 투구
            kh.box((2.0, 0.5, 0.45), (0, 1.25, 1.2), "#203050", rough=0.5, bevel=0.18)          # 눈 홈
            for sx in (-1, 1):
                kh.sphere(0.22, (sx * 0.48, 1.47, 1.22), GOLD_HI, scale=(1.4, 0.5, 0.8), emit=0.8 if dim else 4.0)
            for sx in (-1, 1):                                                                 # 수정 뿔 (뒤로 뻗음)
                _gem(kh, 0.38, 2.2, 0.2, CRYS_LT, (sx * 1.05, -0.3, 2.2), sides=5, emit=ce, rot=(-55, sx * 25, 0))
            _txt(kh, "1000", (0, 1.12, 2.15), 0.6, GOLD, emit=2.2 if not dim else 0.8, extrude=0.08)   # 이마 숫자
        hp = {"kneel": (-32, 0, 0), "reach": (-8, 0, 0)}.get(pose, (-6, 0, 0))
        _pivot(kk, "knight_head", (0, 0.1, 5.8), head, rot=hp)

        def arm(ka, sx, sword):
            _gem(ka, 1.6, 1.2, 1.0, CRYS, (0, 0, 0.2), sides=6, emit=ce, scale=(1, 1, 0.9))    # 어깨 수정판
            _numbers(ka, [((sx * 0.5, 1.25, 0.45), 0)], 7 if sx > 0 else 2)
            _tube(ka, [(0, 0, -0.5), (0, 0.1, -2.7)], [0.75, 0.68], CRYS_DK, sides=8, rough=0.2, emit=ce * 0.3)
            _gem(ka, 0.95, 0.7, 0.7, CRYS, (0, 0.1, -2.8), sides=6, emit=ce)
            _gem(ka, 1.05, 1.0, 1.6, CRYS, (0, 0.2, -3.9), sides=6, emit=ce * 0.7, scale=(1, 1, 1))     # 팔뚝 수정 토시                     # 팔꿈치
            _tube(ka, [(0, 0.1, -2.9), (0, 0.2, -4.7)], [0.72, 0.8], CRYS_DK, sides=8, rough=0.2, emit=ce * 0.3)
            ka.sphere(0.85, (0, 0.25, -5.2), CRYS_DK, scale=(1, 1, 1.05), rough=0.25, emit=ce * 0.3)   # 손
            if sword:
                def blade(kb):
                    # 수정 검: 손잡이(손 위아래), 금 가드, 각진 수정 날 (길이 8, 끝이 아래)
                    kb.cyl(0.24, 2.0, (0, 0, 0.3), "#3a2a6a", sides=8, rough=0.5)
                    kb.box((2.4, 0.5, 0.4), (0, 0, -0.9), GOLD, rough=0.3, bevel=0.12)
                    _gem(kb, 0.62, 0.4, 7.4, CRYS, (0, 0, -1.3), sides=4, emit=ce * 0.8, scale=(1, 0.32, 1))
                _pivot(ka, "knight_sword", (0, 0.25, -5.2), blade, rot=(0, 0, 0))
        rL, rR = (22, -8, 0), (22, 8, 0)
        if pose == "reach":
            rR = (88, 4, 0)
        elif pose == "kneel":
            rL, rR = (6, -6, 0), (40, 6, 0)
        _pivot(kk, "knight_arm_L", (3.2, 0, 4.0), lambda ka: arm(ka, 1, False), rot=rL)
        _pivot(kk, "knight_arm_R", (-3.2, 0, 4.0), lambda ka: arm(ka, -1, pose != "reach"), rot=rR)
    lean = {"kneel": 14, "reach": 6}.get(pose, 0)
    _pivot(k, "knight_upper", (0, 0, 6.6 - drop), upper, rot=(-lean, 0, 0))


def crystal_knight(k):
    """탑의 주인 수정 기사 (키 약 14, +y 를 봄): 수정 검을 오른손에 들고 서 있음. 몸에 금빛 숫자 조각, 이마에 '1000'."""
    _knight(k, "idle")


def crystal_knight_reach(k):
    """탑의 주인이 오른손을 앞(+y)으로 쭉 뻗은 자세 (검은 내려놓음 = 손에 없음)."""
    _knight(k, "reach")


def crystal_knight_kneel(k):
    """탑의 주인이 한 무릎 꿇고 고개 숙인 자세 (빛 흐림): 시우를 인정하는 장면."""
    _knight(k, "kneel")


def stone_doll(k):
    """힘을 잃은 작은 돌 인형 (키 1): 둥근 돌 머리·몸, 짧은 팔다리, 눈은 빛 꺼진 홈. 앉은 자세 (다리 앞으로)."""
    k.sphere(0.3, (0, 0, 0.42), STONE, scale=(1.0, 0.85, 1.1), rough=0.9)                 # 몸
    k.sphere(0.27, (0, 0.03, 0.85), STONE_LT, rough=0.9)                                  # 머리
    for sx in (-1, 1):
        k.sphere(0.06, (sx * 0.1, 0.25, 0.88), STONE_DK, scale=(1, 0.5, 1.1), rough=0.9)  # 꺼진 눈
        _tube(k, [(sx * 0.27, 0.02, 0.55), (sx * 0.36, 0.08, 0.3)], [0.09, 0.08], STONE_DK, sides=10, rough=0.9)
        _tube(k, [(sx * 0.13, 0.05, 0.18), (sx * 0.15, 0.42, 0.09)], [0.11, 0.1], STONE_DK, sides=10, rough=0.9)
    k.sphere(0.07, (0.05, 0.27, 0.62), STONE_DK, scale=(1.6, 0.4, 0.4), rough=0.9)        # 가슴 금 (굵은 홈 하나)


# ================================================================== 심장 수정 · 빛 구슬
def _heart(k):
    """높이 6 각진 붉은 장밋빛 수정 (원점 = 아래 끝), 금빛 띠 고리 둘, 속 밝은 심, 둘레 작은 수정 넷."""
    _gem(k, 1.9, 3.4, 2.6, HEART, (0, 0, 2.6), sides=8, emit=2.2, rough=0.12)
    k.torus(2.05, 0.14, (0, 0, 2.6), GOLD, seg=40, ring=8, rough=0.3, emit=1.5)
    k.torus(1.55, 0.12, (0, 0, 3.9), GOLD, seg=36, ring=8, rough=0.3, emit=1.5, rot=(12, 0, 0))
    for i in range(4):
        a = 2 * math.pi * i / 4 + 0.6
        _gem(k, 0.42, 1.3, 0.5, HEART, (2.35 * math.cos(a), 2.35 * math.sin(a), 1.8 + 0.4 * (i % 2)), sides=5,
             emit=2.5, rot=(25 * math.sin(a), -25 * math.cos(a), 0))


def heart_crystal(k):
    """문 안 거대 심장 수정 (높이 6, 원점 = 아래 끝 → 받침 윗면 z 2 에 놓음). 24프레임(1초) 주기 두 번 뛰는 맥박."""
    piv = _pivot(k, "heart_pulse", (0, 0, 2.6), lambda kk: _group(kk, _heart, (0, 0, -2.6)))
    s = [(1, 1.0), (4, 1.07), (7, 1.0), (10, 1.04), (13, 1.0), (25, 1.0)]
    _keys(piv, "scale", [(f, (v, v, v)) for f, v in s], cyc=True)


def heart_crystal_still(k):
    """심장 수정 (맥박 없음)."""
    _heart(k)


def heart_shatter(k):
    """심장 수정 깨짐: 1~3프레임 번쩍 커짐, 3~30프레임 조각 28개가 사방으로 날아가며 작아져 사라짐 (원점 = 아래 끝)."""
    rnd = random.Random(19)
    for i in range(28):
        u = rnd.uniform(0, 2 * math.pi)
        v = rnd.uniform(-0.6, 0.9)
        dx, dy, dz = math.cos(u) * math.cos(v), math.sin(u) * math.cos(v), math.sin(v)
        p0 = (dx * 1.2, dy * 1.2, 2.8 + dz * 1.8)
        p1 = (dx * 11, dy * 11, 2.8 + dz * 8 + 1.5)
        col = (HEART, HEART_HI, GOLD)[i % 3]
        r = rnd.uniform(0.35, 0.7)

        def sh(kk, col=col, r=r, i=i):
            _gem(kk, r, r * 1.6, r, col, (0, 0, 0), sides=5, emit=4.0, rot=(i * 37 % 180, i * 53 % 180, 0))
        piv = _pivot(k, "heart_shard_%02d" % i, p0, sh)
        _keys(piv, "location", [(1, p0), (3, p0), (30, p1)], "LINEAR")
        _keys(piv, "scale", [(1, (1, 1, 1)), (3, (1.2, 1.2, 1.2)), (30, (0, 0, 0))], "LINEAR")
        _keys(piv, "rotation_euler", [(3, (0, 0, 0)), (30, (rnd.uniform(-300, 300), rnd.uniform(-300, 300), 0))],
              "LINEAR", deg=True)

    def flash(kk):
        kk.sphere(2.2, (0, 0, 0), "#fff0f4", emit=14.0, scale=(1, 1, 1.3))
    fp = _pivot(k, "heart_flash", (0, 0, 2.8), flash)
    _keys(fp, "scale", [(1, (0.9, 0.9, 0.9)), (3, (1.6, 1.6, 1.6)), (10, (0, 0, 0))], "LINEAR")


def _orb(k, loc=(0, 0, 0), s=1.0):
    k.sphere(0.5 * s, loc, "#ffc93a", emit=2.6)
    k.sphere(0.3 * s, (loc[0], loc[1] + 0.28 * s, loc[2] + 0.08 * s), GOLD_HI, emit=4.0)   # 밝은 심 (구 앞으로 반쯤 나옴)
    k.torus(0.66 * s, 0.08 * s, loc, GOLD_DK, rot=(70, 0, 20), seg=24, ring=6, emit=2.0)


def level_orb(k):
    """금빛 빛 구슬 (지름 1, 원점 = 가운데): 밝은 발광 구 + 비스듬한 금빛 고리. 연출이 path 로 날림."""
    _orb(k)


def level_orb_stream(k):
    """금빛 구슬 30개가 원점에서 +y 로 10 흘러감 (48프레임 반복, 나올 때·끝날 때 크기 0 → 이음매 없음). 원점 = 쏟아지는 곳."""
    P = 48
    rnd = random.Random(29)
    for i in range(30):
        ph = i * P / 30.0
        ax, az = rnd.uniform(-1, 1), rnd.uniform(-1, 1)
        s0 = rnd.uniform(0.5, 0.9)
        piv = _pivot(k, "orb_%02d" % i, (0, 0, 0), lambda kk, s0=s0: _orb(kk, (0, 0, 0), s0))
        for j in range(9):
            t = j / 8
            f = 1 + ((ph + t * P) % P)
            spread = 2.4 * math.sin(math.pi * t)                    # 퍼졌다가 끝에서 다시 모임 (사람 몸으로 빨려 듦)
            piv.location = (ax * (spread + 0.5 * t), 10.0 * t, az * (spread + 0.5 * t) * 0.8)
            s = math.sin(math.pi * t) ** 0.5
            piv.scale = (s, s, s)
            piv.keyframe_insert("location", frame=f)
            piv.keyframe_insert("scale", frame=f)
        for fc in _fcurves(piv):
            fc.update()
        _interp(piv, "LINEAR", cyc=True)


# ================================================================== 문
_DOOR_TXT = (("천 번", "이 문을"), ("죽은 자만,", "연다"))


def _top_leaf(kk, side):
    """100층 돌문 한 짝 (폭 6, 높이 20, 두께 1.2). 경첩 = 원점, 문짝은 -side*x 쪽으로 (side +1 = 앞에서 보면 왼쪽 짝)."""
    cx = -side * 3.0
    kk.box((5.96, 1.2, 20.0), (cx, 0, 10.0), STONE, rough=0.85, bevel=0.12)
    # 두꺼운 돌 테두리 판 (문짝 앞면 y 0.6 에서 0.06 띄워 0.2 두께)
    for (w, h, z) in ((5.0, 5.4, 4.2), (5.0, 4.6, 16.0)):
        _prism(kk, _round_rect(w, h, 0.5, 5, cx, z), 0.2, STONE_LT, "xz", 0.76, rough=0.8)
        _prism(kk, _round_rect(w - 0.9, h - 0.9, 0.35, 5, cx, z), 0.2, STONE_DK, "xz", 0.82 + 0.0, rough=0.85)
    # 금빛 빛 띠 (굵은 띠, 세로로 하나 + 원 하나)
    _prism(kk, [(cx - 0.18, 0.5), (cx + 0.18, 0.5), (cx + 0.18, 1.3), (cx - 0.18, 1.3)], 0.1, GOLD, "xz", 0.71, emit=2.5)
    kk.torus(0.9, 0.16, (cx, 1.0, 16.0), GOLD, rot=(90, 0, 0), seg=32, ring=8, emit=3.0)
    # 글씨판 (높이 9~13): 어두운 판 앞에 금 글씨 (앞에서 보면: 왼쪽 짝 = 앞 단어, 오른쪽 짝 = 뒷 단어)
    _plate(kk, 5.5, 4.9, 0.2, "#2a2620", cx, 0.76, 11.0, r=0.3, rough=0.8)
    a, b = _DOOR_TXT[0] if side > 0 else _DOOR_TXT[1]
    al = "RIGHT" if side > 0 else "LEFT"
    # +x 가 화면 왼쪽이라 글씨 정렬: 왼쪽 짝은 문 틈 쪽(작은 x)으로 붙이고 오른쪽 짝도 틈 쪽으로
    tx = -side * 5.6
    _txt(kk, a, (tx, 0.86 + 0.06 + 0.04, 11.9), 1.35, GOLD_HI, emit=4.0, extrude=0.04, align=al)
    _txt(kk, b, (tx, 0.86 + 0.06 + 0.04, 10.1), 1.35, GOLD_HI, emit=4.0, extrude=0.04, align=al)


def _door_top(k, ang):
    if ang != 0:
        # 문 안쪽 금빛 발광 면 (문틀 안, 문짝 뒤 1.0)
        k.box((11.6, 0.4, 19.6), (0, -1.6, 9.9), "#f5b53a", rough=0.5, emit=1.8, bevel=0.0)
    L = _pivot(k, "door_top_L", (6.0, 0, 0), lambda kk: _top_leaf(kk, 1))
    R = _pivot(k, "door_top_R", (-6.0, 0, 0), lambda kk: _top_leaf(kk, -1))
    if ang == "anim":
        _keys(L, "rotation_euler", [(1, (0, 0, 0)), (10, (0, 0, 4)), (72, (0, 0, 105))], deg=True)
        _keys(R, "rotation_euler", [(1, (0, 0, 0)), (10, (0, 0, -4)), (72, (0, 0, -105))], deg=True)
    else:
        L.rotation_euler.z = math.radians(ang)
        R.rotation_euler.z = -math.radians(ang)


def door_top(k):
    """100층 돌문 닫힘 (폭 12, 높이 20): 두 짝, 금빛 띠, 글씨 '천 번 죽은 자만, / 이 문을 연다' (높이 9~13)."""
    _door_top(k, 0)


def door_top_open(k):
    """100층 돌문 활짝 열림 (문짝이 안쪽 -y 로 105도) + 문 안쪽 금빛 발광 면."""
    _door_top(k, 105)


def door_top_opening(k):
    """100층 돌문 열림 1~72프레임 (3초): 처음 10프레임 틈만 벌어지고 천천히 활짝. 문 안쪽 금빛 발광 면."""
    _door_top(k, "anim")


def _plaza_leaf(kk, side):
    """광장 탑 문짝 한 짝 (폭 4, 높이 10, 둥근 위, 짙은 나무 + 굵은 쇠띠 셋 + 고리)."""
    w, h = 3.98, 10.0
    pts = [(-side * x, z) for (x, z) in _arch_quarter(w, h)]
    if side < 0:
        pts = pts[::-1]
    _prism(kk, pts, 0.6, WOOD_DK, "xz", 0.0, rough=0.85)
    for z in (1.6, 4.8, 7.6):
        kk.box((3.7, 0.14, 0.5), (-side * 2.0, 0.37, z), IRON, rough=0.45, bevel=0.05)
        for x in (0.6, 3.4):
            kk.sphere(0.16, (-side * x, 0.47, z), IRON2, rough=0.4)
    kk.torus(0.42, 0.09, (-side * 3.3, 0.5, 4.0), GOLD_DK, rot=(90, 0, 0), seg=24, ring=8, rough=0.35)


def _arch_quarter(w, h, n=10):
    """한 짝 외곽: 문 틈 x = w (가운데) 쪽이 높고, 경첩 x = 0 쪽이 아치로 낮아짐 (두 짝이 합쳐 반원 아치)."""
    r = w
    spring = h - r                                                     # 아치 시작 높이
    pts = [(0.0, 0.0), (w, 0.0), (w, h)]
    # 문 틈 위(w, h)에서 경첩 위(0, spring)까지 4분원 (중심 (w, spring))
    for i in range(1, n + 1):
        a = math.radians(90 + i * 90.0 / n)
        pts.append((w + r * math.cos(a), spring + r * math.sin(a)))
    return pts                                                         # 경첩 x 0 (낮음), 문 틈 x w (높음)


def _door_plaza(k, ang):
    L = _pivot(k, "door_plaza_L", (4.0, 0, 0), lambda kk: _plaza_leaf(kk, 1))
    R = _pivot(k, "door_plaza_R", (-4.0, 0, 0), lambda kk: _plaza_leaf(kk, -1))
    if ang == "anim":
        _keys(L, "rotation_euler", [(1, (0, 0, 0)), (48, (0, 0, 100))], deg=True)
        _keys(R, "rotation_euler", [(1, (0, 0, 0)), (48, (0, 0, -100))], deg=True)
    else:
        L.rotation_euler.z = math.radians(ang)
        R.rotation_euler.z = -math.radians(ang)


def door_plaza(k):
    """광장 탑 아치 문짝 닫힘 (폭 8, 높이 10, 두께 0.6, 원점 = 문 아래 가운데): 짙은 나무 + 쇠띠 셋 + 금 고리."""
    _door_plaza(k, 0)


def door_plaza_open(k):
    """광장 탑 문 열림 (안쪽 -y 로 100도)."""
    _door_plaza(k, 100)


def door_plaza_opening(k):
    """광장 탑 문 열림 1~48프레임 (2초)."""
    _door_plaza(k, "anim")


# ================================================================== 광장·복도 장식
def _flame(k, base, s=1.0):
    k.sphere(0.3 * s, (base[0], base[1], base[2] + 0.12 * s), FIRE_Y, scale=(1, 1, 1.35), emit=4.5)
    for i in range(3):
        a = 2 * math.pi * i / 3 + 0.4
        b = (base[0] + 0.17 * s * math.cos(a), base[1] + 0.17 * s * math.sin(a), base[2])
        _tube(k, [b, (b[0] + 0.1 * s * math.cos(a), b[1] + 0.1 * s * math.sin(a), base[2] + 0.35 * s),
                  (base[0] + 0.05 * s * math.cos(a), base[1] + 0.05 * s * math.sin(a), base[2] + 0.75 * s + 0.08 * i * s)],
              [0.2 * s, 0.15 * s, 0.015], FIRE_O, sides=10, emit=3.5)


def torch(k):
    """벽 횃불 (원점 = 벽면, 벽 y = 0, +y 로 나옴, 높이 약 2.2 = 원점 아래 0.9 ~ 위 1.3): 쇠 벽판(벽에서 0.06 띄움) + 쇠 팔 + 나무 자루 + 불."""
    k.box((0.5, 0.12, 0.9), (0, 0.12, 0), IRON, rough=0.5, bevel=0.04)
    _tube(k, [(0, 0.18, -0.25), (0, 0.55, -0.15), (0, 0.6, 0.15)], 0.07, IRON2, sides=8, rough=0.45)
    k.torus(0.16, 0.05, (0, 0.6, 0.15), IRON2, seg=18, ring=6)
    _seg(k, (0, 0.62, -0.5), (0, 0.66, 0.75), 0.09, 0.12, WOOD_DK, rough=0.8)
    k.cyl(0.22, 0.28, (0, 0.66, 0.85), IRON, r2=0.3, sides=14, rough=0.45)
    _flame(k, (0, 0.66, 0.98), 1.0)


def torch_stand(k):
    """바닥에 세우는 횃불대 (높이 3.4): 세 발 쇠 받침 + 쇠 기둥 + 불 그릇."""
    for i in range(3):
        a = 2 * math.pi * i / 3
        _tube(k, [(0, 0, 0.9), (0.6 * math.cos(a), 0.6 * math.sin(a), 0.2), (0.75 * math.cos(a), 0.75 * math.sin(a), 0.0)],
              0.08, IRON, sides=8, rough=0.5)
    k.cyl(0.08, 2.4, (0, 0, 1.9), IRON2, sides=10, rough=0.45)
    k.cyl(0.3, 0.36, (0, 0, 3.15), IRON, r2=0.44, sides=16, rough=0.45)
    _flame(k, (0, 0, 3.3), 1.3)


def notice_board(k):
    """광장 게시판 (폭 4.4, 높이 4.2): 나무 기둥 둘 + 판 + 작은 지붕. 머리판 '탑 도전자 모집', 붙은 종이 셋 (큰 글씨 하나씩)."""
    for sx in (-1, 1):
        k.box((0.3, 0.3, 4.2), (sx * 2.0, 0, 2.1), WOOD_DK, rough=0.8, bevel=0.06)
    k.box((3.7, 0.2, 2.2), (0, 0, 2.3), WOOD, rough=0.8, bevel=0.06)                    # 판 (앞면 y 0.1)
    k.box((4.6, 1.0, 0.18), (0, 0.05, 4.15), WOOD_DK, rot=(0, 0, 0), rough=0.8, bevel=0.06)   # 지붕 판
    k.box((3.9, 0.18, 0.8), (0, 0.1, 3.7), "#7a2a22", rough=0.7, bevel=0.06)            # 머리판 (앞면 y 0.19)
    _txt(k, "탑 도전자 모집", (0, 0.19 + 0.06 + 0.02, 3.7), 0.5, GOLD_HI, emit=1.5, extrude=0.02)
    rnd = random.Random(3)
    for i, (x, z, t) in enumerate(((1.15, 2.5, "1층"), (0.0, 2.2, "보상"), (-1.15, 2.6, "용사"))):
        rot = rnd.uniform(-6, 6)
        k.box((0.95, 0.04, 1.2), (x, 0.16 + 0.06 * (i % 2), z), PAPER, rot=(0, rot, 0), rough=0.9, bevel=0.0)
        _txt(k, t, (x, 0.18 + 0.06 * (i % 2) + 0.06 + 0.012, z + 0.1), 0.34, INK, emit=0.0, extrude=0.012)
        k.sphere(0.07, (x, 0.19 + 0.06 * (i % 2), z + 0.5), RED, scale=(1, 0.6, 1), rough=0.5)   # 압정 (종이 위)


def banner_guild(k):
    """레온 길드 깃발 (높이 8): 나무 기둥 + 금 가로대 + 짙은 파란 제비꼬리 천 + 금 테.
    오리지널 문장: 은빛 탑 모양 + 양쪽으로 펼친 금 날개 (천 앞 0.06, 각 층 0.04 더)."""
    k.cyl(0.14, 7.9, (0, -0.25, 3.95), WOOD_DK, sides=12, rough=0.75)
    k.sphere(0.24, (0, -0.25, 8.0), GOLD, rough=0.3)
    k.cyl(0.09, 3.0, (0, 0.0, 7.3), GOLD_DK, rot=(0, 90, 0), sides=10, rough=0.35)
    for sx in (-1, 1):
        k.sphere(0.14, (sx * 1.55, 0.0, 7.3), GOLD, rough=0.3)
    cloth = [(-1.3, 7.2), (1.3, 7.2), (1.3, 2.6), (0.0, 3.4), (-1.3, 2.6)]
    _prism(k, cloth, 0.06, BLUE, "xz", 0.16, rough=0.85)
    trim = [(-1.38, 7.25), (1.38, 7.25), (1.38, 2.5), (0.0, 3.3), (-1.38, 2.5)]
    _prism(k, trim, 0.06, GOLD_DK, "xz", 0.08, rough=0.45)                               # 천 뒤 금 테 (가장자리로 삐져나옴)
    fy = 0.16 + 0.03 + 0.06
    tower = [(-0.28, 4.1), (0.28, 4.1), (0.22, 5.6), (0.36, 5.6), (0.36, 5.95), (0.0, 6.4), (-0.36, 5.95), (-0.36, 5.6),
             (-0.22, 5.6)]
    _prism(k, tower, 0.06, "#e8eef6", "xz", fy + 0.03, rough=0.35)
    for sx in (-1, 1):                                                                    # 날개: 깃 세 장
        for j in range(3):
            y0 = 5.1 - j * 0.32
            L = 0.95 - j * 0.15
            pts = [(sx * 0.32, y0 - 0.12), (sx * (0.32 + L), y0 + 0.35 - j * 0.05), (sx * (0.32 + L * 0.85), y0 + 0.5),
                   (sx * 0.32, y0 + 0.18)]
            if sx < 0:
                pts = pts[::-1]
            _prism(k, pts, 0.06, GOLD, "xz", fy, rough=0.35)


# ================================================================== 글씨 바꾼 판 등록
BUILDERS = {}


def register_panel(text, edge="#3f8cff", color="#ffffff", size=1.2, key=None):
    """BUILDERS["panel_<글씨>"] 추가 (예: register_panel("Lv.500")). SIZES 도 같이. 이름을 돌려줌."""
    def b(k):
        _panel(k, [(text, size, color, -0.05)], edge)
    b.__doc__ = "떠 있는 UI 판 '%s'" % text
    key = key or "panel_" + text
    BUILDERS[key] = G._clean(b)
    SIZES[key] = dict(size=(max(3.2, len(text) * size * 0.78 + 1.2), 0.3, max(1.8, size * 1.25 + 0.7)))
    return key


def register_hp(ratio, name="강철 골렘"):
    """BUILDERS["hp_bar_<퍼센트>"] 추가 (예: register_hp(0.55) -> "hp_bar_55")."""
    def b(k):
        _hp(k, ratio, name)
    pct = int(round(ratio * 100))
    b.__doc__ = "보스 체력 막대 %d%%" % pct
    key = "hp_bar_%d" % pct
    BUILDERS[key] = G._clean(b)
    SIZES[key] = dict(size=(9.0, 0.3, 2.2))
    return key


# ------------------------------------------------------------------ 목록
NAMES = ("sword_wood sword_leon scabbard_leon scabbard_leon_empty staff_mia shield_bor "
         "lv_1 lv_87 lv_1000 death_999 death_1000 floor_1 floor_7 floor_50 floor_100 hp_bar hp_bar_70 hp_bar_40 hp_bar_10 hp_bar_0 "
         "spear_trap spear_trap_up spear_trap_rise slime slime_squash slime_hop fire_pillar fire_pillar_rise fire_pillar_low "
         "golem_steel golem_steel_punch golem_steel_raise golem_steel_cracked golem_broken weak_stone_crack "
         "crystal_knight crystal_knight_reach crystal_knight_kneel stone_doll "
         "heart_crystal heart_crystal_still heart_shatter level_orb level_orb_stream "
         "door_top door_top_open door_top_opening door_plaza door_plaza_open door_plaza_opening "
         "torch torch_stand notice_board banner_guild").split()
BUILDERS.update({n: G._clean(globals()[n]) for n in NAMES})

_SW = dict(hand=True, grip=(0.0, 0.0, -2.25), hold_rot=(-90.0, 0.0, 0.0))
SIZES = {
    "sword_wood": dict(size=(0.9, 3.6, 0.3), **_SW), "sword_leon": dict(size=(1.8, 5.2, 0.4), **_SW),
    "scabbard_leon": dict(size=(1.8, 4.8, 2.4)), "scabbard_leon_empty": dict(size=(0.6, 4.0, 1.9)),
    "staff_mia": dict(size=(1.0, 5.5, 1.0), hand=True, grip=(0.0, 0.0, -1.0), hold_rot=(-90.0, 0.0, 0.0)),
    "shield_bor": dict(size=(3.5, 1.2, 3.5), hand=True, grip=(0.0, 0.0, -1.0), hold_rot=(0.0, 0.0, 0.0)),
    "lv_1": dict(size=(5.1, 0.3, 2.3)), "lv_87": dict(size=(7.4, 0.3, 2.3)), "lv_1000": dict(size=(9.9, 0.3, 2.4)),
    "death_999": dict(size=(7.9, 0.4, 2.2)), "death_1000": dict(size=(8.8, 0.4, 2.2)),
    "floor_1": dict(size=(3.6, 0.3, 2.6)), "floor_7": dict(size=(3.6, 0.3, 2.6)), "floor_50": dict(size=(4.8, 0.3, 2.6)),
    "floor_100": dict(size=(5.9, 0.3, 2.6)),
    "hp_bar": dict(size=(9.0, 0.3, 2.2)), "hp_bar_70": dict(size=(9.0, 0.3, 2.2)), "hp_bar_40": dict(size=(9.0, 0.3, 2.2)),
    "hp_bar_10": dict(size=(9.0, 0.3, 2.2)), "hp_bar_0": dict(size=(9.0, 0.3, 2.2)),
    "spear_trap": dict(size=(1.7, 1.7, 0.25)), "spear_trap_up": dict(size=(1.7, 1.7, 2.9)),
    "spear_trap_rise": dict(size=(1.7, 1.7, 2.9)),
    "slime": dict(size=(2.6, 2.6, 1.9)), "slime_squash": dict(size=(3.5, 3.5, 1.15)), "slime_hop": dict(size=(2.6, 2.6, 3.5)),
    "fire_pillar": dict(size=(3.6, 3.6, 9.5)), "fire_pillar_rise": dict(size=(3.6, 3.6, 9.5)),
    "fire_pillar_low": dict(size=(3.6, 3.6, 0.8)),
    "golem_steel": dict(size=(9.0, 5.0, 12.0)), "golem_steel_punch": dict(size=(9.0, 9.0, 10.5)),
    "golem_steel_raise": dict(size=(9.0, 5.0, 15.5)), "golem_steel_cracked": dict(size=(9.0, 7.0, 11.0)),
    "golem_broken": dict(size=(11.0, 9.0, 2.5)), "weak_stone_crack": dict(size=(1.8, 1.0, 1.8)),
    "crystal_knight": dict(size=(10.0, 5.0, 14.0)), "crystal_knight_reach": dict(size=(10.0, 8.0, 14.0)),
    "crystal_knight_kneel": dict(size=(10.0, 7.0, 11.0)), "stone_doll": dict(size=(0.8, 0.9, 1.1)),
    "heart_crystal": dict(size=(5.6, 5.6, 6.0)), "heart_crystal_still": dict(size=(5.6, 5.6, 6.0)),
    "heart_shatter": dict(size=(5.6, 5.6, 6.0)), "level_orb": dict(size=(1.3, 1.3, 1.3)),
    "level_orb_stream": dict(size=(5.0, 10.0, 4.0)),
    "door_top": dict(size=(12.0, 1.6, 20.0)), "door_top_open": dict(size=(13.0, 7.0, 20.0)),
    "door_top_opening": dict(size=(13.0, 7.0, 20.0)),
    "door_plaza": dict(size=(8.0, 0.8, 10.0)), "door_plaza_open": dict(size=(9.0, 5.0, 10.0)),
    "door_plaza_opening": dict(size=(9.0, 5.0, 10.0)),
    "torch": dict(size=(0.6, 1.0, 2.3)), "torch_stand": dict(size=(1.6, 1.6, 4.3)),
    "notice_board": dict(size=(4.7, 1.0, 4.3)), "banner_guild": dict(size=(3.3, 0.6, 8.2)),
}
