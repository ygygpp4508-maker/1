# 미리보기/최종 합성: 자막, 화면 효과(플래시·집중선·보라 비네트·페이드), 오디오(목소리+배경음악 한 곡+효과음)
import sys, json, math, subprocess, os, re
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
sys.path.insert(0, "/root/work/s5")
from lines import L
import sfx

HERE = "/root/work/s5"
tl = json.load(open(f"{HERE}/timeline.json"))
TOTAL = tl["total"]
FPS = 24
MUSIC = "/mnt/project-files/2편_눈물이_보석이_되는_세상/music/4_액션_action.mp3"
FONT = f"{HERE}/fonts/BlackHanSans-Regular.ttf"
KEY_Y = ["1cm", "1센티", "류진", "소미", "하준", "번개", "꼴찌", "최강", "랭킹표", "체육대회"]
KEY_P = ["중력", "떠올랐다", "멈췄다", "끊어졌다", "납작", "정원"]


# ------------------------------------------------------------ subtitles
def chunks(text, maxc=12):
    text = text.replace("…", "… ").replace("  ", " ")
    words = text.split()
    out, cur = [], ""
    for w in words:
        if cur and len(cur) + 1 + len(w) > maxc:
            out.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
        if re.search(r"[.!?]$", w) and len(cur) >= 5:
            out.append(cur)
            cur = ""
    if cur:
        out.append(cur)
    return out


SUBS = []  # (t0, t1, text)
for i, (sp, sub, tt) in enumerate(L):
    st, du = tl["starts"][i], tl["dur"][i]
    cs = chunks(sub)
    tot = sum(len(c) for c in cs)
    t = st
    for c in cs:
        d = du * len(c) / tot
        SUBS.append((t, t + d + 0.12, c, sp))
        t += d


def line_at(t):
    for i, (a, b) in enumerate(tl["spans"]):
        if a <= t < b:
            return i, (t - a) / (b - a)
    return len(L) - 1, 1.0


def draw_sub(im, text, sp):
    W, H = im.size
    sc = W / 1080
    size = int(92 * sc)
    f = ImageFont.truetype(FONT, size)
    d = ImageDraw.Draw(im)
    # tokenise for colouring
    toks = re.split(r"(\s+)", text)
    cols = []
    for tk in toks:
        c = (255, 255, 255)
        if any(k in tk for k in KEY_P):
            c = (200, 150, 255)
        elif any(k in tk for k in KEY_Y):
            c = (255, 216, 74)
        cols.append(c)
    widths = [d.textlength(tk, font=f) for tk in toks]
    tw = sum(widths)
    x = (W - tw) / 2
    y = int(H * 0.69)
    sw = max(3, int(11 * sc))
    # speaker tag for dialogue
    if sp in ("R", "S", "H", "C"):
        name = {"R": "류진", "S": "소미", "H": "하준", "C": "다같이"}[sp]
        tf = ImageFont.truetype(FONT, int(52 * sc))
        tag_col = {"R": (255, 210, 40), "S": (150, 220, 110), "H": (190, 150, 255), "C": (230, 230, 230)}[sp]
        tl_ = d.textlength(name, font=tf)
        bx0, by0 = W / 2 - tl_ / 2 - 18 * sc, y - 78 * sc
        d.rounded_rectangle([bx0, by0, bx0 + tl_ + 36 * sc, by0 + 64 * sc], radius=int(14 * sc), fill=tag_col)
        d.text((W / 2 - tl_ / 2, by0 + 6 * sc), name, font=tf, fill=(20, 20, 20))
    # shadow
    for tk, c, w in zip(toks, cols, widths):
        d.text((x + 5 * sc, y + 7 * sc), tk, font=f, fill=(0, 0, 0), stroke_width=sw, stroke_fill=(0, 0, 0))
        x += w
    x = (W - tw) / 2
    for tk, c, w in zip(toks, cols, widths):
        d.text((x, y), tk, font=f, fill=c, stroke_width=sw, stroke_fill=(10, 10, 10))
        x += w


# ------------------------------------------------------------ overlays
_SL = {}


def speedlines(W, H, seed, col=(255, 255, 255, 170)):
    key = (W, H, seed, col)
    if key not in _SL:
        import random
        rnd = random.Random(seed)
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        cx, cy = W / 2, H * 0.42
        R_ = math.hypot(W, H)
        for k in range(90):
            a = rnd.uniform(0, 2 * math.pi)
            r0 = rnd.uniform(0.33, 0.5) * W
            wd = rnd.uniform(0.003, 0.01)
            d.polygon([(cx + math.cos(a) * r0, cy + math.sin(a) * r0), (cx + math.cos(a - wd) * R_, cy + math.sin(a - wd) * R_), (cx + math.cos(a + wd) * R_, cy + math.sin(a + wd) * R_)], fill=col)
        _SL[key] = im.filter(ImageFilter.GaussianBlur(1.2))
    return _SL[key]


_VIG = {}


def vignette(W, H, col, strength):
    key = (W, H, col)
    if key not in _VIG:
        y, x = np.mgrid[0:H, 0:W]
        r = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2)
        a = np.clip((r - 0.8) / 0.6, 0, 1) ** 2.0 * 0.75
        arr = np.zeros((H, W, 4), np.uint8)
        arr[..., :3] = col
        arr[..., 3] = (a * 255).astype(np.uint8)
        _VIG[key] = Image.fromarray(arr, "RGBA")
    v = _VIG[key]
    if strength < 1:
        v = v.copy()
        v.putalpha(v.getchannel("A").point(lambda p: int(p * strength)))
    return v


FLASH = {23: 0.0, 26: 0.0, 24: 0.4, 31: 0.0, 40: 0.0}
SPEED = {20: (255, 255, 255, 150), 30: (200, 150, 255, 150), 31: (200, 150, 255, 170), 36: (200, 150, 255, 170), 40: (255, 255, 255, 150), 43: (255, 220, 80, 150)}


def effects(im, t, i, u):
    W, H = im.size
    # flashback tint
    if i == 37:
        g = ImageEnhance.Color(im).enhance(0.55)
        tint = Image.new("RGB", im.size, (150, 110, 230))
        im = Image.blend(g, tint, 0.10)
    if i in SPEED:
        im = im.convert("RGBA")
        im.alpha_composite(speedlines(W, H, i, SPEED[i]))
        im = im.convert("RGB")
    if 29 <= i <= 42:
        k = 0.8 if 31 <= i <= 41 else 0.5
        im = im.convert("RGBA")
        im.alpha_composite(vignette(W, H, (70, 20, 140), k))
        im = im.convert("RGB")
    # flash
    if i in FLASH:
        st = tl["starts"][i] + FLASH[i]
        dt = t - st
        if -0.05 <= dt < 0.35:
            a = max(0, 1 - max(dt, 0) / 0.35) * 0.85
            fc = (255, 255, 255) if i not in (31,) else (210, 170, 255)
            im = Image.blend(im, Image.new("RGB", im.size, fc), a)
    # fades
    if t < 0.5:
        im = Image.blend(Image.new("RGB", im.size, (0, 0, 0)), im, t / 0.5)
    if t > TOTAL - 1.6:
        im = Image.blend(im, Image.new("RGB", im.size, (0, 0, 0)), min(1, (t - (TOTAL - 1.6)) / 1.5))
    return im


# ------------------------------------------------------------ audio
def load_wav(p, sr=sfx.SR):
    x, s = sf.read(p, dtype="float32")
    if x.ndim > 1:
        x = x.mean(1)
    if s != sr:
        n = int(len(x) * sr / s)
        x = np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.float32)
    return x


def mix_audio(out):
    SR = sfx.SR
    N = int(TOTAL * SR)
    vo = np.zeros(N, np.float32)
    for i in range(len(L)):
        x = load_wav(f"{HERE}/vo/{i:02d}.wav")
        a = int(tl["starts"][i] * SR)
        vo[a:a + len(x)] += x[: N - a]
    # music: one track, looped with 1.5s crossfade
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", MUSIC, "-ac", "1", "-ar", str(SR), "/tmp/s5_music.wav"], check=True)
    m = load_wav("/tmp/s5_music.wav")
    xf = int(1.5 * SR)
    mus = np.zeros(N + len(m), np.float32)
    pos = 0
    ramp = np.linspace(0, 1, xf, dtype=np.float32)
    while pos < N:
        seg = m.copy()
        if pos > 0:
            seg[:xf] *= ramp
            mus[pos:pos + xf] *= (1 - ramp)
        mus[pos:pos + len(seg)] += seg
        pos += len(m) - xf
    mus = mus[:N]
    # music level by story section
    g = np.zeros(N, np.float32)

    def S(i):
        return tl["starts"][i]
    pts = [(0, 0.20), (S(18) - 0.5, 0.20), (S(18), 0.30), (S(28) + 1.0, 0.30), (S(29), 0.0), (S(31) + 1.5, 0.0), (S(32), 0.36), (S(42), 0.36), (S(43), 0.24), (TOTAL - 2.0, 0.24), (TOTAL, 0.0)]
    tt = np.arange(N) / SR
    g = np.interp(tt, [p[0] for p in pts], [p[1] for p in pts]).astype(np.float32)
    # duck under voice
    envv = np.abs(vo)
    k = int(0.15 * SR)
    envv = np.convolve(envv, np.ones(k) / k, mode="same")
    duck = 1 - 0.35 * np.clip(envv / 0.05, 0, 1)
    mus = mus * g * duck
    # sfx
    fx = np.zeros(N + 10 * SR, np.float32)

    def put(x, t, vol=0.5):
        a = int(t * SR)
        fx[a:a + len(x)] += x.astype(np.float32) * vol

    put(sfx.chime(), S(0) + 0.6, 0.35)
    put(sfx.zap(), S(1) + 1.2, 0.25)
    put(sfx.pop(), S(3) + 2.2, 0.4)
    put(sfx.zap(), S(7) + 1.0, 0.25)
    put(sfx.zap(), S(8) + 0.3, 0.25)
    put(sfx.zap(), S(10) + 0.6, 0.35)
    put(sfx.rain(16), S(11) - 0.3, 0.22)
    for k2 in range(4):
        put(sfx.pop(0.15, 700 + 150 * k2), S(14) + 1.3 + k2 * 0.35, 0.3)
    put(sfx.bubble(), S(16) + 0.5, 0.35)
    put(sfx.hum(3.5, 52), S(17), 0.25)
    put(sfx.whistle(), S(22) - 0.2, 0.35)
    put(sfx.thunder(3), S(22) + 1.5, 0.35)
    put(sfx.thunder(3.5), S(23), 0.6)
    put(sfx.zap(), S(24) + 0.4, 0.3)
    put(sfx.thunder(3), S(26), 0.55)
    put(sfx.metal(), S(26) + 0.6, 0.35)
    put(sfx.metal(2.0), S(27) + 0.3, 0.3)
    put(sfx.hum(2.5, 40), S(29), 0.35)
    put(sfx.boom(), S(30) + 0.8, 0.6)
    put(sfx.whoosh(2.5), S(32), 0.45)
    put(sfx.hum(4.0, 36), S(32) + 1.0, 0.35)
    put(sfx.whoosh(1.4, up=False), S(39) + 1.0, 0.4)
    put(sfx.thud(), S(40), 0.7)
    put(sfx.boom(1.5), S(40), 0.35)
    put(sfx.chime(1.8, 660), S(43) + 0.8, 0.35)
    put(sfx.chime(2.4, 990), S(45) + 0.5, 0.25)
    fx = fx[:N]
    mixd = vo * 1.0 + mus + fx
    # fades and limiter
    mixd[: int(0.3 * SR)] *= np.linspace(0, 1, int(0.3 * SR))
    mixd = np.tanh(mixd * 1.1) / np.tanh(1.1) * 0.94
    sf.write(out, np.stack([mixd, mixd], 1), SR)


# ------------------------------------------------------------ video
def frame_source_preview(plan):
    imgs = {}

    def get(p):
        if p not in imgs:
            imgs[p] = Image.open(p).convert("RGB")
        return imgs[p]

    def src(t):
        cur = None
        for k, (i, j, kk, a, b, out) in enumerate(plan):
            if a <= t < b or (k == len(plan) - 1 and t >= a):
                cur = k
                break
        i, j, kk, a, b, out = plan[cur]
        im = get(out)
        W, H = im.size
        # gentle push-in for motion feel
        z = 1.0 + 0.045 * (t - a) / max(b - a, 0.01)
        cw, ch = W / z, H / z
        im2 = im.crop(((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2)).resize((W, H), Image.BICUBIC)
        # crossfade from previous frame
        if cur > 0 and t - a < 0.22:
            pi = plan[cur - 1]
            prev = get(pi[5])
            pz = 1.045
            pw, ph = W / pz, H / pz
            prev2 = prev.crop(((W - pw) / 2, (H - ph) / 2, (W + pw) / 2, (H + ph) / 2)).resize((W, H), Image.BICUBIC)
            im2 = Image.blend(prev2, im2, (t - a) / 0.22)
        return im2
    return src


def frame_source_final(dirn):
    def src(t):
        n = min(int(round(t * FPS)), int(TOTAL * FPS) - 1)
        return Image.open(f"{dirn}/{n:05d}.png").convert("RGB")
    return src


def make_video(src, out, size, audio):
    W, H = size
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", audio,
                          "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    n = int(TOTAL * FPS)
    for f in range(n):
        t = f / FPS
        im = src(t)
        if im.size != (W, H):
            im = im.resize((W, H), Image.LANCZOS)
        i, u = line_at(t)
        im = effects(im, t, i, u)
        for a, b, txt, sp in SUBS:
            if a <= t < b:
                draw_sub(im, txt, sp)
                break
        p.stdin.write(im.tobytes())
    p.stdin.close()
    p.wait()


if __name__ == "__main__":
    mode = sys.argv[1]
    mix_audio("/tmp/s5_mix.wav")
    if mode == "preview":
        plan = json.load(open(f"{HERE}/plan_prev.json"))
        make_video(frame_source_preview(plan), sys.argv[2], (540, 960), "/tmp/s5_mix.wav")
    else:
        make_video(frame_source_final(sys.argv[3]), sys.argv[2], (1080, 1920), "/tmp/s5_mix.wav")
