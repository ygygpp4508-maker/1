# 19편 도우미 창 공통 규칙 (죽으면 레벨 1로 돌아가는 탑, 999번 죽은 소년)

- 저장소 ygygpp4508-maker/1, 브랜치 `claude/project-thread-kvzfgo` 받기. 대본 shorts19/story.py, 사람이 보는 대본 /mnt/project-files/19편_999번_죽은_소년/대본.md
- Blender 환경: shorts18/remote_job.sh 앞부분과 같게 (/tmp/bvenv bpy==5.3.1, render_pack/18/eng.tgz.part* 를 /home/user 에 풀기, fonts.tgz 는 /tmp/fonts).
  18편 엔진(gr_ 포함) 위에 tw_ 를 얹음. 엔진 확장 접두어: **tw_** (engine_ext/tw_*.py, setlib/tw_*.py)
- 본보기(18편이 가장 최신): engine_ext/gr_cast.py, make_faces_gr.py, gr_kit.py, gr_install.py, gr_props.py, gr_props_install.py, setlib/gr_*.py,
  make_sfx_gr.py, gr_coplanar_check.py, gr_set_coplanar_check.py, gr_motion_check.py, flicker_check.py, gr_proptest.py.
- 1순위: 모든 것은 직접 모델링/합성 또는 CC0만. 실제 게임(로블록스 공식 에셋, 마인크래프트, 소드 아트 온라인, 나 혼자만 레벨업 등)의 인물·이름·로고·UI·디자인을 닮지 않게. 완전 오리지널 게임 판타지 탑.
- 화면 어디에도 면이 겹쳐 반짝이는 곳(z-fighting) 없게: 몸 면에서 0.06, 부품끼리 같은 방향 면 0.04 이상 띄움.
  가는 선·촘촘한 격자·아주 작은 점 무늬 금지(카메라가 움직이면 깜빡임). 반투명 재질 쓰지 않음(빛·수정·불은 밝은 발광 불투명 재질).
  움직이는 2초 렌더(카메라가 돌며 다가감)로 확인한 jpg/mp4 와 깜빡임 지도를 남김. 손·옷·소품·배경 모두 점검.
- 그림자 번짐·블러·가장자리 마감 깔끔하게. 쓰러지거나 누울 때 바닥에 생기는 이상한 효과(구멍, 조각) 없음.
- 표정은 14~18편과 같은 원래 만화 표정 스타일(make_faces_gr 방식), 새로 바꾸지 않음.
- 결과는 /mnt/project-files/19편_999번_죽은_소년/work/<창이름>/ 에 두고(코드는 work/<창이름>/code), 19편 스레드에 알려 주기. 이 브랜치에 푸시하지 말 것(자기 브랜치는 괜찮음).
- 모든 보고에 예상 완료 시간(한국 시간)을 붙이기. 목표: 시작 후 1시간 안.

## 창 "19편 인물"
engine_ext/tw_cast.py + make_faces_tw.py (gr_cast.py 방식, wz_hair 머릿결 헤어, 원래 만화 표정 tw_<사람>_<표정>: neutral smile laugh
proud worried fear shock teary cry pain grit determined scream awe smug cold calm_sad sleep, --check 겹침 0건).

### 헤어 (코르소 요청, 이번 편 가장 중요)
- 코르소: "15편 남자 주인공(gm_haru, curly_short 꿀빛 금발) 헤어가 가장 잘 만들었다. 그대로 쓰진 말고, 그 머리도 포함해서 다양하게 써라."
  → 15편 curly_short 의 촘촘하고 덩어리감 있는 머릿결 품질을 기준으로 삼고, 인물마다 스타일을 다르게.
- 코르소: "여자 헤어는 최근 것 다 별로. 머리를 몸 앞으로 빼는 건 좋은데 앞쪽 머리가 너무 비어 있다."
  → 여자 헤어(wz_hair 의 long_*, half_up, pony 등)를 손봄: 어깨 앞으로 내린 머리 다발은 유지하고, 이마·정수리 앞·관자놀이 쪽이 휑하지 않게
  앞머리(뱅)와 옆머리 가닥을 촘촘히 채움, 가르마 주변에 두피가 비어 보이지 않게 cap 을 앞쪽까지 덮음, 가닥 수 늘리고 두께 고르게.
  고친 것은 새 스타일 이름(예: long_front_v2)으로 추가하고 예전 스타일은 건드리지 않음(앞편 다시 렌더할 때 바뀌면 안 됨).
  앞·옆·3/4·뒤 4방향 확인 이미지(헤어_확인.jpg)를 남겨 코르소에게 보여 줄 수 있게.
- 주인공 시우 헤어: 15편 curly_short 를 바탕으로 조금 더 길고 풍성한 곱슬(새 이름 curly_tousle 등), 색은 은빛 흰머리(#D9DCE2 근처, 999번 죽어서 하얗게 셈).
  10~18편 주인공(messy_kid 갈색, wavy_short 흑갈색, shaggy 검정, side_part 갈색, shaggy_eye 검정, curly_short 꿀빛 금발, braid_side 구릿빛,
  mop_kid 잿빛 블루, half_up 이끼 초록 먹빛)과 다름.

### 인물
- tw_siu: 14살 남자 주인공(키 0.86). 은빛 곱슬. 해진 초보자 옷: 빛바랜 회갈색 튜닉 + 갈색 가죽 띠, 낡은 붉은 목도리(끝이 짧게 갈라짐), 무릎 덧댄 바지, 낡은 장화. 허리에 나무 검.
  (주의: 15편 gm_haru 옷과 다르게.)
- tw_siu_hero: 엔딩용, 같은 몸에 흰·금색 테 망토와 빛나는 금색 어깨 장식(레벨 1000 보상).
- tw_leon: 20대 남자 길드장(Lv 87, 키 1.08). 은빛 판금 갑옷 + 짙은 파란 망토, 금색 테. 헤어 swept_back 짙은 금갈색. 허리에 긴 검.
- tw_mia: 20대 여자 마법사. 고친 여자 헤어(긴 머리, 앞으로 내린 다발 + 채운 앞머리), 색 짙은 자두빛 보라(#4A2448 근처). 청록 로브 + 금색 테, 짧은 망토. 지팡이(소품).
- tw_bor: 30대 덩치 큰 방패병(키 1.15, 어깨 넓게). 헤어 undercut 적갈색 + 짧은 턱수염(면 겹침 없게). 갈색 가죽 + 쇠 어깨갑, 큰 방패(소품).
- tw_guild0 ~ tw_guild3: 레온 길드원 4명(남녀 섞음, 파란 망토 통일, 헤어 다양: high_pony, spiky, 고친 여자 헤어, wavy_short).
- tw_town0 ~ tw_town5: 탑 앞 광장 모험가·구경꾼 6명(옷·헤어 다양, 남녀 섞음, 하나는 curly_short 그대로 써도 됨).
- 쓰러짐/누움 자세에서 바닥 효과 없게(눕기 점검 2초 렌더 포함).
- 표정 이름: 주연 tw_siu_ tw_leon_ tw_mia_ tw_bor_, 나머지 tw_extra_<표정>.
- 손 소품 자리 확인: sword_wood(시우), sword_leon, staff_mia, shield_bor.

## 창 "19편 세트"
engine_ext/tw_kit.py (tw_ 룩: tw_plaza 맑은 낮, tw_dungeon 횃불 돌 복도(주황빛), tw_moss 이끼 동굴(초록빛), tw_boss 붉은 보스 홀, tw_top 구름 위 꼭대기(해질녘 금빛),
tw_heart 문 안 수정 방(차가운 파랑 + 금빛), tw_victory 결말 새벽빛) + setlib:
- tw_plaza: 탑 앞 광장. 둥근 돌바닥 광장, 가장자리 노점 천막 2~3개, 게시판, 하늘로 끝없이 솟은 거대한 원통 탑(지름 40, 위가 구름에 잠김), 탑 아래 커다란 아치 문(문짝 열림·닫힘 두 상태).
- tw_hall: 탑 안 돌 복도 방(1층 함정 방, 7층 이끼 방, 오르는 길 몽타주에 룩만 바꿔 씀). 바닥에 큰 돌판(1.8 크기 줄눈 넓게, 가는 격자 금지),
  세 번째 돌(함정 돌) 하나만 색이 조금 다름, 벽 횃불, 앞뒤 아치 통로, 계단 하나.
- tw_boss: 50층 보스 홀. 둥근 홀(반지름 18), 굵은 돌기둥 6개(사람이 뒤에 숨을 수 있게 지름 3), 바닥에 불기둥이 솟는 붉은 무늬 원 4개, 입구 큰 문.
- tw_top: 100층 꼭대기. 구름 위 열린 원형 테라스(반지름 16, 낮은 난간), 거대한 돌문(높이 20, 글씨판 자리), 문 앞 수정 기사 받침대, 하늘·구름 바다.
- tw_heart: 문 안 방. 둥근 수정 방, 가운데 받침 위 거대한 심장 수정 자리(소품), 벽에 빛 줄기(굵은 띠, 가는 선 금지).
- .json(look, stage, spots) 과 settest 스틸 6장·2초 움직임 점검.
## 세트 배치 약속 (연출이 이 좌표를 씀, x 오른쪽 +, y 카메라 쪽 +, 바닥 z=0, 캐릭터 키 약 5)
- tw_plaza: 바닥 [-18..18, -16..16]. 탑 문 중심 (0, -14) 폭 8 높이 10, 탑 벽 y=-16 뒤로. 레온 서는 자리 (-5, 2), 시우 (3, 6). 구경꾼 줄 x=±10.
- tw_hall: 바닥 [-6..6, -28..10], 복도가 -y 로 뻗음(폭 12). 시작 (0, 8). 함정 돌 가운데 (0, -2) 크기 1.8. 계단 끝 (0, -26) 위로.
- tw_boss: 바닥 원 반지름 18 (중심 0,0). 기둥 6개 중심 반지름 12, 각도 30, 90, 150, 210, 270, 330도(0도 = +x). 입구 문 (0, 17). 골렘 서는 자리 (0, -6) (키 약 12, +y 를 봄).
  불기둥 원 (±7, -1) (±5, 6).
- tw_top: 바닥 원 반지름 16. 돌문 (0, -14) 폭 12 높이 20, 글씨판 높이 9~13. 수정 기사 받침대 (0, -8) (기사 키 약 14, +y 를 봄). 올라오는 계단 끝 (0, 14).
- tw_heart: 바닥 원 반지름 12. 심장 수정 받침 (0, -4) 윗면 높이 2, 수정 중심 (0, -4, 5). 시우가 깨어나는 자리 (0, 7).

## 창 "19편 소품"
engine_ext/tw_props.py (BUILDERS·SIZES, gr_props.py 방식):
- 무기: sword_wood(시우 나무 검, 손), sword_leon(긴 은색 검), staff_mia(나무 지팡이 끝에 청록 발광 돌), shield_bor(둥근 큰 방패), scabbard_leon.
- 떠 있는 게임 UI 판(반투명 금지, 둥근 모서리 판 + 굵은 글씨, 글씨 바꿀 수 있게 register_panel("글씨")):
  lv_1("Lv.1"), lv_87("Lv.87"), lv_1000("Lv.1000"), death_999("사망 999"), death_1000("사망 1000"), floor_1 / floor_7 / floor_50 / floor_100 층 표시판, hp_bar(골렘 체력 막대, 비율 바꿀 수 있게).
- 함정·몬스터: spear_trap(바닥에서 솟는 창 묶음, 올라옴 키프레임), slime(초록 젤리 몬스터, 불투명, 통통 튀는 변형 slime_squash), fire_pillar(바닥 불기둥, 굵은 불 덩어리, 솟음 키프레임).
- golem_steel: 강철 골렘 보스(키 약 12, 오리지널 디자인, 둥근 쇠판 몸, 빛나는 붉은 눈, 등 뒤 푸른 약점 돌 weak_stone, 빈 물체 golem_arm_L/R·golem_head 로 팔과 고개 움직임),
  golem_broken(무너진 조각 더미), weak_stone_crack(깨지는 변형).
- crystal_knight: 탑의 주인(키 약 14, 수정 갑옷 거인 기사, 오리지널, 몸 안에 금빛 숫자 조각들이 박혀 빛남(발광 불투명), 빈 물체로 팔·고개), stone_doll(힘 잃은 작은 돌 인형, 키 1).
- heart_crystal(문 안 거대 심장 수정, 높이 6, 맥박처럼 커졌다 작아지는 키프레임), heart_shatter(깨지는 조각 키프레임), level_orb(금빛 빛 구슬, 날아가는 키프레임용, 불투명 발광).
- door_top(100층 돌문, 글씨 "천 번 죽은 자만, 이 문을 연다", 열림 키프레임), door_plaza(광장 탑 문짝).
- torch(벽 횃불), notice_board(광장 게시판, 글씨 "탑 도전자 모집"), banner_guild(레온 길드 깃발, 오리지널 문양).
- proptest 미리보기 + 2초 움직임 점검.

## 창 "19편 효과음"
engine_ext/make_sfx_tw.py (numpy 합성, 48k): tw_spear(창 솟음 챙), tw_slime_hop(말랑 통통), tw_death(죽을 때 게임식 하강음), tw_respawn(1층 부활 반짝 상승음),
tw_levelup(레벨 업 화음), tw_counter_tick(숫자 째깍), tw_golem_step(쿵 발소리), tw_golem_punch(쇠주먹 내려침 쾅), tw_fire_burst(불기둥 화르륵),
tw_stone_crack(약점 돌 깨짐), tw_crumble(골렘 무너짐 우르르 2초), tw_door_rumble(큰 돌문 열림 3초), tw_crystal_hum(수정 웅웅 3초 반복용),
tw_crystal_shatter(수정 깨짐), tw_light_flow(빛 쏟아짐 쉬익 2초), tw_sword_hit(검 쇠 부딪힘), tw_wind_top(꼭대기 바람 3초 반복용), tw_sting(반전 띵),
tw_door_kick(문 박차고 들어감 쾅). 사람 목소리 녹음 없음. README 에 길이·용도 표.
