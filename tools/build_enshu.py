# 問題演習編 enshu.html を作る:  python3 build_enshu.py
import json, random, re, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from enshu_data import SETS

PUNCT = set("、。「」『』")

def parse(text):
    cells, i, u = [], 0, None
    text = text.replace(" ", "").replace("\n", "")
    def grab(close):
        nonlocal i
        j = text.index(close, i)
        v = text[i + 1:j]; i = j + 1; return v
    while i < len(text):
        ch = text[i]
        if ch == "[": cells[-1]["k"] = grab("]")
        elif ch == "(": cells[-1]["o"] = grab(")")
        elif ch == "{": cells[-1]["o2"] = grab("}")
        elif ch == "<":
            u = int(text[i + 1]); cells.append({"lab": u}); i += 2
        elif ch == ">": u = None; i += 1
        elif ch == "-": cells[-1]["j"] = 1; i += 1
        else:
            c = {"c": ch}
            if ch in PUNCT: c["p"] = 1
            if u: c["u"] = u
            cells.append(c); i += 1
    return cells

def check(s):
    # 返り点の対応を確かめる（一があれば二、上があれば下など）
    ks = "".join(c.get("k", "") for c in s["cells"])
    for a, b in [("一", "二"), ("上", "下")]:
        assert (a in ks) == (b in ks), (s["no"], a, b)
    labs = [c["lab"] for c in s["cells"] if "lab" in c]
    refs = [int(m) for q in s["qs"] for m in re.findall(r"傍線部([①②③④⑤])", q["q"]) for m in ["①②③④⑤".index(m) + 1]]
    for r in refs: assert r in labs, (s["no"], r)

out = []
for s in SETS:
    s = dict(s)
    s["cells"] = parse(s.pop("text"))
    qs = []
    for i, q in enumerate(s["qs"]):
        idx = list(range(4)); random.Random(s["no"] * 31 + i * 7).shuffle(idx)
        qs.append({**q, "o": [q["o"][k] for k in idx], "a": idx.index(q["a"])})
    s["qs"] = qs
    check(s)
    out.append(s)

pos = [q["a"] for s in out for q in s["qs"]]
print("answer positions", {k: pos.count(k) for k in range(4)})
tpl = open(os.path.join(HERE, "enshu_tpl.html"), encoding="utf-8").read()
html = tpl.replace("/*__DATA__*/", "const SETS = " + json.dumps(out, ensure_ascii=False) + ";")
dst = os.path.join(HERE, "..", "enshu.html")
open(dst, "w", encoding="utf-8").write(html)
print("wrote", os.path.normpath(dst), len(html))
