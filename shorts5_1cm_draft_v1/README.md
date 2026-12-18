# 5편 태어날 때 초능력을 받는 마을, 내 능력은 1cm 뜨기였다

블록 스타일 숏폼 제작 파이프라인 (Blender `bpy` + Cycles CPU, Supertonic TTS, PIL 자막, numpy 효과음).
모든 캐릭터·세트·표정·효과음은 코드로 직접 만든 것이고, 배경음악은 프로젝트 오리지널 라이브러리 한 곡만 씀.

- `lines.py` 대사 · `tts.py` 목소리 · `timeline.py` 165초 타이밍
- `lib.py` 캐릭터/재질/조명 · `sets.py` 동네·병원·학교·운동장 세트 · `shots.py` 46개 장면
- `render_frames.py` 렌더 · `plan_preview.py` 100프레임 미리보기 계획 · `compose.py` 자막/효과/오디오 합성 · `sfx.py` 합성 효과음

준비: `pip install bpy supertonic` (bpy 5.3, Python 3.13), 폰트는 Google Fonts OFL(Black Han Sans, Jua)을 `fonts/`에.
