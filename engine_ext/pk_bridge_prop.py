# -*- coding: utf-8 -*-
"""28편 소품 pk_bridge_fall: 출렁다리 널빤지가 뒤(-y)에서부터 차례로 떨어짐 (1->60 프레임). 전부 직접 모델링 (상업용 OK).
원점 (0,0,0) 에 그대로 놓고, 세트 룩은 pk_bridge_blue+broken 을 쓴다 (세트의 널과 겹치지 않게). 늦추려면 props 의 delay.
"""
import math
import random


def pk_bridge_fall(k):
    """널빤지 14장 (y -33..-7): 한쪽 끈이 먼저 뚝, 튀어 올랐다가 기울며 물로 떨어짐."""
    import bpy
    import pk_kitb as P
    import tw_props as T
    r = random.Random(2803)
    L = [p for p in P.plank_list() if p[1] < P.CUT]
    for (i, y, yaw, c, ln) in L:
        ob = bpy.data.objects.new("pk_fall_%02d" % i, P.plank_mesh("pk_fallm%02d" % i, c, ln))
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = k.root
        f0 = 2 + i * 40.0 / (len(L) - 1)
        s = 1 if r.random() < 0.5 else -1
        sx, sz = r.uniform(26, 70) * r.choice((-1, 1)), r.uniform(-24, 24)
        loc, rot = [], []
        for f in range(1, 65):
            t = max(0.0, f - f0)
            a = min(1.0, t / 4.0)
            q = max(0.0, t - 2.5)
            z = 0.62 * t - 0.06 * t * t                                                                  # 먼저 1.6쯤 튀어 올라 앞에서도 보이고, 물로 떨어짐
            u = min(1.0, q / 14.0)
            loc.append((f, (s * 0.7 * u, y, max(z, -17.0))))
            rot.append((f, (sx * u, s * (16 * a * a + 34 * u), yaw + sz * u)))
        T._keys(ob, "location", loc, "LINEAR")
        T._keys(ob, "rotation_euler", rot, "LINEAR", deg=True)


BUILDERS = {"pk_bridge_fall": pk_bridge_fall}
SIZES = {"pk_bridge_fall": dict(size=(8.0, 30.0, 1.0))}
