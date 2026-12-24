# 거짓말을 하면 코가 길어지는 세상 (3D 숏폼, 2분 45초)

[town-story-engine](https://github.com/CocajolaOffical/town-story-engine) (MIT, Blender)을 베이스로 만든 3D 로블록스풍 스토리 숏폼입니다.
엔진은 이 저장소에 넣지 않고, 바꾼 부분만 `../engine_ext/`에 패치와 스크립트로 넣었습니다.

## 만드는 순서

```bash
# 0) 엔진 준비 (ENGINE_COMMIT 기준) + 확장 적용
git clone https://github.com/CocajolaOffical/town-story-engine && cd town-story-engine
git checkout $(cat ../engine_ext/ENGINE_COMMIT) && git apply ../engine_ext/engine.patch
cp ../engine_ext/setlib/classroom.* bounce/render/setlib/
python ../engine_ext/make_cast.py .          # 오리지널 캐릭터 13명 (옷, 머리 코드로 직접 그림)
python ../engine_ext/make_sfx.py .           # 직접 합성한 효과음 (코 boing, riser, bell ...)
# CC0 효과음(freesound, credits.json)은 assets/sfx/u_<이름>.wav 로 복사

# 1) 내레이션 (Supertonic 3, OpenRAIL-M, 상업적 이용 가능)
python tts.py <supertonic_model_dir> <voice_dir> 0.88

# 2) 엔진 클립 만들기: plan.json(43장면), timings.json, vo.wav, 직접 작곡한 music.wav, 빈 captions.json
python build_clip.py <engine_root> <voice_dir>

# 3) 3D 렌더 (엔진 기본 후처리: 그레이드, 발소리, 효과음, 믹스)
RESUME=1 CHUNK=16 python bounce/tools/story_render.py bounce/clips/nose_world --res 540x960 --samples 1 --jobs 2

# 4) 최종 합성: 1080x1920, 상단 제목 띠, 한국어 자막, 노트 화면, +1cm, -14 LUFS
python overlay.py <engine_root>/bounce/clips/nose_world <fonts_dir> out.mp4
```

## 파일
- `story.py` 대본 43줄 (말하는 사람은 목소리만 바뀌고 자막에는 이름을 넣지 않음)
- `build_clip.py` 대본 -> 엔진 장면(세트, 배치, 동작, 표정, 코 길이, 카메라 샷, 효과음). ElevenLabs 악센트 태그를 줄 사이 쉼과 음량에 반영
- `overlay.py` 최종 합성
- `tts.py`, `audio.py` 내레이션 생성, 오리지널 배경음악 합성

## 엔진 확장 (`../engine_ext`)
- 코 길이 기능: beat의 `"noses": {"dad": 2.6}`, 동작 `{"do": "nose", "by": 0.25}` (스프링처럼 튀며 자람)
- 교실 세트 `classroom` (칠판, 책상, 창문)
- `CHUNK` / `RESUME` 렌더: 소프트웨어 GL에서 긴 렌더가 죽는 문제를 나눠서 다시 이어 그림

## 저작권 (상업용)
- 엔진 MIT, 캐릭터 옷/머리/코는 코드로 직접 그림, 얼굴은 엔진이 생성한 그림 (MIT)
- 내레이션 Supertonic 3 (OpenRAIL-M), 배경음악 직접 합성
- 효과음: 엔진 효과음 (CC0 / BigSoundBank), freesound CC0 10개, 직접 합성한 효과음
- 폰트: Black Han Sans, Nanum Pen Script (SIL OFL)
