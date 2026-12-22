import sys,wave,numpy as np
D=sys.argv[1]
def rd(n): return np.frombuffer(wave.open(f"{D}/{n}.wav").readframes(10**9),np.int16)/32768
for n,s in dict(nw_rain=3.5,nw_tick=3.5,nw_press=3.5,nw_crowd=2.5,nw_rumble=2.4,nw_run=2.0,nw_copy=2.0).items():
    x=rd(n); S=int(s*48000); y=np.zeros(S*3+len(x))
    for k in range(4): y[k*S:k*S+len(x)]+=x
    w=int(.5*48000); r=lambda c:10*np.log10((y[c-w//2:c+w//2]**2).mean())
    seam=r(S+len(x)-S if False else S+(len(x)-S)//2); mids=[r(S+int(f*S)) for f in (.4,.55,.7,.85)]
    print(n,"seam %.1f"%seam,"mid",np.round(mids,1),"peak %.2f"%abs(y).max())
