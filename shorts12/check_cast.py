"""12편 인물 옷 부품 겹침(반짝임) 자동 검사: python3 check_cast.py  (13편 check_gaps 기준: 몸 0.06, 부품끼리 0.04)"""
import os, sys
H = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [H, os.path.join(H, "..", "engine_ext")]
from check_gaps import check_gaps
import ds_cast
n = 0
for k, s in ds_cast.DS_CAST.items():
    for b in check_gaps(s):
        n += 1
        print(k, b)
print("check:", len(ds_cast.DS_CAST), "cast,", n, "close faces")
