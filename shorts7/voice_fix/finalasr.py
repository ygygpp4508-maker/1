import json, sys, soundfile as sf
sys.path.insert(0, '/home/user/repo/shorts7')
import tts
x, sr = sf.read('' + sys.argv[1] + '', dtype='float32')
subs = json.load(open('/home/user/eng/bounce/clips/hourglass_world/subs.json'))['subs']
tot = 0
for s in subs:
    seg = x[int((s['t0'] - 0.05) * sr): int((s['t1'] + 0.1) * sr)]
    sc = tts.asr_score(seg, sr, s['text'])
    st = tts._ASR[0].create_stream(); st.accept_waveform(sr, seg); tts._ASR[0].decode_stream(st)
    tot += sc
    print("%02d %.2f | %s | %s" % (s['i'], sc, s['text'], st.result.text), flush=True)
print("avg", tot / len(subs))
