# -*- coding: utf-8 -*-
"""30편 마감 손보기 합성: work/fix/<seg>/(ring|tail)NNNN.png 상자를 원본 프레임에 부드러운 가장자리로 얹음 -> 새 프레임.
usage: python fix_comp.py <render_dir> <fix_dir> <out_dir> [seg ...]"""
import json
import os
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image

W, H, F = 720, 1280, 10
ren, fix, out = sys.argv[1:4]
for s in sys.argv[4:] or sorted(os.listdir(fix), key=int):
    d = os.path.join(out, s)
    os.makedirs(d, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "%s/seg_%02d.mp4" % (ren, int(s)), "-start_number", "1", d + "/%04d.png"], check=True)
    js = sorted(f for f in os.listdir(os.path.join(fix, s)) if f.endswith(".json"))
    edge, n = [], 0
    for f in js:
        b = json.load(open(os.path.join(fix, s, f)))
        if not b:
            continue
        x0, x1 = [int(round(v * W)) for v in (b[0], b[2])]
        y0, y1 = [int(round((1 - v) * H)) for v in (b[3], b[1])]
        if x0 > 0: x0 += 2                                          # 상자 맨 가장자리 줄은 버림
        if y0 > 0: y0 += 2
        if x1 < W: x1 -= 2
        if y1 < H: y1 -= 2
        p = os.path.join(d, f[4:8] + ".png")
        old = Image.open(p).convert("RGB")
        new = Image.open(os.path.join(fix, s, f[:-5] + ".png")).convert("RGB").crop((x0, y0, x1, y1))
        w, h = new.size
        gx, gy = np.arange(w), np.arange(h)
        ax = np.minimum(1, np.minimum((gx + 1) / F if x0 > 0 else 1, (w - gx) / F if x1 < W else 1))
        ay = np.minimum(1, np.minimum((gy + 1) / F if y0 > 0 else 1, (h - gy) / F if y1 < H else 1))
        m = np.outer(np.broadcast_to(ay, h), np.broadcast_to(ax, w))
        a, c = np.asarray(old.crop((x0, y0, x1, y1))).astype(np.int16), np.asarray(new).astype(np.int16)
        rim = m < 1
        # 실제로 모양이 바뀐 곳(꼬리 끝, 하트, 크림색 점)만 바꿈: 나머지는 원본 그대로라 이음새가 생기지 않음
        q = (np.abs(a - c).max(2) > 16).astype(np.uint8)
        q = cv2.morphologyEx(q, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
        q = cv2.dilate(q, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)))
        q = cv2.GaussianBlur(q.astype(np.float32), (0, 0), 2.5)
        m = m * np.clip(q * 1.15, 0, 1)
        edge.append(float(np.abs(a - c).max(2)[rim].mean()))
        old.paste(new, (x0, y0), Image.fromarray((m * 255).astype(np.uint8)))
        old.save(p)
        n += 1
    print("seg", s, "boxes", n, "json", len(js), "rim diff mean %.2f max %.2f" % (np.mean(edge or [0]), max(edge or [0])), flush=True)
