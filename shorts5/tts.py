import sys, json, numpy as np, soundfile as sf
from supertonic import TTS
from lines import L
speed=float(sys.argv[1]) if len(sys.argv)>1 else 1.1
t=TTS(model="supertonic-3"); sr=t.sample_rate
VO={"N":"M1","H":"M1","R":"M3","S":"F2"}
import os; os.makedirs("vo",exist_ok=True)
info=[]
def syn(txt,v,sp):
    w,_=t.synthesize(txt, voice_style=t.get_voice_style(v), lang="ko", speed=sp, total_steps=12)
    w=np.asarray(w,dtype=np.float32).squeeze()
    # trim silence
    a=np.where(np.abs(w)>0.01)[0]; w=w[max(0,a[0]-int(.03*sr)):a[-1]+int(.06*sr)]
    return w
for i,(sp,sub,tt) in enumerate(L):
    txt=tt or sub
    if sp=="C":
        ws=[syn(txt,v,speed*f) for v,f in [("F1",1.0),("M2",.95),("F4",1.05),("M4",1.0),("F3",.97),("M5",1.03)]]
        n=max(len(x) for x in ws)+int(.25*sr); w=np.zeros(n,np.float32)
        for k,x in enumerate(ws):
            o=int(k*0.04*sr); w[o:o+len(x)]+=x*0.45
    else:
        w=syn(txt,VO[sp],speed*(1.06 if sp in "RS" else 1.0))
    w=w/ max(1e-6,np.abs(w).max())*0.89
    sf.write(f"vo/{i:02d}.wav",w,sr)
    info.append(len(w)/sr)
json.dump({"sr":sr,"dur":info},open("vo/info.json","w"))
print(round(sum(info),1), len(info))
