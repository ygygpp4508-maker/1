"""실제 카메라(bake)로 장면마다 샷을 검사하고, 사람 가림/뒷모습이면 카메라 각도(az)·크기를 바꿔 다시 검사.
결과는 shot_overrides.json ("장면:샷" -> {az, size}) 에 쌓이고 build_clip.py 가 읽는다.
usage: python fixshots.py <engine_root> [seg ...]"""
import json, math, os, subprocess, sys

H = os.path.dirname(os.path.abspath(__file__))
eng = sys.argv[1]
B = os.path.join(eng, "bounce")
CN = os.environ.get("CLIPN", "dept_store")
CLIP = os.path.join(B, "clips", CN)
OVF = os.environ.get("OVF", os.path.join(H, "shot_overrides.json"))
TAN = math.tan(math.radians(13))
TWINS = {"dh", "dhc", "dhn"}


def bake(seg, out):
    subprocess.run(["/tmp/bvenv/bin/python", "run.py", "clips/%s/story.py" % CN, "--out", out, "--curves"],
                   cwd=B, env=dict(os.environ, SEG=str(seg)), capture_output=True)
    return json.load(open(os.path.join(out, "bake.json")))


def shot_bad(frames, cut, shot):
    on = shot["on"]
    names = [on] if isinstance(on, str) else list(on)
    if any(str(n).startswith("prop:") for n in names):
        if shot.get("size") in ("wide",) or (isinstance(shot.get("size"), float) and shot["size"] <= 0.5):
            return 0
        names = []
    subj = set(names)
    if subj & TWINS:
        subj |= TWINS
    n = 0
    for f in frames[::3]:
        if f.get("cut") != cut:
            continue
        p, t = f["cam"]["pos"], f["cam"].get("target")
        if not t:
            continue
        acts = {k: v for k, v in f["actors"].items() if v.get("vis", True) is not False}
        dx, dy = t[0] - p[0], t[1] - p[1]
        L = math.hypot(dx, dy) or 1e-6
        ux, uy = dx / L, dy / L
        bad = False
        if len(names) == 1 and names[0] in acts and not shot.get("follow"):
            v = acts[names[0]]
            fx, fy = -math.sin(v["yaw"]), math.cos(v["yaw"])
            cx, cy = p[0] - v["loc"][0], p[1] - v["loc"][1]
            ang = math.degrees(math.acos(max(-1, min(1, (fx * cx + fy * cy) / (math.hypot(cx, cy) or 1)))))
            bad |= ang > 80
        for k, v in acts.items():
            if k in subj:
                continue
            vx, vy = v["loc"][0] - p[0], v["loc"][1] - p[1]
            along = vx * ux + vy * uy
            lat = abs(vx * uy - vy * ux)
            if 0.3 < along < L - 2.5 and lat < along * TAN + 0.8:
                bad = True
        n += bad
    return n


def main():
    segs = [int(s) for s in sys.argv[2:]] or list(range(45))
    ov = json.load(open(OVF)) if os.path.exists(OVF) else {}
    for seg in segs:
        plan_p = os.path.join(CLIP, "plan.json")
        plan = json.load(open(plan_p))
        beat = plan["beats"][seg]
        out = "/tmp/fx%s_%d" % (CN, seg)
        b = bake(seg, out)
        for j, shot in enumerate(beat["shots"]):
            cut = j + 1
            base = dict(az=shot["az"], size=shot["size"])
            nb = shot_bad(b["frames"], cut, shot)
            if not nb:
                continue
            best = (nb, base)
            sizes = [shot["size"]] + (["close"] if shot["size"] == "medium" else [])
            done = False
            for sz in sizes:
                for d in (20, -20, 35, -35, 50, -50, 65, -65):
                    cand = dict(az=base["az"] + d, size=sz)
                    plan = json.load(open(plan_p))
                    plan["beats"][seg]["shots"][j].update(cand)
                    json.dump(plan, open(plan_p, "w"), ensure_ascii=False, indent=1)
                    bb = bake(seg, out)
                    n2 = shot_bad(bb["frames"], cut, plan["beats"][seg]["shots"][j])
                    if n2 < best[0]:
                        best = (n2, cand)
                    if n2 == 0:
                        done = True
                        break
                if done:
                    break
            plan = json.load(open(plan_p))
            plan["beats"][seg]["shots"][j].update(best[1])
            json.dump(plan, open(plan_p, "w"), ensure_ascii=False, indent=1)
            if best[1] != base:
                ov["%d:%d" % (seg, j)] = best[1]
            print("seg %d shot %d: bad %d -> %d  %s -> %s" % (seg, j, nb, best[0], base, best[1]), flush=True)
            b = bake(seg, out)
        json.dump(ov, open(OVF, "w"), indent=1)


main()
