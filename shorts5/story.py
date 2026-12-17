# -*- coding: utf-8 -*-
"""4편: 매년 마을을 지켜주는 몬스터에게 한 명을 바치는 세상, 올해는 우리 엄마 차례였다.

spk: narr(주인공 소녀의 내레이션) / girl / mom / dad / crowd. tts: 읽을 문장, cap: 화면 자막(없으면 tts)
tag: 감정 (줄 앞 쉼과 음량에 반영)
"""
TITLE = ("몬스터에게 한 명을 바치는 세상", "올해는 우리 엄마 차례였다")

LINES = [
    dict(spk="narr", tag="mysterious", tts="우리 마을 뒷산은, 사실 산이 아니다."),
    dict(spk="narr", tag="ominous", tts="백 년째 마을을 지켜 온 거대한 몬스터. 산지기다.", cap="백 년째 마을을 지켜 온 거대한 몬스터, '산지기'다."),
    dict(spk="narr", tag="tense", tts="장마철마다 산사태가 쏟아지면, 산지기가 몸으로 막아 준다."),
    dict(spk="narr", tag="dark", tts="대신 매년, 한 사람을 산에 바쳐야 한다. 올라간 사람은, 아무도 돌아오지 않았다."),
    dict(spk="narr", tag="sad slowly", tts="오 년 전엔, 우리 아빠였다.", cap="5년 전엔, 우리 아빠였다."),
    dict(spk="narr", tag="pause shocked", tts="그리고 올해, 종이에 적힌 이름은. 우리 엄마였다.", cap="그리고 올해, 종이에 적힌 이름은… 우리 엄마였다."),
    dict(spk="crowd", tag="whispers", tts="다행이다. 우리 집이 아니라서.", cap="다행이다… 우리 집이 아니라서."),
    dict(spk="narr", tag="slowly", tts="엄마는 울지 않았다. 조용히 짐을 싸고, 도시락을 세 개 쌌다."),
    dict(spk="girl", tag="softly", tts="엄마, 왜 세 개야?"),
    dict(spk="mom", tag="warmly", tts="산 위는, 배가 많이 고프거든."),
    dict(spk="narr", tag="tense", tts="다음 날 새벽, 나는 몰래 엄마를 따라 산을 올랐다."),
    dict(spk="narr", tag="ominous", tts="산 중턱에는, 누가 파낸 듯한 구멍들이 뚫려 있었다."),
    dict(spk="narr", tag="pause intense", tts="정상에 닿자 땅이 울리더니. 산 전체가 일어섰다.", cap="정상에 닿자 땅이 울리더니… 산 전체가 일어섰다."),
    dict(spk="narr", tag="slowly", tts="산지기가 입을 열자, 엄마가 스스로 걸어 들어갔다."),
    dict(spk="girl", tag="shouting", tts="엄마! 안 돼!"),
    dict(spk="narr", tag="pause amazed", tts="입 속은 어둡지 않았다. 빛나는 버섯 길 끝에. 마을이 있었다.", cap="입 속은 어둡지 않았다. 빛나는 버섯 길 끝에… 마을이 있었다."),
    dict(spk="narr", tag="amazed", tts="그동안 바쳐진 사람들이, 전부 살아 있었다."),
    dict(spk="dad", tag="pause emotional", tts="우리 딸. 많이 컸구나.", cap="…우리 딸, 많이 컸구나."),
    dict(spk="narr", tag="emotional", tts="산지기는 사람을 먹은 게 아니었다. 숨겨 준 거였다."),
    dict(spk="mom", tag="serious", tts="산 중턱 구멍들, 전부 촌장 짓이야."),
    dict(spk="narr", tag="dark", tts="산지기 몸에서 나는 호박석은, 도시에 팔면 금보다 비쌌다."),
    dict(spk="narr", tag="dark", tts="촌장은 밤마다 산지기의 몸을 캐냈고, 그걸 본 사람은 다음 해 제비뽑기에 뽑혔다."),
    dict(spk="narr", tag="tense", tts="몸이 파일수록 산지기는 약해졌고, 산사태는 해마다 마을 가까이 내려왔다."),
    dict(spk="narr", tag="pause excited", tts="그날 오후, 산지기가 사라졌던 사람들을 등에 태우고 마을로 내려왔다."),
    dict(spk="narr", tag="intense", tts="제비뽑기 통에선 미리 적힌 이름들이, 촌장 창고에선 산더미 같은 호박석이 쏟아졌다."),
    dict(spk="narr", tag="pause dark", tts="그날 밤, 큰비가 내렸다. 촌장은 남은 호박석을 챙겨 혼자 산으로 도망쳤다."),
    dict(spk="narr", tag="ominous", tts="자기가 파낸, 구멍투성이 비탈 위로."),
    dict(spk="narr", tag="intense", tts="산사태가 쏟아졌다. 산지기는 마을을 막았지만, 촌장이 판 비탈까지는 막을 수 없었다."),
    dict(spk="narr", tag="pause slowly", tts="다음 날 아침, 무너진 흙 위엔 호박석 몇 개와 갓 하나만 남아 있었다."),
    dict(spk="narr", tag="warmly", tts="그 뒤로 우리 마을은 아무도 바치지 않는다. 대신 해마다, 산지기에게 밥 한 상을 차린다."),
    dict(spk="narr", tag="warmly slowly", tts="그리고 우리 집 식탁에는, 오 년 만에 숟가락이 세 개 놓였다.", cap="그리고 우리 집 식탁에는, 5년 만에 숟가락이 세 개 놓였다."),
]
