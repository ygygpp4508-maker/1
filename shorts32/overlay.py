# -*- coding: utf-8 -*-
"""Final pass (32편: 안경 속 1분 뒤 장면엔 둥근 안경테): full-frame 9:16 1080x1920, 아래 큰 자막 하나 (자막 스타일과 테두리는 3편과 똑같이).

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

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 24
BAND = 0                           # no title band (user: subtitles only, full 9:16 picture)
SUB_Y = int(H * 0.72)              # subtitle centre
SUB_SW = 10                        # 3편과 같은 둥근 검정 테두리 두께 (1080 기준 px) + 아래로 6px 반투명 그림자
GREEN = (120, 255, 90)
NOTE = {}                          # (이번 영상엔 수첩 카드 없음)
PLUS = {}

ctx = {}


def font(name, size):
    return ImageFont.truetype(os.path.join(ctx["fonts"], name), size)


DANGLE = {"서", "속지", "걸어", "닥치는", "모든", "나를", "한", "내", "나", "안", "이", "그", "저", "반", "우리", "다", "좀", "너", "네", "두", "세", "첫", "이제", "진짜",
          "제일", "꽉", "더", "못", "잘", "쪽", "날", "뭘", "그냥", "같이", "대", "떠내려온", "본", "입을", "지려고", "위의", "모래", "사물함에", "살아남을"}
BOUND = ("명", "번", "쪽", "개", "살", "센티", "자리")


@lru_cache(maxsize=4096)
def _px(line):
    """width in px of a subtitle line at full size (92 px Black Han Sans + outline)."""
    try:
        return font("BlackHanSans-Regular.ttf", 92).getlength(line) + 2 * SUB_SW
    except Exception:
        return len(line) * 80


# 자동 나누기가 어색한 줄은 직접 나눔: "원래 줄": ["조각", ...] (합치면 원래 줄과 같아야 함)
MANUAL = {
    "급식실에선, 마지막 닭다리를 잡았고, 복도에선, 넘어지는 친구를 먼저 붙잡았다.": ["급식실에선,", "마지막 닭다리를 잡았고,", "복도에선,", "넘어지는 친구를", "먼저 붙잡았다."],
    "의자는 넘어져 있고, 애들은 모두 놀란 얼굴이었다.": ["의자는 넘어져 있고,", "애들은 모두", "놀란 얼굴이었다."],
    "그래도 안경 속 내 자리는, 여전히 비어 있었다.": ["그래도 안경 속", "내 자리는,", "여전히 비어 있었다."],
    "40초. 고개를 돌리자, 창밖으로 강당 안이 보였다.": ["40초.", "고개를 돌리자,", "창밖으로", "강당 안이 보였다."],
    "그 밑에, 운동화 한 짝이 깔려 있었다.": ["그 밑에,", "운동화 한 짝이", "깔려 있었다."],
    "그제야 알았다. 나는 사라진 게 아니라,": ["그제야 알았다.", "나는", "사라진 게 아니라,"],
    "구하러 뛰어나간 거였다.": ["구하러", "뛰어나간 거였다."],
    "10초. 뚝. 밧줄이 끊어졌다.": ["10초.", "뚝.", "밧줄이 끊어졌다."],
    "쿵. 별은, 운동화 한 짝만 덮었다. 윤슬이는, 무사했다.": ["쿵.", "별은,", "운동화 한 짝만 덮었다.", "윤슬이는, 무사했다."],
    "나는 깨진 안경을 내밀었다. 윤슬이 눈이 커졌다.": ["나는 깨진 안경을", "내밀었다.", "윤슬이 눈이 커졌다."],
}


def chunks(text, maxc=13):
    """Split a caption into short one-line chunks at word boundaries. Picks the split with the best score:
    lines near maxc, prefer breaking after , . ? !, never end a line on a word that leans on the next one
    (한 / 명, 내 / 쪽, 안 / 그러면) or start a line with a counter word (명, 번)."""
    text = text.replace('"', "").replace("\u201c", "").replace("\u201d", "")
    if text in MANUAL:
        return list(MANUAL[text])
    ws = text.split()
    n = len(ws)
    INF = 1e9

    def cost(a, b, last):
        line = " ".join(ws[a:b])
        L = len(line)
        if (L > maxc + 3 or _px(line) > 960) and b - a > 1:
            return INF
        c = max(0, L - maxc) * 6 + (0 if last else (maxc - L) ** 2 * 0.15)
        if last and L <= 3 and a > 0:
            c += 40
        c += sum(14 if w[-1] in ".?!" else 9 for w in ws[a:b - 1] if w[-1] in ",.?!" and len(w) > 2)   # 쉼표·마침표를 사이에 두고 이어 붙이지 않기
        if not last:
            end = ws[b - 1]
            if end[-1] in ",.?!…":
                c -= 6
            if end.rstrip(",.?!…") in DANGLE:
                c += 30
            if ws[b].startswith(BOUND):
                c += 30
        return c

    best = [INF] * (n + 1)
    prev = [0] * (n + 1)
    best[0] = 0
    for b in range(1, n + 1):
        for a in range(max(0, b - 8), b):
            c = best[a] + cost(a, b, b == n)
            if c < best[b]:
                best[b], prev[b] = c, a
    out, b = [], n
    while b > 0:
        out.append(" ".join(ws[prev[b]:b]))
        b = prev[b]
    return out[::-1]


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
    """3편 자막과 같은 모양: 흰 글자 + 빈틈없는 둥근 검정 테두리(반지름 sw) + 아래로 6px 내린 45% 그림자.
    가장자리를 매끈하게 하려고 4배 크기에서 원판으로 팽창시킨 뒤 LANCZOS 로 줄인다 (모양은 3편 그대로). -> RGBA"""
    import cv2
    import numpy as np
    S = 4
    f = font("BlackHanSans-Regular.ttf", size * S)
    l, t, r, b = f.getbbox(text)
    pad = (sw + 12) * S
    w, h = r - l + 2 * pad, b - t + 2 * pad
    w += (-w) % S
    h += (-h) % S
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).text((pad - l, pad - t), text, font=f, fill=255)
    k = 2 * sw * S + 1
    o = Image.fromarray(cv2.dilate(np.asarray(m), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))))
    m = m.resize((w // S, h // S), Image.LANCZOS)
    o = o.resize((w // S, h // S), Image.LANCZOS)
    sh = ImageChops.offset(o, 0, 6).point(lambda v: int(v * 0.45))
    im = Image.new("RGBA", m.size, (0, 0, 0, 0))
    im.paste((0, 0, 0, 255), (0, 0), sh)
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


def top_caption(im, t):
    """위쪽 작은 자막: 코르소 요청으로 쓰지 않는다 (8편부터 영구 삭제)."""
    return
    for s in ctx["subs"]:
        if s["t0"] <= t <= s["t1"] + 0.35:
            for k, ln in enumerate(chunks(s["text"], 20)[:3]):
                stroke_text(im, (W // 2, int(H * 0.17) + k * 62), ln, 46, (255, 248, 230), 4)
            return


RIM = 30                            # 안경테 두께 (1080 기준 px)
INSET = 26                          # 화면 끝에서 테까지


@lru_cache(maxsize=1)
def _lens():
    """"안경 속 1분 뒤" 장면용 고정 그림: (안쪽 알 모양 마스크, 알 가장자리 음영, 테 그림). 움직이지 않으므로 깜빡임이 없음."""
    S = 2
    def rr(inset, rad):
        m = Image.new("L", (W * S, H * S), 0)
        ImageDraw.Draw(m).rounded_rectangle((inset * S, inset * S, (W - inset) * S - 1, (H - inset) * S - 1), rad * S, fill=255)
        return m.resize((W, H), Image.LANCZOS)
    out, mid, inn = rr(INSET, 330), rr(INSET + 9, 321), rr(INSET + RIM, 300)
    soft = inn.resize((W // 8, H // 8), Image.BILINEAR).filter(ImageFilter.GaussianBlur(9)).resize((W, H), Image.BICUBIC)
    shade = Image.new("RGBA", (W, H), (20, 60, 70, 0))
    shade.putalpha(ImageChops.multiply(inn, soft.point(lambda v: int((255 - v) * 0.75))))
    rim = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rim.paste((92, 46, 16, 255), (0, 0), out)
    rim.paste((196, 112, 40, 255), (0, 0), mid)
    hole = rr(INSET + RIM - 7, 307)
    rim.paste((112, 58, 20, 255), (0, 0), hole)
    rim.putalpha(ImageChops.multiply(out, ImageChops.invert(inn)))
    return out, shade, rim


def lens_in(t):
    """안경 장면이면 시작 뒤 지난 초, 아니면 None."""
    for a, b in ctx.get("lens", []):
        if a <= t < b:
            return t - a
    return None


def lens_view(im, dt):
    """안경알 너머로 보는 1분 뒤: 둥근 안경테, 가장자리만 살짝 물빛, 테 밖은 어둡고 흐리게. 첫 0.25초만 밝게 번쩍."""
    out, shade, rim = _lens()
    far = im.resize((W // 8, H // 8), Image.BILINEAR).filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BICUBIC).point(lambda v: int(v * 0.35))
    far.putalpha(255)
    im = Image.composite(im, far, out)
    im.alpha_composite(shade)
    if dt < 0.25:
        im = Image.blend(im, Image.new("RGBA", (W, H), (235, 250, 255, 255)), 0.55 * (1 - dt / 0.25))
    im.alpha_composite(rim)
    return im


def frame(n):
    t = (n - 1) / FPS
    src = os.path.join(ctx["clip"], "frames", "%04d.png" % n)
    im = Image.open(src).convert("RGB").resize((W, H), Image.LANCZOS).convert("RGBA")
    dt = lens_in(t)
    if dt is not None:
        im = lens_view(im, dt)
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
    top_caption(im, t)
    # subtitles
    for t0, t1, txt, _ in ctx["ev"]:
        if t0 <= t < t1:
            pop = ease((t - t0) / 0.12)
            size = 92 if pop >= 1 else int(92 * (0.9 + 0.1 * pop)) // 2 * 2
            stroke_text(im, (W // 2, SUB_Y), txt, size, (255, 255, 255), SUB_SW)
            break
    return im.convert("RGB").tobytes()


def init(clip, fonts, title, subs):
    lp = os.path.join(clip, "lens.json")
    ctx.update(lens=json.load(open(lp)) if os.path.exists(lp) else [], clip=clip, fonts=fonts, title=title, subs=subs, ev=timeline(subs))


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
