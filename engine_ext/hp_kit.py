# -*- coding: utf-8 -*-
"""20편 "성적이 체력(HP)인 학교" 공용 부품 + 룩 (engine_ext, 2026-12). 전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음).

완전 오리지널 학교. 실제 게임·애니·웹툰의 학교·교복·로고·UI 를 따르지 않음.
render/ 에 복사해서 setlib/hp_*.py 가 import 한다. import 되면 LOOKS 에 hp_ 룩을 등록한다 (tw_kit 부품 재사용).

룩
- hp_class        오전 햇살 교실 (왼쪽 창으로 비스듬한 햇살)
- hp_class_noon   쪽지 시험 낮 (해가 높고 고른 빛)
- hp_class_eve    회상: 해 질 녘 주황빛 텅 빈 교실 (조명 판 꺼짐)
- hp_basement     어두운 지하 창고 (빨간 비상등 빛)
- hp_hall         강당 시험장 낮 (높은 창 햇살)
- hp_hall_dark    위기: 어둡고 푸르스름한 긴장감 (해 없음, 붉은 빛 없음)
- hp_hall_bright  막대가 깨진 뒤 햇살이 쏟아지는 금빛 강당
- hp_field        노을 운동장
키: door_open (지하 철문 열림). 예: hp_basement+door_open.

반짝임(깜빡임) 방지 규칙 (tw_kit 과 같음)
- 같은 평면에서 겹치는 면 없음: 붙이는 부품은 0.04 이상 띄우거나 몸통 안으로 파묻는다.
- 가는 선·촘촘한 격자·작은 점 무늬 없음 (바닥 널은 폭 2 큰 판, 색만 다름).
- 반투명 재질 없음 (창에는 유리 없이 뚫린 창틀, 조명·빛은 밝은 발광 불투명).
"""
import math

import bpy

import sets as S
import tw_kit as K
from sets import Batch  # noqa: F401

_DOF = ((18.0, 0.0), (10.0, 2.5), (5.5, 5.0))
_DARK_RED = [(0.0, "#140606"), (1.0, "#140606")]

S.LOOKS["hp_class"] = dict(          # 오전 햇살 교실: 왼쪽(-x) 창으로 낮게 들어오는 따뜻한 햇살
    exposure=0.2, sat=1.08, contrast=0.06, lift=(0.006, 0.004, 0.0),
    bloom=0.3, bloom_threshold=0.9, bloom_size=0.55,
    haze=dict(color="#d8e6f0", start=60.0, scale=200.0, max=0.7), dof=_DOF,
    sun=dict(energy=3.2, elev=26.0, az=62.0, color="#ffe8c4", angle=2.0),
    ambient=dict(color="#c8d4e8", strength=0.75), fill="#fff2dc", fill_e=1.0,
    sky=[(0.0, "#e4f0f8"), (0.08, "#bfe0f4"), (0.3, "#7cbcee"), (0.8, "#4a92e0")],
    clouds=[(0.5, "#dce8f2"), (0.75, "#ffffff")])
S.LOOKS["hp_class_noon"] = dict(     # 쪽지 시험 낮: 해가 높고 하얀 빛, 조명 판 켜짐
    exposure=0.18, sat=1.02, contrast=0.07, lift=(0.0, 0.0, 0.004),
    bloom=0.26, bloom_threshold=0.92, bloom_size=0.5,
    haze=dict(color="#dfe8ee", start=60.0, scale=200.0, max=0.7), dof=_DOF,
    sun=dict(energy=3.0, elev=58.0, az=70.0, color="#fffaf0", angle=2.0),
    ambient=dict(color="#d4dcea", strength=0.85), fill="#f4f8ff", fill_e=1.3,
    sky=[(0.0, "#e8f2fa"), (0.08, "#c4e2f6"), (0.3, "#82c0f0"), (0.8, "#4a94e2")],
    clouds=[(0.5, "#e0eaf2"), (0.75, "#ffffff")])
S.LOOKS["hp_class_eve"] = dict(      # 회상: 해 질 녘 주황빛, 텅 빈 교실 (조명 판 꺼짐, 창으로 낮은 노을빛)
    exposure=0.32, sat=1.12, contrast=0.06, lift=(0.012, 0.004, 0.0),
    bloom=0.4, bloom_threshold=0.86, bloom_size=0.6,
    haze=dict(color="#f4c098", start=50.0, scale=180.0, max=0.72), dof=_DOF,
    sun=dict(energy=3.4, elev=15.0, az=72.0, color="#ff9c50", angle=2.5),
    ambient=dict(color="#b098b0", strength=0.6), fill="#ffb878", fill_e=0.45, lamps_off=True,
    sky=[(-0.3, "#ffd8a0"), (0.0, "#ffc080"), (0.05, "#f8905e"), (0.16, "#e06a6e"), (0.4, "#8a5a98"), (1.0, "#302a62")],
    clouds=[(0.5, "#f09080"), (0.75, "#ffd0a8")])
S.LOOKS["hp_class_dark"] = dict(     # 기말고사 위기 (같은 교실): 해 없음, 먹구름 낀 푸르스름한 교실 (붉은 빛 없음)
    exposure=0.75, sat=0.9, contrast=0.1, lift=(0.0, 0.004, 0.014),
    bloom=0.28, bloom_threshold=0.88, bloom_size=0.55, haze=None, dof=_DOF,
    sun=dict(energy=0.0, elev=60.0, az=-30.0, color="#ffffff", angle=1.0, shadow=False),
    ambient=dict(color="#3e5070", strength=0.85), fill="#9db6e0", fill_e=0.5, lamps_dim=True,
    sky=[(0.0, "#2a3448"), (0.3, "#1a2232"), (1.0, "#0e1420")], clouds=[(0.5, "#222c3e"), (0.75, "#2e3a50")])
S.LOOKS["hp_class_bright"] = dict(   # 막대가 깨진 뒤 (같은 교실): 창으로 금빛 햇살이 쏟아짐
    exposure=0.24, sat=1.12, contrast=0.05, lift=(0.012, 0.008, 0.0),
    bloom=0.5, bloom_threshold=0.84, bloom_size=0.65,
    haze=dict(color="#f8e4b8", start=60.0, scale=200.0, max=0.7), dof=_DOF,
    sun=dict(energy=3.6, elev=30.0, az=62.0, color="#ffd890", angle=2.5),
    ambient=dict(color="#e8d4a8", strength=0.95), fill="#ffe0a0", fill_e=1.4,
    sky=[(0.0, "#fff4d0"), (0.08, "#ffe4a0"), (0.3, "#f8c870"), (0.8, "#e8a850")],
    clouds=[(0.5, "#fff0c8"), (0.75, "#fffae8")])
S.LOOKS["hp_basement"] = dict(       # 지하 창고: 어둠 + 빨간 비상등
    exposure=0.75, sat=1.05, contrast=0.08, lift=(0.012, 0.0, 0.002),
    bloom=0.45, bloom_threshold=0.8, bloom_size=0.6, haze=None, dof=_DOF,
    sun=dict(energy=0.0, elev=60.0, az=-30.0, color="#ffffff", angle=1.0, shadow=False),
    ambient=dict(color="#6a4448", strength=0.75), lights=1.0, night=True, no_stars=True,
    red="#ff2a1c", red_light=(1.0, 0.16, 0.1), sky=_DARK_RED, clouds=_DARK_RED)
S.LOOKS["hp_hall"] = dict(           # 강당 시험장 낮: 높은 창 햇살
    exposure=0.22, sat=1.06, contrast=0.06, lift=(0.004, 0.004, 0.0),
    bloom=0.3, bloom_threshold=0.9, bloom_size=0.55,
    haze=dict(color="#dfe8ee", start=70.0, scale=220.0, max=0.7), dof=_DOF,
    sun=dict(energy=3.0, elev=40.0, az=60.0, color="#fff0d8", angle=2.0),
    ambient=dict(color="#c8d2e4", strength=0.85), fill="#fff4e4", fill_e=1.0, hall="day",
    sky=[(0.0, "#e4f0f8"), (0.08, "#bfe0f4"), (0.3, "#7cbcee"), (0.8, "#4a92e0")],
    clouds=[(0.5, "#dce8f2"), (0.75, "#ffffff")])
S.LOOKS["hp_hall_dark"] = dict(      # 위기: 아이들이 쓰러지는 어둡고 푸르스름한 긴장감 (붉은 빛 없음, 창 밖 먹구름 남색)
    exposure=0.55, sat=0.92, contrast=0.1, lift=(0.0, 0.004, 0.014),
    bloom=0.3, bloom_threshold=0.86, bloom_size=0.55, haze=None, dof=_DOF,
    sun=dict(energy=0.0, elev=60.0, az=-30.0, color="#ffffff", angle=1.0, shadow=False),
    ambient=dict(color="#3e5070", strength=0.85), lights=1.0, night=True, no_stars=True, hall="dark",
    cold="#7ea4d8", cold_light=(0.55, 0.7, 1.0),
    sky=[(0.0, "#2a3448"), (0.3, "#1a2232"), (1.0, "#0e1420")], clouds=[(0.5, "#222c3e"), (0.75, "#2e3a50")])
S.LOOKS["hp_hall_bright"] = dict(    # 막대가 깨진 뒤: 높은 창으로 햇살이 쏟아지는 금빛 강당
    exposure=0.24, sat=1.12, contrast=0.05, lift=(0.012, 0.008, 0.0),
    bloom=0.5, bloom_threshold=0.84, bloom_size=0.65,
    haze=dict(color="#f8e4b8", start=60.0, scale=200.0, max=0.7), dof=_DOF,
    sun=dict(energy=3.4, elev=34.0, az=55.0, color="#ffd890", angle=2.5),
    ambient=dict(color="#e8d4a8", strength=0.95), fill="#ffe0a0", fill_e=1.6, hall="bright",
    gold="#ffd46a", gold_light=(1.0, 0.82, 0.45),
    sky=[(0.0, "#fff4d0"), (0.08, "#ffe4a0"), (0.3, "#f8c870"), (0.8, "#e8a850")],
    clouds=[(0.5, "#fff0c8"), (0.75, "#fffae8")])
S.LOOKS["hp_field"] = dict(          # 노을 운동장: 해가 카메라 왼쪽 뒤에서 낮게 (얼굴에 주황빛)
    exposure=0.1, sat=1.12, contrast=0.05, lift=(0.008, 0.002, 0.004),
    bloom=0.42, bloom_threshold=0.84, bloom_size=0.62,
    haze=dict(color="#f4c098", start=50.0, scale=180.0, max=0.72), dof=_DOF,
    sun=dict(energy=2.8, elev=11.0, az=48.0, color="#ffb070", angle=2.5),
    ambient=dict(color="#b8a0c0", strength=0.7),
    sky=[(-0.3, "#ffd8a0"), (0.0, "#ffc888"), (0.05, "#f89a6a"), (0.16, "#e0707a"), (0.4, "#8a62a0"), (1.0, "#34306a")],
    clouds=[(0.5, "#f09080"), (0.75, "#ffd0a8")])

M = K.M
glow = K.glow
noise = K.noise
cyl = K.cyl
ball = K.ball
light = K.light
text = K.text


def area(loc, color, energy, size=4.0, rot=(0.0, 0.0, 0.0)):
    """그림자 없는 넓은 채움 빛 (면 빛, 아래를 봄)."""
    L = bpy.data.lights.new("hp_area", "AREA")
    L.energy = energy
    L.size = size
    L.color = S.hexcol(color)[:3] if isinstance(color, str) else color
    L.use_shadow = False
    ob = bpy.data.objects.new("hp_area", L)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = rot
    return ob


# ------------------------------------------------------------------ 재질
def desk_mats():
    return dict(wood=noise("hp_desk_wood", "#d2a066", "#c49058", scale=1.6, rough=0.55, bump=0.01),
                metal=M("hp_desk_metal", "#5e6670", 0.4, spec=0.5),
                seat=noise("hp_chair_wood", "#c08a52", "#b27e48", scale=1.6, rough=0.6, bump=0.01),
                box=M("hp_desk_box", "#7a828c", 0.5))


def plank_floor(B, x0, x1, y0, y1, mats, rng, w=2.0, z_top=0.0, lmin=6.0, lmax=11.0):
    """넓은 나무 널 바닥: 폭 w 널이 y 로 뻗음, 길이 들쭉날쭉. 널끼리 틈 없이 맞닿음 (윗면 같은 높이, 겹치는 면 없음).
    색만 다름 (가는 선 없음)."""
    nx = int(round((x1 - x0) / w))
    for i in range(nx):
        cx = x0 + w / 2 + i * w
        y = y0 - rng.uniform(0.0, lmax * 0.6)
        while y < y1:
            L = rng.uniform(lmin, lmax)
            ya, yb = max(y, y0), min(y + L, y1)
            if yb - ya > 0.3:
                B.box((cx, (ya + yb) / 2, z_top - 0.2), (w, yb - ya, 0.4), mats[rng.randint(0, len(mats) - 1)])
            y += L


def desk(B, x, y, dm, top=2.6, chair_dy=1.4, chair=True, w=2.6, d=1.6):
    """학생 책상 (윗면 top, 크기 w x d) + 의자 (책상 +y 쪽 chair_dy, 학생은 -y 를 봄)."""
    wood, metal, seat, bx = dm["wood"], dm["metal"], dm["seat"], dm["box"]
    B.box((x, y, top - 0.08), (w, d, 0.16), wood)                                  # 상판 (top-0.16 .. top)
    lx, ly = w / 2 - 0.16, d / 2 - 0.16
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.box((x + sx * lx, y + sy * ly, (top - 0.1) / 2), (0.14, 0.14, top - 0.1), metal)   # 다리 (상판 속 0.06)
        B.box((x + sx * lx, y, 0.42), (0.06, d - 0.36, 0.1), metal)                 # 발 가로대 (다리 속으로 파묻힘)
    B.box((x, y - 0.32, top - 0.4), (w - 0.5, 0.85, 0.08), bx)                   # 서랍 칸 바닥 판 (앞쪽 절반만, 무릎 자리 비움)
    B.box((x, y - d / 2 + 0.3, top - 0.26), (w - 0.4, 0.08, 0.26), bx)             # 서랍 칸 앞판 (윗면 상판 속)
    if not chair:
        return
    cy = y + chair_dy
    sz = 1.0                                                                       # 앉는 면 높이 (SEATS 와 같음, 다리가 책상 판 아래로 들어감)
    B.box((x, cy, sz - 0.065), (1.3, 1.2, 0.13), seat)                             # 의자 앉는 판
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.box((x + sx * 0.5, cy + sy * 0.45, (sz - 0.08) / 2), (0.11, 0.11, sz - 0.08), metal)
        B.box((x + sx * 0.5, cy + 0.52, sz + 0.53), (0.11, 0.09, 1.16), metal)       # 등받이 기둥 (앉는 판 속에서 시작)
    B.box((x, cy + 0.54, sz + 0.88), (1.26, 0.2, 0.62), seat)                    # 등받이 판 (기둥 앞뒤로 감쌈)


def window_frame(B, cx, cy, z0, w, h, frame, axis="y", t=0.34, depth=0.5, mull=True):
    """굵은 창틀 (유리 없음, 뚫림): 벽 면 위 (cx, cy) 가운데, 폭 w 높이 h (z0 부터).
    axis="y": 창이 y 방향으로 넓음 (벽이 x=cx). axis="x": x 방향으로 넓음 (벽이 y=cy).
    가운데 굵은 십자 창살 (두께 t*0.8). 부품끼리 교차해서 맞닿는 면 없음."""
    def put(u, v, su, sv, dd=depth):
        if axis == "y":
            B.box((cx, cy + u, v), (dd, su, sv), frame)
        else:
            B.box((cx + u, cy, v), (su, dd, sv), frame)
    put(0.0, z0 + t / 2, w + t * 2 + 0.06, t)            # 아래 (끝이 옆 틀보다 0.03 바깥)
    put(0.0, z0 + h - t / 2, w + t * 2 + 0.06, t)        # 위
    for sd in (-1, 1):
        put(sd * (w / 2 + t / 2 - 0.02), z0 + h / 2, t, h - 0.1, depth + 0.08)     # 옆 틀은 앞뒤로 0.04 더 나옴 (모서리 면 겹침 없음)
    if mull:
        put(0.0, z0 + h / 2, t * 0.8, h - t, depth - 0.12)              # 세로 창살 (앞뒤 면 틀보다 0.06 안)
        put(0.0, z0 + h * 0.58, w + 0.1, t * 0.8, depth - 0.24)          # 가로 창살 (끝은 옆 틀 속, 세로와 앞뒤 면 0.06 다름)
