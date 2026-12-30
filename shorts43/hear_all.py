# 된소리 줄 받아쓰기 점검: python hear_all.py <voice_dir> [줄,줄]
import sys, soundfile as sf
import revoice2 as R
from story import LINES
L=[int(k) for k in sys.argv[2].split(",")] if len(sys.argv)>2 else range(1,61)
for i in L:
    y,sr=sf.read("%s/line_%02d.wav"%(sys.argv[1],i),dtype="float32")
    print(i,"|",LINES[i-1]["tts"],"|",R.hear(y,sr))
