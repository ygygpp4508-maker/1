# -*- coding: utf-8 -*-
"""11편 (3D): 매일 밤 12시, 지도가 다시 그려지는 성.

spk: narr(하린 내레이션, 13살 여자) / harin / dogyeom(도겸, 14 남) / junho(준호, 12 남, 안경) /
     somi(소미, 7 여) / taeo(태오, 10 남) / keeper(성지기 그림자 -> 첫 번째 길 잃은 아이)
tts: 읽을 문장, cap: 화면 자막(없으면 tts). tag: 감정 (줄 앞 쉼과 음량)
"""
TITLE = ("매일 밤 12시,", "지도가 다시 그려지는 성")

LINES = [
    dict(spk="narr", tag="mysterious", tts="이 성의 지도는, 밤 열두 시마다 다시 그려진다.",
         cap="이 성의 지도는, 밤 12시마다 다시 그려진다."),
    dict(spk="narr", tag="intense", tts="종이 울리면 복도가 통째로 움직이고, 계단이 뒤집히고, 어제 걷던 길은 사라진다."),
    dict(spk="narr", tag="pause calm", tts="우리 다섯은, 눈을 떠 보니, 이 성 안에 있었다."),
    dict(spk="narr", tag="softly", tts="마지막 기억은, 눈보라 치던 숲에서 길을 잃은 것뿐이었다."),
    dict(spk="dogyeom", tag="shouting", tts="여기 어디야? 문은 어디 있어?"),
    dict(spk="narr", tag="tense", tts="성문은 아무리 밀어도, 꿈쩍도 하지 않았다."),
    dict(spk="narr", tag="pause mysterious", tts="대신 큰 홀 벽에, 커다란 지도가 걸려 있었다."),
    dict(spk="narr", tag="calm", tts="지도 위엔 그림 세 개. 열쇠, 시계, 그리고 촛불."),
    dict(spk="junho", tag="calm", tts="이 그림들, 가야 할 방 표시 같은데?"),
    dict(spk="narr", tag="calm", tts="그날 밤, 우리는 열쇠 그림이 있는 방을 찾아갔다."),
    dict(spk="narr", tag="pause intense", tts="문을 열자, 바닥이 통째로 꺼졌다."),
    dict(spk="taeo", tag="shouting", tts="으아악 살려 줘", cap="으아악! 살려 줘!"),
    dict(spk="narr", tag="intense", tts="도겸이가 간신히 태오 손을 잡아 끌어올렸다."),
    dict(spk="narr", tag="pause dark", tts="그리고 자정. 종이 울렸다."),
    dict(spk="narr", tag="tense", tts="벽이 움직이는 소리가, 밤새 성 전체를 울렸다."),
    dict(spk="narr", tag="pause calm", tts="아침이 되자, 지도가 바뀌어 있었다."),
    dict(spk="junho", tag="excited", tts="봐, 열쇠 그림이 다른 칸으로 옮겨 갔어", cap="봐! 열쇠 그림이, 다른 칸으로 옮겨 갔어!"),
    dict(spk="narr", tag="amazed", tts="규칙은 이거였다. 지도에 그림이 나타난 방으로, 다음 날 길이 열린다."),
    dict(spk="narr", tag="pause amazed", tts="둘째 날, 시계 그림을 따라가자 거꾸로 뒤집힌 계단이 나왔다."),
    dict(spk="somi", tag="excited", tts="언니, 우리 천장에 서 있어", cap="언니! 우리 천장에 서 있어!"),
    dict(spk="narr", tag="mysterious", tts="계단 끝 시계탑의 바늘은, 열두 시 일 분 전에 멈춰 있었다.",
         cap="계단 끝 시계탑의 바늘은, 12시 1분 전에 멈춰 있었다."),
    dict(spk="narr", tag="pause mysterious", tts="셋째 날엔, 촛불 그림을 따라갔다. 복도엔 움직이는 초상화들이 걸려 있었다."),
    dict(spk="narr", tag="tense", tts="그림 속 아이들은 모두, 우리처럼 낡은 겨울 외투를 입고 있었다."),
    dict(spk="taeo", tag="softly", tts="저 애들도, 여기 갇혔던 거야?", cap="저 애들도... 여기 갇혔던 거야?"),
    dict(spk="narr", tag="pause ominous", tts="그날 밤, 처음으로 그것을 봤다."),
    dict(spk="narr", tag="ominous", tts="자정마다 홀에 나타나, 커다란 깃펜으로 지도를 고쳐 그리는 그림자."),
    dict(spk="dogyeom", tag="shouting", tts="저게 우릴 가둔 놈이야", cap="저게 우릴 가둔 놈이야!"),
    dict(spk="narr", tag="intense", tts="도겸이가 촛대를 들고 그림자에게 달려들었다."),
    dict(spk="narr", tag="pause calm", tts="그런데 그림자는, 피하지도 싸우지도 않았다."),
    dict(spk="narr", tag="softly", tts="그저 지도 한 칸에, 작은 집 하나를 그렸다."),
    dict(spk="narr", tag="pause amazed", tts="다음 날 아침, 그 칸에, 문 하나가 생겨 있었다."),
    dict(spk="narr", tag="warmly", tts="문 너머로, 눈 쌓인 골목과 불 켜진 창문이 보였다."),
    dict(spk="taeo", tag="shouting", tts="우리 집이야, 저거 우리 집 대문이야", cap="우리 집이야! 저거 우리 집 대문이야!"),
    dict(spk="narr", tag="emotional", tts="태오가 문을 지나자, 문은 조용히 닫히고 사라졌다."),
    dict(spk="narr", tag="pause amazed", tts="그제야 알았다. 성은 우리를 가두고 있던 게 아니었다."),
    dict(spk="narr", tag="emotional", tts="길 잃은 아이를 한 명씩 집에 데려다주려고, 매일 밤 길을 바꾸고 있었던 거다."),
    dict(spk="narr", tag="warmly", tts="소미, 준호, 도겸이. 하룻밤에 한 명씩, 문이 생겼다."),
    dict(spk="narr", tag="pause softly", tts="마지막 날 밤, 나는 그림자에게 물었다."),
    dict(spk="harin", tag="softly", tts="너는, 왜 집에 안 가?", cap="너는... 왜 집에 안 가?"),
    dict(spk="keeper", tag="pause softly slowly", tts="내 집은, 지도에 그려 줄 사람이 없었거든.",
         cap="내 집은... 지도에 그려 줄 사람이 없었거든."),
    dict(spk="narr", tag="pause emotional", tts="그림자의 정체는, 맨 첫 번째 초상화 속 아이였다."),
    dict(spk="narr", tag="warmly", tts="나는 깃펜을 들고, 지도 맨 끝 칸에 작은 집 하나를 그려 줬다."),
    dict(spk="narr", tag="pause amazed", tts="그날 밤, 문이 두 개 생겼다."),
    dict(spk="harin", tag="warmly", tts="같이 가자. 이번엔 네 차례야."),
    dict(spk="narr", tag="pause emotional slowly", tts="다음 날 아침 성은 사라졌고, 눈 위엔 집으로 가는 발자국 두 줄만 남아 있었다."),
]
