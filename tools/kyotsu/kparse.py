# 共通テスト演習編の本文パーサ（記法は kyotsu_data.py の先頭を参照）
# 読む順の計算は練習プリントの engine.py（order）を使う。
import os, sys, copy, html
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "practice", "tools"))
from engine import order, hira  # noqa: E402

E = html.escape
CLOSE = "、。」』"
OPEN = "「『"


def parse(text, poem=False):
    s = text.replace(" ", "").replace("\u3000", "").replace("\n", "")
    cells, i, u, first, pre = [], 0, None, None, ""

    def grab(close):
        nonlocal i
        j = s.index(close, i + 1)
        v = s[i + 1:j]
        i = j + 1
        return v

    while i < len(s):
        ch = s[i]
        if ch == "[": cells[-1]["k"] = grab("]")
        elif ch == "(": cells[-1]["o"] = grab(")")
        elif ch == "{": cells[-1]["o2"] = grab("}")
        elif ch == "/": cells[-1]["r"] = grab("/")
        elif ch == "#": cells[-1]["oki"] = True; i += 1
        elif ch == "-": cells[-1]["join"] = True; i += 1
        elif ch == "=":
            j = i + 1
            while j < len(s) and ("\u3041" <= s[j] <= "\u309f" or s[j] == "ー"): j += 1
            cells[-1]["kana"] = s[i + 1:j]; i = j
        elif ch == "<":
            u = s[i + 1]; first = u; i += 2
        elif ch == ">":
            u = None; i += 1
        elif ch in OPEN:
            pre += ch; i += 1
        elif ch in CLOSE:
            cells[-1]["p"] = cells[-1].get("p", "") + ch; i += 1
            if poem and ch in "、。": cells[-1]["br"] = True
        else:
            if ch == "【":
                v = grab("】"); c = {"c": v, "box": True}
            else:
                c = {"c": ch}; i += 1
            if pre: c["pre"] = pre; pre = ""
            if u:
                c["u"] = u
                if first: c["ulab"] = first; first = None
            cells.append(c)
    return cells


def _for_order(cells):
    """開きかっこを直前の字の句読点に移したコピー（engine.order 用）"""
    cc = copy.deepcopy(cells)
    for k, c in enumerate(cc):
        if c.get("pre") and k > 0:
            cc[k - 1]["p"] = cc[k - 1].get("p", "") + c["pre"]
    return cc


def kudashi(cells, ruby=True):
    """書き下し文（ruby=True ならルビつきHTML、False ならプレーン）"""
    cc = _for_order(cells)
    out = cells[0].get("pre", "") if cells and cells[0].get("pre") else ""
    out = E(out) if ruby else out
    for ci, nth in order(cc):
        if ci == "P":
            out += E(nth) if ruby else nth
            continue
        c = cells[ci]
        if nth == 2:
            t = hira(c.get("o2"))
            out += E(t) if ruby else t
        elif "kana" in c:
            out += E(c["kana"]) if ruby else c["kana"]
        else:
            ok = hira(c.get("o", ""))
            if ruby and c.get("r"):
                out += f"<ruby>{E(c['c'])}<rt>{E(c['r'])}</rt></ruby>{E(ok)}"
            else:
                out += (E(c["c"]) + E(ok)) if ruby else c["c"] + ok
    return out


def plain(cells):
    return "".join(c.get("pre", "") + c["c"] + c.get("p", "") for c in cells)


def segment(cells, lab):
    """傍線部 lab の白文"""
    return "".join(c["c"] + c.get("p", "") for c in cells if c.get("u") == lab).rstrip("、。」』")
