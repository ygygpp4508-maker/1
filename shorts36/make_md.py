# -*- coding: utf-8 -*-
"""대본.md 만들기: 머리말 + story.py 의 줄 표."""
import os

from story import LINES

N = dict(narr="새봄(내레이션)", sb="새봄", br="보리", bf="보리 인형", cp="강 대장", cf="대장 인형", sf="새봄 인형", wl="벽 글씨")
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = "/mnt/project-files/36편_밤마다_한_명이_가짜로_바뀌는_대피소/"
os.makedirs(OUT, exist_ok=True)
t = open(os.path.join(HERE, "대본_머리말.md"), encoding="utf8").read()
t += "".join("| %d | %s | %s |\n" % (i + 1, N[ln["spk"]], ln["cap"]) for i, ln in enumerate(LINES))
open(OUT + "대본.md", "w", encoding="utf8").write(t)
print(len(LINES))
