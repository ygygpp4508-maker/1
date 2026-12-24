# 24편 도우미 창 공통 규칙 (무인도에 라이벌과 단둘이 떨어졌다)

- 저장소 ygygpp4508-maker/1, 브랜치 `claude/project-thread-e1njao` 만 받기 (전체 받기는 7GB 라 금지):
  `git clone --depth 1 --filter=blob:none --no-checkout -b claude/project-thread-e1njao <저장소 1>`, 그 다음 `git sparse-checkout set engine_ext shorts23 shorts24 render_pack/22 render_pack/23`, `git checkout`.
  대본 shorts24/story.py, 사람이 보는 대본 /mnt/project-files/24편_무인도에_떨어진_라이벌_둘/대본.md
- Blender 환경: shorts23/remote_job.sh 앞부분과 같게 (/tmp/bvenv bpy==5.3.1, render_pack/22/eng.tgz.part* 를 /home/user 에 풀고 22/patch*.tgz, 23/patch.tgz 를 차례로 덮기, fonts.tgz 는 /tmp/fonts).
  23편 엔진 위에 mu_ 를 얹음. 엔진 확장 접두어: **mu_** (engine_ext/mu_*.py, setlib/mu_*.py). 다른 창과 파일 이름이 겹치지 않게 아래 지정한 이름만 쓸 것.
- 본보기(23편): engine_ext/dr_cast.py, dr_hair.py, make_faces_dr.py, dr_kita.py, dr_installa.py, dr_props.py, dr_props_install.py, setlib/dr_*.py + .json, make_sfx_dr.py, dr_props_coplanar.py, dr_motion_check.py, flicker_check.py.
- 1순위: 모든 것은 직접 모델링/합성 또는 CC0만. 실제 게임·애니·영화·상표의 인물·이름·로고·UI·디자인을 닮지 않게. 완전 오리지널.
- 면이 겹쳐 반짝이는 곳(z-fighting) 없게: 몸 면에서 0.06, 부품끼리 같은 방향 면 0.04 이상 띄움. 가는 선·촘촘한 격자·아주 작은 점 무늬 금지. 반투명 재질 금지(물·빛은 밝은 불투명 재질). 움직이는 2초 렌더와 깜빡임 지도로 확인.
- 23편에서 다시 렌더하게 만든 문제를 처음부터 피하기: 옷 가장자리의 흰 선(옷 겹 사이 틈, 밝은 안감), 머리카락 끝의 검은 점, 소품이 다른 물체를 뚫는 것, 세트 바깥 빈 공간이 9:16 화면 위아래로 보이는 것.
- 그림자 번짐·블러·가장자리 마감 깔끔하게. 어색한 모션 없게. 누울 때 바닥 효과 금지.
- 표정은 원래 만화 표정 스타일(make_faces_dr 방식), 새로 바꾸지 않음.
- 결과는 /mnt/project-files/24편_무인도에_떨어진_라이벌_둘/work/<창이름>/ (코드는 그 안 code/). 24편 스레드(24편 영상 만들기)에 알려 주기. 이 브랜치에는 푸시하지 말 것.
- **코드가 쓸 수 있게 되면 점검이 다 끝나기 전에 먼저 알려 주기.** 이름은 그 뒤로 바꾸지 않기. 보고는 한국어, 예상 완료 시간(한국 시간) 붙이기. 목표: 시작 후 35분 안에 쓸 수 있는 코드.
- 좌표: 바닥 z 0, 앞(카메라 쪽) +y, 캐릭터 키 약 5. +y 에서 보면 +x 가 화면 왼쪽. 카메라는 9:16 이고 주로 y 10~25 에서 -y 를 봄.

## 창 "24편 인물"
mu_cast.py + mu_hair.py + make_faces_mu.py (dr_ 방식). 표정 18종: neutral smile laugh proud worried fear shock teary cry pain grit determined scream awe smug cold calm_sad sleep.
이름 mu_<사람>_<표정>, 사람 = seo kang, 나머지 mu_extra_<표정>. 겹침 0건. 헤어는 머릿결이 살아 있게(각진 모양 금지), 정수리·관자놀이가 휑하지 않게. 4방향 확인 jpg.
- mu_seo: 서준, 17살 남자 주인공, 전교 1등(키 0.98). 새 헤어: 결이 살아 있는 꿀빛 베이지(#D9AE6A 근처) 가르마 머리, 앞머리가 양쪽으로 부드럽게 넘어가 눈썹에 닿음. 굵은 테의 둥근 남색 안경(표정이 가려지지 않게, 렌즈 면은 없음). 흰 반팔 셔츠 + 남색 바지 + 파란 넥타이(짧고 도톰), 갈색 신발.
- mu_kang: 강두, 17살 남자, 싸움 1등(키 1.06, 어깨 넓게). 새 헤어: 짧은 옆머리 + 위로 자연스럽게 넘긴 도톰한 머리, 짙은 다크초콜릿(#3A2320 근처, 끝이 검은 점처럼 보이지 않게). 코에 가로로 붙인 살구색 밴드. 셔츠 소매 걷고 단추 푼 흰 셔츠 안에 빨간 민소매 티, 남색 바지, 검은 운동화.
- mu_seo_kid, mu_kang_kid: 3년 전 14살(키 0.82, 0.88). 같은 얼굴·같은 머리. 서준은 하늘색 티셔츠, 강두는 빨간 후드 티(밴드 없음).
- mu_bully0~2: 고등학생 형 3명(검은·회색·카키 점퍼, 서로 다른 머리, 키 1.05~1.1). 무섭지 않게 거들먹거리는 정도.
- mu_resc: 구조대원(남자, 주황 구명조끼, 흰 헬멧, 남색 옷). 글씨·로고 없음.
- mu_mate0~3: 같은 반 친구 4명(같은 교복, 서로 다른 머리와 색, 남 2 여 2).
- 걷기·뛰기·바닥에 앉기 2초 점검.

## 창 "24편 세트A"
mu_kita.py(룩) + mu_installa.py + setlib mu_beach. .json(look, stage, spots)과 README 에 카메라 안전 범위.
- **mu_beach** (이야기의 중심): 무인도 해변. 평평한 모래 z=0 이 y -6..40, x -30..30. y -6 부터 -16 까지는 바닥이 z=-0.05 로 평평하고 물 면이 z=0.55 인 얕은 물(인물이 발목~정강이까지 들어가 물고기를 잡음), 그 뒤는 수평선까지 바다(굵고 부드러운 파도 48프레임 이음매 없는 반복). 화면 왼쪽(+x) x 13 너머에 휘어진 야자수 5~6그루와 풀숲, 오른쪽(-x) x -14 너머에 둥근 큰 바위들과 멀리 초록 산(이 섬의 산). 가운데 [-11..11,-5..16] 비움. 반대 방향(카메라가 -y 에서 +y 를 볼 때)에는 y 26 부터 야자수 숲과 산.
  룩: mu_beach_day(쨍한 한낮, 에메랄드 바다), mu_beach_sunset(주황 노을), mu_beach_night(남색 밤, 큰 달과 별, 인물은 또렷하게. 모닥불 소품이 놓일 자리 (0,1)), mu_beach_gale(태풍 전 회녹색 하늘, 두꺼운 구름, 빠른 파도), mu_beach_dawn(태풍 뒤 맑은 아침, 분홍·금빛).

## 창 "24편 세트B"
mu_kitb.py + mu_installb.py + setlib 3개.
- **mu_jungle**: 정글 길. 가운데 길 폭 10, y -40..24 로 길게(달리기 장면), 양옆 큰 잎·덩굴·굵은 나무, 뒤로 겹겹이 초록. 길은 완전히 평평. 룩 mu_jungle_day, mu_jungle_night(달빛, 인물 또렷하게).
- **mu_fall**: 폭포와 둥근 웅덩이. 뒤쪽 y -16 에 높이 26 폭포(굵은 물줄기, 48프레임 반복), 앞은 평평한 풀밭과 돌. 무지개 하나. 룩 mu_fall_day.
- **mu_cave**: 산 위 동굴. 안쪽에서 입구를 바라봄: 뒤(-y) y=-9 에 크고 둥근 입구(폭 16 높이 13), 그 밖으로 까마득한 아래 바다와 하늘이 보임. 바다 면은 입구 밖 z=-14, y -30..-200 (작은 뗏목 소품이 (0,-60,-13.6) 근처에 떠서 보이도록 막는 바위 없게). 동굴 안 바닥 평평 [-10..10,-7..14], 옆과 천장은 y 40 까지 이어짐. 룩 mu_cave_dusk(입구 밖 보라빛 저녁), mu_cave_storm(밖은 어두운 폭풍, 안은 또렷하게).

## 창 "24편 세트C"
mu_kitc.py + mu_installc.py + setlib 4개.
- **mu_deck**: 여객선 갑판. 나무 바닥 [-10..10,-10..30], 뒤와 옆에 흰 난간(굵게), 뒤로 바다(파도 48프레임 반복), 한쪽에 흰 선실 벽과 둥근 창, 주황 구명환(글씨 없음). 가운데 비움. 룩 mu_deck_storm(폭풍 밤바다), mu_deck_day(맑은 아침, 구조선으로 씀).
- **mu_hall**: 고등학교 복도. 한쪽에 파란 사물함 줄(문 하나는 소품이 붙을 수 있게 (3,-5.6) 앞을 비움), 큰 창문 햇살. 룩 mu_hall_day.
- **mu_alley**: 저녁 골목. 벽돌담, 가로등 하나, 뒤로 언덕 동네 집들. 가운데 [-9..9,-9..12] 비움. 룩 mu_alley_dusk(노을 회상 느낌).
- **mu_class**: 교실. 뒤에 초록 칠판(글씨 없음), 창가 햇살. 맨 앞에 붙어 있는 책상 2개와 의자 2개 (x 1.7 과 -1.7, y 1.5, 인물이 앉아 카메라 +y 를 봄, 책상은 인물 앞 y 3.2). 뒤로 책상 몇 줄. 의자 sit 자리를 .json 에 등록(hp_classroom 방식). 룩 mu_class_day.

## 창 "24편 뗏목 소품"
mu_raft.py + mu_raft_install.py (dr_props 방식, BUILDERS·SIZES 합침).
- mu_raft: 통나무 5개를 덩굴로 묶은 뗏목(길이 7, 폭 4.2, 윗면 z 0.8, 앞 +y), 돛대에 빨간 천 깃발. mu_raft_float(물결에 천천히 흔들림 48프레임 반복), mu_raft_far(멀리서 보이는 단순한 것, 같은 색), mu_raft_part1(통나무 2개), mu_raft_part2(4개, 덩굴 일부).
- mu_carve1: 통나무 판 클로즈업(폭 9 높이 6, 세워서 카메라 +y 를 봄, 나뭇결 넓고 부드럽게), 파인 글씨 한 줄 "강두를 구해 주세요". mu_carve2: 같은 판에 두 줄 "강두를 구해 주세요" / "서준이를 구해 주세요"(글씨체가 서로 다르게, 둘 다 폰트는 /tmp/fonts 안의 상업용 폰트). mu_carve2_b: 둘째 줄이 1→20 프레임에 위에서 물기가 걷히듯 드러남(깜빡임 없이).
- mu_line: 모래 위에 그은 굵은 선(x 0, y -5 에서 14, 폭 0.35, 살짝 파인 모양 z 0.03). mu_line_wash: 얕은 물결이 밀려와 선을 지우고 물러남(1→40).
- mu_fire: 모닥불(통나무 4개 + 불꽃 24프레임 이음매 없는 반복, 높이 2). mu_fire_grow(1→16 불꽃이 확 커짐). mu_firewood(불 없는 장작), mu_smoke_fail(작은 연기 한 줄 48프레임 반복).
- 손 소품(HAND 등록): mu_stick(불 피우는 막대), mu_spear(끝이 뾰족한 긴 나무 작살, 길이 5), mu_fishhand(팔뚝만 한 물고기, 꼬리를 잡음), mu_fishstick(구운 물고기 꼬치), mu_map(손으로 그린 섬 지도 종이), mu_rope(덩굴 뭉치), mu_logcarry(어깨에 멘 통나무), mu_notebook(파란 요약 노트), mu_knife_stone(뾰족한 돌).
- mu_locker: 열린 사물함 문 + 안에 파란 노트 한 권(폭 3 높이 5, 원점 바닥 가운데).
- mu_chalkline: 책상 두 개 사이에 분필로 그은 흰 선(길이 2.2, 폭 0.14, 책상 윗면용).
- proptest 미리보기 + 2초 움직임 점검, 면 겹침 0건.

## 창 "24편 섬 소품"
mu_isle.py + mu_isle_install.py.
- mu_boar: 통통하고 귀여운 멧돼지(높이 3, 갈색, 작은 엄니) 서 있기 24프레임 반복, mu_boar_run(제자리 달리기 12프레임 반복, path 로 이동시킴).
- mu_fish_swim: 물속 물고기 3마리가 맴도는 48프레임 반복(물 면 z 0.55 바로 위로 등이 보이게), mu_fish_jump(1→20 물고기가 튀어 올랐다 떨어짐), mu_splash(물보라 1→20), mu_splash_big(1→30, 배에서 떨어질 때).
- mu_wave_big: 갑판 뒤에서 솟아 덮치는 큰 파도(폭 26 높이 13, 1→36 솟아올라 앞으로 기울고 넘어짐, 굵은 흰 거품 덩어리).
- mu_rain: 비스듬한 굵은 빗줄기 70개(48프레임 이음매 없는 반복, 범위 [-20..20,-24..12,0..20]). mu_leaves: 바람에 날리는 큰 나뭇잎 14장(48프레임 반복).
- mu_ship: 흰색·주황색 구조선(길이 26, 글씨 없음, 물결에 살짝 흔들림 48프레임 반복), 바다 위 (0,-60) 쯤에 놓고 봄. mu_boat: 작은 주황 고무보트(길이 7, 인물 2명이 서 있을 수 있게).
- mu_pct_3("3%"), mu_pct_100("100%"): 떠 있는 굵은 숫자판(폭 7, 금빛 테, 짙은 남색 바탕, 글꼴 Black Han Sans). mu_tally: 모래 위에 바를 정 자로 센 표시 7묶음과 두 획(바닥용 폭 9). mu_rps_rock, mu_rps_paper, mu_rps_scissors: 가위·바위·보 손 모양 말풍선 판(폭 3.4, 흰 둥근 판에 단순한 손 그림 직접 제작).
- mu_coconut(야자 열매), mu_blanket(두 사람 어깨에 두르는 담요가 어려우면 손 소품 머그컵 mu_mug 로 대신), mu_bigleaf(바닥 잠자리용 큰 잎 더미, 폭 6).
- proptest 미리보기 + 2초 움직임 점검, 면 겹침 0건.

## 창 "24편 효과음"
make_sfx_mu.py (numpy 합성, 48k 모노, 사람 목소리 없음): mu_wave(잔잔한 파도 4초, 이음매 부드럽게), mu_gull(갈매기 느낌 1.2초), mu_bigwave(큰 파도 2.5초), mu_plunge(바다에 풍덩 1.2초), mu_splash(첨벙 0.7초), mu_step_sand(모래 발소리 2초), mu_run_leaf(정글 뛰는 소리 2초), mu_drawline(모래에 선 긋기 1.2초), mu_rub(나무 비비기 2초), mu_ignite(불 확 붙음 0.9초), mu_fire(모닥불 타닥 4초), mu_leaf(풀 헤치기 1초), mu_fall(폭포 4초), mu_boar(멧돼지 꿀꿀 0.7초, 코믹), mu_boar_run(두두두 1.6초),
mu_gale(강한 바람 4초), mu_rain(폭우 4초), mu_thunder(천둥 2.5초), mu_log(통나무 툭 0.4초), mu_tie(밧줄 조이기 0.7초), mu_rps(가위바위보 짧은 북소리 1.2초), mu_tie_ding(비김 뿅 0.4초), mu_cricket(밤 벌레 4초), mu_carve(나무 새기기 1.5초), mu_drip(동굴 물방울 3초), mu_horn(뱃고동 2.5초), mu_locker(사물함 0.6초), mu_chalk(분필 0.8초), mu_truth(진실 맑은 울림 1.5초), mu_warm(따뜻한 반짝 1.5초), mu_sting(반전 띵), mu_pop(판 뿅 0.3초), mu_whoosh, mu_count(계산기 두두둑 1초).
피크 0.4~0.65, 앞뒤 페이드, README 에 길이·용도·충격 시점 표.

## 렌더 창 규칙 (장면 번호는 신호 때 알림, 창 하나에 2개)
- 받기: `git clone --depth 1 --filter=blob:none --no-checkout -b claude/project-thread-e1njao <저장소 1>` 뒤 `git sparse-checkout set shorts24 engine_ext render_pack/22 render_pack/23 render_pack/24` 그리고 `git checkout`. 이미 받은 창은 `git fetch --depth 1 origin claude/project-thread-e1njao && git checkout -B claude/project-thread-e1njao FETCH_HEAD` (git pull 은 얕은 저장소에서 실패할 수 있음), `git log -1` 로 커밋 번호 확인.
- 미리보기: `bash shorts24/remote_job.sh "<장면 장면>" pv` / 본 렌더: `bash shorts24/remote_job.sh "<장면 장면>" main` (백그라운드로 돌리고 끝날 때까지 지켜보기).
- 로그: 미리보기 /tmp/pv24r/<장면>.log, 본 렌더 /tmp/main24/<장면>.log. 멈추면 같은 명령을 다시 돌리면 이어서 함 (RESUME=1).
- 바꾸지 말 것: 해상도 720x1280, samples 8, quality final, CHUNK=12, 24fps, crf 10. 메모리 부족이면 장면을 하나씩만 돌리기. 코드와 저장소는 고치지 않고 커밋하지 않음.
- 결과: /mnt/project-files/24편_무인도에_떨어진_라이벌_둘/work/pv/<장면>/frames/*.png, 같은 폴더의 render/seg_XX.mp4. 다른 장면 파일은 건드리지 않음.
- 끝나면 24편 영상 만들기 창에 장면 번호와 프레임 수만 알려 주기.
