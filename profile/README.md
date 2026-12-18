# 코르소 채널 프로필 (2026-12-18)
1~6편과 같은 town-story-engine(MIT) + engine_ext 로 렌더. 캐릭터·옷·머리는 코드로 직접 그린 자체 디자인, 얼굴은 엔진/make_faces 표정(grin, joy).

    python corso_cast.py <eng>
    SIZE=1.2 TOPY=0.13 AZ=0 Y=-8 FACE=joy python bounce/run.py profile/profile_scene.py --fps 24 --res 1200x1200 --samples 32 --quality final --sheet-only --frames 15-15
결과: 1080x1080 으로 줄여 저장 (프로젝트 파일 채널_프로필_코르소/).
