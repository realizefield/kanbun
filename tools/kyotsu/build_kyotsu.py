# 共通テスト演習編をつくる:  python3 build_kyotsu.py
#   → ../../kyotsu.html（Web版）
#   → OUT/kyotsu-mondai.html, OUT/kyotsu-kaitou.html（印刷用。pdf.sh でPDFにする）
import json, os, re, sys, random, html
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from kyotsu_data import SETS  # noqa: E402
from kparse import parse, kudashi, segment, E  # noqa: E402
sys.path.insert(0, os.path.join(HERE, "..", "..", "practice", "tools"))
from engine import CSS, chunks  # noqa: E402

OUT = os.environ.get("KOUT", "/home/user/kout")
LESSONS = os.path.normpath(os.path.join(HERE, "..", ".."))
NUM = "①②③④⑤⑥⑦⑧⑨"
SERIES = "漢文 はじめから　共通テスト演習編"
VERT = {"「": "﹁", "」": "﹂", "『": "﹃", "』": "﹄"}


def labtxt(l): return NUM[int(l) - 1] if l.isdigit() else f"（{l}）"


# ---------------------------------------------------------------- データの準備
def prepare():
    out = []
    for s in SETS:
        s = json.loads(json.dumps(s, ensure_ascii=False))
        labs = []
        for t in s["texts"]:
            t["cells"] = parse(t.pop("text"), t.get("poem"))
            t["kd"] = kudashi(t["cells"], True)
            t["kd_plain"] = kudashi(t["cells"], False)
            labs += [c["ulab"] for c in t["cells"] if "ulab" in c]
        assert len(labs) == len(set(labs)), (s["no"], labs)
        # 設問が指す傍線部が本文にあるか
        for q in s["qs"]:
            for m in re.findall(r"傍線部([①-⑨])", q["q"]):
                assert str(NUM.index(m) + 1) in labs, (s["no"], q["q"])
            for m in re.findall(r"部（([ア-ン])）", q["q"]):
                assert m in labs, (s["no"], q["q"])
            assert len(q["o"]) == 5 and len(set(q["o"])) == 5, (s["no"], q["q"])
        # 正解の位置をそろえて散らす（①〜⑤がほぼ同じ回数になるように）
        qs = []
        for i, q in enumerate(s["qs"]):
            pos = (s["no"] * 2 + i * 3) % 5
            rest = q["o"][1:]
            random.Random(s["no"] * 31 + i * 7).shuffle(rest)
            o = rest[:pos] + [q["o"][0]] + rest[pos:]
            qs.append({**q, "o": o, "a": pos})
        s["qs"] = qs
        out.append(s)
    pos = [q["a"] for s in out for q in s["qs"]]
    print("answer positions", {k + 1: pos.count(k) for k in range(5)}, "questions", len(pos))
    return out


# ---------------------------------------------------------------- Web版
def build_web(D):
    base = open(os.path.join(HERE, "..", "enshu_tpl.html"), encoding="utf-8").read()
    base = base[base.index("<style>") + 7:base.index("@media print{")]
    web = []
    for s in D:
        w = {k: v for k, v in s.items()}
        w["texts"] = [{k: v for k, v in t.items() if k != "kd_plain"} for t in s["texts"]]
        web.append(w)
    tpl = open(os.path.join(HERE, "kyotsu_tpl.html"), encoding="utf-8").read()
    h = tpl.replace("/*__BASE_CSS__*/", base).replace("/*__DATA__*/", "const SETS = " + json.dumps(web, ensure_ascii=False) + ";")
    dst = os.path.join(LESSONS, "kyotsu.html")
    open(dst, "w", encoding="utf-8").write(h)
    print("wrote", dst, len(h))


# ---------------------------------------------------------------- 印刷版（縦書き）
def column(cells, h, rng):
    f = h * 0.66
    W = h * 1.36
    parts = []
    for i in range(*rng):
        c = cells[i]
        for ch in c.get("pre", ""):
            parts.append(f'<div class="kc" style="height:{h*0.55:.2f}mm;width:{W:.2f}mm"><span class="g" style="font-size:{f:.2f}mm;line-height:{h*0.55:.2f}mm;left:{h*0.30:.2f}mm;width:{h*0.72:.2f}mm">{VERT.get(ch, ch)}</span></div>')
        x = [f'<div class="kc" style="height:{h:.2f}mm;width:{W:.2f}mm">']
        if c.get("box"):
            x.append(f'<span class="g bx" style="font-size:{f*0.7:.2f}mm;line-height:{f:.2f}mm;left:{h*0.26:.2f}mm;width:{h*0.8:.2f}mm;height:{h*0.9:.2f}mm">{E(c["c"])}</span>')
        else:
            x.append(f'<span class="g" style="font-size:{f:.2f}mm;line-height:{f:.2f}mm;left:{h*0.30:.2f}mm;width:{h*0.72:.2f}mm">{E(c["c"])}</span>')
        o, rb = c.get("o", ""), c.get("r", "")
        fs = h * (0.25 if len(o) <= 3 else 0.21)
        rf = h * 0.24
        need = len(rb) * rf + len(o) * fs
        if need > h * 1.02:
            k = h * 1.02 / need; rf *= k; fs *= k
        if rb:
            x.append(f'<span class="rb" style="font-size:{rf:.2f}mm;top:0;left:{h*1.03:.2f}mm">{E(rb)}</span>')
        if o:
            x.append(f'<span class="o" style="font-size:{fs:.2f}mm;top:{(len(rb)*rf if rb else h*0.06):.2f}mm;left:{h*1.03:.2f}mm">{E(o)}</span>')
        if c.get("o2"):
            x.append(f'<span class="o2" style="font-size:{h*0.23:.2f}mm;top:{h*0.05:.2f}mm;left:{h*0.03:.2f}mm">{E(c["o2"])}</span>')
        if c.get("k"):
            x.append(f'<span class="k" style="font-size:{h*0.26:.2f}mm;left:{h*0.05:.2f}mm">{E(c["k"])}</span>')
        if c.get("join"):
            x.append(f'<span class="jn" style="left:{h*0.655:.2f}mm;height:{h*0.16:.2f}mm;bottom:{-h*0.08:.2f}mm"></span>')
        u = c.get("u")
        if u:
            nx = cells[i + 1] if i + 1 < len(cells) else {}
            full = c.get("p") and nx.get("u") == u
            hh = h if (full or not c.get("p")) else h * 0.8
            if u.isdigit():
                x.append(f'<span style="position:absolute;left:{h*1.40:.2f}mm;top:0;width:.3mm;height:{hh:.2f}mm;background:#1b2b31"></span>')
            else:
                x.append(f'<span style="position:absolute;left:{h*1.38:.2f}mm;top:0;width:.9mm;height:{hh:.2f}mm;border-left:.25mm solid #1b2b31;border-right:.25mm solid #1b2b31"></span>')
        if c.get("ulab"):
            l = c["ulab"]
            if l.isdigit():
                x.append(f'<span style="position:absolute;left:{h*1.47:.2f}mm;top:0;font-size:{max(2.6,h*0.36):.2f}mm;line-height:1;font-weight:700;font-family:sans-serif">{NUM[int(l)-1]}</span>')
            else:
                x.append(f'<span style="position:absolute;left:{h*1.47:.2f}mm;top:0;font-size:{max(2.4,h*0.3):.2f}mm;line-height:1.05;font-weight:700;writing-mode:vertical-rl;font-family:sans-serif">（{l}）</span>')
        p = c.get("p", "")
        pp = "".join(ch for ch in p if ch in "、。")
        if pp:
            x.append(f'<span class="pu" style="font-size:{h*0.5:.2f}mm;left:{h*0.95:.2f}mm">{E(pp)}</span>')
        x.append('</div>')
        parts.append("".join(x))
        for ch in p:
            if ch in VERT:
                parts.append(f'<div class="kc" style="height:{h*0.55:.2f}mm;width:{W:.2f}mm"><span class="g" style="font-size:{f:.2f}mm;line-height:{h*0.5:.2f}mm;left:{h*0.30:.2f}mm;width:{h*0.72:.2f}mm">{VERT[ch]}</span></div>')
    return '<div class="kcol">' + "".join(parts) + '</div>'


def colsplit(cells, per, poem):
    if poem:
        out, a = [], 0
        for i, c in enumerate(cells):
            if c.get("br"): out.append((a, i + 1)); a = i + 1
        if a < len(cells): out.append((a, len(cells)))
        return out
    return chunks(cells, per)


def honbun(t, H, W, hmax=9.0):
    cells = t["cells"]
    best = None
    for h in [x / 10 for x in range(int(hmax * 10), 40, -1)]:
        extra = sum(len(c.get("pre", "")) + sum(1 for ch in c.get("p", "") if ch in VERT) for c in cells)
        per = int(H / h) - 1 - (1 if extra else 0)
        if per < 5: continue
        cs = colsplit(cells, per, t.get("poem"))
        if t.get("poem") and max(b - a for a, b in cs) * h * 1.1 > H: continue
        if len(cs) * h * 1.91 <= W: best = (h, cs); break
    h, cs = best
    gap = h * 0.55 if not t.get("poem") else h * 1.0
    inner = "".join(column(cells, h, r) for r in cs)
    return f'<div style="display:flex;flex-direction:row-reverse;gap:{gap:.2f}mm;align-items:flex-start;justify-content:flex-start">{inner}</div>', h


PCSS = r"""
@page{size:A4;margin:11mm 12mm 12mm}
body{font-size:3.6mm;line-height:1.7}
.sheet{break-before:page}
.sheet:first-child{break-before:auto}
.ph{display:flex;align-items:flex-end;gap:3mm;border-bottom:.6mm solid #7a3b69;padding-bottom:1.4mm;margin-bottom:2.4mm}
.ph .no{background:#7a3b69;color:#fff;font-weight:900;border-radius:2mm;padding:.5mm 2.4mm;font-size:4mm;white-space:nowrap}
.ph .tt{font-weight:900;font-size:4.6mm;line-height:1.2;flex:1}
.ph .tt small{display:block;font-size:2.9mm;color:#5a6f76;font-weight:700}
.ph .nm{font-size:3.2mm;white-space:nowrap}
.ph .nm span{display:inline-block;border-bottom:.3mm solid #33454b;width:32mm}
.ph .sc{border:.4mm solid #7a3b69;border-radius:1.5mm;padding:.5mm 3mm;font-weight:900;font-size:3.6mm;white-space:nowrap}
.ld{font-size:3.6mm;font-weight:700;margin:0 0 2mm;line-height:1.65}
.hb{border:.35mm solid #9fb3ad;border-radius:2mm;padding:3mm 2mm 3mm;display:flex;justify-content:center;margin:0 0 2mm;break-inside:avoid;background:#fff}
.tl{font-family:"NSJ",serif;font-weight:700;font-size:4mm;margin:1.5mm 0 1mm}
.cutp{text-align:center;font-weight:700;color:#5a6f76;margin:0 0 1mm}
.nts{list-style:none;padding:0;margin:0 0 2mm;columns:2;column-gap:6mm;font-size:3.2mm;line-height:1.55}
.nts li{break-inside:avoid;margin:0 0 .6mm}
.nts b{font-family:"NSJ",serif;font-weight:700;margin-right:1mm}
.nts li::before{content:"（注）";color:#5a6f76;font-size:2.8mm}
.kc .g.bx{border:.35mm solid #1b2b31;font-family:"ZMG";font-weight:700;display:flex;align-items:center;justify-content:center}
.kc .o,.kc .o2,.kc .k,.kc .rb{color:#1b2b31}
.kc .rb{color:#5b6b70}
.pq{break-inside:avoid;margin:0 0 4mm;font-size:3.7mm;line-height:1.7}
.pq .qh{font-weight:700}
.pq .qh b{display:inline-block;background:#7a3b69;color:#fff;border-radius:1mm;padding:0 2mm;margin-right:2mm;font-weight:900}
.pq .tg{font-size:2.8mm;color:#7a3b69;border:.25mm solid #7a3b69;border-radius:1mm;padding:0 1.2mm;margin-right:1.5mm;font-weight:700}
.pq .dl{white-space:pre-wrap;background:#fbf6ee;border-left:1mm solid #e0a526;padding:1.2mm 3mm;margin:1.2mm 0 1.2mm 4mm;font-size:3.5mm;line-height:1.75}
.pq ol{list-style:none;padding:0;margin:1mm 0 0 4mm}
.pq ol li{display:flex;gap:1.6mm;margin:0 0 .6mm}
.pq ol li .n{flex:0 0 5mm;font-weight:700}
.pq .ab{display:inline-block;border:.35mm solid #33454b;border-radius:1mm;width:12mm;height:7mm;vertical-align:middle;margin-left:3mm}
.km{font-size:.62em;vertical-align:sub;margin:0 .2mm;font-weight:700}
.han{font-family:"NSJ",serif;font-weight:500}
ruby rt{font-family:"ZMG";color:#5b6b70;font-size:.5em}
.ans{width:100%;border-collapse:collapse;margin:0 0 3mm;font-size:3.6mm}
.ans th,.ans td{border:.3mm solid #b9a3b4;padding:.8mm 2mm;text-align:center}
.ans th{background:#f3e8f0;color:#7a3b69}
.ans td.r{color:#c62a3a;font-weight:900;font-size:4.4mm}
h4{font-size:3.9mm;margin:3mm 0 1.2mm;color:#7a3b69;font-weight:900;break-after:avoid}
.ex{margin:0 0 2mm;font-size:3.45mm;line-height:1.7;break-inside:avoid}
.ex b.r{color:#c62a3a}
.kdp{font-family:"NSJ",serif;font-weight:500;font-size:3.8mm;line-height:2.15;margin:0 0 1mm}
.yk{font-size:3.45mm;line-height:1.8;margin:0 0 1mm}
.pt{width:100%;border-collapse:collapse;font-size:3.3mm}
.pt th,.pt td{border:.3mm solid #cfd9d6;padding:.6mm 1.6mm}
.pt th{background:#f3e8f0;color:#7a3b69}
.cv{height:265mm;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center}
.cv h1{font-size:11mm;color:#7a3b69;margin:4mm 0;font-weight:900}
.cv table{border-collapse:collapse;margin-top:8mm;font-size:4mm;text-align:left}
.cv td{padding:1.2mm 4mm;border-bottom:.3mm solid #ddd}
"""


def kmh(s): return re.sub(r"\[([^\]]+)\]", r'<span class="km">\1</span>', E(s))


def phead(s, label, score=True):
    return (f'<div class="ph"><span class="no">演習{s["no"]}</span><div class="tt"><small>{E(SERIES)}</small>{E(s["title"])}　<span style="font-size:3.4mm;color:#5a6f76">{E(s["src"])}</span>　<span style="font-size:3.4mm;color:#7a3b69">{E(label)}</span></div>'
            + (f'<div class="nm">名前<span></span></div><div class="sc">目標{s["time"]}分　　／{len(s["qs"])}</div>' if score else '') + '</div>')


def mondai(D):
    pages = []
    rows = "".join(f'<tr><td>演習{s["no"]}</td><td class="han" style="font-size:4.4mm">{E(s["title"])}</td><td>{E(s["src"])}</td><td>{E(s["genre"])}</td><td>{len(s["qs"])}問・{s["time"]}分</td></tr>' for s in D)
    pages.append(f'<section class="sheet cv"><div style="font-size:4.5mm;color:#5a6f76;font-weight:700">漢文 はじめから</div><h1>共通テスト演習編</h1><div style="font-size:4.4mm;font-weight:700">問題</div><table>{rows}</table>'
                 '<p style="margin-top:10mm;font-size:3.6mm;line-height:1.9;text-align:left">・選択肢は①〜⑤の5つです。最も適当なものを一つ選び、解答欄に番号を書きましょう。<br>・読みにくい字には読み仮名をつけています（灰色のひらがな）。<br>・解答と解説は別冊「解答・解説」にあります。</p>'
                 '<div style="margin-top:12mm;font-size:4.2mm">名前<span style="display:inline-block;width:70mm;border-bottom:.3mm solid #333"></span></div></section>')
    for s in D:
        body = phead(s, "本文") + f'<p class="ld">{E(s["lead"])}</p>'
        n = len(s["texts"])
        for t in s["texts"]:
            nchar = len(t["cells"])
            if t.get("poem"): H = 70
            elif n == 1: H = 175 if nchar > 160 else 150
            else: H = 120 if nchar > 90 else 80
            hb, h = honbun(t, H, 183, hmax=(9.5 if n == 1 and not t.get("poem") else 8.6))
            if t.get("cont"): body += f'<p class="cutp">{E(t["label"])}</p>'
            elif t["label"]: body += f'<p class="tl">{E(t["label"])}</p>'
            body += f'<div class="hb">{hb}</div>'
            body += '<ul class="nts">' + "".join(f'<li><b>{E(a)}</b>{E(b)}</li>' for a, b in t["notes"]) + '</ul>'
        pages.append(f'<section class="sheet">{body}</section>')
        qh = phead(s, "設問", score=False)
        for i, q in enumerate(s["qs"]):
            qh += (f'<div class="pq"><div class="qh"><b>問{i+1}</b><span class="tg">{E(q["tag"])}</span>{kmh(q["q"])}<span class="ab"></span></div>'
                   + (f'<div class="dl">{E(q["pre"])}</div>' if q.get("pre") else "")
                   + '<ol>' + "".join(f'<li><span class="n">{NUM[j]}</span><span class="{"han" if "[" in o else ""}">{kmh(o)}</span></li>' for j, o in enumerate(q["o"])) + '</ol></div>')
        pages.append(f'<section class="sheet">{qh}</section>')
    return pages


def kaitou(D):
    pages = []
    allrows = "".join(f'<tr><td>演習{s["no"]}　{E(s["title"])}</td>' + "".join(f'<td class="r">{NUM[q["a"]]}</td>' for q in s["qs"]) + "<td></td>" * (7 - len(s["qs"])) + '</tr>' for s in D)
    pages.append(f'<section class="sheet"><div class="ph"><span class="no">解答</span><div class="tt"><small>{E(SERIES)}</small>解答・解説（別冊）</div></div>'
                 f'<h4>正解一覧</h4><table class="ans"><tr><th>演習</th>' + "".join(f'<th>問{i+1}</th>' for i in range(7)) + f'</tr>{allrows}</table>'
                 '<p class="ex">採点のめやす：1問1点。共通テストでは漢文は1題45〜50点（約20分）です。ここでは、目標時間内に全問を解き、まちがえた問題は「解説」と「書き下し文・現代語訳」で根拠を確かめましょう。</p></section>')
    for s in D:
        b = phead(s, "解答・解説", score=False)
        b += '<table class="ans"><tr>' + "".join(f'<th>問{i+1}</th>' for i in range(len(s["qs"]))) + '</tr><tr>' + "".join(f'<td class="r">{NUM[q["a"]]}</td>' for q in s["qs"]) + '</tr></table>'
        b += '<h4>設問の解説</h4>'
        for i, q in enumerate(s["qs"]):
            b += f'<p class="ex"><b>問{i+1}</b>（{E(q["tag"])}）　正解 <b class="r">{NUM[q["a"]]}</b>　{kmh(q["e"])}</p>'
        for t, y in zip(s["texts"], s["yaku"]):
            lab = t["label"] if t["label"] and t["label"] != "（中略）" else ("（中略）のあと" if t.get("cont") else "")
            b += f'<h4>書き下し文{("　" + E(lab)) if lab else ""}</h4><p class="kdp">{t["kd"]}</p>'
            b += f'<h4>現代語訳{("　" + E(lab)) if lab else ""}</h4><p class="yk">{E(y)}</p>'
        b += '<h4>句形・知識のポイント</h4><table class="pt"><tr><th>句形・知識</th><th>読み方</th><th>意味</th><th>復習</th></tr>' + "".join(
            f'<tr><td class="han">{E(p[0])}</td><td class="han">{E(p[1])}</td><td>{E(p[2])}</td><td>{("第" + str(p[3]) + "講") if p[3] else ""}</td></tr>' for p in s["points"]) + '</table>'
        pages.append(f'<section class="sheet">{b}</section>')
    return pages


def main():
    D = prepare()
    build_web(D)
    os.makedirs(OUT, exist_ok=True)
    head = lambda t: f'<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><title>{t}</title><style>{CSS.replace("@page{size:A4;margin:0}", "")}{PCSS}</style></head><body>'
    open(os.path.join(OUT, "kyotsu-mondai.html"), "w", encoding="utf-8").write(head("漢文 共通テスト演習編 問題") + "".join(mondai(D)) + "</body></html>")
    open(os.path.join(OUT, "kyotsu-kaitou.html"), "w", encoding="utf-8").write(head("漢文 共通テスト演習編 解答・解説") + "".join(kaitou(D)) + "</body></html>")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
