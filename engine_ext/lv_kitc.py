# -*- coding: utf-8 -*-
"""32편 "레벨이 거꾸로 내려가는 용사" 세트C(마왕성 큰 방) 공용 부품 + 룩 (engine_ext, 2026-12). 전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음).

지어낸 성: 실제 게임·영화·건물의 디자인을 따르지 않음. 글씨·실제 문장(紋章) 없음. 무늬는 불꽃 한 송이뿐.
render/ 에 복사해서 setlib/lv_hall·lv_halldoor 가 import 한다. import 되면 LOOKS 에 룩을 등록한다. (31편 kw_kita, kw_kitb 필요)

룩: lv_hall_dark lv_hall_gold lv_hall_dawn lv_halldoor_dark lv_halldoor_open
불꽃은 프레임 식 드라이버라 어느 프레임부터 렌더해도 이어진다 (48프레임 반복).
반짝임 방지: 붙는 부품은 0.06 이상 띄우거나 파묻음. 가는 선·작은 점·반투명 재질 없음.
"""
import math

import kw_kita as W
from kw_kitb import spot                                                                    # noqa: F401
import sets as S

K, M, glow, sky_glow = W.K, W.M, W.glow, W.sky_glow
CX, COLH, VX, VZ, AP = 12.6, 14.6, 11.7, 16.4, 28.0       # 기둥 줄 x, 기둥 높이, 천장 시작 폭·높이, 꼭대기
WX = 18.6                                                  # 옆벽

_DOF = ((22.0, 0.0), (12.0, 2.0), (6.0, 4.5))
_SKY_DUSK = [(-0.2, "#5a2f5c"), (0.0, "#8a3f5e"), (0.12, "#6a3560"), (0.4, "#3c2450"), (1.0, "#241a3c")]
_SKY_GOLD = [(-0.2, "#ffd8a4"), (0.0, "#ffd8a0"), (0.12, "#ffc67e"), (0.35, "#fab062"), (1.0, "#ee9850")]
_SKY_DAWN = [(-0.2, "#ffe6c4"), (0.0, "#ffdcae"), (0.12, "#ffd0a8"), (0.35, "#c8c8e4"), (1.0, "#8cb4e8")]


def _look(name, mood, **k):
    d = dict(sat=1.1, contrast=0.06, bloom=0.4, bloom_threshold=0.88, bloom_size=0.6, haze=None, dof=_DOF, lv=mood, lights=1.0, no_stars=True,
             sun=dict(energy=0.0, elev=60.0, az=-30.0, color="#ffffff", angle=1.0, shadow=False))
    d.update(k)
    S.LOOKS[name] = d


_look("lv_hall_dark", "dark", exposure=0.26, lift=(0.012, 0.0, 0.014), ambient=dict(color="#a07cae", strength=0.5), night=True,
      sky=_SKY_DUSK, clouds=[(0.5, "#6a3458"), (0.75, "#a04c5c")])
_look("lv_hall_gold", "gold", exposure=0.2, sat=1.12, lift=(0.014, 0.006, 0.0), bloom=0.5, bloom_threshold=0.86, bloom_size=0.66,
      ambient=dict(color="#ffd79a", strength=0.72), sky=_SKY_GOLD, clouds=[(0.5, "#ffdcae"), (0.75, "#ffecce")])
_look("lv_hall_dawn", "dawn", exposure=0.2, sat=1.06, contrast=0.04, lift=(0.008, 0.005, 0.008), bloom=0.36, bloom_threshold=0.9,
      ambient=dict(color="#cdc4e2", strength=0.78), sky=_SKY_DAWN, clouds=[(0.5, "#ffe4cc"), (0.75, "#fff4e6")])
_look("lv_halldoor_dark", "dark", exposure=0.26, lift=(0.012, 0.0, 0.014), ambient=dict(color="#a07cae", strength=0.5),
      sky=_SKY_GOLD, clouds=[(0.5, "#ffdcae"), (0.75, "#ffecce")])
_look("lv_halldoor_open", "open", exposure=0.2, sat=1.1, lift=(0.012, 0.005, 0.004), bloom=0.46, bloom_threshold=0.87, bloom_size=0.64,
      ambient=dict(color="#dcb49c", strength=0.62), sky=_SKY_GOLD, clouds=[(0.5, "#ffdcae"), (0.75, "#ffecce")])

# 분위기별 빛: 채움빛, 위 면빛, 인물 주 빛, 불빛 세기
MOOD = {
    "dark": dict(fill=("#f2dcec", 0.78), top=("#c89cd8", 420.0), key=("#ffc49a", 1.35), fire=230.0, slit=("#b8405a", 1.3)),
    "gold": dict(fill=("#ffe8c0", 0.8), top=("#ffd890", 900.0), key=("#ffdf9c", 1.7), fire=170.0, slit=("#ffb04c", 1.3)),
    "dawn": dict(fill=("#fff0e4", 0.78), top=("#ffe6cc", 640.0), key=("#ffe2c0", 1.5), fire=60.0, slit=("#ffd8ac", 1.35)),
    "open": dict(fill=("#ffe6d0", 0.66), top=("#ffcc98", 560.0), key=("#ffd8a8", 1.2), fire=190.0, slit=("#d86a50", 1.3)),
}


def mats():
    """돌·쇠·천 재질 (검은 자줏빛 계열, 뒤에 흰 옷도 검은 옷도 묻히지 않는 중간 밝기)."""
    return dict(
        col=M("lv_col", "#66506f", 0.72, spec=0.3), trim=M("lv_trim", "#4c3957", 0.75, spec=0.3), cap=M("lv_cap", "#785f82", 0.72, spec=0.3),
        rib=M("lv_rib", "#5f4969", 0.8, spec=0.2), iron=M("lv_iron", "#3a2f45", 0.45, spec=0.5), gold=M("lv_gold", "#d9a040", 0.4, spec=0.55),
        red=M("lv_red", "#8c2f42", 0.95, spec=0.05), rug=M("lv_rugm", "#7c2b3e", 0.95, spec=0.04), wax=M("lv_wax", "#c8424c", 0.6, spec=0.3),
        floor=W.slabs("lv_floor", ("#5b4865", "#54425e", "#614e6b"), "#3f3049", 4.0, 3.4, 0.16, "xy", rough=0.7),
        wx=W.slabs("lv_wx", ("#594663", "#52405c", "#604c6a"), "#3e3048", 4.4, 2.3, 0.18, "xz"),
        wy=W.slabs("lv_wy", ("#594663", "#52405c", "#604c6a"), "#3e3048", 4.4, 2.3, 0.18, "yz"),
        vault=K.planks("lv_vault", ("#48384f", "#423349", "#4e3d56"), 2.5, 0.9, axis="y", seam="#33273c"))


# ------------------------------------------------------------------ 모양
def arch(q, r=0.0):
    """뾰족한 천장 단면 q 0(+x 아래) → 0.5(꼭대기) → 1(-x 아래). r 만큼 바깥으로."""
    s = 1.0 if q <= 0.5 else -1.0
    t = min(q, 1.0 - q) * 2.0
    a = t * math.pi / 2
    return (s * (VX + r) * math.cos(a) ** 0.86, VZ + (AP - VZ + r) * math.sin(a) ** 1.08)


def door_arch(w, h, n=24):
    """아치 문틀 안쪽 선 (+x 아래 → 꼭대기 → -x 아래). 폭 w, 높이 h, 위는 반원."""
    r = w / 2
    return [(r, 0.0)] + [(r * math.cos(math.pi * k / n), h - r + r * math.sin(math.pi * k / n)) for k in range(n + 1)] + [(-r, 0.0)]


def flame_mark(B, x, y, z, s, m, face=1, t=0.2):
    """불꽃 한 송이 무늬 (도톰한 부조). 가운데 아래 (x, z), 높이 2*s."""
    pts = [(0.0, 0.0), (0.42, 0.12), (0.66, 0.5), (0.6, 0.92), (0.34, 1.28), (0.12, 2.0), (-0.1, 1.42), (-0.34, 1.6), (-0.42, 1.2), (-0.64, 0.86), (-0.66, 0.46), (-0.42, 0.12)]
    r = [[(x + a * s, y + q * face, z + b * s) for a, b in pts] for q in (-0.12, t)]
    W.loft(B, r if face < 0 else [g[::-1] for g in r], m)


def still(*obs):
    """그림자를 던지지 않게 (기둥·벽 그림자가 인물에 걸치지 않음)."""
    for o in obs:
        o.visible_shadow = False


def column(x, y, m, h=COLH):
    """여덟 갈래 굵은 돌기둥: 네모 받침, 허리띠, 넓은 머리."""
    still(K.rbox("lv_cb0", (x, y, 0.45), (3.5, 3.5, 1.1), m["trim"], bevel=0.14))
    still(K.rbox("lv_cb1", (x, y, 1.3), (3.0, 3.0, 0.8), m["cap"], bevel=0.14))
    B = K.SB("lv_col")
    n = 64

    def ring(z, r, d):
        return [(x + r * (1 - d + d * abs(math.cos(4 * a)) ** 0.6) * math.cos(a), y + r * (1 - d + d * abs(math.cos(4 * a)) ** 0.6) * math.sin(a), z)
                for a in (2 * math.pi * k / n for k in range(n))]
    W.loft(B, [ring(1.6, 1.24, 0.12), ring(h * 0.5, 1.16, 0.12), ring(h - 1.0, 1.1, 0.12)], m["col"])
    for z, r in ((1.95, 1.42), (h - 1.75, 1.32)):
        W.torus(B, (x, y, z), r - 0.14, 0.24, m["cap"], "z", 44, 14)
    W.loft(B, [W.oval(x, y, h - 1.3, 1.16, 1.16, 48), W.oval(x, y, h - 0.75, 1.4, 1.4, 48, 3.0), W.oval(x, y, h - 0.3, 1.7, 1.7, 48, 5.0)], m["cap"])
    B.build(shadows=False)
    still(K.rbox("lv_cc", (x, y, h - 0.02), (3.6, 3.6, 0.72), m["cap"], bevel=0.12))


def brazier(x, y, z, s, m, e, legs=True):
    """세 발 달린 쇠 화로대: 굵은 기둥 위 넓은 그릇과 굵은 불꽃. z = 그릇 윗면."""
    B = K.SB("lv_braz")
    z0 = z - 3.6 * s if legs else z - 1.5 * s
    if legs:
        W.lathe(B, x, y, W.curve([(0.95 * s, z0 - 0.05), (0.95 * s, z0 + 0.22 * s), (0.4 * s, z0 + 0.5 * s), (0.2 * s, z0 + 1.0 * s), (0.2 * s, z - 1.1 * s), (0.34 * s, z - 0.85 * s)], 4), m["iron"], 32)
        W.ball(B, (x, y, z0 + 1.75 * s), 0.38 * s, 0.38 * s, 0.26 * s, m["gold"], 28, 16)
    W.lathe(B, x, y, W.curve([(0.14 * s, z - 1.0 * s), (0.6 * s, z - 0.75 * s), (0.95 * s, z - 0.3 * s), (1.02 * s, z), (0.82 * s, z), (0.6 * s, z - 0.22 * s), (0.05, z - 0.26 * s)], 4), m["iron"], 40)
    W.torus(B, (x, y, z), 0.93 * s, 0.13 * s, m["gold"], "z", 44, 12)
    B.build(shadows=False)
    W.fire(x, y, z - 0.16 * s, 1.15 * s, "#ff5a30", "#ffb048")
    if e:
        K.light((x, y, z + 1.3 * s), "#ff8a58", e, 0.9)


def candles(x, y, z, s, m, e):
    """붉은 촛대: 굵은 쇠 기둥, 가로 팔 하나, 굵은 붉은 초 셋."""
    B = K.SB("lv_cand")
    W.lathe(B, x, y, W.curve([(0.8 * s, z - 0.04), (0.8 * s, z + 0.2 * s), (0.3 * s, z + 0.45 * s), (0.17 * s, z + 0.9 * s), (0.17 * s, z + 4.0 * s)], 4), m["iron"], 28)
    W.tube(B, [(x - 1.15 * s, y, z + 3.7 * s), (x - 0.85 * s, y, z + 3.05 * s), (x, y, z + 2.8 * s), (x + 0.85 * s, y, z + 3.05 * s), (x + 1.15 * s, y, z + 3.7 * s)], 0.15 * s, m["iron"], 16, 6)
    tops = ((-1.15, 3.7), (0.0, 4.1), (1.15, 3.7))
    for dx, dz in tops:
        px, pz = x + dx * s, z + dz * s
        W.lathe(B, px, y, [(0.14 * s, pz - 0.1 * s), (0.44 * s, pz), (0.46 * s, pz + 0.14 * s), (0.1 * s, pz + 0.16 * s)], m["gold"], 28)
        W.lathe(B, px, y, [(0.29 * s, pz + 0.05 * s), (0.29 * s, pz + 0.95 * s), (0.22 * s, pz + 1.05 * s), (0.03, pz + 1.05 * s)], m["wax"], 28)
    B.build(shadows=False)
    for i, (dx, dz) in enumerate(tops):
        G = K.SB("lv_cfl%d" % i)
        W.lathe(G, 0, 0, W.curve([(0.04, 0.0), (0.2, 0.12), (0.25, 0.34), (0.18, 0.62), (0.03, 1.0)]), glow("#ff7a38", 2.8), 28)
        for o in G.build(shadows=False):
            o.location = (x + dx * s, y, z + (dz + 1.0) * s)
            o.scale = (s, s, s)
            W.drive(o, "scale", "%.3f*(1+0.13*sin(frame*2*pi*%d/48+%.2f)+0.06*sin(frame*2*pi*5/48+%.2f))" % (s, 3 + i % 2, i * 2.1 + x, i), 2)
    if e:
        K.light((x, y + 0.9 * s, z + 5.4 * s), "#ff8a58", e, 0.7)


def banner(x, y, z1, w, h, m, face=1):
    """벽에 거는 긴 붉은 깃발: 아래가 뾰족, 금빛 테두리, 불꽃 무늬. z1 = 위 끝."""
    B = K.Batch("lv_ban")
    a = w / 2
    for q0, q1, g, mt in ((0.0, 0.14, 0.0, m["gold"]), (0.05, 0.24, 0.24, m["red"])):
        pts = [(-a + g, z1 - g), (-a + g, z1 - h + 1.5 + g * 0.4), (0.0, z1 - h + g * 1.5), (a - g, z1 - h + 1.5 + g * 0.4), (a - g, z1 - g)]
        r = [[(x + p, y + q * face, z) for p, z in pts] for q in (q0, q1)]
        W.loft(B, r if face > 0 else [k[::-1] for k in r], mt)
    flame_mark(B, x, y + 0.3 * face, z1 - h * 0.62, w * 0.36, m["gold"], face, 0.1)
    B.build(shadows=False)
    B = K.SB("lv_banr")
    K.capsule(B, (x - a - 0.35, y + 0.22 * face, z1), (x + a + 0.35, y + 0.22 * face, z1), 0.2, m["iron"], 18)
    B.build(shadows=False)


def nave(m, mood, y0, y1, cols, cut_y):
    """바닥·기둥 줄·옆 복도·뾰족 천장. y0 뒷벽, y1 뒤쪽 끝(카메라 뒤로 여유), cols 기둥 y 목록. cut_y 앞벽."""
    md = MOOD[mood]
    ln, cy = y1 - y0, (y0 + y1) / 2
    B = K.Batch("lv_floor")
    B.box((0.0, cy, -0.5), (2 * WX + 1.0, ln + 1.0, 1.0), m["floor"])
    B.build()
    # 붉은 융단
    B = K.Batch("lv_rug")
    for w, z, mt in ((6.0, 0.07, m["gold"]), (5.2, 0.14, m["rug"])):
        B.box((0.0, cy + 0.2, z / 2 - 0.05), (w, ln - 0.2 - (6.0 - w), z + 0.1), mt)
    B.build(shadows=False)
    for sx in (-1, 1):
        B = K.Batch("lv_side")
        B.box((sx * (WX + 0.5), cy, 8.6), (1.0, ln + 1.0, 17.4), m["wy"])
        B.box((sx * (WX + CX) / 2, cy, COLH + 1.1), (WX - CX + 1.2, ln + 1.0, 0.8), m["trim"])             # 옆 복도 천장
        B.build(shadows=False)
        B = K.Batch("lv_beam")
        B.box((sx * CX, cy, COLH + 1.0), (2.7, ln + 0.6, 1.5), m["col"])
        B.box((sx * (CX - 0.2), cy, COLH + 1.95), (3.3, ln + 0.6, 0.5), m["cap"])
        K.bev(B.build(shadows=False), 0.1)
        K.rbox("lv_kick", (sx * (WX - 0.1), cy, 0.4), (0.7, ln - 0.4, 1.1), m["trim"], bevel=0.12)
        for i, y in enumerate(cols):
            column(sx * CX, y, m)
            if i + 1 < len(cols):                                                                          # 옆벽 세로로 긴 창 (빛)
                yy = (y + cols[i + 1]) / 2
                o = door_arch(2.0, 8.4, 16)
                G = K.Batch("lv_slit")
                f = [[(sx * (WX - d), yy + a * 1.32, 3.4 + b * 1.05) for a, b in o] for d in (-0.2, 0.3)]
                W.loft(G, f if sx > 0 else [r[::-1] for r in f], m["cap"])
                g = [[(sx * (WX - d), yy + a, 3.75 + b) for a, b in o] for d in (0.0, 0.38)]
                W.loft(G, g if sx > 0 else [r[::-1] for r in g], sky_glow("lv_slit_" + mood, *md["slit"]))
                G.box((sx * (WX - 0.42), yy, 7.6), (0.24, 0.34, 7.9), m["cap"])
                G.build(shadows=False)
    # 천장: 굵은 돌 켜 + 갈비
    B = K.SB("lv_vault")
    vs, fs = B.parts.setdefault(m["vault"], ([], []))
    n = 40
    for y in (y0 - 0.6, y1 + 0.6):
        for q in range(n + 1):
            a, z = arch(q / n)
            vs.append((a, y, z))
    for q in range(n):
        fs.append((q, q + 1, q + n + 2, q + n + 1))
    B.build(shadows=False)
    B = K.Batch("lv_ribs")
    for y in cols:
        out, inn = [arch(q / 32, 0.3) for q in range(33)], [arch(q / 32, -0.95) for q in range(33)]
        W.loft(B, [[(o[0], y - 0.6, o[1]), (o[0], y + 0.6, o[1]), (i[0], y + 0.6, i[1]), (i[0], y - 0.6, i[1])] for o, i in zip(out, inn)], m["rib"])
        B.box((0.0, y, AP - 0.9), (1.5, 1.5, 1.5), m["cap"])
    B.build(shadows=False)
    # 앞벽 (반대로 볼 때만 보임)
    with K.cut((0.0, cut_y, 0.0), (0.0, -1.0, 0.0)):
        B = K.Batch("lv_front")
        B.box((0.0, cut_y + 0.5, 14.5), (2 * WX + 1.0, 1.0, 30.0), m["wx"])
        B.build(shadows=False)


def lighting(mood, ys=(4.0, 18.0)):
    md = MOOD[mood]
    K.front_fill(*md["fill"])
    for y in ys:
        K.area((0.0, y, 15.0), md["top"][0], md["top"][1], size=13.0)
    key = S.sun(md["key"][1], 50.0, 24.0, md["key"][0], 4.0, True)
    key.name = "lv_key"
