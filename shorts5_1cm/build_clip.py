# -*- coding: utf-8 -*-
"""엔진 클립 만들기: 5편 "태어날 때 초능력을 받는 마을, 내 능력은 1cm 뜨기였다" (1~4편과 같은 엔진·모델링).

usage: python build_clip.py <engine_root> <voice_dir> [clip_name]
writes <engine>/bounce/clips/<clip>/{plan.json, timings.json, captions.json, subs.json, sfx.json, story.py, audio/vo.wav}

- 목소리: Supertonic(상업 이용 가능) 줄별 wav 를 승인된 타이밍(timeline_v1.json, 총 165초)대로 배치
- 자막은 엔진 자막을 끄고 subs.json 으로 overlay 에서 (테두리 얇게, 2배 해상도로 그린 뒤 축소)
- 인물: ilcm_cast.py (직접 만든 c1_ 캐릭터), 소품: ilcm_props.py, 세트: ilcm_town / ilcm_field (+ 기존 교실/복도/병원/방)
- 효과음: sfx.json (절대 초) -> mix.py 에서 직접 합성한 il_*/s_* 효과음으로 믹스
"""
import json
import os
import sys

import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from story import LINES, TITLE  # noqa: E402

TOTAL = 165.0
SR = 48000

CAST = {"hajun": "c1_hajun", "kid": "c1_hajun_kid", "kid2": "c1_hajun_kid", "ryujin": "c1_ryujin", "somi": "c1_somi",
        "mom": "c1_mom", "doctor": "c1_doctor", "nurse": "c1_nurse", "coach": "c1_coach", "fireboy": "c1_fireboy",
        "zapgirl": "c1_zapgirl", "windkid": "c1_windkid"}
POOL = ["c1_st%02d" % i for i in range(12)]
FLOAT = -0.3          # 하준의 '1cm' (발밑 틈이 보이도록 0.3 스터드, 흔들림 없음)


def sh(at, on, size="medium", height="chest", az=0, **kw):
    d = dict(at=at, on=on, size=size, height=height, az=az)
    d.update(kw)
    return d


def face(who, f, at=0):
    return dict(who=who, do="face", face=f, at=at)


def pose(who, p, at=0, f=None, **kw):
    d = dict(who=who, do="pose", pose=p, at=at)
    if f:
        d["face"] = f
    d.update(kw)
    return d


def hold(who, item, at=0, until=None, arm=None):
    d = dict(who=who, do="hold", item=item, at=at)
    if arm:
        d["arm"] = arm
    if until:
        d["until"] = until
    return d


def do(who, verb, at=0, **kw):
    d = dict(who=who, do=verb, at=at)
    d.update(kw)
    return d


_ncrowd = [0]


def crowd(pts, pool=POOL, faces=("kg_cheer",), poses=(None,), at=0, seed=0):
    """pts: [(x, y, yaw[, raise])] -> (place, do). raise: 발을 그만큼 띄움 (응원석 계단, 공중 부양)."""
    place, dd = {}, []
    for i, p in enumerate(pts):
        _ncrowd[0] += 1
        r = "x%03d" % _ncrowd[0]
        CAST[r] = pool[(i + seed) % len(pool)]
        place[r] = [p[0], p[1], p[2]] + ([-p[3]] if len(p) > 3 and p[3] else [])
        f = faces[(i + seed) % len(faces)]
        if f:
            dd.append(face(r, f, at))
        q = poses[(i + seed) % len(poses)]
        if q:
            dd.append(pose(r, q, at, keep=True))
    return place, dd


def cam(at, tx, ty, tz, dist, az, el, fov=50, to=None, dur=2.5, shake=None, punch=None, ease="smooth"):
    d = dict(at=at, cam=dict(tx=tx, ty=ty, tz=tz, dist=dist, az=az, el=el, fov=fov))
    if to:
        d["to"] = to
        d["dur"] = dur
        d["ease"] = ease
    if shake:
        d["shake"] = shake
    if punch:
        d["punch"] = punch
    return d


def P(name, prop, x, y, z=0.0, yaw=0, scale=1.0, show=None, hide=None, path=None):
    d = dict(prop=prop, name=name, pos=[x, y, z], yaw=yaw, scale=scale)
    if show is not None:
        d["show"] = show
    if hide is not None:
        d["hide"] = hide
    if path:
        d["path"] = path
    return d


def B(set_, place, do=(), shots=(), sfx=(), fx=(), props=(), look=None, extra=None, **kw):
    pl, dd = dict(place), list(do)
    for (p_, d_) in (extra or []):
        pl.update(p_)
        dd += d_
    b = dict(set=set_, place=pl, do=dd, shots=list(shots), sfx=[list(s) for s in sfx], fx=[list(f) for f in fx],
             life=[0, 0], props=list(props))
    if look:
        b["look"] = look
    b.update(kw)
    return b


# ------------------------------------------------------------------ 동작
POINT_UP = {"rarm.swing": 165, "rarm.raise": -12, "head.nod": -20}
REACH = {"rarm.swing": 70, "rarm.raise": 10, "torso.pitch": 10, "head.nod": 14}
PALM_UP = {"rarm.swing": 80, "rarm.twist": -60, "head.nod": 16}
PALM_DOWN = {"rarm.swing": 95, "rarm.raise": 5, "rarm.twist": 30, "head.nod": 6}
SHRUG = "shrug"
FLAIL = {"arms.swing": (150, 120), "arms.raise": (-40, -30), "lleg.swing": 30, "rleg.swing": -25}
CHEER = "both_arms_up"
LEAN = {"torso.pitch": -6, "head.tilt": 10, "arms.raise": (10, 10)}
CROUCH_HEAD = "hands_on_head"
CUP_ARM = {"rarm.swing": 85, "rarm.raise": 4, "head.nod": 8}          # 오른손으로 컵을 앞으로 들고 있음
HEAD_CUP = {"rarm.swing": 85, "rarm.raise": 4, "larm.swing": 170, "larm.raise": 12, "head.nod": -6}   # 왼손은 머리, 오른손은 컵

# ------------------------------------------------------------------ 운동장 공통
SOMI_ST = (9.75, -34.4)


def field_fix(roof_path=None, roof_hide=None):
    """응원석 지붕(왼쪽 고정 + 오른쪽 무너지는 판) + 지붕 위 현수막."""
    return [P("roofL", "stand_roof", -4.75, -35.6, 10.6),
            P("roofR", "roof_panel", 9.75, -39.1, 10.6, path=roof_path, hide=roof_hide),
            P("banner", "field_banner_top", 0, -33.2, 5.6)]


def stand_pts(tiers=(0, 1, 2), xs=(-12, -9, -6, -3, 0, 3, 6, 12), lift=0.0):
    out = []
    for j in tiers:
        for k, x in enumerate(xs):
            out.append((x + (0.6 if (j + k) % 2 else 0.0), -37.0 - 2.4 * j + 0.6, 0, 0.5 + j * 1.0 + lift))
    return out


FLOOR_CROWD = [(-16, -31, 0), (-13, -30.5, 10), (-20, -30, 20), (16, -30, -20), (19, -31, -10), (22, -30.5, -20)]

# ------------------------------------------------------------------ 46 비트 (대본 줄과 1:1)
BEATS = [
    # 0 우리 동네 아이들은, 태어나는 순간 초능력을 하나씩 받는다: 아침 아파트 단지 와이드, 창문에서 빛이 퐁
    B("ilcm_town", {},
      extra=[crowd([(-8, 2, 0), (-5, 1.5, 20), (6, 2.5, -10), (9, 1.6, 200)], faces=("happy", "joy", "grin"),
                   poses=(None, "wave"))],
      shots=[cam(0, 0, -40, 14, 78, 0, 10, 50, to=dict(dist=52, tz=12), dur=4.0)],
      fx=[["sparkle", "w3", {"pos": [0, -54, 22], "n": 4, "area": 3.0, "size": 2.0}],
          ["sparkle", "w6", {"pos": [-45, -54, 15], "n": 3, "area": 2.0, "size": 1.6}]],
      sfx=[["il_chime", "w3", 0.5], ["il_pop", "w6", 0.4]], look="ilcm_day"),
    # 1 불을 뿜는 아이, 번개를 쏘는 아이, 바람을 부르는 아이: 붕어빵 불 소년 / 가로등 번개 소녀 / 빨래 바람 아이
    B("ilcm_town", {"fireboy": [-14, -1.6, 0], "zapgirl": [-2.2, 0.2, 30], "windkid": [26, 1.6, -10]},
      do=[pose("fireboy", REACH, 0, "kg_proud"), face("zapgirl", "grin"), pose("zapgirl", POINT_UP, "w3", keep=True),
          pose("windkid", "both_arms_up", "w6", "joy", keep=True)],
      props=[P("stall", "bungeo_stall", -14, 0.6, 0), P("fire", "fire_puff", -14, -0.3, 1.6, show="w0+0.3", hide="w3"),
             P("bolt", "bolt_side", -3.6, -0.8, 7.0, yaw=70, show="w4", hide="w5+0.3"),
             P("line", "clothesline", 26, -1.6, 0), P("leaf", "leaf_swirl", 26, 1.0, 0, scale=0.6, show="w6+0.3")],
      shots=[sh(0, "fireboy", "medium", "chest", 15), cam("w3", -3.0, -0.5, 5.0, 11, 20, 6, 50),
             sh("w6", "windkid", "medium", "chest", -15)],
      fx=[["sparkle", "w4", {"pos": [-4, -1.6, 8.2], "n": 3, "area": 1.0}]],
      sfx=[["il_whoosh", 0.2, 0.4], ["il_zap", "w4", 0.7], ["il_whoosh", "w6+0.2", 0.6]], look="ilcm_day"),
    # 2 내가 태어나던 날, 의사 선생님은 한참을 기다렸다: 신생아 바구니 앞 의사·간호사·엄마, 벽시계
    B("doctor_office", {"doctor": [-3.0, -0.6, -80], "nurse": [3.0, -0.6, 80], "mom": [0.5, -5.4, 0]},
      do=[face("doctor", "kg_worry"), face("nurse", "worried"), face("mom", "kg_worry")],
      props=[P("cart", "basket_cart", 0, -0.6, 0), P("basket", "baby_basket", 0, -0.6, 1.15),
             P("clock", "wall_clock", -3.75, -10.45, 6.4)],
      shots=[cam(0, 0, -1.5, 3.2, 15, 0, 8, 50), cam("w5", -3.75, -10.45, 7.2, 6, 0, 0, 45, to=dict(dist=4.5))],
      sfx=[["il_pop", "w5", 0.2], ["il_pop", "w5+0.5", 0.2], ["il_pop", "w5+1.0", 0.2], ["il_pop", "w5+1.5", 0.2]],
      look="hall"),
    # 3 그리고 마침내, 내 몸이 바닥에서… 딱 1cm 떠올랐다: 바구니 아기가 살짝 뜸, 자로 재기
    B("doctor_office", {"doctor": [-2.6, -0.6, -80], "nurse": [3.0, -0.6, 80], "mom": [0.5, -5.4, 0]},
      do=[hold("doctor", "ruler", "w4"), pose("doctor", REACH, "w4"), face("doctor", "shock", "w8"),
          face("nurse", "shock", "w8"), face("mom", "kg_stunned", "w8")],
      props=[P("cart", "basket_cart", 0, -0.6, 0),
             P("basket", "basket_shell", 0, -0.6, 1.15),
             P("baby", "baby_swaddle", 0, -0.6, 1.15, path=[[0, 0, -0.6, 0, 1.15], ["w7", 0, -0.6, 0, 1.15], ["w8", 0, -0.6, 0, 1.45]]),
             P("clock", "wall_clock", -3.75, -10.45, 6.4)],
      shots=[cam(0, 0, -0.6, 1.8, 9, 0, 30, 45, to=dict(dist=7)), cam("w6", 0, -0.6, 1.6, 4.2, 25, 12, 45, to=dict(dist=3.2))],
      fx=[["sparkle", "w8", {"pos": [0, -0.6, 2.2], "n": 3, "area": 0.8}]],
      sfx=[["il_chime", "w8", 0.6]], look="hall"),
    # 4 그게 전부였다: 다들 멀뚱
    B("doctor_office", {"doctor": [-2.6, -0.6, -40], "nurse": [3.0, -0.6, 40], "mom": [0.5, -5.4, 0]},
      do=[face("doctor", "blank"), face("nurse", "blank"), face("mom", "blank")],
      props=[P("cart", "basket_cart", 0, -0.6, 0), P("basket", "basket_shell", 0, -0.6, 1.15),
             P("baby", "baby_swaddle", 0, -0.6, 1.45)],
      shots=[cam(0, 0, -1.5, 3.2, 14, 0, 8, 50)],
      sfx=[["il_hum", 0.0, 0.25]], look="hall"),
    # 5 그날부터 내 별명은, '1센티'가 됐다: 유치원 이름표 -> 초등 -> 고등학교 사물함 (같은 구도로 키가 큼)
    B("school_hall", {"kid": [-30, -5.2, 0], "kid2": [0, -5.2, 0], "hajun": [30, -5.2, 0, FLOAT]},
      do=[face("kid", "sad"), face("kid2", "worried"), face("hajun", "sad")],
      props=[P("t1", "name_tag_kinder", -30, -8.6, 5.0), P("t2", "name_tag_grade", 0, -8.6, 5.0),
             P("t3", "name_tag_locker", 30, -8.6, 5.0)],
      shots=[sh(0, "kid", "medium", "chest", 0), sh("w2", "kid2", "medium", "chest", 0),
             sh("w3+0.3", "hajun", "medium", "chest", 0)],
      sfx=[["il_whoosh", "w2", 0.3], ["il_whoosh", "w3+0.3", 0.3]], look="hall"),
    # 6 능력 학교 랭킹표 맨 아래에는, 늘 내 이름이 있었다: 전광판 위 -> 아래 스크롤, 맨 아래 312위 하준
    B("school_hall", {"hajun": [4.4, -3.0, 200, FLOAT]},
      do=[face("hajun", "sad")],
      extra=[crowd([(-4.6, -2.8, 160), (-5.8, -0.8, 170), (6.0, -0.6, 190)], faces=("neutral", "sus"))],
      props=[P("rank", "rank_board", 0, -7.0, 0)],
      shots=[cam(0, 0, -6.8, 7.0, 12, 0, 0, 40, to=dict(tz=1.8), dur=3.0)],
      sfx=[["il_whoosh", 0.3, 0.25]], look="hall"),
    # 7 그리고 맨 위에는, 번개 능력자 류진이 있었다: 반대로 쭉 위로 -> 1위 류진 금색, 스파크
    B("school_hall", {"ryujin": [-3.8, -2.6, 15], "hajun": [4.4, -3.0, 200, FLOAT]},
      do=[pose("ryujin", "arms_crossed", 0, "kg_smirk", keep=True)],
      props=[P("rank", "rank_board", 0, -7.0, 0), P("spk", "hair_sparks", -3.8, -2.6, 5.2, scale=0.7, show="w3")],
      shots=[cam(0, 0, -6.8, 1.8, 12, 0, 0, 40, to=dict(tz=7.0), dur=2.0), sh("w4", "ryujin", "medium", "chest", 25, move="push")],
      fx=[["sparkle", "w3", {"pos": [0, -6.6, 7.6], "n": 4, "area": 2.0}]],
      sfx=[["il_zap", "w3", 0.6]], look="hall"),
    # 8 야, 1센티. 오늘도 떠다니냐? 신발 닳을까 봐?: 교실, 책상에 기댄 류진이 손끝 번개 공
    B("classroom", {"ryujin": [-4.0, -1.0, 35], "hajun": [3.5, 2.0, 220, FLOAT]},
      do=[hold("ryujin", "spark_ball", 0), pose("ryujin", {"rarm.swing": 70, "rarm.raise": 8, "head.tilt": 10}, 0, "kg_smirk", keep=True),
          face("hajun", "sad")],
      extra=[crowd([(-11, -4.5, 0), (-6.5, -4.5, 10), (6.5, -4.5, -10), (11, -4.5, 0)], faces=("grin", "sus", "smug"))],
      shots=[sh(0, "ryujin", "medium", "chest", 25, move="push"), sh("w4", "hajun", "medium", "chest", -20)],
      sfx=[["il_zap", 0.2, 0.35]], look="hall"),
    # 9 하하하하!: 반 전체 웃음 (빠른 컷 2)
    B("classroom", {"ryujin": [-4.0, -1.0, 35], "hajun": [3.5, 2.0, 220, FLOAT]},
      do=[face("ryujin", "joy"), face("hajun", "sad")],
      extra=[crowd([(-3.2, -3.0, 10), (-1.0, -3.6, 0), (1.2, -3.3, -5), (3.4, -3.0, -10), (-2.2, -6.0, 0), (2.2, -6.0, 0)],
                   faces=("joy", "grin", "joy"), poses=("hips", None, "point"))],
      shots=[cam(0, 0, -5.5, 3.2, 17, 0, 6, 55), sh(0.7, "ryujin", "close", "chest", 20)],
      sfx=[], look="hall"),
    # 10 류진은 매일 내 운동화를 번개로 태웠다: 신발장, 손가락 튕기자 운동화 밑창 연기
    B("school_hall", {"ryujin": [-3.0, -4.4, -60]},
      do=[pose("ryujin", "point", "w3", "kg_smirk")],
      props=[P("cubby", "shoe_cubby", 2.5, -8.2, 0), P("shoes", "shoes_smoke", 2.0, -5.2, 0, show="w4+0.2")],
      shots=[sh(0, "ryujin", "medium", "chest", 30), cam("w4", 2.0, -5.2, 0.8, 4.5, 10, 18, 45, to=dict(dist=3.6))],
      fx=[["sparkle", "w4", {"pos": [2.0, -5.2, 0.5], "n": 3, "area": 0.6}]],
      sfx=[["il_zap", "w4", 0.7]], look="hall"),
    # 11 나는 그냥 웃었다. 1cm로는, 아무것도 할 수 없었으니까: 비 오는 하교길, 혼자 걷는 뒷모습
    B("ilcm_town", {"hajun": [8, 1.6, 90, FLOAT]},
      do=[face("hajun", "teary"), do("hajun", "walk", 0.2, to=[-6, 1.6])],
      props=[P("rain", "rain_sheet", 0, 6, 0, path=[[0, 0, 6, 0, 6], [5.0, 0, 6, 0, -8]])],
      shots=[cam(0, 7, 1.6, 3.0, 9, -90, 8, 50, to=dict(tx=-4), dur=4.2)],
      sfx=[["il_rain", 0.0, 0.5]], look="ilcm_rain"),
    # 12 내 편은 딱 한 명, 옆집 사는 소미뿐이었다: 버스 정류장, 소미가 노란 우산을 씌워줌
    B("ilcm_town", {"somi": [-1.1, -1.7, 180], "hajun": [1.0, -1.7, 180, FLOAT]},
      do=[hold("somi", "umbrella_open", 0), face("somi", "happy"), face("hajun", "kg_stunned", "w5")],
      props=[P("stop", "bus_shelter", 0, 0.6, 0, yaw=180), P("rain", "rain_sheet", 0, -6, 0, path=[[0, 0, -6, 0, 6], [4.0, 0, -6, 0, -8]])],
      shots=[cam(0, 0, -1.7, 3.0, 13, 180, 6, 50), sh("w5", "somi", "close", "chest", 20, move="push")],
      sfx=[["il_rain", 0.0, 0.45]], look="ilcm_rain"),
    # 13 1cm 떠 있으면 비 와도 신발 안 젖잖아. 완전 부러운데?: 소미 클로즈업 + 물웅덩이 위 1cm 뜬 발
    B("ilcm_town", {"somi": [-1.1, -1.7, 160], "hajun": [1.0, -1.7, 200, FLOAT]},
      do=[hold("somi", "umbrella_open", 0), face("somi", "kg_wink"), face("hajun", "blushing", "w9")],
      props=[P("stop", "bus_shelter", 0, 0.6, 0, yaw=180), P("pud", "puddle_big", 1.0, -1.9, 0.0),
             P("rain", "rain_sheet", 0, -6, 0, path=[[0, 0, -6, 0, 6], [4.0, 0, -6, 0, -8]])],
      shots=[sh(0, "somi", "close", "chest", 10), cam("w4", 1.0, -1.7, 1.0, 7.5, 180, 3, 45, to=dict(dist=6.5)),
             sh("w9", "hajun", "close", "chest", -10)],
      sfx=[["il_rain", 0.0, 0.4]], look="ilcm_rain"),
    # 14 소미의 능력은 꽃 피우기. 그래서 소미도, '꽃집 담당'이라 무시받았다: 화분에 손 대자 꽃이 퐁퐁, 지나가던 애들 킥킥
    B("ilcm_town", {"somi": [-1.4, -1.6, 220], "hajun": [1.2, -1.6, 180, FLOAT]},
      do=[pose("somi", REACH, "w1", "happy"), face("hajun", "happy", "w3"), face("somi", "sad", "w7"),
          face("hajun", "sad", "w7")],
      extra=[crowd([(9, 3.2, 90), (11, 3.4, 90)], faces=("kg_sneer", "grin"), poses=("point", None), at="w5")],
      props=[P("stop", "bus_shelter", 0, 0.6, 0, yaw=180), P("bud", "flowerpot_bud", -2.8, -2.6, 0.2, hide="w2+0.3"),
             P("bloom", "flowerpot_bloom", -2.8, -2.6, 0.2, show="w2+0.3")],
      shots=[sh(0, "prop:bud", "medium", "high", 200, move="push"), cam("w5", 0, -1.6, 3.0, 13, 180, 6, 50)],
      fx=[["sparkle", "w2+0.3", {"pos": [-2.8, -2.6, 2.0], "n": 5, "area": 0.8}]],
      sfx=[["il_pop", "w2+0.3", 0.6], ["il_pop", "w2+0.5", 0.5], ["il_pop", "w2+0.7", 0.5]], look="ilcm_day"),
    # 15 그런데, 이상한 일이 하나 있었다: 밤, 하준 방, 책상 스탠드
    B("bedroom", {"hajun": [7.0, 2.4, -90, FLOAT]},
      do=[hold("hajun", "cup_water", 0, arm="down"), pose("hajun", CUP_ARM, -0.2, keep=True), face("hajun", "neutral")],
      shots=[cam(0, 8.5, 2.4, 3.8, 12, -30, 8, 50, to=dict(dist=9), dur=2.0)],
      sfx=[["il_hum", 0.0, 0.2]], look="ilcm_room_night"),
    # 16 내가 화가 날 때마다, 컵 속의 물이 천장으로 흘러갔다: 물기둥 역류, 물방울 둥둥
    B("bedroom", {"hajun": [7.0, 2.4, -90, FLOAT]},
      do=[hold("hajun", "cup_water", 0, "w6", arm="down"), hold("hajun", "water_column", "w6", arm="down"),
          pose("hajun", CUP_ARM, -0.2, keep=True), face("hajun", "kg_rage", "w1")],
      props=[P("books", "float_books", 10.8, 0.2, 3.2, show="w7", path=[["w7", 10.8, 0.2, 0, 3.2], ["w8+0.8", 10.8, 0.2, 15, 4.6]])],
      shots=[cam(0, 9.0, 1.9, 4.2, 6, -55, 8, 45), cam("w6", 9.0, 1.9, 4.2, 7.5, -55, 4, 50, to=dict(tz=7.0, el=-10), dur=2.0)],
      sfx=[["il_bubble", "w6", 0.6], ["il_hum", "w6", 0.4]], look="ilcm_room_night"),
    # 17 그리고 머리가 깨질 듯 아팠다. 마치 뭔가를 온 힘으로 꽉 누르고 있는 것처럼: 머리 감싸 쥠 -> 물 탁 떨어짐
    B("bedroom", {"hajun": [7.0, 2.4, -60, FLOAT]},
      do=[hold("hajun", "water_column", 0, "w9", arm="down"), hold("hajun", "cup_water", "w9", arm="down"),
          pose("hajun", CUP_ARM, -0.2, keep=True), pose("hajun", HEAD_CUP, "w1", "kg_grit", keep=True), face("hajun", "pain", "w9")],
      props=[P("books", "float_books", 10.8, 0.2, 4.6, path=[[0, 10.8, 0.2, 15, 4.6], ["w9", 10.8, 0.2, 15, 4.6], ["w9+0.3", 10.8, 0.2, 0, 3.2]])],
      shots=[sh(0, "hajun", "close", "chest", -30, move="push"), cam("w9", 9.0, 3.0, 3.6, 9, -50, 10, 50)],
      sfx=[["il_hum", 0.0, 0.4], ["il_thud", "w9+0.3", 0.6]], look="ilcm_room_night"),
    # 18 일 년에 한 번, 동네 최강을 뽑는 능력 체육대회 날: 운동장 드론 와이드, 천막, 꽉 찬 응원석
    B("ilcm_field", {"coach": [0, 6, 0]},
      do=[face("coach", "happy")],
      extra=[crowd(stand_pts(), faces=("kg_cheer", "joy", "happy"), poses=("both_arms_up", None, "wave", None)),
             crowd(FLOOR_CROWD, faces=("happy", "joy"))],
      props=field_fix(),
      shots=[cam(0, 0, -20, 4, 95, 0, 32, 50, to=dict(dist=62, el=22), dur=3.5)],
      sfx=[["il_whistle", 0.3, 0.3]], look="ilcm_day"),
    # 19 꼴찌인 나도 규칙 때문에, 무조건 한 판은 나가야 했다: 대진표 화이트보드에 이름
    B("ilcm_field", {"hajun": [-5.5, 6.0, 200, FLOAT], "coach": [3.6, 3.6, 160]},
      do=[face("hajun", "worried"), pose("coach", "point", "w4", "happy")],
      props=field_fix() + [P("brk", "bracket_board", 0, -2.0, 0)],
      shots=[sh(0, "prop:brk", "medium", "chest", 10, move="push"), sh("w5", "hajun", "medium", "chest", 35)],
      look="ilcm_day"),
    # 20 첫 상대는, 하필 류진이었다: 대진표 하준 VS 류진 집중
    B("ilcm_field", {"hajun": [-3.5, 5.0, 190, FLOAT]},
      do=[face("hajun", "kg_stunned", "w2")],
      props=field_fix() + [P("brk", "bracket_board", 0, -2.0, 0, hide="w2"), P("brk2", "bracket_board_hl", 0, -2.0, 0, show="w2")],
      shots=[cam(0, 0, -1.6, 4.4, 6, 0, 0, 45, to=dict(dist=4.6), dur=1.5, punch="w2")],
      sfx=[["il_boom", "w2", 0.4]], look="ilcm_day"),
    # 21 걱정 마. 딱 1cm만 남기고 날려줄게: 운동장 가운데 류진, 목 꺾으며 씩, 머리 스파크
    B("ilcm_field", {"ryujin": [0, -2, 0], "hajun": [0, 7, 180, FLOAT]},
      do=[face("ryujin", "kg_smirk"), pose("ryujin", {"head.tilt": 22}, 0.2), pose("ryujin", "arms_crossed", "w3", keep=True)],
      extra=[crowd(stand_pts(tiers=(0, 1)), faces=("kg_cheer", "joy"), poses=(None, "both_arms_up"))],
      props=field_fix() + [P("spk", "hair_sparks", 0, -2, 5.2, scale=0.7)],
      shots=[sh(0, "ryujin", "close", "chest", 10, move="push")],
      sfx=[["il_zap", 0.3, 0.4], ["il_zap", "w5", 0.4]], look="ilcm_day"),
    # 22 호루라기가 울리자, 운동장 하늘이 새카매졌다: 코치 호루라기 -> 먹구름
    B("ilcm_field", {"coach": [6, 4, -30], "ryujin": [0, -2, 0], "hajun": [0, 7, 180, FLOAT]},
      do=[pose("coach", {"rarm.swing": 130, "rarm.twist": 30, "head.nod": -6}, 0, "joy"), face("ryujin", "evil", "w2"),
          pose("ryujin", "both_arms_up", "w2", keep=True), face("hajun", "kg_fear", "w3")],
      props=field_fix(),
      shots=[sh(0, "coach", "medium", "chest", -20), cam("w2", 0, -2, 6, 26, 0, -8, 60, to=dict(tz=14, el=-24), dur=1.6)],
      sfx=[["il_whistle", 0.1, 0.8], ["il_thunder", "w3", 0.6]], fx=[["flash", "w3", {}]], look="ilcm_storm"),
    # 23 번개 한 방에, 운동장 바닥이 통째로 갈라졌다: 굵은 번개 -> 흙바닥 블록 쩍쩍, 흔들림
    B("ilcm_field", {"ryujin": [0, -2, 0], "hajun": [0, 7, 180, FLOAT]},
      do=[pose("ryujin", POINT_UP, 0, "evil", keep=True), face("hajun", "kg_fear")],
      props=field_fix() + [P("bolt", "bolt_big", 0, 3.0, 0, show="w2", hide="w2+0.45"),
                           P("crack", "crack_ground", 0, 3.0, 0, show="w2+0.1")],
      shots=[cam(0, 0, 2, 5, 34, 30, 10, 55, shake=["w2", "w2+1.2"])],
      fx=[["flash", "w2", {}], ["dust", "w2+0.1", {"pos": [0, 3, 0.5], "n": 10, "size": 1.2, "spread": 6.0}],
          ["impact", "w2+0.1", {"pos": [0, 3, 0.1], "style": "ground", "radius": 5.0}]],
      sfx=[["il_thunder", "w2", 1.0], ["il_boom", "w2+0.05", 0.9], ["s_crack", "w4", 0.6]], look="ilcm_storm"),
    # 24 나는 1cm 떠 있는 채로, 폭발에 이리저리 튕겨 다녔다: 탁구공처럼 통통
    B("ilcm_field", {"hajun": [-6, 6, 90, FLOAT]},
      do=[face("hajun", "dizzy"), pose("hajun", FLAIL, 0.2, keep=True),
          do("hajun", "fly", "w6", h=3.0, dur=0.3), do("hajun", "run", "w6", to=[2, 2]), do("hajun", "fly", "w6+0.35", h=0.3, dur=0.25),
          do("hajun", "fly", "w7+0.1", h=3.5, dur=0.3), do("hajun", "run", "w7+0.1", to=[8, 7]), do("hajun", "fly", "w8", h=0.3, dur=0.25),
          do("hajun", "fly", "w8+0.4", h=2.5, dur=0.3), do("hajun", "run", "w8+0.4", to=[13, 3]), do("hajun", "fly", "w9+0.2", h=0.3, dur=0.3)],
      props=field_fix() + [P("crack", "crack_ground", 0, 3.0, 0)],
      shots=[cam(0, 4, 4, 3, 22, 10, 10, 55, to=dict(tx=8), dur=3.5, shake=["w6", "w9+0.5"])],
      fx=[["dust", "w6", {"pos": [-4, 6, 0.3], "n": 8, "spread": 3.0}], ["dust", "w7+0.1", {"pos": [2, 2, 0.3], "n": 8, "spread": 3.0}],
          ["dust", "w8+0.4", {"pos": [8, 7, 0.3], "n": 8, "spread": 3.0}]],
      sfx=[["il_boom", "w6", 0.6], ["il_pop", "w6+0.35", 0.5], ["il_boom", "w7+0.1", 0.6], ["il_pop", "w8", 0.5],
           ["il_boom", "w8+0.4", 0.6], ["il_pop", "w9+0.2", 0.5]], look="ilcm_storm"),
    # 25 1센티! 1센티! 1센티!: 응원석 조롱
    B("ilcm_field", {},
      extra=[crowd(stand_pts(), faces=("kg_sneer", "joy", "grin"), poses=("point", "both_arms_up", None, "hips")),
             crowd(FLOOR_CROWD, faces=("kg_sneer", "grin"), poses=("point", None))],
      props=field_fix(),
      shots=[cam(0, -4, -38, 4.5, 20, 10, 4, 55), cam("w1", 6, -38, 4.0, 14, -15, 2, 50, to=dict(tx=0), dur=1.0)],
      sfx=[], look="ilcm_storm"),
    # 26 그때, 빗나간 번개가 응원석 철제 기둥을 때렸다: 번개가 기둥에, 불꽃, 휘청
    B("ilcm_field", {"somi": [SOMI_ST[0], SOMI_ST[1], 0]},
      do=[face("somi", "kg_fear", "w6")],
      extra=[crowd(stand_pts(tiers=(0, 1)), faces=("shock", "kg_fear"), poses=("hands_on_head", None), at="w6")],
      props=field_fix() + [P("bolt", "bolt_side", 3.0, -30.0, 9.0, yaw=-20, show="w5+0.8", hide="w6+0.3")],
      shots=[cam(0, 9.0, -33.6, 6.0, 26, 20, 6, 55, to=dict(dist=20), dur=2.5, shake=["w6", "w6+0.8"])],
      fx=[["flash", "w6", {}], ["sparkle", "w6", {"pos": [14.0, -33.6, 9.5], "n": 6, "area": 1.5}]],
      sfx=[["il_zap", "w5+0.8", 0.8], ["il_metal", "w6", 0.9], ["il_thunder", "w6", 0.5]], look="ilcm_storm"),
    # 27 무너지는 지붕 아래에는… 소미가 있었다: 슬로모션, 기울어지는 지붕, 올려다보는 소미
    B("ilcm_field", {"somi": [SOMI_ST[0], SOMI_ST[1], 0]},
      do=[pose("somi", {"head.nod": -30, "torso.pitch": -6}, 0, "kg_fear", keep=True)],
      props=field_fix(roof_path=[[0, 9.75, -39.1, 0, 10.6, 0], ["w4", 9.75, -38.2, 0, 9.4, -10]]),
      shots=[cam(0, SOMI_ST[0], SOMI_ST[1], 2.5, 9, 10, -25, 60, to=dict(dist=7, el=-30), dur=3.0)],
      sfx=[["il_metal", 0.1, 0.6], ["il_hum", 0.0, 0.4]], look="ilcm_storm"),
    # 28 어? …뭐, 꽃집 담당 하나쯤이야: 류진 어깨 으쓱, 손 털며 돌아섬
    B("ilcm_field", {"ryujin": [0, -2, 30], "hajun": [0, 7, 180, FLOAT]},
      do=[face("ryujin", "shock"), pose("ryujin", "shrug", "w1", "smug"), do("ryujin", "turn", "w3", yaw=180)],
      props=field_fix(roof_path=[[0, 9.75, -38.2, 0, 9.4, -10]]),
      shots=[sh(0, "ryujin", "medium", "chest", 20)],
      look="ilcm_storm"),
    # 29 그 말을 듣는 순간, 처음으로 참지 않았다: 하준 눈 클로즈업, 보랏빛 링, 배경음 끊김
    B("ilcm_field", {"hajun": [0, 7, 180, FLOAT]},
      do=[face("hajun", "kg_sobangry"), face("hajun", "il_glow", "w4")],
      props=field_fix(roof_path=[[0, 9.75, -38.2, 0, 9.4, -10]]),
      shots=[sh(0, "hajun", "close", "chest", 0, move="push"),
             cam("w4", 0, 7, 4.3, 2.6, 180, 0, 40, to=dict(dist=2.0), dur=2.0)],
      fx=[["sparkle", "w4", {"pos": [0, 6.5, 4.4], "n": 2, "area": 0.4}]],
      sfx=[["il_hum", "w4", 0.6]], look="ilcm_purple"),
    # 30 머릿속에서, 뭔가가 뚝 끊어졌다: 발밑 틈 확 벌어짐, 먼지 원형으로, 흔들림
    B("ilcm_field", {"hajun": [0, 7, 180, FLOAT]},
      do=[face("hajun", "il_glow"), do("hajun", "sink", "w2", to=-1.2, dur=0.3)],
      props=field_fix(roof_path=[[0, 9.75, -38.2, 0, 9.4, -10]]) +
      [P("ring", "grav_ring", 0, 7, 0, scale=1.0, show="w2", path=[["w2", 0, 7, 0, 0, 0, 1.0], ["w3+0.8", 0, 7, 0, 0, 0, 8.0]])],
      shots=[cam(0, 0, 7, 1.0, 10, 160, 8, 55, shake=["w2", "w2+0.9"])],
      fx=[["dust", "w2", {"pos": [0, 7, 0.2], "n": 12, "size": 0.9, "spread": 5.0}],
          ["impact", "w2", {"pos": [0, 7, 0.05], "style": "ground", "radius": 4.0}]],
      sfx=[["il_boom", "w2", 1.0], ["il_whoosh", "w2+0.1", 0.6]], look="ilcm_purple"),
    # 31 떨어지던 지붕이, 공중에서 멈췄다: 소미 머리 위에서 지붕 정지
    B("ilcm_field", {"somi": [SOMI_ST[0], SOMI_ST[1], 0]},
      do=[pose("somi", "cover", 0, "terror"), face("somi", "kg_stunned", "w3")],
      props=field_fix(roof_path=[[0, 9.75, -38.2, 0, 9.4, -10], ["w2", 9.75, -37.4, 0, 6.6, -16], ["w3", 9.75, -37.4, 0, 6.6, -16]]),
      shots=[cam(0, SOMI_ST[0], SOMI_ST[1] + 1, 4.0, 12, 25, 6, 55, to=dict(dist=10), dur=3.0, punch="w3")],
      fx=[["sparkle", "w3", {"pos": [SOMI_ST[0], SOMI_ST[1], 6.4], "n": 4, "area": 2.5}]],
      sfx=[["il_metal", 0.0, 0.5], ["il_hum", "w3", 0.6]], look="ilcm_purple"),
    # 32 ★ 운동장 흙덩이, 축구 골대, 응원석, 사람들까지 전부… 떠올랐다: 크레인 업 와이드
    B("ilcm_field", {"hajun": [0, 7, 180, -1.2], "somi": [SOMI_ST[0], SOMI_ST[1], 0], "ryujin": [-2, -6, 0]},
      do=[face("hajun", "il_glow"), face("somi", "kg_stunned"), face("ryujin", "kg_fear"),
          do("somi", "sink", "w4", to=-5.0, dur=2.5), do("ryujin", "sink", "w4", to=-6.0, dur=2.0),
          pose("ryujin", FLAIL, "w5", keep=True)],
      extra=[crowd(stand_pts(tiers=(0, 1)), faces=("shock", "kg_fear", "kg_stunned"), poses=(FLAIL, None, "hands_on_head"), at="w8"),
             crowd(FLOOR_CROWD, faces=("shock", "kg_fear"), poses=(FLAIL, None), at="w8")],
      props=field_fix(roof_path=[[0, 9.75, -37.4, 0, 6.6, -16], ["w1", 9.75, -37.4, 0, 6.6, -16], ["w2+1.0", 9.75, -39.1, 0, 11.4, 0]]) +
      [P("c%d" % i, "dirt_chunk" if i % 2 else "dirt_chunk_s", x, y, 0,
         path=[[0, x, y, 0, 0], ["w3", x, y, 0, 0], ["w4+1.6", x, y, 20 * i, z]])
       for i, (x, y, z) in enumerate([(-8, 2, 7), (6, 0, 9), (-14, -8, 11), (12, -10, 8), (-4, -14, 13), (16, 4, 6), (-18, 4, 9), (3, -20, 12)])] +
      [P("goalF", "soccer_goal", -26, -14, 0, yaw=30, path=[[0, -26, -14, 30, 0], ["w5", -26, -14, 30, 0], ["w6+1.5", -26, -14, 50, 9, 12]]),
       P("ball", "soccer_ball2", 4, 4, 0, path=[[0, 4, 4, 0, 0], ["w5", 4, 4, 0, 0], ["w7", 4, 4, 90, 6]])],
      shots=[cam(0, 0, 7, 4, 7, 15, 6, 55, to=dict(dist=46, el=24, tz=6, ty=-14), dur=6.5)],
      fx=[["dust", "w3", {"pos": [0, 0, 0.3], "n": 12, "size": 1.4, "spread": 14.0}]],
      sfx=[["il_hum", 0.0, 0.7], ["il_whoosh", "w3", 0.7], ["s_rumble", "w3", 0.8], ["il_whoosh", "w8", 0.5]],
      look="ilcm_purple", belly=False),
    # 33 류진도, 허공에서 버둥거렸다: 거꾸로 허우적, 번개 헛방
    B("ilcm_field", {"ryujin": [-2, -6, 0]},
      do=[do("ryujin", "lie", 0, x=-2, y=-6, z=6.0, yaw=200, face="kg_fear"), face("ryujin", "terror", "w2")],
      props=[P("bolt", "bolt_side", -1, -5, 7, yaw=30, show=0.6, hide=0.9), P("bolt2", "bolt_side", -3, -6, 7, yaw=200, show=1.2, hide=1.45)] +
      field_fix(roof_path=[[0, 9.75, -37.4, 0, 12.0, -8]]),
      shots=[cam(0, -2, -6, 6.0, 11, 20, 10, 55, to=dict(dist=9), dur=2.0)],
      sfx=[["il_zap", 0.6, 0.5], ["il_zap", 1.2, 0.5]], look="ilcm_purple", belly=False),
    # 34 이… 이게 뭐야! 너 1cm밖에 못 뜨잖아!: 류진 겁먹은 얼굴
    B("ilcm_field", {"ryujin": [-2, -6, 0]},
      do=[do("ryujin", "lie", 0, x=-2, y=-6, z=6.0, yaw=200, face="terror"), face("ryujin", "scream", "w3")],
      props=field_fix(roof_path=[[0, 9.75, -37.4, 0, 12.0, -8]]),
      shots=[cam(0, -2, -6, 6.6, 4.5, 10, 40, 45, to=dict(dist=3.6), dur=2.5)],
      look="ilcm_purple", belly=False),
    # 35 그제야 알았다. 내 능력은, 뜨는 게 아니었다: 손바닥 위 돌멩이 세 개 공전
    B("ilcm_field", {"hajun": [0, 7, 180, -1.2]},
      do=[pose("hajun", PALM_UP, 0, "il_calm", keep=True)],
      props=field_fix(roof_path=[[0, 9.75, -37.4, 0, 12.0, -8]]) +
      [P("peb", "pebbles3", 0.6, 4.6, 4.8, scale=1.3, path=[[0, 0.6, 4.6, 0, 4.8], [3.0, 0.6, 4.6, 360, 4.8]])],
      shots=[cam(0, 0.3, 5.2, 4.6, 6.5, 200, 18, 45, to=dict(dist=5.2), dur=2.8)],
      sfx=[["il_hum", 0.0, 0.5]], look="ilcm_purple"),
    # 36 중력을 다루는 능력이었다: 구름 소용돌이, 보랏빛 링이 운동장 전체로
    B("ilcm_field", {"hajun": [0, 7, 180, -1.2]},
      do=[pose("hajun", "both_arms_up", 0.1, "il_glow", keep=True)],
      props=field_fix(roof_path=[[0, 9.75, -37.4, 0, 12.0, -8]]) +
      [P("ring", "grav_ring", 0, 7, 0.3, path=[[0, 0, 7, 0, 0.3, 0, 1.0], [2.5, 0, 7, 0, 0.3, 0, 30.0]]),
       P("ring2", "grav_ring", 0, 7, 0.6, show=0.6, path=[[0.6, 0, 7, 0, 0.6, 0, 1.0], [2.7, 0, 7, 0, 0.6, 0, 22.0]])],
      shots=[cam(0, 0, 4, 2, 30, 180, 40, 60, to=dict(dist=52, el=55), dur=2.6, punch=0.05)],
      fx=[["flash", 0.0, {}]], sfx=[["il_boom", 0.0, 0.8], ["il_whoosh", 0.2, 0.6]], look="ilcm_purple"),
    # 37 십칠 년 동안 나는, 이 힘을 1cm만 남기고 꽉 누르고 살았던 거다: 회상 (밤의 방, 컵 물)
    B("bedroom", {"hajun": [7.0, 2.4, -60, FLOAT]},
      do=[hold("hajun", "water_column", 0, "w9", arm="down"), hold("hajun", "cup_water", "w9", arm="down"),
          pose("hajun", HEAD_CUP, -0.2, "kg_grit", keep=True), face("hajun", "teary", "w9")],
      shots=[cam(0, 8.5, 2.4, 3.6, 9, -40, 8, 50, to=dict(dist=7), dur=3.0), sh("w9", "hajun", "close", "chest", -30)],
      sfx=[["il_hum", 0.0, 0.35], ["il_thud", "w9", 0.4]], look="ilcm_room_night"),
    # 38 나는 먼저, 소미를 천천히 땅에 내려놓았다: 깃털처럼 착지
    B("ilcm_field", {"somi": [SOMI_ST[0], SOMI_ST[1] + 6, 0, -5.0], "hajun": [0, 7, 120, -1.2]},
      do=[do("somi", "sink", "w2", to=0.0, dur=2.2), face("somi", "kg_stunned"), face("somi", "teary", "w5"),
          pose("hajun", PALM_DOWN, "w1", "il_calm", keep=True)],
      props=field_fix(roof_path=[[0, 9.75, -37.4, 0, 12.0, -8]]),
      shots=[cam(0, SOMI_ST[0], SOMI_ST[1] + 6, 4.0, 16, 10, 4, 55, to=dict(tz=2.5, dist=13), dur=2.6)],
      fx=[["sparkle", "w5", {"pos": [SOMI_ST[0], SOMI_ST[1] + 6, 0.3], "n": 3, "area": 1.0}]],
      sfx=[["il_chime", "w5", 0.5]], look="ilcm_purple", belly=False),
    # 39 그리고 류진을 향해, 손을 아래로 내렸다: 손바닥 아래로 -> 류진 수직 낙하
    B("ilcm_field", {"hajun": [0, 7, 180, -1.2], "ryujin": [-2, -6, 0]},
      do=[do("ryujin", "lie", 0, x=-2, y=-6, z=6.0, yaw=200, face="terror"),
          pose("hajun", {"rarm.swing": 120, "rarm.raise": 5, "head.nod": 6}, 0, "il_glow", keep=True),
          pose("hajun", PALM_DOWN, "w4", keep=True), do("ryujin", "lie", "w5", x=-2, y=-6, z=0.3, yaw=200, face="pain")],
      props=field_fix(roof_path=[[0, 9.75, -37.4, 0, 12.0, -8]]),
      shots=[cam(0, 0, 7, 4.0, 7, 160, 4, 50), cam("w4+0.2", -2, -6, 2.0, 20, 0, 18, 55, shake=["w5+0.4", "w5+1.2"])],
      fx=[["impact", "w5+0.4", {"pos": [-2, -6, 0.1], "style": "ground", "radius": 5.0}],
          ["dust", "w5+0.4", {"pos": [-2, -6, 0.3], "n": 10, "spread": 4.0}]],
      sfx=[["il_whoosh", "w4", 0.6], ["il_boom", "w5+0.4", 1.0]], look="ilcm_purple", belly=False),
    # 40 류진이 운동장 바닥에 납작 붙었다. 손가락 하나 들 수 없었다: 대자로 쾅, 원형 함몰, 스파크 꺼짐
    B("ilcm_field", {"ryujin": [-2, -6, 0, 0.3]},
      do=[do("ryujin", "lie", 0, x=-2, y=-6, z=-0.2, yaw=200, face="pain")],
      props=field_fix(roof_path=[[0, 9.75, -37.4, 0, 12.0, -8]]) + [P("crater", "crater", -2, -6, 0)],
      shots=[cam(0, -2, -6, 0.5, 16, 0, 70, 50, to=dict(dist=11), dur=4.0)],
      fx=[["sparkle", 1.2, {"pos": [-2, -6, 0.8], "n": 2, "area": 1.0, "size": 0.4}]],
      sfx=[["il_zap", 1.2, 0.2], ["il_zap", 2.2, 0.15]], look="ilcm_purple", belly=False),
    # 41 자, 잘못했어! 그만, 그만해!: 바닥에 붙은 채 얼굴만 들고 울먹
    B("ilcm_field", {"ryujin": [-2, -6, 0, 0.3]},
      do=[do("ryujin", "lie", 0, x=-2, y=-6, z=-0.2, yaw=200, face="sob")],
      props=field_fix(roof_path=[[0, 9.75, -37.4, 0, 12.0, -8]]) + [P("crater", "crater", -2, -6, 0)],
      shots=[cam(0, -2.2, -5.6, 0.6, 8, 10, 60, 45, to=dict(dist=6.5), dur=2.0)],
      look="ilcm_purple", belly=False),
    # 42 걱정 마. 딱 1cm만 남기고 눌러줄게: 하준 로우앵글, 담담
    B("ilcm_field", {"hajun": [0, 7, 180, FLOAT]},
      do=[face("hajun", "il_calm"), pose("hajun", PALM_DOWN, 0, keep=True)],
      props=field_fix(roof_path=[[0, 9.75, -37.4, 0, 12.0, -8]]),
      shots=[cam(0, 0, 7, 4.0, 7, 180, -28, 55, to=dict(dist=6), dur=3.0)],
      sfx=[["il_hum", 0.0, 0.4]], look="ilcm_purple"),
    # 43 그날, 학교 랭킹표가 새로 쓰였다. 맨 위에는, '1센티': 전광판 뒤집힘 -> 1위 하준(1센티)
    B("school_hall", {"hajun": [4.4, -3.0, 200, FLOAT]},
      extra=[crowd([(-4.6, -2.8, 160), (-5.8, -0.8, 170), (6.0, -0.6, 190)], faces=("shock", "joy", "kg_stunned"), at="w3")],
      props=[P("rank", "rank_board", 0, -7.0, 0, hide="w3"),
             P("rank2", "rank_board_after", 0, -7.0, 0, show="w3")],
      shots=[cam(0, 0, -6.8, 4.5, 16, 0, 0, 45), cam("w5", 0, -6.8, 7.0, 10, 0, 0, 40, to=dict(dist=8.5), dur=1.6, punch="w7")],
      fx=[["flash", "w3", {}], ["sparkle", "w7", {"pos": [0, -6.6, 7.2], "n": 5, "area": 2.5}]],
      sfx=[["il_whoosh", "w3", 0.6], ["il_chime", "w7", 0.7]], look="hall"),
    # 44 류진은 요즘, 바닥에서 딱 1cm 떠서 다닌다. 내가 벌로 그렇게 해 뒀거든: 하교길, 1cm 허우적
    B("ilcm_town", {"ryujin": [6, 2.0, 270, FLOAT], "hajun": [-14, 1.2, 0], "somi": [-12, 1.6, -10]},
      do=[pose("ryujin", FLAIL, 0, "kg_fear", keep=True), do("ryujin", "walk", 0.2, to=[-4, 2.0]),
          face("hajun", "kg_smirk", "w8"), face("somi", "joy", "w8")],
      props=[P("stk", "sticker_1cm", 6.0, 3.0, 0.1, path=[[0.2, 6.0, 3.0, 0, 0.1], [4.6, -4.0, 3.0, 0, 0.1]])],
      shots=[sh(0, "ryujin", "medium", "chest", 20), sh("w3", "ryujin", "medium", "ground", 30),
             sh("w8", ["hajun", "somi"], "medium", "chest", 0)],
      sfx=[["il_pop", "w5", 0.3]], look="ilcm_sunset"),
    # 45 소미의 꽃밭은, 하늘에 떠 있는 정원이 됐다: 노을, 떠 있는 흙섬 정원, 줌아웃 엔딩
    B("ilcm_field", {"somi": [-2, -6, 0, -14.0], "hajun": [2, -5, -20, -14.3]},
      do=[pose("somi", REACH, "w3", "joy"), face("hajun", "happy")],
      props=field_fix() + [P("isl", "sky_island", 0, -4, 13.0, path=[[0, 0, -4, 0, 12.4], [7.0, 0, -4, 12, 14.2]]),
                           P("pet", "petals", 0, -4, 14.0, show="w3")],
      shots=[cam(0, 0, -5, 16, 16, 10, 8, 55, to=dict(dist=58, el=4, tz=15), dur=7.0)],
      fx=[["sparkle", "w3", {"pos": [-2, -6, 16], "n": 5, "area": 3.0}]],
      sfx=[["il_chime", "w3", 0.6]], look="ilcm_sunset", belly=False),
]
assert len(BEATS) == len(LINES), (len(BEATS), len(LINES))


def _words(L):
    return L["tts"].split()


def main():
    eng, vdir = sys.argv[1], sys.argv[2]
    name = sys.argv[3] if len(sys.argv) > 3 else "ilcm"
    clip = os.path.join(eng, "bounce", "clips", name)
    os.makedirs(os.path.join(clip, "audio"), exist_ok=True)
    tl = json.load(open(os.path.join(HERE, "timeline_v1.json")))
    starts = tl["starts"]
    vo = np.zeros(int(TOTAL * SR), np.float32)
    words, times, subs, wt = [], [], [], []
    for i, L in enumerate(LINES):
        x, sr = sf.read(os.path.join(vdir, "%02d.wav" % i), dtype="float32")
        if x.ndim > 1:
            x = x.mean(1)
        if sr != SR:
            n = int(len(x) * SR / sr)
            x = np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.float32)
        t = starts[i]
        s = int(t * SR)
        vo[s:s + len(x)] += x[: len(vo) - s]
        d = len(x) / SR
        ws = _words(L)
        lens = np.array([len(w) + 1.0 for w in ws])
        edges = np.concatenate([[0], np.cumsum(lens)]) / lens.sum() * d
        lw = []
        for k, w in enumerate(ws):
            words.append(w)
            times.append([round(t + edges[k], 3), round(t + edges[k + 1], 3)])
            lw.append(t + edges[k])
        wt.append(lw)
        subs.append(dict(i=i, t0=round(t, 3), t1=round(t + d, 3), text=L["cap"], spk=L["spk"]))
    sf.write(os.path.join(clip, "audio", "vo.wav"), vo, SR, subtype="PCM_16")
    json.dump(dict(words=words, times=times, duration=TOTAL), open(os.path.join(clip, "timings.json"), "w"), ensure_ascii=False)
    json.dump(dict(words=[], times=[]), open(os.path.join(clip, "captions.json"), "w"))
    json.dump(dict(title=list(TITLE), subs=subs), open(os.path.join(clip, "subs.json"), "w"), ensure_ascii=False, indent=1)

    # 효과음: 비트 시작(= 다음 줄 첫 단어 시각 기준, plan_story 와 같은 규칙) + "wN+x" -> 절대 초
    def absolute(i, v):
        t0 = 0.0 if i == 0 else wt[i][0]
        if isinstance(v, (int, float)):
            return t0 + v
        import re
        m = re.match(r"w(\d+)\s*([+-]\s*[\d.]+)?$", str(v).strip())
        k = min(int(m.group(1)), len(wt[i]) - 1)
        return wt[i][k] + (float(m.group(2).replace(" ", "")) if m.group(2) else 0.0)
    ev = []
    for i, b in enumerate(BEATS):
        for (nm, at, g) in b["sfx"]:
            ev.append([round(absolute(i, at), 3), nm, g])
    json.dump(sorted(ev), open(os.path.join(clip, "sfx.json"), "w"))
    for b in BEATS:                 # 효과음은 mix.py 에서 직접 섞음 (엔진 쪽 효과음 트랙은 쓰지 않음)
        b["sfx"] = []
    beats = [dict(b, text=L["tts"]) for L, b in zip(LINES, BEATS)]
    json.dump(dict(cast=CAST, beats=beats, belly=False), open(os.path.join(clip, "plan.json"), "w"), ensure_ascii=False, indent=1)
    open(os.path.join(clip, "story.py"), "w").write(
        "import os, sys\nsys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), \"..\", \"..\", \"tools\"))\n"
        "import plan_story\nFPS, SEGMENTS, frames_of, build = plan_story.load(os.path.dirname(os.path.abspath(__file__)))\n")
    print(json.dumps(dict(clip=clip, beats=len(beats), cast=len(CAST), sfx=len(ev))))


if __name__ == "__main__":
    main()
