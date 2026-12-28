# -*- coding: utf-8 -*-
"""대본.md 만들기: 머리말 + story.py 의 줄 표."""
import os

from story import LINES

N = dict(narr="허풍(내레이션)", sb="사부 허풍", sl="제자 바우", sj="산적 두목", hk="호랑 대왕", aj="구경꾼 아주머니")
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = "/mnt/project-files/40편_도둑_100명이_갇힌_금고/"
os.makedirs(OUT, exist_ok=True)
t = open(os.path.join(HERE, "대본_머리말.md"), encoding="utf8").read()
t += "".join("| %d | %s | %s |\n" % (i + 1, N[ln["spk"]], ln["cap"]) for i, ln in enumerate(LINES))
open(OUT + "대본.md", "w", encoding="utf8").write(t)
print(len(LINES))
