# 울면 눈물이 보석이 되는 세상 (3D 숏폼, 2분 17초)

`../shorts3d`와 같은 엔진(town-story-engine, MIT) 방식. 바뀐 점만 적음.

## 만드는 순서
```bash
# 엔진 준비는 ../shorts3d/README.md 와 같음 (engine.patch 에 이번 확장 포함)
cp <fonts>/BlackHanSans-Regular.ttf <engine>/assets/fonts/      # 3D 한글 글자용 (SIL OFL)
python ../engine_ext/make_cast.py <engine>                      # k_mom (긴 머리 엄마) 추가됨
python make_gem_sfx.py <engine>                                 # 보석 떨어지는 소리, 무지개 보석 소리 (직접 합성)
python tts.py <supertonic_dir> /tmp/vo 0.88                      # 내레이션 7번, 엄마 2번 (MOMSID)
python build_clip.py <engine> /tmp/vo                           # plan.json, 자막, 분위기별 배경음악
python preview.py <engine> gem_world <fonts> /tmp/pv 2 28:30     # 승인용 미리보기 (장면당 2장 + 움직이는 30프레임)
RESUME=1 CHUNK=40 python <engine>/bounce/tools/story_render.py <engine>/bounce/clips/gem_world \
    --res 720x1280 --samples 4 --quality final --jobs 1 --music-db 16
python overlay.py <engine>/bounce/clips/gem_world <fonts> out.mp4
```

## 엔진 확장 (engine.patch)
- `tear` 동작: 눈에서 물방울이 보석으로 커지며 떨어지고 바닥에 남음 (`color`, `size`, `n`, `every`, `rainbow`)
- `gems`: 바닥에 이미 쌓인 보석 더미 (`pos`, `n`, `r`, `heap`, `rainbow`)
- 3D 글자에 한글 폰트 자동 사용, 표지판 배경색 `panel`

## 화면 합성 (overlay.py)
- 머리 위 가격 배지 (참고 영상의 숫자 배지 스타일, 튀어나오는 애니메이션), 영수증 카드
- 자막 핵심 단어 색 강조 (보석/눈물 파랑, 심장약 빨강, 무지개색은 글자마다 무지개)

## 저작권 (상업용)
- 배경음악: `../musiclib` 직접 작곡 7종, 효과음: 엔진 CC0 + 직접 합성, 내레이션 Supertonic 3 (OpenRAIL-M)
- 캐릭터 옷/머리 직접 제작, 폰트 SIL OFL
