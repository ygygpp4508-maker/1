# -*- coding: utf-8 -*-
"""엔진 클립 만들기 (12편): "알바생이라 무시하던 손님들, 사실 이 백화점은 내 생일 선물" (현대 백화점 사이다).

usage: python build_clip.py <engine_root> <voice_dir> [clip_name]
writes <engine>/bounce/clips/<clip>/{plan.json, timings.json, captions.json, subs.json, audio/vo.wav, audio/music.wav}

- 내레이션: tts.py 줄별 wav 를 감정 태그(쉼/음량)로 이어 붙여 TOTAL 초(2분 45초)로 맞춤
- 자막: 엔진 자막은 끄고 subs.json 으로 overlay.py 에서 아래 자막 하나 (3편 스타일 테두리)
- 인물: 직접 만든 ds_ 캐릭터 (머릿결 헤어 + 만화 표정)
- 음악: 10편부터 장면마다 곡을 바꿈 (CC0 곡 6개, 줄 번호에서 1.5초 겹치며 넘어감)
- 말끝: 줄마다 0.35초 여유 + 페이드가 이미 붙은 wav (voice12.py), 뒤를 자르지 않음
"""
import json
import os
import subprocess
import sys

import numpy as np
import soundfile as sf

from story import LINES, TITLE

TOTAL = 165.0
SR = 48000
PAUSE = {"pause": 0.8, "slowly": 0.4, "dark": 0.3, "emotional": 0.35, "softly": 0.25, "tense": 0.2, "amazed": 0.3,
         "ominous": 0.3, "warmly": 0.3, "mysterious": 0.25, "intense": 0.1}
GAIN = {"softly": -1.0, "shouting": 2.0, "intense": 1.0}


def sh(at, on, size="medium", height="chest", az=0, **kw):
    d = dict(at=at, on=on, size=size, height=height, az=az)
    d.update(kw)
    return d


def face(who, f, at="w0"):
    return dict(who=who, do="face", face=f, at=at)


def pose(who, p, at="w0", f=None, keep=False):
    d = dict(who=who, do="pose", pose=p, at=at)
    if f:
        d["face"] = F(who, f)
    if keep:
        d["keep"] = True
    return d


def walk(who, x, y, at="w0"):
    return dict(who=who, do="walk", to=[x, y], at=at)


def run(who, x, y, at="w0"):
    return dict(who=who, do="run", to=[x, y], at=at)


def hold(who, item, at=0, until=None):
    d = dict(who=who, do="hold", item=item, at=at)
    if until is not None:
        d["until"] = until
    return d


def lie(who, x, y, yaw=0.0, at=0, f=None, z=0.0):
    d = dict(who=who, do="lie", x=x, y=y, z=z, yaw=yaw, at=at)
    if f:
        d["face"] = F(who, f)
    return d


def mk(name, x, y, z, w, h):
    """보이지 않는 틀잡이 상자 (prop:<name> 샷)."""
    return dict(name=name, pos=[x, y, z], size=[w, w, h], color="none")


def P(prop, x, y, z=0.0, **kw):
    d = dict(prop=prop, name=kw.pop("name", prop), pos=[x, y, z])
    d.update(kw)
    return d


def B(set_, place, do=(), shots=(), sfx=(), props=(), look=None, fx=(), turkeys=()):
    b = dict(set=set_, place=dict(place), do=list(do), shots=list(shots), sfx=[list(s) for s in sfx],
             fx=[list(f) for f in fx], life=[0, 0], props=list(props))
    if look:
        b["look"] = look
    if turkeys:
        b["turkeys"] = list(turkeys)
    return b


def noc(x, y, pose_="float", scale=1.6, z=2.0, yaw=0, **kw):
    d = dict(id="noc", at=[x, y, yaw], style="nocturn:" + pose_, scale=scale, z=z, hover=0.25)
    d.update(kw)
    return d


def spark(t, x, y, z, n=6, area=1.5, **kw):
    d = dict(pos=[x, y, z], n=n, area=area)
    d.update(kw)
    return ["sparkle", t, d]


# ------------------------------------------------------------------ 동작
BOW = {"torso.pitch": 32, "head.nod": 18, "arms.swing": (6, 6)}
BOW_DEEP = {"torso.pitch": 45, "head.nod": 22, "arms.swing": (4, 4)}
SHAME = {"head.nod": 30, "torso.pitch": 10, "arms.swing": (8, 8)}
THROW = {"rarm.swing": 95, "rarm.raise": 15, "torso.pitch": 4}
SHOO = {"rarm.swing": 60, "rarm.raise": 40, "head.nod": -8}
ARMS = {"arms.swing": (55, 55), "arms.raise": (-38, -38), "head.nod": -10}
POINT_SELF = {"rarm.swing": 70, "rarm.raise": -45, "head.nod": 15}
PHONE_UP = {"rarm.swing": 120, "rarm.raise": -10, "head.nod": -5}
PHONE_PUSH = {"rarm.swing": 95, "rarm.raise": 0, "torso.pitch": 8}
LAUGH = {"arms.swing": (40, 40), "arms.raise": (-25, -25), "torso.pitch": 14, "head.nod": 10}
POINT_LAUGH = {"rarm.swing": 90, "rarm.raise": 0, "larm.swing": 40, "larm.raise": -30, "torso.pitch": 10}
LOOK_UP = {"head.nod": -28}
LOOK_DOWN = {"head.nod": 25}
CHEER = {"arms.swing": (165, 165), "arms.raise": (20, 20), "head.nod": -10}
CLAP = {"arms.swing": (75, 75), "arms.raise": (-35, -35)}
OFFER = {"rarm.swing": 75, "rarm.raise": -10}
GUARD_ARM = {"larm.swing": 60, "larm.raise": -20}

CAST_MAP = {"dh": "ds_dohyun", "dhc": "ds_dohyun_c", "dhn": "ds_dohyun_cn", "sua": "ds_sua", "lady": "ds_lady",
            "son": "ds_son", "mgr": "ds_mgr", "gp": "ds_gp", "sec": "ds_sec"}
for _i in range(4):
    CAST_MAP["g%d" % _i] = "ds_guard%d" % _i
    CAST_MAP["st%d" % _i] = "ds_staff%d" % _i
for _i in range(8):
    CAST_MAP["c%d" % _i] = "ds_shop%d" % _i

# 10편과 같은 만화 표정 (코르소 선택): 표정 이름 -> 얼굴 그림
FACE = {"neutral": "neutral", "smile": "happy", "laugh": "joy", "smug": "smug", "awe": "shock", "shock": "kg_stunned",
        "fear": "kg_fear", "terror": "terror", "scream": "scream", "worried": "worried", "sad": "sad",
        "ashamed": "kg_regret", "determined": "kg_determined", "grit": "kg_grit", "cold": "kg_cold", "wry": "kg_smirk",
        "angry": "angry", "furious": "furious", "cry": "cry", "teary": "teary", "evil": "evil", "proud": "kg_proud",
        "cheer": "kg_cheer", "tearsmile": "kg_tearsmile", "sneer": "kg_sneer"}


def F(who, k):
    return FACE[k]


def fc(who, k, at="w0"):
    return face(who, F(who, k), at)


STORE = "ds_store"
D0 = (0.0, 0.6)                    # 도현 자리 (정문 쪽 -y 를 봄)
LADY = (-0.9, -3.2)
SON = (1.9, -3.6)
MGR = (-3.0, -1.0)
DOOR = (0.0, -13.0)
COUNTER = (8.0, 6.0)
SCREEN = (0.0, 12.85, 6.3)         # 대형 화면 아래 가운데
STAFF = {"st0": (-3.2, -5.5, -90), "st1": (-3.2, -8.5, -90), "st2": (3.2, -5.5, 90), "st3": (3.2, -8.5, 90)}
SHOP = {"c0": (-9.0, -4.0, -60), "c1": (-10.0, 2.0, -100), "c2": (-7.0, 7.0, -140), "c3": (10.0, -5.0, 60),
        "c4": (11.0, 0.5, 95), "c5": (5.0, 9.0, 160), "c6": (-4.0, 9.0, 200), "c7": (9.0, 3.0, 120)}


def staff(face_="smile", bow_at=None, who=STAFF):
    p = {k: [x, y, yw] for k, (x, y, yw) in STAFF.items() if k in who}
    do = [fc(k, face_) for k in p]
    if bow_at is not None:
        do += [pose(k, BOW, bow_at, keep=True) for k in p]
    return p, do


def shoppers(face_="neutral", who=SHOP, facing=None):
    p = {}
    for k, (x, y, yw) in SHOP.items():
        if k in who:
            if facing:
                import math
                yw = math.degrees(math.atan2(-(facing[0] - x), facing[1] - y))
            p[k] = [x, y, yw]
    return p, [fc(k, face_) for k in p]


def M(*dicts):
    out = {}
    for d in dicts:
        out.update(d)
    return out


def dh_at(role="dhc", yaw=180, x=None, y=None):
    return {role: [D0[0] if x is None else x, D0[1] if y is None else y, yaw]}


SP, SD = staff()
CP, CD = shoppers()

BEATS = [
    # 0 카드 색깔이 곧 사람의 등급: 빙글 도는 블랙카드 클로즈업 -> 백화점 1층 전경
    B(STORE, M(CP, SP), look="ds_day", do=CD + SD,
      props=[P("card_floor", 0, -2, 3.0, name="hero", scale=3.0, hide="w3",
               path=[[0, 0, -2, 0, 3.0, 70, 3.0], ["w3", 0, -2, 200, 3.0, 70, 3.0]]),
             mk("hero_f", 0, -2, 1.6, 3.2, 3.0), mk("hall", 0, 0, 0, 26, 12)],
      shots=[sh(0, "prop:hero_f", 0.7, "chest", 0, world_az=True, el=4, move="push", amount=0.2),
             sh("w3", "prop:hall", 1.0, "high", 0, world_az=True, el=24, move="push", amount=0.15)],
      sfx=[["s_chime", 0.2, 0.35], ["whoosh", "w3", 0.3]]),
    # 1 블랙카드 손님이 오면 직원들이 문 앞까지 뛰어나가 허리 숙임: 정장 손님(c7) 입장, 직원 넷이 달려가 숙임
    B(STORE, M({"c7": [0, -12.5, 0]}, {k: [x * 1.4, y + 7, yw] for k, (x, y, yw) in STAFF.items()}), look="ds_day",
      do=[walk("c7", 0, -6.5, "w0"), fc("c7", "smug"), hold("c7", "black_card")] +
         [run(k, x, y, "w2") for k, (x, y, yw) in STAFF.items()] +
         [pose(k, BOW, "w6", keep=True) for k in STAFF] + [fc(k, "smile") for k in STAFF],
      props=[mk("aisle", 0, -9, 0, 14, 9)],
      shots=[sh(0, "prop:aisle", 1.0, "chest", 0, world_az=True, el=10, move="push", amount=0.15)],
      sfx=[["step_tile", "w2", 0.25], ["step_tile", "w3", 0.25]]),
    # 2 나는 1층 알바생 도현: 쇼핑백을 든 도현
    B(STORE, M(dh_at("dh", 0), shoppers(who=("c0", "c3"))[0]), look="ds_day",
      do=[hold("dh", "bag_green"), fc("dh", "smile")] + shoppers(who=("c0", "c3"))[1],
      shots=[sh(0, "dh", "medium", "chest", 20, el=4, move="push", amount=0.15)]),
    # 3 오늘은 내 스무 살 생일: 도현 얼굴 클로즈업, 살짝 웃음
    B(STORE, dh_at("dh", 0), look="ds_day",
      do=[fc("dh", "wry"), pose("dh", {"head.nod": -6}, "w2", keep=True), fc("dh", "smile", "w3")],
      shots=[sh(0, "dh", "close", "chest", -15, el=2, move="push", amount=0.15)],
      fx=[spark("w3", 0, 0.6, 5.6, n=4, area=1.2, color="#ffe08a")]),
    # 4 수아: 생일 축하해, 케이크 먹자
    B(STORE, {"dh": [-1.0, 0.6, -55], "sua": [1.2, 0.6, 55]}, look="ds_day",
      do=[fc("sua", "smile"), dict(who="sua", do="wave", side="r", face="happy", at="w0"), fc("dh", "smile", "w2")],
      shots=[sh(0, "sua", "medium", "chest", 0, el=2), sh("w3", ["sua", "dh"], "medium", "chest", 0, world_az=True, el=4)]),
    # 5 회전문이 돌고 직원들이 일제히 허리를 숙였다
    B(STORE, M({"lady": [-0.7, -13.6, 0], "son": [1.3, -14.0, 0]}, {k: [x, y, yw] for k, (x, y, yw) in STAFF.items()}),
      look="ds_day",
      do=[walk("lady", -0.7, -10.5, "w1"), walk("son", 1.3, -11.0, "w1"), hold("lady", "coffee_cup"), hold("son", "phone"),
          fc("lady", "smug"), fc("son", "smug")] + [pose(k, BOW, "w4", keep=True) for k in STAFF] +
         [fc(k, "worried") for k in STAFF],
      props=[mk("door", 0, -10, 0, 12, 8)],
      shots=[sh(0, "prop:door", 1.0, "chest", 0, world_az=True, el=8, move="push", amount=0.15)],
      sfx=[["door_close", "w0", 0.3]]),
    # 6 블랙카드 VIP 최 사모님과 아들 재민: 아래에서 올려다보는 거들먹 걸음
    B(STORE, M({"lady": [-0.7, -10.5, 0], "son": [1.3, -11.0, 0]}, {k: [x, y, yw] for k, (x, y, yw) in STAFF.items()}),
      look="ds_day",
      do=[walk("lady", LADY[0], LADY[1], "w0"), walk("son", SON[0], SON[1], "w0"), hold("lady", "coffee_cup"),
          hold("son", "phone"), fc("lady", "smug"), fc("son", "smug")] + [pose(k, BOW, 0, keep=True) for k in STAFF],
      shots=[sh(0, "lady", "medium", "ground", 15, el=-10, follow=True), sh("w4", "son", "medium", "ground", -20, el=-8)],
      sfx=[["step_tile", 0.3, 0.3], ["step_tile", 0.9, 0.3], ["step_tile", 1.5, 0.3]]),
    # 7 어머, 길 막고 서 있지 마. 알바 냄새 배잖아.
    B(STORE, M(dh_at("dh"), {"lady": [LADY[0], LADY[1], 10], "son": [SON[0], SON[1], -10]}), look="ds_day",
      do=[hold("lady", "coffee_cup"), hold("son", "phone"), fc("lady", "sneer"), pose("lady", SHOO, "w1"), fc("dh", "worried"),
          fc("son", "laugh", "w5")],
      shots=[sh(0, "lady", "medium", "chest", 10, el=4, move="push", amount=0.1)]),
    # 8 커피를 내 가슴에 그대로 쏟았다: 컵이 기울며 커피 줄기, 맞는 순간 얼룩 있는 셔츠로
    B(STORE, M(dh_at("dh"), dh_at("dhc"), {"lady": [LADY[0], LADY[1] + 1.6, 0], "son": [SON[0], SON[1], -10]}), look="ds_day",
      do=[dict(who="dhc", do="hide", at=0), hold("lady", "coffee_cup", 0, "w2"), fc("lady", "evil"), pose("lady", THROW, "w1"),
          fc("dh", "shock", "w2"), dict(who="dh", do="hide", at="w2+0.25"), dict(who="dhc", do="show", at="w2+0.25"),
          fc("dhc", "shock"), pose("dhc", {"torso.pitch": -10, "arms.swing": (30, 30)}, "w2+0.25")],
      props=[P("coffee_fly", -0.6, -0.4, 3.6, show="w2", hide="w2+0.4",
               path=[["w2", -0.6, -1.0, 0, 3.7, 0, 0.6], ["w2+0.3", -0.2, 0.1, 0, 3.2, 0, 1.1]]),
             P("coffee_cup", -0.3, 0.0, 0.0, yaw=60, show="w2+0.3", path=[["w2+0.3", -0.3, -0.4, 60, 2.5, 80, 1.0],
                                                                         ["w3", -0.5, -0.6, 140, 0.0, 90, 1.0]])],
      shots=[sh(0, ["lady", "dh"], "medium", "chest", -90, el=4)],
      sfx=[["whoosh", "w2", 0.35], ["hit_soft_light", "w2+0.25", 0.6], ["plate", "w3", 0.25]]),
    # 9 네가 부딪혀서 내 코트 버렸잖아
    B(STORE, M(dh_at("dhc"), {"lady": [LADY[0], LADY[1], 10]}), look="ds_day",
      do=[fc("lady", "angry"), pose("lady", POINT_SELF, "w2", keep=True), fc("dhc", "shock")],
      shots=[sh(0, "lady", "close", "chest", 15, el=2), sh("w3", ["lady", "dhc"], "medium", "chest", 70, el=4)]),
    # 10 그 코트엔 커피 한 방울도 묻지 않았다: 깨끗한 코트 클로즈업 -> 얼룩진 도현 셔츠
    B(STORE, M(dh_at("dhc"), {"lady": [LADY[0], LADY[1], 10]}), look="ds_day",
      do=[fc("lady", "smug"), fc("dhc", "ashamed"), pose("dhc", LOOK_DOWN, "w2", keep=True)],
      props=[mk("coat", LADY[0], LADY[1], 2.2, 2.4, 2.6)],
      shots=[sh(0, "prop:coat", 1.0, "chest", 10, world_az=False, el=4, move="push", amount=0.15),
             sh("w3", "dhc", "medium", "chest", 10, el=2)]),
    # 11 엄마, 나 라이브 켰어. 알바 참교육 간다: 휴대폰을 든 재민, 옆에 라이브 화면
    B(STORE, M(dh_at("dhc"), {"son": [SON[0], SON[1], -10], "lady": [LADY[0], LADY[1], 10]}), look="ds_day",
      do=[hold("son", "phone"), pose("son", PHONE_UP, 0, keep=True), fc("son", "laugh"), fc("lady", "smug")],
      props=[P("live_mock", SON[0] + 2.6, SON[1] + 0.4, 1.8, yaw=170, show="w2", scale=0.75)],
      shots=[sh(0, "son", "medium", "chest", -20, el=2, move="push", amount=0.1)],
      sfx=[["ui_toggle", "w2", 0.4]]),
    # 12 재민은 휴대폰을 내 얼굴에 들이밀었다
    B(STORE, M(dh_at("dhc"), {"son": [SON[0], SON[1], -10]}), look="ds_day",
      do=[hold("son", "phone"), walk("son", 0.5, -1.3, "w0"), pose("son", PHONE_PUSH, "w2", keep=True), fc("son", "laugh"),
          fc("dhc", "worried"), pose("dhc", {"head.nod": 8, "torso.pitch": -6}, "w2", keep=True)],
      shots=[sh(0, "dhc", "medium", "chest", 25, el=2, move="push", amount=0.2)],
      sfx=[["step_tile", 0.2, 0.2]]),
    # 13 VIP 앞에선 고개부터 숙이는 박 매니저가 달려왔다
    B(STORE, M(dh_at("dhc"), {"mgr": [COUNTER[0] - 1.5, COUNTER[1] - 1.5, 135], "lady": [LADY[0], LADY[1], 10]}), look="ds_day",
      do=[run("mgr", MGR[0] + 0.8, MGR[1] - 0.6, "w0"), fc("mgr", "worried"), pose("mgr", BOW, "w5", keep=True),
          fc("lady", "smug")],
      shots=[sh(0, "mgr", "medium", "chest", 0, el=4, follow=True)],
      sfx=[["step_tile", 0.3, 0.3], ["step_tile", 0.6, 0.3], ["step_tile", 0.9, 0.3]]),
    # 14 도현 씨, 뭐 해. 당장 무릎 꿇고 사과드려
    B(STORE, M(dh_at("dhc"), {"mgr": [MGR[0], MGR[1], -60], "lady": [LADY[0], LADY[1], 10]}), look="ds_day",
      do=[fc("mgr", "furious"), dict(who="mgr", do="point", xy=list(D0), at="w1"), fc("dhc", "worried")],
      shots=[sh(0, "mgr", "medium", "chest", -10, el=2, move="push", amount=0.15)]),
    # 15 나는 잘못한 게 없었다. 그래도, 고개를 숙였다
    B(STORE, M(dh_at("dhc"), {"lady": [LADY[0], LADY[1], 10], "mgr": [MGR[0], MGR[1], -60]}), look="ds_day",
      do=[fc("dhc", "grit"), fc("dhc", "sad", "w3"), pose("dhc", BOW, "w4", keep=True), fc("lady", "smug"), fc("mgr", "cold")],
      shots=[sh(0, "dhc", "medium", "chest", -70, el=4, move="push", amount=0.1)]),
    # 16 죄송합니다, 손님
    B(STORE, M(dh_at("dhc"), {"lady": [LADY[0], LADY[1], 10]}), look="ds_day",
      do=[pose("dhc", BOW, 0, keep=True), fc("dhc", "sad"), fc("lady", "smug")],
      shots=[sh(0, "dhc", "close", "ground", 20, el=-14)]),
    # 17 죄송하면 다야? 일 년에 얼마를 쓰는데
    B(STORE, M(dh_at("dhc"), {"lady": [LADY[0], LADY[1], 10]}), look="ds_day",
      do=[pose("lady", ARMS, 0, keep=True), fc("lady", "sneer"), pose("dhc", BOW, 0, keep=True), fc("dhc", "sad")],
      shots=[sh(0, "lady", "medium", "ground", -15, el=-12, move="push", amount=0.1)]),
    # 18 블랙카드를 내 발밑에 휙 던졌다
    B(STORE, M(dh_at("dhc"), {"lady": [LADY[0], LADY[1], 10]}), look="ds_day",
      do=[hold("lady", "black_card", 0, "w2"), pose("lady", THROW, "w2"), fc("lady", "evil"), pose("dhc", BOW, 0, keep=True),
          fc("dhc", "shock", "w3")],
      props=[P("card_floor", -0.3, -0.4, 0.0, name="thrown", show="w2",
               path=[["w2", -0.8, -2.2, 0, 3.0, 40, 1.0], ["w3", -0.2, -0.5, 330, 0.02, 0, 1.0]])],
      shots=[sh(0, ["lady", "dhc"], "medium", "ground", -95, el=-4)],
      sfx=[["whoosh", "w2", 0.35], ["ui_drop", "w3", 0.35]]),
    # 19 주워 봐. 이 카드 한 장이면 너 같은 알바 백 명은 산다
    B(STORE, M(dh_at("dhc"), {"lady": [LADY[0], LADY[1], 10]}), look="ds_day",
      do=[pose("lady", ARMS, 0, keep=True), fc("lady", "smug"), pose("dhc", BOW, 0, keep=True), fc("dhc", "sad")],
      props=[P("card_floor", -0.2, -0.5, 0.02, yaw=330), mk("cardlow", -0.4, -1.6, 0, 2.4, 4.0)],
      shots=[sh(0, "lady", "medium", "ground", 0, el=-16, move="push", amount=0.1)]),
    # 20 매장 안 손님들이 키득키득 웃었다
    B(STORE, M(shoppers(facing=D0)[0], dh_at("dhc")), look="ds_day",
      do=[fc(k, "laugh") for k in SHOP] + [pose(k, LAUGH, 0.1 * j, keep=True) for j, k in enumerate(("c0", "c3", "c5", "c6"))] +
         [pose(k, POINT_LAUGH, 0.3, keep=True) for k in ("c1", "c4")] + [pose("dhc", BOW, 0, keep=True), fc("dhc", "ashamed")],
      props=[P("card_floor", -0.2, -0.5, 0.02, yaw=330), mk("all", 0, 2, 0, 24, 14)],
      shots=[sh(0, "prop:all", 1.0, "high", 160, world_az=True, el=30, move="pull", amount=0.15)]),
    # 21 형, 시급 얼마예요? 이 신발 한 짝도 못 사겠네
    B(STORE, M(dh_at("dhc"), {"son": [-1.6, -1.6, -60]}), look="ds_day",
      do=[hold("son", "phone"), fc("son", "laugh"), dict(who="son", do="point", xy=[-13.0, -1.0], at="w3"),
          pose("dhc", BOW, 0, keep=True), fc("dhc", "sad")],
      shots=[sh(0, "son", "medium", "chest", 20, el=2), sh("w3", "son", "wide", "chest", 50, el=6)]),
    # 22 이 알바 당장 잘라요. 안 그러면 이 백화점 끊을 거예요 (매니저는 굽신)
    B(STORE, {"lady": [LADY[0], LADY[1], -60], "mgr": [MGR[0], MGR[1], -110]}, look="ds_day",
      do=[fc("lady", "cold"), pose("lady", ARMS, 0, keep=True), fc("mgr", "worried"), pose("mgr", BOW, "w3", keep=True)],
      shots=[sh(0, "lady", "medium", "chest", -20, el=2), sh("w4", ["lady", "mgr"], "medium", "chest", 30, el=4)]),
    # 23 도현 씨, 오늘부로 해고야. 조끼 벗어
    B(STORE, M(dh_at("dhc"), {"mgr": [MGR[0], MGR[1], -60]}), look="ds_day",
      do=[fc("mgr", "furious"), dict(who="mgr", do="point", xy=list(D0), at="w0"), fc("dhc", "shock", "w2")],
      shots=[sh(0, "mgr", "close", "chest", -15, el=0, move="push", amount=0.15)]),
    # 24 나는 천천히 가슴의 이름표를 뗐다
    B(STORE, M(dh_at("dhc"), dh_at("dhn")), look="ds_day",
      do=[dict(who="dhn", do="hide", at=0), fc("dhc", "sad"), pose("dhc", LOOK_DOWN, 0, keep=True),
          dict(who="dhc", do="hide", at="w2"), dict(who="dhn", do="show", at="w2"), fc("dhn", "sad"),
          hold("dhn", "name_tag", "w2"), pose("dhn", {"rarm.swing": 70, "rarm.raise": -15, "head.nod": 25}, "w2", keep=True)],
      shots=[sh(0, "dhc", "close", "chest", 25, el=-2, move="push", amount=0.15)],
      sfx=[["ui_toggle", "w2", 0.2]]),
    # 25 바로 그때 백화점 전체의 불이 한꺼번에 꺼졌다 (정전)
    B(STORE, M(dh_at("dhn"), {"lady": [LADY[0], LADY[1], 10], "son": [SON[0], SON[1], -10], "mgr": [MGR[0], MGR[1], -60]},
               shoppers(who=("c1", "c3", "c6"), facing=D0)[0]), look="ds_dark",
      do=[hold("dhn", "name_tag"), fc("dhn", "awe")] + [fc(k, "shock") for k in ("lady", "son", "mgr", "c1", "c3", "c6")] +
         [pose(k, LOOK_UP, "w2", keep=True) for k in ("lady", "son", "mgr", "dhn", "c1", "c3", "c6")],
      props=[P("screen_off", *SCREEN), mk("all", 0, -1, 0, 16, 10)],
      shots=[sh(0, "prop:all", 1.0, "high", 0, world_az=True, el=20, move="push", amount=0.1)],
      sfx=[["s_dark", 0.0, 0.7]]),
    # 26 천장 대형 화면: 도현 사장님, 스무 살 생일을 축하합니다
    B(STORE, M(dh_at("dhn"), {"lady": [LADY[0], LADY[1], 180], "son": [SON[0], SON[1], 190], "mgr": [MGR[0], MGR[1], 170]}),
      look="ds_dark",
      do=[hold("dhn", "name_tag"), fc("dhn", "awe")] + [fc(k, "shock") for k in ("lady", "son", "mgr")] +
         [pose(k, LOOK_UP, 0, keep=True) for k in ("lady", "son", "mgr", "dhn")],
      props=[P("screen_off", *SCREEN, hide="w4"), P("screen_birthday", *SCREEN, show="w4"),
             dict(name="scr", pos=[SCREEN[0], SCREEN[1] - 0.3, SCREEN[2]], size=[17, 0.6, 5.6], color="none")],
      shots=[sh(0, "prop:scr", 1.0, "chest", 180, world_az=True, el=-4, move="push", amount=0.1)],
      sfx=[["s_chime", "w4", 0.5], ["s_riser", 0.0, 0.3]],
      fx=[spark("w4", -6, 12.5, 8.5, n=8, area=4, color="#ffe08a"), spark("w5", 6, 12.5, 8.5, n=8, area=4, color="#ffe08a")]),
    # 27 정문으로 검은 정장들이 들어왔다. 맨 앞엔 백발의 노인
    B(STORE, {"gp": [0, -13.5, 0], "sec": [-1.8, -14.2, 0], "g0": [-2.0, -15.5, 0], "g1": [2.0, -15.5, 0], "g2": [-3.4, -16.5, 0],
              "g3": [3.4, -16.5, 0]}, look="ds_dark",
      do=[walk("gp", 0, -6.0, "w0"), walk("sec", -1.8, -6.8, "w0"), walk("g0", -2.0, -8.0, "w0"), walk("g1", 2.0, -8.0, "w0"),
          walk("g2", -3.4, -9.0, "w0"), walk("g3", 3.4, -9.0, "w0"), hold("gp", "cane"), fc("gp", "cold"), fc("sec", "neutral")] +
         [fc(k, "cold") for k in ("g0", "g1", "g2", "g3")],
      props=[P("screen_birthday", *SCREEN)],
      shots=[sh(0, "gp", "wide", "ground", 0, el=-6, follow=True), sh("w4", "gp", "medium", "chest", 10, el=0, follow=True)],
      sfx=[["step_tile", 0.3, 0.35], ["step_tile", 0.8, 0.35], ["step_tile", 1.3, 0.35], ["step_tile", 1.8, 0.35]]),
    # 28 회, 회장님? 회장님이 여긴 어떻게
    B(STORE, {"mgr": [MGR[0], MGR[1], 150]}, look="ds_day",
      do=[fc("mgr", "terror"), dict(who="mgr", do="shock", at=0)],
      shots=[sh(0, "mgr", "close", "chest", 0, el=0, move="push", amount=0.2)]),
    # 29 이 백화점을 세운 그룹 회장님. 우리 할아버지였다 (불이 다시 켜짐)
    B(STORE, M(dh_at("dhn"), {"gp": [0, -2.6, 0], "sec": [-1.8, -3.4, 0], "g0": [-2.4, -5.0, 0], "g1": [2.4, -5.0, 0]}),
      look="ds_day",
      do=[hold("gp", "cane"), fc("gp", "smile", "w3"), hold("dhn", "name_tag"), fc("dhn", "shock"), fc("dhn", "tearsmile", "w4")] +
         [fc(k, "cold") for k in ("g0", "g1")],
      props=[P("screen_birthday", *SCREEN)],
      shots=[sh(0, ["gp", "dhn"], "medium", "chest", 90, world_az=True, el=4), sh("w3", "gp", "close", "chest", 10, el=2)]),
    # 30 약속 기억하지? 맨 아래서 일 년을 버티면 이 백화점을 주겠다고
    B(STORE, M(dh_at("dhn"), {"gp": [0, -2.6, 0], "sec": [-1.8, -3.4, 0]}), look="ds_day",
      do=[hold("gp", "cane"), fc("gp", "wry"), hold("dhn", "name_tag"), fc("dhn", "teary")],
      shots=[sh(0, "gp", "medium", "chest", 20, el=2, move="push", amount=0.1), sh("w4", "dhn", "close", "chest", -15, el=2)]),
    # 31 생일 축하한다, 도현아. 오늘부터 이 백화점은 네 거다 (직원들 박수)
    B(STORE, M(dh_at("dhn"), {"gp": [0, -2.6, 0], "sua": [3.2, 2.2, 150]}, {k: [x, y, yw] for k, (x, y, yw) in STAFF.items()}),
      look="ds_day",
      do=[hold("gp", "cane"), fc("gp", "smile"), hold("dhn", "name_tag"), fc("dhn", "tearsmile"), fc("sua", "awe"),
          pose("sua", CLAP, "w5", keep=True)] + [fc(k, "awe") for k in STAFF] + [pose(k, CLAP, "w5", keep=True) for k in STAFF],
      props=[P("screen_birthday", *SCREEN)],
      shots=[sh(0, "gp", "close", "chest", 0, el=2), sh("w5", "dhn", "medium", "chest", 20, el=4)],
      fx=[spark("w5", 0, 0.6, 5.5, n=10, area=2.5, color="#ffe08a")],
      sfx=[["s_chime", "w5", 0.4]]),
    # 32 사장님, 새 이름표입니다 (비서가 '대표 도현' 이름표를 건넴)
    B(STORE, M(dh_at("dhn"), {"sec": [0.2, -1.4, 0]}), look="ds_day",
      do=[fc("sec", "smile"), dict(who="sec", do="give", to="dhn", item="name_tag_ceo", at="w1"), fc("dhn", "awe", "w2")],
      shots=[sh(0, ["sec", "dhn"], "medium", "chest", -85, el=4, move="push", amount=0.1)],
      sfx=[["s_chime", "w2", 0.3]]),
    # 33 사모님 얼굴이 하얗게 질렸다. 라이브 채팅창은 완전히 뒤집혔다
    B(STORE, {"lady": [LADY[0], LADY[1], 10], "son": [SON[0], SON[1], -10]}, look="ds_day",
      do=[fc("lady", "terror"), dict(who="lady", do="shock", at=0), hold("son", "phone"), pose("son", PHONE_UP, 0, keep=True),
          fc("son", "scream", "w3")],
      props=[P("live_flip", SON[0] + 2.6, SON[1] + 0.4, 1.8, yaw=170, show="w3", scale=0.75)],
      shots=[sh(0, "lady", "close", "chest", 10, el=2, move="push", amount=0.15), sh("w3", "son", "medium", "chest", -25, el=2)],
      sfx=[["ui_glitch", "w3", 0.35]]),
    # 34 사, 사장님. 제가 몰라 뵙고 (깊이 숙임)
    B(STORE, M(dh_at("dhn"), {"lady": [LADY[0], LADY[1], 10]}), look="ds_day",
      do=[fc("lady", "worried"), pose("lady", BOW_DEEP, "w1", keep=True), hold("dhn", "name_tag_ceo"), fc("dhn", "cold")],
      shots=[sh(0, ["lady", "dhn"], "medium", "chest", -100, el=6)]),
    # 35 블랙카드를 주워 사모님께 돌려드렸다
    B(STORE, M(dh_at("dhn"), {"lady": [LADY[0], LADY[1] + 1.0, 10]}), look="ds_day",
      do=[fc("lady", "worried"), fc("dhn", "cold"), pose("dhn", {"torso.pitch": 40, "head.nod": 20, "rarm.swing": 40}, "w1"),
          pose("dhn", {"torso.pitch": 0}, "w3"), dict(who="dhn", do="give", to="lady", item="black_card", at="w4")],
      props=[P("card_floor", -0.2, -0.5, 0.02, yaw=330, hide="w2")],
      shots=[sh(0, "dhn", "medium", "chest", -70, el=8), sh("w4", ["dhn", "lady"], "medium", "chest", -90, el=4)]),
    # 36 최 사모님. 오늘부로 저희 백화점 출입 금지입니다
    B(STORE, M(dh_at("dhn"), {"lady": [LADY[0], LADY[1] + 1.0, 10]}), look="ds_day",
      do=[fc("dhn", "determined"), fc("lady", "terror", "w3"), hold("lady", "black_card")],
      shots=[sh(0, "dhn", "close", "ground", 10, el=-12, move="push", amount=0.15)],
      sfx=[["s_boom", "w3", 0.3]]),
    # 37 계산대 화면에 빨간 글자: VIP 자격 영구 정지 (계산대 옆 결제 화면)
    B(STORE, {"lady": [4.0, 3.4, 195], "son": [8.2, 3.4, 165]}, look="ds_day",
      do=[hold("lady", "black_card"), fc("lady", "shock"), fc("son", "shock"), fc("lady", "terror", "w4")],
      props=[P("kiosk_ok", 6.1, 1.6, 0.0, hide="w3"), P("kiosk_ban", 6.1, 1.6, 0.0, show="w3"),
             dict(name="pos", pos=[6.1, 1.4, 1.0], size=[3.2, 0.6, 2.5], color="none")],
      shots=[sh(0, "prop:pos", 0.35, "chest", 185, world_az=True, el=4, move="push", amount=0.2)],
      sfx=[["ui_error", "w3", 0.5]]),
    # 38 엄마, 우리 카드 다 막혔대
    B(STORE, {"son": [8.2, 3.4, 165], "lady": [4.0, 3.4, 195]}, look="ds_day",
      do=[hold("son", "phone"), pose("son", PHONE_UP, 0, keep=True), fc("son", "scream"), fc("lady", "terror")],
      shots=[sh(0, "son", "medium", "chest", 15, el=2, move="push", amount=0.15)]),
    # 39 경호원들이 두 사람을 정문 밖까지 정중하게 안내했다
    B(STORE, {"lady": [-0.7, -3.0, 180], "son": [0.7, -3.0, 180], "g0": [-2.0, -2.4, 180], "g1": [2.0, -2.4, 180]},
      look="ds_day",
      do=[walk("lady", -0.7, -14.5, "w1"), walk("son", 0.7, -14.5, "w1"), walk("g0", -2.0, -13.0, "w1"),
          walk("g1", 2.0, -13.0, "w1"), fc("lady", "cry"), fc("son", "sad"), fc("g0", "cold"), fc("g1", "cold")],
      props=[P("ban_sign", 3.5, -12.0, 0.8, yaw=0, show="w4")],
      shots=[sh(0, "lady", "wide", "high", 200, el=16, follow=True)]),
    # 40 사, 사장님. 저는 그냥 시키는 대로
    B(STORE, M(dh_at("dhn", 0), {"mgr": [0.0, 3.0, 180]}), look="ds_day",
      do=[fc("mgr", "worried"), pose("mgr", BOW_DEEP, 0, keep=True), hold("dhn", "name_tag_ceo")],
      shots=[sh(0, "mgr", "medium", "chest", 15, el=4, move="push", amount=0.1)]),
    # 41 손님 따라 바뀌는 고개는 이제 필요 없어요
    B(STORE, M(dh_at("dhn", 0), {"mgr": [0.0, 3.0, 180]}), look="ds_day",
      do=[fc("dhn", "cold"), hold("dhn", "name_tag_ceo"), pose("mgr", BOW_DEEP, 0, keep=True), fc("mgr", "worried")],
      shots=[sh(0, "dhn", "close", "chest", 20, el=0, move="push", amount=0.1)]),
    # 42 조끼를 벗은 사람은 박 매니저였다 (어깨 처지고 정문으로 나감)
    B(STORE, {"mgr": [0.0, 4.0, 180]}, look="ds_day",
      do=[walk("mgr", 0.0, -9.0, "w0"), fc("mgr", "ashamed"), pose("mgr", SHAME, 0, keep=True), hold("mgr", "bag_black")],
      shots=[sh(0, "mgr", "medium", "chest", 25, el=6, follow=True)]),
    # 43 그날 밤, 수아와 직원들이 작은 케이크에 초를 켰다
    B(STORE, M(dh_at("dh", 180, 0.0, -1.4), {"sua": [1.9, -2.6, 120], "st0": [-1.9, -2.6, -120], "st1": [-2.6, -4.8, -80],
                                          "st2": [2.6, -4.8, 80]}), look="ds_night",
      do=[fc("dh", "tearsmile"), fc("sua", "smile")] + [fc(k, "smile") for k in ("st0", "st1", "st2")] +
         [pose(k, CLAP, "w5", keep=True) for k in ("sua", "st0", "st1", "st2")],
      props=[P("cake_table", 0.0, -3.6, 0.0), mk("cakef", 0, -3.6, 2.4, 2.2, 1.8)],
      shots=[sh(0, "prop:cakef", 0.8, "chest", 180, world_az=True, el=10, move="push", amount=0.2),
             sh("w3", "dh", "medium", "chest", -10, el=4)],
      sfx=[["s_chime", "w5", 0.3]]),
    # 44 새 규칙: 카드 색깔 말고, 사람을 볼 것 (밤 매장 전경으로 멀어짐)
    B(STORE, M(dh_at("dh", 180, 0.0, -1.4), {"sua": [1.9, -2.6, 120], "st0": [-1.9, -2.6, -120], "st1": [-2.6, -4.8, -80],
                                          "st2": [2.6, -4.8, 80]}), look="ds_night",
      do=[fc("dh", "smile"), fc("sua", "laugh")] + [fc(k, "smile") for k in ("st0", "st1", "st2")] +
         [pose(k, CHEER, "w6", keep=True) for k in ("sua", "st0", "st2")],
      props=[P("cake_table", 0.0, -3.6, 0.0), P("screen_ad", *SCREEN), mk("all", 0, -2, 0, 20, 12)],
      shots=[sh(0, "dh", "medium", "chest", 0, el=4), sh("w4", "prop:all", 1.0, "high", 180, world_az=True, el=16,
                                                         move="pull", amount=0.3)],
      sfx=[["s_chime", "w8", 0.3]]),
]
assert len(BEATS) == len(LINES), (len(BEATS), len(LINES))


TWINS = {"dh", "dhc", "dhn"}


def unblock(b):
    """사람이 사람을 가리는 컷 없애기: 한 사람(또는 무리) 샷의 카메라~대상 사이에 다른 사람이 서 있으면
    가장 적게 돌린 각도(±15..±75도)로 카메라를 옮긴다. 자리(place) 기준."""
    import math
    place = b["place"]
    dist = {"close": 6.5, "medium": 10.0, "wide": 17.0}
    for shot in b["shots"]:
        on = shot["on"]
        names = [on] if isinstance(on, str) else list(on)
        if not names or any(str(n).startswith("prop:") for n in names) or names[0] not in place:
            continue
        pts = [place[n] for n in names if n in place]
        cx = sum(p[0] for p in pts) / len(pts)
        cy = sum(p[1] for p in pts) / len(pts)
        base = shot["az"] + (0 if shot.get("world_az") else place[names[0]][2])
        same = set(names)
        if same & TWINS:
            same |= TWINS
        others = [v for k, v in place.items() if k not in same]
        for d in b["do"]:
            if d.get("do") in ("walk", "run") and d["who"] not in same:
                others.append([d["to"][0], d["to"][1], 0])     # 걸어간 뒤 자리도 확인
        D = dist.get(shot["size"], 10.0) + (2.0 if len(names) > 1 else 0.0)

        def blocked(a):
            ux, uy = -math.sin(math.radians(a)), math.cos(math.radians(a))
            n = 0
            for (x, y, _) in others:
                vx, vy = x - cx, y - cy
                along = vx * ux + vy * uy
                lat = abs(vx * uy - vy * ux)
                if 0.4 < along < D + 1.0 and lat < 2.3:
                    n += 1
            return n
        if not blocked(base):
            continue
        for k in (15, -15, 30, -30, 45, -45, 60, -60, 75, -75):
            if not blocked(base + k):
                shot["az"] += k
                break


# 사람 가림/뒷모습 자동 수정은 fixshots.py 가 실제 카메라(bake)로 검사해 shot_overrides.json 에 저장
_OV = os.path.join(os.path.dirname(os.path.abspath(__file__)), "shot_overrides.json")
if os.path.exists(_OV):
    for _k, _v in json.load(open(_OV)).items():
        _i, _j = map(int, _k.split(":"))
        BEATS[_i]["shots"][_j].update(_v)

MUSIC_DIR = "/mnt/project-files/12편_알바생_무시한_백화점/music/"
# (시작 줄, 파일, 곡 안 시작 초, 음량 dB)  -- 모두 CC0 (출처.md)
MUSIC = [(0, "1_백화점_lounge_jazz.wav", 0.0, -1.0),
         (5, "2_진상손님_comic_pizzicato.wav", 0.0, 0.0),
         (14, "3_모욕_sad_piano_strings.wav", 0.0, 0.0),
         (25, "4_정전_tension_buildup.wav", 0.0, 0.0),
         (33, "5_사이다_triumphant_orchestra.wav", 0.0, 1.0),
         (43, "6_엔딩_hopeful_piano_strings.wav", 10.0, 0.0)]


def fx_voice(x, spk):
    """노크투른: 0.86배로 낮추고 메아리 2번. 놀리는 아이: 1.08배 높임."""
    def rate(y, r):
        n = int(len(y) / r)
        return np.interp(np.linspace(0, len(y) - 1, n), np.arange(len(y)), y).astype(np.float32)
    if spk == "kid":
        return rate(x, 1.08)
    if spk != "noc":
        return x
    y = rate(x, 0.86)
    out = np.zeros(len(y) + int(0.9 * SR), np.float32)
    out[:len(y)] += y
    for d, g in ((0.18, 0.35), (0.4, 0.18)):
        s = int(d * SR)
        out[s:s + len(y)] += y * g
    return out / (np.abs(out).max() + 1e-6) * 0.9


def music_bed(subs, total, out):
    starts = [max(0.0, subs[line]["t0"] - 0.8) if line else 0.0 for (line, _, _, _) in MUSIC] + [total]
    bed = np.zeros(int(total * SR) + SR * 2, np.float32)
    fade = int(1.5 * SR)
    for k, (_, f, off, db) in enumerate(MUSIC):
        seg = starts[k + 1] - starts[k] + 1.5
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(off), "-t", str(seg), "-i", MUSIC_DIR + f, "-f", "f32le",
                              "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
        x = np.frombuffer(raw, np.float32).copy()
        rms = np.sqrt(np.mean(x[: int(min(len(x), 30 * SR))] ** 2)) + 1e-6       # 곡마다 크기를 맞춤
        x = x / rms * 0.08 * 10 ** (db / 20)
        n = int(seg * SR)
        if len(x) < n:                                   # 짧은 곡은 처음부터 다시 (겹쳐서 이음)
            reps = [x]
            while sum(len(r) for r in reps) < n:
                reps.append(x)
            x = np.concatenate(reps)
        x = x[:n]
        if k:
            x[:fade] *= np.linspace(0, 1, fade)
        x[-fade:] *= np.linspace(1, 0, fade)
        s0 = int(starts[k] * SR)
        bed[s0:s0 + len(x)] += x[: len(bed) - s0]
    bed = bed[: int(total * SR)]
    bed = np.clip(bed, -0.98, 0.98)
    bed = bed / (np.abs(bed).max() + 1e-6) * 0.5
    sf.write(out, bed, SR, subtype="PCM_16")


def main():
    eng, vdir = sys.argv[1], sys.argv[2]
    name = sys.argv[3] if len(sys.argv) > 3 else "dept_store"
    clip = os.path.join(eng, "bounce", "clips", name)
    os.makedirs(os.path.join(clip, "audio"), exist_ok=True)
    wavs = []
    for i, L in enumerate(LINES):
        x, sr = sf.read(os.path.join(vdir, "line_%02d.wav" % i), dtype="float32")
        if x.ndim > 1:
            x = x.mean(1)
        if sr != SR:
            n = int(len(x) * SR / sr)
            x = np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.float32)
        x = fx_voice(x, L["spk"])
        g = sum(GAIN.get(t, 0.0) for t in L["tag"].split())
        wavs.append(x * 10 ** (g / 20))
    # 말끝 꼬리(0.35초)는 쉬는 틈으로 넘기고, 타이밍은 원래 줄 길이(slots.json)로 고정 -> 이미 렌더한 화면과 그대로 맞음
    sp = os.path.join(vdir, "slots.json")
    slots = json.load(open(sp)) if os.path.exists(sp) else None
    tl = [len(fx_voice(np.zeros(int(slots[i] * 44100 * SR / 44100), np.float32), L["spk"])) if slots else len(wavs[i])
                        for i, L in enumerate(LINES)]
    speech = sum(tl) / SR
    lead, tail = 0.6, 2.6
    want = [0.3 + sum(PAUSE.get(t, 0.0) for t in LINES[i]["tag"].split()) for i in range(1, len(LINES))]
    scale = (TOTAL - speech - lead - tail) / sum(want)
    gaps = [w * scale for w in want]
    vo = np.zeros(int(TOTAL * SR), np.float32)
    words, times, subs = [], [], []
    t = lead
    for i, (L, w) in enumerate(zip(LINES, wavs)):
        if i:
            t += gaps[i - 1]
        s = int(t * SR)
        vo[s:s + len(w)] += w[: len(vo) - s]
        d = tl[i] / SR
        d -= 0.3                                           # 말끝 여유 0.35초는 자막 길이에서 뺌
        ws = L["tts"].split()
        lens = np.array([len(x) + 1.0 for x in ws])
        edges = np.concatenate([[0], np.cumsum(lens)]) / lens.sum() * d
        for k, x in enumerate(ws):
            words.append(x)
            times.append([round(t + edges[k], 3), round(t + edges[k + 1], 3)])
        subs.append(dict(i=i, t0=round(t, 3), t1=round(t + d, 3), text=L.get("cap", L["tts"]), spk=L["spk"]))
        t += tl[i] / SR
    sf.write(os.path.join(clip, "audio", "vo.wav"), vo, SR, subtype="PCM_16")
    json.dump(dict(words=words, times=times, duration=TOTAL), open(os.path.join(clip, "timings.json"), "w"),
              ensure_ascii=False)
    json.dump(dict(words=[], times=[]), open(os.path.join(clip, "captions.json"), "w"))
    json.dump(dict(title=list(TITLE), subs=subs), open(os.path.join(clip, "subs.json"), "w"), ensure_ascii=False, indent=1)
    beats = [dict(b, text=L["tts"]) for L, b in zip(LINES, BEATS)]
    json.dump(dict(cast=CAST_MAP, beats=beats), open(os.path.join(clip, "plan.json"), "w"), ensure_ascii=False, indent=1)
    story = os.path.join(clip, "story.py")
    open(story, "w").write("import os, sys\nsys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "
                           "\"..\", \"..\", \"tools\"))\nimport plan_story\nFPS, SEGMENTS, frames_of, build = "
                           "plan_story.load(os.path.dirname(os.path.abspath(__file__)))\n")
    music_bed(subs, TOTAL, os.path.join(clip, "audio", "music.wav"))
    print(json.dumps(dict(clip=clip, speech=round(speech, 1), gaps=round(sum(gaps), 1), end=round(t, 1), beats=len(beats),
                          cast=len(CAST_MAP))))


if __name__ == "__main__":
    main()
