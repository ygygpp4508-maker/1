# -*- coding: utf-8 -*-
"""25편 신문 지면 배치 숫자 (nw_paper.py 와 make_nw_paper_art.py 가 같이 씀). 단위 = stud, x 는 화면 왼쪽에서 오른쪽(0..W), z 는 아래에서 위."""
import math
import os
import random

W, H = 9.0, 14.4                 # 신문 전체
PX = 200                         # 그림 1 stud = 200 px
MAST = (13.05, 14.15)            # 제호 "새벽일보" (아래, 위)
TITLE = ((11.6, 12.8), (10.2, 11.4))   # 큰 제목 두 줄
PHOTO = (0.35, 6.3, 4.8, 3.6)   # 사진 (왼쪽, 아래, 폭, 높이) 4:3
TITLE2 = ((3.98, 4.98), )        # 아래 절반 제목
PHOTO2 = (4.45, 0.4, 4.2, 3.15)
CW, CH = 9.0, 10.0               # 구석 기사 확대
CTITLE = ((8.2, 9.3), (6.9, 8.0), (5.6, 6.7))


def tear():
    """찢긴 선 [(x, z)]: 왼쪽에서 오른쪽. 모든 신문 조각이 같은 선을 씀."""
    r = random.Random(25)
    n = 26
    P = []
    for i in range(n + 1):
        x = W * i / n + (r.uniform(-0.09, 0.09) if 0 < i < n else 0)
        P.append((x, 5.62 + 0.20 * math.sin(i * 0.47 + 0.4) + r.uniform(0.03, 0.12) * (1 if i % 2 else -1)))
    return P


TEAR0 = min(z for _, z in tear())   # 위쪽 조각을 바닥에 세울 때 내리는 높이


def bake_hands(d):
    """사진 png 를 손 소품 그림에 붙임 (사진을 바꾼 뒤 다시 실행. 글꼴 필요 없음)."""
    from PIL import Image
    im = Image.open(os.path.join(d, "nw_hand_base.png")).convert("RGB")
    s = im.width / W
    for f, (x, z, w, h) in (("nw_photo.png", PHOTO), ("nw_photo2.png", PHOTO2)):
        p = Image.open(os.path.join(d, f)).convert("RGB").resize((round(w * s), round(h * s)), Image.LANCZOS)
        im.paste(p, (round(x * s), round((H - z - h) * s)))
    im.save(os.path.join(d, "nw_hand_full.png"))


if __name__ == "__main__":
    import sys
    bake_hands(sys.argv[1])
