# -*- coding: utf-8 -*-
"""36편 새 판 (3D): 한 명이 가짜인 대피소. (공포 미스터리, 완전 오리지널)

spk: narr(새봄 내레이션, 여자) / sb(새봄) / br(보리) / cp(강 대장) / dr(의사) / rd(무전기 안내) / rs(무전기 속 진짜 새봄) / nk(처음 보는 아이)
tts: 읽을 문장 (느낌표 없이), cap: 화면 자막. tag: 감정. LINES[i] = i+1 번
"""
TITLE = ("한 명이 가짜인", "대피소")


def L(spk, tag, cap):
    return dict(spk=spk, tag=tag, tts=cap.replace("!", "."), cap=cap)


LINES = [
    L("narr", "mysterious", "우리 대피소엔, 여덟 명이 산다. 그중 한 명은, 가짜다."),   # 1
    L("narr", "dark", "누가 가짜인지는, 아무도 모른다."),   # 2
    L("narr", "intense", "밖은, 백 일째 눈보라. 나가면, 십 분도 못 버틴다."),   # 3
    L("narr", "calm", "나는 새봄. 매일 통조림을 나눠 주는, 식량 당번이다."),   # 4
    L("narr", "calm", "하루에 한 사람, 한 개. 여덟 명이니까, 여덟 개."),   # 5
    L("narr", "mysterious", "그런데 매일 밤, 통조림이, 꼭 하나씩 남았다."),   # 6
    L("narr", "dark", "누군가, 먹지 않고 있다."),   # 7
    L("narr", "pause mysterious", "그날 밤, 고장 났던 무전기가, 혼자 켜졌다."),   # 8
    L("rd", "calm", "눈보라 속에, 사람을 흉내 내는 것이 있습니다."),   # 9
    L("rd", "calm", "얼굴도, 목소리도, 기억까지, 똑같습니다."),   # 10
    L("rd", "dark", "그리고 가장 무서운 건, 가짜는, 자기가…"),   # 11
    L("narr", "dark", "치직. 거기서, 끊겼다."),   # 12
    L("narr", "mysterious", "문 옆엔, 첫날 적은 숫자가 있었다. 들어온 사람, 일곱 명."),   # 13
    L("narr", "pause dark", "지금은, 여덟 명이다."),   # 14
    L("cp", "dark", "다들, 서로 눈을 떼지 마라."),   # 15
    L("narr", "pause dark", "새벽 세 시. 끼익. 누가, 문을 열었다."),   # 16
    L("narr", "intense", "바닥엔, 눈 묻은 발자국. 이 추위에, 맨발이었다."),   # 17
    L("narr", "tense", "발자국은, 대장님을 지나, 할머니를 지나,"),   # 18
    L("narr", "pause dark", "내 침대 앞에서, 멈췄다."),   # 19
    L("narr", "mysterious", "이 침대를 쓰는 건, 나와, 동생 보리뿐이다."),   # 20
    L("narr", "mysterious", "그러고 보니 보리는, 며칠째, 내 손을 피했다."),   # 21
    L("sb", "softly", "보리야. 혹시, 밖에 나갔었어?"),   # 22
    L("br", "pause softly", "나 아니야. 근데, 누군지 봤어."),   # 23
    L("br", "pause dark", "말하면 안 돼. 지금, 듣고 있어."),   # 24
    L("dr", "pause calm", "난로를 끕시다. 가짜는, 입김이 안 나올 겁니다."),   # 25
    L("narr", "mysterious", "한 명씩, 등불 앞에 섰다. 검사는, 내가 맡았다."),   # 26
    L("narr", "calm", "대장님, 하얀 입김. 의사 선생님도, 할머니도."),   # 27
    L("narr", "calm", "목수 아저씨도, 우편배달부도, 가수 언니도, 진짜."),   # 28
    L("narr", "tense", "남은 건, 보리. 나는, 떨리는 손으로, 등불을 들었다."),   # 29
    L("narr", "pause mysterious", "하아. 하얀 입김이, 났다."),   # 30
    L("narr", "calm", "일곱 명 모두, 진짜였다."),   # 31
    L("sb", "amazed", "다행이다. 가짜는, 없었어!"),   # 32
    L("br", "pause softly", "누나. 누나는, 안 했잖아."),   # 33
    L("narr", "pause dark", "일곱 명이, 동시에, 나를 봤다."),   # 34
    L("narr", "pause mysterious", "나는 웃으면서, 숨을, 내쉬었다."),   # 35
    L("sb", "slowly", "하아."),   # 36
    L("narr", "pause pause dark", "아무것도, 안 나왔다."),   # 37
    L("narr", "mysterious", "그러고 보니 나는, 배고픈 적이, 한 번도 없었다."),   # 38
    L("narr", "dark", "매일 남던 통조림은, 내 것이었다."),   # 39
    L("narr", "pause dark", "내려다보니, 나는, 맨발이었다."),   # 40
    L("narr", "pause intense", "그때, 무전기가, 다시 켜졌다."),   # 41
    L("rd", "calm", "다시 알립니다. 가짜는, 자기가 가짜인 걸, 모릅니다."),   # 42
    L("rs", "pause emotional", "보리야! 누나야. 나, 구조대랑 있어!"),   # 43
    L("narr", "pause dark", "내 목소리였다."),   # 44
    L("rs", "mysterious", "그런데, 거기 있는 나는, 누구야?"),   # 45
    L("narr", "pause dark", "등불이 꺼졌다. 나는, 눈보라 속으로, 걸어 나갔다."),   # 46
    L("narr", "pause softly", "하나도, 춥지 않았다."),   # 47
    L("narr", "pause calm", "다음 날, 구조대가 왔다. 일곱 명은, 모두 무사했다."),   # 48
    L("narr", "pause softly", "나는 걷고, 또 걸었다. 그리고, 잊어버렸다. 내가, 가짜라는 걸."),   # 49
    L("narr", "mysterious", "멀리, 불빛이 보였다. 다른, 대피소였다."),   # 50
    L("nk", "pause warmly", "언니! 왜 이제 와!"),   # 51
    L("narr", "pause calm", "나는 여기서, 식량 당번이 됐다. 우리 대피소엔, 여덟 명이 산다."),   # 52
    L("narr", "pause mysterious", "그런데 이상하다. 오늘도 통조림이, 하나 남았다."),   # 53
]
