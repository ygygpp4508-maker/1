# -*- coding: utf-8 -*-
"""100프레임 미리보기: 장면마다 몇 장씩 렌더한 프레임(/tmp/pv/<seg>/frames)에 자막을 얹고,
실제 시간 순서대로 이어 붙인 미리보기 영상(내레이션 + 음악) + 대표 장면 jpg 를 만든다.

usage: python preview.py <engine_root> <clip_name> <pv_dir> <fonts_dir> <out_dir>
"""
import glob
import os
import subprocess
import sys

from PIL import Image

import overlay as O

eng, name, pv, fonts, out = sys.argv[1:6]
clip = os.path.join(eng, "bounce", "clips", name)
sys.path.insert(0, os.path.join(eng, "bounce", "tools"))
import json
import plan_story  # noqa: E402

FPS, SEGS, frames_of, _ = plan_story.load(clip)
meta = json.load(open(os.path.join(clip, "subs.json"), encoding="utf8"))
O.NOTE, O.PLUS = {}, {}
O.ctx.update(clip=clip, fonts=fonts, title=meta["title"], subs=meta["subs"], ev=O.timeline(meta["subs"]))
fdir = os.path.join(out, "frames")
os.makedirs(fdir, exist_ok=True)
items = []
for i, (nm, t0, t1, set_name, _) in enumerate(SEGS):
    f0, _f1 = frames_of(t0, t1)
    for p in sorted(glob.glob(os.path.join(pv, str(i), "frames", "*.png"))):
        k = int(os.path.basename(p)[:4])
        items.append((f0 + k, p, i))
items.sort()
lst = []
for j, (n, p, i) in enumerate(items):
    # overlay.frame reads <clip>/frames/%04d.png: point it at this preview frame
    t = (n - 1) / FPS
    im = Image.open(p).convert("RGB").resize((O.W, O.H), Image.LANCZOS).convert("RGBA")
    O.top_caption(im, t)
    for t0, t1, txt, _ in O.ctx["ev"]:
        if t0 <= t < t1:
            O.stroke_text(im, (O.W // 2, O.SUB_Y), txt, 92, (255, 255, 255), O.SUB_SW)
            break
    q = os.path.join(fdir, "%03d.jpg" % j)
    im.convert("RGB").save(q, quality=88)
    lst.append((t, q))
last = max(s["t1"] for s in meta["subs"])                 # 9편: 끝은 검은 화면으로
blk = os.path.join(fdir, "zz_black.jpg")
Image.new("RGB", (O.W, O.H), (0, 0, 0)).save(blk, quality=88)
lst = [x for x in lst if x[0] < last + O.FADE_AFTER + 0.6] + [(last + O.FADE_AFTER + 0.6, blk)]
with open(os.path.join(out, "list.txt"), "w") as f:
    for j, (t, q) in enumerate(lst):
        nxt = lst[j + 1][0] if j + 1 < len(lst) else 165.0
        f.write("file '%s'\nduration %.3f\n" % (q, max(0.05, nxt - t)))
    f.write("file '%s'\n" % lst[-1][1])
total = 165.0
mp4 = os.path.join(out, "미리보기_100프레임.mp4")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(out, "list.txt"),
                "-i", os.path.join(clip, "audio", "vo.wav"), "-i", os.path.join(clip, "audio", "music.wav"),
                "-filter_complex", "[2:a]volume=0.35[m];[1:a][m]amix=inputs=2:normalize=0[a]", "-map", "0:v", "-map", "[a]",
                "-vf", "scale=540:960,fps=24,format=yuv420p", "-c:v", "libx264", "-crf", "26", "-c:a", "aac", "-b:a", "128k",
                "-t", "%.2f" % total, mp4], check=True)
print("frames", len(lst), "->", mp4)
