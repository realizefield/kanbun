# ---- v4: 音声説明ボタン + ポップ説明 ----
T = rep(T, '.patterns{', '''.voice{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin:0 0 12px}
.voice button{padding:6px 14px;border-radius:999px;border:1px solid var(--teal);background:var(--teal);color:#fff;font-weight:700}
.voice button.stop{background:#fff;color:var(--teal)}
.voice small{color:var(--muted)}
.tip-hint{font-size:13px;color:var(--muted);margin:4px 0 0}
#example-line .cell{cursor:pointer;border-radius:10px}
#example-line .cell:hover,#example-line .cell.active{background:var(--pale);outline:2px solid var(--teal)}
.pop{position:fixed;z-index:20;max-width:300px;background:#fff;border:2px solid var(--teal);border-radius:14px;padding:12px 14px 10px;box-shadow:0 8px 24px rgba(0,60,50,.18);font-size:14px;line-height:1.6;animation:popin .18s ease-out}
.pop h3{margin:0 0 6px;font-size:16px;color:var(--teal)}
.pop ul{margin:0;padding-left:1.1em}
.pop li{margin:2px 0}
.pop .close{position:absolute;top:4px;right:8px;border:0;background:none;font-size:18px;color:var(--muted)}
@keyframes popin{from{transform:scale(.85);opacity:0}to{transform:scale(1);opacity:1}}
.patterns{''')
T = rep(T, '  .screen-only{display:none!important}', '  .screen-only,.voice,.tip-hint,.pop{display:none!important}')
T = rep(T, '<div id="example-line" class="vertical"></div>', '<div><div id="example-line" class="vertical"></div><p class="tip-hint">漢字をタップすると説明が出ます</p></div>')
T = rep(T, 'renderLine(element("example-line"), example, "answer");', r'''renderLine(element("example-line"), example, "answer");
// ---- ポップ説明 ----
const MARKS = {
  "レ": "レ点：すぐ下の一字を読んでから、この字に返ります。",
  "一": "一点：ここまで読んだら、二点の字に返ります。",
  "二": "二点：一点の字まで読んでから、この字を読みます。",
  "三": "三点：二点の字を読んだあとに、この字を読みます。",
  "上": "上点：一二点の組を読み終えたあと、ここまで読んだら中点（なければ下点）の字に返ります。",
  "中": "中点：上点の字を読んだあと、この字を読みます。そのあと下点へ。",
  "下": "下点：上点（中点）の字まで読んでから、最後にこの字を読みます。",
  "一レ": "一レ点：まずレ点に従って、すぐ下の字を読んでからこの字へ。そのあと二点の字へ返ります。",
  "上レ": "上レ点：まずレ点に従って、すぐ下の字を読んでからこの字へ。そのあと下点の字へ返ります。"
};
const SAIDOKU = {
  "未": ["いまだ", "ず", "まだ～しない"], "将": ["まさに", "んとす", "今にも～しようとする"], "且": ["まさに", "んとす", "今にも～しようとする"],
  "当": ["まさに", "べし", "～するべきだ"], "応": ["まさに", "べし", "きっと～だろう"], "宜": ["よろしく", "べし", "～するのがよい"],
  "須": ["すべからく", "べし", "～する必要がある"], "猶": ["なほ", "ごとし", "ちょうど～のようだ"], "盍": ["なんぞ", "ざる", "どうして～しないのか"]
};
const toHira = (s) => s.replace(/[\u30a1-\u30f6]/g, (c) => String.fromCharCode(c.charCodeAt(0) - 0x60));
let pop = null;
function closePop() { if (pop) { pop.remove(); pop = null; } document.querySelectorAll("#example-line .cell.active").forEach((c) => c.classList.remove("active")); }
function openPop(cellNode, index) {
  closePop();
  const [glyph, mark, okuri, okuri2 = "", joinsNext = false] = example.cells[index];
  const items = [];
  const turns = example.order.flatMap((c, p) => c === index ? [numbers[p]] : []);
  if (turns.length === 0) items.push("置き字：この字は訓読では読みません。書き下し文にも書きません。");
  else items.push("読む順番：" + turns.join("と") + (turns.length > 1 ? "（二度読みます）" : ""));
  if (index === example.repeat && SAIDOKU[glyph]) {
    const [a, b, m] = SAIDOKU[glyph];
    items.push("再読文字：一度目は「" + a + "」、二度目は「" + b + "」と読みます。意味は「" + m + "」。");
  }
  if (mark) items.push(MARKS[mark] || ("返り点「" + mark + "」"));
  if (okuri) items.push("送り仮名「" + okuri + "」：書き下し文では、ひらがなの「" + toHira(okuri) + "」にします。");
  if (okuri2) items.push("左下の「" + okuri2 + "」：二度目に戻って読むときの送り仮名です。");
  if (joinsNext) items.push("竪点（｜）：下の字とつながった熟語です。二字を続けて読みます。");
  pop = document.createElement("div");
  pop.className = "pop";
  pop.setAttribute("role", "dialog");
  const close = document.createElement("button");
  close.className = "close"; close.type = "button"; close.textContent = "×"; close.setAttribute("aria-label", "閉じる");
  close.addEventListener("click", closePop);
  const h = document.createElement("h3"); h.textContent = "「" + glyph + "」";
  const ul = document.createElement("ul");
  items.forEach((t) => { const li = document.createElement("li"); li.textContent = t; ul.append(li); });
  pop.append(close, h, ul);
  document.body.append(pop);
  cellNode.classList.add("active");
  const r = cellNode.getBoundingClientRect();
  const w = pop.offsetWidth, hgt = pop.offsetHeight;
  let left = r.right + 10; if (left + w > window.innerWidth - 8) left = Math.max(8, r.left - w - 10);
  let top = Math.min(Math.max(8, r.top - 10), window.innerHeight - hgt - 8);
  pop.style.left = left + "px"; pop.style.top = top + "px";
}
element("example-line").querySelectorAll(".cell").forEach((cellNode, index) => {
  cellNode.tabIndex = 0;
  cellNode.addEventListener("click", (e) => { e.stopPropagation(); openPop(cellNode, index); });
  cellNode.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); openPop(cellNode, index); } });
});
document.addEventListener("click", (e) => { if (pop && !pop.contains(e.target)) closePop(); });
document.addEventListener("keydown", (e) => { if (e.key === "Escape") closePop(); });
window.addEventListener("scroll", closePop, { passive: true });
// ---- 音声説明（VOICEVOX:四国めたん。端末の読み上げは使わない） ----
const voiceButton = element("voice-play");
let audio = null;
function stopVoice() { if (audio) { audio.pause(); audio.currentTime = 0; } voiceButton.textContent = "▶ 説明を聞く"; voiceButton.classList.remove("stop"); }
voiceButton.addEventListener("click", () => {
  if (voiceButton.classList.contains("stop")) { stopVoice(); return; }
  if (!AUDIO_FILE) { element("voice-msg").textContent = "この講の音声はまだありません。"; return; }
  if (!audio) {
    // data: のままでは再生できない画面があるため、Blob に変換して再生する
    const b64 = AUDIO_FILE.split(",")[1];
    const bytes = Uint8Array.from(atob(b64), (c) => c.charCodeAt(0));
    audio = new Audio(URL.createObjectURL(new Blob([bytes], { type: "audio/mpeg" })));
    audio.addEventListener("ended", stopVoice);
  }
  voiceButton.textContent = "■ 止める"; voiceButton.classList.add("stop");
  element("voice-msg").textContent = "";
  audio.play().catch(() => {
    stopVoice();
    element("voice-msg").textContent = "この画面では音声を再生できません。ファイルをダウンロードして、ブラウザ（Chrome・Edge・Safari）で開いてください。";
  });
});''')
