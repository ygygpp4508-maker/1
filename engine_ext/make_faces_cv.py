# -*- coding: utf-8 -*-
"""17편 표정 (14·15편과 같은 현실감 표정 스타일: make_faces_ng 얼굴 그리기 + make_faces_sp/gm 표정. 새 스타일로 바꾸지 않음.
전부 자체 그림, 상업용 OK).

    python make_faces_cv.py <engine_root> [sheet.jpg]
-> assets/generated/faces/cv_<사람>_<표정>.png
   사람: doha, serin, mask (주연), extra (택시·배달·대학생·할아버지), cop (경찰), mom (세린 엄마)
   whisper = 쉿 (눈 크게, 입술을 작게 오므림. 손가락은 연출 포즈)
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_faces_ng as NG  # noqa: E402
import make_faces_nj as NJ  # noqa: E402
import make_faces_sp as SPF  # noqa: E402
import make_faces_gm as GMF  # noqa: E402
from make_faces_ng import Face  # noqa: E402

ALL = dict(GMF.ALL)


def X_shh(f):             # 쉿: 눈썹 살짝 올리고 눈 크게, 입술을 작게 오므림
    f.brows(raise_=0.25, inner_up=0.2); f.eyes(open_=1.05, wide=0.25); f.nose(); f.cheeks(25); f.mouth(open_=0.09, w=0.42)


ALL.update(whisper=X_shh)

_MAIN = ("neutral smile laugh proud worried fear shock teary cry pain grit determined scream awe smug cold calm_sad "
         "sleep whisper").split()
PEOPLE = {
    "doha": (SPF.BoyFace, dict(iris="#3a3a44", brow="#3a3e48", lip="#c47468", seed=171), _MAIN),
    "serin": (Face, dict(iris="#4a2e1e", brow="#3a2418", lip="#d47a72", seed=172), _MAIN),
    "mask": (SPF.MaFace, dict(iris="#24201c", brow="#141210", lip="#a8645c", seed=173), _MAIN),
    "extra": (Face, dict(iris="#3e2c20", brow="#2a2018", lip="#b86e66", seed=174),
              "neutral smile laugh worried fear shock awe calm_sad sleep cold proud whisper".split()),
    "cop": (SPF.BoyFace, dict(iris="#2e2420", brow="#1e1814", lip="#b06a60", seed=179),
            "neutral smile determined shock worried cold proud calm_sad awe".split()),
    "mom": (Face, dict(iris="#3a2a20", brow="#2a1e18", lip="#c87870", seed=181),
            "neutral smile worried fear shock teary cry calm_sad laugh awe".split()),
}


def main():
    eng = sys.argv[1]
    out = os.path.join(eng, "assets", "generated", "faces")
    os.makedirs(out, exist_ok=True)
    names = []
    for who, (cls, spec, keys) in PEOPLE.items():
        for k in keys:
            f = cls(spec)
            ALL[k](f)
            nm = "cv_%s_%s" % (who, k)
            f.save(os.path.join(out, nm + ".png"))
            names.append(nm)
    print("faces", len(names))
    if len(sys.argv) > 2:
        NG.sheet(out, sys.argv[2], ["cv_doha_" + k for k in _MAIN] + ["cv_serin_" + k for k in _MAIN] +
                 ["cv_mask_" + k for k in ("neutral", "cold", "smug", "shock", "fear")] +
                 ["cv_extra_smile", "cv_extra_shock", "cv_cop_determined", "cv_cop_smile", "cv_mom_cry", "cv_mom_smile"])


if __name__ == "__main__":
    main()
