# 22편 도우미 창 공통 규칙 (모두가 비웃은 내 스킬은 '청소', 그런데 보스가 얼룩이었다)

- 저장소 ygygpp4508-maker/1, 브랜치 `claude/project-thread-yzown9` 만 받기 (git fetch origin claude/project-thread-yzown9. 전체 fetch 는 7GB 라 하지 말 것).
  대본 shorts22/story.py, 사람이 보는 대본 /mnt/project-files/22편_청소_스킬_헌터/대본.md
- Blender 환경: shorts20/remote_job.sh 앞부분과 같게 (/tmp/bvenv bpy==5.3.1, render_pack/20/eng.tgz.part* 를 /home/user 에 풀기, fonts.tgz 는 /tmp/fonts).
  20편 엔진(hp_, tw_ 포함) 위에 cl_ 를 얹음. 엔진 확장 접두어: **cl_** (engine_ext/cl_*.py, setlib/cl_*.py)
- 본보기: engine_ext/hp_cast.py, hp_hair.py, tw_hair.py, make_faces_hp.py, hp_kit.py, hp_install.py, hp_props.py, hp_props_install.py, tw_props.py(골렘·거인 기사·키프레임), setlib/hp_*.py·tw_*.py,
  make_sfx_hp.py, hp_coplanar_check.py, hp_motion_check.py, flicker_check.py.
- 1순위: 모든 것은 직접 모델링/합성 또는 CC0만. 실제 게임·애니·웹툰(로블록스 공식 에셋, 기존 헌터물 포함)의 인물·이름·로고·UI·의상 디자인을 닮지 않게. 완전 오리지널.
- 화면 어디에도 면이 겹쳐 반짝이는 곳(z-fighting) 없게: 몸 면에서 0.06, 부품끼리 같은 방향 면 0.04 이상 띄움.
  가는 선·촘촘한 격자·아주 작은 점 무늬 금지(카메라가 움직이면 깜빡임). 반투명 재질 쓰지 않음(빛·물은 밝은 불투명 재질).
  움직이는 2초 렌더(카메라가 돌며 다가감)와 깜빡임 지도로 확인. 손·옷·소품·배경 모두 점검.
- 그림자 번짐·블러·가장자리 마감 깔끔하게. 쓰러지거나 누울 때 바닥에 생기는 이상한 효과 없음. 어색한 모션 없게.
- 표정은 14~20편과 같은 원래 만화 표정 스타일(make_faces_hp 방식), 새로 바꾸지 않음.
- 결과는 /mnt/project-files/22편_청소_스킬_헌터/work/<창이름>/ 에 두고(코드는 work/<창이름>/code), 22편 스레드에 알려 주기. 이 브랜치에 푸시하지 말 것(자기 브랜치는 괜찮음).
- **코드가 쓸 수 있게 되면 점검이 다 끝나기 전에 먼저 알려 주기** (연출이 바로 시작할 수 있게). 모든 보고는 한국어, 예상 완료 시간(한국 시간) 붙이기. 목표: 시작 후 1시간 안.
- 좌표: 바닥 z 0, 앞(카메라 쪽) +y, 캐릭터 키 약 5.

## 창 "22편 인물"
engine_ext/cl_cast.py + cl_hair.py + make_faces_cl.py (hp_cast.py 방식). 표정 18종: neutral smile laugh proud worried fear shock teary cry pain grit determined scream awe smug cold calm_sad sleep.
이름 cl_<사람>_<표정>, 사람 = woojin dojin seoa halmi, 나머지 cl_extra_<표정>. --check 겹침 0건.
- 헤어: 머릿결 살아 있는 현실감 있는 헤어(각진 모양 금지). 기준 품질 15편 curly_short, 19편 여자 v2. 정수리·관자놀이가 휑하지 않게. 예전 스타일은 건드리지 말고 새 이름으로 추가. 4방향 확인 jpg.
- cl_woojin: 18살 남자 주인공(키 0.95). 쉼표머리(새 스타일 comma_hair: 이마 한쪽으로 쉼표처럼 둥글게 말려 내려온 앞머리 + 볼륨 있는 윗머리 + 짧게 정리한 옆·뒤),
  머리색 산뜻한 민트(#6FC7B5 근처). 앞편 주인공들과 다름(21편 태오는 자두빛 울프컷). 하늘색 작업 점프슈트 + 흰 반소매 안옷, 노란 고무장갑, 흰 장화, 허리에 접은 흰 수건. 착하고 담담한 인상.
- cl_dojin: 25살 남자 1위 헌터(키 1.05). 뒤로 넘긴 금빛 긴 앞머리(새 스타일 또는 tw_ 의 넘긴 머리, 색은 밝은 레몬 금발), 검정·금색 롱코트 갑옷(오리지널, 어깨판 하나), 가슴 금색 번개 배지. 거만한 인상.
- cl_dojin_wash: 같은 사람이 분홍 고무장갑 + 앞치마 + 머릿수건 두른 청소 수습 차림(결말 개그).
- cl_seoa: 18살 여자 치유사(키 0.88). 높이 묶은 옆 포니테일(몸 앞으로 내려옴) + 채운 앞머리, 짙은 남색 머리, 흰색·연두 짧은 로브, 잎사귀 모양 배지.
- cl_halmi: 60대 여자 청소반 반장(키 0.82). 은회색 짧은 뽀글 파마(둥글고 결이 보이게), 보라색 꽃 무늬 대신 단색 보라 조끼, 하늘색 점프슈트, 고무장갑.
- cl_hunter0 ~ cl_hunter5: 헌터 6명(남녀 섞음, 헤어·색 다양, 각기 다른 단색 갑옷·로브), cl_citizen0 ~ cl_citizen2: 시민 3명(평상복).
- 눕기·무릎·손 소품(mop 을 두 손으로 듦) 자세 2초 점검.

## 창 "22편 세트"
engine_ext/cl_kit.py(룩) + cl_install.py + setlib:
- **cl_street** (이야기의 중심): 도시 큰 네거리. 바닥 [-34..34, -40..24] 넓은 아스팔트(횡단보도는 굵은 띠), 뒤쪽 y<-26 과 양옆 |x|>24 에 단순한 블록 빌딩(높이 14~34, 창문은 굵은 발광 판, 몇 개만), 가로등, 부서진 차 2대, 화단.
  무대 가운데 [-16..16, -14..14] 는 비워 둠. 보스 자리 (0, -16), 키 16~32 가 다 보이도록 하늘은 열려 있음. 간판 글씨·실제 상표 없음.
  룩: cl_street_day(맑은 낮, 하늘 멀리 검은 문), cl_street_night(먹물왕의 밤: 짙은 남보라 하늘, 달 없음, 가로등과 창 빛으로 인물이 잘 보이게 밝게), cl_street_stars(보스가 씻긴 뒤: 깨끗한 남색 하늘 가득 굵은 별, 은은한 푸른 빛), cl_street_dawn(다음 날 아침 금빛).
- **cl_hall**: 헌터 협회 로비. 바닥 [-16..16, -18..14], 안쪽 y=-10 에 둥근 단 위 각성석 자리(단 윗면 z 0.8, 중심 (0,-10), 돌 자체는 소품 창이 만듦), 뒤 벽 큰 창, 굵은 기둥 4개, 긴 깃발(오리지널 단순 문양). 룩: cl_hall_day.
- **cl_cave**: 검은 문 안쪽 동굴. 싸움이 끝난 자리. 바닥 [-14..14, -16..12], 굵은 바위 벽, 푸른 수정 몇 개가 조명 역할, 부서진 돌기둥, 바닥 가운데 [-10..10, -8..10] 는 비움. 룩: cl_cave(푸르스름하지만 인물은 또렷하게).
- **cl_toilet**: 협회 화장실(결말 개그). 바닥 [-14..14, -10..10], 뒤 벽 y=-9 앞에 하얀 변기 6개가 나란히(간격 4, x=-10..10), 큰 하늘색 타일(한 칸 2 이상), 세면대. 룩: cl_toilet(밝고 깨끗).
- .json(look, stage, spots), 스틸과 2초 움직임 점검. 실내는 카메라가 벽 밖으로 나가면 그 벽을 숨김(hp_ 방식). 어디까지 카메라가 안전한지 README 에.

## 창 "22편 소품"
engine_ext/cl_props.py (BUILDERS·SIZES, 이름을 아래 그대로):
- 청소: mop(대걸레, 두 손으로 드는 길이 5, 손 소품 HAND 등록, 끝이 +y), bucket(파란 양동이), broom, spray.
- 먹물 얼룩: ink_puddle(지름 6 납작한 불규칙 얼룩, 바닥 위 0.06, 윤기 있는 먹색 + 보랏빛 테), ink_puddle_small(지름 2.5), ink_spread(1→48프레임에 지름 1→14로 번짐), ink_wipe(지름 6 얼룩이 1→16프레임에 왼쪽부터 닦여 사라짐),
  ink_footprint(번진 얼룩 모양의 큰 발자국, 지름 7), clean_shine(닦인 자리의 밝고 깨끗한 원 + 굵은 반짝 별 4개).
- 보스 먹물왕 (키 16, 원점 = 발밑, +y 를 봄, 먹물이 뭉쳐 흘러내리는 둥글둥글한 거인, 보랏빛 윤기, 먹물 왕관, 흰빛 눈 두 개, 벌어진 입. 무섭지만 혐오스럽지 않게. 빈 물체로 팔·머리·상체가 천천히 숨 쉬듯 움직이는 48프레임 반복):
  ink_king, ink_king_rise(1→48 바닥 웅덩이에서 솟아오름), ink_king_grow(1→24 키 1배→2배로 부풂), ink_king_punch(오른 주먹을 앞 (0, +9) 바닥 쪽으로 내려침, 24프레임에 닿음), ink_king_nofist(오른 주먹이 매끈하게 지워짐),
  ink_king_noarm(두 팔이 지워짐), ink_king_noarm_noleg(두 팔과 한쪽 다리가 지워져 기우뚱), ink_king_refill(1→36 지워진 팔이 먹물로 다시 차오름), ink_king_core(가슴 한가운데(높이 약 10, 앞면)에 동전 같은 하얗게 빛나는 점 지름 0.9),
  ink_king_wash(1→60 가슴부터 맑은 하늘색 물로 바뀌며 위에서 아래로 씻겨 내려가 납작한 물웅덩이가 됨). ink_core(그 점만 크게, 클로즈업용 지름 3).
  두 배 크기는 연출에서 scale 로 씀(2배에서도 면 겹침 없게).
- 작은 먹물 괴물 ink_mob(높이 3, 통통 뛰는 24프레임 반복), 검은 문 black_gate(폭 12 높이 16, 소용돌이치는 검보라 문, 굵은 테), sky_tear(폭 40, 하늘이 찢어진 틈, 1→24프레임에 벌어짐), sky_tear_wipe(1→36에 왼쪽부터 닦여 사라짐).
- 스킬 연출: awaken_stone(각성석, 높이 4, 연푸른 육각 돌), skill_fire/skill_bolt/skill_ice/skill_clean(머리 위에 뜨는 카드 판 폭 3.6, 아이콘 + 글씨 "불꽃"/"번개"/"얼음"/"청소"), rank_s("S급" 판), rank_x("측정 불가" 금빛 판, 폭 6),
  bolt_strike(굵은 노란 번개가 위에서 원점으로 꽂힘, 1→12), atk_fire/atk_ice(날아가는 불덩이·얼음 창, 지름 1.5, path 로 날림), hit_burst(맞는 순간 굵은 별 모양 번쩍 1→10),
  wipe_arc(대걸레가 지나간 자리 초승달 모양 하늘빛 굵은 띠 1→12), light_step(서아의 연두빛 둥근 발판 지름 3 두께 0.3), light_heal(연두빛 치유 빛 고리), big_star(굵은 별).
- toilet_brush(손), 물방울 water_splash(1→24 굵은 방울 튐). proptest 미리보기 + 2초 움직임 점검, 면 겹침 0건.

## 창 "22편 효과음"
engine_ext/make_sfx_cl.py (numpy 합성, 48k 모노): cl_wipe(쓱, 0.4초 맑은 걸레질), cl_wipe_big(크게 쓱, 1초 + 반짝), cl_squeak(뽀득), cl_splash(물 철퍽), cl_mop_drop(대걸레 짚는 툭), cl_ink_bubble(먹물 부글 2초), cl_ink_spread(번지는 소리 1.5초),
cl_boss_rise(3초 우르릉), cl_boss_roar(합성 저음 포효, 사람 목소리 아님), cl_boss_grow(부풀어 커지는 1.2초), cl_boss_punch(주먹 쾅), cl_boss_wash(물처럼 씻겨 내려감 3초), cl_vanish(사라짐 뿅, 맑게), cl_refill(다시 차오름 1.5초),
cl_bolt(번개 쾅), cl_fire(화르륵), cl_ice(얼음 쨍), cl_sky_tear(하늘 찢어짐 2초), cl_step_light(빛 발판 딩, 음 높이 다른 4개 cl_step_light1~4), cl_core(한 점 발견 띵), cl_stars(별 쏟아짐 2.5초), cl_awaken(각성석 울림 1.5초), cl_card(카드 뜸), cl_fail(시시한 삑 소리), cl_flush(변기 물 내림 2초, 개그), cl_sting(반전 띵), cl_whoosh.
피크 0.4~0.65, 앞뒤 페이드, README 에 길이·용도 표.
