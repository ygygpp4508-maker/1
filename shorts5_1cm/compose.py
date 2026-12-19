# -*- coding: utf-8 -*-
"""5편 합성: 자막(얇은 테두리, 2배 해상도로 그린 뒤 축소, 부드러운 그림자) + 오디오(목소리 + 배경음악 한 곡 + 직접 합성 효과음).

usage:
  python compose.py audio   <engine> <clip>                       -> <clip>/audio/final_audio.wav
  python compose.py preview <engine> <clip> <pv_dir> <out_dir>    -> 미리보기_100프레임.mp4 + 장면 jpg
  python compose.py final   <engine> <clip> <frames_dir> <out.mp4>
"""
import glob
import json
import os
import re
import subprocess
import sys

import numpy as np
import soundfile as sf
from PIL import ImageChops, Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "fonts", "BlackHanSans-Regular.ttf")
MUSIC = (sorted(glob.glob("/mnt/project-files/*/music/4_액션_action.mp3")) or [""])[0]
SR, FPS, TOTAL = 48000, 24, 165.0
KEY_Y = ["1cm", "1센티", "류진", "소미", "하준", "번개", "꼴찌", "최강", "랭킹표", "체육대회"]
KEY_P = ["중력", "떠올랐다", "멈췄다", "끊어졌다", "납작", "정원"]
NAME = {"ryujin": ("류진", (255, 210, 40)), "somi": ("소미", (150, 220, 110)), "hajun": ("하준", (190, 150, 255)),
        "crowd": ("다같이", (230, 230, 230))}


def _split_balanced(words, maxc=13):
    """한 문장을 비슷한 길이의 줄로 나눈다. 쉼표 뒤에서 끊기를 선호하고, 짧게 남는 꼬리를 피한다."""
    text = " ".join(words)
    if len(text) <= maxc:
        return [text]
    n = -(-len(text) // maxc)
    best = None
    import itertools
    for cuts in itertools.combinations(range(1, len(words)), n - 1):
        parts = [" ".join(words[a:b]) for a, b in zip((0,) + cuts, cuts + (len(words),))]
        if max(len(x) for x in parts) > maxc + 2:
            continue
        tgt = len(text) / n
        cost = sum((len(x) - tgt) ** 2 for x in parts)
        cost -= sum(14 for x in parts[:-1] if x.endswith(","))
        cost += sum(25 for x in parts if len(x) <= 3)
        cost += sum(30 for x in parts[:-1] if len(x.split()[-1]) <= 1)       # '비 / 와도' 처럼 한 글자로 끝나는 줄 피하기
        if best is None or cost < best[0]:
            best = (cost, parts)
    return best[1] if best else _split_balanced(words, maxc + 2)


def chunks(text, maxc=13):
    """자막 덩어리: '…'는 폰트에 글리프가 없어 빈칸이 되므로 '...'로 바꾸고, 문장마다 균형 있게 나눈다."""
    text = text.replace("…", "...").replace("  ", " ").strip()
    sents, cur = [], []
    for w in text.split():
        cur.append(w)
        if re.search(r"[.!?]$", w) and not w.endswith("...") and len(" ".join(cur)) >= 5:
            sents.append(cur)
            cur = []
    if cur:
        if sents and len(" ".join(cur)) <= 3:
            sents[-1] += cur
        else:
            sents.append(cur)
    out = []
    for ws in sents:
        out += _split_balanced(ws, maxc)
    return out


def sub_events(subs, hold=2.0):
    """말이 끊기는 짧은 틈(<2초)에도 자막이 비지 않도록 다음 자막 직전까지 이어서 보여 준다."""
    ev = []
    for s in subs:
        cs = chunks(s["text"])
        tot = sum(len(c) for c in cs)
        t, du = s["t0"], s["t1"] - s["t0"]
        for c in cs:
            d = du * len(c) / tot
            ev.append([t, t + d + 0.12, c, s["spk"]])
            t += d
    for a, b in zip(ev, ev[1:]):
        if b[0] - a[1] < hold:
            a[1] = b[0]
        else:
            a[1] += 0.6
    if ev:
        ev[-1][1] = max(ev[-1][1], min(TOTAL - 0.3, ev[-1][1] + 1.5))
    return [tuple(e) for e in ev]


def draw_sub(im, text, spk):
    """코르소 규칙: 테두리는 얇고 깔끔하게(약 9%), 2배로 그려 축소. 흰 배경에서도 테두리가 보이도록
    글자 둘레에 진한 외곽 그림자(사방)를 깔고, 아래쪽 그림자를 더한다."""
    W, H = im.size
    sc = W / 1080
    size = int(92 * sc)
    toks = re.split(r"(\s+)", text)
    cols = [(200, 150, 255) if any(k in tk for k in KEY_P) else (255, 216, 74) if any(k in tk for k in KEY_Y)
            else (255, 255, 255) for tk in toks]
    y = int(H * 0.69)
    d = ImageDraw.Draw(im)
    if spk in NAME:
        name, tag = NAME[spk]
        tf = ImageFont.truetype(FONT, int(52 * sc))
        tw_ = d.textlength(name, font=tf)
        bx0, by0 = W / 2 - tw_ / 2 - 18 * sc, y - 78 * sc
        d.rounded_rectangle([bx0, by0, bx0 + tw_ + 36 * sc, by0 + 64 * sc], radius=int(14 * sc), fill=tag)
        d.text((W / 2 - tw_ / 2, by0 + 6 * sc), name, font=tf, fill=(20, 20, 20))
    fw = ImageFont.truetype(FONT, size)
    tw = sum(ImageDraw.Draw(Image.new("L", (1, 1))).textlength(tk, font=fw) for tk in toks)
    if tw > W * 0.9:                                   # 긴 줄은 화면 밖으로 나가지 않게 글자 크기를 줄인다
        size = int(size * W * 0.9 / tw)
    # 3편(검이 적국 왕자를 고른 세상)과 똑같은 테두리: 글자 마스크를 반지름 sw 원 둘레로 찍어 만든
    # 꽉 찬 둥근 검정 테두리 + 아래로 6px 반투명(45%) 그림자. sw 는 글자 크기 92 일 때 10.
    import math
    f = ImageFont.truetype(FONT, size)
    sw = max(4, round(10 * size / 92 * sc / sc))
    text = "".join(toks)
    l, t, r, b = f.getbbox(text)
    pad = sw + 12
    w, h = r - l + 2 * pad, b - t + 2 * pad
    m = Image.new("L", (w, h), 0)
    fillim = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dm, dfi = ImageDraw.Draw(m), ImageDraw.Draw(fillim)
    x = pad - l
    for tk, c in zip(toks, cols):
        dm.text((x, pad - t), tk, font=f, fill=255)
        dfi.text((x, pad - t), tk, font=f, fill=c + (255,))
        x += dm.textlength(tk, font=f)
    o = m.copy()
    for k in range(48):
        for rr in (sw, sw * 0.66, sw * 0.33):
            dx, dy = int(round(rr * math.cos(k * math.pi / 24))), int(round(rr * math.sin(k * math.pi / 24)))
            o = ImageChops.lighter(o, ImageChops.offset(m, dx, dy))
    sh = ImageChops.offset(o, 0, 6).point(lambda v: v * 0.45)
    comp = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    comp.paste((0, 0, 0, 255), (0, 0), sh.point(lambda v: int(v)))
    comp.paste((0, 0, 0, 255), (0, 0), o)
    comp.alpha_composite(fillim)
    base = im.convert("RGBA")
    base.alpha_composite(comp, (int(W / 2 - w / 2), int(y - pad + t * 0)))
    return base.convert("RGB")


def load_wav(p):
    x, s = sf.read(p, dtype="float32")
    if x.ndim > 1:
        x = x.mean(1)
    if s != SR:
        n = int(len(x) * SR / s)
        x = np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.float32)
    return x


def audio(eng, clip):
    N = int(TOTAL * SR)
    vo = load_wav(os.path.join(clip, "audio", "vo.wav"))[:N]
    vo = np.pad(vo, (0, N - len(vo)))
    subs = json.load(open(os.path.join(clip, "subs.json")))["subs"]
    S = lambda i: subs[i]["t0"]  # noqa: E731
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", MUSIC, "-ac", "1", "-ar", str(SR), "/tmp/il_music.wav"], check=True)
    m = load_wav("/tmp/il_music.wav")
    xf = int(1.5 * SR)
    mus = np.zeros(N + len(m), np.float32)
    ramp = np.linspace(0, 1, xf, dtype=np.float32)
    pos = 0
    while pos < N:                      # 한 곡을 1.5초 크로스페이드로 이어 반복
        seg = m.copy()
        if pos:
            seg[:xf] *= ramp
            mus[pos:pos + xf] *= 1 - ramp
        mus[pos:pos + len(seg)] += seg
        pos += len(m) - xf
    mus = mus[:N]
    pts = [(0, 0.20), (S(18) - 0.5, 0.20), (S(18), 0.30), (S(28) + 1.0, 0.30), (S(29), 0.0), (S(31) + 1.5, 0.0),
           (S(32), 0.36), (S(42), 0.36), (S(43), 0.24), (TOTAL - 2.0, 0.24), (TOTAL, 0.0)]
    tt = np.arange(N) / SR
    g = np.interp(tt, [p[0] for p in pts], [p[1] for p in pts]).astype(np.float32)
    k = int(0.15 * SR)
    env = np.convolve(np.abs(vo), np.ones(k) / k, mode="same")
    mus = mus * g * (1 - 0.35 * np.clip(env / 0.05, 0, 1))
    fx = np.zeros(N + 12 * SR, np.float32)
    for t, nm, gain in json.load(open(os.path.join(clip, "sfx.json"))):
        p = os.path.join(eng, "assets", "sfx", nm + ".wav")
        if not os.path.exists(p):
            print("missing sfx", nm)
            continue
        x = load_wav(p) * 0.55 * gain
        a = int(t * SR)
        fx[a:a + len(x)] += x[: len(fx) - a]
    mix = vo + mus + fx[:N]
    mix[: int(0.3 * SR)] *= np.linspace(0, 1, int(0.3 * SR))
    mix = np.tanh(mix * 1.05) * 0.95             # 부드러운 리미터 (최대 0.95, 찢어짐 없음)
    out = os.path.join(clip, "audio", "final_audio.wav")
    sf.write(out, np.stack([mix, mix], 1), SR, subtype="PCM_16")
    return out


def overlay(im, t, ev):
    for t0, t1, txt, spk in ev:
        if t0 <= t < t1:
            return draw_sub(im, txt, spk)
    return im


def preview(eng, clip, pv, out):
    sys.path.insert(0, os.path.join(eng, "bounce", "tools"))
    import plan_story
    _, SEGS, frames_of, _ = plan_story.load(clip)
    ev = sub_events(json.load(open(os.path.join(clip, "subs.json")))["subs"])
    fdir = os.path.join(out, "frames")
    os.makedirs(fdir, exist_ok=True)
    items = []
    for i, (_, t0, t1, _, _) in enumerate(SEGS):
        f0, _ = frames_of(t0, t1)
        for p in sorted(glob.glob(os.path.join(pv, str(i), "frames", "*.png"))):
            items.append((f0 + int(os.path.basename(p)[:4]) - 1, p, i))
    items.sort()
    lst = []
    for j, (n, p, i) in enumerate(items):
        t = n / FPS
        im = Image.open(p).convert("RGB").resize((1080, 1920), Image.LANCZOS)
        im = overlay(im, t, ev)
        q = os.path.join(fdir, "%03d.jpg" % j)
        im.save(q, quality=90)
        lst.append((t, q))
    with open(os.path.join(out, "list.txt"), "w") as f:
        for j, (t, q) in enumerate(lst):
            nxt = lst[j + 1][0] if j + 1 < len(lst) else TOTAL
            f.write("file '%s'\nduration %.3f\n" % (q, max(0.05, nxt - t)))
        f.write("file '%s'\n" % lst[-1][1])
    mp4 = os.path.join(out, "미리보기_100프레임.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(out, "list.txt"),
                    "-i", os.path.join(clip, "audio", "final_audio.wav"), "-map", "0:v", "-map", "1:a",
                    "-vf", "scale=540:960,fps=24,format=yuv420p", "-c:v", "libx264", "-crf", "24", "-c:a", "aac",
                    "-b:a", "160k", "-t", "%.2f" % TOTAL, mp4], check=True)
    print("frames", len(lst), "->", mp4)


def final(eng, clip, fdir, out):
    """본 렌더 프레임(<fdir>/seg<i>/frames/NNNN.png, 720x1280)을 1080x1920 으로 키우고 자막을 얹어 인코딩."""
    sys.path.insert(0, os.path.join(eng, "bounce", "tools"))
    import plan_story
    _, SEGS, frames_of, _ = plan_story.load(clip)
    ev = sub_events(json.load(open(os.path.join(clip, "subs.json")))["subs"])
    src = {}
    for i, (_, t0, t1, _, _) in enumerate(SEGS):
        f0, f1 = frames_of(t0, t1)
        for k in range(f1 - f0):
            src[f0 + k] = os.path.join(fdir, "seg%d" % i, "frames", "%04d.png" % (k + 1))
    N = int(round(TOTAL * FPS))
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(FPS),
                           "-i", "-", "-i", os.path.join(clip, "audio", "final_audio.wav"), "-map", "0:v", "-map", "1:a",
                           "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                           "-movflags", "+faststart", "-t", "%.2f" % TOTAL, out], stdin=subprocess.PIPE)
    last, missing = None, 0
    for n in range(N):
        p = src.get(n)
        if p and os.path.exists(p):
            last = Image.open(p).convert("RGB").resize((1080, 1920), Image.LANCZOS)
        else:
            missing += 1
        im = overlay(last.copy(), n / FPS, ev)
        ff.stdin.write(im.tobytes())
    ff.stdin.close()
    ff.wait()
    print("frames", N, "missing", missing, "->", out)


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "audio":
        print(audio(sys.argv[2], sys.argv[3]))
    elif mode == "preview":
        preview(*sys.argv[2:6])
    elif mode == "final":
        final(*sys.argv[2:6])
