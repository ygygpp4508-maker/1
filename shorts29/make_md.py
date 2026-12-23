# -*- coding: utf-8 -*-
"""대본.md 와 story.py 를 한 표에서 만듦. usage: python make_md.py"""
import os, re
HERE = os.path.dirname(os.path.abspath(__file__))
D = "/mnt/project-files/29편_으르렁산의_전설의_열매/대본.md"
NAME = {"narr": "무진(내레이션)", "mujin": "무진", "sodam": "소담", "bello": "단장 벨로"}
T = """narr|mysterious|이 세상엔, 바위가 빵이고, 폭포가 국물인 땅이 있다.
narr|mysterious|그곳을 누비며 맛을 찾는 사람을, 맛 사냥꾼이라 부른다.
narr|calm|나는 무진. 1년 전, 맛 사냥꾼이 됐다.
narr|softly|그리고 그해, 내 동생 소담이는, 맛을 잃었다.
sodam|softly|오빠. 뭘 먹어도, 종이 맛이야.
narr|calm|나는 귀한 재료를 찾아, 더 멀리, 더 오래 떠났다.
narr|calm|국물 폭포에서, 집채만 한 버섯을 따고,
narr|calm|고추 화산 꼭대기에서, 불타는 고추도 땄다.
sodam|softly|미안해, 오빠. 아무 맛도 안 나.
narr|mysterious|남은 건 하나. 잃어버린 맛이 돌아온다는, 전설의 첫맛 열매.
narr|mysterious|그 열매는, 으르렁산의 괴물이 지킨다고 했다.
sodam|warmly|오빠, 이거 가져가. 내가 만든 주먹밥이야.
narr|warmly|까맣게 탄 주먹밥이, 딱 하나였다.
narr|calm|사흘을 굶으며 걸었다. 주먹밥은, 아까워서 못 먹었다.
narr|pause tense|그런데 산이, 눈을 떴다. 산이 통째로, 괴물이었다.
narr|intense|크르르르. 땅이 흔들리고, 바위가 굴러떨어졌다.
bello|shouting|비켜라, 꼬마! 열매는 우리 황금 냄비단 거다!
narr|intense|단장이 대포를 쐈다. 괴물은 콧김 한 번에, 모두 날려 버렸다.
bello|shouting|으아아! 저걸 어떻게 이겨!
narr|tense|이제, 나 혼자 남았다.
narr|tense|괴물이 코앞까지 다가왔다. 나는, 눈을 꼭 감았다.
narr|pause mysterious|크르르르. 어? 이 소리, 입에서 나는 게 아니었다.
narr|amazed|배였다. 으르렁이 아니라, 꼬르륵이었다.
mujin|warmly|너, 배고프구나?
narr|mysterious|괴물 발밑엔, 사냥꾼들이 던진 고기가 산더미였다.
narr|mysterious|그런데 왜, 한 입도 안 먹었을까.
narr|softly|나는 하나뿐인 주먹밥을, 반으로 쪼갰다.
mujin|warmly|좀 탔지만, 내 동생이 만든 거야. 같이 먹자.
narr|emotional|괴물은 백 년 만에, 밥을 먹었다. 그리고, 울었다.
narr|amazed|그 순간, 괴물의 등에, 꽃이 활짝 피었다.
narr|amazed|열매는, 지키는 게 아니었다. 괴물이 행복해야, 열리는 거였다.
narr|warmly|괴물은 나를 태우고, 집까지 달려 줬다.
mujin|warmly|소담아! 이제 맛이 날 거야!
narr|softly|소담이가, 열매를 한 입 베어 물었다.
sodam|pause softly|미안해, 오빠. 아무 맛도, 안 나.
narr|emotional|다리에 힘이 풀렸다. 그때, 꼬르륵. 이번엔, 내 배였다.
sodam|softly|오빠, 굶었어? 자, 반씩 먹자.
narr|softly|소담이가 열매를 쪼갰다. 우리는, 같이 먹었다.
sodam|pause amazed|어? 달다. 오빠, 달아!
narr|emotional|그제야 알았다. 지난 1년, 소담이는 매일, 혼자 밥을 먹었다.
narr|emotional|내가 맛을 찾아 떠날 때마다, 식탁엔, 빈 의자만 남았다.
narr|emotional|동생이 잃어버린 건, 맛이 아니라, 나였다.
mujin|emotional|미안해. 이제, 매일 같이 먹자.
narr|pause warmly|나는 사냥을 그만두고, 세상에서 제일 긴 식탁을 만들었다.
narr|warmly|이제 밥때가 되면, 황금 냄비단도, 산도, 걸어온다.
narr|warmly|세상에서 제일 맛있는 맛. 그건, 같이 먹는 맛이었다.
sodam|warmly|오빠! 산이, 또 배고프대!"""
READ = {"1년": "일 년"}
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
