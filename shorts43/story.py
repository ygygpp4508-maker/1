# -*- coding: utf-8 -*-
"""43편 (3D): 레벨 1만 뽑는 길드. (완전 오리지널)

spk: narr(찬들 내레이션, 남자) / cd(찬들) / gm(길드장 순이 할머니) / gd(황금 길드장) / v2(레벨 2 지원자) / vl(줄 선 사람) / kg(몽실이) / su(꼬마 순이)
한 줄: 화자|감정|자막|읽을 문장(다를 때만). 읽는 문장에는 느낌표 없음. LINES[i] = i+1 번
"""
TITLE = ("레벨 1만 뽑는", "꼴찌 길드")


def L(spk, tag, cap, tts=None):
    return dict(spk=spk, tag=tag, tts=(tts or cap).replace("!", "."), cap=cap)


_T = """narr|calm|나는, 레벨 1이다. 그래서, 합격했다.|나는, 레벨 일이다. 그래서, 합격했다.
v2|calm|저는, 레벨 2인데요?|저는, 레벨 이인데요?
gm|calm|레벨 2? 너무 높아. 탈락!|레벨 이? 너무 높아. 탈락.
narr|calm|여기는 새싹 길드. 레벨 1만 뽑는, 꼴찌 길드다.|여기는 새싹 길드. 레벨 일만 뽑는, 꼴찌 길드다.
narr|mysterious|뭐든 이기면, 레벨이 오르는 세상이다.
narr|calm|그래서 우리 훈련은, 지는 연습이다.
gm|excited|가위바위보도, 져라! 달리기도, 져라!
narr|calm|한 번이라도 이기면, 바로 쫓겨난다.
gd|excited|하하하! 지는 게, 훈련이라고?
narr|calm|레벨 99, 황금 길드장이다.|레벨 구십구, 황금 길드장이다.
cd|sad|할머니. 우리는 왜, 강해지면 안 돼요?
gm|softly|언젠가는, 약한 사람만, 할 수 있는 일이 온단다.
narr|mysterious|할머니는, 칠십 년 동안, 레벨 1이었다.|할머니는, 칠십 년 동안, 레벨 일이었다.
narr|dark|그러던 어느 날, 산에서, 괴물이 내려왔다.
gd|excited|겨우, 저거냐? 내가, 한 방에 끝내 주지!
narr|dark|그런데 그가 다가가자, 괴물이, 집채만 해졌다.
narr|dark|용사 백 명이 달려가자, 이번엔, 산만큼 커졌다.
gd|angry|후, 후퇴! 모두, 도망쳐라!
cd|mysterious|잠깐만. 센 사람이 갈수록, 더 커지잖아?
narr|mysterious|괴물은, 앞에 선 사람의, 레벨만큼 커졌다.
narr|calm|레벨 1인 우리가, 가야 했다. 온 나라에, 우리뿐이었다.|레벨 일인 우리가, 가야 했다. 온 나라에, 우리뿐이었다.
narr|calm|다음 날 아침, 우리 길드 앞에, 끝없는 줄이 생겼다.
vl|excited|제발, 저 좀 뽑아 주세요!
gd|sad|나, 나도, 들어가면 안 될까?
gm|calm|레벨 99? 너무 높아. 탈락!|레벨 구십구? 너무 높아. 탈락.
narr|calm|한 번 오른 레벨은, 절대, 내려가지 않는다.
narr|calm|나는, 혼자서 가기로 했다.
gm|softly|이 콩떡을, 꼭, 가져가거라.
narr|dark|괴물이, 산처럼, 나를 내려다봤다.
narr|mysterious|모두 물러서고, 내가 다가갈수록, 괴물은, 점점 작아졌다.
narr|calm|산에서, 집으로. 집에서, 강아지로.
kg|excited|콩떡이다!
cd|calm|너, 너, 말도 해?
kg|sad|순이는? 순이가, 다시 온다고 했는데.
narr|emotional|순이. 우리, 할머니 이름이었다.
narr|emotional|칠십 년 전, 꼬마 순이는, 산에서 몽실이를 만났다.
narr|sad|어른들이 칼을 들고 오자, 몽실이는, 커다란 괴물이 됐다.
su|emotional|몽실아, 숨어! 내가, 꼭 작은 채로, 다시 올게!
narr|emotional|몽실이는, 너무 깊이 숨었다.
narr|emotional|할머니는, 평생 찾아다녔다. 아무도, 이기지 않으면서.
gm|emotional|몽실아. 나, 아직도, 레벨 1이야.|몽실아. 나, 아직도, 레벨 일이야.
kg|emotional|순이다! 순이가, 왔다!
narr|emotional|몽실이는, 친구를 찾으러, 온 거였다.
narr|emotional|레벨 1만 뽑은 것도, 몽실이 친구를, 모은 거였다.|레벨 일만 뽑은 것도, 몽실이 친구를, 모은 거였다.
gd|sad|나도, 몽실이랑, 놀고 싶은데.
narr|calm|그래서 황금 길드장은, 아주 멀리서, 손만 흔든다.
narr|calm|그날 밤 잔치에서, 할머니와 가위바위보를 했다.
cd|excited|가위, 바위, 보!
narr|pause calm|이겼다.
narr|calm|레벨 2.|레벨, 이.
gm|calm|축하한다. 탈락!"""
LINES = [L(*r.split("|")) for r in _T.split("\n")]
