# -*- coding: utf-8 -*-
"""오리지널 캐릭터 만들기 (town-story-engine 용).

엔진에 들어 있는 캐릭터는 로블록스 카탈로그의 실제 옷(다른 제작자 저작물)을 입고 있어서,
이 스크립트가 옷 텍스처와 머리카락/모자 메시를 코드로 새로 그려 상업용으로 안전한 캐릭터를 만든다.
몸 모양(R6 블록 몸)은 엔진의 기본 몸 메시를 그대로 쓰고, 얼굴은 엔진이 그린 만화 얼굴(assets/generated/faces)을 쓴다.

    python make_cast.py <engine_root>          -> <engine_root>/assets/avatars_classic/k_<name>/
"""
import json
import math
import os
import shutil
import sys

import numpy as np
from PIL import Image

W, H = 2048, 1024

# ------------------------------------------------------------------ 캐릭터 설정 (전부 자체 디자인)
CAST = {
    "k_me":      dict(skin="#F2C9A0", height=0.92, shirt=dict(style="hoodie", color="#2F7DE1", accent="#F5F5F5"),
                      sleeves="long", pants=dict(color="#3A3F4B", shoes="#F5F5F5"), hair=dict(style="spiky", color="#5A3A22")),
    "k_dad":     dict(skin="#E8B88E", height=1.15, shirt=dict(style="flannel", color="#5E8B4A", accent="#2E4A25"),
                      sleeves="long", pants=dict(color="#4B3A2E", shoes="#2A2A2A"), hair=dict(style="cap", color="#2B2B2B", hat="#27406B")),
    "k_minho":   dict(skin="#F5D0AE", height=0.9, shirt=dict(style="stripes", color="#E04646", accent="#F7F7F7"),
                      sleeves="short", pants=dict(color="#2B2D33", shoes="#E04646", style="shorts"), hair=dict(style="bowl", color="#1E1E1E")),
    "k_jiwoo":   dict(skin="#F7D7B8", height=0.88, shirt=dict(style="star", color="#F5C02E", accent="#FFFFFF"),
                      sleeves="short", pants=dict(color="#3C6FB0", shoes="#FFFFFF", style="skirt"), hair=dict(style="bob", color="#8A4B22")),
    "k_seojun":  dict(skin="#D9A57B", height=0.93, shirt=dict(style="collar", color="#38B2A0", accent="#FFFFFF"),
                      sleeves="short", pants=dict(color="#59606B", shoes="#2B2B2B"), hair=dict(style="buzz", color="#2A2018")),
    "k_hana":    dict(skin="#F4CDA8", height=0.88, shirt=dict(style="overall", color="#F28DB2", accent="#7AA6D8"),
                      sleeves="short", pants=dict(color="#7AA6D8", shoes="#F28DB2"), hair=dict(style="ponytail", color="#2A1A12")),
    "k_teacher": dict(skin="#F2C8A2", height=1.12, shirt=dict(style="cardigan", color="#8A5CC2", accent="#FFFFFF"),
                      sleeves="long", pants=dict(color="#2F3340", shoes="#1E1E1E"), hair=dict(style="bun", color="#3A2418")),
    "k_grandma": dict(skin="#EEC6A6", height=1.05, shirt=dict(style="cardigan", color="#C2694B", accent="#F3E6C8"),
                      sleeves="long", pants=dict(color="#6B5A4E", shoes="#4A3A2E"), hair=dict(style="bun", color="#C9C9C9")),
    "k_liar":    dict(skin="#E6B48C", height=1.15, shirt=dict(style="collar", color="#F0F0F0", accent="#D23C3C"),
                      sleeves="long", pants=dict(color="#24324A", shoes="#1E1E1E"), hair=dict(style="slick", color="#3B2A1E")),
    "k_mom1":    dict(skin="#F5D2B0", height=1.1, shirt=dict(style="star", color="#4FA3E0", accent="#FFFFFF"),
                      sleeves="long", pants=dict(color="#2E3A52", shoes="#F0F0F0"), hair=dict(style="bob", color="#1E1410")),
    "k_dad2":    dict(skin="#C98D62", height=1.15, shirt=dict(style="collar", color="#E07A2E", accent="#FFFFFF"),
                      sleeves="short", pants=dict(color="#3A3A3A", shoes="#1E1E1E"), hair=dict(style="buzz", color="#1A1A1A")),
    "k_mom2":    dict(skin="#F0C49C", height=1.1, shirt=dict(style="cardigan", color="#3FA66B", accent="#FFF6D8"),
                      sleeves="long", pants=dict(color="#5B4632", shoes="#2B2B2B"), hair=dict(style="ponytail", color="#6B3B1E")),
    "k_man":     dict(skin="#E2AE84", height=1.15, shirt=dict(style="stripes", color="#2C3E66", accent="#DDE4F0"),
                      sleeves="long", pants=dict(color="#6B6255", shoes="#2B2B2B"), hair=dict(style="slick", color="#555555")),
}


def hexc(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.float32)


def shade(c, k):
    return np.clip(c * k, 0, 255)


# ------------------------------------------------------------------ 몸 텍스처 (UV 래스터라이즈)
def paint_body(parts, spec):
    """각 부위의 UV 삼각형을 그려, 픽셀마다 3D 위치/법선으로 옷 무늬를 정한다."""
    img = np.zeros((H, W, 4), dtype=np.float32)
    skin = hexc(spec["skin"])
    sh = spec["shirt"]
    base, acc = hexc(sh["color"]), hexc(sh["accent"])
    pants = spec["pants"]
    pc, shoe = hexc(pants["color"]), hexc(pants["shoes"])
    pstyle = pants.get("style", "long")

    def color_at(part, p, n):
        x, y, z = p
        front = n[2] < -0.5
        back = n[2] > 0.5
        k = kingdom_color(part, p, n, spec)
        if k is not None:
            return k
        k = school_color(part, p, n, spec)
        if k is not None:
            return k
        k = cyber_color(part, p, n, spec)
        if k is not None:
            return k
        if part == "Torso":
            if sh["style"] == "overall":
                if y < -0.2 or (front and abs(x) < 0.55 and y < 0.55):
                    c = acc.copy()
                    if front and abs(x) < 0.3 and -0.1 < y < 0.3:
                        c = shade(acc, 0.85)
                    return c
                return base
            c = base.copy()
            if sh["style"] == "stripes":
                c = acc if int((y + 1) * 4) % 2 else base
            elif sh["style"] == "flannel":
                gx = int((x + 1) * 3) % 2 if not (n[0] > 0.5 or n[0] < -0.5) else int((z + 1) * 3) % 2
                gy = int((y + 1) * 3) % 2
                c = base if gx ^ gy else shade(base, 0.78)
                if (gx and gy):
                    c = acc
                if front and y > 0.7 and abs(x) < 0.35:
                    c = hexc("#F0EDE4")
            elif sh["style"] == "hoodie":
                if front and -0.75 < y < -0.15 and abs(x) < 0.6:
                    c = shade(base, 0.82)                       # 캥거루 주머니
                if front and y > 0.25 and abs(abs(x) - 0.22) < 0.05:
                    c = acc                                     # 후드 끈
                if front and y > 0.82 and abs(x) < 0.45:
                    c = shade(base, 0.7)
                if back and y > 0.4 and abs(x) < 0.7:
                    c = shade(base, 0.85)                       # 등의 후드
            elif sh["style"] == "star":
                if front and math.hypot(x, y - 0.1) < 0.45:
                    ang = math.atan2(y - 0.1, x)
                    r = math.hypot(x, y - 0.1)
                    rr = 0.22 + 0.2 * (0.5 + 0.5 * math.cos(5 * ang - math.pi / 2))
                    if r < rr:
                        c = acc
            elif sh["style"] == "collar":
                if front and y > 0.65 and abs(x) < 0.4 - (0.95 - y):
                    c = acc
                if front and abs(x) < 0.05 and y < 0.6:
                    c = shade(base, 0.8)
                if front and abs(x) < 0.05 and int((y + 1) * 5) % 2 == 0 and y < 0.6:
                    c = acc
            elif sh["style"] == "cardigan":
                if front and abs(x) < 0.32:
                    c = acc
                if front and abs(abs(x) - 0.36) < 0.04 and int((y + 1) * 5) % 2 == 0:
                    c = hexc("#3A2A20")
            if y < -0.88:
                c = shade(c, 0.8)                               # 밑단
            return c
        if part in ("Left Arm", "Right Arm"):
            if sh["style"] == "overall":
                return base if y > 0.2 else skin
            sleeve_end = -1.1 if spec["sleeves"] == "long" else 0.25
            if y < -0.82:
                return skin                                     # 손
            if y > sleeve_end:
                c = base
                if sh["style"] == "stripes":
                    c = acc if int((y + 1) * 4) % 2 else base
                if sh["style"] == "flannel":
                    c = base if int((y + 1) * 3) % 2 else shade(base, 0.78)
                if spec["sleeves"] == "long" and -0.82 <= y < -0.66:
                    c = shade(c, 0.8)                           # 소매 끝
                return c
            return skin
        if part in ("Left Leg", "Right Leg"):
            if y < -0.72:
                return shoe if y > -0.98 else shade(shoe, 0.6)
            if pstyle == "shorts" and y < 0.05:
                return skin
            if pstyle == "skirt":
                return pc if y > 0.2 else skin
            c = pc
            if y > 0.9:
                c = shade(pc, 0.75)                             # 벨트
            return c
        return skin

    for pname, p in parts.items():
        if p["texture"] != "body.png":
            continue
        V = np.array(p["verts"], dtype=np.float32)
        N = np.array(p["normals"], dtype=np.float32)
        UV = np.array(p["uvs"], dtype=np.float32)
        for f in p["faces"]:
            tris = [f] if len(f) == 3 else [(f[0], f[i], f[i + 1]) for i in range(1, len(f) - 1)]
            for (a, b, c) in tris:
                uv = UV[[a, b, c]] * np.array([W, H])
                x0, y0 = np.floor(uv.min(0)).astype(int) - 1
                x1, y1 = np.ceil(uv.max(0)).astype(int) + 1
                x0, y0 = max(0, x0), max(0, y0)
                x1, y1 = min(W - 1, x1), min(H - 1, y1)
                if x1 < x0 or y1 < y0:
                    continue
                xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
                (ax, ay), (bx, by), (cx, cy) = uv
                den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
                if abs(den) < 1e-9:
                    continue
                l1 = ((by - cy) * (xs - cx) + (cx - bx) * (ys - cy)) / den
                l2 = ((cy - ay) * (xs - cx) + (ax - cx) * (ys - cy)) / den
                l3 = 1 - l1 - l2
                m = (l1 >= -0.02) & (l2 >= -0.02) & (l3 >= -0.02)
                if not m.any():
                    continue
                nrm = (N[a] + N[b] + N[c]) / 3
                pts = l1[..., None] * V[a] + l2[..., None] * V[b] + l3[..., None] * V[c]
                for (iy, ix) in zip(*np.nonzero(m)):
                    col = color_at(pname, pts[iy, ix], nrm)
                    img[y0 + iy, x0 + ix, :3] = col
                    img[y0 + iy, x0 + ix, 3] = 255
    # 빈 픽셀은 이웃 색으로 번지게 (텍스처 경계 틈 방지)
    out = Image.fromarray(img.astype(np.uint8), "RGBA")
    bg = Image.new("RGBA", out.size, tuple(int(v) for v in base) + (255,))
    bg.alpha_composite(out)
    return bg.convert("RGB")


# ------------------------------------------------------------------ 머리카락 / 모자 메시 (블록 조각)
def box_mesh(boxes):
    verts, norms, uvs, faces = [], [], [], []
    for (cx, cy, cz, sx, sy, sz) in boxes:
        hx, hy, hz = sx / 2, sy / 2, sz / 2
        for n, quad in [
            ((1, 0, 0), [(hx, -hy, -hz), (hx, hy, -hz), (hx, hy, hz), (hx, -hy, hz)]),
            ((-1, 0, 0), [(-hx, -hy, hz), (-hx, hy, hz), (-hx, hy, -hz), (-hx, -hy, -hz)]),
            ((0, 1, 0), [(-hx, hy, -hz), (-hx, hy, hz), (hx, hy, hz), (hx, hy, -hz)]),
            ((0, -1, 0), [(-hx, -hy, hz), (-hx, -hy, -hz), (hx, -hy, -hz), (hx, -hy, hz)]),
            ((0, 0, 1), [(hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz), (-hx, -hy, hz)]),
            ((0, 0, -1), [(-hx, -hy, -hz), (-hx, hy, -hz), (hx, hy, -hz), (hx, -hy, -hz)]),
        ]:
            k = len(verts)
            for (x, y, z) in quad:
                verts.append([round(cx + x, 4), round(cy + y, 4), round(cz + z, 4)])
                norms.append(list(n))
                uvs.append([0.0, 0.0])
            faces += [[k, k + 1, k + 2], [k, k + 2, k + 3]]
    return dict(verts=verts, normals=norms, uvs=uvs, faces=faces)


def hair_boxes(style):
    """머리(중심 0, 크기 약 ±0.6) 기준 좌표. 앞쪽은 -z."""
    B = []
    top = lambda h=0.2: B.append((0, 0.6 + h / 2 - 0.05, 0.02, 1.3, h, 1.28))
    if style == "spiky":
        top(0.22)
        B.append((0, 0.25, 0.62, 1.28, 0.8, 0.14))
        for sx in (-0.64, 0.64):
            B.append((sx, 0.3, 0.1, 0.1, 0.6, 1.1))
        for i, (x, l) in enumerate([(-0.42, 0.26), (-0.14, 0.34), (0.14, 0.22), (0.42, 0.3)]):
            B.append((x, 0.62 - l / 2, -0.64, 0.3, l, 0.1))
        for (x, z, h) in [(-0.35, -0.2, 0.28), (0.0, 0.05, 0.36), (0.35, -0.15, 0.3), (-0.2, 0.35, 0.3), (0.25, 0.35, 0.26)]:
            B.append((x, 0.75 + h / 2, z, 0.34, h, 0.34))
    elif style == "cap":
        B.append((0, 0.72, 0.03, 1.32, 0.36, 1.3))
        B.append((0, 0.58, -0.88, 1.0, 0.08, 0.6))
        B.append((0, 0.92, 0.03, 0.2, 0.06, 0.2))
        for sx in (-0.63, 0.63):
            B.append((sx, 0.3, 0.2, 0.08, 0.4, 0.6))
    elif style == "bowl":
        top(0.22)
        B.append((0, 0.32, 0.62, 1.28, 0.7, 0.14))
        for sx in (-0.64, 0.64):
            B.append((sx, 0.35, 0.05, 0.1, 0.5, 1.2))
        B.append((0, 0.5, -0.64, 1.28, 0.22, 0.1))
    elif style == "bob":
        top(0.24)
        B.append((0, 0.05, 0.6, 1.32, 1.2, 0.16))
        for sx in (-0.66, 0.66):
            B.append((sx, 0.05, 0.08, 0.14, 1.2, 1.15))
        B.append((-0.3, 0.52, -0.64, 0.6, 0.22, 0.1))
        B.append((0.3, 0.48, -0.64, 0.5, 0.3, 0.1))
    elif style == "ponytail":
        top(0.22)
        B.append((0, 0.3, 0.62, 1.28, 0.7, 0.14))
        for sx in (-0.64, 0.64):
            B.append((sx, 0.3, 0.1, 0.1, 0.6, 1.1))
        B.append((0, 0.52, -0.64, 1.2, 0.2, 0.1))
        B.append((0, 0.45, 0.82, 0.3, 0.3, 0.3))
        B.append((0, 0.05, 0.86, 0.26, 0.7, 0.24))
    elif style == "buzz":
        top(0.1)
        B.append((0, 0.35, 0.61, 1.24, 0.5, 0.08))
        for sx in (-0.62, 0.62):
            B.append((sx, 0.35, 0.1, 0.06, 0.45, 1.0))
    elif style == "bun":
        top(0.2)
        B.append((0, 0.2, 0.62, 1.28, 0.9, 0.14))
        for sx in (-0.64, 0.64):
            B.append((sx, 0.25, 0.08, 0.1, 0.75, 1.15))
        B.append((0, 0.55, -0.64, 1.24, 0.16, 0.1))
        B.append((0, 0.95, 0.25, 0.5, 0.4, 0.5))
    elif style == "slick":
        top(0.2)
        B.append((0, 0.3, 0.62, 1.28, 0.7, 0.14))
        for sx in (-0.64, 0.64):
            B.append((sx, 0.32, 0.1, 0.1, 0.55, 1.1))
        B.append((0.18, 0.64, -0.6, 0.9, 0.14, 0.14))
    return B


def build(engine, name, spec):
    src = os.path.join(engine, "assets", "avatars_classic", "red")
    out = os.path.join(engine, "assets", "avatars_classic", name)
    os.makedirs(out, exist_ok=True)
    av = json.load(open(os.path.join(src, "avatar.json")))
    av["name"] = name
    av["height"] = spec["height"]
    sk = hexc(spec["skin"]) / 255.0
    av["parts"]["Head"]["color"] = [float(v) for v in sk]
    body = paint_body(av["parts"], spec)
    if spec.get("holo"):
        body = holo_tint(body)
        av["parts"]["Head"]["color"] = [0.35, 0.92, 1.0]
    body.save(os.path.join(out, "body.png"))
    if spec.get("ghost") is not None:
        av["ghost"] = spec["ghost"]           # cyber_install.py 패치: 몸이 비쳐 보이는 정도 (불투명도)
    if spec.get("holo"):
        av["holo"] = True
    shutil.copy(os.path.join(engine, "assets", "generated", "faces", "neutral.png"), os.path.join(out, "face.png"))
    hair = spec["hair"]
    acc = []
    if hair["style"] != "none":
        g = box_mesh(hair_boxes(hair["style"]))
        tint = [float(v) for v in hexc(hair.get("hat", hair["color"])) / 255.0]
        if spec.get("holo"):
            tint = [0.3, 0.85, 0.95]
        acc.append(dict(id=name + "_hair", name="Hair", part="Head", texture=None, tint=tint, **g))
    if hair["style"] == "cap":   # 모자 아래 옆머리 색
        pass
    for i, ex in enumerate(spec.get("extras", [])):
        part, boxes, col = ex
        g = box_mesh(boxes)
        acc.append(dict(id="%s_x%d" % (name, i), name="Extra%d" % i, part=part, texture=None,
                        tint=[0.3, 0.85, 0.95] if spec.get("holo") else [float(v) for v in hexc(col) / 255.0], **g))
    av["accessories"] = acc
    json.dump(av, open(os.path.join(out, "avatar.json"), "w"))
    spec_out = dict(name=name, role="original (engine_ext/make_cast.py)", height=spec["height"])
    json.dump(spec_out, open(os.path.join(engine, "avatars_classic", name + ".json"), "w"), ensure_ascii=False)
    print("built", name)


from kingdom_cast import KINGDOM_CAST, kingdom_color  # noqa: E402  (왕국 의상, 2026-12 전투 영상)

from cyber_cast import CYBER_CAST, cyber_color, holo_tint  # noqa: E402  (6편 사이버 도시)

from sand_cast import SAND_CAST  # noqa: E402  (7편 모래시계 마을)

from school_cast import SCHOOL_CAST, school_color  # noqa: E402  (8편 한빛중학교)

ALL = dict(CAST, **KINGDOM_CAST, **CYBER_CAST, **SAND_CAST, **SCHOOL_CAST)

if __name__ == "__main__":
    eng = sys.argv[1]
    only = sys.argv[2:] or list(CAST)
    if only == ["kingdom"]:
        only = list(KINGDOM_CAST)
    if only == ["cyber"]:
        only = list(CYBER_CAST)
    if only == ["school"]:
        only = list(SCHOOL_CAST)
    if only == ["sand"]:
        only = list(SAND_CAST)
    for n in only:
        build(eng, n, ALL[n])
