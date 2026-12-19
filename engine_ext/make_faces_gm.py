# -*- coding: utf-8 -*-
"""15편 현실감 표정 (9편 make_faces_ng 얼굴 그리기 + 10·13·14편 표정, 전부 자체 그림, 상업용 OK).

    python make_faces_gm.py <engine_root> [sheet.jpg]
-> assets/generated/faces/gm_<사람>_<표정>.png   (사람: haru, roko, bera, kai, quest, newbie, player, npc)
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_faces_ng as NG  # noqa: E402
import make_faces_nj as NJ  # noqa: E402
import make_faces_sp as SPF  # noqa: E402
from make_faces_ng import Face  # noqa: E402

ALL = dict(SPF.ALL)


def X_wink(f):            # 한쪽 눈 찡긋 (몰래 도와주는 NPC)
    f.brows(raise_=0.3); f.eyes(open_=0.8, squint=0.4); f.nose(); f.cheeks(60); f.mouth(smile=0.9, w=0.95)


ALL.update(wink=X_wink)


class RokoFace(SPF.MaFace):
    """사람 좋은 중년 상인: 굵은 눈썹, 둥근 볼."""
    def brows(self, y=368, **kw):
        kw.setdefault("thick", 1.45)
        Face.brows(self, y, **kw)


_MAIN = "neutral smile laugh cheer proud worried fear shock teary cry pain grit determined scream awe smug cold calm_sad sleep tearsmile".split()
PEOPLE = {
    "haru": (SPF.BoyFace, dict(iris="#3e6a8a", brow="#9a7440", lip="#c87870", seed=151), _MAIN),
    "roko": (RokoFace, dict(iris="#4a3222", brow="#4a2a18", lip="#b06a60", seed=152),
             "neutral smile laugh proud worried fear shock teary calm_sad smug tearsmile cheer".split()),
    "bera": (NJ.OldFace, dict(iris="#3a2a20", brow="#c8c6c0", lip="#b0706a", seed=153, old=True),
             "neutral smile laugh worried fear shock determined calm_sad cheer proud".split()),
    "kai": (SPF.BoyFace, dict(iris="#5a2a22", brow="#4a1418", lip="#c07068", seed=154),
            "neutral smile laugh smug cold shock grit determined scream pain worried awe".split()),
    "quest": (Face, dict(iris="#3a3a6a", brow="#1e2440", lip="#d07a78", seed=155),
              "neutral smile shock fear cheer worried awe laugh".split()),
    "newbie": (Face, dict(iris="#3e2a1e", brow="#1e1612", lip="#d47a72", seed=156),
               "neutral smile determined pain awe worried shock cheer".split()),
    "player": (Face, dict(iris="#3e2c20", brow="#2a2018", lip="#c8786e", seed=160),
               "neutral smile laugh cheer shock grit fear awe worried cold".split()),
    "npc": (Face, dict(iris="#3e2c20", brow="#2a2018", lip="#b86e66", seed=170),
            "neutral smile laugh cheer shock fear worried proud".split()),
}


def main():
    eng = sys.argv[1]
    out = os.path.join(eng, "assets", "generated", "faces")
    os.makedirs(out, exist_ok=True)
    names = []
    for who, (cls, spec, keys) in PEOPLE.items():
        for k in keys:
            f = cls(spec)
            if spec.get("old"):
                f.wrinkles(1.0)
            ALL[k](f)
            nm = "gm_%s_%s" % (who, k)
            f.save(os.path.join(out, nm + ".png"))
            names.append(nm)
    print("faces", len(names))
    if len(sys.argv) > 2:
        NG.sheet(out, sys.argv[2], ["gm_haru_" + k for k in ("neutral", "smile", "shock", "teary", "cry", "determined", "awe", "proud")] +
                 ["gm_roko_smile", "gm_roko_laugh", "gm_roko_calm_sad", "gm_roko_smug", "gm_bera_smile", "gm_bera_laugh",
                  "gm_kai_smug", "gm_kai_grit", "gm_kai_smile", "gm_quest_smile", "gm_newbie_pain", "gm_player_cheer"])


if __name__ == "__main__":
    main()
