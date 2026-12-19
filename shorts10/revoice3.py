# -*- coding: utf-8 -*-
"""3차: 말끝 꼬리 살리기. 줄마다 다시 만들되, 마지막 소리 뒤 0.35초 여유 + 부드러운 페이드아웃을 남긴다.
말 부분만 원래 길이(slot)에 맞추고 꼬리는 다음 줄 사이 쉬는 틈으로 넘어간다(build_clip 이 slots.json 으로 타이밍 고정).
짧은 줄은 읽기 문장에서 쉼표·마침표를 빼서 뚝뚝 끊기지 않게.
usage: python revoice3.py <model_dir> <out_dir> <slots.json> <lines comma> [speed]"""
import json, os, subprocess, sys, tempfile
import numpy as np, soundfile as sf, sherpa_onnx
from story import LINES
import tts as T
import revoice2 as R

SAY = dict(R.SAY)
SAY.update({29: "그런데 그 빛들이 전부, 놈의 손바닥으로 빨려 들어갔다.", 5: "다음 세라핀", 9: "다음 리안", 11: "등급 에프", 20: "그걸로는 아무것도 못 지켜",
            21: "알아 그래도 놓기 싫어", 27: "전원 공격!", 30: "돌려주마", 32: "서리왕관이 두 동강 났다",
            34: "그건 뭐지?", 41: "다 돌려줘", 44: "꼴찌라며", 14: "저거 땔감 아니야?"})
TAIL, FADE = 0.35, 0.15


def shape(x, sr, slot):
    """앞 무음 정리, 말 끝(마지막 소리+0.12초)까지를 slot 길이에 맞추고 꼬리 0.35초를 페이드로 붙인다."""
    x = x / (np.abs(x).max() + 1e-6)
    idx = np.where(np.abs(x) > 0.004)[0]
    x = x[max(0, idx[0] - 1600):]
    end = idx[-1] - max(0, idx[0] - 1600)
    body_len = end + int(0.12 * sr)
    r = body_len / sr / slot
    with tempfile.TemporaryDirectory() as t:
        sf.write(t + "/a.wav", x, sr)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", t + "/a.wav", "-af", "atempo=%.5f" % r, t + "/b.wav"], check=True)
        y, _ = sf.read(t + "/b.wav", dtype="float32")
    n = int(round((slot + TAIL) * sr))
    y = np.pad(y, (0, max(0, n - len(y))))[:n]
    f = int(FADE * sr)
    y[-f:] *= np.cos(np.linspace(0, np.pi / 2, f)) ** 2
    return y / (np.abs(y).max() + 1e-6) * 0.9, r


def main():
    model, out, slots = sys.argv[1], sys.argv[2], json.load(open(sys.argv[3]))
    todo = [int(k) for k in sys.argv[4].split(",")]
    speed = float(sys.argv[5]) if len(sys.argv) > 5 else 1.08
    os.makedirs(out, exist_ok=True)
    eng = T.make_tts(model)
    for i in todo:
        ln = LINES[i]; slot = slots[i]; ref = ln["tts"]
        g = sherpa_onnx.GenerationConfig()
        g.sid = T.VOICE[ln["spk"]]; g.num_steps = 24; g.extra = {"lang": "ko"}
        best = None
        for k in range(int(os.environ.get("TRIES", "16"))):
            g.speed = speed * T.SPEED.get(ln["spk"], 1.0) * (1.0, 0.95, 0.9, 1.04)[k % 4]
            a = eng.generate(SAY.get(i, ref), g)
            x = np.asarray(a.samples, dtype=np.float32); sr = a.sample_rate
            y, r = shape(x, sr, slot)
            if not (0.85 <= r <= 1.2):
                continue
            sc = R.score(y, sr, ref) - 0.03 * abs(r - 1)
            if best is None or sc > best[0]:
                best = (sc, y, r)
            if best[0] >= 0.975 and k >= 1:
                break
        if best is None:
            print(i, "NOFIT", flush=True); continue
        sf.write(os.path.join(out, "line_%02d.wav" % i), best[1], 44100)
        print(i, "%.3f tempo %.3f" % (best[0], best[2]), R.hear(best[1], 44100), flush=True)


if __name__ == "__main__":
    main()
