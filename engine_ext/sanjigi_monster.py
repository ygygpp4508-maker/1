# -*- coding: utf-8 -*-
"""산지기: 백 년 동안 마을 뒷산으로 엎드려 있던 거대한 몬스터 (직접 모델링, 4편 2026-12).

거북 등껍질 같은 산 능선(소나무 숲, 산길, 돌탑, 폭포) + 사슴뿔처럼 엉킨 나무뿌리(등불, 소원 띠) + 집채만 한 호박색 눈 +
성문 기둥 같은 돌 이빨 + 가슴 틈의 주황빛(몸속 마을의 불빛) + 몸에 박힌 호박석 + 백 년 된 금줄과 부적.

creatures.build("sanjigi[:옵션:옵션...]") 로 만든다. 정면 +y, scale 1 에서 길이 약 22, 선 키 약 12.
옵션 (콜론으로 여러 개):
  sleep   엎드려 산처럼 보임 (눈 감음, 머리를 앞발 위에 얹음)      stand   일어선 모습 (기본)
  open    입을 크게 벌림 (안쪽 주황빛 + 김)                          wall    오른팔을 높이 들어 벽처럼 막음
  shut    눈 감김 (stand 에서도)                                     mined   호박석이 캐여 검은 상처 (촌장 짓)
  healed  상처가 메워져 빛나는 호박석                                arm     팔 하나만 (땅에서 솟는 산사태 벽 장면)
  noeyes  눈빛 끔 (멀리서 산처럼만)                               awake   sleep 에서 눈만 뜸
  bow     머리를 땅까지 숙임 (open 과 같이 쓰면 입이 땅 높이의 동굴 입구)
"""
import math
import random

ROCK1, ROCK2, ROCK3 = "#7c7a72", "#8d8a80", "#9c988c"      # 화강암 세 톤
ROCKD = "#5c5a54"
MOSS1, MOSS2 = "#4f7a3a", "#6b8f45"
PINE1, PINE2 = "#2f5e34", "#3d7340"
TRUNK = "#6b4a2e"
ROOT = "#6e5236"
ROOT2 = "#8a6a46"
AMBER = "#ffb13b"
AMBER_HI = "#ffe08a"
EYE = "#ffb52e"
GLOW = "#ff8a2a"
TOOTH = "#e6dccb"
WATER = "#8fd0f2"
FOAM = "#f2fbff"
ROPE = "#c8a86a"
PAPER = "#f4f0e2"
LANTERN = "#ff6a3a"
SCAR = "#1e1a18"


def _pine(k, x, y, z, s, rng):
    k.cyl(0.12 * s, 0.6 * s, (x, y, z + 0.3 * s), TRUNK, sides=6, rough=0.9)
    c = PINE1 if rng.random() < 0.5 else PINE2
    for j, (r, h) in enumerate(((0.75, 1.0), (0.58, 0.9), (0.38, 0.8))):
        k.cyl(r * s, h * s, (x, y, z + (0.55 + j * 0.55 + h / 2) * s), c, r2=0.05 * s, sides=7, rough=0.9)


def _rock_blob(k, x, y, z, sx, sy, sz, c=ROCK2, rot=(0, 0, 0), moss=True):
    k.box((sx, sy, sz), (x, y, z), c, rot=rot, rough=0.95, bevel=min(sx, sy, sz) * 0.12)
    if moss:
        k.box((sx * 0.86, sy * 0.86, sz * 0.18), (x, y, z + sz * 0.5), MOSS1, rot=rot, rough=0.95, bevel=0.05)


def _amber(k, x, y, z, s, mined=False, healed=False, rot=(0, 0, 0)):
    if mined:
        k.box((s * 1.1, s * 1.1, s * 0.4), (x, y, z), SCAR, rot=rot, rough=1.0, bevel=0.05)
        k.box((s * 0.3, s * 0.3, s * 0.42), (x, y, z), GLOW, rot=rot, emit=1.2, bevel=0.02)     # 약하게 남은 빛
        return
    e = 9.0 if healed else 5.0
    k.box((s * 0.7, s * 0.7, s * 1.1), (x, y, z + s * 0.2), AMBER, rot=(rot[0] + 10, rot[1] + 15, rot[2] + 45), emit=e,
          rough=0.25, bevel=0.06)
    k.box((s * 0.4, s * 0.4, s * 0.7), (x + s * 0.4, y, z + s * 0.05), AMBER_HI, rot=(rot[0] - 20, rot[1], 30),
          emit=e * 1.2, rough=0.2, bevel=0.04)


def _shell(k, z0, rng, mined, healed, sleep):
    """등 = 산 능선. 계단식으로 쌓은 바위 + 숲 + 산길 + 돌탑 + 폭포 + 호박석."""
    # 등 껍질 층 (아래가 넓고 위로 갈수록 좁은 계단식 언덕)
    layers = [(12.0, 16.0, 2.4, ROCK1), (10.6, 14.4, 2.0, ROCK2), (8.6, 12.0, 1.8, ROCK3), (6.2, 9.0, 1.6, ROCK2),
              (3.6, 5.6, 1.4, ROCK1)]
    z = z0
    for i, (sx, sy, sz, c) in enumerate(layers):
        k.box((sx, sy, sz), (0, -1.0 - i * 0.2, z + sz / 2), c, rough=0.95, bevel=0.35)
        k.box((sx - 0.5, sy - 0.5, 0.35), (0, -1.0 - i * 0.2, z + sz + 0.05), MOSS1 if i % 2 else MOSS2, rough=0.95,
              bevel=0.12)                                          # 층마다 이끼 덮인 턱
        z += sz
    top = z
    # 옆구리: 비탈진 바위 덩어리와 흙 (박스 층이 건물처럼 보이지 않게 가장자리를 무너뜨림)
    for j in range(26):
        a = 2 * math.pi * j / 26 + rng.uniform(-0.1, 0.1)
        rx_, ry_ = 6.2 + rng.uniform(-0.4, 0.4), 8.2 + rng.uniform(-0.4, 0.4)
        x, y = math.cos(a) * rx_, -1.0 + math.sin(a) * ry_
        if y > 6.0 and abs(x) < 3.5:
            continue
        zz = z0 + rng.uniform(0.6, 3.6)
        s_ = rng.uniform(1.2, 2.4)
        _rock_blob(k, x, y, zz, s_ * 1.2, s_, s_ * 0.9, (ROCK1, ROCK2, ROCK3)[j % 3],
                   rot=(rng.uniform(-14, 14), rng.uniform(-14, 14), rng.uniform(0, 90)))
        if j % 2 == 0:
            _pine(k, x * 0.96, y * 0.96, zz + s_ * 0.45, rng.uniform(0.6, 0.95), rng)
    # 능선 바위 (울퉁불퉁한 봉우리)
    for (x, y, s) in ((0.0, -0.4, 1.6), (-0.9, -2.6, 1.2), (0.8, 1.6, 1.0), (0.2, -4.4, 1.1)):
        _rock_blob(k, x, y, top + s * 0.4, s * 1.4, s * 1.6, s, ROCK3)
    # 숲: 층 위에 소나무 (껍질 가장자리에 많이)
    for i, (sx, sy, sz, _) in enumerate(layers):
        zz = z0 + sum(L[2] for L in layers[: i + 1]) + 0.2
        n = 22 - i * 4
        for j in range(n):
            a = 2 * math.pi * (j + rng.random() * 0.5) / n
            x = math.cos(a) * (sx / 2 - 0.6)
            y = -1.0 - i * 0.2 + math.sin(a) * (sy / 2 - 0.6)
            if y > 5.6 and abs(x) < 2.6:
                continue                                          # 머리 뒤는 비움
            _pine(k, x, y, zz, rng.uniform(0.7, 1.15), rng)
    for j in range(9):                                            # 꼭대기 숲
        _pine(k, rng.uniform(-1.4, 1.4), rng.uniform(-3.5, 2.0), top + 0.3, rng.uniform(0.8, 1.2), rng)
    # 산길 (지그재그로 오르는 흙길)
    path = [(-4.8, -6.0, z0 + 2.45), (-3.2, -6.2, z0 + 2.5), (-3.4, -4.4, z0 + 4.45), (-1.8, -3.6, z0 + 4.5),
            (-2.0, -2.0, z0 + 6.25), (-0.8, -1.6, z0 + 6.3)]
    for (x, y, zz) in path:
        k.box((1.8, 0.7, 0.08), (x, y, zz), "#b89a6a", rot=(0, 0, 25), rough=1.0, bevel=0.0)
    # 돌탑
    for j in range(5):
        k.box((0.5 - j * 0.07, 0.5 - j * 0.07, 0.22), (1.0, -3.6, top + 0.1 + j * 0.22), ROCK3, rot=(0, 0, j * 23),
              rough=0.9, bevel=0.04)
    # 등 가운데 틈: 몸속 마을의 불빛 + 굴뚝 연기 (복선)
    k.box((0.5, 3.0, 0.2), (-1.4, 0.8, top - 0.1), GLOW, rot=(0, 0, 12), emit=4.0, bevel=0.0)
    for j in range(4):
        k.sphere(0.14 + j * 0.06, (-1.3 + j * 0.12, 0.8, top + 0.4 + j * 0.45), "#d8d4cc", rough=1.0)
    # 호박석 (어깨와 등 옆구리)
    spots = [(-4.6, 3.6, z0 + 3.0, 0.9), (4.7, 3.2, z0 + 3.2, 1.0), (-4.2, -3.5, z0 + 3.4, 0.8), (3.8, -4.4, z0 + 3.0, 0.9),
             (-2.6, 1.6, z0 + 6.4, 0.7), (2.4, -0.8, z0 + 6.6, 0.8), (0.6, 4.2, z0 + 5.4, 0.6), (-3.2, -6.4, z0 + 2.6, 0.7)]
    for i, (x, y, zz, s) in enumerate(spots):
        _amber(k, x, y, zz, s, mined=(mined and i % 4 != 3), healed=healed)
    # 폭포: 왼쪽 어깨에서 흘러내림 (물줄기 3단 + 물보라)
    if not sleep:
        for j, (dx, h) in enumerate(((0.0, 3.4), (0.35, 2.6), (-0.25, 2.0))):
            k.box((0.9 - j * 0.2, 0.18, h), (-6.15 + dx * 0.2, 4.0 + dx, z0 + 3.6 - j * 0.3 - h / 2), WATER, emit=0.6,
                  rough=0.1, bevel=0.0)
        for j in range(5):
            k.sphere(0.35, (-6.3 + j * 0.15 - 0.3, 4.0 + (j % 2) * 0.3, z0 + 0.3), FOAM, rough=0.8)
    else:
        k.box((0.9, 0.18, 3.0), (-6.1, 2.0, z0 + 1.2), WATER, emit=0.5, rough=0.1, bevel=0.0)
    # 금줄: 몸통을 두른 굵은 새끼줄 + 흰 종이 (빛바램, 해짐)
    for (y, zz) in ((2.4, z0 + 1.2), (-3.6, z0 + 1.0)):
        k.box((12.3, 0.35, 0.35), (0, y, zz + 0.9), ROPE, rough=1.0, bevel=0.1)
        for j in range(9):
            x = -5.2 + j * 1.3
            k.box((0.28, 0.05, 0.7), (x, y + 0.2, zz + 0.45), PAPER, rot=(0, 18 if j % 2 else -18, 0), rough=1.0, bevel=0.0)
    return top


def _head(k, y0, z0, pose_open, shut, sleep, eyes_on, breath=False):
    """머리: 화강암 블록, 눈 3개, 뿔, 이빨. 머리 중심 (0, y0+2, z0+2)."""
    hy, hz = y0 + 2.2, z0 + 2.2
    k.box((5.0, 4.0, 3.6), (0, hy, hz), ROCK2, rough=0.95, bevel=0.4)                    # 머리통
    k.box((5.4, 1.4, 1.0), (0, hy + 1.6, hz + 1.3), ROCK3, rough=0.95, bevel=0.25)        # 툭 튀어나온 이마/눈썹
    k.box((5.0, 1.2, 0.3), (0, hy + 1.5, hz + 1.9), MOSS1, rough=0.95, bevel=0.1)         # 이마 위 이끼
    k.box((4.4, 3.4, 0.25), (0, hy - 0.2, hz + 1.85), MOSS2, rough=0.95, bevel=0.08)      # 정수리 풀
    for (x, y, z, L, r) in ((-1.6, hy + 2.05, hz + 0.6, 1.1, 30), (1.5, hy + 2.05, hz + 0.2, 0.9, -40),
                            (0.2, hy + 2.06, hz - 0.6, 1.3, 80), (-2.4, hy + 1.0, hz - 1.0, 1.0, 10)):
        k.box((L, 0.06, 0.08), (x, y, z), ROCKD, rot=(0, r, 0), rough=1.0, bevel=0.0)    # 금 / 흉터
    k.box((0.9, 0.06, 0.12), (2.0, hy + 2.05, hz - 0.9), "#b07a5a", rot=(0, 55, 0), rough=1.0, bevel=0.0)
    for sx in (-1, 1):
        k.box((1.3, 1.6, 1.6), (sx * 2.55, hy + 1.2, hz - 0.3), ROCK3, rot=(0, sx * 10, sx * 8), rough=0.95, bevel=0.3)   # 광대 바위
        k.box((1.1, 1.0, 0.3), (sx * 2.6, hy + 1.3, hz + 0.6), MOSS2, rough=0.95, bevel=0.08)
        for j, xx in enumerate((2.25, 2.5, 0.25)):                                             # 이마에서 늘어진 덩굴 (눈 바깥)
            L = 0.9 + j * 0.4
            k.box((0.14, 0.1, L), (sx * xx, hy + 2.36, hz + 1.25 - L / 2), MOSS1 if j % 2 else "#3f6a30",
                  rough=0.95, bevel=0.0)
    for j in range(7):                                                                           # 턱 밑 이끼 수염
        L = 0.7 + (j % 3) * 0.45
        k.box((0.18, 0.18, L), (-1.8 + j * 0.6, hy + 1.6, hz - 2.6 - L / 2 - (1.6 if pose_open else 0.0)), "#3f6a30",
              rough=0.95, bevel=0.0)
    # 눈 (집채만 한 호박색 눈 2 + 이마의 반쯤 감긴 작은 눈)
    for sx in (-1, 1):
        ex, ey, ez = sx * 1.4, hy + 2.02, hz + 0.65
        k.box((1.7, 0.3, 1.4), (ex, ey - 0.05, ez), "#3a3832", rough=1.0, bevel=0.15)     # 눈두덩 그늘 (깊게)
        if shut or sleep:
            k.box((1.45, 0.2, 1.1), (ex, ey + 0.08, ez), ROCK3, rough=0.95, bevel=0.15)   # 감은 눈꺼풀 (이끼 낀 바위판)
            k.box((1.2, 0.08, 0.06), (ex, ey + 0.2, ez - 0.1), ROCKD, rough=1.0, bevel=0.0)
            k.box((1.3, 0.22, 0.25), (ex, ey + 0.1, ez + 0.5), MOSS1, rough=0.95, bevel=0.05)
        else:
            k.sphere(0.6, (ex, ey, ez), EYE, scale=(1.15, 0.45, 0.9), emit=6.0 if eyes_on else 1.0, rough=0.2)
            k.box((0.16, 0.12, 0.8), (ex, ey + 0.26, ez), "#241608", rough=0.3, bevel=0.03)     # 세로 동공
            k.sphere(0.12, (ex - sx * 0.25, ey + 0.27, ez + 0.3), "#fff6d8", emit=8.0, rough=0.1)   # 반짝
            k.box((1.6, 0.4, 0.3), (ex, ey + 0.05, ez + 0.62), ROCK3, rot=(0, -sx * 8, 0), rough=0.95, bevel=0.1)  # 윗눈꺼풀
    k.box((0.7, 0.15, 0.32), (0, hy + 2.12, hz + 1.25), ROCK3, rough=0.95, bevel=0.06)     # 세 번째 눈 (반쯤 감김)
    k.box((0.5, 0.1, 0.12), (0, hy + 2.2, hz + 1.16), EYE, emit=3.0 if not (shut or sleep) else 0.6, bevel=0.0)
    # 코 (콧구멍 + 콧김 안개)
    k.box((1.8, 0.9, 0.8), (0, hy + 2.2, hz - 0.35), ROCK3, rough=0.95, bevel=0.2)
    for sx in (-1, 1):
        k.box((0.35, 0.1, 0.25), (sx * 0.45, hy + 2.66, hz - 0.45), "#2a2622", rough=1.0, bevel=0.03)
        if breath:
            for j in range(3):
                k.sphere(0.16 + j * 0.08, (sx * (0.55 + j * 0.3), hy + 2.9 + j * 0.45, hz - 0.5 - j * 0.15), "#eef2f4",
                         rough=1.0)
    # 턱 + 이빨 (성문 기둥만 한 돌 이빨 위 4 아래 4)
    jaw_drop = 1.6 if pose_open else 0.0
    mz = hz - 1.25
    if pose_open:
        k.box((4.2, 2.6, 2.0), (0, hy + 0.2, mz - 0.9), "#2a140c", rough=1.0, bevel=0.2)            # 입 속 어둠 (안쪽)
        k.box((2.6, 0.3, 1.2), (0, hy + 1.52, mz - 0.95), GLOW, emit=7.0, rough=0.6, bevel=0.1)      # 목구멍 주황빛
        k.box((1.4, 0.3, 0.7), (0, hy + 1.56, mz - 0.95), "#ffe2a0", emit=14.0, rough=0.5, bevel=0.08)
        k.box((4.0, 0.2, 0.25), (0, hy + 1.5, mz - 1.95), "#8a3a2a", rough=0.8, bevel=0.05)          # 혀 끝
        for j in range(6):                                                                         # 목구멍 속 푸른 버섯 불빛
            k.box((0.18, 0.18, 0.18), (-1.6 + j * 0.65, hy + 1.45, mz - 0.25 - (j % 2) * 0.4), "#7ae8ff", emit=6.0,
                  bevel=0.02)
    for j, x in enumerate((-1.5, -0.5, 0.5, 1.5)):
        h = 0.95 if j in (0, 3) else 0.75
        k.box((0.5, 0.5, h), (x, hy + 1.7, mz - h / 2 + 0.25), TOOTH, rough=0.8, bevel=0.08)           # 윗니
    jy, jz = hy + 0.4, mz - 0.9 - jaw_drop
    k.box((4.6, 3.4, 1.0), (0, jy, jz - 0.35), ROCK1, rot=(-12 if pose_open else 0, 0, 0), rough=0.95, bevel=0.3)  # 아래턱
    k.box((4.0, 2.6, 0.2), (0, jy, jz - 0.86), MOSS1, rough=0.95, bevel=0.05)
    for j, x in enumerate((-1.6, -0.6, 0.6, 1.6)):
        h = 0.9 if j in (0, 3) else 0.6
        k.box((0.5, 0.5, h), (x, jy + 1.3, jz + 0.1 + h / 2), TOOTH, rough=0.8, bevel=0.08)           # 아랫니
    # 뿔: 오래된 나무뿌리가 엉킨 사슴뿔 + 등불 + 소원 띠
    for sx in (-1, 1):
        base = (sx * 1.7, hy - 0.6, hz + 1.8)
        segs = [((0, 0, 1.6), 0.45), ((sx * 0.9, -0.3, 1.4), 0.38), ((sx * 0.4, 0.4, 1.3), 0.3), ((sx * 0.9, -0.2, 0.9), 0.22)]
        p = list(base)
        for j, (d, r) in enumerate(segs):
            q = [p[0] + d[0], p[1] + d[1], p[2] + d[2]]
            m = [(p[i] + q[i]) / 2 for i in range(3)]
            L = math.sqrt(sum(v * v for v in d))
            ry = math.degrees(math.atan2(d[0], d[2]))
            rx = -math.degrees(math.atan2(d[1], math.hypot(d[0], d[2])))
            k.box((r, r, L + r * 0.6), tuple(m), ROOT if j % 2 == 0 else ROOT2, rot=(rx, ry, 0), rough=0.95, bevel=r * 0.25)
            # 곁가지
            bx = [m[0] - sx * 0.55, m[1] + 0.2, m[2] + 0.35]
            k.box((r * 0.55, r * 0.55, 0.9), tuple(bx), ROOT2, rot=(0, -sx * 50, 0), rough=0.95, bevel=0.05)
            # 매달린 종이 등불 + 소원 띠
            lx, ly, lz = bx[0] - sx * 0.25, bx[1], bx[2] - 0.55
            k.box((0.03, 0.03, 0.4), (lx, ly, lz + 0.25), "#3a2a20", bevel=0.0)
            if j % 2 == 0:
                k.box((0.32, 0.32, 0.42), (lx, ly, lz - 0.12), LANTERN, emit=5.0, rough=0.6, bevel=0.06)
                k.box((0.36, 0.36, 0.06), (lx, ly, lz + 0.1), "#2a1a12", bevel=0.0)
            else:
                for c_, dx in (("#e84a4a", -0.08), ("#f2c94a", 0.0), ("#4a8ae8", 0.08)):
                    k.box((0.07, 0.02, 0.55), (lx + dx, ly, lz - 0.2), c_, rough=1.0, bevel=0.0)
            p = q
        k.box((0.5, 0.5, 0.35), (p[0], p[1], p[2] + 0.1), MOSS2, rough=0.95, bevel=0.08)   # 뿔 끝 잎
    return hy, hz


def _limb(k, piv_loc, sx, rot_deg, length=5.0, thick=2.0, hand=True, flowers=True, rng=None):
    import bpy
    piv = bpy.data.objects.new("sjg_limb", None)
    bpy.context.scene.collection.objects.link(piv)
    piv.parent = k.root
    piv.location = piv_loc
    parts = [k.box((thick, thick, length * 0.5), (0, 0, -length * 0.25), ROCK2, rough=0.95, bevel=0.3),          # 윗팔
             k.box((thick * 1.1, thick * 1.05, length * 0.55), (0, 0.15, -length * 0.72), ROCK1, rough=0.95, bevel=0.3),  # 아래팔
             k.box((thick * 0.9, thick * 0.4, length * 0.3), (sx * 0.1, -thick * 0.5, -length * 0.55), MOSS1, rough=0.95,
                   bevel=0.1),                                                                         # 팔 뒤 이끼
             k.box((thick * 1.2, thick * 0.6, 0.35), (0, 0, -length * 0.45), ROPE, rough=1.0, bevel=0.1)]   # 팔찌처럼 감긴 새끼줄
    if hand:
        hz = -length - 0.3
        parts.append(k.box((thick * 1.35, thick * 1.5, 0.9), (0, 0.35, hz), ROCK2, rough=0.95, bevel=0.25))      # 손바닥
        for j, fx in enumerate((-0.6, -0.2, 0.2, 0.6)):
            parts.append(k.box((0.45 * thick / 2, 0.9 * thick / 2, 0.75), (fx * thick, 0.35 + thick * 0.85, hz - 0.15),
                               ROCK3, rot=(18, 0, 0), rough=0.95, bevel=0.08))                           # 손가락 4개
        parts.append(k.box((thick * 1.2, thick * 1.2, 0.2), (0, 0.35, hz + 0.5), MOSS2, rough=0.95, bevel=0.05))  # 손등 이끼
        if flowers and rng:
            for j in range(7):
                c = ("#f2f2f2", "#f2d14a", "#e86aa0", "#b48ae8")[j % 4]
                parts.append(k.box((0.18, 0.18, 0.18), (rng.uniform(-0.8, 0.8) * thick * 0.5,
                                                        rng.uniform(-0.2, 0.8) * thick, hz + 0.65), c, emit=0.3, bevel=0.03))
        for j in range(4):                                                                                 # 손가락 사이 흙
            parts.append(k.box((0.3, 0.3, 0.3), (rng.uniform(-0.8, 0.8) * thick * 0.5 if rng else 0,
                                                 thick * 0.9, hz - 0.6 - j * 0.35), "#8a6a46", rough=1.0, bevel=0.05))
    for o in parts:
        loc = o.location.copy()
        o.parent = piv
        o.location = loc
    piv.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    return piv


def sanjigi(k, opts=()):
    rng = random.Random(11)
    o = set(opts)
    sleep = "sleep" in o
    mined, healed = "mined" in o, "healed" in o
    if "arm" in o:                                        # 땅에서 솟아 벽처럼 서는 팔 하나 (z 0 = 땅, 위로 약 11)
        _limb(k, (0, 0, 11.0), 1, (0, 0, 180), length=10.0, thick=3.2, rng=rng)
        for j in range(8):                                # 팔뚝을 덮은 숲과 흙
            _pine(k, rng.uniform(-1.4, 1.4), rng.uniform(-1.6, -1.0), rng.uniform(1, 7), 0.6, rng)
        _amber(k, 1.7, 0.6, 4.0, 0.7)
        k.box((5.0, 5.0, 0.8), (0, 0, 0.4), "#7a5a3a", rough=1.0, bevel=0.3)    # 뚫고 나온 흙더미
        return
    z0 = 0.4 if sleep else 3.0                            # 몸통 바닥 높이
    top = _shell(k, z0, rng, mined, healed, sleep)
    # 배 / 가슴 (앞쪽) + 가슴 틈 주황빛 (심장 박동처럼)
    k.box((9.0, 5.0, 4.0 if not sleep else 2.4), (0, 5.2, z0 + (2.4 if not sleep else 1.2)), ROCK1, rough=0.95, bevel=0.4)
    if not sleep:
        k.box((0.3, 0.2, 2.6), (0.4, 7.72, z0 + 2.4), GLOW, rot=(0, 12, 0), emit=6.0, bevel=0.0)
        k.box((0.24, 0.2, 1.4), (-0.6, 7.72, z0 + 1.8), GLOW, rot=(0, -25, 0), emit=5.0, bevel=0.0)
        k.box((1.0, 0.2, 0.2), (0.0, 7.72, z0 + 3.0), "#ffd27a", emit=8.0, bevel=0.0)
        # 금줄 + 부적이 목에 걸림
        k.box((8.0, 0.4, 0.4), (0, 7.4, z0 + 4.3), ROPE, rough=1.0, bevel=0.1)
        for j in range(7):
            k.box((0.35, 0.06, 0.9), (-3.0 + j, 7.62, z0 + 3.75), PAPER if j % 3 else "#e8d36a", rot=(0, 15 if j % 2 else -15, 0),
                  rough=1.0, bevel=0.0)
    # 머리
    if sleep:
        awake = "awake" in o
        hy, hz = _head(k, 7.0, -0.6, False, not awake, not awake, awake)
    elif "bow" in o:                                      # 머리를 땅에 대고 입을 벌림 (입이 동굴 입구가 됨)
        k.box((5.0, 4.0, 4.0), (0, 8.2, z0 + 1.0), ROCK2, rot=(-35, 0, 0), rough=0.95, bevel=0.4)      # 숙인 목
        hy, hz = _head(k, 9.0, 0.2, "open" in o, "shut" in o, False, True, "breath" in o)
    else:
        hy, hz = _head(k, 7.0, z0 + 2.6, "open" in o, "shut" in o, False, "noeyes" not in o, "breath" in o)
    # 앞발 / 뒷발 / 꼬리
    if sleep:
        for sx in (-1, 1):
            k.box((2.6, 6.0, 1.6), (sx * 3.2, 9.0, 0.8), ROCK2, rough=0.95, bevel=0.3)       # 앞으로 뻗은 앞발 (턱 받침)
            k.box((2.4, 1.8, 0.9), (sx * 3.2, 12.0, 0.45), ROCK3, rough=0.95, bevel=0.2)
            k.box((2.4, 4.0, 1.4), (sx * 5.4, -6.0, 0.7), ROCK1, rough=0.95, bevel=0.3)      # 접은 뒷발
    else:
        wall = "wall" in o
        _limb(k, (-4.6, 5.6, z0 + 4.2), -1, (-25, 0, 10), length=7.6, thick=2.4, rng=rng)    # 왼 앞발: 땅 짚기
        if wall:
            _limb(k, (4.6, 5.6, z0 + 4.4), 1, (0, 165, -10), length=8.5, thick=2.6, rng=rng)  # 오른 앞발: 하늘로 높이
        else:
            _limb(k, (4.6, 5.6, z0 + 4.2), 1, (-25, 0, -10), length=7.6, thick=2.4, rng=rng)
        for sx in (-1, 1):
            k.box((2.6, 3.0, z0 + 1.0), (sx * 4.8, -6.4, (z0 + 1.0) / 2), ROCK1, rough=0.95, bevel=0.3)   # 뒷다리
            k.box((3.0, 3.6, 0.8), (sx * 4.8, -6.0, 0.4), ROCK2, rough=0.95, bevel=0.25)
    tz = z0 + 0.6
    for j in range(6):                                    # 꼬리 (끝으로 갈수록 가늘고 땅에 닿음, 아이들 미끄럼틀)
        s = 2.4 - j * 0.32
        k.box((s, 2.0, s * 0.8), (math.sin(j * 0.6) * 1.4, -9.8 - j * 1.6, max(s * 0.4, tz - j * 0.55)), ROCK2 if j % 2 else ROCK1,
              rot=(18, 0, j * 6), rough=0.95, bevel=0.2)
        k.box((s * 0.8, 1.8, 0.2), (math.sin(j * 0.6) * 1.4, -9.8 - j * 1.6, max(s * 0.4, tz - j * 0.55) + s * 0.42), MOSS1,
              rot=(18, 0, j * 6), rough=0.95, bevel=0.05)
    # 새 둥지 + 새 몇 마리 (등 위)
    k.cyl(0.5, 0.25, (2.2, -2.0, top + 0.15), "#8a6a46", sides=10, rough=1.0)
    for j in range(3):
        k.sphere(0.12, (2.1 + j * 0.12, -2.0, top + 0.35), "#e8e0d0", rough=0.5)
