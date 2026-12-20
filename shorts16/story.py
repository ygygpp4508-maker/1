# -*- coding: utf-8 -*-
"""16편 (3D): 저주로 고양이가 된 전설의 검사. (완전 오리지널, 기존 작품 이름·설정·디자인 없음)

spk: narr(호떡 내레이션, 남자) / cat(호떡=천휘가 말하는 대사, 남자, 같은 목소리 조금 낮게) / danbi(단비, 13살 대장장이 소녀)
     / ducheol(두철 장인, 큰 대장간 주인 아저씨) / yahon(마왕 야혼) / guard(경비대장)
tts: 읽을 문장 (느낌표 없이), cap: 화면 자막(없으면 tts). tag: 감정 (줄 앞 쉼과 음량)
"""
TITLE = ("저주로 고양이가 된", "전설의 검사")

LINES = [
    # 0~4 정체와 만남
    dict(spk="narr", tag="calm", tts="나는 고양이, 호떡이다."),
    dict(spk="narr", tag="mysterious", tts="백 년 전엔, 마왕을 봉인한 검사 천휘였다."),
    dict(spk="narr", tag="dark", tts="그날, 마왕의 마지막 저주가 나를 고양이로 만들었다."),
    dict(spk="narr", tag="softly", tts="빗속에 쓰러진 나를, 이 아이가 주웠다."),
    dict(spk="narr", tag="warmly", tts="단비. 낡은 대장간의, 열세 살 대장장이다."),
    # 5~10 무시당하는 검
    dict(spk="danbi", tag="excited", tts="호떡아, 오늘은 꼭 검 하나 팔고 올게."),
    dict(spk="ducheol", tag="smug", tts="또 그 휘어지는 칼이냐? 그건 검이 아니라 부지깽이지."),
    dict(spk="narr", tag="softly", tts="단비의 검은, 한 자루도 팔리지 않았다."),
    dict(spk="narr", tag="calm", tts="그 검이 휘는 건, 백 번을 접어 두드렸기 때문인데."),
    dict(spk="danbi", tag="softly", tts="괜찮아. 언젠간 누가 알아봐 주겠지."),
    dict(spk="narr", tag="warmly", tts="그래도 단비 무릎 위의 밤은, 나쁘지 않았다."),
    # 11~20 봉인이 깨지고 습격
    dict(spk="narr", tag="pause tense", tts="그런데 자정, 북쪽 산의 봉인석에 금이 갔다."),
    dict(spk="narr", tag="intense", tts="검은 번개가 내리치고, 하늘이 붉게 물들었다."),
    dict(spk="yahon", tag="dark", tts="백 년 만이구나. 천휘, 네 냄새가 난다."),
    dict(spk="narr", tag="intense", tts="해골 기사들이, 마을로 쏟아져 내려왔다."),
    dict(spk="guard", tag="shouting", tts="막아라. 마을 입구를 지켜라.", cap="막아라! 마을 입구를 지켜라!"),
    dict(spk="narr", tag="tense", tts="두철 장인의 검들은, 해골 방패에 닿자마자 부러졌다."),
    dict(spk="ducheol", tag="shock", tts="내 검이... 내 검이 전부 부러져?"),
    dict(spk="narr", tag="tense", tts="해골 기사들이, 대장간 문을 부수고 들어왔다."),
    dict(spk="narr", tag="tense", tts="단비는 망치를 들고, 나를 감싸 안았다."),
    dict(spk="danbi", tag="shouting", tts="호떡이는 건드리지 마.", cap="호떡이는 건드리지 마!"),
    # 21~27 고양이가 말하다, 반격
    dict(spk="narr", tag="pause mysterious", tts="그 순간, 나는 백 년 만에 입을 열었다."),
    dict(spk="cat", tag="calm", tts="단비야. 벽에 걸린 네 검을 들어라."),
    dict(spk="danbi", tag="shock", tts="호떡아... 너, 말을 해?"),
    dict(spk="cat", tag="intense", tts="설명은 나중에. 왼발 반 걸음, 숨을 내쉬며 아래에서 위로."),
    dict(spk="narr", tag="excited", tts="단비의 휘는 검이, 해골 방패를 종이처럼 갈랐다."),
    dict(spk="narr", tag="excited", tts="백 번 접은 검은, 휘었다가 다시 튀어 올랐다."),
    dict(spk="ducheol", tag="shock", tts="저, 저 부지깽이가... 방패를 베었어?"),
    # 28~33 마왕과 위기
    dict(spk="narr", tag="pause dark", tts="그때, 그림자 속에서 마왕이 직접 걸어 나왔다."),
    dict(spk="yahon", tag="smug", tts="역시 너였군, 천휘. 그 작은 몸으로 뭘 하겠다는 거냐."),
    dict(spk="narr", tag="intense", tts="마왕이 손을 휘두르자, 나는 벽까지 날아가 부딪혔다."),
    dict(spk="danbi", tag="shouting", tts="호떡아.", cap="호떡아!"),
    dict(spk="narr", tag="softly", tts="저주받은 이 몸으로는, 검 한 자루조차 들 수 없었다."),
    dict(spk="narr", tag="tense", tts="그때 단비가, 떨리는 손으로 내 앞을 막아섰다."),
    # 34~40 둘이 함께 각성
    dict(spk="danbi", tag="emotional", tts="넌 검술을 줘. 난 검을 줄게. 우리 둘이면 되잖아."),
    dict(spk="narr", tag="pause", tts="나는 단비 어깨에 올라, 마지막 기술을 속삭였다."),
    dict(spk="cat", tag="calm", tts="달을 가르는 검. 하늘 끝까지, 한 번에 베어 올려라."),
    dict(spk="narr", tag="excited", tts="단비의 검이 은빛으로 타오르고, 내 털도 함께 빛났다."),
    dict(spk="yahon", tag="shouting", tts="말도 안 돼. 대장간 꼬마 따위가.", cap="말도 안 돼! 대장간 꼬마 따위가!"),
    dict(spk="danbi", tag="shouting", tts="꼬마 아니야. 이 마을의 대장장이야.", cap="꼬마 아니야. 이 마을의 대장장이야!"),
    dict(spk="narr", tag="intense", tts="은빛 초승달이 하늘로 솟구쳐, 마왕을 봉인석 속으로 다시 가뒀다."),
    # 41~47 결말
    dict(spk="narr", tag="pause calm", tts="해가 뜨자, 내 몸을 감고 있던 검은 저주가 풀려 날아갔다."),
    dict(spk="narr", tag="calm", tts="이제 나는, 다시 사람으로 돌아갈 수 있었다."),
    dict(spk="danbi", tag="emotional", tts="호떡아... 아니, 천휘 님. 이제 가는 거야?"),
    dict(spk="narr", tag="warmly", tts="나는 단비의 무릎 위로 올라가, 동그랗게 몸을 말았다."),
    dict(spk="cat", tag="warmly", tts="가긴 어딜 가. 나는 호떡이다. 이 대장간의 고양이."),
    dict(spk="narr", tag="warmly", tts="그날부터 대장간 앞엔, 검을 사려는 줄이 이어졌다."),
    dict(spk="narr", tag="pause emotional slowly", tts="그리고 계산대 위엔, 뚱뚱한 고양이 한 마리가 졸고 있다."),
]
