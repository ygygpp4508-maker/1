# -*- coding: utf-8 -*-
"""13편 "운무곡의 유망주 닌자" 인물 (전부 자체 디자인, 상업용 OK. 기존 작품의 의상·문양을 따르지 않음).

몸은 기존 블록 몸 + 짧은 여밈 상의(wizard_cast 의 칠하기: 상의색/여밈 테두리/안쪽 옷/허리띠),
넓은 소매, 긴 목도리(바람에 날리는 꼬리), 정강이 감개, 팔 토시, 등 뒤 짧은 대나무 통(두루마리).
머리는 10편 wz_hair 머릿결 메시, 표정은 만화 표정(코르소 선택).
그림자 닌자(흑무의 졸개): 먹빛 옷 + 두건 + 하얀 민무늬 가면 (얼굴을 덮음).

    python ninja_cast.py <engine_root> [name ...]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wizard_cast as WC  # noqa: E402
import math  # noqa: E402

import numpy as np  # noqa: E402

import wz_hair as W_HAIR  # noqa: E402
from ng_hair import _outward as _ng_outward  # noqa: E402,F401

W = WC.W
shade = WC.MC_shade


# (코르소, 12편 지적) 옷·손에서 면이 거의 겹쳐 반짝거리는 현상(z-fighting) 방지 규칙:
#   부품 면은 몸 면에서 0.06 이상, 부품끼리 같은 방향 면은 0.04 이상 띄우고, 같은 높이에 바닥/윗면이 겹치지 않게 한다.
#   check_gaps() 가 모든 인물의 부품 상자를 검사한다 (python ninja_cast.py --check).
#   팔 토시는 넓은 소매 속에 묻혀 0.01~0.04 차이로 겹쳤으므로 뺐다.


def scarf(tail=1.0, side=0.42):
    """긴 목도리 (몸통 좌표: 몸통 x ±1, y ±1, z ±0.5, 앞 -z): 목 둘레 한 겹 + 앞 매듭 + 등 뒤 꼬리 셋.
    목 둘레 z ±0.6 (몸 +0.10), 꼬리는 목도리 뒤(0.6)보다 0.08 뒤, 꼬리끼리는 x 로 떨어지거나 위아래로만 이어짐."""
    out = [(0, 0.88, 0, 1.44, 0.3, 1.2),                       # 목 둘레: y 0.73..1.03, z ±0.60
           (-0.3, 0.66, -0.66, 0.3, 0.3, 0.12)]                # 앞 매듭: z -0.72..-0.60 (목도리 앞면에 붙음)
    if tail:
        h1, h2 = 1.0 * tail, 0.7 * tail
        y1 = 0.88 - h1 / 2                                      # 첫 꼬리: 목도리 높이에서 아래로
        y2 = y1 - h1 / 2 - h2 / 2 + 0.04                       # 둘째 꼬리: 첫 꼬리 끝에 0.04 겹쳐 이어짐
        out += [(side, y1, 0.72, 0.34, h1, 0.08),             # z 0.68..0.76
                (side + 0.08, y2, 0.80, 0.3, h2, 0.07),       # z 0.765..0.835 (첫 꼬리 뒤 면과 0.005 아닌 0.04 이상)
                (0.05, 0.88 - 0.35 * tail, 0.70, 0.26, 0.7 * tail, 0.07)]   # 셋째 꼬리 x -0.08..0.18 (첫 꼬리 0.25 와 안 겹침)
    return out


def shin_wrap():
    """정강이 감개 (다리 좌표: x,z ±0.5 / y -1..1). 다리 면과 0.06 띄움, 고리끼리 0.08 간격."""
    return [(0, -0.62 + k * 0.22, 0, 1.12, 0.14, 1.12) for k in range(4)]


def nj_sleeve():
    """닌자 넓은 소매 (팔 좌표, 팔 x,z ±0.5 / y -1..1).
    소매 ±0.59 (팔 +0.09), 끝단 ±0.65 (소매 +0.06) 이고 끝단 바닥(-0.80)이 소매 바닥(-0.76)보다 아래라 같은 면이 없음.
    뒤로 늘어진 자락은 소매 안쪽(x ±0.54)에서 뒤로 0.72 까지, 바닥 -0.88 (끝단 아래로 0.08)."""
    return [(0, -0.15, 0, 1.18, 1.22, 1.18), (0, -0.59, 0.47, 1.08, 0.58, 0.5)]


def nj_cuff():
    return [(0, -0.72, 0, 1.3, 0.16, 1.3)]


def quiver():
    """등에 멘 짧은 대나무 통 (몸통 좌표): 몸 뒤 면(0.5)에서 0.2, 목도리 뒤(0.6)에서 0.1 떨어짐 + 등 끈."""
    return [(-0.45, 0.05, 0.86, 0.36, 1.5, 0.36),              # 통: z 0.68..1.04, x -0.63..-0.27
            (-0.45, 0.84, 0.86, 0.44, 0.08, 0.44),             # 통 마개: y 0.80..0.88
            (-0.45, 0.05, 0.62, 0.12, 0.3, 0.16)]              # 몸과 통 사이 끈 고리: z 0.54..0.70


def strap():
    """가슴 끈: 왼쪽 어깨에서 내려오는 끈 (몸 앞 면 -0.5 에서 0.06 띄움). 목도리 아래에서 시작."""
    return [(-0.5, -0.05, -0.585, 0.14, 1.6, 0.05)]           # z -0.61..-0.56, y -0.85..0.75


def hood():
    """그림자 닌자 두건 (머리 좌표, 머리 ±0.6): 정수리·옆·뒤를 덮고 이마 띠.
    같은 방향 면은 서로 0.04 이상 다르게: 정수리 ±0.69, 옆 바깥 ±0.72, 뒤 0.74, 이마 띠 앞 -0.71."""
    return [(0, 0.63, 0.03, 1.38, 0.18, 1.38),                 # 정수리 y 0.54..0.72, x ±0.69, z -0.66..0.72
            (-0.66, 0.02, 0.06, 0.12, 1.24, 1.3), (0.66, 0.02, 0.06, 0.12, 1.24, 1.3),   # 옆: x 0.60..0.72, y -0.60..0.64, z -0.59..0.71
            (0, 0.04, 0.67, 1.32, 1.12, 0.14),                 # 뒤: z 0.60..0.74, x ±0.66, y -0.52..0.60 (바닥이 옆과 다름)
            (0, 0.49, -0.665, 1.32, 0.26, 0.09)]               # 이마 띠: z -0.71..-0.62, y 0.36..0.62


def mask():
    """하얀 민무늬 가면 (얼굴 앞, z -0.665..-0.625): 이마 띠 앞(-0.71)과 0.045 다르고 위 끝(0.34)이 띠(0.36) 아래."""
    return [(0, -0.08, -0.645, 1.08, 0.84, 0.04)]             # y -0.50..0.34, x ±0.54


def mask_eyes():
    return [(-0.22, 0.0, -0.675, 0.24, 0.08, 0.03), (0.22, 0.0, -0.675, 0.24, 0.08, 0.03)]   # 앞 -0.69 (가면 +0.025)


def N(skin, top, trim, hair, seed, height=1.0, inner="#2a2a30", sash="#3a2a20", scarf_col=None, shoes="#2a2420",
      wrap="#d8d0c0", guard=None, back=True, extras=(), long_coat=False, glasses=False, tail=1.0):
    ex = []
    if scarf_col:
        ex.append(("Torso", scarf(tail), scarf_col))
    for leg in ("Left Leg", "Right Leg"):
        ex.append((leg, shin_wrap(), wrap))
    if back:
        ex += [("Torso", quiver(), "#8a6a3a"), ("Torso", strap(), "#4a3424")]
    ex += list(extras)
    spec = W(skin, top, trim, hair, seed, height=height, inner=inner, sash=sash, shoes=shoes, extras=ex,
             skirt=long_coat, glasses=glasses)
    # wizard 소매(wz_sleeve/wz_cuff: 소매와 끝단 바닥이 -0.80 으로 같은 면) 대신 닌자 소매
    arms = ("Left Arm", "Right Arm")
    spec["extras"] = [e for e in spec["extras"] if e[0] not in arms]
    for arm in arms:
        spec["extras"] += [(arm, nj_sleeve(), top), (arm, nj_cuff(), guard or trim)]
    return spec


# 앞머리가 눈을 덮지 않게 (표정이 보이게): 얼굴 앞(z < -0.3, |x| < 0.5)에서 눈 위(y 0.12, 아이 0.2)보다 아래로 내려온
# 가닥 조각을 잘라 일자로 다듬은 앞머리. 뒤·옆 머릿결은 그대로.
_orig_hair = WC.wz_hair.hair
_SHORT_BANGS = {"shaggy_eye": ("shaggy", 0.12), "mop_eye": ("mop_kid", 0.2)}


def _hair(style, seed=1):
    if style not in _SHORT_BANGS:
        return _orig_hair(style, seed)
    base, cut = _SHORT_BANGS[style]
    g = _orig_hair(base, seed)
    V = g["verts"]

    def low_front(i):
        x, y, z = V[i]
        return z < -0.3 and abs(x) < 0.5 and y < cut
    g["faces"] = [f for f in g["faces"] if not any(low_front(i) for i in f)]
    return g


WC.wz_hair.hair = _hair


# ---------------------------------------------------------------- 사부님 (할아버지): 백발 상투 + 흰 수염 (머릿결 가닥 메시)
# 머리 좌표: 중심 0, 반지름 0.6, 앞 -z. 얼굴(표정 그림)은 머리 앞면 z=-0.6 에 붙는다 (1024px = y +0.6..-0.6).
# 얼굴 그림 기준: 코끝 아래 y≈-0.155, 윗입술 위 y≈-0.225, 입 가운데 y≈-0.25, 벌린 입 아래 y≈-0.37, 입 폭 |x|≈0.12.
# 그래서 콧수염은 코 아래~윗입술 위(y -0.14..-0.222)로만 지나가 입꼬리 바깥(|x|>0.15)에서 늘어지고,
# 턱수염은 벌린 입보다 아래(y<-0.40)와 입꼬리 바깥에서 시작한다. 모든 수염 가닥은 얼굴 면에서 0.035 이상 떠 있다.
FACE_Z = -0.6
BEARD_GAP = 0.035
BEARD_FROM = 0                                      # old_knot() 메시에서 수염 가닥이 시작하는 꼭짓점 번호
MOUTH_BOX = (-0.15, 0.15, -0.395, -0.226)         # x0, x1, y0, y1: 이 사각형 앞은 수염이 가리면 안 됨 (--check)


def _front_z(x, y, gap):
    """얼굴 앞면(평평한 곳 |x|,|y| < 0.36)과 둥근 가장자리 위로 gap 만큼 띄운 z."""
    p = W_HAIR.on_surface(np.array([x, y, -0.6]), gap)
    return float(p[2])


def _beard(H, rng):
    on_surface = W_HAIR.on_surface
    # 콧수염: 가운데(코 밑)에서 양옆으로, 윗입술 위를 지나 입꼬리 바깥에서 아래로 늘어짐
    for sx in (-1, 1):
        for k in range(16):
            x0 = sx * rng.uniform(0.015, 0.07)
            y0 = rng.uniform(-0.168, -0.178)
            gap = BEARD_GAP + 0.012 + 0.03 * (k % 4) / 3.0 + rng.uniform(0, 0.006)
            L = rng.uniform(0.8, 1.05)
            pts = []
            for s in np.linspace(0, 1, 22):
                x = x0 + sx * (0.30 * L * min(1.0, s * 1.25))
                y = y0 - 0.012 * s
                if abs(x) > 0.15:                                   # 입꼬리 바깥에서 늘어짐
                    y -= 0.32 * L * ((abs(x) - 0.15) / 0.2) ** 1.6
                y -= 0.10 * max(0.0, s - 0.8) / 0.2 * L
                pts.append(np.array([x, y, _front_z(x, y, gap)]))
            H.add(pts, rng.uniform(0.045, 0.058), 0.035, lambda c: np.array([0, 0, -1.0]), taper=0.75)
    # 턱수염: 벌린 입 아래와 양 볼 아래(입꼬리 바깥)에서 출발, 아래로 흘러 가슴 위에서 가운데로 모임 (뾰족한 수염)
    for k in range(64):
        u = (k + rng.uniform(0.1, 0.9)) / 64 * 2 - 1                # -1..1 턱 가로
        x0 = u * 0.42
        y0 = -0.43 + 0.24 * abs(u) ** 1.7                           # 가운데 -0.43, 바깥 -0.19 (볼 아래)
        if abs(x0) < 0.21:
            y0 = min(y0, -0.42)
        gap = BEARD_GAP + 0.014 + 0.04 * (k % 5) / 4.0 + rng.uniform(0, 0.006)
        L = rng.uniform(0.5, 0.66) * (1.0 - 0.3 * abs(u))
        pts = []
        z_lock = None
        for s in np.linspace(0, 1, 30):
            y = y0 - L * s
            x = x0 * (1.0 - 0.55 * s ** 1.3) + 0.012 * math.sin(s * 7 + k)
            if y > -0.36 or z_lock is None:
                z = _front_z(x, max(y, -0.36), gap)
                if y <= -0.36:
                    z_lock = z
            else:
                z = z_lock - 0.03 * (s ** 2)                          # 턱 아래부터는 곧게 내려와 살짝 앞으로
            pts.append(np.array([x, y, z]))
        H.add(pts, rng.uniform(0.07, 0.1), 0.045, lambda c: np.array([0, 0, -1.0]), taper=0.8)


def old_knot(seed=1):
    """할아버지 백발: 이마선이 조금 올라간 뒤로 빗어 넘긴 머리를 정수리 뒤에서 작은 상투로 묶음 + 끈 + 짧게 늘어진 끝, 수염."""
    from ng_hair import Hair
    H = Hair(seed)
    rng = H.rng
    OFF = W_HAIR.OFF
    H.cap(OFF * 0.8, front_line=0.42, back_low=-0.44, side_low=-0.04)
    t = (0.0, 0.62, 0.16)
    W_HAIR._gathered(H, rng, 110, t)
    tn = np.array(t)
    for k in range(16):                                         # 상투 (작고 단단한 뭉치)
        a = 2 * math.pi * k / 16
        c = [tn + np.array([math.cos(a + s * 5) * 0.14 * (1 - s * 0.5), 0.08 + s * 0.2 + math.sin(a + s * 5) * 0.025,
                            math.sin(a + s * 5) * 0.14 * (1 - s * 0.5)]) for s in np.linspace(0, 1, 16)]
        H.add(c, 0.11, 0.08, lambda c_: np.array([0, 1.0, 0]), taper=0.5)
    W_HAIR._tie_band(H, tn + np.array([0, 0.1, 0]), 0.13, normal=(0, 1.0, 0.2))
    for k in range(7):                                          # 상투 끝에서 뒤로 짧게 늘어진 머리
        a = rng.uniform(-0.6, 0.6)
        st = tn + np.array([math.sin(a) * 0.05, 0.3, 0.04])
        c = [st + np.array([math.sin(a) * 0.08 * s, -0.05 * s - 0.25 * s * s, 0.12 * s + 0.1 * s * s]) for s in np.linspace(0, 1, 14)]
        H.add(c, 0.07, 0.04, lambda c_: np.array([0, 0.4, 1.0]), taper=0.8)
    for sx in (-1, 1):                                          # 귀 옆 잔머리
        root = W_HAIR.on_surface(np.array([sx * 0.62, 0.38, -0.35]), OFF)
        H.add(W_HAIR.simulate(root, (sx * 0.15, -1, 0.1), 0.4, OFF + 0.005, steps=18, gravity=2.2), 0.05, 0.02,
              W_HAIR._outward, taper=0.8)
    global BEARD_FROM
    BEARD_FROM = len(H.V)
    _beard(H, rng)
    return H.mesh()


def beard_check(g):
    """수염/머리 가닥이 얼굴 면(둥근 원통 머리 표면)에 0.02 보다 붙었거나(반짝임) 입을 가리는지 검사. 문제 목록 반환."""
    bad = []
    x0, x1, y0, y1 = MOUTH_BOX
    for i, (x, y, z) in enumerate(g["verts"]):
        if i < BEARD_FROM:
            continue                                         # 머리 두피 껍질 가장자리는 다른 인물과 같은 방식
        if z < -0.2 and y < 0.36 and W_HAIR.N.sdf_head(np.array([x, y, z])) < 0.02:
            bad.append(("face_gap", i, (x, y, z)))
        if x0 < x < x1 and y0 < y < y1 and z < -0.5:
            bad.append(("mouth", i, (x, y, z)))
    return bad


_orig_hair2 = WC.wz_hair.hair


def _hair2(style, seed=1):
    if style == "old_knot":
        return old_knot(seed)
    return _orig_hair2(style, seed)


WC.wz_hair.hair = _hair2


NINJA_CAST = {
    # 한결 17살 (주인공 유망주): 짙은 남청 상의 + 하늘색 여밈, 바람에 날리는 긴 하늘색 목도리, 흐트러진 흑발
    "nj_hangyeol": N("#F2CBA6", "#1E2C4A", "#7EC8F0", ("shaggy_eye", "#1a1410"), 131, height=1.0, inner="#E8ECF2",
                     sash="#7EC8F0", scarf_col="#8ED4F8", shoes="#1e1e24", wrap="#E6E2DA", guard="#2A3A5E", tail=1.3),
    # 다온 17살 (친구, 의술 닌자): 연두빛 상의 + 크림 여밈, 높이 묶은 머리
    "nj_daon": N("#F7D8C0", "#5E8A4A", "#F0E6C8", ("high_pony", "#2a1c14"), 132, height=0.96, inner="#F6F0E0",
                 sash="#C8A04A", scarf_col="#F0E6C8", shoes="#3a2a20", wrap="#EFE8D8", tail=0.6),
    # 태강 18살 (라이벌): 검붉은 상의 + 검정 여밈, 넘긴 머리, 큰 키
    "nj_taegang": N("#E6B892", "#6A1E22", "#1E1A1A", ("swept_back", "#1e1612"), 133, height=1.06, inner="#2A2222",
                    sash="#1E1A1A", scarf_col=None, shoes="#1a1616", wrap="#C8BCAA", guard="#2A1A1A"),
    # 여울 사부 (할아버지 스승, 코르소: 남자로): 먹회색 긴 겉옷 + 황토 테두리, 백발을 정수리에 묶은 상투 + 흰 수염
    "nj_master": N("#E0B48E", "#3A3C44", "#B98A48", ("old_knot", "#E8E6E0"), 134, height=0.96, inner="#E4DCCA",
                   sash="#B98A48", scarf_col=None, shoes="#2a2420", wrap="#8E8A80", guard="#2A2C32", back=False,
                   long_coat=True),
}
# 시험관 셋 (상급 닌자): 같은 쪽빛 제복, 머리 모양만 다르게
_EX = [("wavy_short", "#1e1612", "#E8B48A"), ("side_part", "#2a1c14", "#F2C9A0"), ("buzz", "#1a1410", "#D9A57B")]
for _i, (_h, _c, _s) in enumerate(_EX):
    NINJA_CAST["nj_exam%d" % _i] = N(_s, "#2E3E56", "#B8C4D4", (_h, _c), 140 + _i, height=1.02, inner="#D8DEE6",
                                     sash="#B8C4D4", shoes="#1e1e24", wrap="#D0D4DA", guard="#1E2A3A")
# 마을 아이들 (바람개비를 드는 아이들) 6명
_KT = [("#C8503A", "#F2E2C0"), ("#3A6EA8", "#F0F0E8"), ("#E0A030", "#5A3A1A"), ("#5A8A5A", "#F0E6C8"),
       ("#8A4A9A", "#F0E0F0"), ("#D06A8A", "#FFF0F4")]
_KH = [("mop_eye", "#2a1c14"), ("twin_tails", "#1e1612"), ("messy_kid", "#3a2418"), ("bob_bangs", "#2a1c14"),
       ("curly_short", "#1a1410"), ("half_up", "#3a2418")]
_KS = ["#F5D0AE", "#F2C9A0", "#E8B48A", "#F7D7B8", "#EEC6A6", "#F5D3B2"]
for _i in range(6):
    NINJA_CAST["nj_kid%d" % _i] = N(_KS[_i], _KT[_i][0], _KT[_i][1], _KH[_i], 150 + _i, height=0.66,
                                    inner="#F6F0E0", sash=_KT[_i][1], shoes="#3a2a20", wrap="#EFE8D8", back=False)
# 마을 어른들 (축제) 4명
_AT = [("#7A5A3A", "#E8D8B8", "long_bangs", "#1e1612"), ("#3A4A6A", "#D8D0C0", "side_part", "#2a1c14"),
       ("#8A3A3A", "#F0E0C8", "low_pony", "#2a1c14"), ("#4A5A3A", "#E0D8C0", "wavy_short", "#3a2418")]
for _i, (_t, _r, _h, _c) in enumerate(_AT):
    NINJA_CAST["nj_ad%d" % _i] = N(_KS[_i], _t, _r, (_h, _c), 160 + _i, height=1.0, inner="#EFE8D8", sash=_r,
                                   shoes="#2a2420", wrap="#D8D0C0", back=False, long_coat=_i % 2 == 0)
# 그림자 닌자 (흑무의 연기 졸개): 먹빛 옷, 두건, 하얀 가면. 머리카락 없음
for _i in range(8):
    d = N("#2a2a30", "#16161c", "#2a2a34", ("buzz", "#0e0e12"), 170 + _i, height=1.0 + 0.03 * (_i % 3), inner="#0e0e12",
          sash="#3a1a3a", shoes="#0e0e12", wrap="#1e1e26", guard="#0e0e12", back=False,
          extras=[("Head", hood(), "#141418"), ("Head", mask(), "#ECE8E0"), ("Head", mask_eyes(), "#0a0a0e")])
    d["no_hair"] = True
    NINJA_CAST["nj_shadow%d" % _i] = d


def build(eng, name, spec):
    if spec.get("no_hair"):
        WC.MC.build(eng, name, spec)          # 머릿결 헤어 없이 (두건)
    else:
        WC.build(eng, name, spec)


BODY = {"Torso": (1, 1, 0.5), "Head": (0.6, 0.6, 0.6), "Left Arm": (0.5, 1, 0.5), "Right Arm": (0.5, 1, 0.5),
        "Left Leg": (0.5, 1, 0.5), "Right Leg": (0.5, 1, 0.5)}


def check_gaps(spec, body_min=0.06, acc_min=0.04):
    """같은 부위에 붙은 상자(몸 포함)끼리, 같은 방향을 보는 평행한 면이 겹치는 넓이가 있는데 간격이 기준보다 좁으면 보고.
    (다른 상자 속에 완전히 묻힌 면은 안 보이므로 뺌)"""
    parts = {}
    for part, boxes, _c in spec["extras"]:
        for b in boxes:
            parts.setdefault(part, []).append(("acc", b))
    bad = []
    for part, lst in parts.items():
        hx, hy, hz = BODY[part]
        allb = [("body", (0, 0, 0, 2 * hx, 2 * hy, 2 * hz))] + lst
        lo_hi = [(k, [(b[i] - b[i + 3] / 2, b[i] + b[i + 3] / 2) for i in range(3)]) for k, b in allb]

        def inside(pt, skip):
            for j, (k, r) in enumerate(lo_hi):
                if j in skip:
                    continue
                if all(r[a][0] + 1e-6 < pt[a] < r[a][1] - 1e-6 for a in range(3)):
                    return True
            return False
        for i in range(len(lo_hi)):
            for j in range(i + 1, len(lo_hi)):
                ki, ri = lo_hi[i]
                kj, rj = lo_hi[j]
                for ax in range(3):
                    o = [a for a in range(3) if a != ax]
                    ov = [(max(ri[a][0], rj[a][0]), min(ri[a][1], rj[a][1])) for a in o]
                    if any(h - l < 1e-3 for l, h in ov):
                        continue
                    for side in (0, 1):
                        d = abs(ri[ax][side] - rj[ax][side])
                        lim = body_min if "body" in (ki, kj) else acc_min
                        if d >= lim:
                            continue
                        # 겹친 넓이를 11x11 점으로 훑어, 두 면 모두 다른 상자 속에 묻히지 않은 점이 하나라도 있으면 보이는 면
                        hit = False
                        for u in range(11):
                            for v in range(11):
                                pt = [0, 0, 0]
                                for a, (l, h), f in zip(o, ov, (u / 10, v / 10)):
                                    pt[a] = l + (h - l) * (0.02 + 0.96 * f)
                                vis = 0
                                for idx, r in ((i, ri), (j, rj)):
                                    p2 = list(pt)
                                    p2[ax] = r[ax][side] + (1e-3 if side else -1e-3)
                                    if not inside(p2, {idx}):
                                        vis += 1
                                if vis == 2:
                                    hit = True
                                    break
                            if hit:
                                break
                        if hit:
                            bad.append((part, ax, side, round(d, 3), allb[i][1], allb[j][1]))
    return bad


if __name__ == "__main__":
    eng = sys.argv[1]
    if eng == "--check":
        nbad = 0
        for n, s in NINJA_CAST.items():
            for b in check_gaps(s):
                nbad += 1
                print(n, b)
        for n, s in NINJA_CAST.items():                       # 머릿결 수염: 얼굴 면 간격 + 입 가림
            if s.get("ng_hair", ("",))[0] == "old_knot":
                for b in beard_check(old_knot(s["seed"])):
                    nbad += 1
                    print(n, b)
        print("check:", len(NINJA_CAST), "cast,", nbad, "close faces")
        sys.exit(1 if nbad else 0)
    for n in (sys.argv[2:] or list(NINJA_CAST)):
        build(eng, n, NINJA_CAST[n])
