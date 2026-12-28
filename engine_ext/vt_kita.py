# -*- coding: utf-8 -*-
"""40편 "도둑 100명이 갇힌 금고" 세트A(커다란 둥근 금고 안 vt_vault) 공용 부품 + 룩 (engine_ext, 2026-12).

전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음, 글씨·상표 없음, 지어낸 금고).
render/ 에 복사해서 setlib/vt_vault 와 vt_doors(문 소품) 가 import 한다. import 되면 LOOKS 에 룩을 등록한다. (36편 fk_kita, 38편 kk_kita 필요)

룩: vt_vault_night vt_vault_dark vt_vault_dawn vt_vault_blue vt_vault_warm
반짝임 방지: 붙는 부품은 0.04 이상 띄우거나 파묻음. 가는 선·촘촘한 격자·작은 점·반투명 재질 없음.
"""
import math

import fk_kita as W
import kk_kita as A
import sets as S

PK, K = W.PK, W.K
M, glow, SB, ball, cyl, loft, drive = W.M, W.glow, W.SB, W.ball, W.cyl, W.loft, W.drive
lathe, curve, tube, torus, capsule, plate, done = W.lathe, W.curve, W.tube, W.torus, W.capsule, W.plate, W.done
shape, spot, blot = A.shape, A.spot, A.blot

R, CZ, YB, YF = 10.5, 6.0, -8.0, 26.0            # 둥근 방: 반지름, 가운데 높이, 뒤벽 y, 앞벽 y
FX = math.sqrt(R * R - CZ * CZ)                  # 바닥 반폭 8.62
DW, DH, DR = 8.0, 10.5, 1.9                      # 문구멍 폭, 높이, 위 모서리 둥글기
RIBS = (-7.3, -1.2, 5.0, 11.2, 17.4, 23.6)
WINDOW = (-4.3 + 0.0, 32.0)                      # 둥근 창: 화면 왼쪽 벽, (y, 각도)
_DOF = ((18.0, 0.0), (10.0, 2.5), (5.5, 5.0))
_OFF = dict(energy=0.0, elev=60.0, az=-30.0, color="#ffffff", angle=1.0, shadow=False)

STEEL, STEEL2, STEEL3, BRASS, BRASS2, CREAM = "#23636a", "#1b4f58", "#2f7a80", "#d3a246", "#a97a30", "#f6e9cc"


def _look(name, **kw):
    d = dict(exposure=0.16, sat=1.08, contrast=0.05, lift=(0.003, 0.002, 0.005), bloom=0.38, bloom_threshold=0.9, bloom_size=0.58,
             haze=None, dof=_DOF, sun=dict(_OFF), no_stars=True, sky=[(0.0, "#f6e9cc"), (1.0, "#e8d4a8")], clouds=[(0.5, "#f6e9cc"), (0.8, "#fff6e0")])
    d.update(kw)
    S.LOOKS[name] = d


_look("vt_vault_night", vt="night", night=True, ambient=dict(color="#8f94a4", strength=0.6))
_look("vt_vault_dark", vt="dark", night=True, exposure=0.1, sat=1.06, lift=(0.0, 0.002, 0.008), ambient=dict(color="#4c6c94", strength=0.5))
_look("vt_vault_dawn", vt="dawn", exposure=0.12, lift=(0.008, 0.003, 0.002), ambient=dict(color="#c8a8a8", strength=0.64), sky=[(0.0, "#ffd9b0"), (1.0, "#ffb890")])
_look("vt_vault_blue", vt="blue", exposure=0.12, sat=0.9, lift=(0.002, 0.004, 0.012), bloom=0.28, ambient=dict(color="#8296b4", strength=0.66))
_look("vt_vault_warm", vt="warm", exposure=0.16, sat=1.1, lift=(0.008, 0.004, 0.0), bloom=0.42, ambient=dict(color="#b8a48c", strength=0.62))


def P(color, rough=0.85, spec=0.12):
    return M("vt_" + color[1:] + ("" if rough == 0.85 else "_%d" % round(rough * 100)), color, rough, spec=spec)


def br():
    return P(BRASS, 0.42, 0.5)


def br2():
    return P(BRASS2, 0.45, 0.45)


# ------------------------------------------------------------------ 문구멍 모양
def door_out(k=0.0, z0=0.0, seg=10):
    """문구멍 바깥선 (x, z). k 만큼 크게. 아래는 바닥(z0), 위 두 모서리는 둥글게. 오른쪽 아래에서 시계 반대로."""
    h, r, w = DH + k, DR + k * 0.6, DW / 2 + k
    out = [(w, z0)]
    out += [(w - r + r * math.cos(math.pi / 2 * i / seg), h - r + r * math.sin(math.pi / 2 * i / seg)) for i in range(seg + 1)]
    out += [(-w + r - r * math.sin(math.pi / 2 * i / seg), h - r + r * math.cos(math.pi / 2 * i / seg)) for i in range(seg + 1)]
    return out + [(-w, z0)]


def along(pts, step):
    """꺾은선을 따라 고르게 놓인 점."""
    L = [0.0]
    for p, q in zip(pts, pts[1:]):
        L.append(L[-1] + math.dist(p, q))
    n = max(1, round(L[-1] / step))
    out, j = [], 0
    for i in range(n + 1):
        s = L[-1] * i / n
        while j < len(pts) - 2 and L[j + 1] < s:
            j += 1
        t = (s - L[j]) / max(1e-6, L[j + 1] - L[j])
        out.append(tuple(a + (b - a) * t for a, b in zip(pts[j], pts[j + 1])))
    return out


def back_wall(m):
    """문구멍이 뚫린 둥근 뒤벽 (y -9 .. -8)."""
    B = SB("vt_back")
    hole = []
    o = door_out(0.0, -0.4)
    for p, q in zip(o, o[1:] + o[:1]):                                                      # 문구멍 둘레를 촘촘히
        n = max(1, int(math.dist(p, q) / 0.7))
        hole += [(p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n) for i in range(n)]
    out = []
    for x, z in hole:                                                                       # 가운데에서 바깥 원까지 뻗음
        dx, dz = x, z - 5.0
        L = math.hypot(dx, dz)
        dx, dz = dx / L, dz / L
        b = dz * (5.0 - CZ)
        t = -b + math.sqrt(b * b - (5.0 - CZ) ** 2 + (R + 0.25) ** 2)
        if dz < 0:
            t = min(t, -5.6 / dz)
        out.append((t * dx, 5.0 + t * dz))
    rings = [[(x, YB, z) for x, z in out], [(x, YB, z) for x, z in hole], [(x, YB - 1.0, z) for x, z in hole], [(x, YB - 1.0, z) for x, z in out]]
    vs, fs = B.parts.setdefault(m, ([], []))
    n = len(hole)
    for r in rings:
        vs.extend(r)
    for k in range(3):
        for i in range(n):
            a, b = k * n + i, k * n + (i + 1) % n
            fs.append((a, b, b + n, a + n))
    K.smooth(B.build(), 30)


def ring_pts(k=0.0, n=48):
    """방 둘레 (바닥 위 부분만) (x, z), 안쪽으로 k."""
    r = R - k
    a0 = math.asin(-(CZ + 0.3) / r)
    return [(r * math.cos(a0 + (math.pi - 2 * a0) * i / n), CZ + r * math.sin(a0 + (math.pi - 2 * a0) * i / n)) for i in range(n + 1)]


def shell(m):
    """둥근 몸통 (y YB-0.2 .. YF+0.2)."""
    B = SB("vt_shell")
    vs, fs = B.parts.setdefault(m, ([], []))
    pr = ring_pts(0.0, 64)
    ys = [YB - 0.2 + (YF - YB + 0.4) * i / 24 for i in range(25)]
    for y in ys:
        vs.extend((x, y, z) for x, z in pr)
    n = len(pr)
    for i in range(24):
        for j in range(n - 1):
            a, b = i * n + j, (i + 1) * n + j
            fs.append((a, b, b + 1, a + 1))
    K.smooth(B.build(), 60)


def hoop(B, y, w, d, m, e=0.12):
    """방을 두르는 굵은 테."""
    sec = [(-w / 2, -0.12), (-w / 2, d - e), (-w / 2 + e, d), (w / 2 - e, d), (w / 2, d - e), (w / 2, -0.12)]
    rs = [ring_pts(k) for _, k in sec]
    loft(B, [[(rs[j][i][0], y + sec[j][0], rs[j][i][1]) for j in range(6)] for i in range(len(rs[0]))], m)


def rivets(B, y, k, m, r=0.24, step=1.55):
    for x, z in along(ring_pts(k, 96), step):
        if z > 0.5:
            ball(B, (x, y, z), r, r * 0.95, r, m, 18, 11)


def steel_mat():
    def mk(nm):
        n = K.Nodes(nm, 0.5, 0.3)
        mm = n.math
        col = n.blotch("#27696f", "#1f5961", 0.16)
        return n.done(n.mix(PK.D.ramp01(n, n.z, 4.0, 15.0), col, "#1a4a55"))
    return K.cached("vt_steel", mk)


def floor_mat():
    """반질한 큰 판 바닥 + 가운데 넓은 놋쇠빛 띠 (재질 안의 색만)."""
    def mk(nm):
        n = K.Nodes(nm, 0.38, 0.4)
        mm = n.math
        ramp = lambda v, a, b: PK.D.ramp01(n, v, a, b)                                      # noqa: E731
        cell = lambda v: mm("FLOOR", mm("DIVIDE", mm("ADD", v, 2.2), 4.4))                    # noqa: E731
        col = n.mix(mm("FLOORED_MODULO", mm("ADD", cell(n.x), cell(n.y)), 2.0), "#4d7f82", "#437276")
        for v in (n.x, n.y):
            f = mm("ABSOLUTE", mm("SUBTRACT", mm("FLOORED_MODULO", mm("DIVIDE", mm("ADD", v, 2.2), 4.4), 1.0), 0.5))
            col = n.mix(ramp(f, 0.476, 0.486), col, "#2c5359")
        r = mm("SQRT", mm("ADD", mm("MULTIPLY", n.x, n.x), mm("MULTIPLY", mm("SUBTRACT", n.y, 3.0), mm("SUBTRACT", n.y, 3.0))))
        for e, c in ((6.3, "#b98c42"), (5.75, "#3a686c"), (5.45, "#b98c42"), (5.2, "#558a8b")):
            col = n.mix(ramp(r, e - 0.03, e + 0.03), c, col)
        return n.done(col)
    return K.cached("vt_floor", mk)


# ------------------------------------------------------------------ 살림
def shelf(B, x, y, yaw, w=3.2, h=5.6, d=1.15, n=3):
    """텅 빈 강철 선반: 굵은 기둥 넷, 판 n+1 장, 놋쇠 앞 테. 뒤가 벽 쪽. yaw 0 = 앞이 +y."""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    at = lambda u, v, z: (x + u * c - v * s, y + u * s + v * c, z)                            # noqa: E731
    fm, pm = P("#345c66", 0.55, 0.28), P("#4a7f86", 0.55, 0.28)
    for u in (-w / 2 + 0.14, w / 2 - 0.14):
        for v in (-d / 2 + 0.14, d / 2 - 0.14):
            cyl(B, at(u, v, 0.0), (0, 0, 1), 0.14, h, fm, sides=18)
            ball(B, at(u, v, h + 0.05), 0.2, 0.2, 0.2, br(), 18, 11)
    for i in range(n + 1):
        z = 0.35 + (h - 0.75) * i / n
        plate(B, at(0, 0, z), w, d, 0.2, pm, 0.12, 0.05, "z+", yaw)
        q = (0, d / 2 + 0.05)
        capsule(B, at(-w / 2 + 0.1, q[1], z + 0.1), at(w / 2 - 0.1, q[1], z + 0.1), 0.115, br(), 14)


def pedestal(B, x, y, s=1.0):
    """빈 받침대: 기둥 위에 우묵한 벨벳 방석 (보물 자리만 남음). 높이 약 2.5*s."""
    lathe(B, x, y, curve([(0.95 * s, -0.05), (0.98 * s, 0.2 * s), (0.78 * s, 0.4 * s), (0.55 * s, 0.75 * s), (0.5 * s, 1.5 * s), (0.7 * s, 1.85 * s), (0.88 * s, 1.95 * s), (0.88 * s, 2.15 * s), (0.05, 2.15 * s)], 4), P("#e3d3ae", 0.6, 0.25), 40)
    torus(B, (x, y, 0.42 * s), 0.78 * s, 0.1 * s, br(), "z", 40, 12)
    torus(B, (x, y, 2.05 * s), 0.87 * s, 0.08 * s, br(), "z", 40, 12)
    lathe(B, x, y, curve([(0.7 * s, 2.12 * s), (0.78 * s, 2.28 * s), (0.66 * s, 2.44 * s), (0.36 * s, 2.36 * s), (0.02, 2.32 * s)], 4), P("#8a3f5c", 0.95, 0.05), 36)


def globe(B, G, x, y, z, s, on):
    """둥근 유리 등 + 놋쇠 갓과 살. 가운데 (x, y, z)."""
    lathe(G, x, y, curve([(0.05, z - 0.62 * s), (0.4 * s, z - 0.5 * s), (0.62 * s, z), (0.45 * s, z + 0.42 * s), (0.2 * s, z + 0.55 * s)], 5), glow({2: "#ffc45c", 1: "#d8923c"}[on], 1.6 if on == 2 else 0.7) if on else P("#ead9b4", 0.5, 0.3), 36)
    lathe(B, x, y, curve([(0.52 * s, z + 0.4 * s), (0.56 * s, z + 0.5 * s), (0.3 * s, z + 0.78 * s), (0.12 * s, z + 0.95 * s), (0.02, z + 0.96 * s)], 3), br(), 32)
    torus(B, (x, y, z - 0.02 * s), 0.66 * s, 0.07 * s, br(), "z", 36, 10)
    ball(B, (x, y, z - 0.66 * s), 0.16 * s, 0.16 * s, 0.13 * s, br(), 18, 11)


def wall_lamp(B, G, x, z, on):
    """뒤벽에 붙은 등 (앞은 +y)."""
    y = YB
    cyl(B, (x, y - 0.1, z + 1.0), (0, 1, 0), 0.42, 0.28, br2(), sides=30)
    tube(B, [(x, y + 0.1, z + 1.0), (x, y + 0.6, z + 1.35), (x, y + 1.0, z + 1.2), (x, y + 1.05, z + 0.85)], 0.11, br(), 14, 6)
    globe(B, G, x, y + 1.05, z, 0.92, on)


def pendant(B, G, y, z, on):
    """천장에서 내려온 큰 등."""
    capsule(B, (0, y, z + 1.2), (0, y, CZ + R), 0.12, br2(), 14)
    lathe(B, 0, y, curve([(1.5, z + 0.55), (1.55, z + 0.68), (1.1, z + 1.1), (0.4, z + 1.45), (0.05, z + 1.5)], 4), P(STEEL3, 0.5, 0.35), 48)
    torus(B, (0, y, z + 0.62), 1.52, 0.11, br(), "z", 48, 12)
    globe(B, G, 0.0, y, z, 1.05, on)


def boxes(B, x0, z0, nx, nz, y, w=2.0, h=1.55, open_at=()):
    """앞벽의 작은 금고 서랍 (앞은 -y): 손잡이 하나씩. open_at 은 열려서 빈 칸."""
    for i in range(nx):
        for j in range(nz):
            x, z = x0 + (i - (nx - 1) / 2) * (w + 0.16), z0 + j * (h + 0.16)
            if (i, j) in open_at:
                plate(B, (x, y + 0.02, z), w - 0.1, h - 0.1, 0.1, P("#12343c", 0.8), 0.14, 0.03, "y-")
                continue
            plate(B, (x, y + 0.02, z), w, h, 0.26, P((STEEL3, "#2a6e75")[(i + j) % 2], 0.5, 0.3), 0.16, 0.07, "y-")
            cyl(B, (x, y - 0.2, z), (0, -1, 0), 0.24, 0.16, br(), sides=26)


def porthole(yy, deg, k):
    """옆벽 높은 곳의 둥근 창 (화면 왼쪽, +x). 살구빛 새벽이면 밝게 빛남."""
    a = math.radians(deg)
    c = ((R - 0.02) * math.cos(a), yy, CZ + (R - 0.02) * math.sin(a))
    n = (-math.cos(a), 0.0, -math.sin(a))                                                  # 방 안쪽
    u = (0.0, 1.0, 0.0)
    v = (n[1] * u[2] - n[2] * u[1], n[2] * u[0] - n[0] * u[2], n[0] * u[1] - n[1] * u[0])
    at = lambda p, q, d: tuple(c[i] + u[i] * p + v[i] * q + n[i] * d for i in range(3))       # noqa: E731
    B, G = SB("vt_port"), SB("vt_portg")
    r0 = 1.75
    circ = lambda r, d, m=56: [at(r * math.cos(2 * math.pi * i / m), r * math.sin(2 * math.pi * i / m), d) for i in range(m)]     # noqa: E731
    e, col = {"dawn": (1.35, "#ffc894"), "warm": (1.0, "#ffd89a"), "blue": (0.8, "#a8bcd8"), "night": (0.55, "#5a78b4"), "dark": (0.35, "#40588c")}[k]
    loft(G, [circ(r0 + 0.1, 0.12), circ(r0 + 0.1, 0.24), circ(0.05, 0.26)], glow(col, e))
    loft(B, [circ(r0 + 0.75, -0.3), circ(r0 + 0.75, 0.45), circ(r0 + 0.6, 0.62), circ(r0 + 0.15, 0.62), circ(r0, 0.5), circ(r0, 0.1)], br())
    for i in range(10):
        t = 2 * math.pi * i / 10
        q = at((r0 + 0.4) * math.cos(t), (r0 + 0.4) * math.sin(t), 0.64)
        ball(B, q, 0.17, 0.17, 0.17, br2(), 16, 10)
    for i in range(2):
        t = math.pi / 2 * i
        capsule(B, at(r0 * math.cos(t), r0 * math.sin(t), 0.4), at(-r0 * math.cos(t), -r0 * math.sin(t), 0.4), 0.12, br2(), 14)
    done(B, 45)
    G.build(shadows=False)
    return c


# ------------------------------------------------------------------ 빛
def lights(k):
    def top(c, e, sh=True):
        for i, y in enumerate((3.0, 16.0)):
            a = K.area((0.0, y, 12.6), c, e * (1.0 if i == 0 else 0.85), size=8.0)
            a.data.use_shadow = sh and i == 0
            a.data.specular_factor = 0.0                                            # 반질한 바닥에 하얀 얼룩이 비치지 않게
    fill, back = {"night": (("#ffdcb4", 1.5), ("#ffd8b0", 1.0)), "dark": (("#f0e4e0", 1.15), ("#c8d4ec", 0.8)), "dawn": (("#ffeede", 1.15), ("#ffdcc8", 0.9)),
                  "blue": (("#e4ecf8", 1.2), ("#d0dcf0", 0.95)), "warm": (("#fff0d4", 1.35), ("#ffe0b4", 1.05))}[k]
    top(*{"night": ("#ffd296", 520.0), "dark": ("#7c9cd0", 260.0), "dawn": ("#ffd8c0", 380.0), "blue": ("#a8c0e4", 480.0), "warm": ("#ffd890", 700.0)}[k])
    K.front_fill(fill[0], fill[1], 12.0).data.specular_factor = 0.0
    S.sun(back[1], 12.0, 180.0, back[0], 20.0, False).data.specular_factor = 0.0
    e = {"night": 300.0, "warm": 300.0, "dark": 60.0}.get(k, 0.0)
    if e:
        for s in (-1, 1):
            K.light((s * 6.4, YB + 1.9, 7.0), "#ffb04c", e, 0.9).data.use_shadow = False
    if k == "dawn":                                                                       # 둥근 창에서 비스듬히 드는 살구빛
        spot((7.5, WINDOW[0] + 0.3, 11.2), (-2.6, 3.4, 0.0), "#ff8c54", 19000.0, 36, 0.45, 0.6)
        K.light((7.4, WINDOW[0], 10.4), "#ffbc84", 260.0, 1.2).data.use_shadow = False
    elif k == "blue":
        spot((7.5, WINDOW[0] + 0.3, 11.2), (-2.6, 3.4, 0.0), "#b4ccf4", 2600.0, 34, 0.6, 0.6)
    # 문 밖 복도의 크림색 빛: 문이 닫히면 문에 막히고, 열리면 들어옴
    spot((0.0, YB - 17.2, 9.4), (0.0, 1.0, 0.4), "#fff0cc", {"dark": 6500.0}.get(k, 7500.0), 46, 0.6, 0.6).data.specular_factor = 0.03
