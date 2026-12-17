# 분위기별 배경음악 라이브러리 (직접 작곡, 상업적 이용 자유)

`musiclib.py` 가 numpy 만으로 곡을 합성합니다. 샘플이나 남의 곡을 쓰지 않아 저작권 문제가 없습니다.

| 이름 | 분위기 | 쓰는 곳 |
|---|---|---|
| emotional | 감동 | 반전, 클라이맥스, 엔딩 |
| calm | 잔잔 | 평범한 일상, 아침 |
| upbeat | 신나는 | 좋은 일, 해결, 축하 |
| action | 액션 | 싸움, 추격, 대결 |
| mystery | 미스터리 | 세계관 소개, 비밀, 밤 |
| comic | 코믹 | 웃긴 장면, 막장 개그 |
| sad | 슬픔 | 놀림, 오해, 이별 |

```python
import musiclib as ML
bed = ML.score(total_seconds, [(0, "mystery"), (12.5, "comic"), (20.0, "sad"), (90.0, "emotional")])
```
`python musiclib.py <out_dir> 40` 으로 7곡 미리듣기 mp3를 만듭니다.
