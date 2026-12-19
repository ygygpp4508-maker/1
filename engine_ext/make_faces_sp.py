# -*- coding: utf-8 -*-
"""14편 현실감 표정 (9편 make_faces_ng 얼굴 그리기 + 10편·13편 표정, 전부 자체 그림, 상업용 OK).

    python make_faces_sp.py <engine_root> [sheet.jpg]
-> assets/generated/faces/sp_<사람>_<표정>.png   (사람: noah, byeol, ma, pan, kid, adult)

판 할아버지는 13편 할아버지 눈(OldFace) + 주름 + 굵은 흰 눈썹, 마 회장은 굵고 짙은 눈썹 + 살짝 처진 눈두덩(심술).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_faces_ng as NG  # noqa: E402
import make_faces_nj as NJ  # noqa: E402
from make_faces_ng import Face  # noqa: E402

ALL = dict(NJ.ALL)


def X_struggle(f):        # 숨 막힘 (산소 부족): 찡그린 눈 + 벌린 입 + 땀
    f.brows(inner_up=0.8, inner_down=0.2); f.eyes(open_=0.55, squint=0.5, lid_tilt=0.3); f.nose(); f.cheeks(30)
    f.mouth(open_=0.45, w=0.85); f.sweat()


def X_proud(f):           # 뿌듯한 미소 (해냈다)
    f.brows(raise_=0.35); f.eyes(open_=0.75, squint=0.45); f.nose(); f.cheeks(70); f.mouth(smile=1.0, w=1.0)


def X_tearsmile(f):       # 눈물 머금은 미소
    f.brows(inner_up=0.6); f.eyes(open_=0.7, squint=0.35, wet=True); f.nose(); f.cheeks(80); f.mouth(smile=0.8, w=0.95)
    f.tears(0.6)


ALL.update(struggle=X_struggle, proud=X_proud, tearsmile=X_tearsmile)


class MaFace(NJ.OldFace):
    """중년 남자 눈 (바깥 속눈썹 없음, 가는 윗눈꺼풀) + 굵고 짙은 눈썹. 주름은 안 그림."""
    def brows(self, y=366, **kw):
        kw.setdefault("thick", 1.6)
        Face.brows(self, y, **kw)


class BoyFace(NJ.OldFace):
    """소년 눈: 바깥 속눈썹 없이 (여성스러워 보이지 않게), 눈썹은 보통 굵기."""
    def brows(self, y=372, **kw):
        kw.setdefault("thick", 1.15)
        Face.brows(self, y, **kw)


_MAIN = "neutral smile worried shock fear determined grit cry teary calm_sad awe struggle proud tearsmile sleep pain".split()
PEOPLE = {
    "noah": (BoyFace, dict(iris="#4a3222", brow="#2a1e16", lip="#c47468", seed=141), _MAIN + ["scream", "eyes_closed_tight"]),
    "byeol": (Face, dict(iris="#3e2a1e", brow="#2a1a12", lip="#d07a72", seed=142), _MAIN + ["scream"]),
    "ma": (MaFace, dict(iris="#2e2018", brow="#1e1612", lip="#a8645c", seed=143),
           "neutral smug laugh cold shock fear terror struggle worried ashamed scream".split()),
    "pan": (NJ.OldFace, dict(iris="#3a2a20", brow="#eeece6", lip="#a8665e", seed=144, old=True, tired=True),
            "neutral smile worried shock determined calm_sad longing proud struggle sleep".split()),
    "kid": (Face, dict(iris="#3e2c20", brow="#2a2018", lip="#d07a72", seed=150),
            "neutral smile laugh shock fear cry struggle awe worried sleep cheer".split()),
    "adult": (Face, dict(iris="#3e2c20", brow="#2a2018", lip="#a8645c", seed=160),
              "neutral smile shock fear worried angry_cold awe struggle cheer".replace("angry_cold", "cold").split()),
}


def main():
    eng = sys.argv[1]
    out = os.path.join(eng, "assets", "generated", "faces")
    os.makedirs(out, exist_ok=True)
    names = []
    only = os.environ.get("ONLY", "").split()
    for who, (cls, spec, keys) in PEOPLE.items():
        if only and who not in only:
            continue
        for k in keys:
            f = cls(spec)
            if spec.get("old"):
                f.wrinkles(1.1)
            ALL[k](f)
            nm = "sp_%s_%s" % (who, k)
            f.save(os.path.join(out, nm + ".png"))
            names.append(nm)
    print("faces", len(names))
    if len(sys.argv) > 2:
        NG.sheet(out, sys.argv[2], [n for n in names if n.startswith("sp_noah_")][:12] +
                 ["sp_byeol_neutral", "sp_byeol_worried", "sp_byeol_smile", "sp_ma_smug", "sp_ma_laugh", "sp_ma_struggle",
                  "sp_pan_neutral", "sp_pan_smile", "sp_pan_proud", "sp_kid_struggle", "sp_kid_cheer", "sp_adult_shock"])


if __name__ == "__main__":
    main()
