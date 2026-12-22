# -*- coding: utf-8 -*-
"""21편 표정: 원래 쓰던 만화 표정 스타일 (14~20편과 같은 대응표, make_faces_cv.py 방식). 새 표정을 만들지 않고
엔진 기본 표정 + make_faces.py 의 kg_ 표정을 이름만 jb_<사람>_<표정>.png 으로 복사.

    python make_faces_hp.py <engine_root> [sheet.jpg]
-> assets/generated/faces/jb_<사람>_<표정>.png
   사람: taeo, king, miru, ren, sage, baker (주연), extra (마을 사람들)
"""
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from make_faces_cv import MAP  # noqa: E402  (원래 표정 대응표 그대로)

KEYS = ("neutral smile laugh proud worried fear shock teary cry pain grit determined scream awe smug cold calm_sad "
        "sleep").split()
PEOPLE = {w: KEYS for w in ("taeo", "king", "miru", "ren", "sage", "baker", "extra")}


def main():
    eng = sys.argv[1]
    d = os.path.join(eng, "assets", "generated", "faces")
    if not all(os.path.exists(os.path.join(d, MAP[k] + ".png")) for k in KEYS):
        subprocess.run([sys.executable, os.path.join(HERE, "make_faces.py"), eng], check=True)
    names = []
    for who, keys in PEOPLE.items():
        for k in keys:
            nm = "jb_%s_%s" % (who, k)
            shutil.copyfile(os.path.join(d, MAP[k] + ".png"), os.path.join(d, nm + ".png"))
            names.append(nm)
    print("jb faces:", len(names), "->", d)
    if len(sys.argv) > 2:
        import make_faces_ng as NG
        NG.sheet(d, sys.argv[2], ["jb_taeo_" + k for k in KEYS])


if __name__ == "__main__":
    main()
