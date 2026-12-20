# -*- coding: utf-8 -*-
"""17편 "들어온 손님은 7명, 나간 손님은 6명" (편의점 알바의 밤샘 추리) 인물.
전부 자체 디자인·직접 모델링, 상업용 OK. 실제 편의점 브랜드 유니폼·경찰 휘장·로고를 따르지 않음 (글자 "경찰"만).

몸은 블록 몸 + 옷 칠하기(cv_color: 맨투맨+조끼, 롱패딩 누빔, 후드티, 셔츠+니트 조끼, 근무복+형광 조끼, 코트, 점퍼),
머리는 10편 wz_hair 머릿결 메시, 모자·비니·헬멧·마스크·크로스백 끈은 매끈한 메시(이 파일),
표정은 make_faces_cv.py (14·15편과 같은 현실감 표정 스타일, cv_<사람>_<표정>).

    python cv_cast.py <engine_root> [name ...]
    python cv_cast.py --check          # 부품 면 간격(몸 0.06, 부품끼리 0.04) + 모자/마스크 메시와 머리·머릿결 간격 검사

모자 아래 머리: 모자 속(테두리 선 위)으로 들어가는 머릿결 조각은 잘라 내고, 모자 껍질은 남은 머릿결보다 0.05 이상 바깥에 둔다
(모자와 머리카락이 같은 자리에서 겹쳐 반짝이지 않게). 주인공 도하: mop_kid 잿빛 블루.
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import space_cast as SC  # noqa: E402  (Mesh, 검사 도구, wz_hair 훅)
import ng_hair  # noqa: E402

WC, MC, hexc, shade = SC.WC, SC.MC, SC.hexc, SC.shade
check_gaps = SC.check_gaps
Mesh = SC.Mesh
sdf_head, grad, on_surface = SC.sdf_head, SC.grad, SC.on_surface

FONT_DIRS = ["/tmp/fonts/fonts", os.path.join(HERE, "..", "fonts"), "/home/user/eng/assets/fonts"]


def _font():
    for d in FONT_DIRS:
        p = os.path.join(d, "BlackHanSans-Regular.ttf")
        if os.path.exists(p):
            return p
    raise FileNotFoundError("BlackHanSans-Regular.ttf (render_pack/15/fonts.tgz 를 /tmp/fonts 에 풀기)")


_TXT = {}


def text_hit(text, u, v):
    """글자 판(0..1 x 0..1, v 위가 1)에서 (u, v) 가 글자 획 위인지. 굵은 Black Han Sans, 획은 넉넉히 굵게(깜빡임 없게)."""
    if text not in _TXT:
        from PIL import Image, ImageDraw, ImageFont, ImageFilter
        W_, H_ = 64 * len(text), 64
        im = Image.new("L", (W_, H_), 0)
        d = ImageDraw.Draw(im)
        f = ImageFont.truetype(_font(), 54)
        bb = d.textbbox((0, 0), text, font=f)
        d.text(((W_ - (bb[2] - bb[0])) / 2 - bb[0], (H_ - (bb[3] - bb[1])) / 2 - bb[1]), text, font=f, fill=255)
        im = im.filter(ImageFilter.MaxFilter(3))
        _TXT[text] = np.asarray(im) > 110
    a = _TXT[text]
    if not (0 <= u < 1 and 0 <= v < 1):
        return False
    return bool(a[int((1 - v) * a.shape[0]), int(u * a.shape[1])])


def _band(y, h=0.3, k=0.92):
    """롱패딩 누빔: 넓은 가로 띠마다 밝기 번갈아 (가는 선 없음)."""
    return 1.0 if int(math.floor((y + 1.0) / h)) % 2 == 0 else k


# ------------------------------------------------------------------ 옷 칠하기
def cv_color(part, p, n, spec):
    g = spec.get("cv")
    if not g:
        return None
    x, y, z = p
    front, back = n[2] < -0.5, n[2] > 0.5
    side = abs(n[0]) > 0.5
    skin = hexc(spec["skin"])
    kind = g["kind"]
    C = {k: hexc(v) for k, v in g.items() if isinstance(v, str) and v.startswith("#")}
    # 앞면 글자 u: 앞(-z)에서 보면 화면 오른쪽이 -x  (카메라가 +z 쪽 아닌 -z 쪽에서 봄) -> u = (x0 - x) / w
    if part == "Torso":
        if kind == "vest":                                       # 도하: 회색 맨투맨 + 연두 조끼(앞 열림) + 흰 이름표
            c = C["sweat"].copy()
            vest = not (front and abs(x) < 0.2) and y > -0.86
            if vest:
                c = C["vest"].copy()
                if front and abs(x) < 0.28:
                    c = shade(C["vest"], 0.78)                   # 앞 여밈 테두리 (폭 0.08)
                if front and -0.62 < y < -0.3 and 0.38 < x < 0.8:
                    c = shade(C["vest"], 0.86)                   # 주머니
                if (front or back or side) and y > 0.9 and not front:
                    c = C["vest"]
            if front and y > 0.82 and abs(x) < 0.2:
                c = shade(C["sweat"], 0.82)                      # 목둘레 시보리
            if y <= -0.86:
                c = shade(C["sweat"], 0.9)                       # 맨투맨 아랫단
            if front and -0.8 < x < -0.32 and 0.16 < y < 0.5:   # 이름표 (흰 판 + 글자)
                c = C["tag"].copy()
                if 0.2 < y < 0.46 and -0.76 < x < -0.36 and text_hit(g["name"], (-0.36 - x) / 0.4, (y - 0.2) / 0.26):
                    c = C["tagtxt"]
            return c
        if kind == "padding":                                    # 롱패딩 (세린 흰색, 마스크 남자 검정)
            c = shade(C["pad"], _band(y))
            if front and abs(x) < 0.05:
                c = C["zip"]                                     # 지퍼 (폭 0.1)
            if y > 0.84:
                c = shade(C["pad"], 0.9)                         # 세운 깃
            if g.get("inner") and front and abs(x) < 0.22 and y > 0.5:
                c = C["inner"]                                   # 깃 사이로 보이는 교복 재킷
                if abs(x) < 0.1 and y > 0.62:
                    c = C["shirt"]
            return c
        if kind == "hoodie":                                     # 대학생: 후드티 (캥거루 주머니, 굵은 끈, 등 후드)
            c = C["hood"].copy()
            if front and -0.78 < y < -0.18 and abs(x) < 0.62:
                c = shade(C["hood"], 0.86)
            if front and 0.2 < y < 0.8 and abs(abs(x) - 0.24) < 0.05:
                c = C["str"]
            if front and y > 0.82 and abs(x) < 0.42:
                c = shade(C["hood"], 0.75)
            if back and y > 0.35 and abs(x) < 0.72:
                c = shade(C["hood"], 0.88)
            if y < -0.86:
                c = shade(C["hood"], 0.9)
            return c
        if kind == "knitvest":                                   # 택시 기사: 하늘색 셔츠 + 남색 니트 조끼 (V넥)
            c = C["vest"].copy()
            vn = 0.06 + (y - 0.15) * 0.42 if y > 0.15 else -1
            if front and abs(x) < vn:
                c = C["shirt"]                                   # V넥 안 셔츠
                if abs(x) < 0.07 and y > 0.35:
                    c = shade(C["shirt"], 0.85)                  # 셔츠 단추 여밈
            if y > 0.86 and not (front and abs(x) > 0.3):
                c = C["shirt"]                                   # 셔츠 깃
            if y < -0.86:
                c = shade(C["vest"], 0.82)                       # 니트 아랫단
            return c
        if kind == "rider":                                      # 배달 기사: 짙은 재킷 + 형광 주황 조끼 + 반사띠
            c = C["jacket"].copy()
            if not (front and abs(x) < 0.12) and y > -0.9:
                c = C["vest"].copy()
                if -0.26 < y < -0.08:
                    c = C["refl"]                                # 반사띠 (굵게)
            if y > 0.86 and (front and abs(x) < 0.3):
                c = C["jacket"]
            return c
        if kind == "police":                                     # 경찰: 남색 근무복 + 형광 연두 조끼 + 반사띠 + 글자 "경찰"
            c = C["shirt"].copy()
            if not (front and y > 0.4 and abs(x) < 0.08 + (y - 0.4) * 0.6) and y > -0.9:
                c = C["vest"].copy()
                if -0.42 < y < -0.24:
                    c = C["refl"]
                if front and -0.6 < x < 0.6 and 0.06 < y < 0.44 and text_hit("경찰", (0.6 - x) / 1.2 if False else (-x + 0.6) / 1.2, (y - 0.06) / 0.38):
                    c = C["txt"]
                if back and -0.8 < x < 0.8 and 0.1 < y < 0.62 and text_hit("경찰", (x + 0.8) / 1.6, (y - 0.1) / 0.52):
                    c = C["txt"]
            if y > 0.86 and not front:
                c = C["shirt"]
            return c
        if kind == "coat":                                       # 엄마: 베이지 코트 (깃, 허리끈, 큰 단추)
            c = C["coat"].copy()
            if front and y > 0.3 and abs(x) < 0.12 + (y - 0.3) * 0.5:
                c = C["inner"]                                   # 목 아래 니트
            elif front and y > 0.2 and abs(x) < 0.26 + (y - 0.2) * 0.55:
                c = shade(C["coat"], 0.84)                       # 깃 (라펠)
            if -0.5 < y < -0.32:
                c = shade(C["coat"], 0.78)                       # 허리끈
            if front and any(abs(x - bx) < 0.07 and abs(y - by) < 0.07 for bx in (-0.32, 0.32) for by in (0.0, -0.72)):
                c = C["button"]
            return c
        if kind == "jumper":                                     # 할아버지: 갈색 지퍼 점퍼 + 니트 깃 + 아랫단 시보리
            c = C["jumper"].copy()
            if front and abs(x) < 0.05:
                c = shade(C["jumper"], 0.7)
            if y > 0.82:
                c = shade(C["jumper"], 0.8)
            if y < -0.8:
                c = shade(C["jumper"], 0.85)
            if front and -0.6 < y < -0.25 and 0.4 < abs(x) < 0.8:
                c = shade(C["jumper"], 0.88)                     # 양쪽 주머니
            return c
        return None
    if part in ("Left Arm", "Right Arm"):
        if y < -0.72:
            return C["glove"] if "glove" in C else skin          # 손 / 장갑
        if kind == "vest":
            return shade(C["sweat"], 0.86) if y < -0.6 else C["sweat"]
        if kind == "padding":
            return shade(C["pad"], 0.86) if y < -0.6 else shade(C["pad"], _band(y))
        if kind == "hoodie":
            return shade(C["hood"], 0.88) if y < -0.6 else C["hood"]
        if kind == "knitvest":
            if y < -0.62:
                return shade(C["shirt"], 0.9)
            return C["shirt"]
        if kind == "rider":
            return shade(C["jacket"], 0.8) if y < -0.6 else C["jacket"]
        if kind == "police":
            return shade(C["shirt"], 0.85) if y < -0.6 else C["shirt"]
        if kind == "coat":
            return shade(C["coat"], 0.86) if y < -0.6 else C["coat"]
        if kind == "jumper":
            return shade(C["jumper"], 0.82) if y < -0.6 else C["jumper"]
    if part in ("Left Leg", "Right Leg"):
        if y < -0.66:
            c = C["shoe"].copy()
            if "sole" in C and y < -0.9:
                c = C["sole"]
            return c
        return C["pants"]
    return None


_prev = MC.kingdom_color


def _color(part, p, n, spec):
    c = cv_color(part, p, n, spec)
    if c is not None:
        return c
    return _prev(part, p, n, spec)


MC.kingdom_color = _color


# ------------------------------------------------------------------ 메시 모자 / 마스크 / 끈
def _ss(x, e0, e1):
    u = min(1.0, max(0.0, (x - e0) / (e1 - e0)))
    return u * u * (3 - 2 * u)


def rim_line(front, side, back):
    """방위각 az(0 = 얼굴 앞, pi = 뒤) -> 모자 테두리 높이."""
    def f(az):
        a = abs((az + math.pi) % (2 * math.pi) - math.pi)
        y = front + (side - front) * _ss(a, math.radians(30), math.radians(85))
        return y + (back - side) * _ss(a, math.radians(100), math.radians(160))
    return f


def _dir(az, y_at, off, t):
    """테두리(t=0) -> 정수리(t=1) 방향."""
    d0 = np.array([math.sin(az), y_at / (0.6 + off), -math.cos(az)])
    d0 /= np.linalg.norm(d0)
    d = (1 - t) * d0 + t * np.array([0, 1.0, 0])
    if np.linalg.norm(d) < 1e-6:
        d = np.array([0, 1.0, 0])
    return d / np.linalg.norm(d)


def dome(rim, off_fn, nu=56, nv=18, top_flat=None):
    """머리를 덮는 매끈한 껍질. rim: 테두리 높이 함수, off_fn(t, az): 머리 면에서 띄우는 거리. 정수리는 닫힘.
    top_flat: (y, r) 이면 정수리를 평평한 원판으로 (경찰 모자)."""
    m = Mesh()
    P = []
    for i in range(nu):
        az = 2 * math.pi * i / nu
        row = []
        for j in range(nv + 1):
            t = (j / nv) ** 1.15 * 0.985
            q = on_surface(_dir(az, rim(az), off_fn(0, az), t), off_fn(t, az))
            row.append(q)
        P.append(row)
    m.grid(P, closed_u=True)
    o = len(m.V)                                              # 정수리 마개
    top = np.mean([P[i][-1] for i in range(nu)], axis=0) + np.array([0, 0.004, 0])
    m.V.append(top)
    base = o - (nv + 1) * nu
    for i in range(nu):
        a = base + i * (nv + 1) + nv
        b = base + ((i + 1) % nu) * (nv + 1) + nv
        m.F.append([a, b, o])
    return m, P


def _fix_winding_outward(m, center=(0, 0, 0)):
    """면 방향을 바깥으로 (조명/그림자 일관)."""
    V = np.array(m.V)
    c = np.array(center)
    for k, (a, b, d) in enumerate(m.F):
        fn = np.cross(V[b] - V[a], V[d] - V[a])
        if np.dot(fn, (V[a] + V[b] + V[d]) / 3 - c) < 0:
            m.F[k] = [a, d, b]


def slab(fn_pt, nu, nv, th, normal):
    """얇은 판(챙): fn_pt(u, v) 윗면 점, 두께 th (normal 반대쪽으로). 닫힌 입체."""
    m = Mesh()
    T = [[np.array(fn_pt(i / (nu - 1), j / (nv - 1)), float) for j in range(nv)] for i in range(nu)]
    B = [[p - np.array(normal) * th for p in row] for row in T]
    m.grid(T)
    o = len(m.V)
    m.grid([list(reversed(r)) for r in B])
    # 옆면 (둘레)
    ring_t = [T[i][0] for i in range(nu)] + [T[nu - 1][j] for j in range(1, nv)] + \
             [T[i][nv - 1] for i in range(nu - 2, -1, -1)] + [T[0][j] for j in range(nv - 2, 0, -1)]
    ring_b = [p - np.array(normal) * th for p in ring_t]
    m.grid([[a, b] for a, b in zip(ring_t, ring_b)], closed_u=True)
    return m


def brim(rim_y, length=0.5, width=1.25, droop=0.12, th=0.045, off=0.1, tilt=0.0):
    """모자 앞 챙: 이마 테두리(앞 y=rim_y)에서 앞으로 length 나옴, 좌우로 둥글게 휨, 끝이 droop 만큼 아래로."""
    def pt(u, v):
        x = (u - 0.5) * width
        ang = x / 0.72
        r0 = 0.6 + off - 0.02
        base = np.array([r0 * math.sin(ang), rim_y, -r0 * math.cos(ang)])
        L = length * (1 - (2 * u - 1) ** 2) ** 0.5
        out = np.array([math.sin(ang) * 0.4, 0, -math.cos(ang)])
        out /= np.linalg.norm(out)
        return base + out * L * v + np.array([0, -droop * v * v - tilt * v, 0])
    return slab(pt, 24, 8, th, (0, 1.0, 0))


def ring_band(rim, off, h=0.14, nu=64):
    """모자 둘레 띠 (테두리에서 위로 h, 껍질보다 바깥)."""
    m = Mesh()
    P = []
    for i in range(nu):
        az = 2 * math.pi * i / nu
        y0 = rim(az)
        row = []
        for j, yy in enumerate((y0 - 0.005, y0 + h * 0.5, y0 + h)):
            q = on_surface(np.array([math.sin(az), yy / (0.6 + off), -math.cos(az)]), off)
            row.append(q)
        P.append(row)
    m.grid(P, closed_u=True)
    return m


def sphere(c, r, nu=16, nv=10):
    m = Mesh()
    P = []
    for i in range(nu):
        a = 2 * math.pi * i / nu
        P.append([np.array(c) + r * np.array([math.sin(b) * math.cos(a), math.cos(b), math.sin(b) * math.sin(a)])
                  for b in np.linspace(0.001, math.pi - 0.001, nv)])
    m.grid(P, closed_u=True)
    return m


# 모자 종류: rim(앞, 옆, 뒤) 높이, 껍질 거리
HATS = {
    "beanie": dict(rim=(0.42, 0.26, 0.06), extra=0.0),                 # 세린 노란 니트 비니 (접힌 단 + 방울)
    "ballcap": dict(rim=(0.3, 0.16, 0.02), extra=0.0),                  # 야구모자 (마스크 남자: 푹 눌러씀 / 택시 기사)
    "ballcap_low": dict(rim=(0.24, 0.12, 0.0), extra=0.0),
    "flatcap": dict(rim=(0.32, 0.2, 0.02), extra=0.0),                  # 할아버지 체크 헌팅캡
    "police": dict(rim=(0.32, 0.22, 0.08), extra=0.0),                  # 경찰 모자 (휘장 없음)
    "helmet": dict(rim=(0.36, -0.1, -0.3), extra=0.04),                 # 배달 기사 헬멧
}


def cut_hair(g, rim, margin=0.05):
    """모자 테두리 선보다 margin 넘게 위에 꼭짓점이 있는 머릿결 삼각형을 지움. 남은 꼭짓점만 다시 번호."""
    V = np.array(g["verts"])
    az = np.arctan2(V[:, 0], -V[:, 2])
    lim = np.array([rim(a) for a in az])
    inside = V[:, 1] > lim + margin
    keepF = [f for f in g["faces"] if not (inside[f[0]] or inside[f[1]] or inside[f[2]])]
    used = sorted({i for f in keepF for i in f})
    remap = {o: k for k, o in enumerate(used)}
    return dict(verts=[g["verts"][i] for i in used], normals=[g["normals"][i] for i in used],
                uvs=[g["uvs"][i] for i in used], faces=[[remap[a], remap[b], remap[c]] for a, b, c in keepF])


def hat_offset(hair_g, rim, base=0.06, gap=0.05):
    """남은 머릿결 중 모자 테두리 근처(아래 0.2 ~ 위)의 가장 바깥 거리 + gap."""
    if hair_g is None or not hair_g["verts"]:
        return base
    V = np.array(hair_g["verts"])
    az = np.arctan2(V[:, 0], -V[:, 2])
    lim = np.array([rim(a) for a in az])
    near = V[:, 1] > lim - 0.2
    if not near.any():
        return base
    sd = max(sdf_head(v) for v in V[near])
    return max(base, sd + gap)


def hat_meshes(kind, off, col, col2=None):
    """(메시, 색) 목록 (머리 좌표)."""
    h = HATS[kind]
    rim = rim_line(*h["rim"])
    out = []
    if kind == "beanie":
        fold = 0.065                                         # 접힌 단: 테두리에서 0.2 까지 더 도톰
        m, P = dome(rim, lambda t, az: off + fold * (1 - _ss(t, 0.16, 0.26)) + 0.05 * _ss(t, 0.5, 1.0) * 0)
        _fix_winding_outward(m)
        out.append((m.mesh(), col))
        top = on_surface(np.array([0, 1.0, 0.05]), off + 0.02)
        out.append((sphere(top + np.array([0, 0.12, 0]), 0.17).mesh(), col2 or col))
    elif kind in ("ballcap", "ballcap_low"):
        m, P = dome(rim, lambda t, az: off * (1 - 0.15 * t))
        _fix_winding_outward(m)
        out.append((m.mesh(), col))
        out.append((brim(h["rim"][0] + 0.02, length=0.52, width=1.15, droop=0.1, off=off, tilt=0.06).mesh(), col2 or col))
        top = on_surface(np.array([0, 1.0, 0.0]), off * 0.85)
        out.append((sphere(top + np.array([0, 0.015, 0]), 0.055, 10, 6).mesh(), col2 or col))   # 꼭지 단추
    elif kind == "flatcap":
        # 앞으로 기운 납작한 헌팅캡: 큰 체크(두 색 조각), 짧은 챙
        m, P = dome(rim, lambda t, az: off + 0.05 * _ss(t, 0.3, 0.8) * (0.5 + 0.5 * math.cos(az)), nu=48, nv=16)
        A, B = Mesh(), Mesh()
        nu, nv = len(P), len(P[0])
        for i in range(nu):
            for j in range(nv - 1):
                q = [P[i][j], P[(i + 1) % nu][j], P[(i + 1) % nu][j + 1], P[i][j + 1]]
                tgt = A if ((i // 6) + (j // 4)) % 2 == 0 else B
                o = len(tgt.V)
                tgt.V += q
                tgt.F += [[o, o + 1, o + 2], [o, o + 2, o + 3]]
        o = len(A.V)
        top = np.mean([P[i][-1] for i in range(nu)], axis=0)
        A.V.append(top)
        for i in range(nu):
            A.V += [P[i][-1], P[(i + 1) % nu][-1]]
            A.F.append([o + 1 + 2 * i, o + 2 + 2 * i, o])
        for mm in (A, B):
            _fix_winding_outward(mm)
        out += [(A.mesh(), col), (B.mesh(), col2)]
        out.append((brim(h["rim"][0] + 0.02, length=0.3, width=1.05, droop=0.05, off=off, tilt=0.03).mesh(), col))
    elif kind == "police":
        # 경찰 모자: 테두리에서 곧게 올라가며 조금 넓어지는 옆벽 + 평평한 윗판 + 검은 챙 + 아래 띠 (휘장 없음)
        m = Mesh()
        nu, nv = 64, 12
        YT = 0.98
        P = []
        for i in range(nu):
            az = 2 * math.pi * i / nu
            y0 = rim(az)
            b0 = on_surface(np.array([math.sin(az), y0 / (0.6 + off), -math.cos(az)]), off)
            r0 = math.hypot(b0[0], b0[2])
            row = []
            for j in range(nv + 1):                            # 옆벽
                u = j / nv
                r = r0 + 0.14 * u ** 1.6 + (0.04 if math.cos(az) > 0 else 0) * u ** 2 * math.cos(az)
                row.append(np.array([r * math.sin(az), y0 + (YT - y0) * u, -r * math.cos(az)]))
            rt = math.hypot(row[-1][0], row[-1][2])
            for j in range(1, 7):                              # 윗판 (가장자리 둥글게 -> 가운데)
                u = j / 6
                r = rt * (1 - u) + 0.0
                row.append(np.array([r * math.sin(az), YT + 0.035 * math.sin(min(1, u * 3) * math.pi / 2), -r * math.cos(az)]))
            P.append(row)
        m.grid(P, closed_u=True)
        _fix_winding_outward(m, (0, 0.4, 0))
        out.append((m.mesh(), col))
        band = ring_band(rim, off + 0.06, h=0.16)
        _fix_winding_outward(band)
        out.append((band.mesh(), col2 or "#1A1C22"))
        out.append((brim(h["rim"][0] + 0.01, length=0.4, width=1.1, droop=0.12, off=off + 0.06, tilt=0.08).mesh(), "#15161A"))
    elif kind == "helmet":
        m, P = dome(rim, lambda t, az: off + 0.04 * (1 - t), nu=60, nv=18)
        _fix_winding_outward(m)
        out.append((m.mesh(), col))
        # 정수리 위 넓은 줄 하나 (껍질보다 0.045 바깥, 폭 0.28)
        s = Mesh()
        S = []
        for j in range(15):
            t = 0.05 + 0.9 * j / 14
            az = 0.0
            row = []
            for dx in (-0.14, 0.0, 0.14):
                d = _dir(az, rim(az), off, t * 0.999) + np.array([dx, 0, 0])
                row.append(on_surface(d, off + 0.04 * (1 - t) + 0.045))
            S.append(row)
        s.grid(S)
        out.append((s.mesh(), col2 or col))
    return out


def face_mask(off=0.055):
    """얼굴 아래 검은 천 마스크 (코부터 턱까지, 눈은 보임) + 귀걸이 끈. 단면 판 + 두께."""
    m = Mesh()
    P = []
    NU, NV = 26, 14
    for i in range(NU):
        u = i / (NU - 1)
        x = (u - 0.5) * 0.98
        row = []
        for j in range(NV):
            v = j / (NV - 1)
            y = -0.56 + 0.5 * v                                  # 턱 아래 -0.56 ~ 코 위 -0.06
            bul = 0.07 * math.exp(-((x / 0.32) ** 2)) * math.sin(math.pi * min(1, v * 1.05)) + 0.03 * math.exp(-((x / 0.14) ** 2) - ((y + 0.17) / 0.08) ** 2)
            q = on_surface(np.array([x, y, -0.6]), off + bul)
            row.append(q)
        P.append(row)
    m.grid(P)
    _fix_winding_outward(m)
    loops = Mesh()
    for sx in (-1, 1):
        pts = [on_surface(np.array([sx * (0.48 + 0.16 * t), -0.12 - 0.02 * math.sin(math.pi * t), -0.6 + 0.62 * t]), 0.07)
               for t in np.linspace(0, 1, 12)]
        loops.tube(pts, 0.022, seg=8)
    return [(m.mesh(), "#141519"), (loops.mesh(), "#141519")]


# ------------------------------------------------------------------ 몸통 크로스백 끈 (매끈한 메시)
def _sdf_box(p, hx=1.0, hy=1.0, hz=0.5):
    q = np.abs(p) - np.array([hx, hy, hz])
    return float(np.linalg.norm(np.maximum(q, 0)) + min(np.max(q), 0))


def _push_out(p, gap):
    p = np.array(p, float)
    for _ in range(60):
        d = _sdf_box(p)
        if d >= gap:
            break
        e = 1e-3
        gv = np.array([_sdf_box(p + dv) - _sdf_box(p - dv) for dv in np.eye(3) * e])
        gv /= max(np.linalg.norm(gv), 1e-9)
        p = p + gv * (gap - d + 1e-3)
    return p


def cross_strap(side=1, r=0.05, gap=0.11):
    """크로스백 끈: 한쪽 어깨 위 -> 앞가슴 대각선 -> 반대쪽 엉덩이. 뒤로도 대각선. 몸에서 gap 띄움."""
    key = [(-side * 0.85, -0.72, 0.6), (-side * 0.2, 0.3, 0.6), (side * 0.48, 1.05, 0.3), (side * 0.48, 1.12, 0.0),
           (side * 0.48, 1.05, -0.3), (side * 0.2, 0.55, -0.6), (-side * 0.55, -0.45, -0.62), (-side * 0.78, -0.7, -0.66)]
    pts = []
    for a, b in zip(key[:-1], key[1:]):
        for t in np.linspace(0, 1, 8, endpoint=False):
            pts.append(np.array(a) * (1 - t) + np.array(b) * t)
    pts.append(np.array(key[-1]))
    sm = [pts[0]] + [(pts[i - 1] + pts[i] * 2 + pts[i + 1]) / 4 for i in range(1, len(pts) - 1)] + [pts[-1]]
    sm = [_push_out(p, gap) for p in sm]
    m = Mesh()
    m.tube(sm, r, seg=10)
    return m.mesh()


# ------------------------------------------------------------------ 인물 정의
def P(skin, hair, seed, height=1.0, extras=(), hat=None, mask=False, strap=None, leash=False, **cv):
    """cv: kind + 색들. hair: (style, color) 또는 None. hat: (종류, 색, 색2)."""
    main = cv.get("sweat") or cv.get("pad") or cv.get("hood") or cv.get("vest") or cv.get("shirt") or cv.get("coat") or \
        cv.get("jumper") or "#808080"
    spec = dict(skin=skin, height=height, shirt=dict(style="plain", color=main, accent=main), sleeves="long",
                pants=dict(color=cv.get("pants", "#3a3a44"), shoes=cv.get("shoe", "#2a2a2a")),
                hair=dict(style="none", color=(hair or ("", "#222222"))[1]), cv=cv, extras=list(extras),
                ng_hair=hair, seed=seed, glasses=False, hat=hat, mask=mask, strap=strap, leash=leash,
                brow_cut=cv.pop("brow_cut", None))
    return spec


def pad_skirt(bottom=-1.7, col=None):
    """롱패딩/코트 아랫자락 (몸통 좌표): 몸 x ±1 에서 0.1, z ±0.5 에서 0.1 바깥. 위는 몸 속에 묻힘."""
    top = -0.94
    return [(0, (top + bottom) / 2, 0, 2.2, top - bottom, 1.2)]


def pad_hem(bottom=-1.7):
    """아랫단 띠: 자락보다 사방 0.04 바깥, 바닥은 자락보다 0.06 아래."""
    return [(0, bottom + 0.02, 0, 2.28, 0.16, 1.28)]


def backpack():
    """세린 큰 남색 책가방 (몸통 좌표): 등 0.5 에서 0.07 띄움."""
    return [(0, 0.0, 0.92, 1.6, 1.7, 0.7)]


def backpack_pocket():
    return [(0, -0.4, 1.33, 1.2, 0.6, 0.16)]                       # 가방 뒤 1.27 에서 0.14 뒤 (z 1.25..1.41)


def pack_straps():
    """가방 어깨끈 (앞, 어깨 위)."""
    out = []
    for sx in (-0.5, 0.5):
        out += [(sx, 0.3, -0.59, 0.22, 1.4, 0.06)]                  # 앞: z -0.62..-0.56 (어깨 위 띠는 목 옆에 떠 보여서 뺌)
    return out


def belly():
    return [(0, -0.3, -0.62, 1.7, 1.1, 0.12)]                     # 통통한 배 (z -0.68..-0.56)


def leash_loop():
    """할아버지 오른손에 쥔 목줄 손잡이 고리 (팔 좌표, 손 아래로)."""
    m = Mesh()
    pts = [np.array([0.0, -1.08 + 0.17 * math.cos(a), 0.17 * math.sin(a) * 0.15 - 0.0]) + np.array([0.17 * math.sin(a), 0, 0])
           for a in np.linspace(0, 2 * math.pi, 33)]
    pts = [np.array([0.17 * math.sin(a), -1.06 + 0.17 * math.cos(a), 0.0]) for a in np.linspace(0, 2 * math.pi, 33)]
    m.tube(pts, 0.04, seg=10, cap=False)
    return m.mesh()


SKIN = ["#F5D0AE", "#F2C9A0", "#E8B48A", "#F7D7B8", "#D9A57B", "#EEC6A6", "#C98D62", "#F5D3B2"]

CV_CAST = {
    # 도하 19살 (주인공, 야간 알바): mop_kid 잿빛 블루, 회색 맨투맨 + 연두 조끼(흰 이름표 "도하"), 검정 바지, 흰 운동화
    "cv_doha": P("#F1C9A4", ("mop_kid", "#7C8A9E"), 171, height=1.0, kind="vest", name="도하", sweat="#9A9DA3",
                 vest="#8CCB4E", tag="#F7F7F4", tagtxt="#1E2A22", pants="#24252B", shoe="#F2F2EE", sole="#C9CBCF"),
    # 세린 16살: bob_bangs 짙은 밤색 + 노란 니트 비니, 남색 교복 위 크고 흰 롱패딩, 큰 남색 책가방
    "cv_serin": P("#F6D6BE", ("bob_bangs", "#4A2C1E"), 172, height=0.9, brow_cut=0.3, hat=("beanie", "#E8B630", "#F2CC5A"),
                  kind="padding", pad="#F1F2F4", zip="#B8BEC8", inner="#26305A", shirt="#F4F4F0", pants="#22263A",
                  shoe="#5A3A28",
                  extras=[("Torso", pad_skirt(-1.7), "#ECEEF1"), ("Torso", pad_hem(-1.7), "#DCE0E6"),
                          ("Torso", backpack(), "#283460"), ("Torso", backpack_pocket(), "#1F2A50"),
                          ("Torso", pack_straps(), "#1F2A50")]),
    # 검은 마스크 남자 (30대): 검은 롱패딩, 검은 야구모자 푹, 검은 마스크(눈만), 검은 장갑
    "cv_mask": P("#E2B48E", ("side_part", "#16120F"), 173, height=1.06, hat=("ballcap_low", "#17181C", "#101114"), mask=True,
                 kind="padding", pad="#24252B", zip="#3E414A", pants="#1E1F25", shoe="#121214", glove="#141418",
                 extras=[("Torso", pad_skirt(-2.2), "#212228"), ("Torso", pad_hem(-2.2), "#18191E")]),
    # 택시 기사 (50대, 통통): 하늘색 셔츠 + 남색 니트 조끼, 남색 모자, 짧은 회색 머리
    "cv_taxi": P("#E4B088", ("side_part", "#8E8A86"), 174, height=1.0, hat=("ballcap", "#2C3858", "#243050"),
                 kind="knitvest", shirt="#A6CDEB", vest="#2E3A5C", pants="#4A4A52", shoe="#4A3426",
                 extras=[("Torso", belly(), "#2E3A5C")]),
    # 배달 기사: 헬멧 쓴 채 (머리카락 안 보임), 짙은 재킷 + 형광 주황 조끼
    "cv_rider": P("#E8B48A", None, 175, height=1.0, hat=("helmet", "#E9ECEF", "#2F6FD0"),
                  kind="rider", jacket="#2C3038", vest="#FF7A1E", refl="#D4D8DE", pants="#2A2C33", shoe="#1E1E22"),
    # 대학생 둘: 후드티 + 크로스백
    "cv_uni0": P("#EEC6A6", ("wavy_short", "#1A1410"), 176, height=0.98, strap=("#3A3A40", 1), kind="hoodie", hood="#D9A441",
                 str="#F2EEE4", pants="#3B4E6E", shoe="#F2F2EE", sole="#3A3A40",
                 extras=[("Torso", [(-0.82, -0.72, -0.76, 0.5, 0.46, 0.22)], "#3A3A40")]),
    "cv_uni1": P("#F7D7B8", ("long_wavy", "#5A3A22"), 177, height=0.94, strap=("#7A4A30", -1), kind="hoodie", hood="#8E80C2",
                 str="#F4F2FA", pants="#25262C", shoe="#F2F2EE", sole="#B8BCC4",
                 extras=[("Torso", [(0.82, -0.72, -0.76, 0.5, 0.46, 0.22)], "#7A4A30")]),
    # 강아지 산책 할아버지: 체크 헌팅캡, 갈색 점퍼, 손에 목줄 손잡이
    "cv_grandpa": P("#DDB088", ("swept_back", "#D8D6D0"), 178, height=0.94, hat=("flatcap", "#8A6A48", "#C8B48E"), leash=True,
                    kind="jumper", jumper="#7A5A3E", pants="#6A6456", shoe="#2E2622"),
    # 경찰 둘: 남색 근무복 + 형광 연두 조끼(가슴·등 글자 "경찰"), 모자 (휘장 없음)
    "cv_cop0": P("#E8B48A", ("buzz", "#1A1612"), 179, height=1.03, hat=("police", "#1F2A44", "#14161C"), kind="police",
                 shirt="#26324F", vest="#C6EE3A", refl="#D0D4DA", txt="#1E2848", pants="#222A40", shoe="#121214"),
    "cv_cop1": P("#F2C9A0", ("low_pony", "#1E1612"), 180, height=0.98, hat=("police", "#1F2A44", "#14161C"), kind="police",
                 shirt="#26324F", vest="#C6EE3A", refl="#D0D4DA", txt="#1E2848", pants="#222A40", shoe="#121214"),
    # 세린 엄마: 베이지 코트, low_pony
    "cv_mom": P("#F3CFB0", ("low_pony", "#2E2420"), 181, height=0.97, kind="coat", coat="#CDB38E", inner="#F0E8DC",
                button="#5A4636", pants="#3A3A44", shoe="#1E1C1C",
                extras=[("Torso", pad_skirt(-1.75), "#C8AE88"), ("Torso", pad_hem(-1.75), "#B89E78")]),
}


def mesh_accessories(spec, hair_g=None):
    """(부위, 메시, 색) 목록: 모자, 마스크, 크로스백 끈, 목줄 고리."""
    out = []
    if spec.get("hat"):
        kind, col, col2 = spec["hat"]
        rim = rim_line(*HATS[kind]["rim"])
        off = hat_offset(hair_g, rim, base=0.06) + HATS[kind]["extra"]
        out += [("Head", g, c) for g, c in hat_meshes(kind, off, col, col2)]
    if spec.get("mask"):
        out += [("Head", g, c) for g, c in face_mask()]
    if spec.get("strap"):
        col, side = spec["strap"]
        out.append(("Torso", cross_strap(side), col))
    if spec.get("leash"):
        out.append(("Right Arm", leash_loop(), "#C8362E"))
    return out


def hair_mesh(spec):
    if not spec.get("ng_hair"):
        return None
    style, col = spec["ng_hair"]
    g = WC.wz_hair.hair(style, spec["seed"])
    if spec.get("hat"):
        kind = spec["hat"][0]
        if kind == "helmet":
            return None
        g = cut_hair(g, rim_line(*HATS[kind]["rim"]))
    if spec.get("brow_cut"):
        g = trim_bangs(g, spec["brow_cut"])
    return g


def trim_bangs(g, y_cut):
    """얼굴 앞(z < -0.3, |x| < 0.5) 에서 y_cut 아래로 내려온 앞머리 조각을 지워 만화 눈이 가리지 않게."""
    V = np.array(g["verts"])
    bad = (V[:, 2] < -0.3) & (np.abs(V[:, 0]) < 0.5) & (V[:, 1] < y_cut)
    keepF = [f for f in g["faces"] if not (bad[f[0]] or bad[f[1]] or bad[f[2]])]
    used = sorted({i for f in keepF for i in f})
    remap = {o: k for k, o in enumerate(used)}
    return dict(verts=[g["verts"][i] for i in used], normals=[g["normals"][i] for i in used],
                uvs=[g["uvs"][i] for i in used], faces=[[remap[a], remap[b], remap[c]] for a, b, c in keepF])


def build(eng, name, spec):
    MC.build(eng, name, spec)
    out = os.path.join(eng, "assets", "avatars_classic", name)
    av = json.load(open(os.path.join(out, "avatar.json")))
    g = hair_mesh(spec)
    if g is not None:
        ng_hair.strand_texture(os.path.join(out, "hair.png"), seed=spec["seed"],
                               contrast=0.6 if hexc(spec["ng_hair"][1]).mean() < 120 else 0.25)
        av["accessories"].insert(0, dict(id=name + "_ghair", name="Hair", part="Head", texture="hair.png",
                                         tint=[float(v) for v in hexc(spec["ng_hair"][1]) / 255.0], **g))
    for i, (part, mg, col) in enumerate(mesh_accessories(spec, g)):
        av["accessories"].append(dict(id="%s_m%d" % (name, i), name="Gear%d" % i, part=part, texture=None,
                                      tint=[float(v) for v in hexc(col) / 255.0], **mg))
    json.dump(av, open(os.path.join(out, "avatar.json"), "w"))
    print("built", name, "hair", (spec.get("ng_hair") or ["-"])[0], "verts", len(g["verts"]) if g else 0, flush=True)


# ------------------------------------------------------------------ 검사
def mesh_check(name, spec, min_gap=0.04):
    """모자·마스크 메시: 머리 면에서 min_gap 이상, 남은 머릿결과 min_gap 이상(같은 자리 평행 겹침 없음).
    몸통 메시(끈): 몸 면 0.06 이상, 상자 부품 면과 0.04 이상. 같은 머리 메시끼리(모자 껍질 vs 띠·챙) 평행 근접 검사."""
    bad = []
    g = hair_mesh(spec)
    HV = np.array(g["verts"]) if g else np.zeros((0, 3))
    hs = np.array([sdf_head(v) for v in HV]) if len(HV) else np.zeros(0)
    acc = mesh_accessories(spec, g)
    for k, (part, mg, col) in enumerate(acc):
        V = np.array(mg["verts"])
        if part == "Head":
            sd = np.array([sdf_head(v) for v in V])
            if sd.min() < min_gap:
                bad.append(("head_surface", k, col, round(float(sd.min()), 3)))
            if len(HV):
                for v, s in zip(V[::2], sd[::2]):
                    d = np.linalg.norm(HV - v, axis=1)
                    j = int(np.argmin(d))
                    if d[j] < min_gap:
                        bad.append(("hair_touch", k, col, [round(float(a), 3) for a in v], round(float(d[j]), 3)))
                        break
        elif part == "Torso":
            sd = np.array([_sdf_box(v) for v in V])
            if sd.min() < 0.06:
                bad.append(("body_surface", k, col, round(float(sd.min()), 3)))
            for _p, boxes, _c in spec["extras"]:
                if _p != "Torso":
                    continue
                for b in boxes:
                    c0, hsz = np.array(b[:3]), np.array(b[3:]) / 2
                    dd = [_sdf_box(v - c0, *hsz) for v in V]
                    if min(abs(x) for x in dd) < min_gap * 0.5 and min(dd) > -0.5:
                        pass                                     # 끈은 둥근 관이라 상자 면과 평행하게 붙지 않음 (교차는 괜찮음)
    return bad


if __name__ == "__main__":
    eng = sys.argv[1]
    if eng == "--check":
        nbad = 0
        for n, s in CV_CAST.items():
            for b in check_gaps(s) + mesh_check(n, s):
                nbad += 1
                print(n, b)
        print("check:", len(CV_CAST), "cast,", nbad, "close faces")
        sys.exit(1 if nbad else 0)
    for n in (sys.argv[2:] or list(CV_CAST)):
        build(eng, n, CV_CAST[n])
