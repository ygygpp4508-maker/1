# -*- coding: utf-8 -*-
"""14편 (3D): 지구행 마지막 우주선, 좌석은 하나. (완전 오리지널 세계관)

spk: narr(노아 내레이션, 남자) / noah(노아) / byeol(별이, 친구) / ma(마 회장, 부자)
     / pan(판 할아버지, 정비공) / moa(정거장 AI 모아) / kid(정거장 아이)
tts: 읽을 문장 (느낌표 없이), cap: 화면 자막(없으면 tts). tag: 감정 (줄 앞 쉼과 음량)
"""
TITLE = ("지구행 마지막 우주선,", "좌석은 하나")

LINES = [
    # 0~4 사고와 규칙
    dict(spk="narr", tag="intense", tts="쾅. 정거장 하늘섬 칠 호의 원자로가 멈췄다.", cap="쾅! 정거장 하늘섬 7호의 원자로가 멈췄다."),
    dict(spk="moa", tag="calm", tts="경고. 남은 산소는 스물네 시간입니다."),
    dict(spk="narr", tag="tense", tts="지구로 가는 셔틀은 단 한 대. 좌석은, 하나였다."),
    dict(spk="moa", tag="calm", tts="좌석은 포인트가 가장 높은 주민에게 드립니다."),
    dict(spk="narr", tag="calm", tts="이곳에선 일을 하면 포인트를 받고, 그 포인트로 산소와 밥을 산다."),
    # 5~12 경쟁과 주인공
    dict(spk="narr", tag="tense", tts="그날부터 사람들은, 서로의 포인트를 빼앗기 시작했다."),
    dict(spk="ma", tag="smug", tts="내 포인트가 백만이다. 그 좌석은 내 거야."),
    dict(spk="narr", tag="calm", tts="정거장 최고 부자, 마 회장이었다."),
    dict(spk="narr", tag="pause", tts="나는 노아. 내 포인트는, 영 점이었다.", cap="나는 노아. 내 포인트는, 0점이었다."),
    dict(spk="narr", tag="softly", tts="매일 번 포인트를, 아이들 산소값으로 다 내줬으니까."),
    dict(spk="byeol", tag="worried", tts="노아야, 이번엔 너도 포인트 좀 모아. 너도 살아야지."),
    dict(spk="noah", tag="warmly", tts="괜찮아. 너희가 숨 쉬면, 그걸로 됐어."),
    dict(spk="pan", tag="calm", tts="노아야, 셔틀 비행 연습은 계속하고 있냐?"),
    dict(spk="narr", tag="calm", tts="판 할아버지와 매일 밤 몰래 한 비행 연습. 벌써 오천 번이 넘었다.", cap="판 할아버지와 매일 밤 몰래 한 비행 연습. 벌써 5000번이 넘었다."),
    # 14~20 산소 위기
    dict(spk="narr", tag="pause dark", tts="남은 시간 여섯 시간. 정거장 불빛이 하나씩 꺼졌다."),
    dict(spk="narr", tag="dark", tts="마 회장은 포인트를 더 모으려고, 남은 산소 탱크까지 전부 사들였다."),
    dict(spk="narr", tag="tense", tts="아이들이 숨이 막혀, 하나둘 쓰러지기 시작했다."),
    dict(spk="noah", tag="shouting", tts="회장님, 산소 좀 나눠 주세요. 아이들이 숨을 못 쉬어요.", cap="회장님, 산소 좀 나눠 주세요! 아이들이 숨을 못 쉬어요!"),
    dict(spk="ma", tag="smug", tts="영 점짜리가 어디서 명령이야. 저리 꺼져.", cap="0점짜리가 어디서 명령이야. 저리 꺼져."),
    dict(spk="narr", tag="pause", tts="경비 로봇이 나를 바닥에 내던졌다."),
    dict(spk="narr", tag="softly", tts="나는 내 마지막 산소 캔을, 쓰러진 별이에게 씌워 주었다."),
    # 21~31 반전
    dict(spk="narr", tag="pause tense", tts="그리고, 탑승 시간이 되었다."),
    dict(spk="moa", tag="calm", tts="최종 포인트를 발표합니다. 일 위, 마 회장. 백이십만 점.", cap="최종 포인트를 발표합니다. 1위, 마 회장. 120만 점."),
    dict(spk="ma", tag="smug", tts="비켜라, 가난뱅이들. 지구는 내가 간다."),
    dict(spk="narr", tag="pause", tts="그런데 회장이 셔틀 문에 손을 대자, 빨간 경고음이 울렸다."),
    dict(spk="moa", tag="calm", tts="탑승 거부."),
    dict(spk="ma", tag="shouting", tts="뭐? 내가 일 등인데, 왜.", cap="뭐?! 내가 1등인데, 왜!"),
    dict(spk="moa", tag="calm", tts="방금 발표한 건, 가짜 포인트입니다."),
    dict(spk="moa", tag="pause calm", tts="이 정거장의 진짜 포인트는, 남에게 나눠 준 숨의 양입니다."),
    dict(spk="narr", tag="amazed", tts="전광판의 숫자가 뒤집혔다. 마 회장, 영 점.", cap="전광판의 숫자가 뒤집혔다. 마 회장, 0점."),
    dict(spk="narr", tag="pause amazed", tts="그리고 일 위는, 나였다.", cap="그리고 1위는... 나였다."),
    dict(spk="noah", tag="amazed", tts="제가요?"),
    # 32~37 조종석
    dict(spk="moa", tag="calm", tts="그리고 그 좌석은 승객석이 아닙니다. 조종석입니다."),
    dict(spk="narr", tag="amazed", tts="셔틀은 정거장 전체를 끌고 갈 수 있었다. 조종할 사람만 있다면."),
    dict(spk="pan", tag="confident", tts="오천 번 연습한 녀석이, 바로 여기 있지.", cap="5000번 연습한 녀석이, 바로 여기 있지."),
    dict(spk="narr", tag="pause", tts="나는 조종석에 앉았다. 손이 떨렸다."),
    dict(spk="byeol", tag="warmly", tts="노아야, 너라면 할 수 있어."),
    dict(spk="narr", tag="excited", tts="엔진 점화. 정거장 전체가, 지구를 향해 움직이기 시작했다."),
    # 38~43 운석우
    dict(spk="moa", tag="tense", tts="경고. 정면에 운석 떼가 접근합니다."),
    dict(spk="narr", tag="intense", tts="수백 개의 운석이, 비처럼 쏟아졌다."),
    dict(spk="narr", tag="excited", tts="나는 연습 때처럼, 운석 사이를 하나씩 빠져나갔다."),
    dict(spk="pan", tag="shouting", tts="마지막 큰 놈이다. 지금 꺾어라, 노아.", cap="마지막 큰 놈이다! 지금 꺾어라, 노아!"),
    dict(spk="narr", tag="intense", tts="정거장이 거대한 운석을, 종이 한 장 차이로 스쳐 지나갔다."),
    dict(spk="narr", tag="pause amazed", tts="그리고 창밖으로, 파란 지구가 떠올랐다."),
    # 44~46 결말
    dict(spk="ma", tag="softly", tts="꼬마야, 미안하다. 그리고 고맙다."),
    dict(spk="narr", tag="pause warmly", tts="그날, 정거장 사람들은 한 명도 빠짐없이 지구에 내렸다."),
    dict(spk="narr", tag="pause emotional slowly", tts="그리고 지구에서도, 일 등은 이렇게 정해진다. 많이 가진 사람이 아니라, 많이 나눈 사람.", cap="그리고 지구에서도, 1등은 이렇게 정해진다. 많이 가진 사람이 아니라, 많이 나눈 사람."),
]
