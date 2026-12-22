# -*- coding: utf-8 -*-
"""21편 "매일 아침 직업이 바뀌는 마을" 소품. 전부 직접 모델링 (2026-12, 상업용 OK).
완전 오리지널 마을 판타지. 실제 게임·애니·동화의 카드·왕관·로고·UI 를 닮지 않은 창작 소품. 글씨는 Black Han Sans (OFL).

hp_props.py 와 같은 방식: kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (jb_props_install.py).
바닥 z = 0, 앞 = +y (카메라 쪽), 캐릭터 키 약 5. (앞에서 보면 +x 가 화면 왼쪽.)
키프레임은 장면 첫 프레임 = 1 기준. 늦추려면 shift_keys(root, n).

반짝임(z-fighting) 방지: 같은 방향 면은 0.04 이상 띄움. 가는 선·촘촘한 격자·작은 점 무늬 없음.
반투명 재질 없음 (빛은 밝은 발광 불투명 재질). 사라짐은 크기 0 으로 줄임.

주의: hammer, anvil 은 game_props 의 같은 이름을 21편 것으로 덮어씀 (21편 엔진 팩 안에서만).
"""
import math
import random

import game_props as G
import tw_props as T

_tube, _prism, _plate, _group, _seg, _lathe = G._tube, G._prism, G._plate, G._group, G._seg, G._lathe
_keys, _pivot, _rock = T._keys, T._pivot, T._rock
shift_keys = T.shift_keys

# ------------------------------------------------------------------ 색
CREAM = "#fbf0d2"
CREAM_DK = "#e6d3a4"
INK = "#2a1d18"
GOLD = "#ffbf2e"
GOLD_HI = "#fff0a8"
GOLD_DK = "#a86a10"
WHITE = "#ffffff"
WOOD = "#b07a45"
WOOD_LT = "#cf9c62"
WOOD_DK = "#7a4e2a"
STRAW = "#e0ac48"
STRAW_DK = "#bd8630"
IRON = "#4a505c"
IRON_LT = "#7d8694"
STEEL = "#b9c3cf"
BRASS = "#c8963c"
BRASS_DK = "#8f6524"
RED = "#c8322e"
RED_DK = "#8e1f22"
GREEN = "#2f7a50"
BLUE = "#2f62b0"
CRUST = "#c97a32"
CRUST_LT = "#efb568"
WOOL = "#fbf6ea"
WOOL_DK = "#e9e0cd"
FACE = "#4a3a38"
PAPER = "#f3e3b8"
PAPER_DK = "#d2b377"
DUST = ("#d8c7a6", "#c9b48e", "#e6d9bd")
OIL = "#d98a16"
GLOW = "#ffd23f"


# ------------------------------------------------------------------ 도우미
def _circ(cx, cz, rx, rz=None, n=24, a0=0.0, a1=360.0):
    """타원 점. a1 - a0 < 360 이면 호 (양 끝 포함)."""
    rz = rx if rz is None else rz
    full = abs(a1 - a0) >= 359.9
    m = n if full else n + 1
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cz + rz * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(m)]


def _turn(pts, deg, c=(0.0, 0.0)):
    ca, sa = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return [(c[0] + (x - c[0]) * ca - (z - c[1]) * sa, c[1] + (x - c[0]) * sa + (z - c[1]) * ca) for x, z in pts]


def _rect(x0, z0, x1, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def _grow(pts, d):
    """다각형을 바깥으로 d 만큼 키움 (굵은 테두리용)."""
    n = len(pts)
    area = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
    s = 1.0 if area > 0 else -1.0
    out = []
    for i in range(n):
        (x0, z0), (x1, z1), (x2, z2) = pts[i - 1], pts[i], pts[(i + 1) % n]
        a = (z1 - z0, -(x1 - x0))
        b = (z2 - z1, -(x2 - x1))
        la, lb = math.hypot(*a) or 1.0, math.hypot(*b) or 1.0
        nx, nz = a[0] / la + b[0] / lb, a[1] / la + b[1] / lb
        ln = math.hypot(nx, nz) or 1.0
        nx, nz = nx / ln, nz / ln
        cosv = max(0.55, nx * a[0] / la + nz * a[1] / la)
        out.append((x1 + s * nx * d / cosv, z1 + s * nz * d / cosv))
    return out


def _ring(k, outer, inner, thick, color, y=0.0, rough=0.4, emit=0.0):
    """가운데가 뚫린 정면 판 (outer, inner 점 수가 같아야 함)."""
    n = len(outer)
    V = [(a, y - thick / 2, b) for a, b in outer] + [(a, y - thick / 2, b) for a, b in inner] \
        + [(a, y + thick / 2, b) for a, b in outer] + [(a, y + thick / 2, b) for a, b in inner]
    F = []
    for i in range(n):
        j = (i + 1) % n
        F += [(i, j, n + j, n + i), (2 * n + i, 3 * n + i, 3 * n + j, 2 * n + j),
              (i, 2 * n + i, 2 * n + j, j), (n + i, n + j, 3 * n + j, 3 * n + i)]
    return _solid(k, V, F, color, rough, emit)


def _solid(k, V, F, color, rough=0.5, emit=0.0, smooth=False):
    import bmesh
    ob = G._mesh(k, V, F, color, rough, emit, smooth=smooth)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def _text_fit(k, body, loc, size, max_w, color, emit=0.0, extrude=0.02, offset=0.0):
    """Black Han Sans 글씨 (+y 를 봄). 폭이 max_w 를 넘으면 글자 크기를 줄임."""
    import bpy
    ob = G._text(k, body, loc, size, color, emit=emit, extrude=extrude)
    bpy.context.view_layer.update()
    w = ob.dimensions.x
    if w > max_w:
        ob.data.size = size * max_w / w
    if offset:
        ob.data.offset = offset
    return ob


def _all(p, s):
    return (p, (s, s, s))


def _hide_before(p, f=1):
    """f 프레임 전에는 안 보이게 (delay 로 늦췄을 때 시작 자리에 떠 있지 않도록). f 프레임의 크기는 그대로."""
    keyed = any(fc.data_path == "scale" for fc in T._fcurves(p))
    if not keyed:
        p.scale = (1, 1, 1)
        p.keyframe_insert("scale", frame=f)
    p.scale = (0, 0, 0)
    p.keyframe_insert("scale", frame=f - 1)
    for fc in T._fcurves(p):
        if fc.data_path == "scale":
            fc.keyframe_points[0].interpolation = "CONSTANT"


# ================================================================== 직업 카드
CARD_W, CARD_H = 1.6, 2.2
Y1, Y2, Y3, Y4 = 0.11, 0.16, 0.21, 0.26           # 아이콘 층 가운데 (판 두께 0.05: 앞면 간격 0.05)
ICON_T = 0.05


def _ic(k, pts, y, color, emit=0.0):
    return _prism(k, pts, ICON_T, color, "xz", y, rough=0.6, emit=emit)


def icon_crown(k):
    """낮은 띠 + 뾰족 5개 (끝마다 둥근 구슬) + 큰 보석."""
    xs, tops = (0.5, 0.27, 0.0, -0.27, -0.5), (0.2, 0.3, 0.38, 0.3, 0.2)
    p = [(-0.42, -0.4), (0.42, -0.4)]
    for i in range(5):
        p.append((xs[i], tops[i]))
        if i < 4:
            p.append(((xs[i] * 0.92 + xs[i + 1] * 0.92) / 2, -0.06))
    _ic(k, _grow(p, 0.05), Y1, GOLD_DK)
    _ic(k, p, Y2, GOLD, 0.25)
    _ic(k, _rect(-0.4, -0.36, 0.4, -0.24), Y3, GOLD_DK)
    for x, z in zip(xs, tops):
        _ic(k, _circ(x, z + 0.04, 0.085, n=18), Y3, GOLD_DK)
    _ic(k, _circ(0, -0.06, 0.11, 0.13), Y3, RED, 0.2)


def icon_broom(k):
    a = -32
    _ic(k, _turn(_rect(-0.055, -0.05, 0.055, 0.62), a), Y1, WOOD_DK)
    brush = [(-0.15, -0.08), (-0.33, -0.55), (0.33, -0.55), (0.15, -0.08)]
    _ic(k, _turn(brush, a), Y2, STRAW_DK)
    _ic(k, _turn([(-0.05, -0.2), (-0.12, -0.47), (0.12, -0.47), (0.05, -0.2)], a), Y3, STRAW)
    _ic(k, _turn(_rect(-0.19, -0.12, 0.19, 0.02), a), Y3, GREEN)


def icon_hammer(k):
    a = 35
    _ic(k, _turn(_rect(-0.075, -0.6, 0.075, 0.3), a), Y1, WOOD)
    head = [(-0.4, 0.16), (0.3, 0.16), (0.3, 0.1), (0.44, 0.1), (0.44, 0.52), (0.3, 0.52), (0.3, 0.46), (-0.1, 0.46),
            (-0.4, 0.3)]
    _ic(k, _turn(head, a), Y2, IRON)


def icon_anvil(k):
    p = [(-0.36, -0.42), (0.36, -0.42), (0.36, -0.28), (0.17, -0.2), (0.15, 0.0), (0.34, 0.12), (0.42, 0.34),
         (-0.24, 0.34), (-0.56, 0.28), (-0.38, 0.12), (-0.16, 0.02), (-0.17, -0.2), (-0.36, -0.28)]
    _ic(k, p, Y1, IRON)
    _ic(k, _rect(-0.2, 0.2, 0.36, 0.28), Y2, STEEL)


def icon_sheep(k):
    for x in (-0.2, 0.22):
        _ic(k, _rect(x - 0.06, -0.48, x + 0.06, -0.1), Y1, FACE)
    body = []
    for i in range(9):
        a = 360 / 9 * i
        cx, cz = 0.33 * math.cos(math.radians(a)), 0.22 * math.sin(math.radians(a)) + 0.02
        body += _circ(cx, cz, 0.17, n=6, a0=a - 62, a1=a + 62)
    _ic(k, _grow(body, 0.05), Y2, FACE)
    _ic(k, body, Y3, WHITE)
    _ic(k, _circ(0.4, 0.1, 0.16, 0.2), Y4, FACE)


def icon_shield(k):
    p = [(0.0, -0.56), (0.24, -0.36), (0.38, -0.08), (0.4, 0.4), (0.0, 0.5), (-0.4, 0.4), (-0.38, -0.08), (-0.24, -0.36)]
    _ic(k, _grow(p, 0.06), Y1, IRON)
    _ic(k, p, Y2, STEEL)
    _ic(k, [(0.41, 0.16), (0.39, -0.08), (-0.41, 0.16 - 0.24), (-0.4, 0.16)], Y3, BLUE)


def icon_bread(k):
    p = _circ(0.0, 0.0, 0.56, 0.36, n=28)
    p = [(x, max(z, -0.26)) for x, z in p]
    _ic(k, _grow(p, 0.05), Y1, "#8a4a18")
    _ic(k, p, Y2, CRUST)
    for x in (-0.26, 0.0, 0.26):
        _ic(k, _turn(_circ(x, 0.06, 0.06, 0.17, n=14), -24, (x, 0.06)), Y3, CRUST_LT)


def icon_scroll(k):
    _ic(k, _rect(-0.34, -0.42, 0.34, 0.42), Y1, PAPER_DK)
    for z in (0.44, -0.44):
        _ic(k, _circ(0, z, 0.46, 0.1, n=20), Y2, "#a87a3a")
    for i, w in enumerate((0.24, 0.24, 0.14)):
        _ic(k, _rect(0.24 - 2 * w, 0.16 - i * 0.19, 0.24, 0.25 - i * 0.19), Y2, INK)


ICONS = dict(crown=icon_crown, broom=icon_broom, hammer=icon_hammer, anvil=icon_anvil, sheep=icon_sheep,
             shield=icon_shield, bread=icon_bread, scroll=icon_scroll)
ICON_S = dict(crown=0.86, hammer=0.88, shield=0.86, scroll=0.88, broom=0.92)                 # 테두리·글씨와 안 닿게
ICON_Z = dict(hammer=0.33, shield=0.38, scroll=0.36, broom=0.34)


def _card(k, text=None, icon=None, edge=WOOD_DK, glow=False, blank=False):
    """카드 한 장 (원점 = 카드 가운데, +y 를 봄, 폭 1.6 높이 2.2). 앞면 층: 테두리 0.03 -> 크림 판 0.08 -> 아이콘·글씨.
    뒷면: 같은 테두리 + 크림 판 + 굵은 고리 하나."""
    if blank:
        _plate(k, CARD_W, CARD_H, 0.06, "#ffc94a", r=0.2, rough=0.6, emit=0.35)
        for s in (1, -1):
            _plate(k, CARD_W - 0.26, CARD_H - 0.26, 0.05, WHITE, y=s * 0.055, r=0.1, rough=0.6, emit=0.7)
        return
    _plate(k, CARD_W, CARD_H, 0.06, edge, r=0.2, rough=0.35 if glow else 0.5, emit=0.35 if glow else 0.12)
    for s in (1, -1):
        _plate(k, CARD_W - 0.28, CARD_H - 0.28, 0.05, CREAM, y=s * 0.055, r=0.1, rough=0.7, emit=0.25 if glow else 0.15)
    _ring(k, _circ(0, 0, 0.42, n=32), _circ(0, 0, 0.26, n=32), 0.05, edge, y=-0.105, emit=0.12)     # 뒷면 고리
    if icon:
        _group(k, ICONS[icon] if isinstance(icon, str) else icon, (0, 0, ICON_Z.get(icon, 0.36)), scale=ICON_S.get(icon, 1.0))
    if text:
        _text_fit(k, text, (0, 0.12, -0.62), 0.62, 1.16, INK)


def _halo(k, name="card_halo", y=-0.3, col=GLOW, col2="#ff9f1c", n=10, R0=0.9, R1=2.3, f0=1, f1=14, spin=60):
    """카드 뒤 빛살: 굵은 쐐기 n 개가 가운데서 퍼져 나오고 천천히 돔 + 둥근 빛 판. f0 -> f1 에 퍼짐."""
    def rays(kk):
        for i in range(n):
            a = 360.0 / n * i
            L = R1 if i % 2 == 0 else R1 * 0.78
            w = 10.5
            pts = [(R0 * 0.5 * math.cos(math.radians(a - w * 0.6)), R0 * 0.5 * math.sin(math.radians(a - w * 0.6))),
                   (L * math.cos(math.radians(a - w)), L * math.sin(math.radians(a - w))),
                   (L * math.cos(math.radians(a + w)), L * math.sin(math.radians(a + w))),
                   (R0 * 0.5 * math.cos(math.radians(a + w * 0.6)), R0 * 0.5 * math.sin(math.radians(a + w * 0.6)))]
            _prism(kk, pts, 0.06, col, "xz", 0.0, rough=0.9, emit=0.75)
    p = _pivot(k, name + "_rays", (0, y - 0.1, 0), rays)
    fm = f0 + (f1 - f0) * 2 // 3
    _keys(p, "scale", [_all(f0, 0.0), _all(fm, 1.12), _all(f1, 1.0)])
    _keys(p, "rotation_euler", [(f0, (0, 0, 0)), (f0 + 96, (0, spin, 0))], "LINEAR", deg=True)
    q = _pivot(k, name + "_disc", (0, y, 0), lambda kk: _plate(kk, CARD_W + 0.44, CARD_H + 0.44, 0.06, col2, r=0.4,
                                                              rough=0.9, emit=0.6))
    _keys(q, "scale", [_all(f0, 0.0), _all(fm, 1.06), _all(f1, 1.0)])


FALL_END = 52


def _fall(k, fn, height=6.0, sway=1.15):
    """카드가 위(+6)에서 좌우로 살랑이며 2초(1 -> 42 내려옴, 52 까지 살짝 튕김) 동안 내려와 원점에 멈춤.
    앞면이 늘 카메라 쪽 (좌우로 최대 24도만 돎)."""
    p = _pivot(k, "card_fall", (0, 0, 0), fn)
    loc, rot = [], []
    for f in range(1, 43, 2):
        t = (f - 1) / 41.0
        w = 2 * math.pi * 2.0 * t
        A = 1.0 - t ** 1.6
        x = sway * A * math.sin(w)
        z = height * (1 - t) ** 1.15 + 0.22 * A * abs(math.sin(w))              # 좌우 끝에서 살짝 떠오름
        loc.append((f, (x, 0.25 * A * math.sin(w * 0.5), z)))
        rot.append((f, (-10 * A * math.cos(w), 20 * A * math.cos(w), 24 * A * math.sin(w))))
    loc += [(43, (0, 0, -0.16)), (47, (0, 0, 0.12)), (50, (0, 0, -0.03)), (FALL_END, (0, 0, 0))]
    rot += [(43, (0, 0, 0)), (FALL_END, (0, 0, 0))]
    _keys(p, "location", loc)
    _keys(p, "rotation_euler", rot, deg=True)
    _hide_before(p)
    return p


def card_glow(k):
    """카드 뒤에 겹쳐 두는 빛 퍼짐 (카드 없이 빛만, 카드와 같은 원점): 1 -> 14 에 퍼지고 천천히 돔."""
    _halo(k)


def card_king_glow(k):
    """왕 카드 + 빛 퍼짐."""
    _card(k, "왕", "crown", GOLD, glow=True)
    _halo(k)


def card_blank_reveal(k):
    """백지 카드: 뒤로 빛살이 퍼지며(1 -> 24) 카드가 천천히 한 바퀴 돌아(1 -> 73) 앞을 보고 멈춤. 앞뒤 모두 백지."""
    p = _pivot(k, "card_blank_turn", (0, 0.62, 0), lambda kk: _card(kk, blank=True))
    _keys(p, "rotation_euler", [(1, (0, 0, 0)), (73, (0, 0, 360))], deg=True)
    _halo(k, "blank_halo", y=-0.35, col="#ffdf6e", col2="#ffb02e", f0=1, f1=24, R1=2.5)


# ================================================================== 시계 부품
def _gear_pts(R, r, n, frac=0.5, per=8):
    """톱니 바깥선 (한 이빨에 per 점) 과 같은 점 수의 각도 목록."""
    pts, ang = [], []
    for i in range(n):
        for j in range(per):
            u = (i + j / per) / n * 360.0
            c = j / per
            rr = R if 0.12 <= c < 0.12 + frac else r
            pts.append((rr * math.cos(math.radians(u)), rr * math.sin(math.radians(u))))
            ang.append(u)
    return pts, ang


def clock_gear_hand(k):
    """손에 드는 작은 놋쇠 톱니 (지름 0.9, 이빨 8개, 가운데 구멍). 세워진 모양, 아래 끝 z 0."""
    def g(kk):
        o, ang = _gear_pts(0.45, 0.33, 8)
        hole = [(0.13 * math.cos(math.radians(a)), 0.13 * math.sin(math.radians(a))) for a in ang]
        _ring(kk, o, hole, 0.18, BRASS, rough=0.35)
        o2 = _circ(0, 0, 0.25, n=32)
        i2 = _circ(0, 0, 0.16, n=32)
        _ring(kk, o2, i2, 0.28, BRASS_DK, rough=0.4)                            # 가운데 두꺼운 테 (앞뒤 0.05 돋음)
    _group(k, g, (0, 0, 0.45))


def gear_tooth(k):
    """C 톱니에서 빠진 이빨 조각 (폭 0.95, 높이 0.85, 두께 0.6): 위는 반듯, 아래는 울퉁불퉁 부러진 면."""
    p = [(-0.48, 0.12), (-0.3, 0.0), (-0.12, 0.14), (0.06, 0.02), (0.26, 0.13), (0.48, 0.05), (0.4, 0.62), (0.3, 0.85),
         (-0.3, 0.85), (-0.4, 0.62)]
    _prism(k, p, 0.6, BRASS, "xz", 0.0, rough=0.4)
    _prism(k, [(-0.24, 0.32), (0.24, 0.32), (0.18, 0.68), (-0.18, 0.68)], 0.72, BRASS_DK, "xz", 0.0, rough=0.45)


def clock_hand_big(k):
    """큰 시곗바늘 (길이 4, 두께 0.34, 매달릴 수 있는 크기). 원점 = 도는 축, 끝이 +z (12시). 앞 +y."""
    p = [(-0.2, -0.75), (0.2, -0.75), (0.26, 0.0), (0.2, 2.75), (0.52, 3.05), (0.0, 4.0), (-0.52, 3.05), (-0.2, 2.75),
         (-0.26, 0.0)]
    _prism(k, p, 0.34, "#26304a", "xz", 0.0, rough=0.4)
    _prism(k, [(-0.09, 0.6), (0.09, 0.6), (0.07, 2.7), (-0.07, 2.7)], 0.46, GOLD, "xz", 0.0, rough=0.35)
    _prism(k, [(-0.24, 3.13), (0.24, 3.13), (0.0, 3.62)], 0.46, GOLD, "xz", 0.0, rough=0.35)
    k.cyl(0.46, 0.58, (0, 0, 0), "#26304a", rot=(90, 0, 0), sides=32, rough=0.4, bevel=0.05)
    k.cyl(0.24, 0.74, (0, 0, 0), GOLD, rot=(90, 0, 0), sides=24, rough=0.35, bevel=0.04)


# ================================================================== 손 소품
def broom(k):
    """빗자루 (길이 4.2, 세워진 모양: 솔이 아래 z 0, 자루 끝이 위). 솔은 굵은 덩어리 다발 7개 + 초록 묶음 띠."""
    k.cyl(0.1, 3.05, (0, 0, 2.6), WOOD, sides=16, rough=0.7, bevel=0.0)
    k.sphere(0.13, (0, 0, 4.09), WOOD_DK, rough=0.7, scale=(1, 1, 0.85))
    for i in range(7):                                                           # 다발 (아래로 갈수록 벌어짐)
        s = (i - 3) / 3.0
        y = 0.07 if i % 2 else -0.07
        zb = 0.0 if i % 2 else 0.05
        _tube(k, [(s * 0.2, y * 0.6, 1.2), (s * 0.34, y, 0.75), (s * 0.55, y * 1.3, 0.2), (s * 0.6, y * 1.4, zb)],
              [0.12, 0.165, 0.175, 0.13], (STRAW, STRAW_DK)[i % 2], sides=10, rough=0.85)
    k.sphere(0.34, (0, 0, 1.15), STRAW_DK, scale=(1.0, 0.72, 0.75), rough=0.85)
    k.torus(0.27, 0.085, (0, 0, 1.22), GREEN, seg=28, ring=10, rough=0.6).scale = (1.12, 0.85, 1.0)
    k.cyl(0.17, 0.34, (0, 0, 1.45), GREEN, sides=20, rough=0.6, bevel=0.04)


def hammer(k):
    """망치 (+y 로 뻗음, 손잡이 -y): 굵은 나무 자루, 쇠 머리 (한쪽 넓은 때리는 면, 한쪽 쐐기)."""
    k.cyl(0.11, 2.0, (0, 0.35, 0), WOOD, rot=(90, 0, 0), sides=16, rough=0.7, bevel=0.03)
    k.cyl(0.16, 0.7, (0, -0.36, 0), RED_DK, rot=(90, 0, 0), sides=16, rough=0.8, bevel=0.04)
    k.box((0.56, 0.46, 0.44), (0.02, 1.32, 0), IRON, rough=0.35, bevel=0.05)
    k.cyl(0.3, 0.3, (0.42, 1.32, 0), IRON_LT, rot=(0, 90, 0), sides=24, rough=0.3, bevel=0.04)
    _prism(k, [(-0.2, 1.51), (-0.2, 1.13), (-0.62, 1.24), (-0.66, 1.4)], 0.34, IRON_LT, "xy", 0.0, rough=0.3)
    k.sphere(0.13, (0, 1.56, 0), WOOD_DK, scale=(1, 0.5, 1), rough=0.7)


def shepherd_staff(k):
    """양치기 지팡이 (높이 4.6, 세워진 모양): 굵은 나무 막대 + 끝이 둥글게 구부러진 고리 (+y 로 굽음)."""
    pts = [(0, 0, 0), (0.0, 0.02, 1.2), (0.0, -0.02, 2.4), (0, 0, 3.6)]
    for i in range(1, 12):
        a = math.radians(180 - i * 21)
        pts.append((0, 0.46 + 0.46 * math.cos(a), 3.72 + 0.5 * math.sin(a) + 0.34 * min(1, i / 4)))
    n = len(pts)
    _tube(k, pts, [0.12] * 4 + [0.12 - 0.003 * i for i in range(n - 4)], WOOD, sides=14, rough=0.7)
    k.sphere(0.13, pts[-1], WOOD_DK, rough=0.7)
    k.cyl(0.155, 0.7, (0, 0, 2.75), "#3f7f86", sides=18, rough=0.8, bevel=0.04)       # 손잡이 천
    k.cyl(0.15, 0.2, (0, 0, 0.1), IRON, sides=18, rough=0.4, bevel=0.03)              # 바닥 쇠


def oil_can(k):
    """기름통 (높이 1.5, 주둥이가 +y 로 길게 나옴): 통통한 놋쇠 몸통, 위 뚜껑, 뒤 손잡이. 주둥이 끝 (0, 1.55, 1.45)."""
    _lathe(k, [(0, 0), (0.5, 0), (0.56, 0.08), (0.56, 0.42), (0.44, 0.68), (0.2, 0.86), (0.16, 1.0), (0, 1.0)], BRASS,
           sides=32, rough=0.35)
    k.torus(0.55, 0.06, (0, 0, 0.42), BRASS_DK, rough=0.4)
    k.cyl(0.22, 0.14, (0, 0, 1.03), RED, sides=20, rough=0.5, bevel=0.04)
    k.sphere(0.12, (0, 0, 1.16), RED_DK, rough=0.5)
    _tube(k, [(0, 0.36, 0.36), (0, 0.72, 0.52), (0, 1.05, 0.95), (0, 1.55, 1.45)], [0.17, 0.14, 0.1, 0.07], BRASS_DK,
          sides=14, rough=0.4)
    _tube(k, [(0, -0.4, 0.68), (0, -0.78, 0.76), (0, -0.92, 0.5), (0, -0.8, 0.22), (0, -0.48, 0.2)], 0.09, WOOD_DK,
          sides=12, rough=0.7)


def scroll(k):
    """말린 두루마리 (높이 1.7, 세워진 모양): 양피지 말이 + 나무 마구리 + 붉은 띠와 금빛 봉인."""
    k.cyl(0.24, 1.3, (0, 0, 0.85), PAPER, sides=28, rough=0.85, bevel=0.03)
    _tube(k, [(0.1, 0.235, 0.24), (0.1, 0.235, 1.46)], 0.05, PAPER_DK, sides=8, rough=0.85)       # 종이 끝 말림
    for z in (0.12, 1.58):
        k.cyl(0.16, 0.24, (0, 0, z), WOOD_DK, sides=20, rough=0.6, bevel=0.05)
    k.cyl(0.3, 0.26, (0, 0, 0.85), RED, sides=28, rough=0.6, bevel=0.04)
    k.cyl(0.15, 0.1, (0, 0.33, 0.85), GOLD, rot=(90, 0, 0), sides=20, rough=0.35, bevel=0.03)


def crown(k, R=0.72):
    """왕관 (원점 = 띠 아래 가운데, 바깥 지름 1.44, 높이 0.72, 태오 머리보다 살짝 큼): 낮은 띠 + 둥근 뾰족 5개 + 앞 큰 보석."""
    N = 100
    th = 0.09
    V, F = [], []
    for i in range(N):
        a = 2 * math.pi * i / N
        c = 0.5 + 0.5 * math.cos(5 * (a - math.pi / 2))
        top = 0.26 + 0.34 * c ** 1.3
        fl = 0.07                                                                # 위로 살짝 벌어짐
        for r, z in ((R, 0.05), (R + fl * top, top), (R + fl * top - th, top), (R - th, 0.05)):
            V.append((r * math.cos(a), r * math.sin(a), z))
    for i in range(N):
        j = (i + 1) % N
        for s in range(4):
            t = (s + 1) % 4
            F.append((4 * i + s, 4 * j + s, 4 * j + t, 4 * i + t))
    _solid(k, V, F, GOLD, rough=0.28, emit=0.12, smooth=False)
    k.torus(R - 0.02, 0.075, (0, 0, 0.07), "#e09a1c", seg=48, ring=10, rough=0.3)
    for i in range(5):
        a = math.pi / 2 + 2 * math.pi * i / 5
        k.sphere(0.1, ((R + 0.0) * math.cos(a), (R + 0.0) * math.sin(a), 0.64), GOLD_HI, rough=0.25, emit=0.2)
    k.sphere(0.17, (0, R + 0.02, 0.27), "#e09a1c", scale=(1, 0.45, 1.1), rough=0.3)
    k.sphere(0.13, (0, R + 0.08, 0.27), "#e0243c", scale=(1, 0.6, 1.1), rough=0.12, emit=0.35)


# ================================================================== 마을
def sheep(k):
    """양 (키 1.6, +y 를 봄): 몽글몽글 덩어리 털, 짙은 얼굴, 귀, 짧은 다리, 목방울."""
    k.sphere(0.56, (0, -0.15, 0.9), WOOL, scale=(1.0, 1.35, 0.9), rough=0.95)
    rnd = random.Random(21)
    n = 30
    for i in range(n):
        v = 1 - 2 * (i + 0.5) / n
        a = i * 2.39996
        q = math.sqrt(1 - v * v)
        x, y, z = q * math.cos(a), q * math.sin(a), v
        if z < -0.75:
            continue
        k.sphere(rnd.uniform(0.21, 0.27), (x * 0.5, -0.15 + y * 0.7, 0.9 + z * 0.42), (WOOL, WOOL, WOOL_DK)[i % 3],
                 rough=0.95)
    for sx in (-1, 1):
        for y in (-0.6, 0.28):
            k.cyl(0.11, 0.6, (sx * 0.28, y, 0.3), FACE, sides=14, rough=0.8, bevel=0.03)
    k.sphere(0.31, (0, 0.82, 1.14), FACE, scale=(0.86, 1.05, 1.08), rough=0.75)
    for sx in (-1, 1):
        _tube(k, [(sx * 0.2, 0.72, 1.28), (sx * 0.42, 0.72, 1.24), (sx * 0.56, 0.74, 1.12)], [0.07, 0.1, 0.05], FACE,
              sides=10, rough=0.8)
        k.sphere(0.085, (sx * 0.15, 1.08, 1.22), WHITE, scale=(0.9, 0.6, 1.15), rough=0.3)
        k.sphere(0.055, (sx * 0.14, 1.165, 1.22), "#15100f", scale=(0.9, 0.6, 1.15), rough=0.2)
    for x, y, z, r in ((0, 0.72, 1.45, 0.2), (0.17, 0.66, 1.4, 0.16), (-0.17, 0.66, 1.4, 0.16)):   # 앞머리 털
        k.sphere(r, (x, y, z), WOOL, rough=0.95)
    k.sphere(0.12, (0, 0.83, 0.75), GOLD, rough=0.3)
    k.sphere(0.2, (0, -1.13, 1.0), WOOL_DK, rough=0.95)


def bread_basket(k):
    """빵 바구니 (폭 2.0, 손잡이 높이 1.75): 굵은 띠 바구니 + 흰 천 + 둥근 빵·긴 빵."""
    _lathe(k, [(0, 0), (0.62, 0), (0.86, 0.66), (0.78, 0.66), (0.56, 0.1), (0, 0.1)], WOOD, sides=36, rough=0.85)
    for z, r in ((0.09, 0.66), (0.33, 0.75), (0.63, 0.86)):
        k.torus(r, 0.085, (0, 0, z), (WOOD_DK, WOOD_LT, WOOD_DK)[int(z * 3) % 3], seg=36, ring=10, rough=0.85)
    k.sphere(0.72, (0, 0, 0.55), "#f7f1e4", scale=(1, 1, 0.3), rough=0.9)
    _tube(k, [(0.86 * math.cos(math.radians(a)), 0, 0.62 + 1.08 * math.sin(math.radians(a))) for a in range(0, 181, 12)],
          0.08, WOOD_DK, sides=12, rough=0.8)
    for x, y, r in ((0.36, 0.36, 0.29), (-0.05, 0.46, 0.27), (0.42, -0.12, 0.28)):
        k.sphere(r, (x, y, 0.82), CRUST, scale=(1, 1, 0.8), rough=0.7)
        k.sphere(r * 0.62, (x, y, 0.82 + r * 0.42), CRUST_LT, scale=(1, 1, 0.62), rough=0.7)
    for i, (x, y, tilt) in enumerate(((-0.36, 0.08, 62), (-0.4, -0.32, 50))):
        def loaf(kk):
            kk.sphere(0.2, (0, 0, 0), (CRUST, "#b96c2a")[i], scale=(3.2, 1, 1), rough=0.7)
            for s in (-0.28, 0.0, 0.28):
                kk.sphere(0.1, (s, 0.02, 0.15), CRUST_LT, scale=(0.75, 1.2, 0.6), rough=0.7)
        _group(k, loaf, (x, y, 1.0), rot=(0, tilt, 20 + 25 * i))


def anvil(k):
    """모루 (나무 그루터기 위, 높이 2.05): 뿔이 +x (화면 왼쪽)."""
    k.cyl(0.95, 0.95, (0, 0, 0.475), WOOD_DK, sides=28, rough=0.9, bevel=0.06, r2=0.86)
    k.torus(0.93, 0.07, (0, 0, 0.62), IRON, seg=36, ring=8, rough=0.5)
    k.box((1.3, 0.85, 0.26), (0, 0, 1.06), IRON, rough=0.45, bevel=0.06)
    k.box((0.72, 0.5, 0.5), (0, 0, 1.4), IRON, rough=0.45, bevel=0.08)
    k.box((1.5, 0.74, 0.44), (-0.12, 0, 1.79), IRON, rough=0.4, bevel=0.06)
    _tube(k, [(0.5, 0, 1.8), (0.85, 0, 1.82), (1.15, 0, 1.87), (1.42, 0, 1.94)], [0.21, 0.19, 0.13, 0.05], IRON_LT,
          sides=18, rough=0.35)
    k.box((1.3, 0.58, 0.12), (-0.14, 0, 2.01), IRON_LT, rough=0.3, bevel=0.03)


def crate(k):
    """나무 상자 (1.9 x 1.9 x 1.8): 안쪽 판 + 모서리 기둥 + 위아래 테 + 앞뒤 빗장. 층마다 0.05 이상 차이."""
    k.box((1.62, 1.62, 1.55), (0, 0, 0.9), WOOD_LT, rough=0.8, bevel=0.0)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box((0.3, 0.3, 1.8), (sx * 0.8, sy * 0.8, 0.9), WOOD_DK, rough=0.8, bevel=0.04)
    for z in (0.2, 1.6):
        for s in (-1, 1):
            k.box((1.34, 0.18, 0.26), (0, s * 0.8, z), WOOD, rough=0.8, bevel=0.03)
            k.box((0.18, 1.34, 0.26), (s * 0.8, 0, z), WOOD, rough=0.8, bevel=0.03)
    for s in (-1, 1):
        k.box((1.62, 0.14, 0.24), (0, s * 0.78, 0.9), WOOD, rot=(0, 36 * s, 0), rough=0.8, bevel=0.03)


def lantern(k):
    """손 등불 (높이 1.7, 위 고리를 잡음): 쇠 받침·지붕, 굵은 기둥 4개, 가운데 따뜻한 빛 덩어리 (불투명 발광)."""
    k.cyl(0.44, 0.16, (0, 0, 0.08), IRON, sides=8, rough=0.5, bevel=0.03)
    k.cyl(0.3, 0.74, (0, 0, 0.53), "#ffa830", sides=20, rough=0.5, emit=1.0, bevel=0.08)
    for i in range(4):
        a = math.radians(45 + 90 * i)
        k.cyl(0.055, 0.8, (0.37 * math.cos(a), 0.37 * math.sin(a), 0.54), IRON, sides=10, rough=0.5, bevel=0.0)
    k.cyl(0.5, 0.3, (0, 0, 1.06), IRON, r2=0.17, sides=8, rough=0.5, bevel=0.03)
    k.sphere(0.12, (0, 0, 1.24), BRASS, rough=0.35)
    k.torus(0.2, 0.05, (0, 0, 1.47), BRASS, rot=(90, 0, 0), seg=28, ring=8, rough=0.35)


# ================================================================== 빛·효과
def dust_puff(k):
    """먼지가 +x (화면 왼쪽) 로 쓸려 나감: 불투명 덩어리 14개가 1 부터 부풀며 낮게 굴러가고 32 까지 작아져 사라짐."""
    rnd = random.Random(7)
    for i in range(14):
        r = rnd.uniform(0.3, 0.5)
        p = _pivot(k, "dust_%02d" % i, (0, 0, 0), lambda kk: kk.sphere(r, (0, 0, 0), DUST[i % 3], rough=1.0))
        f0 = 1 + i % 5
        x0, y0 = rnd.uniform(-0.3, 0.3), rnd.uniform(-0.4, 0.4)
        dx, dy = rnd.uniform(1.4, 3.4), rnd.uniform(-0.7, 0.7)
        up = rnd.uniform(0.2, 1.1)
        f3 = 24 + i % 8
        fr = [(f0 + (f3 - f0) * t, t) for t in (0, 0.25, 0.5, 0.75, 1.0)]
        _keys(p, "location", [(round(f), (x0 + dx * (1 - (1 - t) ** 2), y0 + dy * t, r * 0.7 + up * t)) for f, t in fr])
        _keys(p, "scale", [_all(f0, 0.0), _all(f0 + 5, 1.0), _all(f0 + 11, 1.1), _all(f3 + 1, 0.0)])


def oil_drip(k, drop=1.8):
    """기름 방울: 원점(주둥이 끝)에서 방울 6개가 8프레임마다 맺혀 1.8 아래로 떨어지고(1 -> 53), 바닥에 납작한 기름이 번져 남음."""
    for i in range(6):
        f0 = 1 + i * 8

        def d(kk):
            _lathe(kk, [(0, -0.13), (0.075, -0.1), (0.11, -0.03), (0.1, 0.05), (0.05, 0.15), (0, 0.26)], OIL, sides=18,
                   rough=0.12, emit=0.25)
        p = _pivot(k, "oil_%d" % i, (0, 0, 0), d)
        _keys(p, "scale", [_all(f0, 0.0), _all(f0 + 4, 0.9), _all(f0 + 6, 1.0), (f0 + 11, (0.85, 0.85, 1.25)),
                           _all(f0 + 12, 0.0)], "LINEAR")
        _keys(p, "location", [(f0, (0, 0, -0.05)), (f0 + 5, (0, 0, -0.16))]
              + [(f0 + 5 + j, (0, 0, -0.16 - (drop - 0.2) * (j / 7.0) ** 2)) for j in range(1, 8)], "LINEAR")
    q = _pivot(k, "oil_pool", (0, 0, -drop), lambda kk: kk.sphere(0.5, (0, 0, 0), OIL, scale=(1, 1, 0.14), rough=0.12,
                                                                 emit=0.2))
    seq = [_all(12, 0.0)]
    for i in range(6):
        s = 0.35 + 0.13 * i
        seq += [(14 + i * 8, (s * 1.12, s * 1.12, 0.8)), (17 + i * 8, (s, s, 1.0))]
    _keys(q, "scale", seq)


def gear_spark(k):
    """톱니 맞물림 금빛 불꽃 (원점 = 맞물린 곳): 별 번쩍 1 -> 7, 굵은 불꽃 덩어리 18개가 사방으로 튀고 떨어지며 24 에 다 사라짐."""
    def star(kk):
        _prism(kk, G._star_pts(0, 0, 1.0, 0.36, n=6), 0.1, "#ffb020", "xz", 0.0, emit=1.0)
        _prism(kk, G._star_pts(0, 0, 0.6, 0.26, n=6, rot=60), 0.1, "#fff3b8", "xz", 0.1, emit=2.0)
    p = _pivot(k, "spark_star", (0, -0.15, 0), star)
    _keys(p, "scale", [_all(1, 0.2), _all(3, 1.25), _all(5, 0.9), _all(8, 0.0)])
    _keys(p, "rotation_euler", [(1, (0, 0, 0)), (8, (0, 40, 0))], deg=True)
    _hide_before(p)
    rnd = random.Random(12)
    for i in range(18):
        a = 2 * math.pi * (i + rnd.uniform(-0.3, 0.3)) / 18
        v = (0.9, 2.8, 1.8)[i % 3] + rnd.uniform(-0.3, 0.3)
        r = rnd.uniform(0.22, 0.34)
        col, em = (("#ffc02e", 0.8), ("#ffe690", 1.2), ("#ff8a1a", 0.8))[i % 3]
        q = _pivot(k, "spark_%02d" % i, (0, 0, 0),
                   lambda kk: _rock(kk, r, (0, 0, 0), col, 100 + i, squash=(1, 1, 1.5), emit=em))
        fe = 15 + i % 10
        vy = rnd.uniform(0.2, 1.2)
        seq = []
        for f in (1, 4, 8, 12, 16, 20, 25):
            t = (f - 1) / 24.0
            u = 1 - (1 - t) ** 2
            seq.append((f, (math.cos(a) * (0.35 + v * u), 0.2 + vy * u, math.sin(a) * (0.35 + v * u) - 1.6 * t * t)))
        _keys(q, "location", seq)
        _keys(q, "scale", [_all(1, 0.3), _all(3, 1.2), _all(9, 0.9), _all(fe, 0.0)])
        _hide_before(q)


BUILDERS, SIZES = {}, {}
_CARD_HAND = dict(hand=True, grip=(0.0, 0.8, -1.66), hold_rot=(-90.0, 0.0, 0.0))     # 손에 들면 카드 아래쪽을 잡음


def register_text(name, text, size=1.5, color=WHITE, edge=INK, line=0.1, board=False):
    """BUILDERS[name] 띄우는 굵은 글자 추가 (예: register_text("text_10", "10")). 원점 = 글자 가운데, +y 를 봄.
    기본: 흰 글자 + 두꺼운 어두운 테두리 (불투명). board=True: 금테 두른 남색 판 위의 글자."""
    w = len(text) * size * 0.62 + (0.9 if board else 2 * line)
    h = size + 0.6

    def b(k):
        if board:
            _plate(k, w, h, 0.12, GOLD, r=0.34, rough=0.35, emit=0.25)
            _plate(k, w - 0.26, h - 0.26, 0.1, "#1d2746", y=0.07, r=0.24, rough=0.6)
            _text_fit(k, text, (0, 0.19, 0.0), size, w - 0.6, color, emit=2.2, extrude=0.03)
        else:
            _text_fit(k, text, (0, 0, 0), size, 99, edge, extrude=0.08, offset=line)
            _text_fit(k, text, (0, 0.13, 0), size, 99, color, emit=1.2, extrude=0.03)
    b.__doc__ = "굵은 글자 '%s'" % text
    BUILDERS[name] = G._clean(b)
    SIZES[name] = dict(size=(w, 0.35, h))
    return name


def register_card(name, text, icon, edge=WOOD_DK, glow=False, blank=False):
    """BUILDERS[name] 직업 카드 + 떨어지는 카드 추가. name "card_king" -> "card_king", "card_fall_king".
    icon: ICONS 이름(crown broom hammer anvil sheep shield bread scroll) 이나 icon(k) 함수나 None."""
    def b(k):
        _card(k, text, icon, edge, glow, blank)

    def fall(k):
        _fall(k, b)
    b.__doc__ = "직업 카드 '%s'" % (text or "백지")
    fall.__doc__ = "직업 카드 '%s' 가 살랑이며 내려와 멈춤 (1 -> 52)" % (text or "백지")
    short = name[5:] if name.startswith("card_") else name
    BUILDERS[name] = G._clean(b)
    BUILDERS["card_fall_" + short] = G._clean(fall)
    SIZES[name] = dict(size=(CARD_W, 0.32, CARD_H), **_CARD_HAND)
    SIZES["card_fall_" + short] = dict(size=(4.0, 1.0, CARD_H + 6.4))
    return name


def job_card(k):
    """직업 카드 견본 ('목수'). 새 카드는 register_card 로."""
    _card(k, "목수", "hammer", "#b5662c")


register_card("card_king", "왕", "crown", GOLD, glow=True)
register_card("card_cleaner", "청소부", "broom", GREEN)
register_card("card_carpenter", "목수", "hammer", "#b5662c")
register_card("card_smith", "대장장이", "anvil", IRON)
register_card("card_shepherd", "양치기", "sheep", "#6aa84a")
register_card("card_knight", "기사", "shield", BLUE)
register_card("card_baker", "빵집", "bread", "#d9822b")
register_card("card_sage", "재상", "scroll", "#6d3f8c")
register_card("card_blank", None, None, blank=True)
register_text("text_1min", "1:00")
register_text("text_365", "365")
register_text("count_text", "1:00", color="#ffe9a0", board=True)

NAMES = ("job_card card_glow card_king_glow card_blank_reveal clock_gear_hand gear_tooth clock_hand_big broom hammer "
         "shepherd_staff oil_can scroll crown sheep bread_basket anvil crate lantern dust_puff oil_drip gear_spark").split()
BUILDERS.update({n: G._clean(globals()[n]) for n in NAMES})

_POLE = dict(hand=True, grip=(0.0, -2.75, -1.6), hold_rot=(-90.0, 0.0, 0.0))        # 세워 든 긴 막대: 손이 z 2.75
SIZES.update({
    "job_card": dict(size=(CARD_W, 0.32, CARD_H), **_CARD_HAND), "card_glow": dict(size=(4.8, 0.3, 4.8)),
    "card_king_glow": dict(size=(4.8, 0.7, 4.8)), "card_blank_reveal": dict(size=(5.2, 1.8, 5.2)),
    "clock_gear_hand": dict(size=(0.9, 0.28, 0.9), hand=True), "gear_tooth": dict(size=(0.96, 0.72, 0.85), hand=True),
    "clock_hand_big": dict(size=(1.04, 0.74, 4.75)),
    "broom": dict(size=(1.5, 0.6, 4.2), **_POLE), "shepherd_staff": dict(size=(0.3, 1.1, 4.7), **_POLE),
    "hammer": dict(size=(1.25, 2.3, 0.6), hand=True, grip=(0.0, 0.0, -1.7), hold_rot=(-90.0, 0.0, 0.0)),
    "oil_can": dict(size=(1.2, 2.5, 1.3), hand=True, grip=(0.0, -0.5, -2.7), hold_rot=(-90.0, 0.0, 0.0)),
    "scroll": dict(size=(0.6, 0.7, 1.7), hand=True), "crown": dict(size=(1.55, 1.6, 0.75)),
    "sheep": dict(size=(1.5, 2.5, 1.65)),
    "bread_basket": dict(size=(1.9, 1.9, 1.8), hand=True, grip=(0.0, -1.7, -1.6), hold_rot=(-90.0, 0.0, 0.0)),
    "anvil": dict(size=(2.4, 1.9, 2.07)), "crate": dict(size=(1.9, 1.9, 1.8)),
    "lantern": dict(size=(1.0, 1.0, 1.72), hand=True, grip=(0.0, -1.6, -1.6), hold_rot=(-90.0, 0.0, 0.0)),
    "dust_puff": dict(size=(4.6, 2.4, 1.8)), "oil_drip": dict(size=(1.1, 1.1, 2.0)),
    "gear_spark": dict(size=(6.0, 1.6, 6.0)),
})
