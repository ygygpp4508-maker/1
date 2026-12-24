"""18편 효과음 (numpy 로 직접 합성, 녹음 샘플·사람 목소리 녹음 없음 -> 상업용 OK, 출처: 전부 이 스크립트에서 직접 합성) -> <out>/assets/sfx

gr_wave(파도 철썩 3초 반복용), gr_wind(초원 바람 3초 반복용), gr_grass_creep(풀이 스르륵 감김), gr_grass_snap(풀 끊어짐),
gr_footstep_grass(풀 밟는 발소리 1회), gr_gong(처형장 징 1회), gr_chain(쇠사슬 철컥), gr_heartbeat(쿵쿵 2회),
gr_beast_roar(거대한 짐승 낮은 울음), gr_seed_burst(풀씨 바람 휘익), gr_sword_draw(칼 뽑기), gr_seed_glow(씨앗 뽑을 때 맑은 울림),
gr_wither(풀이 마르며 바스락 2초), gr_cough(기침, 숨소리 합성), gr_sting(반전 띵), gr_boat_creak(배 삐걱)
    python make_sfx_gr.py <out_root>
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_sfx import SR, save  # noqa: E402
from make_sfx_nj import edge, hp, lp, t_  # noqa: E402
from make_sfx_cv import att, bell, bp, heartbeat as _cv_heartbeat, place  # noqa: E402

rs = np.random.RandomState(18)
LOOPS = ("gr_wave", "gr_wind")


def circ_noise(n, shape):
    """길이 n 원형 FFT 로 색을 입힌 노이즈 -> 끝과 처음이 그대로 이어짐 (반복용)"""
    B = np.fft.rfft(rs.randn(n))
    f = np.fft.rfftfreq(n, 1 / SR)
    B *= shape(f)
    return np.fft.irfft(B, n)


def band(f, lo, hi, o=4):
    return (1 / np.sqrt(1 + (f / hi) ** (2 * o))) * (1 - 1 / np.sqrt(1 + (f / max(lo, 1)) ** (2 * o)))


def circ_env(t, d, k, phase=0.0):
    """원형으로 이어지는 느린 변화 (주기 d 의 정수배)"""
    return 0.5 - 0.5 * np.cos(2 * np.pi * (k * t / d + phase))


def wave(d=3.0):
    """파도 철썩 3초 반복용: 밀려와 부서지는 쏴아 1번 + 물러가는 자갈 스륵, 원형 배치"""
    n = int(d * SR)
    t = t_(d)
    hiss = circ_noise(n, lambda f: band(f, 200, 2800, 3))
    rumble = circ_noise(n, lambda f: band(f, 40, 300, 2))
    u = np.mod(t / d - 0.05, 1.0)
    crash = np.where(u < 0.18, (u / 0.18) ** 2, np.exp(-(u - 0.18) * 4.5))
    recede = np.exp(-((u - 0.62) / 0.16) ** 2)
    fizz = circ_noise(n, lambda f: band(f, 1800, 5000, 3))
    x = hiss * (0.25 + 0.9 * crash) + rumble * (0.5 + 0.8 * crash) * 1.3 + fizz * recede * 0.25
    x = x / np.abs(x).max()
    # 원형 매끈함: 크게 변하는 곳 없음(u 는 이어짐). crash 꺾이는 곳 살짝 다듬기
    return x


def wind(d=3.0):
    """초원 바람 3초 반복용: 넓게 부는 쉬이 + 원형으로 이어지는 세기 변화 + 풀 덤불 쓸리는 소리"""
    n = int(d * SR)
    t = t_(d)
    base = circ_noise(n, lambda f: band(f, 120, 1600, 2))
    whistle = circ_noise(n, lambda f: np.exp(-((f - 620) / 90) ** 2) + 0.6 * np.exp(-((f - 900) / 70) ** 2))
    leaves = circ_noise(n, lambda f: band(f, 1800, 7000, 3))
    gust = 0.55 + 0.45 * circ_env(t, d, 1, 0.1) * (0.7 + 0.3 * circ_env(t, d, 3, 0.4))
    x = base * gust + whistle * gust ** 2 * 0.35 * (base.std() / whistle.std()) + leaves * gust ** 3 * 0.18 * (base.std() / leaves.std())
    return x / np.abs(x).max()


def rustle(t, dens, lo_k=10, hi_k=2.5, dry=False):
    """바스락 알갱이: 짧은 고역 알갱이 무리 (dens: 시간별 밀도 0~1)"""
    x = np.zeros(len(t))
    d = len(t) / SR
    cnt = int(260 * d)
    for _ in range(cnt):
        s = rs.uniform(0, d - 0.03)
        if rs.rand() > dens[int(s * SR)]:
            continue
        L = rs.uniform(0.004, 0.02 if not dry else 0.009)
        q = t_(L)
        g = rs.randn(len(q)) * np.exp(-q * rs.uniform(150, 450)) * rs.uniform(0.2, 1.0)
        place(x, g, s)
    return bp(x, lo_k, hi_k)


def grass_creep(d=2.2):
    """풀이 스르륵 감기는 소리: 낮게 미끄러지는 쓸림 + 꼬이는 바스락 + 끝에 꽉 조이는 삐걱"""
    t = t_(d)
    n = rs.randn(len(t))
    env = att(t, 0.35) * np.clip((d - t) / 0.4, 0, 1)
    slide = bp(n, 40, 6) * (0.6 + 0.4 * np.sin(2 * np.pi * (2.0 + 1.5 * t) * t) ** 2)
    dens = np.clip(0.3 + 0.7 * t / d, 0, 1)
    rus = rustle(t, dens, 12, 2.8)
    sq = np.zeros(len(t))
    q = t_(0.5)
    f0 = 210 + 60 * q
    ph = np.cumsum(f0) / SR
    p = (np.mod(ph, 1.0) < 0.1).astype(float)
    place(sq, bp(p, 20, 4) * np.sin(np.pi * q / 0.5) * 0.8, d - 0.75)
    return (slide * 0.5 / slide.std() * 0.25 + rus / max(rus.std(), 1e-9) * 0.12 + sq) * env


def grass_snap(d=0.8):
    """풀 끊어짐: 섬유가 찢어지는 짧은 지직 + 툭 끊기는 팝 + 흩어지는 잎"""
    x = np.zeros(int(d * SR))
    q = t_(0.14)
    tear = np.zeros(len(q))
    for k in range(14):
        s = rs.uniform(0, 0.12)
        g = t_(0.006)
        place(tear, rs.randn(len(g)) * np.exp(-g * 400) * rs.uniform(0.3, 1), s)
    place(x, bp(tear, 8, 2.4), 0.0)
    q = t_(0.12)
    pop = (np.sin(2 * np.pi * np.cumsum(380 * np.exp(-q * 18) + 120) / SR) * np.exp(-q * 45) + hp(rs.randn(len(q)), 3) * np.exp(-q * 250) * 0.7) * att(q, 0.0006)
    place(x, pop * 1.2, 0.13)
    q = t_(0.5)
    place(x, rustle(q, np.linspace(1, 0.1, len(q)), 12, 2.5) * 0.6, 0.16)
    return x


def footstep_grass(d=0.45):
    """풀 밟는 발소리 1회: 맨발/짚신 둔탁 + 풀 바스락 눌림"""
    t = t_(d)
    thud = lp(rs.randn(len(t)), 14) * np.exp(-t * 40) * 1.4 + np.sin(2 * np.pi * 90 * t) * np.exp(-t * 35) * 0.5
    dens = np.exp(-t * 7)
    crunch = rustle(t, dens, 14, 2.6)
    crunch = crunch / max(np.abs(crunch).max(), 1e-9)
    return (thud + crunch * 0.6) * att(t, 0.002)


def gong(d=5.5):
    """처형장 징 1회: 낮은 쿵 + 점점 피어오르는 비조화 배음 + 은은한 맥놀이 (가상 악기 합성)"""
    t = t_(d)
    f0 = 98.0
    parts = ((1.0, 1.0, 0.8), (1.52, 0.6, 1.0), (2.0, 0.45, 1.2), (2.74, 0.4, 1.5), (3.31, 0.3, 1.9), (4.17, 0.22, 2.4), (5.4, 0.14, 3.0))
    x = np.zeros(len(t))
    for k, (r, a, dec) in enumerate(parts):
        f = f0 * r * (1 + 0.004 * np.exp(-t * 2))
        bloom = 1 - np.exp(-t * (6 + 4 * k)) if k > 1 else 1.0
        x += a * np.sin(2 * np.pi * np.cumsum(f) / SR + rs.uniform(0, 6)) * np.exp(-t * dec * 0.55) * bloom
        x += a * 0.3 * np.sin(2 * np.pi * np.cumsum(f * 1.003) / SR) * np.exp(-t * dec * 0.55) * bloom
    hit = lp(rs.randn(len(t)), 6) * np.exp(-t * 60) * 0.8
    env = att(t, 0.004) * np.clip((d - t) / 0.8, 0, 1)
    return (x + hit) * env


def chain(d=1.2):
    """쇠사슬 철컥: 고리끼리 부딪는 금속 짤랑 여러 번 + 마지막 큰 철컥"""
    x = np.zeros(int(d * SR))
    times = sorted(rs.uniform(0.0, 0.55, 9)) + [0.72]
    for i, at in enumerate(times):
        q = t_(0.35)
        big = i == len(times) - 1
        f = rs.uniform(2300, 3600) if not big else 1700
        ring = bell(q, f, 22 if not big else 12, 1.0, ((1, 1), (1.47, 0.7), (2.13, 0.5), (2.97, 0.3), (3.8, 0.2)))
        clk = bp(rs.randn(len(q)), 6, 2.2) * np.exp(-q * 500)
        a = rs.uniform(0.25, 0.6) if not big else 1.0
        place(x, (ring * 0.35 + clk * 0.6 + (np.sin(2 * np.pi * 330 * q) * np.exp(-q * 50) * 0.5 if big else 0)) * a * att(q, 0.0004), at)
    return x


def beast_roar(d=3.4):
    """거대한 풀 짐승의 낮은 울음 (합성): 낮은 톱니 성대 + 으르렁 흔들림 + 목 울림 대역 + 숨 노이즈 + 나뭇잎 떨림"""
    t = t_(d)
    u = t / d
    f0 = 52 + 30 * np.sin(np.pi * np.clip(u * 1.2, 0, 1)) + 4 * lp(rs.randn(len(t)), 3000) * 40
    ph = np.cumsum(f0) / SR
    saw = 2 * (np.mod(ph, 1.0)) - 1
    growl = 0.65 + 0.35 * np.sin(2 * np.pi * (22 + 6 * u) * t) * (0.6 + 0.4 * lp(rs.randn(len(t)), 1500) * 30)
    src = saw * growl + rs.randn(len(t)) * 0.25
    vox = np.zeros(len(t))
    for fc, bw, a in ((240, 70, 1.0), (560, 120, 0.6), (1150, 200, 0.3)):
        X = np.fft.rfft(src)
        f = np.fft.rfftfreq(len(src), 1 / SR)
        X *= a * np.exp(-((f - fc * (1 + 0.2 * 0)) / bw) ** 2)
        vox += np.fft.irfft(X, len(src))
    sub = np.sin(2 * np.pi * np.cumsum(f0 * 0.5) / SR) * 0.6
    breath = bp(rs.randn(len(t)), 40, 9) * 0.3
    rus = rustle(t, 0.3 + 0.5 * np.sin(np.pi * u), 12, 2.6)
    env = att(t, 0.25) * np.clip((d - t) / 0.9, 0, 1) ** 1.3 * (0.75 + 0.25 * np.sin(np.pi * u))
    y = vox / np.abs(vox).max() + sub + breath + rus / max(np.abs(rus).max(), 1e-9) * 0.08 + lp(saw * growl, 10) * 0.35
    return lp(y, 9) * env


def seed_burst(d=1.45):
    """풀씨 바람 휘익: 빠르게 지나가는 바람 + 음높이 미끄러지는 휘파람 + 씨앗 알갱이 톡톡"""
    t = t_(d)
    n = rs.randn(len(t))
    env = np.sin(np.pi * np.clip(t / 1.35, 0, 1)) ** 1.6
    whoosh_lo = bp(n, 30, 6)
    whoosh_hi = bp(n, 8, 2.4)
    sweep = np.clip(t / 1.35, 0, 1)
    w = whoosh_lo * (1 - sweep) + whoosh_hi * sweep * 0.6
    tone = np.sin(2 * np.pi * np.cumsum(500 + 900 * sweep) / SR) * 0.08
    grains = rustle(t, env * 0.9, 10, 2.2)
    return (w / w.std() * 0.3 + tone + grains / max(grains.std(), 1e-9) * 0.08) * env


def sword_draw(d=1.4):
    """칼 뽑기: 칼집에서 쇠가 미끄러지는 스릉 + 끝에서 맑게 울림"""
    x = np.zeros(int(d * SR))
    sl = 0.42
    q = t_(sl)
    scrape = bp(rs.randn(len(q)), 8, 2.2) * (0.5 + 0.5 * np.sin(2 * np.pi * 60 * q))
    f = 2600 + 1800 * q / sl
    sing = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.25
    env = att(q, 0.03) * (0.5 + 0.5 * q / sl)
    place(x, (scrape * 0.5 + sing) * env, 0.0)
    q = t_(d - sl)
    ring = bell(q, 3150, 3.5, 1.0, ((1, 1), (1.52, 0.45), (2.31, 0.3), (3.4, 0.15)))
    place(x, ring * 0.45 * att(q, 0.001) + hp(rs.randn(len(q)), 2) * np.exp(-q * 300) * 0.4, sl)
    return x


def seed_glow(d=3.0):
    """씨앗을 뽑을 때 맑은 울림: 흙에서 빠지는 쑥 + 맑은 벨 화음 + 반짝이며 퍼지는 꼬리"""
    x = np.zeros(int(d * SR))
    q = t_(0.25)
    pull = lp(rs.randn(len(q)), 10) * np.sin(np.pi * q / 0.25) * 0.5
    place(x, pull, 0.0)
    for k, f in enumerate((784.0, 1174.7, 1568.0, 2349.3)):
        q = t_(d - 0.2)
        place(x, bell(q, f, 0.9, 0.35, ((1, 1), (2.0, 0.2), (3.0, 0.06))) * att(q, 0.02 + 0.01 * k), 0.2 + 0.04 * k)
    q = t_(2.4)
    sh = sum(np.sin(2 * np.pi * rs.uniform(3200, 7000) * q + rs.uniform(0, 6)) * np.exp(-q * rs.uniform(1.6, 3.5))
             * (0.5 + 0.5 * np.sin(2 * np.pi * rs.uniform(4, 9) * q)) for _ in range(12))
    place(x, sh * 0.03 * att(q, 0.15), 0.3)
    return x


def wither(d=2.0):
    """풀이 마르며 바스락 2초: 마른 잎 부서짐(짧고 건조한 알갱이) + 밑으로 꺼지는 쉬이"""
    t = t_(d)
    dens = np.clip(np.sin(np.pi * t / d) * 1.2, 0, 1)
    crk = rustle(t, dens, 8, 3.0, dry=True)
    crk = crk / max(np.abs(crk).max(), 1e-9)
    sigh = bp(rs.randn(len(t)), 20, 6) * (1 - t / d) * att(t, 0.3) * 0.12
    env = att(t, 0.12) * np.clip((d - t) / 0.35, 0, 1)
    return (crk + sigh / max(sigh.std(), 1e-9) * 0.05) * env


def cough(d=1.05):
    """기침 2번 (사람 목소리 녹음 없이 숨 노이즈 합성): 성문 터짐 + 목 울림 대역 숨 + 짧은 쉰 소리"""
    x = np.zeros(int(d * SR))
    for at, a, L in ((0.0, 1.0, 0.28), (0.5, 0.75, 0.24)):
        q = t_(L)
        burst = rs.randn(len(q))
        env = att(q, 0.006) * np.exp(-q * 11)
        air = np.zeros(len(q))
        X = np.fft.rfft(burst)
        f = np.fft.rfftfreq(len(q), 1 / SR)
        X *= np.exp(-((f - 650) / 260) ** 2) + 0.7 * np.exp(-((f - 1300) / 350) ** 2) + 0.35 * np.exp(-((f - 2600) / 600) ** 2)
        air = np.fft.irfft(X, len(q))
        air = air / np.abs(air).max()
        f0 = 140 * np.exp(-q * 3)
        rasp = np.sign(np.sin(2 * np.pi * np.cumsum(f0) / SR)) * np.exp(-q * 25) * 0.12
        click = hp(rs.randn(len(q)), 3) * np.exp(-q * 400) * 0.25
        place(x, (air + lp(rasp, 6) + click) * env * a, at)
        q = t_(0.18)
        place(x, bp(rs.randn(len(q)), 12, 4) * np.sin(np.pi * q / 0.18) * 0.06 * a, at + L)  # 들이쉬는 숨
    return x


def sting(d=2.6):
    """반전 띵: 낮은 쿵 + 어긋난 벨 두 음(불안한 반전) + 짧은 역회전 바람"""
    x = np.zeros(int(d * SR))
    q = t_(0.35)
    rev = bp(rs.randn(len(q)), 10, 3) * (q / 0.35) ** 3 * 0.35
    place(x, rev, 0.0)
    q = t_(1.4)
    place(x, lp(np.sin(2 * np.pi * np.cumsum(60 + 70 * np.exp(-q * 18)) / SR) * np.exp(-q * 4) * att(q, 0.004), 20) * 1.0, 0.35)
    for k, f in enumerate((932.3, 987.8, 1396.9)):
        q = t_(2.2)
        place(x, bell(q, f, 1.8, 0.3) * att(q, 0.002), 0.35 + 0.012 * k)
    return x


def boat_creak(d=2.2):
    """나무 배 삐걱 2번: 느린 마찰 펄스열 + 나무 몸통 공명 + 물 찰싹"""
    t = t_(d)
    x = np.zeros(len(t))
    for at, L, f_a, f_b in ((0.0, 0.8, 45, 75), (1.0, 0.9, 60, 38)):
        q = t_(L)
        f0 = f_a + (f_b - f_a) * q / L + 6 * lp(rs.randn(len(q)), 1500) * 25
        ph = np.cumsum(f0) / SR
        pulses = (np.mod(ph, 1.0) < 0.08).astype(float) * (0.7 + 0.3 * rs.rand(len(q)))
        res = np.zeros(len(q))
        for fr, a in ((310, 1.0), (620, 0.5), (1100, 0.3)):
            kq = t_(0.06)
            res += np.convolve(pulses, np.exp(-kq * 60) * np.sin(2 * np.pi * fr * kq) * a)[:len(q)]
        place(x, res * np.sin(np.pi * q / L) ** 0.7, at)
    lap = bp(rs.randn(len(t)), 30, 6) * (0.4 + 0.6 * np.sin(np.pi * t / d)) * 0.25
    x = x / np.abs(x).max()
    return x + lap / max(np.abs(lap).max(), 1e-9) * 0.15


ITEMS = (
    ("gr_wave", wave, 0.4, "파도 철썩, 3초 이어 붙여 반복 가능(나루터·해안 바닥음)"),
    ("gr_wind", wind, 0.35, "초원 바람, 3초 이어 붙여 반복 가능(풀섬 바닥음)"),
    ("gr_grass_creep", grass_creep, 0.5, "풀이 발목·몸에 스르륵 감김(끝에 꽉 조임)"),
    ("gr_grass_snap", grass_snap, 0.5, "풀 끊어짐(찢기는 지직 + 툭)"),
    ("gr_footstep_grass", footstep_grass, 0.45, "풀 밟는 발소리 1회"),
    ("gr_gong", gong, 0.6, "처형장 징 1회(길게 울림)"),
    ("gr_chain", chain, 0.45, "쇠사슬 짤랑 + 철컥"),
    ("gr_heartbeat", lambda: _cv_heartbeat(), 0.6, "긴장 심장 쿵쿵 2회"),
    ("gr_beast_roar", beast_roar, 0.65, "거대한 풀 짐승 낮은 울음"),
    ("gr_seed_burst", seed_burst, 0.5, "짐승이 뿜는 풀씨 바람 휘익"),
    ("gr_sword_draw", sword_draw, 0.45, "소하가 칼 뽑는 스릉 + 울림"),
    ("gr_seed_glow", seed_glow, 0.5, "천년 씨앗을 뽑을 때 맑은 울림"),
    ("gr_wither", wither, 0.45, "풀이 누렇게 마르며 바스락"),
    ("gr_cough", cough, 0.45, "기침 2번(숨소리 합성, 사람 목소리 녹음 없음)"),
    ("gr_sting", sting, 0.55, "반전 띵(쿵 + 어긋난 벨)"),
    ("gr_boat_creak", boat_creak, 0.45, "나무 배 삐걱 2번 + 물 찰싹"),
)


def main():
    out = os.path.join(sys.argv[1], "assets", "sfx")
    os.makedirs(out, exist_ok=True)
    for name, fn, pk, _ in ITEMS:
        x = np.asarray(fn(), dtype=np.float64)
        x = x - x.mean()
        x = edge(x) if name not in LOOPS else x  # 반복용은 페이드 없이 원형 이음
        save(os.path.join(out, name + ".wav"), x, pk)
    print("gr sfx ok")


if __name__ == "__main__":
    main()
