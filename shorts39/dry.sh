#!/bin/bash
# 아직 안 온 인물 대신 34편 인물로 구도만 보기
cd /home/user/repo/shorts39; D=$(cd ../engine_ext; python3 -c "
import re;s=open('sd_props.py',encoding='utf8').read();print(','.join(sorted(set(re.findall(r'sd_\w+',s)))))")
NOMUSIC=1 DRY=$D /tmp/bvenv/bin/python build_clip.py /home/user/e39/eng /tmp/v39f | tail -1
