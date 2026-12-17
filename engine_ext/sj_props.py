# -*- coding: utf-8 -*-
"""4편 산지기 소품 (proplib 확장, 전부 직접 모델링, 2026-12).

render/ 에 복사하면 proplib.py / propinfo.py 끝의 훅이 BUILDERS / SIZES 에 더한다 (kingdom_props 와 같은 방식).
손에 드는 소품은 앞(+y)이 몸에서 멀어지는 방향.
"""
import math

WOOD = "#7a5233"
WOOD2 = "#9a6a40"
PAPER = "#f4f0e2"
INK = "#1e1a18"
AMBER = "#ffb13b"
AMBER_HI = "#ffe08a"
GOLD = "#e8b83a"
IRON = "#3a3f47"


def lottery_box(k):
    """제비뽑기 나무통 (붉은 띠, 위에 손 넣는 구멍, 종이 몇 장이 삐져나옴)."""
    k.cyl(0.9, 1.6, (0, 0, 0.8), WOOD2, sides=12, rough=0.7)
    for z in (0.25, 1.35):
        k.cyl(0.93, 0.14, (0, 0, z), "#a8222e", sides=12, rough=0.6)
    k.cyl(0.95, 0.12, (0, 0, 1.62), WOOD, sides=12, rough=0.7)
    k.cyl(0.35, 0.05, (0, 0, 1.7), "#1e1612", sides=12)
    for j, (x, r) in enumerate(((-0.12, 20), (0.1, -15), (0.0, 5))):
        k.box((0.3, 0.04, 0.5), (x, 0.05 * j, 1.85), PAPER, rot=(0, r, 0), rough=1.0, bevel=0.0)
    k.box((0.5, 0.06, 0.7), (0, -0.95, 0.9), "#f2d16b", rough=0.8, bevel=0.0)          # 앞의 부적
    k.box((0.06, 0.07, 0.45), (0, -0.99, 0.9), INK, bevel=0.0)


def slip(k):
    """제비뽑기 종이 (펼친 한 장, 먹글씨 줄)."""
    k.box((0.9, 0.04, 1.3), (0, 0, 0), PAPER, rough=1.0, bevel=0.0)
    for j, z in enumerate((0.35, 0.05, -0.25)):
        k.box((0.12, 0.05, 0.22), (0.1 - j * 0.04, -0.01, z), INK, rough=1.0, bevel=0.0)
        k.box((0.3, 0.05, 0.06), (-0.05, -0.01, z + 0.05), INK, rough=1.0, bevel=0.0)


def slip_big(k):
    """클로즈업용 큰 종이 (이름 자리 먹글씨 세 글자)."""
    k.box((2.2, 0.05, 3.2), (0, 0, 0), PAPER, rough=1.0, bevel=0.0)
    for j, z in enumerate((0.9, 0.0, -0.9)):
        k.box((0.9, 0.06, 0.14), (0, -0.01, z + 0.25), INK, rough=1.0, bevel=0.0)
        k.box((0.14, 0.06, 0.6), (-0.2, -0.01, z), INK, rough=1.0, bevel=0.0)
        k.box((0.14, 0.06, 0.5), (0.25, -0.01, z - 0.05), INK, rough=1.0, bevel=0.0)
        k.box((0.6, 0.06, 0.12), (0.05, -0.01, z - 0.3), INK, rough=1.0, bevel=0.0)
    k.box((0.5, 0.06, 0.5), (0.7, -0.01, -1.3), "#c8302a", rough=0.8, bevel=0.0)       # 촌장 도장


def slips_rain(k):
    """흩날리는 종이 수십 장 (경로로 천천히 떨어뜨림)."""
    for j in range(36):
        a = j * 2.39996
        r = 0.6 + (j % 7) * 0.7
        k.box((0.6, 0.03, 0.8), (r * math.cos(a), r * math.sin(a), (j % 9) * 0.6), PAPER,
              rot=(j * 37 % 90, j * 53 % 90, j * 71 % 180), rough=1.0, bevel=0.0)


def dosirak3(k):
    """보자기에 싼 도시락 세 개 (복선)."""
    cols = ("#3f7a8a", "#c8506a", "#d8a83a")
    for j, x in enumerate((-0.75, 0.0, 0.75)):
        k.box((0.62, 0.62, 0.5), (x, 0, 0.25), WOOD2, rough=0.6, bevel=0.06)
        k.box((0.66, 0.66, 0.08), (x, 0, 0.52), WOOD, rough=0.6, bevel=0.03)
        k.box((0.7, 0.18, 0.62), (x, 0, 0.3), cols[j], rough=0.9, bevel=0.02)           # 보자기 끈
        k.box((0.24, 0.24, 0.16), (x, 0, 0.62), cols[j], rot=(0, 0, 45), rough=0.9, bevel=0.04)   # 매듭


def soban3(k):
    """둥근 소반 위 세 사람 밥상: 사람마다 밥그릇(왼쪽), 국그릇(오른쪽), 그 오른쪽에 숟가락과 젓가락 (마지막 장면).
    세 사람은 -y 쪽에 앉아 +y(카메라)를 봄. 가운데 찌개 뚝배기, 앞쪽(+y)에 반찬 접시 세 개."""
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box((0.14, 0.14, 0.95), (sx * 0.9, sy * 0.9, 0.5), WOOD, rough=0.7, bevel=0.03)      # 다리 4개
    k.cyl(1.6, 0.14, (0, 0, 1.06), "#8a5a30", sides=16, rough=0.5)
    k.cyl(1.66, 0.05, (0, 0, 1.15), "#6e4424", sides=16, rough=0.5)                                # 상 테두리
    k.cyl(1.56, 0.02, (0, 0, 1.15), "#9a6a3c", sides=16, rough=0.45)
    top = 1.17
    SIL = "#d6dade"
    for a_deg in (215, 270, 325):
        a = math.radians(a_deg)
        u = (math.cos(a), math.sin(a))            # 바깥(사람 쪽)
        t = (-math.sin(a), math.cos(a))           # 사람 기준 오른쪽
        r = 0.98
        px, py = r * u[0], r * u[1]

        def at(dt, du):
            return px + dt * t[0] + du * u[0], py + dt * t[1] + du * u[1]
        # 밥그릇 (흰 사발 + 고봉밥)
        x, y = at(-0.24, 0.0)
        k.cyl(0.17, 0.2, (x, y, top + 0.1), "#f2eee4", sides=12, r2=0.22, rough=0.3)
        k.sphere(0.19, (x, y, top + 0.2), "#fdfcf7", scale=(1, 1, 0.55), rough=0.7)
        # 국그릇 (갈색 국)
        x, y = at(0.2, 0.0)
        k.cyl(0.17, 0.17, (x, y, top + 0.085), "#f2eee4", sides=12, r2=0.21, rough=0.3)
        k.cyl(0.18, 0.02, (x, y, top + 0.18), "#b8743a", sides=12, rough=0.3)
        yaw = a_deg - 90                          # 로컬 y축을 사람 쪽(u)으로
        # 숟가락: 둥근 머리는 상 안쪽, 자루는 사람 쪽
        x, y = at(0.5, -0.2)
        k.sphere(0.09, (x, y, top + 0.02), SIL, scale=(0.75, 1.15, 0.22), rough=0.2)
        x, y = at(0.5, 0.12)
        k.box((0.05, 0.48, 0.025), (x, y, top + 0.02), SIL, rot=(0, 0, yaw), rough=0.2, bevel=0.005)
        # 젓가락 한 쌍
        for d in (-0.03, 0.03):
            x, y = at(0.64 + d, -0.02)
            k.box((0.028, 0.64, 0.028), (x, y, top + 0.02), SIL, rot=(0, 0, yaw), rough=0.2, bevel=0.004)
    # 가운데 찌개 뚝배기
    k.cyl(0.3, 0.24, (0, 0.05, top + 0.12), "#4a2c1e", sides=14, r2=0.34, rough=0.5)
    k.cyl(0.29, 0.02, (0, 0.05, top + 0.24), "#d8582a", sides=14, rough=0.3)
    k.box((0.08, 0.08, 0.04), (0.08, 0.1, top + 0.255), "#f4f0e2", bevel=0.01)                        # 두부
    k.box((0.08, 0.08, 0.04), (-0.1, 0.0, top + 0.255), "#f4f0e2", bevel=0.01)
    k.box((0.1, 0.03, 0.02), (0.0, -0.08, top + 0.255), "#4a9a3a", bevel=0.0)                        # 파
    # 반찬 접시 세 개 (김치, 나물, 계란말이)
    for (x, y, food) in ((-0.62, 0.62, "kimchi"), (0.62, 0.62, "namul"), (0.0, 0.98, "egg")):
        k.cyl(0.22, 0.04, (x, y, top + 0.02), "#f2eee4", sides=12, rough=0.3)
        if food == "kimchi":
            for q in range(5):
                k.box((0.11, 0.08, 0.05), (x - 0.08 + (q % 3) * 0.08, y - 0.04 + (q // 3) * 0.08, top + 0.07), "#d8402a",
                      rot=(0, 0, q * 31), rough=0.5, bevel=0.01)
        elif food == "namul":
            for q in range(6):
                k.box((0.03, 0.16, 0.03), (x - 0.08 + q * 0.03, y, top + 0.065), "#5aa43a", rot=(0, 0, q * 25 - 60),
                      rough=0.6, bevel=0.0)
        else:
            for q in range(3):
                k.box((0.11, 0.1, 0.08), (x - 0.12 + q * 0.12, y, top + 0.08), "#f2c84a", rough=0.5, bevel=0.02)


def torch(k):
    """횃불 (손잡이 + 불꽃). 손에 들 때 위(+y)로 향함."""
    k.cyl(0.1, 1.8, (0, 0, 0), WOOD, rot=(90, 0, 0), sides=6)
    k.cyl(0.18, 0.4, (0, 0.95, 0), "#3a2a1a", rot=(90, 0, 0), sides=6)
    k.sphere(0.32, (0, 1.35, 0), "#ff7a2a", scale=(1, 1.5, 1), emit=10.0, rough=0.5)
    k.sphere(0.18, (0, 1.4, 0), "#ffe08a", scale=(1, 1.6, 1), emit=16.0, rough=0.5)


def pickaxe(k):
    k.cyl(0.08, 2.2, (0, 0, 0), WOOD, rot=(90, 0, 0), sides=6)
    k.box((1.5, 0.2, 0.18), (0, 1.0, 0), IRON, rough=0.4, bevel=0.03)
    k.box((0.4, 0.14, 0.14), (0.85, 1.0, -0.06), IRON, rot=(0, 25, 0), rough=0.4, bevel=0.02)
    k.box((0.4, 0.14, 0.14), (-0.85, 1.0, -0.06), IRON, rot=(0, -25, 0), rough=0.4, bevel=0.02)


def amber_pile(k):
    """창고에서 쏟아지는 호박석 더미."""
    for j in range(26):
        a = j * 2.39996
        r = 0.3 + (j % 6) * 0.35
        z = max(0.15, 1.4 - r * 0.6) * (0.4 + (j % 3) * 0.3)
        s = 0.35 + (j % 4) * 0.08
        k.box((s, s, s * 1.4), (r * math.cos(a), r * math.sin(a), z), AMBER if j % 3 else AMBER_HI,
              rot=(j * 23 % 60, j * 41 % 60, j * 67 % 90), emit=4.0, rough=0.25, bevel=0.05)


def amber_few(k):
    """진흙 위에 남은 호박석 몇 개."""
    for j, (x, y) in enumerate(((0, 0), (0.6, 0.3), (-0.5, 0.5), (0.2, -0.6))):
        k.box((0.35, 0.35, 0.5), (x, y, 0.15), AMBER, rot=(20, 30, j * 40), emit=3.5, rough=0.25, bevel=0.05)


def amber_one(k):
    k.box((0.5, 0.5, 0.75), (0, 0, 0), AMBER, rot=(10, 20, 45), emit=6.0, rough=0.2, bevel=0.06)
    k.box((0.25, 0.25, 0.45), (0.25, 0, -0.05), AMBER_HI, rot=(-20, 0, 30), emit=7.0, rough=0.2, bevel=0.04)


def gold_sack(k):
    k.sphere(0.6, (0, 0, 0.55), "#a88a5a", scale=(1, 1, 0.9), rough=0.9)
    k.cyl(0.25, 0.3, (0, 0, 1.15), "#a88a5a", sides=8, rough=0.9)
    k.cyl(0.28, 0.08, (0, 0, 1.08), "#5a3a22", sides=8)
    for j in range(5):
        k.cyl(0.14, 0.04, (0.3 + j * 0.05, -0.55, 0.05 + j * 0.04), GOLD, sides=10, rough=0.25)


def gat_ground(k):
    """진흙 위 찢어진 갓."""
    k.cyl(1.2, 0.05, (0, 0, 0.05), "#121212", sides=16, rough=0.6)
    k.cyl(0.42, 0.55, (0.2, 0.1, 0.3), "#121212", rot=(25, 10, 0), sides=10, rough=0.6)
    k.box((0.7, 0.1, 0.08), (-0.6, 0.4, 0.1), "#5a4a3a", rot=(0, 0, 30), rough=1.0, bevel=0.0)   # 찢어진 틈


def merchant_cart(k):
    """도시 상인의 수레 (금화 상자)."""
    k.box((3.0, 1.8, 0.2), (0, 0, 1.0), WOOD2, rough=0.7, bevel=0.05)
    for sx in (-1, 1):
        k.box((3.0, 0.1, 0.6), (0, sx * 0.9, 1.3), WOOD, rough=0.7, bevel=0.02)
        k.cyl(0.8, 0.15, (0.6, sx * 1.0, 0.8), WOOD, rot=(90, 0, 0), sides=12)
    k.box((0.1, 2.6, 0.1), (-2.2, 0, 1.0), WOOD, rot=(0, 0, 90), bevel=0.02)
    k.box((1.2, 0.9, 0.7), (0.4, 0, 1.45), "#5a3a22", rough=0.6, bevel=0.05)
    k.box((1.25, 0.95, 0.12), (0.4, 0, 1.8), GOLD, rough=0.3, bevel=0.02)


def feast_table(k):
    """산지기에게 차린 거대한 잔칫상 (떡, 과일, 전, 막걸리 항아리)."""
    k.box((8.0, 3.0, 0.3), (0, 0, 1.4), "#8a3a2a", rough=0.5, bevel=0.06)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box((0.3, 0.3, 1.3), (sx * 3.7, sy * 1.3, 0.65), "#6a2a1e", bevel=0.03)
    items = [("#f2f0e8", 0.7), ("#e84a4a", 0.6), ("#f2c94a", 0.6), ("#8ac24a", 0.6), ("#e8a0b0", 0.6), ("#d89a4a", 0.5)]
    for j in range(12):
        c, s = items[j % len(items)]
        x, y = -3.2 + (j % 6) * 1.3, -0.6 + (j // 6) * 1.2
        k.cyl(0.5, 0.12, (x, y, 1.6), "#e8e2d4", sides=12, rough=0.3)
        for q in range(3):
            k.box((s * 0.5, s * 0.5, s * 0.35), (x + (q - 1) * 0.12, y, 1.75 + q * 0.18), c, rot=(0, 0, q * 30), rough=0.6,
                  bevel=0.04)
    k.cyl(0.6, 1.1, (3.4, 0.0, 2.1), "#6a4028", sides=12, r2=0.4, rough=0.4)               # 막걸리 항아리


def lantern_pole(k):
    k.cyl(0.1, 3.4, (0, 0, 1.7), WOOD, sides=6)
    k.box((0.6, 0.6, 0.8), (0, 0, 3.6), "#ff6a3a", emit=5.0, rough=0.6, bevel=0.06)
    k.box((0.7, 0.7, 0.1), (0, 0, 4.05), "#2a1a12", bevel=0.0)


def mud_mound(k):
    """산사태 흙더미 (바위 섞임)."""
    for j in range(18):
        a = j * 2.39996
        r = (j % 6) * 1.1
        s = 1.6 - (j % 5) * 0.2
        k.box((s * 1.6, s * 1.4, s), (r * math.cos(a), r * math.sin(a), max(0.4, 2.4 - r * 0.4)),
              ("#6a4a32", "#7a5a3a", "#8d8a80")[j % 3], rot=(j * 13 % 40, j * 29 % 40, j * 47 % 90), rough=1.0, bevel=0.1)


def rain_sheet(k):
    """폭우 줄기 (반투명 흰 줄 여러 개, 카메라 앞에서 아래로 움직이게)."""
    for j in range(60):
        x = -12 + (j * 7.3) % 24
        y = -8 + (j * 3.7) % 16
        z = (j * 5.1) % 14
        k.box((0.03, 0.03, 1.6), (x, y, z), "#c8d8f0", rot=(0, 8, 0), emit=0.8, rough=0.5, bevel=0.0)


BUILDERS = {n: globals()[n] for n in (
    "lottery_box slip slip_big slips_rain dosirak3 soban3 torch pickaxe amber_pile amber_few amber_one gold_sack gat_ground "
    "merchant_cart feast_table lantern_pole mud_mound rain_sheet").split()}

SIZES = {
    "lottery_box": dict(size=(1.9, 1.9, 2.0)),
    "slip": dict(size=(0.9, 0.1, 1.3), hand=True),
    "slip_big": dict(size=(2.2, 0.1, 3.2)),
    "slips_rain": dict(size=(9.0, 9.0, 5.0)),
    "dosirak3": dict(size=(2.2, 0.7, 0.8)),
    "soban3": dict(size=(3.2, 3.2, 1.5)),
    "torch": dict(size=(0.4, 2.0, 0.4), hand=True, grip=(0.0, 0.0, -0.4), hold_rot=(0.0, 0.0, 0.0)),
    "pickaxe": dict(size=(1.6, 2.4, 0.3), hand=True, grip=(0.0, 0.0, -0.6), hold_rot=(0.0, 0.0, 0.0)),
    "amber_pile": dict(size=(4.0, 4.0, 1.8)),
    "amber_few": dict(size=(1.6, 1.6, 0.6)),
    "amber_one": dict(size=(0.6, 0.6, 0.8), hand=True),
    "gold_sack": dict(size=(1.2, 1.2, 1.3), hand=True),
    "gat_ground": dict(size=(2.4, 2.4, 0.7)),
    "merchant_cart": dict(size=(4.6, 2.4, 2.0)),
    "feast_table": dict(size=(8.0, 3.0, 2.8)),
    "lantern_pole": dict(size=(0.7, 0.7, 4.2)),
    "mud_mound": dict(size=(12.0, 12.0, 4.0)),
    "rain_sheet": dict(size=(24.0, 16.0, 14.0)),
}
