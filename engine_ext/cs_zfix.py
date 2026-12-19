# -*- coding: utf-8 -*-
"""반짝임(z-fighting) 제거 (11편 4차): 같은 부위에 붙은 액세서리(머리카락·옷 조각) 면이 몸 면과 같은 평면에 겹치면
그 액세서리 꼭짓점을 바깥(면 법선 쪽)으로 조금 띄운다.  usage: python cs_zfix.py <engine_root> [avatar ...]"""
import json
import os
import sys

import numpy as np

PUSH = 0.012


def tris(verts, faces):
    V = np.asarray(verts, float)
    F = np.asarray([f[:3] for f in faces if len(f) >= 3], int)
    P = V[F]                                     # (n,3,3)
    n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    L = np.linalg.norm(n, axis=1)
    ok = L > 1e-9
    F, P, n = F[ok], P[ok], n[ok] / L[ok, None]
    return F, n, (n * P[:, 0]).sum(1), P.min(1), P.max(1)


def fix(path):
    d = json.load(open(path))
    parts = d["parts"]
    moved = 0
    for acc in d.get("accessories", []):
        part = parts.get(acc["part"])
        if not part or not acc.get("faces") or not part.get("faces"):
            continue
        Fb, nb, db, lob, hib = tris(part["verts"], part["faces"])
        Fa, na, da, loa, hia = tris(acc["verts"], acc["faces"])
        A = np.asarray(acc["verts"], float)
        push = np.zeros_like(A)
        for k in range(len(Fb)):
            dots = na @ nb[k]
            m = np.abs(dots) > 0.999
            if not m.any():
                continue
            m &= np.abs(da * np.sign(dots) - db[k]) < 0.006
            if not m.any():
                continue
            ov = np.minimum(hia, hib[k]) - np.maximum(loa, lob[k])
            ax = np.argsort(np.abs(nb[k]))[:2]
            m &= (ov[:, ax] > 0.005).all(1)
            for f in Fa[m]:
                push[f] = nb[k] * PUSH
        mm = np.abs(push).sum(1) > 0
        if mm.any():
            A[mm] += push[mm]
            acc["verts"] = A.round(5).tolist()
            moved += int(mm.sum())
    if moved:
        json.dump(d, open(path, "w"))
    return moved


if __name__ == "__main__":
    root = os.path.join(sys.argv[1], "assets", "avatars_classic")
    names = sys.argv[2:] or [n for n in os.listdir(root) if n.startswith("cs_")]
    for n in sorted(names):
        print(n, fix(os.path.join(root, n, "avatar.json")))
