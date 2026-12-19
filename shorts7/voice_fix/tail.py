import numpy as np,soundfile as sf,sys
sys.path.insert(0,'/home/user/repo/shorts7')
from story import LINES
def tailr(x,sr):
    h=int(0.03*sr); env=np.array([np.sqrt((x[k:k+h]**2).mean()) for k in range(0,len(x)-h,h)])
    v=np.where(env>0.01)[0]; last=v[-1]
    return float(env[last]/env.max()), float(env[max(0,last-1)]/env.max())
if __name__=='__main__':
    for i,L in enumerate(LINES):
        x,sr=sf.read('/tmp/vo7c/line_%02d.wav'%i,dtype='float32')
        a,b=tailr(x,sr); flag='ABRUPT' if a>0.2 else ''
        print(i,round(a,2),round(b,2),L['spk'],L['tts'][-12:],flag)
