# -*- coding: utf-8 -*-
"""Supertonic 3 (OpenRAIL-M, 상업적 이용 가능) 로 한국어 내레이션 생성.
usage: python tts.py <model_dir> <out_dir> [speed]
"""
import json, os, sys
import numpy as np
import soundfile as sf
import sherpa_onnx
from story import LINES

VOICE = {"narr": 1, "girl": 1, "mom": 2, "dad": 6, "crowd": 8}   # 0~4 여성, 5~9 남성 (주인공 소녀 = 1, 엄마 = 2)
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
        g.speed = speed * (1.08 if ln["spk"] == "crowd" else 1.0)
        g.num_steps = 10
        g.extra = {"lang": "ko"}
        a = tts.generate(ln["tts"], g)
        x = np.asarray(a.samples, dtype=np.float32)
        # 앞뒤 무음 정리
        thr = 0.01
        idx = np.where(np.abs(x) > thr)[0]
        if len(idx):
            x = x[max(0, idx[0] - 800): idx[-1] + 2400]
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
