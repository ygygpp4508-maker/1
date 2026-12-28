# "딸깍"으로 끝나는 줄: "… 딸깍. 딸깍." 으로 읽힌 뒤 뒤의 딸깍을 쉼에서 떼어 냄 (말끝 받침이 또렷). usage: python click2.py <줄> <시도>
import sys, json, re, numpy as np, soundfile as sf, sherpa_onnx
import tts as T, revoice2 as R, voice40 as V
from story import LINES
i=int(sys.argv[1]); pin=json.load(open("t0.json")); room=pin[i][0]-pin[i-1][0]-.02
base=V.SAY.get(i,LINES[i-1]["tts"]); eng=T.make_tts("/tmp/tts/st/sherpa-onnx-supertonic-3-tts-int8-2026-05-11"); best=None
for k in range(int(sys.argv[2])):
    g=sherpa_onnx.GenerationConfig(); g.sid=T.VOICE["narr"]; g.num_steps=24; g.extra={"lang":"ko"}; g.speed=V.SPEED
    a=eng.generate(base+" 딸깍."*(1+k%2),g); y=np.asarray(a.samples,dtype=np.float32); sr=a.sample_rate; y/=abs(y).max()
    h=int(.005*sr); e=np.array([np.sqrt((y[q:q+h]**2).mean()) for q in range(0,len(y)-h,h)]); on=np.where(e>.012)[0]; big=[]                # 0.16초 넘는 쉼 = 문장 사이
    p=on[0]
    for q in on[1:]:
        if q-p>24: big.append((p,q))
        p=q
    if len(big)<1+k%2: continue
    p,q=big[-1-k%2]; c=min(p+int(.05/.005),q-2)*h; x=np.concatenate([y[:c],np.zeros(sr//10,np.float32)]); z=V.shape(x,sr); d=len(z)/sr; t=R.hear(z,sr)
    ok=bool(re.search("딸(깍|깎|각)",T._hangul(t))); sc=ok*2+R.score(z,sr,LINES[i-1]["tts"])-(5 if d>room else 0)
    if best is None or sc>best[0]: best=(sc,z,sr,t,d,ok)
    if ok and sc>2.93: break
if best: sf.write("/tmp/vfix/line_%02d.wav"%i,best[1],best[2]); print(i,"통과" if best[-1] else "못함",round(best[0],3),round(best[4],2),"자리",round(room,2),best[3],flush=True)
