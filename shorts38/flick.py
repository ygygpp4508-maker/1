# 렌더된 장면의 깜빡임 검사: 한 프레임만 튀었다 돌아오는 점을 셈.  usage: python flick.py seg_00.mp4 ...
import sys, subprocess, numpy as np
for p in sys.argv[1:]:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-vf", "scale=720:1280,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    v = np.frombuffer(raw, np.uint8).reshape(-1, 1280, 720)
    h = np.zeros((1280, 720), np.uint8); worst = 0
    for a, b, c in zip(v, v[1:], v[2:]):
        a, b, c = (x.astype(np.int16) for x in (a, b, c))
        m = (np.abs(a - c) < 8) & (np.abs(2 * b - a - c) > 56); h += m; worst = max(worst, int(m.sum()))
    ys, xs = np.where(h >= 2)
    print(p.split("/")[-1], "프레임", len(v), "되풀이 점", len(ys), "한 프레임 최대", worst, (int(xs.mean()), int(ys.mean())) if len(ys) else "", flush=True)
