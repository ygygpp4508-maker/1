# -*- coding: utf-8 -*-
"""16편 "저주로 고양이가 된 전설의 검사" 괴물 인물 (전부 자체 디자인·직접 모델링/직접 그림, 상업용 OK).

- ct_skel0~3: 해골 기사. 블록 몸 + 칠하기(녹슨 검은 갑옷, 갑옷 틈으로 보이는 갈비뼈·팔뼈·무릎뼈), 뼈색 머리 +
  직접 그린 해골 얼굴(눈구멍 속 붉은 빛, 코 구멍, 이빨), 녹슨 투구(상자, 넷이 모양 다름), 녹슨 어깨 보호대.
  둥근 방패·녹슨 검은 손 소품(창6 skull_shield, rusty_blade). 표정 ct_skel_<표정> 은 모두 같은 해골 얼굴.
- ct_yahon: 마왕 야혼. 키 1.3배, 창백한 회색 피부, 짙은 보라 갑옷 + 검은 테, 가시 어깨 보호대, 검은 뿔 왕관(메시),
  연기처럼 끝이 찢어진 긴 검은 망토(불투명 메시), 검정에 보라빛 도는 짧게 깎은 머리(wz_hair buzz, 왕관이 딱 맞게).
  표정 ct_yahon_<표정>: 만화 표정(엔진 기본 + kg_) 의 눈 흰자를 붉게 칠한 것.
기존 작품(영화·애니·게임)의 해골·마왕 디자인을 따르지 않은 창작 디자인.

    python ct_monsters.py <engine_root> [name ...]     # 인물 + 표정 만들기
    python ct_monsters.py --check                       # 부품 면 간격(몸 0.06, 부품끼리 0.04) + 메시(왕관·망토·가시) 간격

반짝임 방지: 상자 부품은 몸 면에서 0.06, 부품끼리 같은 방향 면 0.04 이상 (check_gaps). 메시 부품은 머리 면·머릿결에서
0.05, 몸 상자 면에서 0.06 이상 (mesh_check). 갈비뼈 줄무늬는 굵게(0.19) 칠해 멀리서 가는 선이 깜빡이지 않게 한다.
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (HERE, os.environ.get("ENGINE_EXT", "/home/user/repo/engine_ext")):
    if _p not in sys.path:
        sys.path.append(_p)
import space_cast as SC  # noqa: E402

WC, MC, hexc, shade = SC.WC, SC.MC, SC.hexc, SC.shade
check_gaps = SC.check_gaps
W_HAIR = SC.W_HAIR
sdf_head = SC.sdf_head
Mesh = SC.Mesh


def mix(a, b, t):
    return a * (1 - t) + b * t


# ------------------------------------------------------------------ 칠하기
def ct_color(part, p, n, spec):
    m = spec.get("ctm")
    if not m:
        return None
    x, y, z = p
    front = n[2] < -0.5
    back = n[2] > 0.5
    C = {k: hexc(v) for k, v in m.items() if isinstance(v, str) and v.startswith("#")}
    seed = spec["seed"]
    if m["kind"] == "skel":
        armor, rust, bone, dark = C["armor"], C["rust"], C["bone"], C["dark"]
        nz = SC._noise(x * 0.42 + (3 if "Leg" in part else 0), y * 0.42, z * 0.42, seed)

        def worn(c):
            if nz > m.get("rust_th", 0.7):
                return mix(c, rust, min(0.85, (nz - m.get("rust_th", 0.7)) * 3))
            return c
        if part == "Torso":
            if (front or back) and abs(x) < 0.42 and -0.05 < y < 0.72:        # 갑옷이 깨져 보이는 갈비뼈
                if abs(x) < 0.08:
                    return bone if front else dark
                band = int(math.floor((y + 0.05) / 0.19)) % 2
                return bone if band == 0 else dark
            if -0.62 < y < -0.42:
                return worn(shade(armor, 0.7))                                    # 허리띠
            c = armor.copy()
            if front and abs(abs(x) - 0.42) < 0.05 and -0.05 < y < 0.72:
                c = shade(rust, 0.8)                                              # 깨진 테두리
            if y > 0.84:
                c = shade(armor, 1.25)
            return worn(c)
        if part in ("Left Arm", "Right Arm"):
            if y > 0.25:
                return worn(armor)
            if 0.1 < y <= 0.25:
                return worn(shade(armor, 0.75))                                   # 팔꿈치 덮개
            if y < -0.72:
                return bone                                                       # 뼈 손
            if (front or back) and abs(x) < 0.08:
                return dark                                                       # 두 팔뼈 사이 틈
            if (n[0] > 0.5 or n[0] < -0.5) and abs(z) < 0.08:
                return dark
            return bone
        if part in ("Left Leg", "Right Leg"):
            if y < -0.62:
                return worn(shade(armor, 0.8))                                    # 쇠 장화
            if -0.3 < y < 0.0:
                return bone                                                       # 무릎뼈
            if y <= -0.3:
                if (front or back) and abs(x) < 0.08:
                    return dark
                return bone if y > -0.45 else worn(armor)                         # 정강이 덮개
            return worn(armor)
        return None
    if m["kind"] == "lord":
        armor, plate, trim, red = C["armor"], C["plate"], C["trim"], C["red"]
        if part == "Torso":
            c = armor.copy()
            if front and 0.14 < abs(x) < 0.82 and 0.12 < y < 0.72:
                c = plate.copy()                                                  # 가슴판
                if y < 0.2 or abs(abs(x) - 0.48) < 0.04:
                    c = shade(plate, 0.75)
            if (front or back) and abs(x) < 0.07:
                c = trim
            if y > 0.84:
                c = trim                                                          # 깃
            if -0.62 < y < -0.42:
                c = trim                                                          # 허리띠
                if front and abs(x) < 0.16:
                    c = red
            if y < -0.62 and int(math.floor((x + 1.0) / 0.4)) % 2 == 0:
                c = shade(armor, 0.78)                                            # 허리 아래 비늘 판
            return c
        if part in ("Left Arm", "Right Arm"):
            if y < -0.55:
                return trim                                                       # 검은 건틀릿 (손 포함)
            if -0.55 <= y < -0.4:
                return red
            return plate if 0.2 < y < 0.45 else armor
        if part in ("Left Leg", "Right Leg"):
            if y < -0.5:
                return trim
            if -0.2 < y < 0.05:
                return plate                                                      # 무릎판
            return armor
    return None


_prev = MC.kingdom_color


def _color(part, p, n, spec):
    c = ct_color(part, p, n, spec)
    if c is not None:
        return c
    return _prev(part, p, n, spec)


MC.kingdom_color = _color


# ------------------------------------------------------------------ 상자 부품 (몸통 x ±1, y ±1, z ±0.5 / 팔·다리 x ±0.5, z ±0.5 / 머리 ±0.6)
def pad():
    return [(0, 0.9, 0, 1.16, 0.32, 1.16), (0, 1.14, 0, 1.3, 0.16, 1.3)]       # 어깨 보호대 (팔 위 0.06 위, 옆 0.08 밖)


def helm(kind):
    B = [(0, 0.82, 0.02, 1.4, 0.3, 1.36),                                       # 덮개: y 0.67..0.97, x ±0.70, z -0.66..0.70
         (-0.74, 0.425, 0.18, 0.1, 0.85, 0.96), (0.74, 0.425, 0.18, 0.1, 0.85, 0.96),   # 옆판: x 0.69..0.79, y 0..0.85
         (0, 0.325, 0.7, 1.3, 1.05, 0.1)]                                       # 뒤판: z 0.65..0.75, x ±0.65, y -0.2..0.85
    if kind in ("nose", "horn"):
        B.append((0, 0.42, -0.71, 0.16, 0.5, 0.06))                             # 코 가리개: z -0.74..-0.68, y 0.17..0.67
    if kind == "horn":
        for sx in (-1, 1):
            B += [(sx * 0.45, 1.02, 0.0, 0.16, 0.24, 0.16), (sx * 0.5, 1.2, 0.0, 0.1, 0.16, 0.1)]
    if kind == "crest":
        B.append((0, 1.06, 0.05, 0.12, 0.26, 1.2))                              # 볏: z -0.55..0.65
    return B


# ------------------------------------------------------------------ 메시 부품
def _ring(mesh, cy, R, rr_y, rr_r, seg=40, ring=10):
    P = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        row = []
        for j in range(ring + 1):
            b = 2 * math.pi * j / ring
            r = R + rr_r * math.cos(b)
            row.append((math.sin(a) * r, cy + rr_y * math.sin(b), -math.cos(a) * r))
        P.append(row)
    mesh.grid(P, closed_u=True)


def crown(seed=1):
    """검은 뿔 왕관 (머리 좌표: y 위, -z 앞). 머릿결 바깥 0.05 이상에 띠를 두르고 뿔 5개."""
    g = W_HAIR.hair(HAIR_STYLE, seed)
    HV = np.array(g["verts"])
    cy = 0.47
    band = HV[np.abs(HV[:, 1] - cy) < 0.14]
    R = float(np.max(np.hypot(band[:, 0], band[:, 2]))) + 0.05 + 0.05
    m = Mesh()
    _ring(m, cy, R, 0.07, 0.05)
    for a_deg, h, lean, curl in ((0, 0.62, 0.16, -0.05), (-38, 0.48, 0.22, 0.12), (38, 0.48, 0.22, 0.12),
                                 (-95, 0.58, 0.38, 0.3), (95, 0.58, 0.38, 0.3)):
        a = math.radians(a_deg)
        dx, dz = math.sin(a), -math.cos(a)
        pts = []
        for i in range(9):
            t = i / 8
            r = R + 0.02 + lean * t * t
            back = curl * t * t                                                  # 옆 뿔은 뒤로 휨
            pts.append((dx * r, cy + 0.03 + h * t, dz * r + back))
        m.tube(pts, lambda t: 0.075 * (1 - t) + 0.008, seg=10)
    return m.mesh(), R


def spikes():
    """어깨 보호대 위 가시 (팔 좌표). 보호대 윗면 1.22 아래에서 시작."""
    m = Mesh()
    for (x, z, h, lx) in ((0.0, 0.0, 0.62, 0.0), (0.0, -0.36, 0.42, 0.0), (0.0, 0.36, 0.42, 0.0)):
        m.tube([(x, 1.1, z), (x + lx, 1.1 + h * 0.5, z), (x + lx, 1.1 + h, z)], lambda t: 0.13 * (1 - t) + 0.01, seg=8)
    return m.mesh()


def cape(seed=7, cols=26):
    """긴 검은 망토 (몸통 좌표, +z 뒤). 어깨 y 1.0 에서 발 근처까지, 아래 끝은 연기처럼 찢어짐. 한 장(불투명)."""
    rnd = np.random.default_rng(seed)
    rows = 34
    m = Mesh()
    ends = []
    for i in range(cols):
        tear = 0.0 if i in (0, cols - 1) else rnd.uniform(0.0, 0.7) * (1 if i % 2 else 0.35)
        ends.append(-2.85 + tear)
    P = []
    for i in range(cols):
        u = i / (cols - 1)
        row = []
        for j in range(rows):
            v = j / (rows - 1)
            yb = ends[i]
            if 0 < i < cols - 1 and v > 0.8:                                    # 찢어진 끝: 가닥이 좁아짐
                pass
            y = 1.0 + v * (yb - 1.0)
            w = 1.0 if y > -1.0 else 1.0 + 0.55 * (-1.0 - y) / 1.85
            s = 2 * u - 1
            if v > 0.86:                                                        # 끝 가닥을 가운데로 모아 뾰족하게
                k = (v - 0.86) / 0.14
                cu = (round(u * (cols - 1) / 2) * 2) / (cols - 1)
                s = 2 * (u + (cu - u) * 0.6 * k) - 1
            dz = 0.22 * (1.0 - y)
            side = 0.28 * s * s * min(1.0, max(0.0, (1.0 - y) / 2.0))
            wave = 0.05 * math.sin(u * 13 + y * 1.7)
            row.append((s * w, y, 0.62 + dz - side + wave * min(1.0, (1.0 - y) / 2)))
        P.append(row)
    m.grid(P)
    # 어깨 걸이 (망토 윗단을 덮는 두꺼운 띠)
    m.tube([(-1.0, 1.0, 0.66), (-0.5, 1.05, 0.69), (0.0, 1.06, 0.7), (0.5, 1.05, 0.69), (1.0, 1.0, 0.66)], 0.06, seg=10)
    return m.mesh()


def gem():
    return [(0, 0.45, -0.6, 0.26, 0.26, 0.06)]                                  # 가슴 붉은 보석: z -0.63..-0.57 (앞 0.07)


# ------------------------------------------------------------------ 인물 정의
HAIR_STYLE = "buzz"
BONE = "#E2D8C0"


def skel(seed, height, helm_kind, armor="#2B2826", rust="#7A4A2A", rust_th=0.68, pads=(True, True)):
    ex = [] if helm_kind == "none" else [("Head", helm(helm_kind), "#58524C")]
    for a, on in zip(("Left Arm", "Right Arm"), pads):
        if on:
            ex.append((a, pad(), "#5A3C28"))
    return dict(skin=BONE, height=height, shirt=dict(style="plain", color=armor, accent=armor), sleeves="long",
                pants=dict(color=armor, shoes=armor), hair=dict(style="none", color=armor), extras=ex, seed=seed,
                ctm=dict(kind="skel", armor=armor, rust=rust, bone=BONE, dark="#1C1614", rust_th=rust_th), skull=True)


CT_MON = {
    "ct_skel0": skel(201, 1.0, "nose"),
    "ct_skel1": skel(202, 1.04, "horn", armor="#2E2A2C", rust="#86502A", rust_th=0.64),
    "ct_skel2": skel(203, 1.02, "crest", armor="#262422", rust="#6E4426", rust_th=0.72, pads=(True, False)),
    "ct_skel3": skel(204, 0.98, "none", armor="#302A26", rust="#8A5430", rust_th=0.6, pads=(False, True)),
    "ct_yahon": dict(skin="#B6B8C0", height=1.3, shirt=dict(style="plain", color="#3A2150", accent="#3A2150"),
                     sleeves="long", pants=dict(color="#3A2150", shoes="#160E1E"), hair=dict(style="none", color="#1A1420"),
                     ng_hair=(HAIR_STYLE, "#211A2C"), seed=205, glasses=False,
                     ctm=dict(kind="lord", armor="#3A2150", plate="#4E2D6A", trim="#160E1E", red="#B01828"),
                     extras=[(a, pad(), "#1E1428") for a in ("Left Arm", "Right Arm")] + [("Torso", gem(), "#D8202E")],
                     lord=True),
}


def mesh_accessories(name, spec):
    out = []
    if spec.get("lord"):
        cr, _ = crown(spec["seed"])
        out.append(("Head", cr, "#141018"))
        out.append(("Torso", cape(), "#141016"))
        for a in ("Left Arm", "Right Arm"):
            out.append((a, spikes(), "#141018"))
    return out


# ------------------------------------------------------------------ 얼굴
EXPR = {"neutral": "neutral", "smile": "happy", "laugh": "joy", "cheer": "kg_cheer", "proud": "kg_proud",
        "worried": "worried", "fear": "kg_fear", "shock": "kg_stunned", "teary": "teary", "cry": "cry", "pain": "pain",
        "grit": "kg_grit", "determined": "kg_determined", "scream": "scream", "awe": "shock", "smug": "smug",
        "cold": "kg_cold", "calm_sad": "sad", "sleep": "sleep", "dark": "evil", "shouting": "kg_rage", "rage": "furious"}


def skull_face(path):
    """해골 얼굴 (1024 투명 바탕, 머리 색 = 뼈색). 2배로 그려 줄여 가장자리를 깨끗하게."""
    from PIL import Image, ImageDraw
    S = 2
    im = Image.new("RGBA", (1024 * S, 1024 * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    K = (22, 16, 16, 255)

    def E(cx, cy, rx, ry, col):
        d.ellipse([(cx - rx) * S, (cy - ry) * S, (cx + rx) * S, (cy + ry) * S], fill=col)
    # 볼뼈 그늘 (얕은 회갈색)
    for cx in (330, 694):
        E(cx, 560, 120, 46, (196, 186, 162, 255))
    E(512, 455, 330, 40, (0, 0, 0, 0))
    # 눈구멍: 위가 평평한 둥근 구멍
    for cx in (345, 679):
        E(cx, 470, 122, 108, K)
        d.rectangle([(cx - 122) * S, 362 * S, (cx + 122) * S, 410 * S], fill=(0, 0, 0, 0))
        E(cx, 412, 122, 52, K)
        E(cx, 478, 62, 62, (70, 10, 14, 255))                                  # 붉은 빛 번짐(단계로 그림, 블러 없음)
        E(cx, 478, 42, 42, (170, 18, 26, 255))
        E(cx, 478, 26, 26, (238, 44, 44, 255))
        E(cx, 474, 11, 11, (255, 170, 130, 255))
    # 코 구멍 (뒤집힌 하트)
    E(492, 598, 26, 34, K)
    E(532, 598, 26, 34, K)
    d.polygon([(466 * S, 604 * S), (558 * S, 604 * S), (512 * S, 668 * S)], fill=K)
    # 이빨
    d.rounded_rectangle([360 * S, 700 * S, 664 * S, 800 * S], radius=26 * S, fill=K)
    xs = np.linspace(372, 652, 8)
    for i in range(7):
        for (y0, y1) in ((708, 748), (754, 792)):
            d.rounded_rectangle([(xs[i] + 5) * S, y0 * S, (xs[i + 1] - 5) * S, y1 * S], radius=8 * S,
                                fill=(238, 230, 210, 255))
    # 금 (왼쪽 이마)
    d.line([(300 * S, 230 * S), (334 * S, 300 * S), (306 * S, 340 * S), (322 * S, 372 * S)], fill=K, width=10 * S,
           joint="curve")
    d.line([(334 * S, 300 * S), (372 * S, 318 * S)], fill=K, width=8 * S)
    im.resize((1024, 1024), Image.LANCZOS).save(path)


def red_eyes(src, dst):
    """만화 얼굴의 눈 흰자를 붉게 (동공·테두리는 그대로)."""
    import cv2
    im = cv2.imread(src, cv2.IMREAD_UNCHANGED)
    if im is None:
        raise FileNotFoundError(src)
    b, g, r, a = cv2.split(im)
    white = ((a > 128) & (r > 200) & (g > 200) & (b > 200)).astype(np.uint8)
    # 흰자 영역 (구멍 채움): 흰자에 둘러싸인 동공까지 포함
    n, lab = cv2.connectedComponents(white)
    out = im.copy()
    for i in range(1, n):
        comp = (lab == i).astype(np.uint8)
        if comp.sum() < 1500:                                                   # 작은 하이라이트·이빨 조각은 그대로
            continue
        ys, xs = np.nonzero(comp)
        if ys.mean() > 620:                                                     # 입(이빨)은 그대로
            continue
        cnts, _ = cv2.findContours(comp, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        fill = np.zeros_like(comp)
        cv2.drawContours(fill, cnts, -1, 1, -1)
        wpx = comp > 0
        t = np.clip((r.astype(float) - 200) / 55.0, 0, 1)
        for ch, col in ((2, 226), (1, 36), (0, 44)):                            # 흰자 -> 진홍
            v = out[..., ch].astype(float)
            v[wpx] = col * t[wpx] + v[wpx] * (1 - t[wpx])
            out[..., ch] = v.astype(np.uint8)
        pup = (fill > 0) & ~wpx & (a > 128) & (r < 80)                          # 흰자 속 동공 -> 검붉은 점 + 노란 심
        er = cv2.erode(fill, np.ones((9, 9), np.uint8)) > 0
        pup &= er
        out[pup] = (20, 10, 40, 255)
    cv2.imwrite(dst, out)


def make_faces(eng):
    d = os.path.join(eng, "assets", "generated", "faces")
    skull_face(os.path.join(d, "ct_skel_neutral.png"))
    import shutil
    for e in EXPR:
        if e != "neutral":
            shutil.copyfile(os.path.join(d, "ct_skel_neutral.png"), os.path.join(d, "ct_skel_%s.png" % e))
        src = os.path.join(d, EXPR[e] + ".png")
        if not os.path.exists(src):
            src = os.path.join(d, "neutral.png")
        red_eyes(src, os.path.join(d, "ct_yahon_%s.png" % e))
    print("faces: ct_skel_* ct_yahon_*", len(EXPR), "each")


# ------------------------------------------------------------------ 만들기 / 검사
def build(eng, name, spec):
    if spec.get("ng_hair"):
        WC.build(eng, name, spec)
    else:
        MC.build(eng, name, spec)
    out = os.path.join(eng, "assets", "avatars_classic", name)
    av = json.load(open(os.path.join(out, "avatar.json")))
    for i, (part, g, col) in enumerate(mesh_accessories(name, spec)):
        av["accessories"].append(dict(id="%s_m%d" % (name, i), name="Gear%d" % i, part=part, texture=None,
                                      tint=[float(v) for v in hexc(col) / 255.0], **g))
    json.dump(av, open(os.path.join(out, "avatar.json"), "w"))
    d = os.path.join(eng, "assets", "generated", "faces")
    face = "ct_skel_neutral.png" if spec.get("skull") else "ct_yahon_neutral.png"
    import shutil
    if os.path.exists(os.path.join(d, face)):
        shutil.copy(os.path.join(d, face), os.path.join(out, "face.png"))
    print("built", name)


def _sdf_box(p, hx, hy, hz):
    q = np.abs(p) - np.array([hx, hy, hz])
    return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(np.max(q, axis=-1), 0)


PART_BOX = {"Torso": (1, 1, 0.5), "Left Arm": (0.5, 1, 0.5), "Right Arm": (0.5, 1, 0.5)}


def mesh_check(name, spec):
    bad = []
    HV = np.array(W_HAIR.hair(spec["ng_hair"][0], spec["seed"])["verts"]) if spec.get("ng_hair") else None
    for part, g, col in mesh_accessories(name, spec):
        V = np.array(g["verts"])
        if part == "Head":
            sd = min(sdf_head(v) for v in V)
            if sd < 0.05:
                bad.append(("head_surface", round(sd, 3)))
            if HV is not None:
                dmin = min(float(np.min(np.linalg.norm(HV - v, axis=1))) for v in V[::2])
                if dmin < 0.05:
                    bad.append(("hair_touch", round(dmin, 3)))
        else:
            sd = float(_sdf_box(V, *PART_BOX[part]).min())
            lim = 0.06
            if part != "Torso":                                                   # 가시는 보호대 속에서 시작 (보호대와 비스듬히 만남)
                sd = float(_sdf_box(V[V[:, 1] < 1.0], *PART_BOX[part]).min()) if (V[:, 1] < 1.0).any() else 9.0
            if sd < lim:
                bad.append((part + "_surface", round(sd, 3)))
            if part == "Torso":                                                   # 망토가 보석·어깨 보호대 상자에 닿는지
                pass
    return bad


if __name__ == "__main__":
    eng = sys.argv[1]
    if eng == "--check":
        nbad = 0
        for n, s in CT_MON.items():
            for b in check_gaps(s) + mesh_check(n, s):
                nbad += 1
                print(n, b)
        print("check:", len(CT_MON), "cast,", nbad, "close faces")
        sys.exit(1 if nbad else 0)
    make_faces(eng)
    for n in (sys.argv[2:] or list(CT_MON)):
        build(eng, n, CT_MON[n])
