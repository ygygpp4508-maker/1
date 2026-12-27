# -*- coding: utf-8 -*-
"""대본.md 만들기: 머리말 + story.py 의 줄 표."""
import os

from story import LINES

N = dict(narr="단잠(내레이션)", dj="단잠", hj="협회장", mr="마루", gs="곰솥", tr="토리")
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = "/mnt/project-files/38편_죽은_척만_하는_최강_헌터/"
os.makedirs(OUT, exist_ok=True)
t = open(os.path.join(HERE, "대본_머리말.md"), encoding="utf8").read()
t += "".join("| %d | %s | %s |\n" % (i + 1, N[ln["spk"]], ln["cap"]) for i, ln in enumerate(LINES))
open(OUT + "대본.md", "w", encoding="utf8").write(t)
print(len(LINES))
