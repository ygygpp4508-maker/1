# -*- coding: utf-8 -*-
"""36편 "밤마다 한 명이 가짜로 바뀌는 대피소" 세트A(대피소 큰방 fk_hall) 공용 부품 + 룩 (engine_ext, 2026-12).

전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음, 글씨·상표 없음, 지어낸 대피소).
render/ 에 복사해서 setlib/fk_hall 이 import 한다. import 되면 LOOKS 에 룩을 등록한다. (24편 mu_kitc, 28편 pk_kita, 29편 yg_kita 필요)

룩: fk_hall_day fk_hall_eve fk_hall_night  /  켜는 키: +table (앞 무대 가운데 긴 식탁)
움직임(난로 불, 등불, 창밖 눈, 빨래)은 프레임 식 드라이버라 어느 프레임부터 렌더해도 이어진다 (48프레임 반복).
반짝임 방지: 붙는 부품은 0.04 이상 띄우거나 파묻음. 가는 선·촘촘한 격자·작은 점·반투명 재질 없음.
"""
import math

import pk_kita as PK
import sets as S

K = PK.K
M, glow, SB, Batch, ball, cyl, loft, drive = K.M, K.glow, K.SB, K.Batch, K.ball, K.cyl, K.loft, K.drive
lathe, curve, tube, torus, capsule = PK.lathe, PK.curve, PK.tube, PK.torus, K.capsule

R, CY, WALL, TOP, YF = 10.0, -2.0, 5.0, 12.0, 28.0      # 벽 반지름, 둥근 뒤쪽 중심 y, 곧은 벽 높이, 천장 높이, 앞 벽 y
_DOF = ((18.0, 0.0), (10.0, 2.5), (5.5, 5.0))
_OFF = dict(energy=0.0, elev=60.0, az=-30.0, color="#ffffff", angle=1.0, shadow=False)
S.LOOKS["fk_hall_day"] = dict(
    exposure=0.12, sat=1.06, contrast=0.05, lift=(0.0, 0.002, 0.008),
    bloom=0.3, bloom_threshold=0.92, bloom_size=0.55, haze=None, dof=_DOF, sun=dict(_OFF),
    ambient=dict(color="#c0d0e4", strength=0.62), fk="day", no_stars=True,
    sky=[(0.0, "#c4d4e2"), (1.0, "#9fb4c8")], clouds=[(0.5, "#ccd8e4"), (0.8, "#dfe8f0")])
S.LOOKS["fk_hall_eve"] = dict(
    exposure=0.14, sat=1.08, contrast=0.07, lift=(0.0, 0.002, 0.012),
    bloom=0.42, bloom_threshold=0.86, bloom_size=0.62, haze=None, dof=_DOF, sun=dict(_OFF),
    ambient=dict(color="#5468a4", strength=0.5), fk="eve", night=True, no_stars=True,
    sky=[(0.0, "#33477e"), (1.0, "#1b2a58")], clouds=[(0.5, "#34487e"), (0.8, "#465c94")])
S.LOOKS["fk_hall_night"] = dict(
    exposure=0.2, sat=1.08, contrast=0.06, lift=(0.0, 0.003, 0.016),
    bloom=0.42, bloom_threshold=0.86, bloom_size=0.62, haze=None, dof=_DOF, sun=dict(_OFF),
    ambient=dict(color="#5068b0", strength=0.56), fk="night", night=True, no_stars=True,
    sky=[(0.0, "#2a3c74"), (1.0, "#16224c")], clouds=[(0.5, "#2c3e76"), (0.8, "#3a4e88")])


def P(color, rough=0.85, spec=0.12):
    return M("fk_" + color[1:] + ("" if rough == 0.85 else "_%d" % round(rough * 100)), color, rough, spec=spec)


CONC, CONC2, BAND, IRON, STEEL = "#93a2b1", "#a4b2bf", "#5d7286", "#3b414c", "#6a7b8a"
WOOD, WOOD2, CREAM, PERSIM, LID = "#a8784e", "#8b6040", "#f2e6cc", "#e8893a", "#c3cad0"
ICE, ICE2 = "#dcebf6", "#c6ddee"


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



def done(B, ang=40, at=None, yaw=0.0, shadows=True):
    """만들고, 필요하면 (x, y, z) 로 옮기고 yaw 도 돌림."""
    obs = K.smooth(B.build(shadows=shadows), ang)
    if at:
        for o in obs:
            o.location, o.rotation_euler = at, (0.0, 0.0, math.radians(yaw))
    return obs


# ------------------------------------------------------------------ 둥근 방 껍데기
# 벽을 따라가는 길 u: 0 = 화면 왼쪽(+x) 앞 끝 → 뒤 반원 → 화면 오른쪽(-x) 앞 끝
L0 = YF - CY
ARC = math.pi * R
UEND = 2 * L0 + ARC


def at_u(u):
    """길 u 의 (중심 x, 중심 y, 바깥 방향 x, y)."""
    if u <= L0:
        return 0.0, YF - u, 1.0, 0.0
    if u >= L0 + ARC:
        return 0.0, CY + (u - L0 - ARC), -1.0, 0.0
    a = (u - L0) / R
    return 0.0, CY, math.cos(a), -math.sin(a)


def u_ang(deg):
    """뒤쪽 반원에서 정면 뒤를 0도, 화면 왼쪽을 + 로 한 각도의 u."""
    return L0 + R * math.radians(90.0 - deg)


def u_y(y, side):
    """곧은 옆벽 위 y 의 u. side +1 = 화면 왼쪽."""
    return YF - y if side > 0 else L0 + ARC + (y - CY)


def prof(k=0.0, n=16):
    """벽 → 둥근 천장 단면 (r, z). k 만큼 안쪽으로."""
    out = [(R - k, -0.3), (R - k, 2.5), (R - k, WALL)]
    for i in range(1, n + 1):
        t = math.pi / 2 * i / n
        out.append(((R - k) * math.cos(t), WALL + (TOP - WALL - k) * math.sin(t)))
    return out


def dome_z(r, k=0.0):
    q = min(1.0, r / (R - k))
    return WALL + (TOP - WALL - k) * math.sqrt(max(0.0, 1 - q * q))


def shell(m):
    """안쪽 껍데기 한 장."""
    B = SB("fk_shell")
    vs, fs = B.parts.setdefault(m, ([], []))
    us = [L0 * i / 8 for i in range(8)] + [L0 + ARC * i / 60 for i in range(61)] + [L0 + ARC + L0 * i / 8 for i in range(1, 9)]
    pr = prof()
    for u in us:
        cx, cy, dx, dy = at_u(u)
        vs.extend((cx + r * dx, cy + r * dy, z) for r, z in pr)
    n = len(pr)
    for i in range(len(us) - 1):
        for j in range(n - 1):
            a, b = i * n + j, (i + 1) * n + j
            if j == n - 2 and L0 - 1e-6 <= us[i] < L0 + ARC - 1e-6:
                fs.append((a, b, a + 1))
            else:
                fs.append((a, b, b + 1, a + 1))
    return K.smooth(B.build(), 60)


def rib(B, u, m, w=0.95, d=0.42, r0=0.0):
    """벽에서 천장까지 이어지는 굵은 콘크리트 갈빗대 (단면은 모서리를 깎은 네모)."""
    cx, cy, dx, dy = at_u(u)
    tx, ty = -dy, dx
    a, b = prof(-0.12, 22), prof(d, 22)
    e = 0.12
    rg = []
    for (r1, z1), (r2, z2) in zip(a, b):
        if r2 < r0:
            break
        q = 1 - e / (d + 0.12)
        rm, zm = r1 + (r2 - r1) * q, z1 + (z2 - z1) * q
        f = lambda s, r, z: (cx + r * dx + s * tx, cy + r * dy + s * ty, z)                          # noqa: E731
        rg.append([f(-w / 2, r1, z1), f(-w / 2, rm, zm), f(-w / 2 + e, r2, z2), f(w / 2 - e, r2, z2), f(w / 2, rm, zm), f(w / 2, r1, z1)])
    loft(B, rg, m)


def band(B, u0, u1, z0, z1, d, m, e=0.05, back=0.1):
    """벽을 따라 도는 띠."""
    n = max(2, int(abs(u1 - u0) / 0.6))
    rg = []
    for i in range(n + 1):
        cx, cy, dx, dy = at_u(u0 + (u1 - u0) * i / n)
        f = lambda k, z: (cx + (R - k) * dx, cy + (R - k) * dy, z)                                   # noqa: E731
        rg.append([f(-back, z0), f(d - e, z0), f(d, z0 + e), f(d, z1 - e), f(d - e, z1), f(-back, z1)])
    loft(B, rg, m)


def pipe(B, u0, u1, z, k, r, m, m2):
    """벽을 따라 도는 굵은 관 + 이음 고리."""
    n = max(2, int(abs(u1 - u0) / 0.6))
    pts = []
    for i in range(n + 1):
        cx, cy, dx, dy = at_u(u0 + (u1 - u0) * i / n)
        pts.append((cx + (R - k) * dx, cy + (R - k) * dy, z))
    tube(B, pts, r, m, 18, 1)
    for i in range(1, n, 6):
        a, b = pts[i], pts[min(n, i + 1)]
        L = math.dist(a, b)
        d = [(q - p) / L for p, q in zip(a, b)]
        cyl(B, a, d, r + 0.1, 0.34, m2, sides=24)


def spot_u(u, k=0.0):
    """벽 위 자리 → (x, y, yaw도). yaw 로 돌리면 앞면(+y)이 방 안쪽을 봄."""
    cx, cy, dx, dy = at_u(u)
    return cx + (R - k) * dx, cy + (R - k) * dy, math.degrees(math.atan2(dx, -dy))


def ribbon(B, pts, m, k):
    """천장(둥근 뒤쪽)의 금: pts = [(각도, r, 반폭)] 을 잇는 굵은 띠. k 만큼 안쪽에 뜸."""
    rows = []
    for i, (a, r, w) in enumerate(pts):
        a0, r0, _ = pts[max(0, i - 1)]
        a1, r1, _ = pts[min(len(pts) - 1, i + 1)]
        q = lambda a, r: (r * math.sin(math.radians(a)), CY - r * math.cos(math.radians(a)))        # noqa: E731
        (x, y), (xa, ya), (xb, yb) = q(a, r), q(a0, r0), q(a1, r1)
        L = math.hypot(xb - xa, yb - ya) or 1.0
        nx, ny = -(yb - ya) / L, (xb - xa) / L
        ring = []
        for s in (-1, 1):
            X, Y = x + s * w * nx, y + s * w * ny
            for kk in ((k - 0.12, k) if s < 0 else (k, k - 0.12)):
                ring.append((X, Y, dome_z(math.hypot(X, Y - CY)) - kk))
        rows.append(ring)
    loft(B, rows, m)


# ------------------------------------------------------------------ 세간
def can(B, x, y, z, s=1.0, yaw=0.0):
    """통조림 (어디서나 같은 모양): 통통한 은회색 통 + 감빛 띠 + 크림 동그라미 하나. 높이 0.8*s."""
    lathe(B, x, y, curve([(0.30 * s, z), (0.36 * s, z + 0.05 * s), (0.36 * s, z + 0.75 * s), (0.31 * s, z + 0.8 * s), (0.27 * s, z + 0.76 * s), (0.02, z + 0.76 * s)], 2), P(LID, 0.4, 0.5), 28)
    lathe(B, x, y, [(0.3 * s, z + 0.14 * s), (0.405 * s, z + 0.15 * s), (0.405 * s, z + 0.65 * s), (0.3 * s, z + 0.66 * s)], P(PERSIM, 0.65, 0.2), 28)
    a = math.radians(yaw)
    n = (-math.sin(a), math.cos(a), 0.0)
    cyl(B, (x + n[0] * 0.3 * s, y + n[1] * 0.3 * s, z + 0.4 * s), n, 0.17 * s, 0.165 * s, P(CREAM), sides=24)


def crate(B, x, y, z, w, d, h, yaw=0.0):
    """나무 상자: 굵은 널 + 모서리 기둥."""
    plate(B, (x, y, z), w - 0.12, d - 0.12, h, P(WOOD), 0.05, 0.03, yaw=yaw)
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    for zz in (z + 0.08, z + h - 0.42):
        plate(B, (x, y, zz), w, d, 0.34, P(WOOD2), 0.06, 0.04, yaw=yaw)
    for sx in (-1, 1):
        for sy in (-1, 1):
            u, v = sx * (w / 2 - 0.1), sy * (d / 2 - 0.1)
            plate(B, (x + u * c - v * s, y + u * s + v * c, z - 0.02), 0.32, 0.32, h + 0.07, P(WOOD2), 0.06, 0.04, yaw=yaw)


def bunk(name, x, y, yaw, cols, open_low=False):
    """이층 침대 (길이 6.2, 깊이 2.7, 앞 = +y 를 yaw 만큼 돌린 쪽). 아래 매트 윗면 z 1.6, 위 매트 윗면 z 5.1."""
    B = SB(name)
    fr, mt, pl = P(STEEL, 0.5, 0.35), P("#d9d2c2", 0.95, 0.05), P("#f4eee0", 0.95, 0.05)
    L, D = 6.2, 2.7
    for sx in (-1, 1):
        for sy in (-1, 1):
            capsule(B, (sx * (L / 2 - 0.05), sy * (D / 2 - 0.05), 0.0), (sx * (L / 2 - 0.05), sy * (D / 2 - 0.05), 6.6), 0.17, fr, 16)
        for z in (2.3, 5.9):
            capsule(B, (sx * (L / 2 - 0.05), -D / 2, z), (sx * (L / 2 - 0.05), D / 2, z), 0.12, fr, 14)
    for i, z in enumerate((0.75, 4.25)):
        plate(B, (0, 0, z), L, D - 0.05, 0.32, fr, 0.12, 0.06)
        plate(B, (0, 0, z + 0.28), L - 0.4, D - 0.3, 0.57, mt, 0.3, 0.16)
        plate(B, (-L / 2 + 0.95, 0, z + 0.78), 1.15, 1.75, 0.46, pl, 0.4, 0.2)
        a, b = P(cols[i][0], 0.95, 0.05), P(cols[i][1], 0.95, 0.05)
        if i == 0 and open_low:                                                                  # 발치에 개어 둔 이불
            for k in range(2):
                plate(B, (L / 2 - 1.05, 0, z + 0.81 + 0.34 * k), 1.35 - 0.1 * k, 2.0, 0.4, a if k == 0 else b, 0.3, 0.16)
        else:
            plate(B, (0.85, 0.06, z + 0.6), L - 2.1, D + 0.02, 0.5, a, 0.4, 0.18)
            plate(B, (-1.0, 0.06, z + 0.72), 0.95, D + 0.1, 0.5, b, 0.3, 0.18)
            plate(B, (0.95, D / 2 - 0.12, z + 0.32), L - 2.5, 0.75, 0.2, a, 0.24, 0.08, "y+")          # 앞으로 늘어진 자락
    capsule(B, (-L / 2 + 0.3, D / 2 + 0.02, 5.55), (1.2, D / 2 + 0.02, 5.55), 0.11, fr, 14)          # 위층 난간
    capsule(B, (1.2, D / 2 + 0.02, 5.55), (1.2, D / 2 + 0.02, 4.5), 0.11, fr, 14)
    for s in (-1, 1):                                                                            # 사다리
        capsule(B, (2.15 + 0.5 * s, D / 2 + 0.34, 0.0), (2.15 + 0.5 * s, D / 2 + 0.2, 5.7), 0.11, P(WOOD, 0.7), 14)
    for k in range(4):
        capsule(B, (1.65, D / 2 + 0.31 - 0.03 * k, 0.95 + 1.15 * k), (2.65, D / 2 + 0.31 - 0.03 * k, 0.95 + 1.15 * k), 0.1, P(WOOD, 0.7), 12)
    done(B, 45, (x, y, 0.0), yaw)


def steel_door(x, y, yaw):
    """창고로 가는 두꺼운 철문 (폭 3.9 높이 7.4): 굵은 틀 + 둥근 모서리 문 + 손바퀴 + 굵은 빗장."""
    B = SB("fk_door")
    fr, d1, d2, br = P(BAND, 0.7), P("#6f8796", 0.5, 0.35), P("#5b7282", 0.5, 0.35), P("#c79a4a", 0.45, 0.45)
    plate(B, (0, -1.3, 3.75), 5.1, 8.3, 1.75, fr, 0.7, 0.14, "y+")
    plate(B, (0, 0.38, 3.65), 4.0, 7.5, 0.34, d1, 0.55, 0.1, "y+")
    for z, h in ((1.65, 2.3), (6.15, 1.5)):
        plate(B, (0, 0.66, z), 3.0, h, 0.16, d2, 0.3, 0.06, "y+")
    for z in (1.4, 5.9):                                                                         # 경첩
        cyl(B, (1.98, 0.62, z - 0.45), (0, 0, 1), 0.24, 0.9, P(IRON, 0.6, 0.3), sides=20)
    cyl(B, (0, 0.6, 4.1), (0, 1, 0), 0.34, 0.5, P(IRON, 0.6, 0.3), sides=28)
    torus(B, (0, 1.1, 4.1), 0.86, 0.13, br, "y", 40, 12)
    for k in range(3):
        a = math.pi * k / 3 + 0.3
        capsule(B, (0.84 * math.cos(a), 1.1, 4.1 + 0.84 * math.sin(a)), (-0.84 * math.cos(a), 1.1, 4.1 - 0.84 * math.sin(a)), 0.09, br, 12)
    ball(B, (0, 1.12, 4.1), 0.22, 0.2, 0.22, br, 18, 11)
    for sx in (-1, 1):
        for z in (0.5, 2.6, 4.9, 7.1):
            ball(B, (sx * 2.28, 0.45, z), 0.15, 0.11, 0.15, P(STEEL, 0.5, 0.35), 14, 9)
    done(B, 40, (x, y, 0.0), yaw)


def storm_window(x, y, z, yaw, lk, r=1.35):
    """작은 둥근 창: 굵은 틀 + 불투명한 눈보라 하늘 + 비스듬히 지나가는 굵은 눈송이 (48프레임 반복)."""
    c, e = {"day": ("#d6e4f0", 1.05), "eve": ("#5f78b4", 0.8), "night": ("#4a62a4", 0.75)}[lk]
    B = SB("fk_win")
    cyl(B, (0, -0.9, z), (0, 1, 0), r + 0.02, 1.0, glow(c, e), sides=48)
    torus(B, (0, 0.42, z), r + 0.2, 0.32, P(BAND, 0.7), "y", 56, 16)
    cyl(B, (0, -1.0, z), (0, 1, 0), r + 0.42, 1.06, P(BAND, 0.7), sides=56)
    for k in range(6):
        a = math.pi / 3 * k + 0.5
        ball(B, ((r + 0.24) * math.cos(a), 0.74, z + (r + 0.24) * math.sin(a)), 0.13, 0.09, 0.13, P("#c79a4a", 0.45, 0.45), 14, 9)
    done(B, 40, (x, y, 0.0), yaw)
    ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    fm = glow({"day": "#ffffff", "eve": "#c4d2f0", "night": "#b0c2ea"}[lk], {"day": 1.25, "eve": 0.95, "night": 0.9}[lk])
    for i in range(7):
        G = SB("fk_wflake%d" % i)
        s = (0.17, 0.13, 0.2, 0.15)[i % 4]
        ball(G, (0, 0, 0), s, 0.06, s, fm, 16, 10)
        v = -0.75 + 1.5 * ((i * 0.382 + 0.1) % 1.0)
        h = 0.92 * math.sqrt(max(0.05, 1.21 - v * v))
        f = "((frame*%d/48+%.3f)-floor(frame*%d/48+%.3f))" % (1 + i % 2, i * 0.29, 1 + i % 2, i * 0.29)
        for o in G.build(shadows=False):
            o.rotation_euler = (0, 0, math.radians(yaw))
            u = "(%.3f-%.3f*%s)" % (h, 2 * h, f)
            drive(o, "location", "%.4f+%.4f*%s" % (x - 0.22 * sa, ca, u), 0)
            drive(o, "location", "%.4f+%.4f*%s" % (y + 0.22 * ca, sa, u), 1)
            drive(o, "location", "%.4f-0.35*%s" % (z + v + 0.17, f), 2)
            for k in range(3):
                drive(o, "scale", "0.001+min(1,4*sin(pi*%s))" % f, k)


def stove(x, y, lk):
    """통통한 무쇠 난로: 둥근 배 + 빛나는 앞 문 + 연통 + 주전자. 약한 불 48프레임 반복."""
    B = SB("fk_stove")
    ir, ir2, br = P(IRON, 0.55, 0.35), P("#4b525e", 0.55, 0.35), P("#c79a4a", 0.45, 0.45)
    lathe(B, x, y, curve([(2.15, -0.1), (2.2, 0.16), (2.1, 0.3), (0.05, 0.3)], 2), P("#8a7f7a", 0.95), 48)                 # 돌 받침
    for a in (45, 135, 225, 315):
        capsule(B, (x + 0.85 * math.cos(math.radians(a)), y + 0.85 * math.sin(math.radians(a)), 1.0), (x + 1.15 * math.cos(math.radians(a)), y + 1.15 * math.sin(math.radians(a)), 0.36), 0.16, ir, 14)
    lathe(B, x, y, curve([(0.05, 0.75), (0.8, 0.78), (1.15, 1.05), (1.5, 1.9), (1.52, 2.5), (1.22, 3.3), (0.95, 3.75), (0.98, 3.95), (0.05, 4.0)], 5), ir, 48)
    for r, z in ((1.24, 1.08), (1.27, 3.28)):
        torus(B, (x, y, z), r, 0.11, ir2, "z", 48, 12)
    lathe(B, x, y, [(1.0, 3.92), (1.26, 3.96), (1.26, 4.12), (1.18, 4.18), (0.05, 4.18)], ir2, 48)
    plate(B, (x, y + 1.18, 2.15), 1.75, 1.45, 0.52, ir2, 0.35, 0.08, "y+")                                 # 문 틀
    plate(B, (x, y + 1.5, 2.15), 1.4, 1.1, 0.26, glow("#ff9a3a", 1.5), 0.25, 0.04, "y+")
    for k in (-1, 0, 1):
        capsule(B, (x + 0.42 * k, y + 1.83, 1.72), (x + 0.42 * k, y + 1.83, 2.58), 0.085, ir, 12)
    ball(B, (x + 0.98, y + 1.62, 2.15), 0.15, 0.15, 0.15, br, 16, 10)
    zt = dome_z(math.hypot(x, y - 0.75 - CY))
    tube(B, [(x, y - 0.35, 4.1), (x, y - 0.35, 6.0), (x, y - 0.35, zt + 0.3)], 0.42, ir2, 28, 4)
    for z in (5.4, 8.2):
        torus(B, (x, y - 0.35, z), 0.44, 0.11, ir, "z", 36, 12)
    torus(B, (x, y - 0.35, zt - 0.12), 0.62, 0.2, P(BAND, 0.7), "z", 36, 12)
    kx, ky, kz = x + 0.5, y + 0.42, 4.18                                                          # 주전자
    kt = P("#c0573f", 0.45, 0.35)
    lathe(B, kx, ky, curve([(0.42, kz), (0.52, kz + 0.1), (0.5, kz + 0.42), (0.32, kz + 0.68), (0.05, kz + 0.72)], 4), kt, 32)
    ball(B, (kx, ky, kz + 0.78), 0.1, 0.1, 0.1, P(CREAM), 14, 9)
    capsule(B, (kx + 0.4, ky + 0.12, kz + 0.32), (kx + 0.78, ky + 0.2, kz + 0.62), 0.09, kt, 12)
    torus(B, (kx, ky, kz + 0.66), 0.4, 0.06, P(IRON, 0.6, 0.3), "y", 30, 10)
    done(B)
    for i, (dx, q) in enumerate(((-0.36, 0.5), (0.02, 0.66), (0.38, 0.46))):                          # 불꽃 (창살 뒤)
        G = SB("fk_fl%d" % i)
        lathe(G, 0, 0, curve([(0.05, 0.0), (0.34, 0.1), (0.42, 0.36), (0.32, 0.74), (0.16, 1.1), (0.03, 1.4)], 4), glow("#ffe07a", 2.4), 28)
        for o in G.build(shadows=False):
            o.location, o.scale = (x + dx, y + 1.74, 1.68), (q, 0.1, q)
            drive(o, "scale", "%.3f*(1+0.16*sin(frame*2*pi*%d/48+%.2f)+0.07*sin(frame*2*pi*5/48+%.2f))" % (q, 2 + i % 2, 1.9 * i, i), 2)
    L = K.light((x, y + 3.0, 2.4), "#ff9a4c", {"day": 90.0, "eve": 150.0, "night": 520.0}[lk], 0.9)
    L.data.use_shadow = lk == "night"
    e = L.data.energy
    drive(L.data, "energy", "%.1f*(1+0.05*sin(frame*2*pi*3/48)+0.03*sin(frame*2*pi*5/48+1))" % e)


def hang_lamp(x, y, z, lk):
    """매달린 노란 등불 하나: 굵은 줄 + 넓은 법랑 갓 + 둥근 전구. 48프레임에 한 번 아주 살짝 흔들림."""
    zt = TOP - 0.1
    B = SB("fk_lamp")
    H = zt - z
    capsule(B, (0, 0, 0), (0, 0, -H + 1.1), 0.09, P(IRON, 0.7), 12)
    lathe(B, 0, 0, curve([(0.16, -H + 1.25), (0.34, -H + 1.12), (0.42, -H + 0.86), (1.1, -H + 0.5), (1.55, -H + 0.12), (1.6, -H + 0.02), (1.48, -H + 0.02), (1.0, -H + 0.38), (0.05, -H + 0.6)], 4), P("#d99a34", 0.5, 0.3), 56)
    torus(B, (0, 0, -H + 0.04), 1.55, 0.075, P(CREAM, 0.6), "z", 56, 10)
    on = lk != "night"
    ball(B, (0, 0, -H + 0.05), 0.55, 0.55, 0.58, glow("#ffe08a", 2.6 if lk == "eve" else 2.0) if on else P("#cdbf98", 0.4, 0.4), 32, 20)
    for o in done(B, 50, shadows=False):
        o.location = (x, y, zt)
        for q in (0, 1):
            drive(o, "rotation_euler", "%.3f*sin(frame*2*pi/48+%.2f)" % ((0.012, 0.02)[q], 1.2 * q), q)
    if on:
        ld = S.bpy.data.lights.new("fk_beam", "SPOT")                                           # 아래로 퍼지는 빛 (가장자리 부드럽게)
        ld.energy, ld.color, ld.spot_size, ld.spot_blend, ld.shadow_soft_size = 2000.0 if lk == "eve" else 900.0, S.hexcol("#ffd27a")[:3], math.radians(156), 1.0, 0.7
        S._link(S.bpy.data.objects.new("fk_beam", ld)).location = (x, y, z - 0.2)
        K.light((x, y, z - 0.9), "#ffd27a", 260.0 if lk == "eve" else 120.0, 1.1).data.use_shadow = False


def frost(B, pts):
    """성에: 벽에 붙은 납작한 물결 모양 얼음 조각 두 겹. pts = [(u, z, 폭, 높이)]."""
    for i, (u, z, w, h) in enumerate(pts):
        x, y, yaw = spot_u(u)
        ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        for j, (q, d, c) in enumerate(((1.0, 0.07, ICE2), (0.68, 0.13, ICE))):
            pts2 = []
            for k in range(60):
                a = 2 * math.pi * k / 60
                r = q * (1 + 0.16 * math.cos(5 * a + i) + 0.09 * math.cos(3 * a + 2 * i + j))
                pts2.append((w * r * math.cos(a), h * r * math.sin(a)))
            rg = []
            for n, e in ((-0.1, 1.0), (d - 0.03, 1.0), (d, 0.95)):
                ring = []
                for v, zz in pts2:
                    n2 = n + v * v * e * e / (2 * R)                                                  # 둥근 벽을 따라 휨
                    n2 = n2 if L0 < u < L0 + ARC else n
                    ring.append((x - v * e * ca - n2 * sa, y - v * e * sa + n2 * ca, z + zz * e))
                rg.append(ring)
            loft(B, rg, P(c, 0.6, 0.3))


def coat(B, x, z, c, c2, L):
    """옷걸이에 걸린 두꺼운 외투."""
    m, f = P(c, 0.95, 0.05), P(c2, 0.95, 0.05)
    oval = K.oval
    loft(B, [oval(x, 0.5, z - L, 0.78, 0.3, 30, 3.0), oval(x, 0.5, z - L + 0.12, 0.84, 0.36, 30, 3.0), oval(x, 0.48, z - L * 0.45, 0.66, 0.34, 30, 2.6), oval(x, 0.45, z - 0.4, 0.66, 0.3, 30, 2.4), oval(x, 0.42, z - 0.06, 0.3, 0.22, 30, 2.0)], m)
    for s in (-1, 1):
        capsule(B, (x + s * 0.55, 0.5, z - 0.5), (x + s * 0.86, 0.55, z - L * 0.72), 0.24, m, 16)
        ball(B, (x + s * 0.87, 0.55, z - L * 0.74), 0.27, 0.27, 0.2, f, 16, 10)
    torus(B, (x, 0.48, z - 0.14), 0.3, 0.17, f, "z", 28, 12)


def table():
    """긴 식탁 (0, 1): 폭 8, 깊이 2.2, 윗면 z 2.2. 뒤쪽 긴 의자 (앉는 면 1.2), 양 끝 둥근 걸상."""
    B = SB("fk_table")
    tp, lg = P("#b98a5c", 0.7, 0.18), P(WOOD2, 0.75)
    for k in range(3):                                                                           # 굵은 널 셋
        plate(B, (0, 1 - 0.735 + 0.735 * k, 1.92), 8.0, 0.7, 0.28, tp, 0.08, 0.05)
    for x in (-3.0, 0.0, 3.0):
        plate(B, (x, 1.0, 1.72), 0.5, 2.0, 0.26, lg, 0.08, 0.05)
    for x in (-3.72, 3.72):
        plate(B, (x, 1.86, 0.0), 0.36, 0.36, 1.98, lg, 0.1, 0.05)
    plate(B, (0, 1.78, 1.38), 7.2, 0.56, 0.16, lg, 0.1, 0.04, "y+")
    plate(B, (0, 1.78, 0.5), 7.2, 0.3, 0.16, lg, 0.1, 0.04, "y+")
    plate(B, (0, -0.8, 0.96), 8.2, 1.15, 0.24, tp, 0.16, 0.06)                                     # 긴 의자
    for x in (-3.86, 3.86):
        plate(B, (x, -0.95, 0.0), 0.3, 0.8, 1.0, lg, 0.08, 0.05)
    plate(B, (0, -1.22, 0.62), 7.6, 0.36, 0.16, lg, 0.08, 0.04, "y+")
    for s in (-1, 1):                                                                            # 걸상
        lathe(B, s * 4.8, 1.0, curve([(0.05, 0.94), (0.72, 0.95), (0.78, 1.04), (0.74, 1.2), (0.05, 1.2)], 2), tp, 40)
        for a in (45, 135, 225, 315):
            c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
            capsule(B, (s * 4.8 + 0.4 * c, 1 + 0.4 * q, 1.0), (s * 4.8 + 0.56 * c, 1 + 0.56 * q, 0.1), 0.1, lg, 12)
    done(B)
