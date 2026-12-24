# -*- coding: utf-8 -*-
"""20편 (3D): 성적이 체력(HP)으로 보이는 학교, 꼴찌가 사실 불사신이었다. (학교 판타지 사이다물, 완전 오리지널)

spk: narr(다온 내레이션, 여자) / daon(다온, 15살 주인공) / eun(은결, 전교 1등) / sori(소리, 다온 짝꿍)
     / teacher(담임 반 선생님)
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
    # 13~20 기말고사
    dict(spk="narr", tag="pause tense", tts="그리고 기말고사 날, 일이 터졌다."),
    dict(spk="narr", tag="tense", tts="역대 가장 어려운 시험이었다. 첫 문제부터, 막대들이 녹아내렸다."),
    dict(spk="teacher", tag="shouting", tts="다들 침착해. 체력이 영이 되면, 낙제반으로 떨어진다.", cap="다들 침착해! 체력이 0이 되면, 낙제반으로 떨어진다!"),
    dict(spk="narr", tag="intense", tts="문제를 넘길 때마다, 아이들의 체력이 뭉텅뭉텅 사라졌다."),
    dict(spk="narr", tag="tense", tts="하나, 둘, 아이들이 책상 위로 쓰러졌다."),
    dict(spk="eun", tag="shouting", tts="내 체력이, 구천구백구십구가 십이 됐어.", cap="내 체력이... 9999가 10이 됐어!"),
    dict(spk="narr", tag="tense", tts="전교 일 등 은결마저, 마지막 문제 앞에서 무릎을 꿇었다.", cap="전교 1등 은결마저, 마지막 문제 앞에서 무릎을 꿇었다."),
    dict(spk="eun", tag="teary", tts="이거 틀리면 난 끝이야. 일 등이 아니면, 난 아무것도 아니야.", cap="이거 틀리면 난 끝이야. 1등이 아니면, 난 아무것도 아니야."),
    # 21~27 꼴찌가 아는 것
    dict(spk="narr", tag="calm", tts="그때, 나는 은결 옆으로 걸어갔다."),
    dict(spk="eun", tag="shouting", tts="저리 가, 꼴찌. 넌 체력이 영이잖아.", cap="저리 가, 꼴찌! 넌 체력이 0이잖아!"),
    dict(spk="daon", tag="calm", tts="응. 그래서 아는 게 있어."),
    dict(spk="narr", tag="intense", tts="나는 마지막 문제를, 일부러 크게 틀렸다. 머리 위로 숫자가 떴다."),
    dict(spk="narr", tag="amazed", tts="빼기 구천구백구십구. 그런데 내 막대는, 꿈쩍도 하지 않았다.", cap="-9999. 그런데 내 막대는, 꿈쩍도 하지 않았다."),
    dict(spk="eun", tag="amazed", tts="어떻게, 왜 안 쓰러져?", cap="어떻게... 왜 안 쓰러져?"),
    dict(spk="daon", tag="calm", tts="이미 영인 걸, 어떻게 더 깎아?", cap="이미 0인 걸, 어떻게 더 깎아?"),
    # 28~32 비밀
    dict(spk="narr", tag="pause mysterious", tts="그 순간, 처음 체력이 영이 된 날이 떠올랐다.", cap="그 순간, 처음 체력이 0이 된 날이 떠올랐다."),
    dict(spk="narr", tag="calm", tts="그날 나는 울지 않고, 이렇게 생각했다. 점수는, 내가 아니라고."),
    dict(spk="narr", tag="mysterious", tts="그때부터 막대는, 나를 아프게 하지 못했다."),
    dict(spk="narr", tag="pause tense", tts="그리고 알았다. 막대를 깎는 건, 틀린 답이 아니었다."),
    dict(spk="narr", tag="intense", tts="점수를 무서워하는 마음이, 우리를 쓰러뜨리고 있었던 거다."),
    # 33~41 막대가 깨지다
    dict(spk="daon", tag="shouting", tts="다들 막대 보지 마. 그건 그냥 숫자야.", cap="다들 막대 보지 마! 그건 그냥 숫자야!"),
    dict(spk="narr", tag="warmly", tts="소리가 먼저 고개를 들었다. 그리고 은결도."),
    dict(spk="eun", tag="amazed", tts="그냥, 숫자일 뿐이라고?", cap="그냥... 숫자일 뿐이라고?"),
    dict(spk="narr", tag="intense", tts="아이들이 하나둘 일어설 때마다, 머리 위 막대가 유리처럼 깨졌다."),
    dict(spk="teacher", tag="amazed", tts="이럴 수가, 막대가 전부 깨지다니.", cap="이럴 수가... 막대가 전부 깨지다니."),
    dict(spk="narr", tag="warmly", tts="시험장을 누르던 무거운 공기가, 거짓말처럼 걷혔다."),
    dict(spk="narr", tag="calm", tts="은결은 떨리는 손으로, 마지막 문제를 다시 풀었다."),
    dict(spk="eun", tag="calm", tts="틀려도, 괜찮은 거지?", cap="틀려도... 괜찮은 거지?"),
    dict(spk="narr", tag="warmly", tts="그날 은결은 처음으로, 웃으면서 시험을 끝냈다."),
    # 42~47 결말
    dict(spk="narr", tag="warmly", tts="그날 이후, 우리 학교에서 머리 위 숫자가 사라졌다."),
    dict(spk="eun", tag="calm", tts="야, 다온. 다음 시험, 같이 공부할래?", cap="야, 다온. 다음 시험... 같이 공부할래?"),
    dict(spk="narr", tag="pause mysterious", tts="그런데 딱 한 사람, 내 머리 위에만 숫자가 다시 떴다."),
    dict(spk="sori", tag="amazed", tts="다온아, 네 체력, 무한대야?", cap="다온아, 네 체력... 무한대야?!"),
    dict(spk="narr", tag="amazed", tts="꼴찌의 체력은 영이 아니었다. 처음부터, 끝이 없었던 거다.", cap="꼴찌의 체력은 0이 아니었다. 처음부터, 끝이 없었던 거다."),
    dict(spk="narr", tag="pause emotional slowly", tts="그러니 숫자에 쓰러지지 마. 너는 점수보다, 훨씬 크니까."),
]
