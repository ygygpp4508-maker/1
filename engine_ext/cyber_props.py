# -*- coding: utf-8 -*-
"""6편 사이버 도시 소품 (proplib 확장, 전부 직접 모델링). kingdom_props.py 끝에서 BUILDERS / SIZES 에 합쳐진다.

- score_*: 머리 위에 뜨는 홀로그램 신용 점수 (7세그먼트 발광 숫자, +y 카메라 쪽을 봄)
- police_drone / sec_drone / clean_drone, toto (청소 로봇) / toto_heart / toto_broken
- laser_gate(_open), maglev (공중 열차), holo_files / holo_stamp, chip_big, necklace_open, mirror_ok / mirror_warn,
  ledger_board, ad_board, law_board, timer_24 / timer_1h, shoes_left, wine_glass(_broken), photo_holo, vip_gate
"""
import math
import os

GOLD = "#ffcf5a"
CYAN = "#2ef2ff"
RED = "#ff3b4e"
GREEN = "#5bff9a"
NAVY = "#1b2030"

SEG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgecd", "7": "abc",
       "8": "abcdefg", "9": "abcfgd", "-": "g", ":": ":", "+": "+"}


def _digits(k, s, color, h=1.0, z0=0.0, emit=7.0, y=0.0, x0=None):
    """7세그먼트 숫자열 (가운데 정렬). h: 글자 높이."""
    w, t = h * 0.5, h * 0.12
    adv = w + h * 0.28
    n = len(s)
    x = -(n - 1) * adv / 2 if x0 is None else x0
    for ch in s:                                  # 카메라(+y)에서 보면 화면 오른쪽이 -x: 글자를 -x 쪽으로 진행, 모양도 좌우 반전
        segs = SEG.get(ch, "")
        if segs == ":":
            for dz in (0.25, 0.75):
                k.box((t, 0.06, t), (-x, y, z0 + h * dz), color, emit=emit, bevel=0.0)
        elif segs == "+":
            k.box((w, 0.06, t), (-x, y, z0 + h / 2), color, emit=emit, bevel=0.0)
            k.box((t, 0.06, w), (-x, y, z0 + h / 2), color, emit=emit, bevel=0.0)
        else:
            pos = {"a": (0, h, 1), "g": (0, h / 2, 1), "d": (0, 0, 1),
                   "f": (-w / 2, h * 0.75, 0), "b": (w / 2, h * 0.75, 0), "e": (-w / 2, h * 0.25, 0),
                   "c": (w / 2, h * 0.25, 0)}
            for sg in segs:
                dx, dz, horiz = pos[sg]
                if horiz:
                    k.box((w, 0.06, t), (-(x + dx), y, z0 + dz), color, emit=emit, bevel=0.0)
                else:
                    k.box((t, 0.06, h / 2), (-(x + dx), y, z0 + dz), color, emit=emit, bevel=0.0)
        x += adv
    return n * adv


def _score(text, color, plate=True):
    def b(k):
        wd = _digits(k, text, color, h=0.8, z0=0.0)
        if plate:
            k.box((wd + 0.5, 0.04, 1.25), (0, -0.06, 0.4), "#0b1020", emit=0.0, bevel=0.0)
            k.box((wd + 0.6, 0.05, 0.06), (0, -0.04, -0.25), color, emit=4.0, bevel=0.0)
            k.box((0.18, 0.05, 0.18), (0, -0.04, -0.42), color, emit=4.0, bevel=0.0, rot=(0, 45, 0))
    return b


SCORES = {"score_820": ("820", CYAN), "score_0": ("0", RED), "score_9999": ("9999", GOLD), "score_1000": ("1000", CYAN),
          "score_5000": ("5000", "#a45bff"), "score_p5": ("+5", GREEN), "score_m10": ("-10", RED),
          "score_5000g": ("5000", GOLD), "score_100": ("100", RED), "score_650": ("650", CYAN),
          "score_730": ("730", CYAN), "score_910": ("910", CYAN), "score_480": ("480", CYAN), "score_9999r": ("9999", RED),
          "score_820g": ("820", GREEN), "score_1200": ("1200", CYAN), "score_560": ("560", CYAN)}


def _text(k, body, loc, size, color, emit=6.0, yaw=0.0):
    import bpy
    import cyber_kit as C
    ob = C.text(body, loc, size, color, emit=emit, yaw=yaw)
    ob.parent = k.root
    return ob


# ------------------------------------------------------------------ 드론 / 로봇
def police_drone(k):
    """경찰 드론: 납작한 남색 몸통, 4개 프로펠러 팔, 빨강/파랑 경광등, 앞(+y)에 붉은 렌즈."""
    k.box((2.2, 2.2, 0.7), (0, 0, 0), NAVY, rough=0.3, bevel=0.15)
    k.box((1.4, 1.4, 0.4), (0, 0, 0.5), "#2a3044", rough=0.3, bevel=0.1)
    for a in (45, 135, 225, 315):
        r = math.radians(a)
        k.box((1.8, 0.25, 0.2), (1.2 * math.cos(r), 1.2 * math.sin(r), 0.1), "#3a4258", rot=(0, 0, a), bevel=0.04)
        k.cyl(0.8, 0.06, (2.0 * math.cos(r), 2.0 * math.sin(r), 0.3), "#9aa6b8", sides=16, rough=0.3)
    k.box((0.5, 0.3, 0.25), (-0.45, 0, 0.8), "#ff2a3a", emit=10.0, bevel=0.05)
    k.box((0.5, 0.3, 0.25), (0.45, 0, 0.8), "#2a6bff", emit=10.0, bevel=0.05)
    k.cyl(0.32, 0.2, (0, 1.12, -0.05), RED, rot=(90, 0, 0), emit=9.0, sides=16)
    _text(k, "POLICE", (0, 1.13, 0.25), 0.22, "#ffffff", emit=4.0)


def sec_drone(k):
    """벨로라 보안 드론: 흰 몸통 + 금색 띠, 붉은 눈."""
    k.sphere(0.9, (0, 0, 0), "#e9edf3", scale=(1.2, 1.2, 0.7), rough=0.25)
    k.box((2.3, 0.3, 0.2), (0, 0, 0), GOLD, bevel=0.05)
    for sx in (-1, 1):
        k.cyl(0.6, 0.06, (sx * 1.5, 0, 0.35), "#9aa6b8", sides=16)
    k.cyl(0.26, 0.2, (0, 0.95, 0.05), RED, rot=(90, 0, 0), emit=10.0, sides=16)


def clean_drone(k):
    k.box((1.6, 1.0, 0.5), (0, 0, 0), "#f2a33a", bevel=0.12)
    k.box((1.2, 0.8, 0.12), (0, 0, -0.32), "#2a2e38", bevel=0.03)
    k.box((0.4, 0.1, 0.2), (0, 0.52, 0.05), CYAN, emit=6.0, bevel=0.0)


def _toto(k, face="smile"):
    """청소 로봇 토토: 낡은 노란 둥근 몸통, 한쪽 바퀴, 안테나, 얼굴 LED 화면 (+y)."""
    yel, rust = "#e8b83a", "#9a6a2a"
    k.cyl(1.1, 2.0, (0, 0, 1.6), yel, sides=24, rough=0.55)
    k.cyl(1.15, 0.3, (0, 0, 0.6), "#3a3f47", sides=24)
    k.cyl(1.0, 0.5, (0, 0, 2.85), yel, r2=0.7, sides=24, rough=0.55)
    for (x, z) in ((-0.6, 1.0), (0.7, 2.1), (0.2, 1.3)):
        k.box((0.35, 0.05, 0.25), (x, 1.07, z), rust, bevel=0.0)
    k.cyl(0.55, 0.35, (-0.9, 0, 0.55), "#1e1e22", rot=(0, 90, 0), sides=16)
    k.cyl(0.55, 0.35, (0.9, 0, 0.55), "#1e1e22", rot=(0, 90, 0), sides=16)
    k.box((1.3, 0.1, 0.9), (0, 1.02, 2.1), "#0b0f18", bevel=0.05)
    k.box((0.06, 0.06, 0.9), (0.3, 0.3, 3.5), "#5a6278", bevel=0.0)
    k.sphere(0.13, (0.3, 0.3, 3.98), RED, emit=6.0)
    k.box((0.15, 0.5, 0.15), (-1.15, 0.3, 1.6), "#5a6278", bevel=0.03)        # 빗자루 팔
    k.box((0.5, 0.15, 0.3), (-1.15, 0.6, 0.4), "#7a4f2c", bevel=0.03)
    if face == "smile":
        for sx in (-1, 1):
            k.box((0.28, 0.05, 0.08), (sx * 0.3 - 0.07, 1.08, 2.18), CYAN, rot=(0, 35, 0), emit=8.0, bevel=0.0)
            k.box((0.28, 0.05, 0.08), (sx * 0.3 + 0.07, 1.08, 2.18), CYAN, rot=(0, -35, 0), emit=8.0, bevel=0.0)
    elif face == "heart":
        for sx in (-1, 1):
            k.box((0.26, 0.05, 0.26), (sx * 0.3, 1.08, 2.1), "#ff3fa4", rot=(0, 45, 0), emit=8.0, bevel=0.0)
            k.box((0.18, 0.05, 0.18), (sx * 0.3 - 0.09, 1.08, 2.24), "#ff3fa4", emit=8.0, bevel=0.0)
            k.box((0.18, 0.05, 0.18), (sx * 0.3 + 0.09, 1.08, 2.24), "#ff3fa4", emit=8.0, bevel=0.0)
    elif face == "broken":
        for i in range(7):
            k.box((0.12 + 0.05 * (i % 3), 0.05, 0.05), (-0.5 + i * 0.17, 1.08, 1.85 + 0.1 * ((i * 3) % 5)), "#e9edf3",
                  emit=5.0, bevel=0.0)
        k.box((1.0, 0.04, 0.04), (0, 1.09, 2.1), RED, rot=(0, 20, 0), emit=6.0, bevel=0.0)


def toto(k):
    _toto(k, "smile")


def toto_heart(k):
    _toto(k, "heart")


def toto_broken(k):
    _toto(k, "broken")


def guard_bot(k):
    """경비 로봇: 키 큰 흰 몸통, 머리 대신 붉은 가로 바이저."""
    k.box((2.0, 1.4, 3.0), (0, 0, 3.0), "#e9edf3", bevel=0.2)
    k.box((1.6, 1.2, 1.2), (0, 0, 5.2), "#e9edf3", bevel=0.2)
    k.box((1.3, 0.1, 0.25), (0, 0.62, 5.25), RED, emit=8.0, bevel=0.0)
    k.box((2.1, 1.5, 0.2), (0, 0, 3.8), GOLD, bevel=0.03)
    for sx in (-1, 1):
        k.box((0.5, 0.5, 2.4), (sx * 1.35, 0, 3.0), "#c9cfd9", bevel=0.1)
        k.box((0.7, 0.7, 1.4), (sx * 0.5, 0, 0.7), "#3a3f47", bevel=0.1)


# ------------------------------------------------------------------ 도시 장치
def laser_gate(k):
    """학교 정문 레이저 게이트 (닫힘): 양 기둥 사이 붉은 레이저 줄 + 경고 홀로그램."""
    for sx in (-1, 1):
        k.box((1.0, 1.0, 6.0), (sx * 4.6, 0, 3.0), "#2a3044", bevel=0.1)
        k.box((0.2, 1.05, 5.2), (sx * 4.1, 0, 3.0), RED, emit=6.0, bevel=0.0)
    for z in (1.0, 2.0, 3.0, 4.0, 5.0):
        k.box((8.2, 0.06, 0.06), (0, 0, z), RED, emit=12.0, bevel=0.0)
    k.box((7.0, 0.04, 1.4), (0, 0.4, 6.8), "#2a0a12", emit=0.0, bevel=0.0)
    _text(k, "등록되지 않은 사람", (0, 0.45, 6.8), 0.7, RED, emit=8.0)


def laser_gate_open(k):
    for sx in (-1, 1):
        k.box((1.0, 1.0, 6.0), (sx * 4.6, 0, 3.0), "#2a3044", bevel=0.1)
        k.box((0.2, 1.05, 5.2), (sx * 4.1, 0, 3.0), GREEN, emit=6.0, bevel=0.0)


def vip_gate(k):
    for sx in (-1, 1):
        k.box((1.0, 1.0, 7.0), (sx * 3.6, 0, 3.5), GOLD, bevel=0.1)
    k.box((8.2, 1.0, 0.8), (0, 0, 7.2), GOLD, bevel=0.1)
    _text(k, "VIP 1000+", (0, 0.55, 7.2), 0.55, "#1b1408", emit=0.0)


def maglev(k):
    """공중 자기부상 열차 (x 방향 길이 36, 흰 몸통, 청록 창 줄). 레일 위 z 는 path 로."""
    for i in range(3):
        x = -12.0 + i * 12.2
        k.box((11.6, 3.0, 3.2), (x, 0, 1.8), "#eef2f7", rough=0.25, bevel=0.5)
        k.box((11.0, 3.06, 0.9), (x, 0, 2.3), "#0d2836", rough=0.1, bevel=0.1)
        k.box((11.0, 3.08, 0.12), (x, 0, 1.6), CYAN, emit=6.0, bevel=0.0)
    k.box((3.0, 2.8, 2.6), (19.6, 0, 1.6), "#eef2f7", rot=(0, -25, 0), bevel=0.5)
    k.box((0.3, 1.0, 0.4), (21.0, 0, 1.0), "#ffffff", emit=10.0, bevel=0.0)


def holo_files(k):
    """공중에 펼쳐진 홀로그램 파일 창들 (반투명 청록 판 + 줄)."""
    for i, (x, z, w, h) in enumerate(((-2.6, 5.0, 2.4, 1.6), (0.0, 5.6, 2.8, 2.0), (2.7, 4.9, 2.2, 1.5),
                                      (-1.5, 3.2, 2.0, 1.2), (1.6, 3.3, 2.2, 1.3))):
        k.box((w, 0.03, h), (x, -0.1 * i, z), "#0d3a48", emit=1.5, bevel=0.0)
        k.box((w, 0.04, 0.08), (x, -0.1 * i + 0.02, z + h / 2), CYAN, emit=8.0, bevel=0.0)
        for r in range(3):
            k.box((w * (0.4 + 0.15 * ((r + i) % 3)), 0.04, 0.06), (x - w * 0.1, -0.1 * i + 0.03, z + 0.3 - r * 0.32),
                  CYAN, emit=4.0, bevel=0.0)


def holo_stamp(k):
    """회장 승인 기록: 금색 '승인: 강도현' 도장이 찍힌 큰 홀로그램 창."""
    k.box((5.2, 0.03, 3.2), (0, 0, 5.0), "#1a1630", emit=0.4, bevel=0.0)
    k.box((5.2, 0.04, 0.1), (0, 0.02, 6.6), GOLD, emit=8.0, bevel=0.0)
    _text(k, "점수 삭제 명령", (0, 0.05, 6.0), 0.45, CYAN, emit=6.0)
    _text(k, "대상: 한유나  820 → 0", (0, 0.05, 5.3), 0.36, "#ffffff", emit=5.0)
    k.torus(0.7, 0.06, (1.4, 0.06, 4.2), GOLD, rot=(90, 0, 0), emit=3.0)
    _text(k, "승인 강도현", (-0.7, 0.06, 4.2), 0.42, GOLD, emit=8.0)


def chip(k):
    """손에 드는 푸른 칩."""
    k.box((0.5, 0.7, 0.08), (0, 0.3, 0), "#1a3a8a", bevel=0.02)
    k.box((0.36, 0.5, 0.1), (0, 0.3, 0), CYAN, emit=6.0, bevel=0.0)


def chip_big(k):
    """클로즈업용 열린 별 목걸이 + 빛나는 칩 (세로로 서 있음, 높이 약 3)."""
    k.box((1.2, 0.2, 1.2), (-0.9, 0, 2.0), "#d8dee6", rot=(0, 45, 0), rough=0.2, bevel=0.05)
    k.box((1.2, 0.2, 1.2), (0.9, 0, 2.0), "#d8dee6", rot=(0, 45, 0), rough=0.2, bevel=0.05)
    k.box((0.7, 0.25, 0.9), (0, 0.1, 2.0), "#1a3a8a", bevel=0.03)
    k.box((0.5, 0.3, 0.7), (0, 0.12, 2.0), CYAN, emit=3.5, bevel=0.0)
    k.box((0.04, 0.04, 1.6), (0, 0, 3.0), "#c0c6d0", bevel=0.0)


def mirror_warn(k):
    """욕실 스마트 거울 (경고): 은색 테두리 거울 + 빨간 경고창 '신용 점수 0 / 삭제까지 24:00:00'."""
    k.box((5.0, 0.3, 6.0), (0, 0, 5.0), "#c0c6d0", rough=0.2, bevel=0.1)
    k.box((4.6, 0.32, 5.6), (0, 0, 5.0), "#8fa3b8", rough=0.02, bevel=0.0)
    k.box((4.0, 0.04, 2.4), (0, 0.18, 5.6), "#3a0610", emit=1.5, bevel=0.0)
    k.box((4.0, 0.05, 0.1), (0, 0.2, 6.8), RED, emit=10.0, bevel=0.0)
    _text(k, "신용 점수 0", (0, 0.22, 6.1), 0.6, RED, emit=9.0)
    _text(k, "삭제까지 24:00:00", (0, 0.22, 5.2), 0.42, "#ffffff", emit=6.0)


def mirror_ok(k):
    k.box((5.0, 0.3, 6.0), (0, 0, 5.0), "#c0c6d0", rough=0.2, bevel=0.1)
    k.box((4.6, 0.32, 5.6), (0, 0, 5.0), "#8fa3b8", rough=0.02, bevel=0.0)
    k.box((1.6, 0.04, 0.6), (1.3, 0.18, 7.3), "#0b2030", emit=1.0, bevel=0.0)
    _text(k, "07:12", (1.3, 0.21, 7.3), 0.4, CYAN, emit=6.0)


def photo_holo(k):
    """책상 위 홀로그램 액자 (아빠와 유나 실루엣)."""
    k.box((1.6, 0.6, 0.2), (0, 0, 0.1), "#2a2e38", bevel=0.05)
    k.box((1.5, 0.04, 1.2), (0, 0, 0.9), "#0d3a48", emit=1.2, bevel=0.0)
    for (x, h) in ((-0.3, 0.9), (0.3, 0.6)):
        k.box((0.32, 0.05, h * 0.7), (x, 0.03, 0.45 + h * 0.35), CYAN, emit=5.0, bevel=0.0)
        k.box((0.26, 0.05, 0.26), (x, 0.03, 0.55 + h * 0.75), CYAN, emit=5.0, bevel=0.0)


def ledger_board(k):
    """대형 전광판에 뜬 회장의 장부: 이름 - 점수 -> 강도현 + 점수 줄 (가로 24, 세로 14)."""
    k.box((24.0, 0.3, 14.0), (0, -0.2, 7.0), "#0a0c14", bevel=0.0)
    k.box((24.0, 0.32, 0.4), (0, -0.18, 13.6), RED, emit=8.0, bevel=0.0)
    _text(k, "벨로라 비밀 장부", (0, 0.05, 12.3), 1.2, RED, emit=9.0)
    rows = (("김O수  -120", "+120"), ("이O진  -300", "+300"), ("박O영  -820", "+820"), ("최O민  -95", "+95"),
            ("한유나  -820", "+820"))
    for i, (a, b) in enumerate(rows):
        z = 10.4 - i * 2.0
        _text(k, a, (5.0, 0.05, z), 0.9, "#ffffff", emit=6.0)     # 카메라에서 보면 +x 가 왼쪽
        k.box((3.0, 0.05, 0.18), (-2.6, 0.05, z), GOLD, emit=7.0, bevel=0.0)
        _text(k, "강도현 " + b, (-7.4, 0.05, z), 0.9, GOLD, emit=7.0)


def ad_board(k):
    """회장 광고판: '벨로라와 함께 더 높은 점수를' (가로 24)."""
    k.box((24.0, 0.3, 14.0), (0, -0.2, 7.0), "#14110a", bevel=0.0)
    k.box((24.0, 0.32, 0.4), (0, -0.18, 13.6), GOLD, emit=8.0, bevel=0.0)
    _text(k, "BELORA", (0, 0.05, 10.0), 2.6, GOLD, emit=8.0)
    _text(k, "벨로라와 함께 더 높은 점수를", (0, 0.05, 6.0), 1.3, "#ffffff", emit=6.0)
    _digits(k, "9999", GOLD, h=1.6, z0=1.8, y=0.05)


def law_board(k):
    k.box((24.0, 0.3, 14.0), (0, -0.2, 7.0), "#06140c", bevel=0.0)
    k.box((24.0, 0.32, 0.4), (0, -0.18, 13.6), GREEN, emit=8.0, bevel=0.0)
    _text(k, "새 법 시행", (0, 0.05, 10.4), 1.6, GREEN, emit=4.0)
    _text(k, "삭제 제도 폐지", (0, 0.05, 6.4), 2.2, "#e8fff0", emit=2.4)   # 흰 글자는 발광을 낮춰야 번지지 않음
    _text(k, "이제 아무도 지워지지 않는다", (0, 0.05, 3.0), 1.0, GREEN, emit=3.5)


def newlaw_board(k):
    """도입부: 9999점이 바꾼 새 법 (금색)."""
    k.box((24.0, 0.3, 14.0), (0, -0.2, 7.0), "#14110a", bevel=0.0)
    k.box((24.0, 0.32, 0.4), (0, -0.18, 13.6), GOLD, emit=8.0, bevel=0.0)
    _text(k, "새 법 시행", (0, 0.05, 9.0), 2.4, GOLD, emit=4.0)
    _text(k, "승인 9999", (0, 0.05, 4.6), 1.4, "#fff2cc", emit=2.4)   # 흰 글자는 발광을 낮춰야 번지지 않음


def _timer(text, color):
    def b(k):
        wd = _digits(k, text, color, h=1.2, z0=0.0)
        k.box((wd + 0.8, 0.04, 1.8), (0, -0.06, 0.6), "#0b0f18", bevel=0.0)
    return b


def shoes_left(k):
    """지워진 사람이 남긴 운동화 한 켤레."""
    for sx in (-0.45, 0.45):
        k.box((0.7, 1.4, 0.5), (sx, 0, 0.25), "#e9edf3", bevel=0.15)
        k.box((0.72, 1.42, 0.12), (sx, 0, 0.06), "#ff3fa4", bevel=0.03)


def wine_glass(k):
    k.cyl(0.32, 0.5, (0, 0.3, 0.35), "#e9f4ff", r2=0.4, sides=16, rough=0.05)
    k.cyl(0.25, 0.25, (0, 0.3, 0.3), "#8a1630", sides=16, rough=0.2)
    k.cyl(0.05, 0.5, (0, 0.3, -0.15), "#e9f4ff", sides=8, rough=0.05)


def wine_broken(k):
    for (x, y, r) in ((0, 0, 0), (0.5, 0.3, 40), (-0.4, 0.4, 80), (0.2, -0.5, 120)):
        k.box((0.3, 0.2, 0.04), (x, y, 0.03), "#e9f4ff", rot=(0, 0, r), rough=0.05, bevel=0.0)
    k.cyl(0.9, 0.02, (0.1, 0.1, 0.01), "#6a1024", sides=20, rough=0.1)


BUILDERS = {n: globals()[n] for n in (
    "police_drone sec_drone clean_drone toto toto_heart toto_broken guard_bot laser_gate laser_gate_open vip_gate "
    "maglev holo_files holo_stamp chip chip_big mirror_warn mirror_ok photo_holo ledger_board ad_board law_board "
    "newlaw_board shoes_left wine_glass wine_broken").split()}
for _n, (_t, _c) in SCORES.items():
    BUILDERS[_n] = _score(_t, _c)
BUILDERS["timer_24"] = _timer("24:00:00", RED)
BUILDERS["timer_1h"] = _timer("00:59:59", RED)
BUILDERS["timer_0"] = _timer("00:00:03", RED)

SIZES = {
    "police_drone": dict(size=(4.0, 4.0, 1.2)), "sec_drone": dict(size=(3.0, 2.2, 1.4)),
    "clean_drone": dict(size=(1.6, 1.0, 0.6)), "toto": dict(size=(2.6, 2.4, 4.1)), "toto_heart": dict(size=(2.6, 2.4, 4.1)),
    "toto_broken": dict(size=(2.6, 2.4, 4.1)), "guard_bot": dict(size=(3.2, 1.6, 5.9)),
    "laser_gate": dict(size=(10.2, 1.2, 7.6)), "laser_gate_open": dict(size=(10.2, 1.2, 6.0)), "vip_gate": dict(size=(8.2, 1.0, 7.6)),
    "maglev": dict(size=(42.0, 3.2, 3.6)), "holo_files": dict(size=(8.0, 0.6, 4.6)), "holo_stamp": dict(size=(5.4, 0.3, 3.4)),
    "chip": dict(size=(0.5, 0.9, 0.1), hand=True), "chip_big": dict(size=(3.0, 0.4, 3.8)),
    "mirror_warn": dict(size=(5.0, 0.4, 8.0)), "mirror_ok": dict(size=(5.0, 0.4, 8.0)), "photo_holo": dict(size=(1.6, 0.6, 1.6)),
    "ledger_board": dict(size=(24.0, 0.6, 14.0)), "ad_board": dict(size=(24.0, 0.6, 14.0)), "law_board": dict(size=(24.0, 0.6, 14.0)),
    "newlaw_board": dict(size=(24.0, 0.6, 14.0)), "shoes_left": dict(size=(1.6, 1.4, 0.5)),
    "wine_glass": dict(size=(0.8, 0.8, 1.0), hand=True), "wine_broken": dict(size=(2.0, 2.0, 0.1)),
    "timer_24": dict(size=(6.0, 0.2, 1.8)), "timer_1h": dict(size=(6.0, 0.2, 1.8)), "timer_0": dict(size=(6.0, 0.2, 1.8)),
}
for _n in SCORES:
    SIZES[_n] = dict(size=(3.0, 0.2, 1.3))
