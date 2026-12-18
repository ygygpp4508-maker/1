from supertonic import TTS
import numpy as np, soundfile as sf
t=TTS(model="supertonic-3")
txt="나는 그냥 웃었다. 일 센티로는, 아무것도 할 수 없었으니까."
for v in t.voice_style_names:
    w,d=t.synthesize(txt, voice_style=t.get_voice_style(v), lang="ko", speed=1.1)
    w=np.asarray(w).squeeze()
    # crude pitch: autocorr on voiced frames
    sr=t.sample_rate; f=[]
    for i in range(0,len(w)-2048,1024):
        x=w[i:i+2048]; 
        if np.sqrt((x**2).mean())<0.03: continue
        x=x-x.mean(); c=np.correlate(x,x,'full')[2047:]
        lo,hi=int(sr/400),int(sr/70); k=lo+np.argmax(c[lo:hi]); f.append(sr/k)
    sf.write(f"/tmp/v_{v}.wav",w,sr)
    print(v, round(len(w)/sr,2),"s", "f0", round(float(np.median(f)),1))
