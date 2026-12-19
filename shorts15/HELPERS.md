# 15편 도우미 창 공통 규칙

- 저장소 ygygpp4508-maker/1, 브랜치 `claude/project-thread-ai0xnc` 받기. 대본 shorts15/story.py.
- Blender 환경: shorts14/remote_job.sh 앞부분과 같게 (/tmp/bvenv bpy==5.3.1, render_pack/14/eng.tgz.part* 를 /home/user 에 풀기).
- 본보기: 14편 파일 engine_ext/space_cast.py, make_faces_sp.py, sp_kit.py, sp_install.py, space_props.py, setlib/sp_*.py, make_sfx_sp.py, 13편 ninja_* / nj_*.
- 1순위: 모든 것은 직접 모델링/합성 또는 CC0만. 기존 게임(로블록스·마인크래프트 등)의 로고·아이템·캐릭터와 안 닮게, 완전 창작 판타지 게임 세계.
- 화면 어디에도 면이 겹쳐 반짝이는 곳(z-fighting) 없게: 몸 면에서 0.06, 부품끼리 같은 방향 면 0.04 이상 띄움. 움직이는 2초 렌더로 확인한 jpg/mp4 를 남김.
- 누울 때·넘어질 때 바닥에 생기는 이상한 효과(그림자 얼룩, 파동, 먼지 고리 등)는 만들지 않음.
- 헤어는 각진 블록 말고 머릿결이 살아 있는 wz_hair 메시, 표정은 현실감 있게. 주인공 헤어스타일·머리 색은 10~14편 주인공(messy_kid 갈색, wavy_short 흑갈색, shaggy 검정, side_part 갈색)과 달라야 함.
- 결과는 /mnt/project-files/15편_NPC가_플레이어를_키우는_게임/work/<창이름>/ 에 두고 15편 스레드에 알려 주기. 이 브랜치에 푸시하지 말 것 (코드는 공유 폴더 work/<창이름>/code 에).
- 모든 보고에 예상 완료 시간(한국 시간)을 붙이기.

## 창1 "15편 배경음악" (15편 스레드가 직접 함, 창 열지 않음)
HF 데이터셋 mrfakename/cc0-music-captioned 에서 보컬 없는 곡 6개(40초 이상)를 48k 스테레오 wav로
/mnt/project-files/15편_NPC가_플레이어를_키우는_게임/music/ 에, 출처.md 포함 (faster-whisper 등으로 보컬 없음 확인). 13·14편에서 쓴 곡 id는 피하기.
1_마을_playful_adventure (밝은 게임 마을, 0~6줄), 2_비밀_mysterious_whimsical (NPC가 몰래 돕기, 7~13줄),
3_결승_epic_battle (결승전, 14~21줄), 4_삭제_sad_piano (비밀과 삭제 공지, 22~31줄),
5_지키기_heroic_drive (밤샘 방어, 32~40줄), 6_엔딩_warm_hopeful (41~45줄).

## 창2 "15편 효과음"
engine_ext 본보기대로 make_sfx_gm.py (numpy 합성, 48k): gm_level_up, gm_coin, gm_slime_squish, gm_sword_clash, gm_fire_slash,
gm_fly_away(시작 지점으로 날아감 휘익), gm_respawn, gm_glitch(지지직 디지털 깨짐), gm_notice_chime(시스템 공지), gm_chest_open,
gm_ui_click, gm_crowd_cheer, gm_upgrade_ding(강화 성공), gm_logout_blip.

## 창3 "15편 인물"
engine_ext/game_cast.py + make_faces_gm.py (space_cast.py 방식, 머릿결 헤어, 현실감 표정 gm_<인물>_<표정>: neutral smile laugh cheer
proud worried fear shock teary cry pain grit determined scream awe smug cold calm_sad sleep, --check 겹침 0건).
- gm_haru: 13살 초보 플레이어 소년(주인공). 헤어 curly_short, 꿀빛 금발(#C9A060 근처). 초보 옷: 연회색 반팔 + 낡은 갈색 조끼, 파란 반바지, 운동화.
  변형 gm_haru_hero: 같은 얼굴·헤어, 남색 가죽 갑옷 코트 + 은색 테두리 + 짧은 망토 (1위가 된 뒤).
- gm_roko: NPC 상인 아저씨(40대, 통통). 헤어 wavy_short 밤색 + 가닥 콧수염, 초록 앞치마 + 줄무늬 셔츠 + 작은 상인 모자(머리카락과 0.04 이상 띄움).
- gm_bera: NPC 대장장이 할머니. 회색 top_bun, 가죽 앞치마, 걷어 올린 소매, 굵은 팔.
- gm_kai: 서버 1위 소년(15살). 헤어 spiky, 짙은 와인 레드. 검정·빨강 갑옷 재킷, 어깨 보호대.
- gm_quest: 퀘스트 NPC 언니. long_side 남색 머리, 연보라 로브.
- gm_newbie: 마지막 장면의 새 초보 소녀. twin_tails 검정, 연회색 반팔 초보 옷.
- gm_pl0~5: 다른 플레이어(갑옷 색 다양, 헤어 다양), gm_npc0~3: 마을 NPC(경비, 빵집, 주민). 엑스트라 표정 이름은 gm_player_<표정>, gm_npc_<표정> (주연은 gm_haru_ gm_roko_ gm_bera_ gm_kai_ gm_quest_ gm_newbie_). 손에 드는 소품: sword_wood(초보 나무칼), sword_legend, sword_fire, hammer.

## 창4 "15편 세트"
engine_ext/gm_kit.py(gm_ 룩: gm_day 맑은 낮, gm_sunset, gm_night 밤 등불, gm_glitch 보라·빨강 경고 조명) + setlib:
- gm_plaza: 게임 마을 시작 광장. 가운데 빛나는 시작 지점(둥근 발판), 로코의 노점 상점(칼 진열대), 베라의 대장간(모루·화덕), 퀘스트 게시판, 분수, 뒤 벽에 큰 서버 순위표 자리.
- gm_field: 슬라임 들판. 언덕, 나무 울타리, 표지판, 수풀 사이 숨겨진 길(빛나는 돌).
- gm_dungeon: 숨겨진 동굴 던전. 빛나는 수정, 횃불, 돌기둥.
- gm_arena: 결승전 원형 경기장. 관중석, 깃발, 큰 순위 화면 자리.
.json 과 settest 스틸·2초 움직임 점검.

## 창5 "15편 소품"
engine_ext/game_props.py (BUILDERS·SIZES): sword_legend(손, 푸른 빛), sword_fire(손, 불꽃), slime(통통한 초록 젤리, 눈), coin(금화), coin_pile,
anvil, hammer(손), quest_scroll, leaderboard_kai(서버 순위 1위 카이), leaderboard_haru(1위 하루), notice_delete(시스템 공지 창: "공지: 업데이트에서 오래된 NPC 삭제" + 목록 맨 위 "상인 로코"),
wish_chest(닫힘/열림), choice_panel(떠 있는 선택 창: 전설 무기 / 코인 100억 개 / 맨 아래 작은 글씨 "이 NPC를 지워지지 않게"), spawn_beam(빛기둥),
npc_marker(머리 위 노란 느낌표), name_tag_haru("Lv.1 하루"), glitch_shards(떠다니는 디지털 조각), torch, crystal, banner, price_tag("1코인"), proptest 미리보기.

## 세트 배치 약속 (연출이 이 좌표를 씀, x 오른쪽 +, y 카메라 쪽 +, 기본 무대 [-13,-12,13,18])
- gm_plaza: 시작 지점 발판 중심 (0, 6) 반지름 2 (바닥에서 0.05 위 따로 띄운 얇은 원판, 바닥과 겹치지 않게).
  로코 노점: 카운터 중심 (-7, -4), 카운터 윗면 2.42 (인물 허리), 카운터 앞(손님 자리) (-7, -1.5), 로코 서는 자리 (-7, -5.8). 카운터 위 칼 진열대.
  베라 대장간: 모루 중심 (7, -3) 윗면 2.0, 베라 자리 (8.6, -4.2), 화덕은 (10, -7).
  퀘스트 게시판 (-11.5, 4) +x 를 봄. 분수 (0, -8) 반지름 2.2. 숨어 엿볼 나무 상자 더미 (5, 8).
  순위표 자리: 뒤 벽 (0, -14) 화면 중심 높이 9, 크기 20x10 (순위표 글자는 소품 leaderboard_* 가 덮음).
- gm_field: 평평한 풀밭 [-13..13, -10..18], 뒤 y=-10 나무 울타리, 숨겨진 길(수풀 틈 + 빛나는 돌) 입구 (10, -4), 표지판 (-9, -6).
- gm_dungeon: 가운데 반지름 9 평평한 돌바닥, 둘레에 수정·횃불 기둥.
- gm_arena: 가운데 반지름 12 원형 경기장 바닥 (0,0), 둘레 관중석, 뒤 (0, -18) 큰 순위 화면 자리(높이 10), 소원 상자 받침대 (0, -9).
