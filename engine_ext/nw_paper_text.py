# -*- coding: utf-8 -*-
"""25편 신문 제목 배치: 글자마다 (글자, x 시작, x 배율, z 시작, z 배율). 지면 그림과 3D 글자가 같은 자리를 쓰게 한 곳에 둠."""


def layout(G, body, x0, x1, z0, z1, space=0.32, gap=0.05):
    lo = min(G[c]["b"][1] for c in body if c not in " ,")
    hi = max(G[c]["b"][3] for c in body if c not in " ,")
    w, items = 0.0, []
    for c in body:
        if c == " ":
            w += space
            continue
        b = G[c]["b"]
        items.append((c, w - b[0]))
        w += b[2] - b[0] + gap
    w -= gap
    sz = (z1 - z0) / (hi - lo)
    sx = min((x1 - x0) / w, sz * 1.25)                      # 짧은 줄은 너무 넓게 늘이지 않고 가운데로
    ox = (x0 + x1) / 2 - w * sx / 2
    return [(c, ox + a * sx, sx, z0 - lo * sz, sz) for c, a in items]
