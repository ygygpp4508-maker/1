# -*- coding: utf-8 -*-
"""5편 "1cm 뜨기" 소품 (proplib 확장, 전부 직접 모델링, 2026-12).

render/ 에 복사하면 proplib.py / propinfo.py 끝의 훅이 BUILDERS / SIZES 에 더한다 (sj_props 와 같은 방식).
글씨는 sets_school.text (한글이면 Black Han Sans, OFL). 정면(글씨)은 +y (기본 카메라 쪽).
"""
import math

KR = (90, 0, 180)          # 글씨가 +y 를 보게 하는 회전 (도)


def _text(k, body, loc, size, color, emit=0.0):
    import sets_school as SS
    ob = SS.text(body, loc, size, color, rot=tuple(math.radians(a) for a in KR), extrude=0.03, emit=emit)
    ob.location = loc
    ob.parent = k.root
    return ob


# ------------------------------------------------------------------ 학교 복도 랭킹 전광판
RANK_BEFORE = [("1위  류진   번개", "gold"), ("2위  김도현   불꽃", ""), ("3위  박서윤   바람", ""), ("4위  이민재   얼음", ""),
               ("· · ·", "dots"), ("311위  정우진   냄새 맡기", ""), ("312위  하준   1cm 뜨기", "last")]
RANK_AFTER = [("1위  하준(1센티)  중력", "gold"), ("2위  김도현   불꽃", ""), ("3위  박서윤   바람", ""), ("4위  이민재   얼음", ""),
              ("· · ·", "dots"), ("311위  정우진   냄새 맡기", ""), ("312위  류진   번개", "last")]


def _board(k, rows, title="능력 학교 랭킹"):
    W, H = 6.4, 7.2
    k.box((W + 0.5, 0.4, H + 0.5), (0, 0, H / 2 + 1.0), "#1b1f2a", rough=0.4, bevel=0.08)
    k.box((W, 0.1, H), (0, 0.18, H / 2 + 1.0), "#0b0e16", rough=0.3, bevel=0.0)
    k.box((W, 0.1, 0.95), (0, 0.22, H + 0.45), "#1b2a66", emit=0.6, rough=0.4, bevel=0.0)
    _text(k, title, (0, 0.3, H + 0.45), 0.58, "#ffd84a", emit=2.0)
    n = len(rows)
    rh = (H - 1.25) / n
    for i, (txt, kind) in enumerate(rows):
        z = H + 1.0 - 1.15 - (i + 0.5) * rh
        bg, fg = {"gold": ("#ffc428", "#2a1400"), "last": ("#5a1e1e", "#ffb4b4"), "dots": ("#0b0e16", "#7a8cb4")}.get(
            kind, ("#18203a", "#d2deff"))
        k.box((W - 0.3, 0.08, rh * 0.86), (0, 0.24, z), bg, emit=(1.2 if kind == "gold" else 0.35), rough=0.4, bevel=0.0)
        _text(k, txt, (0, 0.3, z), rh * 0.4, fg, emit=1.2)
        if kind == "gold":
            k.box((W - 0.1, 0.06, rh * 0.98), (0, 0.2, z), "#ffe27a", emit=2.5, rough=0.3, bevel=0.0)
    for sx in (-1, 1):                                                     # 벽걸이 받침
        k.box((0.3, 0.5, 1.0), (sx * (W / 2 - 0.6), -0.2, 0.5), "#2a2f3a", bevel=0.05)


def rank_board(k):
    _board(k, RANK_BEFORE)


def rank_board_after(k):
    _board(k, RANK_AFTER)


def bracket_board(k, hl=False):
    """대진표 화이트보드 (이젤형)."""
    k.box((7.0, 0.25, 4.8), (0, 0, 3.6), "#f4f6f8", rough=0.3, bevel=0.06)
    k.box((7.3, 0.3, 0.2), (0, 0, 6.05), "#8a9099", bevel=0.04)
    for sx in (-1, 1):
        k.box((0.16, 0.16, 3.6), (sx * 3.2, -0.1, 1.6), "#8a9099", rot=(-6, 0, 0), bevel=0.04)
        k.box((0.16, 0.16, 3.6), (sx * 3.2, 0.5, 1.6), "#8a9099", rot=(10, 0, 0), bevel=0.04)
    _text(k, "1회전 대진표", (0, 0.16, 5.55), 0.55, "#1b2a66")
    pairs = [("김도현", "박서윤"), ("하준", "류진"), ("이민재", "최유나"), ("정우진", "한지아")]
    for i, (a, b) in enumerate(pairs):
        z = 4.7 - i * 0.92
        on = hl and i == 1
        k.box((6.2, 0.06, 0.74), (0, 0.15, z), "#ffe066" if on else "#e2e8f2", emit=(0.8 if on else 0.0), rough=0.4, bevel=0.0)
        _text(k, "%s  VS  %s" % (a, b), (0, 0.2, z), 0.46, "#c81e1e" if on else "#2a2f40")


def bracket_board_hl(k):
    bracket_board(k, hl=True)


def field_banner(k):
    """운동장 현수막: 제17회 동네 능력 체육대회 (기둥 둘)."""
    for sx in (-1, 1):
        k.box((0.25, 0.25, 7.5), (sx * 11.5, 0, 3.75), "#9aa0a8", bevel=0.05)
    k.box((22.5, 0.1, 2.3), (0, 0.05, 6.3), "#ffffff", rough=0.6, bevel=0.0)
    k.box((22.5, 0.12, 0.25), (0, 0.06, 7.35), "#2f6db5", bevel=0.0)
    k.box((22.5, 0.12, 0.25), (0, 0.06, 5.25), "#2f6db5", bevel=0.0)
    _text(k, "제17회 동네 능력 체육대회", (0, 0.14, 6.3), 1.25, "#1e3c96")


def field_banner_top(k):
    """지붕 위 현수막 (기둥 없음, 가운데 z 6.3)."""
    k.box((22.5, 0.1, 2.3), (0, 0.05, 6.3), "#ffffff", rough=0.6, bevel=0.0)
    k.box((22.5, 0.12, 0.25), (0, 0.06, 7.35), "#2f6db5", bevel=0.0)
    k.box((22.5, 0.12, 0.25), (0, 0.06, 5.25), "#2f6db5", bevel=0.0)
    for sx in (-1, 1):
        k.box((0.2, 0.2, 2.6), (sx * 11.0, -0.1, 6.3), "#9aa0a8", bevel=0.0)
    _text(k, "제17회 동네 능력 체육대회", (0, 0.14, 6.3), 1.25, "#1e3c96")


def school_sign_kr(k):
    _text(k, "능력고등학교", (0, 0, 0), 2.0, "#c0392b")


# ------------------------------------------------------------------ 운동장
def soccer_goal(k):
    for sx in (-1, 1):
        k.box((0.22, 0.22, 2.7), (sx * 3.8, 0, 1.35), "#f4f4f4", rough=0.35, bevel=0.05)
    k.box((7.8, 0.22, 0.22), (0, 0, 2.7), "#f4f4f4", rough=0.35, bevel=0.05)
    for sx in (-1, 1):
        k.box((0.1, 2.0, 0.1), (sx * 3.8, -1.0, 2.65), "#d8d8d8", rot=(-8, 0, 0), bevel=0.0)
        k.box((0.1, 0.1, 2.7), (sx * 3.8, -2.0, 1.35), "#d8d8d8", bevel=0.0)
    for i in range(14):                                                    # 그물 (가는 줄)
        x = -3.7 + i * 0.57
        k.box((0.03, 0.03, 2.6), (x, -2.0, 1.3), "#e8e8e8", rough=0.8, bevel=0.0)
        k.box((0.03, 2.0, 0.03), (x, -1.0, 2.62), "#e8e8e8", rough=0.8, bevel=0.0)
    for j in range(6):
        k.box((7.6, 0.03, 0.03), (0, -2.0, 0.3 + j * 0.45), "#e8e8e8", rough=0.8, bevel=0.0)


def tent(k, col="#2f6db5"):
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box((0.14, 0.14, 2.9), (sx * 3.0, sy * 2.0, 1.45), "#c8ccd2", bevel=0.03)
    k.box((6.6, 4.6, 0.18), (0, 0, 2.95), col, rough=0.7, bevel=0.06)
    k.box((4.4, 4.6, 0.2), (0, 0, 3.3), col, rough=0.7, bevel=0.06)
    for sx in (-1, 1):
        k.box((6.6, 0.06, 0.4), (0, sx * 2.3, 2.75), "#ffffff", bevel=0.0)
    k.box((5.0, 1.4, 0.1), (0, -0.4, 1.35), "#f2f2f2", bevel=0.03)
    for sx in (-1, 1):
        k.box((0.08, 1.2, 1.3), (sx * 2.3, -0.4, 0.65), "#9aa0a8", bevel=0.0)


def tent_blue(k):
    tent(k, "#2f6db5")


def tent_red(k):
    tent(k, "#e23b3b")


def tent_yellow(k):
    tent(k, "#f2b53a")


def grandstand(k):
    """응원석: 계단 4단 + 색 의자, 앞(+y)이 운동장."""
    for j in range(4):
        y = -j * 2.4
        z = 0.5 + j * 1.0
        k.box((28, 2.4, z), (0, y, z / 2), "#b8b8b8", rough=0.85, bevel=0.04)
        for i in range(13):
            x = -12 + i * 2.0
            k.box((1.3, 1.0, 0.35), (x, y + 0.4, z + 0.18), ["#2f6db5", "#e23b3b", "#f2b53a"][(i + j) % 3], rough=0.5, bevel=0.06)
            k.box((1.3, 0.2, 0.7), (x, y - 0.1, z + 0.55), ["#2f6db5", "#e23b3b", "#f2b53a"][(i + j) % 3], rough=0.5, bevel=0.05)
    k.box((28.4, 0.3, 1.1), (0, 1.35, 0.55), "#e8e8e8", bevel=0.04)      # 앞 난간 벽
    k.box((28.4, 0.12, 0.12), (0, 1.35, 1.75), "#7d8790", bevel=0.0)
    for i in range(8):
        k.box((0.1, 0.1, 0.65), (-13.5 + i * 3.9, 1.35, 1.4), "#7d8790", bevel=0.0)


def stand_roof(k):
    """응원석 철제 지붕 왼쪽 2/3 (x -14.5..4.5 => 중심 -5). 오른쪽 1/3 은 roof_panel (무너지는 조각)."""
    k.box((19.0, 11.0, 0.25), (0, -3.5, 0), "#cfd6dd", rough=0.35, bevel=0.03)
    for i in range(7):
        k.box((0.25, 11.0, 0.5), (-9.0 + i * 3.0, -3.5, -0.3), "#7d8790", rough=0.35, bevel=0.03)
    k.box((19.0, 0.35, 0.6), (0, 2.0, -0.3), "#6d7780", bevel=0.03)


def stand_column(k):
    k.box((0.45, 0.45, 10.5), (0, 0, 5.25), "#7d8790", rough=0.35, bevel=0.04)


def roof_panel(k):
    """무너지는 지붕 오른쪽 1/3 (9.5 x 11, 원점 = 판 가운데)."""
    k.box((9.5, 11.0, 0.25), (0, 0, 0), "#cfd6dd", rough=0.35, bevel=0.03)
    for i in range(4):
        k.box((0.25, 11.0, 0.5), (-3.6 + i * 2.4, 0, -0.3), "#7d8790", bevel=0.03)
    k.box((9.5, 0.35, 0.6), (0, 5.5, -0.3), "#6d7780", bevel=0.03)


def dirt_chunk(k):
    """떠오르는 운동장 흙덩이 (울퉁불퉁 블록 3개 + 아래 흙 뿌리)."""
    k.box((2.2, 1.8, 1.0), (0, 0, 0), "#c79f6b", rough=0.95, bevel=0.12)
    k.box((1.4, 1.2, 0.7), (0.2, -0.1, -0.7), "#a8814f", rough=0.95, bevel=0.1)
    k.box((0.7, 0.6, 0.5), (-0.3, 0.2, -1.2), "#8a6a40", rough=0.95, bevel=0.08)
    k.box((2.0, 0.1, 0.05), (0, -0.4, 0.51), "#f4f0e6", bevel=0.0)       # 운동장 흰 선 조각


def dirt_chunk_s(k):
    k.box((1.0, 0.9, 0.6), (0, 0, 0), "#c79f6b", rough=0.95, bevel=0.08)
    k.box((0.6, 0.5, 0.4), (0.1, 0, -0.4), "#a8814f", rough=0.95, bevel=0.06)


def crack_ground(k):
    """번개에 갈라진 땅: 어두운 갈라진 줄 + 튀어 오른 블록."""
    for i in range(12):
        a = i / 12 * 360 + (i % 3) * 9
        L = 5 + (i * 37) % 7
        r = math.radians(a)
        k.box((L, 0.45, 0.06), (math.cos(r) * L / 2, math.sin(r) * L / 2, 0.03), "#2a1d12", rot=(0, 0, a), rough=0.95, bevel=0.0)
    for i in range(14):
        a = math.radians(i * 26)
        rr = 1.5 + (i * 13) % 5
        k.box((0.9, 0.8, 0.5), (math.cos(a) * rr, math.sin(a) * rr, 0.25 + (i % 3) * 0.2), "#b48a58",
              rot=(i * 11 % 40, i * 7 % 30, i * 23), rough=0.95, bevel=0.06)


def crater(k):
    k.cyl(3.4, 0.06, (0, 0, 0.03), "#7a5a38", sides=28, rough=0.95, bevel=0.0)
    k.cyl(2.4, 0.07, (0, 0, 0.04), "#5a3f26", sides=28, rough=0.95, bevel=0.0)
    for i in range(18):
        a = math.radians(i * 20)
        k.box((0.7, 0.6, 0.55), (math.cos(a) * 3.5, math.sin(a) * 3.5, 0.22), "#b48a58", rot=(i * 13 % 30, i * 7 % 25, i * 20),
              rough=0.95, bevel=0.06)


def bolt_big(k):
    """하늘에서 떨어지는 굵은 번개 (z 0~36, 발광)."""
    pts = [(0, 0, 36), (1.8, 0.4, 31), (-0.6, -0.3, 26), (1.4, 0.5, 21), (-1.0, 0.0, 16), (0.9, -0.4, 11), (-0.5, 0.3, 6),
           (0.4, 0.0, 2.5), (0, 0, 0)]
    _zig(k, pts, 0.45, "#dbe6ff", 40)
    _zig(k, [(-0.6, -0.3, 26), (-3.4, -0.6, 22), (-4.6, 0.2, 18)], 0.25, "#dbe6ff", 30)
    _zig(k, [(0.9, -0.4, 11), (3.6, -0.8, 8), (4.4, 0.0, 5)], 0.22, "#dbe6ff", 30)
    k.sphere(1.2, (0, 0, 0.4), "#ffffff", scale=(1.6, 1.6, 0.5), emit=25)


def bolt_side(k):
    """수평으로 날아가는 번개 (x 0~10)."""
    pts = [(0, 0, 0), (1.5, 0, 0.5), (3.0, 0, -0.3), (4.6, 0, 0.4), (6.2, 0, -0.4), (7.8, 0, 0.3), (10, 0, 0)]
    _zig(k, pts, 0.18, "#dbe6ff", 35)


def _zig(k, pts, w, col, emit):
    for a, b in zip(pts, pts[1:]):
        dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        L = math.sqrt(dx * dx + dy * dy + dz * dz)
        mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2)
        pitch = math.degrees(math.atan2(math.hypot(dx, dy), dz))
        yaw = math.degrees(math.atan2(dy, dx))
        k.box((w, w, L + w * 0.6), mid, col, rot=(0, pitch, yaw), emit=emit, rough=0.3, bevel=0.0)


def spark_ball(k):
    """손끝 번개 공 (손에 드는 소품)."""
    k.sphere(0.22, (0, 0.1, 0.2), "#e6f0ff", emit=30)
    for i in range(6):
        a = i * 60
        _zig(k, [(0, 0.1, 0.2), (0.35 * math.cos(math.radians(a)), 0.1, 0.2 + 0.35 * math.sin(math.radians(a))),
                 (0.55 * math.cos(math.radians(a + 20)), 0.1, 0.2 + 0.55 * math.sin(math.radians(a + 20)))], 0.04, "#cfe0ff", 25)


def hair_sparks(k):
    for i in range(5):
        a = math.radians(i * 72 + 15)
        _zig(k, [(0.3 * math.cos(a), 0.3 * math.sin(a), 0), (0.6 * math.cos(a + 0.3), 0.6 * math.sin(a + 0.3), 0.35),
                 (0.8 * math.cos(a), 0.8 * math.sin(a), 0.6)], 0.05, "#ffe27a", 25)


def grav_ring(k):
    """보랏빛 중력 파동 고리 (지름 2, 바닥에 눕힘). scale 로 크기 조절."""
    k.torus(1.0, 0.05, (0, 0, 0.08), "#a060ff", emit=12)
    k.torus(0.78, 0.025, (0, 0, 0.08), "#d0b0ff", emit=8)


def grav_ring_v(k):
    """세로 고리 (손바닥 위)."""
    k.torus(1.0, 0.04, (0, 0, 0), "#a060ff", rot=(0, 0, 0), emit=10)


def pebbles3(k):
    """손바닥 위를 도는 돌멩이 세 개 + 고리."""
    for i in range(3):
        a = math.radians(i * 120)
        k.box((0.2, 0.2, 0.18), (0.5 * math.cos(a), 0.5 * math.sin(a), 0.0), "#9a8a78", rot=(i * 30, i * 40, i * 50), rough=0.9, bevel=0.04)
    k.torus(0.5, 0.025, (0, 0, 0), "#b080ff", emit=8)


def purple_glow(k):
    k.sphere(0.6, (0, 0, 0), "#b070ff", emit=8)


# ------------------------------------------------------------------ 동네 / 병원 / 집
def bungeo_stall(k):
    """붕어빵 노점: 철판, 붕어빵, 빨강·흰 줄무늬 차양, 간판."""
    k.box((3.0, 1.5, 1.1), (0, 0, 0.55), "#c9c9c9", rough=0.4, bevel=0.05)
    k.box((2.8, 1.3, 0.12), (0, 0, 1.16), "#2a2a2a", rough=0.4, bevel=0.02)
    for i in range(7):
        k.box((0.32, 0.18, 0.1), (-1.08 + i * 0.36, 0.2, 1.27), "#d9932e", rough=0.6, bevel=0.04)
    for sx in (-1, 1):
        k.box((0.1, 0.1, 1.6), (sx * 1.45, -0.7, 1.9), "#7a7a7a", bevel=0.0)
    for i in range(6):
        k.box((0.55, 2.0, 0.1), (-1.38 + i * 0.55, 0.0, 2.7), "#e23b3b" if i % 2 == 0 else "#ffffff", rot=(-12, 0, 0), rough=0.7, bevel=0.02)
    k.box((2.2, 0.08, 0.6), (0, 0.79, 0.65), "#ffe078", bevel=0.02)
    _text(k, "붕어빵", (0, 0.85, 0.65), 0.42, "#8c2814")


def fire_puff(k):
    for i in range(9):
        t = i / 9
        s = 0.55 - t * 0.3
        k.box((s, s, s), (0.15 * math.sin(i * 2.1), 0.9 * t, 0.3 * t + 0.1 * math.cos(i)), "#ff7a1a" if i % 2 else "#ffd23f",
              rot=(i * 20, i * 33, 0), emit=8, bevel=0.06)


def leaf_swirl(k):
    for i in range(22):
        a = math.radians(i * 47)
        r = 1.0 + (i % 5) * 0.5
        k.box((0.18, 0.04, 0.14), (r * math.cos(a), r * math.sin(a), 0.4 + (i % 7) * 0.35), "#7cc35a", rot=(i * 31, i * 17, i * 9),
              rough=0.7, bevel=0.0)


def clothesline(k):
    for sx in (-1, 1):
        k.box((0.14, 0.14, 2.8), (sx * 3.2, 0, 1.4), "#8a6a48", bevel=0.03)
    k.box((6.4, 0.03, 0.03), (0, 0, 2.7), "#e8e8e8", bevel=0.0)
    cols = ["#f28b82", "#fbbc04", "#aecbfa", "#ffffff", "#ccff90"]
    for i, c in enumerate(cols):
        k.box((0.85, 0.05, 1.05), (-2.5 + i * 1.25, -0.35, 2.15), c, rot=(-55, 0, i * 6), rough=0.9, bevel=0.0)


def baby_basket(k):
    """신생아 바구니 (투명 벽 + 파란 이불 아기)."""
    k.box((1.9, 1.2, 0.12), (0, 0, 0.06), "#e7f0ff", bevel=0.04)
    for (sx, sy, x, y) in [(1.9, 0.06, 0, -0.6), (1.9, 0.06, 0, 0.6), (0.06, 1.2, -0.95, 0), (0.06, 1.2, 0.95, 0)]:
        k.box((sx, sy, 0.42), (x, y, 0.27), "#dfe9ff", rough=0.15, bevel=0.0)
    k.box((1.1, 0.75, 0.32), (0.18, 0, 0.3), "#9cc9f5", rough=0.9, bevel=0.1)       # 이불
    k.box((0.52, 0.5, 0.42), (-0.55, 0, 0.37), "#f6d2b0", rough=0.6, bevel=0.1)        # 머리 (얼굴이 위를 봄)
    k.box((0.2, 0.54, 0.46), (-0.78, 0, 0.39), "#3a2a20", bevel=0.05)                  # 머리카락 (정수리 쪽)
    for sy in (-1, 1):                                                                  # 감은 눈 (위쪽 면)
        k.box((0.05, 0.1, 0.02), (-0.5, sy * 0.11, 0.585), "#1e1a18", bevel=0.0)
    k.box((0.04, 0.1, 0.02), (-0.36, 0, 0.585), "#d0706a", bevel=0.0)                   # 입
    k.box((0.06, 0.06, 0.02), (-0.43, sy * 0.0 + 0.2, 0.58), "#f2a0a0", bevel=0.0)     # 볼
    k.box((0.06, 0.06, 0.02), (-0.43, -0.2, 0.58), "#f2a0a0", bevel=0.0)


def basket_shell(k):
    """아기 없는 빈 신생아 바구니."""
    k.box((1.9, 1.2, 0.12), (0, 0, 0.06), "#e7f0ff", bevel=0.04)
    for (sx, sy, x, y) in [(1.9, 0.06, 0, -0.6), (1.9, 0.06, 0, 0.6), (0.06, 1.2, -0.95, 0), (0.06, 1.2, 0.95, 0)]:
        k.box((sx, sy, 0.42), (x, y, 0.27), "#dfe9ff", rough=0.15, bevel=0.0)


def baby_swaddle(k):
    """이불 덮은 아기만 (바구니와 같은 좌표계, 위를 보고 누움)."""
    k.box((1.1, 0.75, 0.32), (0.18, 0, 0.3), "#9cc9f5", rough=0.9, bevel=0.1)
    k.box((0.52, 0.5, 0.42), (-0.55, 0, 0.37), "#f6d2b0", rough=0.6, bevel=0.1)
    k.box((0.2, 0.54, 0.46), (-0.78, 0, 0.39), "#3a2a20", bevel=0.05)
    for sy in (-1, 1):
        k.box((0.05, 0.1, 0.02), (-0.5, sy * 0.11, 0.585), "#1e1a18", bevel=0.0)
    k.box((0.04, 0.1, 0.02), (-0.36, 0, 0.585), "#d0706a", bevel=0.0)
    k.box((0.06, 0.06, 0.02), (-0.43, 0.2, 0.58), "#f2a0a0", bevel=0.0)
    k.box((0.06, 0.06, 0.02), (-0.43, -0.2, 0.58), "#f2a0a0", bevel=0.0)


def basket_cart(k):
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box((0.08, 0.08, 1.1), (sx * 0.85, sy * 0.5, 0.55), "#c0c6cc", rough=0.3, bevel=0.0)
    k.box((2.0, 1.3, 0.1), (0, 0, 1.1), "#c0c6cc", rough=0.3, bevel=0.02)


def ruler(k):
    k.box((1.6, 0.05, 0.22), (0, 0, 0.11), "#f2d24a", rough=0.5, bevel=0.01)
    for i in range(16):
        h = 0.12 if i % 5 == 0 else 0.06
        k.box((0.015, 0.02, h), (-0.75 + i * 0.1, 0.03, 0.22 - h / 2), "#2a2010", bevel=0.0)
    _text(k, "1cm", (-0.55, 0.05, 0.06), 0.09, "#c81e1e")


def wall_clock(k):
    k.cyl(0.8, 0.12, (0, 0, 0), "#333333", rot=(90, 0, 0), sides=32, bevel=0.02)
    k.cyl(0.72, 0.14, (0, 0, 0), "#ffffff", rot=(90, 0, 0), sides=32, bevel=0.0)
    for i in range(12):
        a = math.radians(i * 30)
        k.box((0.05, 0.05, 0.14), (0.6 * math.sin(a), 0.09, 0.6 * math.cos(a)), "#222222", rot=(0, i * 30, 0), bevel=0.0)
    k.box((0.05, 0.05, 0.45), (0.0, 0.1, 0.2), "#222222", bevel=0.0)
    k.box((0.04, 0.05, 0.6), (0.2, 0.1, -0.1), "#c81e1e", rot=(0, 140, 0), bevel=0.0)


def name_tag_kinder(k):
    _plate(k, "해바라기반  1센티", "#ffe3a3")


def name_tag_grade(k):
    _plate(k, "3학년 2반  1cm", "#bfe3c4")


def name_tag_locker(k):
    _plate(k, "1센티 사물함", "#c9d7ea")


def _plate(k, body, col):
    k.box((4.6, 0.1, 1.0), (0, 0, 0.5), "#ffffff", rough=0.5, bevel=0.03)
    k.box((4.8, 0.08, 1.2), (0, -0.03, 0.5), col, rough=0.6, bevel=0.03)
    _text(k, body, (0, 0.08, 0.5), 0.5, "#c83232")


def shoes_smoke(k):
    for sx in (-1, 1):
        k.box((0.36, 0.75, 0.3), (sx * 0.24, 0, 0.15), "#f4f4f4", rough=0.5, bevel=0.08)
        k.box((0.38, 0.77, 0.08), (sx * 0.24, 0, 0.03), "#2a2420", rough=0.9, bevel=0.02)
    for i in range(10):
        s = 0.2 + i * 0.05
        k.box((s, s, s), (0.08 * math.sin(i * 1.7), 0.05 * math.cos(i), 0.45 + i * 0.16), "#8a8a8a", rot=(i * 17, i * 29, 0),
              rough=1.0, bevel=s * 0.25)


def shoe_cubby(k):
    for i in range(6):
        for j in range(3):
            k.box((1.0, 0.9, 0.08), (-2.5 + i * 1.0, 0, 0.05 + j * 0.8), "#b98e5d", bevel=0.02)
            k.box((0.08, 0.9, 0.8), (-3.0 + i * 1.0, 0, 0.45 + j * 0.8), "#a87d4e", bevel=0.02)
    k.box((6.1, 0.1, 2.5), (0, 0.45, 1.25), "#8f6a42", bevel=0.02)


def umbrella_open(k):
    """노란 우산 (손에 듦: 손잡이가 아래, 위로 펼친 우산)."""
    k.box((0.06, 0.06, 1.6), (0, 0, 0.8), "#2a2a2a", bevel=0.0)
    k.box((0.25, 0.06, 0.06), (0.1, 0, 0.0), "#2a2a2a", bevel=0.0)
    for i in range(8):
        k.box((2.3, 0.9, 0.08), (0, 0, 1.62), "#ffd23f", rot=(0, -8, i * 22.5), rough=0.5, bevel=0.0)
    k.box((1.7, 1.7, 0.25), (0, 0, 1.72), "#ffd23f", rough=0.5, bevel=0.12)
    k.box((0.1, 0.1, 0.2), (0, 0, 1.92), "#2a2a2a", bevel=0.0)


def bus_shelter(k):
    """버스 정류장 (파란 지붕, 유리, 벤치, 노선도, 한글 이름판)."""
    g = "#2f6db5"
    for sx in (-1, 1):
        k.box((0.16, 0.16, 3.2), (sx * 2.6, -0.8, 1.6), g, rough=0.4, bevel=0.03)
    k.box((5.6, 2.4, 0.16), (0, -0.2, 3.2), g, rough=0.4, bevel=0.04)
    k.box((5.2, 0.06, 2.3), (0, -0.95, 1.7), "#cfe4ff", rough=0.05, bevel=0.0)
    k.box((4.0, 0.6, 0.14), (0, -0.6, 0.85), "#a8774d", bevel=0.03)
    for sx in (-1, 1):
        k.box((0.12, 0.5, 0.85), (sx * 1.8, -0.6, 0.42), g, bevel=0.02)
    k.box((4.4, 0.1, 0.5), (0, 0.98, 2.85), g, bevel=0.02)
    _text(k, "동네초교 앞", (0, 1.06, 2.85), 0.36, "#ffffff")
    k.box((1.0, 0.1, 1.7), (2.9, -0.8, 1.5), "#ffffff", bevel=0.02)
    for i in range(5):
        k.box((0.7, 0.12, 0.07), (2.9, -0.72, 0.95 + i * 0.28), g, bevel=0.0)


def puddle_big(k):
    k.cyl(1.6, 0.03, (0, 0, 0.015), "#7d93ad", sides=20, rough=0.02, bevel=0.0)


def flowerpot(k, bloom=0.0):
    k.box((1.0, 1.0, 0.8), (0, 0, 0.4), "#b5643c", rough=0.7, bevel=0.06)
    k.box((0.9, 0.9, 0.05), (0, 0, 0.79), "#4a3020", bevel=0.0)
    cols = ["#ff6fa3", "#ffd23f", "#ff8c42", "#ffffff", "#c77dff"]
    for i in range(6):
        x, y = 0.3 * math.cos(i * 1.1), 0.3 * math.sin(i * 1.3)
        h = 0.25 + 0.6 * bloom
        k.box((0.06, 0.06, h), (x, y, 0.8 + h / 2), "#3f8f3a", bevel=0.0)
        if bloom > 0:
            s = 0.34 * bloom
            k.box((s, s, s * 0.6), (x, y, 0.8 + h), cols[i % 5], emit=0.3, rough=0.6, bevel=0.04)


def flowerpot_bud(k):
    flowerpot(k, 0.0)


def flowerpot_bloom(k):
    flowerpot(k, 1.0)


def cup_glass(k):
    for (sx, sy, x, y) in [(0.4, 0.04, 0, -0.2), (0.4, 0.04, 0, 0.2), (0.04, 0.4, -0.2, 0), (0.04, 0.4, 0.2, 0)]:
        k.box((sx, sy, 0.55), (x, y, 0.28), "#d8ecff", rough=0.05, bevel=0.0)
    k.box((0.4, 0.4, 0.04), (0, 0, 0.02), "#d8ecff", rough=0.05, bevel=0.0)


def cup_water(k):
    cup_glass(k)
    k.box((0.34, 0.34, 0.35), (0, 0, 0.21), "#4aa8ff", emit=0.4, rough=0.05, bevel=0.0)


def soccer_ball2(k):
    """진짜 축구공: 흰 공 + 정이십면체 꼭짓점 12곳에 검은 오각형 패치 (공 표면에 붙게)."""
    R = 0.65
    k.sphere(R, (0, 0, R), "#f8fafc", rough=0.45)
    g = (1 + 5 ** 0.5) / 2
    vs = []
    for a in (-1, 1):
        for b in (-g, g):
            vs += [(0, a, b), (a, b, 0), (b, 0, a)]
    for (x, y, z) in vs:
        n = math.sqrt(x * x + y * y + z * z)
        x, y, z = x / n, y / n, z / n
        th, ph = math.degrees(math.acos(z)), math.degrees(math.atan2(y, x))
        k.cyl(0.25, 0.08, (x * (R - 0.02), y * (R - 0.02), R + z * (R - 0.02)), "#15171c", rot=(0, th, ph), sides=5, bevel=0.0)


def water_column(k):
    """컵에서 천장으로 거꾸로 흐르는 물기둥 (높이 4) + 떠다니는 물방울."""
    cup_glass(k)
    k.box((0.24, 0.24, 4.0), (0, 0, 2.5), "#4aa8ff", emit=0.8, rough=0.05, bevel=0.08)
    for i in range(26):
        a = math.radians(i * 47)
        r = 0.5 + (i % 6) * 0.25
        k.sphere(0.07 + (i % 3) * 0.03, (r * math.cos(a), r * math.sin(a), 1.0 + (i * 0.37) % 3.6), "#6ab8ff", emit=0.8)


def float_books(k):
    for i, c in enumerate(["#d94a3a", "#3a6fd9", "#f2b53a", "#4aa86a"]):
        k.box((0.2, 1.0, 0.75), (i * 0.4, 0, 0.3 * (i % 2) + i * 0.15), c, rot=(i * 12, i * 9, i * 15), bevel=0.03)


def sky_island(k):
    """하늘에 떠 있는 꽃밭 섬 (윗면 z 0, 지름 약 16)."""
    k.box((16, 12, 1.2), (0, 0, -0.6), "#7cc35a", rough=0.8, bevel=0.25)
    for j in range(5):
        w = 14 - j * 2.6
        k.box((w, w * 0.75, 1.6), (0.2 * (j % 2), -0.2 * (j % 3), -1.9 - j * 1.4), "#9a6a42", rot=(0, 0, j * 7), rough=0.95, bevel=0.15)
    for i in range(10):
        k.box((0.12, 0.12, 1.5 + (i % 3)), (-4 + i * 0.9, -2 + (i % 4), -9.0 - (i % 3) * 0.5), "#6b4a2e", bevel=0.0)
    cols = ["#ff6fa3", "#ffd23f", "#ff8c42", "#ffffff", "#c77dff", "#ff4d4d"]
    for i in range(70):
        x = -7 + (i * 3.7) % 14
        y = -5 + (i * 2.3) % 10
        k.box((0.06, 0.06, 0.5), (x, y, 0.25), "#3f8f3a", bevel=0.0)
        s = 0.3 + (i % 3) * 0.08
        k.box((s, s, s * 0.6), (x, y, 0.55), cols[i % 6], emit=0.1, rough=0.6, bevel=0.04)
    k.box((0.5, 0.5, 2.4), (5.0, 3.0, 1.2), "#7a5434", bevel=0.05)          # 벚꽃 나무
    for j in range(3):
        s = 2.4 - j * 0.6
        k.box((s, s, 0.9), (5.0, 3.0, 2.6 + j * 0.75), "#ff9ccf", rough=0.8, bevel=0.1)


def sticker_1cm(k):
    k.box((0.6, 0.04, 0.25), (0, 0, 0.12), "#ffe63c", bevel=0.02)
    _text(k, "1cm", (0, 0.04, 0.12), 0.16, "#c81e1e")


def petals(k):
    for i in range(30):
        a = math.radians(i * 37)
        r = 1 + (i % 7) * 1.2
        k.box((0.16, 0.04, 0.16), (r * math.cos(a), r * math.sin(a), (i * 0.53) % 8), "#ff9ccf", rot=(i * 31, i * 17, 0), emit=0.3,
              rough=0.7, bevel=0.0)


def frozen_rain(k):
    for j in range(50):
        x = -5 + (j * 3.3) % 10
        y = -4 + (j * 2.9) % 8
        z = (j * 1.7) % 7
        k.box((0.03, 0.03, 0.55), (x, y, z), "#c8d8f0", emit=0.8, rough=0.5, bevel=0.0)


BUILDERS = {n: globals()[n] for n in (
    "rank_board rank_board_after bracket_board bracket_board_hl field_banner field_banner_top school_sign_kr soccer_goal tent_blue tent_red "
    "tent_yellow grandstand stand_roof stand_column roof_panel dirt_chunk dirt_chunk_s crack_ground crater bolt_big bolt_side "
    "spark_ball hair_sparks grav_ring grav_ring_v pebbles3 purple_glow bungeo_stall fire_puff leaf_swirl clothesline baby_basket basket_shell baby_swaddle "
    "basket_cart ruler wall_clock name_tag_kinder name_tag_grade name_tag_locker shoes_smoke shoe_cubby umbrella_open bus_shelter "
    "puddle_big flowerpot_bud flowerpot_bloom cup_water water_column soccer_ball2 float_books sky_island sticker_1cm petals frozen_rain").split()}

SIZES = {
    "rank_board": dict(size=(6.9, 0.5, 8.7)), "rank_board_after": dict(size=(6.9, 0.5, 8.7)),
    "bracket_board": dict(size=(7.3, 1.2, 6.2)), "bracket_board_hl": dict(size=(7.3, 1.2, 6.2)),
    "field_banner": dict(size=(23.0, 0.4, 7.5)), "field_banner_top": dict(size=(23.0, 0.4, 7.5)), "school_sign_kr": dict(size=(10, 0.2, 2)),
    "soccer_goal": dict(size=(8.0, 2.2, 2.8)), "tent_blue": dict(size=(6.6, 4.6, 3.4)), "tent_red": dict(size=(6.6, 4.6, 3.4)),
    "tent_yellow": dict(size=(6.6, 4.6, 3.4)), "grandstand": dict(size=(28.4, 9.6, 4.6)), "stand_roof": dict(size=(19.0, 11, 0.8)),
    "stand_column": dict(size=(0.45, 0.45, 10.5)), "roof_panel": dict(size=(9.5, 11.0, 0.8)), "dirt_chunk": dict(size=(2.2, 1.8, 2.2)),
    "dirt_chunk_s": dict(size=(1.0, 0.9, 1.0)), "crack_ground": dict(size=(12, 12, 1.0)), "crater": dict(size=(7.4, 7.4, 0.6)),
    "bolt_big": dict(size=(4, 2, 36)), "bolt_side": dict(size=(10, 0.4, 1.0)),
    "spark_ball": dict(size=(0.6, 0.6, 0.6), hand=True), "hair_sparks": dict(size=(1.6, 1.6, 0.8)),
    "grav_ring": dict(size=(2.1, 2.1, 0.2)), "grav_ring_v": dict(size=(2.1, 0.1, 2.1)), "pebbles3": dict(size=(1.2, 1.2, 0.3)),
    "purple_glow": dict(size=(1.2, 1.2, 1.2)), "bungeo_stall": dict(size=(3.0, 2.0, 2.9)), "fire_puff": dict(size=(0.8, 1.0, 0.8)),
    "leaf_swirl": dict(size=(6, 6, 3)), "clothesline": dict(size=(6.6, 1.0, 2.8)), "baby_basket": dict(size=(1.9, 1.2, 0.8)), "basket_shell": dict(size=(1.9, 1.2, 0.5)), "baby_swaddle": dict(size=(1.4, 0.8, 0.6)),
    "basket_cart": dict(size=(2.0, 1.3, 1.15)), "ruler": dict(size=(1.6, 0.1, 0.25), hand=True), "wall_clock": dict(size=(1.6, 0.2, 1.6)),
    "name_tag_kinder": dict(size=(4.8, 0.2, 1.2)), "name_tag_grade": dict(size=(4.8, 0.2, 1.2)),
    "name_tag_locker": dict(size=(4.8, 0.2, 1.2)), "shoes_smoke": dict(size=(0.9, 0.8, 2.2)), "shoe_cubby": dict(size=(6.1, 1.0, 2.5)),
    "umbrella_open": dict(size=(2.3, 2.3, 2.0), hand=True, grip=(0.0, 0.0, 0.0), hold_rot=(0.0, 0.0, 0.0)),
    "bus_shelter": dict(size=(6.0, 2.6, 3.3)), "puddle_big": dict(size=(3.2, 3.2, 0.05)),
    "flowerpot_bud": dict(size=(1.0, 1.0, 1.1)), "flowerpot_bloom": dict(size=(1.0, 1.0, 1.6)),
    "cup_water": dict(size=(0.4, 0.4, 0.6), grip=(0.0, -0.3, -2.1)), "water_column": dict(size=(2.0, 2.0, 4.6), grip=(0.0, -0.3, -2.1)), "soccer_ball2": dict(size=(1.3, 1.3, 1.3)), "float_books": dict(size=(1.8, 1.2, 1.2)),
    "sky_island": dict(size=(16, 12, 11)), "sticker_1cm": dict(size=(0.6, 0.1, 0.3)), "petals": dict(size=(16, 16, 8)),
    "frozen_rain": dict(size=(10, 8, 7)),
}
