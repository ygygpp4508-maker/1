# 렌더에 쓴 plan.json 과 지금 plan.json 을 견주어 다시 그릴 장면 번호를 적음: python pdiff.py <old.json> <new.json>
import json, sys
a, b = (json.load(open(p))["beats"] for p in sys.argv[1:3])
nos = lambda x: {k: v for k, v in x.items() if k != "sfx"}
print(" ".join(str(i) for i, (x, y) in enumerate(zip(a, b)) if nos(x) != nos(y)))
