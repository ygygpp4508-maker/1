# 28편 도우미 창 공통 규칙 (해적왕의 보물 상자)

- 저장소 ygygpp4508-maker/1, 브랜치 `claude/project-thread-dm8cfo` 만 받기 (전체 받기는 7GB 라 금지):
  `git clone --depth 1 --filter=blob:none --no-checkout -b claude/project-thread-dm8cfo <저장소 1>`, 그 다음 `git sparse-checkout set engine_ext shorts24 shorts26 shorts28 render_pack/22 render_pack/23 render_pack/24 render_pack/26`, `git checkout`. 저장소가 이미 있는 창은 `git fetch --depth 1 origin claude/project-thread-dm8cfo` 뒤 `git checkout -B ep28 FETCH_HEAD`.
  대본 shorts28/story.py, 사람이 보는 대본 /mnt/project-files/28편_해적왕의_보물_상자/대본.md (이야기를 먼저 읽을 것)
- Blender 환경: shorts26/remote_job.sh 앞부분과 같게 (/tmp/bvenv bpy==5.3.1, render_pack/22/eng.tgz.part* 를 /home/user 에 풀고 22, 23, 24, 26 의 patch*.tgz 를 차례로 덮기, fonts.tgz 는 /tmp/fonts). 26편 엔진이 이미 있는 창은 그대로 쓰기.
- 엔진 확장 접두어: **pk_** (engine_ext/pk_*.py, setlib/pk_*.py). 다른 접두어 파일은 만들거나 고치지 말 것 (27편은 ac_).
- 본보기(26편): engine_ext/gp_cast.py, gp_hair.py, gp_kita.py, gp_installa.py, gp_props.py, gp_props_install.py, setlib/gp_*.py + .json, make_sfx_gp.py, flicker_check.py.
- 1순위: 모든 것은 직접 모델링/합성 또는 CC0만. 실제 게임·애니·영화·상표의 인물·이름·로고·디자인을 닮지 않게 (밀짚모자 해적, 해골 깃발 상표 등 금지. 깃발 무늬는 직접 만든 파도와 별).
- 면이 겹쳐 반짝이는 곳(z-fighting) 없게: 몸 면에서 0.06, 부품끼리 같은 방향 면 0.04 이상 띄움. 가는 선·촘촘한 격자·아주 작은 점 무늬 금지. 반투명 재질 금지. 움직이는 2초 렌더와 깜빡임 지도로 확인.
- 앞편에서 다시 렌더하게 만든 문제를 처음부터 피하기: 옷 가장자리의 흰 선, 머리카락 끝의 검은 점, 소품이나 손이 옆 사람·모자·옷을 뚫는 것, 세트 바깥 빈 공간이 9:16 화면 위아래로 보이는 것, 바닥의 흰 얼룩, 화면 끝에서 잘리는 소품 글자.
- 그림자 번짐·블러·가장자리 마감 깔끔하게. 어색한 모션 없게. 누울 때 바닥 효과 금지.
- 표정: 새 표정 세트 /mnt/project-files/표정_리빌딩/code/make_faces_rb.py. 앞머리 끝은 눈썹 위로 올리기. fix_tears.py 는 돌리지 않기.
- 결과는 /mnt/project-files/28편_해적왕의_보물_상자/work/<창이름>/ (코드는 그 안 code/). 28편 스레드(28편 영상 만들기)에 알려 주기. 이 브랜치에는 푸시하지 말 것.
- **코드가 쓸 수 있게 되면 점검이 다 끝나기 전에 먼저 알려 주기.** 이름은 그 뒤로 바꾸지 않기. 보고는 한국어, 예상 완료 시간(한국 시간) 붙이기. 목표: 시작 후 30분 안에 쓸 수 있는 코드.
- 좌표: 바닥 z 0, 앞(카메라 쪽) +y, 캐릭터 키 약 5. +y 에서 보면 +x 가 화면 왼쪽. 카메라는 9:16 이고 주로 y 10~25 에서 -y 를 봄.
- 한 번에 32프레임쯤 렌더하면 프로그램이 멈춘 적이 있음. 점검 렌더는 12프레임씩 끊기.

## 창 "28편 인물"
pk_cast.py + pk_hair.py (gp_ 방식) + make_faces_rb.py 로 얼굴. 이름 pk_<사람>_<표정>, 사람 = maru gramp cap, 나머지 pk_extra_<표정>. 겹침 0건, 4방향 확인 jpg, 걷기·뛰기·앉기 2초 점검.
- pk_maru: 마루, 15살 남자 주인공(키 0.88). 산호빛 주황(#EF7F5A 근처) 결 있는 머리, 옆머리는 바람에 날리고 뒤는 짧게 묶음. 크림색 바탕에 굵은 청록 가로 줄무늬 옷(줄 3개 이하), 걷어 올린 소매, 갈색 바지, 허리에 흰 행주. pk_maru_king: 같은 모습에 낡은 남색 삼각 모자(금빛 테, 앞에 별 하나).
- pk_gramp: 요리사 할아버지(키 1.0), 뒤로 묶은 은빛 긴 머리, 굵게 땋은 은빛 턱수염, 순한 눈, 베이지 옷에 흰 앞치마, 한쪽 무릎에 천 감음. pk_gramp_king: 같은 얼굴·머리·수염에 같은 삼각 모자와 긴 남색 외투(금빛 단추 큰 것 4개), 앞치마 없음. pk_gramp_coat: 외투는 입고 모자는 없는 모습. pk_king_young: 젊은 해적왕, 짙은 갈색 머리와 수염, 같은 모자와 외투.
- pk_maru_carry: 마루가 할아버지(앞치마 모습)를 업은 모습. 할아버지는 등에 붙은 부품, 팔은 뒤로 받침. 걷기·뛰기에서 어긋나거나 뚫지 않게. 할아버지 얼굴이 마루 어깨 위로 보이게.
- pk_cap: 쇠수염 선장(키 1.12), 철사처럼 뻣뻣하게 갈라진 검푸른 수염, 붉은 외투, 넓은 검은 모자(무늬 없음), 굵은 눈썹.
- pk_crew0~2: 선원 3명(머릿수건, 조끼, 서로 다른 머리·체형). pk_wet: 다녀온 해적(축 처진 젖은 머리, 물방울 큰 것 몇 개 붙음). pk_friend: 해적왕의 옛 친구(밝은 밀색 곱슬머리, 초록 조끼).

## 창 "28편 세트A" (배)
pk_kita.py(룩) + pk_installa.py + setlib. .json(look, stage, spots)과 README 에 카메라 안전 범위.
- **pk_deck**: 해적선 갑판. 나무 바닥 평평 [-9..9, -10..16], 뒤로 돛대와 접힌 돛, 난간, 키, 바다와 하늘. 룩 pk_deck_sunset(주황 노을), pk_deck_morning(맑고 밝은 아침, 마지막 장면), pk_deck_storm(폭풍 치는 밤, 높은 파도, 인물은 또렷하게), pk_deck_legend(별 많은 신비로운 남보라 밤, 첫 장면).
- **pk_galley**: 배 부엌. 큰 수프 솥, 나무 통, 매달린 냄비, 따뜻한 등불, 앞 공간 [-7..7, 2..14] 비움. 룩 pk_galley_warm.
- **pk_isle**: 바다 위 보물섬 먼 모습(이빨 모양이 아닌 고래 등 모양 바위섬, 동굴 입구), 배경 샷용. 룩 pk_isle_day.

## 창 "28편 세트B" (동굴)
- **pk_bridge**: 푸른빛 바다 동굴의 낡은 출렁다리. 다리는 x 방향이 아니라 y 방향으로 길게 y -34..14, 폭 7, 바닥 z 0 평평. 뒤쪽(-y)에서부터 널빤지가 떨어지는 소품 pk_bridge_fall(1→60, 뒤에서 앞으로 차례로) 따로. 아래는 깊은 푸른 물. 룩 pk_bridge_blue.
- **pk_vault**: 달빛 방 (이야기의 중심). 가운데 넓은 길 [-5..5, -24..16], 양옆으로 돌 병사가 두 줄씩 줄지어 섬(한 줄 8명). **돌 병사는 앞면은 못생긴 회색 돌, 등은 눈부신 황금과 보석.** 두 방향 룩이 필요함: pk_vault_front(입구에서 상자 쪽을 봄: 병사 앞면이 보이고 안쪽 끝에 상자 자리, 천장 구멍 달빛), pk_vault_gold(상자 쪽에서 입구를 봄: 등이 전부 황금으로 빛남, 따뜻한 횃불빛). 카메라가 늘 -y 를 보므로 setlib 두 개(pk_vaultf, pk_vaultg)로 나눠 만들고 병사 모양은 같게.

## 창 "28편 소품"
pk_props.py + pk_props_install.py. 면 겹침 0건, 2초 점검.
- pk_chest(해적왕의 상자, 폭 5 높이 3.2, 닫힘, 파도와 별 무늬), pk_chest_open(1→20 뚜껑 열림, 안에 쪽지 하나), pk_chest_kick(1→14 걷어차여 덜컹 기울었다 돌아옴), pk_trap(상자 앞 바닥판이 1→10 열리며 어두운 구멍과 물, 폭 8), pk_slide(물미끄럼틀 관 배경 판과 흐르는 물 48프레임 반복).
- **pk_note_big**: 쪽지 클로즈업 판(폭 8 높이 6, +y 를 봄, 구김 있는 누런 종이, 굵은 붓글씨 "뒤를 봐" 가 한눈에 읽히게 크게, 글자는 가장자리에서 충분히 안쪽). pk_note_back: 뒷면 "돌아봐 줘서, 고맙다" 두 줄. pk_note_ball(구겨진 쪽지). 글꼴은 /tmp/fonts 의 상업용(나눔펜 또는 검은고딕). 손 소품 pk_note(앞면이 인물 쪽).
- 손 소품(HAND): pk_torch(횃불, 불꽃 48프레임 반복, 불투명), pk_bread(반으로 나눈 빵), pk_bucket(물통), pk_ladle(국자), pk_hat(삼각 모자, 손에 든 것), pk_soup(수프 그릇).
- pk_ship(먼바다 배 모형, 폭 9, 48프레임 흔들림 반복), pk_rain(큰 빗줄기 40개 이하, 48프레임 반복, 인물 앞을 지나지 않게), pk_splash(물보라 1→16), pk_spark(황금 반짝 큰 별 10개, 48프레임 반복), pk_boat(작은 나무배, 친구 회상용).

## 창 "28편 효과음"
make_sfx_pk.py (numpy 합성, 48k 모노, 사람 목소리 없음): pk_sea(파도 4초), pk_gull(갈매기 1.5초), pk_creak(배 삐걱 1초), pk_kitchen(솥 보글보글 4초), pk_bucket, pk_bread(빵 떼기 0.4초), pk_cave(동굴 물방울 4초), pk_snap(널빤지 뚝 0.4초), pk_fall(널빤지 와르르 2초), pk_run_wood(다리 뛰기 2초), pk_chest(뚜껑 끼익 1초), pk_paper, pk_crumple(구김 0.6초), pk_kick(뻥 0.4초), pk_trap(덜컹 0.7초), pk_slide(물에 쓸려 감 2초), pk_splash, pk_step_stone(돌바닥 발소리 2초), pk_torch(횃불 확 0.8초), pk_gold(황금 드러나는 맑은 울림 2초), pk_hat(모자 0.4초), pk_storm(폭풍 4초), pk_thunder(2초), pk_warm(1.5초), pk_truth(1.5초), pk_sting, pk_heart(2초), pk_whoosh, pk_comic(0.4초), pk_cheer_bell(출항 종 2초).
피크 0.4~0.65, 앞뒤 페이드, README 에 길이·용도·충격 시점 표. 4초짜리는 3.5초마다 이어 놓아도 매끄럽게.
