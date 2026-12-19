# -*- coding: utf-8 -*-
"""새로 녹음한 줄(/tmp/vo8b)을 원래 줄 시작 시각에 다시 배치해 vo.wav 를 만든다 (영상은 그대로).
자리에 안 들어가는 줄은 음 높이는 두고 길이만 줄임 (ffmpeg atempo). subs.json 의 줄 끝 시각도 새 길이로 맞춤."""
import json, os, shutil, subprocess, sys
import numpy as np, soundfile as sf
import build_clip as BC

clip, vdir = sys.argv[1], sys.argv[2]
SR = BC.SR
meta_p = os.path.join(clip, "subs.json")
bk = meta_p + ".orig"
if not os.path.exists(bk):
    shutil.copy(meta_p, bk)
    shutil.copy(os.path.join(clip, "audio", "vo.wav"), os.path.join(clip, "audio", "vo.orig.wav"))
meta = json.load(open(bk))
subs = meta["subs"]


def load(i):
    x, sr = sf.read(os.path.join(vdir, "line_%02d.wav" % i), dtype="float32")
    if x.ndim > 1:
        x = x.mean(1)
    if sr != SR:
        n = int(len(x) * SR / sr)
        x = np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.float32)
    g = sum(BC.GAIN.get(t, 0.0) for t in BC.LINES[i]["tag"].split())
    return x * 10 ** (g / 20)


def stretch(x, f):
    p = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                        "-af", "atempo=%.4f" % f, "-f", "f32le", "-"], input=x.astype(np.float32).tobytes(),
                       capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.float32).copy()


vo = np.zeros(int(BC.TOTAL * SR), np.float32)
prev_end = 0.0
rep = []
for i, s in enumerate(subs):
    x = load(i)
    t0 = s["t0"]
    end = subs[i + 1]["t0"] - 0.10 if i + 1 < len(subs) else BC.TOTAL - 1.2
    t0n = max(prev_end + 0.12, t0 - 0.35) if i else 0.2      # 앞 줄과 사이가 넉넉하면 조금 일찍 시작
    t0n = min(t0n, t0)
    avail = end - t0n
    d = len(x) / SR
    f = 1.0
    if d > avail:
        f = d / avail
        x = stretch(x, f)
    st = int(t0n * SR)
    vo[st:st + len(x)] += x[: len(vo) - st]
    s["t0"], s["t1"] = round(t0n, 3), round(t0n + len(x) / SR, 3)
    prev_end = s["t1"]
    rep.append((i, round(d, 2), round(avail, 2), round(f, 3)))
sf.write(os.path.join(clip, "audio", "vo.wav"), vo, SR, subtype="PCM_16")
json.dump(meta, open(meta_p, "w"), ensure_ascii=False, indent=1)
for r in rep:
    print(*r)
print("max tempo", max(r[3] for r in rep))
