
# ------------------------------------------------------------------ 4편 동작 / 카메라 도우미
REACH = {"arms.swing": (150, 150), "arms.raise": (-10, -10), "head.nod": -18}
HAND_SHOULDER = {"rarm.swing": 70, "rarm.raise": 30, "head.tilt": 8}
DIG = {"arms.swing": (150, 150), "arms.raise": (-5, -5), "torso.pitch": -8, "head.nod": -12}
DIG_DOWN = {"arms.swing": (40, 40), "arms.raise": (5, 5), "torso.pitch": 22, "head.nod": 18}
LOOK_UP = {"head.nod": -28, "torso.pitch": -6}
HUG = {"arms.swing": (85, 85), "arms.raise": (-30, -30), "arms.twist": (35, 35)}
PACK = {"arms.swing": (60, 60), "arms.twist": (30, 30), "head.nod": 22, "torso.pitch": 14}
SCREAM_RUN = {"rarm.swing": 120, "rarm.raise": -10, "head.nod": -10, "torso.pitch": 8}
CHEER = "both_arms_up"


def cam(at, tx, ty, tz, dist, az, el, fov=50, to=None, dur=2.5, to_at=None, shake=None, shake_amp=None, punch=None,
        ease="smooth"):
    d = dict(at=at, cam=dict(tx=tx, ty=ty, tz=tz, dist=dist, az=az, el=el, fov=fov))
    if to:
        d["to"] = to
        d["dur"] = dur
        if to_at:
            d["to_at"] = to_at
        d["ease"] = ease
    if shake:
        d["shake"] = shake
        if shake_amp:
            d["shake_amp"] = shake_amp
    if punch:
        d["punch"] = punch
    return d


def breathe(n=40, period=3.2, amt=0.012):
    """산처럼 아주 느리게 숨 쉬는 크기 키 (scale_keys)."""
    return [[k * period / 2, 1.0 + (amt if k % 2 else 0.0)] for k in range(n)]


def mon(mid, x, y, style, scale, yaw=0, show=None, hide=None, z_keys=None, scale_keys=None, walk=None, speed=6.0):
    d = dict(id=mid, at=[x, y, yaw], style=style, scale=scale, speed=speed)
    if show is not None:
        d["show"] = show
    if hide is not None:
        d["hide"] = hide
    if z_keys:
        d["z_keys"] = z_keys
    if scale_keys:
        d["scale_keys"] = scale_keys
    if walk:
        d["walk"] = walk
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


MY = -110.0          # 마을에서 본 산지기(뒷산) 위치
SC = 7.0
HEAD_EYE_Y = MY + 11.2 * SC          # 엎드린 산지기 눈 높이/위치 (sanjigi_monster.py 의 머리 좌표 x SC)
HEAD_EYE_Z = 2.25 * SC
SUM_Y, SUM_SC = -80.0, 5.0           # 정상에서 일어서는 산지기
BOW_Y = -46.0                        # 머리를 숙여 입을 벌린 산지기 (입이 땅 높이, 앞니 ~y -6)

V_CROWD = arc(-20, 10, -10, 15, yaw=-150) + arc(10, 15, 20, 10, yaw=150)

BEATS = [
    # 0 우리 마을 뒷산은, 사실 산이 아니다: 새벽 안개 속 마을 너머 뒷산, 천천히 밀고 들어감 (능선이 숨 쉼)
    B("sj_village", {"me": [0, 6, 180], "mom": [3, 7, 200]},
      do=[face("me", "sjg_neutral"), face("mom", "sjm_neutral")],
      turkeys=[mon("m0", 0, MY, "sanjigi:sleep", SC, scale_keys=breathe())],
      shots=[cam(0, 0, -40, 22, 95, 0, 6, 50, to=dict(dist=62, tz=26), dur=4.0)],
      sfx=[["s_riser", 0.5, 0.25]], look="sj_dawn"),
    # 1 백 년째 마을을 지켜 온 거대한 몬스터, 산지기다: 바위가 갈라지며 거대한 눈이 뜸 + 새떼 + 흔들림
    B("sj_village", {"me": [0, 6, 180]},
      do=[face("me", "sjg_stunned", "w3")],
      turkeys=[mon("m0", 0, MY, "sanjigi:sleep", SC, hide="w3"), mon("m1", 0, MY, "sanjigi:sleep:awake", SC, show="w3")],
      shots=[cam(0, -1.4 * SC, HEAD_EYE_Y, HEAD_EYE_Z, 34, 8, 4, 45, to=dict(dist=26), dur=3.0, shake=["w3", "w3+0.8"]),
             sh("w5", "me", "medium", "ground", 160, move="push")],
      sfx=[["s_rumble", "w3", 0.6], ["whoosh", "w3", 0.4]],
      fx=[["dust", "w3", {"pos": [-1.4 * SC, HEAD_EYE_Y + 2, HEAD_EYE_Z + 4], "n": 10, "size": 2.0, "spread": 8.0}]],
      look="sj_dawn"),
    # 2 장마철마다 산사태가 쏟아지면, 산지기가 몸으로 막아 준다: 폭우 밤, 흙더미 -> 땅에서 솟은 팔이 막음
    B("sj_village", {"x500": [-6, 10, 180], "x501": [5, 11, 170]},
      do=[face("x500", "kg_fear"), face("x501", "shock"), pose("x500", "hands_on_head", "w2")],
      turkeys=[mon("m0", 0, MY, "sanjigi:sleep", SC),
               mon("arm", 0, -38, "sanjigi:arm", 2.6, z_keys=[[0, -32], ["w4", -32], ["w4+1.0", 0]])],
      props=[P("mud1", "mud_mound", -8, -70, 0, scale=2.2, path=[[0, -8, -80, 0, 6], ["w4+0.9", -6, -44, 0, 1]]),
             P("mud2", "mud_mound", 10, -75, 0, scale=2.0, path=[[0, 12, -85, 0, 8], ["w4+0.9", 10, -46, 0, 2]]),
             P("rain", "rain_sheet", 0, 18, 0, scale=1.0, path=[[0, 0, 18, 0, 6], [4.0, 0, 18, 0, -8]])],
      shots=[cam(0, 0, -45, 10, 60, 0, 8, 55, to=dict(dist=48), dur=4.0, shake=["w4", "w4+1.4"])],
      sfx=[["s_rumble", 0.2, 0.7], ["s_rumble", "w4", 0.9], ["s_thud", "w4+0.9", 0.8]],
      fx=[["flash", "w1", {}], ["dust", "w4+0.9", {"pos": [0, -40, 6], "n": 14, "size": 3.0, "spread": 14.0}]],
      look="sj_storm"),
    # 3 대신 매년 한 사람을 바쳐야 한다. 올라간 사람은 아무도 돌아오지 않았다: 제단 위 제비뽑기 통, 촌장, 군중
    B("sj_village", {"chief": [3.2, -9.5, 0], "me": [-3, 4, 180], "mom": [-1, 4.5, 180]},
      do=[face("chief", "smug"), face("me", "sjg_worry"), face("mom", "sjm_worry")],
      extra=[crowd(V_CROWD, POOL, faces=("kg_worry", "worried", "kg_fear", "sad"))],
      turkeys=[mon("m0", 0, MY, "sanjigi:sleep", SC, scale_keys=breathe())],
      props=[P("box", "lottery_box", 0, -9.5, 2.1)],
      shots=[sh(0, "prop:box", "medium", "chest", 15, move="push"), sh("w7", ["chief", "prop:box"], "medium", "chest", -20)],
      sfx=[["s_bell", 0.3, 0.3]], look="sj_overcast"),
    # 4 오 년 전엔, 우리 아빠였다: 세피아 회상, 아빠가 웃으며 손 흔들고 안개 속 산길로
    B("sj_slope", {"dad": [0.5, 3.0, 20]},
      do=[pose("dad", "wave", 0, "happy"), dict(who="dad", do="walk", to=[0.0, -1.5], at="w2")],
      shots=[cam(0, 0, 0, 3, 12, 0, 6, 50, to=dict(dist=16, tz=4), dur=3.0)],
      look="sj_sepia"),
    # 5 그리고 올해, 종이에 적힌 이름은… 우리 엄마였다: 촌장 손 종이 -> 엄마 얼굴
    B("sj_village", {"chief": [2.6, -8.0, 0], "mom": [-1.5, 4, 190], "me": [-3.5, 4.5, 170]},
      do=[hold("chief", "slip", 0), pose("chief", {"rarm.swing": 120, "rarm.raise": -10}, "w2", "smug"),
          face("mom", "sjm_stunned", "w5"), face("me", "sjg_stunned", "w5")],
      extra=[crowd(V_CROWD, POOL, faces=("shock", "kg_stunned", "worried"))],
      props=[P("box", "lottery_box", 0, -9.5, 2.1), P("bigslip", "slip_big", 2.4, -6.0, 6.2, show="w2", hide="w5")],
      shots=[sh(0, "chief", "medium", "chest", 10), sh("w2", "prop:bigslip", "close", "chest", 0, move="push"),
             sh("w5", "mom", "close", "chest", 0, punch="w5+0.05")],
      sfx=[["whoosh", "w2", 0.4], ["s_thud", "w5", 0.5]], look="sj_overcast"),
    # 6 다행이다… 우리 집이 아니라서: 고개 돌리는 마을 사람들
    B("sj_village", {"mom": [0, 2, 0], "me": [-2, 2.5, 20]},
      do=[face("mom", "sjm_worry"), face("me", "sjg_fear")],
      extra=[crowd([(-5, 6, 160), (5, 6, 200), (-7, 1, 100), (7, 1, 260), (-4, -3, 40), (4, -3, -40)], POOL,
                   faces=("kg_regret", "worried", "sus", "kg_cold"), poses=(None, "arms_crossed"))],
      shots=[sh(0, ["mom", "me"], "medium", "chest", 0, move="pull"), sh("w1", "mom", "close", "chest", -15, move="push")],
      look="sj_overcast"),
    # 7 엄마는 울지 않았다. 조용히 짐을 싸고 도시락을 세 개 쌌다: 호롱불 부엌, 도시락 세 개 클로즈업
    B("sj_kitchen", {"mom": [0.5, 1.8, 180], "me": [-4, 3, 140]},
      do=[pose("mom", PACK, 0, "sjm_neutral"), face("me", "sjg_worry")],
      props=[P("dosi", "dosirak3", 0, 0.5, 1.15, yaw=0)],
      shots=[sh(0, "mom", "medium", "chest", 20), sh("w5", "prop:dosi", "close", "chest", 10, move="push")],
      look="sj_lamp"),
    # 8 엄마, 왜 세 개야?
    B("sj_kitchen", {"me": [-2, 2.5, 120], "mom": [1.5, 1.5, 230]},
      do=[face("me", "sjg_sus"), face("mom", "sjm_neutral")],
      props=[P("dosi", "dosirak3", 0, 0.5, 1.15)],
      shots=[sh(0, "me", "close", "chest", 20, move="push")], look="sj_lamp"),
    # 9 산 위는, 배가 많이 고프거든
    B("sj_kitchen", {"me": [-2, 2.5, 120], "mom": [1.5, 1.5, 230]},
      do=[face("mom", "sjm_tearsmile"), face("me", "sjg_worry")],
      props=[P("dosi", "dosirak3", 0, 0.5, 1.15)],
      shots=[sh(0, "mom", "close", "chest", -20, move="push")], look="sj_lamp"),
    # 10 다음 날 새벽, 몰래 엄마를 따라 산을 올랐다: 보따리 멘 엄마, 나무 뒤 소녀 (뒤에서 따라가는 카메라)
    B("sj_slope", {"momp": [0, 9, 180], "me": [-3.5, 17, 170]},
      do=[dict(who="momp", do="walk", to=[0, -1.0], at=0.2), face("me", "sjg_determined"),
          dict(who="me", do="walk", to=[-2.0, 8.5], at="w3")],
      shots=[cam(0, -2, 10, 2.5, 9, 10, 6, 55, to=dict(ty=4, dist=11), dur=4.0)], look="sj_dawn"),
    # 11 산 중턱에는 누가 파낸 듯한 구멍들: 바위 벽 구멍, 안쪽 호박색 빛
    B("sj_slope", {"me": [4.5, -1, 250]},
      do=[face("me", "sjg_fear")],
      shots=[cam(0, 7.4, -14, 3.6, 7, -80, 4, 50, to=dict(ty=-24, tz=4.2), dur=4.0)],
      sfx=[["s_rumble", 0.5, 0.2]], look="sj_dawn"),
    # 12 정상에 닿자 땅이 울리더니… 산 전체가 일어섰다: ★ 극단적 로우앵글 틸트업, 엄마와 소녀는 개미만
    B("sj_summit", {"momp": [0.5, -3, 180], "me": [-3, 3, 180]},
      do=[face("me", "sjg_stunned", "w3"), pose("me", LOOK_UP, "w4"), pose("momp", LOOK_UP, "w4", "sjm_stunned")],
      turkeys=[mon("st", 0, SUM_Y, "sanjigi:breath", SUM_SC, z_keys=[[0, -62], ["w3", -62], ["w3+3.2", 0]])],
      shots=[cam(0, -1, -6, 2.5, 12, 15, 4, 55, shake=["w2", "w3"]),
             cam("w3", 0, -40, 8, 44, 0, -4, 70, to=dict(tz=58, el=-48), dur=4.0, shake=["w3", "w3+3.2"])],
      sfx=[["s_rumble", "w1", 0.8], ["s_rumble", "w3", 1.0], ["s_riser", "w3", 0.5]],
      fx=[["dust", "w3+0.5", {"pos": [0, -36, 3], "n": 16, "size": 3.5, "spread": 22.0}],
          ["dust", "w3+2.0", {"pos": [0, -40, 12], "n": 12, "size": 3.0, "spread": 20.0}]], look="sj_dawn"),
    # 13 산지기가 입을 열자, 엄마가 스스로 걸어 들어갔다: 머리를 숙여 입을 벌림 (주황빛, 김), 엄마 뒷모습
    B("sj_summit", {"momp": [0, 0, 180], "me": [-3, 6, 190]},
      do=[dict(who="momp", do="walk", to=[0, -8.5], at="w2"), face("me", "sjg_fear")],
      turkeys=[mon("bow", 0, BOW_Y, "sanjigi:bow:shut", SUM_SC, hide="w1"),
               mon("bowo", 0, BOW_Y, "sanjigi:bow:open", SUM_SC, show="w1")],
      shots=[cam(0, 0, -8, 4, 22, 0, 2, 60, to=dict(dist=17), dur=4.5)],
      sfx=[["s_rumble", "w1", 0.6], ["whoosh", "w1", 0.3]], look="sj_dawn"),
    # 14 엄마! 안 돼!: 소녀가 돌을 들고 닫히는 입 속으로 몸을 던짐
    B("sj_summit", {"me": [-1, 4, 180]},
      do=[face("me", "sjg_scream"), pose("me", SCREAM_RUN, 0), dict(who="me", do="run", to=[0, -8.5], at=0.4)],
      turkeys=[mon("bowo", 0, BOW_Y, "sanjigi:bow:open", SUM_SC, hide=1.6), mon("bow", 0, BOW_Y, "sanjigi:bow:shut", SUM_SC, show=1.6)],
      shots=[sh(0, "me", "close", "chest", 0, punch=0.05), cam(0.5, -1, -2, 3, 16, 20, 4, 60, to=dict(dist=20), dur=1.5)],
      sfx=[["whoosh", 0.4, 0.6], ["s_thud", 1.6, 0.9]], look="sj_dawn"),
    # 15 입 속은 어둡지 않았다. 빛나는 버섯 길 끝에… 마을이 있었다: 1인칭 터널 전진 -> 동굴 마을 와이드 리빌
    B("sj_cave", {"me": [0, 4, 180], "mom": [2, 3, 180]},
      do=[face("me", "sjg_amazed"), face("mom", "sjm_neutral")],
      shots=[cam(0, 0, 76, 3.2, 10, 0, 2, 70, to=dict(ty=34), to_at="w5"),
             cam("w6", 0, -4, 12, 30, 0, 12, 60, to=dict(dist=60, tz=16), dur=4.0)],
      sfx=[["s_riser", "w4", 0.4], ["s_chime", "w6", 0.5]], look="sj_cave"),
    # 16 그동안 바쳐진 사람들이 전부 살아 있었다
    B("sj_cave", {"me": [0, 6, 180], "mom": [2, 5, 180]},
      do=[face("me", "sjg_amazed"), face("mom", "sjm_happy")],
      extra=[crowd([(-8, -4, 20), (-4, -7, 0), (4, -7, 0), (8, -4, -20), (-11, -9, 20), (11, -9, -20), (0, -11, 0)], POOL,
                   faces=("kg_cheer", "joy", "happy", "kg_tearsmile"), poses=("wave", None, "both_arms_up"), at="w1")],
      shots=[cam(0, 0, -6, 3, 20, 180, 8, 55, to=dict(dist=16), dur=4.0)], look="sj_cave"),
    # 17 …우리 딸, 많이 컸구나: 사람들 사이에서 걸어 나오는 아빠
    B("sj_cave", {"dad": [0, -6, 0], "me": [0, 3, 180]},
      do=[dict(who="dad", do="walk", to=[0, 0.5], at=0.1), face("dad", "kg_tearsmile"), face("me", "sjg_tearsmile", "w1")],
      extra=[crowd([(-5, -8, 20), (5, -8, -20), (-8, -4, 30), (8, -4, -30)], POOL, faces=("kg_tearsmile", "happy"))],
      shots=[sh(0, "dad", "medium", "chest", 0), sh("w1", "me", "close", "chest", 0, move="push")], look="sj_cave"),
    # 18 산지기는 사람을 먹은 게 아니었다. 숨겨 준 거였다: 바깥에서 본 눈, 따뜻하게 깜빡
    B("sj_summit", {},
      turkeys=[mon("st", 0, SUM_Y, "sanjigi:breath", SUM_SC, hide="w6"), mon("sh", 0, SUM_Y, "sanjigi:shut", SUM_SC, show="w6", hide="w6+0.35"),
               mon("st2", 0, SUM_Y, "sanjigi:breath", SUM_SC, show="w6+0.35")],
      shots=[cam(0, 0, SUM_Y + 11.2 * SUM_SC, 9.3 * SUM_SC, 40, 0, 2, 45, to=dict(dist=30), dur=5.0)],
      sfx=[["s_chime", "w6", 0.4]], look="day"),
    # 19 산 중턱 구멍들, 전부 촌장 짓이야
    B("sj_cave", {"mom": [1, 1, 160], "me": [-1.2, 1.6, 200]},
      do=[face("mom", "sjm_determined"), pose("mom", HAND_SHOULDER, 0), face("me", "sjg_stunned")],
      shots=[sh(0, ["mom", "me"], "medium", "chest", 10, move="push")], look="sj_cave"),
    # 20 호박석은 도시에 팔면 금보다 비쌌다: 푸른 밤, 촌장이 횃불 들고 곡괭이질, 상인에게 넘기고 금화 자루
    B("sj_slope", {"chief": [5.6, -1.5, 270], "merchant": [3, 4, 200]},
      do=[hold("chief", "pickaxe", 0), pose("chief", DIG, 0.2, "kg_smirk"), pose("chief", DIG_DOWN, 0.7),
          pose("chief", DIG, 1.2), pose("chief", DIG_DOWN, 1.7), face("merchant", "smug"),
          dict(who="merchant", do="walk", to=[4.2, 1.2], at="w3")],
      props=[P("cart", "merchant_cart", 0.5, 6.5, 0, yaw=90), P("sack", "gold_sack", 4.6, 1.0, 0, show="w4"),
             P("tor", "torch", 7.0, 1.2, 1.0, yaw=0), P("amb", "amber_one", 6.2, -1.0, 0.5)],
      shots=[sh(0, "chief", "medium", "chest", -30), sh("w3", ["chief", "merchant"], "medium", "chest", 20)],
      sfx=[["s_thud", 0.7, 0.4], ["s_thud", 1.7, 0.4], ["s_coin", "w4", 0.5]], look="sj_bluenight"),
    # 21 촌장은 밤마다 산지기의 몸을 캐냈고, 그걸 본 사람은 다음 해 제비뽑기에 뽑혔다: 나무 뒤 아빠 -> 이름 종이 넣는 손
    B("sj_village", {"dad": [-13, -6, 140], "chief": [2.5, -8.5, 90]},
      do=[face("dad", "kg_stunned"), hold("chief", "slip", "w4"), pose("chief", {"rarm.swing": 75, "rarm.raise": 20}, "w6", "kg_smirk")],
      props=[P("box", "lottery_box", 0, -9.5, 2.1), P("tor", "torch", 4.0, -7.0, 0.0)],
      shots=[sh(0, "dad", "medium", "chest", 30), sh("w5", "prop:box", "close", "high", 0, move="push")],
      sfx=[["whoosh", "w5", 0.2]], look="sj_bluenight"),
    # 22 몸이 파일수록 산지기는 약해졌고, 산사태는 해마다 마을 가까이: 높은 와이드, 흙더미가 차례로 다가옴
    B("sj_village", {},
      turkeys=[mon("m0", 0, MY, "sanjigi:sleep:mined", SC)],
      props=[P("mudA", "mud_mound", 0, -78, 0, scale=2.0, show=0.3), P("mudB", "mud_mound", -6, -62, 0, scale=2.0, show="w4"),
             P("mudC", "mud_mound", 6, -46, 0, scale=2.0, show="w8")],
      shots=[cam(0, 0, -45, 2, 110, 0, 38, 50, to=dict(dist=95), dur=6.0)],
      sfx=[["s_rumble", 0.3, 0.3], ["s_rumble", "w4", 0.4], ["s_rumble", "w8", 0.5]], look="sj_overcast"),
    # 23 그날 오후, 산지기가 사라졌던 사람들을 등에 태우고 마을로 내려왔다: 걸음마다 한 박자 늦은 쿵
    B("sj_village", {"x600": [-3, 6, 180], "x601": [3, 6, 180], "chief": [8, 2, 200]},
      do=[face("x600", "shock"), face("x601", "kg_stunned"), face("chief", "kg_fear"), pose("x600", "hands_on_head", "w4")],
      extra=[crowd(arc(-16, 8, -8, 14, yaw=-160) + arc(8, 14, 16, 8, yaw=160), POOL, faces=("shock", "kg_stunned", "kg_fear"))],
      turkeys=[mon("walk", 0, -170, "sanjigi:healed", 4.0, walk=[[0.2, 0, -62]], speed=14.0)],
      shots=[cam(0, 0, -60, 14, 60, 0, -6, 55, to=dict(tz=24), dur=6.0, shake=["w2", "w2+0.5"]),
             sh("w8", ["x600", "x601"], "medium", "ground", 10)],
      sfx=[["s_thud", 0.8, 0.8], ["s_thud", 1.9, 0.8], ["s_thud", 3.0, 0.8], ["s_thud", 4.1, 0.8], ["s_chime", "w8", 0.3]],
      look="day"),
    # 24 제비뽑기 통에선 미리 적힌 이름들이, 촌장 창고에선 산더미 같은 호박석이: 종이 비 + 호박석 와르르 + 촌장 굳음
    B("sj_village", {"mom": [-2, -6, 0], "chief": [3, -4, 220]},
      do=[pose("mom", "both_arms_up", 0.2, "sjm_determined"), face("chief", "kg_stunned", "w4")],
      extra=[crowd(V_CROWD, POOL, faces=("shock", "kg_sneer", "kg_rage"), poses=("point", None), at="w4")],
      props=[P("box", "lottery_box", 0, -9.5, 2.1),
             P("rainp", "slips_rain", 0, -7, 9, path=[[0.2, 0, -7, 0, 10], [3.0, 0, -7, 40, 0.2]]),
             P("amber", "amber_pile", 6, -2, 0, scale=1.6, show="w5")],
      shots=[cam(0, 0, -7, 5, 18, 0, 8, 55), sh("w5", "prop:amber", "medium", "chest", -20, move="push"),
             sh("w8", "chief", "close", "chest", 0, punch="w8+0.05")],
      sfx=[["whoosh", 0.2, 0.5], ["s_coin", "w5", 0.7], ["s_thud", "w8", 0.5]], look="day"),
    # 25 그날 밤 큰비, 촌장은 남은 호박석을 챙겨 혼자 산으로: 폭우, 번개, 보따리 멘 촌장이 뒤돌아봄
    B("sj_village", {"chief": [6, 8, 180]},
      do=[hold("chief", "gold_sack", 0), face("chief", "kg_fear"), dict(who="chief", do="run", to=[2, -16], at="w4")],
      props=[P("rain", "rain_sheet", 0, 14, 0, path=[[0, 0, 14, 0, 6], [5.0, 0, 14, 0, -8]]), P("tor", "torch", 8, 6, 0)],
      shots=[sh(0, "chief", "medium", "chest", 20), cam("w4", 0, -4, 3, 22, 0, 6, 55)],
      sfx=[["s_rumble", 0.3, 0.4]], fx=[["flash", "w2", {}], ["flash", "w6", {}]], look="sj_storm"),
    # 26 자기가 파낸, 구멍투성이 비탈 위로: 발밑에 금이 쩍쩍
    B("sj_slope", {"chief": [5.2, 2, 200]},
      do=[hold("chief", "torch", 0), dict(who="chief", do="walk", to=[5.4, -1.5], at=0.2), face("chief", "kg_grit")],
      props=[P("rain", "rain_sheet", 0, 8, 0, path=[[0, 0, 8, 0, 6], [4.0, 0, 8, 0, -8]])],
      shots=[cam(0, 6.5, -6, 3, 9, -40, -10, 60, to=dict(dist=7), dur=3.0)],
      sfx=[["s_crack", 1.0, 0.6], ["s_crack", 1.8, 0.6]], fx=[["flash", 0.3, {}]], look="sj_storm"),
    # 27 산사태: 산지기는 마을을 막았지만, 촌장이 판 비탈까지는 막을 수 없었다
    B("sj_village", {},
      turkeys=[mon("m0", 0, MY, "sanjigi:sleep:mined:awake", SC),
               mon("arm", -14, -40, "sanjigi:arm", 2.6, z_keys=[[0, -32], [0.4, -32], [1.4, 0]])],
      props=[P("mudL", "mud_mound", -14, -80, 0, scale=2.2, path=[[0, -14, -85, 0, 8], [1.6, -14, -46, 0, 1]]),
             P("tor", "torch", 32, -58, 2.0, hide="w8"),
             P("mudR", "mud_mound", 38, -90, 0, scale=2.6, path=[[0, 40, -100, 0, 14], ["w7", 40, -100, 0, 14], ["w8+0.6", 32, -56, 0, 0]]),
             P("rain", "rain_sheet", 0, 20, 0, path=[[0, 0, 20, 0, 6], [6.0, 0, 20, 0, -8]])],
      shots=[cam(0, 6, -52, 8, 80, 0, 10, 55, shake=[0.2, 1.8]),
             cam("w7", 32, -58, 3, 24, 20, 6, 50, shake=["w8", "w8+0.8"])],
      sfx=[["s_rumble", 0.1, 1.0], ["s_thud", 1.4, 0.9], ["s_rumble", "w7", 1.0], ["s_thud", "w8+0.5", 0.9]],
      fx=[["flash", 0.1, {}], ["dust", 1.4, {"pos": [-14, -42, 8], "n": 14, "size": 3.0, "spread": 12.0}],
          ["dust", "w8+0.5", {"pos": [32, -56, 3], "n": 12, "size": 3.0, "spread": 10.0}]], look="sj_storm"),
    # 28 다음 날 아침, 무너진 흙 위엔 호박석 몇 개와 갓 하나만: 정적
    B("sj_slope", {},
      props=[P("mud", "mud_mound", 5, -6, 0, scale=1.4), P("few", "amber_few", 2.6, 2.0, 0.1), P("gat", "gat_ground", 0.6, 3.0, 0.0, yaw=30)],
      shots=[cam(0, 1.8, 2.6, 0.5, 6, 20, 18, 45, to=dict(dist=4.5), dur=5.0)],
      sfx=[["s_drip", 1.0, 0.3], ["s_drip", 2.6, 0.3]], look="sj_dawn"),
    # 29 그 뒤로 아무도 바치지 않는다. 대신 해마다 밥 한 상: 축제, 상처가 아문 산지기 앞 잔칫상
    B("sj_village", {"me": [-2, 0, 180], "mom": [1, 0.5, 180], "dad": [3, 1, 180]},
      do=[pose("me", CHEER, "w4", "sjg_joy"), face("mom", "sjm_joy"), face("dad", "joy")],
      extra=[crowd(arc(-16, 2, -8, -6, yaw=-160) + arc(8, -6, 16, 2, yaw=160), POOL, faces=("joy", "kg_cheer", "happy"),
                   poses=("both_arms_up", None, "wave"))],
      turkeys=[mon("m", 0, -62, "sanjigi:healed:breath", 4.0)],
      props=[P("feast", "feast_table", 0, -12, 0, scale=1.6)] + [P("lp%d" % i, "lantern_pole", x, -8, 0) for i, x in enumerate((-12, -6, 6, 12))],
      shots=[cam(0, 0, -20, 10, 46, 0, 4, 55, to=dict(dist=36, tz=18), dur=6.0)],
      sfx=[["s_chime", 0.3, 0.4], ["s_bell", "w4", 0.3]], look="sj_sunset"),
    # 30 그리고 우리 집 식탁에는, 오 년 만에 숟가락이 세 개: 노을 저녁, 세 가족, 멀리 산지기 눈이 한 번 깜빡
    B("sj_village", {"me": [-1.2, 5.8, 200], "mom": [1.4, 5.6, 150], "dad": [0, 3.0, 0]},
      do=[face("me", "sjg_happy"), face("mom", "sjm_happy"), face("dad", "happy")],
      turkeys=[mon("m0", 0, MY, "sanjigi:sleep:awake:healed", SC, hide="w6"), mon("m1", 0, MY, "sanjigi:sleep:healed", SC, show="w6", hide="w6+0.3"),
               mon("m2", 0, MY, "sanjigi:sleep:awake:healed", SC, show="w6+0.3")],
      props=[P("soban", "soban3", 0, 5.0, 0)],
      shots=[sh(0, "prop:soban", "close", "high", 0, move="push"), cam("w4", 0, -20, 8, 44, 0, 4, 50, to=dict(dist=80, tz=20), dur=5.0)],
      sfx=[["s_chime", "w6", 0.4]], look="sj_sunset"),
]
CAST.update({"x500": "sj_farmer", "x501": "sj_villager_w", "x600": "sj_man", "x601": "sj_granny"})
assert len(BEATS) == len(LINES), (len(BEATS), len(LINES))

