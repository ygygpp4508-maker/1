# -*- coding: utf-8 -*-
"""32편 "1분 뒤가 보이는 안경" 세트A(교실 뒤쪽 mg_class·칠판 쪽 mg_board) 공용 부품 + 룩 (engine_ext, 2026-12).

전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음, 글씨·상표 없음, 지어낸 학교).
render/ 에 복사해서 setlib/mg_class·mg_board 가 import 한다. import 되면 LOOKS 에 룩을 등록한다. (24편 mu_kitc, 28편 pk_kita, 29편 yg_kita 필요)

룩: mg_class_day mg_class_sun mg_board_day mg_board_sun  /  켜는 키: +door_open (앞쪽 미닫이문이 열리고 복도가 보임)
움직임(커튼·매달린 종이 장식·창밖 구름)은 프레임 식 드라이버라 어느 프레임부터 렌더해도 이어진다 (48프레임 반복).
반짝임 방지: 붙는 부품은 0.04 이상 띄우거나 파묻음. 가는 선·촘촘한 격자·작은 점·반투명 재질 없음.
"""
import math
import random

import mg_desk_part as MD
import pk_kita as PK
import sets as S
import yg_kita as YG

K, D = PK.K, PK.D
M, glow, SB, Batch, ball, cyl, loft, drive = K.M, K.glow, K.SB, K.Batch, K.ball, K.cyl, K.loft, K.drive
lathe, curve, tube, torus, Stamp = PK.lathe, PK.curve, PK.tube, PK.torus, YG.Stamp

X, YB, YF, YE, CEIL = 10.0, -12.0, 27.0, 46.0, 11.2      # 반폭, 뒤 벽(mg_class), 앞 벽, 바닥 끝, 천장
WZ0, WZ1, WW = 3.5, 9.5, 5.8                             # 창 아래, 위, 폭
CREAM, MOSS, HONEY, GOLD, RED = "#f3e9d6", "#4e7a5a", "#d98a2b", "#f6c445", "#e8663c"

_DOF = ((18.0, 0.0), (10.0, 2.5), (5.5, 5.0))
_DAY = dict(
    exposure=0.06, sat=1.08, contrast=0.05, lift=(0.006, 0.003, 0.0),
    bloom=0.26, bloom_threshold=0.95, bloom_size=0.5, haze=None, dof=_DOF,
    sun=dict(energy=3.5, elev=38.0, az=70.0, color="#ffe9c4", angle=2.0),
    ambient=dict(color="#d6dcea", strength=0.72), mg="day",
    sky=[(0.0, "#e6f4fa"), (0.1, "#b8e0f8"), (0.35, "#74bdf0"), (0.8, "#4796e2")],
    clouds=[(0.55, "#e6eff6"), (0.8, "#ffffff")])
_SUN = dict(
    exposure=0.1, sat=1.06, contrast=0.05, lift=(0.012, 0.004, 0.0),
    bloom=0.36, bloom_threshold=0.9, bloom_size=0.6, haze=None, dof=_DOF,
    sun=dict(energy=4.0, elev=27.0, az=72.0, color="#ffb468", angle=2.5),
    ambient=dict(color="#dcb8b4", strength=0.66), mg="sun", no_stars=True,
    sky=[(0.0, "#ffe7a4"), (0.1, "#ffc67e"), (0.26, "#fa9c74"), (0.5, "#d084a0"), (1.0, "#7664aa")],
    clouds=[(0.55, "#f8ae8c"), (0.8, "#ffe6bc")])
for _s, _az in (("class", -1), ("board", 1)):
    for _k, _d in (("day", _DAY), ("sun", _SUN)):
        S.LOOKS["mg_%s_%s" % (_s, _k)] = dict(_d, sun=dict(_d["sun"], az=_az * _d["sun"]["az"]))


def P(color, rough=0.8, spec=0.15):
    return M("mg_" + color[1:] + ("" if rough == 0.8 else "_%d" % round(rough * 100)), color, rough, spec=spec)


# ------------------------------------------------------------------ 모서리가 둥근 판 (모든 가구의 기본)
def _map(face, c):
    x, y, z = c
    return {"z+": lambda u, v, n: (x + u, y + v, z + n), "y+": lambda u, v, n: (x - u, y + n, z + v), "y-": lambda u, v, n: (x + u, y - n, z + v),
            "x+": lambda u, v, n: (x + n, y + u, z + v), "x-": lambda u, v, n: (x - n, y - u, z + v)}[face]


def _ring(w, h, r, k, seg=5):
    """둥근 네모 고리 (반시계). k 만큼 안으로."""
    a, b, r = w / 2 - k, h / 2 - k, max(0.012, r - k)
    out = []
    for cx, cy, t0 in ((a - r, b - r, 0.0), (-a + r, b - r, 90.0), (-a + r, -b + r, 180.0), (a - r, -b + r, 270.0)):
        for i in range(seg + 1):
            t = math.radians(t0 + 90.0 * i / seg)
            out.append((cx + r * math.cos(t), cy + r * math.sin(t)))
    return out


def plate(B, c, w, h, t, m, r=0.12, e=0.05, face="z+", yaw=0.0):
    """둥근 네모 판. c = 바닥 면 가운데, face 쪽으로 두께 t. w·h 는 판의 가로·세로(face z+ 면 x·y)."""
    f = _map(face, c)
    ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    e = min(e, t * 0.45, w * 0.4, h * 0.4)
    rg = []
    for n, k in ((0.0, e), (e * 0.3, e * 0.3), (e, 0.0), (t - e, 0.0), (t - e * 0.3, e * 0.3), (t, e)):
        rg.append([f(u * ca - v * sa, u * sa + v * ca, n) for u, v in _ring(w, h, max(r, e + 0.02), k)])
    loft(B, rg, m)


def shape(B, c, pts, t, m, face="y+", e=0.04):
    """임의 외곽선(반시계) 도톰한 판. 색종이 모양용."""
    f = _map(face, c)
    q = lambda k: [(u * (1 - k), v * (1 - k)) for u, v in pts]                                      # noqa: E731
    loft(B, [[f(u, v, n) for u, v in q(k)] for n, k in ((0.0, 0.05), (e, 0.0), (t - e, 0.0), (t, 0.05))], m)


def star_pts(r, inner=0.56, n=5, rot=90.0):
    """모서리가 둥근 별."""
    raw = [((r if i % 2 == 0 else r * inner) * math.cos(math.radians(rot + 180.0 / n * i)), (r if i % 2 == 0 else r * inner) * math.sin(math.radians(rot + 180.0 / n * i))) for i in range(2 * n)]
    out = []
    for i, p in enumerate(raw):
        a, b = raw[i - 1], raw[(i + 1) % len(raw)]
        k = 0.24 if i % 2 == 0 else 0.12
        p0, p2 = [(p[j] + (a[j] - p[j]) * k, p[j] + (b[j] - p[j]) * k) for j in (0, 1)], None
        s, g = (p0[0][0], p0[1][0]), (p0[0][1], p0[1][1])
        for t in (0.0, 0.25, 0.5, 0.75, 1.0):
            out.append(tuple((1 - t) ** 2 * s[j] + 2 * t * (1 - t) * p[j] + t * t * g[j] for j in (0, 1)))
    return out


def done(B, ang=40):
    return K.smooth(B.build(), ang)


# ------------------------------------------------------------------ 책상·의자 (기준 모양은 소품 창의 mg_desk_part)
def desk_extra(B, bag=None, book=None):
    """책상 옆에 건 가방, 윗면의 책 두 권과 필통. 원점 = 의자 자리."""
    y0 = 1.7
    if bag:
        plate(B, (1.39, y0 + 0.02, 1.2), 1.15, 1.35, 0.46, P(bag, 0.85), 0.32, 0.12, "x+")
        plate(B, (1.79, y0 + 0.02, 0.98), 0.8, 0.62, 0.2, P(bag, 0.85), 0.2, 0.07, "x+")
        torus(B, (1.6, y0 + 0.02, 1.93), 0.2, 0.07, P(CREAM), "x", 20, 8)
    if book:
        a, b, w = book
        plate(B, (-0.7, y0 + 0.38, 2.57), 1.0, 0.76, 0.2, P(a, 0.75), 0.08, 0.03, yaw=8)
        plate(B, (-0.72, y0 + 0.4, 2.74), 0.86, 0.64, 0.17, P(b, 0.75), 0.08, 0.03, yaw=-9)
        plate(B, (0.68, y0 + 0.62, 2.57), 0.95, 0.32, 0.26, P(w, 0.85), 0.15, 0.08, yaw=-6)


ROWS, COLS = (4.0, 0.0, -4.0, -8.0), (5.0, 0.0, -5.0)
BAGS = (MOSS, RED, "#5b86b8", GOLD, "#8a6aa8", "#c86a5a")
BOOKS = (("#e2675a", "#f7edd4", "#5b86b8"), ("#5b9fb8", "#f6c445", "#e98a6a"), ("#7fb07a", "#f3e9d6", "#d98a2b"), ("#e9a13c", "#6f9fd0", "#4e7a5a"))


def desks():
    """3열 x 4줄. 가운데 앞(0, 4)은 소품 mg_desk 자리라 비움."""
    k = 0
    for j, y in enumerate(ROWS):
        for i, x in enumerate(COLS):
            if (j, i) == (0, 1):
                continue
            MD.pair(x, y)
            bag, book = BAGS[k % 6] if k % 3 != 1 else None, BOOKS[k % 4] if k % 4 != 2 else None
            if bag or book:
                B = SB("mg_dx%d" % k)
                desk_extra(B, bag, book)
                for o in done(B):
                    o.location = (x, y, 0.0)
            k += 1


# ------------------------------------------------------------------ 벽 장식·소품
def garland(name, x0, x1, y, z, sag, n, cols, axis="x", s=1.0):
    """굵은 색 삼각 깃발 줄 (한 덩어리로 살짝 흔들림). axis 'x': y 고정."""
    B = SB(name)
    f = lambda t: (x0 + (x1 - x0) * t, -sag * 4 * t * (1 - t))                                      # noqa: E731
    pts = [f(i / 16) for i in range(17)]
    for a, b in zip(pts, pts[1:]):
        K.capsule(B, (a[0], 0, a[1]), (b[0], 0, b[1]), 0.075, P("#f7edd4"), 10)
    for i in range(n):
        t = (i + 0.5) / n
        x, z1 = f(t)
        w, h = 0.44 * abs(x1 - x0) / n, 0.62 * abs(x1 - x0) / n
        shape(B, (x, 0.1 if i % 2 else 0.06, z1 - h * 0.62), [(-w, h * 0.55), (-w * 0.93, h * 0.62), (w * 0.93, h * 0.62), (w, h * 0.55), (0.1, -h * 0.8), (0, -h * 0.86), (-0.1, -h * 0.8)][::-1][::1], 0.1, P(cols[i % len(cols)], 0.9), "y+", 0.03)
    for o in done(B):
        if axis == "x":
            o.location = (0, y, z)
            drive(o, "rotation_euler", "0.035*sin(frame*2*pi/48+%.2f)" % (z + y), 0)
        else:
            o.location, o.rotation_euler = (y, 0, z), (0, 0, math.pi / 2)


def hang(name, x, y, z, L, fn, ph=0.0, turn=0.35):
    """천장에 매단 종이 장식 하나: 굵은 끈 + 모양. 48프레임에 한 번 살랑 돌아옴."""
    B = SB(name)
    K.capsule(B, (0, 0, 0), (0, 0, L), 0.065, P("#f7edd4"), 10)
    fn(B)
    for o in done(B):
        o.location = (x, y, z)
        drive(o, "rotation_euler", "%.3f*sin(frame*2*pi/48+%.2f)" % (turn, ph), 2)


def paper_star(r, col):
    return lambda B: (shape(B, (0, -0.13, -r * 0.9), star_pts(r), 0.26, P(col, 0.9), "y+", 0.08))


def paper_ball(r, col, col2):
    """벌집 종이공: 굵은 골 여덟 줄."""
    def fn(B):
        m, m2 = P(col, 0.9), P(col2, 0.9)
        rg = []
        for i in range(13):
            t = math.pi * (0.03 + 0.94 * i / 12)
            rg.append([(r * math.sin(t) * (1 + 0.09 * math.cos(8 * a)) * math.cos(a), r * math.sin(t) * (1 + 0.09 * math.cos(8 * a)) * math.sin(a), -r * 0.92 - 0.92 * r * math.cos(t)) for a in [2 * math.pi * j / 48 for j in range(48)]])
        loft(B, rg, m)
        cyl(B, (0, 0, -0.16 * r), (0, 0, 1), r * 0.34, 0.2 * r, m2, sides=24)
        cyl(B, (0, 0, -1.9 * r), (0, 0, 1), r * 0.34, 0.16 * r, m2, sides=24)
    return fn


def flower(B, c, r, col, mid, face="y+", n=8, base=0.0):
    """색종이 꽃: 둥근 꽃잎 여덟 + 도톰한 가운데."""
    f = _map(face, c)
    flat = {"y": (1, 0.0, 1), "x": (0.0, 1, 1)}[face[0]]
    for k in range(n):
        a = 2 * math.pi * k / n
        p = f(r * 0.62 * math.cos(a), r * 0.62 * math.sin(a), base + 0.05 + 0.05 * (k % 2))
        s = r * 0.34
        ball(B, p, s if flat[0] else 0.12, s if flat[1] else 0.12, s, P(col, 0.9), 18, 11)
    p = f(0, 0, base + 0.1)
    ball(B, p, r * 0.36 if flat[0] else 0.2, r * 0.36 if flat[1] else 0.2, r * 0.36, P(mid, 0.9), 20, 12)


def plant(B, x, y, z, s, pot, seed=1):
    """둥근 화분 + 넓은 잎 화초."""
    rng = random.Random(seed)
    lathe(B, x, y, curve([(0.42 * s, z), (0.56 * s, z + 0.3 * s), (0.66 * s, z + 0.8 * s), (0.7 * s, z + 0.95 * s), (0.56 * s, z + 0.97 * s), (0.5 * s, z + 0.82 * s), (0.05, z + 0.8 * s)], 3), P(pot, 0.6, 0.25), 32)
    g = [P(c, 0.75, 0.2) for c in ("#4f9a58", "#69b262", "#3f8450")]
    for k in range(9):
        a, up = 2.4 * k + rng.uniform(-0.2, 0.2), 0.75 + 0.95 * (k % 3) / 2
        q = (0.62 - 0.14 * (k % 3)) * s
        b = (x + q * math.cos(a), y + q * math.sin(a), z + (0.9 + up * 0.75) * s)
        K.capsule(B, (x, y, z + 0.8 * s), b, 0.05 * s + 0.01, g[2], 10)
        ball(B, b, 0.36 * s, 0.36 * s, 0.24 * s, g[k % 3], 18, 11)


def box(B, x, y, z, w, d, h, c, lid):
    plate(B, (x, y, z), w, d, h, P(c, 0.85), 0.12, 0.05)
    plate(B, (x, y, z + h - 0.05), w + 0.14, d + 0.14, 0.32, P(lid, 0.85), 0.14, 0.06)
    plate(B, (x, y + d / 2 - 0.02, z + h * 0.45), w * 0.36, 0.26, 0.1, P(CREAM), 0.1, 0.03, "y+")


def clock(B, c, face, r=0.85):
    f = _map(face, c)
    n = [b - a for a, b in zip(f(0, 0, 0), f(0, 0, 1))]
    cyl(B, f(0, 0, -0.1), n, r, 0.42, P(HONEY, 0.5, 0.3), sides=48)
    cyl(B, f(0, 0, 0.0), n, r * 0.82, 0.38, P("#fffaf0", 0.7), sides=48)
    for k in range(4):
        a = math.pi / 2 * k
        ball(B, f(r * 0.62 * math.cos(a), r * 0.62 * math.sin(a), 0.38), 0.08, 0.08, 0.08, P(MOSS), 12, 8)
    K.capsule(B, f(0, 0, 0.44), f(0.26 * r, 0.32 * r, 0.44), 0.055, P("#33413c"), 10)
    K.capsule(B, f(0, 0, 0.45), f(-0.5 * r, 0.1 * r, 0.45), 0.045, P("#33413c"), 10)
    ball(B, f(0, 0, 0.45), 0.09, 0.09, 0.09, P(RED), 12, 8)


def curtain(name, x, y, z0, z1, s, m, ph, side):
    """묶은 커튼: 굵은 주름 다섯, 허리에서 모임. 창 벽 앞(x)에 서고 y 로 넓음."""
    B = SB(name)
    H = z1 - z0
    rg = []
    for i in range(19):
        t = i / 18
        q = abs(t - 0.36) / (0.36 if t < 0.36 else 0.64)
        w = s * (0.44 + 0.56 * min(1.0, q) ** 0.8)
        off = side * s * 0.5 * (1 - min(1.0, q) ** 0.8)
        rg.append([(0.24 * (0.55 + 0.45 * w / s) * math.sin(a) * (1 + 0.32 * math.cos(9 * a)), off + w * math.cos(a) * 0.62, H * (t - 1.0)) for a in [2 * math.pi * j / 72 for j in range(72)]])
    loft(B, rg, m)
    torus(B, (0, side * s * 0.5, H * (0.36 - 1.0)), 0.36 * s, 0.1, P(HONEY), "z", 28, 8)
    for o in done(B, 50):
        o.location = (x, y, z1)
        drive(o, "rotation_euler", "0.016*sin(frame*2*pi/48+%.2f)" % ph, 0)


# ------------------------------------------------------------------ 교실 틀
def door(B, x, y, face, slide=0.0, w=4.0, h=7.7):
    """미닫이문 한 짝 (이끼 초록 + 옅은 불투명 유리에 밝은 줄 두 개). 벽 면 위 (x, y) 가 문 가운데. slide 만큼 옆으로."""
    f = _map(face, (x, y, 0.0))
    q = lambda u, v, n: f(u + slide, v, n)                                                          # noqa: E731
    plate(B, q(0, h / 2 + 0.06, 0.02), w, h - 0.1, 0.24, P(MOSS, 0.65, 0.25), 0.1, 0.05, face)
    plate(B, q(0, 5.35, 0.2), w - 1.1, 2.9, 0.14, P(CREAM, 0.7), 0.24, 0.04, face)
    plate(B, q(0, 5.35, 0.3), w - 1.5, 2.5, 0.12, P("#b9dcea", 0.35, 0.4), 0.18, 0.03, face)
    for k, (u, a) in enumerate(((-0.42, 1.5), (0.1, 1.0))):
        K.capsule(B, q(u - a * 0.3, 5.35 - a * 0.42, 0.41), q(u + a * 0.3, 5.35 + a * 0.42, 0.41), 0.085, P("#eef9fc", 0.4, 0.3), 12)
    plate(B, q(0, 2.0, 0.2), w - 1.1, 2.3, 0.12, P("#5f8d6b", 0.7), 0.2, 0.04, face)
    plate(B, q(-w / 2 + 0.32, 3.7, 0.2), 0.24, 1.2, 0.2, P(GOLD, 0.45, 0.4), 0.1, 0.05, face)


def doorway(x, y, face, open_, back, w=4.0, h=7.7):
    """문틀 + 문. open_ 이면 문짝을 옆으로 밀고 구멍 뒤 복도가 보임 (벽에는 미리 구멍이 있어야 함)."""
    B = SB("mg_door")
    f = _map(face, (x, y, 0.0))
    for s in (-1, 1):
        plate(B, f(s * (w / 2 + 0.2), h / 2 + 0.1, -0.56), 0.44, h + 0.3, 0.98, P("#f8efdc", 0.7), 0.1, 0.06, face)
    plate(B, f(0, h + 0.2, -0.6), w + 0.9, 0.48, 1.06, P("#f8efdc", 0.7), 0.1, 0.06, face)
    door(B, *f(0, 0, -0.56)[:2], face, back * (w - 0.35) if open_ else 0.0, w, h)                      # 벽 속으로 밀려 들어가는 문
    done(B)


def corridor(face, x, y, sun):
    """열린 문 밖 복도: 크림 벽 + 이끼 초록 띠 + 큰 창으로 드는 밝은 빛 + 화분."""
    f = _map(face, (x, y, 0.0))
    B = SB("mg_corr")
    wall, low = P("#f6ead0", 0.9), P("#7fa386", 0.85)
    plate(B, f(0, 5.4, -6.6), 24.0, 12.0, 0.5, wall, 0.05, 0.03, face)
    plate(B, f(0, 1.3, -6.14), 24.0, 2.7, 0.16, low, 0.05, 0.03, face)
    plate(B, f(0, 2.72, -6.14), 24.0, 0.3, 0.3, P("#c98f55", 0.6), 0.08, 0.04, face)
    for u in (-5.6, 0.4, 6.4):
        plate(B, f(u, 6.1, -6.12), 4.4, 5.2, 0.24, P("#fffaf0", 0.7), 0.2, 0.06, face)
        plate(B, f(u, 6.1, -5.92), 3.8, 4.6, 0.12, glow("#ffe0a4" if sun else "#dff2fb", 1.15), 0.16, 0.03, face)
        plate(B, f(u, 6.1, -5.84), 0.26, 4.6, 0.16, P("#fffaf0", 0.7), 0.06, 0.04, face)
    p = f(2.6, 0, -5.2)
    plant(B, p[0], p[1], 0.0, 1.5, RED, 5)
    done(B)
    p = f(0, 8.6, -3.0)
    K.area(p, "#ffd9a4" if sun else "#fff2dc", 260.0, size=4.0)


def window_wall(side, sun, wins):
    """창 벽 (side +1 = 화면 왼쪽). wins = 창 가운데 y 목록."""
    n, face = -side, "x-" if side > 0 else "x+"
    wall, low, white, wood = P("#f6ecd8", 0.9), P("#6d9577", 0.85), P("#fffaf0", 0.6, 0.2), P("#c98f55", 0.6, 0.2)
    with K.cut((side * (X - 0.3), 0.0, 0.0), (-side, 0.0, 0.0)):
        B = Batch("mg_ww")
        K.wall_open(B, "y", side * X, n, YB, YE, CEIL, [(y, WW, WZ0, WZ1) for y in wins], wall)
        for y in wins:
            K.window_frame(B, side * (X + 0.12), y, WZ0, WW - 0.06, WZ1 - WZ0, white, axis="y", t=0.34, depth=0.66)
        B.build()
        B = SB("mg_ww2")
        yc, L = (YB + YE) / 2, YE - YB - 0.3
        plate(B, (side * (X + 0.02), yc, 1.22), L, 2.66, 0.14, low, 0.05, 0.03, face)
        plate(B, (side * (X + 0.02), yc, 2.62), L, 0.28, 0.24, wood, 0.08, 0.05, face)
        for y in wins:
            plate(B, (side * (X + 0.02), y, WZ0 - 0.16), WW + 1.2, 0.3, 0.86, white, 0.1, 0.07, face)
        plate(B, (side * (X + 0.02), yc, 10.15), L, 0.4, 1.34, wood, 0.12, 0.07, face)                 # 커튼 상자
        done(B)
        cm = P("#fbeec8" if not sun else "#ffe6b4", 0.95, 0.05)
        ys = sorted(wins)
        k = 0
        for y in ys:
            for s in (-1, 1):
                curtain("mg_cur%d" % k, side * (X - 1.02), y + s * (WW / 2 + 0.12), 2.9, 10.0, 0.92, cm, k * 1.1, s)
                k += 1
        # 창턱 위 작은 화분
        B = SB("mg_sill")
        for i, y in enumerate(ys):
            plant(B, side * (X - 0.42), y + 1.35 * (1 if i % 2 else -1), WZ0 + 0.0, 0.62, (RED, GOLD, "#7fb0d0")[i % 3], i + 3)
        done(B)


def low_shelf(side, y0, y1):
    """창 아래 낮은 책장: 둥근 칸마다 굵은 책과 상자."""
    rng = random.Random(3232)
    face = "x-" if side > 0 else "x+"
    wood, dark = P("#dcae74", 0.6, 0.2), P("#a8764a", 0.7)
    with K.cut((side * (X - 0.3), 0.0, 0.0), (-side, 0.0, 0.0)):
        B = SB("mg_shelf")
        xc, dep, L, yc = side * (X - 0.72), 1.1, y1 - y0, (y0 + y1) / 2
        plate(B, (xc, yc, 0.02), dep, L, 0.3, wood, 0.08, 0.05)
        plate(B, (xc, yc, 2.2), dep + 0.16, L + 0.16, 0.24, wood, 0.12, 0.06)
        plate(B, (side * (X - 0.16), yc, 1.25), L - 0.1, 2.1, 0.12, dark, 0.05, 0.03, face)
        n = max(1, round(L / 2.6))
        for i in range(n + 1):
            plate(B, (xc, y0 + 0.13 + (L - 0.26) * i / n, 0.2), dep - 0.04, 0.24, 2.1, wood, 0.06, 0.04)
        cols = (RED, "#5b9fb8", GOLD, "#7fb07a", "#8a6aa8", "#f3e9d6", "#e98a6a")
        for i in range(n):
            a, b = y0 + 0.13 + (L - 0.26) * i / n + 0.2, y0 + 0.13 + (L - 0.26) * (i + 1) / n - 0.2
            if i % 4 == 2:                                                                   # 바구니
                plate(B, (xc, (a + b) / 2, 0.36), 0.86, b - a - 0.2, 1.0, P("#e9c38a", 0.95), 0.14, 0.08)
                for q in range(3):
                    ball(B, (xc, a + 0.45 + q * (b - a - 0.9) / 2, 1.42), 0.34, 0.34, 0.34, P(cols[(q * 2 + i) % 7], 0.85), 18, 11)
                continue
            y = a
            while y < b - 0.36:
                w = rng.uniform(0.3, 0.42)
                if rng.random() < 0.88:
                    plate(B, (xc, y + w / 2, 0.36), 0.8, w - 0.05, rng.uniform(1.1, 1.6), P(rng.choice(cols), 0.8), 0.06, 0.04)
                y += w
        done(B)


def shell(side, sun, yb, holes_back=(), door_side=None, door_open=False):
    """바닥·천장·들보·등·문 쪽 벽. side = 창이 있는 쪽."""
    F = Batch("mg_floor")
    F.box((0.0, (YE + YB - 8.0) / 2, -0.5), (2 * X + 16.0, YE - YB + 8.0, 1.0), K.planks("mg_floorm", ("#d9ac76", "#d1a26a", "#dfb482"), 2.0, 0.5, seam="#bb8a56"))
    F.build()
    wall, low, wood = P("#f6ecd8", 0.9), P("#6d9577", 0.85), P("#c98f55", 0.6, 0.2)
    s, face = -side, "x-" if side < 0 else "x+"
    doors = door_side or ()
    with K.cut((s * (X - 0.3), 0.0, 0.0), (-s, 0.0, 0.0)):
        B = Batch("mg_dw")
        K.wall_open(B, "y", s * X, -s, YB, YE, CEIL, [(y, 4.0, 0.0, 7.7) for y in doors], wall)
        B.build()
        B = SB("mg_dw2")
        edges = [YB + 0.1] + [e for y in sorted(doors) for e in (y - 2.42, y + 2.42)] + [YE - 0.1]
        for a, b in zip(edges[::2], edges[1::2]):
            if b - a > 0.3:
                plate(B, (s * (X + 0.02), (a + b) / 2, 1.22), b - a, 2.66, 0.14, low, 0.05, 0.03, face)
                plate(B, (s * (X + 0.02), (a + b) / 2, 2.62), b - a, 0.28, 0.24, wood, 0.08, 0.05, face)
        done(B)
        for i, y in enumerate(doors):
            doorway(s * X, y, face, door_open and i == len(doors) - 1, 1 if side > 0 else -1)
        if door_open and doors:
            corridor(face, s * X, sorted(doors)[-1], sun)
    with K.cut((0.0, 0.0, CEIL + 0.22), (0.0, 0.0, -1.0)):
        B = Batch("mg_ceil")
        B.box((0.0, (YE + YB - 0.5) / 2, CEIL + 0.25), (2 * X + 1.0, YE - YB + 0.5, 0.5), K.ceil_mat("mg_ceilm" + ("s" if sun else ""), "#fbf2de", 0.26 if sun else 0.34))
        B.build()
        B = SB("mg_beam")
        for y in range(-8, 46, 8):                                                              # 굵은 나무 들보
            plate(B, (0, y, CEIL - 0.56), 2 * X + 0.4, 0.72, 0.62, wood, 0.08, 0.06)
        for y in range(-4, 44, 8):                                                              # 둥근 등
            for x in (-4.6, 4.6):
                cyl(B, (x, y, CEIL - 0.42), (0, 0, 1), 1.35, 0.5, P(HONEY, 0.5, 0.3), sides=48)
                cyl(B, (x, y, CEIL - 0.6), (0, 0, 1), 1.12, 0.5, glow("#fff0cc", 1.25), sides=48)
        done(B)


# ------------------------------------------------------------------ 창 밖
def outside(side, sun, yc=-20.0):
    """창 밖: 넓은 운동장 풀밭, 둥근 나무들, 강당(크림 벽 + 이끼 초록 둥근 지붕 + 큰 둥근 창), 먼 언덕, 뭉게구름. 교실은 위층."""
    c = lambda d, s_: s_ if sun else d                                                              # noqa: E731
    gz = -11.0
    B = Batch("mg_ground")
    B.box((side * 265.0, 0.0, gz - 0.5), (500.0, 900.0, 1.0), M("mg_grass" + c("d", "s"), c("#8cc872", "#c0b05c"), 0.98, spec=0.03))
    B.build()
    B = SB("mg_out")
    gx, face = side * 74.0, "x-" if side > 0 else "x+"
    wl, rf, tr, gl = (M("mg_g%s%s" % (n, c("d", "s")), v, 0.9, spec=0.08) for n, v in (("w", c("#f6e8c8", "#ffd9a0")), ("r", c("#5a9068", "#7a8a52")), ("t", c("#fff6e2", "#ffe8bc")), ("g", c("#8fc4dc", "#ffd27a"))))
    R, ez = 20.0, 3.0                                                                          # 지붕 반지름, 처마 높이
    arc = lambda r, z0, n=28: [(r * math.cos(math.pi * i / n), z0 + r * 0.58 * math.sin(math.pi * i / n)) for i in range(n + 1)]      # noqa: E731
    f = _map(face, (gx, yc, 0.0))
    body = [(-18.5, gz - 1), (18.5, gz - 1)] + arc(18.5, ez)
    loft(B, [[f(u, v, n) for u, v in body] for n in (-60.0, 0.0)], wl)
    outer, inner = arc(R + 0.8, ez - 0.4), arc(18.2, ez - 0.4)
    loft(B, [[f(u, v, n) for u, v in outer + inner[::-1]] for n in (-61.0, 1.6)], rf)
    cen = f(0, ez + 3.6, -0.5)
    nx = (-side, 0, 0)
    cyl(B, cen, nx, 4.4, 1.2, tr, sides=48)
    cyl(B, (cen[0] - side * 0.4, cen[1], cen[2]), nx, 3.6, 1.2, gl, sides=48)
    for u in (-11.5, 0.0, 11.5):
        plate(B, f(u, -4.6, -0.2), 6.0, 7.4, 0.7, tr, 1.0, 0.2, face)
        plate(B, f(u, -4.6, 0.3), 4.8, 6.2, 0.6, gl, 0.8, 0.15, face)
    done(B)
    K.S = S
    G = SB("mg_trees")
    ms = [M("mg_tr%d%s" % (i, c("d", "s")), v, 0.95, spec=0.04) for i, v in enumerate(c(("#5da854", "#73ba5e", "#8bcb6c"), ("#94a04c", "#b4ac50", "#d4b85c")))]
    bark = P("#8a6244", 0.95)
    rng = random.Random(77)
    spots = [(30, -34, 1.0), (27, 17, 1.1), (38, 34, 1.2), (52, 6, 0.9), (46, -52, 1.15), (32, -64, 1.1), (60, 44, 1.2), (34, 60, 1.2), (96, 30, 1.6), (100, 62, 1.7), (92, -78, 1.6), (64, -84, 1.3)]
    for (x, y, s) in spots:
        cyl(G, (side * x, y, gz - 1), (0, 0, 1), 0.9 * s, 8.0 * s, bark, sides=18)
        for k in range(11):
            a = k * 2.4
            q, z = (3.0, 7.6) if k < 5 else (2.1, 10.4) if k < 9 else (0.6, 12.4)
            r = rng.uniform(2.4, 3.1) * s
            ball(G, (side * x + q * s * math.cos(a), y + q * s * math.sin(a), gz + z * s), r, r, r * 0.86, ms[0 if k < 5 else 1 if k < 9 else 2], 24, 14)
    G.build(shadows=False)
    H = SB("mg_hill")
    hm = [M("mg_hl%d%s" % (i, c("d", "s")), v, 0.98, spec=0.02) for i, v in enumerate(c(("#a5d6a0", "#b9dcc6"), ("#dcbc78", "#eec08c")))]
    for i, (x, y, r, h) in enumerate(((250, -120, 120, 30), (265, 60, 140, 24), (330, -20, 170, 42), (250, 220, 130, 28), (300, -300, 170, 36))):
        ball(H, (side * x, y, gz - 2), r * 0.5, r, h, hm[1 if x > 280 else 0], 48, 24)
    H.build(shadows=False)
    cm = YG.cloud_mat("mg_cloud" + c("d", "s"), c("#ffffff", "#ffeac4"), c("#cfe3f2", "#f6ae8e"))
    W = SB("mg_clouds")
    for y, z, r in ((-150.0, 92.0, 17.0), (10.0, 122.0, 15.0), (140.0, 84.0, 18.0), (-300.0, 130.0, 22.0), (-60.0, 60.0, 9.0)):
        for k, (dy, dz, q) in enumerate(((0, 0, 1.0), (-1.1, -0.2, 0.72), (1.15, -0.15, 0.76), (-0.5, 0.45, 0.72), (0.55, 0.4, 0.66), (-2.0, -0.38, 0.45), (2.05, -0.36, 0.48))):
            ball(W, (side * 420.0, y + dy * r, z + dz * r), r * q * 0.5, r * q, r * q * 0.72, cm, 28, 16)
    for o in W.build(shadows=False):
        drive(o, "location", "1.2*sin(frame*2*pi/48)", 1)


def lights(sun, side=1):
    c = "#ffd6a8" if sun else "#fff2de"
    a = K.area((1.0, 0.0, CEIL - 1.0), c, 480.0 if sun else 700.0, size=8.0)
    a.data.use_shadow = True
    for y in (17.0, 33.0):
        K.area((0.0, y, CEIL - 1.0), c, 440.0 if sun else 600.0, size=9.0)
    K.front_fill("#ffe0c2" if sun else "#fff6ec", 0.95 if sun else 1.05)
    S.sun(0.6, 14.0, 180.0, c, 20.0, False).data.specular_factor = 0.0
    S.sun(0.55, 12.0, -90.0 * side, c, 20.0, False).data.specular_factor = 0.0                  # 창 맞은편 벽 채움 (그림자 없음)
