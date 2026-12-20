# 17편 도우미 창 공통 규칙

- 저장소 ygygpp4508-maker/1, 브랜치 `claude/project-thread-fjl20b` 받기. 대본 /mnt/project-files/17편_편의점_알바의_밤샘_추리/대본.md
- Blender 환경: shorts15/remote_job.sh 앞부분과 같게 (/tmp/bvenv bpy==5.3.1, render_pack/15/eng.tgz.part* 를 /home/user 에 풀기, fonts.tgz).
- 본보기(15편이 가장 최신): engine_ext/game_cast.py, make_faces_gm.py, gm_kit.py, gm_install.py, game_props.py, setlib/gm_*.py, make_sfx_gm.py.
  14편 space_cast.py / sp_kit.py / space_props.py / make_sfx_sp.py, 14편 flicker_check.py·coplanar_check.py 도 참고.
- 1순위: 모든 것은 직접 모델링/합성 또는 CC0만. 실제 편의점 브랜드(로고·색 조합·간판·유니폼)와 닮지 않게. 가게 이름은 가상의 "24 밤별마트".
  경찰도 실제 휘장·로고 없이 글자 "경찰"만. 차는 실제 차종을 본뜨지 않은 둥근 블록 차.
- 화면 어디에도 면이 겹쳐 반짝이는 곳(z-fighting) 없게: 몸 면에서 0.06, 부품끼리 같은 방향 면 0.04 이상 띄움.
  가는 선·촘촘한 격자·아주 작은 점 무늬 금지(카메라가 움직이면 깜빡임). 반투명 재질 쓰지 않음.
  움직이는 2초 렌더(카메라가 돌며 다가감)로 확인한 jpg/mp4 를 남김. 손·옷·소품·배경 모두 점검.
- 그림자 번짐·블러·가장자리 마감 깔끔하게. 누울 때·넘어질 때 바닥에 생기는 이상한 효과 없음.
- 헤어는 각진 블록 말고 머릿결이 살아 있는 wz_hair 메시. 표정은 14·15편과 같은 스타일(make_faces_gm/make_faces_sp 방식), 새로 바꾸지 않음.
  주인공 도하 헤어는 mop_kid + 잿빛 블루(#7C8A9E 근처): 10~16편 주인공(messy_kid 갈색, wavy_short 흑갈색, shaggy 검정, side_part 갈색, shaggy_eye 검정, curly_short 꿀빛 금발, braid_side 구릿빛)과 다름.
- 결과는 /mnt/project-files/17편_편의점_알바의_밤샘_추리/work/<창이름>/ 에 두고(코드는 work/<창이름>/code), 17편 스레드에 알려 주기. 이 브랜치에 푸시하지 말 것.
- 모든 보고에 예상 완료 시간(한국 시간)을 붙이기. 목표: 시작 후 1시간 안.

## 창 "17편 인물"
engine_ext/cv_cast.py + make_faces_cv.py (game_cast.py 방식, 머릿결 헤어, 15편 스타일 표정 cv_<사람>_<표정>: neutral smile laugh
proud worried fear shock teary cry pain grit determined scream awe smug cold calm_sad sleep whisper(쉿) , --check 겹침 0건).
- cv_doha: 19살 야간 알바생(주인공, 남). 헤어 mop_kid 잿빛 블루. 회색 맨투맨 + 연두색 편의점 조끼(가슴에 흰 이름표, 글자 "도하"), 검정 바지, 흰 운동화.
- cv_serin: 16살 여학생. 헤어 bob_bangs 짙은 밤색 + 노란 니트 비니(머리카락과 0.04 이상 띄우거나 비니 안으로 묻음, 반짝임 없게).
  남색 교복 치마·재킷 위에 크고 흰 롱패딩, 커다란 남색 책가방(등).
- cv_mask: 검은 마스크 남자(30대). 검은 롱패딩, 검은 야구모자 푹 눌러씀, 얼굴 아래 검은 마스크(눈만 보임, 표정은 눈썹·눈만), 검은 장갑.
- cv_taxi: 택시 기사 아저씨(50대, 통통, 하늘색 셔츠 + 조끼, 모자), cv_rider: 배달 기사(헬멧 쓴 채, 형광 주황 조끼),
  cv_uni0 / cv_uni1: 대학생 둘(후드티, 크로스백), cv_grandpa: 강아지 산책 할아버지(체크 모자, 갈색 점퍼, 손에 목줄 손잡이),
  cv_cop0 / cv_cop1: 경찰(남색 근무복 + 형광 연두 조끼, 등과 가슴에 글자 "경찰", 모자), cv_mom: 세린 엄마(베이지 코트, low_pony).
- 표정 이름: 주연 cv_doha_ cv_serin_ cv_mask_, 나머지 cv_extra_<표정>, 경찰 cv_cop_<표정>, 엄마 cv_mom_<표정>.
- 소품 들기 손 자리 확인: barcode_scanner, cup_ramen, receipt, hot_pack, phone.

## 창 "17편 세트"
engine_ext/cv_kit.py (cv_ 룩: cv_store 형광등 밝은 새벽 실내(창밖은 어두운 남색 비 오는 밤), cv_store_dim(비상벨 뒤 긴장, 조금 어둡게),
cv_cold 냉장 창고 하얀 푸른 빛, cv_rain 비 오는 밤 골목(젖은 바닥 반사, 네온), cv_police(빨강·파랑 번갈아 비치는 빛, 깜빡임 아닌 부드러운 교차),
cv_clear 비 갠 다음 날 밤) + setlib:
- cv_store: 작은 편의점 내부. 진열대 2줄, 뒤 벽 음료 냉장 진열장, 계산대(포스기, CCTV 모니터, 계산대 밑 비상벨 자리), 앞 유리벽 + 유리문 + 창가 바 테이블, 온수기, 천장 CCTV 카메라.
- cv_cooler: 음료 진열장 뒤쪽의 좁은 냉장 창고. 진열장 뒷면(음료병 뒷모습), 쌓인 음료 상자, 철제 선반, 하얀 입김 느낌의 차가운 조명. 세린이 숨는 상자 뒤 자리.
- cv_street: 비 오는 새벽 골목 모퉁이. 빛나는 편의점 외관(간판 "24 밤별마트" Black Han Sans), 유리 너머로 보이는 가게 안, 젖은 아스팔트(물웅덩이),
  가로등, 주차된 차 2대(한 대는 옆 유리 깨짐 → 소품 car_broken), 전봇대. 빗줄기는 3D로 만들지 않음(가는 선 깜빡임). 비는 젖은 바닥·물웅덩이·간판 반사로 표현.
- .json(look, stage, spots) 과 settest 스틸 6장·2초 움직임 점검.
## 세트 배치 약속 (연출이 이 좌표를 씀, x 오른쪽 +, y 카메라 쪽 +, 바닥 z=0, 캐릭터 키 약 5)
- cv_store: 바닥 [-13..13, -12..14]. 뒤 벽 y=-12 에 음료 냉장 진열장(x -6..8), 그 오른쪽 끝 냉장 창고 문 (10.5, -11.6) 폭 2.6 (문짝은 열림 각도 바꿀 수 있게 소품 store_cooler_door 로 따로).
  계산대: 왼쪽, 가운데 (-9, -2), y 방향으로 길이 7, 윗면 높이 2.4. 알바 자리 (-11, -2) +x 를 봄. 손님 자리 (-6.6, -2). 계산대 위 포스기 (-9, -4.2), CCTV 모니터 (-9.6, 0.6) 화면이 +x 쪽(손님과 카메라 쪽 둘 다 보이게 비스듬히).
  계산대 밑 비상벨 (-8.2, -1.2, 1.6) (작은 빨간 버튼, 클로즈업용).
  진열대 2줄: x=-2 와 x=3, y -8..3, 높이 4.2. 앞쪽(+x) 유리벽 x=12.8, 유리문 (12.8, 7) 폭 3. 창가 바 테이블 x=11, y -7..3, 윗면 2.6, 의자 3개. 온수기 (11.6, 5) 위 2.6.
  천장 CCTV 카메라 (-12, 12, 8.4) (+x, -y 를 내려다봄). 유리벽 밖(x>13) 은 어두운 비 오는 길 + 길 건너 건물 불빛 (평면 배경 아닌 입체).
- cv_cooler: 바닥 [-6..6, -6..8], 왼쪽 벽 x=-6 진열장 뒷면, 상자 더미 (3, -3) 높이 3.5, 세린 숨는 자리 (2.2, -5) (상자 뒤), 입구 문 (0, 8).
- cv_street: 편의점 앞면 y=-8 (가게가 뒤쪽), 유리 앞면 x -8..8, 문 (4, -8). 보도 y -8..-3, 차도 y -3..9. 가로등 (-9, -4). 주차 차 (-5, 1) (8, 1). 마스크 남자가 서서 들여다보는 자리 (-2, -5).
  경찰차 들어오는 길 x 방향 차도 y=4.

## 창 "17편 소품"
engine_ext/cv_props.py (BUILDERS·SIZES, game_props.py 방식):
cup_ramen(뚜껑 반쯤 덮인 컵라면, 김은 반투명 말고 불투명 부드러운 흰 덩어리 2~3개가 천천히 오르게), cup_ramen_closed, chopsticks_wrapped(종이 포장 나무젓가락),
receipt(영수증: "24 밤별마트 / 02:51 / 컵라면 1 / 핫팩 3 / 합계" 큰 글씨), receipt_hl(같은 영수증, "핫팩 3" 줄에 노란 형광펜), receipt_hand(손),
hot_pack(손, 흰 비닐 사각 + 주황 글씨 "핫팩"), hot_pack_stack, barcode_scanner(손), phone(손), pos_register, cctv_monitor(화면 4분할 틀, 화면 면은 따로 이름 붙여
연출에서 이미지로 덮을 수 있게), cctv_cam, emergency_button(빨간 버튼 + 노란 테두리), hot_water_dispenser, drink_box, drink_box_stack,
store_cooler_door(냉장 창고 문, 열림 각도), door_bell(문 위 작은 종), car(둥근 블록 승용차), car_broken(옆 유리 깨진 같은 차, 깨진 조각은 작게 말고 큰 조각 몇 개),
police_car(하얀·남색, 지붕 경광등, 글자 "경찰"), police_light_on(경광등 빨강·파랑 켜짐 상태), dog_small(갈색 작은 강아지, 할아버지 옆), leash,
timer_3min(떠 있는 둥근 3분 타이머 UI, 바늘 각도), counter_7_6(떠 있는 숫자판 "IN 7 / OUT 6"), umbrella_yellow(손, 접힘), proptest 미리보기 + 2초 움직임 점검.

## 창 "17편 효과음"
engine_ext/make_sfx_cv.py (numpy 합성, 48k): cv_door_chime(편의점 문 열림 딩동), cv_beep_scan(바코드 삑), cv_register(포스 결제음),
cv_rain_tap(유리창 빗방울 톡톡, 짧게 반복용 2초), cv_kettle_pour(온수 붓는 소리), cv_cctv_rewind(되감기 지직), cv_tick(째깍 1회),
cv_fridge_hum_short(냉장고 웅 1.5초), cv_door_creak(냉장 창고 문 끼익), cv_heartbeat(쿵쿵 2회), cv_silent_alarm(작은 딸깍 + 낮은 펄스),
cv_siren_far(멀리서 다가오는 사이렌 4초, 저작권 없는 합성), cv_glass_tap(유리 두드림), cv_highlight(형광펜 쓱), cv_reveal_sting(추리 결론 띵),
cv_footstep_tile(타일 발소리 1회). README 에 길이·용도 표.
