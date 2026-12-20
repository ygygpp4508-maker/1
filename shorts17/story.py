# -*- coding: utf-8 -*-
"""17편 (3D): 들어온 손님은 7명, 나간 손님은 6명. (편의점 알바의 밤샘 추리, 완전 오리지널)

spk: narr(도하 내레이션, 남자) / doha(도하, 19살 야간 알바생) / serin(세린, 16살 여학생)
     / mask(검은 마스크 남자) / cop(경찰)
tts: 읽을 문장 (느낌표 없이, 숫자는 한글), cap: 화면 자막(없으면 tts). tag: 감정 (줄 앞 쉼과 음량)
"""
TITLE = ("들어온 손님은 7명,", "나간 손님은 6명")

LINES = [
    # 0~6 훅: 7명 들어오고 6명 나감 / 컵라면
    dict(spk="narr", tag="intense", tts="새벽 세 시. 편의점 CCTV에 손님 일곱 명이 들어왔다.", cap="새벽 3시. 편의점 CCTV에 손님 7명이 들어왔다."),
    dict(spk="narr", tag="mysterious", tts="그런데 나간 건, 여섯 명이었다.", cap="그런데 나간 건, 6명이었다."),
    dict(spk="narr", tag="calm", tts="나는 도하. 이 편의점의 야간 알바생이다."),
    dict(spk="narr", tag="calm", tts="비 오는 밤엔 손님이 거의 없다. 그래서 창고에서 물건을 채우고 있었다."),
    dict(spk="narr", tag="pause mysterious", tts="계산대로 돌아오니, 가게 안엔 아무도 없었다."),
    dict(spk="narr", tag="mysterious", tts="창가 테이블 위에, 컵라면 하나만 김을 내고 있었다."),
    dict(spk="doha", tag="calm", tts="손님? 라면 다 불어요."),
    # 7~13 CCTV 세기
    dict(spk="narr", tag="pause tense", tts="대답은 없었다. 나는 CCTV를 돌려 보았다."),
    dict(spk="narr", tag="calm", tts="두 시 사십 분. 택시 기사 아저씨, 배달 기사, 대학생 둘.", cap="2시 40분. 택시 기사 아저씨, 배달 기사, 대학생 둘."),
    dict(spk="narr", tag="calm", tts="강아지와 할아버지, 노란 비니의 여학생, 그리고 검은 마스크 남자."),
    dict(spk="narr", tag="tense", tts="하나, 둘, 셋. 나가는 사람을 세어 보니, 여섯.", cap="하나, 둘, 셋... 나가는 사람을 세어 보니, 여섯."),
    dict(spk="narr", tag="pause dark", tts="노란 비니의 여학생이, 나간 화면이 없었다."),
    dict(spk="narr", tag="tense", tts="뒷문은 잠겨 있고, 화장실도 비어 있었다."),
    dict(spk="doha", tag="tense", tts="그럼 그 애는, 대체 어디로 간 거지?"),
    # 14~21 추리
    dict(spk="narr", tag="pause mysterious", tts="첫 번째 단서는, 컵라면이었다."),
    dict(spk="narr", tag="calm", tts="물은 부어져 있는데, 젓가락은 포장도 안 뜯겨 있었다."),
    dict(spk="narr", tag="calm", tts="면은 아직 덜 불어 있었다. 물 부은 지 삼 분도 안 됐다는 뜻이다.", cap="면은 아직 덜 불어 있었다. 물 부은 지 3분도 안 됐다는 뜻이다."),
    dict(spk="narr", tag="tense", tts="먹으려던 라면을 두고, 갑자기 숨어야 할 일이 생긴 거다."),
    dict(spk="narr", tag="pause mysterious", tts="두 번째 단서는, 컵라면 밑에 깔린 영수증이었다."),
    dict(spk="narr", tag="amazed", tts="컵라면 하나, 그리고 핫팩 세 개.", cap="컵라면 1개, 그리고 핫팩 3개."),
    dict(spk="doha", tag="amazed", tts="실내에서 핫팩을 세 개나? 추운 데 오래 있을 생각이었어."),
    dict(spk="narr", tag="tense", tts="이 가게에서 제일 추운 곳은, 딱 한 군데다."),
    # 22~29 발견과 마스크 남자
    dict(spk="narr", tag="pause tense", tts="나는 음료 냉장 창고의 문을, 조용히 열었다."),
    dict(spk="narr", tag="softly", tts="음료 상자 뒤에, 그 애가 핫팩을 꼭 쥐고 웅크리고 있었다."),
    dict(spk="serin", tag="softly", tts="쉿. 그 아저씨, 아직 밖에 있어요?", cap="쉿. 그 아저씨... 아직 밖에 있어요?"),
    dict(spk="narr", tag="dark", tts="창밖을 보니, 검은 마스크 남자가 빗속에 서서 가게 안을 보고 있었다."),
    dict(spk="serin", tag="tense", tts="저 사람이 차 유리 깨는 걸 봤어요. 그래서 계속 따라와요."),
    dict(spk="narr", tag="tense", tts="CCTV 속 그 남자는, 그 애가 들어오고 딱 일 분 뒤에 들어왔다.", cap="CCTV 속 그 남자는, 그 애가 들어오고 딱 1분 뒤에 들어왔다."),
    dict(spk="narr", tag="dark", tts="그리고 물건은 하나도 안 사고, 진열대만 훑고 나갔다."),
    dict(spk="doha", tag="warmly", tts="여기서 꼼짝 말고 기다려. 내가 지킬게."),
    # 30~41 버티기
    dict(spk="narr", tag="pause tense", tts="계산대로 돌아오자마자, 문 종소리가 울렸다."),
    dict(spk="mask", tag="dark", tts="아까 노란 모자 쓴 여자애, 여기 들어왔지?"),
    dict(spk="doha", tag="calm", tts="아뇨. 오늘은 손님이 거의 없었는데요."),
    dict(spk="mask", tag="intense", tts="거짓말하지 마. 저 라면, 누가 먹던 거야?"),
    dict(spk="narr", tag="tense", tts="나는 계산대 밑, 소리 없는 비상벨을 눌렀다."),
    dict(spk="narr", tag="tense", tts="경찰이 오는 데 걸리는 시간은, 약 삼 분.", cap="경찰이 오는 데 걸리는 시간은, 약 3분."),
    dict(spk="doha", tag="calm", tts="아, 그거 제 거예요. 손님도 하나 드실래요? 딱 삼 분이면 돼요.", cap="아, 그거 제 거예요. 손님도 하나 드실래요? 딱 3분이면 돼요."),
    dict(spk="mask", tag="intense", tts="비켜. 창고 좀 봐야겠어."),
    dict(spk="narr", tag="intense", tts="남자가 창고 쪽으로 성큼 걸어갔다. 나는 그 앞을 가로막았다."),
    dict(spk="doha", tag="shouting", tts="거긴 직원만 들어갈 수 있어요.", cap="거긴 직원만 들어갈 수 있어요!"),
    dict(spk="narr", tag="intense", tts="그 순간, 유리문 밖으로 빨갛고 파란 불빛이 번쩍였다."),
    dict(spk="cop", tag="shouting", tts="꼼짝 마. 차량 털이 신고 들어온 그 사람 맞지?", cap="꼼짝 마! 차량 털이 신고 들어온 그 사람 맞지?"),
    # 42~47 결말
    dict(spk="narr", tag="pause warmly", tts="라면이 익는 삼 분. 경찰이 오기엔, 충분한 시간이었다.", cap="라면이 익는 3분. 경찰이 오기엔, 충분한 시간이었다."),
    dict(spk="narr", tag="warmly", tts="그날 CCTV엔, 일곱 명이 들어오고 일곱 명이 나갔다. 경찰차까지 포함해서.", cap="그날 CCTV엔, 7명이 들어오고 7명이 나갔다. 경찰차까지 포함해서."),
    dict(spk="narr", tag="pause calm", tts="다음 날 밤. 그 애가 엄마 손을 잡고 다시 왔다."),
    dict(spk="serin", tag="warmly", tts="어제 라면은 다 불었죠? 오늘은 제가 살게요."),
    dict(spk="narr", tag="warmly", tts="계산대 위엔, 컵라면 두 개와 핫팩 하나가 놓여 있었다."),
    dict(spk="narr", tag="pause emotional slowly", tts="그날 이후 나는, 손님이 들어오면 꼭 세어 본다. 들어온 만큼, 무사히 나가는지."),
]
