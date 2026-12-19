# -*- coding: utf-8 -*-
"""12편 (3D): 알바생이라 무시하던 손님들, 사실 이 백화점은 내 생일 선물.

spk: narr(도현 내레이션, 남자) / dohyun(도현) / sua(동료 알바 수아) / lady(최 사모) / son(아들 재민)
     / mgr(박 매니저) / gp(회장 할아버지) / sec(비서)
tts: 읽을 문장 (느낌표 없이), cap: 화면 자막(없으면 tts). tag: 감정 (줄 앞 쉼과 음량)
"""
TITLE = ("알바생이라 무시하던 손님들,", "사실 이 백화점은 내 생일 선물")

LINES = [
    dict(spk="narr", tag="mysterious", tts="이 백화점에선, 카드 색깔이 곧 사람의 등급이다."),
    dict(spk="narr", tag="calm", tts="블랙카드 손님이 오면, 직원들은 문 앞까지 뛰어나간다."),
    dict(spk="narr", tag="calm", tts="나는 이 백화점 일 층에서 일하는 알바생, 도현.", cap="나는 이 백화점 1층에서 일하는 알바생, 도현."),
    dict(spk="narr", tag="softly", tts="그리고 오늘은, 내 스무 살 생일이었다."),
    dict(spk="sua", tag="warmly", tts="도현아, 생일 축하해. 이따 퇴근하고 케이크 먹자.", cap="도현아, 생일 축하해! 이따 퇴근하고 케이크 먹자."),
    dict(spk="narr", tag="pause tense", tts="그때 회전문이 돌고, 직원들이 일제히 허리를 숙였다."),
    dict(spk="narr", tag="tense", tts="블랙카드 브이아이피, 최 사모님과 아들 재민.", cap="블랙카드 VIP, 최 사모님과 아들 재민."),
    dict(spk="lady", tag="smug", tts="어머, 길 막고 서 있지 마. 알바 냄새 배잖아."),
    dict(spk="narr", tag="pause dark", tts="사모님은 마시던 커피를, 내 가슴에 그대로 쏟았다."),
    dict(spk="lady", tag="shouting", tts="어머 이거 봐. 네가 부딪혀서 내 코트 버렸잖아.", cap="어머, 이거 봐! 네가 부딪혀서 내 코트 버렸잖아!"),
    dict(spk="narr", tag="dark", tts="그 코트엔, 커피 한 방울도 묻지 않았다."),
    dict(spk="son", tag="smug", tts="엄마, 나 라이브 켰어. 알바 참교육 간다.", cap="엄마, 나 라이브 켰어. 알바 참교육 간다~"),
    dict(spk="narr", tag="tense", tts="재민은 휴대폰을, 내 얼굴에 들이밀었다."),
    dict(spk="narr", tag="calm", tts="브이아이피 앞에선 고개부터 숙이는 박 매니저가, 달려왔다.",
         cap="VIP 앞에선 고개부터 숙이는 박 매니저가 달려왔다."),
    dict(spk="mgr", tag="shouting", tts="도현 씨, 뭐 해. 당장 무릎 꿇고 사과드려.", cap="도현 씨, 뭐 해! 당장 무릎 꿇고 사과드려!"),
    dict(spk="narr", tag="pause softly", tts="잘못한 건 없었다. 그래도, 고개를 숙였다."),
    dict(spk="dohyun", tag="softly", tts="죄송합니다, 손님."),
    dict(spk="lady", tag="smug", tts="죄송하면 다야? 내가 여기서 일 년에 얼마를 쓰는데."),
    dict(spk="narr", tag="pause dark", tts="사모님은 블랙카드를, 내 발밑에 휙 던졌다."),
    dict(spk="lady", tag="smug", tts="주워 봐. 이 카드 한 장이면, 너 같은 알바 백 명은 산다."),
    dict(spk="narr", tag="dark", tts="매장 안 손님들이, 키득키득 웃었다."),
    dict(spk="son", tag="smug", tts="형, 시급 얼마예요? 이 신발 한 짝도 못 사겠네."),
    dict(spk="lady", tag="cold", tts="이 알바 당장 잘라요. 안 그러면 이 백화점, 끊을 거예요."),
    dict(spk="mgr", tag="shouting", tts="도현 씨, 오늘부로 해고야. 조끼 벗어.", cap="도현 씨, 오늘부로 해고야! 조끼 벗어."),
    dict(spk="narr", tag="pause softly slowly", tts="나는 천천히, 가슴의 이름표를 뗐다."),
    dict(spk="narr", tag="pause mysterious", tts="바로 그때, 백화점 전체의 불이 한꺼번에 꺼졌다."),
    dict(spk="narr", tag="amazed", tts="천장 화면에 글자가 떴다. 도현 사장님, 스무 살 생일 축하합니다.",
         cap="천장 화면에 글자가 떴다. '도현 사장님, 스무 살 생일 축하합니다.'"),
    dict(spk="narr", tag="tense", tts="정문으로 검은 정장들이 들어왔다. 맨 앞엔, 백발의 노인."),
    dict(spk="mgr", tag="pause tense", tts="회, 회장님? 회장님이 여긴 어떻게.", cap="회, 회장님...? 회장님이 여긴 어떻게..."),
    dict(spk="narr", tag="calm", tts="이 백화점을 세운 그룹 회장님. 우리 할아버지였다."),
    dict(spk="gp", tag="pause warmly", tts="기억하지? 맨 아래서 일 년을 버티면, 이 백화점을 주겠다고."),
    dict(spk="gp", tag="warmly", tts="생일 축하한다. 오늘부터 이 백화점은, 네 거다."),
    dict(spk="sec", tag="calm", tts="사장님, 새 이름표입니다."),
    dict(spk="narr", tag="pause amazed", tts="사모님 얼굴이 하얗게 질렸다. 라이브 채팅창은, 뒤집혔다."),
    dict(spk="lady", tag="tense", tts="사, 사장님. 제가 몰라 뵙고.", cap="사, 사장님... 제가 몰라 뵙고..."),
    dict(spk="narr", tag="calm", tts="나는 바닥의 블랙카드를 주워, 사모님께 돌려드렸다."),
    dict(spk="dohyun", tag="confident", tts="최 사모님. 오늘부로, 저희 백화점 출입 금지입니다."),
    dict(spk="narr", tag="excited", tts="계산대 화면에 빨간 글자. 브이아이피 자격, 영구 정지.",
         cap="계산대 화면에 빨간 글자. 'VIP 자격, 영구 정지.'"),
    dict(spk="son", tag="tense", tts="엄마, 우리 카드 다 막혔대.", cap="엄마... 우리 카드 다 막혔대!"),
    dict(spk="narr", tag="calm", tts="경호원들이 두 사람을, 정문 밖까지 정중히 안내했다."),
    dict(spk="mgr", tag="pause tense", tts="사, 사장님. 저는 그냥 시키는 대로.", cap="사, 사장님... 저는 그냥 시키는 대로..."),
    dict(spk="dohyun", tag="confident", tts="매니저님. 사람을 카드 색깔로 보는 직원은, 이제 필요 없어요."),
    dict(spk="narr", tag="calm", tts="그날, 조끼를 벗은 사람은 내가 아니라 박 매니저였다."),
    dict(spk="narr", tag="pause warmly", tts="그날 밤, 수아와 직원들이 작은 케이크에 초를 켰다."),
    dict(spk="narr", tag="pause emotional slowly", tts="그리고 새 규칙이 생겼다. 카드 색깔 말고, 사람을 볼 것."),
]
