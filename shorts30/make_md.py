# -*- coding: utf-8 -*-
"""대본.md 와 story.py 를 한 표에서 만듦. usage: python make_md.py"""
import os, re
HERE = os.path.dirname(os.path.abspath(__file__))
D = "/mnt/project-files/30편_드래곤을_중고로_샀어요/대본.md"
NAME = {"narr": "나래(내레이션)", "narae": "나래", "sebin": "세빈"}
T = """narr|calm|우리 마을에서는, 열네 살이 되면, 드래곤을 탄다.
narr|softly|그런데 새 드래곤은, 집 한 채 값이다.
narr|calm|그래서 나는, 중고로 샀다.
narr|mysterious|거의 새것. 불 잘 나옴. 단, 환불은 안 됨.
narr|mysterious|판매자는, 긴 외투에, 모자를 푹 눌러쓰고 있었다.
narr|calm|말 한마디 없이, 상자만 두고, 후다닥 사라졌다.
narr|amazed|상자를 열자, 통통한 아기 드래곤이, 고개를 내밀었다.
narae|warmly|우와! 자, 불 뿜어 봐!
narr|calm|푸슉. 입에서는, 연기만 나왔다.
narr|pause amazed|불은, 엉덩이에서 나왔다.
narr|calm|그날 우리 집 빨래가, 전부 탔다.
sebin|warmly|하하! 그거 완전 불량품이잖아!
narr|mysterious|자세히 보니, 목에 반품 딱지가, 아홉 장이나 붙어 있었다.
narr|softly|모두 하루 만에 돌려보냈으니, 거의 새것은, 맞는 말이었다.
narr|tense|나도 환불하려고, 판매자에게 전화를 걸었다.
narr|pause mysterious|따르릉. 그런데 벨 소리가, 상자 안에서 났다.
narr|calm|드래곤이 전화기를 든 채, 딱 굳어 있었다.
narae|pause amazed|설마, 네가 너를 판 거야?
narr|emotional|외투도, 모자도, 내가 낸 돈도, 상자 안에 그대로였다.
narr|softly|나는 삐뚤삐뚤한 광고를, 다시 읽었다. 환불은 안 됨.
narr|emotional|그건 규칙이 아니라, 부탁이었다. 이번엔, 버리지 말아 달라는.
narae|warmly|알았어. 환불 안 해. 네 이름은, 이제 붕붕이야.
narr|pause tense|그런데 다음 날은, 드래곤 달리기 대회였다.
narr|tense|꼴찌 한 드래곤은, 마을을 떠나야 한다.
sebin|warmly|먼저 간다, 불량품!
narr|intense|모두 하늘로 날아올랐다. 날개가 작은 붕붕이만, 뜨지 못했다.
narr|emotional|그때 붕붕이가, 그 모자를 다시 썼다. 스스로, 떠나려는 거였다.
narae|emotional|가지 마! 환불은, 안 된다고 했잖아!
narr|emotional|그 말에, 붕붕이가 엉엉 울었다. 그리고, 배에 힘을 꽉 줬다.
narr|intense|뿌우웅! 엉덩이에서, 불기둥이 터졌다.
narr|intense|우리는 로켓처럼, 하늘로 솟아올랐다.
narr|intense|구름을 뚫고, 앞선 드래곤을, 하나씩 제쳤다.
sebin|shouting|말도 안 돼! 저게 불량품이라고?
narr|amazed|광고는, 전부 사실이었다. 불이, 정말 잘 나왔다.
narr|calm|우리는 일 등으로 들어왔다. 멈추는 법은, 몰랐지만.
narr|pause mysterious|그날 밤, 옛 주인 아홉 명이, 금화를 들고 찾아왔다.
narr|softly|나는 대답 대신, 그 광고에, 한 줄을 고쳐 썼다.
narae|warmly|안 팝니다. 평생.
narr|warmly|붕붕이는 그 종이를, 꼭 안고 잠들었다.
narr|pause calm|며칠 뒤, 세빈이가 상자를 안고, 신나게 달려왔다.
sebin|warmly|나도 중고로 하나 샀어! 거의 새것, 물 잘 나옴이래!
narr|softly|나는, 물이 어디서 나오는지는, 말해 주지 않았다."""
READ = {}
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
