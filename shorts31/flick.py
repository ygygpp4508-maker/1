"""장면 mp4 의 깜빡임 점검: 앞뒤 프레임은 같은데 가운데만 튄 화소가 되풀이되는 자리를 셈. usage: python flick.py <seg.mp4 ...>"""
import sys, cv2, numpy as np
for p in sys.argv[1:]:
    c = cv2.VideoCapture(p); fr = []
    while True:
        ok, f = c.read()
        if not ok: break
        fr.append(cv2.cvtColor(cv2.resize(f, (360, 640), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY))
    cnt = np.zeros((640, 360), np.uint8)
    for a, b, d in zip(fr, fr[1:], fr[2:]):
        ab, bd, ad = cv2.absdiff(a, b), cv2.absdiff(b, d), cv2.absdiff(a, d)
        cnt += ((ab > 28) & (bd > 28) & (ad < 9)).astype(np.uint8)
    hot = cnt >= 3
    ys, xs = np.nonzero(hot)
    print(p.split("/")[-1], "n=%d" % len(fr), "hot=%d" % hot.sum(), ("box x%d-%d y%d-%d" % (xs.min(), xs.max(), ys.min(), ys.max())) if len(xs) else "")
