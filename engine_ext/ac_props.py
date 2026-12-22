# -*- coding: utf-8 -*-
"""27편 "재채기하면 1년이 지나가요" 소품. 전부 직접 모델링 (2026-12, 상업용 OK).
완전 오리지널: 실제 게임·애니·상표의 캐릭터·로고·UI 를 닮지 않은 창작 소품. 글씨는 Black Han Sans (OFL).

gp_props.py 와 같은 방식: kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (ac_props_install.py).
바닥 z = 0, 앞 = +y (카메라 쪽), 캐릭터 키 약 5. 앞에서 보면 +x 가 화면 왼쪽.
키프레임은 장면 첫 프레임 = 1 기준. 늦추려면 props 의 delay 또는 shift_keys(root, n).

반짝임(z-fighting) 방지: 겹치는 부품은 0.04 이상 띄우거나 둥근 면으로 만든다. 가는 선·촘촘한 무늬·반투명 재질 없음. 사라짐은 크기 0.
강아지 몸은 둥근 덩이들을 하나로 녹여 붙인 매끈한 한 덩어리 (_blob) 라 이음매가 없다.
"""
import math
import random

import dr_props as D
import game_props as G
import gp_props as P
import tw_props as T

_tube, _plate, _prism, _round_rect, _lathe, _mesh = G._tube, G._plate, G._prism, G._round_rect, G._lathe, G._mesh
_keys, _pivot, _txt = T._keys, T._pivot, T._txt
_cyc, _sin = D._cyc, D._sin
_ease, _sheet, _frame = P._ease, P._sheet, P._frame
shift_keys = T.shift_keys
TAU = 2 * math.pi

# ------------------------------------------------------------------ 색
FUR, EAR = "#f2d5a2", "#d59c5c"
NOSE, EYE, TONGUE, TONGUE_DK, BLUSH = "#4a2f2a", "#2a1d1c", "#ff8fa6", "#ec6f8c", "#f7b7a4"
RED, RED_DK, BELL, BELL_DK = "#e2383f", "#b7262f", "#ffcb33", "#c98a14"
OLD_RED, OLD_RED_DK, OLD_BELL, OLD_BELL_DK = "#b8736a", "#985a54", "#c9ab62", "#94783f"
CREAM, SPROUT, SPROUT_DK, YELLOW, INK, PINK = "#fff1d2", "#5da83c", "#3f7f2a", "#ffc93a", "#4a3324", "#ff9db4"
PAPER, PAPER_OLD, PAPER_EDGE = "#fffaf0", "#f0dba8", "#cfa963"
WHITE = "#ffffff"


def _curve(pts, n=6):
    """점들을 부드럽게 잇기 (Catmull-Rom). 점의 성분 수는 자유."""
    m = len(pts) - 1
    out = []
    for i in range(n * m + 1):
        a = min(m - 1, i // n)
        t = i / n - a
        p = [pts[max(0, min(m, a + d))] for d in (-1, 0, 1, 2)]
        out.append(tuple(0.5 * (2 * p[1][c] + (p[2][c] - p[0][c]) * t + (2 * p[0][c] - 5 * p[1][c] + 4 * p[2][c] - p[3][c]) * t * t + (3 * p[1][c] - p[0][c] - 3 * p[2][c] + p[3][c]) * t ** 3)
                         for c in range(len(pts[0]))))
    return out


def _stube(k, pts, radii, color, n=6, **kw):
    """매끈한 곡선 관 (점과 굵기를 함께 부드럽게 이음)."""
    if isinstance(radii, (int, float)):
        radii = [radii] * len(pts)
    Q = _curve([tuple(p) + (r,) for p, r in zip(pts, radii)], n)
    return _tube(k, [q[:3] for q in Q], [max(0.004, q[3]) for q in Q], color, **kw)


def _ring(k, prof, color, sides=64, rough=0.6):
    """(r, z) 닫힌 단면을 돌린 고리 (가운데가 뚫림)."""
    m = len(prof)
    V = [(r * math.cos(TAU * i / sides), r * math.sin(TAU * i / sides), z) for i in range(sides) for r, z in prof]
    F = [(i * m + j, ((i + 1) % sides) * m + j, ((i + 1) % sides) * m + (j + 1) % m, i * m + (j + 1) % m) for i in range(sides) for j in range(m)]
    return _mesh(k, V, F, color, rough)


# ================================================================== 녹여 붙인 덩어리
def _blob(k, balls, color, voxel=0.045, smooth=6, rough=0.9):
    """둥근 덩이 [(x, y, z, r) 또는 (x, y, z, rx, ry, rz)] 를 이음매 없는 한 덩어리로 녹여 붙임."""
    import bmesh
    import bpy
    from mathutils import Matrix
    bm = bmesh.new()
    for b in balls:
        rx, ry, rz = b[3:] if len(b) == 6 else (b[3],) * 3
        bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0, matrix=Matrix.Translation(b[:3]) @ Matrix.Diagonal((rx, ry, rz, 1.0)))
    ob = k._ob(bm, color, (0, 0, 0), (0, 0, 0), rough, 0.0, 0.0, True)
    md = ob.modifiers.new("melt", "REMESH")
    md.mode, md.voxel_size, md.use_smooth_shade = "VOXEL", voxel, True
    ms = ob.modifiers.new("soft", "SMOOTH")
    ms.factor, ms.iterations = 0.5, smooth
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), depsgraph=dg)
    mat = ob.data.materials[0]
    ob.modifiers.clear()
    ob.data = me
    if not me.materials:
        me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = True
    return ob


def _taper(pts, r0, r1, n=7):
    """점들을 잇는 길을 따라 굵기가 줄어드는 덩이들 (털 뭉치·꼬리·다리)."""
    out = []
    m = len(pts) - 1
    N = n * m
    for i in range(N + 1):
        q = i / n
        a = min(m - 1, int(q))
        t = q - a
        r = r0 + (r1 - r0) * i / N
        out.append(tuple(pts[a][c] + (pts[a + 1][c] - pts[a][c]) * t for c in range(3)) + (r,))
    return out


# ================================================================== 강아지 콩이
def _dog_bell(kk, s=1.0, old=False):
    """노란 방울 (원점 = 매다는 자리)."""
    a, b = (OLD_BELL, OLD_BELL_DK) if old else (BELL, BELL_DK)
    kk.torus(0.05 * s, 0.022 * s, (0, 0, -0.03 * s), b, rot=(90, 0, 0), seg=24, ring=10, rough=0.35)
    kk.sphere(0.125 * s, (0, 0, -0.17 * s), a, rough=0.3 if not old else 0.6, emit=0.0 if old else 0.1)
    kk.torus(0.122 * s, 0.022 * s, (0, 0, -0.17 * s), b, seg=36, ring=10, rough=0.4)
    kk.sphere(1.0, (0, 0.1 * s, -0.225 * s), "#5a3a12", scale=(0.032 * s, 0.03 * s, 0.032 * s), rough=0.5)


def _dog_head(k, eyes="open", mouth="smile"):
    """머리 (원점 = 목 뒤쪽 아래, 얼굴 +y). 돌려주는 값: dict(ears=[왼, 오], eyes, tongue)."""
    st = {}
    c = 0.36                                                                                   # 머리 가운데 높이
    balls = [(0, 0.06, c, 0.55, 0.49, 0.47), (0, 0.42, c - 0.13, 0.27, 0.24, 0.19), (0, 0.0, 0.08, 0.36, 0.33, 0.24)]
    for s in (-1, 1):
        balls += [(s * 0.27, 0.22, c - 0.16, 0.27, 0.25, 0.24)]                                  # 볼살
        balls += _taper([(s * 0.44, 0.08, c - 0.13), (s * 0.62, 0.05, c - 0.27)], 0.15, 0.045, 5)      # 볼 털
        balls += _taper([(s * 0.40, 0.02, c - 0.24), (s * 0.52, 0.01, c - 0.4)], 0.14, 0.045, 5)
    for x, h in ((-0.1, 0.13), (0.02, 0.19), (0.13, 0.12)):                                       # 정수리 솜털
        balls += _taper([(x, 0.1, c + 0.4), (x * 1.5 + 0.03, 0.17, c + 0.45 + h)], 0.12, 0.045, 5)
    _blob(k, balls, FUR, voxel=0.034, smooth=4)
    # 코와 입
    k.sphere(1.0, (0, 0.655, c - 0.055), NOSE, scale=(0.105, 0.075, 0.078), rough=0.25)
    k.sphere(1.0, (0.03, 0.72, c - 0.02), WHITE, scale=(0.026, 0.016, 0.018), rough=0.3, emit=0.5)
    for s in (-1, 1):
        _stube(k, [(0, 0.662, c - 0.12), (0, 0.658, c - 0.185), (s * 0.06, 0.64, c - 0.225), (s * 0.13, 0.605, c - 0.215), (s * 0.18, 0.565, c - 0.175)],
              [0.024, 0.026, 0.028, 0.027, 0.018], NOSE, sides=12, rough=0.5)
    # 혀
    if mouth in ("tongue", "lick"):
        def tg(kk):
            L = 0.27 if mouth == "tongue" else 0.42
            pts = [(0, -0.12, 0.0), (0, 0.02, 0.0), (0, 0.02 + L * 0.35, -0.03), (0, 0.02 + L * 0.7, -0.09), (0, 0.02 + L * 0.92, -0.13), (0, 0.02 + L, -0.145)]
            if mouth == "lick":
                pts = [(x, y, 0.45 * max(0.0, y - 0.1) ** 1.3) for x, y, z in pts]
            _stube(kk, pts, [0.08, 0.1, 0.115, 0.12, 0.09, 0.03], TONGUE, sides=20, rough=0.35, flat=0.48)
        st["tongue"] = _pivot(k, "dog_tongue", (0, 0.52, c - 0.245), tg, rot=(-38 if mouth == "tongue" else 0, 0, 0))
    # 눈
    if eyes == "open":
        st["eyes"] = []
        for s in (-1, 1):
            def ey(kk, s=s):
                kk.sphere(1.0, (0, 0, 0), EYE, scale=(0.092, 0.06, 0.112), rough=0.12)
                kk.sphere(1.0, (0.03, 0.053, 0.043), WHITE, scale=(0.032, 0.017, 0.036), rough=0.3, emit=0.9)
                kk.sphere(1.0, (-0.03, 0.054, -0.045), WHITE, scale=(0.017, 0.012, 0.018), rough=0.3, emit=0.7)
            st["eyes"].append(_pivot(k, "dog_eye", (s * 0.245, 0.485, c + 0.07), ey, rot=(6, 0, -s * 22)))
    else:                                                                                    # 웃는 눈 ^^
        for s in (-1, 1):
            _pivot(k, "dog_eye", (s * 0.245, 0.5, c + 0.05), lambda kk: _stube(kk, [(-0.105, -0.02, -0.035), (-0.06, 0.005, 0.035), (0, 0.012, 0.062), (0.06, 0.005, 0.035), (0.105, -0.02, -0.035)],
                                                                          [0.02, 0.031, 0.034, 0.031, 0.02], EYE, sides=14, rough=0.4), rot=(4, 0, -s * 22))
    for s in (-1, 1):
        _pivot(k, "dog_blush", (s * 0.385, 0.408, c - 0.09), lambda kk: kk.sphere(1.0, (0, 0, 0), BLUSH, scale=(0.09, 0.035, 0.06), rough=0.9), rot=(0, 0, -s * 42))
    # 접힌 귀: 위로 섰다가 앞으로 톡 접힘
    st["ears"] = []
    for s in (-1, 1):
        def ear(kk, s=s):
            _stube(kk, [(0, 0, -0.1), (s * 0.05, 0.0, 0.06), (s * 0.1, 0.02, 0.19), (s * 0.14, 0.09, 0.265), (s * 0.18, 0.2, 0.25), (s * 0.21, 0.275, 0.15), (s * 0.225, 0.3, 0.03), (s * 0.23, 0.3, -0.03)],
                  [0.15, 0.17, 0.175, 0.175, 0.17, 0.145, 0.095, 0.035], EAR, sides=24, rough=0.9, flat=0.42, up=(0, 1, 0))
        st["ears"].append(_pivot(k, "dog_ear", (s * 0.33, 0.04, c + 0.33), ear, rot=(0, s * 14, 0)))
    return st


def _dog_collar(k, tilt=0, r=0.335, y=0.0, z=0.0):
    """빨간 목줄 + 노란 방울 (원점 = 목 가운데)."""
    def b(kk):
        _lathe(kk, [(r - 0.08, -0.07), (r + 0.03, -0.075), (r + 0.055, -0.04), (r + 0.055, 0.04), (r + 0.03, 0.075), (r - 0.08, 0.07)], RED, sides=48, rough=0.5)
        _pivot(kk, "dog_bell", (0, r + 0.09, -0.02), lambda q: _dog_bell(q))
    return _pivot(k, "dog_collar", (0, y, z), b, rot=(tilt, 0, 0))


def _tail(kk):
    """복슬복슬 말린 꼬리 (원점 = 뿌리, 뒤 -y 로 나가 위로 말림)."""
    _blob(kk, _taper([(0, 0.05, 0), (0, -0.2, 0.08), (0, -0.33, 0.27), (0, -0.28, 0.46)], 0.11, 0.17, 5) + _taper([(0, -0.28, 0.46), (0, -0.14, 0.55)], 0.16, 0.055, 6), FUR, voxel=0.036, smooth=3)


def _leg(L, r=0.125, paw=1.0):
    """다리 (원점 = 어깨/엉덩이, 아래로 L, 발 앞 +y)."""
    def b(kk):
        _blob(kk, _taper([(0, 0, 0.02), (0, 0, -L + 0.12)], r * 1.12, r, 6) + [(0, 0.055 * paw, -L + 0.105, 0.15 * paw, 0.19 * paw, 0.115)], FUR, voxel=0.034, smooth=3)
    return b


def _torso_sit():
    b = [(0, -0.12, 0.43, 0.47, 0.45, 0.42), (0, 0.02, 0.76, 0.37, 0.35, 0.38), (0, 0.04, 1.0, 0.27, 0.26, 0.2)]
    for x, z, y in ((-0.13, 0.8, 0.3), (0.13, 0.8, 0.3), (0.0, 0.7, 0.33)):                            # 가슴 털
        b += _taper([(x, y - 0.08, z + 0.08), (x * 1.2, y + 0.07, z - 0.07)], 0.15, 0.05, 5)
    return b


def _haunch(sx):
    return [(sx * 0.39, -0.03, 0.31, 0.24, 0.35, 0.29), (sx * 0.45, 0.33, 0.115, 0.16, 0.24, 0.115)]


def _wag(p, amp=26, n=4, P0=48, base=(0, 0, 0)):
    _cyc(p, "rotation_euler", lambda u: (base[0], base[1] + amp * _sin(u, n), base[2] + amp * 0.35 * _sin(u, n)), P0, deg=True)


def ac_dog_sit(k):
    """콩이가 앉아 꼬리를 흔듦 (높이 약 1.9, 앞 +y, 48프레임 반복, 34프레임쯤 눈 깜빡임)."""
    b = _torso_sit() + _haunch(-1) + _haunch(1)
    for s in (-1, 1):
        b += _taper([(s * 0.19, 0.2, 0.72), (s * 0.2, 0.3, 0.13)], 0.145, 0.12, 8) + [(s * 0.2, 0.37, 0.11, 0.145, 0.185, 0.11)]
    _blob(k, b, FUR)
    _dog_collar(k, tilt=-10, y=0.04, z=1.035)
    st = {}
    h = _pivot(k, "dog_head", (0, 0.06, 1.0), lambda kk: st.update(_dog_head(kk, "open", "tongue")))
    _cyc(h, "rotation_euler", lambda u: (2.5 * _sin(u, 2), 5 * _sin(u, 1, 0.1), 5 * _sin(u, 1)), 48, deg=True)
    for e in st["eyes"]:
        _keys(e, "scale", [(1, (1, 1, 1)), (32, (1, 1, 1)), (34, (1, 1, 0.12)), (36, (1, 1, 1)), (49, (1, 1, 1))], "LINEAR", cyc=True)
    for e, s in zip(st["ears"], (-1, 1)):
        _cyc(e, "rotation_euler", lambda u, s=s: (5 * _sin(u, 2, 0.15), s * 14 + s * 3 * _sin(u, 2), 0), 48, deg=True)
    _cyc(st["tongue"], "rotation_euler", lambda u: (-38 + 7 * _sin(u, 4), 0, 0), 48, deg=True)
    t = _pivot(k, "dog_tail", (0, -0.5, 0.3), _tail)
    _wag(t, 30, 4)


RUN_L, RUN_A, RUN_P, RUN_ST, RUN_SCALE = 0.56, 0.3, 12, 0.42, 1.0
RUN_SPEED = 2 * RUN_A / (RUN_ST * RUN_P)                      # 한 프레임에 앞으로 가야 발이 안 미끄러지는 거리


def ac_dog_run(k):
    """콩이 제자리 달리기 (높이 약 1.9, 앞 +y, 24프레임 반복 = 두 걸음). 땅에 닿은 발은 일정한 빠르기로 뒤로 감:
    프레임마다 RUN_SPEED(약 0.119, 1초 2.86) 앞으로 옮기면 발이 미끄러지지 않음."""
    st = {}

    def body(kk):                                                                              # 원점 = 몸 가운데
        b = [(0, 0.3, 0.02, 0.39, 0.42, 0.38), (0, -0.05, 0.0, 0.4, 0.5, 0.37), (0, -0.38, 0.02, 0.4, 0.4, 0.38)]
        b += _taper([(0, 0.4, 0.12), (0, 0.55, 0.36)], 0.31, 0.27, 5)
        for x in (-0.12, 0.12):
            b += _taper([(x, 0.62, 0.02), (x * 1.2, 0.73, -0.16)], 0.15, 0.05, 5)
        _blob(kk, b, FUR)
        _dog_collar(kk, tilt=-32, y=0.53, z=0.4)
        st["h"] = _pivot(kk, "dog_head", (0, 0.54, 0.36), lambda q: st.update(_dog_head(q, "open", "tongue")))
        st["t"] = _pivot(kk, "dog_tail", (0, -0.68, 0.2), _tail)
    B0 = 0.76
    p = _pivot(k, "dog_body", (0, 0, B0), body)

    def bp(u):                                                                                 # 몸: (z, 앞뒤 기울기 도)
        return B0 + 0.065 * _sin(u, 1, 0.12), 7.0 * _sin(u, 1, 0.3)
    n = 24
    F = [(1 + f, (f % RUN_P) / RUN_P) for f in range(n + 1)]
    _keys(p, "location", [(f, (0, 0, bp(u)[0])) for f, u in F], "LINEAR", cyc=True)
    _keys(p, "rotation_euler", [(f, (bp(u)[1], 0, 0)) for f, u in F], "LINEAR", cyc=True, deg=True)
    _keys(st["h"], "rotation_euler", [(f, (-0.75 * bp(u)[1] + 3 * _sin(u, 1, 0.55), 0, 0)) for f, u in F], "LINEAR", cyc=True, deg=True)
    for e, s in zip(st["ears"], (-1, 1)):
        _keys(e, "rotation_euler", [(f, (-9 + 13 * _sin(u, 1, 0.6), s * (16 + 7 * _sin(u, 1, 0.6)), 0)) for f, u in F], "LINEAR", cyc=True, deg=True)
    _keys(st["tongue"], "rotation_euler", [(f, (-34 + 14 * _sin(u, 1, 0.7), 0, 0)) for f, u in F], "LINEAR", cyc=True, deg=True)
    _keys(st["t"], "rotation_euler", [(f, (-12 + 9 * _sin(u, 1, 0.5), 22 * math.sin(TAU * (f - 1) / 12), 0)) for f, u in F], "LINEAR", cyc=True, deg=True)
    hips = {"fl": (0.21, 0.36, -0.06, 0.0), "fr": (-0.21, 0.36, -0.06, 0.14), "bl": (0.23, -0.42, -0.06, 0.52), "br": (-0.23, -0.42, -0.06, 0.64)}
    for nm, (x, y, z, ph) in hips.items():
        g = _pivot(k, "dog_leg_" + nm, (x, y, B0 + z), _leg(RUN_L))
        L, R, S = [], [], []
        for f, u in F:
            bz, a = bp(u)
            a = math.radians(a)
            hy, hz = y * math.cos(a) - z * math.sin(a), bz + y * math.sin(a) + z * math.cos(a)
            v = (u + ph) % 1.0
            if v < RUN_ST:                                                                      # 디딤: 일정한 빠르기로 뒤로
                fy, fz = RUN_A - 2 * RUN_A * v / RUN_ST, 0.0
            else:                                                                               # 앞으로 내뻗음
                w = (v - RUN_ST) / (1 - RUN_ST)
                fy, fz = -RUN_A - 0.05 * math.sin(math.pi * w) * (1 - w) * 4 + 2 * RUN_A * _ease(w), 0.24 * math.sin(math.pi * w) ** 1.2
            dy = y + fy - hy
            dz = fz + 0.16 * abs(math.sin(math.atan2(dy, hz - fz))) - hz                            # 기울어진 발끝이 바닥에 안 파묻히게
            L.append((f, (x, hy, hz)))
            R.append((f, (math.degrees(math.atan2(dy, -dz)), 0, 0)))
            S.append((f, (1, 1, math.hypot(dy, dz) / RUN_L)))
        _keys(g, "location", L, "LINEAR", cyc=True)
        _keys(g, "rotation_euler", R, "LINEAR", cyc=True, deg=True)
        _keys(g, "scale", S, "LINEAR", cyc=True)


def _front_arm(k, s, y, z, L=0.46):
    return _pivot(k, "dog_arm", (s * 0.25, y, z), _leg(L, 0.115, 0.92))


def ac_dog_happy(k):
    """콩이가 뒷발로 서서 앞발을 들고 폴짝폴짝 (선 높이 약 2.1, 48프레임에 두 번 뛰기 반복, 뛰는 높이 0.42)."""
    st = {}

    def body(kk):
        dz = 0.2
        b = [(x, y, z + dz) + tuple(r) for x, y, z, *r in _torso_sit()]
        for s in (-1, 1):
            b += [(s * 0.27, -0.06, 0.44, 0.25, 0.28, 0.27)] + _taper([(s * 0.28, -0.04, 0.35), (s * 0.29, 0.0, 0.12)], 0.17, 0.13, 5) + [(s * 0.3, 0.1, 0.11, 0.155, 0.23, 0.11)]
        _blob(kk, b, FUR)
        _dog_collar(kk, tilt=-6, y=0.04, z=1.235)
        st["h"] = _pivot(kk, "dog_head", (0, 0.06, 1.2), lambda q: st.update(_dog_head(q, "smile", "tongue")))
        st["t"] = _pivot(kk, "dog_tail", (0, -0.48, 0.5), _tail)
        st["a"] = [_front_arm(kk, s, 0.2, 1.0) for s in (-1, 1)]
    p = _pivot(k, "dog_hop", (0, 0, 0), body)
    L, S = [], []
    for f in range(49):
        t = (f % 24) / 24.0
        if t < 0.2:                                                                            # 움츠림
            z, q = 0.0, 1 - 0.1 * math.sin(math.pi * t / 0.2)
        elif t < 0.75:                                                                         # 뜀
            w = (t - 0.2) / 0.55
            z, q = 0.42 * 4 * w * (1 - w), 1 + 0.05 * math.sin(math.pi * w)
        else:                                                                                  # 내려앉음
            z, q = 0.0, 1 - 0.07 * math.sin(math.pi * (t - 0.75) / 0.25)
        L.append((1 + f, (0, 0, z)))
        S.append((1 + f, (1 + (1 - q) * 0.55, 1 + (1 - q) * 0.55, q)))
    _keys(p, "location", L, "LINEAR", cyc=True)
    _keys(p, "scale", S, "LINEAR", cyc=True)
    _cyc(p, "rotation_euler", lambda u: (0, 4 * _sin(u, 1), 0), 48, deg=True)
    _cyc(st["h"], "rotation_euler", lambda u: (7 + 4 * _sin(u, 2, 0.1), 7 * _sin(u, 1, 0.1), 0), 48, deg=True)
    for a, s in zip(st["a"], (-1, 1)):                                                             # 앞발을 앞으로 들고 까딱까딱
        _cyc(a, "rotation_euler", lambda u, s=s: (98 + 17 * _sin(u, 4, 0.0 if s > 0 else 0.5), 0, -s * 14), 48, deg=True)
    for e, s in zip(st["ears"], (-1, 1)):
        _cyc(e, "rotation_euler", lambda u, s=s: (-4 + 11 * _sin(u, 2, 0.55), s * (15 + 8 * _sin(u, 2, 0.55)), 0), 48, deg=True)
    _cyc(st["tongue"], "rotation_euler", lambda u: (-36 + 10 * _sin(u, 2, 0.6), 0, 0), 48, deg=True)
    _wag(st["t"], 30, 6)


def ac_dog_lick(k):
    """콩이가 화면 왼쪽(+x)으로 고개를 내밀어 핥음 (48프레임 반복, 할짝 네 번). 혀끝이 지나는 곳: 약 (1.05, 0.5, z 0.9~1.5). 핥을 얼굴은 여기에 맞춤."""
    st = {}

    def dog(kk):                                                                              # 안에서는 앞 = +y, 통째로 +x 쪽으로 돌림
        b = [(0, -0.2, 0.42, 0.45, 0.45, 0.41), (0, -0.02, 0.7, 0.36, 0.37, 0.36), (0, 0.13, 0.92, 0.28, 0.28, 0.22)] + _haunch(-1) + _haunch(1)
        for s in (-1, 1):
            b += _taper([(s * 0.19, 0.18, 0.68), (s * 0.2, 0.34, 0.13)], 0.145, 0.12, 8) + [(s * 0.2, 0.41, 0.11, 0.145, 0.185, 0.11)]
            b += _taper([(s * 0.12, 0.24, 0.8), (s * 0.15, 0.4, 0.66)], 0.14, 0.05, 5)
        _blob(kk, b, FUR)
        _dog_collar(kk, tilt=-26, y=0.17, z=0.98)
        st["h"] = _pivot(kk, "dog_head", (0, 0.22, 0.96), lambda q: st.update(_dog_head(q, "smile", "lick")))
        st["t"] = _pivot(kk, "dog_tail", (0, -0.58, 0.32), _tail)
    _pivot(k, "dog_turn", (0, 0, 0), dog, rot=(0, 0, -62))
    N = 4
    _cyc(st["h"], "location", lambda u: (0, 0.27 + 0.05 * _sin(u, N, 0.0), 0.97 + 0.05 * _sin(u, N, -0.12)), 48, step=1)
    _cyc(st["h"], "rotation_euler", lambda u: (1 + 9 * _sin(u, N, -0.05), 4 * _sin(u, 1), 3 * _sin(u, 1, 0.2)), 48, step=1, deg=True)
    _cyc(st["tongue"], "rotation_euler", lambda u: (-6 + 30 * _sin(u, N, -0.05), 0, 0), 48, step=1, deg=True)
    _cyc(st["tongue"], "scale", lambda u: (1, 0.86 + 0.22 * _sin(u, N, 0.1), 1), 48, step=1)
    for e, s in zip(st["ears"], (-1, 1)):
        _cyc(e, "rotation_euler", lambda u, s=s: (5 * _sin(u, N, 0.3), s * 14, 0), 48, step=1, deg=True)
    _wag(st["t"], 30, 6)


def ac_dog_held(k):
    """품에 안긴 콩이 (크기 1.5, 48프레임 반복: 숨쉬기, 꼬리, 고개 갸웃). 원점 = 등이 가슴에 닿는 자리(몸 가운데 높이), 앞 +y.
    안는 팔은 배 앞 (z -0.25 근처, y 0.55) 을 지나면 됨."""
    st = {}

    def dog(kk):
        b = _torso_sit()
        for s in (-1, 1):
            b += [(s * 0.3, 0.08, 0.27, 0.23, 0.3, 0.24)] + _taper([(s * 0.3, 0.2, 0.22), (s * 0.33, 0.42, 0.02)], 0.15, 0.12, 5) + [(s * 0.34, 0.48, 0.02, 0.145, 0.13, 0.17)]
        _blob(kk, b, FUR)
        _dog_collar(kk, tilt=-10, y=0.04, z=1.035)
        st["h"] = _pivot(kk, "dog_head", (0, 0.06, 1.0), lambda q: st.update(_dog_head(q, "open", "smile")))
        st["a"] = [_front_arm(kk, s, 0.2, 0.84, 0.44) for s in (-1, 1)]
        st["t"] = _pivot(kk, "dog_tail", (-0.32, -0.28, 0.25), _tail, rot=(0, 0, -58))
    g = _pivot(k, "dog_held", (0, 0.44, -0.72), dog, scale=0.78)
    _cyc(g, "scale", lambda u: (0.78 * (1 + 0.008 * _sin(u, 2)), 0.78 * (1 + 0.012 * _sin(u, 2)), 0.78), 48)
    _cyc(st["h"], "rotation_euler", lambda u: (3 + 2 * _sin(u, 2), 8 * _sin(u, 1), 6 * _sin(u, 1, 0.15)), 48, deg=True)
    for a, s in zip(st["a"], (-1, 1)):
        _cyc(a, "rotation_euler", lambda u, s=s: (62 + 4 * _sin(u, 2, 0.1 * s), 0, -s * 10), 48, deg=True)
    for e in st["eyes"]:
        _keys(e, "scale", [(1, (1, 1, 1)), (24, (1, 1, 1)), (26, (1, 1, 0.12)), (28, (1, 1, 1)), (49, (1, 1, 1))], "LINEAR", cyc=True)
    _wag(st["t"], 16, 4, base=(0, 0, -58))


# ================================================================== 목줄·방석
def ac_leash(k):
    """벽에 걸린 낡고 빛바랜 빨간 목줄과 방울 (폭 2.4, 높이 약 3.6). 원점 = 벽 고리(걸리는 자리), 뒤 벽은 y = 0, 아래로 늘어짐."""
    y = 0.24
    # 끈: 고리에 걸려 두 겹으로 늘어진 긴 고리 (넓적한 가죽 끈)
    def strap(pts, w=0.1, col=OLD_RED):
        return _stube(k, pts, w, col, n=10, sides=16, rough=0.9, flat=0.42, up=(0, 1, 0))
    strap([(0.03, y, 0.06), (0.36, y, -0.05), (0.78, y + 0.02, -0.7), (1.0, y + 0.02, -1.7), (0.78, y + 0.03, -2.55), (0.42, y + 0.03, -2.2), (0.34, y + 0.02, -1.2), (0.12, y + 0.02, -0.25), (0.0, y + 0.02, 0.0)], 0.105)
    strap([(-0.02, y + 0.12, 0.07), (-0.28, y + 0.12, -0.1), (-0.46, y + 0.12, -0.6), (-0.5, y + 0.12, -1.18)], 0.1, OLD_RED_DK)
    k.torus(0.13, 0.045, (-0.5, y + 0.12, -1.33), "#8d8f92", rot=(90, 0, 0), seg=32, ring=12, rough=0.5)              # 쇠고리

    def collar(kk):                                                                             # 동그란 목줄 (앞을 봄)
        R = 0.62
        _ring(kk, [(R - 0.045, -0.13), (R + 0.045, -0.13), (R + 0.06, -0.09), (R + 0.06, 0.09), (R + 0.045, 0.13), (R - 0.045, 0.13), (R - 0.06, 0.09), (R - 0.06, -0.09)], OLD_RED, sides=72, rough=0.9)
        for a in (28, 152, 208, 332):                                                                 # 닳은 징
            q = math.radians(a)
            kk.sphere(1.0, ((R + 0.06) * math.cos(q), (R + 0.06) * math.sin(q), 0), OLD_BELL, scale=(0.06, 0.06, 0.06), rough=0.6)
    _pivot(k, "old_collar", (-0.5, y + 0.12, -2.08), collar, rot=(72, 0, 0))
    _pivot(k, "old_bell", (-0.5, y + 0.3, -2.66), lambda kk: _dog_bell(kk, 2.1, old=True))
    k.sphere(1.0, (0.0, y + 0.1, 0.05), OLD_RED_DK, scale=(0.17, 0.12, 0.13), rough=0.9)                              # 고리에 걸친 매듭


def _paw(k, s, color, y, h=0.1, rough=0.8, cx=0.0, cz=0.0):
    """강아지 발자국 (정면, 도톰하게 볼록). s = 배율 (1 = 폭 약 2.3)."""
    n = 40
    # 큰 발바닥: 아래가 살짝 갈라진 둥근 세모
    O = []
    for i in range(n):
        a = TAU * i / n
        r = 0.72 * (1 + 0.1 * math.cos(3 * (a - math.pi / 2)) - 0.13 * math.exp(-((a - 1.5 * math.pi) / 0.32) ** 2))
        O.append((r * 1.08 * math.cos(a), r * 0.9 * math.sin(a) - 0.42))

    def dome(Oq, c):
        rings = ((1.0, 0.0), (0.985, 0.5), (0.94, 0.82), (0.8, 0.97), (0.5, 1.0))
        m = len(Oq)
        V = [(cx + s * (c[0] + (x - c[0]) * q), y + h * w, cz + s * (c[1] + (z - c[1]) * q)) for q, w in rings for x, z in Oq] + [(cx + s * c[0], y + h, cz + s * c[1])]
        F = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(len(rings) - 1) for j in range(m)]
        F += [((len(rings) - 1) * m + j, (len(rings) - 1) * m + (j + 1) % m, len(V) - 1) for j in range(m)]
        F.append(tuple(range(m)))
        _mesh(k, V, F, color, rough)
    dome(O, (0, -0.42))
    for x, z, rx, rz, t in ((-0.92, 0.22, 0.25, 0.34, 24), (-0.34, 0.68, 0.27, 0.38, 8), (0.34, 0.68, 0.27, 0.38, -8), (0.92, 0.22, 0.25, 0.34, -24)):
        t = math.radians(t)
        dome([(x + rx * math.cos(TAU * i / n) * math.cos(t) - rz * math.sin(TAU * i / n) * math.sin(t), z + rx * math.cos(TAU * i / n) * math.sin(t) + rz * math.sin(TAU * i / n) * math.cos(t)) for i in range(n)], (x, z))


def ac_bed_empty(k):
    """빈 강아지 방석 (폭 3.2, 깊이 2.5, 높이 0.95): 폭신한 둘레, 가운데는 콩이가 누웠던 자리가 살짝 눌림."""
    n, m = 96, 20
    V, F = [], []
    for i in range(n):                                                                        # 도톰한 둘레 (앞쪽이 낮음, 봉제로 볼록볼록)
        a = TAU * i / n
        front = max(0.0, math.sin(a)) ** 3
        puff = 1 + 0.045 * math.cos(9 * a)
        r = 0.37 * puff * (1 - 0.24 * front)
        hz = 1.22 - 0.3 * front
        for j in range(m):
            b = TAU * j / m
            q = 1.0 + r * math.cos(b) / 1.2
            V.append((1.22 * q * math.cos(a), 0.88 * (1 + r * math.cos(b) / 0.86) * math.sin(a), 0.03 + r * hz * (1 + math.sin(b))))
    for i in range(n):
        for j in range(m):
            i2, j2 = (i + 1) % n, (j + 1) % m
            F.append((i * m + j, i2 * m + j, i2 * m + j2, i * m + j2))
    _mesh(k, V, F, "#8fb7c9", 0.95)
    V, F = [], []
    rings = 12                                                                               # 안 방석: 가운데가 눌림
    for i in range(1, rings + 1):
        q = i / rings
        z = 0.4 - 0.13 * math.exp(-(q / 0.45) ** 2) - 0.16 * max(0.0, q - 0.75) / 0.25
        V += [(1.12 * q * math.cos(TAU * j / n), 0.8 * q * math.sin(TAU * j / n), z) for j in range(n)]
    V.append((0, 0, 0.27))
    for i in range(rings - 1):
        F += [(i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n) for j in range(n)]
    F += [(j, (j + 1) % n, len(V) - 1) for j in range(n)]
    _mesh(k, V, F, "#fff0d4", 0.95)
    _pivot(k, "bed_paw", (0, 1.14, 0.33), lambda kk: _paw(kk, 0.15, "#fff0d4", 0.0, 0.05), rot=(14, 0, 0))


# ================================================================== 달력
CAL_W, CAL_H = 4.0, 4.6


def _cal_rings(k):
    for i in range(5):                                                                        # 굵은 스프링 고리
        x = -1.4 + 0.7 * i
        k.torus(0.2, 0.06, (x, 0.3, CAL_H / 2 - 0.42), "#8a93a6", rot=(0, 90, 0), seg=28, ring=12, rough=0.35)


def _cal_base(k):
    """뒤판 + 종이 묶음 (뒤 = y 0). 종이 앞면 y 0.24."""
    _plate(k, CAL_W, CAL_H, 0.16, PINK, y=0.08, r=0.3, rough=0.6)                                      # 앞면 0.16
    _plate(k, CAL_W - 0.44, CAL_H - 0.44, 0.16, PAPER, y=0.16, r=0.16, rough=0.85)                       # 앞면 0.24


def _cal_final(k):
    """"1년 뒤" 장 (앞면 0.24 위에)."""
    _plate(k, CAL_W - 0.54, 0.78, 0.12, "#ff7f9c", y=0.24, cz=CAL_H / 2 - 0.68, r=0.16, rough=0.6)               # 머리띠 앞면 0.30
    _txt(k, "1년 뒤", (0, 0.27, -0.42), 1.2, "#d8405f", extrude=0.03)
    for s in (-1, 1):                                                                         # 새싹 두 개
        for q in (-1, 1):
            _pivot(k, "cal_leaf", (s * 1.2, 0.27, -1.62), lambda kk, q=q: kk.sphere(1.0, (q * 0.2, 0, 0.0), SPROUT, scale=(0.22, 0.05, 0.11), rough=0.6), rot=(0, q * 32, 0))


def ac_calendar(k):
    """벽 달력 "1년 뒤" (폭 4, 높이 4.6, 분홍 테). 원점 = 가운데, 뒤 = y 0 (벽에 붙임), 앞 +y."""
    _cal_base(k)
    _cal_final(k)
    _cal_rings(k)


def ac_calendar_flip(k):
    """달력 종이가 휘리릭 넘어감 (1->24프레임): 다섯 장이 아래부터 말려 올라가 날아가고 "1년 뒤" 가 남음. 크기·원점은 ac_calendar 와 같음."""
    _cal_base(k)
    _cal_final(k)
    _cal_rings(k)
    W, H = CAL_W - 0.5, CAL_H - 1.02
    top = CAL_H / 2 - 0.66
    cols = (("#ffd3de", "#ff9db4"), ("#d9f0c0", "#8fc95f"), ("#ffe7a8", "#f0b23c"), ("#cfe8fb", "#7fb9e6"), ("#e9dcfb", "#b295e0"))
    r = random.Random(5)
    for i in range(5):                                                                        # i = 0 이 맨 앞 장
        y = 0.88 - 0.12 * i

        def page(kk, i=i):
            _plate(kk, W, H, 0.04, PAPER, y=0.0, cz=-H / 2, r=0.12, rough=0.85)
            _plate(kk, W - 0.3, 0.62, 0.11, cols[i][1], y=0.0, cz=-0.42, r=0.12, rough=0.6)                # 종이보다 0.035 도톰
            for a in range(4):
                for b in range(3):
                    _plate(kk, 0.6, 0.6, 0.11, cols[i][(a + b) % 2], cx=-1.17 + 0.78 * a, y=0.0, cz=-1.2 - 0.78 * b, r=0.12, rough=0.6)
        p = _pivot(k, "cal_page%d" % i, (0, y, top), page)
        f0 = 2 + 3 * i
        R, L, S = [(1, (0, 0, 0))], [(1, (0, y, top))], [(1, (1, 1, 1))]
        kx, kr = r.uniform(-0.6, 0.6), r.choice((-1, 1)) * r.uniform(10, 26)
        for f in range(0, 10):
            t = f / 9.0
            e = _ease(t * 0.9 + 0.1 * t * t)
            up = max(0.0, (t - 0.45) / 0.55)
            R.append((f0 + f, (150 * e, kr * up, 0)))
            L.append((f0 + f, (kx * up, y + 0.2 * math.sin(math.pi * min(1, t * 1.4)) + 0.5 * up, top + 1.1 * up)))
            s = 1 - _ease((t - 0.5) / 0.5)
            S.append((f0 + f, (s, s, s)))
        _keys(p, "rotation_euler", R, "LINEAR", deg=True)
        _keys(p, "location", L, "LINEAR")
        _keys(p, "scale", S, "LINEAR")


# ================================================================== 나이판·횟수판
def _panel(k, base, W=6.0, H=3.3):
    """크림색 테 + 바탕 판 (원점 = 가운데). 바탕 앞면 0.40."""
    _plate(k, W, H, 0.6, CREAM, y=0.0, r=0.75, rough=0.45, emit=0.1)
    _plate(k, W - 0.62, H - 0.62, 0.5, base, y=0.15, r=0.48, rough=0.55)


NUM_X, SAL_X, TXT_S = 0.92, -1.42, 2.05                       # 숫자 가운데, "살" 가운데 (앞에서 보면 +x 가 왼쪽)


def _age(k, n):
    def b(kk):
        _panel(kk, SPROUT)
        _txt(kk, "%d" % n, (NUM_X, 0.46, 0), TXT_S, "#fffbe8", emit=0.9, extrude=0.09)
        _txt(kk, "살", (SAL_X, 0.46, 0), TXT_S, "#fff1a6", emit=0.9, extrude=0.09)
    p = _pivot(k, "age_float", (0, 0, 0), b)
    _cyc(p, "location", lambda u: (0, 0, 0.1 * _sin(u)), 48)


def _make_age(n):
    def f(k):
        _age(k, n)
    f.__doc__ = '떠 있는 나이판 "%d살" (폭 6, 높이 3.3, 원점 = 가운데, 48프레임 둥실).' % n
    return f


AGES = (13, 14, 15, 16, 20, 30, 38)
for _n in AGES:
    globals()["ac_age%d" % _n] = _make_age(_n)


def ac_age_roll(k):
    """나이판 숫자가 16 -> 38 로 드르륵 올라감 (4->64프레임, 처음과 끝은 천천히, 64~72 에서 통 튀고 멈춤). 모양은 ac_age16 / ac_age38 과 같음.
    숫자는 프레임 사이에서 통째로 바뀌어 겹치거나 빈 순간이 없고, 바뀔 때마다 아래에서 살짝 솟음."""
    st = []

    def b(kk):
        _panel(kk, SPROUT)
        _txt(kk, "살", (SAL_X, 0.46, 0), TXT_S, "#fff1a6", emit=0.9, extrude=0.09)
        for n in range(16, 39):
            st.append((n, _pivot(kk, "age_n%d" % n, (NUM_X, 0, 0), lambda q, n=n: _txt(q, "%d" % n, (0, 0.46, 0), TXT_S, "#fffbe8", emit=0.9, extrude=0.09))))
    p = _pivot(k, "age_float", (0, 0, 0), b)

    def val(f):
        t = min(1.0, max(0.0, (f - 4) / 60.0))
        return 16 + min(22, int(22 * (0.35 * t + 0.65 * _ease(t)) + 1e-6))
    on = {}
    for f in range(1, 73):
        on.setdefault(val(f), []).append(f)
    for n, q in st:
        a, e = on[n][0], on[n][-1]
        # 렌더러가 모든 키를 LINEAR 로 바꾸므로, 바뀌기 직전 키를 하나 더 두어 숫자가 서서히 겹치지 않게 함
        S = [(0.5, (1, 1, 1))] if n == 16 else [(0.5, (0, 0, 0)), (a - 0.52, (0, 0, 0)), (a - 0.5, (1, 1, 1))]
        if n < 38:
            S += [(e + 0.48, (1, 1, 1)), (e + 0.5, (0, 0, 0))]
        if n > 16:
            _keys(q, "location", [(a - 0.5, (NUM_X, 0, -0.16)), (a + 1.5, (NUM_X, 0, 0.03)), (a + 3, (NUM_X, 0, 0))], "LINEAR")
        _keys(q, "scale", S, "CONSTANT")                                                     # _keys 는 물체의 모든 곡선 보간을 바꾸므로 위치만 다시 곧게
        for fc in T._fcurves(q):
            if fc.data_path == "location":
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"
    _keys(p, "scale", [(1, (1, 1, 1)), (63, (1, 1, 1)), (66, (1.13,) * 3), (69, (0.97,) * 3), (72, (1, 1, 1))], "LINEAR")


def _make_count(n):
    def f(k):
        def b(kk):
            _panel(kk, YELLOW)
            _txt(kk, "%d번" % n, (0, 0.46, 0), TXT_S, INK, extrude=0.09)
        p = _pivot(k, "count_float", (0, 0, 0), b)
        _cyc(p, "location", lambda u: (0, 0, 0.1 * _sin(u)), 48)
    f.__doc__ = '재채기 횟수 판 "%d번" (폭 6, 높이 3.3, 노란 바탕, 원점 = 가운데, 48프레임 둥실).' % n
    return f


for _n in (1, 2, 3):
    globals()["ac_count%d" % _n] = _make_count(_n)


# ================================================================== 재채기·1년 바람
def ac_achoo(k):
    """재채기 바람 터짐 (1->10프레임, 11부터 안 보임). 원점 = 입 앞. 하얀 구름 고리가 지름 1.4 -> 4.6 으로 퍼지고 노란 꽃가루 덩이 10개가 튐. 가운데는 뚫려 얼굴이 보임."""
    N = 9
    for i in range(N):
        a = TAU * i / N + 0.2
        q = random.Random(40 + i)
        rad = 0.42 * q.uniform(0.88, 1.12)

        def puff(kk, q=q, rad=rad):
            b = [(0, 0, 0, rad)]
            for j in range(6):
                c = TAU * j / 6 + q.uniform(-0.3, 0.3)
                b.append((0.62 * rad * math.cos(c), 0.3 * rad * q.uniform(-1, 1), 0.62 * rad * math.sin(c), rad * q.uniform(0.52, 0.7)))
            o = _blob(kk, b, WHITE, voxel=0.06, smooth=3, rough=1.0)
            o.data.materials[0] = _mat(WHITE, 1.0, 0.35)
        p = _pivot(k, "achoo_%d" % i, (0, 0, 0), puff)
        L, S = [], []
        for f in range(1, 12):
            t = (f - 1) / 9.0
            e = 1 - (1 - min(1, t)) ** 2.6
            R = 0.45 + 1.62 * e
            L.append((f, (R * math.cos(a), 0.25 + 0.5 * e, R * math.sin(a))))
            s = 0.0 if t >= 1 else (0.45 + 0.75 * _ease(t / 0.3)) * (1 - _ease((t - 0.45) / 0.55))
            S.append((f, (s, s, s)))
        _keys(p, "location", L, "LINEAR")
        _keys(p, "scale", S, "LINEAR")
    r = random.Random(77)
    for i in range(10):
        a = TAU * i / 10 + r.uniform(-0.2, 0.2)
        R1, rad, y1 = r.uniform(1.9, 2.9), r.uniform(0.13, 0.2), r.uniform(0.7, 1.6)
        p = _pivot(k, "pollen_%d" % i, (0, 0, 0), lambda kk, rad=rad: kk.sphere(rad, (0, 0, 0), "#ffd035", rough=0.8, emit=0.25))
        L, S = [], []
        for f in range(1, 12):
            t = (f - 1) / 9.0
            e = 1 - (1 - min(1, t)) ** 2.2
            L.append((f, ((0.3 + (R1 - 0.3) * e) * math.cos(a), 0.4 + y1 * e, (0.3 + (R1 - 0.3) * e) * math.sin(a) - 0.5 * t * t)))
            s = 0.0 if t >= 1 else (0.6 + 0.4 * _ease(t / 0.2)) * (1 - _ease((t - 0.55) / 0.45))
            S.append((f, (s, s, s)))
        _keys(p, "location", L, "LINEAR")
        _keys(p, "scale", S, "LINEAR")


def _mat(color, rough, emit):
    import proplib
    return proplib._m(color, rough, emit)


def _petal(k, R, col, col2):
    """큰 꽃잎 (끝이 살짝 갈라진 하트꼴, 도톰)."""
    n = 40
    O = []
    for i in range(n):
        a = TAU * i / n
        r = R * (0.78 + 0.2 * math.sin(a) - 0.2 * math.exp(-((a - math.pi / 2) / 0.3) ** 2))
        O.append((r * math.cos(a) * 0.95, r * math.sin(a) * 1.1))
    _pad(k, O, R * 0.16, col)
    k.sphere(1.0, (0, 0, -R * 0.42), col2, scale=(R * 0.2, R * 0.19, R * 0.24), rough=0.7)


def _pad(k, O, th, col, bend=0.0):
    """테두리 O 를 양면이 볼록한 도톰한 판으로 (가운데 원점, xz 면)."""
    rings = ((1.0, 0.0), (0.97, 0.45), (0.88, 0.8), (0.6, 1.0), (0.3, 1.0))
    m = len(O)
    V, F = [], []
    for sg in (1, -1):
        b0 = len(V)
        for q, w in rings:
            V += [(x * q, sg * th * w + bend * (x * q) ** 2, z * q) for x, z in O]
        V.append((0, sg * th, 0))
        for i in range(len(rings) - 1):
            F += [(b0 + i * m + j, b0 + i * m + (j + 1) % m, b0 + (i + 1) * m + (j + 1) % m, b0 + (i + 1) * m + j) for j in range(m)]
        c = b0 + (len(rings) - 1) * m
        F += [(c + j, c + (j + 1) % m, len(V) - 1) for j in range(m)]
    b1 = len(V) // 2
    F += [(j, (j + 1) % m, b1 + (j + 1) % m, b1 + j) for j in range(m)]
    return _mesh(k, V, F, col, 0.7, 0.08)


def _leaf(k, R, col, col2):
    n = 40
    O = []
    for i in range(n):
        a = TAU * i / n
        O.append((0.5 * R * math.sin(a) * (1 - 0.25 * math.cos(a)) , -R * math.cos(a)))
    _pad(k, O, R * 0.13, col)
    _tube(k, [(0, 0, -1.28 * R), (0, 0, -R * 0.9), (0, 0, -R * 0.4), (0, 0, R * 0.55)], [0.05 * R, 0.09 * R, 0.17 * R, 0.13 * R], col2, sides=14, rough=0.7)


def _maple(k, R, col, col2):
    """단풍잎: 다섯 갈래, 끝이 둥근 큰 잎."""
    tips = ((90, 1.0), (28, 0.92), (152, 0.92), (-28, 0.62), (208, 0.62))
    n = 160
    O = []
    for i in range(n):
        a = -90 + 360.0 * i / n
        r = 0.36
        for t, q in tips:
            d = abs((a - t + 180) % 360 - 180)
            r = max(r, q * (0.36 / q + (1 - 0.36 / q) * max(0.0, 1 - d / 27.0) ** 1.15))
        O.append((R * r * math.cos(math.radians(a)), R * r * math.sin(math.radians(a))))
    _pad(k, O, R * 0.13, col)
    _tube(k, [(0, 0, -0.95 * R), (0, 0, -R * 0.6), (0, 0, -R * 0.1), (0, 0, R * 0.4)], [0.06 * R, 0.09 * R, 0.16 * R, 0.13 * R], col2, sides=14, rough=0.7)


def _snow(k, R, col, col2):
    """눈송이: 굵은 가지 여섯과 둥근 끝."""
    for i in range(3):
        a = math.pi * i / 3
        c, s = math.cos(a), math.sin(a)
        _tube(k, [(-R * c, 0, -R * s), (-0.8 * R * c, 0, -0.8 * R * s), (0, 0, 0), (0.8 * R * c, 0, 0.8 * R * s), (R * c, 0, R * s)], [0.08 * R, 0.13 * R, 0.15 * R, 0.13 * R, 0.08 * R], col, sides=14, rough=0.6, emit=0.35)
    for i in range(6):
        a = TAU * i / 6
        k.sphere(0.19 * R, (0.92 * R * math.cos(a), 0, 0.92 * R * math.sin(a)), col, rough=0.6, emit=0.35)
        k.sphere(0.13 * R, (0.5 * R * math.cos(a + TAU / 12), 0, 0.5 * R * math.sin(a + TAU / 12)), col2, rough=0.6, emit=0.2)
    k.sphere(0.27 * R, (0, 0, 0), col2, rough=0.6, emit=0.25)


def ac_yearwind(k):
    """1년이 휙: 꽃잎 -> 초록 잎 -> 단풍잎 -> 눈송이 네 덩이가 화면 왼쪽(+x)에서 오른쪽(-x)으로 차례로 스쳐 감 (1->20프레임, 21부터 안 보임).
    원점 = 바닥 가운데, 지나가는 곳 x -9..9, z 0.5..9.5, y -1.6..1.6."""
    kinds = ((_petal, ("#ffb3c9", "#ff8fb0"), 0.62), (_leaf, ("#7cc242", "#4f9a2e"), 0.78), (_maple, ("#f2762e", "#c9481d"), 0.86), (_snow, ("#ffffff", "#cfe9ff"), 0.66))
    r = random.Random(8)
    for g, (fn, col, R) in enumerate(kinds):
        for i in range(6):
            rad = R * r.uniform(1.1, 1.5)
            z0 = 2.4 + 5.6 * ((i * 0.618 + 0.15 * g) % 1.0)
            y0, dx, sp = 0.36 * (i - 2.5), r.uniform(-1.9, 1.9), r.uniform(50, 110) * r.choice((-1, 1))
            a0, tl = r.uniform(0, 360), r.uniform(-35, 35)
            p = _pivot(k, "year%d_%d" % (g, i), (0, 0, 0), lambda kk, fn=fn, rad=rad, col=col: fn(kk, rad, *col))
            f0 = 1 + 4 * g
            L, S, Q = [], [], []
            for f in range(1, 22):
                t = (f - f0) / 7.0
                c = min(1.0, max(0.0, t))
                L.append((f, (8.6 + dx * 0.4 - 17.2 * c + dx * math.sin(math.pi * c), y0, z0 + 0.8 * math.sin(math.pi * c * 1.2 + i))))
                s = 0.0 if t <= 0 or t >= 1 else _ease(min(1.0, t / 0.22, (1 - t) / 0.22))
                S.append((f, (s, s, s)))
                Q.append((f, (tl, a0 + sp * c, tl * 0.6)))
            _keys(p, "location", L, "LINEAR")
            _keys(p, "scale", S, "LINEAR")
            _keys(p, "rotation_euler", Q, "LINEAR", deg=True)


# ================================================================== 공책·휴지·시험지·숙제
NOTE, NOTE_DK = "#5f8f5a", "#456f45"


def ac_note(k):
    """낡은 초록 공책, 닫힘 (손 소품, 1.3 x 1.7, 아래를 쥠, 표지 +y)."""
    W, H, cz = 1.3, 1.7, 0.88
    _plate(k, W - 0.1, H - 0.12, 0.2, PAPER_OLD, cx=-0.02, y=0.0, cz=cz, r=0.05, rough=0.9)
    for s in (-1, 1):
        _plate(k, W, H, 0.07, NOTE, y=s * 0.135, cz=cz, r=0.1, rough=0.85)                                 # 겉면 0.17
    k.box((0.2, 0.4, H - 0.01), (W / 2 - 0.02, 0, cz), NOTE_DK, rough=0.85, bevel=0.06)                        # 책등 (화면 왼쪽)
    _plate(k, 0.78, 0.44, 0.06, PAPER_OLD, cx=-0.08, y=0.19, cz=cz + 0.34, r=0.08, rough=0.9)                   # 이름표 앞면 0.22
    _paw(k, 0.16, NOTE_DK, 0.165, 0.05, cx=-0.08, cz=cz - 0.34)


def ac_note_open(k):
    """펼친 초록 공책 (손 소품, 폭 2.5, 높이 1.7, 아래를 쥠). 안쪽 면 +y, 겉표지 -y."""
    W, H, cz = 1.2, 1.7, 0.88
    for s in (-1, 1):
        def side(kk, s=s):
            _plate(kk, W, H, 0.07, NOTE, cx=s * W / 2, y=-0.08, cz=0, r=0.1, rough=0.85)
            _plate(kk, W - 0.1, H - 0.14, 0.14, PAPER_OLD, cx=s * (W / 2 - 0.02), y=0.03, cz=0, r=0.05, rough=0.9)             # 앞면 0.10
            for i in range(4):                                                                 # 굵은 글줄 (글씨는 아님)
                w = (0.82, 0.82, 0.82, 0.5)[i]
                _plate(kk, w, 0.085, 0.06, "#b99a6a", cx=s * 0.6 + (0.82 - w) / 2, y=0.115, cz=0.48 - 0.3 * i, r=0.04, rough=0.9)      # 앞면 0.145
        _pivot(k, "note_side", (0, 0, cz), side, rot=(0, 0, s * 16))
    k.box((0.2, 0.12, H - 0.02), (0, -0.1, cz), NOTE_DK, rough=0.85, bevel=0.04)


def ac_note_big(k):
    """공책 마지막 장 클로즈업 판 (폭 9, 높이 6, 원점 = 아래 가운데, 세워서 +y 를 봄): 누런 종이 가운데 큰 강아지 발자국."""
    _plate(k, 9.0, 6.0, 0.24, NOTE, y=-0.1, cz=3.0, r=0.4, rough=0.85)                                    # 초록 표지 테 (앞면 0.02)
    _sheet(k, 8.5, 5.5, 0.035, 0.2, PAPER_EDGE, 3.0, 2, y=0.0)                                            # 앞면 0.10
    _sheet(k, 8.5, 5.5, 0.035, 0.2, PAPER_OLD, 3.0, 5, y=0.06, inset=0.13)                                 # 앞면 0.16
    _pivot(k, "big_paw", (0, 0.15, 3.0), lambda kk: _paw(kk, 1.42, "#5b4032", 0.0, 0.1, rough=0.9), rot=(0, -7, 0))


def ac_tissue(k):
    """휴지 한 장 (손 소품, 폭 1.3, 높이 1.3, 아래를 쥠): 쥔 곳이 모이고 위가 부드럽게 물결지는 네모 휴지, 한쪽 귀가 앞으로 접힘."""
    n, m = 48, 32
    V, F = [], []
    for i in range(m + 1):
        q = i / m
        for j in range(n + 1):
            u = -1 + 2 * j / n
            g = 0.2 + 0.45 * _ease(min(1.0, q / 0.62))                                         # 폭 (반)
            x = g * u * (1 - 0.05 * max(0.0, q - 0.9) * 10 * abs(u) ** 6)
            z = 0.02 + 1.2 * q - 0.05 * abs(u) ** 5 * q
            y = (0.13 - 0.05 * q) * math.sin(u * 5.2 + 0.5) + 0.12 * q * q * math.sin(u * 2.1 - 0.6)
            c = max(0.0, (u + q) - 1.42)                                                       # 접힌 귀 (화면 왼쪽 위)
            x, z, y = x - 0.42 * c, z - 0.62 * c, y + 0.75 * c * min(1.0, c * 4)
            V.append((x, y, z))
    w = n + 1
    F = [(i * w + j, i * w + j + 1, (i + 1) * w + j + 1, (i + 1) * w + j) for i in range(m) for j in range(n)]
    ob = _mesh(k, V, F, "#f4f6fb", 0.95)
    md = ob.modifiers.new("solid", "SOLIDIFY")
    md.thickness, md.offset = 0.05, 0.0


def ac_test(k):
    """큰 시험지 (폭 4, 높이 5.2, 원점 = 아래 가운데, 세워서 +y): 큰 글씨 "시험" 과 굵은 문제 줄."""
    _sheet(k, 4.0, 5.2, 0.012, 0.18, PAPER, 2.6, 3)                                                    # 앞면 0.09
    _frame(k, 3.6, 4.8, 0.12, 0.1, "#6f8fd0", 2.6, 0.09, 0.2)                                            # 앞면 0.14
    _txt(k, "시험", (0, 0.12, 3.75), 1.45, "#2f4b8f", extrude=0.04)
    for i in range(3):
        z = 2.35 - 0.72 * i
        k.cyl(0.2, 0.12, (1.22, 0.1, z), "#ff8a5c", rot=(90, 0, 0), sides=36, rough=0.6, bevel=0.03)                # 문제 번호 자리
        w = (1.9, 2.1, 1.5)[i]
        _plate(k, w, 0.2, 0.1, "#c6cede", cx=0.82 - w / 2, y=0.09, cz=z, r=0.1, rough=0.8)


def ac_homework(k):
    """숙제 공책 더미 (폭 2.9, 높이 2.4): 삐뚤빼뚤 쌓인 공책과 책. 가운데 책 앞면에 "숙제"."""
    r = random.Random(4)
    z = 0.0
    items = (("#4f86c6", 0.36), ("#f08a4b", 0.3), ("#6bb35a", 0.62), ("#e2607a", 0.3), ("#f3c33c", 0.34), ("#8a6fc8", 0.26))
    for i, (c, h) in enumerate(items):
        w, d = 2.6 * r.uniform(0.92, 1.04), 1.9 * r.uniform(0.94, 1.04)
        yaw = (4, -9, 0, 11, -6, 14)[i]

        def book(kk, w=w, d=d, h=h, c=c, i=i):
            g = 0.075
            kk.box((w - 0.14, d - 0.16, h - 0.08), (0, -0.02, h / 2), PAPER, rough=0.9, bevel=0.02)
            for s in (0, 1):
                kk.box((w, d, g), (0, 0, g / 2 if s == 0 else h - g / 2), c, rough=0.7, bevel=0.022)
            kk.box((w - 0.1, 0.16, h - 0.08), (0, d / 2 - 0.02, h / 2), c, rough=0.7, bevel=0.04)                     # 책등 (+y), 앞면 d/2 + 0.06
            if i == 2:
                _plate(kk, 1.36, h - 0.18, 0.08, CREAM, y=d / 2 + 0.065, cz=h / 2, r=0.1, rough=0.8)                      # 앞면 d/2 + 0.105
                _txt(kk, "숙제", (0, d / 2 + 0.12, h / 2), 0.4, INK, extrude=0.025)
        _pivot(k, "book%d" % i, (r.uniform(-0.12, 0.12), r.uniform(-0.08, 0.08), z), book, rot=(0, 0, yaw))
        z += h + 0.012
    _tube(k, [(-0.7, 0.35, z + 0.1), (-0.62, 0.36, z + 0.1), (0.42, 0.5, z + 0.1), (0.62, 0.527, z + 0.1), (0.72, 0.54, z + 0.1)], [0.09, 0.095, 0.095, 0.06, 0.015], "#ffb02e", sides=16, rough=0.5)     # 위에 놓인 연필


# ------------------------------------------------------------------ 목록
NAMES = ("ac_dog_sit ac_dog_run ac_dog_happy ac_dog_lick ac_dog_held ac_leash ac_bed_empty ac_calendar ac_calendar_flip "
         "ac_age13 ac_age14 ac_age15 ac_age16 ac_age20 ac_age30 ac_age38 ac_age_roll ac_count1 ac_count2 ac_count3 ac_achoo ac_yearwind "
         "ac_note ac_note_open ac_note_big ac_tissue ac_test ac_homework").split()
_NOSHADOW = {n for n in NAMES if n.startswith(("ac_age", "ac_count", "ac_achoo", "ac_yearwind"))}                    # 떠 있는 판·바람은 그림자를 안 만듦


def _build(name):
    fn = G._clean(globals()[name])

    def b(k):
        fn(k)
        if name in _NOSHADOW:
            for o in k.root.children_recursive:
                o.visible_shadow = False
    b.__doc__ = fn.__doc__
    return b


BUILDERS = {n: _build(n) for n in NAMES}

_PN = dict(size=(6.0, 0.9, 3.3))
SIZES = {
    "ac_dog_sit": dict(size=(1.4, 1.6, 1.95)), "ac_dog_run": dict(size=(1.4, 2.3, 1.95)), "ac_dog_happy": dict(size=(1.4, 1.5, 2.6)), "ac_dog_lick": dict(size=(2.4, 1.8, 1.9)),
    "ac_dog_held": dict(size=(1.1, 1.2, 1.5)), "ac_leash": dict(size=(2.4, 0.9, 3.4)), "ac_bed_empty": dict(size=(3.2, 2.5, 0.95)),
    "ac_calendar": dict(size=(4.0, 0.6, 4.6)), "ac_calendar_flip": dict(size=(4.0, 3.0, 6.5)),
    "ac_achoo": dict(size=(5.4, 2.4, 5.4)), "ac_yearwind": dict(size=(18.0, 3.2, 9.5)), "ac_note_big": dict(size=(9.0, 0.6, 6.0)),
    "ac_note": dict(size=(1.4, 0.45, 1.75), hand=True), "ac_note_open": dict(size=(2.4, 0.6, 1.75), hand=True), "ac_tissue": dict(size=(1.3, 0.6, 1.25), hand=True),
    "ac_test": dict(size=(4.0, 0.4, 5.2)), "ac_homework": dict(size=(2.9, 2.4, 2.4)),
}
SIZES.update({n: dict(_PN) for n in NAMES if n.startswith(("ac_age", "ac_count"))})
