# -*- coding: utf-8 -*-
"""16편 "저주로 고양이가 된 전설의 검사" 소품 (전부 직접 모델링, 2026-12, 상업용 OK).

game_props(15편) 의 도우미(_mesh/_tube/_prism/_lathe/_text/_group/_plate/_clean)를 그대로 쓰고,
kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (ct_install.py 가 game_props 와 같은 방식으로 설치).
hammer / anvil / torch 는 15편 것과 이름이 같아 16편 엔진에서는 이 파일의 새 디자인으로 덮어쓴다.

바닥 z = 0, 앞 = +y (카메라 쪽), 1 스터드 = 캐릭터 키의 약 1/5. 글씨는 Black Han Sans (OFL, 상업용 OK).
기존 영화·애니·게임의 검·방패·마왕 무기 디자인과 닮지 않은 완전 창작 판타지 소품.

반짝임(z-fighting) 방지: 같은 방향 면은 0.04 이상 떨어뜨림. 판 위 무늬는 판에 반쯤 박아 0.04~0.06 돋게 하고,
감싸는 띠는 0.04 이상 크게. 반투명 재질 없음. 바닥에 깔리는 효과(그림자 얼룩·파동·먼지 고리) 없음.

손 소품 (+y = 몸에서 멀어지는 방향, 손잡이가 원점 근처, 15편 칼과 같은 grip/hold_rot):
- flex_sword: 단비의 휘는 검 (가는 은회색 날, 백 번 접은 물결 결 무늬, 구리 가드, 구리 고리 폼멜)
- flex_sword_bent: 휘는 검이 크게 휘어진 순간 (날이 +x 쪽으로 약 70도 굽음)
- flex_sword_silver: 은빛으로 타오르는 휘는 검 (날·결 무늬 발광, 날 둘레 은빛 불꽃 혀)
- heavy_sword: 두철의 두껍고 넓은 검 (검은 쇠, 가운데 홈, 네모난 무거운 가드, '두' 각인 원판)
- rusty_blade: 해골 기사의 녹슨 검 (이 빠진 날, 녹 얼룩), hammer: 단비의 대장장이 망치 (한쪽 평면, 한쪽 쐐기)
- skull_shield: 해골 기사 둥근 방패 (앞 +y, 손에 들 때 quest_scroll 처럼 세운 판; 바닥 z 0 에서 지름 2.2)
놓는 소품:
- sword_rack (벽 검 거치대 + 휘는 검 5자루, 뒷면 y 0), anvil (모루, 윗면 2.0), broken_sword (부러진 두철 검 두 조각, 바닥에 놓임)
- seal_stone / seal_stone_cracked (봉인석, 팔각 기둥 안쪽 지름 4.3 높이 12.3: 세트의 지름 4 높이 12 기둥을 겹치지 않고 감쌈)
- dark_bolt (검은 번개 기둥, 높이 26, 바닥 0.4 위에서 끝남), moon_slash (거대한 은빛 초승달, 폭 14 높이 16, 앞 +y)
- curse_ribbon (날아가는 검은 저주 띠 조각, 길이 약 2.6), door_broken (바닥에 흩어진 부서진 문짝 조각들)
- price_sign ('휘는 검' 나무 팻말, 매대 위에 세움, 높이 1.5), counter (계산대 윗면 2.4 + 고양이 방석, 방석 윗면 2.78)
- torch (밤 성문 세움 횃불, 높이 4.3), market_stall (천막 노점, 매대 윗면 2.4), rain_streaks (빗줄기 묶음 24x20x18)
"""
import math
import random

from game_props import (_mesh, _tube, _prism, _lathe, _text, _group, _plate, _round_rect, _clean)

# ------------------------------------------------------------------ 색
STEEL = "#b8c2cc"
STEEL_LT = "#e6edf3"
STEEL_DK = "#7d8894"
COPPER = "#b8642e"
COPPER_DK = "#7a3c18"
LEATHER = "#5a3420"
LEATHER_DK = "#3a2014"
WOOD = "#8a5a32"
WOOD_LT = "#b07a46"
WOOD_DK = "#5a3a20"
IRON = "#2f3238"
IRON2 = "#4b5058"
BLACK_STEEL = "#26292e"
RUST = "#9a4a1e"
RUST2 = "#6a3418"
BONE = "#e8dcc0"
BONE_DK = "#a89878"
STONE = "#7c7a74"
STONE_DK = "#5a5853"
STONE_LT = "#9a978f"
RUNE = "#bfe8ff"
RED_GLOW = "#ff2a1a"
SILVER_GLOW = "#e8f4ff"
SILVER_BLUE = "#a8d8ff"
CURSE = "#0e0b12"
CURSE_EDGE = "#7a2cff"
FIRE = "#ff6a1a"
FIRE2 = "#ffc84a"
INK = "#2a160a"


# ------------------------------------------------------------------ 휘는 검 날 (휘는 정도를 받는 마름모 단면 날)
def _bend_fn(y0, L, angle_deg):
    """날 길이 방향(+y)을 +x 쪽으로 angle 만큼 고르게 굽히는 좌표 변환."""
    if abs(angle_deg) < 1e-6:
        return lambda p: p
    A = math.radians(angle_deg)
    R = L / A

    def f(p):
        x, y, z = p
        s = y - y0
        if s <= 0:
            return p
        th = s / R
        return (R - (R - x) * math.cos(th), y0 + (R - x) * math.sin(th), z)
    return f


def _flex_blade(k, color, edge_col, line_col, bend=0.0, emit=0.0, edge_emit=0.0, line_emit=0.0, flame=False):
    """단비의 휘는 검 날: 길이 3.3, 폭 0.36, 두께 0.08 (가는 마름모 단면), 결 무늬 물결선 양면 각 3줄."""
    y0, L, w, th, tip, taper = 0.16, 3.3, 0.36, 0.08, 0.42, 0.8
    B = _bend_fn(y0, L, bend)
    n = 24
    verts, faces, rings = [], [], []
    for i in range(n + 1):
        t = i / n
        y = y0 + (L - tip) * t
        ww = w * (1 - (1 - taper) * t) / 2
        rings.append([len(verts) + j for j in range(4)])
        verts += [B((ww, y, 0)), B((0, y, th / 2)), B((-ww, y, 0)), B((0, y, -th / 2))]
    tipv = len(verts)
    verts.append(B((0, y0 + L, 0)))
    for i in range(n):
        A_, C = rings[i], rings[i + 1]
        for j in range(4):
            faces.append((A_[j], A_[(j + 1) % 4], C[(j + 1) % 4], C[j]))
    for j in range(4):
        faces.append((rings[-1][j], rings[-1][(j + 1) % 4], tipv))
    faces.append(tuple(rings[0][::-1]))
    _mesh(k, verts, faces, color, 0.16, emit, smooth=False)

    def half_w(y):
        t = min(max((y - y0) / (L - tip), 0.0), 1.0)
        return w * (1 - (1 - taper) * t) / 2

    def surf(x, y, sz):  # 마름모 면 위 높이 (x 위치) + 0.012 (반쯤 박힌 관이 0.04 돋음)
        hw = half_w(y)
        return sz * (th / 2 * (1 - abs(x) / hw) + 0.012)
    # 가장자리 빛선 (날 모서리를 감싸는 가는 관)
    for sd in (-1, 1):
        pts = []
        for i in range(17):
            y = y0 + 0.08 + (L - tip - 0.08) * i / 16 * 0.97
            pts.append(B((sd * half_w(y), y, 0)))
        _tube(k, pts, 0.022, edge_col, sides=8, rough=0.2, emit=edge_emit)
    # 백 번 접은 결 무늬: 날 면을 따라 흐르는 물결선 (면에 반쯤 박힘, 줄 사이 0.08)
    for sz in (-1, 1):
        for li, (xo, ph) in enumerate(((-0.09, 0.0), (0.0, 1.9), (0.09, 3.7))):
            pts = []
            for i in range(31):
                y = y0 + 0.22 + (L - tip - 0.45) * i / 30
                hw = half_w(y)
                x = xo * hw / (w / 2) + 0.025 * math.sin(y * 7.0 + ph) * hw / (w / 2)
                pts.append(B((x, y, surf(x, y, sz))))
            _tube(k, pts, 0.017, line_col, sides=6, rough=0.25, emit=line_emit)
    if flame:   # 은빛 불꽃 혀: 날 양 옆으로 솟아 끝으로 휨 (서로 0.5 간격)
        for i, yy in enumerate((0.9, 1.75, 2.5)):
            for sd in (-1, 1):
                big = (i + (sd > 0)) % 2 == 0
                Lh, r = (0.5, 0.075) if big else (0.36, 0.06)
                base = (sd * (half_w(yy) + 0.02), yy, 0)
                prof = [0.5, 0.9, 1.0, 0.8, 0.5, 0.25, 0.06]
                pts, rad = [], []
                for j, p in enumerate(prof):
                    u = j / (len(prof) - 1)
                    pts.append(B((base[0] + sd * Lh * u * (1 - u * 0.5), yy + Lh * u * u * 0.9, 0)))
                    rad.append(r * p)
                _tube(k, pts, rad, SILVER_BLUE, sides=10, emit=6.0)


def _flex_hilt(k, glow=False):
    """구리 가드 (곧은 막대 + 둥근 끝) + 가죽 감은 손잡이 + 구리 고리 폼멜."""
    gc, ge = (SILVER_BLUE, 3.0) if glow else (COPPER, 0.0)
    _tube(k, [(-0.5, 0.06, 0), (-0.25, 0.08, 0), (0, 0.08, 0), (0.25, 0.08, 0), (0.5, 0.06, 0)],
          [0.07, 0.085, 0.1, 0.085, 0.07], gc, sides=14, rough=0.3, emit=ge)
    for sx in (-1, 1):
        k.sphere(0.1, (sx * 0.52, 0.06, 0), gc, rough=0.3, emit=ge)
    k.cyl(0.1, 0.82, (0, -0.38, 0), LEATHER, rot=(90, 0, 0), sides=16, rough=0.8)
    for i in range(6):                                                # 감은 끈 (손잡이보다 0.04 큼)
        k.torus(0.1, 0.028, (0, -0.72 + i * 0.13, 0), LEATHER_DK, rot=(90, 0, 0), seg=18, ring=6, rough=0.8)
    k.cyl(0.13, 0.08, (0, -0.83, 0), COPPER_DK, rot=(90, 0, 0), sides=16, rough=0.35)
    k.torus(0.16, 0.05, (0, -1.0, 0), gc, rot=(0, 90, 0), seg=20, ring=8, rough=0.3, emit=ge)  # 고리 폼멜


def flex_sword(k, blade=STEEL):
    """단비의 휘는 검: 가는 은회색 날 + 백 번 접은 물결 결 무늬, 구리 가드, 구리 고리 폼멜."""
    _flex_blade(k, blade, STEEL_LT, "#8e9aa6")
    _flex_hilt(k)


def flex_sword_bent(k):
    """휘는 검이 해골 방패에 부딪혀 크게 휘어진 순간 (날이 +x 쪽으로 약 70도 굽음)."""
    _flex_blade(k, STEEL, STEEL_LT, "#8e9aa6", bend=70.0)
    _flex_hilt(k)


def flex_sword_silver(k):
    """은빛으로 타오르는 휘는 검: 날·결 무늬·가장자리 발광 + 날 둘레 은빛 불꽃 혀."""
    _flex_blade(k, "#dfeeff", "#ffffff", SILVER_BLUE, emit=2.5, edge_emit=8.0, line_emit=6.0, flame=True)
    _flex_hilt(k, glow=True)


# ------------------------------------------------------------------ 검 거치대
def sword_rack(k):
    """벽 검 거치대 (폭 6.0, 높이 5.4, 뒷면 y 0): 나무 판 + 아래 받침 선반 + 위 걸이 막대, 휘는 검 5자루 (칼끝 위)."""
    k.box((6.0, 0.24, 5.0), (0, 0.12, 2.9), WOOD_DK, rough=0.8, bevel=0.05)                 # 뒤 판 (앞면 y 0.24)
    for sx in (-1, 1):                                                                        # 양옆 기둥 (앞으로 더 나옴)
        k.box((0.36, 0.7, 5.4), (sx * 3.0, 0.35, 2.7), WOOD, rough=0.75, bevel=0.06)
    k.box((6.36, 0.9, 0.24), (0, 0.45, 0.62), WOOD, rough=0.75, bevel=0.05)                  # 아래 선반 (폼멜 받침)
    k.box((6.36, 0.5, 0.3), (0, 0.25, 5.25), WOOD, rough=0.75, bevel=0.05)                   # 위 갓
    tints = (STEEL, "#c2c8cf", "#aeb9c4", "#bcc5c8", "#b3bdc9")
    for i in range(5):
        x = -2.2 + i * 1.1
        # 걸이 받침 두 개 (가드 아래, 칼과 0.1 띄움)
        for sx in (-1, 1):
            k.cyl(0.06, 0.55, (x + sx * 0.32, 0.5, 1.72), IRON2, rot=(90, 0, 0), sides=10, rough=0.4)
        _group(k, lambda kk, c=tints[i]: flex_sword(kk, c), (x, 0.55, 0.74 + 1.13), rot=(90, 0, 0))


# ------------------------------------------------------------------ 두철의 검 / 부러진 검
def _heavy_blade_outline(L=3.4, w=0.74, tip=0.5, cut=None):
    """넓은 검 날 윤곽 (x, y). cut 이 있으면 y=cut 에서 들쭉날쭉 부러진 끝 (아래 조각)."""
    y0 = 0.2
    if cut is None:
        return [(w / 2, y0), (w / 2 * 0.92, y0 + L - tip), (0, y0 + L), (-w / 2 * 0.92, y0 + L - tip), (-w / 2, y0)]
    hw = w / 2 * (1 - 0.08 * (cut - y0) / (L - tip))
    jag = [(hw, cut), (hw * 0.5, cut + 0.18), (hw * 0.15, cut + 0.04), (-hw * 0.25, cut + 0.26), (-hw * 0.6, cut + 0.07),
           (-hw, cut + 0.15)]
    return [(w / 2, y0)] + jag + [(-w / 2, y0)]


def _heavy_tip_outline(cut, L=3.4, w=0.74, tip=0.5):
    """부러진 위 조각 윤곽 (아래 조각의 들쭉날쭉 선과 맞물림)."""
    y0 = 0.2
    hw = w / 2 * (1 - 0.08 * (cut - y0) / (L - tip))
    jag = [(-hw, cut + 0.15), (-hw * 0.6, cut + 0.07), (-hw * 0.25, cut + 0.26), (hw * 0.15, cut + 0.04),
           (hw * 0.5, cut + 0.18), (hw, cut)]
    return jag + [(w / 2 * 0.92, y0 + L - tip), (0, y0 + L), (-w / 2 * 0.92, y0 + L - tip)]


def _heavy_blade(k, outline, th=0.2, fuller_to=3.0):
    _prism(k, outline, th, BLACK_STEEL, "xy", 0.0, rough=0.3)
    # 날 세운 가장자리: 밝은 쇠 띠를 날 두께보다 얇게 (위아래 면에서 0.04 안쪽, 옆으로 0.04 바깥)
    ys = [p[1] for p in outline]
    ymin, ymax = min(ys), min(max(ys), fuller_to + 0.45)
    # 가운데 홈 (양면, 면에서 0.04 돋은 밝은 띠)
    for sz in (-1, 1):
        _prism(k, [(-0.08, 0.35), (0.08, 0.35), (0.08, min(fuller_to, ymax - 0.3)), (0, min(fuller_to, ymax - 0.3) + 0.15),
                   (-0.08, min(fuller_to, ymax - 0.3))], 0.08, IRON2, "xy", sz * th / 2, rough=0.35)


def _heavy_hilt(k):
    k.box((1.3, 0.26, 0.36), (0, 0.05, 0), IRON, rough=0.4, bevel=0.05)               # 네모난 무거운 가드
    for sx in (-1, 1):
        k.box((0.24, 0.34, 0.44), (sx * 0.62, 0.05, 0), IRON2, rough=0.4, bevel=0.05)
    k.cyl(0.13, 0.9, (0, -0.42, 0), "#4a2a1a", rot=(90, 0, 0), sides=12, rough=0.85)
    for i in range(4):
        k.torus(0.13, 0.035, (0, -0.76 + i * 0.22, 0), IRON2, rot=(90, 0, 0), seg=16, ring=6)
    k.cyl(0.22, 0.2, (0, -0.98, 0), IRON2, rot=(90, 0, 0), sides=8, rough=0.4)        # 팔각 폼멜
    _text(k, "두", (0, -1.1, 0), 0.22, "#c9a060", emit=0.6, yaw=180.0, extrude=0.03)   # 폼멜 끝 각인 (0.05 돋음)


def heavy_sword(k):
    """두철의 두꺼운 검: 넓고 두꺼운 검은 쇠 날 + 가운데 밝은 홈, 네모난 무거운 가드, 팔각 폼멜 끝 '두' 각인."""
    _heavy_blade(k, _heavy_blade_outline())
    _heavy_hilt(k)


def broken_sword(k):
    """부러진 두철의 검 두 조각 (바닥에 누움, 폭 약 2.6, 길이 3.6): 손잡이 쪽 조각 + 떨어진 칼끝 조각."""
    cut = 1.45

    def lower(kk):
        _heavy_blade(kk, _heavy_blade_outline(cut=cut), fuller_to=cut - 0.2)
        _heavy_hilt(kk)
    # 가드(높이 0.44)가 바닥에 닿게 옆으로 눕힘: 날 면이 위를 봄, 가드 밑면 z 0
    _group(k, lower, (-0.6, -0.6, 0.22), rot=(0, 0, -18))

    def upper(kk):
        _heavy_blade(kk, _heavy_tip_outline(cut), fuller_to=cut + 0.9)
    _group(k, upper, (0.9, -1.1, 0.1 + 0.002), rot=(0, 0, 32))


def rusty_blade(k):
    """해골 기사의 녹슨 검: 이 빠진 검은 쇠 날 + 녹 얼룩 (면에서 0.04 돋음), 휜 십자 가드, 천 감은 손잡이."""
    y0, L, w, th = 0.18, 3.1, 0.46, 0.12
    out = [(w / 2, y0), (w / 2 * 0.95, y0 + 0.8), (w / 2 * 0.7, y0 + 0.92), (w / 2 * 0.93, y0 + 1.05),
           (w / 2 * 0.9, y0 + 1.9), (w / 2 * 0.65, y0 + 2.0), (w / 2 * 0.86, y0 + 2.12), (w / 2 * 0.8, y0 + L - 0.5),
           (0.02, y0 + L), (-w / 2 * 0.82, y0 + L - 0.55), (-w / 2 * 0.86, y0 + 1.5), (-w / 2 * 0.6, y0 + 1.4),
           (-w / 2 * 0.9, y0 + 1.28), (-w / 2, y0)]
    _prism(k, out, th, "#4a4440", "xy", 0.0, rough=0.7)
    rnd = random.Random(16)
    for sz in (-1, 1):                                                      # 녹 얼룩 (면에 반쯤 박힌 납작한 판)
        for (cx, cy, r) in ((0.05, 0.7, 0.12), (-0.06, 1.6, 0.14), (0.04, 2.45, 0.1), (-0.08, 0.35, 0.08)):
            pts = []
            for i in range(9):
                a = 2 * math.pi * i / 9
                rr = r * rnd.uniform(0.7, 1.15)
                pts.append((cx + rr * math.cos(a), cy + rr * 1.5 * math.sin(a)))
            _prism(k, pts, 0.08, RUST if (cy * 10) % 2 < 1 else RUST2, "xy", sz * th / 2, rough=0.9)
    _tube(k, [(-0.55, 0.22, 0), (-0.3, 0.08, 0), (0, 0.06, 0), (0.3, 0.08, 0), (0.55, 0.22, 0)],
          [0.05, 0.08, 0.09, 0.08, 0.05], "#3a3430", sides=10, rough=0.6)
    k.cyl(0.1, 0.8, (0, -0.38, 0), "#4a3a2a", rot=(90, 0, 0), sides=12, rough=0.9)
    for i in range(4):
        k.torus(0.1, 0.032, (0, -0.7 + i * 0.19, 0), "#2a221a", rot=(90, 0, 0), seg=14, ring=6, rough=0.9)
    k.sphere(0.15, (0, -0.86, 0), "#3a3430", scale=(1, 0.8, 1), rough=0.6)


# ------------------------------------------------------------------ 망치 / 모루
def hammer(k):
    """단비의 대장장이 망치: 밝은 나무 자루 (+y 1.9), 구리 쇠테, 쇠 머리 (+x 평면 / -x 쐐기 페인)."""
    k.cyl(0.095, 1.95, (0, 0.38, 0), WOOD_LT, rot=(90, 0, 0), sides=14, rough=0.7)
    k.cyl(0.13, 0.62, (0, -0.28, 0), LEATHER, rot=(90, 0, 0), sides=14, rough=0.85)     # 손잡이 가죽
    k.cyl(0.14, 0.08, (0, -0.62, 0), COPPER, rot=(90, 0, 0), sides=14, rough=0.35)
    k.cyl(0.14, 0.12, (0, 1.12, 0), COPPER, rot=(90, 0, 0), sides=14, rough=0.35)        # 머리 아래 쇠테
    k.box((0.56, 0.4, 0.4), (0.06, 1.42, 0), IRON, rough=0.35, bevel=0.04)              # 머리 몸통
    k.cyl(0.24, 0.2, (0.4, 1.42, 0), IRON2, rot=(0, 90, 0), sides=8, rough=0.3)          # 때리는 면 (팔각)
    wedge = [(-0.22, -0.2), (-0.22, 0.2), (-0.62, 0.05), (-0.62, -0.05)]                  # 쐐기 페인 (-x)
    _prism(k, [(x, 1.42 + y) for x, y in wedge], 0.36, IRON, "xy", 0.0, rough=0.35)
    k.box((0.3, 0.46, 0.46), (0.02, 1.42, 0), COPPER_DK, rough=0.4, bevel=0.02)         # 머리 띠 (0.06 크게)


def anvil(k):
    """단비 대장간 모루 (윗면 2.0): 네모 나무 받침목 (쇠 띠 둘, 높이 1.05) 위에 쇠 모루 (뿔 +x, 꼬리 -x)."""
    k.box((1.5, 1.3, 1.05), (0, 0, 0.525), "#6e4a2c", rough=0.85, bevel=0.06)
    for z in (0.22, 0.85):                                                    # 쇠 띠 (나무보다 0.05 큼)
        k.box((1.6, 1.4, 0.14), (0, 0, z), IRON2, rough=0.45, bevel=0.02)
    _group(k, _anvil_top, (0, 0, 1.05))


def _anvil_top(k):
    """쇠 모루 몸 (높이 0.95): 옆 실루엣 판 + 뿔 + 받침 + 윗면 닳은 판."""
    sil = [(-1.15, 0.7), (-0.8, 0.66), (-0.45, 0.42), (-0.42, 0.2), (0.42, 0.2), (0.45, 0.42), (0.62, 0.62),
           (0.9, 0.62), (0.9, 0.95), (-1.15, 0.95)]
    _prism(k, sil, 0.8, IRON, "xz", 0.0, rough=0.38)
    _tube(k, [(0.88, 0, 0.8), (1.15, 0, 0.82), (1.4, 0, 0.86), (1.62, 0, 0.9)], [0.18, 0.13, 0.08, 0.02], IRON,
          sides=16, rough=0.38)
    k.box((1.2, 1.1, 0.2), (0, 0, 0.1), IRON2, rough=0.5, bevel=0.05)
    k.box((1.8, 0.68, 0.05), (-0.15, 0, 0.975), "#9aa3ae", rough=0.22, bevel=0.0)   # 윗면 (가장자리 0.06 안)
    k.box((0.13, 0.13, 0.08), (-0.85, 0, 0.96), "#141414", bevel=0.0)                 # 네모 구멍
    k.cyl(0.05, 0.08, (-0.6, 0, 0.96), "#141414", sides=12, bevel=0.0)                 # 둥근 구멍


# ------------------------------------------------------------------ 봉인석
def _oct(k, r_ap, z0, z1, color, rough=0.85, emit=0.0):
    """평평한 면이 +y 를 보는 팔각 기둥 (안쪽 반지름 r_ap)."""
    R = r_ap / math.cos(math.radians(22.5))
    pts = [(R * math.cos(math.radians(22.5 + 45 * i)), R * math.sin(math.radians(22.5 + 45 * i))) for i in range(8)]
    verts = [(x, y, z0) for x, y in pts] + [(x, y, z1) for x, y in pts]
    faces = [tuple(range(8))[::-1], tuple(range(8, 16))] + [(i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i) for i in range(8)]
    return _mesh(k, verts, faces, color, rough, emit, smooth=False)


def _oct_pt(r_ap, ang_deg, z, out=0.0):
    """팔각 기둥 면 위 점 (각도 ang, 0 = +x, 90 = +y 정면)."""
    a = math.radians(ang_deg)
    rel = ((ang_deg - 90.0 + 22.5) % 45.0) - 22.5
    r = r_ap / math.cos(math.radians(rel)) + out
    return (r * math.cos(a), r * math.sin(a), z)


SEAL_AP = 2.15          # 안쪽 반지름 (지름 4.3: 세트의 지름 4 기둥을 감쌈)


def _seal_body(k, cracked):
    ap = SEAL_AP
    _oct(k, ap + 0.45, 0.0, 0.8, STONE_DK)                                   # 받침 두 단
    _oct(k, ap + 0.25, 0.8, 1.4, STONE)
    _oct(k, ap, 1.4, 11.4, STONE_LT if not cracked else "#8c877f")          # 몸통
    _oct(k, ap + 0.22, 11.4, 11.9, STONE)                                    # 머리 갓
    _oct(k, ap - 0.4, 11.9, 12.3, STONE_DK)
    for z in (3.2, 9.6):                                                  # 돋을 띠 (몸보다 0.12 큼)
        _oct(k, ap + 0.12, z - 0.22, z + 0.22, STONE_DK)
    # 정면 룬 (면에 반쯤 박혀 0.06 돋음): 원 + 세로선 + 세모 셋 + 점 둘 (직접 만든 무늬)
    yf = ap
    glow = (RUNE, 3.5) if not cracked else ("#6a5a58", 0.0)
    _tube(k, [(1.05 * math.cos(2 * math.pi * i / 24), yf + 0.0, 6.6 + 1.05 * math.sin(2 * math.pi * i / 24))
              for i in range(25)], 0.07, glow[0], sides=8, emit=glow[1])
    _tube(k, [(0, yf, 5.2), (0, yf, 8.0)], 0.07, glow[0], sides=8, emit=glow[1])
    for i in range(3):
        a = math.radians(90 + 120 * i)
        cx, cz = 0.62 * math.cos(a), 6.6 + 0.62 * math.sin(a)
        tri = [(cx + 0.2 * math.cos(a + math.radians(d)), cz + 0.2 * math.sin(a + math.radians(d))) for d in (0, 120, 240)]
        _prism(k, tri, 0.12, glow[0], "xz", yf, emit=glow[1])
    for (x, z) in ((-0.9, 4.6), (0.9, 4.6), (-0.9, 8.6), (0.9, 8.6)):
        k.sphere(0.12, (x, yf, z), glow[0], emit=glow[1])
    # 옆면 짧은 룬 줄 (네 면)
    for ang in (45, 135, 0, 180):
        for j in range(3):
            z = 4.6 + j * 2.0
            p0 = _oct_pt(ap, ang - 6, z)
            p1 = _oct_pt(ap, ang + 6, z + 0.25)
            _tube(k, [p0, p1], 0.06, glow[0], sides=6, emit=glow[1])


def seal_stone(k):
    """봉인석 (팔각 돌기둥, 안쪽 지름 4.3, 높이 12.3): 받침 두 단, 돋을 띠 둘, 정면에 푸르게 빛나는 봉인 룬."""
    _seal_body(k, False)


def seal_stone_cracked(k):
    """금 간 봉인석: 룬 빛이 꺼지고, 정면과 옆면을 지그재그로 가르는 금에서 붉은 빛이 샘."""
    _seal_body(k, True)
    ap = SEAL_AP
    rnd = random.Random(11)

    def crack(a0, z0, a1, z1, n, r):
        pts = []
        for i in range(n + 1):
            t = i / n
            a = a0 + (a1 - a0) * t + (rnd.uniform(-7, 7) if 0 < i < n else 0)
            z = z0 + (z1 - z0) * t
            pts.append(_oct_pt(ap, a, z, 0.0))
        _tube(k, pts, [r * (0.5 + 0.5 * math.sin(math.pi * i / n)) + 0.03 for i in range(n + 1)], RED_GLOW,
              sides=8, emit=9.0)
        return pts
    main = crack(95, 11.3, 82, 1.6, 14, 0.13)
    crack(88, 8.4, 60, 6.0, 5, 0.08)
    crack(86, 5.2, 120, 3.4, 5, 0.08)
    crack(84, 9.8, 115, 10.8, 4, 0.07)
    crack(40, 10.5, 25, 6.5, 6, 0.08)
    crack(150, 9.0, 160, 4.0, 6, 0.08)
    # 머리 갓 깨진 조각 (갓 앞에 비스듬히 걸침)
    _group(k, lambda kk: kk.box((0.9, 0.5, 0.45), (0, 0, 0), STONE, rough=0.85, bevel=0.05),
           (0.6, ap + 0.38, 11.55), rot=(14, -20, 8))
    del main


# ------------------------------------------------------------------ 검은 번개 / 초승달 / 저주 띠
def dark_bolt(k):
    """검은 번개 기둥 (높이 26): 지그재그 검은 몸통 + 둘레 보라·붉은 빛 줄기, 곁가지 넷. 바닥 0.4 위에서 끝남."""
    rnd = random.Random(7)
    pts = []
    x = 0.0
    y = 0.0
    n = 14
    for i in range(n + 1):
        z = 26.0 - (26.0 - 0.4) * i / n
        if 0 < i < n:
            x += rnd.uniform(-1.1, 1.1)
            y += rnd.uniform(-0.5, 0.5)
            x = max(-2.2, min(2.2, x))
        else:
            x, y = (x if i else 0.0), (y if i else 0.0)
        if i == n:
            x, y = 0.0, 0.0
        pts.append((x, y, z))
    rad = [0.42 if 0 < i < n else 0.12 for i in range(n + 1)]
    _tube(k, pts, rad, CURSE, sides=10, rough=0.9, emit=0.0)
    # 둘레를 휘감는 가는 빛 줄기 (몸통 표면에서 0.1 바깥 나선)
    for c, col, em in ((0, CURSE_EDGE, 7.0), (1, "#ff2a5a", 6.0)):
        sp = []
        for i in range(n * 6 + 1):
            t = i / (n * 6)
            f = t * n
            j = min(int(f), n - 1)
            u = f - j
            p = [pts[j][d] * (1 - u) + pts[j + 1][d] * u for d in range(3)]
            a = t * 2 * math.pi * 9 + c * math.pi
            rr = 0.5 if 0.03 < t < 0.97 else 0.2
            sp.append((p[0] + rr * math.cos(a), p[1] + rr * math.sin(a), p[2]))
        _tube(k, sp, 0.05, col, sides=6, emit=em)
    # 곁가지 (검은 몸 + 보라 끝)
    for (j, dx) in ((3, 1), (6, -1), (9, 1), (11, -1)):
        p = pts[j]
        b = [p]
        bx, bz = p[0], p[2]
        for m in range(4):
            bx += dx * rnd.uniform(0.6, 1.1)
            bz -= rnd.uniform(0.6, 1.2)
            b.append((bx, p[1] + rnd.uniform(-0.2, 0.2), bz))
        _tube(k, b, [0.22, 0.16, 0.11, 0.07, 0.03], CURSE, sides=8, rough=0.9)
        _tube(k, [(q[0], q[1] + 0.0, q[2] + 0.0) for q in b[2:]], [0.12, 0.09, 0.04], CURSE_EDGE, sides=6, emit=6.0)


def moon_slash(k):
    """거대한 은빛 초승달 베기 (폭 약 14, 높이 16, 앞 +y): 흰 빛 몸통 + 뒤 푸른 빛 테두리판 + 꼬리 빛줄기."""
    def crescent(R, r, off, n=48, a0=-80, a1=80):
        outer = [(R * math.cos(math.radians(a)), R * math.sin(math.radians(a))) for a in
                 [a0 + (a1 - a0) * i / n for i in range(n + 1)]]
        # 안쪽 원 (중심을 -x 로 off 만큼): 두 끝점을 지나도록 반지름 r 은 계산값 사용
        inner = []
        for i in range(n + 1):
            a = math.radians(a1 - (a1 - a0) * i / n)
            px, pz = R * math.cos(a), R * math.sin(a)
            # 같은 높이 비율로 안쪽 호 위 점
            t = pz / (R * math.sin(math.radians(a1)))
            zz = pz
            xx = -off + math.sqrt(max(r * r - zz * zz, 0.0))
            inner.append((min(xx, px - 0.05) if abs(t) < 0.999 else px, zz))
        return outer + inner[1:-1]
    # 초승달 (오른쪽으로 볼록, 세로로 세움): 중심 z 8
    R = 8.0
    core = [(x * 0.85, 8.0 + z) for x, z in crescent(R, 8.2, 3.2)]
    halo = [(x * 0.85, 8.0 + z * 1.0) for x, z in crescent(R + 0.6, 8.0, 2.6, a0=-82, a1=82)]
    _prism(k, halo, 0.3, SILVER_BLUE, "xz", -0.25, rough=0.3, emit=4.0)      # 뒤 빛판 (앞면 y -0.1)
    _prism(k, core, 0.4, SILVER_GLOW, "xz", 0.1, rough=0.2, emit=9.0)        # 몸통 (앞면 y 0.3)
    # 바깥 호를 따라 흰 빛 테 (몸통 가장자리를 감싸는 관)
    edge = [(R * math.cos(math.radians(a)) * 0.85, 0.1, 8.0 + R * math.sin(math.radians(a))) for a in range(-76, 77, 4)]
    _tube(k, edge, 0.16, "#ffffff", sides=10, emit=10.0)


def curse_ribbon(k):
    """검은 저주 띠 조각 (길이 약 2.6, 폭 0.36): 꼬이며 물결치는 검은 띠 + 가장자리 보라 빛선."""
    n = 30
    verts, faces = [], []
    W, T = 0.36, 0.05
    edges = ([], [])
    for i in range(n + 1):
        t = i / n
        x = -1.3 + 2.6 * t
        y = 0.25 * math.sin(t * math.pi * 2.2)
        z = 0.9 + 0.35 * math.sin(t * math.pi * 1.6 + 0.5)
        tw = t * math.pi * 1.3
        nz, ny = math.cos(tw), math.sin(tw)              # 폭 방향 (yz 평면에서 꼬임)
        wn = W * (0.35 + 0.65 * math.sin(math.pi * min(1.0, t * 1.15 + 0.05)))   # 끝이 가늘어짐
        tz, ty = -ny, nz                                  # 두께 방향
        for (a, b) in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
            verts.append((x, y + a * ny * wn / 2 + b * ty * T / 2, z + a * nz * wn / 2 + b * tz * T / 2))
        edges[0].append((x, y + ny * wn / 2, z + nz * wn / 2))
        edges[1].append((x, y - ny * wn / 2, z - nz * wn / 2))
    for i in range(n):
        for j in range(4):
            a, b = i * 4 + j, i * 4 + (j + 1) % 4
            faces.append((a, b, b + 4, a + 4))
    faces.append((0, 1, 2, 3)[::-1])
    faces.append(tuple(n * 4 + j for j in range(4)))
    _mesh(k, verts, faces, CURSE, 0.8, 0.0, smooth=False)
    for e in edges:
        _tube(k, e, 0.035, CURSE_EDGE, sides=6, emit=6.0)
    # 띠 끝에서 흩어지는 작은 조각 셋
    for (x, y, z, r) in ((1.55, 0.1, 1.2, 0.09), (1.8, -0.1, 1.0, 0.06), (1.7, 0.2, 1.45, 0.05)):
        k.sphere(r, (x, y, z), CURSE_EDGE, scale=(1.4, 0.4, 0.8), emit=5.0)


# ------------------------------------------------------------------ 부서진 문짝
def door_broken(k):
    """부서진 나무 문짝 조각들 (바닥에 흩어짐, 약 5x4): 들쭉날쭉 끝의 판자 다섯 + 쇠 띠 조각 + 경첩."""
    pieces = [  # (x, y, yaw, length, width, 끝 들쭉날쭉 시드, 기울기)
        (-1.3, 0.2, 12, 2.6, 0.62, 1, (0, 4, 0)), (0.2, -0.9, -35, 2.0, 0.6, 2, (3, 0, 0)),
        (1.4, 0.6, 70, 1.5, 0.58, 3, (0, -5, 0)), (-0.4, 1.4, -8, 1.2, 0.6, 4, (-4, 0, 0)),
        (1.6, -1.4, 20, 1.0, 0.55, 5, (0, 3, 0))]
    for (x, y, yaw, L, Wd, sd, tilt) in pieces:
        def plank(kk, L=L, Wd=Wd, sd=sd):
            r = random.Random(sd)
            pts = [(-L / 2, -Wd / 2), (L / 2 - r.uniform(0, 0.25), -Wd / 2)]
            for j in range(1, 5):
                pts.append((L / 2 + r.uniform(-0.3, 0.1) * (j % 2 * 2 - 0.5), -Wd / 2 + Wd * j / 5))
            pts.append((L / 2 - r.uniform(0, 0.3), Wd / 2))
            pts.append((-L / 2 + r.uniform(0, 0.2), Wd / 2))
            for j in range(4, 0, -1):
                pts.append((-L / 2 - r.uniform(-0.15, 0.2) * (j % 2), -Wd / 2 + Wd * j / 5))
            _prism(kk, pts, 0.2, WOOD if sd % 2 else "#7a4e2c", "xy", 0.1, rough=0.85)
            # 나뭇결 홈 (면에 반쯤 박힌 가는 관, 0.03 돋음)
            for gy in (-0.15, 0.12):
                _tube(kk, [(-L / 2 + 0.25, gy * Wd, 0.2 + 0.0), (L / 2 - 0.45, gy * Wd, 0.2)], 0.025, WOOD_DK, sides=6)
            if sd in (1, 2):   # 쇠 띠 (판자 위 0.05 돋음) + 못
                k_ = kk
                k_.box((0.22, Wd + 0.08, 0.1), (-L / 2 + 0.5, 0, 0.2), IRON2, rough=0.5, bevel=0.02)
                for s in (-1, 1):
                    k_.sphere(0.05, (-L / 2 + 0.5, s * Wd * 0.3, 0.26), IRON)
        _group(k, plank, (x, y, 0.0), rot=(tilt[0], tilt[1], yaw))
    # 부러진 경첩 조각
    _group(k, lambda kk: (kk.box((0.5, 0.16, 0.06), (0, 0, 0.03), IRON2, rough=0.4, bevel=0.01),
                          kk.cyl(0.07, 0.18, (0.27, 0, 0.07), IRON, rot=(90, 0, 0), sides=10)),
           (-1.9, -1.3, 0.0), rot=(0, 0, 40))


# ------------------------------------------------------------------ 해골 방패
def skull_shield(k):
    """해골 기사 둥근 방패 (지름 2.2, 앞 +y, 바닥 z 0 에서 세움): 녹슨 검은 쇠 + 테 + 가운데 뿔 돌기 + 뼈 무늬."""
    zc, R = 1.1, 1.1
    # 앞으로 볼록한 방패 몸 (회전체를 y 축으로 눕힘)
    ob = _lathe(k, [(0.0, 0.0), (R * 0.98, 0.0), (R, 0.06), (R * 0.85, 0.2), (R * 0.5, 0.3), (0.0, 0.34)], "#3a3532",
                sides=40, rough=0.65)
    ob.rotation_euler = (math.radians(-90), 0, 0)
    ob.location = (0, -0.05, zc)
    k.torus(R - 0.02, 0.08, (0, 0.0, zc), "#5a4a3e", rot=(90, 0, 0), seg=40, ring=8, rough=0.6)   # 테
    for i in range(8):                                                  # 테 징
        a = 2 * math.pi * i / 8 + 0.2
        k.sphere(0.07, ((R - 0.17) * math.cos(a), 0.08, zc + (R - 0.17) * math.sin(a)), IRON2, rough=0.4)
    # 가운데 뿔 돌기 (umbo, 둥근 판 + 원뿔)
    k.cyl(0.28, 0.14, (0, 0.27, zc), "#4a423c", rot=(-90, 0, 0), sides=20, rough=0.5)
    k.cyl(0.2, 0.32, (0, 0.46, zc), BONE_DK, rot=(-90, 0, 0), r2=0.02, sides=16, rough=0.6)
    # 뼈 무늬: 엇갈린 뼈 두 개 (방패 면 위에 떠 있지 않게 면 높이에 맞춰 박음)
    for s in (-1, 1):
        a = math.radians(45 * s)
        p0 = (-0.72 * math.cos(a), 0.0, -0.72 * math.sin(a))
        p1 = (0.72 * math.cos(a), 0.0, 0.72 * math.sin(a))

        def yfront(px, pz):
            rr = math.hypot(px, pz) / R
            return -0.05 + 0.34 * max(0.0, 1 - rr ** 2) * 0.9 + 0.02
        pts = []
        for i in range(9):
            t = i / 8
            px, pz = p0[0] + (p1[0] - p0[0]) * t, p0[2] + (p1[2] - p0[2]) * t
            if math.hypot(px, pz) < 0.32:
                continue
            pts.append((px, yfront(px, pz), zc + pz))
        # 가운데 돌기로 끊기므로 두 토막
        half = len(pts) // 2
        for seg in (pts[:half], pts[half:]):
            if len(seg) >= 2:
                _tube(k, seg, 0.055, BONE, sides=8, rough=0.6)
        for e in (p0, p1):                                              # 뼈 끝 혹 둘
            for d in (-1, 1):
                ex = e[0] + d * 0.08 * math.sin(a)
                ez = e[2] - d * 0.08 * math.cos(a)
                k.sphere(0.075, (ex, yfront(ex, ez), zc + ez), BONE, rough=0.6)
    # 뒤쪽 손잡이 띠
    k.box((0.9, 0.12, 0.14), (0, -0.2, zc), LEATHER_DK, rough=0.8, bevel=0.03)


# ------------------------------------------------------------------ 팻말 / 계산대 / 노점 / 횃불
def price_sign(k):
    """단비 노점 '휘는 검' 나무 팻말 (매대 위에 세움, 폭 1.7, 높이 1.5): 판 + 받침 다리 + 칼 그림 + 글씨."""
    k.box((0.14, 0.5, 0.12), (-0.55, -0.05, 0.06), WOOD_DK, rough=0.8, bevel=0.03)          # 받침 발
    k.box((0.14, 0.5, 0.12), (0.55, -0.05, 0.06), WOOD_DK, rough=0.8, bevel=0.03)
    for sx in (-1, 1):
        k.box((0.1, 0.1, 1.2), (sx * 0.55, -0.05, 0.62), WOOD_DK, rough=0.8, bevel=0.02)
    _plate(k, 1.7, 0.95, 0.1, WOOD_LT, 0, 0.05, 0.98, r=0.12, rough=0.8)                    # 판 (앞면 y 0.1)
    _text(k, "휘는 검", (0, 0.13, 1.1), 0.36, INK, emit=0.3, extrude=0.03)
    # 휜 칼 그림 (판에 반쯤 박힌 관)
    pts = [(-0.55 + 1.1 * i / 10, 0.1, 0.74 + 0.08 * math.sin(math.pi * i / 10)) for i in range(11)]
    _tube(k, pts, 0.03, "#5a6a78", sides=6)
    _tube(k, [(-0.6, 0.1, 0.66), (-0.6, 0.1, 0.84)], 0.035, COPPER, sides=6)
    for s in (-1, 1):                                                    # 못
        k.sphere(0.04, (s * 0.7, 0.11, 1.3), IRON2)


def counter(k):
    """단비 대장간 계산대 (길이 4.0, 깊이 1.6, 윗면 2.4) + 고양이 방석 (지름 1.5, 윗면 2.78, 중심 (1.0, -0.05))."""
    k.box((3.8, 1.4, 2.2), (0, 0, 1.1), WOOD, rough=0.8, bevel=0.05)                  # 몸통
    k.box((4.0, 1.6, 0.2), (0, 0, 2.3), WOOD_DK, rough=0.7, bevel=0.04)               # 윗판 (윗면 2.4)
    k.box((3.9, 1.5, 0.12), (0, 0, 0.06), WOOD_DK, rough=0.85, bevel=0.03)            # 굽
    for x in (-1.3, 0.0, 1.3):                                                        # 앞판 판자 무늬 (0.05 돋음 띠)
        k.box((0.1, 0.1, 1.9), (x + 0.62, 0.7, 1.15), WOOD_DK, rough=0.85, bevel=0.02)
    k.box((3.9, 0.1, 0.16), (0, 0.72, 1.85), IRON2, rough=0.5, bevel=0.02)            # 쇠 띠
    k.box((3.9, 0.1, 0.16), (0, 0.72, 0.45), IRON2, rough=0.5, bevel=0.02)
    # 방석: 둥근 쿠션 (회전체) + 가운데 단추 + 네 귀 술
    _lathe(k, [(0.0, 0.0), (0.68, 0.0), (0.75, 0.08), (0.76, 0.18), (0.7, 0.3), (0.45, 0.37), (0.0, 0.38)],
           "#b0402e", center=(1.0, -0.05, 2.4), sides=32, rough=0.9)
    k.torus(0.74, 0.045, (1.0, -0.05, 2.58), "#e0b050", seg=32, ring=6, rough=0.6)       # 금실 테 (옆면 바깥)
    k.cyl(0.08, 0.06, (1.0, -0.05, 2.79), "#e0b050", sides=12, rough=0.5)
    # 작은 동전 상자 (왼쪽)
    k.box((0.7, 0.5, 0.36), (-1.3, -0.2, 2.58), WOOD_LT, rough=0.75, bevel=0.04)
    k.box((0.76, 0.56, 0.08), (-1.3, -0.2, 2.8), WOOD_DK, rough=0.7, bevel=0.02)


def market_stall(k, cloth=("#c8462e", "#f0e2c0")):
    """장터 천막 노점 (폭 5, 깊이 2.6, 매대 윗면 2.4, 지붕 꼭대기 6.4): 나무 매대 + 기둥 넷 + 줄무늬 천 지붕 + 물건."""
    k.box((4.6, 1.8, 2.2), (0, 0, 1.1), WOOD, rough=0.8, bevel=0.05)
    k.box((4.8, 2.0, 0.2), (0, 0, 2.3), WOOD_DK, rough=0.75, bevel=0.04)
    for x in (-1.5, 0.0, 1.5):
        k.box((0.1, 0.1, 2.0), (x + 0.75, 0.92, 1.1), WOOD_DK, rough=0.85, bevel=0.02)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.cyl(0.1, 5.6, (sx * 2.35, sy * 1.15, 2.8), WOOD_DK, sides=10, rough=0.8)
    # 지붕: 앞뒤로 비스듬한 줄무늬 천 (줄마다 두께를 달리해 윗면이 0.04 이상 어긋남)
    n = 8
    for i in range(n):
        x0 = -2.7 + 5.4 * i / n
        x1 = -2.7 + 5.4 * (i + 1) / n
        th = 0.1 if i % 2 else 0.16
        col = cloth[i % 2]
        for sy in (-1, 1):
            pts = [(0.0, 6.4), (sy * 1.7, 5.2), (sy * 1.7, 5.2 - th), (0.0, 6.4 - th)]
            ob = _prism(k, [(p[0], p[1]) for p in pts], x1 - x0 - 0.004, col, "yz", (x0 + x1) / 2, rough=0.85)
            del ob
        # 앞 처마 물결 (삼각 깃)
        _prism(k, [(x0 + 0.02, 5.08), (x1 - 0.02, 5.08), ((x0 + x1) / 2, 4.65)], 0.05, col, "xz", 1.72, rough=0.85)
    k.cyl(0.08, 5.6, (0, 0, 6.35), WOOD_DK, rot=(0, 90, 0), sides=10, rough=0.8)          # 용마루
    # 매대 위 물건: 사과 바구니, 천 두루마리, 작은 단지
    k.cyl(0.45, 0.35, (-1.5, 0.1, 2.58), "#9a6a3a", sides=16, r2=0.55, rough=0.85)
    for i in range(6):
        a = 2 * math.pi * i / 6
        k.sphere(0.14, (-1.5 + 0.25 * math.cos(a), 0.1 + 0.25 * math.sin(a), 2.8), "#d0302a", rough=0.5)
    k.sphere(0.14, (-1.5, 0.1, 2.88), "#e04030", rough=0.5)
    for i, c in enumerate(("#3a6ab0", "#e0b040", "#4a9a5a")):
        k.cyl(0.18, 1.0, (0.4 + i * 0.4, -0.2, 2.58), c, rot=(90, 0, 0), sides=14, rough=0.85)
    k.cyl(0.25, 0.5, (1.8, 0.2, 2.65), "#c08a5a", sides=16, r2=0.15, rough=0.6)


def torch(k):
    """밤 성문 세움 횃불 (높이 4.3): 돌 받침 + 쇠 기둥 + 쇠 바구니 (세로 살 여섯) + 장작 + 불꽃 혀 다섯."""
    k.cyl(0.55, 0.4, (0, 0, 0.2), STONE_DK, sides=8, rough=0.9, bevel=0.05)
    k.cyl(0.42, 0.2, (0, 0, 0.5), STONE, sides=8, rough=0.9, bevel=0.04)
    k.cyl(0.1, 2.8, (0, 0, 2.0), IRON, sides=12, rough=0.45)
    for z in (1.0, 2.4):
        k.cyl(0.15, 0.12, (0, 0, z), IRON2, sides=12, rough=0.4)
    k.cyl(0.42, 0.1, (0, 0, 3.4), IRON2, sides=16, rough=0.4)                          # 바구니 바닥
    k.torus(0.5, 0.04, (0, 0, 3.92), IRON2, seg=24, ring=6)                             # 바구니 테
    for i in range(6):
        a = 2 * math.pi * i / 6
        _tube(k, [(0.4 * math.cos(a), 0.4 * math.sin(a), 3.4), (0.5 * math.cos(a), 0.5 * math.sin(a), 3.92)], 0.035,
              IRON2, sides=6)
    for i in range(3):                                                                  # 장작
        a = math.pi * i / 3
        k.cyl(0.08, 0.7, (0, 0, 3.6), WOOD_DK, rot=(80, 0, math.degrees(a)), sides=8, rough=0.85)
    k.sphere(0.32, (0, 0, 3.85), FIRE2, scale=(1, 1, 1.3), emit=8.0)
    for i in range(5):
        a = 2 * math.pi * i / 5 + 0.3
        b = (0.2 * math.cos(a), 0.2 * math.sin(a), 3.75)
        h = 0.45 + 0.12 * (i % 3)
        _tube(k, [b, (b[0] * 1.25, b[1] * 1.25, 3.95 + 0.05 * i), (b[0] * 0.5, b[1] * 0.5, 4.0 + h * 0.6),
                  (0.03 * math.cos(a), 0.03 * math.sin(a), 4.0 + h)], [0.16, 0.15, 0.08, 0.01],
              FIRE if i % 2 == 0 else "#ff8a2a", sides=10, emit=5.5)


def rain_streaks(k):
    """빗줄기 묶음 (x -12..12, y -6..14, z 0.6..18.6): 살짝 비스듬한 불투명 가는 선 (세모 단면, 두께 0.05, 길이 1.3).
    연출에서 이 소품을 아래로 6 만큼 1초에 내리고 되감아 반복하면 빗줄기가 내린다 (z 6 마다 같은 배치 반복)."""
    rnd = random.Random(42)
    verts, faces = [], []
    pos = []
    for i in range(900):
        x, y = rnd.uniform(-12, 12), rnd.uniform(-6, 14)
        z = rnd.uniform(0.6, 6.6)
        pos.append((x, y, z))
    for (x, y, z0) in pos:
        for rep in range(3):                       # 높이 6 마다 같은 배치 (되감을 때 이음매 없음)
            z = z0 + rep * 6.0
            L = 1.3
            dx = 0.18                              # 바람에 살짝 비스듬
            b = len(verts)
            r = 0.028
            for (ox, oy) in ((r, 0), (-r * 0.5, r * 0.87), (-r * 0.5, -r * 0.87)):
                verts.append((x + ox, y + oy, z))
                verts.append((x + ox + dx, y + oy, z + L))
            for j in range(3):
                a0, a1 = b + j * 2, b + ((j + 1) % 3) * 2
                faces.append((a0, a1, a1 + 1, a0 + 1))
            faces.append((b, b + 2, b + 4))
            faces.append((b + 1, b + 5, b + 3))
    _mesh(k, verts, faces, "#b8c8dc", 0.4, 0.6, smooth=False)


# ------------------------------------------------------------------ 등록
NAMES = ("flex_sword flex_sword_bent flex_sword_silver sword_rack heavy_sword broken_sword rusty_blade hammer anvil "
         "seal_stone seal_stone_cracked dark_bolt moon_slash curse_ribbon door_broken skull_shield price_sign counter "
         "market_stall torch rain_streaks").split()
BUILDERS = {n: _clean(globals()[n]) for n in NAMES}

_SW = dict(hand=True, grip=(0.0, 0.0, -2.25), hold_rot=(-90.0, 0.0, 0.0))
SIZES = {
    "flex_sword": dict(size=(1.1, 4.5, 0.3), **_SW), "flex_sword_bent": dict(size=(3.6, 3.6, 0.3), **_SW),
    "flex_sword_silver": dict(size=(2.4, 4.5, 0.4), **_SW), "heavy_sword": dict(size=(1.5, 4.8, 0.5), **_SW),
    "rusty_blade": dict(size=(1.2, 4.3, 0.3), **_SW),
    "hammer": dict(size=(1.1, 2.1, 0.5), hand=True, grip=(0.0, 0.0, -1.0), hold_rot=(-90.0, 0.0, 0.0)),
    "skull_shield": dict(size=(2.3, 0.9, 2.3), hand=True),
    "sword_rack": dict(size=(6.4, 1.0, 5.4)), "anvil": dict(size=(2.9, 1.4, 2.0)),
    "broken_sword": dict(size=(3.0, 3.8, 0.5)), "seal_stone": dict(size=(5.4, 5.4, 12.3)),
    "seal_stone_cracked": dict(size=(5.4, 5.4, 12.3)), "dark_bolt": dict(size=(7.0, 2.0, 26.0)),
    "moon_slash": dict(size=(14.0, 1.2, 16.5)), "curse_ribbon": dict(size=(3.4, 0.8, 1.8)),
    "door_broken": dict(size=(5.0, 4.0, 0.6)), "price_sign": dict(size=(1.8, 0.6, 1.5)),
    "counter": dict(size=(4.0, 1.6, 2.8)), "market_stall": dict(size=(5.4, 3.5, 6.5)),
    "torch": dict(size=(1.1, 1.1, 4.6)), "rain_streaks": dict(size=(24.5, 20.0, 18.6)),
}
