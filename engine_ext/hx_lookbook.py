# -*- coding: utf-8 -*-
"""헤어 시안 50종 인물 만들기: python hx_lookbook.py <eng> [style ...]
각 스타일마다 hx_<style> 아바타 (무지 후드티 + 새 헤어) -> assets/avatars_classic/hx_<style>."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cv_cast as CV  # noqa: E402
import hx_hair as X  # noqa: E402
import ng_hair  # noqa: E402

HOOD = ["#5C6B7A", "#7A5C6B", "#5C7A68", "#7A715C", "#6B5C7A"]


def spec_for(style, i):
    col = X.STYLES[style][3]
    return CV.P("#F1CBA8", None, 300 + i, height=1.0, kind="hoodie", hood=HOOD[i % len(HOOD)], str="#F2EEE4",
                pants="#2E3038", shoe="#F2F2EE", sole="#B8BCC4")


def build(eng, style, i):
    name = "hx_" + style[3:]
    spec = spec_for(style, i)
    CV.MC.build(eng, name, spec)
    out = os.path.join(eng, "assets", "avatars_classic", name)
    av = json.load(open(os.path.join(out, "avatar.json")))
    av["accessories"] = [a for a in av["accessories"] if a.get("name") != "Hair"]
    meshes = X.hair(style, 300 + i)
    col = X.STYLES[style][3]
    dark = lambda h: CV.hexc(h).mean() < 120
    accs = []
    if col[0] == "ombre":
        X.color_texture(os.path.join(out, "hair.png"), col[1], col[2], seed=300 + i, contrast=0.45)
        accs.append(("main", "hair.png", "#FFFFFF"))
    else:
        ng_hair.strand_texture(os.path.join(out, "hair.png"), seed=300 + i, contrast=0.6 if dark(col[1]) else 0.25)
        accs.append(("main", "hair.png", col[1]))
        if col[0] == "two":
            ng_hair.strand_texture(os.path.join(out, "hair2.png"), seed=400 + i, contrast=0.6 if dark(col[2]) else 0.25)
            accs.append(("accent", "hair2.png", col[2]))
    for k, (grp, tex, tint) in enumerate(accs):
        if grp not in meshes:
            continue
        av["accessories"].insert(k, dict(id="%s_h%d" % (name, k), name="Hair" if k == 0 else "Hair2", part="Head",
                                         texture=tex, tint=[float(v) for v in CV.hexc(tint) / 255.0], **meshes[grp]))
    json.dump(av, open(os.path.join(out, "avatar.json"), "w"))
    print("built", name, flush=True)


if __name__ == "__main__":
    eng = sys.argv[1]
    names = list(X.STYLES)
    for st in (sys.argv[2:] or names):
        build(eng, st, names.index(st))
