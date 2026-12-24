# -*- coding: utf-8 -*-
"""최종 화면을 토막으로 나눠 굽기: 늦게 오는 장면이 있는 토막만 나중에 굽고 이어 붙임.
usage: python chunks.py <clip_dir> <fonts_dir> <out.mp4> <시작>-<끝> [jobs]     (프레임 번호, 소리 없음)
       python chunks.py join <final_audio.wav> <out.mp4> <토막 mp4 ...>"""
import json
import os
import subprocess
import sys
from multiprocessing import Pool

import overlay as O

if sys.argv[1] == "join":
    audio, out, parts = sys.argv[2], sys.argv[3], sys.argv[4:]
    open(out + ".txt", "w").write("".join("file '%s'\n" % os.path.abspath(p) for p in parts))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", out + ".txt", "-i", audio, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-shortest", "-movflags", "+faststart", out], check=True)
else:
    clip, fonts, out, (a, b) = sys.argv[1], sys.argv[2], sys.argv[3], map(int, sys.argv[4].split("-"))
    meta = json.load(open(os.path.join(clip, "subs.json"), encoding="utf8"))
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (O.W, O.H), "-r", str(O.FPS), "-i", "-", "-c:v", "libx264",
                          "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-video_track_timescale", "12288", out], stdin=subprocess.PIPE)
    with Pool(int(sys.argv[5]) if len(sys.argv) > 5 else 4, initializer=O.init, initargs=(clip, fonts, meta["title"], meta["subs"])) as pool:
        for buf in pool.imap(O.frame, range(a, b + 1), chunksize=8):
            p.stdin.write(buf)
    p.stdin.close()
    p.wait()
    print("done", out, a, b)
