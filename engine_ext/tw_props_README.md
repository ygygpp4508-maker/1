# 19편 소품 (tw_props.py)

전부 코드로 직접 모델링 (CC0 이상으로 자유, 상업용 OK). 글씨 Black Han Sans (OFL). 실제 게임 인물·로고·UI·몬스터를 닮지 않은 오리지널 디자인.

## 설치 / 점검
```
python engine_ext/tw_props_install.py /home/user/eng          # render/ 에 복사 + kingdom_props 의 BUILDERS/SIZES 에 합침
blender -b --python engine_ext/tw_proptest.py -- /home/user/eng <out> still <name..>   # FRAME=n 으로 키프레임 소품의 n 프레임
blender -b --python engine_ext/tw_proptest.py -- /home/user/eng <out> spin <name..>    # 2초 48프레임 (돌며 다가감)
/tmp/bvenv/bin/python engine_ext/tw_coplanar_check.py /home/user/eng [name,...]       # 면 겹침
```
주의: sword_wood, slime, torch 는 예전 game_props 이름을 19편 것으로 덮어씀 (19편 엔진 팩 안에서만).
proptest 는 소품 가장 낮은 점을 바닥에 올리므로, 바닥 밑에 숨은 부분이 있는 소품(spear_trap, fire_pillar_low, 수정 기사 칼끝)은 미리보기에서 떠 보임. 실제 세트에서는 원점 z 0 = 바닥.

## 좌표 약속
바닥 z 0, 앞 +y (카메라 쪽). 앞에서 보면 +x 가 화면 왼쪽. 캐릭터 키 약 5.
키프레임은 장면 첫 프레임 1 기준. 늦추려면 `tw_props.shift_keys(root, n)`. 변형끼리는 show/hide 로 바꿔 끼움.

| 이름 | 크기 (x, y, z) | 원점 / 용도 |
|---|---|---|
| sword_wood | 0.9 x 3.6 | 손. 시우 나무 검, 날 +y 2.5 |
| sword_leon | 1.8 x 5.2 | 손. 긴 은색 검, 금 가드, 파란 손잡이 |
| scabbard_leon / _empty | 1.8 x 4.8 x 2.4 | 허리 매는 자리. 뒤(-y)로 뻗고 끝 25도 아래 |
| staff_mia | 5.5 길이 | 손. 끝 +y 3.6 청록 발광 돌 |
| shield_bor | 지름 3.2 | 손. 원점 = 뒤 손잡이, 판 앞면 +y, 서 있음 (hold_rot 0) |
| lv_1 / lv_87 / lv_1000 | 폭 3.5~9.9, 높이 ~2 | 가운데 원점, +y 를 봄 |
| death_999 / death_1000 | 폭 7.9 / 8.8 | 빨간 테 + 해골 아이콘 |
| floor_1 / floor_7 / floor_50 / floor_100 | 폭 3.5~5.9 | 층 표시판 (50 붉은 테, 100 금 테) |
| hp_bar, hp_bar_70/_40/_10/_0 | 폭 9 | 골렘 체력. `register_hp(0.55)` -> hp_bar_55 |
| register_panel("글씨", edge=) | | -> panel_<글씨> |
| spear_trap / _up / _rise | 받침 1.7 각, 창 2.8 | rise: 1프레임 숨음 -> 4 솟음 -> 6 멈춤. 빈 물체 spear_trap_lift |
| slime / slime_squash / slime_hop | 폭 2.6 높이 1.9 | hop: 24프레임 반복, 1.6 뜀. 빈 물체 slime_body |
| fire_pillar / _rise / _low | 지름 3.6 높이 9.5 | rise: 바닥 밑에서 5프레임에 솟음, 이후 천천히 돎. low: 경고 불씨. 빈 물체 fire_core |
| golem_steel | 9 x 5 x 12 | +y 를 봄. 빈 물체 golem_upper / golem_head / golem_arm_L / golem_arm_R, 등 뒤 weak_stone (높이 약 7, 등 y -2) |
| golem_steel_punch | | 오른 주먹 바닥 내려침, 약점 돌 밝게 빛남 |
| golem_steel_raise | | 오른 주먹 머리 위 |
| golem_steel_cracked | | 약점 돌 깨짐, 눈빛 흐림, 상체 숙임 |
| golem_broken | 11 x 9 x 2.5 | 무너진 조각 더미 |
| weak_stone_crack | 1.8 | 돌 가운데 원점. 1~4 번쩍, 5~14 조각 튐 |
| crystal_knight | 10 x 5 x 14 | +y 를 봄. 빈 물체 knight_upper / knight_head / knight_arm_L / knight_arm_R / knight_sword. 이마 "1000", 몸에 금빛 숫자 |
| crystal_knight_reach | | 오른손을 앞으로 뻗음 (검 없음) |
| crystal_knight_kneel | | 한 무릎 꿇고 고개 숙임, 빛 흐림 |
| stone_doll | 키 1.1 | 힘 잃은 돌 인형 (앉음) |
| heart_crystal / _still | 지름 5 높이 6 | 원점 = 아래 끝 → 받침 윗면 (0,-4,2). 24프레임 맥박. 빈 물체 heart_pulse |
| heart_shatter | | 1~3 번쩍, 3~30 조각 28개 사방으로 |
| level_orb | 지름 1.3 | 가운데 원점, path 로 날림 |
| level_orb_stream | 10 길이 | 원점에서 +y 로 구슬 30개, 48프레임 반복 |
| door_top / _open / _opening | 폭 12 높이 20 두께 1.2 | 문 아래 가운데 원점. 글씨 "천 번 죽은 자만, / 이 문을 연다" (높이 9~13). open: 105도 + 문 안 금빛 발광 면. opening: 1~72프레임. 빈 물체 door_top_L/R (경첩 x ±6) |
| door_plaza / _open / _opening | 폭 8 높이 10 | 아치 문짝 둘. opening 1~48프레임. 빈 물체 door_plaza_L/R |
| torch | | 원점 = 벽면 (벽 y 0), +y 로 나옴, 원점 위 1.3 아래 0.9 |
| torch_stand | 높이 4.3 | 바닥 횃불대 |
| notice_board | 4.7 x 1 x 4.3 | "탑 도전자 모집" + 종이 셋 (1층 / 보상 / 용사) |
| banner_guild | 높이 8.2 | 파란 깃발, 은빛 탑 + 금 날개 문장 (오리지널) |
