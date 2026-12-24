# 23편 도우미 창 공통 규칙 (세상의 모든 문이 뒤섞인 날, 화장실 문을 열었더니 남극이었다)

- 저장소 ygygpp4508-maker/1, 브랜치 `claude/project-thread-jtjf2g` 만 받기:
  `git fetch --depth 1 --filter=blob:limit=200k origin claude/project-thread-jtjf2g`, 그 다음 `git sparse-checkout set engine_ext shorts22 shorts23 render_pack/22` 후 체크아웃 (전체 받기는 7GB 라 금지).
  대본 shorts23/story.py, 사람이 보는 대본 /mnt/project-files/23편_모든_문이_뒤섞인_날/대본.md
- Blender 환경: shorts22/remote_job.sh 앞부분과 같게 (/tmp/bvenv bpy==5.3.1, render_pack/22/eng.tgz.part* 와 patch*.tgz 를 /home/user 에 풀기, fonts.tgz 는 /tmp/fonts).
  22편 엔진 위에 dr_ 를 얹음. 엔진 확장 접두어: **dr_** (engine_ext/dr_*.py, setlib/dr_*.py). 다른 창과 파일 이름이 겹치지 않게 아래 지정한 이름만 쓸 것.
- 본보기: engine_ext/cl_cast.py, cl_hair.py, make_faces_cl.py, cl_kit.py, cl_install.py, cl_props.py, cl_props_install.py, setlib/cl_*.py, make_sfx_cl.py,
  cl_coplanar_check.py, cl_motion_check.py, flicker_check.py.
- 1순위: 모든 것은 직접 모델링/합성 또는 CC0만. 실제 게임·애니·영화·상표의 인물·이름·로고·UI·디자인을 닮지 않게. 완전 오리지널.
- 면이 겹쳐 반짝이는 곳(z-fighting) 없게: 몸 면에서 0.06, 부품끼리 같은 방향 면 0.04 이상 띄움.
  가는 선·촘촘한 격자·아주 작은 점 무늬 금지. 반투명 재질 금지(빛·물·유리는 밝은 불투명 재질). 움직이는 2초 렌더와 깜빡임 지도로 확인.
- 그림자 번짐·블러·가장자리 마감 깔끔하게. 어색한 모션 없게. 머리카락 끝이 검은 점처럼 보이지 않게.
- 표정은 원래 만화 표정 스타일(make_faces_cl 방식), 새로 바꾸지 않음.
- 결과는 /mnt/project-files/23편_모든_문이_뒤섞인_날/work/<창이름>/ (코드는 그 안 code/). 23편 스레드에 알려 주기. 이 브랜치에는 푸시하지 말 것.
- **코드가 쓸 수 있게 되면 점검이 다 끝나기 전에 먼저 알려 주기.** 이름은 그 뒤로 바꾸지 않기. 보고는 한국어, 예상 완료 시간(한국 시간) 붙이기. 목표: 시작 후 40분 안에 쓸 수 있는 코드.
- 좌표: 바닥 z 0, 앞(카메라 쪽) +y, 캐릭터 키 약 5. +y 에서 보면 +x 가 화면 왼쪽.

## 창 "23편 인물"
dr_cast.py + dr_hair.py + make_faces_dr.py (cl_ 방식). 표정 18종: neutral smile laugh proud worried fear shock teary cry pain grit determined scream awe smug cold calm_sad sleep.
이름 dr_<사람>_<표정>, 사람 = jio yuna keeper dad, 나머지 dr_extra_<표정>. --check 겹침 0건.
- 헤어: 머릿결 살아 있는 헤어(각진 모양 금지), 정수리·관자놀이가 휑하지 않게, 새 이름으로 추가. 4방향 확인 jpg.
- dr_jio: 14살 남자 주인공(키 0.88). 자다 일어난 까치집 머리(새 스타일 bed_hair: 부드럽게 휘어 여러 방향으로 뻗친 도톰한 가닥, 이마를 살짝 덮는 앞머리), 체리빛 붉은색(#B23A48 근처). 노란 단색 잠옷 상하의(흰 단추 3개, 깃), 하늘색 슬리퍼.
- dr_yuna: 14살 여자(키 0.86). 턱선에서 안으로 말린 단발 보브 + 빈 곳 없이 채운 앞머리, 라벤더색(#A58BD0 근처). 흰 긴소매 + 청 멜빵바지, 주황 운동화.
- dr_keeper: 수수께끼 문지기 아이(키 0.78). 허리 아래까지 오는 물결 긴 머리(하늘빛 #8CC8EC), 채운 앞머리. 남색 짧은 망토(금 테), 흰 로브, 가슴에 금색 열쇠구멍 배지. 신비롭고 무표정한 인상.
- dr_dad: 40대 남자(키 1.05). 짧은 검은 머리 + 짧은 턱수염. 두꺼운 빨간 방한 외투(목에 크림색 털 깃, 뒤로 넘긴 모자), 검은 바지, 방한 부츠, 장갑.
- dr_dad_home: 같은 사람, 외투 벗고 베이지 스웨터(결말).
- dr_news: 뉴스 앵커(여자, 남색 재킷, 단정한 밤색 단발, 키 0.95).
- dr_lost0~5: 길 잃은 사람 6명. 0 파란 잠옷 남자, 1 샴푸 거품 머리 + 흰 목욕 가운 여자(거품은 둥근 덩어리), 2 양복에 아랫도리만 잠옷 남자, 3 주황 앞치마 여자, 4 초록 후드 소년, 5 할머니(은회색 올림머리, 분홍 카디건).
- 걷기·뛰기·앉기 2초 점검.

## 창 "23편 세트A"
dr_kita.py(룩) + dr_installa.py + setlib 4개. 각 .json(look, stage, spots), README 에 카메라 안전 범위.
- **dr_home**: 아늑한 아파트 거실 겸 주방. 바닥 [-10..10, -8..8]. 뒤 벽 y=-7 가운데(x=0)에 문 자리(폭 4.2, 높이 7.2 의 벽 구멍: 문은 소품 창이 만든 dr_door_white 를 (0,-7,0) 에 세움, 구멍 뒤는 비우고 소품이 막음), 왼쪽(+x) 주방 조리대와 냉장고 자리 (6.6,-5.6), 오른쪽(-x) 소파·창문(아침 햇살)·화분, TV 자리 (-6.4,-5.6) 의 낮은 장. 룩 dr_home_day(아침), dr_home_eve(따뜻한 밤 조명).
- **dr_bath**: 욕실. 바닥 [-7..7, -6..6], 뒤 벽 앞 흰 둥근 욕조 (0,-2.6, 길이 6, 물이 찬 면 z 1.7 밝은 하늘색 불투명 + 거품 덩어리), 세면대·거울, 민트색 큰 타일, 오른쪽에 문 자리(소품). 욕조 안에 펭귄을 넣을 수 있게 가운데 비움. 룩 dr_bath.
- **dr_ice**: 남극. 바닥 [-34..34, -40..24] 눈밭과 푸른 얼음판, 뒤로 큰 빙산 3~4개, 왼쪽(+x) 멀리 (16,-18) 빨간 컨테이너형 기지 건물(노란 창 불빛, 글씨·국기 없음). 가운데 [-10..10,-12..14] 비움. 룩 dr_ice_day(맑고 눈부신), dr_ice_storm(푸른 밤 눈보라 하늘, 인물은 또렷하게. 눈송이는 소품이 만듦).
- **dr_desert**: 사막. 부드러운 모래 언덕, 굵은 선인장 몇 개, 둥근 바위, 멀리 천막 하나. 가운데 [-10..10,-12..14] 비움. 룩 dr_desert_day.

## 창 "23편 세트B"
dr_kitb.py(룩) + dr_installb.py + setlib 3개.
- **dr_hub** (이야기의 중심): 문만 가득한 광장. 둥근 흰 돌 광장 반지름 26, 바깥은 하늘에 떠 있는 섬처럼 끝나고 아래는 구름. 광장 둘레와 뒤쪽 허공에 색색의 문틀·문 30개쯤(크기 다양, 떠 있는 것 포함, 하나하나 단순하고 굵게, 뒤쪽 먼 문은 층층이 위로 이어짐). 가운데 [-13..13,-12..16] 는 비움. 앞줄 문 5개 자리(y=-12, x=-12,-6,0,6,12)는 비워 둠(소품 문이 들어감). 하늘 위쪽은 거대한 열쇠가 뜰 자리라 비움.
  룩: dr_hub_day(파스텔 하늘, 신비롭고 밝게), dr_hub_dusk(노을 보라빛, 긴장), dr_hub_night(깊은 남색 + 문틈에서 새는 금빛, 인물은 또렷하게).
- **dr_sea**: 파도치는 바닷가. 모래사장 y>-6, 그 뒤 바다(굵고 부드러운 파도가 천천히 움직임 48프레임 반복), 하얀 등대 하나(오른쪽 -x), 파라솔. 가운데 비움. 룩 dr_sea_day, dr_sea_sunset.
- **dr_cloud**: 구름 위. 폭신한 구름 바닥(둥근 덩어리), 뒤에 하얀 풍차 하나(날개가 천천히 돎), 멀리 무지개(굵은 띠 5색). 룩 dr_cloud_day.

## 창 "23편 문 소품"
dr_doors.py + dr_doors_install.py (kingdom_props BUILDERS·SIZES 합침, cl_props_install 방식).
- 문 규격: 문틀 바깥 폭 4.4 높이 7.6 두께 0.6, 원점 = 바닥 가운데, 앞 +y. 손잡이는 둥근 금색. 문짝은 경첩(-x 쪽)으로 앞(+y)쪽으로 열림.
- 색: white(욕실 문), blue, red, green, yellow, wood. 이름 dr_door_<색> (닫힘), dr_door_<색>_open (1→14 프레임에 부드럽게 열림, 이후 멈춤), dr_door_<색>_wide (열린 채), dr_door_<색>_shut (열린 상태에서 1→8 쾅 닫힘, 살짝 튕김 없이).
- 열린 문 안쪽에 보이는 '다른 세상' 판(문틀 안을 꽉 채우는 불투명 그림판, 문틀보다 0.1 뒤): 문 소품의 variant 로 뒤에 세계 이름을 붙임. 예 dr_door_white_open_ice. 세계: ice(하늘색 하늘 + 흰 눈밭 + 빙산), desert, sea, cloud, home(따뜻한 거실 빛), bath(민트 타일), storm(어두운 푸른 눈보라), light(하얀 금빛). 그림판은 굵고 단순한 그라데이션·도형으로 직접 그린 1024 텍스처나 낮은 입체.
  필요한 조합: 모든 색 x (open, wide, shut) x 모든 세계가 이름으로 만들어지게(함수로 생성).
- dr_door_<색>_lock: 닫힌 문에 굵은 금색 자물쇠와 가로 빗장이 1→8 에 철컥 채워짐. dr_door_<색>_locked: 채워진 채.
- dr_fridge (폭 3.4 높이 7, 옅은 노란 둥근 냉장고), dr_fridge_open_desert (1→14 열림, 안에 사막 판), dr_wardrobe, dr_wardrobe_open_sea (폭 5 높이 7.6 옷장, 양쪽으로 열림, 안에 바다 판).
- dr_key_giant: 하늘에 뜬 거대한 금빛 열쇠(길이 40, 원점 가운데, 가로로 눕지 않고 비스듬히, 천천히 도는 96프레임 반복), dr_key_appear(1→30 구름을 가르며 나타남), dr_key_turn(1→16 열쇠가 90도 돌며 철컥).
- dr_keyring(손 소품, 굵은 금색 고리 + 열쇠 5개, HAND 등록), dr_handle(손잡이 클로즈업용, 지름 3).
- proptest 미리보기 + 2초 움직임 점검, 면 겹침 0건.

## 창 "23편 펭귄 소품"
dr_props.py + dr_props_install.py.
- 펭귄(키 2.6, 통통하고 귀여운 오리지널, 남회색 등·흰 배·주황 부리와 발, 큰 눈, 목에 작은 노란 반점): dr_peng(24프레임 숨쉬기·고개 갸웃 반복), dr_peng_walk(16프레임 뒤뚱 걷기 제자리 반복, path 로 이동시킴), dr_peng_slide(배를 깔고 미끄러지는 자세, 날개 뒤로, 24프레임 가벼운 흔들림), dr_peng_flap(날개 파닥 12프레임 반복), dr_peng_point(한쪽 날개로 앞을 가리킴), dr_peng_bath(욕조에 앉은 상반신 + 머리 위 거품 모자, 24프레임 반복), dr_peng_pair(멀리 서 있는 펭귄 5마리 무리).
- dr_snow: 눈보라. 앞뒤로 퍼진 굵은 눈송이 60개쯤이 비스듬히 흐름(48프레임 이음매 없는 반복, 범위 [-20..20,-20..14,0..18], 송이 지름 0.2~0.4, 흰 발광 약하게). dr_snow_burst: 문에서 앞(+y)으로 눈이 확 쏟아짐 1→24.
- dr_sand_burst(모래가 확 1→24), dr_splash(물보라 1→24).
- dr_timer_10("00:10:00"), dr_timer_1("00:01:00"), dr_timer_3("00:00:03"): 하늘에 뜬 금빛 테의 굵은 숫자판(폭 9). dr_clock(자정을 가리키는 큰 둥근 시계, 폭 8).
- dr_tv(뉴스가 나오는 TV, 폭 4.4, 화면은 붉은 띠에 "속보" 글씨와 문 그림), dr_news_desk(앵커 책상 + 뒤 배경판 폭 16 높이 10: "모든 문이 뒤섞였다" 글씨와 문 아이콘, 글꼴 Black Han Sans).
- dr_bulb(번쩍 떠오르는 굵은 전구), dr_heart_line(지오와 문을 잇는 굵은 금빛 끈: 원점에서 -y 로 길이 12, 부드럽게 출렁 48프레임 반복), dr_phone(손 소품 휴대폰), dr_umbrella_beach(없으면 생략 가능).
- proptest 미리보기 + 2초 움직임 점검, 면 겹침 0건.

## 창 "23편 효과음"
make_sfx_dr.py (numpy 합성, 48k 모노, 사람 목소리 없음): dr_open(문 열림 0.8초), dr_open_magic(문 열림 + 맑은 반짝), dr_shut(쾅 0.6초), dr_lock(철컥 0.5초), dr_lock_run(철컥이 점점 다가오며 이어짐 2.5초), dr_key_rise(거대한 열쇠 등장, 웅장한 금속 울림 3초), dr_key_turn(거대한 철컥 1.2초),
dr_wind_ice(찬바람 3초, 앞뒤 이음매 부드럽게), dr_storm(눈보라 4초), dr_sand(모래바람 2초), dr_wave(파도 3초), dr_cloud(맑은 바람 풍경 소리 2초), dr_peng(펭귄 꽥 0.4초, 귀여운 합성음), dr_peng_step(뒤뚱 발소리 1.5초), dr_slide(얼음·돌 위 미끄러짐 1.2초), dr_step_run(달리는 발소리 2초),
dr_tick(똑딱 3초), dr_gong(자정 종 2.5초), dr_news(뉴스 시작 신호음 1초, 오리지널), dr_idea(번쩍 띵 0.6초), dr_truth(진실이 풀리는 맑은 울림 1.5초), dr_warm(따뜻한 반짝 1.5초), dr_whoosh, dr_oops(민망한 뿅), dr_bubble(욕조 거품 보글 2초), dr_sting(반전 띵).
피크 0.4~0.65, 앞뒤 페이드, README 에 길이·용도·충격 시점 표.


## 렌더 창 규칙 (장면 0~50, 창 하나에 2개)
- 받기: `git clone --depth 1 --filter=blob:none --no-checkout -b claude/project-thread-jtjf2g <저장소 1>` 뒤 `git sparse-checkout set shorts23 engine_ext render_pack/22 render_pack/23` 그리고 `git checkout`. 이미 받은 창은 `git fetch --depth 1 origin claude/project-thread-jtjf2g && git checkout -B claude/project-thread-jtjf2g FETCH_HEAD` (git pull 은 얕은 저장소에서 실패할 수 있음), `git log -1` 로 커밋 번호 확인.
- 미리보기: `bash shorts23/remote_job.sh "<장면 장면>" pv` / 본 렌더: `bash shorts23/remote_job.sh "<장면 장면>" main` (백그라운드로 돌리고 끝날 때까지 지켜보기).
- 로그: 미리보기 /tmp/pv23r/<장면>.log, 본 렌더 /tmp/main23/<장면>.log. 멈추면 같은 명령을 다시 돌리면 이어서 함 (RESUME=1).
- 바꾸지 말 것: 해상도 720x1280, samples 8, quality final, CHUNK=12, 24fps, crf 10. 메모리 부족이면 장면을 하나씩만 돌리기. 코드와 저장소는 고치지 않고 커밋하지 않음.
- 결과: /mnt/project-files/23편_모든_문이_뒤섞인_날/work/pv/<장면>/frames/*.png, 같은 폴더의 render/seg_XX.mp4. 다른 장면 파일은 건드리지 않음.
- 끝나면 23편 영상 만들기 창에 장면 번호와 프레임 수만 알려 주기.
