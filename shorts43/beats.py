# -*- coding: utf-8 -*-
# 43편 (레벨 1만 뽑는 길드) 장면 연출. build_clip.py 가 exec 로 읽음. 앞마당 lg_yard, 들판 lg_field, 숲 lg_forest


def solo(at, who, size=0.47, az=4, el=0, fov=52, amount=0.08, **kw):
    size *= 0.82 if who in ("gd",) else 0.88          # 팔이 화면 끝에서 안 잘리게
    return sh(at, who, size * 1.30, "chest", az, el=el, fov=fov, move="push", amount=amount, **{**W, **kw})      # 휴대폰에서 얼굴이 잘 보이게


def duo(at, who, size=0.36, az=0, el=4, fov=52, amount=0.06, **kw):
    return sh(at, who, size * 1.08, "chest", az, el=el, fov=fov, move="push", amount=amount, **{**W, **kw})


def lie(who, yaw=90, z=0.0, at=-1.0):
    return dict(who=who, do="lie", at=at, yaw=yaw, z=z)


def seat(who, on, at=-3.0):
    return dict(who=who, do="sit", on=on, at=at, sway=0.2, slow=3.0)


BIG = mk("cv", 0.0, 5.2, 0.7, 6.8, 6.6)                                                  # 클로즈업 소품 틀
PULL = {"rarm.swing": -34, "rarm.raise": 8, "larm.swing": 12, "torso.pitch": 6}            # 얼음 상자를 뒤로 끌기
HOLDB = {"rarm.swing": 74, "rarm.raise": -38, "larm.swing": 60, "larm.raise": -34, "head.nod": 8}
GIVEB = {"rarm.swing": 72, "rarm.raise": -4, "larm.swing": 14, "head.nod": 8}
OPENW = {"arms.swing": (14, 14), "arms.raise": (58, 58), "head.nod": -6}                  # 두 팔 활짝 (허리 높이)
PRAY = {"arms.swing": (60, 60), "arms.raise": (-28, -28), "head.nod": 4}
REACH = {"arms.swing": (74, 74), "arms.raise": (4, 4), "torso.pitch": 4}
BENDH = {"torso.pitch": 14, "head.nod": 12, "rarm.swing": 62, "rarm.raise": -10}
HEARTH = {"rarm.swing": 60, "rarm.raise": -34, "head.nod": 8}                             # 가슴에 손
WEARY = {"torso.pitch": 10, "head.nod": 12, "arms.swing": (10, 10)}
WAVEH = {"rarm.swing": 14, "rarm.raise": 108, "head.tilt": 6}
WAVEH2 = {"rarm.swing": 14, "rarm.raise": 84, "head.tilt": 6}
WADDLE_A = {"torso.roll": 5, "arms.swing": (14, 14), "arms.raise": (34, 34)}
WADDLE_B = {"torso.roll": -5, "arms.swing": (14, 14), "arms.raise": (34, 34)}

CARRY = {"rarm.swing": 90, "rarm.raise": 2, "larm.swing": 12, "larm.raise": 8, "head.nod": 2}      # 바구니를 앞으로 들어 똑바로 매달리게
TIPTOE = {"arms.swing": (34, 34), "arms.raise": (34, 34), "torso.pitch": 10, "head.nod": -4}
COCKY = {**ARMS_X}
HAIRFLIP = {"rarm.swing": 120, "rarm.raise": 34, "larm.swing": -10, "larm.raise": 30, "head.nod": -8, "head.tilt": 6}
NOPE = {"arms.swing": (52, 52), "arms.raise": (22, 22), "torso.pitch": -2}
NOPE2 = {"arms.swing": (52, 52), "arms.raise": (-6, -6), "torso.pitch": -2}
BELLY0 = {"rarm.swing": 46, "rarm.raise": -46, "larm.swing": 46, "larm.raise": -46, "head.nod": 14, "torso.pitch": 6}
BELLY1 = {"rarm.swing": 50, "rarm.raise": -48, "larm.swing": 50, "larm.raise": -48, "head.nod": 18, "torso.pitch": 11}
EAT = {"rarm.swing": 92, "rarm.raise": -42, "larm.swing": 62, "larm.raise": -34, "head.nod": 6}
SNEAKP = {"arms.swing": (56, 56), "arms.raise": (-10, -10), "torso.pitch": 10, "head.nod": 2}
FULL = lambda x=0.0, y=-3.0, z=0.0, w=9.0, h=10.0: mk("cv", x, y, z, w, h)

TALKH = {"arms.swing": (24, 24), "arms.raise": (10, 10)}
HOLDUP = {"arms.swing": (6, 6), "arms.raise": (146, 146), "head.nod": -4}                # 두 팔로 천장 받치기
HANDS = {"rarm.swing": 30, "rarm.raise": 26, "larm.swing": 10, "head.nod": 6}              # 옆 사람 손 잡기
STIFF = {"arms.swing": (4, 4), "arms.raise": (4, 4)}                                       # 가만히 선 인형
CANH = {"rarm.swing": 78, "rarm.raise": -14, "larm.swing": 12, "head.nod": 6}
NOTE = {"arms.swing": (66, 66), "arms.raise": (-16, -16), "head.nod": 12}
PRESSD = {"arms.swing": (88, 88), "arms.raise": (4, 4), "torso.pitch": 12, "head.nod": 8}  # 문을 두 손으로 막기

STILL = {"arms.swing": (3, 3), "arms.raise": (5, 5)}
CARRYM = {"arms.swing": (62, 62), "arms.raise": (-14, -14), "head.nod": 2}                # 작은 측정기를 두 손으로 안기
CANDLE = {"rarm.swing": 78, "rarm.raise": 4, "larm.swing": 8, "head.nod": 4}               # 촛불을 옆으로 들기
PALM = {"rarm.swing": 92, "rarm.raise": 16, "larm.swing": 6, "head.nod": -2}               # 손 얹기
EFFORT = {"arms.swing": (84, 84), "arms.raise": (12, 12), "torso.pitch": 8, "head.nod": 6}  # 있는 힘껏
EFFORT2 = {"arms.swing": (90, 90), "arms.raise": (16, 16), "torso.pitch": 11, "head.nod": 8}
CASTW = {"rarm.swing": 96, "rarm.raise": 2, "larm.swing": -16, "torso.twist": -10, "lleg.swing": 14, "rleg.swing": -12}
GIVEH = {"rarm.swing": 86, "rarm.raise": -2, "larm.swing": 8, "head.nod": -10}
ROUNDCV = mk("cv", 0.0, 5.0, 0.0, 6.0, 6.0)                                                 # 측정기 클로즈업 틀


def still(*who):
    return [pose(w, STILL, 0, keep=True) for w in who]


CZ = {}          # 클로즈업 소품별 카메라 높이 보정


def close(prop, name="cl", w=6.9, h=6.0, z=0.0, size=0.56, el=2, delay=None, pz=0.0, **kw):
    """클로즈업 소품 하나와 카메라."""
    z = CZ.get(prop, z) + pz
    return dict(props=[P(prop, 0.0, 5.0, pz, name=name, **({} if delay is None else {"delay": delay})), mk("cv", 0.0, 5.0, z, w, h)], shots=[vshot(0, size=size, el=el, **kw)])


# ---- 40편 자세와 자리
BEHIND = {"arms.swing": (-30, -30), "arms.raise": (-6, -6), "head.nod": -8, "torso.pitch": -4}      # 뒷짐
SOB = {"arms.swing": (118, 118), "arms.raise": (-34, -34), "head.nod": 14, "torso.pitch": 10}
GRAB = {"arms.swing": (86, 86), "arms.raise": (-10, -10), "torso.pitch": 14, "head.nod": 4}          # 앞사람 잡아당기기
GRAB2 = {"arms.swing": (62, 62), "arms.raise": (-6, -6), "torso.pitch": -6, "head.nod": 4}
TURNW = {"arms.swing": (92, 92), "arms.raise": (26, 26), "torso.pitch": 6}                           # 큰 바퀴 잡기
TURNW2 = {"arms.swing": (104, 78), "arms.raise": (20, 20), "torso.pitch": 6, "torso.twist": 10}
PUSH1 = {"rarm.swing": 88, "rarm.raise": 2, "larm.swing": 6, "head.nod": -2}                          # 한 손가락으로 밀기
LISTEN2 = {"rarm.swing": 100, "rarm.raise": 62, "larm.swing": 12, "head.tilt": 10}                     # 귀 옆에 손 (눈을 안 가리게)
LISTEN = {"rarm.swing": 136, "rarm.raise": 30, "larm.swing": 12, "head.tilt": 10}                     # 귀에 손
NOTEH = {"arms.swing": (60, 60), "arms.raise": (-22, -22), "head.nod": 14}                            # 공책에 적기
TIRED = {"arms.swing": (18, 18), "arms.raise": (6, 6), "torso.pitch": 12, "head.nod": 16}
HOLDB2 = {"arms.swing": (84, 84), "arms.raise": (0, 0), "head.nod": 2}                            # 봉투를 두 손으로
BUNH = {"rarm.swing": 78, "rarm.raise": -20, "larm.swing": 10, "head.nod": 2}                         # 찐빵 한 손
KNIT1 = {"arms.swing": (85, 85), "arms.raise": (0, 0), "head.nod": 8, "lleg.swing": 90, "rleg.swing": 90}
KNIT2 = {"arms.swing": (81, 89), "arms.raise": (0, 0), "head.nod": 8, "lleg.swing": 90, "rleg.swing": 90}
YELL1 = {"arms.swing": (78, 52), "arms.raise": (14, 14), "torso.pitch": 4}                            # 얼굴을 안 가리게 주먹 흔들기
YELL2 = {"arms.swing": (52, 78), "arms.raise": (14, 14), "torso.pitch": 6}

def st(*w):
    return still(*w)


def ps(who, p):
    return pose(who, p, 0, keep=True)


# ---- 43편 자리와 자세
YD, YK, YF = "lg_yard_day", "lg_yard_dusk", "lg_yard_fest"
FD, FS, FG = "lg_field_day", "lg_field_storm", "lg_field_gold"
OO, OD = "lg_forest_old", "lg_forest_dark"
TWOH = {"arms.swing": (66, 66), "arms.raise": (0, 0), "head.nod": 2}                  # 두 손으로 앞에 들기 (얼굴을 안 가리게 낮게)
ONEH = {"rarm.swing": 80, "rarm.raise": 14, "larm.swing": 8, "head.nod": 2}
OPENS = {"arms.swing": (24, 24), "arms.raise": (46, 46), "head.nod": -4}
STOPH = {"rarm.swing": 88, "rarm.raise": 26, "larm.swing": 8}                         # 손바닥 펴 막기
PTR = {"rarm.swing": 72, "rarm.raise": 36, "larm.swing": 8, "head.nod": -2}           # 옆을 가리키기
SWUP = {"rarm.swing": 20, "rarm.raise": 118, "larm.swing": 10, "head.nod": -4}        # 칼을 옆으로 높이
RPSA = {"rarm.swing": 96, "rarm.raise": 6, "larm.swing": 8, "head.nod": 2}
RPSB = {"rarm.swing": 62, "rarm.raise": 4, "larm.swing": 8, "head.nod": 4}
PETH = {"arms.swing": (70, 70), "arms.raise": (-8, -8), "torso.pitch": 16, "head.nod": 14}
RISEH = {"head.nod": -22, "torso.pitch": -4, "arms.swing": (12, 12), "arms.raise": (12, 12)}   # 올려다보기
BACKLOOK = {"head.nod": -14, "arms.swing": (6, 6), "arms.raise": (8, 8)}


def lv(n, x, y, tall, name=None, dz=0.85, **kw):
    """머리 위 레벨 표지."""
    return P("lg_lv%s" % n, x, y, 5.0 * tall + dz, name=name or "lv%s_%d" % (n, int(x * 10)), **kw)


def Y(place, look=YD, props=(), **kw):
    return B("lg_yard", place, look=look, props=list(props), **kw)


def F(place, look=FD, props=(), **kw):
    return B("lg_field", place, look=look, props=list(props), **kw)


def O_(place, look=OO, props=(), **kw):
    return B("lg_forest", place, look=look, props=list(props), **kw)


def C(prop, look=YD, set_="lg_yard", extra=(), **kw):
    """클로즈업 장면."""
    sfx, text = kw.pop("sfx", ()), kw.pop("text", None)
    late = kw.pop("late", None)
    c = close(prop, **kw)
    if late:
        c["props"][0].update(delay=late, show=-1.0)
    return B(set_, {}, look=look, props=[*extra, *c["props"]], shots=c["shots"], sfx=sfx, **(dict(text=text) if text else {}))


def mong(kind="", x=0.0, y=0.0, scale=1.0, yaw=0, name="mg", z=0.0, **kw):
    """몽실이. keys=[(t, x, y, yaw, scale), ...] 이면 움직이며 크기도 바뀜."""
    keys = kw.pop("keys", None)
    d = P("lg_mong" + ("_" + kind if kind else ""), x, y, z, name=name, yaw=yaw, scale=scale, **kw)
    if keys:
        d["path"] = [[t, px, py, w, z, 0, s] for t, px, py, w, s in keys]
    return d


def V(size=0.66, el=3, fov=53, **kw):
    size *= 0.9 if size <= 0.70 else 0.94
    return [vshot(0, size=size, el=el, fov=fov, **kw)]


HILL = -30.0                                                                                # 산만 한 괴물 자리
HOUSE, MOUNT = 5.6, 14.0

BEATS = [
    # 1 나는, 레벨 일이다. / 그래서, 합격했다.
    Y({"cd": [0.0, 4.4, 0]}, YD, [lv(1, 0.0, 4.4, 0.90), FULL(0.0, 4.4, -1.0, 4.8, 7.0)], text="나는, 레벨 일이다.",
      do=[fc("cd", "smile"), *ramp("cd", STILL, HEARTH, "w0", 0.0)],
      shots=V(0.72, 10, 50), sfx=[["lg_num", 0.1, 0.5], ["lg_bird", 0.0, 0.3]]),
    Y({"cd": [0.0, 4.6, 0]}, YD, [P("lg_in", 0.0, 6.6, 2.5, name="st", scale=0.72), P("vt_conf", 0.0, 2.0, 0.0, name="cf"), FULL(0.0, 4.6, -2.9, 6.4, 8.2)], text="그래서, 합격했다.",
      do=[fc("cd", "joy"), *ramp("cd", STILL, SIDE_UP, "w0", 0.0)],
      shots=V(0.72, 1, 50), sfx=[["lg_stamp", 0.15, 0.6], ["lg_ok", 0.3, 0.5]]),
    # 2 레벨 2 지원자
    Y({"v2": [0.0, 4.2, 0]}, YD, [lv(2, 0.0, 4.2, 1.02), FULL(0.0, 4.2, -1.0, 4.8, 7.2)],
      do=[fc("v2", "proud"), *ramp("v2", STILL, HEARTH, "w0", 0.0)],
      shots=V(0.72, 10, 50), sfx=[["lg_num", 0.0, 0.5]]),
    # 3 할머니: 레벨 이? / 너무 높아. 탈락.
    Y({"gm": [0.0, 4.8, 0]}, YD, text="레벨 이?",
      do=[fc("gm", "suspicious"), *st("gm")],
      shots=[solo(0, "gm", 0.56, 4, 0, amount=0.14)], sfx=[["lg_ask", 0.0, 0.5]]),
    Y({"v2": [0.0, 4.2, 0]}, YD, [lv(2, 0.0, 4.2, 1.02), P("lg_out", 0.0, 6.4, 2.8, name="st", delay=0.75, scale=0.74), FULL(0.0, 4.2, -2.7, 6.2, 8.2)], text="너무 높아. 탈락.",
      do=[fc("v2", "shock"), *ramp("v2", STILL, NOPE, "w0", 0.0)],
      shots=V(0.72, 10, 50), sfx=[["lg_stamp", 0.9, 0.65], ["lg_no", 1.0, 0.45]]),
    # 4 여기는 새싹 길드. / 레벨 일만 뽑는, 꼴찌 길드다.
    Y({"g1": [2.9, 3.4, 10], "g2": [0.3, 1.8, 0], "g3": [-2.9, 2.6, 350]}, YD, [FULL(0.0, 2.0, -2.6, 10.6, 10.4)], text="여기는 새싹 길드.",
      do=[*fcs("smile", "g1", "g2", "g3"), *shake("g1", WAVEH, WAVEH2, 0.0, 6, 0.3), *st("g2", "g3")],
      shots=V(0.80, 4, 54), sfx=[["lg_bird", 0.0, 0.5], ["lg_leaf", 0.3, 0.45]]),
    C("lg_c_poster", YD, w=7.6, h=7.0, z=-2.2, text="레벨 일만 뽑는, 꼴찌 길드다.", sfx=[["lg_boing", 0.9, 0.45]]),
    # 5 모두 레벨 일로 태어나고, / 뭐든 이기면, 레벨이 오른다.
    Y({"g1": [0.0, 4.6, 0]}, YD, [lv(1, 0.0, 4.6, 0.76), FULL(0.0, 4.6, -1.0, 4.6, 6.2)], text="뭐든 이기면,",
      do=[fc("g1", "happy"), ps("g1", TALKH)],
      shots=V(0.72, 10, 50), sfx=[["lg_num", 0.0, 0.5]]),
    C("lg_c_lv", YD, text="레벨이 오르는 세상이다.", w=8.0, h=7.0, sfx=[["lg_num", 0.02, 0.5], ["lg_num", 0.45, 0.5], ["lg_ding", 0.9, 0.5]]),
    # 6 그래서 우리 훈련은, / 지는 연습이다.
    Y({"cd": [0.0, 5.0, 0], "g2": [2.6, 2.8, 15], "g3": [-2.6, 2.8, 345]}, YD, [FULL(0.0, 3.8, 0.0, 8.2, 7.6)], text="그래서 우리 훈련은,",
      do=[*fcs("determined", "cd", "g2", "g3"), *ramp("cd", STILL, FIST, "w0", 0.0), ps("g2", STILL), ps("g3", STILL)],
      shots=V(0.70, 3), sfx=[["lg_drum", 0.0, 0.45]]),
    Y({"cd": [0.0, 4.6, 0]}, YD, [P("lg_hay", 1.9, 3.2, 0.0, name="hay"), FULL(0.0, 4.2, 0.0, 6.0, 5.6)], text="지는 연습이다.",
      do=[fc("cd", "dizzy"), dict(who="cd", do="sit", on="floor", at=-1.0, sway=0.2, slow=3.0), pose("cd", {"arms.swing": (20, 20), "arms.raise": (52, 52), "head.tilt": 8}, 0, keep=True)],
      shots=V(0.70, 6, 50), sfx=[["lg_hay", 0.0, 0.6], ["lg_boing", 0.3, 0.45]]),
    # 7 할머니: 가위바위보도, 져라. / 달리기도, 져라.
    Y({"gm": [0.0, 4.8, 0]}, YD, text="가위바위보도, 져라.",
      do=[fc("gm", "determined"), *ramp("gm", STILL, FIST, "w0", 0.0)],
      shots=[solo(0, "gm", 0.50, 4, 0, amount=0.12)], sfx=[["lg_ex", 0.0, 0.45]]),
    Y({"g3": [3.0, -0.8, 0], "cd": [0.0, 1.8, 0], "g1": [-3.1, -0.4, 0]}, YD, [FULL(0.0, 3.0, -0.6, 10.9, 8.2)], text="달리기도, 져라.",
      do=[*fcs("happy", "g3", "cd", "g1"), *[run(w, x, y, 0.0, pace=0.35, stop=False) for w, x, y in (("g3", 3.0, 1.6), ("cd", 0.0, 4.4), ("g1", -3.1, 2.0))]],
      shots=V(0.70, 3), sfx=[["lg_run", 0.0, 0.55]]),
    # 8 한 번이라도 이기면, / 바로 쫓겨난다.
    C("lg_c_rps", YD, pz=2.1, text="한 번이라도 이기면,", sfx=[["lg_whoosh", 0.0, 0.5], ["lg_ding", 0.4, 0.45]]),
    Y({"g3": [0.0, 1.0, 180], "gm": [2.6, 4.4, 200]}, YD, [lv(2, 0.0, 1.0, 1.05), FULL(0.4, 1.8, -1.0, 7.8, 8.2)], text="바로 쫓겨난다.",
      do=[ps("g3", TIRED), fc("gm", "determined"), ps("gm", {**PTR, "head.nod": 0})],
      shots=V(0.70, 10), sfx=[["lg_no", 0.0, 0.5], ["lg_step", 0.3, 0.4], ["lg_step", 0.8, 0.4]]),
    # 9 황금 길드장: 하하하. / 지는 게, 훈련이라고?
    Y({"gd": [0.0, 4.2, 0]}, YD, [P("lg_word_ha", 0.0, 2.6, 7.7, name="ha", scale=0.92)], text="하하하.",
      do=[fc("gd", "laugh"), *shake("gd", LAUGH, {**LAUGH, "torso.pitch": -4, "head.nod": -6}, 0.0, 6, 0.2)],
      shots=[solo(0, "gd", 0.44, 4, 0, amount=0.12)], sfx=[["lg_laugh", 0.0, 0.5]]),
    Y({"gd": [2.0, 3.0, 15], "cd": [-2.1, 4.0, 342]}, YD, [FULL(0.0, 3.4, 0.0, 9.6, 9.2)], text="지는 게, 훈련이라고?",
      do=[fc("gd", "smug"), *ramp("gd", STILL, PTR, "w0", 0.0), fc("cd", "flustered"), *st("cd")],
      shots=V(0.68, 2), sfx=[["lg_ask", 0.4, 0.45]]),
    # 10 레벨 구십구, 황금 길드장이다. / 매일 와서, 놀리고 간다.
    Y({"gd": [0.0, 3.8, 0]}, YD, [lv(99, 0.0, 3.8, 1.20), P("yr_shine", 0.0, 3.0, 4.0, name="sh"), FULL(0.0, 3.8, -1.0, 5.4, 8.2)],
      do=[fc("gd", "proud"), ps("gd", ARMS_X)],
      shots=V(0.74, 13, 50), sfx=[["lg_sword", 0.0, 0.45], ["lg_num", 0.3, 0.45]]),
    # 11 찬들: 할머니. 우리는 왜, / 강해지면 안 돼요?
    Y({"cd": [-1.8, 4.4, 340], "gm": [1.8, 4.0, 20]}, YK, [FULL(0.0, 4.2, 0.0, 7.8, 7.0)], text="할머니. 우리는 왜,",
      do=[fc("cd", "worried"), ps("cd", STILL), fc("gm", "calm_sad"), ps("gm", BEHIND)],
      shots=V(0.68, 3, 52), sfx=[["lg_cricket", 0.0, 0.3]]),
    Y({"cd": [0.0, 4.9, 0]}, YK, text="강해지면 안 돼요?",
      do=[fc("cd", "sad"), *ramp("cd", STILL, HANDS_LOOK | {"head.nod": 4}, "w0", 0.0)],
      shots=[solo(0, "cd", 0.54, -4, 0, amount=0.14)], sfx=[["lg_ask", 0.3, 0.4]]),
    # 12 할머니: 언젠가는, 약한 사람만, / 할 수 있는 일이 온단다.
    Y({"gm": [0.0, 4.9, 0]}, YK, text="언젠가는, 약한 사람만,",
      do=[fc("gm", "smile"), ps("gm", HEARTH)],
      shots=[solo(0, "gm", 0.54, 4, 0, amount=0.14)], sfx=[["lg_warm", 0.0, 0.45]]),
    Y({"gm": [1.6, 2.4, 160], "cd": [-1.6, 3.0, 200]}, YK, [P("lg_flag", 4.2, 0.6, 0.0, name="fg"), FULL(0.4, 1.4, 0.0, 8.0, 8.4)], text="할 수 있는 일이 온단다.",
      do=[ps("gm", {**PTR, "rarm.raise": 60, "head.nod": -10}), ps("cd", BACKLOOK)],
      shots=V(0.70, 3), sfx=[["lg_leaf", 0.3, 0.5]]),
    # 13 할머니는, 칠십 년 동안, / 레벨 일이었다.
    Y({"gm": [0.0, 4.4, 0]}, YK, [P("lg_petal", 0.0, 0.6, 0.0, name="pt")], text="할머니는, 칠십 년 동안,",
      do=[fc("gm", "calm_sad"), ps("gm", BEHIND)],
      shots=[solo(0, "gm", 0.46, 4, 0, amount=0.12)], sfx=[["lg_think", 0.0, 0.45]]),
    Y({"gm": [0.0, 4.6, 0]}, YK, [lv(1, 0.0, 4.6, 0.80), FULL(0.0, 4.6, -1.0, 4.2, 5.8)], text="레벨 일이었다.",
      do=[fc("gm", "smile"), *st("gm")],
      shots=V(0.72, 10, 50), sfx=[["lg_num", 0.1, 0.5], ["lg_silence", 0.0, 0.3]]),
    # 14 그러던 어느 날, 산에서, / 괴물이 내려왔다.
    F({}, FS, [mong("big", scale=3.0, keys=[(-1.0, 0.0, -34.0, 0, 3.0), (3.0, 0.0, -20.0, 0, 3.0)]), mk("cv", 0.0, -20.0, -1.0, 10.5, 13.0)], text="그러던 어느 날, 산에서,",
      shots=V(0.80, 2, 54), sfx=[["lg_quake", 0.0, 0.6]]),
    F({"vl": [2.4, 1.6, 8], "vm": [-2.4, 1.6, 352], "g1": [0.0, 2.6, 0]}, FS, [mong("big", 0.0, -12.0, 3.0), FULL(0.0, 4.4, 0.0, 8.4, 9.4)], text="괴물이 내려왔다.",
      do=[*fcs("scream", "vl", "vm", "g1"), *[run(w, x, y, 0.0, pace=0.3, stop=False) for w, x, y in (("vl", 2.5, 4.2), ("vm", -2.5, 4.2), ("g1", 0.0, 5.2))]],
      shots=V(0.70, 3, 54), sfx=[["lg_run", 0.0, 0.5], ["lg_crowd", 0.0, 0.45]]),
    # 15 황금 길드장: 겨우, 저거냐? / 내가, 한 방에 끝내 주지.
    F({"gd": [0.0, 4.4, 0]}, FD, text="겨우, 저거냐?",
      do=[fc("gd", "smug"), ps("gd", ARMS_X)],
      shots=[solo(0, "gd", 0.48, 4, -2, amount=0.12)], sfx=[["lg_ask", 0.2, 0.4]]),
    F({"gd": [-0.3, 4.0, 325]}, FD, [lv(99, -0.3, 4.0, 1.20), FULL(0.4, 4.0, -0.4, 8.0, 9.0)], text="내가, 한 방에 끝내 주지.",
      do=[fc("gd", "determined"), hold("gd", "lg_hsword", 0), *ramp("gd", {**ONEH, "rarm.swing": 60}, {"rarm.swing": 92, "rarm.raise": 10, "larm.swing": 8, "head.turn": 20}, "w0", 0.0)],
      shots=V(0.74, -1, 50), sfx=[["lg_sword", 0.2, 0.6]]),
    # 16 그런데 그가 다가가자, / 괴물이, 집채만 해졌다.
    F({"gd": [3.0, 4.6, 180]}, FS, [mong("big", -2.0, -3.4, 2.4), FULL(0.2, 0.0, -0.6, 11.0, 10.4)], text="그런데 그가 다가가자,",
      do=[stroll("gd", 2.8, 1.4, pace=0.5)],
      shots=V(0.74, 4, 54), sfx=[["lg_step", 0.1, 0.45], ["lg_step", 0.6, 0.45]]),
    F({"gd": [1.6, 3.4, 180]}, FS, [mong("big", -0.4, -7.0, HOUSE, keys=[(0.0, -0.4, -7.0, 0, 2.0), (0.25, -0.4, -7.0, 0, 2.9), (0.4, -0.4, -7.0, 0, 2.8), (0.7, -0.4, -7.0, 0, 4.2), (0.85, -0.4, -7.0, 0, 4.0), (1.2, -0.4, -7.0, 0, 5.8), (1.4, -0.4, -7.0, 0, HOUSE)]), P("lg_ring", 0.0, -3.0, 0.1, name="rg"), FULL(0.0, -3.0, 0.0, 12.6, 13.6)], text="괴물이, 집채만 해졌다.",
      do=[ps("gd", {**FLINCH, "head.nod": -16})],
      shots=V(0.82, 3, 54), sfx=[["lg_grow", 0.0, 0.65], ["lg_quake", 0.6, 0.5]]),
    # 17 용사 백 명이 달려가자, / 이번엔, 산만큼 커졌다.
    F({"h1": [0.0, 2.7, 0], "h2": [3.5, -0.7, 0], "h3": [-3.5, -0.7, 0]}, FD, [P("lg_army", 0.0, -3.0, 0.0, name="ar"), FULL(0.0, 3.0, 0.0, 11.4, 9.6)], text="용사 백 명이 달려가자,",
      do=[*fcs("determined", "h1", "h2", "h3"), *[run(w, x, y, 0.0, pace=0.4, stop=False) for w, x, y in (("h1", 0.0, 4.4), ("h2", 2.8, 3.6), ("h3", -2.8, 3.6))]],
      shots=V(0.74, 5, 54), sfx=[["lg_run", 0.0, 0.6], ["lg_drum", 0.0, 0.5]]),
    F({}, FS, [P("lg_army", 0.0, -14.0, 0.0, name="ar", yaw=180), mong("big", 0.0, HILL, MOUNT, keys=[(0.0, 0.0, HILL, 0, HOUSE), (0.4, 0.0, HILL, 0, 8.6), (0.55, 0.0, HILL, 0, 8.3), (1.0, 0.0, HILL, 0, 11.8), (1.15, 0.0, HILL, 0, 11.4), (1.6, 0.0, HILL, 0, MOUNT)]), mk("cv", 0.0, HILL + 8, -5.0, 28.0, 37.0)], text="이번엔, 산만큼 커졌다.",
      shots=V(0.84, 1, 54), sfx=[["lg_grow", 0.0, 0.6], ["lg_quake", 0.4, 0.65]]),
    # 18 황금 길드장: 후, 후퇴. / 모두, 도망쳐라.
    F({"gd": [0.0, 4.4, 0]}, FS, [P("yr_sweat", 0.0, 4.4, 5.2, name="sw")], text="후, 후퇴.",
      do=[fc("gd", "scream"), ps("gd", {**STILL, "torso.pitch": -4})],
      shots=[solo(0, "gd", 0.52, -4, 0, amount=0.16)], sfx=[["lg_ex", 0.0, 0.5]]),
    F({}, FS, [P("lg_fly", 0.0, 2.0, 0.0, name="fl", delay=0.55), P("lg_army", 0.0, -3.0, 0.0, name="ar"), P("lg_wind", 0.0, -8.0, 1.0, name="wi"), FULL(0.0, 0.0, 0.0, 11.0, 11.0)], text="모두, 도망쳐라.",
      shots=V(0.80, 4, 54), sfx=[["lg_fly", 0.0, 0.6]]),
    # 19 찬들: 잠깐만. / 센 사람이 갈수록, / 더 커지잖아?
    F({"cd": [0.0, 4.9, 0]}, FD, text="잠깐만.",
      do=[fc("cd", "suspicious"), *st("cd")],
      shots=[solo(0, "cd", 0.58, 4, 0, amount=0.12)], sfx=[["lg_think", 0.0, 0.5]]),
    C("lg_c_fall", FD, "lg_field", text="센 사람이 갈수록,", sfx=[["lg_hay", 0.0, 0.5], ["lg_boing", 0.4, 0.35]]),
    F({"cd": [0.0, 4.7, 0]}, FD, [P("vt_q", 0.0, 4.2, 5.9, name="q", delay=0.2)], text="더 커지잖아?",
      do=[fc("cd", "awe"), *ramp("cd", STILL, THINK, "w0", 0.0)],
      shots=[solo(0, "cd", 0.48, -4, 0, amount=0.14)], sfx=[["lg_truth", 0.1, 0.5]]),
    # 20 괴물은, 앞에 선 사람의, 레벨만큼 커졌다.
    C("lg_c_size", FD, "lg_field", w=7.8, h=7.4, z=-2.9, sfx=[["lg_num", 0.05, 0.5], ["lg_num", 0.5, 0.55], ["lg_grow", 1.0, 0.5]]),
    # 21 레벨 일인 우리가, 가야 했다. / 온 나라에, 우리뿐이었다.
    F({"cd": [0.0, 4.4, 0]}, FD, [lv(1, 0.0, 4.4, 0.90), P("vt_flash", 0.0, -1.0, 1.9, name="fl", scale=0.74), FULL(0.0, 4.4, -1.0, 4.8, 6.4)], text="레벨 일인 우리가, 가야 했다.",
      do=[fc("cd", "determined"), *ramp("cd", STILL, FIST, "w0", 0.0)],
      shots=V(0.74, 0, 50), sfx=[["lg_truth", 0.0, 0.5]]),
    Y({"cd": [0.0, 4.8, 0], "g1": [2.5, 3.6, 15], "g2": [-2.5, 3.0, 345]}, YD, [lv(1, 0.0, 4.8, 0.90, "la"), lv(1, 2.5, 3.6, 0.76, "lb"), lv(1, -2.5, 3.0, 0.98, "lc"), FULL(0.0, 4.0, -1.0, 8.0, 8.2)], text="온 나라에, 우리뿐이었다.",
      do=[*fcs("flustered", "cd", "g1", "g2"), *st("cd", "g1", "g2")],
      shots=V(0.70, 10), sfx=[["lg_num", 0.0, 0.45], ["lg_num", 0.2, 0.45], ["lg_num", 0.4, 0.45]]),
    # 23 다음 날 아침, 우리 길드 앞에, / 끝없는 줄이 생겼다.
    Y({"cd": [0.0, 5.0, 0]}, YD, text="다음 날 아침, 우리 길드 앞에,",
      do=[fc("cd", "dizzy"), fc("cd", "shock", "w3"), ps("cd", STILL)],
      shots=[solo(0, "cd", 0.52, 4, 0, amount=0.14)], sfx=[["lg_bird", 0.0, 0.5], ["lg_crowd", 0.8, 0.5]]),
    C("lg_c_line", YD, text="끝없는 줄이 생겼다.", sfx=[["lg_crowd", 0.0, 0.6], ["lg_boing", 0.6, 0.4]]),
    # 24 줄 선 사람: 제발, 저 좀 뽑아 주세요.
    Y({"vl": [0.0, 4.8, 0]}, YD, [P("lg_queue", 0.0, 0.0, 0.0, name="qu")],
      do=[fc("vl", "teary"), *shake("vl", PRAY, {**PRAY, "torso.pitch": 7, "head.nod": 8}, 0.0, 6, 0.3)],
      shots=[solo(0, "vl", 0.46, 4, 0, amount=0.12)], sfx=[["lg_crowd", 0.0, 0.5]]),
    # 25 황금 길드장: 나, 나도, 들어가면 안 될까?
    Y({"gd": [0.0, 4.4, 0]}, YD, [P("yr_sweat", 0.0, 4.4, 5.2, name="sw")],
      do=[fc("gd", "shy"), *ramp("gd", STILL, PRAY, "w0", 0.0)],
      shots=[solo(0, "gd", 0.48, -4, 0, amount=0.14)], sfx=[["lg_ask", 0.8, 0.45]]),
    # 26 할머니: 레벨 구십구? / 너무 높아. 탈락.
    Y({"gm": [0.0, 4.9, 0]}, YD, text="레벨 구십구?",
      do=[fc("gm", "suspicious"), *ramp("gm", STILL, ARMS_X, "w0", 0.0)],
      shots=[solo(0, "gm", 0.56, 4, 0, amount=0.14)], sfx=[["lg_ask", 0.2, 0.45]]),
    Y({"gd": [0.0, 3.8, 0]}, YD, [lv(99, 0.0, 3.8, 1.20), P("lg_out", 0.0, 6.4, 3.3, name="st", delay=0.75, scale=0.78), FULL(0.0, 3.8, -3.6, 7.2, 10.0)], text="너무 높아. 탈락.",
      do=[fc("gd", "cry"), ps("gd", SAD)],
      shots=V(0.74, 13, 50), sfx=[["lg_stamp", 0.9, 0.7], ["lg_no", 1.0, 0.5]]),
    # 27 한 번 오른 레벨은, / 절대, 내려가지 않는다.
    Y({"gd": [0.0, 3.6, 180]}, YD, [lv(99, 0.0, 3.6, 1.20, dz=0.95, path=[[0.0, 0.0, 3.6, 0, 6.95, 0, 1.0], [0.62, 0.0, 1.2, 0, 6.95, 0, 1.0]]), FULL(0.0, 2.0, -1.0, 7.4, 8.6)], text="한 번 오른 레벨은,",
      do=[stroll("gd", 0.0, 1.2, pace=0.5)],
      shots=V(0.74, 13), sfx=[["lg_step", 0.1, 0.4], ["lg_step", 0.7, 0.4]]),
    Y({"h2": [0.0, 4.4, 0]}, YD, [lv(99, 0.0, 4.4, 1.08), FULL(0.0, 4.4, -1.0, 5.2, 7.4)], text="절대, 내려가지 않는다.",
      do=[fc("h2", "sad"), *ramp("h2", STILL, SHRUG_S, "w0", 0.0)],
      shots=V(0.74, 13, 50), sfx=[["lg_sad", 0.0, 0.5]]),
    # 28 나는, 혼자서 가기로 했다. / 할머니가, 도시락을 내밀었다.
    Y({"cd": [0.0, 4.9, 0]}, YK, text="나는, 혼자서",
      do=[fc("cd", "determined"), *st("cd")],
      shots=[solo(0, "cd", 0.52, 4, 0, amount=0.16)], sfx=[["lg_heart", 0.2, 0.5]]),
    Y({"gm": [1.8, 4.0, 30], "cd": [-1.9, 4.2, 332]}, YK, [FULL(0.0, 4.2, 0.0, 7.9, 7.0)], text="가기로 했다.",
      do=[fc("gm", "smile"), hold("gm", "lg_hbag", 0), ps("gm", TWOH), fc("cd", "awe"), *st("cd")],
      shots=V(0.68, 3, 52), sfx=[["lg_cloth", 0.2, 0.5]]),
    # 29 할머니: 이 콩떡을, / 꼭, 가져가거라.
    C("lg_c_bag", YK, text="이 콩떡을,", sfx=[["lg_cloth", 0.0, 0.6]]),
    Y({"gm": [0.0, 5.0, 0]}, YK, text="꼭, 가져가거라.",
      do=[fc("gm", "tearsmile"), hold("gm", "lg_hbag", 0), ps("gm", TWOH)],
      shots=[solo(0, "gm", 0.54, -4, 0, amount=0.14)], sfx=[["lg_warm", 0.0, 0.5]]),
    # 30 괴물이, 산처럼, / 나를 내려다봤다.
    F({}, FS, [mong("big", 0.0, HILL, MOUNT), mk("cv", 0.0, HILL + 8, -5.0, 27.0, 33.0)], text="괴물이, 산처럼,",
      shots=V(0.86, -2, 54), sfx=[["lg_quake", 0.0, 0.6]]),
    F({"cd": [0.0, 5.0, 0]}, FS, text="나를 내려다봤다.",
      do=[fc("cd", "flustered"), hold("cd", "lg_hbag", 0), ps("cd", {**TWOH, "head.nod": -10})],
      shots=[solo(0, "cd", 0.50, 4, 0, amount=0.14)], sfx=[["lg_heart", 0.0, 0.55]]),
    # 31 모두 물러서고, 내가 다가갈수록, / 괴물은, 점점 작아졌다.
    F({"cd": [1.6, 2.6, 180]}, FS, [mong("big", 0.0, HILL, MOUNT, keys=[(0.0, 0.0, HILL, 0, MOUNT), (0.5, 0.0, HILL, 0, MOUNT), (2.2, 0.0, HILL + 6, 0, 8.0)]), mk("cv", 0.0, -6.0, -2.0, 16.0, 20.5)], text="모두 물러서고, 내가 다가갈수록,",
      do=[stroll("cd", 1.3, -0.6, pace=0.6)],
      shots=V(0.80, 3, 54), sfx=[["lg_step", 0.1, 0.45], ["lg_step", 0.7, 0.45], ["lg_step", 1.3, 0.45]]),
    F({"cd": [2.4, 2.6, 170]}, FG, [mong("", -0.4, -4.0, 5.0, keys=[(0.0, -0.4, -7.0, 0, 5.0), (0.4, -0.4, -6.4, 0, 3.8), (0.6, -0.4, -6.4, 0, 3.9), (1.0, -0.4, -4.8, 0, 2.6), (1.2, -0.4, -4.8, 0, 2.7), (1.6, -0.4, -3.0, 0, 1.8)]), P("lg_petal", 0.0, -8.0, 0.0, name="pt"), FULL(0.0, -1.0, -1.8, 10.8, 11.2)], text="괴물은, 점점 작아졌다.",
      do=[ps("cd", BACKLOOK)],
      shots=V(0.80, 4, 54), sfx=[["lg_shrink", 0.1, 0.6]]),
    # 32 산에서, 집으로. / 집에서, 강아지로.
    F({"cd": [2.2, 3.8, 150]}, FG, [mong("", -0.8, 0.6, 2.2, keys=[(0.0, -0.8, -3.0, 0, 3.0), (0.5, -0.8, -1.6, 0, 2.2), (0.65, -0.8, -1.6, 0, 2.3), (1.1, -0.8, 0.0, 0, 1.6)]), P("lg_poof", -0.8, 1.0, 1.2, name="pf", delay=0.4), FULL(0.6, 2.0, -1.4, 9.2, 8.8)], text="산에서, 집으로.",
      do=[*st("cd")],
      shots=V(0.72, 5, 54), sfx=[["lg_poof", 0.4, 0.55]]),
    F({"cd": [1.9, 3.0, 25]}, FG, [mong("", -1.2, 4.6, 1.0, yaw=0), P("lg_poof", -1.2, 5.6, 1.2, name="pf"), FULL(0.1, 4.0, -1.9, 6.6, 6.5)], text="집에서, 강아지로.",
      do=[fc("cd", "shock"), ps("cd", {**HANDS_LOOK, "head.nod": 12})],
      shots=V(0.70, 6, 52), sfx=[["lg_poof", 0.0, 0.6], ["lg_squeak", 0.4, 0.55]]),
    # 33 몽실이: 콩떡이다.
    F({}, FG, [mong("happy", 0.0, 5.0, 1.0), P("lg_word_tteok", 0.0, 4.6, 2.15, name="wd", scale=0.56), mk("cv", 0.0, 5.0, -2.2, 3.7, 4.5)],
      shots=V(0.74, 6, 48), sfx=[["lg_squeak", 0.0, 0.5], ["lg_boing", 0.2, 0.45]]),
    # 34 찬들: 너, 너, 말도 해?
    F({"cd": [0.0, 4.9, 0]}, FG,
      do=[fc("cd", "shock"), *ramp("cd", STILL, NOPE, "w0", 0.0)],
      shots=[solo(0, "cd", 0.52, 4, 4, amount=0.14)], sfx=[["lg_ex", 0.0, 0.5]]),
    # 35 몽실이: 순이는? / 순이가, 다시 온다고 했는데.
    F({}, FG, [mong("talk", 0.0, 5.0, 1.0), mk("cv", 0.0, 5.0, -1.55, 3.2, 3.6)], text="순이는?",
      shots=V(0.76, 8, 48), sfx=[["lg_ask", 0.1, 0.45]]),
    F({}, FG, [mong("sad", 0.0, 5.0, 1.0), P("lg_petal", 0.0, 0.0, 0.0, name="pt"), mk("cv", 0.0, 5.0, -1.8, 3.1, 3.5)], text="순이가, 다시 온다고 했는데.",
      shots=V(0.78, 8, 48), sfx=[["lg_sad", 0.0, 0.5]]),
    # 36 순이. / 우리, 할머니 이름이었다.
    F({"cd": [0.0, 5.0, 0]}, FG, text="순이.",
      do=[fc("cd", "awe"), *st("cd")],
      shots=[solo(0, "cd", 0.60, 0, 0, amount=0.14)], sfx=[["lg_truth", 0.0, 0.6]]),
    C("lg_c_leaf", FG, "lg_field", w=8.0, h=7.0, z=-1.0, text="우리, 할머니 이름이었다.", sfx=[["lg_leaf", 0.3, 0.6]]),
    # 37 칠십 년 전, 꼬마 순이는, / 산에서 몽실이를 만났다.
    O_({"su": [0.0, 4.8, 0]}, OO, [P("lg_petal", 0.0, 0.6, 0.0, name="pt")], text="칠십 년 전, 꼬마 순이는,",
      do=[fc("su", "smile"), ps("su", BEHIND)],
      shots=[solo(0, "su", 0.46, 4, 2, amount=0.12)], sfx=[["lg_warm", 0.0, 0.5]]),
    O_({"su": [1.5, 4.0, 30]}, OO, [mong("eat", -1.3, 4.4, 1.0, yaw=332), FULL(0.0, 4.2, -2.2, 6.0, 5.6)], text="산에서 몽실이를 만났다.",
      do=[fc("su", "joy"), hold("su", "lg_hdduk", 0), ps("su", {"rarm.swing": 62, "rarm.raise": -6, "head.nod": 8})],
      shots=V(0.70, 5, 50), sfx=[["lg_munch", 0.0, 0.55], ["lg_leaf", 0.5, 0.4]]),
    # 38 하지만 어른들이 칼을 들고 오자, / 몽실이는, 커다란 괴물이 됐다.
    O_({"o1": [2.0, 3.8, 10], "o2": [-2.0, 3.8, 350]}, OD, [FULL(0.4, 3.8, 0.0, 9.6, 8.4)], text="어른들이 칼을 들고 오자,",
      do=[*fcs("angry", "o1", "o2"), hold("o1", "lg_htorch", 0), hold("o2", "lg_hfork", 0), ps("o1", ONEH), ps("o2", ONEH)],
      shots=V(0.70, 2), sfx=[["lg_torch", 0.0, 0.5], ["lg_step", 0.4, 0.45]]),
    O_({"su": [1.7, 3.4, 190]}, OD, [mong("big", 0.0, -1.0, 3.2, keys=[(0.0, 0.0, -1.0, 0, 1.0), (0.4, 0.0, -1.0, 0, 1.8), (0.55, 0.0, -1.0, 0, 1.7), (1.0, 0.0, -1.0, 0, 2.7), (1.15, 0.0, -1.0, 0, 2.6), (1.5, 0.0, -1.0, 0, 3.2)]), FULL(0.0, 0.8, -1.8, 8.6, 9.0)], text="몽실이는, 커다란 괴물이 됐다.",
      do=[ps("su", BACKLOOK)],
      shots=V(0.76, 4, 54), sfx=[["lg_grow", 0.0, 0.6], ["lg_quake", 0.5, 0.5]]),
    # 39 꼬마 순이: 몽실아, 숨어. / 내가, 꼭 작은 채로, 다시 올게.
    O_({"su": [0.0, 5.0, 0]}, OD, text="몽실아, 숨어.",
      do=[fc("su", "scream"), *ramp("su", STILL, SPREAD, "w0", 0.0)],
      shots=[solo(0, "su", 0.44, 4, 2, amount=0.14)], sfx=[["lg_heart", 0.0, 0.5]]),
    O_({"su": [0.0, 5.0, 0]}, OO, [P("lg_petal", 0.0, 0.6, 0.0, name="pt")], text="내가, 꼭 작은 채로, 다시 올게.",
      do=[fc("su", "tearsmile"), *ramp("su", STILL, HEARTH, "w0", 0.0)],
      shots=[solo(0, "su", 0.54, -4, 2, amount=0.16)], sfx=[["lg_warm", 0.3, 0.55]]),
    # 40 몽실이는, 너무 깊이 숨었다.
    O_({}, OD, [mong("run", 0.0, -2.0, 1.2, yaw=180, keys=[(0.0, 0.0, 2.0, 180, 1.2), (2.6, 0.0, -9.0, 180, 1.2)]), FULL(0.0, -2.0, -2.6, 7.6, 7.6)],
      shots=V(0.72, 6, 54), sfx=[["lg_run", 0.0, 0.4], ["lg_sad", 0.6, 0.45]]),
    # 41 할머니는, 평생 찾아다녔다. / 아무도, 이기지 않으면서.
    C("lg_c_map", OO, "lg_forest", w=7.7, h=6.7, text="할머니는, 평생 찾아다녔다.", sfx=[["lg_step", 0.1, 0.4], ["lg_step", 0.5, 0.4], ["lg_step", 0.9, 0.4]]),
    Y({"gm": [0.0, 4.4, 0]}, YK, [lv(1, 0.0, 4.4, 0.80), P("lg_petal", 0.0, 0.6, 0.0, name="pt"), FULL(0.0, 4.4, -1.2, 4.4, 6.2)], text="아무도, 이기지 않으면서.",
      do=[fc("gm", "calm_sad"), ps("gm", HEARTH)],
      shots=V(0.72, 10, 50), sfx=[["lg_heart", 0.0, 0.5]]),
    # 42 할머니: 몽실아. / 나, 아직도, 레벨 일이야.
    F({"gm": [0.0, 4.9, 0]}, FG, [P("lg_petal", 0.0, 0.6, 0.0, name="pt")], text="몽실아.",
      do=[fc("gm", "teary"), *st("gm")],
      shots=[solo(0, "gm", 0.58, 4, 0, amount=0.16)], sfx=[["lg_silence", 0.0, 0.35]]),
    F({"gm": [0.0, 4.6, 0]}, FG, [lv(1, 0.0, 4.6, 0.80), P("lg_petal", 0.0, 0.6, 0.0, name="pt"), FULL(0.0, 4.6, -1.2, 4.4, 6.0)], text="나, 아직도, 레벨 일이야.",
      do=[fc("gm", "tearsmile"), *ramp("gm", STILL, OPENS, "w0", 0.0)],
      shots=V(0.74, 1, 50), sfx=[["lg_num", 0.7, 0.5], ["lg_warm", 0.2, 0.55]]),
    # 43 몽실이: 순이다. / 순이가, 왔다.
    F({}, FG, [mong("happy", 0.0, 5.0, 1.0), mk("cv", 0.0, 5.0, -1.95, 3.3, 3.7)], text="순이다.",
      shots=V(0.76, 8, 48), sfx=[["lg_squeak", 0.0, 0.6]]),
    F({"gm": [1.6, 4.0, 30]}, FG, [mong("run", -1.0, 4.4, 1.0, yaw=290, keys=[(0.0, -3.6, 3.4, 295, 1.0), (0.9, -1.0, 4.6, 295, 1.0), (4.0, -1.0, 4.6, 295, 1.0)], hide=0.95), mong("happy", -1.0, 4.6, 1.0, yaw=318, name="mh", show=0.95), P("lg_hearts", 0.2, 3.4, 3.6, name="ht"), FULL(0.1, 4.2, -2.5, 6.8, 6.6)], text="순이가, 왔다.",
      do=[fc("gm", "joy"), *ramp("gm", STILL, PETH, "w0", 0.3)],
      shots=V(0.70, 5, 50), sfx=[["lg_run", 0.0, 0.4], ["lg_heart", 0.9, 0.5]]),
    # 44 몽실이는, 싸우러 온 게 아니었다. / 친구를, 찾으러 온 거였다.
    F({"gm": [1.5, 4.0, 30]}, FG, [mong("", -1.1, 4.6, 1.0, yaw=322), P("lg_petal", 0.0, 0.0, 0.0, name="pt"), FULL(0.1, 4.4, -2.5, 6.4, 6.2)], text="몽실이는, 친구를 찾으러,",
      do=[fc("gm", "smile"), ps("gm", PETH)],
      shots=V(0.70, 5, 50), sfx=[["lg_warm", 0.0, 0.5]]),
    C("lg_c_hand", FG, "lg_field", text="온 거였다.", sfx=[["lg_heart", 0.5, 0.55]]),
    # 45 레벨 일만 뽑은 것도, / 몽실이 곁에 있어 줄, 친구를 모은 거였다.
    C("lg_c_poster", YK, w=7.6, h=7.0, z=-2.2, text="레벨 일만 뽑은 것도,", sfx=[["lg_think", 0.0, 0.45]]),
    F({"cd": [2.7, 3.2, 12], "g1": [-2.6, 3.6, 348], "g2": [-3.3, 0.2, 350], "gm": [0.3, 2.4, 0]}, FG, [mong("happy", 0.0, 5.2, 1.0), P("lg_hearts", 0.0, 1.0, 5.6, name="ht"), FULL(0.0, 3.0, -1.8, 10.8, 8.4)], text="몽실이 친구를, 모은 거였다.",
      do=[*fcs("joy", "cd", "g1", "g2"), fc("gm", "tearsmile"), ps("cd", HEARTH), ps("g1", STILL), ps("g2", STILL), ps("gm", CLAP)],
      shots=V(0.74, 5, 54), sfx=[["lg_warm", 0.2, 0.6]]),
    # 46 황금 길드장: 나도, 몽실이랑, 놀고 싶은데.
    F({"gd": [0.0, 4.4, 0]}, FG, [P("lg_petal", 0.0, 0.6, 0.0, name="pt")],
      do=[fc("gd", "teary"), ps("gd", PRAY)],
      shots=[solo(0, "gd", 0.48, 4, 0, amount=0.14)], sfx=[["lg_sad", 0.0, 0.5]]),
    # 47 그래서 황금 길드장은, / 아주 멀리서, 손만 흔든다.
    F({"gd": [0.0, 4.2, 0]}, FD, [FULL(-0.4, 4.2, 0.0, 8.4, 7.8)], text="그래서 황금 길드장은,",
      do=[fc("gd", "joy"), hold("gd", "lg_hscope", 0), *shake("gd", {"rarm.swing": 96, "rarm.raise": 14, "larm.swing": 12, "larm.raise": 78}, {"rarm.swing": 96, "rarm.raise": 14, "larm.swing": 12, "larm.raise": 56}, 0.0, 6, 0.3)],
      shots=V(0.72, 1, 50), sfx=[["lg_boing", 0.1, 0.4]]),
    C("lg_c_scope", FD, "lg_field", w=8.4, h=7.4, z=-1.6, text="아주 멀리서, 손만 흔든다.", sfx=[["lg_squeak", 0.4, 0.5]]),
    # 48 그날 밤, 잔치가 열렸다. / 나는 신나서, 할머니와 가위바위보를 했다.
    Y({"g2": [2.8, 3.4, 15], "g1": [-2.8, 4.2, 345], "cd": [-3.6, 1.8, 345]}, YF, [P("lg_feast", 0.0, 0.6, 0.0, name="fe"), mong("happy", 0.2, 5.0, 1.0), P("lg_fire", 0.0, -14.0, 8.0, name="fw"), FULL(0.0, 2.8, -2.2, 10.0, 9.4)], text="그날 밤 잔치에서,",
      do=[*fcs("cheer", "g2", "g1", "cd"), ps("g2", SIDE_UP), ps("g1", CLAP), *shake("cd", CLAP, CLAP2, 0.0, 8, 0.2)],
      shots=V(0.74, 5, 54), sfx=[["lg_drum", 0.0, 0.55], ["lg_firework", 0.2, 0.5]]),
    Y({"cd": [2.1, 4.4, 40], "gm": [-2.1, 4.4, 320]}, YF, [mong("", 0.0, 1.8, 1.0), FULL(0.0, 4.2, -0.6, 8.0, 7.2)], text="할머니와 가위바위보를 했다.",
      do=[fc("cd", "excited"), fc("gm", "smile"), *shake("cd", RPSA, RPSB, 0.0, 8, 0.3), *shake("gm", RPSA, RPSB, 0.0, 8, 0.3)],
      shots=V(0.70, 3, 52), sfx=[["lg_drum", 0.0, 0.45]]),
    # 49 찬들: 가위, 바위, 보.
    C("lg_c_rps2", YF, pz=2.1, sfx=[["lg_whoosh", 0.0, 0.5], ["lg_ex", 0.45, 0.45]]),
    # 50 이겼다.
    Y({"cd": [0.0, 5.0, 0]}, YF,
      do=[fc("cd", "joy"), fc("cd", "shock", 0.75), *ramp("cd", STILL, SIDE_UP, "w0", 0.0)],
      shots=[solo(0, "cd", 0.46, 0, 0, amount=0.16)], sfx=[["lg_ok", 0.0, 0.5], ["lg_silence", 0.7, 0.4]]),
    # 51 레벨, 이.
    Y({"cd": [1.0, 4.4, 0]}, YF, [P("lg_lvup", 1.0, 4.4, 5.35, name="lu"), P("lg_ding", 1.0, 1.9, 0.0, name="dg"), mong("pop", -2.2, 3.4, 0.8), FULL(-0.3, 4.4, -0.8, 7.6, 7.4)],
      do=[fc("cd", "flustered"), ps("cd", STILL)],
      shots=V(0.74, 1, 50), sfx=[["lg_ding", 0.1, 0.65], ["lg_grow", 0.2, 0.4]]),
    # 52 할머니: 축하한다. / 탈락.
    Y({"gm": [0.0, 4.9, 0]}, YF, text="축하한다.",
      do=[fc("gm", "smile"), *st("gm")],
      shots=[solo(0, "gm", 0.56, 4, 0, amount=0.14)], sfx=[["lg_warm", 0.0, 0.4]]),
    Y({"cd": [0.0, 4.6, 0], "gm": [2.7, 2.6, 15]}, YF, [lv(2, 0.0, 4.6, 0.90), mong("happy", -2.7, 3.4, 1.6), P("lg_out", 0.0, 6.8, 2.4, name="st", delay=0.05, scale=0.74), P("yr_sweat", 0.0, 4.6, 4.2, name="sw"), FULL(0.0, 4.0, -3.0, 8.6, 8.6)], text="탈락.",
      do=[fc("cd", "shock"), fc("cd", "cry", 1.2), ps("cd", NOPE), fc("gm", "laugh"), ps("gm", TALKH)],
      shots=V(0.72, 10, 52), sfx=[["lg_stamp", 0.2, 0.75], ["lg_no", 0.35, 0.5], ["lg_end", 1.1, 0.55]]),
]
