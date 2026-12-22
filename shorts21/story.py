# -*- coding: utf-8 -*-
"""21편 (3D): 매일 아침 직업이 바뀌는 마을, 오늘 '왕'을 뽑은 소년. (마을 판타지, 완전 오리지널)

spk: narr(태오 내레이션, 남자) / taeo(태오, 13살 주인공) / king(진짜 왕, 오늘은 청소부) / miru(미루, 태오 친구)
     / ren(렌, 놀리는 동네 아이) / sage(재상) / baker(빵집 아저씨) / crowd(마을 사람)
tts: 읽을 문장 (느낌표 없이, 숫자는 한글), cap: 화면 자막(없으면 tts). tag: 감정 (줄 앞 쉼과 음량)
"""
TITLE = ("매일 아침 직업이 바뀌는 마을,", "오늘 내 카드는 '왕'이었다")

LINES = [
    # 0~5 훅: 규칙과 태오
    dict(spk="narr", tag="intense", tts="우리 마을에선, 매일 아침 직업이 바뀐다."),
    dict(spk="narr", tag="tense", tts="아침 종이 울리면, 머리 위로 오늘의 직업 카드가 떨어진다."),
    dict(spk="narr", tag="calm", tts="어제의 빵집 주인이 오늘은 기사가 되고, 어제의 기사는 양치기가 된다."),
    dict(spk="narr", tag="calm", tts="나는 태오. 지금까지 뽑은 직업이, 삼백육십오 개다.", cap="나는 태오. 지금까지 뽑은 직업이, 365개다."),
    dict(spk="ren", tag="smug", tts="어제는 양치기, 그제는 빵집. 넌 잘하는 게 하나도 없잖아."),
    dict(spk="narr", tag="calm", tts="맞는 말이었다. 같은 직업이 두 번 나온 적이 없으니까."),
    # 6~12 왕 카드
    dict(spk="narr", tag="pause tense", tts="그런데 그날 아침, 내 카드에 적힌 글자는."),
    dict(spk="narr", tag="amazed", tts="왕이었다."),
    dict(spk="crowd", tag="shouting", tts="왕이라고? 저 꼬마가?", cap="왕이라고?! 저 꼬마가?"),
    dict(spk="narr", tag="mysterious", tts="그리고 진짜 왕의 카드엔, 청소부라고 적혀 있었다."),
    dict(spk="king", tag="warmly", tts="허허, 오늘은 빗자루로구나. 잘 부탁하네, 꼬마 임금님."),
    dict(spk="narr", tag="calm", tts="사람들은 웃었다. 하루짜리 왕이라고."),
    dict(spk="narr", tag="mysterious", tts="그날이 가장 긴 하루가 될 줄은, 아무도 몰랐다."),
    # 13~22 시계가 멈추다
    dict(spk="narr", tag="pause tense", tts="정오, 광장의 큰 시계가 멈췄다."),
    dict(spk="sage", tag="shouting", tts="큰일입니다. 자정까지 시계가 멈추면, 오늘 직업이 영원히 굳어 버립니다.",
         cap="큰일입니다! 자정까지 시계가 멈추면, 오늘 직업이 영원히 굳어 버립니다!"),
    dict(spk="narr", tag="tense", tts="빵집 주인은 영원히 기사로, 왕은 영원히 청소부로."),
    dict(spk="narr", tag="intense", tts="그리고 나는, 영원히 아무것도 모르는 왕으로."),
    dict(spk="narr", tag="tense", tts="사람들이 시계탑으로 몰려갔지만, 아무도 고칠 줄 몰랐다."),
    dict(spk="ren", tag="shouting", tts="난 오늘 목수인데, 망치를 처음 잡아 봐.", cap="난 오늘 목수인데, 망치를 처음 잡아 봐!"),
    dict(spk="narr", tag="tense", tts="오늘의 목수도, 오늘의 대장장이도, 진짜가 아니었다."),
    dict(spk="narr", tag="intense", tts="해가 지기 시작했다. 톱니바퀴는 꿈쩍도 하지 않았다."),
    dict(spk="sage", tag="shouting", tts="임금님, 명령을 내려 주십시오.", cap="임금님! 명령을 내려 주십시오!"),
    dict(spk="taeo", tag="worried", tts="명령이라니. 난 아무것도 제대로 못 하는데.", cap="명령이라니... 난 아무것도 제대로 못 하는데."),
    # 23~27 진짜 왕의 한마디
    dict(spk="narr", tag="calm", tts="그때, 빗자루를 든 진짜 왕이 내 옆에 섰다."),
    dict(spk="king", tag="calm", tts="태오야. 왕은 다 잘하는 사람이 아니란다."),
    dict(spk="king", tag="warmly", tts="누가 무엇을 잘하는지, 알아보는 사람이지."),
    dict(spk="narr", tag="pause mysterious", tts="그 순간, 내가 해 본 삼백육십오 개의 직업이 떠올랐다.", cap="그 순간, 내가 해 본 365개의 직업이 떠올랐다."),
    dict(spk="narr", tag="calm", tts="나는 모든 일을 하루씩 해 봤다. 그래서 모두의 진짜 솜씨를 안다."),
    # 28~33 진짜 솜씨대로
    dict(spk="taeo", tag="shouting", tts="미루, 넌 오늘 양치기지만, 쇠는 네가 제일 잘 다뤄. 톱니를 맡아 줘.",
         cap="미루! 넌 오늘 양치기지만, 쇠는 네가 제일 잘 다뤄. 톱니를 맡아 줘!"),
    dict(spk="taeo", tag="shouting", tts="렌, 망치 내려놔. 넌 나무 타기 선수잖아. 시곗바늘로 올라가.",
         cap="렌, 망치 내려놔! 넌 나무 타기 선수잖아. 시곗바늘로 올라가!"),
    dict(spk="taeo", tag="shouting", tts="빵집 아저씨, 반죽 기계 기름 좀 주세요.",
         cap="빵집 아저씨! 반죽 기계 기름 좀 주세요!"),
    dict(spk="narr", tag="intense", tts="카드가 아니라 진짜 솜씨대로, 마을 전체가 움직이기 시작했다."),
    dict(spk="narr", tag="intense", tts="망치 소리, 톱니 소리, 외침이 시계탑을 가득 채웠다."),
    dict(spk="sage", tag="amazed", tts="이럴 수가. 저 아이가 모두의 솜씨를 알고 있다니.", cap="이럴 수가... 저 아이가 모두의 솜씨를 알고 있다니."),
    # 34~39 자정 일 분 전
    dict(spk="narr", tag="pause tense", tts="자정까지 남은 시간, 일 분.", cap="자정까지 남은 시간, 1분."),
    dict(spk="miru", tag="shouting", tts="태오야, 마지막 톱니가 안 맞아.", cap="태오야! 마지막 톱니가 안 맞아!"),
    dict(spk="narr", tag="mysterious", tts="그때 진짜 왕이, 빗자루로 톱니 사이 먼지를 쓸어냈다."),
    dict(spk="king", tag="warmly", tts="청소부도, 꽤 쓸모가 있지 않으냐?"),
    dict(spk="narr", tag="amazed", tts="철컥. 시계가 다시 돌기 시작했다."),
    dict(spk="narr", tag="warmly", tts="자정의 종이 울렸고, 마을 사람들은 서로를 끌어안았다."),
    # 40~47 결말
    dict(spk="narr", tag="calm", tts="다음 날 아침, 다시 카드가 떨어졌다."),
    dict(spk="narr", tag="pause mysterious", tts="그런데 내 카드에는, 아무것도 적혀 있지 않았다."),
    dict(spk="ren", tag="amazed", tts="태오, 네 카드 백지잖아?", cap="태오... 네 카드 백지잖아?"),
    dict(spk="king", tag="warmly", tts="백지가 아니란다. 시계가 묻는 거야. 무엇이 되고 싶으냐고."),
    dict(spk="narr", tag="amazed", tts="삼백육십오 개의 직업을 거친 아이에게, 시계는 처음으로 선택을 맡겼다.",
         cap="365개의 직업을 거친 아이에게, 시계는 처음으로 선택을 맡겼다."),
    dict(spk="taeo", tag="calm", tts="그럼 저는, 모두의 솜씨를 알아봐 주는 사람이 될래요."),
    dict(spk="narr", tag="warmly", tts="그날 이후, 우리 마을은 카드보다 서로의 솜씨를 먼저 보게 됐다."),
    dict(spk="narr", tag="pause emotional slowly", tts="아무것도 못 한다던 하루들이, 사실은 전부 연습이었다."),
]
