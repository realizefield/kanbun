"use strict";
const STORE = "kanbun-goi-v1";
const $ = (id) => document.getElementById(id);
const shuffle = (a) => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
const pick = (a, n) => shuffle(a).slice(0, n);
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
let rec = {};
try { rec = JSON.parse(localStorage.getItem(STORE) || "{}"); } catch (e) { rec = {}; }
const save = () => { try { localStorage.setItem(STORE, JSON.stringify(rec)); } catch (e) {} };
const R = (id) => rec[id] || (rec[id] = {c: 0, m: false, w: 0});
const known = (id) => !!(rec[id] && rec[id].m);

let setKey = "wakan";
const S = () => SETS[setKey];
const items = () => S().items;

function meter() {
  const n = items().length, k = items().filter((d) => known(d.id)).length;
  $("m-num").textContent = `${k} ／ ${n}`;
  $("m-bar").style.width = (n ? k / n * 100 : 0) + "%";
}

// ---------- 4択 ----------
let quiz = [], qi = 0, score = 0, misses = [], answered = false, newlyKnown = 0;
function startPanel() {
  const left = items().filter((d) => !known(d.id));
  const box = $("quiz-start");
  $("quiz-run").hidden = true; $("quiz-result").hidden = true; box.hidden = false;
  if (!left.length) {
    box.innerHTML = `<h2>${S().name}　4択問題</h2><p style="font-weight:700;color:var(--ok)">🎉 全部「覚えた」になりました！</p><p>ときどき全部の語から復習しましょう。</p><button class="action primary" id="go-all">全部の語から10問</button>`;
    $("go-all").onclick = () => startQuiz(true);
    return;
  }
  const n = Math.min(10, left.length);
  box.innerHTML = `<h2>${S().name}　4択問題</h2><p>まだ覚えていない語が <b>${left.length}語</b> あります。その中から <b>${n}問</b> 出ます（前にまちがえた語が先に出ます）。</p><button class="action primary" id="go">はじめる</button>　<button class="action" id="go-all">全部の語から10問</button>`;
  $("go").onclick = () => startQuiz(false);
  $("go-all").onclick = () => startQuiz(true);
}
function makeQ(item) {
  const all = items();
  const others = all.filter((d) => d.id !== item.id);
  const same = item.c ? others.filter((d) => d.c === item.c) : [];
  const pool = (k, n) => { const s = pick(same, n); const rest = pick(others.filter((d) => !s.includes(d)), n); return s.concat(rest).slice(0, n); };
  const types = setKey === "wakan" ? ["kan", "kan", "word"] : ["mean", "word", "yomi"];
  const t = types[Math.floor(Math.random() * types.length)];
  const head = `<span class="big han">${esc(item.k)}</span>`;
  if (t === "kan") {
    const opts = shuffle([item.m, item.g].concat(pick(others, 2).map((d) => d.m)));
    return {item, prompt: `漢文での意味はどれ？${head}<span class="yomi">（${esc(item.y)}）</span>`, opts, ans: item.m,
      explain: `「${item.k}」は漢文では「${item.m}」。現代語の「${item.g}」とはちがいます。`};
  }
  if (t === "word") {
    const ds = setKey === "wakan" ? pick(others, 3) : pool("k", 3);
    return {item, prompt: `「${esc(item.m)}」という意味の語はどれ？`, opts: shuffle([item].concat(ds)).map((d) => d.k), ans: item.k, big: true,
      explain: `「${item.m}」は「${item.k}（${item.y}）」。`};
  }
  if (t === "mean") {
    return {item, prompt: `意味はどれ？${head}<span class="yomi">（${esc(item.y)}）</span>`, opts: shuffle([item].concat(pool("m", 3))).map((d) => d.m), ans: item.m,
      explain: `「${item.k}（${item.y}）」は「${item.m}」。`};
  }
  const ys = [...new Set(others.map((d) => d.y))].filter((y) => y !== item.y);
  return {item, prompt: `読み方はどれ？${head}`, opts: shuffle([item.y].concat(pick(ys, 3))), ans: item.y,
    explain: `「${item.k}」は「${item.y}」と読みます。意味は「${item.m}」。`};
}
function startQuiz(all) {
  let list;
  if (all) list = pick(items(), 10);
  else {
    const left = items().filter((d) => !known(d.id));
    const missed = shuffle(left.filter((d) => R(d.id).w > 0)), fresh = shuffle(left.filter((d) => !(R(d.id).w > 0)));
    list = missed.concat(fresh).slice(0, 10);
    list = shuffle(list);
  }
  quiz = list.map(makeQ); qi = 0; score = 0; misses = []; newlyKnown = 0;
  $("quiz-start").hidden = true; $("quiz-result").hidden = true; $("quiz-run").hidden = false;
  showQ();
}
function showQ() {
  const q = quiz[qi]; answered = false;
  $("q-bar").style.width = (qi / quiz.length * 100) + "%";
  $("q-no").textContent = `第${qi + 1}問 ／ ${quiz.length}問`;
  $("q-prompt").innerHTML = q.prompt;
  $("q-feedback").textContent = ""; $("q-feedback").className = ""; $("q-next").hidden = true;
  const box = $("q-choices"); box.replaceChildren();
  q.opts.forEach((o) => {
    const b = document.createElement("button"); b.type = "button";
    b.innerHTML = q.big ? `<span class="big han">${esc(o)}</span>` : esc(o);
    b.onclick = () => answer(b, o);
    box.append(b);
  });
}
function answer(btn, o) {
  if (answered) return; answered = true;
  const q = quiz[qi], r = R(q.item.id), ok = o === q.ans;
  [...$("q-choices").children].forEach((b, i) => { b.disabled = true; if (q.opts[i] === q.ans) b.classList.add("correct"); });
  const fb = $("q-feedback");
  if (ok) {
    score++; r.c++;
    let tail = "";
    if (!r.m && r.c >= 2) { r.m = true; newlyKnown++; tail = "「覚えた」になりました！ 次からは出ません。"; }
    else if (!r.m) tail = "あと1回正解で「覚えた」になります。";
    fb.className = "ok"; fb.innerHTML = `⭕ 正解！ ${tail}<small>${esc(q.explain)}</small>`;
  } else {
    btn.classList.add("wrong"); r.c = 0; r.m = false; r.w++;
    misses.push(q);
    fb.className = "ng"; fb.innerHTML = `❌ ざんねん。<small>${esc(q.explain)}</small>`;
  }
  save(); meter();
  $("q-next").hidden = false; $("q-next").textContent = qi + 1 < quiz.length ? "次へ" : "結果を見る"; $("q-next").focus();
}
$("q-next").onclick = () => { qi++; if (qi < quiz.length) showQ(); else showResult(); };
function showResult() {
  $("quiz-run").hidden = true;
  const r = $("quiz-result"); r.hidden = false;
  const left = items().filter((d) => !known(d.id)).length;
  r.innerHTML = `<h2>結果</h2><p class="score">${score} ／ ${quiz.length}</p>` +
    `<p style="text-align:center;font-weight:700">今回「覚えた」になった語：${newlyKnown}語　／　まだ覚えていない語：${left}語</p>` +
    (misses.length ? "<h3>まちがえた語（一覧表でもう一度確認しよう）</h3><ul>" + misses.map((m) => `<li><b class="han">${esc(m.item.k)}</b>（${esc(m.item.y)}）　${esc(m.explain)}</li>`).join("") + "</ul>" : "") +
    `<p><button class="action primary" id="again">${left ? "覚えていない語でもう一度" : "もどる"}</button></p>`;
  $("again").onclick = () => left ? startQuiz(false) : startPanel();
  renderList();
}

// ---------- 一覧 ----------
function rowsHTML(list, forPrint) {
  const w = setKey === "wakan";
  const head = w ? `<tr>${forPrint ? "" : '<th class="chk">覚えた</th>'}<th>語（読み）</th><th>漢文での意味</th><th>現代語の意味</th><th class="ex">例</th></tr>`
                 : `<tr>${forPrint ? "" : '<th class="chk">覚えた</th>'}<th>語（読み）</th><th>意味</th></tr>`;
  const body = list.map((d) => {
    const k = known(d.id);
    const chk = forPrint ? "" : `<td class="chk"><input type="checkbox" data-id="${d.id}" ${k ? "checked" : ""} aria-label="${esc(d.k)}を覚えた"></td>`;
    const word = `<td class="k han">${esc(d.k)}<small>${esc(d.y)}</small></td>`;
    return w ? `<tr class="${k && !forPrint ? "done" : ""}">${chk}${word}<td class="kan hide">${esc(d.m)}</td><td>${esc(d.g)}</td><td class="ex han">${esc(d.ex)}</td></tr>`
             : `<tr class="${k && !forPrint ? "done" : ""}">${chk}${word}<td class="kan hide">${esc(d.m)}</td></tr>`;
  }).join("");
  return `<table class="table"><thead>${head}</thead><tbody>${body}</tbody></table>`;
}
function grouped(list, forPrint) {
  if (setKey === "wakan") return rowsHTML(list, forPrint);
  const cats = [...new Set(list.map((d) => d.c))];
  return cats.map((c) => `<h3>${esc(c)}</h3>` + rowsHTML(list.filter((d) => d.c === c), forPrint)).join("");
}
function renderList() {
  let list = items();
  if ($("only-left").checked) list = list.filter((d) => !known(d.id));
  const box = $("list");
  box.className = $("sheet").checked ? "sheet" : "";
  $("sheet-note").hidden = !$("sheet").checked;
  box.innerHTML = list.length ? grouped(list, false) : '<p style="font-weight:700;color:var(--ok)">覚えていない語はありません。🎉</p>';
  if (!$("sheet").checked) box.querySelectorAll("td.hide").forEach((t) => t.classList.remove("hide"));
  box.querySelectorAll("td.hide").forEach((t) => t.onclick = () => t.classList.remove("hide"));
  box.querySelectorAll("input[data-id]").forEach((c) => c.onchange = () => {
    const r = R(c.dataset.id); r.m = c.checked; r.c = c.checked ? 2 : 0; save(); meter(); renderList();
  });
}
["only-left", "sheet"].forEach((id) => $(id).onchange = renderList);
$("reset").onclick = () => {
  if (!window.confirm(`${S().name}の「覚えた」記録を消して、はじめからにしますか？`)) return;
  items().forEach((d) => delete rec[d.id]); save(); meter(); renderList(); startPanel();
};
function doPrint(kind) {
  const list = items();
  $("print-list-sec").innerHTML = `<h2>${S().name}　一覧表</h2>` + grouped(list, true);
  const blank = (d) => `<tr><td class="k han">${esc(d.k)}<small>${esc(d.y)}</small></td><td style="height:34px;width:70%"></td></tr>`;
  $("print-test-sec").innerHTML = `<h2>${S().name}　確認テスト</h2><p>名前（　　　　　　　　）　次の語の${setKey === "wakan" ? "漢文での" : ""}意味を書きましょう。</p>` +
    `<table class="table"><thead><tr><th>語（読み）</th><th>意味</th></tr></thead><tbody>${shuffle(list).map(blank).join("")}</tbody></table>`;
  $("print-list-sec").style.display = kind === "list" ? "block" : "none";
  $("print-test-sec").style.display = kind === "test" ? "block" : "none";
  window.print();
}
$("print-list").onclick = () => doPrint("list");
$("print-test").onclick = () => doPrint("test");

// ---------- タブ ----------
document.querySelectorAll(".sets button").forEach((b) => b.onclick = () => {
  setKey = b.dataset.set;
  document.querySelectorAll(".sets button").forEach((x) => x.setAttribute("aria-selected", String(x === b)));
  $("set-note").textContent = S().note; meter(); startPanel(); renderList();
  try { history.replaceState(null, "", "#" + setKey); } catch (e) {}
});
const views = {quiz: "view-quiz", list: "view-list"};
Object.keys(views).forEach((name) => $("tab-" + name).onclick = () => {
  Object.keys(views).forEach((n) => { $(views[n]).hidden = n !== name; $("tab-" + n).setAttribute("aria-selected", String(n === name)); });
});
const start = location.hash.replace("#", "");
(document.querySelector(`.sets button[data-set="${SETS[start] ? start : "wakan"}"]`)).click();
