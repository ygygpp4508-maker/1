> 변경(코르소 결정): 괴물은 이야기에서 뺌. hp_basement, fail_beast 계열, crumpled_paper, claw_slash, fear_wisp 는 안 씀.
> 추가 소품: exam_desk_paper, bar_melt, bar_shard_fade, exam_clock. 추가 룩: hp_class_eve.

# 20편 도우미 창 공통 규칙 (성적이 체력(HP)으로 보이는 학교, 꼴찌가 사실 불사신이었다)

- 저장소 ygygpp4508-maker/1, 브랜치 `claude/project-thread-cdb5sg` 받기. 대본 shorts20/story.py, 사람이 보는 대본 /mnt/project-files/20편_성적이_체력인_학교/대본.md
- Blender 환경: shorts19/remote_job.sh 앞부분과 같게 (/tmp/bvenv bpy==5.3.1, render_pack/19/eng.tgz.part* 를 /home/user 에 풀기, fonts.tgz 는 /tmp/fonts).
  19편 엔진(tw_ 포함) 위에 hp_ 를 얹음. 엔진 확장 접두어: **hp_** (engine_ext/hp_*.py, setlib/hp_*.py)
- 본보기(19편이 가장 최신): engine_ext/tw_cast.py, tw_hair.py, make_faces_tw.py, tw_kit.py, tw_install.py, tw_props.py, tw_props_install.py, setlib/tw_*.py,
  make_sfx_tw.py, tw_coplanar_check.py, tw_motion_check.py, flicker_check.py. (각 창 코드는 /mnt/project-files/19편_999번_죽은_소년/work/19편 */code 와 브랜치 claude/project-thread-402ic5(인물)·ql76zp(세트)·26z06c(소품)·wp32eg(효과음) 에도 있음)
- 1순위: 모든 것은 직접 모델링/합성 또는 CC0만. 실제 게임·애니·웹툰(로블록스 공식 에셋, 포켓몬, 원피스 등)의 인물·이름·로고·UI·교복 디자인을 닮지 않게. 완전 오리지널 학교.
- 화면 어디에도 면이 겹쳐 반짝이는 곳(z-fighting) 없게: 몸 면에서 0.06, 부품끼리 같은 방향 면 0.04 이상 띄움.
  가는 선·촘촘한 격자·아주 작은 점 무늬 금지(카메라가 움직이면 깜빡임). 반투명 재질 쓰지 않음(빛·막대·유리 조각은 밝은 발광 불투명 재질).
  움직이는 2초 렌더(카메라가 돌며 다가감)로 확인한 jpg/mp4 와 깜빡임 지도를 남김. 손·옷·소품·배경 모두 점검.
- 그림자 번짐·블러·가장자리 마감 깔끔하게. 쓰러지거나 엎드리거나 누울 때 바닥에 생기는 이상한 효과(구멍, 조각) 없음. 어색한 모션 없게.
- 표정은 14~19편과 같은 원래 만화 표정 스타일(make_faces_tw 방식), 새로 바꾸지 않음.
- 결과는 /mnt/project-files/20편_성적이_체력인_학교/work/<창이름>/ 에 두고(코드는 work/<창이름>/code), 20편 스레드에 알려 주기. 이 브랜치에 푸시하지 말 것(자기 브랜치는 괜찮음).
- 모든 보고에 예상 완료 시간(한국 시간)을 붙이기. 목표: 시작 후 1시간 안.

## 창 "20편 인물"
engine_ext/hp_cast.py + hp_hair.py(필요하면) + make_faces_hp.py (tw_cast.py 방식, tw_hair 머릿결 헤어, 원래 만화 표정 hp_<사람>_<표정>: neutral smile laugh
proud worried fear shock teary cry pain grit determined scream awe smug cold calm_sad sleep, --check 겹침 0건).

### 헤어 (코르소 규칙)
- 머릿결 살아 있는 현실감 있는 헤어(각진 모양 금지). 기준 품질: 15편 남자 주인공 curly_short, 19편 여자 v2(long_front_v2 등: 몸 앞으로 내린 다발 + 빈 곳 없이 채운 앞머리·가르마·관자놀이). 코르소가 19편 여자 헤어는 OK 했음.
- 여자 헤어는 앞머리·정수리 앞·관자놀이가 휑하지 않게 꼭 채움.
- 주인공 다온 헤어(새 스타일 이름 space_buns 등): 머리 양쪽 위에 동그랗게 말아 올린 쪽머리 두 개(만두머리, 둥근 덩어리 안에 감긴 머릿결 가닥이 보이게)
  + 이마를 채운 앞머리 + 얼굴 양옆으로 내린 가는 옆머리 다발(어깨 앞까지). 색은 산호빛 다홍(#C8503C 근처).
  10~19편 주인공(messy_kid 갈색, wavy_short 흑갈색, shaggy 검정, side_part 갈색, shaggy_eye 검정, curly_short 꿀빛 금발, braid_side 구릿빛,
  mop_kid 잿빛 블루, half_up 이끼 초록 먹빛, straight_fringe 은빛)과 다름.
- 예전 스타일은 건드리지 않고 새 이름으로 추가(앞편 다시 렌더할 때 바뀌면 안 됨). 앞·옆·3/4·뒤 4방향 헤어_확인.jpg 남기기.

### 인물
- hp_daon: 15살 여자 주인공(키 0.88). 남색 블레이저 교복(오리지널: 금색 단추 2개, 가슴에 별 모양 배지 아님→ 둥근 방패 모양 학교 배지), 노란 리본 넥타이, 남색 체크 아닌 단색 회남색 주름 치마(무늬 금지),
  흰 무릎 양말, 갈색 로퍼, 한쪽 무릎에 반창고. 밝고 씩씩한 인상.
- hp_eun: 15살 남자 전교 1등(키 0.92). 단정한 옆 가르마(새 스타일 또는 기존 side_part 를 더 단정하게) 흑청색(#1E2A3A), 흰 셔츠 + 남색 블레이저 + 가슴에 빛나는 금색 1등 배지, 남색 바지, 검정 구두.
- hp_sori: 15살 여자 다온 짝꿍(키 0.86). 몸 앞으로 내린 긴 웨이브 밤색 머리 + 채운 앞머리, 베이지 카디건 교복 + 치마.
- hp_teacher: 40대 남자 담임(키 1.05). 짧은 회색 섞인 흑발, 갈색 조끼 + 셔츠 + 넥타이, 안경 없음(겹침 위험).
- hp_class0 ~ hp_class5: 반 친구 6명(남녀 섞음, 같은 교복, 헤어·머리색 다양: 19편 v2 여자 헤어들, curly_crop, wavy_sweep 등).
- 쓰러짐/엎드림(책상)/무릎 꿇기 자세에서 바닥 효과 없게(눕기 점검 2초 렌더 포함).
- 표정 이름: 주연 hp_daon_ hp_eun_ hp_sori_ hp_teacher_, 나머지 hp_extra_<표정>.
- 손 소품 자리 확인: test_paper(시험지), pencil.

## 창 "20편 세트"
engine_ext/hp_kit.py (hp_ 룩: hp_class 오전 햇살 교실, hp_class_noon 쪽지 시험 낮, hp_basement 어두운 지하(빨간 빛), hp_hall 강당 시험장 낮, hp_hall_dark 괴물 등장 붉은 어둠,
hp_hall_bright 반격 후 밝아진 강당(금빛), hp_field 노을 운동장) + setlib:
- hp_classroom: 교실. 앞에 큰 초록 칠판(글씨 자리), 교탁, 책상·의자 5줄 x 4(학생 자리), 왼쪽 큰 창(햇살 들어옴, 창틀 굵게), 뒤 게시판, 천장 굵은 조명 판.
- hp_basement: 학교 지하 창고 계단. 내려가는 돌계단, 쌓인 시험지 상자들, 철문(문짝 열림 키), 바닥에서 괴물이 일어날 빈 자리.
- hp_hall: 강당 시험장. 넓은 나무 바닥, 시험 책상 줄(4 x 6), 앞쪽 무대(계단 2개, 커튼은 굵은 주름 불투명), 높은 창, 천장 조명.
- hp_field: 노을 운동장. 흙 트랙(넓은 띠, 가는 선 금지), 학교 건물(3층, 창 굵게), 나무 몇 그루, 철봉, 하늘 노을.
- .json(look, stage, spots) 과 settest 스틸·2초 움직임 점검.
## 세트 배치 약속 (연출이 이 좌표를 씀, x 오른쪽 +, y 카메라 쪽 +, 바닥 z=0, 캐릭터 키 약 5)
- hp_classroom: 바닥 [-12..12, -12..12]. 칠판 벽 y=-12 (칠판 중심 (0,-11.9) 폭 12 높이 4, 아래 끝 z=3). 교탁 (0, -9). 창 벽 x=-12.
  책상 열 x = -6, -2, 2, 6 / 행 y = -5, -1, 3, 7 (책상 윗면 z=2.3, 의자는 책상 +y 쪽 1.4). 다온 자리 (2, 3) 의자 (2, 4.4), 소리 자리 (-2, 3), 은결 자리 (-2, -5).
- hp_basement: 바닥 [-8..8, -14..8]. 계단은 +y 쪽 위에서 (0, 8) 로 내려옴. 괴물 일어나는 자리 (0, -6). 철문 (0, -14) 폭 5.
- hp_hall: 바닥 [-20..20, -24..16]. 무대 앞 끝 y=-14, 무대 높이 2, 무대 [-14..14, -24..-14]. 시험 책상 열 x = -9, -3, 3, 9 / 행 y = -8, -3, 2, 7, 12 (윗면 2.3).
  괴물 서는 자리 (0, -10) (키 약 16, +y 를 봄, 무대 앞). 다온이 막아서는 자리 (0, -2), 은결 무릎 자리 (0, 1.5).
- hp_field: 바닥 [-30..30, -30..20]. 학교 건물 앞면 y=-26. 다온·은결·소리 서는 자리 (-2, 4) (0, 4) (2, 4).

## 창 "20편 소품"
engine_ext/hp_props.py (BUILDERS·SIZES, tw_props.py 방식):
- 머리 위 체력 막대(이번 편 핵심, 거의 모든 장면): hp_bar(둥근 모서리 판, 테두리 굵게, 채움 비율 바꿀 수 있게 register_hp(name, ratio, "숫자")), 색은 비율 따라 초록→노랑→빨강,
  막대 위 굵은 숫자 글씨("HP 9999", "HP 0", "HP 30", "HP 10"). 다온용 hp_bar_0(빈 막대 "HP 0"), hp_bar_inf(금빛 가득 "HP ∞", 빛남), 막대 깨짐 hp_bar_shatter(유리 조각처럼 튀는 키프레임, 조각은 불투명 발광).
- 데미지 숫자: dmg_pop(빨간 굵은 "-10" 등 글씨가 튀어 올랐다 사라지는 키프레임, register_dmg("-9999")), 
- 학교: test_paper(시험지, 손에 드는 크기), test_paper_zero(빨간 0점 동그라미 시험지), pencil, desk_set(책상+의자, 세트와 같은 크기), chalk_text 칠판 글씨 판("쪽지 시험", "기말고사"),
  test_stack(쌓인 시험지 더미), gold_badge(은결 1등 배지).
- 낙제 괴물 fail_beast: 키 약 16, 구겨진 시험지 덩어리 몸(큰 각진 종이 판들이 겹쳐진 덩어리, 면 겹침 없게 띄움), 빨간 펜 모양 긴 손톱 다섯 개씩 양손, 빨간 동그라미 눈 두 개, 입처럼 벌어지는 틈,
  빈 물체 beast_arm_L/R·beast_head 로 팔과 고개 움직임. 변형 fail_beast_swipe(손톱 휘두름 키프레임), fail_beast_rise(지하 바닥에서 솟아오름), fail_beast_shrink(쪼그라듦 키프레임), crumpled_paper(마지막 구겨진 종이 한 장, 지름 0.6).
- 빛: fear_wisp(아이들 몸에서 괴물로 빨려 가는 어두운 빛 줄기 덩어리, 불투명 발광), claw_slash(손톱 궤적 빨간 굵은 빛 띠, 키프레임).
- proptest 미리보기 + 2초 움직임 점검.

## 창 "20편 효과음"
engine_ext/make_sfx_hp.py (numpy 합성, 48k): hp_hit(체력 깎이는 게임식 피격음), hp_drop(막대 쭉 줄어드는 하강음), hp_zero(0이 됐을 때 쿵), hp_tick(시험 시계 째깍 3초 반복용),
hp_bell(학교 종 땡땡, 오리지널 멜로디), hp_paper(종이 펄럭/넘김), hp_pencil(연필 사각), hp_beast_rise(괴물 깨어남 우르릉 3초), hp_beast_roar(괴물 포효, 사람 목소리 아님, 합성 저음),
hp_claw(손톱 휘두름 쉭), hp_slash_hit(손톱 맞음 쾅), hp_nodamage(데미지 무효 띵 하는 맑은 반사음), hp_glass(막대 유리처럼 깨짐), hp_shrink(쪼그라드는 소리 2초),
hp_crumple(종이 구겨짐), hp_paper_drop(종이 툭), hp_infinity(무한대 반짝 상승 화음), hp_sting(반전 띵), hp_chalk(분필 탁탁), hp_crowd_gasp 대신 hp_whoosh(장면 전환 휙).
사람 목소리 녹음 없음. README 에 길이·용도 표.
