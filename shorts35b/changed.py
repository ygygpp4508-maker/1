# 두 beats.py 를 비교해 다시 그려야 할 장면 번호를 냄. usage: python changed.py <old beats.py> [추가로 바뀐 소품 이름들]
import re, sys
def load(p):
    s = open(p, encoding="utf8").read(); i = s.index("BEATS = [")
    C = dict(re.findall(r"(?m)^([A-Z][A-Z0-9_]*) = (.*?)(?:\s{3,}#.*)?$", s[:i])); return C, re.split(r"(?m)^(?=    B\()", s[i:])[1:]
(c0, a), (c1, b) = load(sys.argv[1]), load("beats.py")
bad = {k for k in c1 if c0.get(k) != c1[k]} | set(sys.argv[2:])
strip = lambda t: re.sub(r"(?m)^\s+#.*$", "", re.sub(r",?\s*sfx=\[.*", "", t, flags=re.S)).strip()
print(*[i for i, (x, y) in enumerate(zip(a, b)) if strip(x) != strip(y) or any(re.search(r"\b%s\b" % k, y) for k in bad)])
print("changed consts", bad, len(a), len(b), file=sys.stderr)
