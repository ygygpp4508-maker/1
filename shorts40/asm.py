import json,shutil,os
import story
mp={int(k):v for k,v in json.load(open('/tmp/vmap.json')).items()}
os.makedirs('/tmp/v40',exist_ok=True)
for i in range(1,len(story.LINES)+1):
    for c in ('/tmp/v40d/line_%02d.wav'%i,'/tmp/v40c/line_%02d.wav'%i if i not in mp and i in(5,) else '', '/tmp/v40b/line_%02d.wav'%mp[i] if i in mp else ''):
        if c and os.path.exists(c): shutil.copy(c,'/tmp/v40/line_%02d.wav'%i); break
    else: print('missing',i,story.LINES[i-1]['cap'])
