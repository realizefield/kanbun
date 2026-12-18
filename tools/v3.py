# ---- v3: 竪点, 現代語訳, 4問, 書き込み欄 ----
T = rep(T, '.okuri2{', '.word-link{position:absolute;left:51px;top:calc(100% - 8px);height:13px;border-left:2px solid var(--teal);z-index:1;pointer-events:none}\n.okuri2{')
T = rep(T, '  .answer-line{height:24px;border-bottom:1px solid #7b9690;margin:0 6px 8px}', '  .answer-line{height:30px;border-bottom:1px solid #7b9690;margin:0 6px 4px;text-align:left;font-size:9pt;color:#47616a}\n  .word-link{height:11px}')
T = rep(T, 'sentence.cells.forEach(([glyph, mark, okuri, okuri2 = ""], index) => {', 'sentence.cells.forEach(([glyph, mark, okuri, okuri2 = "", joinsNext = false], index) => {')
T = rep(T, 'span("okuri2", okuri2), rank);', 'span("okuri2", okuri2), rank);\n    if (joinsNext) { const link = span("word-link", ""); link.setAttribute("role", "img"); link.setAttribute("aria-label", "竪点"); cell.append(link); }')
T = rep(T, 'feedback.textContent = question.hint;', 'feedback.textContent = question.hint || "返り点をもう一度確かめて、読む順を考えてみましょう。";')
T = rep(T, '"正解！ 書き下し文は「" + question.reading + "」。"', '"正解！ 書き下し文は「" + question.reading + "」。意味は「" + question.meaning.replace(/。$/, "") + "」"')
OLD = '''  const writing = document.createElement("p");
  writing.className = "answer-line";
  section.append(title, line, writing);'''
NEW = '''  const writing = document.createElement("p");
  writing.className = "answer-line";
  writing.textContent = "書き下し文";
  const meaningLine = document.createElement("p");
  meaningLine.className = "answer-line";
  meaningLine.textContent = "意味";
  section.append(title, line, writing, meaningLine);'''
T = rep(T, OLD, NEW)
T = rep(T, "const numbers = [...\"①②③④⑤⑥\"];", "const numbers = [...\"①②③④⑤⑥⑦⑧⑨⑩\"];")
