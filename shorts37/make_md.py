# -*- coding: utf-8 -*-
"""대본.md 만들기: 머리말 + story.py 의 줄 표."""
import os

from story import LINES

N = dict(narr="영(내레이션)", yo="영", lk="루카", pr="교장 선생님", sd="병사", hg="허기")
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = "/mnt/project-files/37편_측정기가_고장_난_줄_알았다/"
os.makedirs(OUT, exist_ok=True)
t = open(os.path.join(HERE, "대본_머리말.md"), encoding="utf8").read()
t += "".join("| %d | %s | %s |\n" % (i + 1, N[ln["spk"]], ln["cap"]) for i, ln in enumerate(LINES))
open(OUT + "대본.md", "w", encoding="utf8").write(t)
print(len(LINES))
