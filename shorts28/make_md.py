# -*- coding: utf-8 -*-
"""대본.md 와 story.py 를 한 표에서 만듦. usage: python make_md.py"""
import os, re
HERE = os.path.dirname(os.path.abspath(__file__))
D = "/mnt/project-files/28편_해적왕의_보물_상자/대본.md"
NAME = {"narr": "마루(내레이션)", "maru": "마루", "gramp": "할아버지", "cap": "쇠수염 선장", "pir": "다녀온 해적"}
T = """narr|mysterious|10년 전, 온 바다를 누비던 해적왕이 사라졌다.
narr|mysterious|내 보물 상자를 제대로 여는 자가, 다음 해적왕이다. 그 말만 남기고.
narr|calm|그런데 보물섬에 다녀온 해적들은, 전부 쫄딱 젖은 빈손이었다.
pir|shouting|속았어! 보물 같은 건 없어!
narr|calm|나는 마루. 해적선의 막내다. 힘도 없고, 제일 느렸다.
cap|shouting|너 같은 느림보는, 절대 해적왕 못 돼!
narr|warmly|그래도 내 편이 하나 있었다. 다리를 저는, 요리사 할아버지.
narr|warmly|나는 매일 무거운 물통을 대신 들고, 내 빵을 나눠 드렸다.
gramp|softly|마루야. 왜 이 늙은이를 챙기냐.
maru|warmly|혼자 뒤에 있으면, 외롭잖아요.
narr|softly|할아버지는, 한참 동안 말이 없었다.
narr|pause mysterious|마침내 보물섬. 동굴 속엔, 낡은 출렁다리가 있었다.
narr|tense|뚝, 뚝. 다리가, 뒤에서부터 무너졌다.
cap|shouting|뛰어! 느린 늙은이는 버려!
narr|intense|보물은 앞에, 할아버지는 뒤에 있었다. 나는, 뒤로 뛰었다.
maru|shouting|할아버지! 업혀요!
gramp|softly|바보야, 나를 업으면, 보물은 못 가진다.
maru|warmly|괜찮아요. 할아버지가 먼저예요.
narr|calm|우리는 맨 꼴찌로, 마지막 방에 도착했다.
narr|mysterious|못생긴 돌 병사들 너머에, 해적왕의 상자가 있었다.
narr|mysterious|선장이 뚜껑을 열었다. 안엔, 쪽지 한 장뿐이었다.
cap|shouting|뒤를 봐? 감히, 날 놀려!
narr|intense|선장이 상자를 걷어차자, 바닥이 열렸다. 모두, 바다로 쓸려 갔다.
narr|pause mysterious|나는, 구겨진 쪽지를 주워 폈다.
narr|mysterious|뒤를 봐. 나는, 천천히 뒤를 돌아봤다.
narr|amazed|거기엔, 할아버지가 서 있었다. 다리도, 절지 않고.
narr|amazed|할아버지가 횃불을 들었다. 돌 병사들의 등이, 전부 황금이었다.
narr|amazed|그리고 할아버지는, 낡은 모자를 꺼내 썼다. 해적왕의 모자였다.
maru|softly|할아버지가, 해적왕이었어요?
gramp|pause softly|나도 옛날엔, 앞만 보고 달렸다.
gramp|emotional|폭풍 치던 밤, 뒤처진 친구가 나를 불렀지. 나는, 돌아보지 않았다.
gramp|emotional|금은 산더미인데, 같이 웃을 친구가 없더구나.
narr|emotional|그래서 해적왕은, 다리를 저는 요리사인 척, 맨 뒤에서 걸었다.
narr|emotional|누가 돌아봐 주는지, 10년을 기다리면서.
gramp|emotional|배를 99척이나 탔다. 돌아와 준 건, 너 하나였다.
maru|softly|저는 힘도 없고, 제일 느린데요.
gramp|warmly|느리니까, 뒤처진 사람이 보이는 거다.
narr|pause emotional|할아버지는 무릎을 꿇고, 내 머리에 모자를 씌워 줬다.
gramp|emotional|마루야. 네가, 다음 해적왕이다.
narr|pause softly|쪽지 뒷면엔, 한 줄이 더 있었다.
gramp|emotional|돌아봐 줘서, 고맙다.
narr|emotional|나는 할아버지를 안고, 한참을 울었다.
gramp|softly|가거라. 이제, 네 배다.
maru|warmly|같이 가요. 이번엔, 제 옆자리예요.
narr|pause warmly|나는 세상에서 제일 느린 해적왕이다.
narr|warmly|하지만 내 배에선, 아무도 뒤처지지 않는다."""
READ = {"10년": "십 년", "99척": "아흔아홉 척"}
rows, py = [], []
for i, l in enumerate(T.split("\n"), 1):
    s, tag, cap = l.split("|")
    t = cap
    for a, b in READ.items():
        t = t.replace(a, b)
    t = t.replace("!", ".")
    rows.append("| %d | %s | %s |" % (i, NAME[s], cap))
    py.append('    L("%s", "%s", "%s"%s),   # %d' % (s, tag, t, "" if t == cap else ', "%s"' % cap, i))
p = HERE + "/story.py"
src = open(p).read()
a = src.index("LINES = ["); open(p, "w").write(src[:a] + "LINES = [\n" + "\n".join(py) + "\n]\n")
head = open(HERE + "/대본_머리말.md").read()
open(D, "w").write(head + "\n## 대본\n| 번호 | 화자 | 대사(자막) |\n|---|---|---|\n" + "\n".join(rows) + "\n")
print(len(rows), "lines", sum(len(re.findall("[가-힣0-9]", r.split("|")[3])) for r in rows))
