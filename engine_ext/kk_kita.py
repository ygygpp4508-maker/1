# -*- coding: utf-8 -*-
"""38편 "사기꾼 사부의 진짜 제자" 세트A(초가 도장 마당 kk_yard, 초가 방 kk_room) 공용 부품 + 룩 (engine_ext, 2026-12).

전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음). 지어낸 산골 세상이고 한자·문파 이름·태극·종교 문양 없음. 글자는 현판의 한글 "천하제일 도장" (OFL 글꼴) 하나.
render/ 에 복사해서 setlib/kk_yard·kk_room 이 import 한다. import 되면 LOOKS 에 룩을 등록한다. (28편 pk_kita, 29편 yg_kita, 36편 fk_kita·fk_kitc 필요)

룩: kk_yard_day kk_yard_eve kk_yard_night kk_yard_gold kk_yard_morn / kk_room_warm kk_room_night
움직임(불꽃·등불)은 프레임 식 드라이버라 어느 프레임부터 렌더해도 이어진다 (48프레임 반복).
반짝임 방지: 붙는 부품은 0.04 이상 띄우거나 파묻음. 가는 선·촘촘한 격자·작은 점·반투명 재질 없음.
"""
import math
import os

import bpy

import fk_kita as W
import fk_kitc as F
import sets as S
import yg_kita as YG

PK, K = W.PK, W.K
M, glow, SB, ball, cyl, loft, drive = W.M, W.glow, W.SB, W.ball, W.cyl, W.loft, W.drive
lathe, curve, tube, torus, capsule, plate, done = W.lathe, W.curve, W.tube, W.torus, W.capsule, W.plate, W.done
FONT = os.path.join(S.ROOT, "assets", "fonts", "BlackHanSans-Regular.ttf")
_DOF = ((18.0, 0.0), (10.0, 2.5), (5.5, 5.0))
_OFF = dict(energy=0.0, elev=60.0, az=-30.0, color="#ffffff", angle=1.0, shadow=False)


def _look(name, **kw):
    d = dict(exposure=0.02, sat=1.08, contrast=0.05, lift=(0.004, 0.002, 0.0), bloom=0.24, bloom_threshold=0.94, bloom_size=0.5, dof=_DOF, no_stars=True)
    d.update(kw)
    S.LOOKS[name] = d


_look("kk_yard_day", kk="day", haze=dict(color="#d2ebf4", start=70.0, scale=420.0, max=0.55),
      sun=dict(energy=2.4, elev=48.0, az=36.0, color="#fff0d4", angle=2.5), ambient=dict(color="#bccfec", strength=0.7),
      sky=[(-0.2, "#e2f4fa"), (0.0, "#d6f0fa"), (0.1, "#a6dbf7"), (0.35, "#62b4f0"), (1.0, "#3a8ae0")], clouds=[(0.6, "#dcedf8"), (0.85, "#f4fafd")])
_look("kk_yard_morn", kk="morn", exposure=0.04, haze=dict(color="#fbeedc", start=55.0, scale=330.0, max=0.62),
      sun=dict(energy=2.4, elev=34.0, az=-42.0, color="#ffeac4", angle=2.5), ambient=dict(color="#c4d4ea", strength=0.74),
      sky=[(-0.2, "#fff2dc"), (0.0, "#fdf0da"), (0.1, "#cfeaf2"), (0.35, "#86c8f2"), (1.0, "#5aa2e4")], clouds=[(0.6, "#f2ece4"), (0.85, "#fffaf0")])
_look("kk_yard_eve", kk="eve", exposure=0.08, lift=(0.012, 0.003, 0.002), bloom=0.32, bloom_threshold=0.9,
      haze=dict(color="#f59a78", start=55.0, scale=330.0, max=0.62), sun=dict(energy=2.3, elev=26.0, az=48.0, color="#ffa468", angle=3.0),
      ambient=dict(color="#b48cb4", strength=0.74), sky=[(-0.2, "#ffc27c"), (0.0, "#ffb870"), (0.08, "#ff9560"), (0.22, "#ea6a5e"), (0.45, "#b0567c"), (1.0, "#64407e")],
      clouds=[(0.55, "#ee8070"), (0.8, "#ffb890")])
_look("kk_yard_gold", kk="gold", exposure=0.08, lift=(0.012, 0.006, 0.0), bloom=0.36, bloom_threshold=0.9, bloom_size=0.6,
      haze=dict(color="#ffd89a", start=55.0, scale=330.0, max=0.62), sun=dict(energy=2.4, elev=28.0, az=-46.0, color="#ffcf80", angle=3.0),
      ambient=dict(color="#ccb0bc", strength=0.76), sky=[(-0.2, "#fff0b8"), (0.0, "#ffe8a8"), (0.09, "#ffd48c"), (0.25, "#fbb884"), (0.5, "#d8a0a4"), (1.0, "#8c84bc")],
      clouds=[(0.55, "#ffd0a0"), (0.8, "#fff0c8")])
_look("kk_yard_night", kk="night", night=True, exposure=0.2, sat=1.1, lift=(0.003, 0.0, 0.012), bloom=0.42, bloom_threshold=0.88, bloom_size=0.58,
      haze=dict(color="#4a3f92", start=55.0, scale=330.0, max=0.6), sun=dict(energy=0.75, elev=50.0, az=-38.0, color="#b0a8ff", angle=4.0),
      ambient=dict(color="#7068bc", strength=0.62), sky=[(-0.2, "#6a5cb4"), (0.0, "#5c52aa"), (0.2, "#3c3a8c"), (0.5, "#232464"), (1.0, "#131440")],
      clouds=[(0.5, "#40408e"), (0.78, "#5650a4")])
_look("kk_room_warm", kk="warm", exposure=0.12, haze=None, sun=dict(_OFF), bloom=0.36, bloom_threshold=0.9, lift=(0.006, 0.002, 0.002),
      ambient=dict(color="#d8b8a8", strength=0.6), sky=[(0.0, "#ffcf90"), (1.0, "#e89a80")], clouds=[(0.5, "#ffcf90"), (0.8, "#ffe0b0")])
_look("kk_room_night", kk="night", night=True, exposure=0.2, haze=None, sun=dict(_OFF), sat=1.1, bloom=0.42, bloom_threshold=0.88, lift=(0.002, 0.0, 0.012),
      ambient=dict(color="#6c64b8", strength=0.56), sky=[(0.0, "#3a3478"), (1.0, "#1c1a48")], clouds=[(0.5, "#3a3478"), (0.8, "#4a4490")])


def P(color, rough=0.85, spec=0.12):
    return M("kk_" + color[1:] + ("" if rough == 0.85 else "_%d" % round(rough * 100)), color, rough, spec=spec)


MUD, MUD2, WOOD, WOOD2, PLANK, STRAW, ROPE, PAPER = "#d9a864", "#c79150", "#8a5a3a", "#6c4430", "#b98350", "#e2b95e", "#c49440", "#f8ecd0"


def blot(name, c1, c2, scale=0.3, rough=0.92):
    """두 색이 넓고 부드럽게 섞인 재질 (재질 안의 색만)."""
    def mk(nm):
        n = K.Nodes(nm, rough, 0.08)
        return n.done(n.blotch(c1, c2, scale))
    return K.cached(name, mk)


def straw_mat():
    """볏짚: 위에서 아래로 흐르는 넓고 부드러운 결."""
    def mk(nm):
        n = K.Nodes(nm, 0.95, 0.05)
        mm = n.math
        a = mm("SINE", mm("ADD", mm("MULTIPLY", n.x, 3.1), mm("MULTIPLY", mm("SINE", mm("MULTIPLY", n.z, 1.3)), 0.5)))
        b = mm("SINE", mm("ADD", mm("MULTIPLY", n.x, 1.27), 1.0))
        t = PK.D.ramp01(n, mm("ADD", mm("MULTIPLY", a, 0.6), mm("MULTIPLY", b, 0.6)), -1.0, 1.0)
        return n.done(n.mix(t, "#cf9f48", "#edca74"))
    return K.cached("kk_straw", mk)


def shape(B, c, outline, t, m, face="y+", e=0.05):
    """바깥선(u, v) 을 두께 t 의 판으로 (모서리 살짝 깎음)."""
    f = W._map(face, c)
    n = len(outline)
    a = sum(outline[i - 1][0] * outline[i][1] - outline[i][0] * outline[i - 1][1] for i in range(n))
    if a < 0:
        outline = outline[::-1]
    ins = []
    for i in range(n):
        (x0, y0), (x1, y1), (x2, y2) = outline[i - 1], outline[i], outline[(i + 1) % n]
        dx, dy = x2 - x0, y2 - y0
        L = math.hypot(dx, dy) or 1.0
        ins.append((x1 - e * dy / L, y1 + e * dx / L))
    loft(B, [[f(u, v, 0.0) for u, v in outline], [f(u, v, t - e) for u, v in outline], [f(u, v, t) for u, v in ins]], m)


def rr(a, b, z, cx=0.0, cy=0.0, p=5.0, n=64):
    """둥근 네모 고리 (초가지붕 층)."""
    out = []
    for i in range(n):
        t = 2 * math.pi * i / n
        c, s = math.cos(t), math.sin(t)
        q = (abs(c) ** p + abs(s) ** p) ** (-1.0 / p)
        out.append((cx + a * q * c, cy + b * q * s, z))
    return out


def boulder(B, x, y, z, s, m, rng, n=18, sy=0.85):
    a1 = rng.uniform(0, 6.28)
    f = lambda a, k: 1 + 0.1 * math.cos(3 * a + a1 + k) + 0.06 * math.cos(5 * a - a1)              # noqa: E731
    loft(B, [[(x + s * q * f(a, zz) * math.cos(a), y + s * sy * q * f(a, zz) * math.sin(a), z + s * zz) for a in (2 * math.pi * k / n for k in range(n))]
             for q, zz in ((1.0, -0.3), (1.05, 0.0), (1.05, 0.22), (0.97, 0.48), (0.82, 0.69), (0.58, 0.85), (0.3, 0.94), (0.05, 0.96))], m)


# ------------------------------------------------------------------ 초가 부품
def thatch(B, cx, cy, z, a, b, h, m, rope, ropes=5, e=1.0):
    """두툼한 볏짚 지붕: 처마 아래 z, 반폭 a·b, 높이 h. 처마 끝은 둥근 짚단."""
    rings = [(a - 0.9 * e, b - 0.9 * e, 0.42), (a - 0.12, b - 0.12, 0.05), (a, b, 0.25), (a, b, 0.7), (a - 0.35 * e, b - 0.42 * e, 0.7 + 0.13 * h), (a * 0.88, b * 0.76, 0.7 + 0.38 * h),
             (a * 0.78, b * 0.52, 0.7 + 0.66 * h), (a * 0.7, b * 0.31, 0.7 + 0.86 * h), (a * 0.63, b * 0.16, 0.7 + 0.96 * h), (a * 0.58, b * 0.05, 0.7 + h)]
    loft(B, [rr(p, q, z + d, cx, cy, 5.0 if i < 5 else 3.6) for i, (p, q, d) in enumerate(rings)], m)
    per = rr(a - 0.02, b - 0.02, z, cx, cy, 5.0, 720)                                             # 처마 끝 짚단
    L = [0.0]
    for p, q in zip(per, per[1:] + per[:1]):
        L.append(L[-1] + math.dist(p, q))
    n = int(L[-1] / (0.74 * e))
    j = 0
    for i in range(n):
        while L[j + 1] < L[-1] * i / n:
            j += 1
        x, y, _ = per[j]
        ball(B, (x, y, z + 0.12 + 0.2 * e), 0.46 * e, 0.46 * e, (0.44 + 0.04 * (i % 3)) * e, m, 16, 10)
    top = z + 0.7 + h
    k = max(3, int(a * 1.16 / (0.62 * e)))
    for i in range(k + 1):                                                                        # 용마루
        x = cx - a * 0.6 + a * 1.2 * i / k
        capsule(B, (x, cy - 0.5 * e, top - 0.32 * e), (x, cy + 0.5 * e, top - 0.32 * e), 0.42 * e, m, 14)
    for i in range(ropes):                                                                        # 지붕을 누르는 굵은 새끼줄 (앞쪽)
        u = -0.72 + 1.44 * i / (ropes - 1)
        pts = [(cx + u * p * 0.98, cy + q * (1 - abs(u) ** 5.0) ** 0.2 + 0.04, z + d) for p, q, d in ((a, b, 0.25), (a, b, 0.72), (a - 0.35 * e, b - 0.42 * e, 0.7 + 0.13 * h), (a * 0.88, b * 0.76, 0.7 + 0.38 * h))]
        pts += [(cx + u * p * 0.98, cy + q * (1 - (abs(u) * 0.98) ** 3.6) ** 0.28 + 0.03, z + d + 0.03) for p, q, d in ((a * 0.78, b * 0.52, 0.7 + 0.66 * h), (a * 0.7, b * 0.31, 0.7 + 0.86 * h), (a * 0.64, b * 0.12, 0.7 + 0.99 * h))]
        tube(B, pts, 0.13, rope, 12, 4)


def changho(B, G, x, y, z, w, h, face, pm, cols=2, rows=3, leaves=1, bar=0.075):
    """창호문·창: 나무 테 + 종이 + 굵은 살. (x, y, z) 는 아래 가운데, 벽 면."""
    f = W._map(face, (x, y, z))
    wd, wd2 = P(WOOD, 0.75, 0.16), P(WOOD2, 0.75, 0.16)

    def bx(u0, u1, v0, v1, n0, t, m, r=0.05, q=B):
        c = f((u0 + u1) / 2, (v0 + v1) / 2, n0)
        plate(q, c, u1 - u0, v1 - v0, t, m, r, 0.03, face)
    t = 0.3
    bx(-w / 2 - t, w / 2 + t, h, h + t, -0.1, 0.46, wd2)
    bx(-w / 2 - t, w / 2 + t, -t * 0.8, 0.0, -0.1, 0.5, wd2)
    for s in (-1, 1):
        bx(min(s * w / 2, s * (w / 2 + t)), max(s * w / 2, s * (w / 2 + t)), 0.0, h, -0.1, 0.44, wd2)
    lw = w / leaves
    bx(-w / 2 + 0.1, w / 2 - 0.1, 0.1, h - 0.1, -0.06, 0.1, pm, 0.02, G)
    if leaves == 2:
        bx(-0.1, 0.1, 0.05, h - 0.05, -0.02, 0.16, wd2, 0.03)                                     # 두 짝 사이로 종이가 새어 보이지 않게
    for i in range(leaves):
        u0 = -w / 2 + lw * i
        for a, b in ((u0 + 0.02, u0 + 0.2), (u0 + lw - 0.2, u0 + lw - 0.02)):
            bx(a, b, 0.02, h - 0.02, 0.0, 0.24, wd)
        for a, b in ((0.02, 0.24), (h - 0.24, h - 0.02)):
            bx(u0 + 0.12, u0 + lw - 0.12, a, b, 0.0, 0.2, wd)
        for j in range(1, cols):
            u = u0 + lw * j / cols
            bx(u - bar, u + bar, 0.15, h - 0.15, 0.0, 0.15, wd, 0.03)
        for j in range(1, rows):
            v = h * j / rows
            bx(u0 + 0.12, u0 + lw - 0.12, v - bar, v + bar, 0.0, 0.11, wd, 0.03)
    if leaves == 2:                                                                               # 둥근 문고리
        for s in (-1, 1):
            c = f(s * 0.32, h * 0.46, 0.3)
            torus(B, c, 0.17, 0.05, P("#4a4650", 0.5, 0.4), face[0], 24, 8)
    return f


def jar(B, x, y, z, s, m, m2):
    """배부른 장독 + 뚜껑. 높이 약 2.35*s."""
    lathe(B, x, y, curve([(0.5 * s, z - 0.02), (0.56 * s, z + 0.06 * s), (0.86 * s, z + 0.7 * s), (0.95 * s, z + 1.2 * s), (0.82 * s, z + 1.68 * s), (0.62 * s, z + 1.9 * s), (0.66 * s, z + 2.0 * s), (0.3 * s, z + 2.0 * s)], 4), m, 40)
    torus(B, (x, y, z + 1.42 * s), 0.915 * s, 0.065 * s, m2, "z", 40, 10)
    lathe(B, x, y, curve([(0.3 * s, z + 2.0 * s), (0.78 * s, z + 2.0 * s), (0.82 * s, z + 2.09 * s), (0.7 * s, z + 2.2 * s), (0.3 * s, z + 2.32 * s), (0.18 * s, z + 2.34 * s)], 3), m2, 36)
    lathe(B, x, y, curve([(0.16 * s, z + 2.28 * s), (0.2 * s, z + 2.42 * s), (0.17 * s, z + 2.5 * s), (0.02, z + 2.52 * s)], 3), m2, 22)


def well(B, x, y, rng):
    """돌우물: 둥근 돌담 + 기둥 둘 + 작은 초가지붕 + 두레박."""
    st = [P(c, 0.92, 0.08) for c in ("#a9a49c", "#97928c", "#b9b3a8")]
    lathe(B, x, y, curve([(1.35, -0.1), (1.35, 1.35), (1.3, 1.4), (1.05, 1.4), (1.0, 1.3), (1.0, 0.9), (0.02, 0.9)], 2), P("#8d8881", 0.92, 0.08), 44)
    lathe(B, x, y, [(0.98, 0.94), (0.02, 0.95)], P("#3f6f8c", 0.35, 0.4), 36)
    for k, zz in enumerate((0.25, 0.75, 1.25)):
        for i in range(9):
            a = 2 * math.pi * (i + 0.5 * (k % 2)) / 9
            ball(B, (x + 1.32 * math.cos(a), y + 1.32 * math.sin(a), zz), 0.5, 0.5, 0.31, st[(i + k * 2) % 3], 18, 11)
    wd = P(WOOD, 0.8, 0.14)
    for s in (-1, 1):
        cyl(B, (x + s * 1.75, y, -0.2), (0, 0, 1), 0.2, 4.9, wd, sides=20)
    cyl(B, (x - 2.05, y, 3.85), (1, 0, 0), 0.17, 4.1, P(WOOD2, 0.8, 0.14), sides=20)
    torus(B, (x, y, 3.85), 0.3, 0.1, P(ROPE, 0.95), "x", 24, 10)
    thatch(B, x, y, 4.35, 2.5, 1.45, 1.1, straw_mat(), P(ROPE, 0.95), 3, 0.62)
    capsule(B, (x, y, 3.6), (x, y, 2.55), 0.07, P(ROPE, 0.95), 10)
    lathe(B, x, y, curve([(0.36, 1.75), (0.38, 1.8), (0.48, 2.4), (0.48, 2.45), (0.4, 2.45), (0.38, 2.3), (0.02, 2.3)], 2), P(PLANK, 0.8, 0.12), 28)
    torus(B, (x, y, 2.05), 0.435, 0.05, P(WOOD2, 0.8), "z", 28, 8)
    capsule(B, (x - 0.42, y, 2.42), (x, y, 2.75), 0.06, wd, 10)
    capsule(B, (x + 0.42, y, 2.42), (x, y, 2.75), 0.06, wd, 10)


def stone_wall(B, p0, p1, rng, h=2.0):
    """낮은 돌담: 흙 몸통에 둥근 돌이 박히고 위에 짚을 얹음."""
    (x0, y0), (x1, y1) = p0, p1
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    nx, ny = -uy, ux
    at = lambda u, v, z: (x0 + ux * u + nx * v, y0 + uy * u + ny * v, z)                              # noqa: E731
    sec = [(-0.62, -0.3), (-0.55, h), (0.55, h), (0.62, -0.3)]
    loft(B, [[at(u, v, z) for v, z in sec] for u in (0.0, L)], P(MUD2, 0.95, 0.05))
    st = [P(c, 0.93, 0.07) for c in ("#b3aba0", "#a09a92", "#c2b9aa", "#aea294")]
    for k in range(3):
        n = int(L / 1.12)
        for i in range(n):
            u = L * (i + 0.5 + 0.35 * (k % 2 - 0.5)) / n
            z = 0.28 + 0.62 * k
            for s in (-1, 1):
                a, b, c = 0.5 * rng.uniform(0.88, 1.06), 0.24, 0.29 * rng.uniform(0.9, 1.05)
                q = at(u, s * 0.53, z)
                vs = []
                for zz in range(9):
                    t = math.pi * zz / 8
                    vs.append([(q[0] + ux * a * math.sin(t) * math.cos(w) + nx * b * math.sin(t) * math.sin(w), q[1] + uy * a * math.sin(t) * math.cos(w) + ny * b * math.sin(t) * math.sin(w), q[2] - c * math.cos(t))
                               for w in (2 * math.pi * j / 14 for j in range(14))])
                vs[0] = [(q[0] + 1e-3 * math.cos(j), q[1] + 1e-3 * math.sin(j), q[2] - c) for j in range(14)]
                vs[-1] = [(q[0] + 1e-3 * math.cos(j), q[1] + 1e-3 * math.sin(j), q[2] + c) for j in range(14)]
                loft(B, vs, st[(i * 3 + k + (s > 0)) % 4])
    cap = [(-0.95, h - 0.18), (-1.0, h + 0.02), (-0.7, h + 0.36), (0.0, h + 0.66), (0.7, h + 0.36), (1.0, h + 0.02), (0.95, h - 0.18)]
    loft(B, [[at(u, v, z) for v, z in cap] for u in (-0.3, L + 0.3)], straw_mat())


def gate(B, x, y, yaw=0.0):
    """싸리문: 굵은 기둥 둘과 작은 지붕, 안쪽으로 열린 나뭇가지 문 두 짝. 앞뒤 어디서 봐도 됨."""
    wd, wd2, tw = P(WOOD, 0.85), P(WOOD2, 0.85), [P(c, 0.9, 0.06) for c in ("#a87848", "#946638", "#b98a56")]
    for s in (-1, 1):
        cyl(B, (x + s * 3.3, y, -0.3), (0, 0, 1), 0.36, 7.0, wd, sides=24)
        a = math.radians(62)
        dx, dy = -s * math.cos(a), -math.sin(a)
        hx = x + s * 2.95
        for i in range(7):
            u = 0.25 + 0.4 * i
            capsule(B, (hx + dx * u, y - 0.45 + dy * u, 0.35), (hx + dx * u, y - 0.45 + dy * u, 3.9 + 0.22 * math.sin(i * 1.9)), 0.17, tw[i % 3], 12)
        for z in (1.1, 3.0):
            capsule(B, (hx, y - 0.45, z), (hx + dx * 2.8, y - 0.45 + dy * 2.8, z), 0.21, wd2, 12)
    cyl(B, (x - 4.1, y, 6.3), (1, 0, 0), 0.28, 8.2, wd2, sides=20)
    thatch(B, x, y, 6.5, 4.7, 1.5, 1.3, straw_mat(), P(ROPE, 0.95), 4, 0.75)


def lantern(B, G, x, y, z, s, on, i=0):
    """매단 둥근 종이 등 (z = 매단 곳)."""
    wd = P(WOOD2, 0.7, 0.2)
    capsule(B, (x, y, z), (x, y, z - 0.6 * s), 0.05 * s + 0.02, wd, 10)
    lathe(B, x, y, curve([(0.03, z - 0.5 * s), (0.34 * s, z - 0.55 * s), (0.36 * s, z - 0.72 * s), (0.02, z - 0.72 * s)], 2), wd, 28)
    lathe(G, x, y, curve([(0.28 * s, z - 0.68 * s), (0.56 * s, z - 0.92 * s), (0.64 * s, z - 1.25 * s), (0.56 * s, z - 1.58 * s), (0.28 * s, z - 1.82 * s)], 5), glow("#ffcf6a", 1.55) if on else P("#f6dfae", 0.8), 36)
    lathe(B, x, y, curve([(0.02, z - 1.78 * s), (0.36 * s, z - 1.78 * s), (0.34 * s, z - 1.95 * s), (0.02, z - 1.98 * s)], 2), wd, 28)


def flame(name, x, y, z, q, i=0):
    G = SB(name)
    lathe(G, 0, 0, curve([(0.03, 0.0), (0.2, 0.1), (0.25, 0.3), (0.18, 0.58), (0.08, 0.84), (0.02, 1.0)], 4), glow("#ffd878", 2.1), 24)
    for o in G.build(shadows=False):
        o.location, o.scale = (x, y, z), (q, q, q)
        drive(o, "scale", "%.3f*(1+0.10*sin(frame*2*pi*%d/48+%.2f)+0.04*sin(frame*2*pi*3/48+%.2f))" % (q, 1 + i % 2, 1.9 * i, 0.7 * i), 2)


def signboard(x, y, z):
    """삐뚤빼뚤한 나무 현판 "천하제일 도장" (앞은 +y). 가운데 (x, y, z), 폭 6.5."""
    e = bpy.data.objects.new("kk_sign", None)
    S._link(e)
    e.location, e.rotation_euler = (x, y, z), (0, math.radians(-3.2), 0)
    B = SB("kk_signb")
    ol = [(-3.25, -0.68), (-1.2, -0.78), (1.3, -0.7), (3.2, -0.8), (3.3, 0.1), (3.2, 0.74), (1.0, 0.8), (-1.4, 0.7), (-3.3, 0.78), (-3.2, 0.0)]
    shape(B, (0, -0.12, 0), [(u * 1.05, v * 1.18) for u, v in ol], 0.2, P(WOOD2, 0.8, 0.14), e=0.06)
    shape(B, (0, 0.0, 0), ol, 0.18, P("#d9a562", 0.8, 0.12), e=0.05)
    obs = done(B, 40)
    fnt = bpy.data.fonts.load(FONT, check_existing=True)
    ink = P("#3a2a30", 0.85, 0.08)
    u = -2.62
    for i, ch in enumerate("천하제일 도장"):
        if ch == " ":
            u += 0.42
            continue
        cu = bpy.data.curves.new("kk_ch", "FONT")
        cu.body, cu.size, cu.extrude, cu.align_x, cu.align_y, cu.font = ch, 1.12 + 0.1 * ((i * 5) % 3 - 1), 0.04, "CENTER", "CENTER", fnt
        cu.materials.append(ink)
        ob = S._link(bpy.data.objects.new("kk_ch", cu))
        ob.location = (-u, 0.25, 0.07 * ((i * 7) % 3 - 1))
        ob.rotation_euler = (math.radians(90), math.radians((5, -4, 3, -6, 0, 5, -3)[i]), math.radians(180))
        ob.visible_shadow = False
        obs.append(ob)
        u += 0.96
    for o in obs:
        o.parent = e


# ------------------------------------------------------------------ 하늘과 산
def heaven(rng, moon=(-190.0, 455.0, 44.0)):
    g = PK.sky_glow
    G = SB("kk_heaven")
    mx, mz, mr = moon
    ball(G, (mx, -900.0, mz), mr, 6.0, mr, g("kk_moon", "#fff2c4", 1.0), 64, 32)
    for dx, dz, q in ((-17, 14, 11), (15, -5, 13), (-7, -22, 8)):
        ball(G, (mx + dx, -892.0, mz + dz), q, 1.0, q, g("kk_moon2", "#f0dca6", 0.96), 32, 16)
    st = [g("kk_star%d" % i, c, e) for i, (c, e) in enumerate((("#fff2c0", 1.6), ("#ffffff", 1.5), ("#cfe4ff", 1.4)))]
    pts, tries = [], 0
    while len(pts) < 230 and tries < 9000:
        tries += 1
        bk = len(pts) < 120
        a = -math.pi / 2 + (rng.uniform(-0.62, 0.62) if bk else rng.uniform(-math.pi, math.pi))
        e = math.radians(rng.uniform(16, 52) if bk else rng.uniform(16, 66))
        p = (900 * math.cos(e) * math.cos(a), 900 * math.cos(e) * math.sin(a), 900 * math.sin(e))
        if math.dist((p[0] / -p[1], p[2] / -p[1]) if p[1] < -1 else (9, 9), (mx / 900, mz / 900)) < 0.09 or any(math.dist(p, q) < 52 for q in pts):
            continue
        pts.append(p)
        PK.D.C.star(G, p, rng.choice((5.5, 6.5, 8.0, 11.5)), st[len(pts) % 3], rot=rng.uniform(-0.3, 0.3))
    G.build(shadows=False)


def peaks(name, y, tops, base, m, back=1.0, depth=80.0):
    """봉우리가 둥글고 뾰족한 산줄기 한 장. tops = [(x, 높이, 폭)]. 봉우리 사이는 base."""
    def f(x):
        return base + sum(max(0.0, h - base) ** 1.0 * math.exp(-abs((x - c) / w) ** 1.6) for c, h, w in tops)
    YG.grid_mesh(name, YG.steps((-620.0, 620.0, 6.0)), sorted(y + back * depth * t for t in (0.5, 0.36, 0.22, 0.1, 0.0, -0.12, -0.3, -0.5)),
                 lambda x, yy: -16.0 + (f(x) + 16.0) * max(0.0, math.cos((yy - y) / depth * math.pi)) ** 0.9, m)


def spot(loc, target, color, energy, angle=60.0, blend=0.9, radius=1.0, shadow=True):
    from mathutils import Vector
    L = bpy.data.lights.new("kk_spot", "SPOT")
    L.energy, L.color, L.spot_size, L.spot_blend = energy, S.hexcol(color)[:3], math.radians(angle), blend
    L.shadow_soft_size, L.use_shadow, L.specular_factor = radius, shadow, 0.2
    ob = bpy.data.objects.new("kk_spot", L)
    bpy.context.scene.collection.objects.link(ob)
    ob.location, ob.rotation_mode = loc, "QUATERNION"
    ob.rotation_quaternion = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y")
    return ob
