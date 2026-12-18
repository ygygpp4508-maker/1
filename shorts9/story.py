# -*- coding: utf-8 -*-
"""9편 (3D, 공포): 밤에 이름이 불려도, 절대 대답하면 안 되는 마을.

spk: narr(서연 내레이션) / sy(서연) / dy(도윤) / mom(집 안 엄마) / gp(옆집 할아버지)
     v_*(안개 속 목소리: v_young 영수를 부름, v_granny 할머니 흉내, v_sy 서연 흉내, v_mom 엄마 흉내) -> 메아리 처리
tts: 읽을 문장, cap: 화면 자막(없으면 tts). tag: 감정 (줄 앞 쉼과 음량)
"""
TITLE = ("밤에 이름이 불려도,", "절대 대답하면 안 되는 마을")

LINES = [
    dict(spk="narr", tag="ominous", tts="우리 마을엔, 밤에 이름이 불려도 절대 대답하면 안 된다는 규칙이 있다."),
    dict(spk="narr", tag="dark", tts="대답한 사람은, 다음 날 아침 사라지니까."),
    dict(spk="narr", tag="pause tense", tts="자정이 되면, 종이 울린다."),
    dict(spk="narr", tag="tense", tts="그럼 모두 불을 끄고, 문을 잠그고, 숨을 죽인다."),
    dict(spk="narr", tag="whispers", tts="그리고 안개 속에서, 누군가 이름을 부르기 시작한다."),
    dict(spk="v_young", tag="pause whispers", tts="영수야. 영수야.", cap="영수야... 영수야..."),
    dict(spk="narr", tag="calm", tts="내 이름은 서연. 이 마을에서 태어나 열네 해 동안, 한 번도 대답한 적이 없다."),
    dict(spk="narr", tag="pause ominous", tts="그런데 그날 밤, 옆집 할아버지가 대답했다."),
    dict(spk="v_granny", tag="pause whispers", tts="여보. 나 왔어요.", cap="여보... 나 왔어요..."),
    dict(spk="gp", tag="crying", tts="임자? 임자 맞소?", cap="...임자? 임자 맞소?"),
    dict(spk="narr", tag="dark", tts="문이 열렸고, 안개가 할아버지를 삼켰다."),
    dict(spk="narr", tag="pause calm", tts="다음 날 아침, 할아버지 집엔 신발 한 켤레만 남아 있었다."),
    dict(spk="narr", tag="ominous", tts="마을 게시판의 숫자가, 또 하나 늘었다."),
    dict(spk="dy", tag="softly", tts="누나, 진짜 아는 목소리로 불러?"),
    dict(spk="sy", tag="softly", tts="응. 그러니까 무슨 일이 있어도, 대답하지 마."),
    dict(spk="narr", tag="pause ominous", tts="그 주 내내, 밤마다 목소리가 가까워졌다."),
    dict(spk="narr", tag="tense", tts="처음엔 강 건너에서,"),
    dict(spk="narr", tag="tense", tts="그다음엔 우물가에서,"),
    dict(spk="narr", tag="tense", tts="그리고 엿새째 밤엔, 우리 집 돌담 바로 밖에서."),
    dict(spk="v_sy", tag="pause whispers", tts="도윤아. 누나야. 잠깐 나와 봐.", cap="도윤아... 누나야. 잠깐 나와 봐."),
    dict(spk="narr", tag="pause shocked", tts="내 목소리였다."),
    dict(spk="narr", tag="tense", tts="도윤이가 벌떡 일어나, 입을 벌렸다."),
    dict(spk="narr", tag="intense", tts="나는 동생 입을 틀어막았다."),
    dict(spk="v_sy", tag="pause whispers", tts="도윤아? 왜 대답 안 해?", cap="...도윤아? 왜 대답 안 해?"),
    dict(spk="narr", tag="dark", tts="문 앞에서 한참을 서성이던 발소리가, 새벽닭이 울자 사라졌다."),
    dict(spk="narr", tag="pause ominous", tts="그리고 일곱째 밤. 엄마는 해가 지고도 돌아오지 않았다."),
    dict(spk="narr", tag="dark", tts="우물에 물 길으러 간다던 엄마였다."),
    dict(spk="narr", tag="tense", tts="종이 울렸다. 나는 떨리는 손으로 빗장을 걸었다."),
    dict(spk="v_mom", tag="pause crying", tts="서연아. 엄마야. 문 열어 줘. 너무 추워.", cap="서연아... 엄마야. 문 열어 줘. 너무 추워."),
    dict(spk="narr", tag="emotional", tts="엄마 목소리였다. 숨소리까지 똑같았다."),
    dict(spk="v_mom", tag="crying", tts="서연아, 엄마 다쳤어. 제발.", cap="서연아, 엄마 다쳤어... 제발..."),
    dict(spk="narr", tag="pause emotional slowly", tts="대답하고 싶었다. 정말로, 대답하고 싶었다."),
    dict(spk="narr", tag="pause tense", tts="그때, 등 뒤에서 방문이 드르륵 열렸다."),
    dict(spk="mom", tag="softly", tts="서연아, 뭐 해? 엄마 여기 있잖아."),
    dict(spk="narr", tag="ominous", tts="엄마는 집 안에 있었다. 언제 들어왔는지는, 아무도 몰랐다."),
    dict(spk="v_mom", tag="shouting", tts="서연아! 그거 엄마 아니야! 문 열어!"),
    dict(spk="mom", tag="whispers", tts="들어가자. 밖에 건, 대답하면 안 되는 거잖니."),
    dict(spk="narr", tag="pause dark", tts="둘 다 엄마였다. 목소리도, 얼굴도, 나를 부르는 방식도."),
    dict(spk="narr", tag="pause slowly", tts="나는 아무 데도 대답하지 않았다."),
    dict(spk="narr", tag="calm", tts="새벽닭이 울자, 문 밖은 조용해졌다."),
    dict(spk="narr", tag="ominous", tts="마을 게시판 숫자가, 여덟이 됐다.", cap="마을 게시판 숫자가, 8이 됐다."),
    dict(spk="narr", tag="pause calm", tts="엄마는 지금도 우리 집에서, 아침밥을 짓는다. 예전이랑 똑같이."),
    dict(spk="narr", tag="pause dark slowly", tts="그리고 오늘 밤, 엄마가 내 옆에 누워 속삭였다."),
    dict(spk="mom", tag="pause whispers slowly", tts="서연아. 그날 밤에, 왜 대답 안 했어?", cap="서연아... 그날 밤에, 왜 대답 안 했어?"),
]
