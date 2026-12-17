# -*- coding: utf-8 -*-
"""블록 캐릭터 스토리 숏폼 렌더러 (1080x1920, 30fps).

usage: python render.py <voice_dir> <font_dir> <out.mp4> [target_seconds] [--preview N]
"""
import json, math, os, subprocess, sys, random
from functools import lru_cache
from multiprocessing import Pool

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

import audio
from story_liar_height import LINES, CAST, TITLE

W, H, FPS = 1080, 1920, 30
GY = 1290            # 바닥 높이
PX = 600             # h=1.0 일 때 픽셀 키
FONT_DIR = "/tmp/fonts"


def F(name, size):
    return _font(name, size)


@lru_cache(maxsize=64)
def _font(name, size):
    files = {"title": "BlackHanSans-Regular.ttf", "cap": "BlackHanSans-Regular.ttf",
             "ui": "DoHyeon-Regular.ttf", "pen": "NanumPenScript-Regular.ttf"}
    return ImageFont.truetype(os.path.join(FONT_DIR, files[name]), size)


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def mix(c, k):
    """k<1 어둡게, k>1 밝게"""
    if k <= 1:
        return tuple(int(v * k) for v in c)
    return tuple(int(v + (255 - v) * (k - 1)) for v in c)


# ======================================================================
# 타임라인
# ======================================================================
def build_timeline(meta, target):
    n = len(LINES)
    weights = []
    for i in range(n):
        w = 1.0
        if i + 1 < n and LINES[i + 1].get("shot", {}).get("bg") != LINES[i].get("shot", {}).get("bg"):
            w = 1.5
        if LINES[i]["spk"] != "narr":
            w *= 1.15
        weights.append(w)
    speech = sum(m["dur"] for m in meta)
    intro, outro = 0.5, 2.6
    gap_total = max(n * 0.35, target - speech - intro - outro)
    unit = gap_total / sum(weights)
    t = intro
    segs = []
    for i in range(n):
        st = t
        sp = meta[i]["dur"]
        en = st + sp + weights[i] * unit
        segs.append(dict(i=i, start=st, speech_end=st + sp, end=en, dur=sp))
        t = en
    segs[0]["start_vis"] = 0.0
    segs[-1]["end"] += outro
    return segs, segs[-1]["end"]


# ======================================================================
# 배경
# ======================================================================
def grad(top, bot, h=H, w=W):
    a = np.linspace(0, 1, h)[:, None, None]
    arr = np.array(top)[None, None, :] * (1 - a) + np.array(bot)[None, None, :] * a
    return Image.fromarray(np.repeat(arr, w, axis=1).astype(np.uint8))


def box3d(d, x, y, w, h, col, dep=14, top=True, side=True):
    """정면 사각형 + 윗면/옆면으로 블록 느낌"""
    if side:
        d.polygon([(x + w, y), (x + w + dep, y - dep * 0.6), (x + w + dep, y + h - dep * 0.6), (x + w, y + h)], fill=mix(col, 0.72))
    if top:
        d.polygon([(x, y), (x + dep, y - dep * 0.6), (x + w + dep, y - dep * 0.6), (x + w, y)], fill=mix(col, 1.25))
    d.rectangle([x, y, x + w, y + h], fill=col)


def ground(d, col=(88, 170, 72)):
    d.rectangle([0, GY, W, H], fill=col)
    for gx in range(0, W, 90):
        d.line([(gx, GY), (gx - 200, H)], fill=mix(col, 0.92), width=2)
    for k in range(8):
        gy = GY + int((k ** 1.6) * 14)
        d.line([(0, gy), (W, gy)], fill=mix(col, 0.92), width=2)


def tree(d, x, y, s=1.0):
    box3d(d, x - 14 * s, y - 120 * s, 28 * s, 120 * s, (120, 80, 45), int(10 * s))
    box3d(d, x - 70 * s, y - 240 * s, 140 * s, 130 * s, (60, 150, 60), int(22 * s))
    box3d(d, x - 45 * s, y - 300 * s, 90 * s, 70 * s, (75, 170, 70), int(18 * s))


def clouds(d, seed=1):
    r = random.Random(seed)
    for _ in range(5):
        x, y = r.randint(-100, W), r.randint(420, 760)
        for k in range(3):
            box3d(d, x + k * 70, y - (k % 2) * 30, 120, 50, (250, 250, 255), 12)


def building(d, x, w, h, col, win=(250, 235, 150)):
    y = GY - h
    box3d(d, x, y, w, h, col, 26)
    for wy in range(y + 30, GY - 60, 80):
        for wx in range(x + 22, x + w - 40, 62):
            d.rectangle([wx, wy, wx + 34, wy + 44], fill=win)


@lru_cache(maxsize=32)
def background(bg, extra=""):
    if bg == "town":
        im = grad((120, 190, 255), (200, 235, 255))
        d = ImageDraw.Draw(im)
        clouds(d)
        building(d, -40, 260, 420, (200, 120, 100))
        building(d, 250, 220, 560, (120, 140, 190))
        building(d, 500, 240, 380, (230, 200, 120))
        building(d, 770, 330, 500, (150, 190, 160))
        ground(d)
        d.rectangle([0, GY + 120, W, GY + 260], fill=(110, 110, 120))
        for rx in range(20, W, 160):
            d.rectangle([rx, GY + 185, rx + 80, GY + 195], fill=(240, 240, 240))
        tree(d, 120, GY + 10, 0.9)
        tree(d, 960, GY + 10, 1.0)
    elif bg == "sunset":
        im = grad((255, 140, 90), (255, 214, 150))
        d = ImageDraw.Draw(im)
        d.ellipse([W / 2 - 160, 820, W / 2 + 160, 1140], fill=(255, 240, 190))
        for k, c in enumerate([(200, 110, 90), (170, 90, 80)]):
            for x in range(-100, W + 100, 260):
                box3d(d, x + k * 120, GY - 220 + k * 90, 240, 300, c, 20)
        ground(d, (120, 150, 70))
        tree(d, 140, GY + 10, 0.9)
    elif bg == "schoolgate":
        im = grad((130, 195, 255), (205, 235, 255))
        d = ImageDraw.Draw(im)
        clouds(d, 3)
        box3d(d, 80, GY - 620, 920, 620, (190, 90, 70), 30)
        for wy in range(GY - 560, GY - 120, 120):
            for wx in range(130, 950, 130):
                d.rectangle([wx, wy, wx + 80, wy + 80], fill=(200, 230, 255))
        box3d(d, 420, GY - 720, 240, 120, (220, 220, 220), 20)
        d.ellipse([505, GY - 700, 575, GY - 630], fill=(255, 255, 255), outline=(60, 60, 60), width=4)
        d.line([(540, GY - 665), (540, GY - 690)], fill=(0, 0, 0), width=4)
        d.line([(540, GY - 665), (560, GY - 665)], fill=(0, 0, 0), width=4)
        ground(d, (95, 175, 80))
        box3d(d, 700, GY - 330, 60, 330, (160, 160, 165), 16)
        box3d(d, 1010, GY - 330, 60, 330, (160, 160, 165), 16)
        box3d(d, 640, GY - 400, 200, 70, (60, 70, 120), 12)
        d.text((740, GY - 366), "새싹초등학교", font=F("ui", 34), fill=(255, 255, 255), anchor="mm")
    elif bg == "classroom":
        im = grad((245, 232, 205), (235, 220, 190))
        d = ImageDraw.Draw(im)
        d.rectangle([0, GY, W, H], fill=(170, 120, 75))
        for k in range(0, H - GY, 40):
            d.line([(0, GY + k), (W, GY + k)], fill=(150, 105, 65), width=3)
        box3d(d, 150, 560, 780, 400, (45, 95, 70), 18)
        d.rectangle([140, 550, 940, 570], fill=(150, 110, 70))
        if extra:
            for k, ln in enumerate(extra.split("\n")):
                d.text((540, 690 + k * 110), ln, font=F("pen", 92), fill=(240, 240, 230), anchor="mm")
        d.rectangle([40, 420, 110, 1010], fill=(200, 230, 255))
        d.ellipse([920, 420, 1000, 500], fill=(255, 255, 255), outline=(40, 40, 40), width=5)
        for x in (150, 820):
            box3d(d, x, GY - 120, 160, 20, (190, 140, 90), 14)
            d.rectangle([x + 10, GY - 100, x + 24, GY], fill=(120, 120, 120))
            d.rectangle([x + 136, GY - 100, x + 150, GY], fill=(120, 120, 120))
    elif bg == "home":
        im = grad((235, 215, 185), (225, 200, 170))
        d = ImageDraw.Draw(im)
        for x in range(0, W, 60):
            d.rectangle([x, 0, x + 26, GY], fill=(230, 208, 176))
        d.rectangle([0, GY, W, H], fill=(150, 100, 65))
        for k in range(0, H - GY, 46):
            d.line([(0, GY + k), (W, GY + k)], fill=(130, 85, 55), width=3)
        box3d(d, 380, 520, 320, 300, (250, 250, 250), 14)
        d.rectangle([396, 536, 684, 804], fill=(150, 200, 250))
        d.line([(540, 536), (540, 804)], fill=(250, 250, 250), width=10)
        d.rectangle([110, 600, 260, 760], fill=(120, 80, 50))
        d.rectangle([125, 615, 245, 745], fill=(255, 235, 200))
        d.text((185, 680), "♥", font=F("ui", 60), fill=(230, 90, 90), anchor="mm")
        if "door" in extra:
            box3d(d, 840, GY - 520, 200, 520, (140, 90, 55), 16)
            d.ellipse([860, GY - 280, 885, GY - 255], fill=(240, 200, 80))
        if "desk" in extra:
            box3d(d, 640, GY - 250, 360, 40, (130, 85, 50), 18)
            box3d(d, 820, GY - 210, 170, 210, (120, 78, 45), 14)
            for k in range(3):
                d.rectangle([835, GY - 195 + k * 66, 975, GY - 140 + k * 66], fill=(140, 92, 55))
                d.rectangle([890, GY - 172 + k * 66, 920, GY - 164 + k * 66], fill=(230, 200, 100))
            d.rectangle([655, GY - 210, 672, GY], fill=(110, 70, 40))
    elif bg == "hospital":
        im = grad((200, 230, 220), (185, 215, 205))
        d = ImageDraw.Draw(im)
        d.rectangle([0, GY, W, H], fill=(205, 205, 210))
        for x in range(0, W, 120):
            d.line([(x, GY), (x, H)], fill=(190, 190, 195), width=3)
        box3d(d, 120, 480, 300, 340, (250, 250, 250), 14)
        d.rectangle([136, 496, 404, 804], fill=(30, 40, 80))
        d.ellipse([320, 530, 380, 590], fill=(250, 250, 220))
        box3d(d, 150, GY - 260, 620, 120, (245, 245, 250), 20)
        d.rectangle([150, GY - 140, 175, GY], fill=(150, 150, 160))
        d.rectangle([745, GY - 140, 770, GY], fill=(150, 150, 160))
        box3d(d, 120, GY - 380, 40, 260, (230, 230, 235), 14)
        d.rectangle([880, GY - 600, 892, GY], fill=(170, 170, 180))
        d.rectangle([850, GY - 600, 930, GY - 500], fill=(220, 240, 255))
    elif bg == "void":
        im = grad((20, 20, 40), (50, 30, 60))
        d = ImageDraw.Draw(im)
        d.ellipse([W / 2 - 420, GY - 70, W / 2 + 420, GY + 90], fill=(80, 70, 100))
    elif bg == "notebook":
        im = grad((90, 60, 40), (70, 45, 30))
        d = ImageDraw.Draw(im)
        for k in range(0, H, 70):
            d.line([(0, k), (W, k + 30)], fill=(80, 52, 34), width=6)
        d.rectangle([110, 360, 990, 1420], fill=(60, 40, 25))
        d.rectangle([90, 340, 970, 1400], fill=(252, 244, 220))
        for y in range(480, 1380, 110):
            d.line([(130, y), (940, y)], fill=(170, 200, 230), width=3)
        d.line([(200, 360), (200, 1400)], fill=(235, 150, 150), width=3)
        for y in range(380, 1400, 70):
            d.ellipse([75, y, 105, y + 30], fill=(80, 80, 90))
    else:
        im = Image.new("RGB", (W, H), (0, 0, 0))
    return im


# ======================================================================
# 캐릭터
# ======================================================================
def draw_face(d, cx, cy, hw, hh, face, look, blink):
    ex = hw * 0.24
    sx = look * hw * 0.1
    ey = cy - hh * 0.06
    ew, eh = hw * 0.09, hh * 0.16
    ink = (25, 25, 30)
    lw = max(2, int(hw * 0.05))
    eyes_closed = blink or face in ("happy", "laugh", "sleep")
    for s in (-1, 1):
        x = cx + s * ex + sx
        if face in ("happy", "laugh"):
            d.arc([x - ew * 1.4, ey - eh * 0.5, x + ew * 1.4, ey + eh * 0.9], 200, 340, fill=ink, width=lw)
        elif eyes_closed:
            d.line([(x - ew * 1.2, ey + eh * 0.2), (x + ew * 1.2, ey + eh * 0.2)], fill=ink, width=lw)
        elif face == "shock":
            d.ellipse([x - ew * 1.5, ey - eh * 0.8, x + ew * 1.5, ey + eh * 0.8], fill=(255, 255, 255), outline=ink, width=max(2, lw // 2))
            d.ellipse([x - ew * 0.6 + sx * 0.3, ey - eh * 0.35, x + ew * 0.6 + sx * 0.3, ey + eh * 0.35], fill=ink)
        else:
            d.rounded_rectangle([x - ew, ey - eh / 2, x + ew, ey + eh / 2], radius=ew, fill=ink)
            d.ellipse([x - ew * 0.5, ey - eh * 0.35, x, ey - eh * 0.05], fill=(255, 255, 255))
        # 눈썹
        by = ey - eh * 0.95
        if face in ("sad", "cry", "worry"):
            d.line([(x - s * ew * 1.5, by - eh * 0.05), (x + s * ew * 1.5, by - eh * 0.45)], fill=ink, width=lw)
        elif face == "angry":
            d.line([(x - s * ew * 1.5, by - eh * 0.4), (x + s * ew * 1.5, by + eh * 0.05)], fill=ink, width=lw)
    my = cy + hh * 0.22
    mw = hw * 0.18
    mx = cx + sx
    if face in ("smile",):
        d.arc([mx - mw, my - mw * 0.8, mx + mw, my + mw * 0.6], 20, 160, fill=ink, width=lw)
    elif face in ("happy", "laugh"):
        d.chord([mx - mw * 1.2, my - mw * 0.7, mx + mw * 1.2, my + mw * 1.0], 0, 180, fill=(120, 30, 40))
        d.chord([mx - mw * 0.7, my + mw * 0.1, mx + mw * 0.7, my + mw * 0.95], 0, 180, fill=(240, 110, 120))
    elif face in ("sad", "cry", "worry"):
        d.arc([mx - mw * 0.8, my, mx + mw * 0.8, my + mw * 1.0], 200, 340, fill=ink, width=lw)
    elif face == "shock":
        d.ellipse([mx - mw * 0.45, my - mw * 0.3, mx + mw * 0.45, my + mw * 0.6], fill=(120, 30, 40))
    elif face == "angry":
        d.line([(mx - mw * 0.8, my + mw * 0.3), (mx + mw * 0.8, my + mw * 0.15)], fill=ink, width=lw)
    else:
        d.line([(mx - mw * 0.6, my + mw * 0.2), (mx + mw * 0.6, my + mw * 0.2)], fill=ink, width=lw)
    if face == "cry":
        for s in (-1, 1):
            x = cx + s * ex + sx
            d.rectangle([x - ew * 0.7, ey + eh * 0.5, x + ew * 0.7, cy + hh * 0.42], fill=(110, 180, 255))
    if face in ("happy", "laugh", "smile"):
        for s in (-1, 1):
            x = cx + s * ex * 1.45 + sx
            d.ellipse([x - ew * 1.2, cy + hh * 0.08, x + ew * 1.2, cy + hh * 0.2], fill=(255, 160, 160))


def render_char(cid, hpx, face="neutral", look=0, walk_ph=None, blink=False, opts=None):
    """캐릭터를 RGBA 이미지로 그림. 반환: (img, foot_x, foot_y)"""
    opts = opts or {}
    c = CAST[cid]
    u = hpx / 5.3
    dep = max(3, u * 0.28)
    Wc = int(u * 5.5 + dep + 20)
    Hc = int(hpx + u * 1.2 + 20)
    im = Image.new("RGBA", (Wc, Hc), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    fx = Wc / 2
    fy = Hc - 6
    bob = 0
    lsw = 0
    if walk_ph is not None:
        bob = abs(math.sin(walk_ph)) * u * 0.08
        lsw = math.sin(walk_ph) * u * 0.25
    skin = c["skin"]
    shoe = (40, 40, 45)
    if opts.get("newshoes"):
        shoe = (250, 250, 250)
    if opts.get("oldshoes"):
        shoe = (110, 100, 90)
    # 다리
    ly = fy - 2 * u - bob
    if c.get("long"):
        _hw, _hh = u * 1.45, u * 1.3
        d.rectangle([fx - _hw / 2 - u * 0.12, ly - 2 * u - _hh * 0.9, fx + _hw / 2 + u * 0.12, ly - 2 * u + u * 0.7], fill=c["hair"])
    for s, off in ((-1, lsw), (1, -lsw)):
        x0 = fx + (u * -1 if s < 0 else 0) + off * 0.5
        box3d(d, x0, ly, u, 2 * u - u * 0.25, c["pants"], dep, top=False)
        box3d(d, x0, fy - u * 0.28 - bob * 0.2, u, u * 0.28, shoe, dep, top=False)
    if opts.get("oldshoes"):
        d.rectangle([fx - u * 0.7, fy - u * 0.2, fx - u * 0.4, fy - u * 0.05], fill=(200, 200, 190))
    # 팔 + 몸통
    ty = ly - 2 * u
    arm_sw = lsw * 0.6
    hug = opts.get("hug", 0)
    box3d(d, fx - 2 * u, ty + arm_sw * 0.3, u, 2 * u, c["shirt"], dep, top=True)
    d.rectangle([fx - 2 * u, ty + 1.55 * u + arm_sw * 0.3, fx - u, ty + 2 * u + arm_sw * 0.3], fill=skin)
    box3d(d, fx - u, ty, 2 * u, 2 * u, c["shirt"], dep)
    if c.get("hood"):
        d.rectangle([fx - u * 0.45, ty + u * 1.1, fx + u * 0.45, ty + u * 1.6], fill=mix(c["shirt"], 0.8))
        d.line([(fx - u * 0.25, ty), (fx - u * 0.25, ty + u * 0.6)], fill=(240, 240, 240), width=max(2, int(u * 0.06)))
        d.line([(fx + u * 0.25, ty), (fx + u * 0.25, ty + u * 0.6)], fill=(240, 240, 240), width=max(2, int(u * 0.06)))
    if cid == "dad":
        d.polygon([(fx - u * 0.45, ty), (fx, ty + u * 0.45), (fx + u * 0.45, ty)], fill=(235, 235, 225))
        for k in range(3):
            d.ellipse([fx - u * 0.06, ty + u * (0.7 + k * 0.4), fx + u * 0.06, ty + u * (0.82 + k * 0.4)], fill=(230, 230, 220))
    if cid == "teacher":
        d.rectangle([fx - u * 0.2, ty, fx + u * 0.2, ty + 2 * u], fill=(240, 240, 240))
    if opts.get("medal"):
        d.line([(fx - u * 0.4, ty), (fx, ty + u * 0.9)], fill=(200, 40, 40), width=int(u * 0.12) + 1)
        d.line([(fx + u * 0.4, ty), (fx, ty + u * 0.9)], fill=(200, 40, 40), width=int(u * 0.12) + 1)
        d.ellipse([fx - u * 0.3, ty + u * 0.8, fx + u * 0.3, ty + u * 1.4], fill=(250, 200, 40), outline=(200, 140, 20), width=3)
    if hug:
        box3d(d, fx + u * 0.2, ty + u * 0.4, u * 1.9, u * 0.8, c["shirt"], dep)
    else:
        box3d(d, fx + u, ty - arm_sw * 0.3, u, 2 * u, c["shirt"], dep, top=True)
        d.rectangle([fx + u, ty + 1.55 * u - arm_sw * 0.3, fx + 2 * u, ty + 2 * u - arm_sw * 0.3], fill=skin)
    if opts.get("bowl"):
        d.chord([fx + u * 0.9, ty + u * 1.3, fx + u * 2.4, ty + u * 2.2], 0, 180, fill=(250, 250, 250), outline=(120, 120, 120))
        d.ellipse([fx + u * 1.0, ty + u * 1.3, fx + u * 2.3, ty + u * 1.85], fill=(250, 250, 245))
    # 머리
    hw, hh = u * 1.45, u * 1.3
    hx, hy = fx - hw / 2, ty - hh
    if c.get("hood"):
        box3d(d, hx - u * 0.18, hy + hh * 0.25, hw + u * 0.36, hh * 0.85, mix(c["shirt"], 0.85), dep, side=False)
    box3d(d, hx, hy, hw, hh, skin, dep)
    draw_face(d, hx + hw / 2, hy + hh / 2, hw, hh, face, look, blink)
    # 머리카락/모자
    if c.get("cap"):
        cap = c["cap"]
        box3d(d, hx - u * 0.05, hy - u * 0.32, hw + u * 0.1, u * 0.5, cap, dep)
        bx = hx + hw * (0.55 if look >= 0 else -0.25)
        d.rectangle([bx, hy + u * 0.08, bx + hw * 0.7, hy + u * 0.2], fill=mix(cap, 0.8))
    else:
        box3d(d, hx - u * 0.06, hy - u * 0.22, hw + u * 0.12, u * 0.42, c["hair"], dep)
        d.rectangle([hx - u * 0.06, hy + u * 0.18, hx + hw * 0.35, hy + u * 0.34], fill=c["hair"])
        d.rectangle([hx - u * 0.06, hy + u * 0.18, hx + u * 0.12, hy + hh * 0.6], fill=c["hair"])
        d.rectangle([hx + hw - u * 0.06, hy + u * 0.18, hx + hw + u * 0.06, hy + hh * 0.5], fill=c["hair"])
    return im, fx, fy


# ======================================================================
# 자막
# ======================================================================
def parse_cap(cap):
    words = []
    hl = False
    buf = ""
    for ch in cap:
        if ch == "*":
            if buf:
                words.append((buf, hl))
                buf = ""
            hl = not hl
        else:
            buf += ch
    if buf:
        words.append((buf, hl))
    toks = []
    for s, h in words:
        parts = s.split(" ")
        for k, p in enumerate(parts):
            if p:
                toks.append([p, h, k > 0 or (toks and s.startswith(" ")) or not toks])
    # (word, highlight) 로 단순화: 공백 기준 토큰
    out = []
    for s, h in words:
        for k, p in enumerate(s.split(" ")):
            if p == "":
                continue
            glue = (k == 0 and out and not s.startswith(" ") and not out[-1][2])
            out.append([p, h, False, glue])
        if s.endswith(" ") and out:
            out[-1][2] = True
    # glue=True 이면 이전 토큰과 붙여서 표시
    merged = []
    for p, h, _, glue in out:
        if glue and merged:
            merged[-1].append((p, h))
        else:
            merged.append([(p, h)])
    return merged


def chunk_caption(cap, maxlen=12):
    words = parse_cap(cap)
    chunks, cur, ln = [], [], 0
    for w in words:
        l = sum(len(p) for p, _ in w)
        if cur and ln + l > maxlen:
            chunks.append(cur)
            cur, ln = [], 0
        cur.append(w)
        ln += l + 1
    if cur:
        chunks.append(cur)
    return chunks


@lru_cache(maxsize=256)
def caption_img(key, size=96):
    chunk = json.loads(key)
    f = F("cap", size)
    pieces = []
    for wi, w in enumerate(chunk):
        for p, h in w:
            pieces.append((p, h))
        if wi < len(chunk) - 1:
            pieces.append((" ", False))
    total = sum(f.getlength(p) for p, _ in pieces)
    pad = 30
    im = Image.new("RGBA", (int(total + pad * 2), size + pad * 2 + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x = pad
    for p, h in pieces:
        col = (255, 230, 40) if h else (255, 255, 255)
        d.text((x, pad), p, font=f, fill=col, stroke_width=10, stroke_fill=(0, 0, 0))
        x += f.getlength(p)
    return im


@lru_cache(maxsize=1)
def title_img():
    im = Image.new("RGBA", (W, 330), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([60, 40, W - 60, 300], radius=40, fill=(0, 0, 0, 120))
    d.text((W / 2, 112), TITLE[0], font=F("title", 92), fill=(255, 255, 255), anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))
    d.text((W / 2, 225), TITLE[1], font=F("title", 100), fill=(255, 220, 40), anchor="mm", stroke_width=9, stroke_fill=(0, 0, 0))
    return im


SPK_NAME = {"dad": ("아빠", (96, 128, 72)), "me": ("나", (52, 120, 220)), "friend": ("친구", (220, 60, 60))}


# ======================================================================
# 장면 상태
# ======================================================================
def resolve_shots():
    shots = []
    prev = None
    for ln in LINES:
        s = ln.get("shot", prev)
        shots.append(s)
        prev = s
    return shots


def actor_height(seg, a, t_local):
    h = a["h"]
    for fx in LINES[seg["i"]].get("fx", []):
        if fx["kind"] in ("shrink", "grow") and fx["actor"] == a["id"]:
            t0 = fx["at"] * seg["dur"]
            k = ease((t_local - t0) / 0.5)
            h += (-fx["d"] if fx["kind"] == "shrink" else fx["d"]) * k * 2.2  # 화면상 과장
        if fx["kind"] == "morph":
            span = seg["end"] - seg["start"]
            k = ease(t_local / span)
            if fx["a"] == a["id"]:
                h = h + (fx["a_to"] - h) * k
            if fx["b"] == a["id"]:
                h = h + (fx["b_to"] - h) * k
    return h


def draw_heart(d, x, y, s, col=(240, 70, 90)):
    d.ellipse([x - s, y - s * 0.6, x, y + s * 0.4], fill=col)
    d.ellipse([x, y - s * 0.6, x + s, y + s * 0.4], fill=col)
    d.polygon([(x - s * 0.95, y), (x + s * 0.95, y), (x, y + s * 1.1)], fill=col)


def render_frame(t, segs, shots):
    # 현재 세그먼트
    si = 0
    for k, s in enumerate(segs):
        if t >= (s["start"] if k else 0):
            si = k
    seg = segs[si]
    ln = LINES[si]
    shot = shots[si]
    tl = t - seg["start"]
    span = seg["end"] - seg["start"]
    prog = max(0.0, min(1.0, tl / span))
    bg = shot["bg"]

    if bg == "notebook":
        frame = render_notebook(shot, seg, tl).convert("RGB")
        z0, z1 = 1.0, 1.05
        focus = 0.5
    else:
        extra = shot.get("board", "") + ("door" if shot.get("door") else "") + ("desk" if shot.get("desk") else "")
        frame = background(bg, extra).copy()
        d = ImageDraw.Draw(frame)
        if bg == "hospital":
            pass
        # 배우
        heads = {}
        hug_k = 0.0
        for fx in ln.get("fx", []):
            if fx["kind"] == "hug":
                hug_k = ease((tl - fx["at"] * seg["dur"]) / 0.7)
        for a in shot.get("actors", []):
            h = actor_height(seg, a, tl)
            hpx = h * PX
            face = a.get("face", "neutral")
            for fx in ln.get("fx", []):
                if fx["kind"] == "face" and fx["actor"] == a["id"] and tl > fx["at"] * seg["dur"]:
                    face = fx["face"]
            walk = a.get("walk")
            x = a["x"] * W
            ph = None
            if walk is not None:
                x += walk * 160 * prog
                ph = t * 9
            if hug_k and a["id"] in ("me", "dad"):
                x += (1 if a["id"] == "me" else -1) * 12 * hug_k
            blink = ((t + a["x"] * 3.1) % 3.7) < 0.12
            opts = {k: a.get(k) for k in ("medal", "bowl", "newshoes", "oldshoes")}
            if hug_k > 0.5:
                opts["hug"] = 1
            look = a.get("look", 0)
            cim, fxp, fyp = render_char(a["id"], hpx, face, look, ph, blink, opts)
            if look < 0 and not opts.get("hug"):
                pass
            base_y = GY
            if a.get("stool"):
                box3d(d, x - 70, GY - 150, 140, 150, (150, 100, 60), 14)
                base_y = GY - 150
            if a.get("lying"):
                cim = cim.rotate(-90, expand=True)
                frame.paste(cim, (int(x - cim.width / 2), int(GY - 250 - cim.height * 0.8)), cim)
                heads[a["id"]] = (x - cim.width * 0.45, GY - 330)
                continue
            # 그림자
            d.ellipse([x - hpx * 0.22, base_y - 10, x + hpx * 0.22, base_y + 12], fill=mix(frame.getpixel((int(min(W - 1, max(0, x))), min(H - 1, base_y + 30))), 0.75))
            frame.paste(cim, (int(x - fxp), int(base_y - fyp)), cim)
            heads[a["id"]] = (x, base_y - hpx - 10)
            if a.get("id") == "me" and any(f["kind"] == "halfglow" for f in ln.get("fx", [])):
                halfglow(frame, x, base_y, hpx, tl)
        if shot.get("table"):
            box3d(d, 400, GY - 190, 280, 34, (160, 105, 60), 18)
            d.rectangle([420, GY - 156, 440, GY], fill=(130, 85, 50))
            d.rectangle([640, GY - 156, 660, GY], fill=(130, 85, 50))
            d.chord([470, GY - 235, 560, GY - 185], 0, 180, fill=(250, 250, 250))
            d.chord([580, GY - 235, 650, GY - 190], 0, 180, fill=(250, 250, 250))
        # 효과
        for fx in ln.get("fx", []):
            k = fx["kind"]
            if k in ("shrink", "grow") and fx["actor"] in heads:
                t0 = fx["at"] * seg["dur"]
                q = (tl - t0) / 1.4
                if 0 <= q <= 1:
                    hx, hy = heads[fx["actor"]]
                    txt = "-1cm" if k == "shrink" else "+1cm"
                    col = (255, 70, 70) if k == "shrink" else (60, 230, 120)
                    a_ = int(255 * (1 - max(0, q - 0.6) / 0.4))
                    lay = Image.new("RGBA", (300, 160), (0, 0, 0, 0))
                    ld = ImageDraw.Draw(lay)
                    ld.text((150, 80), txt, font=F("title", 96), fill=col + (a_,), anchor="mm", stroke_width=7, stroke_fill=(0, 0, 0, a_))
                    sc = 0.6 + 0.4 * ease(q * 4)
                    lay = lay.resize((int(300 * sc), int(160 * sc)))
                    frame.paste(lay, (int(hx - lay.width / 2), int(hy - 90 - q * 120 - lay.height / 2)), lay)
                    r = random.Random(int(t0 * 100))
                    for _ in range(10):
                        ang = r.uniform(0, 6.28)
                        rr = 40 + q * 160 * r.uniform(0.6, 1.2)
                        px, py = hx + math.cos(ang) * rr, hy + 40 + math.sin(ang) * rr
                        s_ = 10 * (1 - q)
                        d.polygon([(px, py - s_), (px + s_ * 0.4, py), (px, py + s_), (px - s_ * 0.4, py)], fill=(255, 240, 150))
            if k == "bubble" and fx["actor"] in heads:
                q = ease(tl / 0.25)
                hx, hy = heads[fx["actor"]]
                f = F("ui", 54)
                tw = f.getlength(fx["text"])
                bw, bh = (tw + 60) * q, 100 * q
                if q > 0.05:
                    bx, by = hx - 30, hy - 150
                    bx = min(max(bx, 20), W - bw - 20)
                    d.rounded_rectangle([bx, by, bx + bw, by + bh], radius=30, fill=(255, 255, 255), outline=(0, 0, 0), width=5)
                    d.polygon([(hx - 10, by + bh - 3), (hx + 30, by + bh - 3), (hx, by + bh + 40 * q)], fill=(255, 255, 255))
                    if q > 0.9:
                        d.text((bx + bw / 2, by + bh / 2), fx["text"], font=f, fill=(20, 20, 20), anchor="mm")
            if k == "item":
                q = ease((tl - fx["at"] * seg["dur"]) / 0.4)
                if q > 0:
                    cx, cy = 800, GY - 380 - 30 * q
                    s = 150 * q
                    d.ellipse([cx - s * 1.3, cy - s * 1.3, cx + s * 1.3, cy + s * 1.3], fill=(255, 240, 170))
                    box3d(d, cx - s * 0.7, cy - s * 0.9, s * 1.4, s * 1.8, (120, 70, 40), 10)
                    d.rectangle([cx - s * 0.55, cy - s * 0.75, cx + s * 0.55, cy - s * 0.3], fill=(240, 225, 190))
            if k == "hug" and hug_k > 0:
                for j in range(6):
                    q = ((tl - fx["at"] * seg["dur"]) * 0.6 + j / 6) % 1
                    hx = W * 0.51 + math.sin(j * 2.1) * 140
                    draw_heart(d, hx, GY - 480 - q * 500, 26 * (1 - q * 0.5))
            if k == "ruler":
                hx = heads.get("me", (W / 2, GY - 420))[1]
                q = ease(tl / 0.8)
                d.line([(W * 0.3, hx + 8), (W * 0.3 + W * 0.4 * q, hx + 8)], fill=(255, 255, 255), width=6)
                if q > 0.9:
                    d.text((W / 2, hx - 50), "같은 키", font=F("title", 64), fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0))
                for j in range(5):
                    qq = (tl * 0.5 + j / 5) % 1
                    draw_heart(d, W * 0.51 + math.sin(j * 1.7) * 160, GY - 520 - qq * 480, 22 * (1 - qq * 0.5))
        z0, z1 = shot.get("zoom", (1.0, 1.05))
        focus = shot.get("focus", 0.5)

    # 카메라
    z = z0 + (z1 - z0) * ease(prog)
    cw, ch = W / z, H / z
    cx = min(max(focus * W, cw / 2), W - cw / 2)
    cy = min(max(GY - 330 if bg != "notebook" else H / 2, ch / 2), H - ch / 2)
    if shot.get("shake") and tl < 0.6:
        cx += math.sin(t * 90) * 10 * (1 - tl / 0.6)
        cy += math.cos(t * 77) * 8 * (1 - tl / 0.6)
    frame = frame.crop((int(cx - cw / 2), int(cy - ch / 2), int(cx + cw / 2), int(cy + ch / 2))).resize((W, H), Image.BILINEAR)

    # 색감
    if shot.get("warm"):
        arr = np.asarray(frame).astype(np.float32)
        g = arr.mean(axis=2, keepdims=True)
        arr = arr * 0.55 + g * 0.45
        arr *= np.array([1.08, 0.97, 0.82])
        frame = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    dark = shot.get("dark", 0)
    frame = vignette(frame, dark)

    # 장면 전환 페이드
    if si > 0 and segs[si - 1] and shots[si - 1]["bg"] != bg and tl < 0.18:
        frame = Image.blend(Image.new("RGB", (W, H), (255, 255, 255)), frame, ease(tl / 0.18))
    if t < 0.3:
        frame = Image.blend(Image.new("RGB", (W, H), (0, 0, 0)), frame, ease(t / 0.3))

    # 타이틀
    tim = title_img()
    frame.paste(tim, (0, 90), tim)

    # 자막
    chunks = chunk_caption(ln["cap"])
    lens = [sum(len(p) for w in c for p, _ in w) + 2 for c in chunks]
    tot = sum(lens)
    acc = 0
    ci = len(chunks) - 1
    for k, L in enumerate(lens):
        acc += L
        if tl < seg["dur"] * acc / tot:
            ci = k
            break
    cstart = seg["dur"] * (acc - lens[ci]) / tot
    cim = caption_img(json.dumps(chunks[ci], ensure_ascii=False))
    pop = 0.85 + 0.15 * ease((tl - cstart) / 0.12)
    if pop < 0.999:
        cim = cim.resize((int(cim.width * pop), int(cim.height * pop)))
    if cim.width > W - 40:
        r = (W - 40) / cim.width
        cim = cim.resize((int(cim.width * r), int(cim.height * r)))
    cyy = 1440
    frame.paste(cim, (int(W / 2 - cim.width / 2), int(cyy - cim.height / 2)), cim)
    if ln["spk"] in SPK_NAME:
        name, col = SPK_NAME[ln["spk"]]
        d = ImageDraw.Draw(frame)
        f = F("ui", 50)
        tw = f.getlength(name)
        d.rounded_rectangle([W / 2 - tw / 2 - 26, cyy - 150, W / 2 + tw / 2 + 26, cyy - 80], radius=22, fill=col, outline=(0, 0, 0), width=4)
        d.text((W / 2, cyy - 115), name, font=f, fill=(255, 255, 255), anchor="mm")

    # 엔딩
    total = segs[-1]["end"]
    if t > total - 1.6:
        q = ease((t - (total - 1.6)) / 1.2)
        frame = Image.blend(frame, Image.new("RGB", (W, H), (0, 0, 0)), q * 0.75)
        if q > 0.2:
            d = ImageDraw.Draw(frame)
            d.text((W / 2, H / 2 + 60), "다음 세상 이야기도 기대해 줘!", font=F("title", 70), fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0))
    return frame


@lru_cache(maxsize=8)
def _vig(dark):
    y, x = np.mgrid[0:H, 0:W]
    r = np.sqrt(((x - W / 2) / (W * 0.75)) ** 2 + ((y - H / 2) / (H * 0.7)) ** 2)
    m = 1 - np.clip(r - 0.35, 0, 1) * (0.55 + dark)
    m = m * (1 - dark * 0.6)
    return np.clip(m, 0, 1)[:, :, None].astype(np.float32)


def vignette(frame, dark):
    arr = np.asarray(frame).astype(np.float32) * _vig(round(dark, 2))
    return Image.fromarray(arr.astype(np.uint8))


def halfglow(frame, x, base_y, hpx, tl):
    q = ease((tl - 0.6) / 0.8)
    if q <= 0:
        return
    top = base_y - hpx
    mid = base_y - hpx * 0.5
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rectangle([x - hpx * 0.45, top - 10, x + hpx * 0.45, mid], fill=(255, 210, 80, int(110 * q)))
    d.line([(x + hpx * 0.5, top), (x + hpx * 0.58, top), (x + hpx * 0.58, mid), (x + hpx * 0.5, mid)], fill=(255, 230, 120, int(255 * q)), width=6)
    d.text((x + hpx * 0.62, (top + mid) / 2 - 30), "아빠의", font=F("title", 60), fill=(255, 230, 120, int(255 * q)), anchor="lm", stroke_width=5, stroke_fill=(0, 0, 0, int(255 * q)))
    d.text((x + hpx * 0.62, (top + mid) / 2 + 40), "거짓말", font=F("title", 60), fill=(255, 230, 120, int(255 * q)), anchor="lm", stroke_width=5, stroke_fill=(0, 0, 0, int(255 * q)))
    frame.paste(lay, (0, 0), lay)


def render_notebook(shot, seg, tl):
    im = background("notebook").copy()
    d = ImageDraw.Draw(im)
    lines = shot.get("page", [])
    if shot.get("last"):
        f = F("pen", 104)
        full = "\n".join(lines)
        n = len(full)
        show = n if not shot.get("reveal") else int(n * min(1, tl / max(0.5, seg["dur"] * 0.9)))
        txt = full[:show]
        for k, l in enumerate(txt.split("\n")):
            d.text((540, 700 + k * 170), l, font=f, fill=(40, 50, 110), anchor="mm")
        if not lines:
            d.text((540, 860), "마지막 장", font=F("pen", 90), fill=(150, 150, 160), anchor="mm")
        return im
    f = F("pen", 76)
    n = len(lines)
    if shot.get("reveal") == 1.0:
        vis = min(n, int(tl / max(0.3, seg["dur"] * 0.7 / max(1, n))) + 1)
    else:
        vis = n
    for k in range(vis):
        y = 455 + k * 110
        if shot.get("hl") == k:
            q = ease(tl / 0.5)
            tw = f.getlength(lines[k])
            d.rectangle([230, y - 8, 230 + (tw + 10) * q, y + 62], fill=(255, 235, 90))
        d.text((235, y), lines[k], font=f, fill=(40, 50, 110))
    return im


# ======================================================================
# 오디오 믹스
# ======================================================================
def build_audio(segs, meta, total, out_wav):
    SR = audio.SR
    n = int(total * SR) + SR
    voice = np.zeros(n)
    duck = np.ones(n)
    for s, m in zip(segs, meta):
        x, sr = sf.read(m["file"], dtype="float32")
        if sr != SR:
            idx = np.linspace(0, len(x) - 1, int(len(x) * SR / sr))
            x = np.interp(idx, np.arange(len(x)), x)
        audio.add(voice, x * 0.95, s["start"])
        i0, i1 = int((s["start"] - 0.15) * SR), int((s["speech_end"] + 0.2) * SR)
        duck[max(0, i0):i1] = 0.42
    duck = np.convolve(duck, np.ones(int(0.15 * SR)) / int(0.15 * SR), "same")
    # 섹션
    def start_of(idx):
        return segs[idx]["start"] - 0.3
    sections = [(0.0, "intro"), (start_of(2), "light"), (start_of(19), "soft"),
                (start_of(36), "climax"), (start_of(41), "outro")]
    bgm = audio.music(total + 0.5, sections)
    bgm = np.pad(bgm, (0, max(0, n - len(bgm))))[:n]
    fx = np.zeros(n)
    for i, (s, ln) in enumerate(zip(segs, LINES)):
        if i > 0 and (LINES[i].get("shot") or {}).get("bg") != (LINES[i - 1].get("shot") or {}).get("bg") and LINES[i].get("shot"):
            audio.add(fx, audio.sfx("whoosh"), s["start"] - 0.2, 0.5)
            if LINES[i]["shot"]["bg"] == "notebook":
                audio.add(fx, audio.sfx("page"), s["start"], 0.7)
        for f in ln.get("fx", []):
            if f["kind"] in ("shrink", "grow"):
                audio.add(fx, audio.sfx(f["kind"]), s["start"] + f["at"] * s["dur"], 0.55)
                audio.add(fx, audio.sfx("sparkle"), s["start"] + f["at"] * s["dur"] + 0.1, 0.5)
            if f["kind"] == "bubble":
                audio.add(fx, audio.sfx("pop"), s["start"], 0.6)
            if f["kind"] == "item":
                audio.add(fx, audio.sfx("sparkle"), s["start"] + f["at"] * s["dur"], 0.6)
            if f["kind"] in ("hug", "ruler"):
                audio.add(fx, audio.sfx("heart"), s["start"] + f.get("at", 0.1) * s["dur"], 0.5)
        if (ln.get("shot") or {}).get("shake"):
            audio.add(fx, audio.sfx("impact"), s["start"], 0.6)
    mixd = voice + bgm * 0.2 * duck + fx * 0.8
    mixd = mixd[: int(total * SR)]
    peak = np.abs(mixd).max()
    mixd = mixd / peak * 0.95 if peak > 0.95 else mixd
    sf.write(out_wav, np.stack([mixd, mixd], 1).astype(np.float32), SR)


# ======================================================================
def _render_range(args):
    a, b, path, segs, shots = args
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", path]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for fi in range(a, b):
        fr = render_frame(fi / FPS, segs, shots)
        p.stdin.write(fr.tobytes())
    p.stdin.close()
    p.wait()
    return path


def main():
    voice_dir, font_dir, out = sys.argv[1], sys.argv[2], sys.argv[3]
    target = float(sys.argv[4]) if len(sys.argv) > 4 else 165.0
    global FONT_DIR
    FONT_DIR = font_dir
    meta = json.load(open(os.path.join(voice_dir, "meta.json")))
    segs, total = build_timeline(meta, target)
    shots = resolve_shots()
    work = os.path.dirname(os.path.abspath(out))
    if "--stills" in sys.argv:
        for s in segs:
            t = (s["start"] + s["speech_end"]) / 2
            render_frame(t, segs, shots).resize((540, 960)).save(os.path.join(work, f"still_{s['i']:02d}.jpg"), quality=85)
        print("stills done", total)
        return
    nfr = int(total * FPS)
    wav = os.path.join(work, "mix.wav")
    build_audio(segs, meta, total, wav)
    print("audio ok", round(total, 2), flush=True)
    nproc = 4
    step = math.ceil(nfr / nproc)
    jobs = [(k * step, min(nfr, (k + 1) * step), os.path.join(work, f"part{k}.mp4"), segs, shots) for k in range(nproc)]
    with Pool(nproc) as pool:
        parts = pool.map(_render_range, jobs)
    lst = os.path.join(work, "parts.txt")
    open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav,
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    print("done", out, round(total, 2))


if __name__ == "__main__":
    main()
