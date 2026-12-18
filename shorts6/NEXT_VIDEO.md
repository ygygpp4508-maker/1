# 6편 작업 메모 (신용 점수가 0이 되면 지워지는 세상)

## 코르소 요청 (2026-12-18)
- 사이버네틱한 미래 도시 배경 / "점수가 오르면 권력" 설정 추가
- 마감: 그림자 가장자리 번짐, 화면 블러, 번짐을 만들 때 전체적으로 검토할 것
- **항상 검토: 자막 글자 검정 테두리.** 코르소가 "자막 글자 검정색 테두리 이상해"라고 지적함 (6편 미리보기). 원인: 정수 오프셋으로 찍은 두꺼운 테두리(10px)가 울퉁불퉁하고 글자 사이 틈을 메워 덩어리져 보였고, 아래 그림자가 번져 이중 테두리처럼 보임. 수정: overlay.outlined()를 4배 크기로 그려 원형 커널(cv2)로 팽창 후 LANCZOS 축소, 그림자 제거, 자막 테두리 SUB_SW=6px. 미리보기/본 렌더/썸네일마다 자막 구간을 100% 크기로 잘라 테두리가 고르고 매끈한지, 글자 사이가 메워지지 않는지, 번짐·그림자가 없는지 확인할 것.
  - 이번 조치: 해(sun) 각도 0.8도로 줄여 그림자 가장자리 또렷하게, 배경 흐림(DOF) 최소화 (10스터드 0.6px, 5.5스터드 1.2px),
    발광 세기 낮춰 번짐(블룸) 줄임, 미리보기도 final 품질(그림자 광선 3개, 해상도 100%)로 렌더해서 확인
- 배경음악은 라이브러리 한 곡: 5_미스터리_mystery.mp3

## 환경 (새 컨테이너마다)
1. engine_ext/env/setup_cloud.sh (apt 가 안 되면 apt-get update 먼저), opencv-python-headless 추가 설치
2. 엔진 클론 + engine.patch, make_sfx.py, make_faces.py, make_cast.py <eng> cyber
3. python engine_ext/cyber_install.py <eng> <fonts>  (세트 9종, 소품, 룩, 투명 재질)
4. tts.py <model> <voice_dir> 1.4  (ASR 로 빠진 단어 자동 재녹음, 짧은 줄은 0.9배 속도로 재시도)
5. build_clip.py <eng> <voice_dir>  -> clip score_world
6. 미리보기: 장면마다 2프레임 540x960 samples 8 final -> preview.py
