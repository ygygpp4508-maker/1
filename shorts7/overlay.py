# -*- coding: utf-8 -*-
"""Final pass (7편): full-frame 9:16 1080x1920, 아래 큰 자막 + 위 작은 문장 자막.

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
SUB_SW = 6                         # subtitle outline width (px at 1080 wide): thin, even, no shadow
GREEN = (120, 255, 90)
NOTE = {}                          # (이번 영상엔 수첩 카드 없음)
PLUS = {}

ctx = {}


def font(name, size):
    return ImageFont.truetype(os.path.join(ctx["fonts"], name), size)


def chunks(text, maxc=13):
    """Split a caption into short chunks (one line each) at word boundaries, keeping quotes with their words."""
    out, cur = [], ""
    text = text.replace('"', "").replace("\u201c", "").replace("\u201d", "").replace("\u2026", "...")  # 폰트에 … 글자가 없어 빈칸으로 나옴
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
    """Text with a clean, even, round black outline and NO drop shadow.
    Drawn at 4x and dilated with a true disc (cv2 ellipse kernel), then downsampled with LANCZOS, so the
    outline edge is smooth and anti-aliased (no lumpy/stair-stepped rim, no blob filling the gaps between
    letters, no smeared shadow under the text). sw = outline width in px at final size. -> RGBA image."""
    import cv2
    import numpy as np
    S = 4
    f = font("BlackHanSans-Regular.ttf", size * S)
    l, t, r, b = f.getbbox(text)
    pad = (sw + 4) * S
    w, h = r - l + 2 * pad, b - t + 2 * pad
    w += (-w) % S
    h += (-h) % S
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).text((pad - l, pad - t), text, font=f, fill=255)
    k = 2 * sw * S + 1
    o = cv2.dilate(np.asarray(m), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    o = Image.fromarray(o)
    m = m.resize((w // S, h // S), Image.LANCZOS)
    o = o.resize((w // S, h // S), Image.LANCZOS)
    im = Image.new("RGBA", m.size, (0, 0, 0, 0))
    im.paste((10, 10, 14, 255), (0, 0), o)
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


def top_caption(im, t):
    """위쪽 작은 문장 자막 (참고 영상의 이중 자막 구조): 지금 줄 전체를 작게 두세 줄로."""
    for s in ctx["subs"]:
        if s["t0"] <= t <= s["t1"] + 0.35:
            for k, ln in enumerate(chunks(s["text"], 20)[:3]):
                stroke_text(im, (W // 2, int(H * 0.17) + k * 62), ln, 46, (255, 248, 230), 4)
            return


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
    # top_caption(im, t)  # 코르소: 자막은 하나만 (2026-12-18)
    # subtitles
    for t0, t1, txt, _ in ctx["ev"]:
        if t0 <= t < t1:
            pop = ease((t - t0) / 0.12)
            size = 92 if pop >= 1 else int(92 * (0.9 + 0.1 * pop)) // 2 * 2
            stroke_text(im, (W // 2, SUB_Y), txt, size, (255, 255, 255), SUB_SW)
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
