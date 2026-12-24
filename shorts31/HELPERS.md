# 31편 도우미 창 공통 규칙 (무덤에서 깨어난 왕의 첫 출근)

- 저장소 ygygpp4508-maker/1, 브랜치 `claude/project-thread-j8tx8u` 만 받기 (전체 받기는 수 GB 라 금지, `--depth` 로 덧받다가 "older history" 안내가 나오면 새 폴더에 새로 받기):
  `git clone --filter=blob:none --single-branch --no-checkout --branch claude/project-thread-j8tx8u <저장소 주소> /home/user/r31`, 그 다음 `cd /home/user/r31 && git sparse-checkout init --cone && git sparse-checkout set engine_ext shorts29 shorts31 render_pack/22 render_pack/23 render_pack/24 render_pack/26 render_pack/28 render_pack/29 render_pack/31 && git checkout`.
  대본 shorts31/story.py (이야기를 먼저 읽을 것)
- Blender 환경: `bash shorts31/remote_job.sh "" main` 을 한 번 돌리면 엔진만 준비됨 (/tmp/bvenv, /home/user/eng, /tmp/fonts). 29편 엔진이 이미 있는 창은 그대로 쓰기.
- 엔진 확장 접두어: **kw_** (engine_ext/kw_*.py, setlib/kw_*.py). 다른 접두어 파일은 고치지 말 것.
- 본보기(29편): engine_ext/yg_cast.py, yg_cast_b.py, yg_hair.py, yg_kita.py, yg_installa.py, yg_kitb.py, yg_installb.py, yg_props.py, yg_props_install.py, setlib/yg_*.py + .json, flicker_check.py. 효과음 본보기는 /mnt/project-files/29편_으르렁산의_전설의_열매/work/29편 효과음/code/make_sfx_yg.py.
- 1순위: 모든 것은 직접 모델링/합성 또는 CC0만. 실제 게임·애니·영화·상표의 인물·이름·로고·디자인을 닮지 않게. **편의점은 실제 편의점 상표의 색 조합·줄무늬 간판·로고·유니폼과 닮지 않게** (우리 가게는 짙은 자두색 + 크림 + 등불 호박색, 상징은 '작은 등불' 그림. 상품은 글자 없는 색 포장). 나라와 왕도 지어낸 것이라 실제 왕조의 문양·곤룡포 용무늬를 쓰지 않기 (해와 산 무늬).
- 면이 겹쳐 반짝이는 곳(z-fighting) 없게: 몸 면에서 0.06, 부품끼리 같은 방향 면 0.04 이상 띄움. 가는 선·촘촘한 격자·아주 작은 점 무늬 금지. 반투명 재질 금지. 움직이는 2초 렌더와 깜빡임 지도로 확인.
- 앞편에서 다시 렌더하게 만든 문제를 처음부터 피하기: 옷 가장자리의 흰 선, 머리카락 끝의 검은 점, 소품이나 손이 옆 사람·모자·옷을 뚫는 것, 손에서 뜨거나 손등으로 삐져나온 소품, 세트 바깥 빈 공간이 9:16 화면 위아래로 보이는 것, 바닥의 흰 얼룩, 윗옷과 치마 사이 살색 줄.
- 그림자 번짐·블러·가장자리 마감 깔끔하게. 어색한 모션 없게. 누울 때 바닥 효과 금지.
- 표정: **새 표정 세트(표정_리빌딩, engine_ext/make_faces_rb.py)만 쓰고 옛 표정은 절대 쓰지 않기.** 앞머리 끝은 눈썹 위로. fix_tears.py 는 돌리지 않기.
- 결과는 /mnt/project-files/31편_무덤에서_깨어난_왕의_첫_출근/work/<창이름>/ (코드는 그 안 code/). "31편 영상 만들기" 스레드에 알려 주기. 이 브랜치에는 푸시하지 말 것.
- **코드가 쓸 수 있게 되면 점검이 다 끝나기 전에 먼저 알려 주기.** 이름은 그 뒤로 바꾸지 않기. 보고는 한국어, 예상 완료 시간(한국 시간) 붙이기. 목표: 시작 후 25분 안에 쓸 수 있는 코드.
- 30편 일을 받은 것이 있으면 그것이 먼저. 컴퓨터가 안 켜지면 몇 분 간격으로 다시 시도하도록 예약.
- 좌표: 바닥 z 0, 앞(카메라 쪽) +y, 캐릭터 키 약 5 (키 1.0 기준). +y 에서 보면 +x 가 화면 왼쪽. 카메라는 9:16 이고 주로 y 10~25 에서 -y 를 봄.
- 한 번에 32프레임쯤 렌더하면 프로그램이 멈춘 적이 있음. 점검 렌더는 12프레임씩 끊기.
- 소품이 움직이는 방식: 장면 첫 프레임 = 1, 반복 동작은 48프레임, 한 번 동작은 1→N 뒤 멈춤. 소품은 장면에서 (x, y, z), scale, yaw, path 로 놓음.

## 창 "31편 인물"
kw_cast.py (+ kw_cast_b.py) + kw_hair.py + `make_faces_rb.py <eng> kw:king,nare,kong,extra`. 면 겹침 0건, 4방향 확인 jpg, 걷기·앉기 2초 점검. 급한 순서대로.
- kw_king_work: 하람왕, 스무 살쯤 젊은 왕(키 1.0). **허리까지 곧게 내려오는 은백색(#E9EAF4) 긴 머리, 끝만 보랏빛(#A88BE0)**, 결이 살아 있고 가운데보다 살짝 옆 가르마 앞머리. 머리 위 작은 **나무 왕관**(밤색, 나뭇잎 모양 세 개). 짙은 남색 긴 왕의 옷(금빛 해·산 무늬 띠) 위에 가게 조끼(자두색 #6B3A5B, 호박색 테두리, 가슴에 작은 등불 그림, 이름표는 글자 없이). 옷자락은 발목 위라 걷기와 앉기에 다리를 뚫지 않게.
- kw_king: 같은 모습에 조끼 없이 남색 왕의 옷 + 짧은 망토(진한 청록).
- kw_king_past: 천 년 전 모습. 같은 옷, 망토 없음, **나무 왕관 없이 맨머리**.
- kw_king_gold: kw_king 과 같고 왕관만 금관(같은 모양, 금빛).
- kw_nare: 점장 나래, 24살 여자(키 0.94). 어깨 위 갈색(#7A4A2E) 단발 + 채운 앞머리 + 호박색 머리핀, 크림색 셔츠 + 같은 자두색 가게 조끼 + 남색 바지.
- kw_kong: 꼬마 손님 콩이, 8살(키 0.62). 짧은 까만 바가지 머리에 삐친 한 가닥, 겨자색 큰 점퍼(소매가 김), 회색 바지, 주황 목도리(턱을 안 가리게 낮게).
- kw_maid: 천 년 전 부엌지기 소녀, 12살(키 0.76). **나래와 같은 갈색 머리와 같은 호박색 머리핀** (핏줄이 이어진다는 단서), 낮게 하나로 땋음. 소박한 흰·황토색 옛옷, 앞치마.
- kw_maid2, kw_maid3: 그 딸들 (키 0.92, 0.94). 같은 갈색 머리와 호박색 머리핀, 시대가 달라 보이는 옷(옛 쪽빛 긴 옷 / 백 년 전쯤 꽃무늬 없는 원피스에 앞치마).
- kw_gen: 우직 장군(키 1.10), 덩치 큰 체형, 짧은 회갈색 수염, 청동빛 갑옷(지어낸 모양) + 어깨 털 + 투구 없이 뒤로 묶은 머리.
- kw_poor0, kw_poor1, kw_poor2: 천 년 전 굶주린 백성 (누더기 옛옷, 할아버지·아주머니·아이 0.66).
- kw_ppl0~kw_ppl4: 요즘 동네 사람 5명 (할머니, 배달원 아저씨, 학생, 야근한 회사원, 아기 업지 않은 엄마). 서로 다른 옷·머리.

## 창 "31편 세트A" (무덤과 천 년 전)
kw_kita.py + kw_installa.py + setlib + README(카메라 안전 범위).
- **kw_tomb**: 돌로 쌓은 왕의 무덤 방. 가운데 (0, 0) 는 돌관 자리라 비움(관은 소품). 양옆에 **빈 보물 받침대**들과 뚜껑 열린 빈 궤짝, 벽 횃불(굵은 불꽃, 48 반복), 뒤에 돌문과 바깥 빛, 천장 둥근 돌. 앞 무대 [-6..6, -3..14]. 룩 kw_tomb_dark (청보랏빛 어둠 + 따뜻한 횃불, 인물은 또렷), kw_tomb_open (돌문이 열려 햇살).
- **kw_past**: 천 년 전 궁궐 부엌 앞마당. 뒤로 궁궐 지붕(지어낸 양식)과 산, 왼쪽에 큰 가마솥이 걸린 부뚜막(불 48 반복, 가마솥은 (3.4, -1)), 부엌 처마에 **등불 하나**(이야기의 핵심, 가게 간판 등불과 같은 모양). 앞 무대 [-6..6, -2..16]. 룩 kw_past_cold (흉년의 잿빛 눈 오는 저녁, 불 꺼짐), kw_past_warm (밤, 가마솥 불과 등불이 켜진 따뜻한 빛).

## 창 "31편 세트B" (편의점)
kw_kitb.py + kw_installb.py + setlib + README.
- **kw_store**: 가게 안. 앞에서 보면 뒤 가운데에 계산대(윗면 z 2.1, 원점 (0, 0), 폭 6 깊이 1.6), 계산대 뒤 (0, -2.2) 에 작은 의자 하나(앉는 면 0.8, SEATS "throne"), 계산대 왼쪽 위에 김 나는 찐빵 찜기(유리 없이 틀만), 양옆 벽 상품 선반(큰 덩어리 색 포장), 뒷벽 높은 곳에 낡은 **등불**(kw_past 와 같은 모양)과 스위치. 앞 무대 [-5..5, 2..16]. 룩 kw_store_day, kw_store_night(창밖 밤, 안은 환함), kw_store_off(불 꺼짐: 푸른 달빛만, 인물은 알아보이게), kw_store_glow(다시 켜짐: 등불 호박빛이 따뜻하게).
- **kw_street**: 가게 바깥. 언덕 위 작은 편의점 정면(원점 (0, -6), 폭 12, 가운데 자동문 자리 폭 3.4 높이 5.6 은 비워 둠: 문은 소품), 간판은 글자 없이 등불 그림, 가게 양옆에 옛 궁궐의 **주춧돌과 돌계단** 흔적, 뒤로 산과 동네 불빛. 앞 무대 [-7..7, -3..18]. 룩 kw_street_day, kw_street_night(가게만 환함), kw_street_off(가게 불 꺼짐), kw_street_dawn(맑은 새벽).

## 창 "31편 소품"
kw_props.py + kw_props_install.py. 면 겹침 0건, 2초 점검.
- 세트 소품: kw_coffin(뚜껑 닫힌 돌관, 길이 7 폭 3.4 높이 1.9, 길이는 y 방향), kw_coffin_open(1→20 뚜껑이 옆으로 밀려 바닥에 비스듬히 기댐, 안쪽은 비어 있어 인물이 일어설 수 있게), kw_bats(박쥐 5마리 48 반복, 동글동글 귀엽게), kw_door(자동문 두 짝 닫힘, 폭 3.4 높이 5.6), kw_door_open(1→14 양옆으로 열림), kw_pot(가마솥에 밥 가득 김 48 반복), kw_chest_full(금은보화 궤짝), kw_ricebowls(그릇 9개가 놓인 긴 상, 폭 7), kw_snow(큰 눈송이 24개 48 반복), kw_spark(금빛 반짝 별 10개 48 반복), kw_lamps(동네 사람들이 든 등불 12개가 멀리서 다가오는 불빛 48 반복, 폭 12).
- 클로즈업(원점 바닥 가운데, +y 봄): kw_crown_big(나무 왕관, 폭 5), kw_crown_gold_big(같은 모양 금관), kw_bun_big(하얗고 김 나는 찐빵, 폭 5, 48 반복), kw_switch_big(벽 스위치, 켜짐, 폭 4), kw_switch_off(1→6 딸깍 꺼짐), kw_switch_on(1→6 딸깍 켜짐), kw_lamp_big(등불 켜짐, 폭 4, 48 반복으로 불꽃이 살짝 흔들림), kw_lamp_out(1→20 불꽃이 줄어 꺼짐), kw_lamp_light(1→20 불꽃이 되살아남), kw_pay_big(첫 일당 봉투와 동전, 글자 없음), kw_calendar(일주일 달력판, 글자 없이 칸 7개, 1→36 하나씩 가위표), kw_chair_big(계산대 뒤 작은 의자, 폭 4).
- 손 소품(HAND): kw_bun(찐빵), kw_envelope(봉투), kw_lamp(작은 등불), kw_scanner(바코드 스캐너, 실제 제품과 닮지 않게), kw_snack(과자 봉지, 색만), kw_basket(장바구니), kw_bowl(밥그릇), kw_ladle_wood(나무 주걱).

## 창 "31편 효과음"
make_sfx_kw.py (numpy 합성, 48k 모노, 사람 목소리 없음): kw_stone(돌뚜껑 밀리는 소리 1.5초, 굵게), kw_tomb_air(무덤 울림 4초), kw_drip(물방울 0.6초), kw_bats(날갯짓 1초), kw_torch(4초), kw_echo(3초 메아리 여운 1.2초), kw_steps(돌바닥 걸음 2초), kw_steps_store(가게 바닥 걸음 2초), kw_march(씩씩거리는 빠른 걸음 1.5초), kw_door(자동문 스르륵 0.9초), kw_chime(가게 문 종소리, 직접 지은 세 음, 실제 편의점 멜로디와 다르게 1초), kw_beep(스캐너 삑 0.2초), kw_hum(냉장고 웅 4초), kw_wind(밤바람 4초), kw_snowwind(흉년 눈바람 4초), kw_fire(부뚜막 불 4초), kw_boil(가마솥 보글보글 4초), kw_coin(동전 0.5초), kw_paper(봉투 0.4초), kw_steam(찜기 김 1초), kw_bite(0.4초), kw_click_off(스위치 딸깍 0.3초), kw_powerdown(전등과 냉장고가 스르르 꺼짐 1.6초), kw_click_on(0.3초), kw_powerup(1.4초, 따뜻하게), kw_flash(기억이 번쩍 1초), kw_heart(심장 2초), kw_clock(시계 똑딱 2초), kw_midnight(열두 시 낮은 종 2.5초), kw_ignite(등불 켜짐 0.8초), kw_crowd(여러 사람 발소리와 그릇·봉투 소리 3초, 말소리 없음), kw_register(계산대 땡 0.6초), kw_armor(철컥 0.7초), kw_tear(0.6초), kw_warm(1.5초), kw_truth(1.5초), kw_comic(0.4초), kw_sting(0.8초), kw_whoosh(0.5초).
피크 0.4~0.65, 앞뒤 페이드, README 에 길이·용도·충격 시점 표. 4초짜리는 3.5초마다 이어 놓아도 매끄럽게.
