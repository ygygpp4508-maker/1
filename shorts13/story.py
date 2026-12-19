# -*- coding: utf-8 -*-
"""13편 (3D): 운무곡의 유망주 닌자, 위기에서 각성해 최종 보스를 쓰러뜨리다. (완전 오리지널 세계관)

spk: narr(한결 내레이션, 남자) / hangyeol(한결) / daon(다온, 친구 의술 닌자) / taegang(태강, 라이벌)
     / master(여울 사부, 할아버지) / heukmu(흑무, 최종 보스) / kid(마을 아이)
tts: 읽을 문장 (느낌표 없이), cap: 화면 자막(없으면 tts). tag: 감정 (줄 앞 쉼과 음량)
"""
TITLE = ("배신자가 돌아온 밤,", "마을의 유망주가 깨어났다")

LINES = [
    # 0~3 세계관과 주인공
    dict(spk="narr", tag="mysterious", tts="구름 위 절벽의 닌자 마을, 운무곡."),
    dict(spk="narr", tag="calm", tts="이 마을의 닌자들은, 바람을 매듭으로 묶어 싸운다."),
    dict(spk="narr", tag="confident", tts="나는 한결. 마을이 가장 기대하는 유망주다."),
    dict(spk="narr", tag="calm", tts="오늘은, 승급 시험 날이었다."),
    # 4~12 승급 시험
    dict(spk="master", tag="calm", tts="시험관 셋을 상대로, 일 분만 버텨 보거라."),
    dict(spk="narr", tag="tense", tts="시험관 셋이, 대나무 기둥 위로 뛰어올랐다."),
    dict(spk="narr", tag="intense", tts="나는 바람 매듭 셋을, 한 번에 던졌다."),
    dict(spk="narr", tag="pause excited", tts="십 초. 시험관 셋이 전부 연못에 빠져 있었다."),
    dict(spk="taegang", tag="smug", tts="쳇, 또 한결이야? 시험이 쉬웠던 거겠지."),
    dict(spk="daon", tag="warmly", tts="태강아, 인정해. 한결이 진짜 대단하잖아."),
    dict(spk="narr", tag="calm", tts="사부님이 상급 닌자의 증표, 은방울을 걸어 주셨다."),
    dict(spk="master", tag="pause warmly", tts="한결아. 아무리 강해도, 혼자서는 금방 지친단다."),
    dict(spk="narr", tag="softly", tts="그때는 그 말이, 무슨 뜻인지 몰랐다."),
    # 13~16 등불 축제, 보스 등장
    dict(spk="narr", tag="pause warmly", tts="그날 밤은, 마을의 등불 축제였다."),
    dict(spk="narr", tag="warmly", tts="골목마다 등불이 켜지고, 아이들은 바람개비를 들고 뛰어다녔다."),
    dict(spk="narr", tag="pause dark", tts="그런데 자정이 되자, 등불이 하나씩 꺼졌다."),
    dict(spk="narr", tag="ominous", tts="계곡 아래에서, 검은 연기가 솟아올랐다."),
    dict(spk="heukmu", tag="ominous", tts="오랜만이구나, 운무곡."),
    dict(spk="narr", tag="dark", tts="백 년 전 쫓겨난 배신자, 흑무였다."),
    dict(spk="narr", tag="tense", tts="연기 속에서, 가면을 쓴 그림자 닌자들이 쏟아져 나왔다."),
    dict(spk="master", tag="shouting", tts="모두, 아이들을 데리고 어서 피해라.", cap="모두 아이들을 데리고 어서 피해라!"),
    dict(spk="hangyeol", tag="confident", tts="사부님, 여긴 제가 맡을게요."),
    # 22~24 유망주의 실력
    dict(spk="narr", tag="excited", tts="나는 골목을 가로지르며, 그림자 닌자들을 쓰러뜨렸다."),
    dict(spk="narr", tag="intense", tts="다섯, 열, 스물. 그림자들은 바람 매듭에 닿자마자 흩어졌다."),
    dict(spk="taegang", tag="amazed", tts="저 녀석, 진짜 혼자 다 쓸어 버리잖아."),
    # 25~34 위기
    dict(spk="narr", tag="pause dark", tts="그런데 흑무는, 웃고 있었다."),
    dict(spk="heukmu", tag="smug", tts="제법이구나, 꼬마야. 그 힘, 내가 가져가마."),
    dict(spk="narr", tag="tense", tts="흑무가 손을 펴자, 내 바람 매듭이 전부 놈에게 빨려 들어갔다."),
    dict(spk="narr", tag="dark", tts="그 바람이, 몇 배로 커져서 돌아왔다."),
    dict(spk="narr", tag="pause", tts="나는 튕겨 날아가, 돌바닥에 처박혔다."),
    dict(spk="heukmu", tag="smug", tts="마을 최고의 유망주도, 겨우 이 정도구나."),
    dict(spk="narr", tag="tense", tts="연기 손이 나를 내리치려던 순간, 사부님이 막아섰다."),
    dict(spk="narr", tag="pause dark", tts="그리고 사부님은, 그대로 쓰러지셨다."),
    dict(spk="hangyeol", tag="shouting", tts="사부님.", cap="사부님!"),
    dict(spk="master", tag="softly slowly", tts="한결아. 혼자서 다 하려고, 하지 마라.", cap="한결아... 혼자서 다 하려고 하지 마라."),
    # 35~44 각성과 보스 처치
    dict(spk="narr", tag="pause emotional", tts="그제야 알았다. 나는 늘, 혼자서만 이기려 했다는 걸."),
    dict(spk="daon", tag="shouting", tts="한결아, 우리 바람도 가져가.", cap="한결아! 우리 바람도 가져가!"),
    dict(spk="narr", tag="amazed", tts="다온이, 태강이, 아이들이 바람개비를 높이 들었다."),
    dict(spk="narr", tag="amazed", tts="수백 개의 바람개비가 돌며, 모든 바람이 나에게 모여들었다."),
    dict(spk="narr", tag="intense", tts="은방울이 울리고, 내 두 눈이 파랗게 빛났다."),
    dict(spk="narr", tag="pause excited", tts="각성. 바람이 거대한 푸른 학이 되어, 하늘을 덮었다."),
    dict(spk="heukmu", tag="tense", tts="말도 안 돼. 그 바람을, 어떻게.", cap="말도 안 돼...! 그 바람을, 어떻게...!"),
    dict(spk="hangyeol", tag="confident", tts="혼자가 아니야. 이건, 운무곡 전체의 바람이다.", cap="혼자가 아니야. 이건, 운무곡 전체의 바람이다!"),
    dict(spk="narr", tag="excited", tts="푸른 학이 내리꽂히자, 흑무의 연기가 찢겨 나갔다."),
    dict(spk="narr", tag="calm", tts="흑무는 깨진 가면만 남기고, 흩어졌다."),
    # 45~46 결말
    dict(spk="narr", tag="pause warmly", tts="아침 해가 뜨자, 사부님이 눈을 뜨셨다."),
    dict(spk="narr", tag="pause emotional slowly", tts="그리고 그날 밤, 꺼졌던 등불이 다시 켜졌다. 이번 축제는, 모두가 함께였다."),
]
