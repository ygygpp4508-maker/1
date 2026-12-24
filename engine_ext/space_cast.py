# -*- coding: utf-8 -*-
"""14편 "지구행 마지막 우주선, 좌석은 하나" 인물 (전부 자체 디자인·직접 모델링, 상업용 OK. 기존 작품의 우주복·문양을 따르지 않음).

몸은 기존 블록 몸 + 정거장 작업복(픽셀마다 칠하기: 지퍼선, 깃, 허리띠, 덧댄 패치, 무릎·팔꿈치 덧천, 장화),
머리는 10편 wz_hair 머릿결 메시 (+ 이 파일의 가닥 콧수염), 표정은 make_faces_sp.py 의 현실감 표정(sp_*).
모든 인물은 기본형과 산소 마스크형(<이름>_mask: 투명 헬멧 없이 코·입을 덮는 마스크 + 등 산소통 + 어깨끈) 두 가지.

    python space_cast.py <engine_root> [name ...]
    python space_cast.py --check          # 부품 면 간격(몸 0.06, 부품끼리 0.04) + 머리 장신구·콧수염 간격 검사

겹쳐 반짝이는 곳 방지 규칙 (12편부터): 부품 면은 몸 면에서 0.06 이상, 부품끼리 같은 방향 면은 0.04 이상.
매끈한 메시 장신구(마스크, 고글, 산소통)는 머리/몸 표면과 머릿결 가닥에서 0.04 이상 떨어지게 만들고 --check 로 잰다.
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wizard_cast as WC  # noqa: E402
import wz_hair as W_HAIR  # noqa: E402
from ng_hair import Hair  # noqa: E402
from ninja_cast import check_gaps, _hair2 as _prev_hair  # noqa: E402  (닌자 앞머리/상투 스타일도 그대로 둠)

MC = WC.MC
hexc = MC.hexc


def shade(c, k):
    return np.clip(c * k, 0, 255)


def _noise(x, y, z, seed):
    """작은 얼룩용 결정적 노이즈 (0..1)."""
    v = 0.0
    for k, f in enumerate((3.1, 5.7, 9.3)):
        v += math.sin(x * f * 1.7 + seed * 1.3 + k) * math.sin(y * f * 2.1 - seed * 0.7) * math.sin(z * f * 1.9 + k * 2)
    return 0.5 + 0.5 * math.tanh(v)


# ------------------------------------------------------------------ 작업복 칠하기
def space_color(part, p, n, spec):
    s = spec.get("sp")
    if not s:
        return None
    x, y, z = p
    front = n[2] < -0.5
    back = n[2] > 0.5
    base, trim = hexc(s["suit"]), hexc(s["trim"])
    belt, boots = hexc(s.get("belt", "#3a3a40")), hexc(s.get("boots", "#2a2a2e"))
    patch = hexc(s["patch"]) if s.get("patch") else None
    seed = spec["seed"]
    c = None
    if part == "Torso":
        if s.get("overall"):                                     # 판 할아버지: 셔츠 위 멜빵 작업바지
            shirt = hexc(s["shirt"])
            c = shirt.copy()
            if y < -0.25 or ((front or back) and abs(x) < 0.62 and y < 0.5):
                c = base.copy()                                   # 앞판(가슴받이) + 바지 윗부분
                if front and abs(x) < 0.36 and 0.0 < y < 0.38:
                    c = shade(base, 0.8)                          # 가슴 주머니
            if (front or back) and y >= 0.5 and abs(abs(x) - 0.48) < 0.1:
                c = base                                           # 멜빵
            if front and abs(abs(x) - 0.48) < 0.06 and abs(y - 0.44) < 0.06:
                c = hexc("#C8B070")                                # 단추
        else:
            c = base.copy()
            if y > 0.78:
                c = trim                                           # 깃
            if front and abs(x) < 0.035 and y < 0.78:
                c = shade(base, 0.6)                               # 지퍼
            if front and s.get("stripe") and abs(y - 0.42) < 0.06:
                c = trim                                           # 가슴 띠
            if patch is not None and front and 0.3 < x < 0.72 and 0.12 < y < 0.48:
                c = patch                                          # 가슴 패치
                if s.get("star") and abs(x - 0.51) + abs(y - 0.3) * 1.2 < 0.1:
                    c = hexc("#FFF2A8")
            if -0.56 < y < -0.4:
                c = belt                                           # 허리띠
                if front and abs(x) < 0.1:
                    c = hexc("#B8BCC4")                            # 버클
    elif part in ("Left Arm", "Right Arm"):
        if y < -0.7 and not s.get("gloves"):
            return hexc(spec["skin"])                              # 손
        if s.get("overall"):
            c = hexc(s["shirt"])
            if y < -0.25:
                c = hexc(spec["skin"])                             # 걷어 올린 소매 아래 팔
        else:
            c = base.copy()
            if s.get("rolled") and y < -0.3:
                c = hexc(spec["skin"])                             # 걷어 올린 소매 아래 팔뚝
            elif y < -0.62:
                c = hexc(s["gloves"]) if s.get("gloves") else trim  # 소매 끝 / 장갑
            if patch is not None and s.get("elbow") and part == "Left Arm" and -0.2 < y < 0.15 and n[2] > 0.5:
                c = patch                                          # 팔꿈치 덧천
            if s.get("arm_stripe") and abs(y - 0.55) < 0.05:
                c = trim
    elif part in ("Left Leg", "Right Leg"):
        c = shade(base, 0.92)
        if patch is not None and s.get("knee") and part == "Right Leg" and front and -0.2 < y < 0.15 and abs(x) < 0.38:
            c = patch                                              # 무릎 덧천
        if y < -0.6:
            c = boots
            if abs(y + 0.64) < 0.04:
                c = shade(boots, 1.4)
    if c is None:
        return None
    if s.get("worn") and not np.allclose(c, hexc(spec["skin"])) and not (s.get("overall") and np.allclose(c, hexc(s["shirt"]))):
        # 낡은 얼룩 / 기름때 (피부와 판 할아버지 셔츠에는 안 묻힘)
        v = _noise(x, y, z, seed)
        if v > 0.86:
            c = shade(c, 1.0 - 0.6 * s["worn"] * min(1.0, (v - 0.86) / 0.1))
    return c


_k_prev = MC.kingdom_color


def _color(part, p, n, spec):
    c = space_color(part, p, n, spec)
    if c is not None:
        return c
    return _k_prev(part, p, n, spec)


MC.kingdom_color = _color


# ------------------------------------------------------------------ 매끈한 메시 도우미
class Mesh:
    def __init__(self):
        self.V, self.F = [], []

    def grid(self, P, closed_u=False):
        """P[i][j] (i: u, j: v) 점 격자 -> 사각형 면."""
        o = len(self.V)
        nu, nv = len(P), len(P[0])
        for row in P:
            self.V += [np.array(p, float) for p in row]
        iu = nu if closed_u else nu - 1
        for i in range(iu):
            for j in range(nv - 1):
                a, b = o + i * nv + j, o + ((i + 1) % nu) * nv + j
                self.F += [[a, b, b + 1], [a, b + 1, a + 1]]

    def tube(self, pts, r, seg=14, cap=True):
        pts = [np.array(p, float) for p in pts]
        rings = []
        for i, c in enumerate(pts):
            t = pts[min(len(pts) - 1, i + 1)] - pts[max(0, i - 1)]
            t /= np.linalg.norm(t)
            u = np.cross(t, [0, 1, 0]) if abs(t[1]) < 0.9 else np.cross(t, [1, 0, 0])
            u /= np.linalg.norm(u)
            v = np.cross(t, u)
            rr = r(i / (len(pts) - 1)) if callable(r) else r
            rings.append([c + (u * math.cos(a) + v * math.sin(a)) * rr for a in np.linspace(0, 2 * math.pi, seg, endpoint=False)])
        P = [[rings[j][i] for j in range(len(rings))] for i in range(seg)]
        self.grid(P, closed_u=True)
        if cap:
            for end, sgn in ((0, -1), (len(rings) - 1, 1)):
                o = len(self.V)
                self.V.append(pts[end])
                ring_idx = []
                for q in rings[end]:
                    ring_idx.append(len(self.V))
                    self.V.append(q)
                for k in range(seg):
                    a, b = ring_idx[k], ring_idx[(k + 1) % seg]
                    self.F.append([o, b, a] if sgn < 0 else [o, a, b])

    def cyl(self, c, axis, r, h, seg=20):
        c, axis = np.array(c, float), np.array(axis, float) / np.linalg.norm(axis)
        self.tube([c - axis * h / 2, c - axis * h / 2 + axis * 0.002, c + axis * h / 2 - axis * 0.002, c + axis * h / 2], r, seg)

    def mesh(self):
        V = np.array(self.V)
        Nn = np.zeros_like(V)
        for a, b, c in self.F:
            fn = np.cross(V[b] - V[a], V[c] - V[a])
            Nn[a] += fn
            Nn[b] += fn
            Nn[c] += fn
        ln = np.linalg.norm(Nn, axis=1, keepdims=True)
        Nn = Nn / np.maximum(ln, 1e-9)
        return dict(verts=[[round(float(v), 4) for v in p] for p in V], normals=[[round(float(v), 4) for v in p] for p in Nn],
                    uvs=[[0.0, 0.0]] * len(V), faces=[list(f) for f in self.F])


sdf_head = W_HAIR.N.sdf_head
grad = W_HAIR.N.grad
on_surface = W_HAIR.on_surface

# 얼굴 그림 기준(머리 좌표): 눈 y≈0.0..0.1, 코끝 y≈-0.155, 입 y≈-0.25, 턱 y≈-0.45
MASK_GAP = 0.045                  # 마스크 테두리와 얼굴 면 사이 (얼굴과 겹쳐 반짝이지 않게)


def oxygen_mask():
    """코·입을 덮는 산소 마스크 (머리 좌표). 테두리 고무 + 둥근 컵 + 앞 밸브 + 양옆 작은 필터 + 볼 옆 끈 + 턱 아래 호스 끝.
    반환: [(mesh, 색), ...]"""
    cup, rim, dark = Mesh(), Mesh(), Mesh()
    RX, RY, CY = 0.27, 0.22, -0.25
    NU, NA = 10, 40

    def base(u, a):
        x, y = RX * u * math.cos(a), CY + RY * u * math.sin(a)
        return on_surface(np.array([x, y, -0.6]), MASK_GAP)

    P = []
    for k in range(NA):
        a = 2 * math.pi * k / NA
        row = []
        for j in range(NU + 1):
            u = 1 - j / NU                                     # 테두리 -> 가운데
            b = base(u, a)
            row.append(b + grad(b) * 0.2 * (1 - u ** 2) ** 0.55 + grad(b) * 0.03)
        P.append(row)
    cup.grid(P, closed_u=True)
    rim_pts = [base(1.0, 2 * math.pi * k / 48) + grad(base(1.0, 2 * math.pi * k / 48)) * 0.035 for k in range(49)]
    rim.tube(rim_pts, 0.03, seg=10, cap=False)                # 고무 테두리 (얼굴에서 0.045+0.035-0.03 = 0.05)
    fz = on_surface(np.array([0, CY, -0.6]), MASK_GAP)
    tip = fz + grad(fz) * 0.23
    dark.cyl(tip + np.array([0, 0, -0.04]), (0, 0, 1), 0.075, 0.1)        # 앞 밸브 (컵 꼭대기에 반쯤 묻힘)
    for sx in (-1, 1):                                                     # 양옆 필터
        b = base(0.72, math.pi if sx < 0 else 0.0)
        q = b + grad(b) * 0.2 * (1 - 0.72 ** 2) ** 0.55 + grad(b) * 0.06
        dark.cyl(q, grad(b) * 0.6 + np.array([sx * 0.8, 0, 0]), 0.06, 0.1)
    straps = Mesh()
    for sx in (-1, 1):                                                     # 볼 옆 끈: 테두리에서 귀 앞까지
        pts = []
        for t in np.linspace(0, 1, 12):                                    # 옆머리(포니테일 잔머리)에 닿지 않게 볼까지만
            x = sx * (RX * 0.95 + 0.14 * t)
            y = CY + 0.02 + 0.06 * t
            pts.append(on_surface(np.array([x, y, -0.6 + 0.25 * t * t]), 0.075))
        straps.tube(pts, 0.022, seg=8)
    hose = Mesh()                                                          # 밸브 아래로 내려오는 짧은 호스
    h0 = tip + np.array([0, -0.06, -0.02])
    hose.tube([h0, h0 + [0, -0.12, 0.0], h0 + [0, -0.26, 0.05], h0 + [0, -0.36, 0.12]], 0.035, seg=10)
    return [(cup.mesh(), "#E8ECF0"), (rim.mesh(), "#3A4048"), (dark.mesh(), "#4A525C"), (straps.mesh(), "#2E3238"),
            (hose.mesh(), "#5A6470")]


def back_tank(z0=0.5, two=False):
    """등 산소통 (몸통 좌표, 등 면 z0 에서 0.06 이상 띄움) + 머리 쪽 꼭지."""
    t, top = Mesh(), Mesh()
    r = 0.26
    xs = (-0.36, 0.36) if two else (0.0,)
    for x in xs:
        c = np.array([x, -0.02, z0 + 0.07 + r])
        t.cyl(c, (0, 1, 0), r, 1.3, seg=24)
        top.cyl(c + [0, 0.7, 0], (0, 1, 0), 0.1, 0.12)
        top.cyl(c + [0, 0.62, 0], (0, 1, 0), 0.2, 0.04)
    return [(t.mesh(), "#D8DDE4"), (top.mesh(), "#6A727C")]


def tank_straps(zf=-0.5, zb=0.5, half_w=1.0):
    """어깨끈 상자: 앞면(zf)·등면(zb)에서 0.06 띄움, 어깨 위로 넘어감."""
    out = []
    for sx in (-0.5, 0.5):
        out += [(sx, 0.345, zf - 0.09, 0.2, 1.49, 0.06),             # 앞 (z zf-0.12..zf-0.06, y -0.40..1.09)
                (sx, 1.09, (zf + zb) / 2, 0.28, 0.06, zb - zf + 0.32)]  # 어깨 위 (y 1.06..1.12, 앞끈보다 사방 0.04 큼)
    out.append((0, -0.2, zf - 0.14, 1.3, 0.14, 0.05))               # 가슴 가로끈 (z zf-0.165..zf-0.115, 앞끈보다 0.045 앞)
    return out


def goggles():
    """판 할아버지 이마에 올린 고글 (머리 좌표): 머리띠 + 두 렌즈 테 + 유리."""
    band, rims, glass = Mesh(), Mesh(), Mesh()
    Y = 0.36
    pts = []
    for k in range(65):
        a = 2 * math.pi * k / 64
        pts.append(on_surface(np.array([math.sin(a), Y - 0.05 * math.cos(a), -math.cos(a)]), GOG_OFF))
    band.tube(pts, 0.04, seg=8, cap=False)
    for sx in (-1, 1):
        b = on_surface(np.array([sx * 0.25, Y + 0.02, -0.6]), GOG_OFF)
        nrm = grad(b)
        rims.cyl(b + nrm * 0.05, nrm, 0.15, 0.12, seg=28)
        glass.cyl(b + nrm * 0.115, nrm, 0.115, 0.02, seg=28)
    bridge = Mesh()
    b0 = on_surface(np.array([0, Y + 0.02, -0.6]), GOG_OFF)
    bridge.cyl(b0 + grad(b0) * 0.04, (1, 0, 0), 0.03, 0.22)
    return [(band.mesh(), "#4A3A2A"), (rims.mesh(), "#8A7A5A"), (glass.mesh(), "#7FB8C8"), (bridge.mesh(), "#8A7A5A")]


GOG_OFF = 0.105                   # 짧게 깎은 흰 머리(buzz, 가닥 높이 0.02) 위로 띠 안쪽이 0.04 이상


# ------------------------------------------------------------------ 콧수염 (머릿결 가닥)
STACHE_FROM = {}


def _stache(H, rng, kind):
    """코 밑(y≈-0.17)에서 양옆으로. 입(|x|<0.15, y -0.39..-0.23) 앞은 지나지 않음. 얼굴 면에서 0.05 이상 띄움.
    kind: 'curl' 끝이 위로 말린 마 회장 / 'walrus' 숱 많이 아래로 처진 판 할아버지."""
    for sx in (-1, 1):
        for k in range(22 if kind == "walrus" else 18):
            x0 = sx * rng.uniform(0.01, 0.06)
            y0 = rng.uniform(-0.158, -0.17)
            gap = 0.052 + 0.03 * (k % 4) / 3.0 + rng.uniform(0, 0.006)
            L = rng.uniform(0.85, 1.05)
            pts = []
            for s in np.linspace(0, 1, 24):
                if kind == "curl":
                    x = x0 + sx * 0.32 * L * s
                    y = y0 - 0.025 * math.sin(math.pi * min(1, s * 1.4))
                    if s > 0.6:
                        y += 0.14 * L * ((s - 0.6) / 0.4) ** 2            # 끝이 위로 말림
                else:
                    x = x0 + sx * 0.26 * L * min(1.0, s * 1.2)
                    y = y0 - 0.02 * s
                    if abs(x) > 0.16:
                        y -= 0.2 * L * ((abs(x) - 0.16) / 0.12) ** 1.4      # 입꼬리 바깥에서 아래로 처짐
                q = on_surface(np.array([x, y, -0.6]), gap)
                pts.append(np.array([x, y, q[2]]))                          # 얼굴 앞으로만 띄움 (높이 그대로)
            w = rng.uniform(0.05, 0.065) * (1.25 if kind == "walrus" else 1.0)
            H.add(pts, w, 0.04, lambda c: np.array([0, 0, -1.0]), taper=0.85 if kind == "curl" else 0.7)


def _hair(style, seed=1):
    if "+" not in style:
        return _prev_hair(style, seed)
    base, kind = style.split("+")
    g = _prev_hair(base, seed)
    H = Hair(seed + 7)
    _stache(H, H.rng, kind)
    m = H.mesh()
    o = len(g["verts"])
    STACHE_FROM[style] = o
    g = dict(g)
    g["verts"] = list(g["verts"]) + m["verts"]
    g["normals"] = list(g["normals"]) + m["normals"]
    g["uvs"] = list(g["uvs"]) + m["uvs"]
    g["faces"] = list(g["faces"]) + [[a + o, b + o, c + o] for a, b, c in m["faces"]]
    return g


WC.wz_hair.hair = _hair


# ------------------------------------------------------------------ 인물 정의
def S(skin, suit, trim, hair, seed, height=1.0, patch=None, belt="#3a3a40", boots="#2a2a2e", extras=(), **kw):
    spec = dict(skin=skin, height=height, shirt=dict(style="plain", color=suit, accent=trim), sleeves="long",
                pants=dict(color=suit, shoes=boots), hair=dict(style="none", color=hair[1]),
                sp=dict(suit=suit, trim=trim, patch=patch, belt=belt, boots=boots, **kw),
                extras=list(extras), ng_hair=hair, seed=seed, glasses=False)
    return spec


def pouch(side=1):
    """허리 공구 주머니 (몸통 좌표): 몸 앞면 -0.5 에서 0.06 띄움."""
    return [(side * 0.62, -0.66, -0.65, 0.34, 0.36, 0.18), (side * 0.62, -0.47, -0.66, 0.38, 0.06, 0.24)]


def wrist_band():
    """손목 단말기 (팔 좌표, 팔 ±0.5): 띠 ±0.57, 화면은 띠 앞 0.04+."""
    return [(0, -0.5, 0, 1.14, 0.2, 1.14)]


def wrist_screen():
    return [(0.0, -0.5, -0.6, 0.5, 0.14, 0.04)]                  # 띠 앞면 -0.57 에서 0.01 이 아니라 0.04 앞 (z -0.62..-0.58 -> 앞 -0.62)


def roll_band():
    """걷어 올린 소매 단 (팔 좌표)."""
    return [(0, -0.22, 0, 1.14, 0.18, 1.14)]


def boot_cuff():
    return [(0, -0.56, 0, 1.12, 0.1, 1.12)]


# 마 회장: 뚱뚱한 몸을 덮는 금색 정장 껍질 (몸통 좌표, 몸 x ±1, y ±1, z ±0.5)
def ma_torso():
    return [(0, 0.0, 0.0, 2.2, 2.16, 1.28),                       # 껍질: x ±1.1, y -1.08..1.08, z ±0.64
            (0, -0.32, -0.71, 1.9, 1.1, 0.3)]                      # 불룩한 배: z -0.86..-0.56, y -0.87..0.23, x ±0.95


def ma_belt():
    return [(0, -0.6, -0.74, 2.0, 0.18, 0.32)]                    # x ±1.0, z -0.90..-0.58, y -0.69..-0.51


def ma_lapel():
    return [(-0.32, 0.62, -0.69, 0.36, 0.8, 0.06), (0.32, 0.62, -0.69, 0.36, 0.8, 0.06)]   # 껍질 앞 -0.64 에서 0.02 아님: z -0.72..-0.66


def ma_gem():
    return [(0, -0.6, -0.95, 0.24, 0.12, 0.06)]                    # 버클 보석: 허리띠 앞 -0.90 보다 0.05 앞 (-0.98..-0.92)


def ma_cape(L=2.5):
    return [(0, 1.08 - L / 2 - 0.02, 0.77, 2.34, L, 0.08),         # 망토: x ±1.17, z 0.73..0.81
            (0, 1.2, 0.56, 1.7, 0.36, 0.14)]                       # 세운 깃: y 1.02..1.38, z 0.49..0.63 (껍질 안쪽 뒤)


def ma_cape_trim(L=2.5):
    return [(0, 1.08 - L + 0.04, 0.83, 2.38, 0.12, 0.04)]        # 망토 아래 단: 망토 뒤 0.81 보다 0.04 뒤 (z 0.81..0.85 -> 0.85)


def ma_limb(arm):
    if arm:
        return [(0, -0.05, 0, 1.18, 1.3, 1.18)]                   # 팔 껍질 ±0.59, y -0.70..0.60
    return [(0, 0.17, 0, 1.18, 1.54, 1.18)]                       # 다리 껍질 y -0.60..0.94 (다리 윗면 1.0 과 0.06 차)


def ma_cuff():
    return [(0, -0.69, 0, 1.3, 0.14, 1.3)]                        # 소매 끝 ±0.65, y -0.76..-0.62 (껍질 바닥 -0.70 과 0.06 차)


SPACE_CAST = {
    # 노아 14살 (주인공): 낡은 회색 작업복 + 주황 덧댄 패치(가슴, 왼 팔꿈치, 오른 무릎), 걷어 올린 소매, 허리 공구 주머니
    "sp_noah": S("#EEC39C", "#7E8288", "#9EA2A8", ("side_part", "#9a6838"), 141, height=0.9, patch="#F07A2A",
                 belt="#4A4036", boots="#3A3430", worn=0.35, rolled=True, elbow=True, knee=True,
                 extras=[("Torso", pouch(1), "#5A4E40")] + [(a, roll_band(), "#868A90") for a in ("Left Arm", "Right Arm")]),
    # 별 14살 (친구): 하늘색 작업복 + 흰 깃·가슴 띠, 별 패치, 높이 묶은 포니테일, 왼 손목 단말기
    "sp_byeol": S("#F6D6BE", "#7EC4EC", "#F4F8FC", ("braid_side", "#8a3e22"), 142, height=0.88, patch="#2E5A8A",
                  star=True, stripe=True, belt="#2E5A8A", boots="#E8EEF4",
                  extras=[("Left Arm", wrist_band(), "#2E3A48"), ("Left Arm", wrist_screen(), "#7EF0E0")]),
    # 마 회장: 뚱뚱한 몸, 금색 우주 정장 + 자주 망토, 넘긴 머리, 끝이 말린 콧수염
    "sp_ma": S("#E4B48C", "#D4A838", "#5A2A6A", ("swept_back+curl", "#1e1612"), 143, height=1.06, belt="#3A1E44",
               boots="#3A1E44", gloves="#F4F0E6",
               extras=[("Torso", ma_torso(), "#D4A838"), ("Torso", ma_belt(), "#3A1E44"), ("Torso", ma_lapel(), "#F0D070"),
                       ("Torso", ma_gem(), "#E83A5A"), ("Torso", ma_cape(), "#5A2A6A"), ("Torso", ma_cape_trim(), "#E8C860")]
               + [(a, ma_limb(True), "#D4A838") for a in ("Left Arm", "Right Arm")]
               + [(a, ma_cuff(), "#5A2A6A") for a in ("Left Arm", "Right Arm")]
               + [(l, ma_limb(False), "#C49A30") for l in ("Left Leg", "Right Leg")]),
    # 판 할아버지 (정비공): 셔츠 위 기름때 묻은 멜빵 작업바지, 짧게 깎은 흰 머리 + 숱 많은 흰 콧수염, 이마에 올린 고글
    "sp_pan": S("#DDB088", "#5E6A4A", "#5E6A4A", ("buzz+walrus", "#E6E4DE"), 144, height=0.96, overall=True,
                shirt="#B8A88A", belt="#3A3026", boots="#3A3026", worn=0.55,
                extras=[(l, boot_cuff(), "#4A3E32") for l in ("Left Leg", "Right Leg")]),
}
SPACE_CAST["sp_pan"]["goggles"] = True

# 정거장 아이들 6명 / 어른 주민 6명: 색 다른 작업복, 머리 모양 다르게
_SK = ["#F5D0AE", "#F2C9A0", "#E8B48A", "#F7D7B8", "#D9A57B", "#EEC6A6", "#C98D62", "#F5D3B2"]
_KID = [("#E8C04A", "#4A4A52", ("mop_kid", "#2a1c14")), ("#5AAE7A", "#F0F0E8", ("twin_tails", "#1e1612")),
        ("#E07A5A", "#3A3A42", ("curly_short", "#3a2418")), ("#9A7AC8", "#F0ECF8", ("bob_bangs", "#2a1c14")),
        ("#4A8AC8", "#E8F0F8", ("spiky", "#1a1410")), ("#E890A8", "#FFF0F4", ("half_up", "#4a2a18"))]
for _i, (_su, _tr, _h) in enumerate(_KID):
    SPACE_CAST["sp_kid%d" % _i] = S(_SK[_i], _su, _tr, _h, 150 + _i, height=0.62, belt="#3a3a40",
                                    boots=("#3A3A40", "#5A4A3A")[_i % 2], stripe=_i % 2 == 1,
                                    patch=("#F4F4F0" if _i % 3 == 0 else None))
_AD = [("#6A7A8A", "#D8DEE4", ("side_part", "#2a1c14")), ("#8A5A4A", "#E8D8C8", ("low_pony", "#1e1612")),
       ("#4A6A5A", "#C8D8C8", ("wavy_short", "#3a2418")), ("#B08A3A", "#3A3026", ("long_wavy", "#5a3a22")),
       ("#3E4E6E", "#C0C8D8", ("undercut", "#1a1410")), ("#7A4A6A", "#E8D0E0", ("bob_girl", "#2a1c14"))]
for _i, (_su, _tr, _h) in enumerate(_AD):
    SPACE_CAST["sp_ad%d" % _i] = S(_SK[(_i + 2) % 8], _su, _tr, _h, 160 + _i, height=1.0 + 0.03 * (_i % 3),
                                   belt="#2e2e34", boots="#2A2A2E", arm_stripe=_i % 2 == 0,
                                   extras=[("Torso", pouch(-1 if _i % 2 else 1), "#4A4440")] if _i in (0, 3) else [])

# 산소 마스크형: 마스크(머리) + 등 산소통 + 어깨끈. 마 회장은 껍질·망토 뒤에.
for _n in list(SPACE_CAST):
    _s = SPACE_CAST[_n]
    m = dict(_s, extras=list(_s["extras"]), sp=dict(_s["sp"]))
    m["mask"] = True
    if "+" in m["ng_hair"][0]:
        m["ng_hair"] = (m["ng_hair"][0].split("+")[0], m["ng_hair"][1])   # 콧수염은 마스크 속 (컵과 겹치지 않게 뺌)
    if _n == "sp_ma":
        m["tank_z"], m["tank_two"] = 0.81, True
        m["extras"].append(("Torso", tank_straps(zf=-0.64, zb=0.81), "#2E2A30"))
    else:
        m["tank_z"], m["tank_two"] = 0.5, False
        m["extras"].append(("Torso", tank_straps(), "#2E3238"))
    SPACE_CAST[_n + "_mask"] = m


def mesh_accessories(spec):
    """(부위, 메시, 색) 목록: 고글, 산소 마스크, 산소통."""
    out = []
    if spec.get("goggles"):
        out += [("Head", g, c) for g, c in goggles()]
    if spec.get("mask"):
        out += [("Head", g, c) for g, c in oxygen_mask()]
        out += [("Torso", g, c) for g, c in back_tank(spec["tank_z"], spec["tank_two"])]
    return out


def build(eng, name, spec):
    import json
    WC.build(eng, name, spec)
    out = os.path.join(eng, "assets", "avatars_classic", name)
    av = json.load(open(os.path.join(out, "avatar.json")))
    for i, (part, g, col) in enumerate(mesh_accessories(spec)):
        av["accessories"].append(dict(id="%s_m%d" % (name, i), name="Gear%d" % i, part=part, texture=None,
                                      tint=[float(v) for v in hexc(col) / 255.0], **g))
    json.dump(av, open(os.path.join(out, "avatar.json"), "w"))


# ------------------------------------------------------------------ 검사
def _sdf_box(p, hx, hy, hz):
    q = np.abs(p) - np.array([hx, hy, hz])
    return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(np.max(q, axis=-1), 0)


def mesh_check(name, spec, min_gap=0.04):
    """매끈한 장신구가 머리/몸 표면 및 머릿결 가닥과 너무 가까운지(반짝임) + 콧수염이 얼굴 면·입에 붙는지."""
    bad = []
    g_hair = W_HAIR.hair(spec["ng_hair"][0], spec["seed"])
    HV = np.array(g_hair["verts"])
    hs = np.array([sdf_head(v) for v in HV])
    for part, g, col in mesh_accessories(spec):
        V = np.array(g["verts"])
        if part == "Head":
            sd = np.array([sdf_head(v) for v in V])
            if sd.min() < min_gap:
                bad.append(("head_surface", col, round(float(sd.min()), 3)))
            # 머릿결과 가까운 곳: 같은 방향(각)에서 표면 거리 차 (평행으로 붙어 반짝이는 것)
            for v, s in zip(V[::3], sd[::3]):
                d = np.linalg.norm(HV - v, axis=1)
                near = d < 0.06
                if near.any() and np.abs(hs[near] - s).min() < min_gap * 0.5 and d[near].min() < 0.03:
                    bad.append(("hair_touch", col, [round(float(a), 3) for a in v]))
                    break
        else:
            sd = _sdf_box(V, 1.0, 1.0, 0.5)
            if sd.min() < min_gap:
                bad.append(("body_surface", col, round(float(sd.min()), 3)))
    st = spec["ng_hair"][0]
    if "+" in st:
        o = STACHE_FROM[st]
        for v in HV[o:]:
            x, y, z = v
            if sdf_head(v) < 0.025:
                bad.append(("stache_face", [round(float(a), 3) for a in v]))
                break
            if -0.15 < x < 0.15 and -0.395 < y < -0.23 and z < -0.5:
                bad.append(("stache_mouth", [round(float(a), 3) for a in v]))
                break
    return bad


if __name__ == "__main__":
    eng = sys.argv[1]
    if eng == "--check":
        nbad = 0
        for n, s in SPACE_CAST.items():
            for b in check_gaps(s) + mesh_check(n, s):
                nbad += 1
                print(n, b)
        print("check:", len(SPACE_CAST), "cast,", nbad, "close faces")
        sys.exit(1 if nbad else 0)
    for n in (sys.argv[2:] or list(SPACE_CAST)):
        build(eng, n, SPACE_CAST[n])
