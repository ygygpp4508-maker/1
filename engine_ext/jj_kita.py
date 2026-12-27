# -*- coding: utf-8 -*-
"""38편 "죽은 척만 하는 최강 헌터" 세트A(헌터 협회 추모관 jj_hall) 공용 부품 + 룩 (engine_ext, 2026-12).

전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음, 글씨·상표·종교 문양 없음, 지어낸 협회 문장: 초승달 위에 감은 눈 하나).
render/ 에 복사해서 setlib/jj_hall 이 import 한다. import 되면 LOOKS 에 룩을 등록한다. (28편 pk_kita, 36편 fk_kita 필요)

룩: jj_hall_day jj_hall_night jj_hall_fight jj_hall_dawn jj_hall_star
움직임(촛불)은 프레임 식 드라이버라 어느 프레임부터 렌더해도 이어진다 (48프레임 반복).
반짝임 방지: 붙는 부품은 0.04 이상 띄우거나 파묻음. 가는 선·촘촘한 격자·작은 점·반투명 재질 없음.
"""
import math

import fk_kita as W
import sets as S

PK, K = W.PK, W.K
M, glow, SB, ball, cyl, loft, drive = W.M, W.glow, W.SB, W.ball, W.cyl, W.loft, W.drive
lathe, curve, tube, torus, capsule, plate, done = W.lathe, W.curve, W.tube, W.torus, W.capsule, W.plate, W.done

HW, WZ, YB, YF = 9.6, 9.0, -11.0, 28.0          # 옆벽 x, 곧은 벽 높이(위는 반원 천장), 뒤벽 y, 앞벽 y
TOP = WZ + HW                                    # 천장 가운데 18.6
WIN = (0.0, YB, 8.0)                             # 둥근 창 가운데, 지름 8
_DOF = ((18.0, 0.0), (10.0, 2.5), (5.5, 5.0))
_OFF = dict(energy=0.0, elev=60.0, az=-30.0, color="#ffffff", angle=1.0, shadow=False)


def _look(name, **kw):
    d = dict(exposure=0.12, sat=1.07, contrast=0.05, lift=(0.004, 0.002, 0.004), bloom=0.34, bloom_threshold=0.9, bloom_size=0.58,
             haze=None, dof=_DOF, sun=dict(_OFF), no_stars=True)
    d.update(kw)
    S.LOOKS[name] = d


_look("jj_hall_day", jj="day", ambient=dict(color="#ccd8d8", strength=0.64),
      sky=[(0.0, "#dcefe6"), (1.0, "#9fd0c4")], clouds=[(0.5, "#dcefe6"), (0.8, "#f0f6ee")])
_look("jj_hall_night", jj="night", night=True, exposure=0.2, sat=1.08, lift=(0.002, 0.0, 0.012), bloom=0.42, bloom_threshold=0.86,
      ambient=dict(color="#6a62b4", strength=0.56), sky=[(0.0, "#3a3478"), (1.0, "#1c1a48")], clouds=[(0.5, "#3a3478"), (0.8, "#4a4490")])
_look("jj_hall_fight", jj="fight", night=True, exposure=0.2, sat=1.12, contrast=0.08, lift=(0.0, 0.0, 0.012), bloom=0.42, bloom_threshold=0.86,
      ambient=dict(color="#5c58a8", strength=0.5), sky=[(0.0, "#342e70"), (1.0, "#181640")], clouds=[(0.5, "#342e70"), (0.8, "#443e88")])
_look("jj_hall_dawn", jj="dawn", exposure=0.13, sat=1.07, lift=(0.008, 0.003, 0.002), bloom=0.4,
      ambient=dict(color="#dcb0c0", strength=0.64), sky=[(0.0, "#ffdcb0"), (1.0, "#e8a4a8")], clouds=[(0.5, "#ffd0b4"), (0.8, "#ffe8cc")])
_look("jj_hall_star", jj="star", night=True, exposure=0.2, sat=1.1, lift=(0.004, 0.0, 0.012), bloom=0.42, bloom_threshold=0.88,
      ambient=dict(color="#7a70b8", strength=0.58), sky=[(-0.2, "#6a5cb4"), (0.0, "#5c52aa"), (0.2, "#3c3a8c"), (0.5, "#232464"), (1.0, "#131440")],
      clouds=[(0.5, "#40408e"), (0.78, "#5650a4")])


def P(color, rough=0.85, spec=0.12):
    return M("jj_" + color[1:] + ("" if rough == 0.85 else "_%d" % round(rough * 100)), color, rough, spec=spec)


STONE, STONE2, WALNUT, WALNUT2, BRASS, CREAM = "#e6d9bf", "#d8c9ac", "#6e4630", "#543424", "#c9983f", "#f4ead2"
JADE, JADE2, NAVY, LEAD = "#4fae98", "#2f7f74", "#3a3166", "#3a2a2c"


# ------------------------------------------------------------------ 판·조각
def shape(B, c, outline, t, m, face="y+", e=0.05):
    """바깥선(u, v) 을 두께 t 의 판으로 (모서리 살짝 깎음)."""
    f = W._map(face, c)
    n = len(outline)
    cu, cv = sum(p[0] for p in outline) / n, sum(p[1] for p in outline) / n

    def inset(k):
        out = []
        for i in range(n):
            (x0, y0), (x1, y1), (x2, y2) = outline[i - 1], outline[i], outline[(i + 1) % n]
            dx, dy = x2 - x0, y2 - y0
            L = math.hypot(dx, dy) or 1.0
            out.append((x1 - k * dy / L, y1 + k * dx / L))
        return out
    a = sum(outline[i - 1][0] * outline[i][1] - outline[i][0] * outline[i - 1][1] for i in range(n))
    if a < 0:
        outline = outline[::-1]
    loft(B, [[f(u, v, 0.0) for u, v in outline], [f(u, v, t - e) for u, v in outline], [f(u, v, t) for u, v in inset(e)]], m)


def arch(w, h, seg=20):
    """아래는 네모, 위는 반원인 바깥선. 가운데 아래가 (0, 0), 전체 높이 h."""
    r = w / 2
    return [(-r, 0.0), (r, 0.0)] + [(r * math.cos(math.pi * i / seg), h - r + r * math.sin(math.pi * i / seg)) for i in range(seg + 1)]


def sector(r0, r1, a0, a1, seg=8):
    q = [math.radians(a0 + (a1 - a0) * i / seg) for i in range(seg + 1)]
    return [(r1 * math.cos(a), r1 * math.sin(a)) for a in q] + [(r0 * math.cos(a), r0 * math.sin(a)) for a in q[::-1]]


def disc(r, seg=56):
    return [(r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg)) for i in range(seg)]


def emblem(B, x, y, z, s, moon, eye, t=0.12):
    """협회 문장: 위로 열린 초승달 + 그 위에 감은 눈 (속눈썹 셋). s = 반지름쯤. 앞은 +y."""
    d, r2 = 0.52, 0.86                                       # 안쪽 원: 가운데가 위로 d, 반지름 r2
    ya = (1 - r2 * r2 + d * d) / (2 * d)                     # 두 원이 만나는 높이
    a = math.asin(ya)
    b = math.atan2(ya - d, math.sqrt(1 - ya * ya))
    n = 28
    out = [(math.cos(math.pi - a + (math.pi + 2 * a) * i / n), math.sin(math.pi - a + (math.pi + 2 * a) * i / n)) for i in range(n + 1)]
    inn = [(r2 * math.cos(b - (math.pi + 2 * b) * i / n), d + r2 * math.sin(b - (math.pi + 2 * b) * i / n)) for i in range(1, n)]
    shape(B, (x, y, z), [(s * u, s * (v - 0.12)) for u, v in out + inn], t, moon, e=0.02 * s)
    pts = [(-0.52, 0.66), (-0.28, 0.5), (0.0, 0.44), (0.28, 0.5), (0.52, 0.66)]
    yy = y + t * 0.5
    tube(B, [(x + s * u, yy, z + s * v) for u, v in pts], 0.075 * s, eye, 14, 6)
    for (u, v), (du, dv) in zip(((-0.3, 0.5), (0.0, 0.43), (0.3, 0.5)), ((-0.1, -0.17), (0.0, -0.2), (0.1, -0.17))):
        capsule(B, (x + s * u, yy, z + s * v), (x + s * (u + du), yy, z + s * (v + dv)), 0.062 * s, eye, 14)


# ------------------------------------------------------------------ 껍데기
def stone_mat(name, axis, c1, c2, seam):
    """큰 돌 벽 (재질 안의 색만). axis = 가로 방향 'x' 또는 'y'. 곧은 벽 높이까지만 이음매."""
    def mk(nm):
        n = K.Nodes(nm, 0.9, 0.1)
        mm = n.math
        ramp = lambda v, a, b: PK.D.ramp01(n, v, a, b)                                             # noqa: E731
        u = n.x if axis == "x" else n.y
        q = mm("MULTIPLY", mm("SINE", mm("ADD", mm("MULTIPLY", u, 0.33), 0.7)), mm("SINE", mm("ADD", mm("MULTIPLY", n.z, 0.41), 1.1)))
        col = n.mix(ramp(q, -0.7, 0.7), c1, c2)
        row = mm("DIVIDE", n.z, 2.0)
        odd = mm("FLOORED_MODULO", mm("FLOOR", row), 2.0)
        uu = mm("ADD", mm("DIVIDE", u, 4.0), mm("MULTIPLY", odd, 0.5))
        edge = lambda v: mm("ABSOLUTE", mm("SUBTRACT", mm("FLOORED_MODULO", v, 1.0), 0.5))           # noqa: E731
        s = mm("MAXIMUM", ramp(edge(uu), 0.478, 0.488), ramp(edge(row), 0.456, 0.474))
        return n.done(n.mix(mm("MULTIPLY", s, ramp(n.z, WZ + 0.1, WZ - 0.1)), col, seam))
    return K.cached(name, mk)


def floor_mat(name):
    """큰 돌판 바닥 + 가운데 넓은 둥근 띠 (재질 안의 색만)."""
    def mk(nm):
        n = K.Nodes(nm, 0.55, 0.25)
        mm = n.math
        ramp = lambda v, a, b: PK.D.ramp01(n, v, a, b)                                             # noqa: E731
        cell = lambda v, o: mm("FLOOR", mm("DIVIDE", mm("ADD", v, o), 4.0))                          # noqa: E731
        chk = mm("FLOORED_MODULO", mm("ADD", cell(n.x, 2.0), cell(n.y, 2.0)), 2.0)
        col = n.mix(chk, "#c8b795", "#b9a684")
        for v in (n.x, n.y):
            f = mm("ABSOLUTE", mm("SUBTRACT", mm("FLOORED_MODULO", mm("DIVIDE", mm("ADD", v, 2.0), 4.0), 1.0), 0.5))
            col = n.mix(ramp(f, 0.478, 0.488), col, "#93805f")
        r = mm("SQRT", mm("ADD", mm("MULTIPLY", n.x, n.x), mm("MULTIPLY", mm("SUBTRACT", n.y, 1.0), mm("SUBTRACT", n.y, 1.0))))
        for e, c in ((6.4, "#7a5238"), (6.05, "#5f9c8c"), (5.3, "#7a5238"), (4.95, "#cfbf9e")):
            col = n.mix(ramp(r, e - 0.03, e + 0.03), c, col)
        return n.done(col)
    return K.cached(name, mk)


def section(k=0.0, a_max=90.0, n=20):
    """한쪽 벽 → 천장 단면 (|x|, z). a_max 도까지."""
    out = [(HW - k, -0.3), (HW - k, 4.0), (HW - k, WZ)]
    return out + [((HW - k) * math.cos(math.radians(a_max * i / n)), WZ + (HW - k) * math.sin(math.radians(a_max * i / n))) for i in range(1, n + 1)]


def shell(open_top):
    side = stone_mat("jj_side", "y", STONE, "#dccdb0", "#bfae8e")
    for s in (-1, 1):
        B = SB("jj_wall%d" % s)
        vs, fs = B.parts.setdefault(side, ([], []))
        pr = section(0.0, 34.0 if open_top else 90.0)
        ys = [YB - 0.4 + (YF - YB + 0.8) * i / 26 for i in range(27)]
        for y in ys:
            vs.extend((s * x, y, z) for x, z in pr)
        n = len(pr)
        for i in range(26):
            for j in range(n - 1):
                a, b = i * n + j, (i + 1) * n + j
                fs.append((a, b, b + 1, a + 1) if s > 0 else (a, a + 1, b + 1, b))
        K.smooth(B.build(), 60)


def rib(B, y, m, w=0.9, d=0.45, a_max=90.0):
    """기둥 위에서 천장을 넘어가는 굵은 호두나무 아치."""
    e = 0.12
    for s in (-1, 1):
        rg = []
        for (x1, z1), (x2, z2) in zip(section(-0.12, a_max, 24)[2:], section(d, a_max, 24)[2:]):
            q = 1 - e / (d + 0.12)
            xm, zm = x1 + (x2 - x1) * q, z1 + (z2 - z1) * q
            rg.append([(s * x1, y - w / 2, z1), (s * xm, y - w / 2, zm), (s * x2, y - w / 2 + e, z2), (s * x2, y + w / 2 - e, z2), (s * xm, y + w / 2, zm), (s * x1, y + w / 2, z1)])
        loft(B, rg, m)


def pillar(B, x, y, face, a, b):
    """벽에 붙은 호두나무 기둥: 받침 + 몸통 + 머리. 벽에서 방 안으로 0.75."""
    s = 1 if x > 0 else -1
    q = x - s * 0.15 * 0
    plate(B, (q + s * 0.1, y, 1.1), 1.7, 2.4, 1.05, b, 0.12, 0.08, face)
    plate(B, (q + s * 0.1, y, 5.2), 1.2, 7.6, 0.85, a, 0.14, 0.09, face)
    plate(B, (q + s * 0.1, y, WZ - 0.45), 1.7, 1.0, 1.05, b, 0.14, 0.09, face)
    plate(B, (q + s * 0.1, y, WZ - 1.25), 1.45, 0.3, 0.96, P(BRASS, 0.45, 0.45), 0.08, 0.05, face)
    plate(B, (q + s * 0.1, y, 2.5), 1.45, 0.3, 0.96, P(BRASS, 0.45, 0.45), 0.08, 0.05, face)


# ------------------------------------------------------------------ 창
GLASS = {                                         # 룩마다 유리 (색 여섯, 세기)
    "day": (("#7fd6bf", "#4fb8a4", "#a8e4cf", "#ffd98a", "#2f8f88", "#fff0c4"), 1.25),
    "night": (("#3f8f96", "#2f6f88", "#58a8a4", "#c8a45c", "#28486e", "#f0dca4"), 0.72),
    "fight": (("#3a8492", "#2b6484", "#529c9e", "#b8944c", "#243f68", "#e6cf94"), 0.62),
    "dawn": (("#8fd8c4", "#6cc0b0", "#ffc8b4", "#ffd494", "#5a9f9c", "#fff0cc"), 1.2),
    "star": (("#4fa8a4", "#388494", "#6cbcb0", "#e0b868", "#2c5078", "#ffe8b0"), 0.85)}


def rose(k):
    """뒤 가운데의 큰 둥근 스테인드글라스 (지름 8, 가운데 z 8): 옥빛 조각 두 겹 + 가운데 협회 문장."""
    x, y, z = WIN
    cs, e = GLASS[k]
    g = [glow(c, e) for c in cs]
    B = SB("jj_rose")
    for i in range(12):
        shape(B, (x, y + 0.12, z), sector(2.95, 4.05, 30 * i, 30 * i + 30), 0.12, g[(0, 1, 2)[i % 3]], e=0.01)
        shape(B, (x, y + 0.12, z), sector(2.3, 2.95, 30 * i + 15, 30 * i + 45), 0.12, g[3 if i % 2 else 0], e=0.01)
    shape(B, (x, y + 0.12, z), disc(2.32), 0.12, g[4], e=0.01)
    ld = P(LEAD, 0.6, 0.25)
    for i in range(12):
        a = math.radians(30 * i)
        capsule(B, (x + 2.95 * math.cos(a), y + 0.26, z + 2.95 * math.sin(a)), (x + 4.1 * math.cos(a), y + 0.26, z + 4.1 * math.sin(a)), 0.1, ld, 12)
        a = math.radians(30 * i + 15)
        capsule(B, (x + 2.3 * math.cos(a), y + 0.26, z + 2.3 * math.sin(a)), (x + 2.95 * math.cos(a), y + 0.26, z + 2.95 * math.sin(a)), 0.1, ld, 12)
    torus(B, (x, y + 0.26, z), 2.95, 0.12, ld, "y", 72, 12)
    torus(B, (x, y + 0.26, z), 2.3, 0.14, ld, "y", 72, 12)
    B.build(shadows=False)
    B = SB("jj_rose_fr")
    torus(B, (x, y + 0.2, z), 4.35, 0.5, P(WALNUT, 0.6, 0.25), "y", 96, 20)
    torus(B, (x, y + 0.55, z), 4.02, 0.15, P(BRASS, 0.42, 0.5), "y", 96, 14)
    for i in range(12):                                                                          # 테 둘레의 둥근 놋쇠 못
        a = math.radians(30 * i + 15)
        ball(B, (x + 4.42 * math.cos(a), y + 0.68, z + 4.42 * math.sin(a)), 0.17, 0.12, 0.17, P(BRASS, 0.42, 0.5), 18, 11)
    emblem(B, x, y + 0.3, z - 0.35, 1.45, g[5], glow(cs[5], e * 1.08), 0.14)
    done(B, 45, shadows=False)


def side_window(B, G, s, y, k):
    """옆벽의 좁고 높은 아치 창 (폭 2, 높이 4.8, 아래 z 3.4)."""
    cs, e = GLASS[k]
    fc = "x-" if s > 0 else "x+"
    x = s * HW
    shape(B, (x + s * 0.1, y, 3.1), arch(2.9, 5.6), 0.42, P(WALNUT, 0.6, 0.25), fc, 0.08)
    shape(G, (x - s * 0.32, y, 3.45), arch(2.0, 4.85), 0.06, glow(cs[1], e * 0.8), fc, 0.01)
    for i, (z, h) in enumerate(((3.75, 1.25), (5.25, 1.25))):
        shape(G, (x - s * 0.38, y, z), [(-0.72, 0.0), (0.72, 0.0), (0.72, h), (-0.72, h)], 0.06, glow(cs[(2, 0)[i]], e * 0.8), fc, 0.01)
    shape(G, (x - s * 0.38, y, 6.75), arch(1.44, 1.25), 0.06, glow(cs[3], e * 0.8), fc, 0.01)


# ------------------------------------------------------------------ 촛불과 꽃
def candle(B, F, x, y, z, h, r, k):
    """통통한 초 하나. 불꽃 자리만 F 에 모음."""
    lathe(B, x, y, curve([(r * 0.98, z - 0.05), (r, z + 0.1), (r * 0.97, z + h - 0.1), (r * 0.85, z + h), (r * 0.5, z + h - 0.05), (0.02, z + h - 0.07)], 3), P(CREAM, 0.6, 0.2), 28)
    F.append((x, y, z + h - 0.03, r))


def flames(F, k):
    lit = {"day": 1.5, "dawn": 1.5}.get(k, 2.1)
    for i, (x, y, z, r) in enumerate(F):
        q = 0.62 + 0.75 * r
        G = SB("jj_fl%d" % i)
        lathe(G, 0, 0, curve([(0.03, 0.0), (0.2, 0.1), (0.25, 0.3), (0.18, 0.58), (0.08, 0.84), (0.02, 1.0)], 4), glow("#ffd878", lit), 24)
        for o in G.build(shadows=False):
            o.location, o.scale = (x, y, z), (q, q, q)
            drive(o, "scale", "%.3f*(1+0.10*sin(frame*2*pi*%d/48+%.2f)+0.04*sin(frame*2*pi*3/48+%.2f))" % (q, 1 + i % 2, 1.9 * i, 0.7 * i), 2)


def candelabra(B, F, x, y, z, k):
    """높은 다섯 갈래 촛대 (높이 약 6.4)."""
    br = P(BRASS, 0.42, 0.5)
    lathe(B, x, y, curve([(0.95, z - 0.05), (1.0, z + 0.12), (0.75, z + 0.32), (0.3, z + 0.6), (0.2, z + 1.2), (0.32, z + 1.6), (0.18, z + 2.0), (0.17, z + 4.0), (0.32, z + 4.3), (0.17, z + 4.6), (0.17, z + 5.0)], 4), br, 32)
    for dx, h in ((-1.35, 0.0), (-0.7, 0.45), (0.7, 0.45), (1.35, 0.0)):
        zz = z + 4.55 + h
        tube(B, [(x, y, z + 3.6 + h * 0.8), (x + dx * 0.55, y, z + 3.62 + h * 0.9), (x + dx * 0.95, y, zz - 0.35), (x + dx, y, zz)], 0.1, br, 14, 8)
    for dx, h in ((-1.35, 0.0), (-0.7, 0.45), (0.0, 0.75), (0.7, 0.45), (1.35, 0.0)):
        zz = z + 4.5 + h
        lathe(B, x + dx, y, curve([(0.12, zz - 0.15), (0.36, zz + 0.04), (0.4, zz + 0.14), (0.05, zz + 0.14)], 3), br, 28)
        candle(B, F, x + dx, y, zz + 0.12, 0.95, 0.2, k)


def flower(B, c, r, n, m, heart, seg=6):
    """통통한 꽃 한 송이 (n 을 봄): 둥근 꽃잎 여섯 + 가운데."""
    L = math.sqrt(sum(v * v for v in n))
    n = [v / L for v in n]
    a = (0, 0, 1) if abs(n[2]) < 0.9 else (1, 0, 0)
    u = [n[1] * a[2] - n[2] * a[1], n[2] * a[0] - n[0] * a[2], n[0] * a[1] - n[1] * a[0]]
    q = math.sqrt(sum(v * v for v in u))
    u = [v / q for v in u]
    v = [n[1] * u[2] - n[2] * u[1], n[2] * u[0] - n[0] * u[2], n[0] * u[1] - n[1] * u[0]]
    for i in range(seg):
        t = 2 * math.pi * i / seg
        d = [u[j] * math.cos(t) + v[j] * math.sin(t) for j in range(3)]
        p0 = [c[j] + d[j] * r * 0.3 for j in range(3)]
        p1 = [c[j] + d[j] * r * 0.66 + n[j] * r * 0.14 for j in range(3)]
        capsule(B, p0, p1, r * 0.33, m, 14)
    ball(B, [c[j] + n[j] * r * 0.32 for j in range(3)], r * 0.27, r * 0.27, r * 0.27, heart, 14, 9)


def bouquet(B, x, y, z, s, seed=0):
    """흰 꽃과 옥빛 꽃 무더기 (반지름 약 1.3*s): 짙은 잎 덩이 위에 큰 꽃."""
    lf = [P(c, 0.9, 0.08) for c in ("#3f7a5c", "#33664f")]
    for i in range(7):
        a = 2 * math.pi * i / 6 + seed
        q = 0.72 * s * (i > 0)
        ball(B, (x + q * math.cos(a), y + q * math.sin(a), z + (0.42 if i else 0.72) * s), 0.62 * s, 0.62 * s, 0.52 * s, lf[i % 2], 22, 14)
    wh, jd, ht = P("#fbf5e6", 0.8, 0.12), P("#8fd0bd", 0.8, 0.12), P("#f0c45c", 0.7, 0.15)
    spots = [(90, 80), (20, 48), (75, 40), (130, 46), (178, 42), (235, 48), (300, 46), (48, 10), (105, 8), (160, 12), (0, 12)]
    for i, (az, el) in enumerate(spots):
        a, e = math.radians(az + 17 * seed), math.radians(el)
        n = (math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e))
        flower(B, (x + 1.2 * s * n[0], y + 1.2 * s * n[1], z + 0.45 * s + 0.88 * s * n[2]), 0.5 * s, n, jd if i % 4 == 1 else wh, ht)


def urn(B, x, y, z, h, seed=0, s=1.0):
    """크림색 돌 받침 위 꽃 무더기."""
    lathe(B, x, y, curve([(0.8, z - 0.05), (0.85, z + 0.15), (0.55, z + 0.4), (0.42, z + h * 0.55), (0.7, z + h - 0.25), (0.88, z + h - 0.1), (0.88, z + h), (0.05, z + h)], 4), P(CREAM, 0.7, 0.18), 40)
    torus(B, (x, y, z + 0.42), 0.56, 0.1, P(BRASS, 0.42, 0.5), "z", 36, 12)
    bouquet(B, x, y, z + h - 0.12, s, seed)


def chandelier(x, y, z, k):
    """천장 가운데 매달린 큰 놋쇠 고리 등 (아래 끝 z). 굵은 초 여덟."""
    B, F = SB("jj_chand"), []
    br, wn = P(BRASS, 0.42, 0.5), P(WALNUT, 0.6, 0.25)
    torus(B, (x, y, z + 0.35), 2.5, 0.26, wn, "z", 72, 16)
    torus(B, (x, y, z + 0.66), 2.5, 0.11, br, "z", 72, 12)
    for i in range(4):
        a = math.pi / 2 * i + math.pi / 4
        capsule(B, (x + 2.45 * math.cos(a), y + 2.45 * math.sin(a), z + 0.6), (x, y, z + 2.9), 0.09, br, 12)
    ball(B, (x, y, z + 2.95), 0.36, 0.36, 0.36, br, 22, 14)
    capsule(B, (x, y, z + 3.0), (x, y, TOP), 0.11, br, 12)
    for i in range(8):
        a = math.pi / 4 * i
        candle(B, F, x + 2.5 * math.cos(a), y + 2.5 * math.sin(a), z + 0.6, 0.8, 0.2, k)
    done(B, 45, shadows=False)
    return F


def banner(B, x, c, c2):
    """뒤벽 양옆의 긴 깃발 (협회 문장)."""
    y = YB + 0.34
    capsule(B, (x - 1.15, y + 0.1, 11.0), (x + 1.15, y + 0.1, 11.0), 0.13, P(BRASS, 0.42, 0.5), 14)
    for s in (-1, 1):
        ball(B, (x + s * 1.22, y + 0.1, 11.0), 0.22, 0.22, 0.22, P(BRASS, 0.42, 0.5), 18, 11)
    w = 0.92
    shape(B, (x, y, 0.0), [(-w, 11.05), (-w, 5.2), (0.0, 4.4), (w, 5.2), (w, 11.05)], 0.2, P(c2, 0.95, 0.05), e=0.06)
    shape(B, (x, y + 0.14, 0.0), [(-w + 0.18, 10.85), (-w + 0.18, 5.35), (0.0, 4.65), (w - 0.18, 5.35), (w - 0.18, 10.85)], 0.13, P(c, 0.95, 0.05), e=0.04)
    emblem(B, x, y + 0.24, 8.4, 0.52, P("#e2b75a", 0.6, 0.3), P(CREAM, 0.8), 0.1)


# ------------------------------------------------------------------ 별하늘
def heaven(rng, moon=(-150.0, 455.0, 46.0)):
    """달 하나와 큼직한 별 가득 (뒤쪽 하늘에 가장 많이, 앞쪽에도)."""
    g = PK.sky_glow
    G = SB("jj_heaven")
    mx, mz, mr = moon
    ball(G, (mx, -900.0, mz), mr, 6.0, mr, g("jj_moon", "#fff2c4", 1.0), 64, 32)
    for dx, dz, q in ((-17, 14, 11), (15, -5, 13), (-7, -22, 8)):
        ball(G, (mx + dx, -892.0, mz + dz), q, 1.0, q, g("jj_moon2", "#f0dca6", 0.96), 32, 16)
    st = [g("jj_star%d" % i, c, e) for i, (c, e) in enumerate((("#fff2c0", 1.6), ("#ffffff", 1.5), ("#cfe4ff", 1.4)))]
    pts, tries = [], 0
    while len(pts) < 330 and tries < 9000:
        tries += 1
        bk = len(pts) < 190
        a = -math.pi / 2 + (rng.uniform(-0.62, 0.62) if bk else rng.uniform(-math.pi, math.pi))
        e = math.radians(rng.uniform(9, 52) if bk else rng.uniform(9, 66))
        p = (900 * math.cos(e) * math.cos(a), 900 * math.cos(e) * math.sin(a), 900 * math.sin(e))
        if math.dist((p[0] / -p[1], p[2] / -p[1]) if p[1] < -1 else (9, 9), (mx / 900, mz / 900)) < 0.09 or any(math.dist(p, q) < 44 for q in pts):
            continue
        pts.append(p)
        PK.D.C.star(G, p, rng.choice((5.5, 6.5, 8.0, 11.5)), st[len(pts) % 3], rot=rng.uniform(-0.3, 0.3))
    G.build(shadows=False)


# ------------------------------------------------------------------ 문과 빛
def doors(B):
    """앞벽 가운데의 호두나무 큰 문 (반대로 볼 때). 앞벽 y = YF, 앞은 -y."""
    y = YF - 0.02
    shape(B, (0, y + 0.1, -0.2), arch(8.4, 11.2), 0.6, P(WALNUT2, 0.65, 0.25), "y-", 0.1)
    shape(B, (0, y + 0.1, -0.2), arch(7.0, 10.4), 0.72, P(BRASS, 0.45, 0.45), "y-", 0.05)
    for s in (-1, 1):
        half = [(s * 0.06, 0.0), (s * 3.25, 0.0)] + [(s * 3.25 * math.cos(math.pi / 2 * i / 14), 6.85 + 3.25 * math.sin(math.pi / 2 * i / 14)) for i in range(14)] + [(s * 0.06, 10.09)]
        shape(B, (0, y + 0.1, -0.1), half, 0.95, P(WALNUT, 0.6, 0.25), "y-", 0.06)
        for z, h in ((1.0, 2.3), (3.8, 3.0)):
            plate(B, (s * 1.65, y - 0.8, z + h / 2), 2.1, h, 0.14, P("#7d5239", 0.6, 0.25), 0.16, 0.06, "y-")
        cyl(B, (s * 0.42, y - 0.8, 3.55), (0, -1, 0), 0.26, 0.24, P(BRASS, 0.42, 0.5), sides=28)
        torus(B, (s * 0.42, y - 1.06, 3.3), 0.3, 0.08, P(BRASS, 0.42, 0.5), "y", 28, 10)


def spot(loc, target, color, energy, angle=60.0, blend=0.9, radius=1.0, shadow=True):
    import bpy
    from mathutils import Vector
    L = bpy.data.lights.new("jj_spot", "SPOT")
    L.energy, L.color, L.spot_size, L.spot_blend = energy, S.hexcol(color)[:3], math.radians(angle), blend
    L.shadow_soft_size, L.use_shadow, L.specular_factor = radius, shadow, 0.2
    ob = bpy.data.objects.new("jj_spot", L)
    bpy.context.scene.collection.objects.link(ob)
    ob.location, ob.rotation_mode = loc, "QUATERNION"
    ob.rotation_quaternion = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y")
    return ob


def lights(k):
    """룩마다 빛. 얼굴 채움(front_fill)은 그림자 없음, 그림자는 위쪽 넓은 빛 하나만."""
    def top(c, e, y=5.0, sh=True):
        a = K.area((0.0, y, 13.0), c, e, size=9.0)
        a.data.use_shadow = sh
    if k == "day":
        top("#fff0d8", 620.0)
        K.area((0.0, 19.0, 13.0), "#fff0d8", 520.0, size=9.0)
        spot((-2.5, -9.6, 10.5), (-2.6, 1.5, 0), "#5fe0bc", 4200.0, 40)
        spot((2.5, -9.6, 10.5), (2.6, 1.5, 0), "#ffc860", 4200.0, 40, shadow=False)
        K.front_fill("#fff4e4", 1.35)
        back = ("#f4ecdc", 1.0)
    elif k == "dawn":
        top("#ffc6bc", 600.0)
        K.area((0.0, 19.0, 13.0), "#ffb8b4", 540.0, size=9.0)
        spot((-1.8, -9.6, 10.5), (-2.0, 2.0, 0), "#ff948c", 3600.0, 42)
        spot((2.4, -9.6, 10.5), (2.4, 2.0, 0), "#ffc45c", 4200.0, 42, shadow=False)
        K.front_fill("#ffe6d4", 1.3)
        back = ("#ffdccc", 1.0)
    elif k == "night":
        top("#8a80dc", 420.0)
        K.area((0.0, 19.0, 13.0), "#8a80dc", 380.0, size=9.0)
        for s in (-1, 1):
            K.light((s * 5.3, -7.0, 6.6), "#ffb45c", 230.0, 1.0).data.use_shadow = False
        K.front_fill("#ffe0c0", 1.5, 10.0)
        back = ("#f0cfc0", 1.35)
    elif k == "fight":
        top("#7c74d0", 340.0)
        K.area((0.0, 19.0, 13.0), "#7c74d0", 300.0, size=9.0)
        spot((9.0, 7.0, 7.5), (0.0, 1.0, 2.2), "#ff8a2c", 3600.0, 85)                           # 화면 왼쪽 주황
        spot((-9.0, 7.0, 7.5), (0.0, 1.0, 2.2), "#5cc4ff", 3600.0, 85)                          # 화면 오른쪽 하늘색
        K.light((7.6, -7.5, 5.0), "#ff8a2c", 420.0, 1.2).data.use_shadow = False
        K.light((-7.6, -7.5, 5.0), "#5cc4ff", 420.0, 1.2).data.use_shadow = False
        K.front_fill("#f0e4ee", 1.15, 10.0)
        back = ("#ecd0d0", 1.1)
    else:
        top("#a49ae8", 380.0)
        K.area((0.0, 19.0, 13.0), "#a49ae8", 340.0, size=9.0)
        for s in (-1, 1):
            K.light((s * 5.3, -7.0, 6.6), "#ffb45c", 260.0, 1.0).data.use_shadow = False
            K.light((s * 7.0, 7.0, 6.0), "#ffb868", 220.0, 1.2).data.use_shadow = False
        K.front_fill("#ffdcb8", 1.6, 10.0)
        back = ("#f0cfc0", 1.35)
    S.sun(back[1], 12.0, 180.0, back[0], 20.0, False).data.specular_factor = 0.0                 # 반대로 볼 때 채움
