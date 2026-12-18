# ---- v5: 目次へのリンク + 進捗の記録 ----
T = rep(T, '<header>\n  <p>漢文の基礎', '<header>\n  <p class="screen-only" style="margin:0 0 6px"><a id="back-index" href="index.html" style="color:var(--teal);font-weight:700">← 目次へもどる</a></p>\n  <p>漢文の基礎')
T = rep(T, '  solved = true;\n  updateRanks();', '  solved = true;\n  saveProgress(questionIndex);\n  updateRanks();')
T = rep(T, 'renderLine(element("example-line"), example, "answer");', '''const PKEY = "kanbun-progress-v1";
function loadProgress() { try { return JSON.parse(localStorage.getItem(PKEY)) || {}; } catch (e) { return {}; } }
function saveProgress(i) {
  try {
    const all = loadProgress(); const k = "k" + String(LESSON_NO).padStart(2, "0");
    const rec = all[k] || {}; const s = new Set(rec.solved || []); s.add(i);
    rec.solved = [...s]; rec.total = questions.length; rec.at = Date.now(); all[k] = rec;
    localStorage.setItem(PKEY, JSON.stringify(all));
  } catch (e) {}
}
element("back-index").href = "index.html#k" + String(LESSON_NO).padStart(2, "0");
renderLine(element("example-line"), example, "answer");''')
T = rep(T, "span(okuri.length > 2 ? \"okuri long\" : \"okuri\", okuri)", "span(okuri.length > 1 ? \"okuri long\" : \"okuri\", okuri)")
