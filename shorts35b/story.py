# -*- coding: utf-8 -*-
"""35편 (3D): 인간은 나 하나뿐인 로봇 학교. (미래 도시 코미디·감동, 완전 오리지널)

spk: narr(은찬 내레이션, 남자) / ec(은찬) / nn(짝꿍 소라) / pr(교장) / cl(청소 로봇 삐삐) / kd(반 친구)
tts: 읽을 문장 (느낌표 없이), cap: 화면 자막. tag: 감정. LINES[i] = i+1 번
"""
TITLE = ("인간은 나 하나뿐인", "로봇 학교")


def L(spk, tag, cap):
    return dict(spk=spk, tag=tag, tts=cap.replace("!", "."), cap=cap)


LINES = [
    L("narr", "mysterious", "우리 학교 학생은 전부 로봇이다. 나만 빼고."),
    L("narr", "warmly", "내 이름은 은찬. 나는 인간이다."),
    L("narr", "calm", "우리 도시에는 학교가 하나뿐인데, 로봇만 다닐 수 있다."),
    L("narr", "warmly", "나는 친구가 갖고 싶었다. 그래서 상자로 로봇 옷을 만들었다."),
    L("pr", "calm", "인간은 들어올 수 없다. 들키면 바로 쫓겨난다."),
    L("narr", "intense", "교문 앞에서, 교장 선생님이 나를 노려봤다."),
    L("pr", "calm", "너, 로봇이 맞나?"),
    L("ec", "amazed", "네! 저는 로봇입니다. 삐빅."),
    L("narr", "warmly", "통과했다. 그런데 문제는, 점심시간이었다."),
    L("narr", "calm", "로봇은 밥 대신 기름을 마신다. 나는 마시는 척만 했다."),
    L("narr", "pause intense", "그때 내 배에서, 꼬르륵 소리가 났다."),
    L("pr", "intense", "방금, 무슨 소리지?"),
    L("ec", "amazed", "엔진 소리입니다! 삐빅."),
    L("narr", "warmly", "바로 그때, 짝꿍 소라가, 손을 번쩍 들었다."),
    L("nn", "warmly", "제 엔진도, 가끔 그럽니다. 삐빅."),
    L("narr", "calm", "다음은 체육 시간. 로봇은 땀이 안 나는데, 나는 땀이 뻘뻘 났다."),
    L("pr", "intense", "너, 왜 젖었지?"),
    L("ec", "amazed", "냉각수가 새고 있습니다! 삐빅."),
    L("narr", "warmly", "이번에도 소라가, 수건을 던져 줬다."),
    L("narr", "mysterious", "그런데 이 학교, 어딘가 좀 이상했다."),
    L("narr", "mysterious", "로봇만 다니는데, 화장실 줄이 너무 길었다."),
    L("narr", "mysterious", "책상 서랍에서는, 빵 부스러기가 나왔다."),
    L("narr", "pause dark", "그러던 어느 날, 무서운 방송이 나왔다."),
    L("pr", "intense", "우리 학교에, 인간이 숨어 있다. 지금 당장 검사하겠다."),
    L("narr", "calm", "검사는 간단했다. 기계 위에 서서, 심장 소리가 나면 인간이다."),
    L("narr", "intense", "내 심장은, 벌써 쿵쿵 뛰고 있었다."),
    L("narr", "calm", "맨 앞은, 내 짝꿍 소라였다."),
    L("narr", "pause mysterious", "그런데 소라가, 내 손을 꼭 잡았다."),
    L("narr", "mysterious", "소라의 손은, 따뜻했다. 그리고, 덜덜 떨고 있었다."),
    L("narr", "pause intense", "그제야 알았다. 소라도, 인간이었다."),
    L("narr", "emotional", "소라가 들키면, 이 학교에서 쫓겨난다."),
    L("narr", "intense", "나는, 앞으로 뛰어나갔다."),
    L("ec", "shouting", "잠깐만요! 인간은, 저예요!"),
    L("narr", "emotional", "나는 로봇 머리를 벗었다. 강당이 조용해졌다."),
    L("narr", "pause emotional", "이제 끝이구나. 그때, 소라가 내 옆에 섰다."),
    L("nn", "emotional", "저도, 인간이에요."),
    L("kd", "warmly", "어? 나도 인간인데?"),
    L("narr", "amazed", "한 명, 두 명, 세 명. 모두 로봇 머리를 벗기 시작했다."),
    L("narr", "amazed", "우리 반은, 전부 인간이었다!"),
    L("narr", "warmly", "다들 자기만 인간인 줄 알고, 숨어 있었던 거다."),
    L("ec", "calm", "교장 선생님, 이제 우리 다 쫓겨나요?"),
    L("narr", "pause mysterious", "교장 선생님은 한참 말이 없더니, 자기 머리를 잡았다."),
    L("pr", "softly", "사실은, 나도 인간이란다. 들킬까 봐, 더 무섭게 굴었지."),
    L("ec", "shouting", "네? 그럼 진짜 로봇은, 누구예요?"),
    L("narr", "pause warmly", "그때 구석에서, 청소하던 로봇이 손을 들었다."),
    L("cl", "calm", "저 하나뿐입니다. 삐빅."),
    L("narr", "warmly", "그날 우리는, 학교 규칙을 바꿨다. 누구나 올 수 있는 학교로."),
    L("narr", "warmly", "이제는 다 같이, 진짜 밥을 먹는다."),
    L("narr", "warmly", "그리고 오늘, 새 친구가 우리 반에 왔다."),
    L("cl", "calm", "안녕하세요. 저는 인간입니다. 에취."),
    L("ec", "warmly", "괜찮아. 여기서는, 로봇이어도 돼!"),
]
