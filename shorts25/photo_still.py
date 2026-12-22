# -*- coding: utf-8 -*-
"""45번 장면: "신문 속 그 사진이었다." 찍힌 사진 한 장으로 멈춰 보여 줌 (흰 테두리 인화 사진, 아주 천천히 다가감).

usage: python photo_still.py <still_1080x1920.png> <out.mp4> <frames>
"""
import subprocess
import sys

import cv2
import numpy as np

src, out, N = sys.argv[1], sys.argv[2], int(sys.argv[3])
W, H, B = 1080, 1920, 34
im = cv2.imread(src)
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "720x1280", "-r", "24", "-i", "-",
                      "-c:v", "libx264", "-crf", "10", "-preset", "slow", "-pix_fmt", "yuv444p", out], stdin=subprocess.PIPE)
for f in range(N):
    z = 1.0 + 0.04 * f / (N - 1)
    M = np.float32([[z, 0, W / 2 * (1 - z)], [0, z, 1000 * (1 - z)]])
    a = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    for s in (np.s_[:B], np.s_[H - B:], np.s_[:, :B], np.s_[:, W - B:]):
        a[s] = (236, 245, 250)
    k = max(0.0, 0.7 * (1 - f / 6.0))                          # 셔터 빛이 부드럽게 한 번 사라짐
    if k:
        a = cv2.addWeighted(a, 1 - k, np.full_like(a, 255), k, 0)
    p.stdin.write(cv2.resize(a, (720, 1280), interpolation=cv2.INTER_AREA).tobytes())
p.stdin.close()
sys.exit(p.wait())
