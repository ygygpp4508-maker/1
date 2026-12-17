# -*- coding: utf-8 -*-
"""Final pass for the town-story-engine clip: full-frame 9:16 1080x1920, Korean subtitles, notebook pages, "+1cm".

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

from story import PAGES

W, H, FPS = 1080, 1920, 24
BAND = 0                           # no title band (user: subtitles only, full 9:16 picture)
SUB_Y = int(H * 0.72)              # subtitle centre
GREEN = (120, 255, 90)

# notebook pages shown over these lines (line index -> page text lines)
NOTE = {
    20: ["3월 2일  꽃병 안 깼어", "5월 9일  숙제 다 했어", "8월 21일  아빠는 배 안 고파", "..."],
    21: ["3월 2일", "꽃병 안 깼어", "(우리 아들)  +1cm"],
    23: ["5월 9일", "숙제 다 했어", "(우리 아들)  +1cm"],
    25: ["8월 21일  아빠는 배 안 고파  +1cm", "11월 3일  엄마는 멀리 여행 갔어  +1cm",
         "12월 1일  아빠 그날 바빠  +1cm"],
    27: ["아이가 열세 살이 되기 전까지,", "아이의 거짓말은", "부모의 코가 대신 자란다."],
}
# "+1cm" pops: line index -> fraction of the line where the nose grows
PLUS = {0: 0.72, 14: 0.55, 22: 0.75, 24: 0.75, 31: 0.85, 37: 0.8}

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


def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def page(lines, t_in, alpha):
    """A paper notebook card."""
    cw, ch = 860, 120 + 110 * len(lines)
    im = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, cw - 1, ch - 1), 28, fill=(252, 246, 226, 255), outline=(120, 90, 50, 255), width=6)
    for y in range(90, ch - 20, 110):
        d.line((40, y + 52, cw - 40, y + 52), fill=(170, 200, 230, 255), width=3)
    d.line((90, 10, 90, ch - 10), fill=(230, 120, 120, 255), width=3)
    f = font("NanumPenScript-Regular.ttf", 84)
    for k, ln in enumerate(lines):
        col = (200, 40, 40, 255) if "+1" in ln else (40, 40, 60, 255)
        d.text((120, 70 + 110 * k), ln, font=f, fill=col)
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
            im.alpha_composite(pg, ((W - pg.width) // 2, int(BAND + 300)))
    # +1cm
    for s in ctx["subs"]:
        if s["i"] in PLUS:
            tp = s["t0"] + (s["t1"] - s["t0"]) * PLUS[s["i"]]
            if tp <= t <= tp + 1.3:
                k = (t - tp) / 1.3
                size = int(110 + 40 * ease(k * 4) - 20 * k) // 4 * 4
                y = int(H * 0.47 - 120 * k)
                stroke_text(im, (W // 2 + 180, y), "+1cm", size, (255, 80, 80), 10)
    # subtitles
    for t0, t1, txt, _ in ctx["ev"]:
        if t0 <= t < t1:
            pop = ease((t - t0) / 0.12)
            size = 92 if pop >= 1 else int(92 * (0.9 + 0.1 * pop)) // 2 * 2
            stroke_text(im, (W // 2, SUB_Y), txt, size, (255, 255, 255), 10)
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
           "-i", "-", "-i", audio, "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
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
