import sys, os, re, json, difflib, subprocess, numpy as np, soundfile as sf
sys.path.insert(0, "/root/repo/shorts5_1cm")
from story import LINES
from supertonic import TTS
t = TTS(model="supertonic-3"); SR = t.sample_rate
VO = {"narr": "M1", "hajun": "M1", "ryujin": "M3", "somi": "F2"}
part = int(sys.argv[1]); nparts = int(sys.argv[2])

def tts_text(s):
    s = re.sub(r"(^|\s)(\S{1,2}),\s", r"\1\2 ", s)          # '야, ' '자, ' 같은 짧은 말 뒤 쉼표 빼기
    if len(s.replace(" ", "")) <= 10:
        s = s.replace(",", "").rstrip(".")                    # 짧은 줄은 쉼표·마침표 빼기
    return s

def syn(txt, v, sp, steps):
    w, _ = t.synthesize(txt, voice_style=t.get_voice_style(v), lang="ko", speed=sp, total_steps=steps)
    return np.asarray(w, np.float32).squeeze()

for i, L in enumerate(LINES):
    if i % nparts != part or not re.search(r"[!?]", L["tts"]):
        continue
    txt = tts_text(L["tts"])
    variants = [txt, re.sub(r"[!?]", ".", txt), re.sub(r"[!?.]+(\s|$)", r"...\1", txt), re.sub(r"[!?](\s|$)", r"\g<0>", txt).rstrip() + " ~"]
    takes = []
    for vi, vt in enumerate(variants):
      for sp in (1.05, 1.1, 1.15, 1.2):
        for steps in (12, 16):
            if L["spk"] == "crowd":
                ws = [syn(vt, v, sp * f, steps) for v, f in [("F1", 1.0), ("M2", .95), ("F4", 1.05), ("M4", 1.0), ("F3", .97), ("M5", 1.03)]]
                n = max(len(x) for x in ws) + int((0.04 * len(ws) + .1) * SR); w = np.zeros(n, np.float32)
                for k, x in enumerate(ws):
                    o = int(k * 0.04 * SR); w[o:o + len(x)] += x * 0.45
            else:
                w = syn(vt, VO[L["spk"]], sp * (1.06 if L["spk"] in ("ryujin", "somi") else 1.0), steps)
            fn = f"/root/vo2/takes/{i:02d}_{vi}_{sp}_{steps}.wav"
            sf.write(fn, w, SR)
            takes.append(dict(file=fn, sp=sp, steps=steps))
    json.dump(dict(i=i, txt=txt, takes=takes), open(f"/root/vo2/takes/{i:02d}.json", "w"), ensure_ascii=False)
    print(i, txt, flush=True)
