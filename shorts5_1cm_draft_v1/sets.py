# 5편 세트: 일상적인 동네 (아파트 골목, 병원, 학교 복도·교실, 하준 방, 운동장, 하늘 정원)
from lib import *
from PIL import Image, ImageDraw, ImageFont
import random, math, os


def _rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def facade_png(name, wall="#e9e2d4", win="#9cc3e0", lit=0.0, cols=4, rows=5, balcony=True, stripe="#5b8bd0", seed=0, w=256, h=320):
    rnd = random.Random(seed)
    im = Image.new("RGB", (w, h), _rgb(wall))
    d = ImageDraw.Draw(im)
    cw, rh = w / cols, h / rows
    for r in range(rows):
        for c in range(cols):
            x0, y0 = c * cw + cw * 0.15, r * rh + rh * 0.2
            x1, y1 = x0 + cw * 0.7, y0 + rh * 0.55
            on = rnd.random() < lit
            wc = (255, 214, 140) if on else _rgb(win)
            d.rectangle([x0, y0, x1, y1], fill=wc, outline=(90, 90, 90), width=2)
            d.line([(x0 + x1) / 2, y0, (x0 + x1) / 2, y1], fill=(120, 120, 120), width=2)
            if balcony:
                d.rectangle([x0 - 4, y1, x1 + 4, y1 + rh * 0.12], fill=(205, 205, 205), outline=(140, 140, 140))
    d.rectangle([0, 0, w, 8], fill=_rgb(stripe))
    p = os.path.join(TEX, name + ".png")
    im.save(p)
    return p


def apartment(loc, size=(14, 9, 16), wall="#eee6d6", stripe="#5b8bd0", num="101동", lit=0.0, seed=0, rot=0):
    p = facade_png("fac%d_%s" % (seed, lit), wall=wall, stripe=stripe, lit=lit, cols=6, rows=6, seed=seed)
    m = img_mat(p, alpha=False, emit=0.35 if lit else 0.0)
    root = empty("apt", loc, rot=(0, 0, R(rot)))
    box(size, (0, 0, size[2] / 2), m, root)
    box((size[0] + 0.4, size[1] + 0.4, 0.5), (0, 0, size[2] + 0.25), mat(hexc("#8d8d8d")), root)
    sign(num, (3.2, 1.2), (size[0] / 2 - 2.2, -size[1] / 2 - 0.05, size[2] - 1.2), bg=(255, 255, 255, 0), fg=_rgb(stripe) + (255,), parent=root)
    return root


def tree(loc, h=3.2, seed=0, col="#5f9e3f", s=1.0):
    rnd = random.Random(seed)
    root = empty("tree", loc)
    root.scale = (s, s, s)
    box((0.35, 0.35, h), (0, 0, h / 2), mat(hexc("#7a5434")), root)
    g = mat(hexc(col), 0.85)
    g2 = mat(hexc("#4c8a34"), 0.85)
    for i in range(4):
        sz = 2.2 - i * 0.45
        box((sz, sz, 0.9), (rnd.uniform(-.2, .2), rnd.uniform(-.2, .2), h - 0.2 + i * 0.75), g if i % 2 == 0 else g2, root, rot=(0, 0, R(rnd.uniform(0, 45))), bevel=0.08)
    return root


def lamppost(loc, lit=False, rot=0):
    root = empty("lamp", loc, rot=(0, 0, R(rot)))
    g = mat(hexc("#5d6470"), 0.4, metal=0.5)
    box((0.18, 0.18, 5), (0, 0, 2.5), g, root)
    box((0.14, 1.2, 0.14), (0, -0.55, 4.95), g, root)
    box((0.45, 0.6, 0.2), (0, -1.1, 4.85), mat((1, 0.92, 0.7), emit=8 if lit else 0.3), root)
    if lit:
        point((loc[0], loc[1] - 1.1, 4.5), 250, (1, 0.85, 0.6))
    return root


def car(loc, col="#d94a3a", rot=0):
    root = empty("car", loc, rot=(0, 0, R(rot)))
    c = mat(hexc(col), 0.35)
    box((1.9, 4.0, 0.8), (0, 0, 0.75), c, root, bevel=0.12)
    box((1.7, 2.2, 0.7), (0, 0.2, 1.45), mat(hexc("#2b3440"), 0.15), root, bevel=0.1)
    for x in (-0.95, 0.95):
        for y in (-1.3, 1.3):
            cyl(0.38, 0.3, (x, y, 0.38), mat((0.05, 0.05, 0.05)), root, rot=(0, R(90), 0), verts=12)
    for x in (-0.6, 0.6):
        box((0.35, 0.05, 0.18), (x, -2.01, 0.85), mat((1, 1, 0.9), emit=2), root)
    return root


def bungeoppang_stall(loc, rot=0, fire=False):
    root = empty("stall", loc, rot=(0, 0, R(rot)))
    box((2.6, 1.4, 1.0), (0, 0, 0.5), mat(hexc("#c9c9c9"), 0.4, metal=0.4), root)
    box((2.4, 1.2, 0.12), (0, -0.0, 1.06), mat(hexc("#2a2a2a"), 0.4, metal=0.6), root)  # grill
    for i in range(6):
        box((0.28, 0.16, 0.08), (-0.9 + i * 0.36, -0.2, 1.15), mat(hexc("#d9932e"), 0.6), root)
    for x in (-1.25, 1.25):
        box((0.08, 0.08, 1.4), (x, 0.65, 1.7), mat((0.4, 0.4, 0.4)), root)
    # awning stripes
    for i in range(6):
        box((0.48, 1.8, 0.1), (-1.2 + i * 0.48, 0.0, 2.45), mat(hexc("#e23b3b" if i % 2 == 0 else "#ffffff"), 0.7), root, rot=(R(-12), 0, 0))
    sign("붕어빵", (2.0, 0.6), (0, -0.72, 0.62), bg=(255, 224, 120, 255), fg=(140, 40, 20, 255), parent=root)
    return root


def clothesline(loc, rot=0, wind=0.0):
    root = empty("line", loc, rot=(0, 0, R(rot)))
    for x in (-3, 3):
        box((0.12, 0.12, 2.6), (x, 0, 1.3), mat(hexc("#8a6a48")), root)
    box((6, 0.03, 0.03), (0, 0, 2.5), mat((0.9, 0.9, 0.9)), root)
    cols = ["#f28b82", "#fbbc04", "#aecbfa", "#ffffff", "#ccff90"]
    for i, c in enumerate(cols):
        box((0.8, 0.05, 1.0), (-2.4 + i * 1.2, 0 + wind * 0.4, 2.0 + wind * 0.15), mat(hexc(c), 0.9), root, rot=(R(-60 * wind), 0, R(i * 5)))
    return root


def neighborhood(time="morning", wet=False, seed=0, lit=0.0):
    """아파트 단지 앞 골목 길. 도로는 x축 방향, 인도 y=-4..-1 앞쪽"""
    road = mat(hexc("#4b4f56" if not wet else "#30343a"), 0.15 if wet else 0.85)
    box((200, 8, 0.2), (0, 3, -0.1), road)
    for x in range(-60, 60, 6):
        box((3, 0.25, 0.02), (x, 3, 0.01), mat(hexc("#f2d04a"), 0.8))
    walk = mat(hexc("#c9b8a0" if not wet else "#8e8172"), 0.3 if wet else 0.8)
    box((200, 6, 0.3), (0, -4, 0.15), walk)
    box((200, 0.3, 0.35), (0, -1.05, 0.17), mat(hexc("#b0b0b0")))
    box((200, 6, 0.3), (0, 10, 0.15), walk)
    ground(400, "#7da857", z=-0.25)
    # buildings behind far sidewalk
    walls = ["#eee6d6", "#f1e8de", "#e6ecef", "#efe3e8"]
    stripes = ["#5b8bd0", "#d07a5b", "#5bb08f", "#9c6bd0"]
    for i, x in enumerate(range(-40, 50, 17)):
        apartment((x, 22, 0), num="%d동" % (101 + i), wall=walls[i % 4], stripe=stripes[i % 4], seed=i + seed, lit=lit)
    # near side shops (behind camera usually) + trees, lamps
    for i, x in enumerate(range(-30, 40, 9)):
        tree((x, 13, 0.3), seed=i, s=0.9)
        lamppost((x + 4, 8, 0.3), lit=lit > 0.2, rot=180)
    for i, x in enumerate(range(-27, 40, 11)):
        lamppost((x, -6.5, 0.3), lit=lit > 0.2)
    # utility pole + wires
    for x in (-20, 14, 38):
        box((0.35, 0.35, 9), (x, -6.8, 4.5), mat(hexc("#8b8378")))
        box((2.2, 0.2, 0.2), (x, -6.8, 8.4), mat(hexc("#6b6358")))
    for dz in (8.2, 8.6):
        box((48, 0.04, 0.04), (-12, -6.8, dz), mat((0.1, 0.1, 0.1)))
        box((48, 0.04, 0.04), (12, -6.8, dz), mat((0.1, 0.1, 0.1)))


def bus_stop(loc, rot=0):
    root = empty("bus", loc, rot=(0, 0, R(rot)))
    g = mat(hexc("#2f6db5"), 0.4, metal=0.3)
    for x in (-2.2, 2.2):
        box((0.16, 0.16, 3.0), (x, 0.8, 1.5), g, root)
    box((4.8, 2.2, 0.16), (0, 0.2, 3.0), g, root)
    box((4.4, 0.06, 2.2), (0, 0.95, 1.6), mat((0.8, 0.9, 1.0), 0.05, alpha=0.35), root)
    box((3.6, 0.5, 0.12), (0, 0.6, 0.8), mat(hexc("#a8774d")), root)
    for x in (-1.6, 1.6):
        box((0.12, 0.4, 0.8), (x, 0.6, 0.4), g, root)
    sign("정류장  동네초교 앞", (3.6, 0.45), (0, -0.85, 2.75), bg=(47, 109, 181, 255), fg=(255, 255, 255, 255), parent=root)
    # route map
    box((0.9, 0.08, 1.6), (2.6, 0.8, 1.4), mat(hexc("#ffffff")), root)
    for i in range(5):
        box((0.6, 0.09, 0.06), (2.6, 0.75, 0.9 + i * 0.25), mat(hexc("#2f6db5")), root)
    return root


def flowerpot(loc, bloom=0.0, seed=0, n=5):
    rnd = random.Random(seed)
    root = empty("pot", loc)
    box((0.9, 0.9, 0.7), (0, 0, 0.35), mat(hexc("#b5643c")), root, bevel=0.05)
    box((0.8, 0.8, 0.05), (0, 0, 0.69), mat(hexc("#4a3020")), root)
    cols = ["#ff6fa3", "#ffd23f", "#ff8c42", "#ffffff", "#c77dff"]
    for i in range(n):
        x, y = rnd.uniform(-.3, .3), rnd.uniform(-.3, .3)
        hgt = 0.2 + 0.5 * bloom
        box((0.05, 0.05, hgt), (x, y, 0.7 + hgt / 2), mat(hexc("#3f8f3a")), root)
        if bloom > 0.05:
            s = 0.28 * bloom
            box((s, s, s * 0.6), (x, y, 0.7 + hgt), mat(hexc(cols[(i + seed) % 5]), 0.6, emit=0.15), root, bevel=0.03 * bloom)
    return root


def hospital():
    fl = mat(hexc("#dfe7ea"), 0.3)
    box((30, 30, 0.2), (0, 0, -0.1), fl)
    wall = mat(hexc("#f4f1ea"), 0.8)
    box((30, 0.3, 7), (0, 6, 3.5), wall)
    box((0.3, 30, 7), (-8, 0, 3.5), wall)
    box((0.3, 30, 7), (8, 0, 3.5), wall)
    box((30, 30, 0.2), (0, 0, 7), mat((0.95, 0.95, 0.95)))
    box((30, 0.32, 0.8), (0, 5.98, 0.4), mat(hexc("#8fd3c8")))
    # window with blinds
    for x in (-4, 4):
        box((3.4, 0.1, 2.6), (x, 5.85, 3.6), mat((1, 0.97, 0.9), emit=2.0))
        for k in range(10):
            box((3.4, 0.06, 0.08), (x, 5.75, 2.4 + k * 0.26), mat(hexc("#e8e8e8")))
    # wall clock
    cyl(0.75, 0.1, (0, 5.8, 5.2), mat((1, 1, 1)), rot=(R(90), 0, 0), verts=32)
    cyl(0.8, 0.08, (0, 5.84, 5.2), mat(hexc("#333333")), rot=(R(90), 0, 0), verts=32)
    for k in range(12):
        a = R(k * 30)
        box((0.06, 0.04, 0.14), (0.62 * math.sin(a), 5.72, 5.2 + 0.62 * math.cos(a)), mat((0.1, 0.1, 0.1)), rot=(0, a, 0))
    # ceiling lights
    for x in (-4, 0, 4):
        box((2.2, 0.6, 0.06), (x, 0, 6.88), mat((1, 1, 1), emit=6))
    point((0, -2, 6.0), 900, (1, 0.98, 0.95), kind="AREA", size=6)
    # baby baskets on stands
    for x in (-3, 3):
        cart(x)
    # A/C unit
    box((2.4, 0.6, 0.8), (-5.2, 5.6, 6.0), mat((0.96, 0.96, 0.96)))
    sign("신생아실", (2.2, 0.6), (5.5, 5.82, 5.6), bg=(143, 211, 200, 255), fg=(255, 255, 255, 255))


def cart(x, lift=0.0, name="cart"):
    root = empty(name, (x, 2.2, 0))
    g = mat(hexc("#c0c6cc"), 0.3, metal=0.6)
    for xx in (-0.7, 0.7):
        for yy in (-0.4, 0.4):
            box((0.08, 0.08, 1.0), (xx, yy, 0.5), g, root)
    box((1.6, 1.0, 0.1), (0, 0, 1.0), g, root)
    return root


def baby_basket(loc, lift=0.0, glow=False, name="basket"):
    root = empty(name, (loc[0], loc[1], loc[2] + lift))
    m = mat(hexc("#dfe9ff"), 0.2, alpha=0.22, name="basketglass")
    box((1.4, 0.8, 0.12), (0, 0, 0.06), mat(hexc("#e7f0ff")), root)
    for (sx, sy, x, y) in [(1.4, 0.06, 0, -0.4), (1.4, 0.06, 0, 0.4), (0.06, 0.8, -0.7, 0), (0.06, 0.8, 0.7, 0)]:
        box((sx, sy, 0.32), (x, y, 0.22), m, root)
    # baby (tiny block baby with blue blanket)
    box((0.8, 0.5, 0.25), (0.1, 0, 0.25), mat(hexc("#9cc9f5"), 0.9), root, bevel=0.06)
    box((0.36, 0.36, 0.32), (-0.42, 0, 0.3), mat(hexc("#f6d2b0")), root, bevel=0.07)
    p = face_tex("closed", skin="#f6d2b0")
    plane((0.3, 0.3), (-0.42, -0.19, 0.3), img_mat(p), rot=(R(90), 0, 0), parent=root)
    return root


def hallway(board_rows=None, flip=0.0, cam_side=-1):
    """학교 복도. 랭킹 전광판은 x=0 벽 y=4"""
    fl = mat(hexc("#c9b48d"), 0.35)
    box((60, 12, 0.2), (0, 0, -0.1), fl)
    for x in range(-30, 30, 2):
        box((0.04, 12, 0.01), (x, 0, 0.01), mat(hexc("#b59f78")))
    wall = mat(hexc("#f1ede4"), 0.8)
    box((60, 0.3, 6), (0, 4.2, 3), wall)
    box((60, 0.32, 1.2), (0, 4.18, 0.6), mat(hexc("#6f8fa8")))
    box((60, 12, 0.2), (0, 0, 6), mat((0.93, 0.93, 0.93)))
    # windows on the other side (light)
    box((60, 0.3, 6), (0, -4.2, 3), wall)
    for x in range(-28, 30, 5):
        box((3.6, 0.1, 2.4), (x, -4.0, 3.4), mat((0.9, 0.95, 1.0), emit=2.5))
    for x in range(-28, 30, 6):
        box((1.8, 0.5, 0.05), (x, 0, 5.88), mat((1, 1, 1), emit=5))
    point((0, -1, 5.5), 1200, (1, 0.98, 0.94), kind="AREA", size=10)
    # lockers
    for i, x in enumerate(range(-26, -6, 1)):
        box((0.95, 0.6, 2.2), (x + 0.5, 3.75, 1.1), mat(hexc("#6fa0c8" if i % 2 else "#5d8fb8"), 0.4, metal=0.3))
        box((0.1, 0.05, 0.3), (x + 0.8, 3.43, 1.3), mat((0.8, 0.8, 0.8)))
    for i, x in enumerate(range(7, 27, 1)):
        box((0.95, 0.6, 2.2), (x + 0.5, 3.75, 1.1), mat(hexc("#e0a96d" if i % 2 else "#d49a5f"), 0.4))
    # ranking board
    ranking_board(board_rows, flip)


def ranking_board(rows=None, flip=0.0, loc=(0, 4.0, 3.3)):
    rows = rows or []
    root = empty("board", loc)
    box((7.4, 0.3, 5.4), (0, 0.1, 0), mat(hexc("#1b1f2a"), 0.3), root)
    box((7.0, 0.1, 5.0), (0, -0.08, 0), mat(hexc("#0c0f18"), 0.3), root)
    # header
    p = text_tex("능력 학교 랭킹", 700, 90, bg=(20, 30, 70, 255), fg=(255, 220, 80, 255), name="rankhead")
    plane((6.8, 0.8), (0, -0.14, 2.0), img_mat(p, emit=3, alpha=False), rot=(R(90), 0, 0), parent=root)
    n = len(rows)
    h = 4.0 / max(n, 1)
    for i, (txt, kind) in enumerate(rows):
        z = 1.45 - i * h
        if kind == "gold":
            bg, fg = (255, 196, 40, 255), (40, 20, 0, 255)
        elif kind == "last":
            bg, fg = (90, 30, 30, 255), (255, 160, 160, 255)
        elif kind == "dots":
            bg, fg = (12, 15, 24, 255), (120, 140, 180, 255)
        else:
            bg, fg = (24, 32, 56, 255), (200, 220, 255, 255)
        p = text_tex(txt, 640, 80, bg=bg, fg=fg, name="rk_%d_%s" % (i, abs(hash(txt))), font=FONT, size=56, align="l")
        rx = R(90) + (R(180) * flip if (kind in ("gold",) and flip) else 0)
        pl = plane((6.6, h * 0.86), (0, -0.14, z), img_mat(p, emit=2.6, alpha=False), rot=(rx, 0, 0), parent=root)
        if kind == "gold":
            box((6.8, 0.06, h * 0.95), (0, -0.1, z), mat(hexc("#ffcc33"), 0.3, emit=3), root)
    return root


def classroom(seed=0, window_light=True):
    fl = mat(hexc("#b98e5d"), 0.55)
    box((40, 40, 0.2), (0, 0, -0.1), fl)
    for x in range(-20, 20):
        box((0.03, 40, 0.01), (x, 0, 0.01), mat(hexc("#a57c4f")))
    wall = mat(hexc("#f3efe6"), 0.85)
    box((24, 0.3, 6.5), (0, -9, 3.25), wall)  # front (blackboard)
    box((24, 0.3, 6.5), (0, 9, 3.25), wall)  # back
    box((0.3, 18, 6.5), (-11, 0, 3.25), wall)  # window side
    box((0.3, 18, 6.5), (11, 0, 3.25), wall)  # hallway side
    box((24, 18, 0.2), (0, 0, 6.5), mat((0.95, 0.95, 0.95)))
    # blackboard
    box((9, 0.1, 3), (0, -8.8, 3.4), mat(hexc("#2f5d46"), 0.9))
    box((9.3, 0.15, 0.2), (0, -8.75, 1.85), mat(hexc("#9b7b55")))
    p = text_tex("능력 조절 수업", 600, 120, fg=(240, 240, 230, 230), font=FONT2, name="chalk")
    plane((5, 1.0), (0, -8.72, 4.2), img_mat(p), rot=(R(90), 0, R(180)))
    # windows on left
    for y in (-6, -2, 2, 6):
        box((0.1, 3.2, 2.8), (-10.82, y, 3.6), mat((0.92, 0.96, 1.0), emit=3.0 if window_light else 0.5))
    if window_light:
        sun(rot=(R(60), R(-35), R(-80)), energy=4.0)
    for x in (-5, 0, 5):
        box((1.8, 0.5, 0.05), (x, 0, 6.38), mat((1, 1, 1), emit=4))
    point((0, 0, 6.0), 1300, (1, 0.98, 0.94), kind="AREA", size=12)
    # back lockers
    for i in range(12):
        box((1.6, 0.6, 1.6), (-9 + i * 1.65, 8.5, 0.8), mat(hexc("#d9b07a" if i % 2 else "#cfa36b"), 0.6))
    # desks grid
    desks = []
    for r in range(4):
        for c in range(5):
            x, y = -7 + c * 3.5, -4 + r * 3.0
            desk(x, y)
            desks.append((x, y))
    # door at back right
    box((0.2, 2.0, 4.2), (10.82, 6.8, 2.1), mat(hexc("#b9855a")))
    return desks


def desk(x, y, rot=0):
    root = empty("desk", (x, y, 0), rot=(0, 0, R(rot)))
    box((1.9, 1.3, 0.1), (0, 0, 1.55), mat(hexc("#d6b27c"), 0.6), root)
    g = mat(hexc("#7a8088"), 0.4, metal=0.5)
    for xx in (-0.85, 0.85):
        for yy in (-0.55, 0.55):
            box((0.08, 0.08, 1.5), (xx, yy, 0.75), g, root)
    # chair
    box((1.0, 0.9, 0.08), (0, 1.0, 0.95), mat(hexc("#d6b27c"), 0.6), root)
    box((1.0, 0.08, 0.8), (0, 1.45, 1.4), mat(hexc("#d6b27c"), 0.6), root)
    return root


def bedroom(lamp=True):
    fl = mat(hexc("#a87a52"), 0.5)
    box((20, 20, 0.2), (0, 0, -0.1), fl)
    wall = mat(hexc("#c9d6e8"), 0.9)
    box((12, 0.3, 6), (0, 5, 3), wall)
    box((0.3, 12, 6), (-5, 0, 3), wall)
    box((0.3, 12, 6), (6, 0, 3), wall)
    box((14, 14, 0.2), (0, 0, 6), mat(hexc("#e8edf3")))
    # window with city night
    box((3.4, 0.1, 2.4), (2.5, 4.84, 3.6), mat(hexc("#0f1a35"), emit=0.6))
    rnd = random.Random(4)
    for i in range(28):
        box((0.14, 0.05, 0.12), (2.5 + rnd.uniform(-1.5, 1.5), 4.78, 2.6 + rnd.uniform(0, 1.6)), mat((1, 0.8, 0.45), emit=6))
    box((3.6, 0.2, 0.15), (2.5, 4.8, 2.35), mat((0.95, 0.95, 0.95)))
    # bed
    box((3.0, 5.0, 0.8), (-3.2, 2, 0.4), mat(hexc("#8b6a4a")))
    box((2.9, 4.6, 0.3), (-3.2, 2, 0.95), mat(hexc("#e9eef5")))
    box((2.9, 2.8, 0.3), (-3.2, 1.2, 1.15), mat(hexc("#5b7fb8"), 0.9))
    box((1.8, 0.8, 0.35), (-3.2, 4.0, 1.25), mat(hexc("#ffffff")))
    # desk
    box((3.4, 1.6, 0.12), (2.6, 3.8, 1.6), mat(hexc("#e0c49a")))
    for xx in (1.0, 4.2):
        box((0.12, 1.5, 1.6), (xx, 3.8, 0.8), mat(hexc("#e0c49a")))
    # lamp
    box((0.5, 0.5, 0.08), (3.8, 4.0, 1.7), mat(hexc("#333333")))
    box((0.08, 0.08, 1.0), (3.8, 4.0, 2.2), mat(hexc("#333333")))
    box((0.6, 0.6, 0.35), (3.6, 3.8, 2.7), mat(hexc("#333333")), rot=(R(20), 0, 0))
    if lamp:
        point((3.5, 3.6, 2.45), 320, (1, 0.82, 0.55), radius=0.15)
    # poster
    p = text_tex("1cm", 200, 260, bg=(250, 240, 200, 255), fg=(200, 70, 50, 255), name="poster")
    plane((1.4, 1.8), (-1.0, 4.83, 3.8), img_mat(p, alpha=False), rot=(R(90), 0, 0))
    # books
    for i in range(5):
        box((0.18, 0.9, 0.7), (1.4 + i * 0.2, 4.2, 2.0), mat(hexc(["#d94a3a", "#3a6fd9", "#f2b53a", "#4aa86a", "#8a5ad9"][i])))
    point((0, -2, 5.5), 260, (0.55, 0.65, 1.0), kind="AREA", size=6)


def cup(loc, water_up=0.0, parent=None):
    root = empty("cup", loc)
    g = mat((0.85, 0.92, 1.0), 0.05, alpha=0.35, name="glass")
    for (sx, sy, x, y) in [(0.36, 0.04, 0, -0.18), (0.36, 0.04, 0, 0.18), (0.04, 0.36, -0.18, 0), (0.04, 0.36, 0.18, 0)]:
        box((sx, sy, 0.5), (x, y, 0.25), g, root)
    box((0.36, 0.36, 0.04), (0, 0, 0.02), g, root)
    w = mat(hexc("#5fb4ff"), 0.05, alpha=0.75, emit=0.4, name="water")
    lvl = 0.35 * (1 - water_up)
    if lvl > 0.02:
        box((0.32, 0.32, lvl), (0, 0, 0.04 + lvl / 2), w, root)
    return root


def school_field(dark=0.0, purple=0.0, cracks=0, seed=0, stands=True, roof_fall=0.0, roof_stop=False):
    """운동장. 중앙 (0,0). 학교 건물은 y=+45, 응원석은 x=-22 (동쪽 보는 쪽)"""
    dirt = mat(hexc("#c79f6b"), 0.95)
    box((70, 50, 0.4), (0, 0, -0.2), dirt)
    ground(400, "#6f9f4c", z=-0.3)
    line = mat(hexc("#f4f0e6"), 0.8)
    # track lane lines (oval approximated)
    for rr in (17, 18.5):
        for k in range(48):
            a = k / 48 * 2 * math.pi
            x, y = math.cos(a) * rr * 1.5, math.sin(a) * rr
            box((2.2, 0.18, 0.02), (x, y, 0.01), line, rot=(0, 0, a + math.pi / 2))
    box((0.2, 30, 0.02), (0, 0, 0.012), line)
    cyl(4, 0.02, (0, 0, 0.012), line, verts=40)
    cyl(3.8, 0.03, (0, 0, 0.013), dirt, verts=40)
    # goals
    for sx in (-1, 1):
        goal((sx * 30, 0, 0), rot=90 if sx < 0 else -90)
    # school building
    school((0, 46, 0))
    # tents + banner
    for i, x in enumerate((-12, -4, 4, 12)):
        tent((x, 26, 0), col=["#2f6db5", "#e23b3b", "#2f6db5", "#f2b53a"][i])
    p = text_tex("제17회 동네 능력 체육대회", 1400, 140, bg=(255, 255, 255, 255), fg=(30, 60, 160, 255), name="banner")
    plane((22, 2.2), (0, 30, 6.2), img_mat(p, alpha=False), rot=(R(90), 0, 0))
    for x in (-11, 11):
        box((0.2, 0.2, 7.2), (x, 30.05, 3.6), mat(hexc("#888888")))
    if stands:
        grandstand((-36, 0, 0))
    # trees around
    for i, y in enumerate(range(-24, 30, 6)):
        tree((44, y, 0), seed=i, s=1.2)
    for i, x in enumerate(range(-30, 44, 7)):
        tree((x, -30, 0), seed=i + 9, s=1.1)
    # fence
    for x in range(-34, 36, 2):
        box((0.08, 0.08, 2.2), (x, -27, 1.1), mat(hexc("#5f8f5a")))
    box((70, 0.05, 0.05), (0, -27, 2.1), mat(hexc("#5f8f5a")))


def school(loc):
    root = empty("school", loc)
    p = facade_png("school", wall="#f0e6d2", win="#a8cde6", cols=10, rows=4, balcony=False, stripe="#c0392b", seed=11, w=512, h=256)
    box((60, 10, 14), (0, 0, 7), img_mat(p, alpha=False), root)
    box((61, 11, 0.6), (0, 0, 14.3), mat(hexc("#c0392b")), root)
    box((6, 6, 20), (0, -2.6, 10), mat(hexc("#e9dcc4")), root)
    cyl(1.6, 0.2, (0, -5.65, 17), mat((1, 1, 1)), root, rot=(R(90), 0, 0), verts=32)
    box((0.15, 0.05, 1.2), (0, -5.8, 17.4), mat((0.1, 0.1, 0.1)), root)
    box((0.9, 0.05, 0.15), (0.4, -5.8, 17.0), mat((0.1, 0.1, 0.1)), root)
    sign("동네초중고등학교", (9, 1.3), (0, -5.62, 14.8), bg=(255, 255, 255, 0), fg=(192, 57, 43, 255), parent=root)
    return root


def goal(loc, rot=0):
    root = empty("goal", loc, rot=(0, 0, R(rot)))
    w = mat((0.97, 0.97, 0.97), 0.4)
    for x in (-3.6, 3.6):
        box((0.2, 0.2, 2.6), (x, 0, 1.3), w, root)
    box((7.4, 0.2, 0.2), (0, 0, 2.6), w, root)
    net = mat((0.9, 0.9, 0.9), 0.8, alpha=0.3, name="net")
    box((7.2, 0.04, 2.5), (0, 1.8, 1.25), net, root)
    box((7.2, 1.8, 0.04), (0, 0.9, 2.55), net, root)
    return root


def tent(loc, col="#2f6db5"):
    root = empty("tent", loc)
    c = mat(hexc(col), 0.7)
    for x in (-3, 3):
        for y in (-2, 2):
            box((0.12, 0.12, 2.8), (x, y, 1.4), mat((0.8, 0.8, 0.8)), root)
    box((6.6, 4.6, 0.2), (0, 0, 2.9), c, root)
    box((4.6, 4.6, 0.2), (0, 0, 3.3), c, root, rot=(0, 0, 0))
    box((5, 1.6, 0.06), (0, -0.5, 1.4), mat((0.95, 0.95, 0.95)), root)  # table
    return root


def grandstand(loc, roof_fall=0.0, crowd=True, crowd_seed=0, roof_hidden=False):
    """응원석: x 방향으로 운동장(+x)을 바라봄. 계단 3단 + 철제 지붕"""
    root = empty("stand", loc)
    concrete = mat(hexc("#b8b8b8"), 0.85)
    for k in range(4):
        box((2.2, 26, 0.8 + k * 0.9), (-k * 2.2, 0, (0.8 + k * 0.9) / 2), concrete, root)
        for j in range(12):
            box((1.2, 1.7, 0.2), (-k * 2.2 + 0.3, -11 + j * 2.0, 0.8 + k * 0.9 + 0.1), mat(hexc(["#2f6db5", "#e23b3b", "#f2b53a"][(j + k) % 3]), 0.5), root)
    return root


def stand_roof(loc, tilt=0.0, drop=0.0, name="roof"):
    """응원석 철제 지붕 + 기둥 (따로 움직일 수 있게)"""
    root = empty(name, loc)
    steel = mat(hexc("#7d8790"), 0.35, metal=0.7)
    roof = empty(name + "_r", (0, 0, 7.5 - drop), root, rot=(R(tilt), R(-8), 0))
    box((10, 27, 0.25), (0, 0, 0), mat(hexc("#cfd6dd"), 0.4, metal=0.5), roof)
    for y in range(-13, 14, 3):
        box((10, 0.2, 0.45), (0, y, -0.25), steel, roof)
    cols = []
    for y in (-12, -4, 4, 12):
        cols.append(box((0.4, 0.4, 7.5), (3.5, y, 3.75), steel, root))
    return root, roof, cols


def crowd_in_stand(stand_loc, n=24, seed=0, expr="laugh", lift=0.0, wobble=0.0, arms_up=True):
    rnd = random.Random(seed)
    chars = []
    for i in range(n):
        k = i % 3
        j = i // 3
        x = stand_loc[0] - k * 2.2 + 0.3
        y = stand_loc[1] - 10 + j * 2.6 + rnd.uniform(-0.3, 0.3)
        z = 0.8 + k * 0.9 + 0.2
        lz = lift * (0.6 + rnd.random()) if lift else 0
        c = Char("cr%d" % i, student(seed * 100 + i), loc=(x, y, z + lz), rot=90 + rnd.uniform(-15, 15), scale=0.85, expr=expr if rnd.random() < 0.85 else "happy")
        if lift:
            c.root.rotation_euler = (R(rnd.uniform(-40, 40) * wobble), R(rnd.uniform(-40, 40) * wobble), R(90 + rnd.uniform(-60, 60) * wobble))
            c.pose(armL=(rnd.uniform(-160, -60), 0, -20), armR=(rnd.uniform(-160, -60), 0, 20), legL=(rnd.uniform(-30, 30), 0, 0), legR=(rnd.uniform(-30, 30), 0, 0))
        elif arms_up and rnd.random() < 0.6:
            c.pose(armL=(-150 + rnd.uniform(-20, 20), 0, -10), armR=(-150 + rnd.uniform(-20, 20), 0, 10))
        chars.append(c)
    return chars


def bracket_board(loc, highlight=False, rot=0):
    root = empty("bracket", loc, rot=(0, 0, R(rot)))
    box((6.4, 0.2, 4.2), (0, 0, 2.9), mat((0.97, 0.97, 0.97), 0.3), root)
    for x in (-3, 3):
        box((0.12, 0.12, 2.0), (x, 0, 1.0), mat((0.5, 0.5, 0.5)), root)
    p = text_tex("1회전 대진표", 520, 70, fg=(30, 30, 30, 255), font=FONT, name="brh")
    plane((4.5, 0.6), (0, -0.11, 4.6), img_mat(p), rot=(R(90), 0, 0), parent=root)
    pairs = [("김도현", "박서윤"), ("하준", "류진"), ("이민재", "최유나"), ("정우진", "한지아")]
    for i, (a, b) in enumerate(pairs):
        z = 4.0 - i * 0.85
        hl = highlight and i == 1
        bg = (255, 230, 90, 255) if hl else (235, 240, 250, 255)
        p = text_tex(f"{a}  VS  {b}", 520, 70, bg=bg, fg=(200, 30, 30, 255) if hl else (40, 40, 60, 255), font=FONT, name="br%d%d" % (i, hl))
        plane((5.4, 0.7), (0, -0.11, z), img_mat(p, alpha=False), rot=(R(90), 0, 0), parent=root)
    return root


def dark_clouds(center=(0, 0, 30), n=40, r=40, seed=0, swirl=0.0, purple=0.0):
    rnd = random.Random(seed)
    c = (0.12 + 0.2 * purple, 0.12, 0.16 + 0.25 * purple)
    m = mat(c, 0.95, name="dcloud%.2f" % purple)
    for i in range(n):
        a = rnd.uniform(0, 2 * math.pi) + swirl
        rr = rnd.uniform(4, r)
        s = rnd.uniform(5, 12)
        box((s, s, s * 0.5), (center[0] + math.cos(a) * rr, center[1] + math.sin(a) * rr, center[2] + rnd.uniform(-3, 3)), m, rot=(0, 0, a))


def sky_island(loc, s=1.0, flowers=60, seed=0):
    rnd = random.Random(seed)
    root = empty("island", loc)
    root.scale = (s, s, s)
    dirt = mat(hexc("#9a6a42"), 0.95)
    grass = mat(hexc("#7cc35a"), 0.8)
    box((16, 12, 1.2), (0, 0, 0), grass, root, bevel=0.2)
    for k in range(5):
        w = 14 - k * 2.6
        box((w, w * 0.75, 1.6), (rnd.uniform(-.5, .5), rnd.uniform(-.5, .5), -1.3 - k * 1.4), dirt, root, rot=(0, 0, R(rnd.uniform(-10, 10))), bevel=0.15)
    for i in range(10):
        box((0.12, 0.12, rnd.uniform(1, 3)), (rnd.uniform(-4, 4), rnd.uniform(-3, 3), -8 - rnd.uniform(0, 1.5)), mat(hexc("#6b4a2e")), root)
    cols = ["#ff6fa3", "#ffd23f", "#ff8c42", "#ffffff", "#c77dff", "#ff4d4d"]
    for i in range(flowers):
        x, y = rnd.uniform(-7, 7), rnd.uniform(-5, 5)
        box((0.06, 0.06, 0.5), (x, y, 0.85), mat(hexc("#3f8f3a")), root)
        sz = rnd.uniform(0.3, 0.5)
        box((sz, sz, sz * 0.6), (x, y, 1.15), mat(hexc(rnd.choice(cols)), 0.6, emit=0.1), root, bevel=0.05)
    tree((4.5, 2.5, 0.6), seed=3, col="#ff9ccf", s=0.9).parent = root
    return root
