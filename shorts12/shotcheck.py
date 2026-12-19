"""bake.json 으로 구도 자동 점검: 주인공 뒷모습(얼굴이 카메라 반대), 다른 인물이 카메라와 주인공 사이를 가림.
usage: python shotcheck.py <bake.json> [...]"""
import json, math, sys

TAN = math.tan(math.radians(15))


def check(path, verbose=False):
    b = json.load(open(path))
    fr = b["frames"]
    out = []
    for i in range(0, len(fr), 4):
        f = fr[i]
        cam = f["cam"]; p = cam["pos"]; t = cam.get("target")
        if not t:
            continue
        acts = {k: v for k, v in f["actors"].items() if v.get("vis", True) is not False}
        if not acts:
            continue
        # 주인공: 목표점에 가장 가까운 사람 (2.0 안)
        subj, dmin = None, 9e9
        for k, v in acts.items():
            d = math.hypot(v["loc"][0] - t[0], v["loc"][1] - t[1])
            if d < dmin:
                subj, dmin = k, d
        dx, dy = p[0] - t[0], p[1] - t[1]
        L = math.hypot(dx, dy) or 1e-6
        issues = []
        if subj and dmin < 1.6:
            yw = acts[subj]["yaw"]
            fx, fy = -math.sin(yw), math.cos(yw)
            sv = acts[subj]["loc"]
            cx, cy = p[0] - sv[0], p[1] - sv[1]
            ang = math.degrees(math.acos(max(-1, min(1, (fx * cx + fy * cy) / (math.hypot(cx, cy) or 1)))))
            if ang > 75:
                issues.append("back:%s:%d" % (subj, ang))
        ux, uy = -dx / L, -dy / L          # camera -> target
        for k, v in acts.items():
            if k == subj and dmin < 1.6:
                continue
            vx, vy = v["loc"][0] - p[0], v["loc"][1] - p[1]
            along = vx * ux + vy * uy
            lat = abs(vx * uy - vy * ux)
            if 0.3 < along < L - 1.2 and lat < along * TAN + 1.6:
                issues.append("block:%s(%.1f/%.1f)" % (k, along, lat))
        if issues:
            out.append((i + 1, issues))
    return out, len(fr)


if __name__ == "__main__":
    for pth in sys.argv[1:]:
        o, n = check(pth)
        bad = len(o)
        print(pth, "frames", n, "bad samples", bad, (o[0] if o else ""), (o[-1] if len(o) > 1 else ""))
