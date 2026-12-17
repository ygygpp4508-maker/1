# -*- coding: utf-8 -*-
"""Preview for approval: a few frames per beat at low res (final shadows), plus one short moving stretch,
with the subtitles / receipt / colour words composited -> contact sheets + a slideshow mp4.

usage: python preview.py <engine_root> <clip_name> <fonts_dir> <out_dir> [per_beat=2] [moving=beat:frames]
"""
import importlib.util
import json
import os
import subprocess
import sys

from PIL import Image

import overlay as O

RES = "360x640"


def main():
    eng, name, fonts, out = sys.argv[1:5]
    per = int(sys.argv[5]) if len(sys.argv) > 5 else 2
    moving = sys.argv[6] if len(sys.argv) > 6 else None
    clip = os.path.join(eng, "bounce", "clips", name)
    sys.path.insert(0, os.path.join(eng, "bounce", "tools"))
    import plan_story
    FPS, SEGS, frames_of, _ = plan_story.load(clip)
    meta = json.load(open(os.path.join(clip, "subs.json"), encoding="utf8"))
    O.init(clip, fonts, meta["title"], meta["subs"])
    os.makedirs(out, exist_ok=True)
    pv = os.path.join(out, "frames")
    os.makedirs(pv, exist_ok=True)
    jobs = []                                        # (seg, local_from, local_to)
    for i, seg in enumerate(SEGS):
        f0, f1 = frames_of(seg[1], seg[2])
        n = f1 - f0
        picks = sorted({max(1, min(n, int(round(n * u)))) for u in ([0.3, 0.8] if per == 2 else [0.5])})
        jobs += [(i, a, a, f0) for a in picks]
    if moving:
        b, k = moving.split(":")
        b, k = int(b), int(k)
        f0, f1 = frames_of(SEGS[b][1], SEGS[b][2])
        st = max(1, (f1 - f0) // 2 - k // 2)
        jobs.append((b, st, st + k - 1, f0))
    seq = []
    for (i, a, z, f0) in jobs:
        d = os.path.join(out, "seg%02d_%d" % (i, a))
        if not all(os.path.exists(os.path.join(d, "frames", "%04d.png" % f)) for f in range(a, z + 1)):
            subprocess.run([sys.executable, os.path.join(eng, "bounce", "run.py"), os.path.join(clip, "story.py"),
                            "--res", RES, "--samples", "4", "--quality", "final", "--sheet-only",
                            "--frames", "%d-%d" % (a, z), "--out", d], env=dict(os.environ, SEG=str(i)),
                           capture_output=True, text=True)
        for f in range(a, z + 1):
            seq.append((i, os.path.join(d, "frames", "%04d.png" % f), f0 + f, z > a))
        print("seg", i, a, z, flush=True)
    imgs = []
    for k, (i, src, g, mov) in enumerate(seq):
        if not os.path.exists(src):
            print("missing", src)
            continue
        os.makedirs(os.path.join(clip, "frames"), exist_ok=True)
        tmp = os.path.join(clip, "frames", "%04d.png" % g)
        Image.open(src).save(tmp)
        buf = O.frame(g)
        im = Image.frombytes("RGB", (O.W, O.H), buf)
        p = os.path.join(pv, "%03d.jpg" % k)
        im.resize((540, 960), Image.LANCZOS).save(p, quality=88)
        imgs.append((i, p, mov))
    # contact sheets: 12 per sheet
    small = [Image.open(p).resize((270, 480)) for _, p, mov in imgs if not mov]
    for s in range(0, len(small), 12):
        sheet = Image.new("RGB", (270 * 6, 480 * 2), "black")
        for j, im in enumerate(small[s:s + 12]):
            sheet.paste(im, ((j % 6) * 270, (j // 6) * 480))
        sheet.save(os.path.join(out, "sheet_%d.jpg" % (s // 12 + 1)), quality=88)
    # slideshow: stills 0.6 s each, the moving stretch at 24 fps
    lst = os.path.join(out, "list.txt")
    with open(lst, "w") as f:
        for i, p, mov in imgs:
            f.write("file '%s'\nduration %s\n" % (p, "0.0417" if mov else "0.6"))
        f.write("file '%s'\n" % imgs[-1][1])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-vf", "fps=24,format=yuv420p",
                    "-c:v", "libx264", "-crf", "20", os.path.join(out, "preview.mp4")], check=True)
    print("frames", len(imgs))


if __name__ == "__main__":
    main()
