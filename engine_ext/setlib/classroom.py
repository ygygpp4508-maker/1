"""classroom: a primary-school classroom (engine_ext; original set).

Blackboard on the back wall (y -11) with chalk scribbles, teacher's desk on screen-right, two rows of pupil desks
behind the stage, windows on the left wall, posters. Indoor: walls and ceiling are cutaways.
"""
import proplib  # noqa: F401
import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, plane, cutaway, _noise_mat


def build(rng, lk):
    X0, X1, Y0, Y1, H = -16.0, 16.0, -11.0, 10.0, 10.5
    try:
        floor = _noise_mat("cl_floor", "#c89b6a", "#b7895a", scale=6.0, rough=0.5, bump=0.05)
    except Exception:
        floor = mat("cl_floor", "#c89b6a", 0.5)
    plane("cl_floor", X0 - 30, Y0 - 30, X1 + 30, Y1 + 30, 0.0, floor)
    wall, low = mat("cl_wall", "#fbf1d9", 0.85), mat("cl_low", "#8fb8a0", 0.6)
    trim = mat("cl_trim", "#ffffff", 0.5)
    wood = mat("cl_wood", "#c9925a", 0.55)
    wood_dk = mat("cl_wood_dk", "#8a5a34", 0.6)
    metal = mat("cl_metal", "#7b8794", 0.35)
    board = mat("cl_board", "#2f5d46", 0.85)
    chalk = mat("cl_chalk", "#eef2ea", 0.9)
    sky = emit_mat("cl_window", "#cfe9ff", 1.7)

    def wall_group(name, center, size, p, n, extra=None):
        B = Batch(name)
        cx, cy = center
        B.box((cx, cy, 1.6), (size[0], size[1], 3.2), low)
        B.box((cx, cy, 3.2 + (H - 3.2) / 2), (size[0], size[1], H - 3.2), wall)
        if extra:
            extra(B)
        cutaway(B.build(), p, n)

    def back(B):
        B.box((0, Y0 + 0.3, 5.6), (15.0, 0.2, 5.0), wood_dk)                       # board frame
        B.box((0, Y0 + 0.42, 5.6), (14.4, 0.1, 4.4), board)
        B.box((0, Y0 + 0.6, 3.15), (14.4, 0.4, 0.12), wood_dk)                     # chalk tray
        for (x, z, w) in ((-4.5, 7.0, 4.5), (-4.0, 6.2, 3.4), (-4.8, 5.4, 3.8), (2.5, 6.8, 5.0), (3.2, 5.8, 3.6),
                          (1.8, 4.8, 2.4), (5.5, 4.6, 1.2)):
            B.box((x, Y0 + 0.5, z), (w, 0.03, 0.14), chalk)
        B.box((-10.8, Y0 + 0.35, 6.2), (3.2, 0.12, 4.0), mat("cl_poster1", "#fde68a", 0.6))
        B.box((10.8, Y0 + 0.35, 6.2), (3.2, 0.12, 4.0), mat("cl_poster2", "#bfdbfe", 0.6))
        for i, c in enumerate(("#f87171", "#34d399", "#60a5fa", "#fbbf24")):
            B.box((-11.8 + i * 0.7, Y0 + 0.43, 6.8), (0.5, 0.04, 0.5), mat("cl_dot%d" % i, c, 0.6))
        B.box((0, Y0 + 0.35, 9.0), (1.2, 0.12, 1.2), trim)                         # clock
        B.box((0, Y0 + 0.45, 9.1), (0.08, 0.04, 0.5), mat("cl_ink", "#111827", 0.6))

    def left(B):
        for y in (-6.5, -0.5, 5.5):
            B.box((X0 + 0.3, y, 5.8), (0.2, 4.4, 4.2), trim)
            B.box((X0 + 0.42, y, 5.8), (0.1, 3.9, 3.7), sky)

    wall_group("cl_back", (0, Y0 - 0.25), (X1 - X0, 0.5), (0, Y0, 0), (0, 1, 0), back)
    wall_group("cl_front", (0, Y1 + 0.25), (X1 - X0, 0.5), (0, Y1, 0), (0, -1, 0))
    wall_group("cl_left", (X0 - 0.25, (Y0 + Y1) / 2), (0.5, Y1 - Y0), (X0 + 2.6, 0, 0), (1, 0, 0), left)
    wall_group("cl_right", (X1 + 0.25, (Y0 + Y1) / 2), (0.5, Y1 - Y0), (X1, 0, 0), (-1, 0, 0))
    D = Batch("cl_desks")                                                          # pupil desks behind the stage
    for row, y in enumerate((-4.5, -7.6)):
        for x in (-11.0, -6.5, 6.5, 11.0):
            D.box((x, y, 2.3), (3.2, 2.0, 0.22), wood)
            for dx in (-1.3, 1.3):
                for dy in (-0.7, 0.7):
                    D.box((x + dx, y + dy, 1.1), (0.15, 0.15, 2.2), metal)
            D.box((x, y + 1.6, 1.4), (1.6, 0.2, 0.15), metal)
            D.box((x, y + 1.6, 2.6), (1.6, 0.15, 1.3), mat("cl_chair", ["#60a5fa", "#f472b6", "#fbbf24", "#34d399"][int(abs(x)) % 4], 0.6))
    D.box((12.5, -1.5, 2.6), (4.2, 2.4, 0.25), wood_dk)                           # teacher's desk (screen-right)
    D.box((12.5, -1.5, 1.25), (4.0, 2.2, 2.5), wood)
    D.box((11.8, -1.5, 2.95), (0.9, 0.7, 0.45), mat("cl_books", "#ef4444", 0.6))
    D.box((13.2, -1.2, 2.85), (0.6, 0.6, 0.25), mat("cl_apple", "#dc2626", 0.4))
    D.build()
    C = Batch("cl_ceiling")
    C.box((0, 0, H + 0.2), (X1 - X0 + 60, Y1 - Y0 + 60, 0.4), mat("cl_ceiling", "#f3efe6", 0.8))
    for x in (-7, 7):
        C.box((x, -2.0, H - 0.15), (5.0, 1.6, 0.2), emit_mat("cl_panel%d" % x, "#fffdf5", 1.8))
    cutaway(C.build(shadows=False), (0, 0, H), (0, 0, -1))
    K.area_light((0, -1.0, H - 0.4), (12.0, 8.0), 900.0, "#fff8ec", shadow=True, square=False)
    S.point((0, 5.0, 7.0), "#ffffff", 150.0, 1.0)
