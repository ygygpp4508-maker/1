# -*- coding: utf-8 -*-
"""33편 "눈사람의 여름휴가" 세트B(여행길) 공용 부품 + 룩 (engine_ext, 2026-12). 전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음).

완전 오리지널. 실제 버스 회사·도로 표지·상표의 디자인을 따르지 않음. 글씨·로고 없음.
render/ 에 복사해서 setlib/sv_road·sv_bus 가 import 한다. import 되면 LOOKS 에 룩을 등록한다 (26~31편 부품 재사용).

룩: sv_road_noon(뙤약볕 정류장) / sv_road_rest(같은 길의 초록 쉼터) / sv_bus_day(시골 버스 안, 창밖이 흘러감)
반짝임 방지: 바닥 무늬는 재질 안에서 색만 바꿈. 붙는 부품은 0.04 이상 띄우거나 파묻음. 반투명 재질·가는 줄 없음.
"""
import math

import gp_kitb as GB
import gp_kitc as K
import kw_kitb as W
import sets as S

M, glow, ball, cyl, loft, oval, rbox, capsule = K.M, K.glow, K.ball, K.cyl, K.loft, K.oval, K.rbox, K.capsule
SB, Batch, Nodes, cached, ss, ramp01 = K.SB, K.Batch, K.Nodes, K.cached, K.ss, W.ramp01
beam = GB.beam
_DOF = ((18.0, 0.0), (10.0, 2.5), (5.5, 5.0))

S.LOOKS["sv_road_noon"] = dict(
    sv="noon", exposure=-0.04, sat=1.1, contrast=0.05, lift=(0.008, 0.004, 0.0),
    bloom=0.3, bloom_threshold=0.95, bloom_size=0.6,
    haze=dict(color="#f8e6b4", start=55.0, scale=230.0, max=0.72), dof=_DOF,
    sun=dict(energy=1.65, elev=48.0, az=30.0, color="#ffe6b0", angle=1.6),
    ambient=dict(color="#d2d4dc", strength=0.62),
    sky=[(0.0, "#fff0c0"), (0.07, "#fbe6b0"), (0.24, "#a8d8ec"), (0.8, "#4ea6e4")], clouds=[(0.5, "#f6ead0"), (0.75, "#ffffff")])
S.LOOKS["sv_road_rest"] = dict(
    sv="rest", exposure=0.14, sat=1.1, contrast=0.05, lift=(0.003, 0.004, 0.0),
    bloom=0.26, bloom_threshold=0.95, bloom_size=0.5,
    haze=dict(color="#dcf0ea", start=70.0, scale=330.0, max=0.48), dof=_DOF,
    sun=dict(energy=2.9, elev=56.0, az=30.0, color="#fff0d0", angle=2.5),
    ambient=dict(color="#c4d8e8", strength=0.78),
    sky=[(0.0, "#fdf5dc"), (0.07, "#d2ecf6"), (0.28, "#80c6f4"), (0.8, "#459ae4")], clouds=[(0.5, "#e6eff5"), (0.75, "#ffffff")])
S.LOOKS["sv_bus_day"] = dict(
    sv="bus", exposure=0.06, sat=1.08, contrast=0.05, lift=(0.004, 0.002, 0.0),
    bloom=0.26, bloom_threshold=0.95, bloom_size=0.5, haze=None, dof=_DOF,
    sun=dict(energy=1.7, elev=42.0, az=-74.0, color="#ffeccc", angle=7.0),
    ambient=dict(color="#dce0ea", strength=0.7),
    sky=[(0.0, "#fdf5dc"), (0.07, "#d2ecf6"), (0.28, "#80c6f4"), (0.8, "#459ae4")], clouds=[(0.5, "#e6eff5"), (0.75, "#ffffff")])


def wood(kind="mid"):
    c = {"mid": "#a9713f", "dark": "#7a5035", "light": "#d3a066"}[kind]
    return M("sv_wood_" + kind, c, 0.68, spec=0.18)


# ------------------------------------------------------------------ 되풀이해서 흐르는 풍경
def scroll(obs, period, frames=48):
    """obs 를 frames 동안 -y 로 period 만큼 옮기고 되풀이 (모양이 period 마다 같아야 이음매가 없음)."""
    import tw_props as T
    for ob in (obs if isinstance(obs, (list, tuple)) else [obs]):
        y = ob.location[1]
        for f, v in ((1, y), (1 + frames, y - period)):
            ob.location[1] = v
            ob.keyframe_insert("location", index=1, frame=f)
        T._interp(ob, "LINEAR", cyc=True)


# ------------------------------------------------------------------ 자연
def tree(B, x, y, z, s, i=0, kind="sum"):
    """둥근 덩어리 나무."""
    cs = {"sum": ("#69ad56", "#7cbc62", "#5a9c50"), "dry": ("#a9ad5a", "#b8b866", "#989c52")}[kind]
    m, m2 = M("sv_leaf_%s%d" % (kind, i % 3), cs[i % 3], 0.95, spec=0.05), M("sv_leaf_%s%d" % (kind, (i + 1) % 3), cs[(i + 1) % 3], 0.95, spec=0.05)
    cyl(B, (x, y, z - 0.4), (0, 0, 1), 0.4 * s, 3.2 * s, wood("dark"), sides=20)
    for dx, dy, dz, r, q in ((0, 0, 4.2, 2.1, m), (1.4, 0.3, 3.4, 1.4, m2), (-1.35, 0.2, 3.6, 1.35, m), (0.2, 0.1, 5.8, 1.3, m2)):
        ball(B, (x + dx * s, y + dy * s, z + dz * s), r * s, r * s, r * 0.92 * s, q, 30, 16)


def bush(B, x, y, z, s, i=0, kind="sum"):
    cs = {"sum": ("#74b85c", "#65a854"), "dry": ("#b9b05c", "#c6bb6a")}[kind]
    for k, (dx, dy, r) in enumerate(((0.0, 0.0, 1.0), (0.85, 0.15, 0.72), (-0.8, 0.2, 0.66))):
        ball(B, (x + dx * s, y + dy * s, z + 0.32 * r * s), r * s, r * 0.9 * s, r * 0.8 * s, M("sv_bush_%s%d" % (kind, (i + k) % 2), cs[(i + k) % 2], 0.95, spec=0.05), 28, 14)


def rock(B, x, y, z, s, i=0):
    """둥글게 닳은 바위."""
    m = M("sv_rock%d" % (i % 2), ("#b7a48c", "#a89680")[i % 2], 0.95, spec=0.05)
    ball(B, (x, y, z + 0.2 * s), s, 0.8 * s, 0.66 * s, m, 26, 14)
    ball(B, (x + 0.75 * s, y + 0.25 * s, z + 0.08 * s), 0.55 * s, 0.5 * s, 0.4 * s, m, 22, 12)


def big_tree(name, x, y, s, tops, lean=(0.0, 0.0)):
    """쉼터의 큰 나무: 뿌리가 벌어진 굵은 줄기, 가지, 큰 잎 덩어리. tops [(x, y, z, r)] 세계 자리."""
    G = SB(name)
    bark = wood("dark")
    rings = [oval(x + lean[0] * t, y + lean[1] * t, h * s, r * s, r * s, 32) for r, h, t in
             ((1.5, -0.2, 0.0), (1.12, 0.35, 0.0), (0.88, 1.3, 0.05), (0.78, 3.2, 0.2), (0.74, 5.6, 0.5), (0.8, 7.6, 0.85), (0.5, 9.4, 1.0))]
    loft(G, rings, bark)
    hx, hy, hz = x + lean[0] * 0.75, y + lean[1] * 0.75, 7.0 * s
    cs = [M("sv_leaf_big%d" % i, c, 0.95, spec=0.05) for i, c in enumerate(("#5fa550", "#70b45a", "#529648"))]
    for i, (tx, ty, tz, r) in enumerate(tops):
        capsule(G, (hx, hy, hz), (hx + (tx - hx) * 0.72, hy + (ty - hy) * 0.72, hz + (tz - hz) * 0.8), 0.34 * s, bark, 16)
        ball(G, (tx, ty, tz), r, r * 0.95, r * 0.7, cs[i % 3], 40, 22)
        for k in range(5):
            a = 2 * math.pi * k / 5 + i
            q = r * (0.44 + 0.06 * (k % 2))
            ball(G, (tx + 0.72 * r * math.cos(a), ty + 0.68 * r * math.sin(a), tz - 0.14 * r + 0.1 * r * (k % 3)), q, q, q * 0.85, cs[(i + k) % 3], 28, 15)
    return G.build()


def flowers(B, spots, z=0.0):
    """들꽃: 굵은 줄기 + 둥근 꽃잎 다섯."""
    st, mid = M("sv_stem", "#5f9f4e", 0.9, spec=0.06), M("sv_fmid", "#ffd257", 0.8, spec=0.08)
    for i, (x, y, s) in enumerate(spots):
        c = ("#ffffff", "#f7a8b8", "#ffcf5c")[i % 3]
        pm, h = M("sv_petal" + c[1:], c if c != "#ffffff" else "#f4efe6", 0.85, spec=0.08), 0.75 * s
        capsule(B, (x, y, z - 0.1), (x, y, z + h), 0.075 * s, st, 12)
        for k in range(5):
            a = 2 * math.pi * k / 5 + 0.3
            ball(B, (x + 0.24 * s * math.cos(a), y + 0.08 * s, z + h + 0.24 * s * math.sin(a)), 0.2 * s, 0.1 * s, 0.2 * s, pm, 18, 10)
        ball(B, (x, y + 0.15 * s, z + h), 0.15 * s, 0.11 * s, 0.15 * s, mid if c != "#ffcf5c" else M("sv_fmid2", "#a8683c", 0.8, spec=0.08), 18, 10)


def bus_sign(x, y, h=6.4, r=1.25):
    """글자 없는 정류장 표지: 굵은 기둥 + 둥근 판의 버스 그림 (앞 +y)."""
    G = SB("sv_sign")
    pole, rim, face, body = M("sv_pole", "#8c8478", 0.5, spec=0.3), M("sv_sign_rim", "#3f7f74", 0.6), M("sv_sign_face", "#f3e6c6", 0.7), M("sv_sign_bus", "#3f7f74", 0.6)
    cyl(G, (x, y, -0.2), (0, 0, 1), 0.15, h + 0.2, pole, sides=24)
    loft(G, [oval(x, y, z, q, q, 32) for q, z in ((0.62, -0.1), (0.62, 0.16), (0.52, 0.28), (0.2, 0.34))], M("sv_sign_base", "#a49a8c", 0.9, spec=0.08))
    cyl(G, (x, y + 0.08, h), (0, 1, 0), r, 0.26, rim, sides=56)
    cyl(G, (x, y + 0.1, h), (0, 1, 0), r * 0.86, 0.32, face, sides=56)
    G.build()
    yy = y + 0.44
    rbox("sv_sb", (x, yy, h + 0.08), (1.42, 0.16, 0.84), body, bevel=0.07)
    for dx in (-0.43, 0.0, 0.43):
        rbox("sv_sbw", (x + dx, yy + 0.07, h + 0.22), (0.32, 0.12, 0.34), face, bevel=0.04)
    G = SB("sv_sbg")
    for dx in (-0.4, 0.4):
        cyl(G, (x + dx, yy - 0.06, h - 0.4), (0, 1, 0), 0.2, 0.18, M("sv_sign_dk", "#2c5a54", 0.6), sides=28)
    G.build()


def bench(x, y, w=4.6, seat=1.4):
    """긴 나무 의자 (앞 +y). 앉는 면 seat."""
    l, d = wood("light"), wood("dark")
    for dy in (-0.42, 0.42):
        rbox("sv_bn", (x, y + dy, seat - 0.11), (w, 0.72, 0.22), l, bevel=0.07)
    for z in (seat + 0.8, seat + 1.55):
        rbox("sv_bnb", (x, y - 0.98, z), (w, 0.2, 0.56), l, bevel=0.07)
    for s in (-1, 1):
        q = x + s * (w / 2 - 0.55)
        rbox("sv_bnl", (q, y + 0.5, seat / 2 - 0.16), (0.36, 0.34, seat - 0.12), d, bevel=0.06)
        rbox("sv_bnl", (q, y - 1.18, seat / 2 + 0.82), (0.36, 0.3, seat + 2.0), d, bevel=0.06)
        rbox("sv_bnl", (q, y - 0.3, seat - 0.36), (0.3, 1.5, 0.26), d, bevel=0.05)


def picnic(x, y, top=2.1):
    """쉼터 나무 탁자 + 긴 걸상 둘 (탁자 윗면 top, 걸상 1.2)."""
    l, d = wood("light"), wood("dark")
    for k in (-1, 0, 1):
        rbox("sv_pt", (x, y + 0.78 * k, top - 0.12), (4.4, 0.7, 0.24), l, bevel=0.07)
    for s in (-1, 1):
        rbox("sv_pl", (x + s * 1.35, y, top / 2 - 0.18), (0.4, 1.3, top - 0.2), d, bevel=0.08)
        rbox("sv_pf", (x + s * 1.35, y, 0.96), (0.3, 4.3, 0.26), d, bevel=0.07)
        rbox("sv_pb", (x, y + s * 1.98, 1.1), (4.4, 0.86, 0.22), l, bevel=0.07)
        for q in (-1, 1):
            rbox("sv_pg", (x + q * 1.35, y + s * 1.98, 0.42), (0.34, 0.5, 0.94), d, bevel=0.07)
