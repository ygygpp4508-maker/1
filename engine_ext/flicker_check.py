# -*- coding: utf-8 -*-
"""반짝임(깜빡임) 점검: 앞·뒤 프레임을 광학 흐름(DIS)으로 지금 프레임에 맞춰 옮긴 평균과 지금 프레임의 차이를 본다.
카메라 움직임은 흐름이 지워 주고, 면 겹침·가는 무늬 깜빡임처럼 '움직임으로 설명 안 되는 밝기 튐'만 남는다.
같은 자리가 여러 프레임에서 튀면 빨갛게 표시.

    python flicker_check.py <frames_dir> <out.jpg> [threshold 0..255]

출력: 왼쪽 가운데 프레임, 오른쪽 그 위에 깜빡임 지도 (빨강 = 여러 프레임에서 튄 곳). 콘솔에 프레임별 튄 화소 수.
"""
import glob
import sys

import numpy as np
from PIL import Image

d, out = sys.argv[1], sys.argv[2]
TH = float(sys.argv[3]) if len(sys.argv) > 3 else 40.0
fs = sorted(glob.glob(d + "/*.png"))
ims = [np.asarray(Image.open(f).convert("L"), dtype=np.float32) for f in fs]
cnt = np.zeros_like(ims[0])
peak = np.zeros_like(ims[0])
per = []
import cv2  # noqa: E402
from scipy.ndimage import grey_erosion  # noqa: E402
dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
u8 = [np.clip(im, 0, 255).astype(np.uint8) for im in ims]
hh, ww = ims[0].shape
gx, gy = np.meshgrid(np.arange(ww, dtype=np.float32), np.arange(hh, dtype=np.float32))


def warp_to(i, j):
    fl = dis.calc(u8[i], u8[j], None)
    return cv2.remap(ims[j], gx + fl[..., 0], gy + fl[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


for i in range(1, len(ims) - 1):
    a_, b_ = warp_to(i, i - 1), warp_to(i, i + 1)
    D = np.minimum(np.abs(ims[i] - (a_ + b_) / 2), np.minimum(np.abs(ims[i] - a_), np.abs(ims[i] - b_)) * 1.0)
    De = grey_erosion(D, size=(2, 2))
    hit = De > TH
    cnt += hit
    peak = np.maximum(peak, De)
    per.append(int(hit.sum()))
mid = np.asarray(Image.open(fs[len(fs) // 2]).convert("RGB"), dtype=np.float32)
heat = mid * 0.35
r = np.clip(cnt / 3.0, 0, 1)
heat[..., 0] = np.maximum(heat[..., 0], r * 255)
heat[..., 1] *= (1 - r)
heat[..., 2] *= (1 - r)
both = np.concatenate([mid, heat], axis=1).astype(np.uint8)
Image.fromarray(both).resize((both.shape[1] // 2, both.shape[0] // 2)).save(out, quality=90)
print("frames", len(fs), "hits/frame", per)
print("pixels hit in >=3 frames:", int((cnt >= 3).sum()), " max hit count:", int(cnt.max()), " peak:", float(peak.max()))
ys, xs = np.nonzero(cnt >= 3)
if len(ys):
    print("hot box (x0,y0,x1,y1):", int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))
