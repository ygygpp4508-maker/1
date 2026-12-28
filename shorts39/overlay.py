# -*- coding: utf-8 -*-
"""Final pass (20편, 10편 방식 + CCTV 화면): full-frame 9:16 1080x1920, 아래 큰 자막 하나 (자막 스타일과 테두리는 3편과 똑같이).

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
SUB_SW = 10                        # 3편과 같은 둥근 검정 테두리 두께 (1080 기준 px) + 아래로 6px 반투명 그림자
GREEN = (120, 255, 90)
NOTE = {}                          # (이번 영상엔 수첩 카드 없음)
PLUS = {}
LOWER = ()     # 앞사람 얼굴이 자막 자리에 오는 단체 장면: 그 줄만 자막을 아래로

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


# 자동 나누기가 어색한 줄은 직접 나눔 (합치면 원래 줄과 같아야 함)
MANUAL = {
    "그런데 상자가 줄어든 자리에, 글씨가, 더 있었다.": ["그런데", "상자가 줄어든 자리에,", "글씨가, 더 있었다."],
    "곧 여기가 무너져. 승강기는, 하룻밤에, 한 명뿐이야.": ["곧 여기가 무너져.", "승강기는,", "하룻밤에, 한 명뿐이야."],
    "하나, 둘, 셋. 여덟. 사람 수는, 그대로였다.": ["하나, 둘, 셋.", "여덟.", "사람 수는,", "그대로였다."],
    "누나. 통조림, 남았어?": ["누나.", "통조림, 남았어?"],
    "너희도, 같이 가!": ["너희도, 같이 가!"],
    "입김이, 없었다.": ["입김이, 없었다."],
}


MANUAL.update({                    # 39편: 말뜻이 끊기지 않게 직접 나눔
    "돌격! 저 다리를, 뚫어라!": ("돌격!", "저 다리를, 뚫어라!"),
    "우리는 백 명. 상대는, 딱 한 명.": ("우리는 백 명.", "상대는, 딱 한 명."),
    "깡! 칼이, 휘어졌다.": ("깡!", "칼이, 휘어졌다."),
    "깡! 창도, 부러졌다.": ("깡!", "창도, 부러졌다."),
    "한 시간을 때렸는데, 기사는, 하품을 했다.": ("한 시간을 때렸는데,", "기사는, 하품을 했다."),
    "저기, 물 좀, 마시고 하세요.": ("저기,", "물 좀, 마시고 하세요."),
    "둘째 날도, 못 뚫었다.": ("둘째 날도, 못 뚫었다.",),
    "항복! 팔이, 너무 아파!": ("항복!", "팔이, 너무 아파!"),
    "십 년 전, 우리 마을이, 불탔다.": ("십 년 전,", "우리 마을이, 불탔다."),
    "그날 밤, 나는, 몰래 다가갔다.": ("그날 밤,", "나는, 몰래 다가갔다."),
    "이건 토토 아저씨. 노래를, 정말 못했어.": ("이건 토토 아저씨.", "노래를, 정말 못했어."),
    "돌아와 보니, 마을이, 없었어.": ("돌아와 보니,", "마을이, 없었어."),
    "콰앙! 그때, 하늘이 번쩍했다.": ("콰앙!", "그때, 하늘이 번쩍했다."),
    "왜요? 우린, 적이잖아요!": ("왜요?", "우린, 적이잖아요!"),
    "마지막 하나로, 기사가, 나를 가렸다.": ("마지막 하나로,", "기사가, 나를 가렸다."),
    "그때, 대포알이, 또 날아왔다.": ("그때,", "대포알이, 또 날아왔다."),
    "병사들도, 하나씩, 주워 들었다.": ("병사들도,", "하나씩, 주워 들었다."),
    "방패 백 개에, 우리도, 백 명이었다.": ("방패 백 개에,", "우리도, 백 명이었다."),
    "다음 날, 나는, 방패를 하나 더 만들었다.": ("다음 날,", "나는, 방패를", "하나 더 만들었다."),
    "브람. 아저씨, 이름이었다.": ("브람.", "아저씨, 이름이었다."),
    "사실, 허리가, 너무 아파.": ("사실,", "허리가, 너무 아파."),
    "거기 적힌, 이름이 보였다.": ("거기 적힌,", "이름이 보였다."),
})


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
        fresh = a == 0 or ws[a - 1][-1] in ".?!"
        for k in range(a, b - 1):                       # 앞 문장의 꼬리를 다음 문장과 한 줄에 붙이지 않기 ("날. 대장장이는,")
            if ws[k][-1] in ".?!" and not (fresh and k == a and len(ws[k]) <= 3):
                c += 40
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
        nw = 0
        for k, c in enumerate(cs):
            nw += len(c.split())                                     # 자막은 실제 낱말 시각에 맞춰 바뀜
            d = s["we"][nw] - t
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


CLOCK = {0: 2 * 3600 + 58 * 60 + 2, 8: 2 * 3600 + 40 * 60 + 5, 9: 2 * 3600 + 50 * 60 + 41, 10: 2 * 3600 + 53 * 60 + 10,
         27: 2 * 3600 + 50 * 60 + 48, 28: 2 * 3600 + 52 * 60 + 2, 43: 3 * 3600 + 24 * 60 + 30}


def cctv_span(t):
    """이 시각이 CCTV 줄(장면)이면 (줄 번호, 장면 시작) -> 화면을 CCTV 처럼 (흑백 + 시간 + REC)."""
    subs = ctx["subs"]
    for k, s in enumerate(subs):
        if not s.get("cctv"):
            continue
        a = s["t0"] - (s["t0"] - subs[k - 1]["t1"]) / 2 if k else 0.0
        b = subs[k + 1]["t0"] - (subs[k + 1]["t0"] - s["t1"]) / 2 if k + 1 < len(subs) else 1e9
        if a <= t < b:
            return s["i"], a
    return None


@lru_cache(maxsize=2)
def _vignette():
    import numpy as np
    y, x = np.mgrid[0:H, 0:W]
    r = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2)
    return np.clip(1.0 - 0.35 * np.clip(r - 0.55, 0, 1) ** 1.5, 0, 1)[..., None]


def cctv(im, t, info):
    """CCTV 모니터 화면: 살짝 푸른 흑백, 부드러운 가장자리 어둡게(고정, 깜빡임 없음), 왼쪽 위 CAM 01, 오른쪽 위 시간, REC."""
    import numpy as np
    i, a = info
    a_ = np.asarray(im.convert("RGB")).astype(np.float32)
    g = a_ @ np.array([0.3, 0.59, 0.11], np.float32)
    g = (g - 128) * 1.08 + 128
    out = np.stack([g * 0.94, g * 1.0, g * 1.03], -1) * _vignette()
    im = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).convert("RGBA")
    sec = CLOCK.get(i, 3 * 3600) + int(t - a)
    hh, mm, ss = sec // 3600, sec % 3600 // 60, sec % 60
    stroke_text(im, (190, 120), "CAM 01", 56, (235, 240, 235), 6)
    stroke_text(im, (W - 230, 120), "%02d:%02d:%02d" % (hh, mm, ss), 56, (235, 240, 235), 6)
    d = ImageDraw.Draw(im)
    d.ellipse((60, 190, 100, 230), fill=(230, 40, 40, 255))
    stroke_text(im, (165, 210), "REC", 48, (235, 240, 235), 5)
    return im


def frame(n):
    t = (n - 1) / FPS
    src = os.path.join(ctx["clip"], "frames", "%04d.png" % n)
    im = Image.open(src).convert("RGB").resize((W, H), Image.LANCZOS).convert("RGBA")
    info = cctv_span(t)
    if info:
        im = cctv(im, t, info)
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
            low = txt in LOWER and any(q["t0"] <= t0 < q["t1"] and "그 문을 열었다." in q["text"] for q in ctx["subs"])
            stroke_text(im, (W // 2, int(H * 0.80) if low else SUB_Y), txt, size, (255, 255, 255), SUB_SW)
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
