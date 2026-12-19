BODY = {"Torso": (1, 1, 0.5), "Head": (0.6, 0.6, 0.6), "Left Arm": (0.5, 1, 0.5), "Right Arm": (0.5, 1, 0.5),
        "Left Leg": (0.5, 1, 0.5), "Right Leg": (0.5, 1, 0.5)}


def check_gaps(spec, body_min=0.06, acc_min=0.04):
    """같은 부위에 붙은 상자(몸 포함)끼리, 같은 방향을 보는 평행한 면이 겹치는 넓이가 있는데 간격이 기준보다 좁으면 보고.
    (다른 상자 속에 완전히 묻힌 면은 안 보이므로 뺌)"""
    parts = {}
    for part, boxes, _c in spec["extras"]:
        for b in boxes:
            parts.setdefault(part, []).append(("acc", b))
    bad = []
    for part, lst in parts.items():
        hx, hy, hz = BODY[part]
        allb = [("body", (0, 0, 0, 2 * hx, 2 * hy, 2 * hz))] + lst
        lo_hi = [(k, [(b[i] - b[i + 3] / 2, b[i] + b[i + 3] / 2) for i in range(3)]) for k, b in allb]

        def inside(pt, skip):
            for j, (k, r) in enumerate(lo_hi):
                if j in skip:
                    continue
                if all(r[a][0] + 1e-6 < pt[a] < r[a][1] - 1e-6 for a in range(3)):
                    return True
            return False
        for i in range(len(lo_hi)):
            for j in range(i + 1, len(lo_hi)):
                ki, ri = lo_hi[i]
                kj, rj = lo_hi[j]
                for ax in range(3):
                    o = [a for a in range(3) if a != ax]
                    ov = [(max(ri[a][0], rj[a][0]), min(ri[a][1], rj[a][1])) for a in o]
                    if any(h - l < 1e-3 for l, h in ov):
                        continue
                    for side in (0, 1):
                        d = abs(ri[ax][side] - rj[ax][side])
                        lim = body_min if "body" in (ki, kj) else acc_min
                        if d >= lim:
                            continue
                        # 겹친 넓이를 11x11 점으로 훑어, 두 면 모두 다른 상자 속에 묻히지 않은 점이 하나라도 있으면 보이는 면
                        hit = False
                        for u in range(11):
                            for v in range(11):
                                pt = [0, 0, 0]
                                for a, (l, h), f in zip(o, ov, (u / 10, v / 10)):
                                    pt[a] = l + (h - l) * (0.02 + 0.96 * f)
                                vis = 0
                                for idx, r in ((i, ri), (j, rj)):
                                    p2 = list(pt)
                                    p2[ax] = r[ax][side] + (1e-3 if side else -1e-3)
                                    if not inside(p2, {idx}):
                                        vis += 1
                                if vis == 2:
                                    hit = True
                                    break
                            if hit:
                                break
                        if hit:
                            bad.append((part, ax, side, round(d, 3), allb[i][1], allb[j][1]))
    return bad
