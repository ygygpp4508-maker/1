# -*- coding: utf-8 -*-
"""10편 표정 (9편 make_faces_ng 의 현실감 얼굴을 그대로 쓰고, 마법학교 인물 + 새 표정 몇 개를 더함).

    python make_faces_wz.py <engine_root> [sheet.jpg]
-> assets/generated/faces/wz_<사람>_<표정>.png
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_faces_ng as NG  # noqa: E402
from make_faces_ng import Face, EXPR  # noqa: E402


def X_determined(f):      # 결의 (각성 직전, 보스를 노려봄)
    f.brows(inner_down=0.8); f.eyes(open_=0.85, squint=0.25, pupil=0.9); f.nose(); f.cheeks(20); f.mouth(w=0.85)


def X_smug(f):            # 우쭐 (S등급 학생, 놀리는 아이들)
    f.brows(raise_=0.3); f.eyes(open_=0.7, squint=0.4, look=(0.3, 0)); f.nose(); f.cheeks(30); f.mouth(smile=0.8, w=1.0)


def X_laugh(f):           # 크게 비웃음 / 웃음
    f.brows(raise_=0.4); f.eyes(open_=0.5, squint=0.7); f.nose(); f.cheeks(80); f.mouth(open_=0.55, smile=1.2)


def X_cold(f):            # 냉정 (세라핀)
    f.brows(inner_down=0.25); f.eyes(open_=0.75, squint=0.2, pupil=0.95); f.nose(); f.cheeks(10); f.mouth(w=0.8)


def X_awe(f):             # 경외 (지팡이들이 고개를 숙일 때 군중)
    f.brows(raise_=0.9, inner_up=0.3); f.eyes(open_=1.15, wide=0.4, pupil=1.1); f.nose(); f.cheeks(35); f.mouth(open_=0.3, w=0.75)


def X_ashamed(f):         # 창피함 (F등급, 귀가 빨개짐)
    f.brows(inner_up=0.7); f.eyes(open_=0.7, look=(0.2, 0.6), lid_tilt=0.3); f.nose(); f.cheeks(120, col="#e06a6a"); f.mouth("sad", w=0.8)


def X_grit(f):            # 이 악물기 (밤 연습, 버티기)
    f.brows(inner_down=0.9); f.eyes(open_=0.6, squint=0.6); f.nose(); f.cheeks(45); f.mouth(open_=0.12, w=1.0)
    f.sweat()


def X_wry(f):             # 피식 (세라핀 엔딩)
    f.brows(raise_=0.25); f.eyes(open_=0.8, squint=0.3); f.nose(); f.cheeks(55); f.mouth(smile=0.7, w=0.95)


NEW = {k[2:]: v for k, v in globals().items() if k.startswith("X_")}
ALL = dict(EXPR, **NEW)

PEOPLE = {
    "lian": dict(iris="#4a3020", brow="#3a2618", lip="#c47468", seed=21, keys=list(ALL)),
    "sera": dict(iris="#5f86b0", brow="#a9aeb8", lip="#d0807a", seed=22,
                 keys="neutral cold smug shock fear terror scream determined grit wry smile awe worried".split()),
    "elder": dict(iris="#3a2a20", brow="#c8c4bc", lip="#a8665e", seed=23, old=True,
                  keys="neutral smile worried shock fear awe cold".split()),
    "kid": dict(iris="#3e2c20", brow="#2a2018", lip="#d07a72", seed=24,
                keys="neutral smile laugh smug shock fear terror awe scream worried".split()),
    "adult": dict(iris="#3e2c20", brow="#2a2018", lip="#a8645c", seed=25,
                  keys="neutral smile laugh smug shock fear terror awe scream worried determined".split()),
}


def main():
    eng = sys.argv[1]
    out = os.path.join(eng, "assets", "generated", "faces")
    os.makedirs(out, exist_ok=True)
    names = []
    for who, spec in PEOPLE.items():
        for k in spec["keys"]:
            f = Face(spec)
            if spec.get("old"):
                f.wrinkles()
            ALL[k](f)
            nm = "wz_%s_%s" % (who, k)
            f.save(os.path.join(out, nm + ".png"))
            names.append(nm)
            print(nm, flush=True)
    if len(sys.argv) > 2:
        NG.sheet(out, sys.argv[2], [n for n in names if n.startswith("wz_lian_")][:18] +
                 ["wz_sera_cold", "wz_sera_wry", "wz_elder_neutral", "wz_kid_laugh", "wz_adult_awe", "wz_sera_scream"])


if __name__ == "__main__":
    main()
