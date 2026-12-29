# -*- coding: utf-8 -*-
"""41편 "범인이 탐정을 고용했다" 한설 세 가지 모습. 완전 오리지널, 전부 자체 디자인·직접 모델링(상업용 OK).
실제 작품의 인물·의상을 따르지 않음 (사냥 모자·파이프·글자·상표 없음). 칠하기·검사는 pk_cast(28편), 천 덮개는 wl_cast(34편), 밑창·띠는 kk_cast(38편).
    python make_faces_rb.py <engine_root> yr:hs,hk,extra
    python yr_cast.py <engine_root> [name ...]   /   python yr_cast.py --check [name ...]

- yr_hs 한설 (키 0.96, 표정 yr_hs_*), yr_hz 잠옷만 입은 한설 (단추 넷, 표정 yr_hs_sleep), yr_hk 일곱 살 한설 (키 0.64, 표정 yr_hk_*)
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kk_cast as KK  # noqa: E402
import yr_hair  # noqa: E402

PK, DR, MU, GP = KK.PK, KK.DR, KK.MU, KK.GP
Q, prism, tube, loft, smooth, cloth = KK.Q, KK.prism, KK.tube, KK.loft, KK.smooth, KK.cloth
ARMS, LEGS, _ss = KK.ARMS, KK.LEGS, KK._ss
_side, _sq, sole, toe, cuff, flat, pants = KK._side, KK._sq, KK.sole, KK.toe, KK.cuff, KK.flat, KK.pants
DR.dr_hair = MU.mu_hair = GP.gp_hair = PK.pk_hair = yr_hair

PJ, PJ_D, PJ_L = "#B9C6EE", "#94A5DA", "#DCE4FA"
COAT, COAT_D, COAT_DD = "#C58A4E", "#9C6635", "#744823"
BUNNY, BUNNY_D, BUNNY_IN, INK = "#F2B8C0", "#DD94A0", "#FBE0E2", "#4A3340"
GOLD, GOLD_D = "#E8B53A", "#B98524"
YEL, YEL_D, RED, RED_D, BOOT, BOOT_D, TROU = "#F3C545", "#D09A26", "#D4513F", "#AC3A2D", "#5F86B5", "#40618A", "#6B5A78"
SKIN, SKIN_K = "#F8D9BE", "#F9DDC6"
STAR_Y = (0.52, 0.14, -0.24, -0.62)                               # 단추 자리 (몸통 y). 셋째(-0.24)가 빠진 단추


def ring(r, rz, yf, yb, w, dz=0.0):
    return lambda: DR.ring_tube(DR._neck_path(r, rz, yf, yb, dz), lambda a, b: w)


def star(cx, cy, r, z0, z1, tilt=0.0):
    """끝이 둥근 다섯 갈래 별 단추: 도톰한 몸 + 한 단 올라온 가운데 (z0 앞, z1 뒤)."""
    def pts(k):
        P = []
        for i in range(70):
            t = 2 * math.pi * i / 70
            P.append((cx + r * k * (0.8 + 0.2 * math.cos(5 * t) - 0.02 * math.cos(10 * t)) * math.sin(t + tilt), cy + r * k * (0.8 + 0.2 * math.cos(5 * t) - 0.02 * math.cos(10 * t)) * math.cos(t + tilt)))
        return P
    return DR.join(prism(pts(1.0), z0 + 0.045, z1), prism(pts(0.74), z0, z0 + 0.06))


# ------------------------------------------------------------------ 잠옷
def pajama(missing):
    """라벤더빛 하늘색 잠옷: 둥근 깃, 앞단, 별 단추 네 자리."""
    out = cloth("Torso", (PJ,), y0=-1.06, y1=1.04, size=lambda v: (1.045 + 0.02 * v, 0.61 + 0.04 * v), n=8.5, nv=40, fold=0.006, kf=6)
    for a, ph in zip(ARMS, (0.0, 1.5)):
        out += cloth(a, (PJ,), y0=-0.52, y1=1.02, size=lambda v: (0.565 + 0.035 * v, 0.565 + 0.035 * v), n=4.5, fold=0.012, kf=6, nv=36, phase=ph)
        out.append((a, lambda: DR.ring_tube(lambda t: _sq(t, -0.55, 0.585), lambda t, b: (0.075, 0.085), 96, 16), PJ_D, "grass"))
    out.append(("Torso", lambda: flat([(0, 0.86, -0.63), (0, 0.4, -0.655), (0, -0.2, -0.67), (0, -0.98, -0.675)], [0.17, 0.17, 0.17, 0.17], 0.3), PJ_L, "grass"))   # 앞단
    for s in (-1, 1):                                              # 둥근 깃
        q = [(0.03, 0.9), (0.3, 1.0), (0.56, 0.96), (0.6, 0.8), (0.5, 0.64), (0.3, 0.6), (0.14, 0.7)]
        q = [tuple(p[:2]) for p in smooth([(x, y, 0) for x, y in q], 26)]
        out.append(("Torso", (lambda s=s, q=q: prism([(s * x, y) for x, y in (q[::-1] if s > 0 else q)], -0.745, -0.6)), PJ_D, "grass"))
    out.append(("Torso", ring(0.64, 0.61, 0.95, 1.05, (0.1, 0.1)), PJ_D, "grass"))
    for i, y in enumerate(STAR_Y):
        if i == 2 and missing:                                     # 셋째: 짧은 실밥 두 가닥만
            out.append(("Torso", lambda y=y: DR.join(tube(smooth([(0.0, y + 0.02, -0.7), (0.03, y - 0.01, -0.765), (0.075, y - 0.09, -0.775)], 12), 0.02, False, 12),
                                                     tube(smooth([(-0.01, y + 0.02, -0.7), (-0.04, y + 0.015, -0.76), (-0.095, y - 0.05, -0.765)], 12), 0.02, False, 12)), GOLD_D, "grass"))
        else:
            out.append(("Torso", (lambda i=i, y=y: star(0, y, 0.15, -0.85, -0.7, 0.12 * math.sin(2 * i))), GOLD, "grass"))
    return out


# ------------------------------------------------------------------ 토끼 슬리퍼
def bunny():
    """연분홍 토끼 슬리퍼: 폭신한 앞코에 얼굴, 짧은 두 귀."""
    out = []
    for l in LEGS:
        s = _side(l)
        cx = 0.06 * s
        out += [sole(l, BUNNY, out=0.57, front=0.6, y0=-0.96, y1=-0.6, heel=0.585), sole(l, BUNNY_D, out=0.61, front=0.95)]

        def nose(cx=cx):
            m = DR.ball((0, 0, 0), 1.0, 60, 40)
            D = np.array(m["verts"])
            E = np.sign(D) * np.abs(D) ** np.array([0.72, 0.85, 0.8])
            V = np.array([cx, -0.72, -0.6]) + E * np.array([0.5, 0.235, 0.37])
            return DR._finish(V, m["faces"])
        out.append((l, nose, BUNNY, "grass"))
        for q in (-1, 1):
            P = [(cx + q * 0.15, -0.56, -0.74), (cx + q * 0.18, -0.4, -0.79), (cx + q * 0.215, -0.24, -0.82)]
            out.append((l, (lambda P=P: loft(smooth(P, 14), list(np.interp(np.linspace(0, 1, 14), (0, 0.45, 1), (0.08, 0.1, 0.07))), 20)), BUNNY, "grass"))
            I = [(x, y + 0.03, z - 0.075) for x, y, z in P]
            out.append((l, (lambda I=I: loft(smooth(I[:], 12)[2:-1], [0.05] * 9, 16)), BUNNY_IN, "grass"))
        out.append((l, (lambda cx=cx: DR.join(*[DR.ball((cx + q * 0.16, -0.68, -0.945), (0.042, 0.055, 0.03), 22, 16) for q in (-1, 1)])), INK, "grass"))
        out.append((l, (lambda cx=cx: DR.ball((cx, -0.745, -0.965), (0.045, 0.034, 0.03), 22, 16)), BUNNY_D, "grass"))
    return out


# ------------------------------------------------------------------ 탐정 외투
def _ss01(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def coat():
    """캐러멜색 큰 외투: 앞이 활짝 열리고 자락이 다리 옆과 뒤를 따라 무릎까지. 큰 깃, 접은 소매, 뚜껑 주머니."""
    out = cloth("Torso", (COAT,), y0=-1.14, y1=1.075, size=lambda v: (1.13 + 0.05 * (2 * v - 1) ** 2, 0.76 + 0.05 * (2 * v - 1) ** 2), n=8, gap=lambda v: 0.4 - 0.04 * math.sin(math.pi * v), nv=50)
    part, body, c, k = out[0]

    def long_back():                                               # 뒤판만 조금 길게: 다리가 앞으로 나가도 허리 뒤로 잠옷이 안 보임
        m = body()
        V = np.array(m["verts"])
        V[:, 1] -= 0.24 * _ss01((-0.7 - V[:, 1]) / 0.4) * _ss01((V[:, 2] - 0.25) / 0.3)
        return DR._finish(V, m["faces"])
    out[0] = (part, long_back, c, k)
    hem = lambda u, v: (1 if v > 0.9 else 0, 0.0, 0.0)
    for l, ph in zip(LEGS, (0.0, 1.1)):
        s = _side(l)
        for part, fn, c, k in cloth(l, (COAT, COAT_D), y0=-0.36, y1=0.98, size=lambda v: (0.64 + 0.09 * v, 0.74 + 0.13 * v), n=5, fold=0.022, kf=7, cells=hem, phase=ph):
            def open_front(fn=fn, s=s):
                m = fn()
                V = np.array(m["verts"])
                x, z = V[:, 0] * s, V[:, 2]
                f = z < 0.0
                k_ = np.clip((0.28 - x) / 0.06, 0, 1) * f
                V[:, 2] = z + (np.maximum(z, -0.4) - z) * k_
                V[:, 0] = np.maximum(x, np.where(z > 0.3, -0.496 if s > 0 else -0.57, -0.44)) * s
                if s < 0:                                          # 뒤 가운데는 한쪽 자락이 다른 쪽 밑으로 겹쳐 틈이 안 보임
                    V[:, 2] -= 0.07 * np.clip((-0.36 - x) / 0.1, 0, 1) * (z > 0.3)
                return DR._finish(V, m["faces"])
            out.append((part, open_front, c, k))
    for s in (-1, 1):
        q = [(0.33, 1.0), (0.68, 0.98), (0.88, 0.62), (0.7, 0.5), (0.8, 0.36), (0.38, -0.3)]
        out.append(("Torso", (lambda s=s, q=q: prism([(s * x, y) for x, y in (q[::-1] if s > 0 else q)], -0.9, -0.7)), COAT_D, "grass"))
        out += [("Torso", (lambda s=s, y=y: DR.ball((s * 0.56, y, -0.83), (0.085, 0.085, 0.055), 28, 18)), COAT_DD, "grass") for y in (-0.42, -0.78)]
    for a, ph in zip(ARMS, (0.0, 1.6)):
        out += cloth(a, (COAT,), y0=-0.52, y1=1.13, size=lambda v: (0.645 + 0.035 * v, 0.645 + 0.035 * v), n=4.5, fold=0.02, kf=6, nv=40, phase=ph)
        out.append((a, lambda: DR.ring_tube(lambda t: _sq(t, -0.5, 0.675), lambda t, b: (0.09, 0.14), 96, 18), COAT_D, "grass"))
    out.append(("Torso", ring(0.75, 0.76, 0.98, 1.1, (0.13, 0.12)), COAT_D, "grass"))
    return out


PLEGS = ((-0.56, PJ), (-2, BUNNY))


def hs():
    ms = pajama(True) + pants(PJ, PJ_D) + bunny() + coat() + [("Torso", lambda: yr_hair.fall(4101), "#FFFFFF", "hair")]
    return Q(SKIN, ("yr_wave", "#FFFFFF"), 4101, 0.96, [], ms, PLEGS, 0.4, kind="hoodie", main=PJ, trim=PJ, inner=PJ, arm=PJ, sleeve=-0.54)


def hz():
    ms = pajama(False) + pants(PJ, PJ_D) + bunny() + [("Torso", lambda: yr_hair.fall(4101), "#FFFFFF", "hair")]
    return Q(SKIN, ("yr_wave", "#FFFFFF"), 4101, 0.96, [], ms, PLEGS, 0.4, kind="hoodie", main=PJ, trim=PJ, inner=PJ, arm=PJ, sleeve=-0.54)


# ------------------------------------------------------------------ 일곱 살 한설
def hk():
    """노란 겉옷(둥근 자락, 큰 단추 셋), 빨간 목도리, 파란 장화."""
    hem = lambda u, v: (1 if v > 0.87 else 0, 0.0, 0.0)
    ms = cloth("Torso", (YEL,), y0=-1.12, y1=1.05, size=lambda v: (1.08 + 0.06 * v, 0.65 + 0.12 * v), n=7.5, nv=44)
    for l, ph in zip(LEGS, (0.0, 1.1)):
        ms += cloth(l, (YEL, YEL_D), y0=0.34, y1=0.98, size=lambda v: (0.62 + 0.05 * v, 0.72 + 0.08 * v), n=4.5, fold=0.014, kf=6, cells=hem, phase=ph, nv=30)
        ms += cloth(l, (BOOT,), y0=-0.94, y1=-0.16, size=lambda v: (0.565, 0.565), n=5, nv=26)
        ms += [cuff(l, -0.2, 0.555, (0.085, 0.1), BOOT_D), sole(l, BOOT, out=0.585, front=0.6, y0=-0.96, y1=-0.6, heel=0.595), sole(l, BOOT_D, out=0.62, front=0.87), (l, (lambda s=_side(l): toe(s)), BOOT, "grass")]
    for a, ph in zip(ARMS, (0.0, 1.5)):
        ms += cloth(a, (YEL,), y0=-0.5, y1=1.12, size=lambda v: (0.6 + 0.04 * v, 0.6 + 0.04 * v), n=4.5, fold=0.014, kf=6, nv=38, phase=ph)
        ms.append((a, lambda: DR.ring_tube(lambda t: _sq(t, -0.52, 0.62), lambda t, b: (0.09, 0.1), 96, 16), YEL_D, "grass"))
    ms.append(("Torso", lambda: flat([(0, 0.8, -0.69), (0, 0.2, -0.73), (0, -0.5, -0.765), (0, -1.06, -0.785)], [0.16] * 4, 0.3), YEL_D, "grass"))
    ms += [("Torso", (lambda y=y, z=z: DR.ball((0, y, z), (0.13, 0.13, 0.07), 32, 18)), "#8A5A3C", "grass") for y, z in ((0.22, -0.81), (-0.24, -0.835), (-0.7, -0.855))]
    k = (0.36, 0.7, -0.93)                                         # 목도리: 두 겹 + 매듭 + 짧은 두 자락
    ms += [("Torso", ring(0.73, 0.75, 0.95, 1.1, (0.16, 0.15)), RED, "grass"), ("Torso", ring(0.66, 0.77, 0.79, 1.0, (0.11, 0.1)), RED_D, "grass"), ("Torso", lambda: DR.ball(k, (0.16, 0.15, 0.11), 30, 20), RED, "grass")]
    for dx, L, i in ((0.08, 0.66, 0), (-0.13, 0.52, 1)):
        P = [(k[0], k[1] - 0.05, k[2] + 0.02), (k[0] + 0.7 * dx, k[1] - 0.5 * L, k[2] - 0.05 * i), (k[0] + dx, k[1] - L, k[2] + 0.01 - 0.05 * i)]
        ms.append(("Torso", (lambda P=P: flat(P, [0.08, 0.13, 0.15], 0.42)), RED_D if i else RED, "grass"))
    return Q(SKIN_K, ("yr_bob", "#FFFFFF"), 4102, 0.64, [], ms, ((-0.2, TROU), (-2, BOOT)), 0.4, kind="hoodie", main=YEL, trim=YEL, inner=YEL, arm=YEL, sleeve=-0.54)


YR_CAST = {"yr_hs": hs(), "yr_hz": hz(), "yr_hk": hk()}
PK.PK_CAST.update(YR_CAST)


def build(eng, name):
    PK.build(eng, name)
    yr_hair.texture(os.path.join(eng, "assets", "avatars_classic", name, "hair.png"))


def check(name):
    s = YR_CAST[name]
    return list(DR.check_gaps(s)) + list(DR.mesh_check(name, s)) + list(DR.side_check(s)) + list(PK.hair_dig(s))


if __name__ == "__main__":
    eng = sys.argv[1]
    names = sys.argv[2:] or list(YR_CAST)
    if eng == "--check":
        nbad = 0
        for n in names:
            for b in check(n):
                nbad += 1
                print(n, b)
        print("check:", len(names), "cast,", nbad, "close faces")
        sys.exit(1 if nbad else 0)
    for n in names:
        build(eng, n)
