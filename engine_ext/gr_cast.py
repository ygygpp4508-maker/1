# -*- coding: utf-8 -*-
"""18편 "사형수 100명이 풀섬에 보내졌다" 인물 (가상 동양풍 왕국, 전부 자체 디자인·직접 모델링, 상업용 OK).
특정 작품의 인물·문양·의상을 따르지 않음. 실제 관복·갓·흉배를 그대로 쓰지 않음 (감독관 모자는 둥근 챙 오리지널).

몸은 블록 몸 + 옷 칠하기(gr_color: 여밈 죄수복, 소매 없는 죄수복, 소매 묶은 검은 죄수복, 검은 관복+붉은 띠),
머리는 10편 wz_hair 머릿결 메시, 나무 죄수 패(글자 텍스처)·새끼줄 띠·칼집·관모·콧수염·풀 덩어리는 매끈한 메시(이 파일),
표정은 make_faces_gr.py (원래 만화 표정, gr_<사람>_<표정>).

    python gr_cast.py <engine_root> [name ...]
    python gr_cast.py --check     # 상자 부품 간격(몸 0.06, 부품끼리 0.04) + 메시 부품: 몸·머리 면과 나란히 붙은 곳,
                                  # 머릿결과 닿는 곳, 같은 부위 메시끼리 나란히 겹친 곳, 콧수염-얼굴/입

풀(풀사람·진 풀 변형): 가는 풀잎 수천 장 금지 -> 몸 부위마다 울퉁불퉁한 굵은 풀 껍질(몸 면에서 0.07 이상) + 넓은 잎 다발(폭 0.16~0.26).
주인공 류: half_up 이끼 초록 먹빛 #2E4A3A.
"""
import json
import math
import os
import random
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cv_cast as CV  # noqa: E402  (Mesh, 모자 도구, 글자, wz_hair 훅)
import ng_hair  # noqa: E402
from ng_hair import Hair  # noqa: E402

SC, WC, MC = CV.SC, CV.WC, CV.MC
hexc, shade, Mesh = CV.hexc, CV.shade, CV.Mesh
sdf_head, on_surface = CV.sdf_head, CV.on_surface
check_gaps = CV.check_gaps


def _ss(x, e0, e1):
    u = min(1.0, max(0.0, (x - e0) / (e1 - e0)))
    return u * u * (3 - 2 * u)


def _blot(x, y, z, seed, k=0.9):
    """낡은 옷 얼룩: 넓고 부드러운 반점 몇 개 (가는 무늬 없음)."""
    r = random.Random(seed)
    v = 1.0
    for _ in range(4):
        cx, cy, cz = r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-0.5, 0.5)
        s = r.uniform(0.25, 0.4)
        d2 = ((x - cx) ** 2 + (y - cy) ** 2 + (z - cz) ** 2) / (s * s)
        if d2 < 1:
            v = min(v, k + (1 - k) * d2)
    return v


ROPE_Y = -0.72


# ------------------------------------------------------------------ 옷 칠하기
def gr_color(part, p, n, spec):
    g = spec.get("gr")
    if not g:
        return None
    x, y, z = p
    front, back = n[2] < -0.5, n[2] > 0.5
    side = abs(n[0]) > 0.5
    skin = hexc(spec["skin"])
    kind = g["kind"]
    C = {k: hexc(v) for k, v in g.items() if isinstance(v, str) and v.startswith("#")}
    seed = spec["seed"]
    if part == "Torso":
        if kind in ("wrap", "sleeveless", "tied"):
            J = C["jacket"]
            c = shade(J, _blot(x, y, z, seed, g.get("dirt", 0.9)))
            if front:
                t = (1.0 - y) * 0.62 - 0.38                    # 왼섶 깃선 (왼 어깨 -> 오른 가슴 -> 아래)
                if y > 0.12 and abs(x - t) < 0.13:
                    c = shade(J, 0.8)                           # 깃 (폭 0.26)
                elif y <= 0.12 and abs(x - t) < 0.05:
                    c = shade(J, 0.86)                          # 섶 가장자리 (폭 0.1)
                if y > 0.12 and x < t - 0.13 and y > 0.6:
                    c = skin                                    # 목 아래 V
            if y > 0.88 and not front:
                c = shade(J, 0.84)                              # 뒷목 깃
            if y < -0.88:
                c = shade(J, 0.88)                              # 아랫단
            if g.get("sash"):                                   # 소하: 천 허리띠 + 매듭
                S = C["sash"]
                if abs(y - ROPE_Y) < 0.12:
                    c = S if int(math.floor((y - ROPE_Y + 0.12) / 0.08)) != 1 else shade(S, 0.85)
                if front and abs(x + 0.5) < 0.12 and -1.0 < y < ROPE_Y:
                    c = shade(S, 0.92)                          # 늘어진 끈
            if g.get("rope"):
                if abs(y - ROPE_Y) < 0.1 and not side:
                    c = shade(J, 0.62)                          # 새끼줄 아래 그늘 (줄 사이로 몸이 비치지 않게)
                if side and abs(y - ROPE_Y) < 0.1:              # 옆구리: 꼰 줄 무늬 (굵게)
                    R = C["rope"]
                    c = R if int(math.floor((y + z * 0.9) / 0.1)) % 2 == 0 else shade(R, 0.72)
            return c
        if kind == "robe":                                      # 감독관: 검은 관복 + 흰 동정 + 붉은 띠
            R = C["robe"]
            c = R.copy()
            if front:
                t = (1.0 - y) * 0.62 - 0.38
                if y > 0.12 and abs(x - t) < 0.15:
                    c = shade(R, 1.7)                           # 깃 (짙은 회색)
                    if abs(x - t + 0.1) < 0.05:
                        c = C["collar"]                         # 흰 동정
                elif y <= 0.12 and abs(x - t) < 0.06:
                    c = shade(R, 1.5)
                if y > 0.6 and x < t - 0.15:
                    c = C["inner"]                              # 속옷 깃
            if abs(y + 0.48) < 0.12:
                c = C["sash"]                                   # 붉은 띠
                if abs(y + 0.48) > 0.08:
                    c = shade(C["sash"], 0.8)
            if front and abs(x + 0.42) < 0.1 and abs(y + 0.48) < 0.1:
                c = shade(C["sash"], 1.18)                      # 매듭
            if front and abs(x + 0.36 + (y + 0.5) * 0.06) < 0.06 and -1.0 < y < -0.5:
                c = shade(C["sash"], 0.9)                       # 늘어진 띠 끝
            if front and abs(x + 0.56 - (y + 0.5) * 0.08) < 0.06 and -0.92 < y < -0.5:
                c = shade(C["sash"], 0.9)
            return c
        return None
    if part in ("Left Arm", "Right Arm"):
        if kind == "sleeveless":
            return skin
        if y < -0.74:
            return skin
        J = C.get("jacket", C.get("robe"))
        if kind == "robe":
            return C["collar"] if y < -0.6 else J
        if kind == "tied":                                      # 소매를 끈으로 묶음
            if abs(y + 0.4) < 0.07:
                return C["cord"]
            if y < -0.47:
                return shade(J, 0.9)
            return J
        if y < -0.62:
            return shade(J, 0.86)                               # 소매 끝
        return shade(J, _blot(x + 3, y, z, seed + 1, g.get("dirt", 0.9)))
    if part in ("Left Leg", "Right Leg"):
        Pc = C["pants"]
        if kind == "robe":
            if y < -0.6:
                c = C["boot"].copy()
                if y < -0.92:
                    c = shade(C["boot"], 0.7)
                return c
            return Pc
        if y > -0.58:
            return shade(Pc, _blot(x, y + 2, z, seed + 2, g.get("dirt", 0.9)))
        if y > -0.7:
            return C.get("cord", shade(Pc, 0.7))                # 대님 (발목 끈)
        straw = hexc(g.get("straw", "#C6A464"))
        if y < -0.86:
            c = straw
            if n[1] < -0.5:
                c = shade(straw, 0.7)                           # 바닥
            return c
        if front and abs(x * 0.9 - (y + 0.78) * 1.6) < 0.09:
            return shade(straw, 0.92)                           # 짚신 끈 (굵게)
        if back and y < -0.78:
            return straw                                        # 뒤꿈치 감싸기
        return skin
    return None


_prev = MC.kingdom_color


def _color(part, p, n, spec):
    c = gr_color(part, p, n, spec)
    if c is not None:
        return c
    return _prev(part, p, n, spec)


MC.kingdom_color = _color


# ------------------------------------------------------------------ 메시 도우미
def _sdf_box(p, hx=1.0, hy=1.0, hz=0.5):
    q = np.abs(p) - np.array([hx, hy, hz])
    return float(np.linalg.norm(np.maximum(q, 0)) + min(np.max(q), 0))


def _sdf_box_np(P, h):
    q = np.abs(P) - np.array(h)
    return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(np.max(q, axis=-1), 0)


def _box_grad(p, h):
    e = 1e-3
    g = np.array([_sdf_box(p + d, *h) - _sdf_box(p - d, *h) for d in np.eye(3) * e])
    return g / max(np.linalg.norm(g), 1e-9)


def tex_box(c, size, uv_front, uv_side):
    """글자 텍스처 상자: 앞면(-z)만 uv_front (u0,v0,u1,v1), 나머지 면은 uv_side 한 점. 면마다 따로 꼭짓점."""
    hx, hy, hz = size[0] / 2, size[1] / 2, size[2] / 2
    V, N, U, F = [], [], [], []
    quads = [((1, 0, 0), [(hx, -hy, -hz), (hx, hy, -hz), (hx, hy, hz), (hx, -hy, hz)]),
             ((-1, 0, 0), [(-hx, -hy, hz), (-hx, hy, hz), (-hx, hy, -hz), (-hx, -hy, -hz)]),
             ((0, 1, 0), [(-hx, hy, -hz), (-hx, hy, hz), (hx, hy, hz), (hx, hy, -hz)]),
             ((0, -1, 0), [(-hx, -hy, hz), (-hx, -hy, -hz), (hx, -hy, -hz), (hx, -hy, hz)]),
             ((0, 0, 1), [(hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz), (-hx, -hy, hz)]),
             ((0, 0, -1), [(-hx, -hy, -hz), (-hx, hy, -hz), (hx, hy, -hz), (hx, -hy, -hz)])]
    u0, v0, u1, v1 = uv_front
    for nn, q in quads:
        k = len(V)
        for (x, y, z) in q:
            V.append([round(c[0] + x, 4), round(c[1] + y, 4), round(c[2] + z, 4)])
            N.append(list(nn))
            if nn == (0, 0, -1):
                # 앞에서 보면 화면 오른쪽이 -x : u = (hx - x) / 2hx, v(위 0) = (hy - y) / 2hy
                U.append([u0 + (u1 - u0) * (hx - x) / (2 * hx), v0 + (v1 - v0) * (hy - y) / (2 * hy)])
            else:
                U.append(list(uv_side))
        F += [[k, k + 1, k + 2], [k, k + 2, k + 3]]
    return dict(verts=V, normals=N, uvs=U, faces=F)


def tag_texture(path, text, wood="#B48C5C", ink="#3A2414"):
    """나무 패 텍스처 (왼쪽 80% 앞면, 오른쪽 20% 민 나무). 결은 넓고 부드럽게, 글자는 굵게."""
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    Wd, Ht = 320, 320
    fw = 256
    w = hexc(wood)
    yy, xx = np.mgrid[0:Ht, 0:Wd].astype(np.float32)
    grain = 0.94 + 0.06 * np.sin(yy / Ht * 2 * math.pi * 2.2 + np.sin(xx / Wd * 3.0) * 0.8)
    img = (w[None, None, :] * grain[..., None]).clip(0, 255)
    im = Image.fromarray(img.astype(np.uint8), "RGB")
    d = ImageDraw.Draw(im)
    b = 16
    d.rectangle([b, b, fw - 1 - b, Ht - 1 - b], outline=tuple(int(v) for v in shade(w, 0.72)), width=12)
    d.ellipse([fw // 2 - 12, 30, fw // 2 + 12, 54], fill=tuple(int(v) for v in shade(w, 0.5)))      # 끈 구멍
    f = ImageFont.truetype(CV._font(), 170 if len(text) == 1 else (112 if len(text) == 2 else 82))
    bb = d.textbbox((0, 0), text, font=f)
    tx = (fw - (bb[2] - bb[0])) / 2 - bb[0]
    ty = 70 + (Ht - 90 - (bb[3] - bb[1])) / 2 - bb[1]
    d.text((tx, ty), text, font=f, fill=ink)
    im = im.filter(ImageFilter.GaussianBlur(0.6))
    im.save(path)


TAG = dict(c=(0.0, 0.2, -0.6), size=(0.56, 0.62, 0.08))          # 가슴 패: 뒷면 z -0.56 (몸 앞면 -0.5 에서 0.06+)
TAG_W = 256 / 320


def tag_mesh(c=TAG["c"], size=TAG["size"]):
    return tex_box(c, size, (0.0, 0.0, TAG_W, 1.0), (0.92, 0.5))


def _push_out(p, gap, h=(1.0, 1.0, 0.5)):
    p = np.array(p, float)
    for _ in range(60):
        d = _sdf_box(p, *h)
        if d >= gap:
            break
        p = p + _box_grad(p, h) * (gap - d + 1e-3)
    return p


def _head_clear(p, gap=0.14):
    """몸통 좌표 점 p 가 머리(중심 y 1.5)에서 gap 이상 떨어지게 바깥으로."""
    p = np.array(p, float)
    for _ in range(60):
        q = p - np.array([0, 1.5, 0])
        d = sdf_head(q)
        if d >= gap:
            break
        p = p + ng_hair.grad(q) * (gap - d + 1e-3)
    return p


def tag_cord(c=TAG["c"], size=TAG["size"], r=0.035):
    """패 위 두 모서리에서 목 뒤로 넘어가는 끈 (어깨 위, 머리·몸에서 띄움)."""
    m = Mesh()
    top = c[1] + size[1] / 2 - 0.08
    for sx in (-1, 1):
        x0 = sx * (size[0] / 2 - 0.1)
        key = [(x0, top, c[2] - 0.02), (sx * 0.38, 0.75, -0.62), (sx * 0.58, 1.08, -0.32), (sx * 0.6, 1.12, 0.0),
               (sx * 0.56, 1.08, 0.3), (sx * 0.3, 0.9, 0.6), (0.0, 0.84, 0.62)]
        pts = []
        for a, b in zip(key[:-1], key[1:]):
            for t in np.linspace(0, 1, 8, endpoint=False):
                pts.append(np.array(a) * (1 - t) + np.array(b) * t)
        pts.append(np.array(key[-1]))
        sm = [pts[0]] + [(pts[i - 1] + 2 * pts[i] + pts[i + 1]) / 4 for i in range(1, len(pts) - 1)] + [pts[-1]]
        for _ in range(3):
            sm = [sm[0]] + [_head_clear(_push_out(p, 0.105)) for p in sm[1:]]
        m.tube(sm, r, seg=8)
    return m.mesh()


def rope_belt(y=ROPE_Y, zf=-0.68, knot=True):
    """두 가닥 꼰 새끼줄 띠: 앞(z=zf)과 뒤(z=-zf)만 관(옆구리는 칠함, 팔이 몸 옆에 붙어 있어서). 양 끝은 몸속으로 들어감."""
    out = []
    for sgn in (-1, 1):                                       # 앞, 뒤
        zz = zf * -sgn if sgn > 0 else zf
        path = []
        xs = np.linspace(-1.0, 1.0, 120)
        for x in xs:
            e = _ss(abs(x), 0.7, 1.0)
            path.append(np.array([x * (1 - 0.18 * e), y, zz * (1 - e) + np.sign(zz) * 0.28 * e]))
        for k in range(2):                                    # 두 가닥 나선
            m = Mesh()
            pts = []
            for i, c in enumerate(path):
                ph = i / len(path) * 2 * math.pi * 11 + k * math.pi
                tg = path[min(len(path) - 1, i + 1)] - path[max(0, i - 1)]
                tg /= np.linalg.norm(tg)
                sd = np.cross(tg, [0, 1.0, 0])
                sd /= np.linalg.norm(sd)
                pts.append(c + np.array([0, 0.03 * math.cos(ph), 0]) + sd * 0.03 * math.sin(ph))
            m.tube(pts, 0.055, seg=8)
            out.append((m.mesh(), k))
    if knot:                                                  # 앞 오른쪽(화면 왼쪽) 매듭 + 짧게 늘어진 두 끝
        m = Mesh()
        kc = np.array([0.5, y, zf - 0.06])
        m.V, m.F = [], []
        sp = CV.sphere(kc, 0.11, 12, 8)
        out.append((sp.mesh(), 0))
        for dx, L in ((-0.06, 0.28), (0.08, 0.36)):
            t = Mesh()
            pts = [kc + np.array([dx + 0.02 * s, -0.05 - L * s, -0.04 * s]) for s in np.linspace(0, 1, 10)]
            t.tube(pts, lambda s: 0.05 * (1 - 0.3 * s), seg=8)
            out.append((t.mesh(), 1))
    return out


def scabbard():
    """소하: 허리 뒤에 가로로 찬 곧은 칼 (칼집 + 손잡이가 오른쪽 옆구리 뒤로). 등 면에서 0.1+."""
    out = []
    a = np.array([-1.0, -0.82, 0.7])                         # 칼집 끝 (왼쪽)
    b = np.array([0.82, -0.62, 0.7])                         # 칼집 입구 (오른쪽)
    m = Mesh()
    pts = [a + (b - a) * s for s in np.linspace(0, 1, 16)]
    m.tube(pts, lambda s: 0.085 if s > 0.06 else 0.06 + 0.025 * s / 0.06, seg=12)
    out.append((m.mesh(), "#24201E"))
    d = (b - a) / np.linalg.norm(b - a)
    for s in (0.25, 0.75):                                    # 칼집 쇠고리 띠 (칼집보다 0.04 굵게)
        r = Mesh()
        c = a + (b - a) * s
        r.tube([c - d * 0.06, c + d * 0.06], 0.125, seg=12)
        out.append((r.mesh(), "#8A7A5C"))
    g = Mesh()                                                # 코등이 (둥근 판)
    g.tube([b - d * 0.02, b + d * 0.05], 0.15, seg=16)
    out.append((g.mesh(), "#5A4E3A"))
    h = Mesh()                                                # 손잡이 (천 감은 색)
    h.tube([b + d * 0.035, b + d * 0.55], 0.07, seg=10)
    out.append((h.mesh(), "#5A1A26"))
    p = Mesh()
    p.tube([b + d * 0.5, b + d * 0.6], 0.085, seg=10)        # 손잡이 끝
    out.append((p.mesh(), "#5A4E3A"))
    return out


# ------------------------------------------------------------------ 감독관 관모 (오리지널: 둥근 챙 + 둥근 꼭대기, 붉은 끈 띠)
OFF_RIM = 0.34


def official_hat(off, col="#141418", band="#8E1E22"):
    rim = CV.rim_line(OFF_RIM, OFF_RIM - 0.02, OFF_RIM - 0.04)
    out = []
    crown = lambda t, az: off + 0.07 + 0.16 * _ss(t, 0.05, 0.55)
    m, P = CV.dome(rim, crown, nu=64, nv=18)
    CV._fix_winding_outward(m, (0, 0.5, 0))
    out.append((m.mesh(), col))
    bd = CV.ring_band(rim, off + 0.07 + 0.05, h=0.13, nu=64)
    CV._fix_winding_outward(bd, (0, 0.4, 0))
    out.append((bd.mesh(), band))
    # 챙: 바깥 반지름 1.32, 안쪽 가장자리는 모자 속(껍질 0.06 안쪽), 끝이 살짝 처짐. 위·아래·안·바깥 면으로 닫힌 고리
    nu = 72
    T, B = [], []
    for i in range(nu):
        az = 2 * math.pi * i / nu
        y0 = rim(az) + 0.03
        q = on_surface(np.array([math.sin(az), y0 / (0.6 + off), -math.cos(az)]), off + 0.07)
        ri = math.hypot(q[0], q[2]) - 0.06
        rowT, rowB = [], []
        for j in range(7):
            u = j / 6
            r = ri + (1.32 - ri) * u
            yy = y0 - 0.1 * u ** 2
            rowT.append(np.array([r * math.sin(az), yy + 0.025, -r * math.cos(az)]))
            rowB.append(np.array([r * math.sin(az), yy - 0.025, -r * math.cos(az)]))
        T.append(rowT)
        B.append(rowB)
    br = Mesh()
    br.grid(T, closed_u=True)
    br.grid([list(reversed(r)) for r in B], closed_u=True)
    br.grid([[T[i][-1], B[i][-1]] for i in range(nu)], closed_u=True)
    br.grid([[B[i][0], T[i][0]] for i in range(nu)], closed_u=True)
    out.append((br.mesh(), col))
    return out, rim


def thin_stache(seed=5):
    """가는 콧수염: 코 밑 양옆으로 짧게, 층마다 얼굴에서 0.05/0.064/0.078/0.092 띄움 (같은 자리 겹침 없게)."""
    H = Hair(seed)
    rng = H.rng
    for sx in (-1, 1):
        for k in range(4):
            gap = 0.05 + 0.014 * k
            x0 = sx * (0.02 + 0.012 * k)
            y0 = -0.163 - 0.004 * k
            pts = []
            for s in np.linspace(0, 1, 18):
                x = x0 + sx * 0.25 * s
                y = y0 - 0.012 * math.sin(math.pi * min(1, s * 1.3)) - 0.045 * max(0, s - 0.7) / 0.3
                q = on_surface(np.array([x, y, -0.6]), gap)
                pts.append(np.array([x, y, q[2]]))
            H.add(pts, 0.05 + 0.006 * (3 - k), 0.03, lambda c: np.array([0, 0, -1.0]), taper=0.8)
    return H.mesh()


# ------------------------------------------------------------------ 풀 덩어리 (굵고 둥근 껍질 + 넓은 잎)
BODY = {"Torso": (1.0, 1.0, 0.5), "Left Arm": (0.5, 1.0, 0.5), "Right Arm": (0.5, 1.0, 0.5),
        "Left Leg": (0.5, 1.0, 0.5), "Right Leg": (0.5, 1.0, 0.5)}
G_MIN = 0.07


def _bumps(rng, n, yr, amp=(0.05, 0.16)):
    return [(rng.uniform(0, 2 * math.pi), rng.uniform(*yr), rng.uniform(*amp), rng.uniform(0.45, 0.9), rng.uniform(0.18, 0.34))
            for _ in range(n)]


def _lump(B, az, y):
    v = 0.0
    for a0, y0, amp, sa, sy in B:
        da = abs((az - a0 + math.pi) % (2 * math.pi) - math.pi)
        v += amp * math.exp(-(da / sa) ** 2 - ((y - y0) / sy) ** 2)
    return v


def grass_shell(h, y0, y1, rng, base=0.12, open_lo=False, open_hi=False, nu=44, nv=30, bias=None):
    """부위 상자(반치수 h) 둘레 울퉁불퉁한 껍질. y0..y1 높이, 열린 끝은 몸 면 0.07 까지 좁혀 붙임(덮개처럼).
    닫힌 끝은 y 범위를 상자 끝 + 두께까지 주면 저절로 가운데로 모여 닫힘. -> (Mesh, 표면점 목록[(점, 바깥방향, y)])"""
    B = _bumps(rng, int(10 + 10 * (y1 - y0)), (y0, y1))
    pts_out = []
    P = []
    for i in range(nu):
        az = 2 * math.pi * i / nu
        dx, dz = math.sin(az), -math.cos(az)
        row = []
        for j in range(nv):
            y = y0 + (y1 - y0) * j / (nv - 1)
            off = base + _lump(B, az, y) + (bias(az, y) if bias else 0.0)
            if open_lo:
                off = G_MIN + (off - G_MIN) * _ss(y, y0, y0 + 0.22)
            if open_hi:
                off = G_MIN + (off - G_MIN) * (1 - _ss(y, y1 - 0.22, y1))
            if _sdf_box(np.array([0, y, 0]), *h) >= off:
                q = np.array([0.0, y, 0.0])
            else:
                lo, hi = 0.0, 3.0
                for _ in range(32):
                    m = (lo + hi) / 2
                    if _sdf_box(np.array([m * dx, y, m * dz]), *h) < off:
                        lo = m
                    else:
                        hi = m
                q = np.array([hi * dx, y, hi * dz])
            row.append(q)
            if 0 < j < nv - 1 and np.hypot(q[0], q[2]) > 0.2:
                pts_out.append((q, np.array([dx, 0.0, dz]), y, az))
        P.append(row)
    m = Mesh()
    m.grid(P, closed_u=True)
    _orient(m, h)
    return m, pts_out


def _orient(m, h):
    V = np.array(m.V)
    for k, (a, b, d) in enumerate(m.F):
        fn = np.cross(V[b] - V[a], V[d] - V[a])
        c = (V[a] + V[b] + V[d]) / 3
        if np.dot(fn, _box_grad(c, h)) < 0:
            m.F[k] = [a, d, b]


def leaves(H, rng, spots, n, L=(0.45, 0.85), W=(0.22, 0.32), up=0.7, ymin=-9, ymax=9, roots=None, h=None):
    """넓은 잎: 껍질 표면 조금 안쪽에서 바깥+위로 뻗고 끝이 처짐. 뿌리끼리 0.3 이상 떨어뜨림(잎이 나란히 겹치지 않게)."""
    cand = [s for s in spots if ymin <= s[2] <= ymax]
    if not cand:
        return
    roots = [] if roots is None else roots
    made = 0
    for _ in range(n * 30):
        if made >= n:
            break
        q, out, y, az = cand[rng.randrange(len(cand))]
        if any(np.linalg.norm(q - r) < 0.3 for r in roots):
            continue
        if h is not None and _sdf_box(q - out * 0.06, *h) < 0.1:
            continue
        roots.append(q)
        made += 1
        d = out + np.array([0, up, 0]) + np.array([rng.uniform(-0.3, 0.3), rng.uniform(-0.1, 0.3), rng.uniform(-0.3, 0.3)])
        d /= np.linalg.norm(d)
        Ln = rng.uniform(*L)
        root = q - out * 0.06
        side = np.cross(d, [0, 1.0, 0])
        if np.linalg.norm(side) < 1e-3:
            side = np.array([1.0, 0, 0])
        side /= np.linalg.norm(side)
        tw = rng.uniform(-0.6, 0.6)
        pts = []
        for s in np.linspace(0, 1, 12):
            pts.append(root + d * Ln * s + out * 0.08 * s + np.array([0, -0.32 * Ln * s * s, 0]))
        nn = np.cross(side, d)
        nn = nn * math.cos(tw) + side * math.sin(tw)
        H.add(pts, rng.uniform(*W), 0.05, lambda c, nn=nn: nn, taper=0.8)


def head_grass(rng, rim=(0.36, -0.22, -0.62)):
    """머리 껍질: 이마 위·옆·뒤를 덮고 얼굴(눈·코·입)은 보이게. 테두리는 머리 면 0.07 까지 좁혀 붙임."""
    rl = CV.rim_line(*rim)
    B = _bumps(rng, 14, (0.0, 1.0), amp=(0.05, 0.14))
    off_fn = lambda t, az: G_MIN + (0.1 + _lump(B, az, t)) * _ss(t, 0.0, 0.28)
    m, P = CV.dome(rl, off_fn, nu=56, nv=18)
    CV._fix_winding_outward(m)
    spots = []
    for i, row in enumerate(P):
        az = 2 * math.pi * i / len(P)
        for j, q in enumerate(row):
            if 0.3 < j / len(row) < 0.9:
                o = ng_hair.grad(q)
                spots.append((q, o, j / len(row), az))
    return m, spots


GREEN = dict(shell="#3F6E2E", shell2="#4E8236", leaf="#5E9A3A", leaf2="#77B04A")


def grass_cover(mode, seed):
    """-> [(부위, 메시, 색)]. mode: full | crouch | jin_half | ankle"""
    rng = random.Random(seed)
    out = []
    parts = []
    if mode in ("full", "crouch"):
        tb = (lambda az, y: 0.14 * _ss(abs((az + math.pi) % (2 * math.pi) - math.pi), 1.6, 2.8) * _ss(y, -0.5, 0.6)) \
            if mode == "crouch" else None                     # 웅크림: 등이 둥글게 더 부풂
        parts = [("Torso", -1.0 - 0.3, 1.0 + 0.36, False, False, 0.14, tb),
                 ("Left Arm", -0.95, 1.0 + 0.34, True, False, 0.11, None),
                 ("Right Arm", -0.95, 1.0 + 0.34, True, False, 0.11, None),
                 ("Left Leg", -0.92, 1.0 + 0.3, True, False, 0.12, None),
                 ("Right Leg", -0.92, 1.0 + 0.3, True, False, 0.12, None)]
    elif mode == "jin_half":
        parts = [("Torso", -1.0 - 0.3, 0.42, False, True, 0.13, None),
                 ("Left Leg", -0.72, 1.0 + 0.3, True, False, 0.12, None),
                 ("Right Leg", -0.72, 1.0 + 0.3, True, False, 0.12, None)]
    elif mode == "ankle":
        parts = [("Left Leg", -0.98, -0.5, True, True, 0.1, None),
                 ("Right Leg", -0.98, -0.5, True, True, 0.1, None)]
    for part, y0, y1, olo, ohi, base, bias in parts:
        h = BODY[part]
        m, spots = grass_shell(h, y0, y1, rng, base=base, open_lo=olo, open_hi=ohi, bias=bias,
                               nv=max(8, int(26 * (y1 - y0) / 2.6)))
        out.append((part, m.mesh(), GREEN["shell"] if part == "Torso" else GREEN["shell2"]))
        H1, H2 = Hair(rng.randrange(1 << 30)), Hair(rng.randrange(1 << 30))
        nl = {"Torso": 26, "Left Arm": 10, "Right Arm": 10, "Left Leg": 10, "Right Leg": 10}[part]
        if mode == "ankle":
            nl = 7
        if mode == "crouch" and part == "Torso":
            nl = 34
        L = (0.3, 0.55) if mode == "ankle" else (0.45, 0.85)
        R = []
        leaves(H1, rng, spots, nl // 2, L=L, roots=R, h=h)
        leaves(H2, rng, spots, nl - nl // 2, L=L, roots=R, h=h)
        out.append((part, H1.mesh(), GREEN["leaf"]))
        out.append((part, H2.mesh(), GREEN["leaf2"]))
    if mode in ("full", "crouch"):
        m, spots = head_grass(rng)
        out.append(("Head", m.mesh(), GREEN["shell2"]))
        H1, H2 = Hair(rng.randrange(1 << 30)), Hair(rng.randrange(1 << 30))
        R = []
        leaves(H1, rng, spots, 7, L=(0.4, 0.7), up=1.0, roots=R)
        leaves(H2, rng, spots, 7, L=(0.4, 0.7), up=1.0, roots=R)
        out.append(("Head", H1.mesh(), GREEN["leaf"]))
        out.append(("Head", H2.mesh(), GREEN["leaf2"]))
    return out


# ------------------------------------------------------------------ 인물 정의
def P(skin, hair, seed, height=1.0, tag=None, rope=True, extras=(), hat=None, stache=False, sword=False, grass=None,
      thick_arms=False, **gr):
    main = gr.get("jacket") or gr.get("robe") or "#808080"
    gr.setdefault("rope", "#C2A060")
    if not rope:
        gr["rope"] = None
    return dict(skin=skin, height=height, shirt=dict(style="plain", color=main, accent=main), sleeves="long",
                pants=dict(color=gr.get("pants", "#3a3a44"), shoes="#2a2a2a"),
                hair=dict(style="none", color=(hair or ("", "#222222"))[1]), gr=gr, extras=list(extras),
                ng_hair=hair, seed=seed, glasses=False, tag=tag, rope_on=rope, hat=hat, stache=stache, sword=sword,
                grass=grass, thick_arms=thick_arms)


def arm_bulk(skin):
    """진: 굵은 팔 (팔 상자 바깥으로 0.08~0.16, 바깥쪽이 더 넓어 어깨가 넓어 보임). 위 끝 1.08, 아래 -0.62."""
    out = []
    for part, sx in (("Left Arm", -1), ("Right Arm", 1)):
        xc = sx * 0.04
        out.append((part, [(xc, 0.23, 0.0, 1.16, 1.7, 1.14)], skin))      # x: 안쪽 -0.54, 바깥 0.62 ; z ±0.57 ; y -0.62..1.08
    return out


WHITE_J = dict(jacket="#E9E4D6", pants="#DCD6C6", cord="#8C7A5E")
GRAY_J = dict(jacket="#8E8C88", pants="#6E6C68", cord="#4E463A")
BROWN_J = dict(jacket="#8A6E52", pants="#6A5642", cord="#3E3226")

GR_CAST = {
    # 류 20대 초 (주인공, 누명 쓴 궁궐 정원사): half_up 이끼 초록 먹빛, 흰 무명 여밈 죄수복 + 새끼줄 띠, 가슴 패 "류", 짚신
    "gr_ryu": P("#EDC6A0", ("half_up", "#2E4A3A"), 181, height=1.0, tag="류", kind="wrap", dirt=0.9, **WHITE_J),
    # 진 30대 덩치 큰 사형수: buzz 검정, 소매 없는 회색 죄수복, 굵은 팔, 새끼줄 띠, 패 "진"
    "gr_jin": P("#D29A6E", ("buzz", "#141210"), 182, height=1.15, tag="진", kind="sleeveless", dirt=0.86,
                thick_arms=True, jacket="#7E7C78", pants="#5E5C58", cord="#3E3A32"),
    # 소하 20대 여자 칼잡이: high_pony 짙은 와인빛, 검은 죄수복(소매 끈으로 묶음), 천 허리띠, 허리 뒤 곧은 칼, 패 "소하"
    "gr_soha": P("#F2CFAE", ("high_pony", "#5A1A26"), 183, height=0.97, tag="소하", rope=False, kind="tied", sash="#3A302A",
                 jacket="#2A292E", pants="#232227", cord="#9A8462", dirt=0.92, sword=True),
    # 감독관 40대: 검은 관복 + 붉은 띠, 둥근 챙 검은 관모, 가는 콧수염, 긴 자락
    "gr_officer": P("#E4B48C", ("swept_back", "#221E1C"), 184, height=1.06, rope=False, kind="robe", hat="official",
                    stache=True, robe="#1C1D22", collar="#EDEAE2", inner="#D8D4CA", sash="#A3262A", pants="#1C1D22",
                    boot="#141416",
                    extras=[("Torso", CV.pad_skirt(-1.85), "#1F2026"), ("Torso", CV.pad_hem(-1.85), "#17181C")]),
    # 다른 사형수 6명 (패는 번호)
    "gr_pris0": P("#E6B890", ("shaggy", "#2A2018"), 185, height=1.02, tag="27", kind="wrap", dirt=0.86, **WHITE_J),
    "gr_pris1": P("#F4D2B4", ("low_pony", "#1A1412"), 186, height=0.94, tag="58", kind="wrap", dirt=0.88, **GRAY_J),
    "gr_pris2": P("#D8A880", ("swept_back", "#8A8680"), 187, height=0.98, tag="81", kind="wrap", dirt=0.84, **BROWN_J),
    "gr_pris3": P("#C98D62", ("undercut", "#2A1C12"), 188, height=1.05, tag="14", kind="sleeveless", dirt=0.85, **BROWN_J),
    "gr_pris4": P("#F0C8A4", ("bob_girl", "#3A2418"), 189, height=0.93, tag="63", kind="wrap", dirt=0.9, **WHITE_J),
    "gr_pris5": P("#E2AE84", ("top_bun", "#16120E"), 190, height=1.0, tag="92", kind="wrap", dirt=0.86, **GRAY_J),
    # 풀에 덮인 사람 (흰 죄수복 위로 풀 껍질, 얼굴 눈·코·입만 보임) + 웅크림용(등이 둥글게 더 부푼 풀)
    "gr_grassman": P("#D9B08C", None, 191, height=1.0, tag=None, rope=False, kind="wrap", dirt=0.8, grass="full", **WHITE_J),
    "gr_grassman_crouch": P("#D9B08C", None, 192, height=1.0, tag=None, rope=False, kind="wrap", dirt=0.8, grass="crouch", **WHITE_J),
}
# 진 변형: 발목~가슴 풀 / 발목만 풀
for _n, _g in (("gr_jin_grass", "jin_half"), ("gr_jin_ankle", "ankle")):
    _s = json.loads(json.dumps({k: v for k, v in GR_CAST["gr_jin"].items()}))
    _s["grass"] = _g
    GR_CAST[_n] = _s
for _n, _s in GR_CAST.items():
    if _s.get("thick_arms"):
        _s["extras"] = list(_s["extras"]) + arm_bulk(_s["skin"])


# ------------------------------------------------------------------ 조립
def hair_mesh(spec):
    if not spec.get("ng_hair"):
        return None
    style, col = spec["ng_hair"]
    g = WC.wz_hair.hair(style, spec["seed"])
    if spec.get("hat") == "official":
        g = CV.cut_hair(g, CV.rim_line(OFF_RIM, OFF_RIM - 0.02, OFF_RIM - 0.04))
    return g


def mesh_accessories(spec, hair_g=None):
    """(부위, 메시, 색, 종류) 목록. 종류: tag(텍스처) / dive(일부러 몸속으로 들어가는 끝) / plain"""
    out = []
    if spec.get("tag"):
        out.append(("Torso", tag_mesh(), "#FFFFFF", "tag"))
        out.append(("Torso", tag_cord(), "#7A6448", "dive"))
    if spec.get("rope_on") and spec["gr"].get("rope"):
        R = spec["gr"]["rope"]
        for g, k in rope_belt():
            out.append(("Torso", g, R if k == 0 else _hexs(shade(hexc(R), 0.78)), "dive"))
    if spec.get("sword"):
        out += [("Torso", g, c, "plain") for g, c in scabbard()]
    if spec.get("hat") == "official":
        rim = CV.rim_line(OFF_RIM, OFF_RIM - 0.02, OFF_RIM - 0.04)
        off = CV.hat_offset(hair_g, rim, base=0.06)
        hm, _ = official_hat(off)
        out += [("Head", g, c, "plain") for g, c in hm]
    if spec.get("stache"):
        out.append(("Head", thin_stache(spec["seed"]), spec["ng_hair"][1], "stache"))
    if spec.get("grass"):
        out += [(p, g, c, "grass") for p, g, c in grass_cover(spec["grass"], spec["seed"] * 7 + 3)]
    return out


def _hexs(c):
    return "#%02X%02X%02X" % tuple(int(round(float(v))) for v in c)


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
    if spec.get("tag"):
        tag_texture(os.path.join(out, "tag.png"), spec["tag"])
    for i, (part, mg, col, kind) in enumerate(mesh_accessories(spec, g)):
        av["accessories"].append(dict(id="%s_m%d" % (name, i), name="Gear%d" % i, part=part,
                                      texture="tag.png" if kind == "tag" else None,
                                      tint=[1.0, 1.0, 1.0] if kind == "tag" else [float(v) for v in hexc(col) / 255.0],
                                      **{k: mg[k] for k in ("verts", "normals", "uvs", "faces")}))
    json.dump(av, open(os.path.join(out, "avatar.json"), "w"))
    print("built", name, "hair", (spec.get("ng_hair") or ["-"])[0], "acc", len(av["accessories"]), flush=True)


# ------------------------------------------------------------------ 검사
def _vnormals(mg):
    V = np.array(mg["verts"], float)
    N = np.zeros_like(V)
    for a, b, c in mg["faces"]:
        fn = np.cross(V[b] - V[a], V[c] - V[a])
        N[[a, b, c]] += fn
    return V, N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)


def mesh_check(name, spec, min_gap=0.04):
    """1) 메시가 몸/머리 면에 나란히 가까이(0.05 안, 법선 30도 안) 붙은 곳  2) 머리 메시가 머릿결과 0.04 안
    3) 같은 부위 메시끼리 0.03 안에서 법선이 나란한(반짝일) 곳  4) 콧수염: 얼굴 면 0.025 안, 입 앞."""
    from scipy.spatial import cKDTree
    bad = []
    g = hair_mesh(spec)
    HV = np.array(g["verts"]) if g else np.zeros((0, 3))
    acc = mesh_accessories(spec, g)
    if g and spec.get("stache"):
        pass
    data = []
    for k, (part, mg, col, kind) in enumerate(acc):
        V, N = _vnormals(mg)
        data.append((part, V, N, kind, col))
        if part == "Head":
            sd = np.array([sdf_head(v) for v in V])
            gn = np.array([ng_hair.grad(v) for v in V])
        else:
            h = BODY[part]
            sd = _sdf_box_np(V, h)
            gn = np.array([_box_grad(v, h) for v in V])
        near = np.abs(sd) < 0.05
        if kind == "stache":
            if sd.min() < 0.025:
                bad.append(("stache_face", k, round(float(sd.min()), 3)))
            m = (np.abs(V[:, 0]) < 0.15) & (V[:, 1] > -0.395) & (V[:, 1] < -0.23) & (V[:, 2] < -0.5)
            if m.any():
                bad.append(("stache_mouth", k))
            continue
        if near.any():
            par = np.abs(np.sum(N[near] * gn[near], axis=1)) > math.cos(math.radians(30))
            if par.sum() > 2:
                bad.append(("surface_parallel", part, k, col, int(par.sum()), round(float(np.abs(sd[near]).min()), 3)))
        if part == "Head" and len(HV) and kind != "grass":
            t = cKDTree(HV)
            d, _ = t.query(V)
            if d.min() < min_gap:
                bad.append(("hair_touch", k, col, round(float(d.min()), 3)))
    for i in range(len(data)):
        for j in range(i + 1, len(data)):
            pi, Vi, Ni, ki, ci = data[i]
            pj, Vj, Nj, kj, cj = data[j]
            if pi != pj:
                continue
            t = cKDTree(Vj)
            d, idx = t.query(Vi)
            close = d < 0.03
            if close.any():
                par = np.abs(np.sum(Ni[close] * Nj[idx[close]], axis=1)) > 0.97
                if par.sum() > 3 and not (ki == kj == "dive" and ci == cj):
                    bad.append(("mesh_parallel", pi, i, j, ci, cj, int(par.sum())))
    return bad


if __name__ == "__main__":
    eng = sys.argv[1]
    if eng == "--check":
        nbad = 0
        names = sys.argv[2:] or list(GR_CAST)
        for n in names:
            s = GR_CAST[n]
            for b in check_gaps(s) + mesh_check(n, s):
                nbad += 1
                print(n, b)
        print("check:", len(names), "cast,", nbad, "close faces")
        sys.exit(1 if nbad else 0)
    for n in (sys.argv[2:] or list(GR_CAST)):
        build(eng, n, GR_CAST[n])
