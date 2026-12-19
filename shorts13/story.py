# -*- coding: utf-8 -*-
"""13편 (3D): 운무곡의 유망주 닌자, 위기에서 각성해 최종 보스를 쓰러뜨리다. (완전 오리지널 세계관)

spk: narr(한결 내레이션, 남자) / hangyeol(한결) / daon(다온, 친구 의술 닌자) / taegang(태강, 라이벌)
     / master(여울 사부, 할머니) / heukmu(흑무, 최종 보스) / kid(마을 아이)
tts: 읽을 문장 (느낌표 없이), cap: 화면 자막(없으면 tts). tag: 감정 (줄 앞 쉼과 음량)
"""
TITLE = ("운무곡 최고의 유망주,", "각성하다")

LINES = [
    # 0~3 세계관과 주인공
    dict(spk="narr", tag="mysterious", tts="구름 위 절벽에 숨은 닌자 마을, 운무곡."),
    dict(spk="narr", tag="calm", tts="이 마을의 닌자들은, 바람을 매듭으로 묶어 싸운다."),
    dict(spk="narr", tag="confident", tts="나는 한결. 열일곱 살, 마을이 가장 기대하는 유망주다."),
    dict(spk="narr", tag="calm", tts="오늘은, 상급 닌자 승급 시험 날이었다."),
    # 4~12 승급 시험
    dict(spk="master", tag="calm", tts="시험관 셋을 상대로, 일 분만 버텨 보거라."),
    dict(spk="narr", tag="tense", tts="시험관 셋이, 동시에 대나무 기둥 위로 뛰어올랐다."),
    dict(spk="narr", tag="intense", tts="나는 바람 매듭 세 개를, 한 번에 던졌다."),
    dict(spk="narr", tag="pause excited", tts="십 초. 시험관 셋이 전부 연못에 빠져 있었다."),
    dict(spk="taegang", tag="smug", tts="쳇, 또 한결이야? 시험이 너무 쉬웠던 거겠지."),
    dict(spk="daon", tag="warmly", tts="태강아, 인정할 건 인정해. 한결이 진짜 대단하잖아."),
    dict(spk="narr", tag="calm", tts="사부님은 내 목에 은방울을 걸어 주셨다. 상급 닌자의 증표였다."),
    dict(spk="master", tag="pause warmly", tts="한결아. 강한 바람일수록, 혼자 불면 쉽게 꺾인다."),
    dict(spk="narr", tag="softly", tts="그때는 그 말이, 무슨 뜻인지 몰랐다."),
    # 13~16 등불 축제, 보스 등장
    dict(spk="narr", tag="pause warmly", tts="그날 밤은, 마을의 등불 축제였다."),
    dict(spk="narr", tag="warmly", tts="골목마다 종이 등불이 켜지고, 아이들은 바람개비를 들고 뛰어다녔다."),
    dict(spk="narr", tag="pause dark", tts="그런데 자정이 되자, 등불이 하나씩 꺼지기 시작했다."),
    dict(spk="narr", tag="ominous", tts="계곡 아래에서, 검은 연기가 거꾸로 솟아올랐다."),
    dict(spk="heukmu", tag="ominous", tts="오랜만이구나, 운무곡."),
    dict(spk="narr", tag="dark", tts="백 년 전 마을에서 쫓겨난 배신자, 흑무였다."),
    dict(spk="narr", tag="tense", tts="연기 속에서, 가면을 쓴 그림자 닌자들이 수십 명 걸어 나왔다."),
    dict(spk="master", tag="shouting", tts="모두 아이들을 데리고 뒤로 물러나라.", cap="모두 아이들을 데리고 뒤로 물러나라!"),
    dict(spk="hangyeol", tag="confident", tts="사부님, 여긴 제가 맡을게요."),
    # 22~24 유망주의 실력
    dict(spk="narr", tag="excited", tts="나는 등불 골목을 가로지르며, 그림자 닌자들을 하나씩 쓰러뜨렸다."),
    dict(spk="narr", tag="intense", tts="다섯, 열, 스물. 그림자들은 바람 매듭에 닿자마자 연기로 흩어졌다."),
    dict(spk="taegang", tag="amazed", tts="저 녀석, 진짜 혼자 다 쓸어 버리잖아."),
    # 25~34 위기
    dict(spk="narr", tag="pause dark", tts="그런데 흑무는, 웃고 있었다."),
    dict(spk="heukmu", tag="smug", tts="제법이구나, 꼬마야. 그 바람, 나한테 다오."),
    dict(spk="narr", tag="tense", tts="흑무가 손을 펴자, 내 바람 매듭이 전부 놈의 연기 속으로 빨려 들어갔다."),
    dict(spk="narr", tag="dark", tts="그리고 그 바람이, 몇 배로 커져서 나에게 돌아왔다."),
    dict(spk="narr", tag="pause", tts="나는 그대로 튕겨 날아가, 돌바닥에 처박혔다."),
    dict(spk="heukmu", tag="smug", tts="마을 최고의 유망주도, 겨우 이 정도구나."),
    dict(spk="narr", tag="tense", tts="흑무의 연기 손이 나를 내리치려던 순간, 사부님이 앞을 막아섰다."),
    dict(spk="narr", tag="pause dark", tts="그리고 사부님은, 그대로 쓰러지셨다."),
    dict(spk="hangyeol", tag="shouting", tts="사부님.", cap="사부님!"),
    dict(spk="master", tag="softly slowly", tts="한결아. 혼자, 불지 마라.", cap="한결아... 혼자, 불지 마라."),
    # 35~44 각성과 보스 처치
    dict(spk="narr", tag="pause emotional", tts="그제야 알았다. 나는 늘, 혼자서만 이기려고 했다는 걸."),
    dict(spk="daon", tag="shouting", tts="한결아, 우리 바람도 가져가.", cap="한결아! 우리 바람도 가져가!"),
    dict(spk="narr", tag="amazed", tts="다온이, 태강이, 마을 아이들이 바람개비를 일제히 높이 들었다."),
    dict(spk="narr", tag="amazed", tts="수백 개의 바람개비가 돌며, 마을의 모든 바람이 나에게 모여들었다."),
    dict(spk="narr", tag="intense", tts="은방울이 울리고, 내 눈이 푸르게 타올랐다."),
    dict(spk="narr", tag="pause excited", tts="각성. 바람이 거대한 푸른 학이 되어, 밤하늘을 뒤덮었다."),
    dict(spk="heukmu", tag="tense", tts="마, 말도 안 돼. 그 바람을 혼자서 어떻게.", cap="마, 말도 안 돼... 그 바람을 혼자서 어떻게...!"),
    dict(spk="hangyeol", tag="confident", tts="혼자가 아니야. 이건, 운무곡 전체의 바람이다.", cap="혼자가 아니야. 이건, 운무곡 전체의 바람이다!"),
    dict(spk="narr", tag="excited", tts="푸른 학이 내리꽂히자, 흑무의 연기가 한 번에 찢겨 나갔다."),
    dict(spk="narr", tag="calm", tts="흑무는 깨진 가면만 남긴 채, 바람 속으로 흩어졌다."),
    # 45~46 결말
    dict(spk="narr", tag="pause warmly", tts="아침 해가 뜨자, 사부님이 천천히 눈을 뜨셨다."),
    dict(spk="narr", tag="pause emotional slowly", tts="그날부터 마을 사람들은, 나를 이렇게 불렀다. 운무곡의 푸른 바람."),
]
