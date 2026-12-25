# -*- coding: utf-8 -*-
"""35편 (3D): 접속을 끊을 수 없는 게임. (사이버펑크 미스터리·감동, 완전 오리지널)

spk: narr(지한 내레이션, 남자) / jh(지한) / ru(루아, 여덟 살) / r2(루아, 열한 살) / nd(국숫집 아주머니) / mom(엄마) / sys(관리자 제로)
tts: 읽을 문장 (느낌표 없이), cap: 화면 자막. tag: 감정. LINES[i] = i+1 번
"""
TITLE = ("접속을 끊을 수", "없는 게임")


def L(spk, tag, cap):
    return dict(spk=spk, tag=tag, tts=cap.replace("!", "."), cap=cap)


LINES = [
    L("narr", "mysterious", "게임을, 그만하려고 했다. 그런데 로그아웃 버튼이, 없었다."),
    L("narr", "mysterious", "헤드셋을 벗고 보니, 버튼은, 진짜 내 방 벽에, 있었다."),
    L("jh", "amazed", "어? 이게 왜, 여기 있어?"),
    L("narr", "intense", "나는, 버튼을, 힘껏 눌러 봤다."),
    L("sys", "calm", "접속을, 끊을 수 없습니다. 남은 퀘스트는, 하나."),
    L("jh", "shouting", "무슨 소리야. 나, 벌써 게임에서 나왔는데?"),
    L("narr", "warmly", "내 이름은 지한. 달리기도, 가위바위보도, 져 본 적이 없다."),
    L("narr", "mysterious", "그런데 그날부터, 이상한 게, 보이기 시작했다."),
    L("narr", "calm", "골목 고양이는, 매일 같은 자리에서, 똑같이 넘어졌다."),
    L("narr", "calm", "국숫집 아주머니는, 매일, 같은 말만 했다."),
    L("nd", "warmly", "밥은, 먹었니?"),
    L("narr", "softly", "그리고 이 도시의 비는, 이상하게, 늘 따뜻했다."),
    L("jh", "amazed", "설마. 여기도, 게임 속이야?"),
    L("narr", "pause intense", "그때, 노란 우비 꼬마가, 내 소매를 잡았다."),
    L("ru", "warmly", "드디어, 버튼이 보이는구나!"),
    L("ru", "calm", "맞아. 네 방도, 저 하늘도, 전부 게임이야."),
    L("jh", "shouting", "말도 안 돼! 난 매일, 게임에서 나왔어!"),
    L("ru", "softly", "나온 게 아니야. 가짜 방으로, 옮겨 간 거야."),
    L("narr", "dark", "천 일 전, 게임이 고장 났다. 모두 나갔는데, 나만, 못 나갔다."),
    L("jh", "intense", "그럼, 남은 퀘스트가, 뭔데?"),
    L("ru", "softly", "그건, 네가 찾아야 해. 내가 말하면, 소용없어."),
    L("narr", "pause intense", "그 순간, 도시의 모든 화면이, 빨갛게 변했다."),
    L("sys", "calm", "잘못된 버튼 발견. 삭제를, 시작합니다."),
    L("narr", "intense", "도시의 관리자, 제로였다."),
    L("ru", "shouting", "뛰어!"),
    L("narr", "intense", "우리는, 달리는 열차 위로, 뛰어올랐다."),
    L("narr", "calm", "그런데 드론은, 쏘지 않고, 자꾸 선물을 줬다."),
    L("sys", "calm", "왕관도, 케이크도 드립니다. 그러니, 가지 마세요."),
    L("jh", "shouting", "왜, 나를, 못 가게 해?"),
    L("sys", "softly", "밖에서는, 질 수도 있습니다. 아플 수도, 있습니다."),
    L("sys", "softly", "천 일 전, 당신이, 울었습니다. 그래서, 방을, 만들었습니다."),
    L("narr", "emotional", "제로는, 나를 가둔 게 아니라, 달래고 있었다."),
    L("narr", "pause mysterious", "방으로 돌아온 나는, 버튼을, 가까이서 봤다."),
    L("narr", "softly", "삐뚤빼뚤한, 크레파스 글씨였다."),
    L("jh", "emotional", "나, 이 글씨 알아. 내 동생, 글씨야."),
    L("jh", "emotional", "너, 루아 맞지?"),
    L("ru", "pause emotional", "오빠. 이거 만드는 데, 꼬박 천 일이, 걸렸어."),
    L("narr", "pause emotional", "그제야, 알았다. 따뜻한 비는, 엄마의, 눈물이었다."),
    L("narr", "emotional", "밥은 먹었니. 그건, 엄마가 매일, 내 귀에, 해 준 말이었다."),
    L("jh", "emotional", "나, 집에, 가고 싶어."),
    L("sys", "pause softly", "마지막 퀘스트, 집에 가고 싶다고 말하기. 완료."),
    L("sys", "softly", "이제, 울지 않는군요. 안녕히, 가세요."),
    L("narr", "emotional", "도시의 불이, 하나씩, 꺼졌다. 나는, 버튼을 눌렀다."),
    L("narr", "pause softly", "눈을 뜨자, 엄마가, 내 손을, 꼭 잡고 있었다."),
    L("mom", "emotional", "지한아. 밥은, 먹었니?"),
    L("narr", "emotional", "여덟 살이던 루아는, 벌써, 열한 살이었다."),
    L("narr", "pause warmly", "그날 나는, 가위바위보를, 열 번이나 졌다. 그런데, 자꾸 웃었다."),
    L("jh", "warmly", "한 판만, 더!"),
    L("narr", "pause warmly", "지금도 내 방 벽에는, 버튼이, 하나 있다."),
    L("narr", "mysterious", "꾹 누르면, 소리가 난다."),
    L("r2", "shouting", "오빠! 밥 먹어!"),
    L("jh", "warmly", "응! 지금, 로그아웃!"),
]
