# -*- coding: utf-8 -*-
"""표정 그림의 눈을 가로지르던 1~3px 흰 줄(원본 이어 붙인 자국)을 위아래 검은 선으로 메움. usage: fix_face_lines.py <eng>"""
import glob
import sys

import numpy as np
from PIL import Image

for f in sorted(glob.glob(sys.argv[1] + "/assets/generated/faces/cl_*.png")):
    a = np.array(Image.open(f).convert("RGBA"))
    dark = (a[..., :3].max(2) < 70) & (a[..., 3] > 200)
    white = (a[..., :3].min(2) > 150) | (a[..., 3] < 120)
    n = 0
    for g in (1, 2, 3):                                 # 두께 g 의 가로 흰 줄: 바로 위와 바로 아래가 모두 검정
        for y in range(1, a.shape[0] - g - 1):
            m = dark[y - 1] & dark[y + g] & white[y:y + g].all(0)
            if m.sum() >= 12:
                a[y:y + g, m] = a[y - 1, m]
                n += int(m.sum())
    if n:
        Image.fromarray(a).save(f)
        print(f.split("/")[-1], n)
