# 다음 영상 만들 때 (작업 메모)

## 코르소님이 정한 규칙
- 렌더링 전에 **미리보기(장면별 프레임 약 100장, 자막 합성까지)를 먼저 올려서 확인받기**
- 쇼츠 비율 9:16 (1080x1920), 3D 화면이 전체를 채움. **위쪽 검정 띠/제목 없음, 자막만**
- 자막: 흰 글자 + 빈틈없는 검정 테두리 (`overlay.py`의 `outlined`), 말하는 사람 이름 넣지 않음, 한 줄 13자 안팎
- 모든 소스는 상업용 가능해야 함: 음악은 직접 합성, 효과음은 CC0 또는 직접 합성 (출처 불명인 스킬 효과음은 안 씀), 캐릭터 옷/머리 직접 제작
- 내레이션 목소리: Supertonic 3 화자 7번 (남성), 속도 0.88. 대본은 합니다체
- 대본은 ElevenLabs 악센트 태그를 붙인 버전도 같이 만듦 (`elevenlabs_대본.md` 형식)
- 레퍼런스: 유튜브 채널 @Pokemonfan-m6n 의 "~하는 세상" 스토리 쇼츠

## 순서
1. 환경: `../engine_ext/env/setup_cloud.sh` (Blender pip, EGL, TTS/ASR 모델), 엔진 클론 + `engine.patch` + `make_cast.py` + `make_sfx.py` (README 참고)
2. `story.py` 대본 -> `tts.py` 내레이션 -> ASR로 발음 확인 (`/tmp/tts/asr.py`)
3. `build_clip.py`의 `BEATS`(장면) 작성 -> `python build_clip.py <engine> <voice_dir>`
4. 미리보기: 장면마다 2프레임을 270x480으로 렌더 (`run.py --frames a-a`, SEG=번호) -> overlay 합성 -> 확인받기
5. 본 렌더: `RESUME=1 CHUNK=40 python bounce/tools/story_render.py <clip> --res 540x960 --samples 1 --jobs 2`
   (4코어에서 3,960프레임 약 1시간 20분. 중간에 끊겨도 RESUME=1로 다시 실행하면 이어서 그림)
6. 대사 한 줄만 바꿀 때: `ONLY=<줄번호> python tts.py ...` 후 `PIN=<이전 subs.json> python build_clip.py ...` -> 다른 장면 타이밍이 그대로라 해당 장면만 `--segs N`으로 다시 렌더
7. `python overlay.py <clip> <fonts> out.mp4` (약 4분, -14 LUFS)

## 카메라/연출 팁 (이번 미리보기 점검에서 배운 것)
- yaw: 0이 카메라 쪽. 화면 왼쪽 인물은 +yaw, 오른쪽 인물은 -yaw 여야 서로 마주봄
- 벽 가까이에서 follow 샷이나 ground 샷을 쓰면 카메라가 벽/가구 안에 들어감 -> chest 높이, 고정 샷으로
- 장소가 바뀌면 처음엔 wide, 대사는 close (az 15~35), 놀람은 punch
- 인물 크기는 모두 같음 (엔진에 키 배율 없음)
