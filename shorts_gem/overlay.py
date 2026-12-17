# -*- coding: utf-8 -*-
"""Final pass for the town-story-engine clip: full-frame 9:16 1080x1920, Korean subtitles (key words in colour),
the receipt card.

usage: python overlay.py <clip_dir> <fonts_dir> <out.mp4> [jobs]
reads  <clip>/frames/NNNN.png (graded engine frames, no engine captions), <clip>/subs.json,
       <clip>/audio/final_audio.wav
"""
import json
import os
import subprocess
import sys
from multiprocessing import Pool

from functools import lru_cache

from PIL import Image, ImageChops, ImageDraw, ImageFont


W, H, FPS = 1080, 1920, 24
BAND = 0                           # no title band (user: subtitles only, full 9:16 picture)
SUB_Y = int(H * 0.72)              # subtitle centre
GREEN = (120, 255, 90)

# receipt card over these lines (line index -> lines)
NOTE = {
    19: ["영수증", "아이 심장약 (한 달 치)", "..."],
    20: ["영수증", "아이 심장약 (한 달 치)", "= 보석 30개"],
}
# key words drawn in colour (reference shorts: one or two words per line pop out)
KEY = {"보석": (110, 200, 255), "눈물": (110, 200, 255), "눈물이": (110, 200, 255), "보석이": (110, 200, 255),
       "보석으로": (110, 200, 255), "가난했습니다": (255, 215, 70), "0원": (255, 215, 70), "심장약": (255, 110, 110),
       "비타민이": (255, 110, 110), "무지개색으로": None, "기쁨의": (255, 215, 70), "엄마를": (255, 215, 70),
       "약값을": (255, 110, 110), "몰래": (255, 215, 70), "부자가": (255, 215, 70), "30개": (110, 200, 255)}
# price badges (like a stat badge over a head): line -> [(from, to | None, text, panel colour)] as line fractions
BADGE = {
    0: [(0.68, None, "10,000원", (29, 78, 216))],
    1: [(0.3, 0.62, "50,000원", (29, 78, 216)), (0.62, None, "1,000,000원", (185, 28, 28))],
    2: [(0.78, None, "100,000,000원", (180, 83, 9))],
    3: [(0.55, None, "0원", (75, 85, 99))],
    30: [(0.35, None, "측정 불가", None)],
}
RAINBOW = [(255, 90, 90), (255, 179, 64), (255, 244, 90), (90, 255, 122), (79, 195, 255), (160, 120, 255)]

ctx = {}


def font(name, size):
    return ImageFont.truetype(os.path.join(ctx["fonts"], name), size)


def chunks(text, maxc=13):
    """Split a caption into short chunks (one line each) at word boundaries, keeping quotes with their words."""
    out, cur = [], ""
    text = text.replace('"', "").replace("\u201c", "").replace("\u201d", "")
    for w in text.split():
        if cur and len(cur) + 1 + len(w) > maxc:
            out.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur:
        out.append(cur)
    # never leave a 1-3 char orphan at the end
    if len(out) > 1 and len(out[-1]) <= 3:
        last = out.pop()
        out[-1] += " " + last
    return out


def timeline(subs):
    ev = []
    for s in subs:
        cs = chunks(s["text"])
        tot = sum(len(c) for c in cs)
        t = s["t0"]
        for k, c in enumerate(cs):
            d = (s["t1"] - s["t0"]) * len(c) / tot
            end = t + d if k < len(cs) - 1 else s["t1"] + 0.35
            ev.append((t, end, c, s["i"]))
            t += d
    # an end never runs into the next start
    for k in range(len(ev) - 1):
        if ev[k][1] > ev[k + 1][0]:
            ev[k] = (ev[k][0], ev[k + 1][0], ev[k][2], ev[k][3])
    return ev


@lru_cache(maxsize=256)
def outlined(text, size, fill, sw):
    """Text with a SOLID round black outline: the glyph mask stamped around a disc of radius sw (no gaps at
    joins, unlike PIL's stroke), plus a soft drop shadow. -> RGBA image."""
    f = font("BlackHanSans-Regular.ttf", size)
    l, t, r, b = f.getbbox(text)
    _, t0, _, b0 = f.getbbox("한글Agy,")         # same vertical box for every piece (coloured words line up)
    t, b = min(t, t0), max(b, b0)
    pad = sw + 12
    w, h = r - l + 2 * pad, b - t + 2 * pad
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).text((pad - l, pad - t), text, font=f, fill=255)
    o = m.copy()
    import math
    for k in range(48):
        for rr in (sw, sw * 0.66, sw * 0.33):
            dx, dy = int(round(rr * math.cos(k * math.pi / 24))), int(round(rr * math.sin(k * math.pi / 24)))
            o = ImageChops.lighter(o, ImageChops.offset(m, dx, dy))
    sh = ImageChops.offset(o, 0, 6).point(lambda v: v * 0.45)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    im.paste((0, 0, 0, 255), (0, 0), sh.point(lambda v: int(v)))
    im.paste((0, 0, 0, 255), (0, 0), o)
    im.paste(fill + (255,), (0, 0), m)
    return im


def stroke_text(base, xy, text, size, fill, sw):
    im = outlined(text, size, tuple(fill), sw)
    base.alpha_composite(im, (int(xy[0] - im.width / 2), int(xy[1] - im.height / 2)))


def sub_line(base, text, size):
    """One subtitle line; key words in colour (KEY), rainbow letters for the rainbow word."""
    pieces = []
    for k, w in enumerate(text.split()):
        core = w.strip(".,!?")
        col = KEY.get(core, KEY.get(w, (255, 255, 255))) if (core in KEY or w in KEY) else (255, 255, 255)
        if core in KEY and KEY[core] is None:
            for j, ch in enumerate(w):
                pieces.append(outlined(ch, size, RAINBOW[j % len(RAINBOW)], 10))
        else:
            pieces.append(outlined(w, size, tuple(col), 10))
        if k < len(text.split()) - 1:
            pieces.append(None)
    pad = 22                    # outlined() pads each piece; overlap the pads
    sp = int(size * 0.28)
    widths = [(p.width - 2 * pad) if p else sp for p in pieces]
    x = W // 2 - sum(widths) // 2
    for p, w in zip(pieces, widths):
        if p:
            base.alpha_composite(p, (int(x - pad), int(SUB_Y - p.height / 2)))
        x += w


@lru_cache(maxsize=32)
def badge_img(text, panel):
    f = font("BlackHanSans-Regular.ttf", 96)
    l, t, r, b = f.getbbox(text)
    gw = 70                                         # gem icon
    w, h = (r - l) + gw + 110, 150
    im = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((14, 18, w + 14, h + 18), 26, fill=(0, 0, 0, 110))           # soft shadow
    d.rounded_rectangle((4, 4, w + 4, h + 4), 26, fill=(255, 255, 255, 255))
    if panel is None:                                                                # rainbow panel
        inner = Image.new("RGBA", (w - 12, h - 12))
        di = ImageDraw.Draw(inner)
        for x in range(w - 12):
            u = x / (w - 12) * (len(RAINBOW) - 1)
            a, k = RAINBOW[int(u)], RAINBOW[min(len(RAINBOW) - 1, int(u) + 1)]
            fr = u - int(u)
            di.line((x, 0, x, h), fill=tuple(int(a[c] + (k[c] - a[c]) * fr) for c in range(3)) + (255,))
        m = Image.new("L", inner.size, 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, inner.width - 1, inner.height - 1), 20, fill=255)
        im.paste(inner, (10, 10), m)
    else:
        d.rounded_rectangle((10, 10, w - 2, h - 2), 20, fill=panel + (255,))
    cx, cy = 10 + 20 + gw // 2, 4 + h // 2                                          # gem icon
    gem = [(cx - 28, cy - 12), (cx - 14, cy - 30), (cx + 14, cy - 30), (cx + 28, cy - 12), (cx, cy + 30)]
    d.polygon(gem, fill=(140, 215, 255, 255), outline=(255, 255, 255, 255), width=4)
    d.line((cx - 28, cy - 12, cx + 28, cy - 12), fill=(255, 255, 255, 255), width=3)
    txt = outlined(text, 96, (255, 255, 255), 7)
    im.alpha_composite(txt, (int(10 + gw + 40 - 19), int(4 + h / 2 - txt.height / 2)))
    return im


def draw_badges(im, t):
    for s in ctx["subs"]:
        for (a, z, text, panel) in BADGE.get(s["i"], []):
            d = s["t1"] - s["t0"]
            ta = s["t0"] + d * a
            tz = s["t0"] + d * z if z is not None else s["t1"] + 0.6
            if not (ta <= t < tz):
                continue
            u = (t - ta) / 0.18
            sc = 0.3 + 0.9 * ease(u) if u < 1 else 1.2 - 0.2 * ease((t - ta - 0.18) / 0.12)
            bob = 6 * __import__("math").sin((t - ta) * 3.0)
            b = badge_img(text, panel)
            b = b.resize((max(1, int(b.width * sc)), max(1, int(b.height * sc))), Image.LANCZOS)
            im.alpha_composite(b, (int(W / 2 - b.width / 2), int(H * 0.15 - b.height / 2 + bob)))


def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def page(lines, t_in, alpha):
    """A paper receipt card."""
    cw, ch = 820, 140 + 120 * len(lines)
    im = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, cw - 1, ch - 1), 18, fill=(250, 250, 246, 255), outline=(90, 90, 90, 255), width=5)
    for x in range(0, cw, 40):                     # torn zig-zag bottom edge
        d.polygon([(x, ch - 1), (x + 20, ch - 22), (x + 40, ch - 1)], fill=(0, 0, 0, 0))
    for k, ln in enumerate(lines):
        if k == 0:
            f = font("BlackHanSans-Regular.ttf", 76)
            col = (40, 40, 50, 255)
        else:
            f = font("NanumPenScript-Regular.ttf", 92)
            col = (200, 40, 40, 255) if "보석" in ln else (40, 40, 60, 255)
        w_ = d.textlength(ln, font=f)
        d.text(((cw - w_) / 2, 50 + 120 * k), ln, font=f, fill=col)
        if k == 0:
            for xx in range(60, cw - 60, 24):
                d.line((xx, 150, xx + 12, 150), fill=(120, 120, 120, 255), width=3)
    if alpha < 1:
        im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
    return im


def frame(n):
    t = (n - 1) / FPS
    src = os.path.join(ctx["clip"], "frames", "%04d.png" % n)
    im = Image.open(src).convert("RGB").resize((W, H), Image.LANCZOS).convert("RGBA")
    line = None
    for s in ctx["subs"]:
        if s["t0"] - 0.25 <= t <= s["t1"] + 0.6:
            line = s
    # notebook page
    if line and line["i"] in NOTE:
        p = (t - line["t0"] + 0.25) / 0.35
        out = (line["t1"] + 0.6 - t) / 0.25
        a = max(0.0, min(1.0, p, out))
        if a > 0:
            pg = page(NOTE[line["i"]], 0, a)
            s = 0.85 + 0.15 * ease(p)
            pg = pg.resize((int(pg.width * s), int(pg.height * s)), Image.LANCZOS)
            im.alpha_composite(pg, ((W - pg.width) // 2, int(BAND + 150)))
    draw_badges(im, t)
    # subtitles
    for t0, t1, txt, _ in ctx["ev"]:
        if t0 <= t < t1:
            pop = ease((t - t0) / 0.12)
            size = 92 if pop >= 1 else int(92 * (0.9 + 0.1 * pop)) // 2 * 2
            sub_line(im, txt, size)
            break
    return im.convert("RGB").tobytes()


def init(clip, fonts, title, subs):
    ctx.update(clip=clip, fonts=fonts, title=title, subs=subs, ev=timeline(subs))


def main():
    clip, fonts, out = sys.argv[1], sys.argv[2], sys.argv[3]
    jobs = int(sys.argv[4]) if len(sys.argv) > 4 else 4
    meta = json.load(open(os.path.join(clip, "subs.json"), encoding="utf8"))
    n = len([f for f in os.listdir(os.path.join(clip, "frames")) if f.endswith(".png")])
    audio = os.path.join(clip, "audio", "final_audio.wav")
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", str(FPS),
           "-i", "-", "-i", audio, "-vf", "hqdn3d=0:0:3:3,unsharp=5:5:0.35:5:5:0", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-shortest",
           "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(jobs, initializer=init, initargs=(clip, fonts, meta["title"], meta["subs"])) as pool:
        for k, buf in enumerate(pool.imap(frame, range(1, n + 1), chunksize=8)):
            p.stdin.write(buf)
            if k % 480 == 0:
                print("frame", k, "/", n, flush=True)
    p.stdin.close()
    p.wait()
    print("done ->", out)


if __name__ == "__main__":
    main()
