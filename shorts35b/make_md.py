# -*- coding: utf-8 -*-
"""대본.md 만들기: 머리말 + story.py 의 줄 표."""
import os

from story import LINES

N = dict(narr="은찬(내레이션)", ec="은찬", nn="소라", pr="교장 선생님", cl="청소 로봇", kd="반 친구")
HERE = os.path.dirname(os.path.abspath(__file__))
t = open(os.path.join(HERE, "대본_머리말.md"), encoding="utf8").read()
t += "".join("| %d | %s | %s |\n" % (i + 1, N[ln["spk"]], ln["cap"]) for i, ln in enumerate(LINES))
open("/mnt/project-files/35편_인간은_나_하나뿐인_로봇_학교/대본.md", "w", encoding="utf8").write(t)
print(len(LINES))
