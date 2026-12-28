# -*- coding: utf-8 -*-
"""대본.md 만들기: 머리말 + story.py 의 줄 표."""
import os

from story import LINES

N = dict(narr="로안(내레이션)", ro="로안", kn="방패 기사 브람", so="병사 보리", ge="대장 갈고")
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = "/mnt/project-files/39편_방패만_100개_든_기사/"
os.makedirs(OUT, exist_ok=True)
t = open(os.path.join(HERE, "대본_머리말.md"), encoding="utf8").read()
t += "".join("| %d | %s | %s |\n" % (i + 1, N[ln["spk"]], ln["cap"]) for i, ln in enumerate(LINES))
open(OUT + "대본.md", "w", encoding="utf8").write(t)
print(len(LINES))
