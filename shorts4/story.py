# -*- coding: utf-8 -*-
"""오리지널 스토리 (3D): 검이 주인을 고르는 세상, 내 검은 적국 왕자를 골랐다.

spk: narr / dad / twin / crowd (목소리만 바뀜, 자막엔 이름 없음). tts: 읽을 문장, cap: 화면 자막(없으면 tts)
tag: 감정 (줄 앞 쉼과 음량에 반영, ElevenLabs 태그와 같은 이름)
"""
TITLE = ("검이 주인을 고르는 세상", "내 검은 적국 왕자를 골랐다")

LINES = [
    dict(spk="narr", tag="mysterious", tts="이 왕국에서는, 스무 살 성인식 날, 검이 주인을 고른다."),
    dict(spk="narr", tag="serious", tts="검이 날아와 손에 꽂히면, 그 사람이 검의 주인이 된다."),
    dict(spk="narr", tag="proudly", tts="우리 아빠의 검은, 왕국 최강의 검. 흑염 이었다.",
         cap="우리 아빠의 검은 왕국 최강의 검 '흑염'이었다."),
    dict(spk="narr", tag="confident", tts="나는 당연히, 흑염이 나를 고를 거라 믿었다."),
    dict(spk="narr", tag="excited", tts="성인식 날. 아빠가 흑염을 하늘 높이 던졌다."),
    dict(spk="narr", tag="pause shocked", tts="그런데 검은, 나를 그냥 지나쳤다."),
    dict(spk="narr", tag="tense", tts="성벽을 넘어, 포로로 잡혀 있던 적국 왕자의 손으로."),
    dict(spk="crowd", tag="shouting", tts="검이 적을 골랐다! 저 집안은 배신자다!"),
    dict(spk="narr", tag="pause dark", tts="그날 밤, 적군 왕자는, 흑염으로 감옥을 베고 사라졌다."),
    dict(spk="narr", tag="ominous", tts="그리고 일주일 뒤, 전쟁이 시작됐다."),
    dict(spk="narr", tag="tense", tts="적군 맨 앞에는, 흑염을 든 그 왕자가 있었다."),
    dict(spk="narr", tag="intense", tts="그가 한 번 휘두를 때마다, 우리 성벽이 통째로 무너졌다."),
    dict(spk="narr", tag="pause determined", tts="아빠는 맨손으로, 그 앞을 막아섰다."),
    dict(spk="dad", tag="firmly", tts="그 검, 돌려받으러 왔다."),
    dict(spk="narr", tag="slowly", tts="적군 왕자는, 아무 말 없이 검을 내렸다. 그리고, 투구를 벗었다.", cap="적군 왕자는 아무 말 없이 검을 내렸다. 그리고 투구를 벗었다."),
    dict(spk="narr", tag="pause shocked whispers", tts="그 얼굴은, 나와 똑같았다."),
    dict(spk="dad", tag="crying softly", tts="미안하다. 너에겐, 쌍둥이 형이 있었다."),
    dict(spk="narr", tag="sad slowly", tts="이십 년 전, 아빠는 전쟁을 멈추려고 형을 적국에 인질로 보냈다.",
         cap="20년 전, 아빠는 전쟁을 멈추려고 형을 적국에 인질로 보냈다."),
    dict(spk="narr", tag="emotional", tts="흑염은, 배신한 게 아니었다. 아빠의 첫째 아이를, 정확히 고른 것뿐이었다."),
    dict(spk="twin", tag="calm", tts="나는 아빠를 베러 온 게 아니야. 이 전쟁을 끝내러 왔지."),
    dict(spk="narr", tag="amazed", tts="하늘에서 흑염이, 두 조각으로 갈라졌다."),
    dict(spk="narr", tag="emotional", tts="그리고 한 조각은, 처음으로 내 손에 꽂혔다."),
    dict(spk="narr", tag="warmly slowly", tts="그날, 두 나라의 전쟁은 끝났다. 검 하나를 나눠 든 형제 때문에."),
]
