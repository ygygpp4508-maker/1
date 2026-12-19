# -*- coding: utf-8 -*-
"""8편 나레이션 다시 녹음 (코르소 2026-12-19: 목소리가 끊김).
1.5배 대신 1.2배로 또렷하게, 줄마다 여러 번 녹음해 받아쓰기(ASR)가 대본과 가장 잘 맞고 끝말까지 들린 것을 고름.
앞뒤 자르기는 여유 있게 (뒤 0.3초) + 짧은 페이드. usage: tts_fix.py <model> <out_dir> [speed] [only]"""
import difflib, glob, json, os, re, sys
import numpy as np, sherpa_onnx, soundfile as sf
import tts as T
from story import LINES

NUM = {"10": "십", "0": "영", "1": "한", "25": "스물다섯", "15": "열다섯", "5": "다섯"}


def norm(s):
    for k, v in sorted(NUM.items(), key=lambda kv: -len(kv[0])):
        s = s.replace(k, v)
    return re.sub(r"[^가-힣]", "", s)


def score(heard, want):
    a, b = norm(heard), norm(want)
    r = difflib.SequenceMatcher(None, a, b).ratio()
    end = 1.0 if a[-2:] == b[-2:] else (0.5 if a[-1:] == b[-1:] else 0.0)
    return r * 0.8 + end * 0.2 - 0.3 * max(0, len(b) - len(a)) / max(1, len(b))


def main():
    model, out = sys.argv[1], sys.argv[2]
    speed = float(sys.argv[3]) if len(sys.argv) > 3 else 1.2
    only = {int(k) for k in sys.argv[4].split(",")} if len(sys.argv) > 4 else None
    os.makedirs(out, exist_ok=True)
    tts = T.make_tts(model)
    d = "/tmp/tts/sherpa-onnx-zipformer-korean-2024-06-24/"
    asr = sherpa_onnx.OfflineRecognizer.from_transducer(encoder=glob.glob(d + "encoder*int8.onnx")[0],
        decoder=glob.glob(d + "decoder*int8.onnx")[0], joiner=glob.glob(d + "joiner*int8.onnx")[0],
        tokens=d + "tokens.txt", num_threads=4)
    rep = {}
    if os.path.exists(os.path.join(out, os.environ.get("REP", "report.json"))):
        rep = json.load(open(os.path.join(out, os.environ.get("REP", "report.json"))))
    for i, ln in enumerate(LINES):
        if only is not None and i not in only:
            continue
        g = sherpa_onnx.GenerationConfig()
        g.sid = T.VOICE[ln["spk"]]
        g.speed = speed * T.SPEED.get(ln["spk"], 1.0)
        g.num_steps = 12
        g.extra = {"lang": "ko"}
        best = None
        for k in range(10):
            a = tts.generate(ln["tts"], g)
            x = np.asarray(a.samples, dtype=np.float32)
            sr = a.sample_rate
            x = x / (np.abs(x).max() + 1e-6)
            idx = np.where(np.abs(x) > 0.003)[0]
            if len(idx):
                x = x[max(0, idx[0] - int(0.06 * sr)): idx[-1] + int(0.30 * sr)]
            f = int(0.03 * sr)
            x[:f] *= np.linspace(0, 1, f)
            x[-f:] *= np.linspace(1, 0, f)
            x = x * 0.9
            s = asr.create_stream()
            s.accept_waveform(sr, x)
            asr.decode_stream(s)
            sc = score(s.result.text, ln["tts"]) if len(norm(ln["tts"])) > 3 else 1.0
            if best is None or sc > best[0]:
                best = (sc, x, sr, s.result.text)
            if sc > 0.97 and k >= 2:
                break
        sc, x, sr, heard = best
        sf.write(os.path.join(out, "line_%02d.wav" % i), x, sr)
        rep[str(i)] = dict(score=round(sc, 3), dur=round(len(x) / sr, 2), heard=heard, want=ln["tts"])
        print(i, "%.2f" % sc, "%.2f" % (len(x) / sr), ln["tts"], "=>", heard, flush=True)
        json.dump(rep, open(os.path.join(out, os.environ.get("REP", "report.json")), "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
