#!/bin/bash
# 모아 둔 장면들(collect.sh)로 합치기: 효과음 믹스 -> 자막·안경테·1080x1920. usage: bash post.sh [out.mp4]
cd /home/user/eng/bounce && /tmp/bvenv/bin/python tools/story_render.py clips/king_shift --only-post --grade ${GRADE:-none} 2>&1 | tail -3
cd /home/user/1/shorts32 && /tmp/bvenv/bin/python overlay.py /home/user/eng/bounce/clips/king_shift /home/user/eng/assets/fonts ${1:-/tmp/final32.mp4} ${JOBS:-4}
