# -*- coding: utf-8 -*-
"""15편 (3D): NPC가 플레이어를 키우는 게임. (완전 오리지널 세계관, 기존 게임·작품 이름 없음)

spk: narr(하루 내레이션, 남자) / haru(하루, 초보 플레이어 소년) / roko(로코 아저씨, NPC 상인)
     / bera(베라 할머니, NPC 대장장이) / kai(카이, 서버 1위 소년) / sys(게임 시스템 안내 음성)
tts: 읽을 문장 (느낌표 없이), cap: 화면 자막(없으면 tts). tag: 감정 (줄 앞 쉼과 음량)
"""
TITLE = ("NPC가 몰래", "플레이어를 키우는 게임")

LINES = [
    # 0~6 훅: NPC는 살아 있었다 / 초보 하루
    dict(spk="narr", tag="intense", tts="이 게임의 NPC들은, 사실 살아 있었다."),
    dict(spk="narr", tag="mysterious", tts="플레이어가 로그아웃하면, 그들은 몰래 수다를 떨었다."),
    dict(spk="roko", tag="smug", tts="오늘도 그 초보 왔어? 또 졌다며?"),
    dict(spk="narr", tag="pause", tts="그 초보가, 바로 나였다. 닉네임 하루. 레벨 일.", cap="그 초보가, 바로 나였다. 닉네임 하루. 레벨 1."),
    dict(spk="narr", tag="softly", tts="나는 슬라임한테도 졌다. 하루에 열 번씩."),
    dict(spk="kai", tag="smug", tts="야, 초보. 이 서버에서 나가. 눈에 거슬려."),
    dict(spk="narr", tag="tense", tts="서버 일 위 카이. 그는 날 볼 때마다, 시작 지점으로 날려 보냈다.", cap="서버 1위 카이. 그는 날 볼 때마다, 시작 지점으로 날려 보냈다."),
    # 7~13 NPC들이 몰래 키움
    dict(spk="narr", tag="pause mysterious", tts="그런데 그날부터, 이상한 일이 생겼다."),
    dict(spk="roko", tag="warmly", tts="어이 손님. 이 칼, 오늘만 일 코인이야.", cap="어이 손님. 이 칼, 오늘만 1코인이야."),
    dict(spk="narr", tag="amazed", tts="상점의 전설 칼이, 일 코인이었다.", cap="상점의 전설 칼이, 1코인이었다."),
    dict(spk="narr", tag="calm", tts="퀘스트 NPC는 정답을 흘렸고, 대장장이 할머니는 칼을 공짜로 강화해 줬다."),
    dict(spk="bera", tag="warmly", tts="어머, 손이 미끄러졌네. 플러스 십 강화야.", cap="어머, 손이 미끄러졌네. +10 강화야."),
    dict(spk="narr", tag="mysterious", tts="길을 잃으면, 늘 누군가 숨겨진 길 앞에 서 있었다."),
    dict(spk="narr", tag="excited", tts="나는 매일 밤, 숨겨진 던전에서 레벨을 올렸다."),
    # 14~21 결승전과 1위
    dict(spk="narr", tag="pause excited", tts="한 달 뒤. 레벨 일이던 내 이름이, 서버 순위표 꼭대기에 올라갔다.", cap="한 달 뒤. 레벨 1이던 내 이름이, 서버 순위표 꼭대기에 올라갔다."),
    dict(spk="kai", tag="shouting", tts="뭐야. 초보가 어떻게 여기까지 왔어?", cap="뭐야?! 초보가 어떻게 여기까지 왔어?"),
    dict(spk="narr", tag="tense", tts="서버 결승전. 상대는, 카이였다."),
    dict(spk="narr", tag="intense", tts="카이의 불꽃 검이 쏟아졌지만, 할머니가 강화해 준 칼이 전부 막아 냈다."),
    dict(spk="narr", tag="intense", tts="그리고 마지막 한 방. 카이가, 시작 지점으로 날아갔다."),
    dict(spk="sys", tag="excited", tts="새로운 서버 일 위, 하루.", cap="새로운 서버 1위, 하루!"),
    dict(spk="narr", tag="warmly", tts="광장의 NPC들이, 아무도 몰래 주먹을 꽉 쥐었다."),
    dict(spk="roko", tag="softly", tts="해냈구나, 꼬마."),
    # 22~29 비밀과 삭제 공지
    dict(spk="narr", tag="pause mysterious", tts="그날 밤, 로그아웃한 척 숨어 있다가 들어 버렸다."),
    dict(spk="roko", tag="warmly", tts="우리가 키운 녀석 중에, 저 녀석이 제일 빨리 컸어."),
    dict(spk="bera", tag="calm", tts="원래 우린, 매번 지기만 하는 아이를 하나씩 키운다우."),
    dict(spk="narr", tag="amazed", tts="NPC들은 몰래, 사람을 키우고 있었던 거다."),
    dict(spk="sys", tag="pause tense", tts="공지. 내일 업데이트에서, 오래된 NPC를 삭제합니다."),
    dict(spk="narr", tag="dark", tts="삭제 목록 맨 위에, 로코 아저씨의 이름이 있었다."),
    dict(spk="narr", tag="tense", tts="아저씨의 몸이, 지지직 깨지기 시작했다."),
    dict(spk="roko", tag="softly", tts="괜찮아. 우리 같은 NPC는, 원래 언젠가 지워져."),
    # 30~41 지키기
    dict(spk="haru", tag="shouting", tts="안 돼요. 아저씨가 없었으면, 저는 아직 레벨 일이에요.", cap="안 돼요! 아저씨가 없었으면, 저는 아직 레벨 1이에요!"),
    dict(spk="narr", tag="pause", tts="방법은 하나뿐이었다. 서버 일 위 보상, 소원 상자.", cap="방법은 하나뿐이었다. 서버 1위 보상, 소원 상자."),
    dict(spk="narr", tag="tense", tts="상자는 업데이트 직전까지, 일 위를 지켜야만 열렸다.", cap="상자는 업데이트 직전까지, 1위를 지켜야만 열렸다."),
    dict(spk="narr", tag="intense", tts="서버의 고수들이, 밤새 내 자리를 노리고 몰려왔다."),
    dict(spk="narr", tag="tense", tts="새벽, 마지막 도전자가 나타났다. 카이였다."),
    dict(spk="kai", tag="calm", tts="걱정 마. 이번엔 싸우러 온 거 아니야."),
    dict(spk="narr", tag="excited", tts="카이가 내 옆에 서서, 남은 도전자들을 함께 막아 냈다."),
    dict(spk="kai", tag="warmly", tts="사실 나도, 초보 때 그 아저씨 일 코인 칼로 컸거든.", cap="사실 나도, 초보 때 그 아저씨 1코인 칼로 컸거든."),
    dict(spk="sys", tag="pause calm", tts="업데이트 일 분 전. 서버 일 위 보상, 소원 상자가 열립니다.", cap="업데이트 1분 전. 서버 1위 보상, 소원 상자가 열립니다."),
    dict(spk="narr", tag="amazed", tts="전설 무기. 코인 일억 개. 그리고 맨 아래, 작은 글씨 한 줄.", cap="전설 무기. 코인 1억 개. 그리고 맨 아래, 작은 글씨 한 줄."),
    dict(spk="haru", tag="pause emotional", tts="이 NPC를, 지워지지 않게 해 주세요."),
    dict(spk="narr", tag="pause", tts="업데이트가 끝나고, 나는 떨리는 손으로 다시 접속했다."),
    # 42~46 결말
    dict(spk="roko", tag="warmly", tts="어이 손님. 이 칼, 오늘만 일 코인이야.", cap="어이 손님. 이 칼, 오늘만 1코인이야."),
    dict(spk="narr", tag="pause warmly", tts="로코 아저씨는, 그대로 거기 있었다."),
    dict(spk="narr", tag="calm", tts="오늘, 서버에 새 초보가 들어왔다. 슬라임한테 지고 있었다."),
    dict(spk="narr", tag="pause emotional slowly", tts="나는 숨겨진 길 앞에, 슬쩍 서 있었다. 이번엔, 내가 키울 차례니까."),
]
