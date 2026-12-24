# hb looks (8편, engine_ext/school_install.py)
# 그림자 가장자리 또렷하게(해 각도 0.8도), 배경 흐림 약하게, 블룸 낮게 (코르소: 번짐 없이 깔끔하게).
LOOKS["hb_morning"] = dict(    # 맑은 아침 등굣길: 푸른 하늘, 낮고 따뜻한 해
    exposure=0.05, sat=1.1, contrast=0.05, lift=(0.0, 0.0, 0.0),
    bloom=0.25, bloom_threshold=0.93, bloom_size=0.5,
    haze=dict(color="#d6e8f6", start=70.0, scale=200.0, max=0.55),
    dof=((18.0, 0.0), (10.0, 0.6), (5.5, 1.2)),
    sun=dict(energy=3.0, elev=34.0, az=-40.0, color="#fff0d8", angle=0.8),
    ambient=dict(color="#a9b8ee", strength=0.62),
    sky=[(0.0, "#e8f3ff"), (0.08, "#bfe0ff"), (0.35, "#7fb8f2"), (1.0, "#3f7fd0")],
    clouds=[(0.5, "#ffffff"), (0.75, "#f4f8ff")])
LOOKS["hb_noon"] = dict(LOOKS["hb_morning"],          # 체육대회 한낮: 높은 해, 쨍한 색
    exposure=0.0, sat=1.12, sun=dict(energy=3.2, elev=58.0, az=-30.0, color="#fff6e6", angle=0.8),
    ambient=dict(color="#aab6ea", strength=0.6))
LOOKS["hb_dusk"] = dict(       # 노을 운동장 엔딩: 주황-분홍 하늘, 긴 그림자 (가장자리 또렷)
    exposure=0.05, sat=1.12, contrast=0.06, lift=(0.01, 0.0, 0.0),
    bloom=0.35, bloom_threshold=0.9, bloom_size=0.55,
    haze=dict(color="#f2b08a", start=70.0, scale=220.0, max=0.5),
    dof=((18.0, 0.0), (10.0, 0.6), (5.5, 1.2)),
    sun=dict(energy=3.0, elev=13.0, az=-65.0, color="#ffb27a", angle=0.8),
    ambient=dict(color="#b08ad0", strength=0.55),
    sky=[(0.0, "#ffd49a"), (0.06, "#ffa070"), (0.25, "#e66f86"), (0.6, "#6a52a8"), (1.0, "#2e2a6a")],
    clouds=[(0.5, "#e08a9a"), (0.75, "#ffd0aa")])
LOOKS["hb_in"] = dict(         # 학교 안 (복도, 급식실, 도서실): 형광등 + 창으로 드는 햇빛
    exposure=0.12, sat=1.06, contrast=0.05, lift=(0.0, 0.0, 0.0),
    bloom=0.25, bloom_threshold=0.94, bloom_size=0.5, haze=None,
    dof=((16.0, 0.0), (10.0, 0.6), (5.5, 1.2)),
    sun=dict(energy=2.2, elev=30.0, az=-60.0, color="#fff0d6", angle=0.8),
    ambient=dict(color="#e6ecff", strength=0.55), lights=1.0,
    sky=[(0.0, "#e8f3ff"), (0.1, "#bfe0ff"), (1.0, "#5f9ae0")], clouds=[(0.5, "#ffffff"), (0.75, "#f4f8ff")])
LOOKS["hb_in_gloom"] = dict(LOOKS["hb_in"],           # 괴롭힘 몽타주: 살짝 차갑고 어둡게
    exposure=-0.15, sat=0.9, contrast=0.08, lift=(0.0, 0.0, 0.012),
    ambient=dict(color="#b8c4ee", strength=0.5))
LOOKS["hb_in_back"] = dict(LOOKS["hb_in"],            # 오후 역광 복도 대치
    exposure=0.05, sun=dict(energy=3.4, elev=16.0, az=-80.0, color="#ffd29a", angle=0.8),
    ambient=dict(color="#c8b8e8", strength=0.5))
