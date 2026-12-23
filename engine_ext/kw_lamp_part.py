# -*- coding: utf-8 -*-
"""31편 이야기의 핵심 등불 한 개 (kw_past 처마, kw_store 뒷벽, 간판, 소품이 모두 이 모양). 전부 직접 모델링, 외부 소스·글씨·무늬 없음.

    import kw_lamp_part as L
    L.lamp("kw_l", x, y, z, s=1.0, on=True)          # z = 고리 맨 위. 아래로 2.06*s, 지붕 폭 1.5*s
    L.lamp(..., base=True)                            # z = 바닥 (놓는 등불). 위로 2.06*s
    L.lamp(..., on=False)                             # 불꽃 없이 심지만 (꺼진 등불)
    r = L.lamp(...); r["flame"]                       # 불꽃 물체들 (크기를 줄여 꺼지게 할 때 r["flame"] 의 scale 을 쓰면 됨. 원점은 심지 자리)
    r["wick"]                                         # 심지 자리 (x, y, z): 점 빛은 L.shine(r) 로 따로 켬

모양: 사방이 트인 네모 나무 등롱. 끝이 살짝 들린 지붕, 놋쇠 고리와 꼭지, 기둥 넷, 놋쇠 기름 종지, 물방울 불꽃 (유리 없음, 48프레임 반복).
"""
import math

import mu_kitc as K

WOOD, WOOD2, BRASS = "#6a3a3e", "#4e2a34", "#dca548"
OUT, IN = "#ff9a32", "#ffe08a"
H = 2.06


def mats():
    return K.M("kw_lamp_wood", WOOD, 0.55, spec=0.3), K.M("kw_lamp_wood2", WOOD2, 0.6, spec=0.25), K.M("kw_lamp_brass", BRASS, 0.35, spec=0.6)


def _sq(B, x, y, prof, m, sq=9.0, n=40):
    """prof 의 각 칸은 (반지름, z) 또는 (반지름, z, 모서리 들림)."""
    rings = []
    for q in prof:
        g = K.oval(x, y, q[1], q[0], q[0], n, sq)
        up = q[2] if len(q) > 2 else 0.0
        rings.append([(a, b, c + up * (min(abs(a - x), abs(b - y)) / q[0]) ** 2.5) for a, b, c in g] if up else g)
    K.loft(B, rings, m)


def _ring(B, x, y, z, R, r, m, seg=28, rg=10):
    vs, fs = B.parts.setdefault(m, ([], []))
    o = len(vs)
    for i in range(seg):
        a = 2 * math.pi * i / seg
        for k in range(rg):
            b = 2 * math.pi * k / rg
            u = R + r * math.cos(b)
            vs.append((x + u * math.cos(a), y - r * math.sin(b), z + u * math.sin(a)))
    for i in range(seg):
        for k in range(rg):
            a, b = o + i * rg, o + ((i + 1) % seg) * rg
            fs.append((a + k, b + k, b + (k + 1) % rg, a + (k + 1) % rg))


def _drop(prof, sub=5):
    P, out = [prof[0]] + list(prof) + [prof[-1]], []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1:i + 3]
        for k in range(sub):
            t = k / sub
            out.append(tuple(0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    return [(max(0.012, r), z) for r, z in out + [prof[-1]]]


def flame(name, x, y, z, s=1.0, move=True, power=1.0):
    """물방울 불꽃 (바깥 호박색 + 앞뒤 속불꽃). 원점 = 심지. 48프레임 반복으로 살짝 흔들림."""
    out = []
    prof = _drop([(0.05, 0.0), (0.19, 0.07), (0.23, 0.2), (0.165, 0.38), (0.07, 0.5), (0.012, 0.6)])
    for i, (dy, q, c, e) in enumerate(((0.0, 1.0, OUT, 1.35), (0.13, 0.6, IN, 1.7), (-0.13, 0.6, IN, 1.7))):
        B = K.SB("%s_%d" % (name, i))
        K.loft(B, [K.oval(0, 0, h, r, r, 28) for r, h in prof], K.glow(c, e * power))
        for o in B.build(shadows=False):
            o.location = (x, y + dy * s, z + (0.03 * s if i else 0.0))
            o.scale = (q * s, q * s, q * s)
            if move:
                w = "(1+0.06*sin(frame*2*pi*2/48+%.2f)+0.035*sin(frame*2*pi*5/48+%.2f))" % (0.7 * i, 1.3 * i)
                K.drive(o, "scale", "%.4f*%s" % (q * s, w), 2)
                K.drive(o, "rotation_euler", "0.06*sin(frame*2*pi*1/48+0.6)", 1)
            out.append(o)
    return out


def lamp(name, x, y, z, s=1.0, on=True, base=False, move=True, ring=True, power=1.0):
    wood, dark, brass = mats()
    t = z + H * s if base else z                                                        # t = 고리 맨 위
    v = lambda q: [(c[0] * s, t + c[1] * s) + tuple(k * s for k in c[2:]) for c in q]                                    # noqa: E731
    B = K.Batch(name + "_f")
    if ring:
        _ring(B, x, y, t - 0.17 * s, 0.12 * s, 0.05 * s, brass)
    K.loft(B, [K.oval(x, y, h, r, r, 24) for r, h in v([(0.05, -0.27), (0.13, -0.31), (0.16, -0.38), (0.12, -0.46), (0.1, -0.5)])], brass)
    _sq(B, x, y, v([(0.12, -0.46), (0.2, -0.5), (0.36, -0.6, 0.01), (0.56, -0.7, 0.05), (0.77, -0.75, 0.13), (0.78, -0.82, 0.13), (0.6, -0.84, 0.04)]), wood)      # 지붕
    _sq(B, x, y, v([(0.5, -0.66), (0.52, -0.93), (0.4, -0.93)]), dark)                                                                     # 처마 밑 틀
    _sq(B, x, y, v([(0.52, -1.74), (0.52, -1.84), (0.64, -1.84), (0.66, -1.88), (0.66, -1.99), (0.6, -2.06)]), wood)                       # 바닥판
    obs = B.build()
    B = K.Batch(name + "_p")
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.box((x + sx * 0.43 * s, y + sy * 0.43 * s, t - 1.33 * s), (0.12 * s, 0.12 * s, 0.98 * s), dark)
    obs += K.bev(B.build(), 0.025 * s)
    B = K.Batch(name + "_c")
    K.loft(B, [K.oval(x, y, h, r, r, 28) for r, h in v([(0.14, -1.76), (0.17, -1.7), (0.27, -1.62), (0.29, -1.55), (0.22, -1.55), (0.18, -1.59), (0.03, -1.6)])], brass)
    K.loft(B, [K.oval(x, y, h, r, r, 14) for r, h in v([(0.045, -1.62), (0.045, -1.5), (0.03, -1.48)])], K.M("kw_wick", "#3a2a2c", 0.9, spec=0.05))
    obs += B.build()
    K.smooth([o for o in obs if not o.name.startswith(name + "_p")], 40)
    wick = (x, y, t - 1.56 * s)
    return dict(body=obs, flame=flame(name + "_fl", wick[0], wick[1], wick[2], s, move, power) if on else [], wick=wick, s=s)


def shine(r, energy=60.0, color="#ffb562"):
    """등불 둘레를 밝히는 점 빛 (불꽃 자리)."""
    x, y, z = r["wick"]
    return K.light((x, y + 0.1 * r["s"], z + 0.3 * r["s"]), color, energy, 0.25 * r["s"])
