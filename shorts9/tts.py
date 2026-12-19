# -*- coding: utf-8 -*-
"""Supertonic 3 (OpenRAIL-M, 상업적 이용 가능) 로 한국어 내레이션 생성.
usage: python tts.py <model_dir> <out_dir> [speed]
"""
import json, os, sys
import numpy as np
import soundfile as sf
import sherpa_onnx
from story import LINES

VOICE = {"narr": 1, "sy": 1, "v_sy": 1, "dy": 0, "mom": 3, "v_mom": 3, "gp": 9, "v_granny": 4, "v_young": 2}   # 5~9 남성, 0~4 여성
SPEED = {"gp": 0.85, "v_granny": 0.8, "v_young": 0.8, "v_sy": 0.9, "v_mom": 0.92, "mom": 0.95, "dy": 1.0}
PITCH = {"friend": 1.0}


def make_tts(d):
    m = sherpa_onnx.OfflineTtsSupertonicModelConfig(
        duration_predictor=d + "/duration_predictor.int8.onnx",
        text_encoder=d + "/text_encoder.int8.onnx",
        vector_estimator=d + "/vector_estimator.int8.onnx",
        vocoder=d + "/vocoder.int8.onnx",
        tts_json=d + "/tts.json",
        unicode_indexer=d + "/unicode_indexer.bin",
        voice_style=d + "/voice.bin")
    cfg = sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(supertonic=m, num_threads=4))
    return sherpa_onnx.OfflineTts(cfg)


_ASR = []


def _hangul(s):
    import re
    nums = {"0": "영", "1": "일", "2": "이", "3": "삼", "4": "사", "5": "오", "6": "육", "7": "칠", "8": "팔", "9": "구"}
    return re.sub(r"[^가-힣]", "", "".join(nums.get(c, c) for c in s))


def asr_score(x, sr, text):
    """한국어 ASR(sherpa-onnx zipformer, Apache-2.0)로 받아쓰기해서 대본과 비슷한 정도(0~1)."""
    import difflib
    import glob
    if not _ASR:
        d = os.environ.get("ASR_DIR", "/tmp/tts/sherpa-onnx-zipformer-korean-2024-06-24/")
        _ASR.append(sherpa_onnx.OfflineRecognizer.from_transducer(
            encoder=glob.glob(d + "encoder*int8.onnx")[0], decoder=glob.glob(d + "decoder*int8.onnx")[0],
            joiner=glob.glob(d + "joiner*int8.onnx")[0], tokens=d + "tokens.txt", num_threads=4))
    s = _ASR[0].create_stream()
    s.accept_waveform(sr, x)
    _ASR[0].decode_stream(s)
    a, b = _hangul(s.result.text), _hangul(text)
    return difflib.SequenceMatcher(None, a, b).ratio() * min(1.0, len(a) / max(1, len(b)) + 0.15)


def main():
    model_dir, out = sys.argv[1], sys.argv[2]
    speed = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
    os.makedirs(out, exist_ok=True)
    tts = make_tts(model_dir)
    meta = []
    only = {int(k) for k in os.environ.get("ONLY", "").split(",") if k}   # re-voice only these lines
    for i, ln in enumerate(LINES):
        if only and i not in only:
            continue
        g = sherpa_onnx.GenerationConfig()
        g.sid = VOICE[ln["spk"]]
        g.speed = speed * SPEED.get(ln["spk"], 1.0)
        g.num_steps = 10
        g.extra = {"lang": "ko"}
        best = None
        for attempt in range(16):           # Supertonic 은 매번 조금 달라서 가끔 단어를 빼먹음: ASR 로 확인해 제일 잘 된 것
            if attempt == 8:
                g.speed *= 0.9                 # 짧은 줄은 조금 느리게 하면 끝 단어를 덜 빼먹음
            a = tts.generate(ln["tts"], g)
            x = np.asarray(a.samples, dtype=np.float32)
            sc = asr_score(x, a.sample_rate, ln["tts"])
            if best is None or sc > best[0]:
                best = (sc, x)
            if sc > 0.95:
                break
        x = best[1]
        print("   asr %.2f (%d tries)" % (best[0], attempt + 1), flush=True)
        # 앞뒤 무음 정리
        x = x / (np.abs(x).max() + 1e-6)
        thr = 0.006
        idx = np.where(np.abs(x) > thr)[0]
        if len(idx):
            x = x[max(0, idx[0] - 1600): idx[-1] + int(0.35 * a.sample_rate)]
        x = x / (np.abs(x).max() + 1e-6) * 0.9
        f = os.path.join(out, f"line_{i:02d}.wav")
        sf.write(f, x, a.sample_rate)
        meta.append(dict(file=f, dur=len(x) / a.sample_rate, sr=a.sample_rate))
        print(i, round(meta[-1]["dur"], 2), ln["tts"], flush=True)
    if only:
        return
    json.dump(meta, open(os.path.join(out, "meta.json"), "w"), ensure_ascii=False, indent=1)
    print("total speech", round(sum(m["dur"] for m in meta), 1))


if __name__ == "__main__":
    main()
