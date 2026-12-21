# -*- coding: utf-8 -*-
"""20편 (3D): 성적이 체력(HP)으로 보이는 학교, 꼴찌가 사실 불사신이었다. (학교 판타지 사이다물, 완전 오리지널)

spk: narr(다온 내레이션, 여자) / daon(다온, 15살 주인공) / eun(은결, 전교 1등) / sori(소리, 다온 짝꿍)
     / teacher(담임 반 선생님) / monster(낙제 괴물)
tts: 읽을 문장 (느낌표 없이, 숫자는 한글), cap: 화면 자막(없으면 tts). tag: 감정 (줄 앞 쉼과 음량)
"""
TITLE = ("성적이 체력으로 보이는 학교,", "꼴찌가 사실 불사신이었다")

LINES = [
    # 0~6 훅: 규칙과 꼴찌
    dict(spk="narr", tag="intense", tts="이 학교에선, 성적이 머리 위에 체력으로 뜬다."),
    dict(spk="narr", tag="tense", tts="시험을 망치면 체력이 깎이고, 영이 되면 그 자리에서 쓰러진다.", cap="시험을 망치면 체력이 깎이고, 0이 되면 그 자리에서 쓰러진다."),
    dict(spk="narr", tag="calm", tts="나는 다온. 체력 영. 전교 꼴찌다.", cap="나는 다온. 체력 0. 전교 꼴찌다."),
    dict(spk="narr", tag="mysterious", tts="그런데 이상하다. 나는 한 번도 쓰러진 적이 없다."),
    dict(spk="eun", tag="smug", tts="체력 영이 아직도 학교에 붙어 있네?", cap="체력 0이 아직도 학교에 붙어 있네?"),
    dict(spk="narr", tag="calm", tts="전교 일 등 은결. 체력 구천구백구십구. 이 학교의 왕이다.", cap="전교 1등 은결. 체력 9999. 이 학교의 왕이다."),
    dict(spk="narr", tag="calm", tts="다들 내 체력 막대가, 고장 난 줄 알았다."),
    # 7~12 쪽지 시험
    dict(spk="teacher", tag="calm", tts="쪽지 시험 시작한다. 틀리면 아픈 거, 다들 알지?"),
    dict(spk="narr", tag="tense", tts="문제를 틀릴 때마다, 빨간 숫자가 머리 위로 튀었다."),
    dict(spk="narr", tag="tense", tts="내 짝 소리는 한 문제를 틀리고, 책상에 엎드렸다."),
    dict(spk="sori", tag="worried", tts="다온아, 너는 안 아파?"),
    dict(spk="daon", tag="calm", tts="응. 하나도 안 아파."),
    dict(spk="narr", tag="mysterious", tts="나도 이유를 몰랐다. 그날, 그 일이 있기 전까지는."),
    # 13~20 낙제 괴물
    dict(spk="narr", tag="pause tense", tts="기말고사 날, 학교 지하에서 무언가 깨어났다."),
    dict(spk="narr", tag="dark", tts="빨간 펜 손톱에, 구겨진 시험지로 된 몸. 낙제 괴물이었다."),
    dict(spk="teacher", tag="shouting", tts="다들 피해. 저건 체력을 먹는 괴물이야.", cap="다들 피해! 저건 체력을 먹는 괴물이야!"),
    dict(spk="narr", tag="intense", tts="괴물이 손톱을 휘두를 때마다, 아이들의 체력이 통째로 사라졌다."),
    dict(spk="narr", tag="tense", tts="하나, 둘, 아이들이 강당 바닥에 쓰러졌다."),
    dict(spk="eun", tag="shouting", tts="내 체력이, 구천구백구십구가 십이 됐어.", cap="내 체력이... 9999가 10이 됐어!"),
    dict(spk="narr", tag="tense", tts="전교 일 등 은결마저, 괴물 앞에 무릎을 꿇었다.", cap="전교 1등 은결마저, 괴물 앞에 무릎을 꿇었다."),
    dict(spk="monster", tag="dark", tts="더 높은 점수를 내놔라. 더 맛있는 체력을."),
    # 21~27 막아선 꼴찌
    dict(spk="narr", tag="intense", tts="그때, 나는 은결 앞을 막아섰다."),
    dict(spk="eun", tag="shouting", tts="비켜, 꼴찌. 넌 체력이 영이잖아.", cap="비켜, 꼴찌! 넌 체력이 0이잖아!"),
    dict(spk="daon", tag="determined", tts="그러니까, 내가 막을게."),
    dict(spk="narr", tag="intense", tts="괴물의 손톱이 나를 그었다. 머리 위로 숫자가 떴다."),
    dict(spk="narr", tag="amazed", tts="빼기 구천구백구십구. 그런데 내 막대는, 꿈쩍도 하지 않았다.", cap="-9999. 그런데 내 막대는, 꿈쩍도 하지 않았다."),
    dict(spk="monster", tag="shouting", tts="어째서다. 왜 깎이지 않지?", cap="어째서다! 왜 깎이지 않지?"),
    dict(spk="daon", tag="calm", tts="이미 영인 걸, 어떻게 더 깎아?", cap="이미 0인 걸, 어떻게 더 깎아?"),
    # 28~32 비밀
    dict(spk="narr", tag="pause mysterious", tts="그 순간, 처음 체력이 영이 된 날이 떠올랐다.", cap="그 순간, 처음 체력이 0이 된 날이 떠올랐다."),
    dict(spk="narr", tag="calm", tts="그날 나는 울지 않고, 이렇게 생각했다. 점수는, 내가 아니라고."),
    dict(spk="narr", tag="mysterious", tts="그때부터 막대는, 나를 아프게 하지 못했다."),
    dict(spk="narr", tag="pause tense", tts="그리고 알았다. 이 괴물은 체력을 먹는 게 아니었다."),
    dict(spk="narr", tag="intense", tts="점수를 무서워하는 마음을, 먹고 있었던 거다."),
    # 33~41 반격
    dict(spk="daon", tag="shouting", tts="다들 막대 보지 마. 그건 그냥 숫자야.", cap="다들 막대 보지 마! 그건 그냥 숫자야!"),
    dict(spk="narr", tag="warmly", tts="소리가 먼저 고개를 들었다. 그리고 은결도."),
    dict(spk="eun", tag="amazed", tts="그냥, 숫자일 뿐이라고?", cap="그냥... 숫자일 뿐이라고?"),
    dict(spk="narr", tag="intense", tts="아이들이 하나둘 일어설 때마다, 머리 위 막대가 유리처럼 깨졌다."),
    dict(spk="monster", tag="shouting", tts="안 된다. 두려움을 내놔라.", cap="안 된다! 두려움을 내놔라!"),
    dict(spk="narr", tag="intense", tts="먹을 것을 잃은 괴물이, 점점 쪼그라들었다."),
    dict(spk="narr", tag="calm", tts="나는 작아진 괴물에게, 내 영 점짜리 시험지를 내밀었다.", cap="나는 작아진 괴물에게, 내 0점짜리 시험지를 내밀었다."),
    dict(spk="daon", tag="warmly", tts="배고프면, 이거라도 먹을래?"),
    dict(spk="narr", tag="calm", tts="괴물은 구겨진 종이 한 장이 되어, 바닥에 툭 떨어졌다."),
    # 42~47 결말
    dict(spk="narr", tag="warmly", tts="그날 이후, 우리 학교에서 머리 위 숫자가 사라졌다."),
    dict(spk="eun", tag="calm", tts="야, 다온. 다음 시험, 같이 공부할래?", cap="야, 다온. 다음 시험... 같이 공부할래?"),
    dict(spk="narr", tag="pause mysterious", tts="그런데 딱 한 사람, 내 머리 위에만 숫자가 다시 떴다."),
    dict(spk="sori", tag="amazed", tts="다온아, 네 체력, 무한대야?", cap="다온아, 네 체력... 무한대야?!"),
    dict(spk="narr", tag="amazed", tts="꼴찌의 체력은 영이 아니었다. 처음부터, 끝이 없었던 거다.", cap="꼴찌의 체력은 0이 아니었다. 처음부터, 끝이 없었던 거다."),
    dict(spk="narr", tag="pause emotional slowly", tts="그러니 숫자에 쓰러지지 마. 너는 점수보다, 훨씬 크니까."),
]
