# -*- coding: utf-8 -*-
"""대사를 쉼표/마침표 단위 조각으로 나눠 따로 녹음 (Supertonic 3, OpenRAIL-M).

긴 줄을 한 번에 녹음하면 Supertonic 이 가끔 단어를 빼먹거나 끝을 흐려서 "음성이 끊긴다".
조각마다 여러 번 녹음해 한국어 ASR 로 받아쓰기 → 대본과 가장 맞는 것을 고르고, 짧은 쉼을 넣어 이어 붙인다.

usage: python tts_phrase.py <model_dir> <out_dir> [speed]      (ONLY=1,2,3 이면 그 줄만)
out: line_XX.wav + report.json (줄/조각별 ASR 점수와 받아쓰기)
"""
import difflib
import json
import os
import re
import sys

import numpy as np
import soundfile as sf
import sherpa_onnx

import tts as T
from story import LINES

DIG = "영일이삼사오육칠팔구"


def num_ko(n):
    """정수 -> 한자어 읽기 (ASR 가 숫자로 받아쓴 것을 대본과 비교하려고)."""
    n = int(n)
    if n == 0:
        return "영"
    out = ""
    for unit, name in ((1000, "천"), (100, "백"), (10, "십")):
        q, n = divmod(n, unit)
        if q:
            out += ("" if q == 1 else DIG[q]) + name
    if n:
        out += DIG[n]
    return out


def norm(s):
    s = re.sub(r"\d+", lambda m: num_ko(m.group()) if len(m.group()) <= 4 else m.group(), s)
    s = s.lower().replace("vip", "브이아이피").replace("b", "비")
    return re.sub(r"[^가-힣]", "", s)


def recognize(x, sr):
    T.asr_score(np.zeros(1600, np.float32), 16000, "가")       # 인식기 준비
    s = T._ASR[0].create_stream()
    pad = np.zeros(int(0.25 * sr), np.float32)                  # 끝 단어가 잘리지 않게 앞뒤 여백
    s.accept_waveform(sr, np.concatenate([pad, x, pad]))
    T._ASR[0].decode_stream(s)
    return s.result.text


def score(x, sr, ref):
    hyp = recognize(x, sr)
    a, b = norm(hyp), norm(ref)
    r = difflib.SequenceMatcher(None, a, b).ratio()
    # 끝 글자를 빼먹는 것이 제일 흔한 실패: 마지막 두 글자가 받아쓰기 끝에 없으면 감점
    if b[-2:] and b[-2:] not in a[-4:]:
        r -= 0.12
    return r, hyp


def phrases(text):
    """쉼표/마침표/물음표/느낌표 뒤에서 자르기. (조각, 뒤 쉼 길이)"""
    parts = re.findall(r"[^,.!?]+[,.!?]*", text)
    out = []
    for p in parts:
        p = p.strip()
        if not p:
            continue
        end = p[-1]
        out.append((p, 0.14 if end == "," else 0.26))
    # 너무 짧은 조각(2글자 이하)은 앞 조각에 붙여서 어색한 끊김 방지
    merged = []
    for p, g in out:
        if merged and len(norm(p)) <= 2:
            q, _ = merged[-1]
            merged[-1] = (q + " " + p, g)
        else:
            merged.append((p, g))
    return merged


def trim(x, sr, tail=0.35, fade=0.15):
    """앞뒤 무음 정리. 말끝 꼬리(작게 사라지는 마지막 음절)가 잘리지 않게 끝은 느슨하게 자르고
    (임계 0.2%, 0.35초 여유) 마지막을 부드럽게 줄인다 (코르소 2026-12-19 \"말 뒷말 끊기잖아\")."""
    x = x / (np.abs(x).max() + 1e-6)
    idx = np.where(np.abs(x) > 0.002)[0]
    if len(idx):
        x = x[max(0, idx[0] - int(0.05 * sr)): idx[-1] + int(tail * sr)]
    if len(x) < int(tail * sr):                                   # 모델 출력이 짧게 끝나면 무음으로 꼬리 채움
        x = np.concatenate([x, np.zeros(int(tail * sr), np.float32)])
    n = min(len(x), int(fade * sr))
    x = x.copy()
    x[-n:] *= np.linspace(1.0, 0.0, n) ** 2
    return x


def main():
    model_dir, out = sys.argv[1], sys.argv[2]
    speed = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
    os.makedirs(out, exist_ok=True)
    tts = T.make_tts(model_dir)
    only = {int(k) for k in os.environ.get("ONLY", "").split(",") if k}
    rep_path = os.path.join(out, "report.json")
    report = json.load(open(rep_path)) if os.path.exists(rep_path) else {}
    for i, ln in enumerate(LINES):
        if only and i not in only:
            continue
        g = sherpa_onnx.GenerationConfig()
        g.sid = T.VOICE[ln["spk"]]
        g.num_steps = 10
        g.extra = {"lang": "ko"}
        pieces, rep = [], []
        for p, gap in phrases(ln["tts"]):
            best = None
            for attempt in range(20):
                g.speed = speed * T.SPEED.get(ln["spk"], 1.0) * (0.92 if attempt >= 10 else 1.0)
                a = tts.generate(p, g)
                x = trim(np.asarray(a.samples, dtype=np.float32), a.sample_rate)
                sc, hyp = score(x, a.sample_rate, p)
                if best is None or sc > best[0]:
                    best = (sc, x, hyp)
                if sc >= 0.97:
                    break
            sc, x, hyp = best
            sr = a.sample_rate
            pieces.append(x)
            pieces.append(np.zeros(int(gap * sr), np.float32))
            rep.append(dict(text=p, asr=hyp, score=round(sc, 3), tries=attempt + 1))
            print("  %2d %.2f (%2d) %s || %s" % (i, sc, attempt + 1, p, hyp), flush=True)
        y = np.concatenate(pieces[:-1])
        y = y / (np.abs(y).max() + 1e-6) * 0.9
        sf.write(os.path.join(out, "line_%02d.wav" % i), y, sr)
        report[str(i)] = rep
        json.dump(report, open(rep_path, "w"), ensure_ascii=False, indent=1)
        print(i, "%.2fs" % (len(y) / sr), flush=True)


if __name__ == "__main__":
    main()
