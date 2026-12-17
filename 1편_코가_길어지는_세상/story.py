# -*- coding: utf-8 -*-
"""오리지널 스토리 (3D): 거짓말을 하면 코가 길어지는 세상

line 필드
  spk  : narr / me / dad / friend  (목소리만 바뀜, 자막에 이름은 넣지 않음)
  tts  : 읽을 문장 / cap: 화면 자막(없으면 tts)
  shot : 3D 장면 (set, opts, actors, cam, warm, dark, shake)
     actors : {id, x, z, h(키 배율), nose(코 길이), face, rot(도), anim, speed}
     cam    : {on: 배우 id | 'all' | 'pair', frame: wide/full/med/close, yaw, rise, push}
  fx   : nose(actor, at, d) · face(actor, at, face) · item · halfglow · hug · hearts · confetti
"""

TITLE = ("거짓말을 하면", "코가 길어지는 세상")

# 공통 군중
def kids(dx=0.0, face="laugh", anim="laugh"):
    return [
        dict(id="f1", x=-3.6 + dx, z=0.6, h=0.72, nose=0.22, rot=55, face=face, anim=anim),
        dict(id="f2", x=-2.1 + dx, z=1.3, h=0.7, nose=0.35, rot=50, face=face, anim=anim),
        dict(id="f3", x=-4.4 + dx, z=-0.9, h=0.74, nose=0.28, rot=45, face=face, anim="point" if anim == "laugh" else anim),
        dict(id="f4", x=-2.6 + dx, z=-1.4, h=0.7, nose=0.2, rot=40, face=face, anim=anim),
    ]


PAGES = ["3월 2일 - 꽃병 안 깼어 (우리 아들) +1", "5월 9일 - 숙제 다 했어 (우리 아들) +1",
         "8월 21일 - 아빠는 배 안 고파 +1", "11월 3일 - 엄마는 멀리 여행 갔어 +1", "12월 1일 - 아빠 그날 바빠 +1"]

DAD_NOSE = 2.6

LINES = [
    dict(spk="narr", tts="이 세상에선, 거짓말을 하면 코가 일 센티씩 길어집니다.",
         cap="이 세상에선 거짓말을 하면 코가 1cm씩 길어집니다",
         shot=dict(set="town", cam=dict(on="liar", frame="med", yaw=-25, rise=0.4, push=(1.15, 0.9)), actors=[
             dict(id="liar", x=0, z=0, h=1.0, nose=0.6, rot=-40, face="smile", anim="wave"),
             dict(id="grandma", x=-2.4, z=0.3, h=0.88, nose=0.3, rot=50, face="angry", anim="point"),
             dict(id="p1", x=4.5, z=-3.0, h=1.0, nose=0.25, rot=-80, anim="walk", speed=-0.6),
             dict(id="p4", x=-6.0, z=-3.5, h=0.95, nose=0.4, rot=80, anim="walk", speed=0.6)]),
         fx=[dict(kind="nose", actor="liar", at=0.62, d=0.5), dict(kind="face", actor="liar", at=0.62, face="shock")]),
    dict(spk="narr", tts="그런데 우리 아빠의 코는, 동네에서 제일 길었습니다.",
         cap="그런데 우리 아빠의 코는 동네에서 제일 길었습니다",
         shot=dict(set="town", cam=dict(on="dad", frame="full", yaw=-60, rise=0.3, push=(1.1, 0.9)), actors=[
             dict(id="dad", x=0.5, z=0, h=1.0, nose=DAD_NOSE, rot=-75, face="smile", anim="walk", speed=-0.25),
             dict(id="p2", x=-3.0, z=-1.0, h=0.9, nose=0.3, rot=60, face="shock"),
             dict(id="p3", x=-4.2, z=0.5, h=0.95, nose=0.25, rot=50, face="shock", anim="point")])),
    dict(spk="narr", tts="이 세상에서 코가 긴 사람은, 거짓말쟁이 취급을 받았습니다.",
         cap="이 세상에서 코가 긴 사람은 거짓말쟁이 취급을 받았습니다",
         shot=dict(set="town", cam=dict(on="all", frame="wide", yaw=10, rise=1.2, push=(1.05, 0.92)), actors=[
             dict(id="liar", x=1.8, z=0, h=1.0, nose=1.1, rot=-20, face="sad", anim="cry"),
             dict(id="grandma", x=-1.2, z=0.8, h=0.88, nose=0.3, rot=40, face="angry", anim="point"),
             dict(id="p1", x=-3.0, z=-0.4, h=1.0, nose=0.25, rot=45, face="angry", anim="point"),
             dict(id="p4", x=-4.6, z=1.0, h=0.95, nose=0.4, rot=40, face="laugh", anim="laugh"),
             dict(id="p5", x=4.4, z=-0.8, h=0.9, nose=0.3, rot=-60, face="laugh", anim="laugh")])),
    dict(spk="narr", tts="반대로 제 코는, 태어나서 단 한 번도 자란 적이 없었습니다.",
         cap="반대로 제 코는 태어나서 단 한 번도 자란 적이 없었습니다",
         shot=dict(set="classroom", opts=dict(board="코 길이 검사"), cam=dict(on="me", frame="close", yaw=20, rise=0.1, push=(1.15, 0.9)), actors=[
             dict(id="me", x=0, z=0.5, h=0.78, nose=0.12, rot=10, face="smile"),
             dict(id="teacher", x=2.4, z=-0.2, h=1.0, nose=0.3, rot=-50, face="shock", anim="point"),
             dict(id="f1", x=-2.4, z=0.8, h=0.72, nose=0.22, rot=30, face="shock")])),
    dict(spk="narr", tts="선생님은 저를, 반에서 가장 정직한 아이라고 칭찬했습니다.",
         cap="선생님은 저를 반에서 가장 정직한 아이라고 칭찬했습니다",
         shot=dict(set="classroom", opts=dict(board="코 길이 검사\n1등 - 정직왕"), cam=dict(on="all", frame="wide", yaw=-8, rise=1.4, push=(1.05, 0.93)), actors=[
             dict(id="teacher", x=2.6, z=-1.0, h=1.0, nose=0.3, rot=-40, face="happy", anim="wave"),
             dict(id="me", x=0.4, z=0.2, h=0.78, nose=0.12, rot=20, face="happy", medal=True),
             dict(id="f1", x=-1.6, z=1.4, h=0.72, nose=0.22, rot=20, face="smile", anim="clap"),
             dict(id="f2", x=-3.2, z=0.6, h=0.7, nose=0.35, rot=25, face="smile", anim="clap"),
             dict(id="f3", x=-0.8, z=2.4, h=0.74, nose=0.28, rot=10, face="neutral", anim="clap"),
             dict(id="f4", x=-4.4, z=1.8, h=0.7, nose=0.2, rot=30, face="smile", anim="clap")]),
         fx=[dict(kind="confetti", at=0.2)]),
    dict(spk="narr", tts="하지만 아빠는 코가 너무 길어서, 문을 지날 때마다 고개를 숙여야 했습니다.",
         cap="하지만 아빠는 코가 너무 길어서 문을 지날 때마다 고개를 숙여야 했습니다",
         shot=dict(set="home", opts=dict(door=True, dooropen=True), cam=dict(on="dad", frame="full", yaw=-35, rise=0.5, push=(1.0, 0.88)), actors=[
             dict(id="dad", x=3.0, z=0.2, h=1.0, nose=DAD_NOSE, rot=-80, face="smile", anim="duck"),
             dict(id="me", x=-1.8, z=0.4, h=0.78, nose=0.12, rot=60, face="neutral")])),
    dict(spk="narr", tts="친구들은 저를 볼 때마다, 키득키득 웃었습니다.",
         cap="친구들은 저를 볼 때마다 키득키득 웃었습니다",
         shot=dict(set="schoolgate", cam=dict(on="all", frame="wide", yaw=-6, rise=0.9, push=(1.05, 0.95)), actors=kids() + [
             dict(id="me", x=2.2, z=0, h=0.78, nose=0.12, rot=-40, face="sad")])),
    dict(spk="friend", tts="야, 너희 아빠 코 봤어? 완전 거짓말쟁이잖아!",
         cap="\"야, 너희 아빠 코 봤어? 완전 거짓말쟁이잖아!\"",
         shot=dict(set="schoolgate", cam=dict(on="f1", frame="close", yaw=40, rise=0.2, push=(1.0, 0.88)), actors=kids() + [
             dict(id="me", x=2.2, z=0, h=0.78, nose=0.12, rot=-40, face="sad")])),
    dict(spk="narr", tts="저는 아무 말도 못 했습니다. 그냥, 아빠가 창피했습니다.",
         cap="저는 아무 말도 못 했습니다 그냥 아빠가 창피했습니다",
         shot=dict(set="schoolgate", dark=0.3, cam=dict(on="me", frame="close", yaw=-30, rise=0.1, push=(1.1, 0.85)), actors=kids() + [
             dict(id="me", x=2.2, z=0, h=0.78, nose=0.12, rot=-25, face="sad")])),
    dict(spk="narr", tts="다음 주는, 학부모 참관 수업 날이었습니다.",
         cap="다음 주는 학부모 참관 수업 날이었습니다",
         shot=dict(set="classroom", opts=dict(board="학부모 참관 수업\n다음 주 금요일"), cam=dict(on="all", frame="wide", yaw=5, rise=1.4, push=(1.0, 0.9)), actors=[
             dict(id="teacher", x=2.4, z=-1.0, h=1.0, nose=0.3, rot=-25, face="smile", anim="point"),
             dict(id="me", x=-0.6, z=1.0, h=0.78, nose=0.12, rot=15, face="worry"),
             dict(id="f2", x=-2.6, z=0.6, h=0.7, nose=0.35, rot=20, face="happy"),
             dict(id="f4", x=0.9, z=2.2, h=0.7, nose=0.2, rot=0, face="smile")])),
    dict(spk="narr", tts="저는 저녁을 먹다가 말했습니다.",
         shot=dict(set="home", opts=dict(table=True, night=True), cam=dict(on="all", frame="wide", yaw=0, rise=1.6, push=(1.0, 0.92)), actors=[
             dict(id="me", x=-2.0, z=0, h=0.78, nose=0.12, rot=90, face="neutral", anim="sit"),
             dict(id="dad", x=2.0, z=0, h=1.0, nose=DAD_NOSE, rot=-90, face="smile", anim="eat")])),
    dict(spk="me", tts="아빠, 그날 오지 마.",
         cap="\"아빠, 그날 오지 마\"",
         shot=dict(set="home", opts=dict(table=True, night=True), cam=dict(on="me", frame="close", yaw=50, rise=0.0, push=(1.0, 0.9)), actors=[
             dict(id="me", x=-2.0, z=0, h=0.78, nose=0.12, rot=90, face="angry", anim="sit"),
             dict(id="dad", x=2.0, z=0, h=1.0, nose=DAD_NOSE, rot=-90, face="smile")])),
    dict(spk="narr", tts="아빠는 잠깐 멈칫하더니, 웃으면서 말했습니다.",
         cap="아빠는 잠깐 멈칫하더니 웃으면서 말했습니다",
         shot=dict(set="home", opts=dict(table=True, night=True), cam=dict(on="dad", frame="close", yaw=-50, rise=0.0, push=(1.0, 0.85)), actors=[
             dict(id="me", x=-2.0, z=0, h=0.78, nose=0.12, rot=90, face="neutral", anim="sit"),
             dict(id="dad", x=2.0, z=0, h=1.0, nose=DAD_NOSE, rot=-90, face="shock")]),
         fx=[dict(kind="face", actor="dad", at=0.55, face="smile")]),
    dict(spk="dad", tts="그래, 마침 아빠 그날 바빠.",
         cap="\"그래, 마침 아빠 그날 바빠\"",
         shot=dict(set="home", opts=dict(table=True, night=True), cam=dict(on="dad", frame="close", yaw=-35, rise=0.1, push=(0.95, 0.88)), actors=[
             dict(id="me", x=-2.0, z=0, h=0.78, nose=0.12, rot=90, face="neutral", anim="sit"),
             dict(id="dad", x=2.0, z=0, h=1.0, nose=DAD_NOSE, rot=-90, face="smile", anim="wave")])),
    dict(spk="narr", tts="그 순간, 아빠의 코가 또 일 센티 길어졌습니다.",
         cap="그 순간 아빠의 코가 또 1cm 길어졌습니다",
         shot=dict(set="home", opts=dict(table=True, night=True), cam=dict(on="dad", frame="med", yaw=-80, rise=0.3, push=(1.0, 0.85)), actors=[
             dict(id="me", x=-2.0, z=0, h=0.78, nose=0.12, rot=90, face="shock", anim="sit"),
             dict(id="dad", x=2.0, z=0, h=1.0, nose=DAD_NOSE, rot=-90, face="smile")]),
         fx=[dict(kind="nose", actor="dad", at=0.35, d=0.3)]),
    dict(spk="narr", tts="저는 그게 거짓말이라는 걸 알았지만, 못 본 척했습니다.",
         cap="저는 그게 거짓말이라는 걸 알았지만 못 본 척했습니다",
         shot=dict(set="home", dark=0.2, opts=dict(table=True, night=True), cam=dict(on="me", frame="med", yaw=30, rise=0.4, push=(1.0, 0.9)), actors=[
             dict(id="me", x=-2.0, z=0, h=0.78, nose=0.12, rot=20, face="neutral", anim="sit"),
             dict(id="dad", x=2.0, z=0, h=1.0, nose=DAD_NOSE + 0.3, rot=-90, face="smile")])),
    dict(spk="narr", tts="참관 수업 날, 다른 부모님들은 다 왔는데, 아빠만 없었습니다.",
         cap="참관 수업 날 다른 부모님들은 다 왔는데 아빠만 없었습니다",
         shot=dict(set="classroom", opts=dict(board="학부모 참관 수업"), cam=dict(on="all", frame="wide", yaw=-12, rise=1.2, push=(1.05, 0.95)), actors=[
             dict(id="p1", x=-4.6, z=-0.8, h=1.0, nose=0.25, rot=20, face="smile", anim="wave"),
             dict(id="p2", x=-2.6, z=-0.6, h=0.9, nose=0.3, rot=15, face="smile"),
             dict(id="p3", x=-0.6, z=-0.8, h=0.95, nose=0.25, rot=0, face="happy", anim="wave"),
             dict(id="p5", x=1.4, z=-0.8, h=0.9, nose=0.3, rot=-10, face="smile"),
             dict(id="f1", x=-3.4, z=1.2, h=0.72, nose=0.22, rot=10, face="happy", anim="laugh"),
             dict(id="f2", x=-1.2, z=1.5, h=0.7, nose=0.35, rot=0, face="happy"),
             dict(id="me", x=3.8, z=0.8, h=0.78, nose=0.12, rot=-30, face="sad")])),
    dict(spk="narr", tts="이상하게, 하나도 기쁘지 않았습니다.",
         cap="이상하게 하나도 기쁘지 않았습니다",
         shot=dict(set="classroom", dark=0.35, opts=dict(board="학부모 참관 수업"), cam=dict(on="me", frame="close", yaw=-25, rise=0.2, push=(1.1, 0.85)), actors=[
             dict(id="p5", x=1.4, z=-0.8, h=0.9, nose=0.3, rot=-10, face="smile"),
             dict(id="me", x=3.8, z=0.8, h=0.78, nose=0.12, rot=-15, face="sad")])),
    dict(spk="narr", tts="집에 와 보니, 아빠는 아직 일하러 나가 있었습니다.",
         cap="집에 와 보니 아빠는 아직 일하러 나가 있었습니다",
         shot=dict(set="home", opts=dict(desk=True, door=True), cam=dict(on="all", frame="wide", yaw=10, rise=1.5, push=(1.0, 0.9)), actors=[
             dict(id="me", x=2.5, z=0.5, h=0.78, nose=0.12, rot=-80, face="neutral", anim="walk", speed=-0.5)])),
    dict(spk="narr", tts="그리고 아빠 책상 서랍에서, 낡은 수첩 하나를 발견했습니다.",
         cap="그리고 아빠 책상 서랍에서 낡은 수첩 하나를 발견했습니다",
         shot=dict(set="home", opts=dict(desk=True, door=True), cam=dict(on="me", frame="med", yaw=-35, rise=0.6, push=(1.0, 0.8)), actors=[
             dict(id="me", x=-2.0, z=0.3, h=0.78, nose=0.12, rot=-60, face="shock")]),
         fx=[dict(kind="item", at=0.45)]),
    dict(spk="narr", tts="수첩에는 날짜와 짧은 문장들이, 빼곡히 적혀 있었습니다.",
         cap="수첩에는 날짜와 짧은 문장들이 빼곡히 적혀 있었습니다",
         shot=dict(set="notebook", page=PAGES, reveal=True)),
    dict(spk="me", tts="꽃병 안 깼어.",
         cap="\"꽃병 안 깼어\"",
         shot=dict(set="notebook", page=PAGES, hl=0)),
    dict(spk="narr", tts="제가 일곱 살 때, 꽃병을 깨고 했던 거짓말이었습니다.",
         cap="제가 일곱 살 때 꽃병을 깨고 했던 거짓말이었습니다",
         shot=dict(set="home", warm=True, opts=dict(vase=True), cam=dict(on="all", frame="wide", yaw=15, rise=1.2, push=(1.0, 0.9)), actors=[
             dict(id="me", x=-1.6, z=0.5, h=0.5, nose=0.12, rot=30, face="worry"),
             dict(id="dad", x=1.6, z=0, h=1.0, nose=1.0, rot=-40, face="smile")]),
         fx=[dict(kind="nose", actor="dad", at=0.6, d=0.3)]),
    dict(spk="me", tts="숙제 다 했어.",
         cap="\"숙제 다 했어\"",
         shot=dict(set="notebook", page=PAGES, hl=1)),
    dict(spk="narr", tts="숙제를 안 하고, 친구들이랑 놀던 날의 거짓말이었습니다.",
         cap="숙제를 안 하고 친구들이랑 놀던 날의 거짓말이었습니다",
         shot=dict(set="town", warm=True, cam=dict(on="all", frame="wide", yaw=-10, rise=1.0, push=(1.0, 0.9)), actors=[
             dict(id="me", x=-1.0, z=0.4, h=0.55, nose=0.12, rot=20, face="laugh", anim="laugh"),
             dict(id="f1", x=-2.6, z=0.8, h=0.5, nose=0.15, rot=40, face="laugh", anim="laugh"),
             dict(id="f3", x=0.6, z=1.0, h=0.52, nose=0.15, rot=-20, face="happy", anim="wave"),
             dict(id="dad", x=3.6, z=-1.2, h=1.0, nose=1.3, rot=-50, face="smile")]),
         fx=[dict(kind="nose", actor="dad", at=0.6, d=0.3)]),
    dict(spk="narr", tts="그 아래엔, 아빠가 저를 위해 한 거짓말들도 적혀 있었습니다.",
         cap="그 아래엔 아빠가 저를 위해 한 거짓말들도 적혀 있었습니다",
         shot=dict(set="notebook", page=PAGES, hl=2)),
    dict(spk="narr", tts="그리고 맨 앞 장에는, 이렇게 적혀 있었습니다.",
         cap="그리고 맨 앞 장에는 이렇게 적혀 있었습니다",
         shot=dict(set="notebook", last=True, page=[])),
    dict(spk="dad", tts="아이가 열세 살이 되기 전까지, 아이의 거짓말은 부모의 코가 대신 자란다.",
         cap="\"아이가 열세 살이 되기 전까지 아이의 거짓말은 부모의 코가 대신 자란다\"",
         shot=dict(set="notebook", last=True, page=["아이가 열세 살이", "되기 전까지,", "아이의 거짓말은", "부모의 코가 대신 자란다."], reveal=True)),
    dict(spk="narr", tts="저는 그제야 알았습니다. 제 코가 한 번도 자라지 않았던 이유를.",
         cap="저는 그제야 알았습니다 제 코가 한 번도 자라지 않았던 이유를",
         shot=dict(set="home", dark=0.2, opts=dict(desk=True, door=True), cam=dict(on="me", frame="close", yaw=-10, rise=0.1, push=(1.15, 0.8)), actors=[
             dict(id="me", x=-2.0, z=0.3, h=0.78, nose=0.12, rot=-10, face="shock")])),
    dict(spk="narr", tts="아빠 코의 절반은, 제 거짓말이었습니다.",
         cap="아빠 코의 절반은 제 거짓말이었습니다",
         shot=dict(set="void", cam=dict(on="dad", frame="full", yaw=-70, rise=0.3, push=(1.0, 0.9)), actors=[
             dict(id="dad", x=0, z=0, h=1.0, nose=DAD_NOSE + 0.3, rot=-85, face="smile")]),
         fx=[dict(kind="halfglow", actor="dad")]),
    dict(spk="narr", tts="그때 현관문이 열리고, 아빠가 긴 코를 숙이며 들어왔습니다.",
         cap="그때 현관문이 열리고 아빠가 긴 코를 숙이며 들어왔습니다",
         shot=dict(set="home", opts=dict(desk=True, door=True, dooropen=True), cam=dict(on="all", frame="wide", yaw=-12, rise=1.0, push=(1.0, 0.9)), actors=[
             dict(id="me", x=-2.0, z=0.5, h=0.78, nose=0.12, rot=60, face="cry"),
             dict(id="dad", x=3.4, z=0.2, h=1.0, nose=DAD_NOSE + 0.3, rot=-85, face="smile", anim="duck")])),
    dict(spk="dad", tts="어, 수첩 봤구나. 괜찮아, 아빠 코 하나도 안 무거워.",
         cap="\"어, 수첩 봤구나... 괜찮아 아빠 코 하나도 안 무거워\"",
         shot=dict(set="home", opts=dict(desk=True, door=True, dooropen=True), cam=dict(on="dad", frame="close", yaw=-35, rise=0.1, push=(1.0, 0.86)), actors=[
             dict(id="me", x=-2.0, z=0.5, h=0.78, nose=0.12, rot=60, face="cry"),
             dict(id="dad", x=1.6, z=0.4, h=1.0, nose=DAD_NOSE + 0.3, rot=-75, face="smile", anim="wave")]),
         fx=[dict(kind="nose", actor="dad", at=0.8, d=0.3)]),
    dict(spk="me", tts="아빠, 제발 그만해!",
         cap="\"아빠, 제발 그만해!\"",
         shot=dict(set="home", shake=True, opts=dict(desk=True, door=True, dooropen=True), cam=dict(on="me", frame="close", yaw=45, rise=-0.2, push=(0.9, 0.85)), actors=[
             dict(id="me", x=-2.0, z=0.5, h=0.78, nose=0.12, rot=60, face="cry", anim="angry"),
             dict(id="dad", x=1.6, z=0.4, h=1.0, nose=DAD_NOSE + 0.6, rot=-75, face="shock")])),
    dict(spk="narr", tts="저는 처음으로, 아빠 앞에서 엉엉 울었습니다.",
         cap="저는 처음으로 아빠 앞에서 엉엉 울었습니다",
         shot=dict(set="home", dark=0.2, opts=dict(desk=True, door=True, dooropen=True), cam=dict(on="pair", frame="full", yaw=10, rise=0.6, push=(1.0, 0.86)), actors=[
             dict(id="me", x=-1.2, z=0.5, h=0.78, nose=0.12, rot=50, face="cry", anim="cry"),
             dict(id="dad", x=1.6, z=0.4, h=1.0, nose=DAD_NOSE + 0.6, rot=-75, face="sad")])),
    dict(spk="narr", tts="다음 날은, 제 열세 번째 생일이었습니다. 그런데 친구들이 또 아빠를 놀렸습니다.",
         cap="다음 날은 제 열세 번째 생일이었습니다 그런데 친구들이 또 아빠를 놀렸습니다",
         shot=dict(set="schoolgate", cam=dict(on="all", frame="wide", yaw=-4, rise=1.0, push=(1.0, 0.92)), actors=kids(dx=-0.6, anim="point") + [
             dict(id="me", x=1.0, z=0, h=0.78, nose=0.12, rot=-50, face="angry"),
             dict(id="dad", x=4.6, z=-1.0, h=1.0, nose=DAD_NOSE + 0.6, rot=-60, face="sad")])),
    dict(spk="narr", tts="저는 큰 소리로 말했습니다.",
         cap="저는 큰 소리로 말했습니다",
         shot=dict(set="schoolgate", cam=dict(on="me", frame="close", yaw=-40, rise=-0.3, push=(1.1, 0.9)), actors=kids(dx=-0.6) + [
             dict(id="me", x=1.0, z=0, h=0.78, nose=0.12, rot=-50, face="angry"),
             dict(id="dad", x=4.6, z=-1.0, h=1.0, nose=DAD_NOSE + 0.6, rot=-60, face="sad")])),
    dict(spk="me", tts="우리 아빠는 거짓말 같은 거, 한 번도 한 적 없어!",
         cap="\"우리 아빠는 거짓말 같은 거 한 번도 한 적 없어!\"",
         shot=dict(set="schoolgate", shake=True, cam=dict(on="me", frame="med", yaw=-55, rise=-0.5, push=(1.0, 0.88)), actors=kids(dx=-0.6, face="shock", anim="idle") + [
             dict(id="me", x=1.0, z=0, h=0.78, nose=0.12, rot=-50, face="angry", anim="angry"),
             dict(id="dad", x=4.6, z=-1.0, h=1.0, nose=DAD_NOSE + 0.6, rot=-60, face="shock")])),
    dict(spk="narr", tts="그 순간, 제 코가 태어나서 처음으로, 일 센티 길어졌습니다.",
         cap="그 순간 제 코가 태어나서 처음으로 1cm 길어졌습니다",
         shot=dict(set="schoolgate", cam=dict(on="me", frame="close", yaw=-70, rise=0.1, push=(1.0, 0.85)), actors=kids(dx=-0.6, face="shock", anim="idle") + [
             dict(id="me", x=1.0, z=0, h=0.78, nose=0.12, rot=-50, face="neutral"),
             dict(id="dad", x=4.6, z=-1.0, h=1.0, nose=DAD_NOSE + 0.6, rot=-60, face="shock")]),
         fx=[dict(kind="nose", actor="me", at=0.55, d=0.3), dict(kind="face", actor="me", at=0.6, face="happy")]),
    dict(spk="narr", tts="교문 앞에 서 있던 아빠는, 웃으면서 울었습니다.",
         cap="교문 앞에 서 있던 아빠는 웃으면서 울었습니다",
         shot=dict(set="schoolgate", cam=dict(on="dad", frame="close", yaw=-30, rise=0.2, push=(1.05, 0.88)), actors=[
             dict(id="me", x=1.0, z=0, h=0.78, nose=0.42, rot=40, face="happy"),
             dict(id="dad", x=4.6, z=-1.0, h=1.0, nose=DAD_NOSE + 0.6, rot=-40, face="cryhappy", anim="cry")])),
    dict(spk="narr", tts="그날 이후로, 아빠의 코는 더 이상 자라지 않았습니다.",
         cap="그날 이후로 아빠의 코는 더 이상 자라지 않았습니다",
         shot=dict(set="town", warm=True, cam=dict(on="pair", frame="full", yaw=25, rise=0.3, push=(1.0, 0.92)), actors=[
             dict(id="me", x=-1.2, z=0, h=0.78, nose=0.42, rot=65, face="happy", anim="walk", speed=0.35),
             dict(id="dad", x=1.2, z=0.3, h=1.0, nose=DAD_NOSE + 0.6, rot=65, face="happy", anim="walk", speed=0.35),
             dict(id="grandma", x=-4.5, z=-2.0, h=0.88, nose=0.3, rot=60, face="smile", anim="wave")])),
    dict(spk="narr", tts="이제 제 거짓말은, 제가 책임질 차례니까요.",
         cap="이제 제 거짓말은 제가 책임질 차례니까요",
         shot=dict(set="sunset", cam=dict(on="me", frame="close", yaw=20, rise=0.1, push=(1.05, 0.9)), actors=[
             dict(id="me", x=-0.9, z=0, h=0.78, nose=0.42, rot=40, face="smile"),
             dict(id="dad", x=1.2, z=0, h=1.0, nose=DAD_NOSE + 0.6, rot=-60, face="happy")])),
    dict(spk="narr", tts="그리고 그날, 저는 아빠를 꼭 안아 드렸습니다.",
         cap="그리고 그날 저는 아빠를 꼭 안아 드렸습니다",
         shot=dict(set="sunset", cam=dict(on="pair", frame="full", yaw=-20, rise=0.4, push=(1.1, 0.9)), actors=[
             dict(id="me", x=-0.8, z=0, h=0.78, nose=0.42, rot=80, face="happy"),
             dict(id="dad", x=0.8, z=0, h=1.0, nose=DAD_NOSE + 0.6, rot=-80, face="happy", noseup=True)]),
         fx=[dict(kind="hug", at=0.35), dict(kind="hearts", at=0.5)]),
    dict(spk="narr", tts="코가 살짝 부딪히긴 했지만요.",
         cap="코가 살짝 부딪히긴 했지만요",
         shot=dict(set="sunset", cam=dict(on="pair", frame="med", yaw=-75, rise=0.5, push=(1.0, 0.92)), actors=[
             dict(id="me", x=-0.45, z=0, h=0.78, nose=0.42, rot=80, face="laugh", anim="hug"),
             dict(id="dad", x=0.45, z=0, h=1.0, nose=DAD_NOSE + 0.6, rot=-80, face="laugh", anim="hug", noseup=True)]),
         fx=[dict(kind="hearts", at=0.0)]),
]
