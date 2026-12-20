# 18편 도우미 창 공통 규칙 (사형수 100명이 풀섬에 보내졌다)

- 저장소 ygygpp4508-maker/1, 브랜치 `claude/project-thread-cbydey` 받기. 대본 shorts18/story.py, 사람이 보는 대본 /mnt/project-files/18편_사형수_100명이_풀섬에_보내졌다/대본.md
- Blender 환경: shorts17/remote_job.sh 앞부분과 같게 (/tmp/bvenv bpy==5.3.1, render_pack/17/eng.tgz.part* 를 /home/user 에 풀기). 17편 엔진(cv_ 포함) 위에 gr_ 를 얹음.
- 본보기(17편이 가장 최신): engine_ext/cv_cast.py, make_faces_cv.py, cv_kit.py, cv_install.py, cv_props.py, cv_props_install.py, setlib/cv_*.py, make_sfx_cv.py,
  cv_coplanar_check.py, cv_motion_check.py, flicker_check.py, cv_settest.py, cv_proptest.py.
- 1순위: 모든 것은 직접 모델링/합성 또는 CC0만. 특정 작품(지옥락 등)의 인물·이름·문양·디자인을 닮지 않게. 완전 오리지널 동양풍(가상 왕국) 판타지.
  실제 국가 휘장, 실존 궁궐 건물 그대로 베끼기 금지.
- 화면 어디에도 면이 겹쳐 반짝이는 곳(z-fighting) 없게: 몸 면에서 0.06, 부품끼리 같은 방향 면 0.04 이상 띄움.
  가는 선·촘촘한 격자·아주 작은 점 무늬 금지(카메라가 움직이면 깜빡임). 반투명 재질 쓰지 않음.
  **풀은 가는 풀잎 수천 장 금지** (깜빡임). 굵고 둥근 풀 덩어리(덤불, 큰 잎 다발)와 바닥 텍스처의 부드러운 결로 표현.
  움직이는 2초 렌더(카메라가 돌며 다가감)로 확인한 jpg/mp4 를 남김. 손·옷·소품·배경 모두 점검.
- 그림자 번짐·블러·가장자리 마감 깔끔하게. 앉거나 넘어질 때 바닥에 생기는 이상한 효과 없음.
- 헤어는 각진 블록 말고 머릿결이 살아 있는 wz_hair 메시. 표정은 14~17편과 같은 원래 만화 표정 스타일(make_faces_cv 방식), 새로 바꾸지 않음.
  주인공 류 헤어: half_up + 짙은 이끼 초록 먹빛(#2E4A3A 근처). 10~17편 주인공(messy_kid 갈색, wavy_short 흑갈색, shaggy 검정, side_part 갈색,
  shaggy_eye 검정, curly_short 꿀빛 금발, braid_side 구릿빛, mop_kid 잿빛 블루)과 다름.
- 결과는 /mnt/project-files/18편_사형수_100명이_풀섬에_보내졌다/work/<창이름>/ 에 두고(코드는 work/<창이름>/code), 18편 스레드에 알려 주기. 이 브랜치에 푸시하지 말 것.
- 모든 보고에 예상 완료 시간(한국 시간)을 붙이기. 목표: 시작 후 1시간 안.

## 창 "18편 인물"
engine_ext/gr_cast.py + make_faces_gr.py (cv_cast.py 방식, 머릿결 헤어, 원래 만화 표정 gr_<사람>_<표정>: neutral smile laugh
proud worried fear shock teary cry pain grit determined scream awe smug cold calm_sad sleep, --check 겹침 0건).
- gr_ryu: 20대 초 남자 주인공, 누명 쓴 궁궐 정원사. 헤어 half_up 이끼 초록 먹빛. 흰 무명 죄수복(여밈 저고리 + 바지, 허리에 굵은 새끼줄 띠),
  가슴에 나무 죄수 패(글자 "류"), 맨발에 짚신 느낌 신, 손목에 끊어진 나무 수갑 조각 없음(깔끔하게).
- gr_jin: 덩치 큰 사형수(30대, 키 1.15배, 어깨 넓게). 헤어 buzz 검정. 소매 없는 회색 죄수복, 굵은 팔, 허리 새끼줄, 가슴 나무 패 "진".
- gr_soha: 20대 여자 칼잡이 사형수. 헤어 high_pony 짙은 와인빛(#5A1A26 근처). 검은 죄수복(끈으로 소매 묶음), 허리에 칼집 찬 곧은 칼, 나무 패 "소하".
- gr_officer: 감독관(40대 남자). 검은 관복 + 붉은 띠, 챙 넓은 검은 관모(오리지널 모양, 실제 갓 그대로 말고 둥근 챙), 가는 콧수염은 면 겹침 없게.
- gr_pris0 ~ gr_pris5: 다른 사형수 6명(흰·회색·갈색 죄수복, 헤어 다양, 남녀 섞음, 나무 패).
- gr_grassman: 풀에 덮인 사람(몸 전체를 굵은 초록 풀 덩어리가 감쌈, 얼굴 일부만 보임, 웅크린 자세 변형 gr_grassman_crouch 포함).
  gr_jin_grass: 진이 풀에 반쯤 덮인 상태(같은 몸, 발목~가슴 풀 덩어리). gr_jin_ankle: 발목만 풀이 감긴 상태.
- 표정 이름: 주연 gr_ryu_ gr_jin_ gr_soha_, 감독관 gr_officer_, 나머지 gr_extra_<표정>.
- 소품 들기 손 자리 확인: seed_glow(천년 씨앗), sword(소하), prisoner_tag, rope.

## 창 "18편 세트"
engine_ext/gr_kit.py (gr_ 룩: gr_court 흐린 낮 처형장, gr_fog 안개 바다, gr_meadow 눈부신 초록 낮(밝은 햇살 + 엷은 안개), gr_night 달빛 푸른 밤,
gr_eerie 섬 한가운데 어스름 초록빛, gr_heart 거대 나무 아래 씨앗 금빛, gr_wither 풀이 누렇게 시든 저녁빛, gr_dawn 마지막 새벽 해돋이) + setlib:
- gr_court: 가상 왕국 처형장 앞 나루터. 돌바닥 마당, 붉은 기둥 문(오리지널), 나무 단상, 감독관 자리, 사형수 줄 서는 자리, 바다 쪽 나무 배(돛 하나).
- gr_island: 풀섬 초원. 완만한 언덕, 굵고 둥근 풀 덩어리(가슴 높이 덤불과 발목 높이 풀), 바닥 초록 텍스처, 군데군데 회색 큰 바위(올라설 수 있는 평평한 바위 하나: rock_top),
  멀리 안개 너머 거대한 나무 실루엣. 같은 세트를 룩만 바꿔 낮/밤/시듦 장면에 씀.
- gr_grave: 섬 한가운데로 가는 길. 사람이 웅크린 모양의 풀무덤 수십 개, 사이사이 녹슨 나무 죄수 팻말(글자 판은 소품 창), 어스름 초록빛.
- gr_heart: 섬의 심장. 거대한 고목(뿌리가 크게 드러남), 뿌리 사이 씨앗 자리, 주변 풀 짐승이 설 넓은 터, 뒤로 언덕.
- gr_shore: 섬 해안. 모래·자갈 해변, 바위, 바다, 감독관의 배(gr_court 의 배와 같은 디자인), 새벽 하늘.
- .json(look, stage, spots) 과 settest 스틸 6장·2초 움직임 점검.
## 세트 배치 약속 (연출이 이 좌표를 씀, x 오른쪽 +, y 카메라 쪽 +, 바닥 z=0, 캐릭터 키 약 5)
- gr_court: 바닥 [-14..14, -12..14]. 단상 (0, -8) 윗면 1.5, 감독관 서는 자리 (0, -8, 1.5). 사형수 줄 y=2, x -8..8. 나루 끝 (10, 10), 배 (14, 12) 뱃머리 -x.
- gr_island: 바닥 [-20..20, -30..14]. 시작 해안 쪽 y=12. 진이 주저앉는 자리 (-2, 2). 평평한 바위 rock_top 가운데 (6, -6) 윗면 높이 2.2, 지름 7.
  거대한 나무 실루엣 (0, -120) 쪽 멀리. 큰 덤불 줄 x=±12.
- gr_grave: 바닥 [-12..12, -30..12], 길 x -3..3 이 -y 로 뻗음. 풀무덤 길 양옆, 팻말 자리 (-4.5, -4) (4.5, -10) (-4.5, -16).
- gr_heart: 바닥 [-20..20, -24..14]. 고목 줄기 중심 (0, -14) 지름 8, 뿌리 사이 씨앗 자리 (0, -9.5, 0.8). 짐승 서는 자리 (0, -3) (짐승 키 약 14, 앞쪽 +y 를 봄).
  사형수 들어오는 자리 (0, 10). 바람 방향 표시: 연출에서 x+ 쪽에서 불어옴.
- gr_shore: 바닥 [-16..16, -14..14], 물가 y=8, 배 (6, 14) 뱃머리 -x, 감독관이 서는 배 위 자리 (6, 13, 2.2). 씨앗 박는 바위 틈 (-6, -2, 1.2).

## 창 "18편 소품"
engine_ext/gr_props.py (BUILDERS·SIZES, cv_props.py 방식):
seed_glow(손, 주먹 크기 금빛 씨앗, 빛나는 느낌은 밝은 발광 재질로, 반투명 금지), seed_glow_big(바닥에 놓인 같은 씨앗, 지름 0.8),
prisoner_tag(나무 패, 글자 바꿀 수 있게), sign_rusty(녹슨 나무 팻말 "죄수 제○○호 / 50년 전 날짜" 큰 글씨, 기울어짐 변형 3개),
grass_tuft(굵은 풀 덩어리 S/M/L), grass_wrap_ankle(발목 감는 풀, 다리 자리), grass_mound(사람이 웅크린 모양 풀무덤 3변형), grass_wither(누렇게 시든 같은 덩어리),
beast_grass(풀로 된 거대한 짐승: 사슴+늑대 섞인 오리지널 네 발 짐승, 키 약 14, 풀 덩어리 몸, 나무 뿔, 빛나는 초록 눈, 입 벌림 변형 beast_grass_roar, 시든 변형 beast_wither),
seed_wind(짐승이 뿜는 풀씨 바람: 불투명 작은 초록 덩어리 무리가 흘러가는 키프레임, 가는 입자 금지),
boat(나무 배, 돛 하나, 오리지널), sword(소하 곧은 칼, 손), scabbard(허리), rope_belt, scroll_decree(감독관 손 두루마리),
wind_arrow(떠 있는 바람 방향 UI 화살표, 반투명 금지), counter_100(떠 있는 숫자판 "100 → 30" 변형 counter_100, counter_30),
plum_tree_dead(궁궐 매화나무 죽은 모습, 회상 1장면), proptest 미리보기 + 2초 움직임 점검.

## 창 "18편 효과음"
engine_ext/make_sfx_gr.py (numpy 합성, 48k): gr_wave(파도 철썩 3초, 반복용), gr_wind(초원 바람 3초 반복용), gr_grass_creep(풀이 스르륵 감기는 소리),
gr_grass_snap(풀 끊어짐), gr_footstep_grass(풀 밟는 발소리 1회), gr_gong(처형장 징 1회), gr_chain(쇠사슬 철컥), gr_heartbeat(쿵쿵 2회),
gr_beast_roar(거대한 짐승 낮은 울음, 합성), gr_seed_burst(풀씨 바람 휘익), gr_sword_draw(칼 뽑는 소리), gr_seed_glow(씨앗 뽑을 때 맑은 울림),
gr_wither(풀이 마르며 바스락 2초), gr_cough(기침, 합성 숨소리 계열로 사람 목소리 녹음 없이), gr_sting(반전 띵), gr_boat_creak(배 삐걱).
README 에 길이·용도 표.
