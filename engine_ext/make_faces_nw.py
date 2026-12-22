# -*- coding: utf-8 -*-
"""25편 표정: 원래 쓰던 만화 표정 스타일 (make_faces_dr.py 와 같은 대응표). 새 표정을 만들지 않고 이름만 붙여 복사.

    python make_faces_nw.py <engine_root> [sheet.jpg]
-> assets/generated/faces/nw_<사람>_<표정>.png   사람: eun, soi, mayor (주연), extra (나머지)
"""
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from make_faces_cv import MAP  # noqa: E402
from make_faces_dr import KEYS  # noqa: E402

PEOPLE = ("eun", "soi", "mayor", "extra")


def main():
    eng = sys.argv[1]
    d = os.path.join(eng, "assets", "generated", "faces")
    if not all(os.path.exists(os.path.join(d, MAP[k] + ".png")) for k in KEYS):
        subprocess.run([sys.executable, os.path.join(HERE, "make_faces.py"), eng], check=True)
    for who in PEOPLE:
        for k in KEYS:
            shutil.copyfile(os.path.join(d, MAP[k] + ".png"), os.path.join(d, "nw_%s_%s.png" % (who, k)))
    print("nw faces:", len(PEOPLE) * len(KEYS), "->", d)
    if len(sys.argv) > 2:
        import make_faces_ng as NG
        NG.sheet(d, sys.argv[2], ["nw_eun_" + k for k in KEYS])


if __name__ == "__main__":
    main()
