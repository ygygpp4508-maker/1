# -*- coding: utf-8 -*-
"""엔진 클립 만들기 (9편): "밤에 이름이 불려도, 절대 대답하면 안 되는 마을" (공포).

usage: python build_clip.py <engine_root> <voice_dir> [clip_name]
writes <engine>/bounce/clips/<clip>/{plan.json, timings.json, captions.json, subs.json, audio/vo.wav, audio/music.wav}

- 내레이션: tts.py 줄별 wav 를 감정 태그(쉼/음량)로 이어 붙여 TOTAL 초(2분 45초)로 맞춤
- 안개 속 목소리(v_*): 메아리 + 먹먹하게(저역 통과) + 살짝 낮춤. 도윤(dy)은 살짝 높임(아이 목소리)
- 자막: 엔진 자막은 끄고 subs.json 으로 overlay.py 에서 아래 자막 하나 (이름 없음)
- 인물: 직접 만든 ng_ 캐릭터 (머릿결 헤어 + 현실감 있는 표정 ng_<사람>_<표정>)
- 음악: 오리지널 라이브러리의 미스터리 곡 한 곡만, 마지막 속삭임 전에는 완전히 빼서 무음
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
PAUSE = {"pause": 0.8, "whispers": 0.5, "slowly": 0.4, "crying": 0.4, "shocked": 0.45, "dark": 0.4,
         "emotional": 0.35, "softly": 0.25, "tense": 0.2, "amazed": 0.3, "ominous": 0.3, "warmly": 0.3}
GAIN = {"whispers": -2.0, "softly": -1.0, "shouting": 2.0, "intense": 1.0}


def sh(at, on, size="medium", height="chest", az=0, **kw):
    d = dict(at=at, on=on, size=size, height=height, az=az)
    d.update(kw)
    return d


def face(who, f, at="w0"):
    return dict(who=who, do="face", face=f, at=at)


def pose(who, p, at="w0", f=None):
    d = dict(who=who, do="pose", pose=p, at=at)
    if f:
        d["face"] = f
    return d


def walk(who, x, y, at="w0"):
    return dict(who=who, do="walk", to=[x, y], at=at)


def lie(who, x, y, z, yaw=0.0, at=0, f=None):
    d = dict(who=who, do="lie", x=x, y=y, z=z, yaw=yaw, at=at)
    if f:
        d["face"] = f
    return d


def mk(name, x, y, z, w, h):
    """보이지 않는 틀잡이 상자 (prop:<name> 샷)."""
    return dict(name=name, pos=[x, y, z], size=[w, w, h], color="none")


def P(prop, x, y, z=0.0, **kw):
    d = dict(prop=prop, name=kw.pop("name", prop), pos=[x, y, z])
    d.update(kw)
    return d


def B(set_, place, do=(), shots=(), sfx=(), props=(), look=None, fx=()):
    b = dict(set=set_, place=dict(place), do=list(do), shots=list(shots), sfx=[list(s) for s in sfx],
             fx=[list(f) for f in fx], life=[0, 0], props=list(props))
    if look:
        b["look"] = look
    if set_ == "ng_home":                      # 방/마루 바닥(FZ) 위에 서 있는 사람은 그만큼 올림 (누운 사람 제외)
        lying = {d["who"] for d in b["do"] if d.get("do") == "lie"}
        ev = {w: FZ for w, p in b["place"].items() if p[1] < 5.6 and abs(p[0]) < 11 and w not in lying}
        if ev:
            b["elev"] = ev
    return b


# ------------------------------------------------------------------ 동작
BOLT = {"rarm.swing": 85, "rarm.raise": 15, "larm.swing": 70, "larm.raise": -10, "head.nod": 8}
BOLT_SHAKE = {"rarm.swing": 80, "rarm.raise": 20, "larm.swing": 75, "larm.raise": -5, "head.nod": 18, "torso.pitch": 6}
DOOR_HANDS = {"arms.swing": (95, 95), "arms.raise": (5, 5), "torso.pitch": 10, "head.nod": 10}
FOREHEAD = {"arms.swing": (85, 85), "arms.raise": (10, 10), "torso.pitch": 22, "head.nod": 22}
SCRATCH = {"arms.swing": (130, 120), "arms.raise": (8, 4), "torso.pitch": 10}
SCRATCH2 = {"arms.swing": (115, 135), "arms.raise": (4, 8), "torso.pitch": 12}
PAT = {"rarm.swing": 120, "rarm.raise": -18, "head.nod": 10}
COVER = {"rarm.swing": 95, "rarm.raise": -30, "larm.swing": 60, "larm.raise": -25, "torso.pitch": 15, "head.nod": 10}
EARS = {"arms.swing": (150, 150), "arms.raise": (-55, -55), "torso.pitch": 20, "head.nod": 25}
HUG = {"arms.swing": (70, 70), "arms.raise": (-35, -35), "torso.pitch": 18, "head.nod": 20}
SHOULDER = {"rarm.swing": 75, "rarm.raise": -15, "head.nod": 12, "torso.pitch": 6}
REACH = {"rarm.swing": 80, "rarm.raise": 5, "head.nod": -5}
LOOK_UP = {"head.nod": -22}
LOOK_DOWN = {"head.nod": 25}
COOK = {"arms.swing": (60, 60), "arms.raise": (-10, -10), "torso.pitch": 15, "head.nod": 20}
SIT_UP = {"torso.pitch": -5}

CAST = {"sy": "ng_sy", "dy": "ng_dy", "mom": "ng_mom", "momw": "ng_mom_wet", "gp": "ng_gp", "fake": "ng_sy",
        "fmom": "ng_mom", "v1": "ng_v1", "v2": "ng_v2", "v3": "ng_v3", "v4": "ng_v4"}

FZ = 1.0                                  # ng_home 방 바닥 높이
BED = {"mom": (-4.2, -0.6), "sy": (0.0, -0.6), "dy": (4.2, -0.6)}
LZ = FZ + 0.45


# 코르소 (12/19): 표정은 너무 현실적 -> 이전 편 만화 표정으로 (헤어는 그대로)
OLD_FACE = {"blank": "blank", "calm_sad": "sad", "creepy": "kg_smirk", "cry": "sob", "eyes_closed_tight": "pain",
            "fear": "kg_fear", "hush": "worried", "listen": "neutral", "longing": "sad", "neutral": "neutral",
            "scream": "scream", "shock": "shock", "sleep": "sleep", "smile": "happy", "teary": "teary",
            "terror": "terror", "whisper": "talk", "worried": "worried"}


def F(who, k):
    if os.environ.get("NG_REAL_FACES") != "1":
        return OLD_FACE[k]
    base = {"sy": "sy", "fake": "sy", "dy": "dy", "mom": "mom", "momw": "mom", "fmom": "mom", "gp": "gp"}.get(who, "vil")
    return "ng_%s_%s" % (base, k)


def fc(who, k, at="w0"):
    return face(who, F(who, k), at)


def beds(who=("mom", "sy", "dy"), faces=None, at=0):
    out = []
    for w in who:
        x, y = BED["mom"] if w == "momw" else BED[w]
        out.append(lie(w, x, y + 0.6, LZ, 180, at, F(w, (faces or {}).get(w, "sleep"))))
    return out


def bplace(who):
    out = {}
    for w in who:
        x, y = BED["mom"] if w == "momw" else BED[w]
        out[w] = [x, y + 0.6, 180]
    return out


VIL = "ng_village"
HOME = "ng_home"
GP_DOOR = (16.4, 4.0)

BEATS = [
    # 0 규칙: 안개 위를 미끄러지는 마을 부감, 종루와 초롱
    B(VIL, {}, props=[mk("town", 0, -6, 0, 40, 14)],
      shots=[sh(0, "prop:town", 0.95, "high", 0, world_az=True, el=24, move="push", amount=0.35)],
      sfx=[["s_drone", 0.0, 0.5]]),
    # 1 대답한 사람은 사라진다: 빈 마루, 반쯤 열린 문, 젖은 발자국이 안개 쪽으로
    B(VIL, {}, look="ng_mist",
      props=[P("gomusin_one", 17.6, 5.6, 0.0, yaw=60), P("footprints", 17.0, 4.0, 0.0, yaw=90), mk("maru", 17.6, 4.6, 0.5, 6, 3)],
      shots=[sh(0, "prop:maru", 0.35, "chest", 60, world_az=True, el=18, move="push", amount=0.2)],
      sfx=[["s_drip", "w2", 0.4]]),
    # 2 자정 종: 종루 앙각, 종 '덩'
    B(VIL, {}, props=[mk("bell", 0, -17, 5.6, 3.4, 4.6)],
      shots=[sh(0, "prop:bell", 0.75, "ground", 0, world_az=True, el=-12, move="push", amount=0.2)],
      sfx=[["s_gong", "w1", 0.9]]),
    # 3 불을 끄고 문을 잠그고 숨을 죽인다: 엄마가 빗장을 걺, 서연과 도윤이 이불로
    B(HOME, {"mom": [2.0, 2.2, 0], "sy": [-1.4, 0.6, 180], "dy": [-3.9, 0.2, 180]}, look="ng_room",
      do=[pose("mom", BOLT, "w1"), fc("mom", "hush"), fc("sy", "worried"), fc("dy", "fear"),
          pose("sy", LOOK_UP, "w4")],
      props=[mk("door", 2.0, 3.0, FZ + 3.0, 3.0, 2.0)],
      shots=[sh(0, "mom", "medium", "chest", 160, el=8), sh("w4", ["sy", "dy"], "medium", "chest", 20, el=10)],
      sfx=[["s_bolt", "w2", 0.7]]),
    # 4 안개 속에서 누군가 이름을 부르기 시작한다: 텅 빈 돌담 골목
    B(VIL, {}, props=[mk("alley", 0, 34, 0, 8, 6)],
      shots=[sh(0, "prop:alley", 0.9, "chest", 180, world_az=True, el=4, move="push", amount=0.3)],
      sfx=[["s_fogwhoosh", 0.2, 0.4]]),
    # 5 영수야... : 골목 끝 안개가 사람 모양으로 일렁이다 흩어짐
    B(VIL, {}, props=[P("fog_ghost", 0, 50, 0, path=[[0, 0, 50, 0, 0, 0, 0.6], ["w1", 0, 49, 0, 0, 0, 1.0],
                                                    ["w3", 0.5, 48, 0, 0, 0, 1.1], [4.5, 1.5, 47, 0, 0, 0, 0.02]]),
                       mk("alley", 0, 46, 0, 8, 6)],
      shots=[sh(0, "prop:alley", 0.8, "chest", 180, world_az=True, el=3, move="push", amount=0.2)]),
    # 6 내 이름은 서연, 한 번도 대답한 적이 없다: 이불 속에서 눈만 뜬 서연, 옆에 엄마와 도윤
    B(HOME, bplace(("mom", "sy", "dy")), look="ng_room",
      do=beds(faces={"sy": "listen"}),
      shots=[sh(0, "sy", "close", "high", 0, el=60, move="push", amount=0.15),
             sh("w8", ["mom", "sy", "dy"], "medium", "high", -90, world_az=True, el=35)]),
    # 7 그날 밤 옆집 할아버지가 대답했다: 문 앞에 선 할아버지
    B(VIL, {"gp": [GP_DOOR[0], GP_DOOR[1], 90]},
      do=[fc("gp", "listen"), pose("gp", LOOK_UP, "w3")],
      shots=[sh(0, "gp", "wide", "chest", -30, el=6, move="push", amount=0.25)]),
    # 8 여보... 나 왔어요... : 마당 안개 속 사람 모양, 할아버지 얼굴
    B(VIL, {"gp": [GP_DOOR[0], GP_DOOR[1], 90]},
      do=[fc("gp", "shock"), fc("gp", "longing", "w2")],
      props=[P("fog_ghost", 8.0, 4.0, 0, path=[[0, 8, 4, 0, 0, 0, 0.9], [3.0, 9, 4, 0, 0, 0, 1.05]])],
      shots=[sh(0, ["gp", "prop:fog_ghost"], "wide", "chest", 0, world_az=True, el=6), sh("w2", "gp", "close", "chest", 10)]),
    # 9 임자? 임자 맞소? (안개 쪽으로 걸어감)
    B(VIL, {"gp": [GP_DOOR[0], GP_DOOR[1], 90]},
      do=[fc("gp", "longing"), walk("gp", 11.5, 4.2, "w1"), pose("gp", REACH, "w1")],
      props=[P("fog_ghost", 9.0, 4.0, 0, scale=1.05)],
      shots=[sh(0, "gp", "medium", "chest", 20, follow=True, el=4)]),
    # 10 안개가 할아버지를 삼켰다
    B(VIL, {"gp": [11.5, 4.2, 90]},
      do=[fc("gp", "terror", "w1"), dict(who="gp", do="hide", at="w3")],
      props=[P("fog_burst", 11.0, 4.2, 0, path=[[0, 11.0, 4.2, 0, 0, 0, 0.25], ["w1", 11.2, 4.2, 0, 0, 0, 0.7],
                                                ["w3", 11.4, 4.2, 0, 0, 0, 1.5]])],
      shots=[sh(0, "gp", "wide", "chest", 40, el=6)],
      sfx=[["s_fogwhoosh", "w0", 0.8]]),
    # 11 다음 날 아침 신발 한 켤레만: 툇마루의 고무신, 멀리서 수군거리는 마을 사람들
    B(VIL, {"v1": [8, 10, -110], "v2": [6.5, 11.5, -120], "v3": [9.5, 12, -100], "v4": [5, 9, -130]}, look="ng_mist",
      do=[fc("v1", "worried"), fc("v2", "fear"), fc("v3", "worried"), fc("v4", "calm_sad")],
      props=[P("gomusin", 17.8, 4.0, 1.1, yaw=90), mk("shoe", 17.8, 4.0, 0.6, 1.6, 1.2)],
      shots=[sh(0, "prop:shoe", 0.55, "chest", 80, world_az=True, el=18, move="push", amount=0.2),
             sh("w4", ["v1", "v2", "v3", "v4"], "wide", "chest", 30, el=6)]),
    # 12 게시판 숫자가 또 하나 늘었다: 6 -> 7 (분필로 긋기)
    B(VIL, {}, look="ng_mist",
      props=[P("chalk_6", -10, -2.25, 3.25, hide="w2"), P("chalk_strike", -10.0, -2.2, 3.2, show="w1", hide="w2"),
             P("chalk_7", -10, -2.25, 3.25, show="w2"), mk("board", -10, -2.4, 0.2, 5.4, 4.6)],
      shots=[sh(0, "prop:board", 0.45, "chest", 0, world_az=True, el=2, move="push", amount=0.1)],
      sfx=[["s_chalk", "w1", 0.5], ["s_chalk", "w2", 0.5]]),
    # 13 누나, 진짜 아는 목소리로 불러? (마당, 겁먹은 도윤)
    B(HOME, {"dy": [-1.2, 7.6, 0], "sy": [1.4, 7.4, 30]}, look="ng_morning",
      do=[fc("dy", "fear"), fc("sy", "worried"), pose("dy", LOOK_UP, 0)],
      shots=[sh(0, "dy", "medium", "chest", 10, el=6)]),
    # 14 무슨 일이 있어도 대답하지 마 (머리를 쓰다듬음)
    B(HOME, {"dy": [-0.6, 7.6, -60], "sy": [1.8, 7.2, 70]}, look="ng_morning",
      do=[fc("dy", "teary"), fc("sy", "hush"), pose("sy", PAT, "w1"), pose("dy", LOOK_UP, 0)],
      shots=[sh(0, "sy", "close", "chest", 15, world_az=True, el=4), sh("w4", ["sy", "dy"], "medium", "chest", 5, world_az=True, el=6)]),
    # 15 밤마다 목소리가 가까워졌다: 같은 골목, 안개 사람이 한 집씩 다가옴 (세 컷)
    B(VIL, {}, props=[P("fog_ghost", 0, 56, 0, path=[[0, 0, 56, 0, 0, 0, 0.9], [1.2, 0, 56, 0, 0, 0, 0.9],
                                                    [1.21, 0, 44, 0, 0, 0, 1.0], [2.4, 0, 44, 0, 0, 0, 1.0],
                                                    [2.41, 0, 32, 0, 0, 0, 1.1], [9, 0, 31, 0, 0, 0, 1.1]]),
                       mk("alley", 0, 40, 0, 8, 6)],
      shots=[sh(0, "prop:alley", 0.9, "chest", 180, world_az=True, el=3)],
      sfx=[["s_heart", 0.2, 0.5]]),
    # 16 처음엔 강 건너에서 (대나무 숲)
    B(VIL, {}, props=[P("fog_ghost", 6, 86, 0, scale=1.2), mk("bamboo", 0, 86, 4, 20, 10)],
      shots=[sh(0, "prop:bamboo", 0.8, "chest", 180, world_az=True, el=4, move="push", amount=0.2)]),
    # 17 그다음엔 우물가에서 (두레박 줄이 혼자 흔들림)
    B(VIL, {}, props=[P("durebak", 13, -9, 1.9, path=[[0, 13, -9, 0, 1.9, 0], [0.6, 13, -9, 0, 1.9, 14], [1.2, 13, -9, 0, 1.9, -12],
                                                    [1.8, 13, -9, 0, 1.9, 10], [2.4, 13, -9, 0, 1.9, -8]]),
                       mk("well", 13, -9, 0, 6, 7)],
      shots=[sh(0, "prop:well", 0.8, "chest", 30, world_az=True, el=8, move="push", amount=0.2)]),
    # 18 엿새째 밤엔 우리 집 돌담 바로 밖에서
    B(HOME, {}, look="ng_night",
      props=[P("fog_ghost", -3, 22.5, 0, scale=1.1), mk("wall", -3, 19.5, 0, 8, 4)],
      shots=[sh(0, "prop:wall", 0.85, "ground", 180, world_az=True, el=4, move="push", amount=0.2)]),
    # 19 도윤아... 누나야. 잠깐 나와 봐. (내 목소리로)
    B(HOME, bplace(("sy", "dy")), look="ng_room",
      do=beds(("sy", "dy"), {"sy": "fear", "dy": "listen"}),
      shots=[sh(0, ["sy", "dy"], "medium", "high", 0, el=55)]),
    # 20 내 목소리였다 (서연 얼굴)
    B(HOME, bplace(("sy",)), look="ng_room",
      do=beds(("sy",), {"sy": "terror"}),
      shots=[sh(0, "sy", "close", "high", 0, el=70, move="push", amount=0.2)],
      sfx=[["s_heart", 0.0, 0.7]]),
    # 21 도윤이가 벌떡 일어나 입을 벌렸다
    B(HOME, {"dy": [3.0, 0.4, -50], "sy": [0.6, -0.6, -40]}, look="ng_room",
      do=[fc("dy", "blank"), fc("dy", "shock", "w3"), fc("sy", "terror"), walk("dy", 3.8, 1.4, "w1")],
      shots=[sh(0, "dy", "medium", "chest", -90, world_az=True, el=4)]),
    # 22 나는 동생 입을 틀어막았다
    B(HOME, {"dy": [3.4, 1.3, -60], "sy": [2.0, -0.1, -60]}, look="ng_room",
      do=[fc("dy", "terror"), fc("sy", "hush"), pose("sy", COVER, "w0"), pose("dy", LOOK_UP, 0)],
      shots=[sh(0, ["sy", "dy"], "medium", "chest", -90, world_az=True, el=4, move="push", amount=0.25)],
      sfx=[["cloth", "w1", 0.5], ["bodyfall", "w2", 0.35]]),
    # 23 ...도윤아? 왜 대답 안 해? (문 바로 앞: 창호지에 비친 그림자)
    B(HOME, {"fake": [0.5, 4.3, 180], "sy": [5.2, -0.6, 0], "dy": [6.2, -0.2, 0]}, look="ng_room",
      do=[fc("sy", "terror"), fc("dy", "terror"), pose("sy", COVER, 0), pose("fake", {"head.nod": 15, "torso.pitch": 8}, 0)],
      props=[mk("door", 0.5, 3.0, -0.5, 5.4, 5.4)],
      shots=[sh(0, "prop:door", 0.75, "chest", 180, world_az=True, el=2, move="push", amount=0.15)],
      sfx=[["step_wood", 0.3, 0.3]]),
    # 24 발소리가 서성이다 새벽닭이 울자 사라졌다 (그림자가 왔다 갔다)
    B(HOME, {"fake": [-3.0, 5.3, -90]}, look="ng_room",
      do=[walk("fake", 2.6, 5.3, 0.2), walk("fake", -2.6, 5.3, "w2"), walk("fake", 1.5, 5.3, "w4"), dict(who="fake", do="hide", at="w6")],
      props=[mk("door", 0, 3.0, -0.5, 14.0, 5.4)],
      shots=[sh(0, "prop:door", 0.5, "chest", 180, world_az=True, el=2)],
      sfx=[["step_wood", 0.3, 0.3], ["step_wood", 1.0, 0.3], ["step_wood", 1.7, 0.3], ["s_rooster", "w6", 0.4]]),
    # 25 일곱째 밤, 엄마는 해가 지고도 돌아오지 않았다 (해 지는 마당, 빈 신발 자리)
    B(HOME, {"sy": [0, 6.8, 0]}, look="ng_dusk",
      do=[fc("sy", "worried"), dict(who="sy", do="look", turn=-20, nod=-5, at="w5")],
      props=[P("gomusin_one", -1.6, 6.4, 0.5)],
      shots=[sh(0, "sy", "wide", "chest", 30, el=8), sh("w5", "sy", "medium", "chest", 20, el=4)]),
    # 26 우물에 물 길으러 간다던 엄마 (엎어진 물동이)
    B(VIL, {}, look="ng_dusk",
      props=[P("jar_tipped", 10.4, -6.4, 0.0, yaw=30), mk("jar", 10.8, -7.0, 0, 3.5, 2.2)],
      shots=[sh(0, "prop:jar", 0.6, "chest", 20, world_az=True, el=18, move="push", amount=0.2)],
      sfx=[["s_drip", "w1", 0.4]]),
    # 27 종이 울렸다, 떨리는 손으로 빗장 (손이 한 번 미끄러짐)
    B(HOME, {"sy": [2.0, 2.2, 0]}, look="ng_room",
      do=[fc("sy", "fear"), pose("sy", BOLT, "w3"), pose("sy", BOLT_SHAKE, "w5"), pose("sy", BOLT, "w6")],
      shots=[sh(0, "sy", "medium", "chest", 125, el=10)],
      sfx=[["s_gong", 0.0, 0.8], ["s_bolt", "w6", 0.7]]),
    # 28 서연아... 엄마야. 문 열어 줘. (문 밖 엄마 그림자)
    B(HOME, {"fmom": [1.2, 4.3, 180], "sy": [1.5, 1.4, 0]}, look="ng_room",
      do=[fc("sy", "teary"), pose("fmom", {"head.nod": 10, "torso.pitch": 10}, 0)],
      props=[mk("door", 1.2, 3.0, -0.5, 5.4, 5.4)],
      shots=[sh(0, ["sy", "prop:door"], "medium", "chest", 172, el=6, move="push", amount=0.15)]),
    # 29 엄마 목소리였다. 숨소리까지 똑같았다 (문에 이마를 댐)
    B(HOME, {"fmom": [1.2, 4.3, 180], "sy": [1.4, 2.25, 0]}, look="ng_room",
      do=[fc("sy", "cry"), pose("sy", FOREHEAD, 0)],
      shots=[sh(0, "sy", "close", "chest", -85, world_az=True, el=2, move="push", amount=0.1)]),
    # 30 서연아, 엄마 다쳤어... 제발... (문을 긁음, 창호지가 흔들림)
    B(HOME, {"fmom": [1.2, 4.9, 180], "sy": [4.8, -0.4, 20]}, look="ng_room",
      do=[pose("fmom", SCRATCH, 0), pose("fmom", SCRATCH2, "w2"), pose("fmom", SCRATCH, "w4"), fc("sy", "cry")],
      props=[mk("door", 1.2, 3.0, -0.5, 5.4, 5.4)],
      shots=[sh(0, "prop:door", 0.7, "chest", 180, world_az=True, el=2)],
      sfx=[["s_door_scratch", "w0", 0.6]]),
    # 31 대답하고 싶었다 (입술이 열렸다 닫힘, 손이 빗장에)
    B(HOME, {"sy": [2.0, 2.2, 0]}, look="ng_room",
      do=[fc("sy", "teary"), fc("sy", "whisper", "w2"), fc("sy", "hush", "w4"), pose("sy", BOLT, "w1")],
      shots=[sh(0, "sy", "close", "chest", -85, world_az=True, el=0, move="push", amount=0.15)],
      sfx=[["s_heart", 0.2, 0.6]]),
    # 32 등 뒤에서 방문이 드르륵 열렸다 (안방 미닫이가 천천히 열림)
    B(HOME, {"sy": [1.6, 1.8, 180]}, look="ng_room",
      do=[fc("sy", "shock", "w4"), dict(who="sy", do="turn", yaw=180, at="w2")],
      props=[P("slide_door", 1.2, -5.0, FZ, path=[[0, 1.2, -5.0, 0, FZ], ["w2", 1.2, -5.0, 0, FZ], ["w6", 3.6, -5.05, 0, FZ]]),
             P("slide_door", -1.2, -5.08, FZ), mk("door2", 0, -5, -0.5, 5.0, 6.0)],
      shots=[sh(0, "prop:door2", 1.1, "chest", 0, world_az=True, el=2, move="push", amount=0.15)],
      sfx=[["s_slide_door", "w3", 0.8]]),
    # 33 서연아, 뭐 해? 엄마 여기 있잖아 (젖은 머리, 맨발로 걸어 나옴)
    B(HOME, {"momw": [0.6, -7.0, 0], "sy": [1.6, 1.8, 180]}, look="ng_room",
      do=[fc("momw", "smile"), walk("momw", 0.8, -6.0, 0.1), walk("momw", 0.8, -5.0, 0.9), walk("momw", 0.8, -4.1, 1.7), walk("momw", 0.8, -3.2, 2.5), fc("sy", "terror")],
      props=[P("slide_door", 3.6, -5.05, FZ), P("slide_door", -1.2, -5.08, FZ), mk("inner", 0.8, -4.6, 0.5, 3.0, 4.0)],
      shots=[sh(0, "momw", 1.0, "chest", 0, el=2)],
      sfx=[["step_wood", 0.4, 0.25], ["step_wood", 1.1, 0.25]]),
    # 34 언제 들어왔는지 아무도 몰랐다 (마루에 젖은 발자국, 안방 쪽에서 시작)
    B(HOME, {"momw": [-2.8, -1.2, -60]}, look="ng_room",
      do=[fc("momw", "smile")],
      props=[P("footprints", 0.7, -6.0, FZ + 0.02), P("slide_door", 3.6, -5.05, FZ), P("slide_door", -1.2, -5.08, FZ),
             mk("prints", 0.7, -3.5, FZ - 1.0, 3.0, 3.0)],
      shots=[sh(0, "prop:prints", 0.85, "high", 0, world_az=True, el=40), sh("w5", "momw", "close", "chest", -70, world_az=True, el=2)],
      sfx=[["s_drip", "w2", 0.4]]),
    # 35 서연아! 그거 엄마 아니야! 문 열어! (밖에서 비명, 문이 쾅쾅)
    B(HOME, {"fmom": [1.0, 4.9, 180], "sy": [4.8, -0.4, -60]}, look="ng_room",
      do=[pose("fmom", DOOR_HANDS, 0), pose("fmom", SCRATCH2, "w2"), pose("fmom", DOOR_HANDS, "w4"), fc("sy", "scream")],
      props=[mk("door", 1.0, 3.0, -0.5, 5.4, 5.4)],
      shots=[sh(0, "prop:door", 0.75, "chest", 180, world_az=True, el=2), sh("w4", "sy", "close", "chest", -90, world_az=True, el=2)],
      sfx=[["s_rattle", "w0", 0.45], ["s_rattle", "w3", 0.3]]),             # 문 흔들림을 줄여 외침이 묻히지 않게
    # 36 들어가자. 밖에 건 대답하면 안 되는 거잖니 (차갑게 젖은 손이 어깨에)
    B(HOME, {"momw": [0.3, -0.7, -45], "sy": [1.7, 1.2, -30]}, look="ng_room",
      do=[fc("momw", "whisper"), pose("momw", SHOULDER, 0), fc("sy", "terror")],
      shots=[sh(0, ["momw", "sy"], "medium", "chest", -90, world_az=True, el=4, move="push", amount=0.2)]),
    # 37 둘 다 엄마였다 (문의 그림자 <-> 집 안 엄마 얼굴, 번갈아)
    B(HOME, {"fmom": [1.0, 4.3, 180], "momw": [-5.0, -1.6, -90]}, look="ng_room",
      do=[fc("momw", "creepy"), pose("fmom", {"head.nod": 10}, 0)],
      props=[mk("door", 1.0, 3.0, -0.5, 5.4, 5.4)],
      shots=[sh(0, "prop:door", 0.7, "chest", 180, world_az=True, el=2), sh("w2", "momw", "close", "chest", -90, world_az=True, el=2),
             sh("w4", "prop:door", 0.6, "chest", 180, world_az=True, el=2), sh("w6", "momw", "close", "chest", -90, world_az=True, el=0)]),
    # 38 나는 아무 데도 대답하지 않았다 (귀를 막고 동생을 끌어안음, 카메라가 천천히 뒤로)
    B(HOME, {"sy": [-0.5, -0.4, 0], "dy": [-0.5, 1.1, 180]}, look="ng_room",
      do=[fc("sy", "eyes_closed_tight"), pose("sy", HUG, 0), fc("dy", "cry"), pose("dy", LOOK_DOWN, 0)],
      shots=[sh(0, ["sy", "dy"], "medium", "chest", -90, world_az=True, el=10, move="pull", amount=0.4)],
      sfx=[["s_drone", 0.0, 0.4]]),
    # 39 새벽닭이 울자 문 밖은 조용해졌다 (아침, 엎어진 물동이와 고무신 한 짝)
    B(HOME, {}, look="ng_morning",
      props=[P("jar_tipped", -2.6, 8.4, 0.0, yaw=150), P("gomusin_one", 1.2, 6.3, 0.5), mk("yard", -0.5, 7.4, 0, 6.0, 2.6)],
      shots=[sh(0, "prop:yard", 0.4, "chest", 0, world_az=True, el=25, move="push", amount=0.2)],
      sfx=[["s_rooster", 0.3, 0.45], ["bird", 2.0, 0.25]]),
    # 40 게시판 숫자가 여덟이 됐다 (7 -> 8)
    B(VIL, {}, look="ng_mist",
      props=[P("chalk_7", -10, -2.25, 3.25, hide="w2"), P("chalk_strike", -10.0, -2.2, 3.2, show="w1", hide="w2"),
             P("chalk_8", -10, -2.25, 3.25, show="w2"), mk("board", -10, -2.4, 0.2, 5.4, 4.6)],
      shots=[sh(0, "prop:board", 0.45, "chest", 0, world_az=True, el=2, move="push", amount=0.1)],
      sfx=[["s_chalk", "w1", 0.5], ["s_chalk", "w2", 0.5]]),
    # 41 엄마는 지금도 아침밥을 짓는다 (부뚜막 앞 뒷모습, 김, 늘 젖은 발밑)
    B(HOME, {"momw": [11.0, 6.0, 180]}, look="ng_morning",
      do=[pose("momw", COOK, 0), fc("momw", "neutral")],
      props=[P("steam", 11.0, 9.0, 3.5), P("jar_tipped", 30, 30, -5.0), P("footprints", 11.3, 2.2, 0.02)],
      shots=[sh(0, "momw", "medium", "chest", 180, el=8), sh("w6", "momw", "wide", "ground", 160, el=2)]),
    # 42 오늘 밤 엄마가 내 옆에 누워 속삭였다 (천천히 고개를 돌림)
    B(HOME, bplace(("momw", "sy")), look="ng_room",
      do=beds(("momw", "sy"), {"momw": "creepy", "sy": "listen"}) + [dict(who="momw", do="look", turn=60, at="w3")],
      shots=[sh(0, ["momw", "sy"], "medium", "high", 0, el=60, move="push", amount=0.3)]),
    # 43 서연아... 그날 밤에, 왜 대답 안 했어? (엄마 얼굴 극 클로즈업, 깜빡이지 않는 눈)
    B(HOME, bplace(("momw",)), look="ng_room",
      do=beds(("momw",), {"momw": "whisper"}),
      shots=[sh(0, "momw", "close", "high", 0, el=75, move="push", amount=0.35)]),
]
assert len(BEATS) == len(LINES), (len(BEATS), len(LINES))


MUSIC_DIR = "/mnt/project-files/2편_눈물이_보석이_되는_세상/music/"
# 코르소 규칙: 배경음악은 라이브러리에서 영상 테마에 가장 맞는 한 곡만 -> 공포/미스터리: 5_미스터리_mystery
MUSIC = [(None, "5_미스터리_mystery.mp3", 0.0)] * 5
MUSIC_AT_LINE = None
SILENT_FROM_LINE = 42           # 마지막 속삭임 장면부터 음악을 완전히 뺌


def fx_voice(x, spk):
    """안개 속 목소리: 살짝 낮추고(0.94배) 먹먹하게 + 메아리 3번. 도윤: 1.1배 높임. 할아버지: 0.96배."""
    def rate(y, r):
        n = int(len(y) / r)
        return np.interp(np.linspace(0, len(y) - 1, n), np.arange(len(y)), y).astype(np.float32)
    if spk in ("narr", "sy", "v_sy"):                 # 코르소 요청: 더 여성스러운 내레이션 (음높이+음색 8% 올림, 빠르기 그대로)
        raw = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                              "-af", "rubberband=pitch=1.08:formant=shifted:pitchq=quality", "-f", "f32le", "-"],
                             input=x.astype(np.float32).tobytes(), capture_output=True, check=True).stdout
        x = np.frombuffer(raw, np.float32).copy()
        if spk != "v_sy":
            return x
    if spk == "dy":
        return rate(x, 1.1)
    if spk == "gp":
        return rate(x, 0.96)
    if not spk.startswith("v_"):
        return x
    y = rate(x, 0.94)
    k = 9
    y = np.convolve(y, np.ones(k) / k, "same").astype(np.float32)          # 먹먹하게
    out = np.zeros(len(y) + int(1.6 * SR), np.float32)
    out[:len(y)] += y
    for d, g in ((0.23, 0.45), (0.47, 0.28), (0.78, 0.15)):
        s = int(d * SR)
        out[s:s + len(y)] += y * g
    return out / (np.abs(out).max() + 1e-6) * 0.85


def music_bed(subs, total, out):
    starts = [k * 38.5 for k in range(len(MUSIC))] + [total]
    xs = []
    for k, (_, f, off) in enumerate(MUSIC):
        seg = starts[k + 1] - starts[k] + 1.5
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(off), "-t", str(seg), "-i", MUSIC_DIR + f, "-f", "f32le",
                              "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
        x = np.frombuffer(raw, np.float32).copy()
        n = int(seg * SR)
        if len(x) < n:
            x = np.concatenate([x, np.zeros(n - len(x), np.float32)])
        xs.append((int(starts[k] * SR), x))
    bed = np.zeros(int(total * SR) + SR * 2, np.float32)
    fade = int(1.5 * SR)
    for k, (s0, x) in enumerate(xs):
        x = x.copy()
        if k:
            x[:fade] *= np.linspace(0, 1, fade)
        if k < len(xs) - 1:
            x[-fade:] *= np.linspace(1, 0, fade)
        bed[s0:s0 + len(x)] += x[: len(bed) - s0]
    bed = bed[: int(total * SR)]
    if SILENT_FROM_LINE is not None:                     # 마지막 속삭임 1초 전부터 무음
        cut = int((subs[SILENT_FROM_LINE]["t0"] - 1.0) * SR)
        f2 = int(2.0 * SR)
        bed[max(0, cut - f2):cut] *= np.linspace(1, 0, min(cut, f2))
        bed[cut:] = 0
    bed = bed / (np.abs(bed).max() + 1e-6) * 0.5
    sf.write(out, bed, SR, subtype="PCM_16")


def main():
    eng, vdir = sys.argv[1], sys.argv[2]
    name = sys.argv[3] if len(sys.argv) > 3 else "answer_night"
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
        f = min(len(x), int(0.06 * SR))                   # 끝 꼬리는 자르지 않고 부드럽게만 줄임
        x = x.copy(); x[-f:] *= np.linspace(1.0, 0.0, f)
        wavs.append(x * 10 ** (g / 20))
    speech = sum(len(w) / SR - (1.3 if L["spk"].startswith("v_") else 0.0) for w, L in zip(wavs, LINES))   # 메아리 꼬리는 다음 줄과 겹침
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
        d = len(w) / SR
        if L["spk"].startswith("v_"):
            d -= 1.6                                       # 메아리 꼬리는 자막 길이에서 뺌
        ws = L["tts"].split()
        lens = np.array([len(x) + 1.0 for x in ws])
        edges = np.concatenate([[0], np.cumsum(lens)]) / lens.sum() * d
        for k, x in enumerate(ws):
            words.append(x)
            times.append([round(t + edges[k], 3), round(t + edges[k + 1], 3)])
        subs.append(dict(i=i, t0=round(t, 3), t1=round(t + d, 3), text=L.get("cap", L["tts"]), spk=L["spk"]))
        t += len(w) / SR if not L["spk"].startswith("v_") else d + 0.3
    sf.write(os.path.join(clip, "audio", "vo.wav"), vo, SR, subtype="PCM_16")
    json.dump(dict(words=words, times=times, duration=TOTAL), open(os.path.join(clip, "timings.json"), "w"),
              ensure_ascii=False)
    json.dump(dict(words=[], times=[]), open(os.path.join(clip, "captions.json"), "w"))
    json.dump(dict(title=list(TITLE), subs=subs), open(os.path.join(clip, "subs.json"), "w"), ensure_ascii=False, indent=1)
    beats = [dict(b, text=L["tts"]) for L, b in zip(LINES, BEATS)]
    json.dump(dict(cast=CAST, beats=beats), open(os.path.join(clip, "plan.json"), "w"), ensure_ascii=False, indent=1)
    story = os.path.join(clip, "story.py")
    open(story, "w").write("import os, sys\nsys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "
                           "\"..\", \"..\", \"tools\"))\nimport plan_story\nFPS, SEGMENTS, frames_of, build = "
                           "plan_story.load(os.path.dirname(os.path.abspath(__file__)))\n")
    music_bed(subs, TOTAL, os.path.join(clip, "audio", "music.wav"))
    print(json.dumps(dict(clip=clip, speech=round(speech, 1), gaps=round(sum(gaps), 1), end=round(t, 1), beats=len(beats),
                          cast=len(CAST))))


if __name__ == "__main__":
    main()
