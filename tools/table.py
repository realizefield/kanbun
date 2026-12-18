rows_kaeri = [
 ("レ点","すぐ下の一字から返る","―","不レ知 → 知らず","1","p.13〜14","句法1"),
 ("一・二点","二字以上離れた字に返る","―","読二漢文一 → 漢文を読む","2","p.13〜14","句法2"),
 ("上・下点","一二点をはさんで、さらに上に返る","―","有下読二漢文一者上 → 漢文を読む者有り","3","p.13〜14","句法3"),
 ("一レ点・上レ点","レ点を先に読み、そのあと一（上）点に従う","―","聞二人所一レ言 → 人の言ふ所を聞く","4","p.13〜14","―"),
 ("上・中・下点","上点から中点、下点の順に返る","―","不下以二私情一乱中公法上 → 私情を以て公法を乱さず","7","p.13〜14","句法3"),
 ("竪点（｜）","熟語に返るとき、熟語の最初の字に返り点を付ける","―","慰二労士卒一 → 士卒を慰労す","8","p.13〜14","―"),
]
sanba={"未":"句法7","将":"句法8","且":"句法8","当":"句法9","応":"句法9","宜":"句法10","須":"句法11","猶":"句法12","盍":"句法13"}
rows_sai = [
 ("未","いまダ～ず","まだ～しない","未だ成らず","5"),
 ("将","まさニ～ントす","今にも～しようとする","鳥は将に飛ばんとす","5"),
 ("且","まさニ～ントす","今にも～しようとする","且に死せんとす","9"),
 ("当","まさニ～ベシ","当然～すべきだ","当に学ぶべし","6"),
 ("応","まさニ～ベシ","きっと～だろう","君は応に知るべし","9"),
 ("宜","よろシク～ベシ","～するのがよい","客は宜しく休むべし","6"),
 ("須","すべかラク～ベシ","～する必要がある","須らく明日を待つべし","6"),
 ("猶","なホ～ノごとシ","ちょうど～のようだ","人生は猶ほ夢のごとし","9"),
 ("盍","なんゾ～ざル","どうして～しないのか","盍ぞ帰らざる","9"),
]
css = """
@import url('https://fonts.googleapis.com/css2?family=Noto+Serif+JP:wght@600&display=swap');
:root{--ink:#152d37;--teal:#006453;--line:#9fbfb7;--pale:#eaf6f2}
body{margin:0;color:var(--ink);font-family:"BIZ UDGothic","Yu Gothic",Meiryo,sans-serif;background:#fff}
main{max-width:900px;margin:auto;padding:24px 16px}
header{border-bottom:2px solid var(--teal);margin-bottom:14px}
header p{margin:0;color:var(--teal);font-weight:700}
h1{margin:4px 0 10px;font-size:28px}
h2{font-size:18px;margin:18px 0 6px;color:var(--teal)}
p.note{margin:0 0 8px;font-size:13px}
table{border-collapse:collapse;width:100%;font-size:13px}
th,td{border:1px solid var(--line);padding:5px 6px;vertical-align:middle}
th{background:var(--pale);font-weight:700;white-space:nowrap}
td.k{font-family:"Noto Serif JP","Yu Mincho","Hiragino Mincho ProN",serif;font-size:22px;text-align:center;white-space:nowrap}
td.c,td.n{text-align:center;white-space:nowrap}
td.box{text-align:center;font-size:18px}
@page{size:A4;margin:12mm}
@media print{main{padding:0;max-width:none}table{font-size:9.5pt}th,td{padding:3px 5px}td.k{font-size:18px}h1{font-size:22px}h2{margin:10px 0 4px}h2{break-after:avoid}tr{break-inside:avoid}}
"""
def tr(cells, classes):
    return "<tr>" + "".join(f'<td class="{c}">{v}</td>' for v, c in zip(cells, classes)) + "</tr>\n"
html = f"""<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>句形一覧表①　返り点・再読文字</title><style>{css}</style></head><body><main>
<header><p>江原予備校　漢文　句形一覧表①</p><h1>返り点・再読文字</h1></header>
<p class="note">覚えたら「覚えた」の欄に○をつけましょう。「講」は授業プリントの番号、「必携」は『漢文必携』のページ、「三羽本」は三羽先生の参考書の句法番号です。</p>
<h2>Ⅰ　返り点</h2>
<table><thead><tr><th>No.</th><th>返り点</th><th>きまり</th><th>例（白文 → 書き下し文）</th><th>講</th><th>必携</th><th>三羽本</th><th>覚えた</th></tr></thead><tbody>
"""
for i,(n,rule,_,ex,lec,hk,mw) in enumerate(rows_kaeri,1):
    html += tr([i,n,rule,ex,lec,hk,mw,"□"],["n","c","","","c","c","c","box"])
html += """</tbody></table>
<h2>Ⅱ　再読文字</h2>
<p class="note">一度目は右下の送り仮名、二度目は左下の送り仮名で読みます。書き下し文では、二度目の読み（ず・す・べし・ごとし・ざる）はひらがなで書きます。</p>
<table><thead><tr><th>No.</th><th>字</th><th>読み</th><th>意味</th><th>例（書き下し文）</th><th>講</th><th>必携</th><th>三羽本</th><th>覚えた</th></tr></thead><tbody>
"""
for i,(k,yomi,imi,ex,lec) in enumerate(rows_sai,7):
    html += tr([i,k,yomi,imi,ex,lec,"p.20〜21",sanba[k],"□"],["n","k","c","","","c","c","c","box"])
html += "</tbody></table></main></body></html>"
open("/mnt/project-files/kanbun-lessons/kukei-ichiran-01.html","w",encoding="utf-8").write(html)
