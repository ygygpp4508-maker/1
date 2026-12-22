"""20편 engine_ext: 실내 세트에서 카메라가 벽 밖으로 나가지 않게 (벽이 숨겨져 하늘이 보이는 것 방지).
bake 직후 프레임마다 카메라가 방 상자 밖이면, 바라보는 점 쪽으로 당겨 상자 안에 두고
같은 거리의 화면 크기가 유지되도록 화각(fov)을 넓힘 (최대 MAXFOV)."""
import math

MARGIN = 0.45
MAXFOV = 96.0
ROOMS = {   # set -> (x0, y0, x1, y1, z1)  세트 창 README 의 안전 구역
    "hp_classroom": (-11.4, -11.4, 11.4, 11.4, 10.8),
    "hp_hall": (-19.4, -13.0, 19.4, 15.4, 23.0),
    "jb_square": (-25.0, -21.5, 25.0, 17.6, 40.0),        # 21편: 광장 (카메라 y<18, 시계탑 앞면 y=-24)
    "jb_tower_in": (-9.4, -9.4, 9.4, 9.4, 31.0),          # 21편: 시계탑 안
    "jb_throne": (-11.4, -15.6, 11.4, 9.4, 16.0),         # 21편: 알현실
}


def clamp(data):
    box = ROOMS.get(data.get("set"))
    if not box:
        return 0
    x0, y0, x1, y1, z1 = box
    lo = (x0 + MARGIN, y0 + MARGIN, 0.6)
    hi = (x1 - MARGIN, y1 - MARGIN, z1 - MARGIN)
    n = 0
    for fr in data["frames"]:
        c = fr.get("cam")
        if not c or "target" not in c:
            continue
        p, T = c["pos"], c["target"]
        if all(lo[i] <= p[i] <= hi[i] for i in range(3)):
            continue
        s = 1.0
        for i in range(3):
            d = p[i] - T[i]
            if p[i] > hi[i] and d > 1e-6:
                s = min(s, (hi[i] - T[i]) / d)
            if p[i] < lo[i] and d < -1e-6:
                s = min(s, (lo[i] - T[i]) / d)
        s = max(0.08, s)
        d0 = math.dist(p, T)
        q = [T[i] + s * (p[i] - T[i]) for i in range(3)]
        d1 = math.dist(q, T)
        f = math.degrees(2 * math.atan(math.tan(math.radians(c["fov"]) / 2) * d0 / max(d1, 1e-3)))
        c["pos"] = q
        c["fov"] = min(MAXFOV, f)
        n += 1
    return n
