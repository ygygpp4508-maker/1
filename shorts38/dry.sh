#!/bin/bash
# 아직 안 온 인물 대신 34편 인물로 구도만 보기
cd /home/user/r38/shorts38; D=$(cd ../engine_ext; python3 -c "
import re;s=open('kk_props.py',encoding='utf8').read();print(','.join(sorted(set(re.findall(r'kk_\w+',s)))))")
NOMUSIC=1 DRY=$D /tmp/bvenv/bin/python build_clip.py /home/user/e38/eng /tmp/v38f | tail -1
