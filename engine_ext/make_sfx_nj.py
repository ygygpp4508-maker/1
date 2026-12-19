"""13편 효과음 (numpy 로 직접 합성, 녹음 샘플 없음 -> 상업용 OK, 출처: 전부 이 스크립트에서 직접 합성) -> <engine>/assets/sfx

nj_wind_throw(표창 던지는 바람 휙), nj_wind_slash(칼바람 베기 쉭), nj_bell(은방울 딸랑), nj_smoke_rise(연막 피어오름),
nj_boss_drone(보스 낮은 웅웅), nj_splash(물 첨벙), nj_puff(그림자 흩어짐 펑), nj_crane(학 울음, 합성),
nj_awaken_rise(각성 상승음), nj_impact(돌바닥 충돌 쿵), nj_lantern_out(등불 꺼짐 훅), nj_festival_amb(축제 웅성임, 이음매 없는 루프)
    python make_sfx_nj.py <engine_root>
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_sfx import SR, save  # noqa: E402

rs = np.random.RandomState(13)


def t_(d):
    return np.arange(int(d * SR)) / SR


def lp(x, k):
    """저역통과. k 는 이동평균 길이와 같은 감각(차단 ~0.44*SR/k), 박스 필터의 고역 새는 소리를 없앤 4차 버터워스형 (FFT)"""
    fc = 0.443 * SR / k
    n = len(x)
    m = 1 << int(np.ceil(np.log2(n + SR // 10)))
    X = np.fft.rfft(x, m)
    f = np.fft.rfftfreq(m, 1 / SR)
    X *= 1 / np.sqrt(1 + (f / fc) ** 8)
    return np.fft.irfft(X, m)[:n]


def hp(x, k):
    return x - lp(x, k)


def edge(x, a=0.003, b=0.03):
    """앞뒤 짧은 페이드 (딸깍 방지)"""
    n = len(x)
    ia, ib = int(a * SR), int(b * SR)
    x = x.copy()
    x[:ia] *= np.linspace(0, 1, ia)
    x[n - ib:] *= np.linspace(1, 0, ib) ** 2
    return x


def sweep_noise(t, d, k0, k1):
    """바람 소리: 저역통과 폭을 시간에 따라 바꾼 노이즈 (두 대역 섞기)"""
    n = rs.randn(len(t))
    a, b = lp(n, k0), lp(n, k1)
    m = t / d
    return a * (1 - m) + b * m


def wind_throw(d=0.55):
    t = t_(d)
    n = rs.randn(len(t))
    bright = lp(hp(n, 14), 4) * 1.4
    body = lp(n, 10) * 2.5
    m = np.clip(t / d, 0, 1)
    env = np.sin(np.pi * m ** 0.6) ** 3
    return (bright * (0.4 + 0.6 * m) + body * (1 - m)) * env


def wind_slash(d=0.38):
    t = t_(d)
    n = rs.randn(len(t))
    x = lp(hp(n, 16), 4) * 1.0 + lp(hp(n, 40), 10) * 0.8
    env = np.minimum(1, t / 0.035) * np.exp(-np.maximum(0, t - 0.035) * 11)
    ring = np.sin(2 * np.pi * (3600 - 1600 * t / d) * t) * np.exp(-t * 14) * 0.25
    return x * env + ring


def silver_bell(d=1.8):
    t = t_(d)
    x = np.zeros_like(t)
    for s0 in (0.0, 0.11, 0.19):
        s = int(s0 * SR)
        tt = t[: len(t) - s]
        f0 = 2637 * (1 + rs.uniform(-0.01, 0.01))
        hit = np.zeros_like(tt)
        for r, a, dec in ((1.0, 1.0, 4.0), (2.76, 0.45, 7.0), (5.40, 0.2, 11.0), (1.5, 0.25, 5.5)):
            hit += a * np.sin(2 * np.pi * f0 * r * tt + rs.uniform(0, 6)) * np.exp(-tt * dec)
        hit += hp(rs.randn(len(tt)), 2) * np.exp(-tt * 120) * 0.3
        x[s:] += hit * (1.0 if s0 == 0 else 0.6)
    return x


def smoke_rise(d=2.2):
    t = t_(d)
    x = sweep_noise(t, d, 70, 8)
    puff = lp(rs.randn(len(t)), 40) * np.exp(-t * 9) * 2.0
    env = np.minimum(1, t / 0.08) * np.exp(-t * 1.1)
    return x * 1.6 * env + puff


def boss_drone(d=8.0):
    t = t_(d)
    x = sum(a * np.sin(2 * np.pi * f * t + rs.uniform(0, 6))
            for f, a in ((36.7, 1.0), (55.0, 0.7), (73.4, 0.35), (77.8, 0.25), (110, 0.12)))
    x *= 0.65 + 0.35 * np.sin(2 * np.pi * 0.25 * t)
    air = lp(rs.randn(len(t)), 120) * 2.0
    return (x + air) * np.minimum(1, t / 1.5) * np.minimum(1, (d - t) / 1.5)


def splash(d=1.4):
    t = t_(d)
    n = rs.randn(len(t))
    body = lp(n, 6) * np.minimum(1, t / 0.01) * np.exp(-t * 5)
    thud = np.sin(2 * np.pi * (70 + 60 * np.exp(-t * 20)) * t) * np.exp(-t * 14) * 0.8
    x = body + thud
    for _ in range(35):  # 물방울 (짧게 올라가는 사인)
        s = int(rs.uniform(0.08, 1.0) * SR)
        dd = int(rs.uniform(0.015, 0.04) * SR)
        e = min(dd, len(t) - s)
        tt = np.arange(e) / SR
        f = rs.uniform(700, 1800) * (1 + tt * 25)
        x[s:s + e] += np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / (dd / SR)) * rs.uniform(0.1, 0.35) * np.exp(-s / SR * 2)
    return x


def puff(d=0.9):
    t = t_(d)
    n = rs.randn(len(t))
    x = lp(n, 25) * 2.2 + lp(hp(n, 10), 4) * 0.3
    env = np.minimum(1, t / 0.012) * np.exp(-t * 6)
    low = np.sin(2 * np.pi * (120 - 60 * t / d) * t) * np.exp(-t * 9) * 0.5
    tail = sweep_noise(t, d, 20, 60) * np.exp(-t * 3) * 0.6  # 흩어지는 꼬리
    return x * env + low + tail * np.minimum(1, t / 0.1)


def crane(d=1.6):
    """학 울음: 두 번 우는 '꾸룩-' 소리. 짧은 상승 후 하강, 성대처럼 거친 배음 + 펄스 변조"""
    t = t_(d)
    x = np.zeros_like(t)
    for s0, dur, f0 in ((0.0, 0.55, 880), (0.68, 0.75, 820)):
        s = int(s0 * SR)
        e = min(int(dur * SR), len(t) - s)
        tt = np.arange(e) / SR
        m = tt / dur
        f = f0 * (1 + 0.25 * np.sin(np.pi * np.minimum(1, m * 1.6))) * (1 - 0.18 * m)
        ph = 2 * np.pi * np.cumsum(f) / SR
        tone = np.sin(ph) + 0.6 * np.sin(2 * ph) + 0.35 * np.sin(3 * ph) + 0.15 * np.sin(4 * ph)
        trill = 0.7 + 0.3 * np.sin(2 * np.pi * 38 * tt)
        env = np.minimum(1, tt / 0.03) * np.sin(np.pi * m) ** 0.5
        breath = lp(hp(rs.randn(e), 14), 5) * 0.15
        x[s:s + e] += (tone * trill + breath) * env
    # 먼 산에 울리는 느낌: 짧은 메아리
    out = x.copy()
    for dl, g in ((0.18, 0.28), (0.37, 0.14)):
        k = int(dl * SR)
        out[k:] += lp(x[:-k], 6) * g
    return out


def awaken_rise(d=3.2):
    t = t_(d)
    f = 110 * 2 ** (3.0 * t / d)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) + 0.5 * np.sin(1.5 * ph) + 0.35 * np.sin(2 * ph) + 0.15 * np.sin(3 * ph)
    n = rs.randn(len(t))
    wind = (lp(n, 30) * (1 - t / d) + lp(hp(n, 20), 5) * (t / d)) * 0.9
    shimmer = sum(np.sin(2 * np.pi * fr * t) * a for fr, a in ((1760, 0.15), (2349, 0.1), (3136, 0.07)))
    env = (t / d) ** 1.8
    end = np.minimum(1, (d - t) / 0.08)
    return (x * 0.5 + wind + shimmer * (t / d) ** 3) * env * end


def impact(d=1.8):
    t = t_(d)
    f = 45 + 90 * np.exp(-t * 18)
    thump = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6)
    n = rs.randn(len(t))
    crack = hp(n, 3) * np.exp(-t * 40) * 0.9
    rubble = lp(n, 8) * np.exp(-t * 7) * 0.9
    x = thump * 1.3 + crack + rubble
    for _ in range(18):  # 돌 부스러기
        s = int(rs.uniform(0.05, 0.9) * SR)
        e = min(int(0.012 * SR), len(t) - s)
        x[s:s + e] += lp(rs.randn(e), 2) * np.exp(-np.arange(e) / (0.002 * SR)) * rs.uniform(0.15, 0.5) * np.exp(-s / SR * 3)
    return x


def lantern_out(d=1.0):
    t = t_(d)
    n = rs.randn(len(t))
    blow = lp(n, 14) * 1.8 * np.sin(np.pi * np.minimum(1, t / 0.35)) ** 2 * (t < 0.35)
    flick = lp(n, 30) * np.exp(-np.maximum(0, t - 0.25) * 8) * (t > 0.2) * 1.2
    flick *= 1 + 0.6 * np.sin(2 * np.pi * 22 * t)
    pop = np.sin(2 * np.pi * 180 * t) * np.exp(-np.maximum(0, t - 0.3) * 30) * (t > 0.3) * 0.25
    return blow + flick + pop


def festival_amb(d=12.0):
    """축제 웅성임: 말소리처럼 들리는 모음 포먼트 웅얼거림 여러 겹 + 먼 북/박수, 이음매 없이 루프"""
    pad = 1.0
    tt = t_(d + pad)
    N = len(tt)
    x = np.zeros(N)
    vowels = ((700, 1200), (400, 2000), (300, 800), (500, 1700), (600, 1000))
    for _ in range(22):  # 사람 웅성임 (알아들을 수 없는 낮은 목소리 덩어리)
        f0 = rs.uniform(95, 230)
        vib = 1 + 0.05 * np.sin(2 * np.pi * rs.uniform(2, 5) * tt + rs.uniform(0, 6))
        ph = 2 * np.pi * np.cumsum(f0 * vib) / SR
        v = vowels[rs.randint(len(vowels))]
        # 포먼트 근사: 모음 포먼트 근처 배음만 키움
        voice = sum((1 / k) * np.sin(k * ph) * sum(np.exp(-((k * f0 - fm) / 180) ** 2) for fm in v)
                    for k in range(1, 18))
        syll = np.clip(np.sin(2 * np.pi * rs.uniform(2.5, 5) * tt + rs.uniform(0, 6)), 0, 1) ** 1.5
        phrase = np.clip(np.sin(2 * np.pi * rs.uniform(0.08, 0.25) * tt + rs.uniform(0, 6)) + 0.3, 0, 1)
        x += voice * syll * phrase * rs.uniform(0.3, 1.0) * 0.4
    x = lp(x, 5)
    crowd = lp(rs.randn(N), 18) * 1.6  # 공간 잡음
    x += crowd
    for k in range(int((d + pad) / 0.75)):  # 먼 북 (둥)
        s = int((k * 0.75 + rs.uniform(-0.02, 0.02)) * SR)
        if s >= N:
            break
        e = min(int(0.4 * SR), N - s)
        q = np.arange(e) / SR
        x[s:s + e] += np.sin(2 * np.pi * (80 + 40 * np.exp(-q * 30)) * q) * np.exp(-q * 9) * (1.2 if k % 2 == 0 else 0.7)
    for _ in range(int(6 * (d + pad))):  # 띄엄띄엄 박수/딸깍
        s = int(rs.uniform(0, d + pad - 0.02) * SR)
        e = int(0.012 * SR)
        x[s:s + e] += lp(hp(rs.randn(e), 10), 3) * 2 * np.exp(-np.arange(e) / (0.002 * SR)) * rs.uniform(0.1, 0.4)
    # 루프 만들기: 끝 pad 구간을 앞부분과 크로스페이드
    L = int(d * SR)
    P = N - L
    out = x[:L].copy()
    w = np.linspace(0, 1, P)
    out[:P] = x[:P] * w + x[L:L + P] * (1 - w)
    return out


def main():
    out = os.path.join(sys.argv[1], "assets", "sfx")
    os.makedirs(out, exist_ok=True)
    items = (("nj_wind_throw", wind_throw, 0.6), ("nj_wind_slash", wind_slash, 0.6), ("nj_bell", silver_bell, 0.42),
             ("nj_smoke_rise", smoke_rise, 0.55), ("nj_boss_drone", boss_drone, 0.5), ("nj_splash", splash, 0.65),
             ("nj_puff", puff, 0.6), ("nj_crane", crane, 0.45), ("nj_awaken_rise", awaken_rise, 0.55),
             ("nj_impact", impact, 0.85), ("nj_lantern_out", lantern_out, 0.5), ("nj_festival_amb", festival_amb, 0.4))
    for name, fn, pk in items:
        x = fn()
        x = x if name == "nj_festival_amb" else edge(x)
        save(os.path.join(out, name + ".wav"), x, pk)
    print("nj sfx ok")


if __name__ == "__main__":
    main()
