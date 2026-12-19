# -*- coding: utf-8 -*-
"""이미 렌더한 영상의 대사 자리에 맞춰 음성을 또렷하게 다시 녹음 (Supertonic 3, OpenRAIL-M).

배경: 1.4배 속도로 녹음하면 Supertonic 이 문장 끝 단어를 자주 먹어서 "음성이 끊긴다"(코르소 2026-12-19).
      쉼표 단위로 잘게 나눠 녹음하면 짧은 조각은 오히려 발음이 뭉개짐 (시험해 봄).
방법: 줄 전체를 1.2배로 또렷하게 여러 번 녹음 → 한국어 ASR 로 받아쓰기해 대본과 제일 맞는 것(끝 단어 포함) 선택
      → ffmpeg atempo(음 높이 유지)로 원래 자리(다음 대사 시작 전)까지 길이만 맞춤.

usage: python tts_fit.py <model_dir> <out_dir> <clip_dir> [speed=1.2]   (ONLY=1,2 이면 그 줄만)
"""
import json
import re
import os
import subprocess
import sys
import tempfile

import numpy as np
import soundfile as sf
import sherpa_onnx

import tts as T
import tts_phrase as P
from story import LINES

TOTAL = 165.0


def atempo(x, sr, f):
    if abs(f - 1.0) < 0.005:
        return x
    d = tempfile.mkdtemp()
    a, b = os.path.join(d, "a.wav"), os.path.join(d, "b.wav")
    sf.write(a, x, sr)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a, "-af", "atempo=%.4f" % f, b], check=True)
    y, _ = sf.read(b, dtype="float32")
    return y


def abrupt(x, sr):
    """말끝이 얼마나 뚝 끊기는지: 마지막 60ms 소리 크기 / 전체 평균 (높을수록 끊김)."""
    e = np.abs(x) / (np.abs(x).max() + 1e-9)
    idx = np.where(e > 0.02)[0]
    if len(idx) < 10:
        return 0.0
    end, w = idx[-1], int(0.06 * sr)
    return float(np.sqrt(np.mean(x[max(0, end - w):end] ** 2)) / (np.sqrt(np.mean(x[idx[0]:end] ** 2)) + 1e-9))


def main():
    model_dir, out, clip = sys.argv[1], sys.argv[2], sys.argv[3]
    speed = float(sys.argv[4]) if len(sys.argv) > 4 else 0.85   # 코르소: 맨 처음(1편) 속도 0.85
    os.makedirs(out, exist_ok=True)
    subs = json.load(open(os.path.join(clip, "subs.json"), encoding="utf8"))["subs"]
    tts = T.make_tts(model_dir)
    only = {int(k) for k in os.environ.get("ONLY", "").split(",") if k}
    rep_path = os.path.join(out, "report.json")
    report = json.load(open(rep_path)) if os.path.exists(rep_path) else {}
    for k, s in enumerate(subs):
        i = s["i"]
        if only and i not in only:
            continue
        ln = LINES[i]
        say = ln.get("say", ln["tts"])      # say: 읽기 전용 문장 (자막은 tts/cap 그대로)
        if len(P.norm(say)) <= 14:          # 짧은 줄은 쉼표/마침표에서 뚝 끊어 읽음: 읽기 문장에서만 빼기 (자막은 그대로)
            say = re.sub(r"[,.]+", " ", say).strip()
        says = [say]
        if "!" in say:                       # 느낌표에서 소리가 뚝 끊김 (코르소 2026-12-19): 읽기 문장에서만 바꿔 시험
            says = [re.sub(r"!\s*$", "", say).replace("!", ","), say.replace("!", "~")]
        slot = (subs[k + 1]["t0"] if k + 1 < len(subs) else TOTAL - 1.0) - s["t0"] - 0.10
        g = sherpa_onnx.GenerationConfig()
        g.sid = T.VOICE[ln["spk"]]
        g.num_steps = 10
        g.extra = {"lang": "ko"}
        best = None
        for attempt in range(int(os.environ.get("TRIES", "14"))):
            g.speed = ln.get("spd", speed) * T.SPEED.get(ln["spk"], 1.0)
            a = tts.generate(says[attempt % len(says)], g)
            sr = a.sample_rate
            x = P.trim(np.asarray(a.samples, dtype=np.float32), sr)
            speech = len(x) / sr - 0.30            # 꼬리(여유 무음)는 다음 줄과 조금 겹쳐도 됨: 말 부분만 자리에 맞춤
            f = max(1.0, speech / slot)
            if f > 1.32:                       # 너무 줄여야 하면 이 녹음은 불리: 점수 깎기
                pen = 0.1
            else:
                pen = 0.0
            y = atempo(x, sr, min(f, 1.32))
            sc, hyp = P.score(y, sr, ln["tts"])  # 실제로 들어갈 (줄인) 소리로 검사
            sc -= pen
            if len(says) > 1:
                sc -= 0.1 * abrupt(np.asarray(a.samples, dtype=np.float32), sr)
            if best is None or sc > best[0]:
                best = (sc, y, hyp, f)
            if sc >= 0.97 and attempt >= 1:
                break
        sc, y, hyp, f = best
        old = report.get(str(i))
        if old and old.get("score", -1) >= sc and os.path.exists(os.path.join(out, "line_%02d.wav" % i)):
            print("%2d keep old %.2f >= %.2f" % (i, old["score"], sc), flush=True)
            continue
        y = y / (np.abs(y).max() + 1e-6) * 0.9     # 뒤를 자르지 않음 (예전엔 자리 길이로 잘라 말끝이 끊김)
        sf.write(os.path.join(out, "line_%02d.wav" % i), y, sr)
        report[str(i)] = dict(text=ln["tts"], asr=hyp, score=round(sc, 3), tempo=round(f, 3),
                              dur=round(len(y) / sr, 2), slot=round(slot, 2), tries=attempt + 1)
        json.dump(report, open(rep_path, "w"), ensure_ascii=False, indent=1)
        print("%2d %.2f x%.2f (%2d) %s || %s" % (i, sc, f, attempt + 1, ln["tts"], hyp), flush=True)


if __name__ == "__main__":
    main()
