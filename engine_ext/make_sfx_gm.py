"""15편 효과음 (numpy 로 직접 합성, 녹음 샘플 없음 -> 상업용 OK, 출처: 전부 이 스크립트에서 직접 합성) -> <engine>/assets/sfx

gm_level_up(레벨 업 오르는 아르페지오 + 반짝), gm_coin(금화 짤랑), gm_slime_squish(슬라임 철퍽), gm_sword_clash(칼 부딪힘 챙),
gm_fire_slash(불꽃 칼 휘두름 화르륵), gm_fly_away(멀리 날아감 휘이익), gm_respawn(시작 지점 등장 슈웅-띵),
gm_glitch(디지털 깨짐 지지직), gm_notice_chime(시스템 공지 띵동), gm_chest_open(상자 열림 끼익-반짝), gm_ui_click(창 누름 톡),
gm_crowd_cheer(14편 환호 재사용 합성), gm_upgrade_ding(강화 성공 띠링), gm_logout_blip(로그아웃 뾰옹)
    python make_sfx_gm.py <engine_root>
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_sfx import SR, save  # noqa: E402
from make_sfx_nj import edge, hp, lp, t_  # noqa: E402
import make_sfx_sp as SP  # noqa: E402

rs = np.random.RandomState(15)


def bell(t, f, dec, amp=1.0, harm=((1, 1.0), (2.0, 0.35), (3.01, 0.18), (4.2, 0.08))):
    return amp * sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * dec * (1 + 0.6 * k)) for k, (r, a) in enumerate(harm))


def place(x, y, at):
    s = int(at * SR)
    e = min(len(x), s + len(y))
    x[s:e] += y[:e - s]
    return x


def level_up(d=1.6):
    x = np.zeros(int(d * SR))
    notes = (523.25, 659.25, 783.99, 1046.5, 1318.5)
    for k, f in enumerate(notes):
        q = t_(0.9)
        tone = (np.sign(np.sin(2 * np.pi * f * q)) * 0.25 + np.sin(2 * np.pi * f * q)) * np.exp(-q * 5) * np.minimum(1, q / 0.004)
        place(x, lp(tone, 2) * 0.5, 0.07 * k)
    q = t_(1.2)
    sh = sum(np.sin(2 * np.pi * rs.uniform(2500, 6000) * q + rs.uniform(0, 6)) * np.exp(-q * rs.uniform(4, 9)) for _ in range(8))
    place(x, sh * 0.06 * np.minimum(1, q / 0.02), 0.35)
    return x


def coin(d=0.9):
    x = np.zeros(int(d * SR))
    for at, f in ((0.0, 1975.5), (0.07, 2637.0)):
        q = t_(0.8)
        place(x, bell(q, f, 6, 0.6, ((1, 1), (2.76, 0.4), (5.4, 0.2))) * np.minimum(1, q / 0.002), at)
    return x


def slime_squish(d=0.6):
    t = t_(d)
    f = 120 + 260 * np.exp(-t * 14)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7) * np.minimum(1, t / 0.01)
    wet = lp(rs.randn(len(t)), 5) * np.exp(-t * 18) * 0.8
    blop = np.sin(2 * np.pi * np.cumsum(300 + 500 * np.clip((t - 0.08) / 0.12, 0, 1)) / SR) * np.exp(-np.maximum(0, t - 0.08) * 20) * (t > 0.08) * 0.4
    return body + wet + blop


def sword_clash(d=1.2):
    t = t_(d)
    hit = hp(rs.randn(len(t)), 2) * np.exp(-t * 60) * 1.2
    ring = SP.metal_ring(t, 1240, 3.2, 0.6) + SP.metal_ring(t, 2310, 4.5, 0.3)
    return hit + ring * np.minimum(1, t / 0.002)


def fire_slash(d=0.8):
    t = t_(d)
    n = rs.randn(len(t))
    env = np.sin(np.pi * np.clip(t / 0.45, 0, 1)) ** 1.5
    sweep = SP.lp(SP.hp(n, 3), 2) if hasattr(SP, "lp") else lp(hp(n, 3), 2)
    crackle = np.zeros(len(t))
    for _ in range(60):
        s = int(rs.uniform(0.0, d - 0.05) * SR)
        e = int(0.004 * SR)
        crackle[s:s + e] += rs.randn(e) * rs.uniform(0.2, 0.6)
    roar = lp(n, 12) * 1.5
    return (sweep * 0.8 + roar) * env + crackle * np.exp(-t * 3)


def fly_away(d=1.3):
    t = t_(d)
    n = rs.randn(len(t))
    env = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2
    whoosh = lp(hp(n, 4), 3) * env
    f = 900 * np.exp(-t * 1.8) + 200
    whistle = np.sin(2 * np.pi * np.cumsum(f) / SR) * env * 0.25
    return whoosh + whistle


def respawn(d=1.4):
    t = t_(d)
    f = 300 * np.exp(t * 2.2)
    rise = np.sin(2 * np.pi * np.cumsum(np.minimum(f, 2400)) / SR) * np.clip(t / 0.5, 0, 1) * np.exp(-np.maximum(0, t - 0.55) * 9) * 0.35
    shim = lp(hp(rs.randn(len(t)), 3), 2) * np.clip(t / 0.5, 0, 1) * np.exp(-np.maximum(0, t - 0.55) * 6) * 0.3
    x = rise + shim
    q = t_(0.85)
    place(x, bell(q, 1568, 4.5, 0.6) * np.minimum(1, q / 0.003), 0.55)
    return x


def glitch(d=1.1):
    t = t_(d)
    x = np.zeros(len(t))
    pos = 0.0
    while pos < d - 0.03:
        L = rs.uniform(0.02, 0.09)
        q = t_(L)
        kind = rs.randint(3)
        if kind == 0:
            y = np.sign(np.sin(2 * np.pi * rs.uniform(80, 1400) * q)) * 0.5
        elif kind == 1:
            y = rs.randn(len(q)) * 0.6
            y = np.round(y * 3) / 3
        else:
            y = np.sin(2 * np.pi * rs.uniform(2000, 5000) * q) * 0.4
        y *= np.minimum(1, np.minimum(q, L - q) / 0.002)
        place(x, y, pos)
        pos += L + rs.uniform(0.0, 0.04)
    ds = 6
    x = np.repeat(x[::ds], ds)[:len(t)]      # 비트 깨짐 느낌 (샘플 반복)
    return x * np.minimum(1, (d - t) / 0.1)


def notice_chime(d=1.5):
    x = np.zeros(int(d * SR))
    for at, f in ((0.0, 880.0), (0.22, 659.25)):
        q = t_(1.2)
        place(x, bell(q, f, 3.2, 0.7) * np.minimum(1, q / 0.004), at)
    return x


def chest_open(d=2.2):
    t = t_(d)
    creak = np.zeros(len(t))
    q = t_(0.6)
    fr = 140 + 90 * np.sin(np.pi * q / 0.6) + 20 * np.sin(2 * np.pi * 23 * q)
    saw = 2 * ((np.cumsum(fr) / SR) % 1) - 1
    place(creak, lp(saw, 3) * np.sin(np.pi * q / 0.6) * 0.35, 0.0)
    thud = np.zeros(len(t))
    q2 = t_(0.4)
    place(thud, np.sin(2 * np.pi * 90 * q2) * np.exp(-q2 * 14) * 0.8, 0.55)
    q3 = t_(1.6)
    sh = sum(np.sin(2 * np.pi * rs.uniform(1800, 5200) * q3 + rs.uniform(0, 6)) * np.exp(-q3 * rs.uniform(2, 5)) for _ in range(14))
    shim = np.zeros(len(t))
    place(shim, sh * 0.05 * np.minimum(1, q3 / 0.05), 0.6)
    choir = np.zeros(len(t))
    q4 = t_(1.5)
    pad = sum(np.sin(2 * np.pi * f * q4) for f in (523.25, 659.25, 783.99)) * np.sin(np.pi * q4 / 1.5) * 0.12
    place(choir, pad, 0.6)
    return creak + thud + shim + choir


def ui_click(d=0.25):
    t = t_(d)
    return (np.sin(2 * np.pi * 1800 * t) * np.exp(-t * 60) + hp(rs.randn(len(t)), 2) * np.exp(-t * 200) * 0.4) * np.minimum(1, t / 0.0015)


def upgrade_ding(d=1.8):
    x = np.zeros(int(d * SR))
    for k, f in enumerate((1046.5, 1318.5, 1568.0, 2093.0)):
        q = t_(1.4)
        place(x, bell(q, f, 3.0, 0.45) * np.minimum(1, q / 0.003), 0.06 * k)
    q = t_(0.5)
    place(x, SP.metal_ring(q, 820, 6.0, 0.25), 0.0)
    return x


def logout_blip(d=0.7):
    t = t_(d)
    f = 1500 * np.exp(-t * 5) + 300
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6) * np.minimum(1, t / 0.004) * 0.7


def main():
    out = os.path.join(sys.argv[1], "assets", "sfx")
    os.makedirs(out, exist_ok=True)
    items = (("gm_level_up", level_up, 0.5), ("gm_coin", coin, 0.45), ("gm_slime_squish", slime_squish, 0.55),
             ("gm_sword_clash", sword_clash, 0.6), ("gm_fire_slash", fire_slash, 0.6), ("gm_fly_away", fly_away, 0.55),
             ("gm_respawn", respawn, 0.5), ("gm_glitch", glitch, 0.45), ("gm_notice_chime", notice_chime, 0.5),
             ("gm_chest_open", chest_open, 0.6), ("gm_ui_click", ui_click, 0.4), ("gm_crowd_cheer", SP.crowd_cheer, 0.6),
             ("gm_upgrade_ding", upgrade_ding, 0.5), ("gm_logout_blip", logout_blip, 0.45))
    for name, fn, pk in items:
        x = edge(np.asarray(fn(), dtype=np.float64))
        save(os.path.join(out, name + ".wav"), x, pk)
    print("gm sfx ok")


if __name__ == "__main__":
    main()
