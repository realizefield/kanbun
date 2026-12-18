import json, re, sys
T = open("/tmp/kgen/template06.html", encoding="utf-8").read()

def rep(s, old, new, count=1):
    assert old in s, old
    return s.replace(old, new, count)

# ---- shared improvements ----
T = rep(T, '<title>', '<link rel="preconnect" href="https://fonts.googleapis.com">\n<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n<link href="https://fonts.googleapis.com/css2?family=Noto+Serif+JP:wght@600&display=swap" rel="stylesheet">\n<title>')
T = rep(T, '.vertical{display:flex;flex-direction:column;align-items:center;gap:1px;margin:0 auto;width:88px}', '.vertical{display:flex;flex-direction:column;align-items:center;gap:1px;margin:0 auto;width:100px}')
T = rep(T, '.cell{display:block;position:relative;width:88px;height:58px;text-align:center}', '.cell{display:block;position:relative;width:100px;height:58px;text-align:center}')
T = rep(T, 'left:24px;width:40px;font-family:"Yu Mincho","MS Mincho",serif', 'left:32px;width:40px;font-family:"Noto Serif JP","Yu Mincho","Hiragino Mincho ProN","MS Mincho",serif')
T = rep(T, '.mark,.okuri,.rank{', '.mark,.okuri,.okuri2,.rank{')
T = rep(T, '.mark{bottom:5px;left:8px;color:var(--red)}', '.mark{bottom:5px;left:16px;color:var(--red)}\n.okuri2{writing-mode:vertical-rl;left:16px;top:18px;white-space:nowrap;color:var(--blue)}')
T = rep(T, '.rank{top:3px;left:4px;width:19px;', '.rank{top:3px;left:1px;width:15px;')
T = rep(T, '.example{display:grid;grid-template-columns:108px', '.example{display:grid;grid-template-columns:116px')
T = rep(T, '  .vertical .mark{font-size:12px;bottom:3px;left:12px}', '  .vertical .mark{font-size:12px;bottom:2px;left:18px}\n  .vertical .okuri2{top:12px;font-size:11px;left:18px}')
T = rep(T, '  .vertical .okuri{top:16px;font-size:11px;right:12px}', '  .vertical .okuri{top:16px;font-size:11px;right:16px}')
T = rep(T, 'sentence.cells.forEach(([glyph, mark, okuri], index) => {', 'sentence.cells.forEach(([glyph, mark, okuri, okuri2 = ""], index) => {')
T = rep(T, 'span(okuri.length > 2 ? "okuri long" : "okuri", okuri), rank);', 'span(okuri.length > 2 ? "okuri long" : "okuri", okuri), span("okuri2", okuri2), rank);')
T = rep(T, 'okuri && "送り仮名 " + okuri, ', 'okuri && "送り仮名 " + okuri, okuri2 && "二度目の送り仮名 " + okuri2, ')

T = rep(T, '.worksheet{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}', '.worksheet{display:grid;grid-auto-flow:column;grid-auto-columns:1fr;gap:10px}')
exec(open('/tmp/kgen/v3.py', encoding='utf-8').read())
exec(open('/tmp/kgen/v4.py', encoding='utf-8').read())
exec(open('/tmp/kgen/v5.py', encoding='utf-8').read())
MAIN = re.search(r'<main>.*</main>', T, re.S).group(0)
DATA = re.search(r'const example = .*?\n\];\n', T, re.S).group(0)

VOICE_CREDIT = '音声　VOICEVOX:四国めたん'
SCRIPTS = {}
VOICES = json.load(open('/tmp/kgen/voice.json', encoding='utf-8'))
def lesson(no, title, h2, rule, ex_order, ex_reading, ex_note, patterns, tapnote, example, questions, ex_meaning, worknote='', voice=''):
    m = MAIN
    m = rep(m, '漢文の基礎　第6講', f'漢文の基礎　第{no}講')
    m = rep(m, '<h1>再読文字「当・宜・須」</h1>', f'<h1>{title}</h1>')
    m = rep(m, '二度目は「べし」と読む</h2>', f'{h2}</h2>\n  <div class="voice"><button type="button" id="voice-play">▶ 説明を聞く</button><small>{VOICE_CREDIT}</small><small id="voice-msg" role="status"></small></div>')
    m = rep(m, '<p class="rule">当・宜・須は、一度目の読み方がそれぞれ異なります。二度目は、どれも「べし」と読みます。</p>', f'<p class="rule">{rule}</p>')
    m = rep(m, '<strong>① 当（まさに） → ② 学（まなぶ） → ③ 当（べし）</strong>', f'<strong>{ex_order}</strong>')
    m = rep(m, '<p class="reading">書き下し文　当に学ぶべし</p>', '<p class="reading">書き下し文　' + ex_reading + '</p>\n      <p class="reading">意味　' + ex_meaning + '</p>')
    m = re.sub(r'<p>「当」は先に.*?</p>', '<p>' + ex_note + '</p>', m, flags=re.S)
    m = re.sub(r'<ul class="patterns">.*?</ul>', ('<ul class="patterns">\n' + "".join(f'    <li>{p}</li>\n' for p in patterns) + '  </ul>') if patterns else '', m, flags=re.S)
    m = rep(m, '当・宜・須は、読むたびにタップします。', tapnote)
    m = rep(m, '再読文字には二つ番号を書きます。下の線に書き下し文を書きましょう。', worknote + '下の線に、書き下し文と意味を書きましょう。')
    assert len(questions) == 4, (no, len(questions))
    assert all(q.get('meaning') for q in questions), no
    m = rep(m, '第6講　解答', f'第{no}講　解答')
    script = voice or VOICES.get(str(no)) or (f'第{no}講、{title}。' + rule + f'例文は、{ex_reading}。意味は、{ex_meaning}。' + re.sub(r'<[^>]+>', '', ex_note))
    import base64, os
    ap = f'/mnt/project-files/kanbun-lessons/audio/kanbun-{no:02d}.mp3'
    src = ('data:audio/mpeg;base64,' + base64.b64encode(open(ap,'rb').read()).decode()) if os.path.exists(ap) else ''
    d = f'const LESSON_NO = {no};\n' + 'const AUDIO_FILE = "' + src + '";\nconst VOICE_SCRIPT = ' + json.dumps(script, ensure_ascii=False) + ';\n' + 'const example = ' + json.dumps(example, ensure_ascii=False) + ';\nconst questions = [\n' + ",\n".join('  ' + json.dumps(q, ensure_ascii=False) for q in questions) + '\n];\n'
    out = T.replace(MAIN, m).replace(DATA, d)
    out = rep(out, '<title>漢文 第6講　再読文字</title>', f'<title>漢文 第{no}講　{title}</title>')
    return out

L = json.load(open(sys.argv[1], encoding="utf-8"))
for l in L:
    fn = l.pop("file")
    open(fn, "w", encoding="utf-8").write(lesson(**l))
    SCRIPTS[l['no']] = re.search(r'const VOICE_SCRIPT = (.*?);\n', open(fn, encoding='utf-8').read()).group(1)
    print("wrote", fn)

