# -*- coding: utf-8 -*-
"""36편 흙인형 표정: 새 표정 세트(make_faces_rb.py)를 그대로 그리되, 뜬 눈의 눈동자만 따뜻한 호박색으로 (정체를 밝힌 뒤 장면용).
    python fk_faces.py <engine_root>   -> faces/fk_doll_<표정>[_t|_b].png   (make_faces_rb.py 를 먼저 돌릴 필요 없음)
"""
import os
import sys
from multiprocessing import Pool

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_faces_rb as RB  # noqa: E402

AMBER, GLOW = (217, 124, 30, 255), (255, 192, 84, 255)
_fill = RB.Face.fill


def fill(self, pts, col, *a):
    if a and col == RB.INK:                                       # 눈동자: 짙은 테 + 호박색 + 아래쪽 밝은 빛 + 동공
        P = np.array(pts, float)
        c = P.mean(0)
        k = lambda q, dy=0.0: (P - c) * q + c + [0, dy]
        h = np.ptp(P[:, 1])
        _fill(self, pts, col, *a)
        _fill(self, k(0.86), AMBER, *a)
        _fill(self, k(0.62, h * 0.1), GLOW, *a)
        return _fill(self, k(0.44, -h * 0.02), col, *a)
    return _fill(self, pts, col, *a)


RB.Face.fill = fill


def one(a):
    d, k, src, v = a
    RB.draw(src, v).save(os.path.join(d, "fk_doll_%s%s.png" % (k, "_" + v if v else "")))


if __name__ == "__main__":
    d = os.path.join(sys.argv[1], "assets", "generated", "faces")
    L = [(d, k, s, v) for k, s in [(k, k) for k in RB.E] + list(RB.ALIAS.items()) for v in ("", "t", "b")]
    with Pool(min(4, os.cpu_count())) as p:
        p.map(one, L, chunksize=2)
    print("fk_doll faces:", len(L))
