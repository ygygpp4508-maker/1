# -*- coding: utf-8 -*-
"""오리지널 스토리: 거짓말하면 키가 줄어드는 세상

각 줄(line):
  spk   : 화자 (narr=나, dad=아빠, friend=친구)
  tts   : TTS에 읽힐 문장 (숫자는 한글로)
  cap   : 화면 자막 (*강조* 는 노란색)
  shot  : 장면 설정 (없으면 이전 장면 유지)
  fx    : 효과 목록
"""

TITLE = ["거짓말하면", "키가 줄어드는 세상"]

# 배우 기본 외형
CAST = {
    "me":      dict(shirt=(52, 120, 220), pants=(60, 64, 80), hair=(70, 45, 30), skin=(245, 205, 160), hood=True),
    "dad":     dict(shirt=(96, 128, 72), pants=(70, 55, 45), hair=(40, 35, 30), skin=(235, 190, 145), cap=(40, 50, 90)),
    "f1":      dict(shirt=(220, 60, 60), pants=(40, 40, 50), hair=(25, 25, 25), skin=(250, 215, 175)),
    "f2":      dict(shirt=(245, 190, 40), pants=(50, 80, 140), hair=(120, 70, 30), skin=(240, 200, 150)),
    "teacher": dict(shirt=(140, 90, 170), pants=(50, 50, 60), hair=(60, 40, 40), skin=(245, 210, 170), long=True),
    "p1":      dict(shirt=(70, 170, 160), pants=(60, 60, 70), hair=(30, 30, 30), skin=(230, 185, 140)),
    "p2":      dict(shirt=(230, 130, 50), pants=(40, 60, 90), hair=(150, 90, 40), skin=(250, 220, 185), long=True),
    "p3":      dict(shirt=(200, 200, 210), pants=(30, 30, 40), hair=(90, 90, 90), skin=(240, 200, 160)),
}

# 높이 단위: 1.0 = 키 큰 어른
LINES = [
    dict(spk="narr", tts="거짓말을 하면, 키가 일 센티씩 줄어드는 세상.",
         cap="거짓말을 하면 *키가 1cm씩* 줄어드는 세상",
         shot=dict(bg="town", zoom=(1.0, 1.08), actors=[
             dict(id="p1", x=0.18, h=1.0, walk=0.6), dict(id="p2", x=0.42, h=0.62, walk=-0.4),
             dict(id="p3", x=0.68, h=0.85, walk=0.3), dict(id="f2", x=0.88, h=0.45, face="sad")]),
         fx=[dict(kind="shrink", actor="p2", at=0.55, d=0.06)]),
    dict(spk="narr", tts="그런데 우리 아빠는, 나보다 훨씬 작았다.",
         cap="그런데 우리 아빠는 *나보다 훨씬 작았다*",
         shot=dict(bg="town", zoom=(1.15, 1.25), focus=0.5, actors=[
             dict(id="me", x=0.42, h=0.78, face="neutral"), dict(id="dad", x=0.62, h=0.30, face="smile")])),
    dict(spk="narr", tts="이 세상에서 키는 곧, 정직함이었다.",
         cap="이 세상에서 키는 곧 *정직함*이었다",
         shot=dict(bg="town", zoom=(1.0, 1.05), actors=[
             dict(id="p1", x=0.5, h=1.05, face="happy", medal=True),
             dict(id="p3", x=0.22, h=0.7, face="smile", look=1), dict(id="p2", x=0.8, h=0.6, face="smile", look=-1)])),
    dict(spk="narr", tts="키 큰 사람은 존경받고, 작은 사람은 거짓말쟁이 취급을 받았다.",
         cap="키 큰 사람은 존경받고 작은 사람은 *거짓말쟁이* 취급을 받았다",
         shot=dict(bg="town", zoom=(1.0, 1.06), actors=[
             dict(id="p1", x=0.25, h=1.0, face="happy", medal=True),
             dict(id="p3", x=0.72, h=0.28, face="sad"), dict(id="p2", x=0.52, h=0.8, face="angry", look=1)])),
    dict(spk="narr", tts="나는 거짓말을 한 번도 한 적이 없었다. 그래서인지, 반에서 키가 제일 컸다.",
         cap="나는 거짓말을 *한 번도* 한 적이 없었다 그래서인지 반에서 *키가 제일 컸다*",
         shot=dict(bg="classroom", zoom=(1.0, 1.08), actors=[
             dict(id="f1", x=0.2, h=0.5), dict(id="me", x=0.5, h=0.78, face="smile"),
             dict(id="f2", x=0.8, h=0.48)])),
    dict(spk="narr", tts="하지만 아빠는 동네에서 제일 작았다. 내 허리에도 닿지 않았다.",
         cap="하지만 아빠는 동네에서 *제일 작았다* 내 허리에도 닿지 않았다",
         shot=dict(bg="town", zoom=(1.05, 1.18), actors=[
             dict(id="me", x=0.45, h=0.78, face="neutral"), dict(id="dad", x=0.6, h=0.30, face="smile", walk=0.0)])),
    dict(spk="narr", tts="친구들은 나를 볼 때마다, 키득키득 웃었다.",
         cap="친구들은 나를 볼 때마다 *키득키득* 웃었다",
         shot=dict(bg="schoolgate", zoom=(1.0, 1.06), actors=[
             dict(id="f1", x=0.25, h=0.5, face="laugh", look=1), dict(id="f2", x=0.4, h=0.48, face="laugh", look=1),
             dict(id="me", x=0.72, h=0.78, face="sad", look=-1)])),
    dict(spk="friend", tts="야, 너희 아빠 거짓말쟁이라며?",
         cap="\"야, 너희 아빠 *거짓말쟁이*라며?\"",
         shot=dict(bg="schoolgate", zoom=(1.2, 1.3), focus=0.35, actors=[
             dict(id="f1", x=0.25, h=0.5, face="laugh", look=1), dict(id="f2", x=0.4, h=0.48, face="laugh", look=1),
             dict(id="me", x=0.72, h=0.78, face="sad", look=-1)]),
         fx=[dict(kind="bubble", actor="f1", text="거짓말쟁이 아들~")]),
    dict(spk="narr", tts="나는 아무 말도 못 했다. 그냥, 아빠가 창피했다.",
         cap="나는 아무 말도 못 했다 그냥 *아빠가 창피했다*",
         shot=dict(bg="schoolgate", zoom=(1.3, 1.45), focus=0.72, dark=0.25, actors=[
             dict(id="f1", x=0.25, h=0.5, face="laugh", look=1), dict(id="f2", x=0.4, h=0.48, face="laugh", look=1),
             dict(id="me", x=0.72, h=0.78, face="sad", look=-1)])),
    dict(spk="narr", tts="다음 주는, 학부모 참관 수업 날이었다.",
         cap="다음 주는 *학부모 참관 수업* 날이었다",
         shot=dict(bg="classroom", board="학부모 참관 수업\n다음 주 금요일", zoom=(1.0, 1.06), actors=[
             dict(id="teacher", x=0.75, h=0.95, face="smile", look=-1), dict(id="me", x=0.35, h=0.78, face="worry")])),
    dict(spk="narr", tts="나는 저녁을 먹다가 말했다.",
         cap="나는 저녁을 먹다가 말했다",
         shot=dict(bg="home", table=True, zoom=(1.0, 1.06), actors=[
             dict(id="me", x=0.3, h=0.78, face="neutral", look=1), dict(id="dad", x=0.7, h=0.30, face="smile", look=-1, stool=True)])),
    dict(spk="me", tts="아빠, 그날 오지 마.",
         cap="\"아빠, 그날 *오지 마*\"",
         shot=dict(bg="home", table=True, zoom=(1.2, 1.28), focus=0.3, actors=[
             dict(id="me", x=0.3, h=0.78, face="angry", look=1), dict(id="dad", x=0.7, h=0.30, face="smile", look=-1, stool=True)])),
    dict(spk="narr", tts="아빠는 잠깐 멈칫하더니, 웃으면서 말했다.",
         cap="아빠는 잠깐 멈칫하더니 웃으면서 말했다",
         shot=dict(bg="home", table=True, zoom=(1.25, 1.4), focus=0.7, actors=[
             dict(id="me", x=0.3, h=0.78, face="neutral", look=1), dict(id="dad", x=0.7, h=0.30, face="shock", look=-1, stool=True)]),
         fx=[dict(kind="face", actor="dad", at=0.55, face="smile")]),
    dict(spk="dad", tts="그래. 마침 아빠, 그날 바빠.",
         cap="\"그래, 마침 아빠 그날 *바빠*\"",
         shot=dict(bg="home", table=True, zoom=(1.3, 1.4), focus=0.7, actors=[
             dict(id="me", x=0.3, h=0.78, face="neutral", look=1), dict(id="dad", x=0.7, h=0.30, face="smile", look=-1, stool=True)])),
    dict(spk="narr", tts="그 순간, 아빠의 키가 또 일 센티 줄어들었다.",
         cap="그 순간 아빠의 키가 *또 1cm* 줄어들었다",
         shot=dict(bg="home", table=True, zoom=(1.35, 1.5), focus=0.7, actors=[
             dict(id="me", x=0.3, h=0.78, face="shock", look=1), dict(id="dad", x=0.7, h=0.30, face="smile", look=-1, stool=True)]),
         fx=[dict(kind="shrink", actor="dad", at=0.35, d=0.03)]),
    dict(spk="narr", tts="나는 그게 거짓말이라는 걸 알았지만, 못 본 척했다.",
         cap="나는 그게 *거짓말*이라는 걸 알았지만 못 본 척했다",
         shot=dict(bg="home", table=True, zoom=(1.0, 1.08), dark=0.15, actors=[
             dict(id="me", x=0.3, h=0.78, face="neutral", look=-1), dict(id="dad", x=0.7, h=0.27, face="smile", look=-1, stool=True)])),
    dict(spk="narr", tts="참관 수업 날. 다른 부모님들은 다 왔는데, 아빠만 없었다.",
         cap="참관 수업 날 다른 부모님들은 다 왔는데 *아빠만 없었다*",
         shot=dict(bg="classroom", board="학부모 참관 수업", zoom=(1.0, 1.07), actors=[
             dict(id="p1", x=0.12, h=0.95, face="smile"), dict(id="p2", x=0.3, h=0.85, face="smile"),
             dict(id="f1", x=0.48, h=0.5, face="happy"), dict(id="p3", x=0.64, h=0.9, face="smile"),
             dict(id="me", x=0.85, h=0.78, face="sad", look=-1)])),
    dict(spk="narr", tts="이상하게, 하나도 기쁘지 않았다.",
         cap="이상하게 *하나도 기쁘지 않았다*",
         shot=dict(bg="classroom", board="학부모 참관 수업", zoom=(1.35, 1.5), focus=0.85, dark=0.3, actors=[
             dict(id="p3", x=0.64, h=0.9, face="smile"), dict(id="me", x=0.85, h=0.78, face="sad", look=-1)])),
    dict(spk="narr", tts="집에 와 보니, 아빠는 아직 일하러 나가 있었다.",
         cap="집에 와 보니 아빠는 아직 *일하러* 나가 있었다",
         shot=dict(bg="home", desk=True, zoom=(1.0, 1.06), actors=[dict(id="me", x=0.3, h=0.78, face="neutral", walk=0.5)])),
    dict(spk="narr", tts="그리고 아빠 책상 서랍에서, 낡은 수첩 하나를 발견했다.",
         cap="그리고 아빠 책상 서랍에서 *낡은 수첩*을 발견했다",
         shot=dict(bg="home", desk=True, zoom=(1.2, 1.4), focus=0.65, actors=[dict(id="me", x=0.45, h=0.78, face="shock", look=1)]),
         fx=[dict(kind="item", what="notebook", at=0.45)]),
    dict(spk="narr", tts="수첩에는 날짜와 짧은 문장들이, 빼곡히 적혀 있었다.",
         cap="수첩에는 날짜와 짧은 문장들이 *빼곡히* 적혀 있었다",
         shot=dict(bg="notebook", page=["3월 2일 - 아빠는 배 안 고파", "5월 9일 - 이 신발 아직 멀쩡해", "8월 21일 - 아빠 하나도 안 졸려", "...", "..."], reveal=1.0)),
    dict(spk="dad", tts="아빠는 배 안 고파.",
         cap="\"아빠는 *배 안 고파*\"",
         shot=dict(bg="notebook", page=["3월 2일 - 아빠는 배 안 고파"], reveal=0.0, hl=0)),
    dict(spk="narr", tts="그날은, 쌀이 딱 한 그릇밖에 없던 날이었다.",
         cap="그날은 쌀이 *딱 한 그릇*밖에 없던 날이었다",
         shot=dict(bg="home", table=True, warm=True, zoom=(1.0, 1.1), dark=0.2, actors=[
             dict(id="me", x=0.3, h=0.55, face="happy", look=1, bowl=True), dict(id="dad", x=0.7, h=0.6, face="smile", look=-1)]),
         fx=[dict(kind="shrink", actor="dad", at=0.6, d=0.02)]),
    dict(spk="dad", tts="이 신발, 아직 멀쩡해.",
         cap="\"이 신발 *아직 멀쩡해*\"",
         shot=dict(bg="notebook", page=["3월 2일 - 아빠는 배 안 고파", "5월 9일 - 이 신발 아직 멀쩡해"], reveal=0.5, hl=1)),
    dict(spk="narr", tts="내 운동화를, 새로 산 날이었다.",
         cap="*내 운동화*를 새로 산 날이었다",
         shot=dict(bg="town", warm=True, dark=0.2, zoom=(1.1, 1.2), actors=[
             dict(id="me", x=0.38, h=0.6, face="happy", walk=0.4, newshoes=True), dict(id="dad", x=0.62, h=0.5, face="smile", walk=0.4, oldshoes=True)]),
         fx=[dict(kind="shrink", actor="dad", at=0.6, d=0.02)]),
    dict(spk="dad", tts="아빠, 하나도 안 졸려.",
         cap="\"아빠 *하나도 안 졸려*\"",
         shot=dict(bg="notebook", page=["3월 2일 - 아빠는 배 안 고파", "5월 9일 - 이 신발 아직 멀쩡해", "8월 21일 - 아빠 하나도 안 졸려"], reveal=0.66, hl=2)),
    dict(spk="narr", tts="내가 처음 입원했던 날, 밤새 내 손을 잡고 있던 날이었다.",
         cap="내가 처음 입원했던 날 *밤새 내 손을 잡고* 있던 날이었다",
         shot=dict(bg="hospital", warm=True, dark=0.25, zoom=(1.0, 1.1), actors=[
             dict(id="me", x=0.4, h=0.55, face="sleep", lying=True), dict(id="dad", x=0.68, h=0.45, face="smile", look=-1)]),
         fx=[dict(kind="shrink", actor="dad", at=0.65, d=0.02)]),
    dict(spk="narr", tts="전부, 나를 위한 거짓말이었다.",
         cap="전부 *나를 위한 거짓말*이었다",
         shot=dict(bg="notebook", page=["3월 2일 - 아빠는 배 안 고파", "5월 9일 - 이 신발 아직 멀쩡해", "8월 21일 - 아빠 하나도 안 졸려", "11월 3일 - 엄마는 멀리 여행 갔어", "12월 1일 - 아빠 그날 바빠"], reveal=1.0)),
    dict(spk="narr", tts="그리고 마지막 장에는, 이렇게 적혀 있었다.",
         cap="그리고 *마지막 장*에는 이렇게 적혀 있었다",
         shot=dict(bg="notebook", page=[], last=True, reveal=0.0)),
    dict(spk="dad", tts="줄어든 키는 사라지지 않는다. 그 거짓말이 지켜 준 사람에게로 간다.",
         cap="\"줄어든 키는 사라지지 않는다 *그 거짓말이 지켜 준 사람에게로 간다*\"",
         shot=dict(bg="notebook", page=["줄어든 키는 사라지지 않는다.", "그 거짓말이 지켜 준", "사람에게로 간다."], last=True, reveal=1.0)),
    dict(spk="narr", tts="나는 그제야 알았다. 내가 반에서 제일 컸던 이유를.",
         cap="나는 그제야 알았다 내가 반에서 *제일 컸던 이유*를",
         shot=dict(bg="home", desk=True, zoom=(1.2, 1.45), focus=0.45, dark=0.2, actors=[dict(id="me", x=0.45, h=0.78, face="shock", look=1)])),
    dict(spk="narr", tts="내 키의 절반은, 아빠의 거짓말이었다.",
         cap="내 키의 절반은 *아빠의 거짓말*이었다",
         shot=dict(bg="void", zoom=(1.0, 1.08), actors=[dict(id="me", x=0.5, h=0.78, face="cry")]),
         fx=[dict(kind="halfglow", actor="me")]),
    dict(spk="narr", tts="그때, 현관문이 열렸다. 아빠는 이제, 내 무릎만 했다.",
         cap="그때 현관문이 열렸다 아빠는 이제 *내 무릎만* 했다",
         shot=dict(bg="home", door=True, zoom=(1.0, 1.1), actors=[
             dict(id="me", x=0.35, h=0.78, face="cry", look=1), dict(id="dad", x=0.75, h=0.2, face="smile", look=-1, walk=-0.2)])),
    dict(spk="dad", tts="어, 수첩 봤구나. 괜찮아, 아빠는 진짜로 괜찮아.",
         cap="\"어, 수첩 봤구나... 괜찮아 *아빠는 진짜로 괜찮아*\"",
         shot=dict(bg="home", door=True, zoom=(1.3, 1.5), focus=0.68, actors=[
             dict(id="me", x=0.35, h=0.78, face="cry", look=1), dict(id="dad", x=0.68, h=0.2, face="smile", look=-1)]),
         fx=[dict(kind="shrink", actor="dad", at=0.8, d=0.02)]),
    dict(spk="me", tts="아빠, 제발 그만해!",
         cap="\"아빠, *제발 그만해!*\"",
         shot=dict(bg="home", door=True, zoom=(1.3, 1.36), focus=0.4, shake=True, actors=[
             dict(id="me", x=0.4, h=0.78, face="cry", look=1), dict(id="dad", x=0.68, h=0.18, face="shock", look=-1)])),
    dict(spk="narr", tts="나는 처음으로, 아빠 앞에서 엉엉 울었다.",
         cap="나는 처음으로 아빠 앞에서 *엉엉 울었다*",
         shot=dict(bg="home", door=True, zoom=(1.1, 1.2), dark=0.2, actors=[
             dict(id="me", x=0.45, h=0.78, face="cry", look=1), dict(id="dad", x=0.6, h=0.18, face="sad", look=-1)])),
    dict(spk="narr", tts="다음 날, 친구들이 또 아빠를 놀렸다.",
         cap="다음 날 친구들이 *또* 아빠를 놀렸다",
         shot=dict(bg="schoolgate", zoom=(1.0, 1.06), actors=[
             dict(id="f1", x=0.2, h=0.5, face="laugh", look=1), dict(id="f2", x=0.36, h=0.48, face="laugh", look=1),
             dict(id="me", x=0.58, h=0.78, face="angry", look=-1), dict(id="dad", x=0.9, h=0.17, face="smile", look=-1)]),
         fx=[dict(kind="bubble", actor="f1", text="꼬마 거짓말쟁이다!")]),
    dict(spk="narr", tts="나는, 큰 소리로 말했다.",
         cap="나는 *큰 소리로* 말했다",
         shot=dict(bg="schoolgate", zoom=(1.2, 1.35), focus=0.58, actors=[
             dict(id="f1", x=0.2, h=0.5, face="laugh", look=1), dict(id="f2", x=0.36, h=0.48, face="laugh", look=1),
             dict(id="me", x=0.58, h=0.78, face="angry", look=-1), dict(id="dad", x=0.9, h=0.17, face="smile", look=-1)])),
    dict(spk="me", tts="우리 아빠는 거짓말 같은 거, 한 번도 한 적 없어!",
         cap="\"우리 아빠는 거짓말 같은 거 *한 번도 한 적 없어!*\"",
         shot=dict(bg="schoolgate", zoom=(1.35, 1.45), focus=0.5, shake=True, actors=[
             dict(id="f1", x=0.2, h=0.5, face="shock", look=1), dict(id="f2", x=0.36, h=0.48, face="shock", look=1),
             dict(id="me", x=0.58, h=0.78, face="angry", look=-1)])),
    dict(spk="narr", tts="그 순간, 내 키가 일 센티 줄어들었다.",
         cap="그 순간 *내 키가 1cm* 줄어들었다",
         shot=dict(bg="schoolgate", zoom=(1.15, 1.25), focus=0.5, actors=[
             dict(id="f1", x=0.2, h=0.5, face="shock", look=1), dict(id="f2", x=0.36, h=0.48, face="shock", look=1),
             dict(id="me", x=0.58, h=0.78, face="neutral", look=1), dict(id="dad", x=0.88, h=0.17, face="shock", look=-1)]),
         fx=[dict(kind="shrink", actor="me", at=0.45, d=0.03)]),
    dict(spk="narr", tts="그리고 교문 앞에 서 있던, 아빠의 키가 일 센티 자랐다.",
         cap="그리고 교문 앞에 서 있던 *아빠의 키가 1cm 자랐다*",
         shot=dict(bg="schoolgate", zoom=(1.2, 1.35), focus=0.82, actors=[
             dict(id="me", x=0.58, h=0.75, face="neutral", look=1), dict(id="dad", x=0.88, h=0.17, face="shock", look=-1)]),
         fx=[dict(kind="grow", actor="dad", at=0.55, d=0.03)]),
    dict(spk="narr", tts="태어나서, 처음 한 거짓말이었다.",
         cap="태어나서 *처음 한 거짓말*이었다",
         shot=dict(bg="schoolgate", zoom=(1.3, 1.45), focus=0.75, warm=True, actors=[
             dict(id="me", x=0.62, h=0.75, face="happy", look=1), dict(id="dad", x=0.88, h=0.2, face="cry", look=-1)])),
    dict(spk="narr", tts="그날부터 나는 매일 조금씩 작아지고, 아빠는 조금씩 커지고 있다.",
         cap="그날부터 나는 매일 *조금씩 작아지고* 아빠는 *조금씩 커지고* 있다",
         shot=dict(bg="town", warm=True, zoom=(1.0, 1.08), actors=[
             dict(id="me", x=0.4, h=0.75, face="happy", walk=0.35), dict(id="dad", x=0.6, h=0.2, face="happy", walk=0.35)]),
         fx=[dict(kind="morph", a="me", a_to=0.62, b="dad", b_to=0.5)]),
    dict(spk="narr", tts="언젠가 우리 키가 똑같아지는 날, 아빠를 꼭 안아 줄 거다.",
         cap="언젠가 우리 키가 *똑같아지는 날* 아빠를 꼭 안아 줄 거다",
         shot=dict(bg="sunset", zoom=(1.05, 1.2), actors=[
             dict(id="me", x=0.45, h=0.62, face="happy", look=1), dict(id="dad", x=0.57, h=0.62, face="happy", look=-1)]),
         fx=[dict(kind="hug", a="me", b="dad", at=0.55)]),
    dict(spk="narr", tts="이건, 진짜다.",
         cap="*이건, 진짜다.*",
         shot=dict(bg="sunset", zoom=(1.2, 1.3), actors=[
             dict(id="me", x=0.45, h=0.62, face="happy", look=1), dict(id="dad", x=0.57, h=0.62, face="happy", look=-1)]),
         fx=[dict(kind="hug", a="me", b="dad", at=0.0), dict(kind="ruler")]),
]
