# -*- coding: utf-8 -*-
"""12편 백화점 소품 (전부 직접 모델링, 2026-12). kingdom_props 끝에 BUILDERS/SIZES 를 합쳐 쓴다.
글자는 OFL 폰트(Black Han Sans). 화면 글자는 앞 -y 에서 읽힘. 브랜드 이름은 모두 지어낸 것."""
import math
import random

from wizard_props import _text

GOLD = "#d9b45a"


def _panel(k, w, h, body, size, bg, fg, emit_bg=1.2, emit_fg=6.0, frame="#16161a", lines=None):
    """세워 둔 화면 (가운데 아래 z=0, 앞 -y). 글자는 화면 바로 앞."""
    k.box((w + 0.3, 0.25, h + 0.3), (0, 0.05, h / 2), frame, bevel=0.05)
    k.box((w, 0.05, h), (0, -0.1, h / 2), bg, emit=emit_bg, bevel=0.0)
    if lines:
        n = len(lines)
        for i, (t, s, c) in enumerate(lines):
            ob = _text(k, t, s, c, emit_fg, extrude=0.02)
            ob.location = (0, -0.16, h / 2 + (n / 2 - i - 0.5) * h / (n + 0.3))
    else:
        ob = _text(k, body, size, fg, emit_fg, extrude=0.02)
        ob.location = (0, -0.16, h / 2)


def black_card(k):
    """블랙카드 (손에 쥐는 방향: +y 로 길게). 바닥에 놓으면 납작."""
    k.box((0.55, 0.85, 0.03), (0, 0, 0.015), "#0c0c0e", rough=0.25, bevel=0.01)
    k.box((0.14, 0.16, 0.01), (-0.13, -0.15, 0.035), GOLD, rough=0.3, bevel=0.0)       # IC 칩
    k.box((0.36, 0.05, 0.008), (0.0, 0.25, 0.034), "#9a9aa0", rough=0.3, bevel=0.0)    # 은색 글자 줄


def card_floor(k):
    """바닥에 떨어진 블랙카드 (크게 보이게 1.4배)."""
    k.box((0.75, 1.15, 0.04), (0, 0, 0.02), "#0c0c0e", rough=0.2, bevel=0.01)
    k.box((0.2, 0.22, 0.01), (-0.17, -0.22, 0.045), GOLD, rough=0.3, bevel=0.0)
    k.box((0.5, 0.06, 0.01), (0.0, 0.32, 0.045), "#9a9aa0", rough=0.3, bevel=0.0)
    ob = _text(k, "VIP", 0.22, GOLD, 1.5, extrude=0.01)
    ob.rotation_euler = (0, 0, math.radians(90))
    ob.location = (0.15, -0.05, 0.05)


def coffee_cup(k):
    """테이크아웃 커피 (뚜껑 + 슬리브). 손에 들 때 세워서."""
    k.cyl(0.24, 0.85, (0, 0, 0.425), "#f4f1ea", r2=0.3, sides=24, rough=0.6)
    k.cyl(0.29, 0.3, (0, 0, 0.45), "#8a6a48", sides=24, rough=0.8, bevel=0.0)
    k.cyl(0.32, 0.1, (0, 0, 0.88), "#2a2a2c", sides=24, rough=0.5)


def coffee_splash(k):
    """셔츠에 튄 커피 자국 + 흘러내리는 줄기 (앞 -y 에 붙는 얇은 판)."""
    rnd = random.Random(4)
    for _ in range(9):
        x, z = rnd.uniform(-0.45, 0.45), rnd.uniform(-0.4, 0.35)
        k.sphere(rnd.uniform(0.1, 0.22), (x, 0, z), "#5a3a1e", scale=(1.0, 0.12, 1.2), rough=0.3)
    for x in (-0.2, 0.1, 0.32):
        k.box((0.07, 0.02, 0.5), (x, -0.01, -0.55), "#5a3a1e", rough=0.3, bevel=0.0)


def coffee_fly(k):
    """쏟아지는 커피 줄기 (공중)."""
    for i in range(7):
        k.sphere(0.12 - i * 0.008, (0, -i * 0.18, -i * i * 0.03), "#5a3a1e", scale=(1.0, 1.6, 1.0), rough=0.25)


def name_tag(k):
    """가슴 이름표 (손에 듦): 금색 판 + 이름."""
    k.box((0.7, 0.04, 0.24), (0, 0, 0.12), "#e8d49a", rough=0.3, bevel=0.01)
    ob = _text(k, "도현", 0.15, "#2a2418", 0.0, extrude=0.01)
    ob.location = (0, -0.03, 0.12)


def name_tag_ceo(k):
    """새 이름표: 검정 판 + 금 글자 '대표 도현'."""
    k.box((0.95, 0.05, 0.3), (0, 0, 0.15), "#141416", rough=0.3, bevel=0.01)
    k.box((1.0, 0.04, 0.34), (0, 0.01, 0.15), GOLD, rough=0.3, bevel=0.01)
    ob = _text(k, "대표 도현", 0.16, GOLD, 1.5, extrude=0.01)
    ob.location = (0, -0.04, 0.15)


def cake(k, lit=True):
    """생일 케이크 (2단, 초 스무 개 대신 숫자 초 2·0)."""
    k.cyl(1.2, 0.08, (0, 0, 0.04), "#e8e8ec", sides=32, rough=0.3)
    k.cyl(0.95, 0.6, (0, 0, 0.38), "#f6efe2", sides=32, rough=0.7)
    k.cyl(0.97, 0.1, (0, 0, 0.7), "#f2c6cf", sides=32, rough=0.7, bevel=0.0)
    k.cyl(0.6, 0.45, (0, 0, 0.92), "#f6efe2", sides=32, rough=0.7)
    for i in range(10):
        a = 2 * math.pi * i / 10
        k.sphere(0.09, (math.cos(a) * 0.82, math.sin(a) * 0.82, 0.74), "#d23a4a", rough=0.4)   # 딸기
    for j, ch in enumerate("20"):
        ob = _text(k, ch, 0.42, "#f7d26a", 0.6, extrude=0.08)
        ob.location = (-0.17 + j * 0.34, 0, 1.38)
        if lit:
            k.cyl(0.02, 0.1, (-0.17 + j * 0.34, 0, 1.62), "#2a2a2a", bevel=0.0)
            k.sphere(0.07, (-0.17 + j * 0.34, 0, 1.73), "#ffc860", scale=(0.7, 0.7, 1.4), emit=12.0)


def cake_table(k, lit=True):
    """생일 케이크를 올린 둥근 탁자 (윗면 z 2.4, 케이크 0.8배)."""
    k.cyl(1.5, 0.12, (0, 0, 2.34), "#f4efe6", sides=32, rough=0.6)
    k.cyl(1.52, 0.5, (0, 0, 2.05), "#e9e1d2", sides=32, rough=0.8, bevel=0.0)     # 식탁보 자락
    k.cyl(0.16, 2.3, (0, 0, 1.15), "#2a2a2c", sides=16)
    k.cyl(0.8, 0.08, (0, 0, 0.04), "#2a2a2c", sides=24)
    s = 0.8
    k.cyl(0.95 * s, 0.6 * s, (0, 0, 2.4 + 0.3 * s), "#f6efe2", sides=32, rough=0.7)
    k.cyl(0.97 * s, 0.1 * s, (0, 0, 2.4 + 0.62 * s), "#f2c6cf", sides=32, rough=0.7, bevel=0.0)
    k.cyl(0.6 * s, 0.45 * s, (0, 0, 2.4 + 0.88 * s), "#f6efe2", sides=32, rough=0.7)
    for i in range(10):
        a = 2 * math.pi * i / 10
        k.sphere(0.08, (math.cos(a) * 0.66, math.sin(a) * 0.66, 2.4 + 0.66 * s), "#d23a4a", rough=0.4)
    for j, ch in enumerate("20"):
        ob = _text(k, ch, 0.36, "#f7d26a", 0.6, extrude=0.07)
        ob.location = (-0.15 + j * 0.3, 0, 2.4 + 1.3 * s)
        if lit:
            k.cyl(0.018, 0.09, (-0.15 + j * 0.3, 0, 2.4 + 1.3 * s + 0.24), "#2a2a2a", bevel=0.0)
            k.sphere(0.06, (-0.15 + j * 0.3, 0, 2.4 + 1.3 * s + 0.34), "#ffc860", scale=(0.7, 0.7, 1.4), emit=12.0)


def screen_birthday(k):
    """천장 대형 화면: 축하 문구 (가로 16, 세로 5.4)."""
    _panel(k, 16.0, 5.4, None, 0, "#0e1424", None, emit_bg=0.6, emit_fg=7.0,
           lines=[("도현 사장님,", 1.25, "#ffe08a"), ("스무 살 생일을 축하합니다", 1.05, "#ffffff")])
    rnd = random.Random(2)
    for _ in range(26):                                                                 # 반짝이 점
        k.sphere(0.06, (rnd.uniform(-7.6, 7.6), -0.14, rnd.uniform(0.3, 5.1)), rnd.choice(["#ffe08a", "#ff9ab0", "#9ad8ff"]),
                 emit=8.0)


def screen_off(k):
    _panel(k, 16.0, 5.4, None, 0, "#050608", None, emit_bg=0.0, lines=[(" ", 1, "#000000")])


def screen_ad(k):
    """평소 대형 화면: 백화점 광고 (지어낸 이름 "메리델 백화점")."""
    _panel(k, 16.0, 5.4, None, 0, "#2a1e3a", None, emit_bg=0.9, emit_fg=5.0,
           lines=[("MERIDEL", 1.4, "#f6e3b0"), ("윈터 세일 · 블랙카드 VIP 라운지", 0.62, "#ffffff")])


def pos_ban(k):
    """계산대 화면: 빨간 'VIP 자격 영구 정지'."""
    _panel(k, 2.6, 1.6, None, 0, "#2a0608", None, emit_bg=0.8, emit_fg=7.0,
           lines=[("VIP 자격", 0.32, "#ff4a4a"), ("영구 정지", 0.42, "#ff2a2a")])


def pos_ok(k):
    _panel(k, 2.6, 1.6, None, 0, "#0e2030", None, emit_bg=0.8, emit_fg=5.0,
           lines=[("MERIDEL", 0.3, "#f6e3b0"), ("결제 대기", 0.32, "#ffffff")])


def kiosk(k, ban=False):
    """결제 화면 키오스크 (기둥 + 기울지 않은 화면, 화면 아래 z 2.6, 앞 -y)."""
    k.cyl(0.12, 2.6, (0, 0.1, 1.3), "#2a2a2e", sides=16)
    k.box((1.2, 0.8, 0.12), (0, 0.1, 0.06), "#2a2a2e", bevel=0.04)
    import mathutils  # noqa: F401
    root_z = 2.6
    if ban:
        L = [("VIP 자격", 0.32, "#ff4a4a"), ("영구 정지", 0.42, "#ff2a2a")]
        bg = "#2a0608"
    else:
        L = [("MERIDEL", 0.3, "#f6e3b0"), ("결제 대기", 0.32, "#ffffff")]
        bg = "#0e2030"
    k.box((2.9, 0.25, 1.9), (0, 0.05, root_z + 0.8), "#16161a", bevel=0.05)
    k.box((2.6, 0.05, 1.6), (0, -0.1, root_z + 0.8), bg, emit=0.8, bevel=0.0)
    for i, (t, sz, c) in enumerate(L):
        ob = _text(k, t, sz, c, 7.0 if ban else 5.0, extrude=0.02)
        ob.location = (0, -0.16, root_z + 0.8 + (0.5 - i) * 0.55)


def live_panel(k, mode="mock"):
    """휴대폰 라이브 화면을 크게 띄운 판 (세로 3 x 5.2): 위 LIVE + 시청자 수, 아래 채팅."""
    if mode == "mock":
        L = [("● LIVE  👁 4,980명", 0.3, "#ff5a5a"), ("알바 참교육 ㅋㅋㅋ", 0.3, "#ffffff"), ("ㅋㅋㅋㅋㅋ", 0.3, "#ffffff"),
             ("무릎 꿇어라 ㅋㅋ", 0.3, "#ffffff"), ("사이다 각", 0.3, "#ffffff")]
    else:
        L = [("● LIVE  👁 5,320명", 0.3, "#ff5a5a"), ("사장님이라고???", 0.3, "#ffe08a"), ("역관광 ㄷㄷㄷ", 0.3, "#ffffff"),
             ("방금 카드 정지됨 ㅋㅋ", 0.3, "#ffffff"), ("진짜 사이다", 0.3, "#ffe08a")]
    L = [(t.replace("👁", "시청"), s, c) for t, s, c in L]
    _panel(k, 3.0, 5.2, None, 0, "#101014", None, emit_bg=0.5, emit_fg=5.0, frame="#2a2a2e", lines=L)


def cane(k):
    """회장님 지팡이 (손잡이 위, +y 로 길게)."""
    k.cyl(0.05, 2.6, (0, 0.6, 0), "#2a1a12", rot=(90, 0, 0), sides=12, rough=0.35)
    k.sphere(0.1, (0, -0.72, 0), GOLD, rough=0.3)


def shopping_bag(k, col="#1f4a3e"):
    k.box((0.9, 0.35, 1.0), (0, 0, 0.5), col, rough=0.7, bevel=0.02)
    k.torus(0.18, 0.025, (0, 0, 1.02), "#2a2a2a", rot=(90, 0, 0), seg=16, ring=6)
    k.box((0.5, 0.01, 0.14), (0, -0.18, 0.62), GOLD, bevel=0.0)


def ban_sign(k):
    """정문 앞 세움 간판 '출입 금지' (경호원 앞)."""
    _panel(k, 2.2, 1.0, None, 0, "#f4f1ea", None, emit_bg=0.2, emit_fg=0.0, frame="#7a1e2a",
           lines=[("출입 금지", 0.36, "#b81e2a")])
    k.cyl(0.05, 1.6, (0, 0.1, -0.8), "#2a2a2a", sides=10)


BUILDERS = {
    "black_card": black_card, "card_floor": card_floor, "coffee_cup": coffee_cup, "coffee_splash": coffee_splash,
    "coffee_fly": coffee_fly, "name_tag": name_tag, "name_tag_ceo": name_tag_ceo, "cake": cake,
    "cake_out": lambda k: cake(k, False), "cake_table": cake_table, "screen_birthday": screen_birthday, "screen_off": screen_off,
    "screen_ad": screen_ad, "pos_ban": pos_ban, "pos_ok": pos_ok, "live_mock": live_panel,
    "live_flip": lambda k: live_panel(k, "flip"), "cane": cane, "kiosk_ok": kiosk, "kiosk_ban": lambda k: kiosk(k, True), "bag_green": shopping_bag,
    "bag_black": lambda k: shopping_bag(k, "#141416"), "ban_sign": ban_sign,
}
_H = dict(hand=True)
SIZES = {
    "black_card": dict(size=(0.55, 0.85, 0.05), hand=True), "card_floor": dict(size=(0.75, 1.15, 0.06)),
    "coffee_cup": dict(size=(0.65, 0.65, 0.95), hand=True), "coffee_splash": dict(size=(1.0, 0.1, 1.3)),
    "coffee_fly": dict(size=(0.3, 1.3, 1.5)), "name_tag": dict(size=(0.7, 0.05, 0.25), hand=True),
    "name_tag_ceo": dict(size=(1.0, 0.06, 0.34), hand=True), "cake": dict(size=(2.4, 2.4, 1.9)),
    "cake_out": dict(size=(2.4, 2.4, 1.9)), "cake_table": dict(size=(3.1, 3.1, 4.1)), "screen_birthday": dict(size=(16.3, 0.3, 5.7)),
    "screen_off": dict(size=(16.3, 0.3, 5.7)), "screen_ad": dict(size=(16.3, 0.3, 5.7)),
    "pos_ban": dict(size=(2.9, 0.3, 1.9)), "pos_ok": dict(size=(2.9, 0.3, 1.9)),
    "live_mock": dict(size=(3.3, 0.3, 5.5)), "live_flip": dict(size=(3.3, 0.3, 5.5)),
    "kiosk_ok": dict(size=(2.9, 0.8, 3.6)), "kiosk_ban": dict(size=(2.9, 0.8, 3.6)),
    "cane": dict(size=(0.2, 2.6, 0.2), hand=True, grip=(0.0, -0.72, 0.0)),
    "bag_green": dict(size=(0.9, 0.4, 1.2), hand=True), "bag_black": dict(size=(0.9, 0.4, 1.2), hand=True),
    "ban_sign": dict(size=(2.5, 0.3, 1.3)),
}
