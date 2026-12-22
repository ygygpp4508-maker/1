# -*- coding: utf-8 -*-
"""21편 "매일 아침 직업이 바뀌는 마을, 오늘 내 카드는 '왕'이었다" 인물. 완전 오리지널 마을, 전부 자체 디자인·직접 모델링(상업용 OK).
실제 게임·애니·동화(로블록스 공식 에셋 등)의 인물·옷·왕관·문양을 따르지 않음. 옷은 무늬 없는 단색 면 위주.

몸은 블록 몸 + 옷 칠하기(jb_color), 머리는 jb_hair(새 스타일 wolf_tail·high_braid·flick_crop·bun_fringe·short_brush, 그 밖엔 예전 스타일 그대로),
망토·털 깃·왕관·메달·어깨받이·수염은 매끈한 메시(이 파일), 앞치마·로브 자락·주머니는 상자 부품(몸 0.06+, 부품끼리 0.04+),
표정은 make_faces_jb.py (14~20편과 같은 원래 만화 표정).

    python jb_cast.py <engine_root> [name ...]
    python jb_cast.py --check [name ...]

jb_taeo_king 은 서 있는/걷는 장면용(망토 무릎까지), jb_taeo_king_sit 은 앉기·무릎 꿇기용(망토가 바닥을 뚫지 않게 엉덩이까지).
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gr_cast as GR  # noqa: E402
import ng_hair  # noqa: E402
import jb_hair  # noqa: E402

CV, MC, Mesh = GR.CV, GR.MC, GR.Mesh
hexc, shade = GR.hexc, GR.shade
check_gaps = GR.check_gaps
_ss = GR._ss
LEGS = ("Left Leg", "Right Leg")
ARMS = ("Left Arm", "Right Arm")


# ------------------------------------------------------------------ 옷 칠하기 (무늬 폭 0.1 이상, 가는 선·격자 없음)
def jb_color(part, p, n, spec):
    g = spec.get("jb")
    if not g:
        return None
    x, y, z = p
    front = n[2] < -0.5
    side = abs(n[0]) > 0.5
    skin = hexc(spec["skin"])
    kind = g["kind"]
    C = {k: hexc(v) for k, v in g.items() if isinstance(v, str) and v.startswith("#")}
    if part == "Torso":
        S = C["shirt"]
        c = S.copy()
        if kind == "vest":                                      # 흰 셔츠 + 앞이 열린 짧은 조끼 + 허리띠
            if front and y > 0.66 and abs(x) < 0.26 - (1.0 - y) * 0.55:
                c = skin
            elif front and y > 0.62 and abs(x) < 0.36:
                c = shade(S, 0.9)                               # 셔츠 깃
            open_w = 0.34 + max(0.0, -y) * 0.12
            if y > -0.52 and not (front and abs(x) < open_w):
                c = C["vest"]
                if (front and abs(x) < open_w + 0.12) or y < -0.4:
                    c = shade(C["vest"], 0.8)                   # 조끼 가장자리 띠
            if -0.8 < y < -0.6:
                c = C["belt"]
                if front and abs(x) < 0.13:
                    c = C["buckle"]
            if y <= -0.8:
                c = C["pants"]
            return c
        if kind == "work":                                      # 작업복 (청소부 왕, 빵집): 단추 3, 허리 끈
            if front and y > 0.7 and abs(x) < 0.34:
                c = shade(S, 0.86)
            if not front and "tie" in C and abs(y + 0.45) < 0.09:
                c = C["tie"]                                    # 앞치마 허리끈 (옆·뒤)
            if y < -0.88:
                c = C["pants"]
            return c
        if kind == "robe":                                      # 긴 로브 + 굵은 띠
            if front and y > 0.5 and abs(x) < 0.1 + (y - 0.5) * 0.44:
                c = C["inner"]
            elif front and y > 0.38 and abs(x) < 0.24 + (y - 0.5) * 0.44:
                c = C["trim"]                                   # 깃 테 0.14
            if -0.62 < y < -0.36:
                c = C["sash"]
            return c
        if kind == "pinafore":                                  # 셔츠 + 멜빵 (미루 치마바지, 렌 바지): 가슴판 + 어깨끈
            D = C["bib"]
            if front and y > 0.8 and abs(x) < 0.3:
                c = shade(S, 0.88)
            if y < -0.3:
                c = D
                if y > -0.44:
                    c = shade(D, 0.84)                          # 허리단
            elif front and abs(x) < 0.55 and y < 0.36:
                c = D
                if y > 0.24:
                    c = shade(D, 0.84)
            elif abs(abs(x) - 0.46) < 0.11 and not side and not (g.get("one_strap") and x > 0):
                c = D                                           # 어깨끈
            if front and y > 0.2 and not (g.get("one_strap") and x > 0) and (abs(x) - 0.46) ** 2 + (y - 0.42) ** 2 < 0.09 ** 2:
                c = C["button"]
            return c
        if kind == "town":
            if "vest" in C and not (front and abs(x) < 0.36):
                c = C["vest"]
                if front and abs(x) < 0.48:
                    c = shade(C["vest"], 0.8)
            if front and y > 0.68 and abs(x) < 0.32 - (1 - y) * 0.6:
                c = shade(S, 0.82) if "vest" in C else skin
            if -0.66 < y < -0.46:
                c = C["belt"]
            if y <= -0.66 and "vest" not in C:
                c = shade(S, 0.92)
            return c
        return None
    if part in ARMS:
        S = C["shirt"]
        if y < -0.72:
            return skin
        end = g.get("sleeve", -0.72)                            # 소매 끝 높이 (걷은 소매/반소매)
        if y < end:
            return skin
        if y < end + 0.16:
            return C.get("cuff", shade(S, 0.86))
        return S
    if part in LEGS:
        B, Pn = C["boots"], C["pants"]
        boot = g.get("boot_top", -0.5)
        if y < boot:
            if n[1] < -0.5:
                return shade(B, 0.6)
            if y > boot - 0.13:
                return shade(B, 1.25)                           # 장화 목
            if g.get("lace") and front and abs(x) < 0.3 and abs(y - (boot - 0.25)) < 0.055:
                return shade(B, 0.62)                           # 굵은 가죽 끈
            return B
        hem = g.get("hem", -9)
        if y > hem:
            return shade(Pn, 0.84) if y < hem + 0.12 else Pn
        if "sock" in C and y < g.get("sock_top", -0.2):
            return shade(C["sock"], 0.86) if y > g.get("sock_top", -0.2) - 0.11 else C["sock"]
        return skin
    return None


_prev = MC.kingdom_color


def _color(part, p, n, spec):
    c = jb_color(part, p, n, spec)
    return c if c is not None else _prev(part, p, n, spec)


MC.kingdom_color = _color


# ------------------------------------------------------------------ 상자 부품
def _leg(part, y0, y1, out=0.07, inner=0.47, z=None):
    """다리 둘레 상자 (다리 좌표). 두 다리 안쪽 면은 서로 겹치지 않게 inner 에서 멈춤(다리 속). 왼다리 안쪽 = +x."""
    s = 1 if part == "Left Leg" else -1
    a, b = -(0.5 + out) * s, inner * s
    zz = (0, 1 + 2 * out) if z is None else z
    return ((a + b) / 2, (y0 + y1) / 2, zz[0], abs(b - a), y1 - y0, zz[1])


def pouch():
    """작은 가죽 공구 주머니 (허리 앞 오른쪽): 몸 앞면에서 0.07."""
    return [("Torso", [(0.62, -0.745, -0.6, 0.46, 0.37, 0.34)], "#7A4E2C"),
            ("Torso", [(0.62, -0.64, -0.8, 0.54, 0.22, 0.05)], "#5E3A20"),
            ("Torso", [(0.62, -0.7, -0.85, 0.13, 0.13, 0.04)], "#D2AC58")]


def apron(col, pocket, z=-0.6, bib=0.62, w=1.66, y0=-0.98):
    # 판 뒤쪽은 몸(배) 속까지 이어서 옆이나 무릎 꿇을 때 판이 떠 보이지 않게
    zc, dz = z + 0.07, 0.2
    out = [("Torso", [(0, (bib + y0) / 2, zc, w, bib - y0, dz),
                      (-0.52, bib + 0.19, zc, 0.18, 0.36, dz), (0.52, bib + 0.19, zc, 0.18, 0.36, dz)], col),
           ("Torso", [(0, -0.5, z - 0.07, 0.86, 0.42, 0.05)], pocket)]
    for l in LEGS:
        s = 1 if l == "Left Leg" else -1
        out.append((l, [(0.04 * s, 0.4, -0.47, 0.86, 1.12, 0.22)], col))
    return out


def robe_legs(col, trim, bottom=-0.82):
    out = []
    for l in LEGS:
        out.append((l, [_leg(l, bottom, 0.97)], col))
        out.append((l, [_leg(l, bottom - 0.05, bottom + 0.17, out=0.115, inner=0.42)], trim))
    return out


def culottes(col, hem):
    out = []
    for l in LEGS:
        out.append((l, [_leg(l, -0.02, 0.94, out=0.1)], col))
        out.append((l, [_leg(l, -0.07, 0.1, out=0.15, inner=0.42)], hem))
    return out


# ------------------------------------------------------------------ 메시 부품
def _sheet(fn, nu, nv, th):
    """가운데 면 fn(u, v) -> (점, 법선) 둘레로 두께 th 의 닫힌 판."""
    T, B = [], []
    for i in range(nu):
        ra, rb = [], []
        for j in range(nv):
            p, n = fn(i / (nu - 1), j / (nv - 1))
            ra.append(p + n * th / 2)
            rb.append(p - n * th / 2)
        T.append(ra)
        B.append(rb)
    m = Mesh()
    m.grid(T)
    m.grid([list(reversed(r)) for r in B])
    idx = [(i, 0) for i in range(nu)] + [(nu - 1, j) for j in range(1, nv)] + [(i, nv - 1) for i in range(nu - 2, -1, -1)] + \
          [(0, j) for j in range(nv - 2, 0, -1)]
    m.grid([[B[i][j], T[i][j]] for i, j in idx], closed_u=True)
    _outward_faces(m)
    return m


def _outward_faces(m):
    """닫힌 메시의 부피 부호로 면 방향을 바깥으로."""
    V = np.array(m.V)
    F = np.array(m.F)
    c = V.mean(0)
    vol = np.einsum("ij,ij->i", V[F[:, 0]] - c, np.cross(V[F[:, 1]] - c, V[F[:, 2]] - c)).sum()
    if vol < 0:
        m.F = [[a, d, b] for a, b, d in m.F]


CAPE_TOP = 1.02


def cape_surface(bottom, flare=0.5, zend=1.12):
    """망토 가운데 면 (몸통 좌표). 팔이 뒤로 흔들려도 닿지 않게 팔 높이(y > -1)에서는 폭 ±1.0, 그 아래로 퍼짐. 큰 주름 4개."""
    def pt(u, v):
        y = CAPE_TOP + (bottom - CAPE_TOP) * v
        w = 0.99 + flare * _ss(-y, 0.8, 2.1)
        s = u * 2 - 1
        d = (CAPE_TOP - y) / 3.0
        z = 0.64 + (zend - 0.64) * d ** 1.2 + 0.055 * min(1, d * 2.4) * math.cos(s * math.pi * 4) - 0.1 * s * s * min(1, d * 1.5)
        return np.array([s * w, y, z])

    def fn(u, v):
        e = 1e-3
        a = pt(min(1, u + e), v) - pt(max(0, u - e), v)
        b = pt(u, min(1, v + e)) - pt(u, max(0, v - e))
        n = np.cross(a, b)
        n /= np.linalg.norm(n)
        return pt(u, v), n if n[2] > 0 else -n
    return fn


def cape(bottom=-2.0, **kw):
    """-> [(메시, 이름)] 망토 판(두께 0.07) + 금색 테두리 띠(두께 0.18, 망토 양면에서 0.055 바깥)."""
    f = cape_surface(bottom, **kw)
    out = [(_sheet(f, 61, 25, 0.07).mesh(), "cape")]
    H = CAPE_TOP - bottom
    vb = 1 - 0.24 / H                                           # 아래 띠 0.24
    rim = lambda u, v: f(u, vb + (1.012 - vb) * v)
    out.append((_sheet(rim, 61, 5, 0.18).mesh(), "trim"))
    for a, b in ((-0.004, 0.075), (1.004, 0.925)):             # 옆 띠 (아래 띠 바로 위까지)
        out.append((_sheet(lambda u, v, a=a, b=b: f(a + (b - a) * u, 0.02 + (vb - 0.036 / H - 0.02) * v), 5, 25, 0.18).mesh(), "trim"))
    return out


def cape_front(red, gold):
    """어깨 위 천 + 앞으로 넘어온 좁은 앞자락 두 장 + 안쪽 금색 띠 (팔 x±1 안쪽만)."""
    out = [("Torso", [(0, 1.025, 0.0, 1.86, 0.15, 1.2)], red)]
    for s in (-1, 1):
        out.append(("Torso", [(s * 0.8, 0.245, -0.61, 0.38, 1.45, 0.08)], red))
        out.append(("Torso", [(s * 0.62, 0.225, -0.63, 0.16, 1.53, 0.14)], gold))
    return out


def fur_collar():
    """둥근 흰 털 깃: 목 둘레 도톰한 고리, 굵고 부드러운 몽글 굴곡 (가는 털 없음)."""
    m = Mesh()
    pts, nu, seg = [], 120, 16
    P = []
    for i in range(nu):
        a = 2 * math.pi * i / nu
        ca = math.cos(a)                                        # +1 앞
        c = np.array([math.sin(a) * 0.86, 1.22 - (0.27 if ca > 0 else 0.06) * ca * ca, -ca * (0.74 if ca > 0 else 0.78)])
        out = np.array([math.sin(a), 0, -ca])
        ring = []
        for k in range(seg):
            b = 2 * math.pi * k / seg
            r = 0.165 + 0.022 * math.cos(a * 15 + 1.4 * math.sin(b)) + 0.01 * math.cos(3 * b + a * 6)
            ring.append(c + (out * math.cos(b) + np.array([0, 1.0, 0]) * math.sin(b)) * r)
        P.append(ring + [ring[0]])
    m.grid(P, closed_u=True)
    _outward_faces(m)
    return m.mesh()


CROWN = dict(r=0.82, y=0.43, tilt=6.0)                           # 머리 좌표, 띠 안쪽 반지름


def crown():
    """금빛 왕관 (오리지널): 낮은 띠 + 둥근 뾰족 5개(끝에 구슬) + 앞 큰 보석 하나. 머리보다 살짝 큼, 뒤로 6도 기욺.
    -> [(메시, 색)]"""
    r0, y0 = CROWN["r"], CROWN["y"]
    a = math.radians(CROWN["tilt"])
    R = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    piv = np.array([0, y0, 0])

    def T(p):
        return R @ (np.array(p, float) - piv) + piv

    def ring(rin, rout, ylo, yhi, nu=140):
        P = []
        for i in range(nu):
            az = 2 * math.pi * i / nu
            yh = yhi(az) if callable(yhi) else yhi
            fl = 0.05 * max(0.0, yh - y0 - 0.2)
            d = np.array([math.sin(az), 0, -math.cos(az)])
            Y = np.array([0, 1.0, 0])
            row = [(rin, ylo), (rout, ylo), (rout, (ylo + yh) / 2), (rout + fl, yh - 0.03), (rout + fl - 0.02, yh), (rin + fl + 0.02, yh),
                   (rin + fl, yh - 0.03), (rin, (ylo + yh) / 2), (rin, ylo)]
            P.append([T(d * r + Y * y) for r, y in row])
        m = Mesh()
        m.grid(P, closed_u=True)
        _outward_faces(m)
        return m.mesh()

    def peak(az):                                              # 앞(az 0)에 하나, 72도마다
        c = 0.5 + 0.5 * math.cos(5 * az)
        return y0 + 0.2 + 0.27 * c ** 1.6
    out = [(ring(r0, r0 + 0.06, y0 + 0.02, peak), "#E9B93C"),
           (ring(r0 - 0.045, r0 + 0.11, y0 - 0.03, y0 + 0.14), "#D29E2A")]
    for k in range(5):
        az = 2 * math.pi * k / 5
        c = T(np.array([math.sin(az) * (r0 + 0.045), y0 + 0.51, -math.cos(az) * (r0 + 0.045)]))
        s = CV.sphere(c, 0.075, 16, 10)
        _outward_faces(s)
        out.append((s.mesh(), "#F6D468"))
    c = T((0, y0 + 0.2, -(r0 + 0.1)))
    g = CV.sphere((0, 0, 0), 1.0, 20, 14)
    g.V = [R @ (np.array(v) * np.array([0.12, 0.14, 0.09])) + c for v in g.V]
    _outward_faces(g)
    out.append((g.mesh(), "#1FA08E"))
    return out


def medal():
    """재상: 굵은 금 원판 메달 + 가운데 돋은 원판 (몸 앞면에서 0.07)."""
    out = []
    for r, h, z, col in ((0.27, 0.09, -0.615, "#DDAE3C"), (0.17, 0.1, -0.67, "#F2CE62")):
        m = Mesh()
        m.cyl((0, 0.12, z), (0, 0, 1), r, h, 32)
        _outward_faces(m)
        out.append((m.mesh(), col))
    return out


def _super(c, rad, y_lo, n=5.0, m=2.5, nu=72, nv=14, th=0.05, y_hi=None):
    """위가 둥근 껍질 (가로 단면은 둥근 네모 n, 세로는 둥근 m). y_hi 를 주면 거기서 끊은 띠. 두께 th 의 닫힌 껍질."""
    c, rad = np.array(c, float), np.array(rad, float)

    def shell(rd):
        prof = [(y, 1.0) for y in np.linspace(y_lo, c[1] if y_hi is None else y_hi, 5)]
        if y_hi is None:
            prof += [(c[1] + rd[1] * math.sin(q) ** (2 / m), max(1e-4, math.cos(q)) ** (2 / m))
                     for q in np.linspace(0, math.pi / 2, nv + 1)[1:]]
        P = []
        for i in range(nu):
            a = 2 * math.pi * i / nu
            ca, sa = math.cos(a), math.sin(a)
            q = (abs(ca) ** n + abs(sa) ** n) ** (-1 / n)
            P.append([np.array([c[0] + rd[0] * k * q * ca, y, c[2] + rd[2] * k * q * sa]) for y, k in prof])
        return P
    A, B = shell(rad), shell(rad - th)
    ms = Mesh()
    ms.grid([list(reversed(b)) + a + [b[-1]] for a, b in zip(A, B)], closed_u=True)
    _outward_faces(ms)
    return ms.mesh()


def pauldron():
    """빵집 아저씨(오늘은 기사): 왼 어깨 은색 어깨받이 두 겹 (팔 면에서 0.1+, 겹 사이 0.06+)."""
    return [(_super((0, 0.3, 0), (0.665, 3.0, 0.665), 0.1, n=6.0, y_hi=0.66), "#A9B1BC"),
            (_super((0, 0.62, 0), (0.785, 0.74, 0.785), 0.44), "#C9D0D9")]


def braid_bands():
    out = []
    for c, t, r in jb_hair.braid_ties():
        m = Mesh()
        m.tube([c - t * 0.07, c - t * 0.045, c + t * 0.045, c + t * 0.07], lambda s, r=r: r if 0.1 < s < 0.9 else r - 0.03, seg=24)
        _outward_faces(m)
        out.append(m.mesh())
    return out


# ------------------------------------------------------------------ 인물 정의
def P(skin, hair, seed, height=1.0, extras=(), gear=(), **jb):
    main = jb.get("shirt", "#808080")
    return dict(skin=skin, height=height, shirt=dict(style="plain", color=main, accent=main), sleeves="long",
                pants=dict(color=jb.get("pants", "#3a3a44"), shoes=jb.get("boots", "#3a2e26")),
                hair=dict(style="none", color=hair[1]), jb=jb, extras=list(extras), ng_hair=hair, seed=seed, glasses=False,
                gear=list(gear))


CRIMSON, GOLD = "#A81E30", "#E0AE3A"
TAEO = dict(kind="vest", shirt="#F2EFE6", vest="#6E7A3A", belt="#5A3820", buckle="#D2AC58", pants="#6E4A2E", hem=-0.02,
            sleeve=-0.22, sock="#8E9298", sock_top=-0.24, boots="#6A4124", boot_top=-0.52, lace=True)
TAEO_HAIR = ("wolf_tail", "#6A3058")
KING_HAIR = ("neat_silver", "#F1F0EC")

JB_CAST = {
    "jb_taeo": P("#F3CDA6", TAEO_HAIR, 211, height=0.84, extras=pouch(), **TAEO),
    "jb_taeo_king": P("#F3CDA6", TAEO_HAIR, 211, height=0.84, extras=pouch() + cape_front(CRIMSON, GOLD),
                      gear=("cape", "collar", "crown"), **TAEO),
    "jb_taeo_king_sit": P("#F3CDA6", TAEO_HAIR, 211, height=0.84, extras=pouch() + cape_front(CRIMSON, GOLD),
                          gear=("cape_short", "collar", "crown"), **TAEO),
    "jb_king": P("#EBC09A", KING_HAIR, 212, height=1.02, gear=("beard",), extras=apron("#2E5238", "#3E6A4A"),
                 kind="work", shirt="#8E8272", tie="#2E5238", pants="#5E554A", boots="#4A3828", sleeve=-0.5),
    "jb_king_robe": P("#EBC09A", KING_HAIR, 212, height=1.02, gear=("beard",), extras=robe_legs("#25356A", GOLD),
                      kind="robe", shirt="#25356A", inner="#EDE8DA", trim=GOLD, sash=GOLD, cuff=GOLD, pants="#25356A",
                      boots="#3A2C24", boot_top=-0.86),
    "jb_miru": P("#F6D3B2", ("high_braid", "#2C5654"), 213, height=0.82, gear=("bands",),
                 extras=culottes("#7E5636", "#69462B"), kind="pinafore", shirt="#F3E29A", bib="#7E5636", button="#E2C06A",
                 pants="#7E5636", hem=0.0, sleeve=-0.3, boots="#5A3A26", boot_top=-0.42),
    # 렌: 지시서의 빨강 반소매+파란 멜빵+금단추는 유명 게임 인물과 겹쳐 보여서 주황 반소매 + 잿빛 청바지 한쪽 멜빵 + 나무 단추로 바꿈
    "jb_ren": P("#F0C49A", ("flick_crop", "#B07A42"), 214, height=0.86, kind="pinafore", one_strap=True, shirt="#D8662C", bib="#4E6476",
                button="#8A5A34", pants="#4E6476", sleeve=0.12, boots="#4A3A30", boot_top=-0.68),
    "jb_sage": P("#E6BC96", ("slick_back", "#A4A6A8"), 215, height=1.0, gear=("medal",), extras=robe_legs("#1F4A38", GOLD),
                 kind="robe", shirt="#1F4A38", inner="#E4DECE", trim=GOLD, sash="#163528", cuff=GOLD, pants="#1F4A38",
                 boots="#2E2620", boot_top=-0.86),
    "jb_baker": P("#EDBE96", ("short_brush", "#7A4E2E"), 216, height=0.98, gear=("pauldron",),
                  extras=[("Torso", [(0, -0.27, -0.65, 1.86, 1.26, 0.18)], "#E9DDC2")] + apron("#FBFAF6", "#E2DDD0", z=-0.82, w=1.6),
                  kind="work", shirt="#E9DDC2", tie="#FBFAF6", pants="#6A5A4C", boots="#4A3828", sleeve=-0.3),
}
_T = [  # 마을 사람 6명: 남녀·나이 섞음
    # 0 젊은 여자: 긴 앞내림 생머리, 벽돌색 원피스
    dict(skin="#F5D3B2", hair=("long_front_v2", "#5A3420"), height=0.94, dress="#B4583E", shirt="#B4583E", belt="#5A3A28"),
    # 1 중년 남자: 짧은 웨이브, 하늘색 셔츠 + 갈색 조끼
    dict(skin="#D9A57B", hair=("wavy_sweep", "#2A2220"), height=1.03, shirt="#8FB0C4", vest="#6A4A32", belt="#3E2E24", pants="#4E4A48"),
    # 2 할머니: 은회색 쪽머리, 연보라 원피스
    dict(skin="#EBC3A2", hair=("bun_fringe", "#D6D4D2"), height=0.88, dress="#8A7AA6", shirt="#8A7AA6", belt="#5E5276"),
    # 3 청년: 곱슬 크롭, 겨자색 튜닉
    dict(skin="#B97C54", hair=("curly_crop", "#1E1814"), height=0.99, shirt="#CF9C3A", belt="#4A3626", pants="#3E4A5A", sleeve=0.0),
    # 4 아주머니: 옆으로 넘긴 앞머리, 청록 원피스
    dict(skin="#F2C9A0", hair=("side_front_v2", "#A85A30"), height=0.96, dress="#3E8080", shirt="#3E8080", belt="#2C5658"),
    # 5 할아버지: 회색 짧은 머리, 크림 셔츠 + 초록 조끼
    dict(skin="#E6B890", hair=("short_brush", "#B8B4AE"), height=0.97, shirt="#EDE2C8", vest="#5E7A52", belt="#4A3A2A", pants="#6A5C4C"),
]
for _i, _t in enumerate(_T):
    _t = dict(_t)
    _dr = _t.pop("dress", None)
    _ex = []
    if _dr:
        _hx = GR._hexs(shade(hexc(_dr), 0.82))
        _ex = [e for l in LEGS for e in ((l, [_leg(l, -0.42, 0.95, out=0.1)], _dr), (l, [_leg(l, -0.47, -0.28, out=0.15, inner=0.42)], _hx))]
        _t.update(pants=_dr, hem=-0.4)
    JB_CAST["jb_town%d" % _i] = P(_t.pop("skin"), _t.pop("hair"), 220 + _i, height=_t.pop("height"), extras=_ex, kind="town",
                                  boots="#4A3426", boot_top=-0.56, **_t)


# ------------------------------------------------------------------ 조립
_HC = {}


def hair_mesh(spec):
    style, _c = spec["ng_hair"]
    key = (style, spec["seed"], "crown" in spec["gear"])
    if key not in _HC:
        g = jb_hair.hair(style, spec["seed"])
        _HC[key] = jb_hair.tame(g) if key[2] else g
    return _HC[key]


def mesh_accessories(spec, hair_g=None):
    """(부위, 메시, 색, 종류). 종류: dive(일부러 다른 부품 속으로 들어감) / stache(얼굴 털) / plain."""
    out = []
    for k in spec["gear"]:
        if k in ("cape", "cape_short"):
            parts = cape(-2.0) if k == "cape" else cape(-1.36, flare=0.3, zend=1.0)
            out += [("Torso", g, CRIMSON if nm == "cape" else GOLD, "plain") for g, nm in parts]
        elif k == "collar":
            out.append(("Torso", fur_collar(), "#F6F3EC", "dive"))
        elif k == "crown":
            out += [("Head", g, c, "plain") for g, c in crown()]
        elif k == "beard":
            out.append(("Head", jb_hair.beard(spec["seed"]), spec["ng_hair"][1], "stache"))
        elif k == "medal":
            out += [("Torso", g, c, "plain") for g, c in medal()]
        elif k == "pauldron":
            out += [("Left Arm", g, c, "plain") for g, c in pauldron()]
        elif k == "bands":
            out += [("Head", g, "#D9A441", "band") for g in braid_bands()]
    return out


def build(eng, name, spec):
    MC.build(eng, name, spec)
    out = os.path.join(eng, "assets", "avatars_classic", name)
    av = json.load(open(os.path.join(out, "avatar.json")))
    g = hair_mesh(spec)
    tint = [float(v) for v in hexc(spec["ng_hair"][1]) / 255.0]
    ng_hair.strand_texture(os.path.join(out, "hair.png"), seed=spec["seed"],
                           contrast=0.6 if hexc(spec["ng_hair"][1]).mean() < 120 else 0.25)
    if hexc(spec["ng_hair"][1]).mean() > 200:                  # 흰머리·흰 수염: 결 텍스처를 밝게 (회색으로 보이지 않게)
        from PIL import Image
        hp = os.path.join(out, "hair.png")
        Image.open(hp).convert("RGB").point(lambda v: int(255 * (0.62 + 0.38 * (v / 255.0) / 0.8)) if v < 204 else 255).save(hp)
    av["accessories"].insert(0, dict(id=name + "_ghair", name="Hair", part="Head", texture="hair.png", tint=tint, **g))
    for i, (part, mg, col, kind) in enumerate(mesh_accessories(spec, g)):
        av["accessories"].append(dict(id="%s_m%d" % (name, i), name="Gear%d" % i, part=part,
                                      texture="hair.png" if kind == "stache" else None,
                                      tint=[float(v) for v in hexc(col) / 255.0],
                                      **{k: mg[k] for k in ("verts", "normals", "uvs", "faces")}))
    json.dump(av, open(os.path.join(out, "avatar.json"), "w"))
    print("built", name, "hair", spec["ng_hair"][0], "acc", len(av["accessories"]), flush=True)


def mesh_check(name, spec):
    """gr_cast.mesh_check 를 이 파일의 머리·부품으로 돌림. 땋은 머리 끈은 일부러 머릿결을 감싸므로 hair_touch 에서 뺌."""
    ph, pa = GR.hair_mesh, GR.mesh_accessories
    GR.hair_mesh, GR.mesh_accessories = hair_mesh, mesh_accessories
    try:
        bad = GR.mesh_check(name, spec)
    finally:
        GR.hair_mesh, GR.mesh_accessories = ph, pa
    acc = mesh_accessories(spec)
    kinds = [a[3] for a in acc]
    if "collar" in spec["gear"]:                               # 털 깃 아래 몸 면은 어깨 천(cape_front)이 덮어 안 보임: 천 밖 꼭짓점만 다시 검사
        i = kinds.index("dive")
        V, N = GR._vnormals(acc[i][1])
        cov = (np.abs(V[:, 0]) < 0.93) & (np.abs(V[:, 2]) < 0.6) & (V[:, 1] < 1.1)
        h = GR.BODY["Torso"]
        m = (~cov) & (np.abs(GR._sdf_box_np(V, h)) < 0.05)
        par = sum(abs(float(np.dot(N[k], GR._box_grad(V[k], h)))) > math.cos(math.radians(30)) for k in np.nonzero(m)[0])
        bad = [b for b in bad if not (b[0] == "surface_parallel" and b[2] == i and par <= 2)]
    return [b for b in bad if not (b[0] == "hair_touch" and kinds[b[1]] == "band")]


if __name__ == "__main__":
    eng = sys.argv[1]
    if eng == "--check":
        nbad = 0
        names = sys.argv[2:] or list(JB_CAST)
        for n in names:
            s = JB_CAST[n]
            for b in check_gaps(s) + mesh_check(n, s):
                nbad += 1
                print(n, b)
        print("check:", len(names), "cast,", nbad, "close faces")
        sys.exit(1 if nbad else 0)
    for n in (sys.argv[2:] or list(JB_CAST)):
        build(eng, n, JB_CAST[n])
