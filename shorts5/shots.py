# 5편 장면 정의: SHOTS[i](u) -> 씬을 만들고 카메라를 둔다. u = 그 줄 안에서 0..1 진행
from sets import *
import math, random

PURPLE = (150, 80, 255)
PUR = (0.55, 0.25, 1.0)


def lerp(a, b, t):
    return a + (b - a) * t


def lv(a, b, t):
    return tuple(lerp(x, y, t) for x, y in zip(a, b))


def ease(t):
    return t * t * (3 - 2 * t)


def day(sunrot=(R(52), 0, R(-35)), e=3.8):
    sky()
    sun(rot=sunrot, energy=e)


def rainy():
    sky(top="#6c7a8a", hor="#a9b4be", bottom="#7d8790", clouds=0.6, cloudcol=(0.75, 0.78, 0.82), strength=0.8)
    sun(rot=(R(40), 0, R(-30)), energy=0.8, color=(0.85, 0.9, 1.0), angle=4)


def stormy(k=1.0, purple=0.0):
    top = "#2a2440" if purple else "#2b3038"
    sky(top=top, hor="#4a4f5a" if not purple else "#5a3f8a", bottom="#3a3d44", clouds=0.8, cloudcol=(0.25 + 0.2 * purple, 0.25, 0.32 + 0.3 * purple), strength=1.1)
    sun(rot=(R(45), 0, R(140)), energy=2.2, color=(0.8, 0.85, 1.0), angle=2)
    sun(rot=(R(60), 0, R(-40)), energy=0.8, color=(0.7, 0.6, 1.0) if purple else (0.7, 0.75, 0.9), angle=3)


def H(loc=(0, 0, 0), rot=0, expr="normal", **kw):
    return Char("hajun", SPEC["hajun"], loc=loc, rot=rot, expr=expr, **kw)


def RY(loc=(0, 0, 0), rot=0, expr="smirk", **kw):
    return Char("ryujin", SPEC["ryujin"], loc=loc, rot=rot, expr=expr, **kw)


def SO(loc=(0, 0, 0), rot=0, expr="happy", **kw):
    return Char("somi", SPEC["somi"], loc=loc, rot=rot, expr=expr, **kw)


def sparks(center, n=10, r=0.6, seed=0, col=(0.8, 0.9, 1.0)):
    rnd = random.Random(seed)
    for i in range(n):
        a = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized() * r * rnd.uniform(0.3, 1)
        p = Vector(center) + a
        bolt(p, p + a * 0.6, seed=seed + i, width=0.04, segs=3, branches=0, col=col, emit=30, jitter=0.4)


# ------------------------------------------------------------------ shots
def s00(u):
    day()
    neighborhood()
    # birth sparkle above building window
    c = Vector((-6, 16.4, 9.5))
    sphere(0.6 + 1.4 * u, c, mat((1, 0.95, 0.7), emit=25, name="birth"), seg=16)
    point(c, 3000 * (0.3 + u), (1, 0.9, 0.6), radius=1)
    for i in range(8):
        a = i * math.pi / 4
        p = c + Vector((math.cos(a), -0.5, math.sin(a))) * (1.5 + 2.5 * u)
        box((0.25, 0.25, 0.25), p, mat((1, 0.9, 0.5), emit=20, name="spark"))
    camera(lv((9, -20, 3.0), (6, -13, 4.0), ease(u)), (-5, 16, 8), lens=26)


def s01(u):
    day(sunrot=(R(55), 0, R(-50)))
    neighborhood()
    if u < 0.34:
        bungeoppang_stall((0, -3.6, 0.3))
        k = Char("fire", student(31), loc=(0, -5.1, 0.3), rot=0, expr="happy")
        k.pose(armL=(-80, 0, 0), armR=(-80, 0, 0))
        for i in range(14):
            t = i / 14
            box((0.3 - t * 0.15,) * 3, (random.uniform(-.3, .3), -4.3 + t * 0.4, 1.4 + t * 0.6), mat((1, 0.45 + 0.4 * t, 0.1), emit=12, name="fire%d" % (i % 3)))
        point((0, -4.2, 1.8), 600, (1, 0.5, 0.15))
        camera((2.5, -10, 2.2), (0, -3.8, 1.5), lens=40)
    elif u < 0.67:
        lamppost((0, -6.5, 0.3), lit=True)
        g = Char("zap", student(42), loc=(1.6, -7.5, 0.3), rot=-40, expr="happy")
        g.pose(armR=(-120, 0, 30))
        bolt((1.2, -7.9, 2.5), (0.05, -7.6, 5.0), seed=3, width=0.08)
        camera((5, -13, 2.5), (0.6, -7, 3.2), lens=38)
    else:
        clothesline((0, -5, 0.3), wind=1.0)
        w = Char("wind", student(53), loc=(-3.5, -7, 0.3), rot=-20, expr="happy")
        w.pose(armL=(-90, 0, -20), armR=(-90, 0, 20))
        rnd = random.Random(2)
        for i in range(24):
            box((0.12, 0.05, 0.12), (rnd.uniform(-3, 4), rnd.uniform(-7, -4), rnd.uniform(0.5, 3.5)), mat(hexc("#7cc35a"), name="leaf"), rot=(rnd.random() * 3, rnd.random() * 3, 0))
        camera((-0.5, -12.5, 2.2), (-1.8, -5.8, 1.8), lens=30)


def s02(u):
    hospital()
    baby_basket((-3, 2.2, 1.05))
    baby_basket((3, 2.2, 1.05))
    Char("doc", SPEC["doctor"], loc=(4.3, 1.0, 0), rot=50, expr="normal").pose(head=(20, 0, 0))
    Char("nurse", SPEC["nurse"], loc=(5.4, 3.4, 0), rot=110, expr="normal").pose(head=(20, 0, 0))
    Char("mom", SPEC["mom"], loc=(1.8, 0.9, 0), rot=-50, expr="worried").pose(head=(20, 0, 0), armL=(-40, 0, 20), armR=(-40, 0, -20))
    camera(lv((2.6, -5.6, 3.8), (2.8, -4.8, 3.6), u), (3, 2.2, 1.3), lens=24)


def s03(u):
    hospital()
    lift = 0.1 * ease(min(1, u * 2))
    baby_basket((3, 2.2, 1.05), lift=lift)
    # ruler
    p = text_tex("0    1cm    2    3", 400, 60, bg=(250, 215, 70, 255), fg=(40, 30, 0, 255), font=FONT2, name="ruler")
    plane((1.2, 0.18), (3.85, 1.6, 1.25), img_mat(p, alpha=False), rot=(R(90), 0, R(90)))
    d = Char("doc", SPEC["doctor"], loc=(4.8, 1.2, 0), rot=60, expr="surprised" if u > 0.5 else "normal")
    d.pose(armR=(-70, 0, 20), head=(25, 0, 0))
    camera((2.4, 0.4, 2.5), (3.0, 2.2, 1.2), lens=38)


def s04(u):
    hospital()
    baby_basket((3, 2.2, 1.05), lift=0.1)
    Char("doc", SPEC["doctor"], loc=(4.7, 1.0, 0), rot=10, expr="normal")
    Char("nurse", SPEC["nurse"], loc=(5.9, 2.0, 0), rot=10, expr="normal")
    Char("mom", SPEC["mom"], loc=(1.3, 0.9, 0), rot=-10, expr="normal")
    camera((3.2, -9, 3.6), (3, 1, 1.6), lens=30)


def s05(u):
    k = 0 if u < 0.34 else (1 if u < 0.67 else 2)
    sc = [0.55, 0.75, 1.0][k]
    wall = [hexc("#ffe3a3"), hexc("#bfe3c4"), hexc("#c9d7ea")][k]
    box((20, 0.3, 8), (0, 2, 4), mat(wall, 0.9))
    box((20, 10, 0.2), (0, 0, -0.1), mat(hexc("#c8a77e")))
    sky()
    sun(rot=(R(50), 0, R(-20)), energy=3)
    point((0, -4, 5), 600, (1, 0.95, 0.9), kind="AREA", size=6)
    c = H((0, 0.8, 0), expr="happy" if k == 0 else ("normal" if k == 1 else "sad"), scale=sc)
    c.pose(lift=0.04)
    txt = ["해바라기반  1센티", "3학년 2반  1cm", "1센티 사물함"][k]
    sign(txt, (4.0, 0.9), (0, 1.82, 3.2 * sc + 1.0), bg=(255, 255, 255, 255), fg=(200, 50, 50, 255))
    if k == 1:
        box((0.8, 0.3, 0.8), (0, 1.18, 1.8), mat(hexc("#3b6fd1")))
    if k == 2:
        for i in range(-3, 4):
            box((0.95, 0.5, 2.4), (i * 1.0, 1.6, 1.2), mat(hexc("#6fa0c8")))
    camera((0, -5.5 * sc - 1.5, 1.6 * sc + 0.6), (0, 1, 1.5 * sc + 0.3), lens=34)


RANKS = [("1위  류진   번개", "gold"), ("2위  김도현   불꽃", ""), ("3위  박서윤   바람", ""), ("4위  이민재   얼음", ""), ("···", "dots"), ("311위  정우진   냄새 맡기", ""), ("312위  하준   1cm 뜨기", "last")]


def s06(u):
    hallway(RANKS)
    sky()
    z = lerp(5.0, 1.2, ease(u))
    camera((0.3, -0.6, z + 0.3), (0, 4, z), lens=30)


def s07(u):
    hallway(RANKS)
    sky()
    sparks((-2.6, 3.7, 4.75), n=8, r=0.5, seed=int(u * 10), col=(1, 0.9, 0.4))
    z = lerp(2.0, 4.75, ease(min(1, u * 1.5)))
    camera((0.6, -0.4, z + 0.2), (0, 4, z), lens=32)


def s08(u):
    classroom()
    sky()
    r = RY((0, -1.5, 0.75), rot=-15, expr="smirk")
    r.pose(legL=(-90, 0, 0), legR=(-80, 0, 0), armR=(-75, 0, 25), head=(0, 0, 10))
    hp = r.hand("R") + Vector((0, -0.15, 0.1))
    sphere(0.18, hp, mat((0.75, 0.85, 1.0), emit=25, name="ball"))
    sparks(hp, n=6, r=0.35, seed=int(u * 7))
    point(hp, 120, (0.7, 0.8, 1.0))
    h = H((-1.8, -4.8, 0.02), rot=-20, expr="sad")
    camera(lv((-3.0, -8.5, 3.0), (-2.6, -7.8, 2.9), u), (0.2, -1.6, 2.4), lens=32)


def s09(u):
    classroom()
    sky()
    rnd = random.Random(5)
    for i, (x, y) in enumerate([(-2, -3), (1, -3.5), (3.5, -2), (-4, -1.5), (0, -0.5), (2.5, 0.5)]):
        c = Char("st%d" % i, student(70 + i), loc=(x, y, 0), rot=rnd.uniform(-25, 25), expr="laugh")
        c.pose(armL=(-30, 0, 0), armR=(-100 if i % 2 else -20, 0, 20), body=(-10 + 20 * ((i + int(u * 4)) % 2), 0, 0))
    camera(lv((0, -9, 2.6), (0.6, -8.6, 2.8), u), (0, -1, 2.2), lens=30)


def s10(u):
    hallway([])
    sky()
    # shoe locker cubbies
    for i in range(8):
        for j in range(3):
            box((0.9, 0.6, 0.7), (-4 + i * 1.0, 3.6, 0.4 + j * 0.75), mat(hexc("#b98e5d"), 0.7))
    # hajun's shoes smoking
    for x in (-0.15, 0.15):
        box((0.22, 0.45, 0.16), (x, 3.45, 1.22), mat((0.95, 0.95, 0.95)))
        box((0.24, 0.47, 0.04), (x, 3.45, 1.13), mat((0.05, 0.04, 0.04)))
    rnd = random.Random(int(u * 5))
    for i in range(10):
        s = 0.15 + i * 0.04
        box((s, s, s), (rnd.uniform(-.2, .2), 3.4 + rnd.uniform(-.1, .1), 1.35 + i * 0.12), mat((0.5, 0.5, 0.5), alpha=0.5, name="smoke"))
    bolt((1.7, 2.0, 2.0), (0.1, 3.35, 1.25), seed=9, width=0.05, segs=6, branches=1)
    r = RY((2.6, 1.4, 0), rot=150, expr="smirk")
    r.pose(armR=(-90, 0, 40))
    camera((1.2, 0.9, 1.75), (0.3, 3.4, 1.3), lens=32)


def s11(u):
    rainy()
    neighborhood(wet=True, lit=0.3)
    rain((0, -4, 0), area=24, n=500)
    h = H((lerp(-1, 1.5, u), -3.6, 0.32), rot=-90, expr="sad")
    h.walk(u * 6, amp=18, lift=0.1)
    camera((3.0, -10.5, 2.0), (0.3, -3.6, 1.7), lens=36)


def s12(u):
    rainy()
    neighborhood(wet=True, lit=0.3)
    bus_stop((0, -4.6, 0.3))
    rain((0, -4, 0), area=24, n=450)
    h = H((-0.6, -6.2, 0.32), rot=0, expr="sad")
    h.pose(lift=0.1)
    s = SO((0.9, -6.3, 0.3), rot=-30, expr="happy")
    s.pose(armR=(-110, 0, -20))
    # yellow umbrella
    um = mat(hexc("#ffd23f"), 0.5)
    tilt = lerp(0, 18, ease(u))
    hp = s.hand("R")
    ur = empty("umb", (hp.x - 0.1, hp.y, hp.z + 1.3), rot=(0, R(-tilt), 0))
    box((0.05, 0.05, 1.4), (0, 0, -0.7), mat((0.2, 0.2, 0.2)), ur)
    for i in range(8):
        box((2.2, 0.9, 0.08), (0, 0, 0.0), um, ur, rot=(0, 0, R(i * 22.5)))
    box((1.6, 1.6, 0.25), (0, 0, 0.12), um, ur, bevel=0.1)
    camera((0.2, -13.5, 2.6), (0, -5.5, 2.2), lens=38)


def s13(u):
    rainy()
    neighborhood(wet=True, lit=0.3)
    bus_stop((0, -4.6, 0.3))
    rain((0, -6, 0), area=10, n=250)
    s = SO((0.8, -6.3, 0.3), rot=-20, expr="happy" if u < 0.6 else "laugh")
    s.set_face("happy" if u < 0.6 else "laugh", blush=True)
    s.pose(head=(0, 0, -10))
    # puddle under hajun's feet
    pud = mat(hexc("#7d93ad"), 0.02, metal=0.2, name="puddle")
    box((1.8, 1.4, 0.02), (-0.8, -6.3, 0.31), pud)
    h = H((-0.8, -6.3, 0.32), rot=20, expr="surprised")
    h.pose(lift=0.1)
    if u < 0.5:
        camera((0.2, -9.6, 2.6), (0.8, -6.3, 2.5), lens=42)
    else:
        camera((0.4, -10.5, 0.7), (-0.8, -6.3, 0.6), lens=36)


def s14(u):
    rainy()
    neighborhood(wet=True, lit=0.3)
    bus_stop((0, -4.6, 0.3))
    rain((0, -6, 0), area=14, n=250)
    s = SO((1.6, -5.2, 0.3), rot=60, expr="happy")
    s.pose(armR=(-70, 0, 0), head=(20, 0, 0))
    flowerpot((2.9, -5.4, 0.3), bloom=ease(min(1, u * 1.6)), seed=1)
    flowerpot((3.9, -5.4, 0.3), bloom=ease(max(0, min(1, u * 1.6 - 0.3))), seed=2)
    for i in range(3):
        c = Char("kid%d" % i, student(80 + i), loc=(-4 - i * 1.2, -2.8 + i * 0.3, 0.3), rot=-60, expr="laugh")
        c.pose(armL=(-90, 0, 0))
    camera((1.0, -12, 2.4), (1.5, -4.8, 1.4), lens=38)


def s15(u):
    bedroom()
    cup((2.4, 3.6, 1.66))
    h = H((2.4, 2.2, 0), rot=180, expr="normal")
    h.pose(armL=(-70, 0, 0), armR=(-70, 0, 0), legL=(-90, 0, 0), legR=(-90, 0, 0), lift=-0.0)
    h.hips.location.z = 0.95 + 0.0
    box((1.0, 1.0, 0.1), (2.4, 2.4, 1.0), mat(hexc("#4a4a4a")))
    camera(lv((-2.5, -3.5, 4.0), (-2.0, -3.0, 3.8), u), (1.8, 3.0, 2.0), lens=24)


def s16(u):
    bedroom()
    cup((2.4, 3.6, 1.66), water_up=1.0)
    wm = mat(hexc("#5fb4ff"), 0.05, alpha=0.75, emit=0.6, name="water")
    top = 1.9 + (6 - 1.9) * ease(u)
    box((0.22, 0.22, top - 1.9), (2.4, 3.6, (top + 1.9) / 2), wm)
    if u > 0.7:
        box((1.6, 1.6, 0.05), (2.4, 3.6, 5.93), wm)
    rnd = random.Random(7)
    for i in range(30):
        s = rnd.uniform(0.06, 0.14)
        sphere(s, (2.4 + rnd.uniform(-1.4, 1.4), 3.6 + rnd.uniform(-1.2, 0.8), rnd.uniform(2.0, 5.5)), wm, seg=8)
    point((2.4, 3.2, 3.0), 120, (0.5, 0.7, 1.0))
    camera((0.6, 0.4, 2.2), (2.4, 3.6, 3.4), lens=28)


def s17(u):
    bedroom()
    lv_ = 0.4 * (1 - ease(u))
    cup((2.4, 3.6, 1.66 + lv_))
    h = H((1.4, 1.6, 0), rot=200, expr="angry" if u < 0.6 else "sad")
    h.pose(armL=(-150, 0, 40), armR=(-150, 0, -40), head=(15, 0, 0))
    rnd = random.Random(8)
    for i, c in enumerate(["#d94a3a", "#3a6fd9", "#f2b53a", "#4aa86a"]):
        box((0.18, 0.9, 0.7), (1.4 + i * 0.3, 4.2, 2.0 + lv_ * (1 + rnd.random())), mat(hexc(c)), rot=(rnd.random() * lv_ * 2, rnd.random() * lv_ * 2, 0))
    box((0.6, 0.4, 0.3), (-3, 1, 1.4 + lv_ * 2), mat(hexc("#ffffff")), rot=(lv_, lv_, 0))  # pillow-ish
    camera((-1.5, -3.2, 2.6), (1.4, 1.8, 2.6), lens=30, shake=0.03, seed=int(u * 10))


def field_base(stand=True, crowd=True, expr="laugh", roof=None, crowd_lift=0.0, wob=0.0, seed=0):
    school_field()
    if stand:
        rr = stand_roof((-36, 0, 0), **(roof or {}))
        if crowd:
            crowd_in_stand((-36, 0, 0), n=21, seed=seed, expr=expr, lift=crowd_lift, wobble=wob)
        return rr


def s18(u):
    day(sunrot=(R(50), 0, R(140)))
    field_base(expr="happy")
    for i in range(10):
        c = Char("p%d" % i, student(100 + i), loc=(-10 + i * 2.4, 24 - (i % 2) * 1.5, 0), rot=180, expr="happy")
    camera(lv((26, -30, 12), (20, -26, 9), ease(u)), (-8, 6, 2), lens=26)


def s19(u):
    day(sunrot=(R(50), 0, R(140)))
    field_base(crowd=False)
    bracket_board((0, 22, 0))
    h = H((-1.4, 18.6, 0), rot=170, expr="sad")
    camera((2.0, 11.0, 3.0), (0, 22, 3.0), lens=34)


def s20(u):
    day(sunrot=(R(50), 0, R(140)))
    field_base(crowd=False)
    bracket_board((0, 22, 0), highlight=True)
    camera(lv((0.5, 18.5, 3.4), (0.3, 19.6, 3.4), ease(u)), (0, 22, 3.35), lens=34)


def s21(u):
    day(sunrot=(R(50), 0, R(140)))
    field_base()
    r = RY((3, 0, 0), rot=-90, expr="smirk")
    r.pose(head=(0, -15 * math.sin(u * 3), 0), armR=(-20, 0, 10))
    hp = r.head_pos()
    sparks(hp + Vector((0, 0, 0.7)), n=8, r=0.7, seed=int(u * 9))
    H((-3, 0, 0), rot=90, expr="worried")
    camera((-0.5, -5.0, 1.6), (3, 0, 2.5), lens=36)


def s22(u):
    if u < 0.35:
        day(sunrot=(R(50), 0, R(140)))
        field_base(crowd=False)
        c = Char("coach", SPEC["coach"], loc=(0, -6, 0), rot=0, expr="angry")
        c.pose(armR=(-130, 0, 20), head=(-10, 0, 0))
        camera((0, -9.5, 2.6), (0, -6, 2.4), lens=40)
    else:
        k = ease((u - 0.35) / 0.65)
        stormy()
        field_base(seed=1, expr="surprised")
        dark_clouds((0, 0, 28), n=40, swirl=k * 0.8)
        H((-3, 0, 0), rot=90, expr="worried")
        RY((3, 0, 0), rot=-90, expr="smirk").pose(armL=(-160, 0, 0), armR=(-160, 0, 0))
        camera((0, -26, 2.0), (0, 0, 12), lens=22)


def cracks(seed=0, n=60, k=1.0):
    rnd = random.Random(seed)
    dirt = mat(hexc("#b48a58"), 0.95, name="cr")
    dark = mat(hexc("#2a1d12"), 0.95, name="crd")
    for i in range(n):
        x, y = rnd.uniform(-10, 10), rnd.uniform(-8, 8)
        s = rnd.uniform(0.5, 1.6)
        box((s, s, s * 0.6), (x, y, rnd.uniform(0, 3.5) * k), dirt, rot=(rnd.random() * k, rnd.random() * k, rnd.random()))
    for i in range(12):
        a = i / 12 * 2 * math.pi
        L = rnd.uniform(6, 14)
        box((L, 0.4, 0.05), (math.cos(a) * L / 2, math.sin(a) * L / 2, 0.02), dark, rot=(0, 0, a))


def s23(u):
    stormy()
    field_base(seed=1, expr="scared")
    dark_clouds((0, 0, 28), n=40, swirl=0.8)
    bolt((0, 2, 40), (0, 2, 0), seed=11, width=0.45, segs=12, branches=3, emit=60)
    point((0, 2, 6), 30000, (0.7, 0.8, 1.0), radius=1)
    cracks(seed=3, k=ease(u))
    RY((6, 0, 0), rot=-60, expr="laugh").pose(armR=(-170, 0, 0))
    camera((-4, -20, 4), (0, 2, 4), lens=26, shake=0.3, seed=int(u * 13))


def s24(u):
    stormy()
    field_base(seed=1)
    dark_clouds((0, 0, 28), n=30, swirl=1.0)
    goal((-30, 0, 0), rot=90)
    ph = u * 3
    x = lerp(-18, -28.5, ease(u))
    z = abs(math.sin(ph * math.pi)) * 3 + 0.2 if u < 0.85 else 2.3
    h = H((x, 0.5, z), rot=-90 + 360 * u, expr="scared")
    h.root.rotation_euler = (R(40 * math.sin(ph * 5)), R(30 * math.cos(ph * 3)), R(-90 + 200 * u))
    h.pose(armL=(-150, 0, -40), armR=(-150, 0, 40), legL=(-40, 0, 0), legR=(40, 0, 0))
    bolt((x + 3, 0, 30), (x + 2.5, 0.5, 0), seed=int(u * 20), width=0.25, segs=10, emit=50)
    dust((x + 2, 0.5, 0), n=20, r=2, seed=int(u * 9))
    camera((x + 4, -12, 3.0), (x - 1, 0.5, 2.2), lens=30, shake=0.15, seed=int(u * 7))


def s25(u):
    stormy()
    field_base(seed=2, expr="laugh")
    point((-31, 0, 6.5), 2500, (1, 0.9, 0.8), kind="AREA", size=8)
    camera(lv((-22, -6, 4.0), (-22, 4, 4.0), u), (-37, 0, 2.6), lens=30, shake=0.05, seed=int(u * 5))


def s26(u):
    stormy()
    rr = field_base(seed=2, expr="scared", roof=dict(tilt=6 * u))
    bolt((-28, -4, 34), (-32.5, -4, 6.5), seed=21, width=0.35, segs=10, emit=60)
    point((-32.5, -4, 6), 15000, (0.7, 0.8, 1.0), radius=0.5)
    sparks((-32.5, -4, 6.0), n=14, r=1.4, seed=5, col=(1, 0.8, 0.3))
    camera((-20, -18, 3.5), (-33, -3, 5.5), lens=32, shake=0.2, seed=int(u * 9))


def s27(u):
    stormy()
    tilt = lerp(8, 20, ease(u))
    rr = field_base(seed=2, expr="scared", roof=dict(tilt=tilt, drop=lerp(0.5, 2.0, u)))
    s = SO((-31, -4, 0), rot=-60, expr="scared")
    s.pose(head=(-35, 0, 0), armL=(-60, 0, 0), armR=(-60, 0, 0))
    camera((-25.5, -10, 1.5), (-31, -4, 3.2), lens=24)


def s28(u):
    stormy()
    field_base(seed=2, expr="scared", roof=dict(tilt=20, drop=2.5))
    r = RY((4, 0, 0), rot=-90 + 70 * ease(u), expr="smirk")
    r.pose(armL=(-20, 0, -45), armR=(-20, 0, 45), head=(0, -10, 0))
    camera((1.0, -6.5, 2.4), (4, 0, 2.6), lens=34)


def hajun_glow(c, k=1.0):
    c.set_face("cold", glow=PURPLE)
    hp = c.head_pos()
    point(hp + Vector((0, -1, 0)), 150 * k, PUR)


def s29(u):
    stormy(purple=0.4)
    field_base(seed=2, stand=False)
    h = H((-3, 0, 0), rot=40, expr="cold")
    h.set_face("cold", glow=PURPLE if u > 0.3 else None)
    point((-3, -2, 3), 300 * u, PUR)
    hp = h.head_pos()
    camera(hp + Vector((0.9, -1.6, 0.0)), hp + Vector((0, 0, -0.05)), lens=lerp(40, 60, ease(u)))


def s30(u):
    stormy(purple=0.6)
    field_base(seed=2, stand=False)
    h = H((-3, 0, 0), rot=40, expr="cold")
    h.set_face("cold", glow=PURPLE)
    h.pose(lift=0.06 + 0.3 * ease(u))
    glow_ring((-3, 0, 0.05), 0.6 + 7 * ease(u), col=PUR, emit=10, thick=0.12)
    dust((-3, 0, 0), n=30, r=1.5 + 2.5 * u, seed=4, zr=(0, 0.4), size=(0.1, 0.35))
    camera((-1.2, -5.0, 0.4), (-3, 0, 0.6), lens=26, shake=0.08, seed=int(u * 11))


def s31(u):
    stormy(purple=0.6)
    rr = field_base(seed=2, expr="scared", roof=dict(tilt=24, drop=3.6))
    s = SO((-31, -4, 0), rot=-60, expr="scared")
    s.pose(head=(-35, 0, 0), armL=(-130, 0, -20), armR=(-130, 0, 20))
    rnd = random.Random(12)
    for i in range(40):  # frozen rain and debris
        box((0.03, 0.03, 0.5), (-31 + rnd.uniform(-4, 4), -4 + rnd.uniform(-4, 4), rnd.uniform(0.5, 6)), mat((0.75, 0.8, 0.95), emit=0.6, name="rain2"))
    for i in range(10):
        box((0.3, 0.3, 0.2), (-31 + rnd.uniform(-2, 2), -4 + rnd.uniform(-2, 2), rnd.uniform(3.5, 5.5)), mat(hexc("#7d8790")), rot=(rnd.random(), rnd.random(), 0))
    point((-31, -4, 3), 400, PUR)
    camera(lv((-27, -9, 1.2), (-26, -9.5, 1.6), u), (-31.5, -4, 3.4), lens=26)


def s32(u):
    stormy(purple=1.0)
    k = ease(u)
    school_field()
    # floating chunks
    rnd = random.Random(1)
    dirt = mat(hexc("#c79f6b"), 0.95, name="fl")
    for i in range(70):
        x, y = rnd.uniform(-30, 30), rnd.uniform(-20, 20)
        s = rnd.uniform(0.8, 2.6)
        box((s, s, s * 0.7), (x, y, (1 + rnd.random() * 14) * k), dirt, rot=(rnd.random() * k, rnd.random() * k, rnd.random()))
    rr, roof, cols = stand_roof((-36, 0, 0), tilt=24 * (1 - k), drop=3.6 * (1 - k))
    rr.location.z = 9 * k
    st = grandstand((-36, 0, 0))
    st.location.z = 5 * k
    st.rotation_euler = (R(6 * k), 0, 0)
    crowd_in_stand((-36, 0, 5 * k), n=21, seed=2, expr="surprised", lift=1 + 5 * k, wobble=k)
    for sx in (-1,):
        g = goal((30, 0, 10 * k), rot=-90)
        g.rotation_euler = (R(30 * k), R(20 * k), R(-90))
    for i in range(12):
        c = Char("f%d" % i, student(200 + i), loc=(rnd.uniform(-20, 20), rnd.uniform(-10, 20), (2 + rnd.random() * 10) * k), rot=rnd.uniform(0, 360), expr="surprised")
        c.root.rotation_euler = (R(rnd.uniform(-60, 60) * k), R(rnd.uniform(-60, 60) * k), R(rnd.uniform(0, 360)))
        c.pose(armL=(-150, 0, -30), armR=(-150, 0, 30))
    bm = mat((0.95, 0.95, 0.95), 0.6, name="ball")
    sphere(0.5, (6, -6, 6 * k + 0.5), bm)
    h = H((-3, -8, 0.3), rot=-20, expr="cold")
    h.set_face("cold", glow=PURPLE)
    h.pose(armL=(-30, 0, -30), armR=(-30, 0, 30), lift=0.3)
    glow_ring((-3, -8, 0.1), 3 + 20 * k, col=PUR, emit=6, thick=0.15)
    point((-3, -8, 3), 2000, PUR, radius=1)
    camera(lv((-3, -15, 2.2), (8, -42, 22), ease(u)), lv((-3, -6, 3), (-8, 4, 8), ease(u)), lens=lerp(30, 24, u))


def s33(u):
    stormy(purple=1.0)
    school_field()
    r = RY((2, 0, 6 + math.sin(u * 6) * 0.4), rot=90, expr="scared")
    r.root.rotation_euler = (R(160 + 20 * math.sin(u * 7)), R(20), R(90 + 30 * u))
    r.pose(armL=(-150 + 50 * math.sin(u * 9), 0, -40), armR=(-60 - 50 * math.sin(u * 9), 0, 40), legL=(40 * math.sin(u * 8), 0, 0), legR=(-40 * math.sin(u * 8), 0, 0))
    bolt((2, 0, 5.5), (6, 3, 1), seed=int(u * 10), width=0.08, segs=6, branches=0)
    bolt((2, 0, 6), (-2, -2, 12), seed=int(u * 10) + 3, width=0.08, segs=6, branches=0)
    camera((5, -9, 5), (2, 0, 5.6), lens=32)


def s34(u):
    stormy(purple=1.0)
    school_field()
    r = RY((0, 0, 6), rot=0, expr="scared", )
    r.set_face("scared", tears=u > 0.5)
    r.pose(armL=(-150, 0, -30), armR=(-150, 0, 30))
    r.root.rotation_euler = (0, R(15), 0)
    hp = r.head_pos()
    camera(hp + Vector((0.3, -2.4, 0.2)), hp, lens=45, shake=0.04, seed=int(u * 9))


def s35(u):
    stormy(purple=1.0)
    school_field()
    h = H((0, 0, 0), rot=0, expr="cold")
    h.set_face("cold", glow=PURPLE)
    h.pose(armR=(-80, 0, 10))
    hand = h.hand("R")
    for i in range(3):
        a = u * 2 * math.pi + i * 2.094
        p = hand + Vector((math.cos(a) * 0.45, math.sin(a) * 0.45, 0.5 + 0.1 * math.sin(a * 2)))
        box((0.16, 0.16, 0.14), p, mat(hexc("#9a8a78"), 0.9, name="pebble"), rot=(a, a, 0), bevel=0.03)
    glow_ring(hand + Vector((0, 0, 0.45)), 0.45, col=PUR, emit=5, thick=0.02)
    point(hand + Vector((0, -0.4, 0.6)), 60, PUR)
    camera(hand + Vector((1.3, -2.6, 0.7)), hand + Vector((-0.2, 0, 0.3)), lens=34)


def s36(u):
    stormy(purple=1.0)
    school_field()
    dark_clouds((0, 0, 30), n=50, r=50, swirl=u * 1.2, purple=1.0)
    h = H((0, 0, 1.0), rot=0, expr="cold")
    h.set_face("cold", glow=PURPLE)
    h.pose(armL=(-30, 0, -40), armR=(-30, 0, 40))
    for k in range(3):
        glow_ring((0, 0, 0.1), 4 + k * 8 + u * 8, col=PUR, emit=8 - k * 2, thick=0.2)
    point((0, 0, 3), 3000, PUR, radius=1)
    camera((0, -10, 0.4), (0, 0, 6), lens=20)


def s37(u):
    if u < 0.34:
        hospital()
        baby_basket((3, 2.2, 1.05), lift=0.1)
        camera((2.4, 0.4, 2.5), (3.0, 2.2, 1.2), lens=38)
    elif u < 0.67:
        bedroom()
        h = H((1.4, 1.6, 0), rot=200, expr="angry")
        h.pose(armL=(-150, 0, 40), armR=(-150, 0, -40), head=(15, 0, 0))
        camera((-1.5, -3.2, 2.6), (1.4, 1.8, 2.6), lens=30)
    else:
        stormy(purple=1.0)
        school_field()
        h = H((0, 0, 0.3), rot=0, expr="cold")
        h.set_face("cold", glow=PURPLE)
        camera((0, -4.5, 2.6), (0, 0, 2.5), lens=40)
    point((0, -3, 4), 200, PUR, kind="AREA", size=4)


def s38(u):
    stormy(purple=0.8)
    field_base(seed=2, stand=True, crowd=False, roof=dict(tilt=0, drop=-2))
    z = lerp(4, 0, ease(u))
    s = SO((-28, -4, z), rot=-60, expr="surprised")
    s.pose(armL=(-60, 0, -50), armR=(-60, 0, 50), head=(-20, 0, 0))
    rnd = random.Random(3)
    for i in range(14):
        box((0.12, 0.06, 0.12), (-28 + rnd.uniform(-1.5, 1.5), -4 + rnd.uniform(-1, 1), z + rnd.uniform(0, 3)), mat(PUR, emit=5, name="pp"))
    point((-28, -6, z + 2), 300, PUR)
    camera((-22, -12, 2.5), (-28, -4, 2 + z * 0.5), lens=34)


def s39(u):
    stormy(purple=1.0)
    school_field()
    h = H((-4, 0, 0), rot=90, expr="cold")
    h.set_face("cold", glow=PURPLE)
    a = lerp(-100, -40, ease(u))
    h.pose(armR=(a, 0, 0))
    z = lerp(6, 1.0, ease(u))
    r = RY((2.5, 0, z), rot=-90, expr="scared")
    r.pose(armL=(-160, 0, -20), armR=(-160, 0, 20))
    for i in range(6):
        box((0.05, 0.05, 1.2), (2.5 + random.uniform(-1, 1), random.uniform(-1, 1), z + 2.5 + i * 0.3), mat((1, 1, 1), emit=2, alpha=0.6, name="sl"))
    camera((-6.5, -8.5, 2.2), (-0.5, 0, 2.8), lens=24)


def s40(u):
    stormy(purple=0.8)
    school_field()
    crater = mat(hexc("#7a5a38"), 0.95, name="crater")
    cyl(3.2, 0.05, (2, 0, 0.02), crater, verts=24)
    cyl(2.2, 0.06, (2, 0, 0.025), mat(hexc("#5a3f26"), 0.95), verts=24)
    rnd = random.Random(9)
    for i in range(16):
        a = i / 16 * 2 * math.pi
        box((0.6, 0.6, 0.5), (2 + math.cos(a) * 3.3, math.sin(a) * 3.3, 0.2), mat(hexc("#b48a58")), rot=(rnd.random(), rnd.random(), a))
    r = RY((2, 0, 0.22), rot=0, expr="scared")
    r.root.rotation_euler = (R(-90), 0, 0)
    r.root.location = (2, 1.1, 0.3)
    r.pose(armL=(0, 0, -60), armR=(0, 0, 60), legL=(0, 0, -20), legR=(0, 0, 20))
    camera(lv((2, -3.0, 9), (2, -2.0, 7), ease(u)), (2, 0.5, 0), lens=30, shake=0.1 * (1 - u), seed=int(u * 7))


def s41(u):
    stormy(purple=0.8)
    school_field()
    r = RY((0, 0, 0.3), rot=0, expr="scared")
    r.set_face("scared", tears=True)
    r.root.rotation_euler = (R(-80), 0, 0)
    r.root.location = (0, 1.1, 0.3)
    r.pose(head=(-50, 0, 0), armL=(0, 0, -60), armR=(0, 0, 60))
    hp = r.head_pos()
    camera(hp + Vector((0.3, 2.0, 1.3)), hp + Vector((0, 0, 0.1)), lens=36, roll=180)


def s42(u):
    sky(top="#3b2e6e", hor="#8f7ad8", bottom="#4a3f6a", clouds=0.5, cloudcol=(0.7, 0.6, 0.95), strength=0.9)
    sun(rot=(R(40), 0, R(160)), energy=2.0, color=(0.95, 0.85, 1.0))
    school_field()
    h = H((0, 0, 0), rot=0, expr="cold")
    h.set_face("cold", glow=PURPLE)
    h.pose(armR=(-35, 0, 15))
    point((0, -2, 1.0), 300, PUR)
    camera(lv((0.8, -3.5, 0.35), (0.6, -3.2, 0.4), u), (0, 0, 2.6), lens=24)


RANKS2 = [("1위  하준   중력", "gold"), ("2위  김도현   불꽃", ""), ("3위  박서윤   바람", ""), ("4위  이민재   얼음", ""), ("···", "dots"), ("312위  류진   번개", "last")]


def s43(u):
    hallway(RANKS2 if u > 0.3 else RANKS, flip=0.0)
    sky()
    sparks((-2.6, 3.7, 4.75), n=10, r=0.6, seed=4, col=(1, 0.85, 0.3))
    camera(lv((0.5, -1.5, 3.6), (0.3, -0.3, 4.5), ease(u)), (0, 4, lerp(3.4, 4.6, ease(u))), lens=28)


def s44(u):
    sky()
    sun(rot=(R(62), 0, R(-70)), energy=3.3, color=(1, 0.9, 0.75))
    neighborhood()
    r = RY((lerp(-2, 2, u), -3.6, 0.3), rot=90, expr="scared")
    r.walk(u * 9, amp=40, lift=0.1)
    r.root.rotation_euler = (0, R(12 * math.sin(u * 11)), R(-90))
    for x in (-0.25, 0.25):
        pass
    sign("1cm", (0.6, 0.25), (lerp(-2, 2, u) - 0.25, -3.95, 0.47), bg=(255, 230, 60, 255), fg=(200, 30, 30, 255))
    s = SO((-5, -3.8, 0.3), rot=-40, expr="laugh")
    h = H((-6.4, -3.6, 0.3), rot=-30, expr="happy")
    camera((-1.5, -9.8, 1.5), (-1.5, -3.6, 1.3), lens=32)


def s45(u):
    sky(top="#3a4f9a", hor="#ff9a5a", bottom="#ffcf8a", clouds=0.5, cloudcol=(1, 0.75, 0.6))
    sun(rot=(R(80), 0, R(-60)), energy=3.0, color=(1, 0.7, 0.45))
    school_field(stands=False)
    isl = sky_island((0, 0, 16 + 2 * u), s=1.0)
    s = SO((-1.5, -1.5, 0.6), rot=-10, expr="happy")
    s.root.parent = isl
    h = H((1.5, -1.5, 0.6), rot=10, expr="happy")
    h.root.parent = isl
    h.pose(armR=(-150, 0, 10))
    rnd = random.Random(int(u * 3))
    for i in range(30):
        box((0.14, 0.04, 0.14), (rnd.uniform(-10, 10), rnd.uniform(-8, 4), 12 + rnd.uniform(0, 12)), mat(hexc("#ff9ccf"), emit=0.5, name="petal"), rot=(rnd.random() * 3, rnd.random() * 3, 0))
    camera(lv((2, -12, 19), (4, -26, 18), ease(u)), (0, 0, 17 + 2 * u), lens=30)


SHOTS = [globals()["s%02d" % i] for i in range(46)]


def thumb(u=0.0):
    stormy(purple=1.0)
    school_field()
    rnd = random.Random(4)
    dirt = mat(hexc("#c79f6b"), 0.95, name="fl")
    for i in range(40):
        x, y = rnd.uniform(-14, 14), rnd.uniform(-2, 18)
        s = rnd.uniform(0.6, 2.0)
        box((s, s, s * 0.7), (x, y, 2 + rnd.random() * 12), dirt, rot=(rnd.random(), rnd.random(), rnd.random()))
    g = goal((-5, 10, 9), rot=10)
    g.rotation_euler = (R(25), R(-20), R(10))
    for i in range(6):
        c = Char("f%d" % i, student(300 + i), loc=(rnd.uniform(-8, 8), rnd.uniform(4, 14), 4 + rnd.random() * 8), expr="surprised")
        c.root.rotation_euler = (R(rnd.uniform(-60, 60)), R(rnd.uniform(-60, 60)), R(rnd.uniform(-40, 40)))
        c.pose(armL=(-150, 0, -30), armR=(-150, 0, 30))
    h = H((0, 0, 0.6), rot=0, expr="cold")
    h.set_face("cold", glow=PURPLE)
    h.pose(armL=(-40, 0, -50), armR=(-100, 0, 30), lift=0.0)
    glow_ring((0, 0, 0.1), 3.2, col=PUR, emit=10, thick=0.12)
    glow_ring((0, 0, 0.1), 6.5, col=PUR, emit=6, thick=0.1)
    point((0, -2.5, 2.5), 900, PUR, radius=0.6)
    # ryujin pressed flat in front
    r = RY((2.3, -3.2, 0.3), rot=0, expr="scared")
    r.set_face("scared", tears=True)
    r.root.rotation_euler = (R(-80), 0, R(-15))
    r.root.location = (2.6, -2.0, 0.3)
    r.pose(armL=(0, 0, -60), armR=(0, 0, 60))
    camera((0.6, -8.5, 1.6), (0.4, 0, 2.4), lens=26)
