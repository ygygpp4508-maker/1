import sys, glob, json, numpy as np, soundfile as sf, sherpa_onnx
M="/root/.cache/huggingface/hub/models--csukuangfj--sherpa-onnx-sense-voice-zh-en-ja-ko-yue-2024-07-17/snapshots/2365baeacb507f821a0c8120fcee3d484dba7a07/"
rec=sherpa_onnx.OfflineRecognizer.from_sense_voice(model=M+"model.int8.onnx", tokens=M+"tokens.txt", language="ko", use_itn=False, num_threads=4)
def asr(path_or_wave, sr=None):
    if isinstance(path_or_wave,str):
        w,sr=sf.read(path_or_wave,dtype="float32")
    else: w=path_or_wave
    if w.ndim>1: w=w.mean(1)
    if sr!=16000:
        n=int(len(w)*16000/sr); w=np.interp(np.linspace(0,len(w)-1,n),np.arange(len(w)),w).astype(np.float32)
    w=np.concatenate([np.zeros(4000,np.float32),w,np.zeros(8000,np.float32)])
    s=rec.create_stream(); s.accept_waveform(16000,w); rec.decode_stream(s); return s.result.text
if __name__=="__main__":
    for p in sorted(glob.glob(sys.argv[1]+"/*.wav")): print(p.split("/")[-1], asr(p))
