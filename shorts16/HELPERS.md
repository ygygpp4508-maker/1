# 16편 도우미 창 공통 규칙

- 저장소 ygygpp4508-maker/1, 브랜치 `claude/project-thread-m5xbwo` 받기. 대본 shorts16/story.py (줄 번호는 이 파일 기준).
- Blender 환경: shorts15/remote_job.sh 앞부분과 같게 (/tmp/bvenv bpy==5.3.1, render_pack/15/eng.tgz.part* 를 /home/user 에 풀기).
- 본보기: 15편 engine_ext/game_cast.py, game_props.py, gm_kit.py, gm_install.py, setlib/gm_*.py, make_sfx_gm.py / 13편 ninja_cast.py, ninja_props.py, nj_kit.py / 14편 space_*.
- 1순위: 모든 것은 직접 모델링/합성 또는 CC0만. 기존 작품(영화·애니·게임)의 인물·고양이·마왕·무기 디자인과 안 닮게, 완전 창작 판타지.
- 화면 어디에도 면이 겹쳐 반짝이는 곳(z-fighting) 없게: 몸 면에서 0.06, 부품끼리 같은 방향 면 0.04 이상 띄움. 반투명 재질 쓰지 않음.
  움직이는 2초 렌더(카메라가 돌며 다가감)로 확인한 jpg/mp4 를 남김.
- 누울 때·넘어질 때·날아가 부딪힐 때 바닥에 생기는 이상한 효과(그림자 얼룩, 파동, 먼지 고리 등)는 만들지 않음.
- 표정: 코르소 지시 "표정 원래꺼" → 만화 표정 (엔진 기본 표정 + make_faces.py 의 kg_ 표정, wz_faces_classic.py 처럼 이름만 ct_<인물>_<표정> 으로 복사). 현실감 표정 쓰지 않음.
- 헤어는 각진 블록 말고 머릿결이 살아 있는 wz_hair 메시. 주인공 단비는 half_up 구릿빛 주황 — 10~15편 주인공(messy_kid 갈색, wavy_short 흑갈색, shaggy 검정, side_part 갈색, curly_short 금발, 14편 별이 braid_side 적갈)과 다름.
- 결과는 /mnt/project-files/16편_고양이가_된_전설의_검사/work/<창이름>/ 에 두고 16편 스레드에 알려 주기. 이 브랜치에 푸시하지 말 것 (코드는 공유 폴더 work/<창이름>/code 에).
- 모든 보고에 예상 완료 시간(한국 시간)을 붙이기.

## 창2 "16편 효과음"
make_sfx_ct.py (numpy 합성, 48k, 본보기 make_sfx_gm.py): ct_hammer_clang(모루 망치), ct_forge_fire(화덕 불), ct_rain(빗소리 루프 6초), ct_meow(짧은 야옹, 합성),
ct_purr(골골, 4초), ct_stone_crack(봉인석 금), ct_dark_thunder(검은 번개), ct_bone_rattle(해골 달그락), ct_blade_snap(검 부러짐), ct_door_smash(문 부서짐),
ct_flex_slash(휘는 검이 베는 휘익+챙), ct_spring_ping(휘었다 튀어 오르는 띠잉), ct_body_thud(벽에 부딪힘), ct_silver_charge(은빛 모이는 소리),
ct_moon_slash(거대한 초승달 베기), ct_seal_lock(봉인 쾅+울림), ct_curse_release(저주 풀림 반짝), ct_crowd_chatter(장터 웅성).

## 창3 "16편 인물" (사람)
engine_ext/cat_cast.py (game_cast.py 방식, --check 겹침 0건) + 만화 표정 연결(ct_<인물>_<표정>: neutral smile laugh cheer proud worried fear shock teary cry pain grit determined scream awe smug cold calm_sad sleep).
- ct_danbi: 13살 대장장이 소녀(주인공). 헤어 half_up, 구릿빛 주황(#C2622A 근처). 볼에 작은 그을음 자국(얼굴 텍스처 아닌 작은 판, 얼굴 면에서 0.06 띄움 → 어려우면 빼기),
  크림색 셔츠 + 걷어 올린 소매, 짙은 갈색 가죽 앞치마, 갈색 바지, 가죽 장화, 허리에 작은 공구 주머니. 손에 드는 소품 자리: 망치, 휘는 검.
- ct_ducheol: 두철 장인(50대, 덩치 큼). swept_back 짙은 회색 + 짧은 수염, 붉은 갈색 조끼, 두꺼운 팔, 검은 가죽 앞치마.
- ct_cheonhwi: 백 년 전 검사 천휘(사람 모습, 1·2·41·42줄 회상/환영). 30대, long_side 은백색 머리, 남색 긴 코트 + 은색 단추, 허리띠에 검집.
- ct_guard: 경비대장 (철 투구, 가죽 갑옷, 창). ct_vil0~5: 장터 마을 사람(옷·헤어 다양, 아이 둘 포함).
- 엑스트라 표정 이름은 ct_vil_<표정>.

## 창4 "16편 고양이·괴물"
- 고양이 호떡: 직접 모델링한 뚱뚱한 회갈색 줄무늬 고양이 (블록풍이지만 둥글둥글, 키 약 1.4 = 인물 무릎 높이, 길이 약 2.2), 왼쪽 귀 끝이 살짝 잘린 흉터, 노란 눈.
  engine_ext/cat_creature.py 에 소품처럼 BUILDERS 로: cat_sit(앉음), cat_sit_talk(입 벌림, 말하는 장면은 cat_sit ↔ cat_sit_talk 를 번갈아 씀), cat_curl(동그랗게 말아 잠, 눈 감음),
  cat_stand(네 발로 섬), cat_leap(뛰어오르는 자세), cat_down(옆으로 쓰러짐, 눈 찡그림 — 바닥 효과 없음), cat_wet(빗속, 털이 처진 마른 모습), cat_glow(은빛 털, 몸 둘레 은빛 선),
  cat_cursed(검은 저주 띠가 몸을 감음, 41줄에서 풀려 날아가는 띠 조각 curse_ribbon 도 따로). 어깨에 올라탄 자세용 cat_shoulder(배 깔고 엎드림).
- ct_skel0~3: 해골 기사 (사람 몸 + 해골 얼굴 텍스처 직접 그림 + 녹슨 검은 갑옷 + 둥근 방패 + 녹슨 검, 눈구멍 붉은 빛). 표정 대신 ct_skel_<표정> 은 모두 같은 해골 얼굴.
- ct_yahon: 마왕 야혼 (키 1.3배, 검은 뿔 왕관, 연기처럼 끝이 찢어진 긴 검은 망토(불투명), 짙은 보라 갑옷, 붉은 눈, 창백한 회색 피부). 표정 ct_yahon_<표정> 만화 표정 + 붉은 눈.
- 2초 움직임 렌더(고양이 변형 전부, 해골, 마왕)를 남김.

## 창5 "16편 세트"
engine_ext/ct_kit.py(ct_ 룩: ct_day 맑은 산골 낮, ct_rain 비 오는 저녁(회상), ct_night_red 붉은 하늘 밤(마왕), ct_forge_night 화덕 불빛 실내, ct_dawn 새벽 햇살) + setlib:
- ct_market: 산골 대장간 마을 장터. 돌길, 천막 노점, 두철의 큰 대장간(간판 '두철 대장간' 직접 글씨, Black Han Sans OFL), 물레방아, 뒤로 산과 북쪽 봉우리.
- ct_smithy: 단비의 낡은 대장간 실내. 화덕(불빛), 모루, 벽에 걸린 휘는 검 여러 자루(검 거치대), 작업대, 앞쪽 나무 문(부서진 문 변형 소품은 창6), 계산대.
- ct_gate: 밤의 마을 입구. 나무 성문·울타리, 횃불, 돌길, 뒤 산비탈.
- ct_peak: 북쪽 산 봉우리 봉인석 터. 거대한 돌 기둥(봉인석 자리, 소품이 덮음), 바위, 붉은 하늘.
- ct_alley: 비 오는 골목(3줄 회상). 돌담, 처마, 물웅덩이(평평한 판, 바닥과 0.03 이상 띄움).
.json 과 settest 스틸·2초 움직임 점검.

## 창6 "16편 소품"
engine_ext/cat_props.py (BUILDERS·SIZES): flex_sword(단비의 휘는 검, 손, 결 무늬), flex_sword_bent(휘어진 순간), flex_sword_silver(은빛으로 빛남), sword_rack(검 거치대 + 휘는 검 5자루),
heavy_sword(두철의 두꺼운 검), broken_sword(부러진 검 두 조각), hammer(손), anvil, seal_stone(봉인석), seal_stone_cracked(금 간 봉인석, 금에서 붉은 빛), dark_bolt(검은 번개 기둥),
moon_slash(거대한 은빛 초승달 베기), curse_ribbon(검은 저주 띠 조각), door_broken(부서진 문짝 조각), skull_shield(해골 기사 둥근 방패, 손), rusty_blade(녹슨 검, 손),
price_sign(단비 노점 '휘는 검' 나무 팻말), queue_people_sign 없이 → 손님 줄은 인물로. counter(계산대 + 방석), torch, market_stall, rain_streaks(빗줄기 판 묶음, 불투명 얇은 선), proptest 미리보기.

## 세트 배치 약속 (연출이 이 좌표를 씀, x 오른쪽 +, y 카메라 쪽 +, 기본 무대 [-13,-12,13,18])
- ct_market: 돌길 광장 [-13..13, -10..18]. 두철 대장간 정면 (-7, -9) +y 를 봄, 두철 서는 자리 (-7, -5). 단비 노점(작은 나무 매대) 중심 (5, -2) 윗면 2.4, 단비 자리 (5, -4), 손님 자리 (5, 0).
- ct_smithy: 실내 [-10..10, -9..12]. 화덕 (-6, -7), 모루 (0, -3) 윗면 2.0, 검 거치대 뒤 벽 (5, -8.6), 문 (0, 11) 카메라 쪽 벽은 카메라에 따라 지움, 계산대 (7, 4) 윗면 2.4, 단비 앉는 의자 (-3, 2) 앉은 무릎 높이 2.0.
- ct_gate: 성문 중심 (0, -8), 문 앞 돌길 [-8..8, -8..18], 양옆 횃불 (-5, -6) (5, -6).
- ct_peak: 봉인석 자리 (0, -6) 지름 4 높이 12, 앞 평평한 바위 [-10..10, -2..16].
- ct_alley: 골목 폭 x -4..4, y -10..18, 처마 아래 고양이 쓰러진 자리 (2.5, 2).

## 렌더 창 "16편 렌더 N" (장면 1~2개씩)
- 브랜치 `claude/project-thread-m5xbwo` 받고: `bash shorts16/remote_job.sh "<장면 번호들>" both`
  (환경 설치 → render_pack/16 풀기 → 미리보기 프레임(540x960) → 본 렌더(720x1280, s8 final))
- 미리보기 프레임: /mnt/project-files/16편_고양이가_된_전설의_검사/work/pv/<장면>/frames/*.png
- 본 렌더: /mnt/project-files/16편_고양이가_된_전설의_검사/render/seg_XX.mp4
- 미리보기가 끝나면 바로 16편 스레드에 알리고, 본 렌더가 끝나면 한 번 더 알리기. 브랜치 푸시 금지.
