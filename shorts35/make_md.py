# -*- coding: utf-8 -*-
"""대본.md 만들기: 머리말 + story.py 의 줄 표."""
import os

from story import LINES

N = dict(narr="지한(내레이션)", jh="지한", ru="노란 우비 꼬마(루아)", r2="루아(열한 살)", nd="국숫집 아주머니", mom="엄마", sys="관리자 제로")
HERE = os.path.dirname(os.path.abspath(__file__))
t = open(os.path.join(HERE, "대본_머리말.md"), encoding="utf8").read()
t += "".join("| %d | %s | %s |\n" % (i + 1, N[ln["spk"]], ln["cap"]) for i, ln in enumerate(LINES))
open("/mnt/project-files/35편_접속을_끊을_수_없는_게임/대본.md", "w", encoding="utf8").write(t)
print(len(LINES))
