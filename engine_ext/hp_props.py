# -*- coding: utf-8 -*-
"""20편 "성적이 체력(HP)으로 보이는 학교, 꼴찌가 사실 불사신이었다" 소품. 전부 직접 모델링 (2026-12, 상업용 OK).
완전 오리지널 학교 판타지. 실제 게임·애니·웹툰의 UI·몬스터·로고를 닮지 않은 창작 소품. 글씨는 Black Han Sans (OFL).
"∞" 는 글꼴에 없어서 관(tube)으로 직접 그린 8자 곡선.

tw_props.py 와 같은 방식: kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (hp_props_install.py).
바닥 z = 0, 앞 = +y (카메라 쪽), 캐릭터 키 약 5. (앞에서 보면 +x 가 화면 왼쪽.)
키프레임은 장면 첫 프레임 = 1 기준. 늦추려면 shift_keys(root, n) (tw_props 와 같음).

반짝임(z-fighting) 방지: 같은 방향 면은 0.04 이상 띄움 (판 위 글씨·채움은 0.06 간격).
가는 선·촘촘한 격자·작은 점 무늬 없음. 반투명 재질 없음 (빛·유리 조각은 밝은 발광 불투명 재질).
사라짐은 크기 0 으로 줄임 (투명도 안 씀).

주의: hp_bar, hp_bar_0, hp_bar_10, register_hp 는 19편 tw_props 의 같은 이름을 20편 것으로 덮어씀 (20편 엔진 팩 안에서만).
"""
import math
import random

import game_props as G
import tw_props as T

_tube, _prism, _plate, _group, _round_rect = G._tube, G._prism, G._plate, G._group, G._round_rect
_keys, _pivot, _fcurves, _interp, _rock = T._keys, T._pivot, T._fcurves, T._interp, T._rock
shift_keys = T.shift_keys

# ------------------------------------------------------------------ 색
FRAME = "#15161d"
TRACK = "#3a1c22"
GREEN = "#3fe064"
GREEN_HI = "#a6ff9a"
YELLOW = "#ffd23a"
YELLOW_HI = "#fff09a"
RED = "#ff3838"
RED_HI = "#ffa0a0"
GOLD = "#ffbf2e"
GOLD_HI = "#fff0a8"
GOLD_DK = "#c8861a"
WHITE = "#ffffff"
INK = "#14151a"
GLASS = "#cfeeff"
PAPER = "#fbf7ea"
PAPER2 = "#f1e7cd"
PAPER3 = "#e2d4b0"
PAPER_SH = "#b8ab8e"
GRAYBAR = "#8a8f9b"
PEN = "#e1252c"
PEN_DK = "#9c1219"
PEN_HI = "#ff6a6a"
EYE = "#ff2a2a"
MOUTH = "#1c0c10"
CHALK = "#f1f1e8"
WOOD = "#c9975a"
WOOD_DK = "#8a5e33"
METAL = "#8e97a4"
METAL_DK = "#5b6370"
WISP = "#2c0f30"
WISP_EMB = "#ff3a5a"


# ------------------------------------------------------------------ 도우미
def _txt(k, body, loc, size, color, emit=0.0, extrude=0.02, offset=0.0):
    """Black Han Sans 글씨 (+y 를 봄). offset > 0 이면 글자 둘레를 그만큼 굵힘 (검정 테두리용)."""
    ob = G._text(k, body, loc, size, color, emit=emit, extrude=extrude)
    if offset:
        ob.data.offset = offset
    return ob


def _outlined(k, body, loc, size, color, emit, edge=INK, line=0.07, edge_emit=0.0):
    """두꺼운 검정 테두리 글씨: 굵힌 검정 글씨(뒤) + 색 글씨(앞, 0.08 앞)."""
    x, y, z = loc
    _txt(k, body, (x, y, z), size, edge, emit=edge_emit, extrude=0.025, offset=line)
    return _txt(k, body, (x, y + 0.08, z), size, color, emit=emit, extrude=0.025)


def _fill_cols(ratio):
    if ratio >= 0.6:
        return GREEN, GREEN_HI
    if ratio >= 0.3:
        return YELLOW, YELLOW_HI
    return RED, RED_HI


def _const(ob):
    _interp(ob, "CONSTANT")


# ================================================================== 머리 위 체력 막대
BAR_W, BAR_H = 4.0, 0.78


def _bar_body(k, ratio, label, gold=False):
    """판 가운데 원점, +y 를 봄. 앞면 층: 테두리 0.07 -> 홈 0.13 -> 채움 0.19 -> 채움 윗띠 0.25. 글씨는 막대 위 (z +0.78)."""
    W, H = BAR_W, BAR_H
    edge = GOLD_DK if gold else FRAME
    _plate(k, W, H, 0.14, edge, 0.0, 0.0, 0.0, r=0.3, rough=0.4, emit=1.6 if gold else 0.0)      # 굵은 테두리
    _plate(k, W - 0.26, H - 0.26, 0.1, "#5a3a0c" if gold else TRACK, 0.0, 0.08, 0.0, r=0.18, rough=0.6)  # 홈
    if ratio > 0.005:
        c, hi = (GOLD, GOLD_HI) if gold else _fill_cols(ratio)
        fw = max(0.36, (W - 0.42) * ratio)
        x0 = (W - 0.42) / 2                                                          # 앞에서 보면 왼쪽(+x)부터 참
        _plate(k, fw, H - 0.36, 0.1, c, x0 - fw / 2, 0.14, 0.0, r=min(0.1, fw / 2 - 0.01), rough=0.4,
               emit=4.0 if gold else 2.2)
        if fw > 0.34:                                                                 # 위쪽 밝은 띠 (굵게)
            _plate(k, fw - 0.16, 0.09, 0.06, hi, x0 - fw / 2, 0.22, 0.09, r=0.03, rough=0.4,
                   emit=5.0 if gold else 3.0)
    if label is not None:
        _outlined(k, label, (0.0, 0.1, H / 2 + 0.48), 0.66, GOLD_HI if gold else WHITE, 3.0 if gold else 2.4,
                  line=0.075)


def _infinity(k, loc, a=0.5, r=0.11, color=GOLD_HI, emit=4.0):
    """∞ (8자 곡선, 관). 검정 테두리 관이 뒤에 0.08."""
    x, y, z = loc

    def pts(yy):
        out = []
        for i in range(49):
            t = 2 * math.pi * i / 48
            d = 1 + math.sin(t) ** 2
            out.append((x + a * 1.25 * math.cos(t) / d, yy, z + a * 1.1 * math.sin(t) * math.cos(t) / d))
        return out
    _tube(k, pts(y), r + 0.07, INK, sides=10, rough=0.5, flat=0.4, up=(0, 1, 0))      # 납작한 검정 테두리 (y 두께 0.14)
    _tube(k, pts(y + 0.2), r, color, sides=10, rough=0.4, emit=emit)


def _sparkle(k, loc, R=0.32, ph=0, color=GOLD_HI, anim=True):
    """4갈래 별빛 (굵은 판). 24프레임 주기로 커졌다 작아짐."""
    def st(kk):
        _prism(kk, G._star_pts(0, 0, R, R * 0.3, n=4), 0.06, color, "xz", 0.0, emit=6.0)
    p = _pivot(k, "hp_spark", loc, st)
    if not anim:
        return p
    seq = []
    for j in range(5):
        f = 1 + ((ph + j * 6) % 24)
        s = (1.0, 0.45, 0.25, 0.45, 1.0)[j]
        seq.append((f, s))
    seq.sort()
    for f, s in seq:
        p.scale = (s, s, s)
        p.keyframe_insert("scale", frame=f)
    _interp(p, "BEZIER", cyc=True)
    return p


def _hp_inf(k):
    """다온 무한 체력: 금빛 가득 + 뒤에 밝은 금빛 후광 판 + 'HP ∞' + 네 귀퉁이 별빛 반짝."""
    _plate(k, BAR_W + 0.5, BAR_H + 0.5, 0.1, "#ffe07a", 0.0, -0.2, 0.0, r=0.5, rough=0.5, emit=2.2)  # 후광 판 (뒤)
    _bar_body(k, 1.0, None, gold=True)
    z = BAR_H / 2 + 0.5
    _plate(k, 3.3, 1.0, 0.08, "#ffe07a", 0.0, -0.27, z, r=0.42, rough=0.5, emit=2.2)              # 글씨 뒤 후광
    _outlined(k, "HP", (0.95, 0.1, z), 0.66, GOLD_HI, 3.0, line=0.075)
    _infinity(k, (-0.75, 0.1, z), a=0.6, r=0.11)
    for i, (sx, sz) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1))):
        _sparkle(k, (sx * (BAR_W / 2 + 0.1), 0.35, sz * (BAR_H / 2 + 0.1) + (0.5 if sz > 0 else 0.0)), 0.34, i * 6)


def _hp_drop(k, r0, r1, l0, l1, f0=1, f1=14):
    """체력 막대가 r0 -> r1 로 쭉 줄어듦 (f0 -> f1). 숫자는 가운데 프레임에 바뀜, 색도 같이 바뀜."""
    W, H = BAR_W, BAR_H
    _plate(k, W, H, 0.14, FRAME, 0.0, 0.0, 0.0, r=0.3, rough=0.4)
    _plate(k, W - 0.26, H - 0.26, 0.1, TRACK, 0.0, 0.08, 0.0, r=0.18, rough=0.6)
    x0 = (W - 0.42) / 2
    fw0 = (W - 0.42)
    fm = (f0 + f1) // 2
    for col, hi, on in ((_fill_cols(r0)[0], _fill_cols(r0)[1], "a"), (_fill_cols(r1)[0], _fill_cols(r1)[1], "b")):
        def fill(kk, col=col, hi=hi):
            _plate(kk, fw0, H - 0.36, 0.1, col, -fw0 / 2, 0.0, 0.0, r=0.1, rough=0.4, emit=2.2)
            _plate(kk, fw0 - 0.16, 0.09, 0.06, hi, -fw0 / 2, 0.08, 0.09, r=0.03, rough=0.4, emit=3.0)
        p = _pivot(k, "hp_fill_" + on, (x0, 0.14, 0.0), fill)                      # 원점 = 막대 왼쪽 끝 (+x)
        sa, sb = max(r0, 0.001), max(r1, 0.001)
        if on == "a":
            _keys(p, "scale", [(f0, (sa, 1, 1)), (fm, ((sa + sb) / 2, 1, 1))], "LINEAR")
            p.scale = (0, 0, 0)
            p.keyframe_insert("scale", frame=fm + 1)
        else:
            p.scale = (0, 0, 0)
            p.keyframe_insert("scale", frame=f0)
            p.scale = ((sa + sb) / 2, 1, 1)
            p.keyframe_insert("scale", frame=fm + 1)
            p.scale = (sb, 1, 1)
            p.keyframe_insert("scale", frame=f1)
        if on == "b" and r1 <= 0.005:
            p.scale = (0, 0, 0)
            p.keyframe_insert("scale", frame=f1 + 1)
        for fc in _fcurves(p):                                  # 나타남/사라짐은 계단(CONSTANT), 줄어듦은 직선
            pts = list(fc.keyframe_points)
            for i, kp in enumerate(pts):
                kp.interpolation = "LINEAR"
                nxt = pts[i + 1] if i + 1 < len(pts) else None
                if nxt is not None and (abs(nxt.co.y) < 1e-6 or abs(kp.co.y) < 1e-6):
                    kp.interpolation = "CONSTANT"
    z = H / 2 + 0.48
    for lab, on in ((l0, "a"), (l1, "b")):
        p = _pivot(k, "hp_label_" + on, (0, 0, z), lambda kk, lab=lab: _outlined(kk, lab, (0, 0.1, 0), 0.66, WHITE,
                                                                                    2.4, line=0.075))
        if on == "a":
            _keys(p, "scale", [(f0, (1, 1, 1)), (fm + 1, (0, 0, 0))], "CONSTANT")
        else:
            _keys(p, "scale", [(f0, (0, 0, 0)), (fm + 1, (1, 1, 1))], "CONSTANT")


def _hp_shatter(k, ratio, label, seed=20):
    """막대 깨짐: 1~2 그대로 (2에 살짝 부풂), 3에 막대가 사라지고 흰 번쩍 + 유리 조각 30개가 사방으로 튀며 떨어지고
    작아져 30프레임에 사라짐. 조각은 불투명 발광 (유리빛·채움색·흰색) + 어두운 테 조각."""
    body = _pivot(k, "hp_bar_body", (0, 0, 0), lambda kk: _bar_body(kk, ratio, label))
    _keys(body, "scale", [(1, (1, 1, 1)), (2, (1.08, 1.08, 1.08))], "LINEAR")
    body.scale = (0, 0, 0)
    body.keyframe_insert("scale", frame=3)
    for fc in _fcurves(body):
        fc.keyframe_points[-2].interpolation = "CONSTANT"
    rnd = random.Random(seed)
    fc_col = _fill_cols(max(ratio, 0.01))[0] if ratio > 0.005 else RED
    cols = [(GLASS, 3.0), (GLASS, 3.0), (WHITE, 3.5), (fc_col, 3.0), ("#2a2c36", 0.0)]
    for i in range(30):
        x0 = rnd.uniform(-BAR_W / 2, BAR_W / 2)
        z0 = rnd.uniform(-BAR_H / 2, BAR_H / 2 + (0.9 if i % 4 == 0 else 0.0))
        col, em = cols[i % len(cols)]
        s = rnd.uniform(0.22, 0.42)
        tri = [(rnd.uniform(-1, -0.3) * s, rnd.uniform(-1, 0) * s), (rnd.uniform(0.3, 1) * s, rnd.uniform(-1, 0.2) * s),
               (rnd.uniform(-0.4, 0.4) * s, rnd.uniform(0.6, 1.2) * s)]
        p = _pivot(k, "hp_shard_%02d" % i, (x0, 0.15 + (i % 3) * 0.05, z0),
                   lambda kk, tri=tri, col=col, em=em: _prism(kk, tri, 0.08, col, "xz", 0.0, emit=em))
        vx = x0 * 1.6 + rnd.uniform(-1.2, 1.2)
        vy = rnd.uniform(0.5, 2.5)
        vz = rnd.uniform(1.0, 3.2)
        seq = []
        for j, f in enumerate((3, 8, 14, 21, 30)):
            t = (f - 3) / 27.0
            seq.append((f, (x0 + vx * t * 1.6, 0.15 + vy * t * 1.6, z0 + vz * t * 1.4 - 4.2 * t * t)))
        p.scale = (0, 0, 0)
        p.keyframe_insert("scale", frame=2)
        _keys(p, "location", seq, "LINEAR")
        _keys(p, "scale", [(3, (1, 1, 1)), (18, (0.85, 0.85, 0.85)), (30, (0, 0, 0))], "LINEAR")
        _keys(p, "rotation_euler", [(3, (0, 0, 0)), (30, (rnd.uniform(-400, 400), rnd.uniform(-400, 400),
                                                          rnd.uniform(-200, 200)))], "LINEAR", deg=True)
        for fc in _fcurves(p):
            if fc.data_path == "scale":
                fc.keyframe_points[0].interpolation = "CONSTANT"

    def flash(kk):
        _plate(kk, BAR_W + 0.4, BAR_H + 0.4, 0.08, "#fffbe8", 0.0, 0.0, 0.0, r=0.5, emit=10.0)
    fp = _pivot(k, "hp_shatter_flash", (0, 0.42, 0), flash)
    _keys(fp, "scale", [(1, (0, 0, 0)), (2, (0, 0, 0)), (3, (1.0, 1, 1.0)), (5, (1.25, 1, 1.6)), (8, (0, 0, 0))],
          "LINEAR")
    for fc in _fcurves(fp):
        fc.keyframe_points[0].interpolation = "CONSTANT"
        fc.keyframe_points[1].interpolation = "CONSTANT"


def hp_bar(k):
    """머리 위 체력 막대 (초록 가득 'HP 100')."""
    _bar_body(k, 1.0, "HP 100")


def hp_bar_inf(k):
    """다온 무한 체력: 금빛 가득 'HP ∞', 빛남 (후광 판 + 귀퉁이 별빛 24프레임 반짝)."""
    _hp_inf(k)


def hp_bar_shatter(k):
    """체력 막대 깨짐 ('HP 0' 빈 막대): 3프레임에 유리처럼 깨져 조각이 튐, 30프레임에 다 사라짐."""
    _hp_shatter(k, 0.0, "HP 0")


def hp_bar_drop_eun(k):
    """은결 체력 9999 -> 10 쭉 줄어듦 (1 -> 14프레임, 8프레임에 숫자·색 바뀜)."""
    _hp_drop(k, 1.0, 0.04, "HP 9999", "HP 10")


def hp_bar_drop(k):
    """아이 체력 80 -> 0 쭉 줄어듦 (1 -> 14프레임)."""
    _hp_drop(k, 0.8, 0.0, "HP 80", "HP 0")


# ================================================================== 데미지 숫자
def _dmg(k, text, color=RED, size=1.0, emit=3.5, edge=INK):
    """빨간 굵은 숫자가 원점(머리 위)에서 튀어 올랐다 사라짐: 1 작음 -> 3 크게 튐 -> 6 자리 잡음 -> 18 천천히 오름 -> 24 사라짐."""
    p = _pivot(k, "dmg_num", (0, 0, 0), lambda kk: _outlined(kk, text, (0, 0, 0), size, color, emit, edge=edge,
                                                             line=0.07 * size + 0.02))
    _keys(p, "location", [(1, (0, 0, 0.0)), (3, (0.15, 0.2, 0.75)), (6, (0.2, 0.2, 1.0)), (18, (0.25, 0.2, 1.5)),
                          (24, (0.3, 0.2, 1.75))], "BEZIER")
    _keys(p, "scale", [(1, (0.25, 0.25, 0.25)), (3, (1.3, 1.3, 1.3)), (6, (1, 1, 1)), (18, (1, 1, 1)),
                       (24, (0, 0, 0))], "BEZIER")
    _keys(p, "rotation_euler", [(1, (0, 8, 0)), (3, (0, -4, 0)), (6, (0, 0, 0))], "BEZIER", deg=True)


def dmg_pop(k):
    """데미지 숫자 '-10' (빨강, 두꺼운 검정 테두리)."""
    _dmg(k, "-10")


def dmg_zero(k):
    """데미지 무효: 흰 금빛 '0' + 아래 'NO DAMAGE' (금빛 테두리). 튀어 올랐다 사라짐."""
    p = _pivot(k, "dmg_num", (0, 0, 0), lambda kk: (
        _outlined(kk, "0", (0, 0, 0.35), 1.3, "#fffbe6", 4.0, edge=GOLD_DK, line=0.11, edge_emit=1.5),
        _outlined(kk, "NO DAMAGE", (0, 0, -0.6), 0.5, GOLD_HI, 3.5, edge=INK, line=0.06)))
    _keys(p, "location", [(1, (0, 0, 0.0)), (3, (0, 0.2, 0.75)), (6, (0, 0.2, 1.0)), (18, (0, 0.2, 1.4)),
                          (24, (0, 0.2, 1.6))], "BEZIER")
    _keys(p, "scale", [(1, (0.25, 0.25, 0.25)), (3, (1.3, 1.3, 1.3)), (6, (1, 1, 1)), (18, (1, 1, 1)),
                       (24, (0, 0, 0))], "BEZIER")


# ================================================================== 학교 소품
def _paper(k, zero=False):
    """시험지 (폭 1.4 높이 1.9, 두께 0.04, 아래 가운데 원점, 앞면 +y): 위 제목칸·이름칸, 문제 줄 5개 (굵은 회색 막대),
    오른쪽 위 점수 칸. zero: 빨간 큰 '0' + 둥근 동그라미 (점수 칸), 문제마다 빨간 굵은 빗금."""
    W, H = 1.4, 1.9
    k.box((W, 0.04, H), (0, 0, H / 2), PAPER, rough=0.85, bevel=0.0)
    fy = 0.02 + 0.04                                             # 종이 앞면 0.02 -> 요소 앞면 0.06 이상
    k.box((0.7, 0.03, 0.14), (0.22, fy, H - 0.22), "#4a5060", rough=0.7, bevel=0.0)           # 제목 줄
    k.box((0.5, 0.03, 0.1), (0.32, fy, H - 0.45), GRAYBAR, rough=0.7, bevel=0.0)              # 이름 줄
    for i in range(5):
        z = H - 0.8 - i * 0.24
        k.box((0.12, 0.03, 0.12), (0.52, fy, z), "#4a5060", rough=0.7, bevel=0.0)            # 문제 번호 칸
        k.box((0.78 - (i % 2) * 0.18, 0.03, 0.09), (0.02 + (i % 2) * 0.09, fy, z), GRAYBAR, rough=0.7, bevel=0.0)
    sx, sz = -0.38, H - 0.33                                     # 점수 칸 (앞에서 보면 오른쪽 위)
    if zero:
        k.torus(0.26, 0.045, (sx, fy + 0.04, sz), PEN, rot=(90, 0, 0), seg=28, ring=8, rough=0.5, emit=0.6)
        _txt(k, "0", (sx, fy + 0.02, sz - 0.01), 0.42, PEN, emit=0.6, extrude=0.015)
        for i in range(5):
            z = H - 0.8 - i * 0.24
            _tube(k, [(0.48 - 0.0, fy + 0.06, z - 0.09), (0.66, fy + 0.06, z + 0.1)], 0.03, PEN, sides=6, emit=0.6)
    else:
        k.box((0.5, 0.03, 0.4), (sx, fy - 0.0, sz), "#d9d2bf", rough=0.8, bevel=0.0)


def test_paper(k):
    """시험지 (손에 드는 크기, 앞면 +y, 아래 가운데 원점)."""
    _paper(k)


def test_paper_zero(k):
    """빨간 0점 동그라미 시험지 (손에 드는 크기)."""
    _paper(k, zero=True)


def pencil(k):
    """연필 (+y 로 뻗음, 길이 1.7, 원점 = 가운데): 노란 육각 몸통, 깎은 나무 끝 + 검은 심, 은빛 띠 + 분홍 지우개."""
    k.cyl(0.1, 1.2, (0, 0.0, 0.1), "#ffcc2e", rot=(90, 0, 30), sides=6, rough=0.55, bevel=0.0)
    k.cyl(0.099, 0.3, (0, 0.75, 0.1), "#e8c08a", rot=(-90, 0, 30), r2=0.03, sides=6, rough=0.8, bevel=0.0)   # 깎은 나무
    k.cyl(0.031, 0.1, (0, 0.94, 0.1), "#2b2b30", rot=(-90, 0, 0), r2=0.0, sides=8, rough=0.5, bevel=0.0)    # 심
    k.cyl(0.108, 0.16, (0, -0.66, 0.1), "#b8bec8", rot=(90, 0, 0), sides=16, rough=0.3, bevel=0.0)          # 은빛 띠
    k.cyl(0.098, 0.2, (0, -0.84, 0.1), "#ff8fa8", rot=(90, 0, 0), sides=16, rough=0.7, bevel=0.03)          # 지우개


def desk_set(k):
    """학생 책상 + 의자 (세트와 같은 크기): 책상 윗면 z 2.3 (3.0 x 2.0), 원점 = 책상 가운데 바닥.
    의자는 +y 1.4, 앉는 면 z 1.55, 등받이는 +y 쪽."""
    k.box((3.0, 2.0, 0.18), (0, 0, 2.21), WOOD, rough=0.6, bevel=0.06)                 # 윗판
    k.box((2.6, 1.5, 0.12), (0, -0.15, 1.6), METAL_DK, rough=0.5, bevel=0.03)           # 책 넣는 칸 바닥
    k.box((2.6, 0.1, 0.48), (0, -0.88, 1.88), METAL_DK, rough=0.5, bevel=0.03)          # 칸 뒤판
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box((0.16, 0.16, 2.1), (sx * 1.32, sy * 0.82, 1.05), METAL, rough=0.4, bevel=0.04)
    # 의자
    cy = 1.4
    k.box((1.6, 1.5, 0.16), (0, cy, 1.47), WOOD, rough=0.6, bevel=0.05)                 # 앉는 판 (윗면 1.55)
    k.box((1.5, 0.14, 1.0), (0, cy + 0.78, 2.35), WOOD, rough=0.6, bevel=0.05)          # 등받이
    for sx in (-1, 1):
        k.box((0.13, 0.13, 2.3), (sx * 0.66, cy + 0.72, 1.15), METAL, rough=0.4, bevel=0.03)   # 뒷다리+등 기둥
        k.box((0.13, 0.13, 1.39), (sx * 0.66, cy - 0.62, 0.695), METAL, rough=0.4, bevel=0.03)  # 앞다리


def _chalk(k, text, size=1.5, under=True):
    """칠판 분필 글씨 (원점 = 칠판 면, 글씨 가운데 높이 z 0). 글씨는 칠판 앞 0.05~0.09, 아래 굵은 밑줄."""
    _txt(k, text, (0, 0.07, 0.0), size, CHALK, emit=0.35, extrude=0.02)
    if under:
        n = len(text)
        w = n * size * 0.48
        _tube(k, [(w / 2, 0.07, -size * 0.62), (0.0, 0.07, -size * 0.66), (-w / 2, 0.07, -size * 0.6)], 0.07, CHALK,
              sides=8, rough=0.9, emit=0.35)


def chalk_quiz(k):
    """칠판 글씨 '쪽지 시험' (칠판 면에 붙임, 원점 = 글씨 가운데 칠판 면)."""
    _chalk(k, "쪽지 시험")


def chalk_final(k):
    """칠판 글씨 '기말고사'."""
    _chalk(k, "기말고사")


def chalk_text(k):
    """chalk_quiz 와 같음 ('쪽지 시험')."""
    _chalk(k, "쪽지 시험")


def test_stack(k):
    """쌓인 시험지 더미 (폭 약 3.6, 높이 약 2.6): 끈으로 묶은 묶음 3개 + 위에 흩어진 낱장. 각 장은 서로 다른 각도라 면이 겹치지 않음."""
    rnd = random.Random(31)
    spots = [(-0.8, 0.0, 0.0, 1.1, 6), (0.85, 0.2, 0.0, 0.9, -9), (0.0, -0.1, 1.1, 0.8, 14)]
    for i, (x, y, z0, h, yaw) in enumerate(spots):
        def bundle(kk, h=h, i=i):
            kk.box((1.5, 2.0, h), (0, 0, h / 2), (PAPER, PAPER2, PAPER)[i], rough=0.85, bevel=0.04)
            kk.box((1.58, 0.28, h + 0.08), (0, 0.35, h / 2), "#c0392b", rough=0.6, bevel=0.02)     # 끈 띠 (묶음 밖 0.04)
            kk.box((0.28, 2.12, h + 0.2), (0.2, 0, h / 2), "#c0392b", rough=0.6, bevel=0.02)     # 띠끼리 위아래 0.06 차이
        _group(k, bundle, (x, y, z0 + (0.0 if z0 == 0 else 0.0)), rot=(0, 0, yaw))
    for j in range(4):                                                           # 위 낱장 (각도·높이 다름)
        z = 1.94 + j * 0.06
        k.box((1.45, 1.95, 0.03), (rnd.uniform(-0.3, 0.3), rnd.uniform(-0.2, 0.2), z), (PAPER, PAPER2)[j % 2],
              rot=(rnd.uniform(-3, 3), rnd.uniform(-3, 3), 20 + j * 17), rough=0.85, bevel=0.0)


def gold_badge(k):
    """은결 1등 배지 (지름 0.5, 원점 = 배지 뒷면 가운데, 앞 +y): 금빛 둥근 방패 판 + 굵은 테 + '1'."""
    pts = []
    for i in range(25):
        a = math.radians(180 * i / 24)
        pts.append((0.24 * math.cos(a), 0.06 + 0.2 * math.sin(a)))
    pts += [(-0.24, -0.04), (0.0, -0.3), (0.24, -0.04)]
    pts = pts[:25] + [(-0.24, -0.02), (-0.12, -0.2), (0.0, -0.28), (0.12, -0.2), (0.24, -0.02)]
    _prism(k, pts, 0.08, GOLD_DK, "xz", 0.04, rough=0.3, emit=1.0)
    inner = [(x * 0.78, z * 0.78 + 0.0) for x, z in pts]
    _prism(k, inner, 0.06, GOLD, "xz", 0.11, rough=0.3, emit=2.5)
    _txt(k, "1", (0, 0.17, -0.02), 0.32, "#fff6c8", emit=3.0, extrude=0.015)


# ================================================================== 낙제 괴물
def _panel_pts(rnd, s):
    """구겨진 종이 판 모양 (불규칙 5~6각형)."""
    n = rnd.choice((5, 6))
    out = []
    for i in range(n):
        a = 2 * math.pi * (i + rnd.uniform(-0.25, 0.25)) / n
        r = s * rnd.uniform(0.7, 1.05)
        out.append((r * math.cos(a), r * math.sin(a) * rnd.uniform(0.75, 1.0)))
    return out


def _paper_panel(k, loc, rot, s, rnd, mark=None):
    """종이 판 하나 (두께 0.14) + 무늬 (회색 문제 줄 / 빨간 X / 빨간 동그라미). 무늬는 판 앞 0.07 띄움."""
    col = rnd.choice((PAPER, PAPER2, PAPER, PAPER3))
    pts = _panel_pts(rnd, s)

    def fn(kk):
        _prism(kk, pts, 0.14, col, "xz", 0.0, rough=0.85)
        fy = 0.07 + 0.07
        if mark == "lines":
            for i in range(3):
                kk.box((s * 0.9 - i * 0.2 * s, 0.05, s * 0.12), (0.0, fy, s * (0.35 - i * 0.3)), GRAYBAR, rough=0.7,
                       bevel=0.0)
        elif mark == "x":
            d = s * 0.42
            _tube(kk, [(-d, fy + 0.02, -d), (d, fy + 0.02, d)], s * 0.08, PEN, sides=8, emit=0.8)
            _tube(kk, [(-d, fy + 0.06, d), (d, fy + 0.06, -d)], s * 0.08, PEN, sides=8, emit=0.8)
        elif mark == "o":
            kk.torus(s * 0.45, s * 0.07, (0, fy + 0.02, 0), PEN, rot=(90, 0, 0), seg=24, ring=8, emit=0.8)
    _group(k, fn, loc, rot)


def _surface_panels(k, center, radii, n, seed, s=(1.0, 1.8), marks=0.4, front_bias=0.3):
    """타원체 겉에 종이 판을 비스듬히 꽂음 (판이 몸에 박혀 반쯤 나옴: 서로 다른 각도라 면 겹침 없음)."""
    rnd = random.Random(seed)
    cx, cy, cz = center
    for i in range(n):
        u = rnd.uniform(0, 2 * math.pi)
        v = rnd.uniform(-0.9, 1.1)
        nx, ny, nz = math.cos(u) * math.cos(v), math.sin(u) * math.cos(v), math.sin(v)
        if rnd.random() < front_bias:
            ny = abs(ny)
        p = (cx + nx * radii[0] * 1.0, cy + ny * radii[1] * 1.0, cz + nz * radii[2] * 1.0)
        # 판의 앞(+y 지역축)이 바깥을 보게 + 비틀기
        yaw = math.degrees(math.atan2(-nx, ny))
        pitch = math.degrees(math.asin(max(-1, min(1, nz))))
        rot = (pitch + rnd.uniform(-25, 25), rnd.uniform(-35, 35), yaw + rnd.uniform(-20, 20))
        mk = None
        if rnd.random() < marks:
            mk = rnd.choice(("lines", "lines", "x", "o"))
        _paper_panel(k, p, rot, rnd.uniform(*s), rnd, mk)


def _claw(k, base, d, L=2.7):
    """빨간 펜 손톱: 빨간 몸통 + 흰 띠 + 짙은 빨강 뾰족 끝 (base 에서 d 방향으로 L)."""
    import mathutils
    D = mathutils.Vector(d).normalized()
    B = mathutils.Vector(base)
    p1 = B + D * (L * 0.68)
    p2 = B + D * L
    G._seg(k, tuple(B), tuple(p1), 0.24, 0.22, PEN, rough=0.35, emit=0.4, sides=14)
    G._seg(k, tuple(B + D * (L * 0.18)), tuple(B + D * (L * 0.3)), 0.255, 0.255, "#f6f1e6", rough=0.5, sides=14)
    G._seg(k, tuple(p1), tuple(p2), 0.22, 0.0, PEN_DK, rough=0.3, emit=0.5, sides=14)
    k.sphere(0.27, tuple(B), PEN_DK, rough=0.4)                                        # 손에 박힌 뒤끝


def _arm(k, sx, seed):
    """팔 (원점 = 어깨): 구겨진 종이 덩어리 마디 4개 -> 손 -> 빨간 펜 손톱 5개 (아래·앞으로 부채꼴)."""
    rnd = random.Random(seed)
    path = [(0, 0, 0), (sx * 0.4, 0.2, -2.0), (sx * 0.7, 0.5, -4.0), (sx * 0.85, 0.8, -5.8)]
    rr = [1.75, 1.35, 1.25, 1.15]
    for i, (p, r) in enumerate(zip(path, rr)):
        _rock(k, r, p, (PAPER2, PAPER, PAPER3, PAPER)[i], seed + i, squash=(1.0, 0.95, 1.15), rough=0.85, sub=1)
    _surface_panels(k, (sx * 0.5, 0.4, -3.0), (1.2, 1.2, 3.0), 10, seed + 50, s=(0.9, 1.5), marks=0.4)
    hand = (sx * 0.95, 1.0, -7.0)
    _rock(k, 1.35, hand, PAPER2, seed + 9, squash=(1.15, 1.0, 0.9), rough=0.85, sub=1)
    for j in range(5):
        a = (j - 2) * 0.32
        base = (hand[0] + math.sin(a) * 0.9, hand[1] + 0.55, hand[2] - 0.75)
        d = (math.sin(a) * 0.55, 0.55, -1.0)
        _claw(k, base, d, 2.6 + (0.35 if j == 2 else 0.0) - abs(j - 2) * 0.15)


ARM_POSE = {  # (앞으로 듦, 바깥으로 벌림) 도
    "idle": ((14, 12), (14, 12)),
    "roar": ((35, 55), (35, 55)),
    "tired": ((6, 4), (6, 4)),
}


def _arm_rot(fwd, out, sx):
    return (fwd, -out * sx, 0)


def _beast(k, pose="idle"):
    """낙제 괴물 몸 (키 약 16, +y 를 봄, 원점 = 바닥 가운데). 빈 물체: beast_root (전체), beast_upper (허리 위),
    beast_head, beast_jaw, beast_arm_L (+x, 앞에서 보면 화면 왼쪽), beast_arm_R, beast_eyes."""
    def whole(kw):
        # 아래 덩어리 (바닥을 뚫고 박힘: 바닥과 같은 높이 평면 없음)
        _rock(kw, 3.6, (0, 0, 1.3), PAPER3, 1, squash=(1.3, 1.05, 0.62), sub=2)
        for i in range(6):
            a = math.radians(i * 60 + 15)
            _rock(kw, 1.7, (math.cos(a) * 3.6, math.sin(a) * 3.0, 0.5), (PAPER2, PAPER)[i % 2], 10 + i,
                  squash=(1.2, 1.0, 0.7), sub=1)
        _surface_panels(kw, (0, 0, 1.6), (4.4, 3.6, 2.0), 22, 101, s=(1.5, 2.4), marks=0.35)

        def upper(ku):
            # 허리 (z 0 = 세계 z 4)
            _rock(ku, 3.4, (0, 0, 2.2), PAPER2, 2, squash=(1.05, 0.85, 1.15), sub=2)
            _rock(ku, 3.0, (0, 0.5, 4.8), PAPER, 3, squash=(1.25, 0.82, 0.9), sub=2)
            for sx in (-1, 1):
                _rock(ku, 1.9, (sx * 3.7, 0.0, 5.6), PAPER2, 4 + sx, squash=(1.0, 0.95, 0.9), sub=1)
            _surface_panels(ku, (0, 0.2, 3.6), (3.6, 2.8, 3.6), 44, 202, s=(1.5, 2.6), marks=0.55, front_bias=0.6)
            # 가슴 한가운데 큰 빨간 동그라미 친 종이 (낙제 표시)
            _paper_panel(ku, (0, 2.85, 4.4), (8, 0, 4), 1.9, random.Random(9), "o")

            def head(kh):
                _rock(kh, 2.4, (0, 0, 1.9), PAPER, 5, squash=(1.08, 0.95, 0.92), sub=2)
                _surface_panels(kh, (0, -0.4, 2.5), (2.4, 1.9, 2.1), 16, 303, s=(1.0, 1.7), marks=0.3,
                                front_bias=0.0)

                def eyes(ke):
                    for sx in (-1, 1):
                        ke.sphere(0.62, (sx * 0.95, 1.85, 2.35), MOUTH, scale=(1.0, 0.5, 1.0), rough=0.8)   # 눈 홈
                        ke.torus(0.56, 0.17, (sx * 0.95, 2.17, 2.35), EYE, rot=(90, 0, 0), seg=28, ring=8,
                                 emit=6.0)                                                            # 빨간 동그라미
                        ke.sphere(0.2, (sx * 0.95, 2.1, 2.35), "#ff6a50", scale=(1, 0.6, 1), emit=7.0)  # 눈동자
                ep = _pivot(kh, "beast_eyes", (0, 0, 0), eyes)
                ep.name = "beast_eyes"
                # 입: 어두운 틈 + 위 찢어진 종이 이빨
                kh.sphere(1.0, (0, 1.72, 0.95), MOUTH, scale=(1.35, 0.55, 0.42), rough=0.9)
                for i in range(5):
                    x = (i - 2) * 0.42
                    _prism(kh, [(x - 0.2, 1.3), (x + 0.2, 1.3), (x + 0.02 * (i - 2), 0.92 + 0.05 * (i % 2))], 0.12,
                           PAPER, "xz", 2.05 + 0.02 * (i % 2), rough=0.85)

                def jaw(kj):
                    _rock(kj, 1.05, (0, 0.55, -0.35), PAPER2, 6, squash=(1.45, 0.85, 0.55), sub=1)
                    for i in range(4):
                        x = (i - 1.5) * 0.45
                        _prism(kj, [(x - 0.18, -0.12), (x + 0.18, -0.12), (x, 0.24 + 0.04 * (i % 2))], 0.12,
                               PAPER, "xz", 1.08 + 0.02 * (i % 2), rough=0.85)
                jrot = {"roar": (-24, 0, 0)}.get(pose, (0, 0, 0))
                _pivot(kh, "beast_jaw", (0, 0.9, 0.75), jaw, rot=jrot)
            hrot = {"roar": (16, 0, 0), "tired": (-22, 0, 8)}.get(pose, (0, 0, 0))
            _pivot(ku, "beast_head", (0, 0.4, 7.0), head, rot=hrot)
            (fl, ol), (fr, orr) = ARM_POSE.get(pose, ARM_POSE["idle"])
            _pivot(ku, "beast_arm_L", (3.9, 0.0, 5.7), lambda ka: _arm(ka, 1, 400), rot=_arm_rot(fl, ol, 1))
            _pivot(ku, "beast_arm_R", (-3.9, 0.0, 5.7), lambda ka: _arm(ka, -1, 500), rot=_arm_rot(fr, orr, -1))
        urot = {"tired": (-14, 0, 0)}.get(pose, (0, 0, 0))
        _pivot(kw, "beast_upper", (0, 0, 4.0), upper, rot=urot)
    return _pivot(k, "beast_root", (0, 0, 0), whole)


def _ob(name):
    import bpy
    return bpy.data.objects[name]


def _find(root, name):
    for o in root.children_recursive:
        if o.name == name or o.name.startswith(name + "."):
            return o
    return None


def fail_beast(k):
    """낙제 괴물 (키 약 16, +y 를 봄): 구겨진 시험지 덩어리 몸, 빨간 펜 손톱 5개씩, 빨간 동그라미 눈.
    48프레임 주기로 천천히 숨 쉼 (beast_upper 오르내림, 고개 살짝 흔들림). 빈 물체 beast_arm_L/R, beast_head, beast_jaw."""
    root = _beast(k, "idle")
    up, hd = _find(root, "beast_upper"), _find(root, "beast_head")
    _keys(up, "location", [(1, (0, 0, 4.0)), (25, (0, 0, 4.18)), (49, (0, 0, 4.0))], "BEZIER", cyc=True)
    _keys(hd, "rotation_euler", [(1, (0, 0, -3)), (25, (2, 0, 3)), (49, (0, 0, -3))], "BEZIER", cyc=True, deg=True)


def fail_beast_still(k):
    """낙제 괴물 (움직임 없음)."""
    _beast(k, "idle")


def fail_beast_roar(k):
    """낙제 괴물 포효 자세 (고개 들고 입 벌림, 두 팔 벌림). 키프레임 없음."""
    _beast(k, "roar")


def fail_beast_swipe(k):
    """손톱 휘두름: 1 서 있음 -> 9 오른팔(beast_arm_R, 앞에서 보면 화면 오른쪽)을 높이 들어 뒤로 젖힘 ->
    14 앞으로 내리그음 (가장 빠름, claw_slash 를 12~13 에 맞추면 됨) -> 19 끝까지 휘두름 -> 34 제자리."""
    root = _beast(k, "idle")
    arm, up, hd = _find(root, "beast_arm_R"), _find(root, "beast_upper"), _find(root, "beast_head")
    (fr, orr) = ARM_POSE["idle"][1]
    _keys(arm, "rotation_euler", [(1, _arm_rot(fr, orr, -1)), (9, (155, -25, -15)), (14, (70, 15, 20)),
                                   (19, (25, 40, 20)), (34, _arm_rot(fr, orr, -1))], "BEZIER", deg=True)
    _keys(up, "rotation_euler", [(1, (0, 0, 0)), (9, (-6, 0, -14)), (14, (10, 0, 12)), (19, (8, 0, 16)),
                                  (34, (0, 0, 0))], "BEZIER", deg=True)
    _keys(hd, "rotation_euler", [(1, (0, 0, 0)), (9, (6, 0, -8)), (14, (-8, 0, 6)), (34, (0, 0, 0))], "BEZIER",
          deg=True)


def fail_beast_rise(k):
    """지하 바닥에서 솟아오름: 1 바닥 밑 (z -17) -> 40 다 솟음 (살짝 넘침 44, 50 자리) + 떨림, 두 팔이 펼쳐지고
    눈(beast_eyes)이 38->46 에 켜짐 (크기 0->1). 세트 바닥이 아랫부분을 가림."""
    root = _beast(k, "idle")
    seq = [(1, (0, 0, -17.0))]
    for f, z in ((8, -14.2), (16, -10.5), (24, -6.4), (32, -2.6), (40, 0.4), (44, 0.55), (50, 0.0)):
        jx = 0.18 * math.sin(f * 1.7) if f < 40 else 0.0
        seq.append((f, (jx, 0, z)))
    _keys(root, "location", seq, "BEZIER")
    for nm, sx in (("beast_arm_L", 1), ("beast_arm_R", -1)):
        a = _find(root, nm)
        fwd, out = ARM_POSE["idle"][0]
        _keys(a, "rotation_euler", [(1, _arm_rot(5, 0, sx)), (36, _arm_rot(10, 5, sx)), (46, _arm_rot(30, 60, sx)),
                                     (60, _arm_rot(fwd, out, sx))], "BEZIER", deg=True)
    e = _find(root, "beast_eyes")
    _keys(e, "scale", [(1, (0, 0, 0)), (38, (0, 0, 0)), (42, (1.2, 1.2, 1.2)), (46, (1, 1, 1))], "LINEAR")
    for fc in _fcurves(e):
        fc.keyframe_points[0].interpolation = "CONSTANT"
    hd = _find(root, "beast_head")
    _keys(hd, "rotation_euler", [(1, (-25, 0, 0)), (36, (-20, 0, 0)), (46, (14, 0, 0)), (58, (0, 0, 0))], "BEZIER",
          deg=True)


SMALL = 2.5 / 16.0


def fail_beast_shrink(k):
    """쪼그라듦: 1 키 16 -> 60 키 약 2.5 (몇 번 움찔하며 단계적으로 작아짐), 고개·상체가 축 처짐.
    끝 모습 = fail_beast_small."""
    root = _beast(k, "idle")
    seq = [(1, 1.0), (10, 0.8), (14, 0.85), (24, 0.56), (28, 0.6), (40, 0.32), (44, 0.35), (56, SMALL * 0.96),
           (60, SMALL)]
    _keys(root, "scale", [(f, (s, s, s)) for f, s in seq], "BEZIER")
    up, hd = _find(root, "beast_upper"), _find(root, "beast_head")
    _keys(up, "rotation_euler", [(1, (0, 0, 0)), (40, (-8, 0, 0)), (60, (-14, 0, 0))], "BEZIER", deg=True)
    _keys(hd, "rotation_euler", [(1, (0, 0, 0)), (20, (10, 0, -6)), (60, (-22, 0, 8))], "BEZIER", deg=True)
    for nm, sx in (("beast_arm_L", 1), ("beast_arm_R", -1)):
        a = _find(root, nm)
        f0, o0 = ARM_POSE["idle"][0]
        f1, o1 = ARM_POSE["tired"][0]
        _keys(a, "rotation_euler", [(1, _arm_rot(f0, o0, sx)), (60, _arm_rot(f1, o1, sx))], "BEZIER", deg=True)


def fail_beast_small(k):
    """다 쪼그라든 괴물 (fail_beast_shrink 끝 모습 그대로, 키 약 2.5, 키프레임 없음)."""
    root = _beast(k, "tired")
    root.scale = (SMALL, SMALL, SMALL)


def crumpled_paper(k):
    """마지막 구겨진 종이 한 장 (지름 0.6, 원점 = 바닥, 바닥에 살짝 박힘): 각진 구김 공 + 빨간 0 동그라미 자국 조각."""
    _rock(k, 0.3, (0, 0, 0.26), PAPER, 77, squash=(1.1, 1.0, 0.85), rough=0.85, sub=2)
    _rock(k, 0.17, (0.12, 0.14, 0.38), PAPER2, 78, squash=(1.0, 1.0, 0.8), rough=0.85, sub=1)
    arc = []
    for i in range(9):                                                   # 빨간 펜 자국 (공 겉면을 따라 휜 굵은 획)
        a = math.radians(-70 + 140 * i / 8)
        arc.append((-0.04 + 0.12 * math.sin(a), 0.26 * math.cos(a * 0.3) + 0.03, 0.3 + 0.1 * math.cos(a)))
    _tube(k, arc, 0.03, PEN, sides=8, emit=0.5)


# ================================================================== 빛
def _wisp(k, L=10.0, n=24, seed=41):
    """어두운 빛 덩어리 n 개가 원점에서 +y 로 L 흘러감 (48프레임 반복, 꾸불꾸불, 나올 때·끝날 때 크기 0)."""
    P = 48
    rnd = random.Random(seed)
    for i in range(n):
        ph = i * P / float(n)
        s0 = rnd.uniform(0.6, 1.1)
        wx, wz = rnd.uniform(0.4, 0.9), rnd.uniform(0.3, 0.7)
        pp = rnd.uniform(0, 6.28)

        def blob(kk, s0=s0, i=i):
            _rock(kk, 0.5 * s0, (0, 0, 0), WISP, 900 + i, squash=(1.0, 1.25, 0.9), rough=0.6, emit=1.2, sub=1)
            for j in range(2):
                a = j * 3.1 + i
                _rock(kk, 0.2 * s0, (math.cos(a) * 0.38 * s0, 0.15 * s0, math.sin(a) * 0.32 * s0), WISP_EMB,
                      950 + i * 3 + j, rough=0.5, emit=4.0, sub=1)
        piv = _pivot(k, "wisp_%02d" % i, (0, 0, 0), blob)
        for j in range(9):
            t = j / 8
            f = 1 + ph + t * P                                    # 앞뒤 키 크기 0, CYCLES 로 반복 (이음매 없음)
            piv.location = (math.sin(t * 7 + pp) * wx * math.sin(math.pi * t) * 1.4, L * t,
                            math.cos(t * 5 + pp) * wz * math.sin(math.pi * t) * 1.4 + 0.6 * math.sin(math.pi * t))
            s = math.sin(math.pi * t) ** 0.6
            piv.scale = (s, s, s)
            piv.rotation_euler = (t * 4, t * 3, 0)
            piv.keyframe_insert("location", frame=f)
            piv.keyframe_insert("scale", frame=f)
            piv.keyframe_insert("rotation_euler", frame=f)
        for fc in _fcurves(piv):
            fc.update()
        _interp(piv, "LINEAR", cyc=True)


def fear_wisp(k):
    """두려움 빛 줄기 (아이 몸 -> 괴물): 어두운 보랏빛 덩어리 + 빨간 불씨, 원점에서 +y 로 10 흘러감 (48프레임 반복).
    연출이 원점을 아이 가슴에 두고 +y 가 괴물 입을 보게 돌림."""
    _wisp(k, 10.0, 24)


def fear_wisp_long(k):
    """fear_wisp 길이 18 (덩어리 36개)."""
    _wisp(k, 18.0, 36, seed=43)


def claw_slash(k):
    """손톱 궤적 (빨간 굵은 빛 띠 3줄, xz 평면, +y 를 봄, 원점 = 궤적 가운데, 폭 약 9 높이 7):
    1->5 화면 왼쪽 위에서 오른쪽 아래로 그어지며 나타남, 6~8 머묾, 9->16 시작 쪽부터 사라짐."""
    N = 12
    for b in range(3):
        R = 5.2 + b * 0.75
        pts = []
        for i in range(N + 1):
            a = math.radians(150 - 120 * i / N)
            pts.append((R * math.cos(a) * 1.0, 0.0, R * math.sin(a) - 3.4 - b * 0.1))
        for i in range(N):
            p0, p1 = pts[i], pts[i + 1]
            m = tuple((p0[c] + p1[c]) / 2 for c in range(3))
            t = (i + 0.5) / N
            w0 = 0.1 + 0.42 * math.sin(math.pi * (i / N)) ** 0.7
            w1 = 0.1 + 0.42 * math.sin(math.pi * ((i + 1) / N)) ** 0.7
            q0 = tuple(p0[c] - m[c] for c in range(3))
            q1 = tuple(p1[c] - m[c] for c in range(3))
            q0x = (q0[0] * 1.08, q0[1], q0[2] * 1.08)
            q1x = (q1[0] * 1.08, q1[1], q1[2] * 1.08)

            def seg(kk, q0=q0x, q1=q1x, w0=w0, w1=w1, b=b):
                _tube(kk, [q0, q1], [w0, w1], "#ff2a2a", sides=10, emit=6.0, flat=0.45, up=(0, 1, 0))
                _tube(kk, [(q0[0], 0.2, q0[2]), (q1[0], 0.2, q1[2])], [w0 * 0.42, w1 * 0.42], "#ffd6c8", sides=8,
                      emit=8.0, flat=0.5, up=(0, 1, 0))
            pv = _pivot(k, "slash_%d_%02d" % (b, i), m, seg)
            ton = 1 + 4.0 * i / N + b * 0.3
            toff = 9 + 7.0 * i / N
            _keys(pv, "scale", [(1, (0, 0, 0)), (ton, (0, 0, 0)), (ton + 1, (1, 1, 1)), (toff, (1, 1, 1)),
                                (toff + 1.5, (0, 0, 0))], "LINEAR")


# ================================================================== 시험장 (괴물 대신, 20편 변경)
def _flat_paper(k, zero=False):
    """책상 위에 놓인 시험지 (원점 = 책상 윗면, 종이는 0.03 띄움). 앞(+y) 쪽이 시험지 아래쪽."""
    W, D = 1.4, 1.9
    k.box((W, D, 0.04), (0, 0, 0.04), PAPER, rough=0.85, bevel=0.0)                         # 0.02 ~ 0.06
    tz = 0.1                                                                                 # 무늬 0.08 ~ 0.12
    k.box((0.7, 0.14, 0.04), (0.22, -D / 2 + 0.22, tz), "#4a5060", rough=0.7, bevel=0.0)
    k.box((0.5, 0.1, 0.04), (0.32, -D / 2 + 0.45, tz), GRAYBAR, rough=0.7, bevel=0.0)
    for i in range(5):
        y = -D / 2 + 0.8 + i * 0.24
        k.box((0.12, 0.12, 0.04), (0.52, y, tz), "#4a5060", rough=0.7, bevel=0.0)
        k.box((0.78 - (i % 2) * 0.18, 0.09, 0.04), (0.02 + (i % 2) * 0.09, y, tz), GRAYBAR, rough=0.7, bevel=0.0)
    sx, sy = -0.38, -D / 2 + 0.33
    if zero:
        k.torus(0.26, 0.045, (sx, sy, tz + 0.04), PEN, seg=28, ring=8, rough=0.5, emit=0.6)
        k.box((0.1, 0.3, 0.04), (sx, sy, tz + 0.01), PEN, rough=0.5, emit=0.6, bevel=0.0)   # 굵은 0 획 대신 막대
    else:
        k.box((0.5, 0.4, 0.04), (sx, sy, tz - 0.0), "#d9d2bf", rough=0.8, bevel=0.0)
    # 옆에 누운 연필 (종이 밖, 책상 위)
    _group(k, pencil, (W / 2 + 0.3, 0.1, 0.03), rot=(0, 0, 8))


def exam_desk_paper(k):
    """책상 위 시험지 + 옆 연필 (원점 = 책상 윗면 z 2.3 에 놓음, 납작함, 종이 위쪽이 -y)."""
    _flat_paper(k)


def exam_desk_paper_zero(k):
    """책상 위 0점 시험지 (빨간 동그라미)."""
    _flat_paper(k, zero=True)


def bar_melt(k):
    """막대가 위에서부터 녹아 줄어듦: 'HP 80' 초록 -> 11 노랑 'HP 40' -> 21 빨강 -> 30 빈 막대 'HP 0' (테두리 빨갛게).
    채움이 아래 가장자리를 기준으로 위에서부터 납작해지고, 녹은 방울 6개가 막대 아래로 떨어지며 작아짐."""
    W, H = BAR_W, BAR_H
    fh = H - 0.36
    fw = (W - 0.42) * 0.8
    x0 = (W - 0.42) / 2
    _plate(k, W, H, 0.14, FRAME, 0.0, 0.0, 0.0, r=0.3, rough=0.4)
    _plate(k, W - 0.26, H - 0.26, 0.1, TRACK, 0.0, 0.08, 0.0, r=0.18, rough=0.6)

    def red_edge(kk):                                           # 마지막 빨간 테 (테두리 앞 0.04~0.1, 홈 둘레만)
        pts_o = _round_rect(W + 0.1, H + 0.1, 0.34, 5)
        _prism(kk, pts_o, 0.06, RED, "xz", -0.02, emit=3.0)
    re = _pivot(k, "melt_red_edge", (0, -0.06, 0), red_edge)
    _keys(re, "scale", [(1, (0, 0, 0)), (30, (1, 1, 1))], "CONSTANT")
    stages = ((1, 11, GREEN, GREEN_HI), (11, 21, YELLOW, YELLOW_HI), (21, 30, RED, RED_HI))
    for si, (fa, fb, col, hi) in enumerate(stages):
        def fill(kk, col=col, hi=hi):
            _plate(kk, fw, fh, 0.1, col, -fw / 2, 0.0, fh / 2, r=0.1, rough=0.4, emit=2.2)
            _plate(kk, fw - 0.16, 0.09, 0.06, hi, -fw / 2, 0.08, fh - 0.12, r=0.03, rough=0.4, emit=3.0)
        p = _pivot(k, "melt_fill_%d" % si, (x0, 0.14, -fh / 2), fill)              # 원점 = 채움 아래 가장자리
        za, zb = 1.0 - (fa - 1) / 29.0, 1.0 - (fb - 1) / 29.0
        seq = []
        if fa > 1:
            seq.append((1, (0, 0, 0)))
        seq += [(fa, (1.0 - 0.06 * (1 - za), 1, za)), (fb, (1.0 - 0.06 * (1 - zb), 1, max(zb, 0.04)))]
        seq.append((fb + 0.01, (0, 0, 0)))
        _keys(p, "scale", seq, "LINEAR")
        for fc in _fcurves(p):
            pts = list(fc.keyframe_points)
            for i, kp in enumerate(pts):
                if abs(kp.co.y) < 1e-6:
                    kp.interpolation = "CONSTANT"
    rnd = random.Random(52)
    for i in range(6):                                          # 녹은 방울
        x = x0 - rnd.uniform(0.2, fw - 0.2)
        f0 = 3 + i * 4

        def drop(kk):
            kk.sphere(0.12, (0, 0, 0), (GREEN, GREEN, YELLOW, YELLOW, RED, RED)[i], scale=(1, 0.7, 1.35), emit=2.5)
        p = _pivot(k, "melt_drop_%d" % i, (x, 0.12, -H / 2 + 0.02), drop)
        _keys(p, "location", [(f0, (x, 0.12, -H / 2 + 0.02)), (f0 + 10, (x, 0.12, -H / 2 - 1.5))], "LINEAR")
        _keys(p, "scale", [(1, (0, 0, 0)), (f0, (0.6, 0.6, 0.6)), (f0 + 3, (1, 1, 1)), (f0 + 10, (0, 0, 0))],
              "LINEAR")
        for fc in _fcurves(p):
            if fc.data_path == "scale":
                fc.keyframe_points[0].interpolation = "CONSTANT"
    z = H / 2 + 0.48
    for lab, col, fa, fb in (("HP 80", WHITE, 1, 11), ("HP 40", WHITE, 11, 21), ("HP 20", WHITE, 21, 30),
                             ("HP 0", "#ff6a6a", 30, None)):
        p = _pivot(k, "melt_label_" + lab[3:], (0, 0, z),
                   lambda kk, lab=lab, col=col: _outlined(kk, lab, (0, 0.1, 0), 0.66, col, 2.4, line=0.075))
        seq = [] if fa == 1 else [(1, (0, 0, 0))]
        seq.append((fa, (1, 1, 1)))
        if fb:
            seq.append((fb, (0, 0, 0)))
        _keys(p, "scale", seq, "CONSTANT")


def _shard_fade(k, ratio, label, seed=60):
    """깨진 막대 조각이 반짝이며 흩어져 사라짐: 1 에 막대 자리에서 조각 34개로 갈라짐 -> 천천히 퍼지며 돌고
    조각마다 다른 때 반짝(커졌다 작아짐) -> 26~40 에 하나씩 크기 0. 별빛 6개 반짝. 전부 불투명 발광."""
    rnd = random.Random(seed)
    c_fill = _fill_cols(ratio)[0] if ratio > 0.005 else RED
    cols = [(GLASS, 3.0), (WHITE, 3.5), (c_fill, 3.0), (GLASS, 3.0), (GOLD_HI, 3.5), ("#2a2c36", 0.0)]
    W, H = BAR_W, BAR_H
    n = 34
    for i in range(n):
        x0 = -W / 2 + (i % 12 + 0.5) * W / 12 + rnd.uniform(-0.1, 0.1)
        z0 = (i // 12 - 1) * 0.3 + rnd.uniform(-0.08, 0.08)
        col, em = cols[i % len(cols)]
        s = rnd.uniform(0.18, 0.3)
        tri = [(rnd.uniform(-1, -0.4) * s, rnd.uniform(-1, -0.2) * s), (rnd.uniform(0.4, 1) * s, rnd.uniform(-1, 0) * s),
               (rnd.uniform(-0.3, 0.3) * s, rnd.uniform(0.7, 1.2) * s)]
        y0 = 0.1 + (i % 5) * 0.05                                 # 이웃 조각은 서로 다른 깊이
        p = _pivot(k, "fade_shard_%02d" % i, (x0, y0, z0),
                   lambda kk, tri=tri, col=col, em=em: _prism(kk, tri, 0.08, col, "xz", 0.0, emit=em))
        vx, vy, vz = x0 * 0.5 + rnd.uniform(-0.6, 0.6), rnd.uniform(0.3, 1.4), rnd.uniform(-0.3, 1.4)
        fend = rnd.randint(26, 40)
        seq = []
        for f in (1, 10, 20, fend):
            tt = (f - 1) / 39.0
            seq.append((f, (x0 + vx * tt * 2.2, y0 + vy * tt * 2.2, z0 + vz * tt * 2.2)))
        _keys(p, "location", seq, "BEZIER")
        tw = rnd.randint(4, 20)
        _keys(p, "scale", [(1, (1, 1, 1)), (tw, (1, 1, 1)), (tw + 3, (1.5, 1.5, 1.5)), (tw + 6, (0.9, 0.9, 0.9)),
                           (fend - 6, (0.8, 0.8, 0.8)), (fend, (0, 0, 0))], "BEZIER")
        _keys(p, "rotation_euler", [(1, (0, 0, 0)), (fend, (rnd.uniform(-160, 160), rnd.uniform(-160, 160),
                                                          rnd.uniform(-90, 90)))], "BEZIER", deg=True)
    for j in range(6):
        sp = _sparkle(k, (rnd.uniform(-W / 2, W / 2), 0.4, rnd.uniform(-0.5, 0.9)), 0.36, anim=False)
        f0 = 4 + j * 5
        _keys(sp, "scale", [(1, (0, 0, 0)), (f0, (0, 0, 0)), (f0 + 3, (1, 1, 1)), (f0 + 6, (0.4, 0.4, 0.4)),
                            (f0 + 9, (1, 1, 1)), (f0 + 13, (0, 0, 0))], "LINEAR")
    if label:
        p = _pivot(k, "fade_label", (0, 0, H / 2 + 0.48),
                   lambda kk: _outlined(kk, label, (0, 0.1, 0), 0.66, WHITE, 2.4, line=0.075))
        _keys(p, "scale", [(1, (1, 1, 1)), (6, (1.1, 1.1, 1.1)), (12, (0, 0, 0))], "BEZIER")


def bar_shard_fade(k):
    """깨진 막대 조각이 반짝이며 흩어져 사라짐 ('HP 0', 1 -> 40프레임). 'HP 0' 글씨는 12 까지 작아져 사라짐."""
    _shard_fade(k, 0.0, "HP 0")


def _clock(k, tick):
    """강당 벽 큰 시계 (지름 3.4, 원점 = 벽면 y 0, 앞 +y, 가운데 높이 z 0). 굵은 테, 흰 판, 굵은 눈금 12개,
    굵은 시침·분침, 빨간 초침. 빈 물체 clock_hour / clock_min / clock_sec (y 축으로 돎)."""
    R = 1.7
    k.cyl(R + 0.05, 0.2, (0, 0.1, 0), "#2d3442", rot=(90, 0, 0), sides=48, rough=0.4, bevel=0.03)     # 뒤판 (앞면 0.2)
    k.torus(R, 0.2, (0, 0.3, 0), "#3a4254", rot=(90, 0, 0), seg=48, ring=12, rough=0.35)             # 굵은 테
    k.cyl(R - 0.12, 0.08, (0, 0.24, 0), "#f7f4ea", rot=(90, 0, 0), sides=48, rough=0.6, emit=0.25, bevel=0.0)    # 흰 판 (앞면 0.28)
    for i in range(12):
        a = math.radians(90 - 30 * i)
        big = i % 3 == 0
        L = 0.38 if big else 0.24
        r = R - 0.42
        ob = k.box((0.16 if big else 0.11, 0.04, L), (r * math.cos(a), 0.32, r * math.sin(a)), "#20242e",
                   rot=(0, -(90 - 30 * i), 0), rough=0.6, bevel=0.0)                                 # 눈금 (앞면 0.34)

    def hand(kk, L, w, col, y, tail=0.25, emit=0.0):
        kk.box((w, 0.05, L + tail), (0, y, (L - tail) / 2), col, rough=0.5, emit=emit, bevel=0.02)
    hp_ = _pivot(k, "clock_hour", (0, 0, 0), lambda kk: hand(kk, 0.85, 0.2, "#1b1f28", 0.38))      # 바늘끼리 y 0.09 간격
    mp_ = _pivot(k, "clock_min", (0, 0, 0), lambda kk: hand(kk, 1.3, 0.14, "#1b1f28", 0.47))
    sp_ = _pivot(k, "clock_sec", (0, 0, 0), lambda kk: hand(kk, 1.36, 0.08, PEN, 0.56, tail=0.35, emit=0.6))
    k.cyl(0.13, 0.12, (0, 0.64, 0), PEN_DK, rot=(90, 0, 0), sides=20, rough=0.4, bevel=0.02)          # 가운데 마개
    # 시각 10:50 (기말고사 끝나기 직전). 시계 방향 = 앞에서 보면 오른쪽(-x) 으로 돎 = y 축 - 회전
    hp_.rotation_euler = (0, -math.radians(30 * 10 + 0.5 * 50), 0)
    mp_.rotation_euler = (0, -math.radians(6 * 50), 0)
    if tick:
        for s in range(0, 21):                                   # 1초(24프레임)마다 째깍 (20초분)
            sp_.rotation_euler = (0, -math.radians(6 * s), 0)
            sp_.keyframe_insert("rotation_euler", frame=1 + s * 24)
            sp_.rotation_euler = (0, -math.radians(6 * s + 6), 0)
            sp_.keyframe_insert("rotation_euler", frame=1 + s * 24 + 2)
        _interp(sp_, "LINEAR")
        mp_.rotation_euler = (0, -math.radians(6 * 50), 0)
        mp_.keyframe_insert("rotation_euler", frame=1)
        mp_.rotation_euler = (0, -math.radians(6 * 50 + 2), 0)
        mp_.keyframe_insert("rotation_euler", frame=481)
        _interp(mp_, "LINEAR")


def exam_clock(k):
    """강당 벽 큰 시계 (10:50, 움직임 없음). 원점 = 벽면, 앞 +y, 가운데 높이."""
    _clock(k, False)


def exam_clock_tick(k):
    """강당 벽 큰 시계: 빨간 초침이 24프레임마다 째깍 (2프레임에 걸쳐 6도), 분침은 천천히 (20초분)."""
    _clock(k, True)


# ================================================================== 등록
BUILDERS = {}


def register_hp(name, ratio, label):
    """BUILDERS[name] 체력 막대 추가 (예: register_hp("hp_bar_55", 0.55, "HP 55")). 색은 비율 따라 초록/노랑/빨강."""
    def b(k):
        _bar_body(k, ratio, label)
    b.__doc__ = "머리 위 체력 막대 '%s' (%d%%)" % (label, int(round(ratio * 100)))
    BUILDERS[name] = G._clean(b)
    SIZES[name] = dict(size=(BAR_W, 0.3, BAR_H + 1.3))
    return name


def register_shatter(name, ratio, label, seed=20):
    """BUILDERS[name] 깨지는 막대 추가 (예: register_shatter("hp_bar_shatter_10", 0.06, "HP 10"))."""
    def b(k):
        _hp_shatter(k, ratio, label, seed)
    b.__doc__ = "체력 막대 '%s' 깨짐 (3프레임 깨짐, 30프레임 사라짐)" % label
    BUILDERS[name] = G._clean(b)
    SIZES[name] = dict(size=(BAR_W, 0.3, BAR_H + 1.3))
    return name


def register_drop(name, r0, r1, l0, l1, f0=1, f1=14):
    """BUILDERS[name] 줄어드는 막대 추가 (r0 -> r1, f0 -> f1 프레임)."""
    def b(k):
        _hp_drop(k, r0, r1, l0, l1, f0, f1)
    b.__doc__ = "체력 막대 '%s' -> '%s' 줄어듦 (%d -> %d)" % (l0, l1, f0, f1)
    BUILDERS[name] = G._clean(b)
    SIZES[name] = dict(size=(BAR_W, 0.3, BAR_H + 1.3))
    return name


def register_dmg(text, key=None, color=RED, size=None):
    """BUILDERS["dmg_<숫자>"] 데미지 숫자 추가 (예: register_dmg("-9999") -> "dmg_9999")."""
    key = key or "dmg_" + text.lstrip("-+")
    sz = size or (1.0 if len(text) <= 3 else 1.15)

    def b(k):
        _dmg(k, text, color, sz)
    b.__doc__ = "데미지 숫자 '%s' (1->24프레임 튀어 오름)" % text
    BUILDERS[key] = G._clean(b)
    SIZES[key] = dict(size=(len(text) * sz * 0.7 + 0.4, 0.3, sz + 2.0))
    return key


def register_chalk(text, key):
    """BUILDERS[key] 칠판 글씨 추가."""
    def b(k):
        _chalk(k, text)
    b.__doc__ = "칠판 글씨 '%s'" % text
    BUILDERS[key] = G._clean(b)
    SIZES[key] = dict(size=(len(text) * 1.5 * 0.9, 0.2, 2.2))
    return key


NAMES = ("hp_bar hp_bar_inf hp_bar_shatter hp_bar_drop_eun hp_bar_drop dmg_pop dmg_zero "
         "test_paper test_paper_zero pencil desk_set chalk_quiz chalk_final chalk_text test_stack gold_badge "
         "fail_beast fail_beast_still fail_beast_roar fail_beast_swipe fail_beast_rise fail_beast_shrink fail_beast_small "
         "crumpled_paper fear_wisp fear_wisp_long claw_slash "
         "exam_desk_paper exam_desk_paper_zero bar_melt bar_shard_fade exam_clock exam_clock_tick").split()
BUILDERS.update({n: G._clean(globals()[n]) for n in NAMES})

_BAR = dict(size=(BAR_W, 0.3, BAR_H + 1.3))
SIZES = {
    "hp_bar": dict(_BAR), "hp_bar_inf": dict(size=(BAR_W + 0.9, 0.5, BAR_H + 1.6)),
    "hp_bar_shatter": dict(_BAR), "hp_bar_drop_eun": dict(_BAR), "hp_bar_drop": dict(_BAR),
    "dmg_pop": dict(size=(2.5, 0.3, 3.0)), "dmg_zero": dict(size=(3.6, 0.3, 3.4)),
    "test_paper": dict(size=(1.4, 0.05, 1.9), hand=True),
    "test_paper_zero": dict(size=(1.4, 0.05, 1.9), hand=True),
    "pencil": dict(size=(0.22, 1.8, 0.22), hand=True),
    "desk_set": dict(size=(3.0, 4.2, 3.4)),
    "chalk_quiz": dict(size=(7.0, 0.2, 2.4)), "chalk_final": dict(size=(7.0, 0.2, 2.4)),
    "chalk_text": dict(size=(7.0, 0.2, 2.4)),
    "test_stack": dict(size=(3.8, 3.0, 2.2)), "gold_badge": dict(size=(0.5, 0.2, 0.5)),
    "fail_beast": dict(size=(15.0, 10.0, 16.0)), "fail_beast_still": dict(size=(15.0, 10.0, 16.0)),
    "fail_beast_roar": dict(size=(20.0, 10.0, 16.5)), "fail_beast_swipe": dict(size=(20.0, 14.0, 18.0)),
    "fail_beast_rise": dict(size=(18.0, 10.0, 16.0)), "fail_beast_shrink": dict(size=(15.0, 10.0, 16.0)),
    "fail_beast_small": dict(size=(2.4, 1.6, 2.5)), "crumpled_paper": dict(size=(0.6, 0.6, 0.55)),
    "fear_wisp": dict(size=(3.0, 10.0, 3.0)), "fear_wisp_long": dict(size=(3.0, 18.0, 3.0)),
    "claw_slash": dict(size=(13.0, 1.0, 8.0)),
    "exam_desk_paper": dict(size=(2.4, 1.9, 0.3)), "exam_desk_paper_zero": dict(size=(2.4, 1.9, 0.3)),
    "bar_melt": dict(size=(BAR_W, 0.3, BAR_H + 3.0)), "bar_shard_fade": dict(size=(7.0, 4.0, 4.0)),
    "exam_clock": dict(size=(3.8, 0.6, 3.8)), "exam_clock_tick": dict(size=(3.8, 0.6, 3.8)),
}

# 연출이 쓰는 이름 (20편 스레드 약속)
register_hp("hp_bar_9999", 1.0, "HP 9999")
register_hp("hp_bar_80", 0.8, "HP 80")
register_hp("hp_bar_55", 0.55, "HP 55")
register_hp("hp_bar_30", 0.3, "HP 30")
register_hp("hp_bar_10", 0.06, "HP 10")
register_hp("hp_bar_0", 0.0, "HP 0")
register_shatter("hp_bar_shatter_10", 0.06, "HP 10", seed=21)
register_shatter("hp_bar_shatter_30", 0.3, "HP 30", seed=22)
for _t in ("-10", "-20", "-50", "-9989", "-9999"):
    register_dmg(_t)
