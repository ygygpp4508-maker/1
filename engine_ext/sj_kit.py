# -*- coding: utf-8 -*-
"""4편 산골 마을 세트 공용 도구 (engine_ext, 2026-12): 분위기(룩) + 한옥/초가/돌담/장승/장독대/계단식 논/먼 산.

render/ 에 두고 setlib/sj_*.py 가 import 한다. sets.py 맨 끝에서 import 되어 LOOKS 에 sj_ 룩을 등록한다.
"""
import math

import sets as S
from sets import mat, emit_mat

# ------------------------------------------------------------------ 룩 (시간대 / 날씨)
S.LOOKS["sj_dawn"] = dict(          # 새벽 안개: 낮은 해, 짙은 흰 안개, 차분한 채도
    exposure=0.1, sat=0.95, contrast=0.02, lift=(0.02, 0.02, 0.03),
    bloom=0.45, bloom_threshold=0.85, bloom_size=0.65,
    haze=dict(color="#dfe6ea", start=40.0, scale=160.0, max=0.62),
    dof=((18.0, 0.0), (10.0, 3.0), (5.5, 6.0)),
    sun=dict(energy=2.2, elev=12.0, az=-60.0, color="#ffd8b0", angle=3.0),
    ambient=dict(color="#c4cce0", strength=0.75),
    sky=[(0.0, "#f4e2cc"), (0.08, "#e8e2dc"), (0.3, "#b8c8dc"), (1.0, "#7a96c0")],
    clouds=[(0.5, "#e2dcd8"), (0.75, "#fff2e0")])
S.LOOKS["sj_overcast"] = dict(      # 흐린 낮 (제비뽑기)
    exposure=0.0, sat=0.92, contrast=0.04, lift=(0.0, 0.0, 0.01),
    bloom=0.3, bloom_threshold=0.9, bloom_size=0.55,
    haze=dict(color="#c8cfd6", start=45.0, scale=120.0, max=0.75),
    dof=((18.0, 0.0), (10.0, 3.0), (5.5, 6.0)),
    sun=dict(energy=1.4, elev=55.0, az=-30.0, color="#eef0f2", angle=8.0),
    ambient=dict(color="#b4bccc", strength=0.85),
    sky=[(0.0, "#d4d8dc"), (0.2, "#b8bec6"), (1.0, "#8a929e")],
    clouds=[(0.4, "#9aa0a8"), (0.8, "#d8dce0")])
S.LOOKS["sj_storm"] = dict(         # 폭우 치는 밤 (산사태)
    exposure=0.05, sat=1.0, contrast=0.12, lift=(0.0, 0.0, 0.0),
    bloom=0.6, bloom_threshold=0.85, bloom_size=0.6,
    haze=dict(color="#1a2430", start=18.0, scale=55.0, max=0.85),
    dof=((18.0, 1.0), (10.0, 5.0), (5.5, 9.0)),
    sun=dict(energy=3.6, elev=55.0, az=40.0, color="#c8d4ff", angle=2.0),
    ambient=dict(color="#5a6a9a", strength=0.62), night=True)
S.LOOKS["sj_bluenight"] = dict(     # 회상 밤 (촌장이 몰래 캐는 장면): 푸른 달빛 + 횃불
    exposure=0.3, sat=1.05, contrast=0.08, lift=(0.0, 0.0, 0.02),
    bloom=0.65, bloom_threshold=0.8, bloom_size=0.6,
    haze=dict(color="#18284a", start=25.0, scale=60.0, max=0.8),
    dof=((18.0, 1.0), (10.0, 5.0), (5.5, 9.0)),
    sun=dict(energy=5.6, elev=45.0, az=30.0, color="#a8bcff", angle=2.0),
    ambient=dict(color="#5a74d0", strength=1.0), night=True)
S.LOOKS["sj_sepia"] = dict(         # 세피아 회상 (5년 전 아빠)
    exposure=0.15, sat=0.35, contrast=0.0, lift=(0.05, 0.03, 0.0),
    bloom=0.5, bloom_threshold=0.8, bloom_size=0.7,
    haze=dict(color="#d8c4a0", start=20.0, scale=60.0, max=0.85),
    dof=((18.0, 0.5), (10.0, 4.0), (5.5, 7.0)),
    sun=dict(energy=2.4, elev=30.0, az=-40.0, color="#ffe2b0", angle=3.0),
    ambient=dict(color="#d8c4a8", strength=0.7),
    sky=[(0.0, "#e8d4b0"), (0.3, "#d4bc94"), (1.0, "#a88a62")],
    clouds=[(0.5, "#c8b08a"), (0.75, "#f0e0c0")])
S.LOOKS["sj_cave"] = dict(          # 몸속 마을: 천장 틈 햇빛 기둥 + 따뜻한 주황 + 푸른 버섯
    exposure=0.25, sat=1.12, contrast=0.06, lift=(0.02, 0.01, 0.0),
    bloom=0.7, bloom_threshold=0.75, bloom_size=0.7,
    haze=dict(color="#6a4a3a", start=30.0, scale=90.0, max=0.6),
    dof=((18.0, 0.5), (10.0, 4.0), (5.5, 7.0)),
    sun=dict(energy=4.0, elev=75.0, az=-20.0, color="#ffe6b8", angle=1.5),
    ambient=dict(color="#c89a7a", strength=0.55), night=True)
S.LOOKS["sj_lamp"] = dict(          # 호롱불 켠 밤 부엌
    exposure=0.2, sat=1.1, contrast=0.06, lift=(0.02, 0.01, 0.0),
    bloom=0.6, bloom_threshold=0.8, bloom_size=0.6, haze=None,
    dof=((16.0, 0.5), (10.0, 4.0), (5.5, 7.0)),
    sun=dict(energy=0.0, elev=40.0, az=-30.0, color="#ffcf8a", angle=4.0, shadow=False),
    ambient=dict(color="#7a5a6a", strength=0.45), lights=1.0, night=True)
S.LOOKS["sj_home"] = dict(S.LOOKS["sj_lamp"], exposure=0.65,       # 가족 저녁상 (따뜻하고 밝은 호롱불)
                          ambient=dict(color="#a07e6a", strength=0.9))
S.LOOKS["sj_sunset"] = dict(S.LOOKS["dusk"], sky=[(0.0, "#ffd89a"), (0.06, "#ffae6a"), (0.25, "#f08a7a"),
                                                  (0.6, "#8a6ab8"), (1.0, "#3a3a7e")])

# ------------------------------------------------------------------ 재질
_M = {}


def M(name, color, rough=0.85, emit=0.0):
    key = (name, color)
    if key not in _M:
        _M[key] = emit_mat("sj_" + name, color, emit) if emit else mat("sj_" + name, color, rough)
    return _M[key]


def ground_mats(night=False):
    try:
        dirt = S._noise_mat("sj_madang", "#b8a07a", "#c8b088", scale=16.0, rough=0.95, bump=0.15)
        grass = S._noise_mat("sj_grass", "#5f9a40", "#76b04a", scale=18.0, rough=0.9, bump=0.15)
        field = S._noise_mat("sj_paddy", "#8ac24a", "#a0d05a", scale=30.0, rough=0.85, bump=0.1)
    except Exception:
        dirt, grass, field = M("madang", "#b8a07a"), M("grass", "#5f9a40"), M("paddy", "#8ac24a")
    return dirt, grass, field


class Local:
    """로컬 좌표(x 오른쪽, y 앞)로 상자를 놓으면 (x0, y0, yaw) 로 돌려서 Batch 에 넣음."""

    def __init__(self, B, x0, y0, yaw):
        self.B, self.x0, self.y0, self.yaw = B, x0, y0, yaw
        self.c, self.s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def p(self, x, y):
        return self.x0 + x * self.c - y * self.s, self.y0 + x * self.s + y * self.c

    def box(self, x, y, z, sx, sy, sz, m, yaw=0.0):
        X, Y = self.p(x, y)
        self.B.box((X, Y, z), (sx, sy, sz), m, yaw=self.yaw + yaw)

    def cone(self, x, y, z, r0, r1, h, m, sides=8, rot=0.0):
        X, Y = self.p(x, y)
        self.B.cone((X, Y, z), r0, r1, h, m, sides=sides, rot=rot + math.radians(self.yaw))


# ------------------------------------------------------------------ 건물
def hanok(B, x, y, yaw, w=12.0, d=8.0, kind="choga", night=False, lit=False, rng=None, big=False):
    """한국 전통 집. kind: choga(초가, 둥근 볏짚 지붕) | giwa(기와, 검회색 기와 + 들린 처마). 정면(문)은 로컬 +y."""
    L = Local(B, x, y, yaw)
    stone = M("gidan", "#a8a49a", 0.95)
    wall = M("wall", "#efe7d4", 0.9)
    post = M("post", "#7a5233", 0.8)
    paper = M("hanji", "#f6eedc", 0.6, emit=(2.2 if (night and lit) else 0.0)) if lit else M("hanji_d", "#f2ead6", 0.7)
    lattice = M("lattice", "#6a4428", 0.8)
    h = 5.2 if not big else 6.4
    L.box(0, 0, 0.45, w + 1.4, d + 1.4, 0.9, stone)                                 # 기단
    for k in range(int((w + 1.4) / 1.6)):
        L.box(-w / 2 - 0.7 + 0.8 + k * 1.6, d / 2 + 0.71, 0.45, 1.4, 0.04, 0.7, M("gidan2", "#8e8a80", 0.95))
    L.box(0, 0, 0.9 + h / 2, w, d, h, wall)                                          # 벽
    for px in (-w / 2, -w / 6, w / 6, w / 2):                                       # 기둥
        for py in (-d / 2, d / 2):
            L.box(px, py, 0.9 + h / 2, 0.55, 0.55, h, post)
    L.box(0, d / 2, 0.9 + h - 0.3, w + 0.3, 0.5, 0.5, post)                          # 도리
    L.box(0, -d / 2, 0.9 + h - 0.3, w + 0.3, 0.5, 0.5, post)
    L.box(0, d / 2 + 0.05, 1.3, w + 0.2, 0.3, 0.3, post)                            # 하인방
    # 창호 (격자 문) 정면 3칸
    for cx in (-w / 3, 0.0, w / 3):
        L.box(cx, d / 2 + 0.06, 0.9 + h * 0.48, w / 3 - 1.0, 0.1, h * 0.7, paper)
        for g in range(1, 4):
            L.box(cx, d / 2 + 0.13, 0.9 + h * 0.13 + g * h * 0.175, w / 3 - 1.0, 0.06, 0.12, lattice)
        for g in (-1, 0, 1):
            L.box(cx + g * (w / 3 - 1.0) / 3.2, d / 2 + 0.13, 0.9 + h * 0.48, 0.12, 0.06, h * 0.7, lattice)
    L.box(0, d / 2 + 1.3, 1.0, w * 0.8, 1.8, 0.2, M("maru", "#9a6a40", 0.7))       # 툇마루
    top = 0.9 + h
    if kind == "choga":                                                            # 둥근 볏짚 지붕 (층층이 둥글게)
        straw = M("straw", "#c8a058", 0.95)
        straw2 = M("straw2", "#b48a46", 0.95)
        rope = M("straw_rope", "#8a6a38", 0.95)
        layers = [(w + 2.6, d + 2.6, 0.9, straw2), (w + 2.0, d + 2.0, 1.0, straw), (w + 1.0, d + 1.0, 1.0, straw),
                  (w - 0.6, d - 1.2, 0.9, straw), (w - 2.6, d - 3.4, 0.7, straw2)]
        z = top
        for (sx, sy, sz, m_) in layers:
            L.box(0, 0, z + sz / 2, sx, sy, sz, m_)
            z += sz * 0.92
        for k in range(5):                                                         # 새끼줄 그물
            xx = -w / 2 + (k + 0.5) * w / 5
            L.box(xx, 0, top + 2.0, 0.18, d + 2.2, 3.4, rope)
    else:                                                                          # 기와 지붕
        tile = M("giwa", "#4a4f58", 0.6)
        tile2 = M("giwa2", "#3a3e46", 0.6)
        white = M("giwa_w", "#e8e4dc", 0.8)
        layers = [(w + 3.4, d + 3.4, 0.6, tile2), (w + 2.6, d + 2.2, 0.8, tile), (w + 1.8, d + 0.6, 0.9, tile),
                  (w + 1.2, d - 1.2, 0.9, tile), (w + 0.8, d - 3.4, 0.8, tile), (w + 0.8, 1.0, 0.7, tile2)]
        z = top
        for (sx, sy, sz, m_) in layers:
            L.box(0, 0, z + sz / 2, sx, sy, sz, m_)
            z += sz * 0.95
        L.box(0, 0, z + 0.25, w + 1.2, 0.8, 0.5, white)                             # 용마루 흰 줄
        for sx in (-1, 1):                                                         # 들린 처마 끝 (네 귀퉁이)
            for sy in (-1, 1):
                L.box(sx * (w / 2 + 1.7), sy * (d / 2 + 1.7), top + 0.75, 1.0, 1.0, 0.5, tile2)
            L.box(sx * (w / 2 + 0.6), 0, z + 0.55, 0.6, 1.0, 1.0, tile2)           # 용마루 끝 치미
    return top


def stone_wall(B, x0, y0, x1, y1, h=2.2, rng=None):
    """돌담: 크고 작은 돌을 쌓고 위에 기와 한 줄."""
    L = math.hypot(x1 - x0, y1 - y0)
    yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))
    n = max(1, int(L / 1.4))
    cols = [M("dol1", "#9a958a", 0.95), M("dol2", "#b0aa9c", 0.95), M("dol3", "#857f74", 0.95)]
    for i in range(n):
        u = (i + 0.5) / n
        x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
        for row in range(int(h / 0.7)):
            j = (i + row) % 3
            jit = (rng.uniform(-0.15, 0.15) if rng else 0)
            B.box((x + jit, y, 0.35 + row * 0.7), (1.45, 1.0, 0.68), cols[j], yaw=yaw + (rng.uniform(-6, 6) if rng else 0))
    B.box(((x0 + x1) / 2, (y0 + y1) / 2, h + 0.3), (L + 0.4, 1.4, 0.4), M("giwa2", "#3a3e46", 0.6), yaw=yaw)


def jangseung(B, x, y, yaw, male=True):
    """장승 한 쌍 중 하나: 기둥 + 무서운 얼굴 + 모자 (직접 디자인)."""
    L = Local(B, x, y, yaw)
    wood = M("jang_wood", "#8a6a4a", 0.9)
    red = M("jang_red", "#b83a2e", 0.8)
    ink = M("jang_ink", "#1e1a18", 0.8)
    white = M("jang_white", "#f0ece0", 0.8)
    L.box(0, 0, 3.0, 1.1, 1.1, 6.0, wood)
    L.box(0, 0, 6.1, 1.3, 1.3, 1.8, red if male else wood)                         # 얼굴
    for sx in (-0.3, 0.3):
        L.box(sx, 0.66, 6.4, 0.34, 0.06, 0.34, white)                              # 왕방울 눈
        L.box(sx, 0.7, 6.4, 0.16, 0.04, 0.16, ink)
        L.box(sx, 0.68, 6.75, 0.44, 0.06, 0.1, ink)                                # 눈썹
    L.box(0, 0.68, 5.65, 0.7, 0.06, 0.2, white)                                    # 이빨
    for sx in (-0.42, 0.42):
        L.box(sx, 0.68, 5.55, 0.1, 0.06, 0.4, white)                               # 송곳니
    if male:
        L.box(0, 0, 7.3, 1.6, 1.6, 0.25, ink)                                      # 관모
        L.box(0, 0, 7.7, 0.9, 0.9, 0.6, ink)
    else:
        L.box(0, 0, 7.1, 1.4, 1.4, 0.3, M("jang_g", "#3a6a4a", 0.8))
    for k in range(3):                                                             # 글씨 자리 (흰 띠 + 검은 줄)
        L.box(0, 0.56, 2.0 + k * 0.9, 0.5, 0.06, 0.12, ink)


def jangdok(B, x, y, rng, n=7):
    """장독대: 돌 단 위 크고 작은 항아리."""
    B.box((x, y, 0.35), (5.0, 3.4, 0.7), M("gidan", "#a8a49a", 0.95))
    jar = M("onggi", "#6a4028", 0.4)
    lid = M("onggi_lid", "#58341f", 0.5)
    for i in range(n):
        jx, jy = x - 1.8 + (i % 4) * 1.2, y - 0.7 + (i // 4) * 1.3
        s = rng.uniform(0.7, 1.1)
        B.cone((jx, jy, 0.7), 0.35 * s, 0.55 * s, 0.6 * s, jar, sides=10)
        B.cone((jx, jy, 0.7 + 0.6 * s), 0.55 * s, 0.35 * s, 0.5 * s, jar, sides=10)
        B.cone((jx, jy, 0.7 + 1.1 * s), 0.38 * s, 0.38 * s, 0.12, lid, sides=10)


def zelkova(B, x, y, s=1.0, rng=None):
    """마을 어귀 큰 느티나무 (넓게 퍼진 둥근 잎)."""
    trunk = M("zel_trunk", "#6a4a32", 0.9)
    leaf = M("zel_leaf", "#4c8a36", 0.85)
    leaf2 = M("zel_leaf2", "#5f9e42", 0.85)
    B.cone((x, y, 0), 1.4 * s, 1.0 * s, 6.0 * s, trunk, 8)
    for (dx, dy, a) in ((2.2, 0, 30), (-2.0, 0.8, -35), (0.3, -2.0, 0)):
        B.box((x + dx * s * 0.6, y + dy * s * 0.6, 6.6 * s), (0.8 * s, 0.8 * s, 3.4 * s), trunk, yaw=a)
    for k, (dx, dy, dz, r) in enumerate(((0, 0, 8.0, 6.5), (3.6, 1.2, 7.4, 4.2), (-3.8, -0.6, 7.6, 4.4), (0.8, -3.4, 7.8, 4.0),
                                         (-1.2, 3.2, 8.4, 3.8), (0, 0, 10.4, 4.4))):
        m_ = leaf if k % 2 else leaf2
        B.cone((x + dx * s, y + dy * s, dz * s), r * s, r * 0.95 * s, 1.6 * s, m_, 10, k * 0.4)
        B.cone((x + dx * s, y + dy * s, (dz + 1.6) * s), r * 0.95 * s, r * 0.45 * s, 1.4 * s, m_, 10, k * 0.4)
    # 금줄 + 오색 천 (서낭나무)
    B.cone((x, y, 2.6 * s), 1.32 * s, 1.3 * s, 0.25, M("rope", "#c8a86a", 1.0), 12)
    for k in range(0):   # 오색 천 제거 (코르소 요청)
        a = 2 * math.pi * k / 8
        c = ("#e84a4a", "#f2c94a", "#4a8ae8", "#f4f0e2", "#3fa65b")[k % 5]
        B.box((x + 1.35 * s * math.cos(a), y + 1.35 * s * math.sin(a), 2.1 * s), (0.25, 0.06, 0.9), M("cloth%d" % (k % 5), c, 0.9),
              yaw=math.degrees(a) + 90)


def pine(B, x, y, s=1.0, dark=False):
    trunk = M("pine_trunk", "#7a4a2e", 0.9)
    leaf = M("pine_leaf_d" if dark else "pine_leaf", "#2a5a34" if dark else "#3a7040", 0.88)
    B.cone((x, y, 0), 0.35 * s, 0.28 * s, 2.4 * s, trunk, 6)
    for j, (r, h) in enumerate(((2.2, 2.4), (1.7, 2.2), (1.1, 2.0))):
        B.cone((x, y, (1.8 + j * 1.7) * s), r * s, 0.2 * s, h * s, leaf, 7, j * 0.5)


def far_ranges(B, rng, y=-420, n=10, spread=1000, night=False, hmin=70, hmax=150):
    """한국 산 능선: 겹겹이 둥근 초록 산 (안개 속으로 옅어짐)."""
    cols = ["#4a7a4a", "#5a8a5a", "#6a9a6a"] if not night else ["#1e2a36", "#24323e", "#2a3a48"]
    for row in range(3):
        m_ = M("range%d%s" % (row, "n" if night else ""), cols[row], 0.95)
        for i in range(n):
            x = -spread / 2 + i * spread / (n - 1) + rng.uniform(-40, 40)
            h = rng.uniform(hmin, hmax) * (1 - row * 0.15)
            r = rng.uniform(110, 170)
            yy = y - row * 90 + rng.uniform(-40, 40)
            B.cone((x, yy, -2), r, r * 0.25, h, m_, sides=9, rot=rng.uniform(0, 1))
            B.cone((x, yy, h - 2), r * 0.25, 0.0, h * 0.12, m_, sides=9, rot=rng.uniform(0, 1))


def terraces(B, x, y, yaw, steps=4, w=26.0, d=6.0, rise=1.4):
    """계단식 논: 물 고인 논(하늘색 반사) + 초록 벼 + 흙 둑."""
    L = Local(B, x, y, yaw)
    dam = M("dam", "#8a6a4a", 0.95)
    water = M("nonmul", "#9ac8d8", 0.15)
    rice = M("rice", "#7ab84a", 0.85)
    for k in range(steps):
        z = k * rise
        L.box(0, -k * d, z / 2, w - k * 1.5, d, max(0.3, z), dam)
        L.box(0, -k * d, z + 0.05, w - k * 1.5 - 0.8, d - 0.8, 0.12, water if k % 2 else rice)
        if k % 2:
            for r in range(int((w - k * 1.5 - 1) / 1.2)):
                L.box(-(w - k * 1.5) / 2 + 1 + r * 1.2, -k * d, z + 0.35, 0.18, d - 1.2, 0.5, rice)


def stream(B, x0, x1, y, width=4.0):
    B.box(((x0 + x1) / 2, y, 0.03), (x1 - x0, width, 0.06), M("stream", "#7ab8d8", 0.1))
    B.box(((x0 + x1) / 2, y - width / 2 - 0.4, 0.15), (x1 - x0, 0.8, 0.3), M("dol2", "#b0aa9c", 0.95))
    B.box(((x0 + x1) / 2, y + width / 2 + 0.4, 0.15), (x1 - x0, 0.8, 0.3), M("dol2", "#b0aa9c", 0.95))


def bridge(B, x, y, length=7.0, width=2.6):
    wood = M("bridge", "#8a6040", 0.8)
    for k in range(int(length / 0.6)):
        B.box((x, y - length / 2 + 0.3 + k * 0.6, 0.6), (width, 0.5, 0.2), wood)
    for sx in (-1, 1):
        B.box((x + sx * width / 2, y, 1.2), (0.2, length, 0.15), wood)
        for k in range(4):
            B.box((x + sx * width / 2, y - length / 2 + k * length / 3, 0.9), (0.2, 0.2, 1.0), wood)


def flag_line(B, x0, y0, x1, y1, z=7.5, sag=1.2):
    """오색 천 줄."""
    L = math.hypot(x1 - x0, y1 - y0)
    yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))
    rope = M("rope", "#c8a86a", 1.0)
    B.box(((x0 + x1) / 2, (y0 + y1) / 2, z), (L, 0.08, 0.08), rope, yaw=yaw)
    cols = ("#e84a4a", "#f2c94a", "#4a8ae8", "#f4f0e2", "#3fa65b")
    n = int(L / 1.3)
    for i in range(n):
        u = (i + 0.5) / n
        s_ = sag * (1 - (2 * u - 1) ** 2)
        B.box((x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, z - s_ - 0.55), (0.7, 0.06, 1.0), M("cloth%d" % (i % 5), cols[i % 5], 0.9),
              yaw=yaw)


def laundry(B, x0, y, x1, z=3.2):
    wood = M("post", "#7a5233", 0.8)
    B.box((x0, y, z / 2), (0.25, 0.25, z), wood)
    B.box((x1, y, z / 2), (0.25, 0.25, z), wood)
    B.box(((x0 + x1) / 2, y, z - 0.1), (x1 - x0, 0.05, 0.05), M("rope", "#c8a86a", 1.0))
    cols = ("#f4f0e2", "#c8d8e8", "#f2c8c8", "#f4f0e2")
    n = int((x1 - x0) / 1.4)
    for i in range(n):
        B.box((x0 + 0.8 + i * 1.4, y, z - 0.8), (1.0, 0.05, 1.3), M("cloth_l%d" % (i % 4), cols[i % 4], 0.9))
