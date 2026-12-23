# -*- coding: utf-8 -*-
"""30편 "드래곤을 중고로 샀어요" 소품. 전부 직접 모델링 (2026-12, 상업용 OK).
완전 오리지널: 실제 게임·애니·영화·상표의 인물, 로고, 디자인을 닮지 않은 창작 소품.
글꼴: 검은고딕(Black Han Sans, OFL), 손글씨는 획을 직접 그림.

yg_props.py 와 같은 방식: kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (ud_props_install.py).
바닥 z = 0, 앞 = +y (카메라 쪽), 캐릭터 키 약 5. 앞에서 보면 +x 가 화면 왼쪽.
키프레임은 장면 첫 프레임 = 1 기준. 늦추려면 props 의 delay 또는 shift_keys(root, n).

반짝임(z-fighting) 방지: 같은 방향 면은 0.04 이상 띄움. 반투명 재질·가는 선 없음. 사라짐은 크기 0.
"""
import math
import os
import random

import dr_props as D
import game_props as G
import gp_props as P
import tw_props as T
import yg_props as Y

_tube, _plate, _prism, _round_rect, _lathe, _mesh = G._tube, G._plate, G._prism, G._round_rect, G._lathe, G._mesh
_keys, _pivot = T._keys, T._pivot
_cyc, _sin = D._cyc, D._sin
_ease, _sheet, _spark_shape = P._ease, P._sheet, P._spark_shape
_curve, _stube, _ring, _blob, _crisp, _bevel = Y._curve, Y._stube, Y._ring, Y._blob, Y._crisp, Y._bevel
_rgb, _ramp, _paint, _polar, _leaf3, _twinkle, _flame = Y._rgb, Y._ramp, Y._paint, Y._polar, Y._leaf3, Y._twinkle, Y._flame
shift_keys = T.shift_keys
TAU = 2 * math.pi

# ------------------------------------------------------------------ 색
WHITE, CREAM = "#ffffff", "#fff0d2"
WOOD, WOOD_LT, WOOD_DK, HOLE = "#b87f49", "#cf9a60", "#85552f", "#35231a"
RIB, RIB_DK = "#35b0b0", "#238c8f"
CHEST, CHEST_DK, CHEST_LT = "#6e4230", "#4c2c21", "#8a5640"
GOLD, GOLD_HI, GOLD_DK = "#f5bd3c", "#ffe08a", "#c98d22"
MINT, MINT_DK = "#86d3bd", "#5cb39c"
PINK, PINK_DK, PINK_LT = "#f59ab5", "#d9608a", "#ffc4d3"
PAPER, PAPER_EDGE, INK = "#f6e6bf", "#cfa972", "#4a3328"
RED, YEL = "#e3342f", "#ffd23c"


# ------------------------------------------------------------------ 도우미
def _glyph(k, ch, loc, size, color, font, ext, off, rot, sx=1.0):
    """글자 하나 (면 = +y 쪽, loc = 가운데, 두께 ext*2). off = 획을 굵게."""
    import bpy
    import proplib
    import sets as S
    cu = bpy.data.curves.new("ud_ch", "FONT")
    cu.body, cu.size, cu.extrude, cu.offset = ch, size, ext, off
    cu.align_x, cu.align_y, cu.resolution_u = "CENTER", "CENTER", 5
    cu.font = bpy.data.fonts.load(os.path.join(S.ROOT, "assets", "fonts", font), check_existing=True)
    ob = bpy.data.objects.new("ud_ch", cu)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent, ob.location = k.root, loc
    ob.rotation_euler = (math.radians(90), math.radians(rot), math.radians(180))
    ob.scale = (sx, 1, 1)
    cu.materials.append(proplib._m(color, 0.8, 0.0))
    return ob


BLK = "BlackHanSans-Regular.ttf"

# 획으로 직접 그린 손글씨 자모 (0..1 칸, 오른쪽·위가 +)
_JAMO = {
    "ㄱ": [[(0, 1), (1, 1), (0.8, 0)]], "ㄴ": [[(0, 1), (0, 0), (1, 0)]], "ㄷ": [[(0, 1), (1, 1)], [(0, 1), (0, 0), (1, 0)]], "ㄹ": [[(0, 1), (1, 1), (1, 0.5), (0, 0.5), (0, 0), (1, 0)]],
    "ㅁ": [[(0, 1), (0, 0), (1, 0)], [(0, 1), (1, 1), (1, 0)]], "ㅂ": [[(0, 1), (0, 0), (1, 0), (1, 1)], [(0, 0.52), (1, 0.52)]], "ㅅ": [[(0.5, 1), (0.4, 0.55), (0, 0)], [(0.45, 0.6), (1, 0)]],
    "ㅈ": [[(0, 1), (1, 1)], [(0.55, 1), (0.42, 0.5), (0, 0)], [(0.48, 0.55), (1, 0)]], "ㅍ": [[(0, 1), (1, 1)], [(0.3, 1), (0.34, 0)], [(0.72, 1), (0.68, 0)], [(0, 0), (1, 0)]],
    "ㅇ": "O", "ㅎ": [[(0.25, 1.04), (0.75, 1.04)], [(0, 0.76), (1, 0.76)], "o"],
    "ㅏ": [[(0.2, 1), (0.2, 0)], [(0.2, 0.52), (1, 0.52)]], "ㅓ": [[(0.8, 1), (0.8, 0)], [(0, 0.52), (0.8, 0.52)]], "ㅕ": [[(0.8, 1), (0.8, 0)], [(0, 0.68), (0.8, 0.68)], [(0, 0.36), (0.8, 0.36)]],
    "ㅐ": [[(0, 0.96), (0, 0.04)], [(1, 1), (1, 0)], [(0, 0.5), (1, 0.5)]], "ㅣ": [[(0.5, 1), (0.5, 0)]], "ㅡ": [[(0, 0.5), (1, 0.5)]], "ㅗ": [[(0.5, 1), (0.5, 0)], [(0, 0), (1, 0)]], "ㅜ": [[(0, 1), (1, 1)], [(0.5, 1), (0.5, 0)]],
}
_SYL = {                                                                                       # 글자: [(자모, x0, y0, x1, y1)]
    "드": [("ㄷ", 0.2, 0.42, 0.8, 0.9), ("ㅡ", 0.04, 0.1, 0.96, 0.22)], "래": [("ㄹ", 0.04, 0.18, 0.46, 0.84), ("ㅐ", 0.66, 0.04, 0.94, 0.96)],
    "곤": [("ㄱ", 0.22, 0.66, 0.76, 0.94), ("ㅗ", 0.06, 0.42, 0.94, 0.62), ("ㄴ", 0.22, 0.05, 0.82, 0.26)], "팝": [("ㅍ", 0.04, 0.52, 0.56, 0.92), ("ㅏ", 0.66, 0.44, 0.98, 0.98), ("ㅂ", 0.24, 0.02, 0.8, 0.33)],
    "니": [("ㄴ", 0.08, 0.24, 0.58, 0.8), ("ㅣ", 0.68, 0.04, 0.96, 0.96)], "다": [("ㄷ", 0.05, 0.24, 0.52, 0.78), ("ㅏ", 0.62, 0.04, 1.0, 0.96)],
    "거": [("ㄱ", 0.04, 0.2, 0.5, 0.8), ("ㅓ", 0.56, 0.04, 0.94, 0.96)], "의": [("ㅇ", 0.12, 0.44, 0.58, 0.9), ("ㅡ", 0.02, 0.14, 0.68, 0.3), ("ㅣ", 0.72, 0.04, 1.0, 0.96)],
    "새": [("ㅅ", 0.02, 0.18, 0.5, 0.82), ("ㅐ", 0.66, 0.04, 0.94, 0.96)], "것": [("ㄱ", 0.06, 0.5, 0.48, 0.9), ("ㅓ", 0.54, 0.42, 0.94, 0.98), ("ㅅ", 0.24, 0.0, 0.84, 0.36)],
    "불": [("ㅂ", 0.24, 0.7, 0.76, 1.0), ("ㅜ", 0.04, 0.35, 0.96, 0.55), ("ㄹ", 0.24, -0.04, 0.78, 0.24)], "잘": [("ㅈ", 0.04, 0.5, 0.54, 0.92), ("ㅏ", 0.66, 0.44, 0.98, 0.98), ("ㄹ", 0.24, 0.0, 0.8, 0.34)],
    "나": [("ㄴ", 0.05, 0.24, 0.54, 0.8), ("ㅏ", 0.62, 0.04, 1.0, 0.96)], "옴": [("ㅇ", 0.3, 0.66, 0.7, 0.98), ("ㅗ", 0.06, 0.42, 0.94, 0.6), ("ㅁ", 0.26, 0.0, 0.76, 0.27)],
    "환": [("ㅎ", 0.08, 0.5, 0.56, 0.96), ("ㅗ", 0.02, 0.3, 0.62, 0.42), ("ㅏ", 0.7, 0.28, 1.0, 0.98), ("ㄴ", 0.2, 0.0, 0.84, 0.18)], "안": [("ㅇ", 0.06, 0.46, 0.52, 0.92), ("ㅏ", 0.66, 0.34, 0.98, 0.98), ("ㄴ", 0.22, 0.03, 0.84, 0.28)],
    "됨": [("ㄷ", 0.1, 0.64, 0.54, 0.94), ("ㅗ", 0.02, 0.4, 0.62, 0.55), ("ㅣ", 0.68, 0.38, 0.98, 0.98), ("ㅁ", 0.26, 0.0, 0.82, 0.27)],
    "평": [("ㅍ", 0.02, 0.5, 0.5, 0.9), ("ㅕ", 0.54, 0.42, 0.96, 0.98), ("ㅇ", 0.28, 0.0, 0.76, 0.36)], "생": [("ㅅ", 0.02, 0.48, 0.48, 0.94), ("ㅐ", 0.62, 0.42, 0.9, 0.98), ("ㅇ", 0.28, 0.0, 0.76, 0.36)],
}


def _soft(P, it=2, q=0.16):
    """꺾은선의 모서리를 손으로 쓴 듯 둥글게 하고 촘촘히 나눔."""
    for _ in range(it):
        O = [P[0]]
        for a, b in zip(P, P[1:]):
            O += [(a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q), (a[0] + (b[0] - a[0]) * (1 - q), a[1] + (b[1] - a[1]) * (1 - q))]
        P = O + [P[-1]]
    O = [P[0]]
    for a, b in zip(P, P[1:]):
        m = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 0.05))
        O += [(a[0] + (b[0] - a[0]) * i / m, a[1] + (b[1] - a[1]) * i / m) for i in range(1, m + 1)]
    return O


def _hand(k, body, cx, cz, y, size, color, w=0.13, gap=0.12, space=0.42, seed=1, wob=1.0):
    """삐뚤삐뚤한 손글씨 한 줄 (cx, cz = 줄 가운데, y = 종이 앞면, size = 글자 높이, w = 획 굵기 비율)."""
    r = random.Random(seed)
    W = [space if c == " " else (0.22 if c == "." else 0.92) for c in body]
    x = cx + (sum(W) + gap * (len(body) - 1)) * size / 2                                                   # 앞에서 보면 왼쪽 = +x
    n = 0
    for c, wd in zip(body, W):
        a = math.radians(wob * r.uniform(-7, 7))
        dz, s, sh = wob * r.uniform(-0.05, 0.05) * size, size * (1 + wob * r.uniform(-0.06, 0.05)), wob * r.uniform(-0.05, 0.05)

        def at(u, v):
            u, v = (u - 0.5) * s * 0.92 + sh * (v - 0.5) * s, (v - 0.5) * s
            return x - wd * size / 2 - (u * math.cos(a) - v * math.sin(a)), cz + dz + u * math.sin(a) + v * math.cos(a)
        if c == ".":
            q = x - wd * size / 2
            _prism(k, _oval(q, cz - 0.42 * size, 0.12 * size, 0.12 * size, 28), 0.08, color, "xz", y + 0.02, rough=0.9)
        for J, x0, y0, x1, y1 in _SYL.get(c, ()):
            for S in _JAMO[J]:
                n += 1
                closed = S in ("O", "o")
                if closed:
                    vv = 0.29 if S == "o" else 0.5
                    P_ = [(0.5 + (0.36 if S == "o" else 0.5) * math.cos(TAU * i / 32), vv + vv * math.sin(TAU * i / 32)) for i in range(32)]
                else:
                    e = 0.045                                                                 # 획마다 조금씩 흔들림
                    P_ = _soft([(p[0] + r.uniform(-e, e) * wob, p[1] + r.uniform(-e, e) * wob) for p in S])
                _ribbon(k, [at(x0 + (x1 - x0) * p[0], y0 + (y1 - y0) * p[1]) for p in P_], w * s, color, y - 0.02 + 0.003 * (n % 7), 0.08, closed, seed + n, 0.05)
        x -= (wd + gap) * size


def _ribbon(k, pts, w, color, y, th=0.08, closed=False, seed=1, wob=0.12, rough=0.9, taper=True):
    """정면을 보는 납작한 굵은 선 (크레파스 획). pts = [(x, z)], y = 뒷면 자리, 앞면 = y + th."""
    r = random.Random(seed)
    n = len(pts)
    V = []
    for i, (x, z) in enumerate(pts):
        a = pts[(i - 1) % n] if closed or i else pts[0]
        b = pts[(i + 1) % n] if closed or i < n - 1 else pts[-1]
        dx, dz = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dz) or 1.0
        q = w / 2 * (1 + r.uniform(-wob, wob))
        if not closed and taper:
            q *= 0.35 + 0.65 * _ease(min(1.0, min(i, n - 1 - i) / 2.0))
        nx, nz = -dz / L * q, dx / L * q
        V += [(x + nx, y, z + nz), (x - nx, y, z - nz), (x - nx, y + th, z - nz), (x + nx, y + th, z + nz)]
    F = []
    for i in range(n if closed else n - 1):
        a, b = 4 * i, 4 * ((i + 1) % n)
        F += [(a + j, a + (j + 1) % 4, b + (j + 1) % 4, b + j) for j in range(4)]
    if not closed:
        F += [(0, 1, 2, 3), (4 * n - 4, 4 * n - 3, 4 * n - 2, 4 * n - 1)]
    return _mesh(k, V, F, color, rough, 0.0, smooth=False)


def _oval(cx, cz, rx, rz, n=40, wob=0.0, seed=1, rot=0.0):
    r = random.Random(seed)
    p = [r.uniform(0, TAU) for _ in range(3)]
    O = []
    c_, s_ = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    for i in range(n):
        a = TAU * i / n
        q = 1 + wob * (math.sin(3 * a + p[0]) + 0.7 * math.sin(5 * a + p[1]) + 0.5 * math.sin(7 * a + p[2]))
        x, z = rx * q * math.cos(a), rz * q * math.sin(a)
        O.append((cx + x * c_ - z * s_, cz + x * s_ + z * c_))
    return O


# ================================================================== 큰 상자
BW, BD, BH, BZ = 6.0, 5.0, 4.6, 2.0                      # 폭, 깊이, 높이, 뚜껑이 갈라지는 높이


def _wall(k, z0, z1, cols, seed):
    """네 벽 (안쪽 판 + 널빤지 두 줄 + 모서리 기둥). z0..z1."""
    h = z1 - z0
    r = random.Random(seed)
    for s in (1, -1):
        k.box((BW - 0.3, 0.14, h - 0.08), (0, s * 2.28, z0 + h / 2), WOOD_DK, rough=0.8, bevel=0.0)
        k.box((0.14, BD - 0.5, h - 0.08), (s * 2.78, 0, z0 + h / 2), WOOD_DK, rough=0.8, bevel=0.0)
        for i in range(2):
            z, c = z0 + h * (i + 0.5) / 2, cols[r.randrange(len(cols))]
            k.box((BW - 0.5, 0.2, h / 2 - 0.1), (0, s * 2.4, z), c, rough=0.75, bevel=0.05)
            k.box((0.2, BD - 0.5, h / 2 - 0.1), (s * 2.9, 0, z), c, rough=0.75, bevel=0.05)
        for q in (1, -1):
            k.box((0.52, 0.52, h), (s * 2.84, q * 2.34, z0 + h / 2), WOOD_DK, rough=0.75, bevel=0.07)


def _airhole(k, loc, side=False, r=0.25):
    rot = (0, 90, 0) if side else (90, 0, 0)
    k.cyl(r, 0.1, loc, HOLE, rot=rot, sides=32, rough=0.9, bevel=0.0)
    k.torus(r + 0.03, 0.075, loc, WOOD_DK, rot=rot, seg=40, ring=12, rough=0.7)


def _bow(k, s=1.0, col=RIB, dk=RIB_DK):
    """통통한 리본 (원점 = 매듭, +y 를 봄, 폭 약 2.6 s)."""
    for q in (1, -1):
        _stube(k, [(0, 0, 0), (q * 0.45 * s, 0.1 * s, 0.32 * s), (q * 1.05 * s, 0.14 * s, 0.42 * s), (q * 1.3 * s, 0.12 * s, 0.08 * s), (q * 1.0 * s, 0.14 * s, -0.22 * s), (q * 0.42 * s, 0.1 * s, -0.12 * s), (0, 0, 0)],
               [0.12 * s, 0.17 * s, 0.2 * s, 0.2 * s, 0.2 * s, 0.17 * s, 0.12 * s], col, sides=16, rough=0.6)
        k.sphere(1.0, (q * 0.8 * s, 0.02 * s, 0.1 * s), dk, scale=(0.46 * s, 0.08 * s, 0.26 * s), rough=0.7)
        _stube(k, [(0, 0, 0), (q * 0.3 * s, 0.08 * s, -0.45 * s), (q * 0.62 * s, 0.06 * s, -0.95 * s)], [0.12 * s, 0.17 * s, 0.2 * s], col, sides=16, rough=0.6)
    k.sphere(1.0, (0, 0.1 * s, 0.02 * s), col, scale=(0.27 * s, 0.24 * s, 0.27 * s), rough=0.55)


def _box_body(k):
    k.box((BW - 0.4, BD - 0.4, 0.2), (0, 0, 0.14), WOOD_DK, rough=0.8, bevel=0.0)                  # 바닥 윗면 0.24
    for x in (-1.98, -0.66, 0.66, 1.98):
        k.box((1.27, BD - 0.75, 0.1), (x, 0, 0.26), WOOD, rough=0.8, bevel=0.03)                  # 바닥 널 윗면 0.31
    _wall(k, 0.0, BZ, (WOOD, WOOD_LT), 3)
    for s in (1, -1):
        for x in (0.95, 1.6, 2.25):
            _airhole(k, (s * x, 2.5, 1.0 + (0.28 if x == 1.6 else -0.12)))
        for y in (-1.5, 1.5):
            _airhole(k, (s * 3.0, y, 1.0), True)
    k.box((0.72, 0.1, 1.94), (0, 2.51, 0.99), RIB, rough=0.65, bevel=0.03)
    k.box((0.72, 0.1, 1.94), (0, -2.51, 0.99), RIB, rough=0.65, bevel=0.03)
    for s in (1, -1):
        k.box((0.1, 0.72, 1.94), (s * 3.01, 0, 0.99), RIB, rough=0.65, bevel=0.03)


LID_AT, LID_OPEN = (0.0, -2.62, BZ + 0.03), 101.0


def _box_lid(k):
    """뚜껑 (닫힌 자리 좌표로 만든 뒤 경첩으로 옮김)."""
    def b(kk):
        _wall(kk, BZ + 0.04, 4.22, (WOOD_LT, WOOD), 8)
        for i in range(4):
            kk.box((BW + 0.34, 1.29, 0.34), (0, -2.01 + 1.34 * i, 4.4), (WOOD_LT, WOOD, WOOD_LT, WOOD)[i], rough=0.75, bevel=0.06)      # 윗면 4.57
        kk.box((BW - 0.5, BD - 0.5, 0.12), (0, 0, 4.2), WOOD_DK, rough=0.8, bevel=0.0)
        for s in (1, -1):
            kk.box((0.72, 0.1, 2.1), (0, s * 2.51, 3.12), RIB, rough=0.65, bevel=0.03)
            kk.box((0.1, 0.72, 2.1), (s * 3.01, 0, 3.12), RIB, rough=0.65, bevel=0.03)
            kk.box((0.72, 0.1, 0.42), (0, s * 2.71, 4.41), RIB, rough=0.65, bevel=0.03)
            kk.box((0.1, 0.72, 0.42), (s * 3.2, 0, 4.41), RIB, rough=0.65, bevel=0.03)
        kk.box((0.72, 5.5, 0.1), (0, 0, 4.58), RIB, rough=0.65, bevel=0.03)
        kk.box((6.48, 0.72, 0.1), (0, 0, 4.63), RIB, rough=0.65, bevel=0.03)
        _pivot(kk, "bow", (0, 2.72, 3.62), lambda q: _bow(q, 1.0))
    return _pivot(k, "lid", LID_AT, lambda kk: _pivot(kk, "lid_in", tuple(-c for c in LID_AT), b))


def ud_box(k):
    """닫힌 큰 나무 상자 (폭 6 깊이 5 높이 4.6, 숨구멍, 청록 리본 끈)."""
    _box_body(k)
    _box_lid(k)


def ud_box_open(k):
    """뚜껑이 뒤로 젖혀진 빈 상자 (앞벽 높이 2.0, 안쪽 폭 5.4 깊이 4.4, 바닥 윗면 z 0.31)."""
    _box_body(k)
    _box_lid(k).rotation_euler = (math.radians(LID_OPEN), 0, 0)


def ud_box_lid(k):
    """닫힌 상자의 뚜껑이 열림 (1->16, 뒤로 멈춤. 끝 = ud_box_open)."""
    _box_body(k)
    p = _box_lid(k)
    K = []
    for f in range(1, 17):
        t = (f - 1) / 15.0
        a = 5.0 * math.sin(math.pi * min(1.0, t / 0.22)) * (t < 0.22)                                 # 들썩
        u = min(1.0, max(0.0, (t - 0.2) / 0.62))
        e = _ease(u) * LID_OPEN
        b = 5.0 * math.sin(math.pi * min(1.0, max(0.0, (t - 0.82) / 0.18)))                              # 젖혀지고 살짝 튕김
        K.append((f, (a + e - b, 0, 0)))
    _keys(p, "rotation_euler", K, "LINEAR", deg=True)


# ================================================================== 상자 속 물건
def _hat(k, s=1.0, col=CHEST, band=CHEST_DK):
    """밤색 중절모 (챙 지름 약 2.7 s, 높이 1.15 s, 원점 = 바닥)."""
    n = 72

    def loft(rows, color):
        V, F = [], []
        for f in rows:
            V += [f(TAU * i / n) for i in range(n)]
        for j in range(len(rows) - 1):
            F += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
        F += [tuple(range(n)), tuple(range((len(rows) - 1) * n, len(rows) * n))]
        return _mesh(k, [tuple(c * s for c in v) for v in V], F, color, 0.85)

    def brim(R, dz):
        return lambda a: (R * math.cos(a), R * 1.12 * math.sin(a), 0.14 + dz + (0.13 * math.cos(2 * a) - 0.02) * (R / 1.3) ** 2)
    _crisp(loft([brim(0.7, -0.05), brim(1.0, -0.06), brim(1.24, -0.055), brim(1.31, 0.0), brim(1.24, 0.055), brim(1.0, 0.05), brim(0.7, 0.06)], col), 60)

    def crown(R, z, d=0.0):
        def f(a):
            x, y = R * math.cos(a), R * 1.14 * math.sin(a)
            x *= 1 - 0.26 * d * max(0.0, math.sin(a)) ** 2                                              # 앞쪽을 살짝 꼬집음
            return x, y, z + d * 0.06 * math.sin(a)
        return f
    ob = loft([crown(0.8, 0.12), crown(0.79, 0.3), crown(0.75, 0.62, 0.5), crown(0.69, 0.92, 0.9), crown(0.6, 1.06, 1), crown(0.46, 1.1, 1), crown(0.3, 1.0, 1), crown(0.12, 0.9, 1)], col)
    _ring(k, [(0.79 * s, 0.2 * s), (0.855 * s, 0.2 * s), (0.845 * s, 0.46 * s), (0.75 * s, 0.46 * s)], band, sides=72, rough=0.6).scale = (1, 1.13, 1)
    return ob


def _coin(k, r=0.3, col=GOLD, dk=GOLD_DK):
    """도톰한 금화 (원점 = 가운데, 눕힌 채)."""
    _crisp(_lathe(k, [(0, -0.2 * r), (0.9 * r, -0.2 * r), (r, -0.12 * r), (r, 0.12 * r), (0.9 * r, 0.2 * r), (0.76 * r, 0.2 * r), (0.7 * r, 0.1 * r), (0, 0.1 * r)], col, sides=36, rough=0.3), 40)
    k.sphere(1.0, (0, 0, 0.1 * r), col, scale=(0.36 * r, 0.36 * r, 0.16 * r), rough=0.3)


def _piggy(k, s=1.0, coin=True):
    """민트색 돼지 저금통 (길이 1.9 s, 폭 1.4 s, 높이 1.5 s, +y 를 봄, 원점 = 바닥)."""
    _blob(k, [(0, -0.05 * s, 0.78 * s, 0.68 * s, 0.82 * s, 0.6 * s), (0, 0.45 * s, 0.86 * s, 0.5 * s, 0.46 * s, 0.46 * s)] + [(x * s, y * s, 0.2 * s, 0.19 * s, 0.19 * s, 0.22 * s) for x in (0.36, -0.36) for y in (0.42, -0.48)], MINT, voxel=0.05 * s, smooth=4, rough=0.3)
    k.cyl(0.25 * s, 0.24 * s, (0, 0.93 * s, 0.84 * s), CREAM, rot=(90, 0, 0), sides=36, rough=0.4, bevel=0.05 * s)
    for q in (1, -1):
        k.sphere(1.0, (q * 0.095 * s, 1.05 * s, 0.85 * s), "#4b8f7e", scale=(0.045 * s, 0.03 * s, 0.075 * s), rough=0.5)
        k.sphere(1.0, (q * 0.27 * s, 0.82 * s, 1.08 * s), "#2b2230", scale=(0.075 * s, 0.05 * s, 0.09 * s), rough=0.25)
        k.sphere(1.0, (q * 0.42 * s, 0.76 * s, 0.86 * s), PINK_LT, scale=(0.1 * s, 0.06 * s, 0.07 * s), rough=0.6)
        _pivot(k, "ear", (q * 0.34 * s, 0.42 * s, 1.22 * s), lambda kk: kk.sphere(1.0, (0, 0, 0.12 * s), MINT_DK, scale=(0.15 * s, 0.08 * s, 0.22 * s), rough=0.35), rot=(-14, q * 30, 0))
    k.box((0.21 * s, 0.68 * s, 0.1 * s), (0, -0.18 * s, 1.37 * s), "#3c6b5e", rough=0.8, bevel=0.03 * s)
    if coin:
        _pivot(k, "coin", (0, -0.18 * s, 1.52 * s), lambda kk: _coin(kk, 0.3 * s), rot=(0, 90, 0))
    _stube(k, [(0, -0.84 * s, 0.85 * s), (0.06 * s, -0.98 * s, 0.95 * s), (0.02 * s, -1.02 * s, 1.08 * s), (-0.08 * s, -0.98 * s, 1.0 * s)], 0.05 * s, MINT_DK, sides=12, rough=0.4)


def _coat_fold(k):
    """개어 놓은 밤색 외투 (폭 3.6, 깊이 3.0, 높이 약 0.9, 깃이 앞(+y) 위쪽을 봄, 원점 = 바닥)."""
    def slab(w, d, h, z, col, seed):
        r = random.Random(seed)
        n, m = 64, 10
        V, F = [], []
        ph = r.uniform(0, 6)
        for j in range(m + 1):
            b = -math.pi / 2 + math.pi * j / m
            for i in range(n):
                a = TAU * i / n
                c, s = math.cos(a), math.sin(a)
                q = (abs(c) ** 5 + abs(s) ** 5) ** -0.2 * (1 + 0.012 * math.sin(5 * a + ph))
                e = math.cos(b) ** 0.35 if 0 < j < m else 0.86
                V.append(((w / 2) * q * c * (0.9 + 0.1 * e), (d / 2) * q * s * (0.9 + 0.1 * e), z + h / 2 * math.sin(b)))
        for j in range(m):
            F += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
        F += [tuple(range(n)), tuple(range(m * n, (m + 1) * n))]
        _crisp(_mesh(k, V, F, col, 0.9), 50)
    slab(3.6, 3.0, 0.36, 0.18, CHEST_DK, 1)
    slab(3.45, 2.85, 0.36, 0.48, CHEST, 2)
    k_ = 0.66                                                                                  # 윗면 높이
    for q in (1, -1):                                                                          # 깃 두 장
        _prism(k, [(q * 0.1, 0.75), (q * 0.14, -1.0), (q * 1.05, -1.22), (q * 1.32, -0.75), (q * 0.86, -0.3), (q * 1.02, 0.0)], 0.2, CHEST_LT, "xy", k_ + 0.02, rough=0.9)
    for y in (0.52,):
        k.cyl(0.17, 0.14, (-0.42, y, k_ + 0.1), GOLD, sides=32, rough=0.35, bevel=0.03)
    k.box((2.2, 0.36, 0.14), (0, 1.2, k_ + 0.03), CHEST_DK, rough=0.85, bevel=0.05)                       # 허리띠
    _pivot(k, "buckle", (0.62, 1.2, k_ + 0.12), lambda kk: kk.box((0.42, 0.56, 0.12), (0, 0, 0), GOLD, rough=0.35, bevel=0.05))


def ud_box_things(k):
    """상자 속 클로즈업 (폭 7, 깊이 6, 원점 = 바닥 가운데. 앞 위에서 35~55도로 내려다봄): 외투, 중절모, 돼지 저금통, 금화."""
    k.box((6.8, 5.8, 0.2), (0, 0, 0.1), WOOD_DK, rough=0.85, bevel=0.0)
    for i in range(5):
        k.box((1.24, 5.5, 0.1), (-2.6 + 1.3 * i, 0, 0.23), (WOOD, WOOD_LT)[i % 2], rough=0.8, bevel=0.03)          # 윗면 0.28
    for s in (1, -1):
        for i in range(2):
            k.box((0.26, 5.7, 1.14), (s * 3.37, 0, 0.6 + 1.2 * i), (WOOD_LT, WOOD)[i], rough=0.75, bevel=0.06)
        k.box((0.5, 0.5, 2.6), (s * 3.36, -2.86, 1.3), WOOD_DK, rough=0.75, bevel=0.07)
        k.box((0.5, 0.5, 2.6), (s * 3.36, 2.86, 1.3), WOOD_DK, rough=0.75, bevel=0.07)
    for i in range(2):
        k.box((6.3, 0.26, 1.14), (0, -2.9, 0.6 + 1.2 * i), (WOOD, WOOD_LT)[i], rough=0.75, bevel=0.06)
    k.box((6.3, 0.26, 1.0), (0, 2.9, 0.5), WOOD_LT, rough=0.75, bevel=0.06)
    _pivot(k, "coat", (1.25, -0.2, 0.29), _coat_fold, rot=(0, 0, 6), scale=0.95)
    _pivot(k, "hat", (-1.75, -1.25, 0.3), lambda kk: _hat(kk, 0.98), rot=(0, 0, 24))
    _pivot(k, "pig", (-1.75, 1.35, 0.29), lambda kk: _piggy(kk, 1.0), rot=(0, 0, 22))
    for x, y, z, rx, rz in ((-0.45, 2.1, 0.35, 0, 0), (-3.0, 1.9, 0.35, 0, 0), (-0.75, 1.55, 0.43, 14, 40)):
        _pivot(k, "c", (x, y, z), lambda kk: _coin(kk, 0.33), rot=(rx, 0, rz))


# ================================================================== 광고지
PF = 0.16                                                # 종이 앞면


def _paper(k, W=7.0, H=9.0, tape=True):
    """낡은 종이 (세워서 +y 를 봄, 원점 = 아래 가운데, 앞면 y 0.16)."""
    _sheet(k, W, H, 0.05, 0.12, PAPER_EDGE, H / 2, 4, y=0.0)                                                 # 앞면 0.06
    _sheet(k, W, H, 0.05, 0.12, PAPER, H / 2, 9, y=0.1, inset=0.14)                                              # 앞면 0.16
    if tape:
        for s in (1, -1):
            _pivot(k, "tape", (s * (W / 2 - 0.42), 0.17, H - 0.42), lambda kk: kk.box((1.5, 0.1, 0.5), (0, 0, 0), "#8fd0cf", rough=0.7, bevel=0.02), rot=(0, s * 42, 0))


def _dragon_draw(k, cx, z0, s, y, seed=3, heart=False):
    """크레파스로 그린 분홍 드래곤 (폭 약 3.4 s, 높이 약 3 s, z0 = 발밑, 앞을 봄). 층마다 0.045 씩 띄움."""
    L = [y - 0.035 + 0.045 * i for i in range(8)]                                               # 뒷면 자리 (앞면은 +0.08)

    def fill(O, col, i):
        _prism(k, [(cx + a * s, z0 + b * s) for a, b in O], 0.08, col, "xz", L[i] + 0.04, rough=0.95)

    def line(O, w, col, i, closed=False, sd=1):
        _ribbon(k, [(cx + a * s, z0 + b * s) for a, b in O], w * s, col, L[i], 0.08, closed, seed + sd, 0.16)
    line(_curve([(-0.75, 0.35), (-1.25, 0.25), (-1.55, 0.6), (-1.45, 1.0)], 6), 0.34, PINK_DK, 0, sd=1)               # 꼬리
    fill(_oval(-1.42, 1.12, 0.3, 0.27, 28, 0.03, 4), PINK_DK, 1)
    for q in (1, -1):                                                                          # 날개, 뿔, 발
        fill([(q * 0.8, 1.15), (q * 1.2, 1.75), (q * 1.45, 1.5), (q * 1.4, 1.28), (q * 1.5, 1.08), (q * 1.25, 0.98)], "#e8c48a", 0)
        fill([(q * 0.34, 2.72), (q * 0.44, 3.1), (q * 0.6, 3.14), (q * 0.72, 2.55)], "#9a6242", 0)
        fill(_oval(q * 0.42, 0.1, 0.32, 0.17, 24, 0.03, 6), PINK_DK, 0)
    fill(_oval(0, 0.82, 0.94, 0.78, 48, 0.012, seed), PINK, 1)
    line(_oval(0, 0.82, 0.94, 0.78, 48, 0.012, seed), 0.13, PINK_DK, 2, True, 2)
    fill(_oval(0, 0.74, 0.56, 0.52, 36, 0.02, 8), "#ffe9c9", 3)
    fill(_oval(0, 2.02, 0.98, 0.76, 48, 0.012, seed + 1), PINK, 3)
    line(_oval(0, 2.02, 0.98, 0.76, 48, 0.012, seed + 1), 0.13, PINK_DK, 4, True, 3)
    for q in (1, -1):
        line(_curve([(q * 0.8, 1.05), (q * 1.05, 0.95), (q * 1.12, 1.2)], 5), 0.2, PINK_DK, 3, sd=5)
        fill(_oval(q * 0.4, 2.12, 0.15, 0.19, 24), INK, 5)
        fill(_oval(q * 0.4 + 0.05, 2.2, 0.055, 0.06, 16), WHITE, 6)
        fill(_oval(q * 0.66, 1.84, 0.16, 0.1, 20), "#ee7298", 5)
    line(_curve([(-0.24, 1.86), (-0.12, 1.75), (0, 1.73), (0.12, 1.75), (0.24, 1.86)], 4), 0.09, INK, 5, sd=6)
    if heart:
        fill(_heart2(1.55, 2.5, 0.36), RED, 0)


def _heart2(cx, cz, r, n=40):
    O = []
    for i in range(n):
        t = TAU * i / n
        O.append((cx + r / 16 * 16 * math.sin(t) ** 3, cz + r / 16 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))))
    return O


def _ad_lines(k):
    _hand(k, "거의 새것", 0.45, 3.3, PF, 0.98, INK, w=0.112, seed=4)
    _hand(k, "불 잘 나옴", -0.15, 2.06, PF, 0.98, INK, w=0.112, seed=7)
    _hand(k, "환불 안 됨", 0.15, 0.84, PF, 0.98, INK, w=0.112, seed=11)


def _ad_title(k):
    _hand(k, "드래곤 팝니다", 0, 7.7, PF, 0.92, PINK_DK, w=0.15, gap=0.08, space=0.28, seed=2)


def ud_ad(k):
    """낡은 드래곤 광고지 (폭 7 높이 9, 원점 = 아래 가운데, 세워서 +y 를 봄)."""
    _paper(k)
    _ad_title(k)
    _dragon_draw(k, 0.0, 4.08, 0.92, PF)
    _ad_lines(k)


def ud_ad_refund(k):
    """같은 종이의 "환불 안 됨" 클로즈업 (폭 7 높이 9). 옆에 눈물 자국."""
    _paper(k, tape=False)
    _hand(k, "환불", 0, 6.45, PF, 2.95, INK, w=0.125, gap=0.06, seed=11, wob=0.8)
    _hand(k, "안 됨", 0, 2.75, PF, 2.75, INK, w=0.13, gap=0.05, space=0.2, seed=12, wob=0.8)
    for x, z, r, sd in ((-2.3, 4.5, 0.36, 3), (-1.5, 4.5, 0.2, 5), (2.55, 0.8, 0.32, 7)):
        _prism(k, _oval(x, z, r * 1.25, r * 1.25, 40, 0.03, sd), 0.08, "#d9c59a", "xz", PF - 0.0, rough=0.95)                    # 번진 자리 앞면 0.20
        k.sphere(1.0, (x, PF + 0.05, z), "#8fcdf0", scale=(r * 0.82, 0.12, r * 0.82), rough=0.15)
        k.sphere(1.0, (x + 0.28 * r, PF + 0.14, z + 0.3 * r), WHITE, scale=(0.16 * r, 0.05, 0.16 * r), rough=0.2, emit=0.3)


def ud_ad_new(k):
    """같은 광고지에서 "팝니다" 를 두 줄로 긋고 굵은 빨간 글씨로 "안 팝니다. 평생." (폭 7 높이 9)."""
    _paper(k)
    _ad_title(k)
    for dz, sd in ((0.2, 1), (-0.2, 2)):
        _ribbon(k, [(0.02 - 0.3 * i, 7.7 + dz + 0.05 * math.sin(1.3 * i + sd)) for i in range(11)], 0.13, RED, PF + 0.03, 0.08, seed=sd)
    _hand(k, "안 팝니다.", -0.05, 6.15, PF, 1.32, RED, w=0.19, gap=0.07, space=0.16, seed=21, wob=0.8)
    _hand(k, "평생.", 1.4, 4.66, PF, 1.36, RED, w=0.19, gap=0.08, seed=22, wob=0.8)
    _dragon_draw(k, -1.75, 3.98, 0.44, PF)
    _ad_lines(k)


# ================================================================== 딱지, 값 팻말, 전화기
def _txt(k, body, loc, size, color, ext=0.03):
    """굵은 고딕 글자 한 줄 (글자마다 따로, 앞면 = loc y + ext)."""
    return T._txt(k, body, loc, size, color, extrude=ext)


def _tag(k, w=1.72, h=2.6):
    """노란 반품 딱지 (원점 = 끈 구멍, 아래로 매달림, 앞면 y 0.08)."""
    c = 0.45
    O = [(-w / 2 + c, 0.3), (w / 2 - c, 0.3), (w / 2, 0.3 - c), (w / 2, 0.3 - h), (-w / 2, 0.3 - h), (-w / 2, 0.3 - c)]
    _bevel(_prism(k, O, 0.16, YEL, "xz", 0.0, rough=0.8), 0.04)
    k.torus(0.17, 0.065, (0, 0.09, 0), "#d98a1f", rot=(90, 0, 0), seg=32, ring=12, rough=0.5)
    k.cyl(0.14, 0.06, (0, 0.09, 0), HOLE, rot=(90, 0, 0), sides=28, rough=0.9, bevel=0.0)
    _txt(k, "반품", (0, 0.1, -1.02), 0.92, RED, 0.035)
    k.box((w * 0.72, 0.08, 0.15), (0, 0.09, -1.85), RED, rough=0.8, bevel=0.02)


def ud_tags(k):
    """노란 "반품" 딱지 9장이 끈에 겹쳐 매달림 (폭 8.4, 높이 6.4, 원점 = 아래 가운데, 48 반복으로 살짝 흔들림)."""
    def rope(x, z0, dip):
        return z0 - dip * (1 - (x / 4.3) ** 2)
    for z0, dip, y in ((6.2, 0.55, 0.0), (3.75, 0.5, 0.75)):
        _stube(k, [(-4.3 + 0.86 * i, y - 0.14, rope(-4.3 + 0.86 * i, z0, dip)) for i in range(11)], 0.085, "#c9793f", n=3, sides=14, rough=0.9)
    r = random.Random(4)
    A = [(x, 6.2, 0.55, 0.0 + 0.24 * (i % 2)) for i, x in enumerate((3.36, 1.68, 0.0, -1.68, -3.36))] + [(x, 3.75, 0.5, 0.75 + 0.24 * (i % 2)) for i, x in enumerate((2.6, 0.87, -0.87, -2.6))]
    for i, (x, z0, dip, y) in enumerate(A):
        a, ph = (-1) ** i * r.uniform(1.5, 4), i * 0.17
        p = _pivot(k, "tag_%d" % i, (x, y, rope(x, z0, dip) - 0.12), _tag)
        _cyc(p, "rotation_euler", lambda u, a=a, ph=ph: (0, a + 2.2 * _sin(u, 1, ph), 0), 48, deg=True)


def _gold_dragon(k):
    """앉은 금빛 드래곤 조각상 (높이 약 4.4, +y 를 봄, 원점 = 받침 위)."""
    g = dict(rough=0.28)
    _blob(k, [(0, 0, 0.75, 0.8, 0.85, 0.75), (0, 0.12, 1.45, 0.6, 0.62, 0.65), (0.5, 0.45, 0.32, 0.36, 0.5, 0.3), (-0.5, 0.45, 0.32, 0.36, 0.5, 0.3)], GOLD, voxel=0.07, smooth=5, rough=0.28)
    _stube(k, [(0, 0.1, 1.7), (0, 0.28, 2.3), (0, 0.12, 2.85), (0, 0.2, 3.3)], [0.5, 0.36, 0.3, 0.32], GOLD, sides=28, **g)
    _blob(k, [(0, 0.2, 3.42, 0.46, 0.5, 0.42), (0, 0.72, 3.3, 0.3, 0.42, 0.24)], GOLD, voxel=0.05, smooth=4, rough=0.28)
    for q in (1, -1):
        _stube(k, [(q * 0.24, 0.05, 3.7), (q * 0.42, -0.2, 4.05), (q * 0.4, -0.5, 4.38)], [0.13, 0.09, 0.03], GOLD_DK, sides=16, rough=0.35)
        k.sphere(1.0, (q * 0.3, 0.6, 3.52), "#4a2d12", scale=(0.07, 0.06, 0.09), rough=0.2)
        W = _curve([(0, 0), (0.5, 1.0), (1.35, 1.75), (1.5, 1.0), (1.18, 0.72), (1.2, 0.2), (0.8, 0.15), (0.62, -0.3), (0.3, -0.25)], 4)
        _pivot(k, "wing", (q * 0.35, -0.4, 1.75), lambda kk: _bevel(_prism(kk, [(q * a, b) for a, b in W], 0.16, GOLD_HI, "xz", 0.0, rough=0.3), 0.05), rot=(0, 0, q * 14))
    for i in range(4):
        k.sphere(1.0, (0, 0.62 + 0.03 * (i == 1), 0.62 + 0.36 * i), GOLD_HI, scale=(0.4 - 0.05 * i, 0.25 - 0.04 * i, 0.15), rough=0.3)
    _stube(k, [(0.3, -0.6, 0.3), (1.1, -0.45, 0.22), (1.4, 0.2, 0.22), (1.15, 0.8, 0.24), (0.75, 1.05, 0.3)], [0.34, 0.27, 0.21, 0.14, 0.05], GOLD, sides=20, **g)


def ud_price(k):
    """진열대 위 금빛 드래곤 조각상과 "집 한 채 값" 팻말 (폭 7, 높이 7.2, 원점 = 바닥 가운데)."""
    k.box((7.0, 3.4, 0.5), (0, 0, 0.25), "#7a4a86", rough=0.6, bevel=0.1)
    k.box((6.5, 2.9, 1.3), (0, 0, 1.15), "#9a63a5", rough=0.7, bevel=0.08)
    k.box((7.0, 3.4, 0.4), (0, 0, 2.0), "#7a4a86", rough=0.6, bevel=0.1)
    k.cyl(1.55, 0.34, (1.6, 0, 2.36), "#d8415a", sides=64, rough=0.8, bevel=0.1)                                   # 붉은 방석
    _pivot(k, "statue", (1.6, -0.1, 2.52), _gold_dragon, rot=(0, 0, -14))
    k.cyl(0.13, 2.0, (-1.75, 0.3, 3.1), WOOD_DK, sides=24, rough=0.7)
    k.cyl(0.6, 0.18, (-1.75, 0.3, 2.28), WOOD_DK, sides=40, rough=0.7, bevel=0.05)
    _bevel(_plate(k, 3.3, 3.0, 0.24, WOOD, -1.75, 0.5, 5.0, 0.35, rough=0.7), 0.05)                                 # 앞면 0.62
    _plate(k, 2.9, 2.6, 0.12, CREAM, -1.75, 0.62, 5.0, 0.25, rough=0.85)                                           # 앞면 0.68
    _txt(k, "집 한 채", (-1.75, 0.7, 5.6), 0.82, INK, 0.035)
    _txt(k, "값", (-1.75, 0.7, 4.52), 1.35, RED, 0.035)
    _pivot(k, "sp", (0, 0, 0), lambda kk: _twinkle(kk, [(3.2, 6.4, 0.42), (0.3, 5.6, 0.36), (3.35, 3.6, 0.34)], y=(1.2, 1.2)))


def _handset(k, col=RED, dk="#a81f24"):
    """전화 수화기 (길이 2.4, 눕힘: x 방향, 말하는 쪽이 아래(-z), 원점 = 손잡이 가운데)."""
    _stube(k, [(-0.98, 0, -0.1), (-0.72, 0, 0.1), (0, 0, 0.17), (0.72, 0, 0.1), (0.98, 0, -0.1)], [0.17, 0.2, 0.19, 0.2, 0.17], col, sides=24, rough=0.3)
    for q in (1, -1):
        _pivot(k, "cup", (q * 0.98, 0, -0.16), lambda kk: (_lathe(kk, [(0, 0.24), (0.2, 0.22), (0.32, 0.08), (0.4, -0.12), (0.4, -0.22), (0, -0.22)], col, sides=40, rough=0.3), _lathe(kk, [(0, -0.2), (0.33, -0.2), (0.33, -0.3), (0.28, -0.33), (0, -0.33)], dk, sides=40, rough=0.5)), rot=(0, q * 14, 0))


def ud_phone(k):
    """따르릉 울리는 옛날식 빨간 전화기 (폭 5, 높이 약 4.6, 24 반복, 원점 = 바닥 가운데)."""
    def body(kk):
        n = 72
        R = [(1.0, 0.0), (1.03, 0.1), (1.0, 0.3), (0.86, 0.9), (0.68, 1.6), (0.56, 2.1), (0.5, 2.25), (0.4, 2.32)]
        V, F = [], []
        for q, z in _curve(R, 3):
            for i in range(n):
                a = TAU * i / n
                c, s = math.cos(a), math.sin(a)
                e = (abs(c) ** 4 + abs(s) ** 4) ** -0.25
                V.append((2.05 * q * e * c, 1.6 * q * e * s - 0.1 * z, z + 0.12))
        m = len(V) // n
        F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m - 1) for i in range(n)] + [tuple(range(n)), tuple(range((m - 1) * n, m * n))]
        _crisp(_mesh(kk, V, F, RED, 0.28), 50)
        for x in (1.35, -1.35):
            for y in (0.95, -0.95):
                kk.cyl(0.24, 0.22, (x, y, 0.1), INK, sides=28, rough=0.7)

        def dial(q):                                                                          # 원점 = 다이얼 가운데, +z 가 바깥
            _lathe(q, [(0, 0), (1.02, 0), (1.05, 0.1), (0.98, 0.2), (0, 0.2)], CREAM, sides=64, rough=0.4)
            for i in range(10):
                a = math.radians(-50 + 30 * i)
                q.cyl(0.155, 0.08, (0.7 * math.cos(a), 0.7 * math.sin(a), 0.22), INK, sides=28, rough=0.7, bevel=0.0)
            q.cyl(0.36, 0.14, (0, 0, 0.24), GOLD, sides=44, rough=0.3)
        _pivot(kk, "dial", (0, 1.13, 1.16), dial, rot=(-63, 0, 0))
        for s in (1, -1):                                                                     # 수화기 받침
            _stube(kk, [(s * 0.55, -0.2, 2.2), (s * 0.72, -0.2, 2.62), (s * 0.76, -0.2, 2.9)], [0.24, 0.17, 0.14], GOLD, sides=20, rough=0.3)
            _stube(kk, [(s * 0.76, -0.62, 3.02), (s * 0.76, -0.2, 2.86), (s * 0.76, 0.22, 3.02)], 0.12, GOLD, sides=16, rough=0.3)
    p = _pivot(k, "body", (0, 0, 0), body)
    _cyc(p, "rotation_euler", lambda u: (0, 1.6 * _sin(u, 6) * (0.5 - 0.5 * math.cos(TAU * u)), 0), 24, 1, deg=True)
    h = _pivot(k, "handset", (0, -0.2, 3.3), lambda kk: _pivot(kk, "hs", (0, 0, 0), _handset, scale=1.7))
    _cyc(h, "location", lambda u: (0.07 * _sin(u, 6, 0.25) * (0.5 - 0.5 * math.cos(TAU * u)), -0.2, 3.3 + 0.24 * abs(_sin(u, 3)) * (0.5 - 0.5 * math.cos(TAU * u))), 24, 1)
    _cyc(h, "rotation_euler", lambda u: (0, 7 * _sin(u, 6) * (0.5 - 0.5 * math.cos(TAU * u)), 0), 24, 1, deg=True)
    for s in (1, -1):                                                                          # 울림 표시 (굵은 노란 획)
        for i, a in enumerate((8, 34, 60)):
            d = (math.cos(math.radians(a)), math.sin(math.radians(a)))
            z = _pivot(k, "spark_r%d" % i, (s * 2.35 * d[0], 0.3, 2.75 + 2.0 * d[1]), lambda kk: _stube(kk, [(0, 0, 0), (s * 0.42 * d[0], 0, 0.42 * d[1]), (s * 0.85 * d[0], 0, 0.85 * d[1])], [0.09, 0.13, 0.1], YEL, sides=16, rough=0.6, emit=0.4))
            _cyc(z, "scale", lambda u, i=i: (max(0.0, math.sin(math.pi * u) ** 0.6 * (0.85 + 0.2 * _sin(u, 3, 0.1 * i))) if 0.05 < u < 0.95 else 0.0,) * 3, 24, 1)


# ================================================================== 빨랫줄
def _cloth(k, O, col, holes=(), y=0.0, th=0.14, char=False):
    """줄에 걸린 도톰한 천 (O = 바깥 테두리 [(x, z)], holes = 구멍 테두리들). 살짝 물결치는 한 장."""
    from mathutils import Vector
    from mathutils.geometry import delaunay_2d_cdt
    P_, E_ = [], []
    for L in (O,) + tuple(holes):
        b = len(P_)
        for i, (p, q) in enumerate(zip(L, list(L[1:]) + [L[0]])):
            m = max(1, int(math.hypot(q[0] - p[0], q[1] - p[1]) / 0.2))
            P_ += [(p[0] + (q[0] - p[0]) * j / m, p[1] + (q[1] - p[1]) * j / m) for j in range(m)]
        E_ += [(i, i + 1 if i + 1 < len(P_) else b) for i in range(b, len(P_))]

    def inside(p, L):
        c = False
        for (x0, z0), (x1, z1) in zip(L, list(L[1:]) + [L[0]]):
            if (z0 > p[1]) != (z1 > p[1]) and p[0] < (x1 - x0) * (p[1] - z0) / (z1 - z0) + x0:
                c = not c
        return c

    def dist(p):
        return min(math.hypot(p[0] - a, p[1] - b) for a, b in P_)
    x0, x1, z0, z1 = min(p[0] for p in O), max(p[0] for p in O), min(p[1] for p in O), max(p[1] for p in O)
    B = list(P_)
    x = x0 + 0.13
    while x < x1:
        z = z0 + 0.13
        while z < z1:
            if inside((x, z), O) and not any(inside((x, z), h) for h in holes) and dist((x, z)) > 0.12:
                B.append((x, z))
            z += 0.2
        x += 0.2
    v, _, f, *_r = delaunay_2d_cdt([Vector(p) for p in B], E_, [], 0, 1e-5)
    f = [t for t in f if (lambda c: inside(c, O) and not any(inside(c, h) for h in holes))((sum(v[i][0] for i in t) / 3, sum(v[i][1] for i in t) / 3))]
    n = len(v)

    def w(a, b):
        return 0.09 * math.sin(2.3 * a + 0.6 * b) * min(1.0, (z1 - b) / 0.8)
    V = [(a, y + w(a, b) + th / 2, b) for a, b in v] + [(a, y + w(a, b) - th / 2, b) for a, b in v]
    cnt = {}
    for t in f:
        for a, b in zip(t, t[1:] + t[:1] if isinstance(t, list) else tuple(t[1:]) + (t[0],)):
            cnt[(a, b)] = cnt.get((a, b), 0) + 1
    F = [tuple(t) for t in f] + [tuple(i + n for i in t)[::-1] for t in f] + [(a, b, b + n, a + n) for a, b in cnt if (b, a) not in cnt]
    ob = _crisp(_mesh(k, V, F, col, 0.9), 50)
    if char:                                                                                   # 가장자리와 구멍 둘레가 까맣게 그을림
        def c(X, Y_, Z):
            d = min([math.hypot(X - a, Z - b) for h in holes for a, b in h] + [9.0])
            e = max(1 - d / 0.62, 0.95 - (Z - z0) / (0.42 * (z1 - z0))) + 0.1 * math.sin(4.1 * X + 2.0 * Z)
            return _ramp([(0.0, _mixhex(col, "#8a7a6a", 0.35)), (0.4, "#6d5546"), (0.75, "#2b2422")], e)
        _paint(ob, c, rough=0.95)
    return ob


def _mixhex(a, b, t):
    A, B = [int(a[i:i + 2], 16) for i in (1, 3, 5)], [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * t) for x, y in zip(A, B))


_SHIRT = [(-0.4, 0), (-0.75, 0), (-1.35, -0.55), (-1.05, -1.0), (-0.72, -0.78), (-0.72, -2.1), (0.72, -2.1), (0.72, -0.78), (1.05, -1.0), (1.35, -0.55), (0.75, 0), (0.4, 0), (0.22, -0.2), (-0.22, -0.2)]
_PANTS = [(-0.72, 0), (0.72, 0), (0.85, -2.2), (0.2, -2.2), (0.0, -0.95), (-0.2, -2.2), (-0.85, -2.2)]
_SOCK = [(-0.24, 0), (0.24, 0), (0.24, -0.72), (0.62, -0.85), (0.66, -1.15), (0.4, -1.28), (-0.12, -1.24), (-0.26, -0.95)]


def _rag(L, W):
    return [(-W / 2, 0), (W / 2, 0), (W / 2, -L), (-W / 2, -L)]


def _bitten(O, seed, amp=0.45):
    """아래 가장자리가 타서 들쭉날쭉해진 테두리."""
    r = random.Random(seed)
    zb = min(z for _, z in O)
    Q = []
    for (p, q) in zip(O, O[1:] + O[:1]):
        Q.append(p)
        if p[1] < zb + 0.12 and q[1] < zb + 0.12 and abs(q[0] - p[0]) > 0.3:
            m = max(3, int(abs(q[0] - p[0]) / 0.26))
            Q += [(p[0] + (q[0] - p[0]) * i / m, zb + (r.uniform(0.35, 1) if i % 2 else r.uniform(0, 0.25)) * amp) for i in range(1, m)]
    return Q


def _line_z(x):
    return 5.12 - 0.42 * (1 - (x / 4.75) ** 2)


def _laundry(k, burnt):
    for s in (1, -1):
        k.cyl(0.17, 5.5, (s * 4.8, 0, 2.75), WOOD, sides=28, rough=0.75, bevel=0.05)
        k.cyl(0.12, 1.5, (s * 4.8, 0, 5.1), WOOD_DK, rot=(90, 0, 0), sides=24, rough=0.75)
        k.cyl(0.42, 0.22, (s * 4.8, 0, 0.1), WOOD_DK, sides=36, rough=0.8, bevel=0.05)
    _stube(k, [(-4.75 + 0.95 * i, 0, _line_z(-4.75 + 0.95 * i)) for i in range(11)], 0.06, "#f3ead6", n=3, sides=12, rough=0.8)
    items = [(3.75, _SHIRT, "#ffd45e", [(0.3, -1.0, 0.27), (-0.25, -1.55, 0.2)]), (1.0, _rag(3.35, 2.5), "#8ec9f2", [(0.55, -1.0, 0.38), (-0.5, -1.85, 0.46), (0.45, -2.35, 0.24)]),
             (-1.35, _PANTS, "#7fc58a", [(0.5, -1.35, 0.18), (-0.35, -0.5, 0.2)]), (-2.85, _SOCK, "#ff9a76", [(0.0, -0.62, 0.11), (0.33, -1.05, 0.08)]), (-3.95, _rag(1.9, 1.15), "#fff6e6", [(0.12, -0.8, 0.24)])]
    if not burnt:
        items[1:2] = [(1.0, _rag(3.35, 2.5), "#8ec9f2", [])]
    for i, (x, O, col, H) in enumerate(items):
        def b(kk):
            hs = tuple(_oval(a, c, q, q * 0.9, 18, 0.07, 3 + j) for j, (a, c, q) in enumerate(H)) if burnt else ()
            Q = _bitten([tuple(p) for p in O], 5 + i, 0.6 if i == 1 else 0.4) if burnt else O
            _cloth(kk, Q, col, hs, char=burnt)
            if not burnt and i == 1:                                                                # 이불의 굵은 띠
                for z in (-0.7, -2.65):
                    for y in (0.13,):
                        _ribbon(kk, [(-1.32 + 0.165 * j, z) for j in range(17)], 0.42, "#fff4dc", 0.0, 0.2, wob=0.0, taper=False)
            wd = max(abs(p[0]) for p in O[:2]) * 0.62
            for q in (1, -1):                                                                     # 빨래집게
                kk.box((0.15, 0.4, 0.42), (q * wd, 0, 0.02), "#e98f4a", rough=0.7, bevel=0.04)
        p = _pivot(k, "cloth_%d" % i, (x, 0, _line_z(x) - 0.02), b)
        _cyc(p, "rotation_euler", lambda u, i=i: ((5 if not burnt else 3) * _sin(u, 1, 0.13 * i), 0, 0), 48, deg=True)


def ud_laundry(k):
    """빨랫줄 (폭 10, 높이 5.5): 셔츠, 이불, 바지, 양말, 수건. 바람에 살랑 (48 반복)."""
    _laundry(k, False)


def ud_laundry_burnt(k):
    """까맣게 그을리고 구멍 난 빨래와 작은 연기 덩이 (48 반복). 자리는 ud_laundry 와 같음."""
    _laundry(k, True)
    _smoke(k, [(3.6, 0.45, 3.2, 0.0), (1.7, 0.5, 2.0, 0.35), (0.3, 0.5, 3.0, 0.7), (-1.4, 0.45, 2.9, 0.2), (-3.9, 0.45, 3.4, 0.55)], 2.6, 0.34)


def _puff(k, R, col, seed=1, n=6, vox=0.13, emit=0.05):
    r = random.Random(seed)
    b = [(0, 0, 0, R)]
    for j in range(n):
        e = TAU * j / n + r.uniform(-0.3, 0.3)
        b.append((0.62 * R * math.cos(e), 0.5 * R * r.uniform(-1, 1), 0.62 * R * math.sin(e), R * r.uniform(0.5, 0.66)))
    return _blob(k, b, col, voxel=max(0.025, vox * R), smooth=4, rough=1.0, emit=emit)


def _smoke(k, spots, h, R, P0=48, cols=("#8f8b90", "#a5a1a5", "#7d7a80")):
    """불투명한 회색 연기 덩이가 솟았다 작아져 사라짐 (P0 반복)."""
    for i, (x, y, z, ph) in enumerate(spots):
        p = _pivot(k, "smoke_%d" % i, (x, y, z), lambda kk: _puff(kk, R * (0.85 + 0.3 * ((i * 0.618) % 1)), cols[i % 3], i + 1))
        n = 24
        L, S = [], []
        for j in range(n + 1):
            q = ((j % n) / n + ph) % 1.0
            L.append((1 + j * P0 / n, (x + 0.35 * math.sin(TAU * q + i), y, z + h * q)))
            s = _ease(min(1.0, q / 0.25, (1 - q) / 0.4)) * (0.7 + 0.6 * q)
            s = 0.0 if s < 0.15 else s
            S.append((1 + j * P0 / n, (s, s, s)))
        _keys(p, "location", L, "LINEAR", cyc=True)
        _keys(p, "scale", S, "LINEAR", cyc=True)


# ================================================================== 대회 문
def _flag(k, w, h, col, y=0.0):
    _prism(k, [(-w / 2, 0), (w / 2, 0), (0, -h)], 0.12, col, "xz", y, rough=0.8)


def _gate(k, W, H, word, main, dk, size):
    x = W / 2 - 0.75
    for s in (1, -1):
        k.cyl(0.95, 0.5, (s * x, 0, 0.25), dk, sides=48, rough=0.7, bevel=0.1)
        n = 5
        h = (H - 0.9) / n
        for i in range(n):                                                                       # 두 색 기둥
            k.cyl(0.52, h - 0.0, (s * x, 0, 0.45 + h * (i + 0.5)), (main, CREAM)[i % 2], sides=44, rough=0.6, bevel=0.0)
        k.sphere(0.72, (s * x, 0, H - 0.35), GOLD, rough=0.35)
    z = H - 2.05
    _bevel(_plate(k, W - 2.2, 2.7, 0.5, dk, 0, 0.1, z, 0.5, rough=0.7), 0.08)                                      # 앞면 0.35
    _bevel(_plate(k, W - 2.7, 2.2, 0.2, main, 0, 0.35, z, 0.38, rough=0.75), 0.05)                                    # 앞면 0.45
    for i, ch in enumerate(word):
        _txt(k, ch, ((len(word) - 1) * size * 0.54 - i * size * 1.08, 0.5, z - 0.1), size, WHITE, 0.07)
    for s in (1, -1):
        _pivot(k, "star", (s * (W / 2 - 2.35), 0.42, z), lambda kk: _bevel(_prism(kk, G._star_pts(0, 0, 0.72, 0.36), 0.2, YEL, "xz", 0.04, rough=0.5), 0.04))
    cols = ("#ffd23c", "#ff8fa8", "#6fc7ef", "#8bd37a", "#ff9d4d")
    n = int((W - 3.2) / 1.25)
    for i in range(n):
        p = _pivot(k, "flag_%d" % i, (((n - 1) / 2 - i) * 1.25, 0.1, z - 1.33), lambda kk: _flag(kk, 0.95, 0.95, cols[i % 5]))
        _cyc(p, "rotation_euler", lambda u, i=i: (9 * _sin(u, 1, 0.11 * i), 0, 0), 48, deg=True)


def ud_start(k):
    """출발선 문 "출발" (폭 20, 높이 11, 지나가는 높이 z 6.7, 기둥 x ±9.25. 작은 깃발 48 반복)."""
    _gate(k, 20.0, 11.0, "출발", "#2f8fd8", "#1f5f9c", 2.45)


def ud_goal(k):
    """결승선 문 "도착" (폭 14, 높이 10, 지나가는 높이 z 5.7, 기둥 x ±6.25. 작은 깃발 48 반복)."""
    _gate(k, 14.0, 10.0, "도착", "#e8483f", "#a62c2c", 2.45)


# ================================================================== 금화, 시상대, 색종이, 별, 먼지, 연기 고리
def ud_coins(k):
    """금화 더미 (폭 4, 높이 약 1.8, 원점 = 바닥 가운데)."""
    r = random.Random(9)
    k.sphere(1.0, (0, 0, 0), GOLD_DK, scale=(1.55, 1.25, 1.25), rough=0.5)
    done = []
    for ring, (q, n) in enumerate(((1.62, 13), (1.35, 12), (1.02, 10), (0.68, 7), (0.3, 4))):
        for i in range(n):
            a = TAU * i / n + 0.4 * ring + r.uniform(-0.1, 0.1)
            z = (0.12, 0.62, 1.0, 1.24, 1.38)[ring]
            tilt = (8, 34, 28, 18, 8)[ring] + r.uniform(-7, 7)
            _pivot(k, "coin", (q * math.cos(a), 0.82 * q * math.sin(a), z + 0.02 * (i % 3)), lambda kk: _pivot(kk, "c", (0, 0, 0), lambda c: _coin(c, r.uniform(0.34, 0.4)), rot=(0, tilt, 0)), rot=(0, 0, math.degrees(a)))
    for x, y, rot in ((0.35, 0.35, (62, 0, 20)), (-0.4, 0.2, (70, 0, -25))):
        _pivot(k, "coin", (x, y, 1.62), lambda kk: _coin(kk, 0.4), rot=rot)


def ud_podium(k):
    """1 이라고 쓴 낮은 시상대 (폭 5, 깊이 4, 윗면 z 1.5, 원점 = 바닥 가운데)."""
    k.box((5.4, 4.4, 0.3), (0, 0, 0.15), GOLD_DK, rough=0.5, bevel=0.08)
    k.box((5.0, 4.0, 1.1), (0, 0, 0.75), "#fff4dc", rough=0.7, bevel=0.08)
    k.box((5.3, 4.3, 0.24), (0, 0, 1.38), GOLD, rough=0.4, bevel=0.08)
    k.cyl(0.52, 0.12, (0, 2.02, 0.77), RED, rot=(90, 0, 0), sides=56, rough=0.6, bevel=0.03)
    _txt(k, "1", (0, 2.1, 0.77), 0.85, WHITE, 0.035)


def ud_confetti(k):
    """굵은 색종이 34장이 흩날려 내려옴 (x -7..7, y -2..2, z 0.3..11, 48 반복)."""
    r = random.Random(15)
    cols = ("#ff6f8e", "#ffd23c", "#5cc3ef", "#86d468", "#b98cf0", "#ff9d4d")
    for i in range(34):
        c, s = cols[i % 6], r.uniform(0.3, 0.42)
        p = _pivot(k, "conf_%d" % i, (0, 0, 0), lambda kk: kk.box((s * 1.5, s, 0.08), (0, 0, 0), c, rough=0.7, bevel=0.02))
        x, y, ph, tw = -6.6 + 13.2 * ((i * 0.618) % 1), r.uniform(-1.9, 1.9), (i / 34.0 + r.uniform(0, 0.02)) % 1, r.choice((-1, 1))
        a0, n = r.uniform(0, 360), 24
        L, S, Q = [], [], []
        for j in range(n + 1):
            f, u = 1 + 2 * j, ((j % n) / n + ph) % 1.0
            L.append((f, (x + 0.45 * math.sin(2 * TAU * u + i), y, 11.0 - 10.6 * u)))
            w = _ease(min(1.0, u / 0.08, (1 - u) / 0.08))
            S.append((f, (w, w, w)))
            Q.append((f, (50 + 35 * math.sin(2 * TAU * j / n + i), 28 * math.sin(TAU * j / n + 2 * i), a0 + tw * 360 * j / n)))
        _keys(p, "location", L, "LINEAR", cyc=True)
        _keys(p, "scale", S, "LINEAR", cyc=True)
        _keys(p, "rotation_euler", Q, "LINEAR", cyc=True, deg=True)


def ud_spark(k):
    """금빛 반짝 별 10개 (폭 10, 높이 8.5, 48 반복, 가운데는 비움). 원점 = 아래 가운데."""
    pos = ((4.4, 1.0, 1.0), (2.7, 2.6, 0.8), (4.7, 4.3, 1.15), (2.6, 6.3, 0.9), (4.0, 7.7, 1.05), (-4.5, 1.7, 1.1), (-2.6, 3.4, 0.85), (-4.6, 5.3, 1.1), (-2.3, 7.2, 0.95), (-4.1, 8.0, 0.8))
    _twinkle(k, pos, seed=8, y=(-0.8, 0.8), cols=(GOLD_HI, "#ffcf4a"))


def ud_dust(k):
    """불투명 흙먼지 덩이가 양옆으로 퍼짐 (1->20, 21 부터 안 보임, 폭 약 9 까지, 원점 = 바닥 가운데)."""
    r = random.Random(21)
    for i in range(14):
        s = 1 if i % 2 else -1
        R = r.uniform(0.55, 0.9)
        p = _pivot(k, "smoke_%d" % i, (0, 0, 0), lambda kk: _puff(kk, R, ("#e3cda4", "#d3b98c", "#efdfbf")[i % 3], i + 3, vox=0.12))
        dx, y, h, t0 = s * r.uniform(1.4, 4.6), r.uniform(-1.1, 1.1), r.uniform(0.5, 2.0), r.uniform(0, 0.15)
        L, S = [], []
        for f in range(1, 22):
            t = min(1.0, (f - 1) / 20.0)
            e = 1 - (1 - t) ** 2.4
            L.append((f, (dx * e + 0.3 * s, y, R * 0.55 + h * e)))
            w = 0.0 if t >= 1 else (0.3 + 0.8 * _ease(t / 0.25)) * (1 - _ease((t - 0.42 - t0) / (0.58 - t0)))
            S.append((f, ((w if w > 0.12 else 0.0),) * 3))
        _keys(p, "location", L, "LINEAR")
        _keys(p, "scale", S, "LINEAR")


def ud_boomring(k):
    """솟구칠 때 바닥에서 퍼지는 굵은 연기 고리 (1->16, 17 부터 안 보임, 지름 약 11 까지, 원점 = 바닥 가운데)."""
    r = random.Random(33)
    for i in range(16):
        a = TAU * i / 16
        R = r.uniform(0.75, 1.0)
        p = _pivot(k, "smoke_%d" % i, (0, 0, 0), lambda kk: _puff(kk, R, ("#fff1dc", "#ffdcb4", "#f1e7dc")[i % 3], i + 40, vox=0.12, emit=0.1), rot=(0, 0, math.degrees(a)))
        L, S = [], []
        for f in range(1, 18):
            t = min(1.0, (f - 1) / 15.0)
            q = 0.9 + 3.9 * (1 - (1 - t) ** 2.4)
            L.append((f, (q * math.cos(a), q * math.sin(a), 0.6 + 0.5 * t)))
            w = 0.0 if t >= 1 else (0.45 + 0.75 * _ease(t / 0.3)) * (1 - _ease((t - 0.5) / 0.5))
            S.append((f, ((w if w > 0.12 else 0.0),) * 3))
        _keys(p, "location", L, "LINEAR")
        _keys(p, "scale", S, "LINEAR")


# ================================================================== 손 소품
def ud_ad_hand(k):
    """작은 광고지 (손 소품, 폭 1.5 높이 1.95, 원점 = 아래 가운데, 앞면 +y). 분홍 드래곤 그림과 굵은 글줄."""
    _sheet(k, 1.5, 1.95, 0.012, 0.07, PAPER_EDGE, 0.975, 4, y=0.0)                                                 # 앞면 0.035
    _sheet(k, 1.5, 1.95, 0.012, 0.07, PAPER, 0.975, 9, y=0.05, inset=0.05)                                            # 앞면 0.085
    f = 0.085
    _ribbon(k, [(0.55 - 0.044 * i, 1.68) for i in range(26)], 0.15, PINK_DK, f - 0.03, 0.08, wob=0.1)
    for q in (1, -1):
        _prism(k, [(q * 0.2, 1.0), (q * 0.42, 1.2), (q * 0.44, 0.95), (q * 0.3, 0.9)], 0.08, "#e8c48a", "xz", f - 0.03, rough=0.9)
        _prism(k, [(q * 0.12, 1.4), (q * 0.15, 1.56), (q * 0.25, 1.38)], 0.08, "#9a6242", "xz", f + 0.01, rough=0.9)
    _prism(k, _oval(0, 0.96, 0.27, 0.2, 32), 0.08, PINK, "xz", f + 0.015, rough=0.9)                                      # 앞면 f + 0.055
    _prism(k, _oval(0, 0.92, 0.155, 0.13, 28), 0.08, "#ffe9c9", "xz", f + 0.06, rough=0.9)                                 # 앞면 f + 0.10
    _prism(k, _oval(0, 1.26, 0.31, 0.2, 32), 0.08, PINK, "xz", f + 0.105, rough=0.9)                                     # 앞면 f + 0.145
    for q in (1, -1):
        _prism(k, _oval(q * 0.15, 1.3, 0.038, 0.05, 18), 0.08, INK, "xz", f + 0.15, rough=0.8)
    _ribbon(k, _curve([(0.08, 1.21), (0, 1.165), (-0.08, 1.21)], 6), 0.035, INK, f + 0.11, 0.08, wob=0.0)
    for z, w in ((0.62, 0.42), (0.42, 0.5), (0.22, 0.45)):
        _ribbon(k, [(w - 2 * w * i / 24, z) for i in range(25)], 0.09, INK, f - 0.03, 0.08, wob=0.1, seed=int(z * 100))


def ud_piggy(k):
    """민트색 돼지 저금통 (손 소품, 폭 1.3 길이 1.8 높이 1.5, 원점 = 바닥, +y 를 봄)."""
    _piggy(k, 0.92)


def ud_handset(k):
    """빨간 수화기 (손 소품, 길이 2.5, 세움: 손잡이가 z 방향, 원점 = 손잡이 가운데, 듣고 말하는 쪽이 +y)."""
    _pivot(k, "hs", (0, 0, 0), lambda kk: _pivot(kk, "h", (0, 0, 0), _handset, rot=(0, 90, 0)), rot=(0, 0, -90))


def ud_pen(k):
    """굵은 붓 (손 소품, 길이 2.9, 원점 = 자루 끝, 빨간 물감이 묻은 붓끝이 위)."""
    _crisp(_lathe(k, [(0, 0)] + _curve([(0.1, 0.02), (0.16, 0.2), (0.13, 0.8), (0.15, 1.4), (0.19, 1.75)], 5) + [(0, 1.76)], WOOD_LT, sides=32, rough=0.55), 50)
    _lathe(k, [(0, 1.7), (0.21, 1.7), (0.225, 1.76), (0.225, 2.02), (0.21, 2.08), (0, 2.08)], GOLD, sides=36, rough=0.3)
    ob = _lathe(k, [(0, 2.02)] + _curve([(0.19, 2.03), (0.27, 2.25), (0.235, 2.5), (0.12, 2.75), (0.012, 2.92)], 6) + [(0, 2.925)], RED, sides=36, rough=0.5)
    _paint(ob, lambda x, y, z: _ramp([(2.18, "#f3e2c0"), (2.36, RED), (2.9, "#c4231f")], z + 0.03 * math.sin(5 * math.atan2(y, x))), rough=0.5)


def ud_goldbag(k):
    """금화 주머니 (손 소품, 폭 1.4 높이 1.75, 원점 = 바닥)."""
    C = _curve([(0.42, 0.0), (0.66, 0.14), (0.74, 0.45), (0.62, 0.85), (0.34, 1.12), (0.27, 1.2), (0.33, 1.3), (0.5, 1.52)], 6)
    n = 72
    V = [(q * (1 + 0.05 * math.sin(9 * TAU * i / n) * min(1, z / 0.9)) * math.cos(TAU * i / n), q * (1 + 0.05 * math.sin(9 * TAU * i / n) * min(1, z / 0.9)) * math.sin(TAU * i / n), z) for q, z in C for i in range(n)]
    m = len(C)
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m - 1) for i in range(n)] + [tuple(range(n)), tuple(range((m - 1) * n, m * n))]
    _crisp(_mesh(k, V, F, "#a9683f", 0.85), 50)
    k.torus(0.31, 0.075, (0, 0, 1.2), YEL, seg=48, ring=14, rough=0.5)
    _pivot(k, "mark", (0, 0.8, 0.5), lambda kk: _pivot(kk, "c", (0, 0, 0), lambda c: _coin(c, 0.36), rot=(-90, 0, 0)), rot=(6, 0, 0))
    for x, y, a in ((0.16, 0.06, 20), (-0.17, 0.02, -24), (0.0, -0.18, 5)):
        _pivot(k, "c", (x, y, 1.6), lambda kk: _coin(kk, 0.24), rot=(72, a, a))


NBW, NBD, NBH = 2.3, 1.8, 1.7


def ud_newbox(k):
    """두 팔로 안는 하늘색 상자 (폭 2.3 깊이 1.8 높이 1.7, 원점 = 바닥 가운데). 숨구멍, 앞쪽 바닥 모서리에서 물방울이 똑똑 (24 반복, 아래로 2.6 까지)."""
    B, BL, BD_ = "#7cc8ee", "#a5dcf6", "#4a9fd0"
    k.box((NBW, NBD, NBH - 0.3), (0, 0, (NBH - 0.3) / 2), B, rough=0.7, bevel=0.07)
    k.box((NBW + 0.18, NBD + 0.18, 0.36), (0, 0, NBH - 0.18), BL, rough=0.7, bevel=0.07)
    k.box((0.34, NBD + 0.3, 0.44), (0, 0, NBH - 0.18), "#fff4dc", rough=0.7, bevel=0.05)
    k.box((0.34, NBD + 0.12, NBH - 0.4), (0, 0, (NBH - 0.4) / 2 + 0.05), "#fff4dc", rough=0.7, bevel=0.03)
    _pivot(k, "bow", (0, 0.1, NBH + 0.1), lambda kk: _bow(kk, 0.42, "#ffd45e", "#d99f2c"))
    for s in (1, -1):
        for x, z in ((0.45, 0.85), (0.85, 0.85)):
            k.cyl(0.13, 0.08, (s * x, NBD / 2 + 0.01, z), "#24506b", rot=(90, 0, 0), sides=28, rough=0.9, bevel=0.0)
            k.torus(0.15, 0.045, (s * x, NBD / 2 + 0.01, z), BD_, rot=(90, 0, 0), seg=32, ring=10, rough=0.7)
    W = "#4fb4f0"
    _blob(k, [(0.82, 0.82, 0.02, 0.3, 0.2, 0.11), (0.98, 0.86, 0.1, 0.16, 0.12, 0.2), (0.62, 0.86, 0.03, 0.18, 0.12, 0.1)], W, voxel=0.03, smooth=3, rough=0.12)      # 젖은 모서리
    for i, (x, ph) in enumerate(((0.92, 0.0), (0.7, 0.5))):
        def drop(kk):
            _lathe(kk, [(0, -0.15)] + _curve([(0.09, -0.12), (0.135, 0.0), (0.1, 0.12), (0.03, 0.25)], 5) + [(0, 0.29)], W, sides=28, rough=0.12)
        p = _pivot(k, "drop_%d" % i, (x, 0.88, 0), drop)
        L, S = [], []
        for f in range(1, 26):
            u = (((f - 1) % 24) / 24.0 + ph) % 1.0
            g = max(0.0, (u - 0.35) / 0.6)
            L.append((f, (x, 0.88, -0.12 - 2.5 * g * g)))
            w = _ease(u / 0.3) if u < 0.9 else 0.0
            S.append((f, (w, w, w)))
        _keys(p, "location", L, "LINEAR", cyc=True)
        _keys(p, "scale", S, "CONSTANT" if False else "LINEAR", cyc=True)


# ------------------------------------------------------------------ 목록
NAMES = ("ud_box ud_box_open ud_box_lid ud_box_things ud_ad ud_ad_refund ud_ad_new "
         "ud_tags ud_price ud_phone ud_laundry ud_laundry_burnt ud_start ud_goal ud_coins ud_podium ud_confetti ud_spark ud_dust ud_boomring "
         "ud_ad_hand ud_piggy ud_handset ud_pen ud_goldbag ud_newbox").split()
_NOSHADOW = {"ud_confetti", "ud_spark", "ud_dust", "ud_boomring"}
_NS_PART = ("steam", "spark_", "smoke")


def _build(name):
    fn = G._clean(globals()[name])

    def b(k):
        fn(k)
        for o in k.root.children_recursive:
            q, ns = o, name in _NOSHADOW
            while q is not None and not ns:
                ns = q.name.startswith(_NS_PART)
                q = q.parent
            if ns:
                o.visible_shadow = False
    b.__doc__ = fn.__doc__
    return b


BUILDERS = {n: _build(n) for n in NAMES}

_R90 = (-90.0, 0.0, 0.0)
SIZES = {
    "ud_box": dict(size=(6.4, 5.5, 4.7)), "ud_box_open": dict(size=(6.4, 8.2, 7.2)), "ud_box_lid": dict(size=(6.4, 8.2, 7.2)), "ud_box_things": dict(size=(7.0, 6.3, 2.7)),
    "ud_ad": dict(size=(7.0, 0.5, 9.0)), "ud_ad_refund": dict(size=(7.0, 0.5, 9.0)), "ud_ad_new": dict(size=(7.0, 0.5, 9.0)),
    "ud_tags": dict(size=(8.6, 1.4, 6.4)), "ud_price": dict(size=(7.0, 3.4, 7.2)), "ud_phone": dict(size=(5.0, 3.4, 4.6)), "ud_laundry": dict(size=(10.0, 1.5, 5.5)), "ud_laundry_burnt": dict(size=(10.0, 1.5, 6.5)),
    "ud_start": dict(size=(20.4, 1.9, 11.4)), "ud_goal": dict(size=(14.4, 1.9, 10.4)), "ud_coins": dict(size=(4.0, 3.4, 1.9)), "ud_podium": dict(size=(5.4, 4.4, 1.5)),
    "ud_confetti": dict(size=(14.0, 4.0, 11.0)), "ud_spark": dict(size=(10.0, 2.0, 9.0)), "ud_dust": dict(size=(9.0, 3.5, 3.0)), "ud_boomring": dict(size=(11.0, 11.0, 2.0)),
    "ud_ad_hand": dict(size=(1.5, 0.2, 1.95), hand=True, grip=(0.0, 0.1, -1.35), hold_rot=_R90), "ud_piggy": dict(size=(1.3, 1.9, 1.7), hand=True, grip=(0.0, 0.42, -1.35), hold_rot=_R90),
    "ud_handset": dict(size=(0.8, 0.9, 2.6), hand=True, grip=(0.0, 0.1, -1.3), hold_rot=_R90), "ud_pen": dict(size=(0.55, 0.55, 2.95), hand=True, grip=(0.0, -0.8, -1.3), hold_rot=_R90),
    "ud_goldbag": dict(size=(1.5, 1.5, 1.85), hand=True, grip=(0.0, 0.42, -1.3), hold_rot=_R90), "ud_newbox": dict(size=(2.5, 2.1, 2.2), hand=True, grip=(-1.5, -0.5, -1.75), hold_rot=_R90),
}
