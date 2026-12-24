# -*- coding: utf-8 -*-
"""19편 (3D): 죽으면 레벨 1로 돌아가는 탑, 999번 죽은 소년. (게임 판타지 사이다물, 완전 오리지널)

spk: narr(시우 내레이션, 남자) / siu(시우, 14살 주인공) / leon(레온, 길드장 Lv87) / mia(미아, 길드 마법사)
     / bor(보르, 덩치 큰 방패병) / master(탑의 주인)
tts: 읽을 문장 (느낌표 없이, 숫자는 한글), cap: 화면 자막(없으면 tts). tag: 감정 (줄 앞 쉼과 음량)
"""
TITLE = ("죽으면 레벨 1로 돌아가는 탑,", "999번 죽은 소년")

LINES = [
    # 0~5 훅: 규칙과 바보 취급
    dict(spk="narr", tag="intense", tts="이 탑에서 죽으면, 레벨 일로 돌아간다.", cap="이 탑에서 죽으면, 레벨 1로 돌아간다."),
    dict(spk="narr", tag="mysterious", tts="그리고 나는, 구백구십구 번 죽었다.", cap="그리고 나는, 999번 죽었다."),
    dict(spk="narr", tag="calm", tts="나는 시우. 레벨 일. 이 탑에서 제일 유명한 바보다.", cap="나는 시우. 레벨 1. 이 탑에서 제일 유명한 바보다."),
    dict(spk="narr", tag="calm", tts="다들 한 번 죽으면 탑을 떠났다. 모은 레벨이 전부 사라지니까."),
    dict(spk="leon", tag="smug", tts="또 왔냐, 레벨 일? 오늘은 몇 층에서 죽을래?", cap="또 왔냐, 레벨 1? 오늘은 몇 층에서 죽을래?"),
    dict(spk="narr", tag="calm", tts="길드장 레온의 비웃음을 들으며, 나는 오늘도 탑 문을 열었다."),
    # 6~9 비밀: 기억은 남는다
    dict(spk="narr", tag="pause mysterious", tts="아무도 몰랐다. 레벨은 사라져도, 기억은 남는다는 걸."),
    dict(spk="narr", tag="calm", tts="일 층 세 번째 돌을 밟으면 창이 솟는다. 열두 번 찔리고 외웠다.", cap="1층 세 번째 돌을 밟으면 창이 솟는다. 12번 찔리고 외웠다."),
    dict(spk="narr", tag="calm", tts="칠 층 슬라임은 꼭 오른쪽으로만 뛴다. 그건 서른 번.", cap="7층 슬라임은 꼭 오른쪽으로만 뛴다. 그건 30번."),
    dict(spk="narr", tag="intense", tts="그렇게 구백구십구 번, 나는 탑 전체를 머릿속에 그렸다.", cap="그렇게 999번, 나는 탑 전체를 머릿속에 그렸다."),
    # 10~22 오십 층 골렘
    dict(spk="narr", tag="pause tense", tts="그날, 오십 층에서 비명이 터졌다.", cap="그날, 50층에서 비명이 터졌다."),
    dict(spk="narr", tag="tense", tts="레온의 길드가, 강철 골렘에게 갇힌 거다."),
    dict(spk="leon", tag="shouting", tts="공격이 안 먹혀. 레벨 팔십칠인데 왜.", cap="공격이 안 먹혀! 레벨 87인데 왜!"),
    dict(spk="narr", tag="intense", tts="그 문을 박차고 들어간 건, 레벨 일의 나였다.", cap="그 문을 박차고 들어간 건, 레벨 1의 나였다."),
    dict(spk="mia", tag="shouting", tts="레벨 일이 여길 왜 와? 죽으려고?", cap="레벨 1이 여길 왜 와? 죽으려고?"),
    dict(spk="siu", tag="intense", tts="다들 기둥 뒤로 가요. 삼 초 뒤에 바닥이 터져요.", cap="다들 기둥 뒤로! 3초 뒤에 바닥이 터져요."),
    dict(spk="narr", tag="intense", tts="정확히 삼 초 뒤, 바닥에서 불기둥이 치솟았다.", cap="정확히 3초 뒤, 바닥에서 불기둥이 치솟았다."),
    dict(spk="leon", tag="amazed", tts="너, 어떻게 알았어?", cap="너... 어떻게 알았어?"),
    dict(spk="siu", tag="calm", tts="여기서만, 마흔 번 죽어 봤거든요."),
    dict(spk="narr", tag="tense", tts="골렘의 약점은 등 뒤 푸른 돌. 주먹을 내려친 뒤, 딱 이 초만 열린다.", cap="골렘의 약점은 등 뒤 푸른 돌. 주먹을 내려친 뒤, 딱 2초만 열린다."),
    dict(spk="siu", tag="shouting", tts="지금이에요. 등을 쳐요.", cap="지금이에요! 등을 쳐요!"),
    dict(spk="narr", tag="intense", tts="레온의 검이 푸른 돌을 깨뜨렸다. 골렘이 무너졌다."),
    dict(spk="narr", tag="warmly", tts="그날 처음으로, 아무도 나를 비웃지 않았다."),
    # 23~27 꼭대기 문
    dict(spk="leon", tag="calm", tts="같이 올라가자. 네가 길을 알려 줘."),
    dict(spk="narr", tag="warmly", tts="우리는 함께 탑을 올랐다. 내가 외운 길로, 아무도 죽지 않았다."),
    dict(spk="narr", tag="pause amazed", tts="그리고 마침내, 백 층 꼭대기 문 앞에 섰다.", cap="그리고 마침내, 100층 꼭대기 문 앞에 섰다."),
    dict(spk="narr", tag="mysterious", tts="문에는 이렇게 새겨져 있었다. 천 번 죽은 자만, 이 문을 연다.", cap="문에는 이렇게 새겨져 있었다. '천 번 죽은 자만, 이 문을 연다.'"),
    dict(spk="narr", tag="dark", tts="구백구십구. 딱 한 번이 모자랐다.", cap="999. 딱 한 번이 모자랐다."),
    # 28~35 탑의 주인
    dict(spk="narr", tag="tense", tts="그때, 문을 지키던 수정 기사가 눈을 떴다. 탑의 주인이었다."),
    dict(spk="master", tag="dark", tts="죽은 자들이 잃은 레벨은, 모두 내 것이다."),
    dict(spk="narr", tag="dark", tts="주인의 몸속에서, 수천 개의 레벨 숫자가 빛나고 있었다."),
    dict(spk="narr", tag="dark", tts="사라진 레벨은, 이놈이 전부 먹고 있었던 거다."),
    dict(spk="narr", tag="intense", tts="주인의 손짓 한 번에, 레온 일행이 모두 쓰러졌다."),
    dict(spk="leon", tag="shouting", tts="도망쳐, 시우. 너라도 살아.", cap="도망쳐, 시우! 너라도 살아!"),
    dict(spk="siu", tag="calm", tts="아뇨. 죽는 건, 제가 제일 잘하거든요."),
    dict(spk="narr", tag="intense", tts="나는 주인 앞으로 걸어가, 천 번째로 쓰러졌다.", cap="나는 주인 앞으로 걸어가, 1000번째로 쓰러졌다."),
    # 36~43 반전
    dict(spk="narr", tag="pause amazed", tts="그 순간, 숫자가 천으로 바뀌며 문이 열렸다.", cap="그 순간, 숫자가 1000으로 바뀌며 문이 열렸다."),
    dict(spk="narr", tag="amazed", tts="나는 일 층이 아니라, 문 안에서 눈을 떴다.", cap="나는 1층이 아니라, 문 안에서 눈을 떴다."),
    dict(spk="narr", tag="tense", tts="그곳엔 탑의 심장이 뛰고 있었다. 주인의 힘이 나오는 수정이었다."),
    dict(spk="master", tag="shouting", tts="안 된다. 거기서 나와라.", cap="안 된다! 거기서 나와라!"),
    dict(spk="narr", tag="intense", tts="나는 수정을 향해, 레벨 일의 주먹을 날렸다.", cap="나는 수정을 향해, 레벨 1의 주먹을 날렸다."),
    dict(spk="narr", tag="amazed", tts="수정이 깨지자, 갇혀 있던 레벨들이 빛이 되어 쏟아졌다."),
    dict(spk="narr", tag="warmly", tts="빛은 저마다 원래 주인에게 돌아갔다. 레온 일행도 눈을 떴다."),
    dict(spk="narr", tag="calm", tts="힘을 잃은 주인은, 작은 돌 인형이 되어 굴러떨어졌다."),
    # 44~47 결말
    dict(spk="narr", tag="pause amazed", tts="그리고 탑이, 문을 연 자에게 보상을 내렸다. 죽은 횟수만큼의 레벨."),
    dict(spk="mia", tag="amazed", tts="레벨 천? 천 번 죽은 값이야?", cap="레벨 1000?! 천 번 죽은 값이야?"),
    dict(spk="narr", tag="warmly", tts="탑의 바보는 그날, 탑의 첫 번째 정복자가 됐다."),
    dict(spk="narr", tag="pause emotional slowly", tts="그러니까 죽어도 괜찮다. 포기만 하지 않는다면."),
]
