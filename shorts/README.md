# 숏폼 스토리 영상 생성기

블록 캐릭터 애니메이션 + 한국어 TTS 내레이션 + 자체 작곡 BGM으로 세로(1080x1920) 숏폼을 만듭니다.

## 준비
```
pip install sherpa-onnx soundfile numpy pillow
# ffmpeg 필요
# TTS 모델 (Supertonic 3, OpenRAIL-M)
curl -LO https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/sherpa-onnx-supertonic-3-tts-int8-2026-05-11.tar.bz2
# 폰트 (OFL): google/fonts 의 BlackHanSans, DoHyeon, NanumPenScript 를 한 폴더에
```

## 실행
```
python tts.py <모델폴더> build/voice 0.85
python render.py build/voice <폰트폴더> build/out.mp4 165
```

- `story_liar_height.py`: 대본·장면·효과 (새 편은 이 파일만 바꾸면 됨)
- `tts.py`: 내레이션 생성
- `audio.py`: 배경음악·효과음 합성
- `render.py`: 장면 렌더링 + 오디오 믹스 + mp4 출력
