# -*- coding: utf-8 -*-
"""인물·펭귄이 오기 전에 구도만 보는 임시 클립 door_tmp (22편 인물 + 손잡이로 대신한 펭귄)."""
import json, os, shutil
C = "/home/user/eng/bounce/clips/"
shutil.rmtree(C + "door_tmp", ignore_errors=True)
shutil.copytree(C + "door_day", C + "door_tmp")
p = json.load(open(C + "door_tmp/plan.json"))
p["cast"] = dict(jo="cl_woojin", yu="cl_seoa", ke="cl_halmi", da="cl_dojin", dh="cl_dojin_wash", ne="cl_hunter0", l0="cl_citizen0",
                 l1="cl_citizen1", l2="cl_citizen2", l3="cl_citizen3", l4="cl_hunter1", l5="cl_hunter2")
drop = ()
for b in p["beats"]:
    q = []
    for x in b.get("props", []):
        if x["prop"].startswith("XX"):
            x["prop"] = "dr_handle"; x["pos"][2] += 1.3; x["scale"] = 0.9; x.pop("path", None)
        elif x["prop"].startswith(drop):
            x["prop"] = "dr_handle"; x["scale"] = 0.02
        q.append(x)
    b["props"] = q
    for d in b["do"]:
        if d.get("do") == "hold" and str(d.get("prop", "")).startswith("dr_") and False:
            d["prop"] = "dr_keyring"
json.dump(p, open(C + "door_tmp/plan.json", "w"), ensure_ascii=False)
