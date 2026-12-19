import sys, os, re, json, glob, difflib, subprocess, numpy as np, soundfile as sf
sys.path.insert(0, "/root/repo/shorts5_1cm"); sys.path.insert(0, "/root/vo2")
from story import LINES
from asr import asr
tl = json.load(open("/root/repo/shorts5_1cm/timeline_v1.json")); st = tl["starts"] + [165.0]
NUM = [("17", "십칠"), ("1", "일"), ("2", "이")]
def norm(s):
    s = s.replace("센트", "센티")
    for a, b in NUM: s = s.replace(a, b)
    return re.sub(r"[^가-힣]", "", s)
def finish(w, sr):
    a = np.where(np.abs(w) > 0.01)[0]
    s0 = max(0, a[0] - int(.03 * sr)); end = a[-1]
    tail = int(0.35 * sr)
    w = np.concatenate([w, np.zeros(tail, np.float32)])[s0:end + tail]
    e = end - s0; f0 = e + int(0.08 * sr)                     # 말끝 꼬리 0.08초는 그대로, 그 뒤만 부드럽게 페이드
    n = len(w) - f0
    if n > 0: w[f0:] *= np.cos(np.linspace(0, np.pi / 2, n)) ** 2
    return w, e / sr
rep = []
for i, L in enumerate(LINES):
    meta = json.load(open(f"/root/vo2/takes/{i:02d}.json"))
    room = st[i + 1] - st[i] - 0.1                              # 말은 다음 줄 시작 0.1초 전까지 끝나야 함
    tgt = norm(meta["txt"])
    best = None
    for tk in meta["takes"]:
        w, sr = sf.read(tk["file"], dtype="float32")
        w2, speech = finish(w, sr)
        hyp = norm(asr(w2, sr))
        sim = difflib.SequenceMatcher(None, tgt, hyp).ratio()
        endok = hyp[-2:] == tgt[-2:] or L["spk"] == "crowd"
        fits = speech <= room
        a_ = np.where(np.abs(w2) > 0.01)[0]; e_ = a_[-1]
        relend = float(np.abs(w2[max(0, e_ - int(.05 * sr)):e_]).max() / np.abs(w2).max())   # 말끝이 뚝 끊기면 큼
        score = sim + (0.3 if endok else 0) + (0.2 if fits else -0.5 * (speech - room)) - abs(tk["sp"] - 1.1) * 0.3 - max(0.0, relend - 0.12) * 2.0
        c = dict(tk, sim=round(sim, 3), endok=endok, speech=round(speech, 2), room=round(room, 2), hyp=hyp, score=score, relend=round(relend, 2))
        if best is None or score > best["score"]: best = c
    w, sr = sf.read(best["file"], dtype="float32"); w, speech = finish(w, sr)
    if speech > room:                                            # 음높이 유지 길이 조정 (최대 8%)
        f = min(1.08, speech / room)
        tmp = f"/root/vo2/out/_t{i:02d}.wav"; sf.write(tmp, w, sr)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-filter:a", f"atempo={f:.4f}", f"/root/vo2/out/_s{i:02d}.wav"], check=True)
        w, sr = sf.read(f"/root/vo2/out/_s{i:02d}.wav", dtype="float32"); best["tempo"] = round(f, 3)
        speech /= f
    w = w / max(1e-6, np.abs(w).max()) * 0.89
    sf.write(f"/root/vo2/out/{i:02d}.wav", w, sr)
    best["final_speech"] = round(speech, 2); best["final_len"] = round(len(w) / sr, 2)
    best["final_asr"] = norm(asr(w, sr))
    rep.append(best)
    print(i, best["file"].split("/")[-1], best["relend"], best["sp"], best["steps"], best["sim"], best["endok"], best["speech"], best["room"], best.get("tempo", ""), "|", tgt, "|", best["final_asr"], flush=True)
json.dump(rep, open("/root/vo2/out/report.json", "w"), ensure_ascii=False, indent=1)
