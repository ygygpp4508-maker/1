# -*- coding: utf-8 -*-
"""30편 "드래곤을 중고로 샀어요" 세트C(나래네 헛간) 공용 부품 + 룩 (engine_ext, 2026-12). 전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음).

완전 오리지널. 실제 만화·게임·영화의 장소를 따르지 않음. 글씨·로고 없음.
render/ 에 복사해서 setlib/ud_barn 이 import 한다. import 되면 LOOKS 에 룩을 등록한다 (24~29편 부품 재사용).

룩: ud_barn_night(푸른 달빛 + 따뜻한 등불) / ud_barn_warm(등불을 모두 켠 온통 따뜻한 밤)
반짝임 방지: 널·바닥 무늬는 재질 안에서 색만 바꿈. 붙는 부품은 0.04 이상 띄우거나 파묻음. 반투명 재질·가는 짚 없음.
"""
import math

import gp_kitb as GB
import gp_kitc as K
import pk_kita as P
import sets as S

M, rbox, ball, capsule, loft, oval = K.M, K.rbox, K.ball, K.capsule, K.loft, K.oval
_DOF = ((18.0, 0.0), (10.0, 2.5), (5.5, 5.0))
_SKY = [(-0.2, "#5478c4"), (0.0, "#4c70bc"), (0.12, "#30509c"), (0.38, "#1a306c"), (1.0, "#0c1744")]
_CL = [(0.5, "#2a468c"), (0.75, "#3c5ca6")]

S.LOOKS["ud_barn_night"] = dict(
    exposure=0.36, sat=1.1, contrast=0.05, lift=(0.0, 0.003, 0.012),
    bloom=0.38, bloom_threshold=0.88, bloom_size=0.6, haze=None, dof=_DOF,
    sun=dict(energy=5.0, elev=33.0, az=160.0, color="#c4d6ff", angle=1.5),
    ambient=dict(color="#7c90d4", strength=0.66), ud="night", night=True, no_stars=True, sky=_SKY, clouds=_CL)
S.LOOKS["ud_barn_warm"] = dict(
    exposure=0.2, sat=1.08, contrast=0.05, lift=(0.008, 0.003, 0.0),
    bloom=0.34, bloom_threshold=0.9, bloom_size=0.55, haze=None, dof=_DOF,
    sun=dict(energy=0.0, elev=26.0, az=160.0, color="#ffffff", angle=1.5),
    ambient=dict(color="#d6c8c4", strength=0.7), ud="warm", night=True, no_stars=True, sky=_SKY, clouds=_CL)


# ------------------------------------------------------------------ 재질
def wood(kind="mid"):
    c = {"mid": "#a06a42", "dark": "#74492f", "light": "#cf9a62", "pale": "#e2b67c"}[kind]
    return M("ud_wood_" + kind, c, 0.68, spec=0.18)


def plank_mat(axis):
    """벽 널: 폭 1.6, 널마다 색만 조금 다름. axis 는 널이 늘어선 방향."""
    return K.planks("ud_plank_" + axis, ("#b27c50", "#a87348", "#ba8558"), 1.6, 0.8, 0.0, axis)


def barn_floor():
    """흙 섞인 마룻바닥: 널 색 + 벽 가까이에 깔린 짚 빛깔 (경계가 부드러운 색 바뀜)."""
    def mk(nm):
        n = K.Nodes(nm, 0.88, 0.08)
        i = n.math("FLOOR", n.math("DIVIDE", n.x, 1.9))
        a = n.math("GREATER_THAN", n.math("FLOORED_MODULO", i, 2.0), 0.5)
        col = n.mix(a, "#a37a54", "#99714c")
        d = n.math("ABSOLUTE", n.x)
        d = n.math("ADD", d, n.math("MULTIPLY", n.math("SINE", n.math("MULTIPLY", n.y, 0.7)), 0.5))
        side = ramp(n, d, 5.4, 7.0)
        back = ramp(n, n.math("ADD", n.y, n.math("MULTIPLY", n.math("SINE", n.x), 0.35)), -3.2, -4.8)
        return n.done(n.mix(n.math("MAXIMUM", side, back), col, n.blotch("#d6a45a", "#c8964e", 0.5)))
    return K.cached("ud_barn_floor", mk)


def ramp(n, v, a, b):
    import mu_kita
    return mu_kita.ramp01(n, v, a, b)


# ------------------------------------------------------------------ 부품
def hay(i=0):
    def mk(nm):
        n = K.Nodes(nm, 0.95, 0.05)
        return n.done(n.blotch(*(("#f2bf68", "#e2a850"), ("#e8b058", "#d69a46"))[i], 0.9))
    return K.cached("ud_hay%d" % i, mk)


def bale(x, y, z, yaw=0.0, i=0, s=(2.6, 1.6, 1.3)):
    """네모 건초 묶음 + 굵은 끈 두 줄. z = 밑면."""
    rbox("ud_bale", (x, y, z + s[2] / 2), s, hay(i), bevel=0.2, yaw=yaw, seg=4)
    a = math.radians(yaw)
    for q in (-0.27, 0.27):
        rbox("ud_bale_tie", (x + q * s[0] * math.cos(a), y + q * s[0] * math.sin(a), z + s[2] / 2),
             (0.2, s[1] + 0.13, s[2] + 0.13), M("ud_tie", "#a8683c", 0.9, spec=0.06), bevel=0.09, yaw=yaw, seg=3)


def heap(B, x, y, z, r, h, rng, i=0):
    """푹신한 건초 더미 (바닥이 평평한 둥근 언덕 + 크고 작은 덩이). z = 놓인 면."""
    def dome(cx, cy, cz, rx, ry, hh, m):
        loft(B, [oval(cx, cy, cz + hh * math.sin(a), rx * math.cos(a), ry * math.cos(a), 36) for a in [math.pi / 2 * k / 11 * 0.985 for k in range(12)]], m)
    dome(x, y, z - 0.03, r, r * 0.82, h, hay(i))
    for k in range(8):
        a = 2 * math.pi * k / 8 + rng.uniform(-0.2, 0.2)
        q = rng.uniform(0.34, 0.46) * r
        dome(x + 0.68 * r * math.cos(a), y + 0.52 * r * math.sin(a), z - 0.06, q, q, q * rng.uniform(0.9, 1.25), hay((i + k) % 2))
    for k in range(5):
        a = 2 * math.pi * k / 5 + rng.uniform(-0.3, 0.3)
        q = rng.uniform(0.24, 0.32) * r
        ball(B, (x + 0.4 * r * math.cos(a), y + 0.32 * r * math.sin(a), z + 0.82 * h), q, q, q * 0.75, hay((i + k + 1) % 2), 26, 14)


def ladder(x, y0, z0, y1, z1, w=1.5, n=7):
    """벽(또는 다락)에 기댄 사다리: 굵은 세로대 둘 + 둥근 발판."""
    B = K.Batch("ud_ladder")
    for s in (-1, 1):
        GB.beam(B, (x + s * w / 2, y0, z0), (x + s * w / 2, y1, z1), 0.26, 0.3, wood("light"))
    K.bev(B.build(), 0.05)
    G = K.SB("ud_rung")
    for k in range(n):
        t = (k + 0.7) / (n + 0.3)
        capsule(G, (x - w / 2, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t), (x + w / 2, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t), 0.13, wood("pale"), 16)
    G.build()


def round_frame(x, y, z, r0, r1, depth, m):
    """둥근 창틀: 앞뒤가 평평하고 모서리가 둥근 두꺼운 고리 (가운데가 뚫림)."""
    b, d = 0.07, depth / 2
    pf = [(r0, -d), (r0, d - b), (r0 + b, d), (r1 - b, d), (r1, d - b), (r1, -d)]
    G = K.SB("ud_ring")
    vs, fs = G.parts.setdefault(m, ([], []))
    N = 72
    for i in range(N):
        a = 2 * math.pi * i / N
        vs += [(x + r * math.cos(a), y + q, z + r * math.sin(a)) for r, q in pf]
    L = len(pf)
    for i in range(N):
        for k in range(L):
            j, p = (i + 1) % N, (k + 1) % L
            fs.append((i * L + k, i * L + p, j * L + p, j * L + k))
    G.build()


def lamp(x, y, z, top, s=1.25, on=True, power=300.0, col="#ffb866", shadow=True):
    """들보에 매단 등불. z = 고리 끝, top = 매단 곳. on 이면 따뜻한 빛."""
    G = K.SB("ud_lamp")
    capsule(G, (x, y, z - 0.12 * s), (x, y, top), 0.06, M("ud_rope", "#c49a64", 0.9, spec=0.06), 14)
    P.lantern(G, x, y, z, s, on, "#ffd68a", 2.6)
    G.build(shadows=False)
    if on:
        S.point((x, y + 0.1, z - 1.0 * s), col, power, 0.6).data.use_shadow = shadow
