# 25편 도우미 창 공통 규칙 (하루 먼저 오는 신문)

- 저장소 ygygpp4508-maker/1, 브랜치 `claude/project-thread-ltf7cv` 만 받기 (전체 받기는 7GB 라 금지):
  `git clone --depth 1 --filter=blob:none --no-checkout -b claude/project-thread-ltf7cv <저장소 1>`, 그 다음 `git sparse-checkout set engine_ext shorts24 shorts25 render_pack/22 render_pack/23 render_pack/24`, `git checkout`.
  대본 shorts25/story.py, 사람이 보는 대본 /mnt/project-files/25편_하루_먼저_오는_신문/대본.md
- Blender 환경: shorts25/remote_job.sh 앞부분과 같게 (/tmp/bvenv bpy==5.3.1, render_pack/22/eng.tgz.part* 를 /home/user 에 풀고 22·23·24/patch*.tgz 를 차례로 덮기, 22/fonts.tgz 는 /tmp/fonts).
  24편 엔진 위에 nw_ 를 얹음. 엔진 확장 접두어: **nw_** (engine_ext/nw_*.py, setlib/nw_*.py). 아래 지정한 이름만 쓸 것.
- 본보기(24편): engine_ext/mu_cast.py, mu_hair.py, make_faces_mu.py, mu_kita.py, mu_kitc.py, mu_installa.py, mu_raft.py, mu_raft_install.py, mu_isle.py, setlib/mu_*.py + .json, make_sfx_mu.py, mu_raft_coplanar.py, flicker_check.py.
- 1순위: 모든 것은 직접 모델링/합성 또는 CC0만. 실제 게임·애니·영화·신문사·상표의 인물·이름·로고·디자인을 닮지 않게. 완전 오리지널. 글꼴은 /tmp/fonts 의 상업용 글꼴만.
- 면이 겹쳐 반짝이는 곳(z-fighting) 없게: 몸 면에서 0.06, 부품끼리 같은 방향 면 0.04 이상 띄움. 가는 선·촘촘한 격자·아주 작은 점 무늬 금지. 반투명 재질 금지. 움직이는 2초 렌더와 깜빡임 지도로 확인.
- 신문 본문은 작은 글씨 대신 굵은 회색 줄로 표현 (작은 글씨는 깜빡임). 읽혀야 하는 글자는 크고 굵게.
- 옷 가장자리 흰 선, 머리카락 끝 검은 점, 소품이 다른 물체를 뚫는 것, 세트 바깥 빈 공간이 9:16 위아래로 보이는 것 금지.
- 그림자 번짐·블러·가장자리 마감 깔끔하게. 어색한 모션 없게. 누울 때 바닥 효과 금지. 표정은 원래 만화 표정 스타일(make_faces_mu 방식) 그대로.
- 결과는 /mnt/project-files/25편_하루_먼저_오는_신문/work/<창이름>/ (코드는 그 안 code/, README.md 포함). 25편 영상 만들기 스레드에 알려 주기. 이 브랜치에는 푸시하지 말 것.
- **코드가 쓸 수 있게 되면 점검이 다 끝나기 전에 먼저 알려 주기.** 이름은 그 뒤로 바꾸지 않기. 보고는 한국어, 예상 완료 시간(한국 시간) 붙이기. 목표: 시작 후 30분 안에 쓸 수 있는 코드.
- 좌표: 바닥 z 0, 앞(카메라 쪽) +y, 캐릭터 키 약 5. +y 에서 보면 +x 가 화면 왼쪽. 카메라는 9:16 이고 주로 y 10~25 에서 -y 를 봄. 반복 움직임은 48프레임 이음매 없이.

## 창 "25편 인물"
nw_cast.py + nw_hair.py + make_faces_nw.py. 표정 18종: neutral smile laugh proud worried fear shock teary cry pain grit determined scream awe smug cold calm_sad sleep.
표정 이름 nw_<사람>_<표정>, 사람 = eun soi mayor, 나머지 nw_extra_<표정>. 겹침 0건. 머릿결이 살아 있는 헤어(각진 모양 금지). 4방향 확인 jpg, 걷기·뛰기·바닥에 앉기 2초 점검.
- nw_eun: 은찬, 14살 남자 주인공, 신문 배달부(키 0.9). 한쪽으로 바람에 흩날린 듯 결이 살아 있는 짙은 청록색(#1F6F73 근처) 머리. 겨자색 점퍼, 남색 바지, 흰 운동화, 어깨에 비스듬히 멘 커다란 갈색 신문 가방(몸에 붙은 부품, 신문 몇 부가 꽂혀 보임). nw_eun_pj: 같은 머리, 하늘색 잠옷, 가방 없음. nw_eun_dust: 점퍼에 먼지 얼룩, 뺨에 반창고 없음.
- nw_soi: 소이, 14살 여자(키 0.88). 한쪽으로 굵게 땋아 앞으로 내린 살구색(#E9A27C 근처) 긴 머리 + 채운 앞머리. 흰 셔츠, 갈색 조끼, 체크 없는 남색 치마, 목에 건 검은 카메라(상표 없음).
- nw_mayor: 시장(50대, 키 1.08, 통통). 반들반들한 민머리에 옆머리만 회색, 둥근 회색 콧수염, 남색 정장, 어깨에 금빛 띠(글씨 없음).
- nw_kid: 꼬마(5살, 키 0.58), 노란 우비 느낌 외투, 밤색 바가지 머리(결 있게). nw_folk0~5: 광장 사람 6명(남 3 여 3, 옷과 머리 색 모두 다르게).

## 창 "25편 세트A"
nw_kita.py(룩) + nw_installa.py + setlib nw_plaza. .json 과 README 에 카메라 안전 범위.
- **nw_plaza** (중심 무대): 유럽풍이 아닌 우리만의 알록달록한 작은 도시 광장. 평평한 돌바닥 z=0 이 [-34..34,-20..40]. 가운데 [-12..12,-6..18] 비움. 시계탑은 **소품**(창 "25편 시계탑")이라 자리 (0,-20) 반지름 7 을 비워 둠. 뒤와 옆에 3~4층 건물들(시계탑 뒤로 낮게), 축제 깃발 줄(굵은 삼각기), 천막 가게 4개, 가로등. 반대 방향(-y 에서 +y 를 볼 때)에도 건물이 보이게.
  룩: nw_plaza_day(맑은 낮), nw_plaza_gold(오후 5시 금빛), nw_plaza_dusk(6시 직전 붉은 노을), nw_plaza_morning(맑은 아침).
- **nw_alley**: 새벽 배달 골목. 가운데 길 폭 12, y -40..24 로 길게, 양옆 2층집, 문 앞 계단과 우편함, 낮은 담. 룩 nw_alley_dawn(푸른 새벽, 창 몇 개만 노란 불), nw_alley_rain(소나기 오는 회색 낮, 비는 소품), nw_alley_day(맑은 오후).
- **nw_roof**: 지붕 위. 걸을 수 있는 평평한 긴 지붕 [-6..6,-30..24], 양옆과 뒤로 다른 지붕과 굴뚝. 룩 nw_roof_day.

## 창 "25편 세트B"
nw_kitb.py + nw_installb.py + setlib 5개.
- **nw_room**: 은찬의 방. 침대(인물이 (0,0) 에 앉거나 누움, 윗면 z 1.4, 머리 -x), 창문, 책상, 벽. 앉기 자리 bed 를 .json 에 등록. 룩 nw_room_dawn, nw_room_day.
- **nw_lunch**: 학교 급식실. 배식대(뒤 y -6), 긴 식탁, 창문. 가운데 달리기 길 [-4..4,-6..24] 비움. 룩 nw_lunch_day.
- **nw_club**: 학교 신문실. 게시판(글씨 없음, 사진과 종이), 책상, 큰 복사기(가운데 뒤 (0,-3), 종이 나오는 입구 앞 +y, 높이 3.4). 룩 nw_club_day.
- **nw_top**: 시계탑 꼭대기 방. 뒤(-y y=-8)에 안쪽에서 본 커다란 둥근 시계판(밝은 유리, 굵은 바늘 5시 58분), 큰 톱니바퀴 몇 개(천천히 회전 48프레임), 나무 바닥 [-8..8,-6..14], 구석에 상자. 룩 nw_top_dusk.
- **nw_press**: 지하 인쇄소. 벽돌 아치 천장, 커다란 낡은 인쇄기는 소품이라 자리 (0,-5) 폭 10 깊이 5 비움. 옛날 신문 더미가 산처럼(양옆과 (0,2) 에 앉을 수 있는 낮은 더미 윗면 z 1.0). 천장에 뚫린 구멍에서 빛줄기(불투명한 밝은 면 없이 조명으로). 룩 nw_press_dark(어둑하지만 인물 또렷), nw_press_dawn(구멍으로 아침 햇살).

## 창 "25편 신문 소품"
nw_paper.py + nw_paper_install.py (mu_raft 방식, BUILDERS·SIZES 합침). 신문 이름은 "새벽일보"(실제로 있는 신문이면 다른 창작 이름으로 바꾸고 알려 주기).
- 큰 신문 클로즈업(폭 9, 높이 는 비율대로, 세워서 +y 를 봄, 원점 바닥 가운데). 사진 자리에는 nw_photo.png 를 쓰고(폭:높이 4:3, 먼저 임시 그림, 나중에 25편 스레드가 진짜 사진으로 바꿈), 제목은 Black Han Sans 로 크게:
  - nw_page_top: 위쪽 절반만, 아래가 찢긴 가장자리. 제목 "도시를 구하고 사라진 소년".
  - nw_page_change: 1→24 에 제목이 "아무도 구하지 못했다" 로 스르륵 바뀜(글자가 하나씩 뒤집히는 방식, 깜빡임 없이), 사진은 빈 광장 nw_photo_empty.png 로 바뀜. nw_page_bad: 바뀐 뒤 모습.
  - nw_page_full: 위아래 다 있는 신문. 아래 절반에 두 번째 제목 "지하에서 무사히 발견" 과 사진 자리 nw_photo2.png.
  - nw_page_tear: nw_page_full 이 1→20 에 가운데서 둘로 찢어짐. 위쪽 모양은 nw_page_top 과 같은 찢긴 선.
  - nw_page_corner: 신문 구석 작은 기사 확대. 제목 "5시 정각, 시장님 머리에 비둘기 똥", 비둘기 그림.
- 손 소품(HAND 등록): nw_hand_top(찢긴 신문), nw_hand_full, nw_hand_half(아래쪽 절반), nw_hand_flyer(비둘기 전단), nw_hand_bundle(신문 묶음), nw_umbrella(노란 우산, 편 것), nw_tray(돈가스 식판), nw_camera(검은 카메라, 상표 없음).
- nw_flyers: 전단 16장이 흩날려 떨어짐 48프레임 반복, 범위 [-10..10,-6..10,0..14]. nw_flyer_shot: 전단 한 장이 1→14 에 앞으로 날아가 바닥에 닿음(path 용 단일 전단 nw_flyer 도). nw_copystream: 복사기 입구에서 전단이 줄줄이 나와 쌓임 48프레임 반복. nw_stack: 전단 더미(높이 1.6).
- nw_blanket: 침대 위 이불 덩어리(폭 5, 높이 2.6, 인물이 속에 들어가 얼굴만 보일 앞 구멍), nw_blanket_off: 1→14 이불이 옆으로 걷혀 날아감.
- proptest 미리보기 + 2초 움직임 점검, 면 겹침 0건.

## 창 "25편 시계탑"
nw_tower.py + nw_tower_install.py (BUILDERS·SIZES 합침).
- nw_tower: 도시 시계탑(밑면 8x8, 높이 34, 창작 디자인, 앞 +y 에 큰 둥근 시계판 지름 7 중심 z 24). 시각이 다른 것: nw_tower_day(3시), nw_tower_5(5시), nw_tower_558(5시 58분). nw_tower_crack: 5시 58분 + 굵은 금과 살짝 흔들림 48프레임 반복. nw_tower_fall: 1→48 에 층층이 아래로 주저앉음 + 두툼한 먼지 덩어리(불투명, 둥근 덩이)가 옆으로 퍼짐, 끝에는 먼지에 덮인 돌 더미. nw_rubble: 다음 날 돌 더미(높이 5).
- nw_clock_big: 시계판 클로즈업(지름 8, 앞 +y), 바늘이 5시 58분, 초침 48프레임. nw_clock_5: 1→12 에 바늘이 딱 5시 정각.
- nw_floor_break: 꼭대기 방 나무 바닥(8x8)이 1→20 에 갈라져 떨어짐. nw_dust: 먼지 구름 1→30.
- nw_pigeon: 통통하고 귀여운 회색 비둘기(높이 1.1) 서 있기 24프레임 반복. nw_pigeon_fly: 날갯짓 12프레임 반복(path 로 이동). nw_poop: 흰 덩이 떨어지기 1→10. nw_poop_head: 시장 머리 위에 얹히는 흰 철퍽(손 소품이 아니라 위치 소품, 폭 0.9, 1→6 에 납작해짐).
- nw_press: 낡은 커다란 인쇄기(폭 9, 깊이 4, 높이 6, 톱니와 굴림통이 48프레임 반복으로 돎, 앞면 오른쪽에 붉은 단추 자리), nw_press_off(멈춘 것). nw_button: 단추 클로즈업(폭 7, 높이 7, 앞 +y, 황동판에 "어제로 보내기" 굵은 글씨와 커다란 붉은 단추), nw_button_push: 1→10 에 단추가 눌리고 둘레에 불이 켜짐. nw_sendpaper: 신문이 빛나며 인쇄기 속으로 말려 들어감 1→30.
- nw_rainfall: 소나기 굵은 빗줄기 60개 48프레임 반복([-14..14,-20..10,0..18]), nw_tears: 필요 없음.
- proptest 미리보기 + 2초 움직임 점검, 면 겹침 0건.

## 창 "25편 효과음·음악"
make_sfx_nw.py (numpy 합성, 48k 모노, 사람 목소리 없음, mu_ 방식 README 표): nw_paper(신문 펼치기 0.6초), nw_thud(신문 문앞에 툭 0.3), nw_tear(종이 북 찢기 0.7), nw_morph(글자가 스르륵 바뀜 1.2), nw_bird(새벽 새 2초), nw_step(돌길 발소리 2초), nw_run(뛰는 소리 2초), nw_rain(소나기 4초), nw_umbrella(우산 펴기 0.4), nw_lunchbell(급식 종 1.2), nw_crowd(여럿이 웅성거리는 느낌의 합성 잡음 3초, 말소리 아님), nw_copy(복사기 착착 2초), nw_throw(종이 휙 0.4), nw_glass(창문 톡 0.3), nw_coo(비둘기 구구 0.8), nw_flap(날갯짓 0.8), nw_splat(철퍽 0.5, 코믹), nw_silence(정적 뒤 바람 1.5), nw_stampede(우르르 뛰기 2.5), nw_tick(큰 시계 째깍 4초), nw_bell(시계탑 종 2.5), nw_crack(돌 금 가는 소리 0.9), nw_rumble(땅울림 3초), nw_collapse(탑 무너짐 3.5), nw_shutter(찰칵 0.35), nw_fall(떨어지는 휙 1초), nw_soft(신문 더미에 폭 0.6), nw_drip(지하 물방울 3초), nw_press(낡은 인쇄기 4초 반복), nw_button(단추 꾹 0.5), nw_send(시간으로 보내는 맑은 상승음 1.6), nw_blanket(이불 펄럭 0.5), nw_truth, nw_warm, nw_sting, nw_pop, nw_whoosh. 피크 0.4~0.65, 앞뒤 페이드, 표에 길이·충격 시점·용도.
배경음악 6곡: 24편 music/출처.md 와 같은 방법(CC0 데이터셋, 소리 분류로 목소리 없는 곡 확인, 앞편들의 출처.md 곡과 겹치지 않게)으로 골라 /mnt/project-files/25편_하루_먼저_오는_신문/music/ 에 48k wav 와 출처.md 로 저장:
1_새벽신문_mystery_playful.wav(신비롭고 장난스러움), 2_예고_suspense.wav(조용한 긴장), 3_배달작전_upbeat.wav(경쾌하게 달림), 4_시계탑_epic_tension.wav(벅찬 긴장), 5_지하인쇄소_quiet_piano.wav(고요하고 뭉클), 6_어제의나_hopeful.wav(따뜻하고 벅찬 결말).

## 렌더 창 규칙 (장면 번호는 신호 때 알림, 창 하나에 1~2개)
- 받기: `git clone --depth 1 --filter=blob:none --no-checkout -b claude/project-thread-ltf7cv <저장소 1>` 뒤 `git sparse-checkout set shorts25 engine_ext render_pack/22 render_pack/23 render_pack/24 render_pack/25` 그리고 `git checkout`. 이미 받은 창은 `git fetch --depth 1 origin claude/project-thread-ltf7cv && git checkout -B claude/project-thread-ltf7cv FETCH_HEAD`, `git log -1` 로 커밋 번호 확인.
- 미리보기: `bash shorts25/remote_job.sh "<장면 장면>" pv` / 본 렌더: `bash shorts25/remote_job.sh "<장면 장면>" main` (백그라운드로 돌리고 끝날 때까지 지켜보기).
- 로그: 미리보기 /tmp/pv25r/<장면>.log, 본 렌더 /tmp/main25/<장면>.log. 멈추면 같은 명령을 다시 돌리면 이어서 함 (RESUME=1).
- 바꾸지 말 것: 해상도 720x1280, samples 8, quality final, CHUNK=12, 24fps, crf 10. 메모리 부족이면 장면을 하나씩만. 코드와 저장소는 고치지 않고 커밋하지 않음.
- 결과: /mnt/project-files/25편_하루_먼저_오는_신문/work/pv/<장면>/frames/*.png, 같은 폴더의 render/seg_XX.mp4. 다른 장면 파일은 건드리지 않음.
- 끝나면 25편 영상 만들기 스레드에 장면 번호, 커밋, 프레임 수를 알려 주기.
