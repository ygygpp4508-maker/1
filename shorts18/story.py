# -*- coding: utf-8 -*-
"""18편 (3D): 사형수 100명이 풀섬에 보내졌다. (동양 판타지 생존물, 완전 오리지널)

spk: narr(류 내레이션, 남자) / ryu(류, 누명 쓴 궁궐 정원사) / jin(진, 덩치 큰 사형수)
     / soha(소하, 칼잡이 여자 사형수) / officer(감독관)
tts: 읽을 문장 (느낌표 없이, 숫자는 한글), cap: 화면 자막(없으면 tts). tag: 감정 (줄 앞 쉼과 음량)
"""
TITLE = ("사형수 100명이 풀섬에 보내졌다,", "돌아온 건 1명")

LINES = [
    # 0~5 훅과 유배
    dict(spk="narr", tag="intense", tts="사형수 백 명이 풀섬으로 보내졌다.", cap="사형수 100명이 풀섬으로 보내졌다."),
    dict(spk="narr", tag="mysterious", tts="그리고 돌아온 건, 단 한 명이었다.", cap="그리고 돌아온 건, 단 1명이었다."),
    dict(spk="narr", tag="calm", tts="나는 류. 왕궁의 정원사였다."),
    dict(spk="narr", tag="dark", tts="매화나무를 죽였다는 누명으로, 사형수가 됐다."),
    dict(spk="officer", tag="intense", tts="천년 씨앗을 가져오는 자, 죄를 사면한다."),
    dict(spk="narr", tag="dark", tts="그렇게 우리는, 안개 속 섬에 버려졌다."),
    # 6~13 멈추면 풀이 된다
    dict(spk="narr", tag="pause amazed", tts="섬은 눈부시게 아름다웠다. 온 땅이 초록 풀로 덮여 있었다."),
    dict(spk="jin", tag="amazed", tts="이게 지옥이라고? 천국이잖아."),
    dict(spk="narr", tag="calm", tts="덩치 큰 진이, 풀밭에 털썩 주저앉았다."),
    dict(spk="narr", tag="tense", tts="십 초 뒤, 그의 발목을 풀이 감기 시작했다.", cap="10초 뒤, 그의 발목을 풀이 감기 시작했다."),
    dict(spk="jin", tag="shouting", tts="뭐야, 이거 안 떨어져.", cap="뭐야, 이거 안 떨어져!"),
    dict(spk="narr", tag="tense", tts="팔을 잡아 일으키자, 풀은 힘없이 끊어졌다."),
    dict(spk="ryu", tag="intense", tts="멈추지 마요. 여기선 멈추면 풀이 돼요."),
    dict(spk="narr", tag="calm", tts="풀은, 가만히 있는 곳에 뿌리를 내린다."),
    # 14~19 첫날 밤
    dict(spk="narr", tag="pause tense", tts="모두 흩어져 걸었다. 하지만 밤이 되자 문제가 생겼다."),
    dict(spk="soha", tag="tense", tts="계속 걸으면서 어떻게 자?"),
    dict(spk="narr", tag="calm", tts="칼잡이 소하의 말이 맞았다. 그때, 풀 없는 바위가 보였다."),
    dict(spk="ryu", tag="intense", tts="바위 위로 가요. 흙이 없으면 뿌리도 없어요."),
    dict(spk="narr", tag="dark", tts="바위에 못 오른 사람들은, 아침에 풀무덤이 되어 있었다."),
    dict(spk="narr", tag="dark", tts="백 명이던 사형수는, 서른 명으로 줄어 있었다.", cap="100명이던 사형수는, 30명으로 줄어 있었다."),
    # 20~25 풀의 정체
    dict(spk="narr", tag="pause mysterious", tts="섬 한가운데로 갈수록, 풀이 이상해졌다."),
    dict(spk="narr", tag="mysterious", tts="풀 더미마다, 사람 모양이었다."),
    dict(spk="soha", tag="tense", tts="설마, 먼저 온 사람들이야?", cap="설마... 먼저 온 사람들이야?"),
    dict(spk="narr", tag="dark", tts="그 사이엔 녹슨 죄수 팻말. 오십 년 전 날짜였다.", cap="그 사이엔 녹슨 죄수 팻말. 50년 전 날짜였다."),
    dict(spk="narr", tag="dark", tts="이 섬은 해마다, 사형수를 삼키며 커지고 있었다."),
    dict(spk="narr", tag="pause amazed", tts="섬 한가운데 고목 아래, 천년 씨앗이 빛나고 있었다."),
    # 26~35 풀 짐승
    dict(spk="narr", tag="tense", tts="그 앞을, 풀로 된 거대한 짐승이 지키고 있었다."),
    dict(spk="jin", tag="intense", tts="저 씨앗만 있으면, 우린 자유다."),
    dict(spk="narr", tag="intense", tts="진이 달려들자, 짐승이 풀씨 바람을 뿜었다. 진은 그대로 굳었다."),
    dict(spk="narr", tag="dark", tts="멈춘 순간, 풀이 온몸을 뒤덮었다."),
    dict(spk="soha", tag="shouting", tts="진, 안 돼.", cap="진! 안 돼!"),
    dict(spk="narr", tag="tense", tts="풀씨는 몸을 굳게 한다. 멈추게 해서, 풀로 만드는 거다."),
    dict(spk="ryu", tag="intense", tts="숨 참고요. 바람을 등져요."),
    dict(spk="narr", tag="calm", tts="바람을 읽는 건, 정원사의 일이었다."),
    dict(spk="narr", tag="intense", tts="소하가 짐승을 끌고, 나는 나무 밑으로 뛰어들었다."),
    dict(spk="narr", tag="intense", tts="씨앗을 뽑는 순간, 섬의 모든 풀이 쓰러졌다."),
    # 36~40 반전
    dict(spk="narr", tag="pause amazed", tts="풀들이 누렇게 시들었다. 씨앗이, 섬의 심장이었다."),
    dict(spk="narr", tag="amazed", tts="시든 풀 속에서, 사람들이 기침을 하며 깨어났다."),
    dict(spk="jin", tag="calm", tts="콜록. 나, 아직 살아 있냐?"),
    dict(spk="narr", tag="warmly", tts="풀은 사람을 죽인 게 아니라, 재우고 있었다."),
    dict(spk="narr", tag="pause tense", tts="해안에는, 감독관의 배가 기다리고 있었다."),
    # 41~47 결말
    dict(spk="officer", tag="intense", tts="씨앗을 가진 자만 태운다. 나머지는 남아라."),
    dict(spk="narr", tag="dark", tts="왕은 이 씨앗을, 적국 땅에 심으려는 거였다."),
    dict(spk="ryu", tag="calm", tts="이 씨앗이 심어지면, 사람이 살 수 없어요."),
    dict(spk="narr", tag="intense", tts="나는 씨앗을, 흙 없는 바위 틈에 박아 넣었다."),
    dict(spk="narr", tag="calm", tts="빈 손을 본 감독관은, 혼자 배를 돌렸다."),
    dict(spk="narr", tag="pause warmly", tts="그날 기록엔 이렇게 적혔다. 돌아온 자, 단 한 명. 감독관."),
    dict(spk="narr", tag="pause emotional slowly", tts="우리는 돌아가지 않았다. 이제 이 섬엔, 사람이 산다."),
]
