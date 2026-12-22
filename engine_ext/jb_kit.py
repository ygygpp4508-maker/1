# -*- coding: utf-8 -*-
"""21편 "매일 아침 직업이 바뀌는 마을" 공용 부품 + 룩 (engine_ext, 2026-12). 전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음).

완전 오리지널 마을. 실제 게임·애니·동화의 마을·성·로고·UI 를 따르지 않음.
render/ 에 복사해서 setlib/jb_*.py 가 import 한다. import 되면 LOOKS 에 jb_ 룩을 등록한다.

룩: jb_morning jb_noon jb_dusk jb_night jb_midnight jb_dawn / jb_tower_dim jb_tower_lit
키 (룩 이름 뒤 + 로 붙임, 예: jb_night+bell_swing+t_1159). <F> 는 장면 안 프레임 번호 (1 부터, 24fps)
- jb_square:   t_HHMM (시계 시각), clock_run (초마다 째깍), clock_spin (빠르게 감김), clock_stop_<F> (돌다가 F 에서 덜컥 멈춤),
               clock_start_<F> (F 에서 다시 돌기 시작), bell_swing / bell_swing_<F>, tower_open (탑 문 열림)
- jb_tower_in: gears_turn (처음부터 돎), gears_start_<F>, gears_stop_<F>, gear_broken (C 톱니 이빨 하나 빠짐),
               gear_fixed (빠졌던 자리에 새 이빨), gear_dust (A-C 맞물리는 자리에 먼지 덩어리), gear_dust_ab (A-B 자리),
               gear_dust_off_<F> (F 부터 0.3초 동안 먼지가 작아지며 사라짐), high_step (C 톱니 앞 높은 디딤대), t_HHMM

반짝임 방지: 같은 평면 겹침 없음(0.04 이상 띄우거나 파묻음), 가는 선·격자·작은 점 무늬 없음, 반투명 없음.
화면 방향: 기본 카메라는 +y 쪽에서 -y 를 보므로 화면 왼쪽이 +x 이다. 시계는 카메라가 볼 때 시계 방향으로 돈다.
"""
import math

import bpy

import hp_kit as H
import sets as S
import tw_kit as K
from sets import Batch  # noqa: F401

_DOF = ((18.0, 0.0), (10.0, 2.5), (5.5, 5.0))
_DAY_SKY = [(0.0, "#e2f1f8"), (0.07, "#b8def4"), (0.3, "#70b6ee"), (0.8, "#3c88de")]
_DAY_CLOUD = [(0.5, "#dce8f2"), (0.75, "#ffffff")]
_NIGHT_SKY = [(-0.2, "#2c3a66"), (0.0, "#2a3868"), (0.12, "#1c2852"), (0.5, "#101a3c"), (1.0, "#0a1028")]
_NIGHT_CLOUD = [(0.5, "#26335a"), (0.75, "#34436e")]

S.LOOKS["jb_morning"] = dict(        # 맑은 아침 햇살
    exposure=0.0, sat=1.1, contrast=0.05, lift=(0.006, 0.004, 0.0),
    bloom=0.3, bloom_threshold=0.9, bloom_size=0.55,
    haze=dict(color="#dcebf4", start=70.0, scale=220.0, max=0.75), dof=_DOF,
    sun=dict(energy=2.9, elev=32.0, az=42.0, color="#ffe9c4", angle=2.0),
    ambient=dict(color="#b8cce8", strength=0.68), jb=dict(win=0.0, lamp=0.0, time="0700", fill=0.6, fillc="#fff0d8"),
    sky=_DAY_SKY, clouds=_DAY_CLOUD)
S.LOOKS["jb_noon"] = dict(           # 정오: 해가 높고 쨍함 (시계 12시)
    exposure=0.02, sat=1.1, contrast=0.08, lift=(0.0, 0.0, 0.004),
    bloom=0.26, bloom_threshold=0.92, bloom_size=0.5,
    haze=dict(color="#d6e8f4", start=70.0, scale=240.0, max=0.72), dof=_DOF,
    sun=dict(energy=3.3, elev=60.0, az=-28.0, color="#fffaf0", angle=1.6),
    ambient=dict(color="#b4c8e8", strength=0.66), jb=dict(win=0.0, lamp=0.0, time="1200", fill=0.6, fillc="#ffffff"),
    sky=[(0.0, "#dceef8"), (0.07, "#a8d6f4"), (0.3, "#5aa8ec"), (0.8, "#2c7ada")], clouds=_DAY_CLOUD)
S.LOOKS["jb_dusk"] = dict(           # 붉은 노을 긴장감 (시계는 멈춘 12시)
    exposure=0.14, sat=1.12, contrast=0.08, lift=(0.012, 0.0, 0.004),
    bloom=0.42, bloom_threshold=0.86, bloom_size=0.62,
    haze=dict(color="#e8906a", start=55.0, scale=190.0, max=0.72), dof=_DOF,
    sun=dict(energy=3.0, elev=13.0, az=58.0, color="#ff8a4c", angle=2.5),
    ambient=dict(color="#a084b4", strength=0.68), jb=dict(win=1.6, lamp=0.0, time="1200", fill=0.7, fillc="#ff9a70"),
    sky=[(-0.3, "#ffb070"), (0.0, "#ff9a58"), (0.05, "#ee6a48"), (0.18, "#c04a5c"), (0.45, "#6a3c78"), (1.0, "#2a2050")],
    clouds=[(0.5, "#c8505a"), (0.75, "#ff9c70")])
S.LOOKS["jb_night"] = dict(          # 밤 등불: 따뜻한 등 + 푸른 밤 (시계 11시 59분)
    exposure=0.55, sat=1.08, contrast=0.07, lift=(0.0, 0.003, 0.012),
    bloom=0.42, bloom_threshold=0.86, bloom_size=0.6,
    haze=dict(color="#26345e", start=60.0, scale=200.0, max=0.7), dof=_DOF,
    sun=dict(energy=0.7, elev=42.0, az=38.0, color="#9db8ff", angle=2.5),
    ambient=dict(color="#5068a8", strength=0.72), night=True, no_stars=True,
    jb=dict(win=2.0, lamp=1.0, time="2359", fill=0.35, fillc="#90a8e8"),
    sky=_NIGHT_SKY, clouds=_NIGHT_CLOUD)
S.LOOKS["jb_midnight"] = dict(       # 자정 직후 축제빛: 등불 더 밝음, 금빛
    exposure=0.55, sat=1.14, contrast=0.05, lift=(0.014, 0.008, 0.004),
    bloom=0.5, bloom_threshold=0.84, bloom_size=0.65,
    haze=dict(color="#4a4468", start=60.0, scale=200.0, max=0.7), dof=_DOF,
    sun=dict(energy=0.9, elev=40.0, az=38.0, color="#ffd8a0", angle=2.5),
    ambient=dict(color="#8a78a0", strength=0.78), night=True, no_stars=True,
    jb=dict(win=2.8, lamp=2.0, time="0000", fill=1.0, fillc="#ffcf88"),
    sky=[(-0.2, "#4a4478"), (0.0, "#443f74"), (0.14, "#2a2c5e"), (0.5, "#161c44"), (1.0, "#0c122e")], clouds=_NIGHT_CLOUD)
S.LOOKS["jb_dawn"] = dict(           # 다음 날 새벽: 부드러운 분홍·금빛
    exposure=0.1, sat=1.08, contrast=0.04, lift=(0.008, 0.003, 0.006),
    bloom=0.4, bloom_threshold=0.86, bloom_size=0.62,
    haze=dict(color="#f4d4c4", start=60.0, scale=200.0, max=0.72), dof=_DOF,
    sun=dict(energy=2.3, elev=17.0, az=36.0, color="#ffd4a8", angle=3.0),
    ambient=dict(color="#b8b0d8", strength=0.72), jb=dict(win=0.0, lamp=0.0, time="0700", fill=0.6, fillc="#ffe0c8"),
    sky=[(-0.3, "#ffecc8"), (0.0, "#ffe2bc"), (0.06, "#fcc4a8"), (0.2, "#eeaab8"), (0.45, "#a8a4dc"), (1.0, "#5a78c0")],
    clouds=[(0.5, "#f4bcb4"), (0.75, "#fff0e0")])
_TDARK = [(0.0, "#0c0a0c"), (1.0, "#0c0a0c")]
S.LOOKS["jb_tower_dim"] = dict(      # 탑 안 어두움: 문자판으로 들어오는 노을
    exposure=0.55, sat=1.06, contrast=0.08, lift=(0.01, 0.002, 0.006),
    bloom=0.36, bloom_threshold=0.88, bloom_size=0.6, haze=None, dof=_DOF,
    sun=dict(energy=0.0, elev=60.0, az=-30.0, color="#ffffff", angle=1.0, shadow=False),
    ambient=dict(color="#6a5a78", strength=0.9), lights=1.0, night=True, no_stars=True,
    jb=dict(dial="#ff9448", dial_e=1.15, beam="#ff8a48", beam_e=1.0, lamp=0.0, time="1200", fill=0.95, fillc="#c08a90"),
    sky=_TDARK, clouds=_TDARK)
S.LOOKS["jb_tower_lit"] = dict(      # 탑 안 등불 켬 (밖은 밤)
    exposure=0.55, sat=1.08, contrast=0.06, lift=(0.012, 0.006, 0.0),
    bloom=0.4, bloom_threshold=0.86, bloom_size=0.6, haze=None, dof=_DOF,
    sun=dict(energy=0.0, elev=60.0, az=-30.0, color="#ffffff", angle=1.0, shadow=False),
    ambient=dict(color="#806a5c", strength=0.95), lights=1.0, night=True, no_stars=True,
    jb=dict(dial="#7f98d8", dial_e=0.5, beam="#7f9cf0", beam_e=0.35, lamp=1.0, time="2359", fill=0.9, fillc="#ffd0a0"),
    sky=_TDARK, clouds=_TDARK)

M = K.M
glow = K.glow
noise = K.noise
cyl = K.cyl
ball = K.ball
light = K.light
area = H.area


# ------------------------------------------------------------------ 키 읽기
def jb(lk, key, default=0.0):
    return (lk.get("jb") or {}).get(key, default)


def key_frame(lk, prefix):
    """lk 에 'prefix_<F>' 키가 있으면 F (정수), 없으면 None."""
    for k in lk:
        if isinstance(k, str) and k.startswith(prefix + "_") and k[len(prefix) + 1:].isdigit():
            return int(k[len(prefix) + 1:])
    return None


def clock_minutes(lk):
    """시각 (0시부터 분). 키 t_HHMM 이 룩의 기본 시각보다 먼저."""
    t = str(jb(lk, "time", "0700"))
    for k in lk:
        if isinstance(k, str) and k.startswith("t_") and k[2:].isdigit() and len(k) == 6:
            t = k[2:]
    return int(t[:2]) * 60 + int(t[2:])


# ------------------------------------------------------------------ 메시 도우미
def shade(hexs, k):
    v = [int(hexs.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]
    return "#%02x%02x%02x" % tuple(max(0, min(255, int(c * k))) for c in v)


def poly(B, material, vs, fs):
    V, F = B.parts.setdefault(material, ([], []))
    o = len(V)
    V.extend(tuple(v) for v in vs)
    F.extend(tuple(o + i for i in f) for f in fs)


def prism_y(B, pts, y0, y1, material):
    """(x, z) 다각형을 y0..y1 로 밀어낸 덩어리."""
    n = len(pts)
    a = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
    if a < 0:
        pts = pts[::-1]
    vs = [(x, y0, z) for (x, z) in pts] + [(x, y1, z) for (x, z) in pts]
    fs = [tuple(range(n)), tuple(n + i for i in reversed(range(n)))]          # y0 면은 -y, y1 면은 +y 를 봄
    fs += [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]
    poly(B, material, vs, fs)


def bar_y(B, cx, cz, u0, u1, w, ang, y0, y1, material):
    """시계 면 위 막대: 중심에서 ang(도, 위=0, 화면 시계 방향 = -x 쪽)로 u0..u1, 폭 w."""
    a = math.radians(ang)
    d, p = (-math.sin(a), math.cos(a)), (math.cos(a), math.sin(a))
    prism_y(B, [(cx + d[0] * u + p[0] * s, cz + d[1] * u + p[1] * s)
                for (u, s) in ((u0, -w / 2), (u0, w / 2), (u1, w / 2), (u1, -w / 2))], y0, y1, material)


def ring_y(B, cx, cz, r0, r1, y0, y1, material, sides=48):
    """y 축 방향 굵은 고리 (안 r0, 바깥 r1)."""
    vs, fs = [], []
    for k in range(sides):
        a = 2 * math.pi * k / sides
        c, s = math.cos(a), math.sin(a)
        vs += [(cx + r0 * c, y0, cz + r0 * s), (cx + r1 * c, y0, cz + r1 * s), (cx + r1 * c, y1, cz + r1 * s), (cx + r0 * c, y1, cz + r0 * s)]
    for k in range(sides):
        p, q = 4 * k, 4 * ((k + 1) % sides)
        for i in range(4):
            j = (i + 1) % 4
            fs.append((q + j, q + i, p + i, p + j))
    poly(B, material, vs, fs)


def place(B, x, y, yaw=0.0, z=0.0):
    """Batch 안의 모든 점을 z 축으로 yaw 돌린 뒤 옮김 (집·우물처럼 원점에서 만든 뒤 자리에 놓기)."""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    for m, (vs, fs) in B.parts.items():
        vs[:] = [(x + vx * c - vy * s, y + vx * s + vy * c, z + vz) for (vx, vy, vz) in vs]
    return B


def empty(name, loc):
    e = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(e)
    e.location = loc
    return e


def parent(obs, e):
    for o in obs:
        o.parent = e
    return obs


def key_rot_y(ob, fn, n=1200, step=2):
    """ob.rotation_euler.y = fn(frame) 을 step 프레임마다 키로 (선형)."""
    for f in range(1, n + 1, step):
        ob.rotation_euler[1] = fn(f)
        ob.keyframe_insert("rotation_euler", index=1, frame=f)
    act = ob.animation_data.action
    try:
        cur = act.fcurves
    except AttributeError:
        cur = [c for ly in act.layers for st in ly.strips for bag in st.channelbags for c in bag.fcurves]
    for c in cur:
        for k in c.keyframe_points:
            k.interpolation = "LINEAR"


# ------------------------------------------------------------------ 바닥·돌·지붕·집
def slabs(B, x0, x1, y0, y1, mats, rng, pitch=3.0, gap=0.3, skip=None, z_top=0.0):
    K.slab_floor(B, x0, x1, y0, y1, mats, rng, pitch=pitch, gap=gap, skip=skip, z_top=z_top)


def accent_stones(B, x0, x1, z0, z1, y, mats, rng, n, face=1, skip=None, out=0.1):
    """돌벽 느낌: 매끈한 벽 위에 큰 돌 (폭 1.5~2.6, 높이 0.9~1.3) 을 드문드문 도드라지게. 서로 0.35 이상 떨어짐."""
    done = []
    for _ in range(n * 40):
        if len(done) >= n:
            break
        w, h = rng.uniform(1.5, 2.6), rng.uniform(0.9, 1.3)
        cx, cz = rng.uniform(x0 + w / 2, x1 - w / 2), rng.uniform(z0 + h / 2, z1 - h / 2)
        if skip and skip(cx, cz, w / 2, h / 2):
            continue
        if any(abs(cx - a) < (w + c) / 2 + 0.35 and abs(cz - b) < (h + d) / 2 + 0.35 for (a, b, c, d) in done):
            continue
        done.append((cx, cz, w, h))
        B.box((cx, y - face * 0.2, cz), (w, 0.4 + 2 * out, h), mats[len(done) % len(mats)])


def gable_roof(B, w, d, z, h, mat_a, mat_b, wall, over=0.8, rows=4, th=0.34):
    """맞배 지붕 (용마루가 y 방향, 박공이 앞 +y). 겹친 굵은 기와 단 rows 줄, 단마다 아래 끝이 도드라짐. 원점은 집 가운데."""
    prism_y(B, [(-w / 2, z), (w / 2, z), (0.0, z + h)], -d / 2, d / 2, wall)
    sl = math.hypot(w / 2, h)
    ux, uz = (w / 2) / sl, -h / sl                                         # 용마루 -> 처마
    nx, nz = h / sl, (w / 2) / sl
    L = sl + over
    y1 = d / 2 + over
    for sd in (-1, 1):
        for i in range(rows):
            a, b = L * i / rows, L * (i + 1) / rows + (0.12 if i < rows - 1 else 0.0)
            v0 = -0.1 - 0.05 * (i % 2)                                      # 아랫면도 단마다 0.05 다름
            pts = [(a, v0), (b, v0), (b, th + 0.2), (a, th + 0.02)]          # 아래 끝은 높게 -> 다음 단 위로 겹침
            yy = y1 - 0.05 * (i % 2)                                        # 단마다 박공 끝이 0.05 들쭉날쭉
            prism_y(B, [(sd * (ux * u + nx * v), z + h + uz * u + nz * v) for (u, v) in pts], -yy, yy, mat_a if i % 2 == 0 else mat_b)
    B.box((0.0, 0.0, z + h + 0.42), (0.7, 2 * y1 + 0.2, 0.5), mat_b)       # 용마루


def pane_mat(lk):
    e = jb(lk, "win", 0.0)
    return glow("#ffc266", e) if e > 0 else M("jb_pane", "#54718c", 0.3, spec=0.6)


def window(B, x, z, w, h, y, lk, frame, shutter=None, box=None):
    """집 앞면 (y) 창: 어두운(밤엔 노란 발광) 불투명 판 + 굵은 틀 + 덧문."""
    B.box((x, y, z), (w, 0.16, h), pane_mat(lk))                           # 앞면 y+0.08
    t = 0.26
    for sd in (-1, 1):
        B.box((x + sd * (w / 2 + t / 2 - 0.03), y, z), (t, 0.44, h + 2 * t - 0.1), frame)
        B.box((x, y, z + sd * (h / 2 + t / 2 - 0.03)), (w + 2 * t + 0.1, 0.52, t), frame)
    B.box((x, y, z), (0.2, 0.3, h), frame)
    if shutter:
        for sd in (-1, 1):
            B.box((x + sd * (w / 2 + t + 0.42), y, z), (0.74, 0.32, h + 0.2), shutter)
    if box:
        B.box((x, y + 0.42, z - h / 2 - 0.42), (w + 0.7, 0.8, 0.46), frame)
        for k in range(3):
            ball(B, (x + (k - 1) * (w + 0.2) / 3, y + 0.46, z - h / 2 - 0.1), 0.42, 0.34, 0.3, box[k % len(box)], 12, 7)


def door(B, x, y, w, h, wood, frame, knob):
    B.box((x, y, h / 2), (w, 0.24, h), wood)
    for sd in (-1, 1):
        B.box((x + sd * (w / 2 + 0.17), y, h / 2 + 0.1), (0.4, 0.5, h + 0.2), frame)
    B.box((x, y, h + 0.2), (w + 0.9, 0.62, 0.42), frame)
    B.box((x, y + 0.16, h * 0.28), (w - 0.5, 0.12, 0.34), frame)
    B.box((x, y + 0.16, h * 0.74), (w - 0.5, 0.12, 0.34), frame)
    ball(B, (x + w / 2 - 0.42, y + 0.24, h * 0.48), 0.17, 0.17, 0.17, knob, 10, 6)


def house(name, lk, wall, roof, roof2, trim="#6e4a30", w=10.0, d=8.0, h=6.6, rh=4.6, shutter="#5a8a6a", door_c="#8a5a36",
          chimney=1, door_x=0.0, opening=False):
    """마을 집 (원점 가운데, 앞이 +y). (Batch, 앞면 y) 를 돌려줌 -> put_house 로 자리에 놓기."""
    B = Batch(name)
    wm = noise("jb_wall_" + wall.strip("#"), wall, shade(wall, 0.94), scale=0.5, rough=0.9, bump=0.004)
    tm = noise("jb_trim_" + trim.strip("#"), trim, shade(trim, 0.88), scale=1.2, rough=0.7, bump=0.01)
    ra, rb = M("jb_roof_" + roof.strip("#"), roof, 0.75), M("jb_roof_" + roof2.strip("#"), roof2, 0.75)
    base = M("jb_house_base", "#8e8880", 0.9)
    f = d / 2                                                              # 앞면
    B.box((0, 0, h / 2), (w, d, h), wm)
    if opening or door_x:                                                  # 밑돌 (문·작업장 자리는 비움)
        B.box((0, -0.34, 0.35), (w + 0.36, d - 0.32, 0.9), base)
        for sx in (-1, 1):                                                 # 앞 모서리 기둥 밑돌
            B.box((sx * (w / 2 - 0.17), f - 0.15, 0.35), (0.7, 0.66, 0.9), base)
    else:
        for sx in (-1, 1):
            B.box((sx * (w / 4 + 0.95), 0, 0.35), (w / 2 - 1.54, d + 0.36, 0.9), base)
    for sx in (-1, 1):                                                     # 굵은 모서리 기둥 (면에서 0.12 도드라짐)
        for sy in (-1, 1):
            B.box((sx * (w / 2 - 0.2), sy * (f - 0.2), h / 2 + 0.25), (0.64, 0.64, h - 0.6), tm)
    B.box((0, 0, h - 0.18), (w + 0.36, d + 0.36, 0.5), tm)                  # 처마 도리
    gable_roof(B, w, d, h, rh, ra, rb, wm)
    B.box((0, f - 0.02, h + rh * 0.42), (0.5, 0.26, rh * 0.8), tm)            # 박공 세로 기둥
    fr = M("jb_frame", "#f4ead6", 0.6)
    sh = M("jb_sh_" + shutter.strip("#"), shutter, 0.7)
    fl = [M("jb_fl%d" % i, c, 0.85, spec=0.1) for i, c in enumerate(("#e8645a", "#f4c04a", "#f0e6ee"))]
    if not opening:
        door(B, door_x, f + 0.02, 2.7, 5.6 if h > 6.5 else 5.2, M("jb_door_" + door_c.strip("#"), door_c, 0.65), tm,
             M("jb_brass", "#d8a83c", 0.35, spec=0.6))
        if door_x == 0.0:
            for sx in (-1, 1):
                window(B, sx * (w / 2 - 1.62), 3.5, 1.1, 1.9, f + 0.02, lk, fr, None, fl)
        else:
            window(B, 2.3, 3.6, 2.6, 1.9, f + 0.02, lk, fr, sh, None)
    if chimney:
        cx = chimney * w * 0.27
        B.box((cx, -d * 0.18, h + rh * 0.75), (1.3, 1.3, rh * 1.1), base)
        B.box((cx, -d * 0.18, h + rh * 1.3), (1.66, 1.66, 0.4), tm)
    for sx in (-1, 1):                                                     # 옆 창
        B.box((sx * w / 2, 0.0, 3.6), (0.16, 2.0, 2.0), pane_mat(lk))
        for s2 in (-1, 1):
            B.box((sx * w / 2, s2 * 1.1, 3.6), (0.44, 0.26, 2.42), fr)
            B.box((sx * w / 2, 0.0, 3.6 + s2 * 1.1), (0.52, 2.62, 0.26), fr)
        B.box((sx * w / 2, 0.0, 3.6), (0.3, 0.2, 2.0), fr)
    return B, f


def put_house(B, f, x, y, yaw):
    """집 앞면 가운데가 (x, y) 에 오게 돌려 놓고 build (yaw 0 = 앞이 +y, -90 = +x, 90 = -x, 180 = -y)."""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    place(B, x + f * s, y - f * c, yaw)
    return B.build()


def lamp_post(B, x, y, lk, lp, h=7.2):
    """광장 등불 기둥: 굵은 기둥 + 둥근 등 (발광 불투명, 낮엔 꺼진 크림색)."""
    iron = M("jb_iron", "#3c4048", 0.45, spec=0.5)
    e = jb(lk, "lamp", 0.0)
    B.cone((x, y, -0.05), 0.72, 0.5, 0.55, iron, sides=20)
    cyl(B, (x, y, 0.3), (0, 0, 1), 0.2, h - 0.4, iron, sides=14)
    B.cone((x, y, h - 0.25), 0.3, 0.62, 0.4, iron, sides=20)
    B.cone((x, y, h + 0.1), 0.46, 0.6, 1.15, glow("#ffcf7a", 2.6 + e) if e > 0 else M("jb_lamp_off", "#f4e6c4", 0.4), sides=20)
    B.cone((x, y, h + 1.2), 0.86, 0.12, 0.7, iron, sides=20)
    ball(B, (x, y, h + 1.98), 0.2, 0.2, 0.2, iron, 12, 8)
    if e > 0:
        lp.append((x, y, h - 0.5, 520.0 * e))


# ------------------------------------------------------------------ 톱니바퀴
def gear_outline(n, rp, rot, skip=None, add=0.42, ded=0.46):
    """톱니 바깥 윤곽 (x, z) 반시계. 이빨 k 의 가운데 각 = rot + 2 pi k / n. skip: 빠진 이빨 번호."""
    p = 2 * math.pi / n
    out = []
    for k in range(n):
        c = rot + p * k
        prof = ((-0.29, rp - ded), (-0.15, rp + add), (0.15, rp + add), (0.29, rp - ded))
        if k == skip:                                                      # 부러진 밑동 (들쭉날쭉)
            prof = ((-0.29, rp - ded), (-0.1, rp - ded + 0.16), (0.04, rp - ded + 0.02), (0.16, rp - ded + 0.2), (0.29, rp - ded))
        for (da, r) in prof:
            out.append((r * math.cos(c + da * p), r * math.sin(c + da * p)))
    return out


def gear(name, n, rp, loc, rot, th, mats, skip=None, new_tooth=None, spokes=5):
    """축이 y 인 큰 톱니바퀴 (빈 물체 name 에 붙음, rotation_euler.y 로 돌림). 굵은 테 + 바큇살 + 축 통."""
    body, dark, hub = mats
    B = Batch(name + "_mesh")
    out = gear_outline(n, rp, rot, skip)
    ri = rp * 0.72                                                         # 테 안쪽 반지름
    m = len(out)
    inn = [(ri * math.cos(math.atan2(z, x)), ri * math.sin(math.atan2(z, x))) for (x, z) in out]
    vs = [(x, -th / 2, z) for (x, z) in out] + [(x, th / 2, z) for (x, z) in out] \
        + [(x, -th / 2, z) for (x, z) in inn] + [(x, th / 2, z) for (x, z) in inn]
    fs = []
    for i in range(m):
        j = (i + 1) % m
        fs += [(i, m + i, m + j, j), (m + i, 3 * m + i, 3 * m + j, m + j), (i, j, 2 * m + j, 2 * m + i),
               (2 * m + i, 2 * m + j, 3 * m + j, 3 * m + i)]
    poly(B, body, vs, fs)
    ring_y(B, 0, 0, ri - 0.1, ri + rp * 0.1, -th / 2 - 0.12, th / 2 + 0.12, dark, 64)         # 테 안쪽 도드라진 띠
    for k in range(spokes):
        bar_y(B, 0, 0, rp * 0.1, ri + 0.05, rp * 0.15, 360.0 * k / spokes, -th / 2 + 0.14, th / 2 - 0.14, body)
    cyl(B, (0, -th / 2 - 0.2, 0), (0, 1, 0), rp * 0.2, th + 0.4, dark, sides=32)
    cyl(B, (0, -th / 2 - 0.5, 0), (0, 1, 0), rp * 0.1, th + 0.85, hub, sides=24)
    if new_tooth is not None:                                              # 새로 끼운 이빨 (밝은 놋쇠, 조금 두꺼움)
        p = 2 * math.pi / n
        c = rot + p * new_tooth
        prism_y(B, [(r * math.cos(c + da * p), r * math.sin(c + da * p)) for (da, r) in
                    ((-0.27, rp - 0.7), (-0.145, rp + 0.4), (0.145, rp + 0.4), (0.27, rp - 0.7))], -th / 2 - 0.08, th / 2 + 0.08,
                M("jb_new_tooth", "#ffd25a", 0.3, spec=0.7))
    e = empty(name, loc)
    parent(B.build(), e)
    return e


def mesh_phase(psi_a, na, nb, alpha):
    """A 톱니 이빨 0 의 각이 psi_a 일 때, 방향 alpha 에 있는 이웃 톱니의 이빨 0 각 (서로 맞물림)."""
    return alpha + math.pi + math.pi / nb - (psi_a - alpha) * na / nb


def smooth(t):
    return K.smooth01(t)
