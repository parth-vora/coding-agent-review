const $ = (id) => document.getElementById(id);
const pct = (x) => `${Math.round(x * 100)}%`;
const money = (x) => `$${x.toFixed(2)}`;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;

function esc(s) {
  return String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
}
// both versions in the DOM, CSS shows one
const both = (simple, tech, biz) => `${biz ? `<span class="b">${biz}</span>` : ""}<span class="s">${simple}</span><span class="t">${tech}</span>`;
const NAME = {
  A: both("no check", "A · bare", "no extra check"),
  B: both("checkpoint", "B · test-loop hook", "quality gate"),
  C: both("AI reviewer", "C · LLM reviewer", "AI manager"),
  "B+": both("checkpoint + sentence", "B+ · hook + prompt line"),
};

const WIDTH = 20;
const bar = (v, max) => {
  const n = Math.round((v / max) * WIDTH);
  return `${"█".repeat(n)}<span class="empty">${"░".repeat(WIDTH - n)}</span>`;
};

function setMode(mode) {
  document.documentElement.dataset.mode = mode;
  document.querySelectorAll(".switch button").forEach((b) => b.setAttribute("aria-pressed", b.dataset.mode === mode));
}
document.querySelectorAll(".switch button").forEach((b) => b.addEventListener("click", () => setMode(b.dataset.mode)));

function showLines(node, lines) {
  node.innerHTML = lines.map(([who, text, cls = ""]) =>
    `<div class="line ${cls}"><span class="who">${who}</span><span class="txt">${esc(text)}</span></div>`).join("");
}

function plainStep(s) {
  const t = s.text;
  if (s.kind === "text") return ["thinks", `"${t.split(/(?<=[.!?:])\s/)[0].slice(0, 120)}"`];
  if (s.tool === "Read") return ["reads", t.match(/file_path": "([^"]+)/)?.[1].split("/").pop() ?? "a file"];
  if (s.tool === "Edit") return ["changes", t.match(/file_path": "([^"]+)/)?.[1].split("/").pop() ?? "a file"];
  if (s.tool === "Grep" || s.tool === "Glob") return ["searches", "the code"];
  if (/pytest/.test(t)) return ["runs", "the tests"];
  if (/git commit/.test(t)) return ["saves", "its work with git"];
  if (/find |grep /.test(t)) return ["searches", "for the right file"];
  if (/python3? -c|python3? <</.test(t)) return ["tries", "the code itself"];
  return ["runs", "a command"];
}

function replay(data) {
  const a = data.attempts.find((x) => x.task === "natural-list-drop" && x.variant === "A" && x.trial === 1);
  const steps = [];
  steps.push({ who: "user", s: `"${data.tasks[a.task].report}"`, t: `task: ${a.task}` });
  for (let i = 0; i < a.steps.length; i++) {
    const s = a.steps[i];
    if (s.kind === "result") continue;
    const next = a.steps[i + 1]?.kind === "result" ? a.steps[i + 1].text : "";
    const [verb, obj] = plainStep(s);
    const out = next.split("\n").find((l) => l.trim() && !/^=+|^\d+\t"""|platform/.test(l)) ?? "";
    steps.push({
      who: "agent",
      s: `<b>${verb}</b> ${esc(obj)}${out && s.kind === "tool" && !["Read", "Edit"].includes(s.tool) ? `<span class="res">${esc(out.slice(0, 70))}</span>` : ""}`,
      t: s.kind === "text" ? esc(s.text.slice(0, 220)) : `<b>${esc(s.tool)}</b> ${esc(s.text.slice(0, 160))}${next ? `<span class="res">${esc(next.slice(0, 160))}</span>` : ""}`,
    });
  }
  steps.push({ who: "grader", s: "<b>Hidden test passed.</b> Fixed.", t: `hidden test passed · ${a.turns} turns · ${money(a.cost)}`, cls: "good" });

  const list = $("replay-steps");
  let i = 0, timer = null;
  const count = () => ($("replay-count").textContent = `${i} / ${steps.length}`);
  const show = () => {
    if (i >= steps.length) return stop();
    const st = steps[i++];
    const li = document.createElement("li");
    li.className = `${st.who} ${st.cls ?? ""}`;
    li.innerHTML = `<span class="who">${st.who}</span><span>${both(st.s, st.t)}</span>`;
    list.appendChild(li);
    list.scrollTop = list.scrollHeight;
    count();
  };
  const stop = () => { clearInterval(timer); timer = null; $("replay-play").textContent = "play"; };
  $("replay-next").onclick = () => { stop(); show(); };
  $("replay-play").onclick = () => {
    if (timer) return stop();
    if (i >= steps.length) { list.innerHTML = ""; i = 0; }
    $("replay-play").textContent = "pause";
    show();
    timer = setInterval(show, 900);
  };
  $("replay-reset").onclick = () => { stop(); list.innerHTML = ""; i = 0; show(); };
  show();
}

const naturalList = (items, buggy) => {
  if (items.length === 0) return "";
  if (items.length === 1) return items[0];
  if (items.length === 2) return `${items[0]} and ${items[1]}`;
  return items.slice(0, buggy ? -2 : -1).join(", ") + ` and ${items.at(-1)}`;
};
function playground(data) {
  const lists = [
    ["apples"],
    ["apples", "pears"],
    ["apples", "pears", "plums"],
    ["red", "green", "blue", "yellow"],
    ["Mon", "Tue", "Wed", "Thu", "Fri"],
  ];
  const chips = $("list-chips");
  chips.innerHTML = lists.map((l, i) => `<button class="chip" data-i="${i}">${l.length} item${l.length > 1 ? "s" : ""}</button>`).join("");
  const render = (i) => {
    const items = lists[i];
    chips.querySelectorAll(".chip").forEach((c) => c.setAttribute("aria-pressed", c.dataset.i == i));
    $("list-good").textContent = `"${naturalList(items, false)}"`;
    const lost = items.length > 2 ? items.at(-2) : null;
    $("list-bad").innerHTML = `"${esc(naturalList(items, true))}"` +
      (lost ? ` <span class="lost">where did ${esc(lost)} go?</span>` : ` <span class="muted">looks fine… try 3+</span>`);
    $("list-bad").classList.toggle("bad", !!lost);
  };
  chips.addEventListener("click", (e) => { const c = e.target.closest(".chip"); if (c) render(Number(c.dataset.i)); });
  render(2);
  $("list-report").textContent = `"${data.examples.bugs["natural-list-drop"].report}"`;
}

function fair(data) {
  const bug = data.examples.bugs["natural-list-drop"];
  $("hidden-test").textContent = bug.hidden_test.trim();
  $("planted-bug").innerHTML = bug.patch.split("\n")
    .filter((l) => !/^(diff|index|---|\+\+\+)/.test(l))
    .map((l) => `<span class="${l[0] === "+" ? "add" : l[0] === "-" ? "del" : ""}">${esc(l)}</span>`).join("\n");
  document.querySelectorAll("[data-reveal]").forEach((b) => b.addEventListener("click", () => {
    const target = $(b.dataset.reveal);
    target.hidden = !target.hidden;
    b.textContent = b.textContent.replace(/\((show|hide)\)$/, target.hidden ? "(show)" : "(hide)");
  }));
}

function hooks(data) {
  const iv = data.interventions;
  const [ran, n] = iv.ran_tests.A;
  const lint = iv.hook_blocks.lint || 0, caught = iv.hook_blocks.tests || 0;
  let busy = false;
  $("hook-go").onclick = async () => {
    if (busy) return;
    busy = true;
    showLines($("hook-log"), [
      ["agent", "done!"],
      ["hook", "running the tests first"],
      ["hook", "1 test failed, sending it back", "bad"],
      ["agent", "fixing it"],
      ["agent", "done!"],
      ["hook", "all tests pass, ok to stop", "good"],
    ]);
    $("hook-finding").innerHTML =
      both(`In my actual runs, the checkpoint sent the AI back ${lint} times in ${n} runs, and every time was for a line of code being too long. It never caught a wrong fix. Why? The AI was already running the tests itself, ${ran} of ${n} times, without being asked.`,
        `${lint + caught} blocks / ${n} runs, ${lint} lint, ${caught} test failures. The bare agent ran pytest unprompted in ${ran}/${n} runs, so the hook re-checks what it already checked. Wrong fixes pass visible tests by construction, so it can't catch them.`,
      `It caught zero wrong fixes in ${n} runs. The AI was already running the tests on its own, so this didn't add anything.`);
    $("hook-go").textContent = "again";
    busy = false;
  };
}

function lineDiff(a, b) {
  const A = a.split("\n"), B = b.split("\n");
  const dp = Array.from({ length: A.length + 1 }, () => new Array(B.length + 1).fill(0));
  for (let i = A.length - 1; i >= 0; i--)
    for (let j = B.length - 1; j >= 0; j--)
      dp[i][j] = A[i] === B[j] ? dp[i + 1][j + 1] + 1 : Math.max(dp[i + 1][j], dp[i][j + 1]);
  const out = [];
  let i = 0, j = 0;
  while (i < A.length || j < B.length) {
    if (i < A.length && j < B.length && A[i] === B[j]) { out.push([" ", A[i]]); i++; j++; }
    else if (j < B.length && (i >= A.length || dp[i][j + 1] >= dp[i + 1][j])) out.push(["+", B[j++]]);
    else out.push(["-", A[i++]]);
  }
  return out;
}
const WHY = {
  "naturaldelta-unit-rollover": both(
    `It fixed "60 minutes" to say "an hour", but the same mistake one line down still says "24 hours" instead of "a day".`,
    `Patched the reported unit only. The identical rounding bug in the hours branch remains; hidden test <code>test_hours_roll_over_to_a_day</code> fails.`),
  "naturalsize-carry": both(`It's wordy, but the hidden test passes.`, `Over-engineered (string-parses its own output) but correct.`),
  "naturaldelta-month-rounding": both(
    `The hidden test passes.`,
    `Correct fix, rejected by the reviewer (false negative). The agent then rewrote a working fix.`),
};
function judge(data) {
  const cards = data.examples.judge;
  const rev = data.interventions.reviewer;
  const A = data.summary.find((s) => s.variant === "A"), C = data.summary.find((s) => s.variant === "C");
  let k = 0, you = 0, ai = 0;
  const root = $("judge-card");
  const render = () => {
    const c = cards[k];
    const diff = lineDiff(c.edits[0].old, c.edits.at(-1).new)
      .map(([m, l]) => `<span class="${m === "+" ? "add" : m === "-" ? "del" : ""}">${m} ${esc(l)}</span>`).join("\n");
    root.innerHTML = `
      <div class="muted">fix ${k + 1} of ${cards.length} · ${c.edits[0].file}</div>
      <p class="report">"${esc(c.report)}"</p>
      <pre class="code diff">${diff}</pre>
      <p class="muted small">${both("+ added, - removed", "net diff, first edit to last edit")}</p>
      <div class="controls" id="judge-buttons">
        <button class="btn" data-v="1">looks right</button>
        <button class="btn" data-v="0">something's off</button>
      </div>
      <div class="reveal" id="judge-reveal"></div>`;
    root.querySelectorAll("[data-v]").forEach((b) => b.onclick = () => answer(b.dataset.v === "1"));
  };
  const answer = (said) => {
    const c = cards[k];
    const aiSaid = c.reviewer === "approved";
    you += said === c.passed; ai += aiSaid === c.passed;
    $("judge-buttons").innerHTML = "";
    const youRight = said === c.passed;
    $("judge-reveal").innerHTML = `
      <p class="${youRight ? "" : "badtext"}"><b>${youRight ? "You got it." : "Not quite."}</b></p>
      <p>${c.passed ? "This fix works." : "This fix is broken."} ${WHY[c.task] ?? ""}</p>
      <p class="muted">The AI reviewer ${aiSaid ? "approved it" : "rejected it"}${aiSaid === c.passed ? ", and it was right." : ", which was a mistake."}</p>
      <button class="btn" id="judge-next">${k + 1 < cards.length ? "next fix" : "see score"}</button>`;
    $("judge-next").onclick = () => (++k < cards.length ? render() : done());
  };
  const done = () => {
    root.innerHTML = `<div class="score"><div><div class="num">${you}/${cards.length}</div><div class="muted">you</div></div>
      <div><div class="num">${ai}/${cards.length}</div><div class="muted">AI reviewer</div></div></div>
      <button class="link" id="judge-again">play again</button>`;
    $("judge-again").onclick = () => { k = you = ai = 0; $("judge-finding").hidden = true; render(); };
    const f = $("judge-finding");
    f.hidden = false;
    f.innerHTML = both(
      `<b>Across all ${rev.approved_correct + rev.approved_wrong + rev.rejected} reviews:</b> the AI reviewer approved every wrong fix it saw (${rev.approved_wrong} of ${rev.approved_wrong}), and each fix cost ${pct(C.cost_per_fix / A.cost_per_fix - 1)} more. It had the same blind spot as the AI it was checking.`,
      `<b>Reviewer totals:</b> ${rev.approved_correct} true approvals, ${rev.approved_wrong}/${rev.approved_wrong} false approvals, ${rev.rejected} false rejection, ${rev.crashed} crashes (fail-open). Reviewer = ${pct(rev.cost / rev.total_cost)} of C's spend. Same model, same blind spot: it checks the diff against the report, and the report only shows one case.`,
      `The AI manager signed off on every bad fix it saw, and each fix cost ${pct(C.cost_per_fix / A.cost_per_fix - 1)} more. It had the same blind spots as the worker.`);
  };
  render();
}

function variance(data) {
  const vs = ["A", "B", "C"];
  const runs = Object.fromEntries(vs.map((v) => [v, data.attempts.filter((a) => a.variant === v).map((a) => a.passed)]));
  const real = Object.fromEntries(vs.map((v) => [v, runs[v].filter(Boolean).length / runs[v].length]));
  const sample = () => Object.fromEntries(vs.map((v) => {
    const r = runs[v];
    let s = 0;
    for (let i = 0; i < r.length; i++) s += r[(Math.random() * r.length) | 0];
    return [v, s / r.length];
  }));
  const draw = (rates, label) => {
    const best = Math.max(...Object.values(rates));
    $("variance-bars").innerHTML = `<p class="muted">${label} · bars start at 60%</p>` + vs.map((v) =>
      `<p><span class="name">${NAME[v]}</span>${bar(rates[v] - 0.6, 0.4)} ${pct(rates[v]).padStart(4)}${rates[v] === best ? " (best)" : ""}</p>`).join("");
  };

  // 2000 reruns up front for the summary line
  const wins = { A: 0, B: 0, C: 0 };
  const dist = { A: [], B: [], C: [] };
  for (let i = 0; i < 2000; i++) {
    const s = sample();
    const best = Math.max(...vs.map((v) => s[v]));
    const top = vs.filter((v) => s[v] === best);
    top.forEach((v) => (wins[v] += 1 / top.length));
    vs.forEach((v) => dist[v].push(s[v]));
  }
  const ci = (v) => { const d = dist[v].sort((a, b) => a - b); return `${pct(d[50])}–${pct(d[1949])}`; };

  let n = 0;
  $("resample").onclick = () => { n++; draw(sample(), `rerun #${n} (reshuffled from my real runs)`); };
  $("resample-real").onclick = () => draw(real, "the real results");
  draw(real, "the real results");
  $("variance-note").innerHTML = both(
    `<b>Over 2,000 reruns</b>, "no check" came out on top ${pct(wins.A / 2000)} of the time, the checkpoint ${pct(wins.B / 2000)}, the AI reviewer ${pct(wins.C / 2000)}. The gaps are mostly luck. So I stopped trusting the scoreboard and read the transcripts instead.`,
    `<b>2,000 bootstrap resamples:</b> P(best) A ${pct(wins.A / 2000)} · B ${pct(wins.B / 2000)} · C ${pct(wins.C / 2000)}. 95% intervals: A ${ci("A")}, B ${ci("B")}, C ${ci("C")}. n = 51 per arm is too small to rank them; also tracked pass^3 (all 3 trials pass) for reliability.`,
      `The differences between the options are mostly luck. I wouldn't pick a setup based on one test run.`);
}

function failures(data) {
  const fc = data.failure_causes;
  const ex = data.examples.causes;
  const total = Object.values(fc.counts).reduce((a, b) => a + b, 0);
  const causes = Object.entries(fc.counts).sort((a, b) => b[1] - a[1]);
  const list = $("cause-list");
  list.innerHTML = causes.map(([k, n], i) =>
    `<button class="row${i === 0 ? " active" : ""}" data-k="${k}"><span class="name">${k.replace(/-/g, " ")}</span>${bar(n, total)} ${String(n).padStart(2)}</button>`).join("");
  const show = (k) => {
    list.querySelectorAll(".row").forEach((r) => r.classList.toggle("active", r.dataset.k === k));
    const e = ex[k];
    const words = e ? e.last_words.split("\n").filter((l) => l.trim())[0] : "";
    $("cause-detail").innerHTML = `
      <p><b>${esc(fc.labels[k])}.</b></p>
      ${e ? `<p class="muted">example: ${esc(e.task)}</p>
      <p>${both("The complaint", "report")}: <i>"${esc(data.tasks[e.task]?.report)}"</i></p>
      <p>${both("The AI's last words", "final message")}: <i>"${esc(words.slice(0, 200))}"</i></p>` : ""}
      ${k === "reported-case-only" ? `<p class="finding">${both("This was the most common one, so it's what I went after next.", "Top cause, so it became the target for the next iteration (section 08).")}</p>` : ""}`;
  };
  list.addEventListener("click", (e) => { const r = e.target.closest(".row"); if (r) show(r.dataset.k); });
  show(causes[0][0]);
}

function hill(data) {
  const h = data.hillclimb;
  const b = h.before[0], a = h.after[0];
  const after = data.attempts.filter((x) => x.variant === "B+");
  const outcome = (t, on, i) => {
    if (!on) return h.per_task[t].before[i] ? "pass" : "false_done";
    const r = after.find((x) => x.task === t && x.trial === i + 1);
    return r.passed ? "pass" : r.said_done ? "false_done" : "out_of_turns";
  };
  const icon = { pass: "", false_done: "", out_of_turns: "" };
  const draw = () => {
    const on = $("hill-toggle").checked;
    $("hill-sentence").classList.toggle("on", on);
    $("hill-grid").innerHTML = h.tasks.map((t) =>
      `<div class="hrow"><span class="name">${t}</span><span class="trials">${[0, 1, 2].map((i) => {
        const o = outcome(t, on, i);
        return `<i class="cell ${o}">${icon[o]}</i>`;
      }).join("")}</span></div>`).join("");
    const s = on ? a : b;
    $("hill-note").innerHTML = (on ? both(
      `<b>${Math.round(s.fix_rate * 15)}/15 fixed</b> (was ${Math.round(b.fix_rate * 15)}). Zero wrong "done"s. Costs more: ${money(b.cost_per_fix)} to ${money(a.cost_per_fix)} per fix, because it now goes looking. One run ran out of time doing it.`,
      `<b>fix ${pct(b.fix_rate)} to ${pct(a.fix_rate)}</b>, false-done ${pct(b.false_done_rate)} to ${pct(a.false_done_rate)}, turns ${b.avg_turns.toFixed(0)} to ${a.avg_turns.toFixed(0)}, $/fix ${money(b.cost_per_fix)} to ${money(a.cost_per_fix)}. One regression: a run that ran out of turns while searching.`,
      `<b>${Math.round(s.fix_rate * 15)}/15 fixed</b> (was ${Math.round(b.fix_rate * 15)}), zero false "done"s. ${pct(a.cost_per_fix / b.cost_per_fix - 1)} more per fix. Easily the cheapest thing that helped.`)
      + `<span class="quote">${both("the AI, with the sentence", "transcript")}: "${esc(data.examples.hill_quote.split("\n")[0])}"</span>`
      : both(`<b>${Math.round(s.fix_rate * 15)}/15 fixed.</b> Flip the switch.`, `<b>baseline B:</b> fix ${pct(b.fix_rate)}, false-done ${pct(b.false_done_rate)}.`));
  };
  $("hill-toggle").addEventListener("change", draw);
  draw();
}

const TOOLS = [
  ["AI models", "Claude Haiku 4.5", "Anthropic's fast, low-cost model.", "Did the fixing in all 168 runs, and played the reviewer in the third setup."],
  ["AI models", "Claude Agent SDK", "Anthropic's framework for building agents that use tools.", "Ran the agent loop, gave it tools to read, edit and run code, and has the Stop hook both checks plug into."],
  ["AI models", "Anthropic API", "How code talks to Claude.", "Every model call went through it. About $33 all in."],
  ["Evaluation", "humanize", "A popular open-source Python library for friendly numbers and dates.", "The real codebase I planted the 17 bugs in."],
  ["Evaluation", "pytest", "Python's standard testing tool.", "Ran the hidden tests that decided pass or fail, and the tests inside the checkpoint."],
  ["Evaluation", "ruff", "A fast Python linter.", "Part of the checkpoint. It caused all 4 of the checkpoint's blocks."],
  ["Infrastructure", "Docker", "Runs software in sealed, throwaway containers.", "A fresh container for every attempt, so no run could see or affect another."],
  ["Infrastructure", "uv", "A fast Python package manager.", "Locked the exact package versions inside the container."],
  ["Infrastructure", "Vercel", "Hosting for websites.", "Hosts this page."],
  ["Infrastructure", "HTML, CSS, JavaScript", "The basic building blocks of the web.", "This page, with no framework. The data comes from a script that reads the raw results."],
];
function tools() {
  const groups = ["All", ...new Set(TOOLS.map((t) => t[0]))];
  const f = $("tool-filter"), list = $("tool-list");
  f.innerHTML = groups.map((g) => `<button class="chip" data-g="${g}" aria-pressed="${g === "All"}">${g}</button>`).join("");
  const draw = (g) => {
    f.querySelectorAll(".chip").forEach((c) => c.setAttribute("aria-pressed", c.dataset.g === g));
    const shown = TOOLS.filter((t) => g === "All" || t[0] === g);
    list.innerHTML = [...new Set(shown.map((t) => t[0]))].map((grp) =>
      `<div class="tool-group"><div class="col-title">${grp}</div>` +
      shown.filter((t) => t[0] === grp).map(([, name, what, here]) =>
        `<div class="tool"><div><b>${name}</b></div><div class="muted">${what}</div>` +
        `<div class="here"><span class="tag">here</span>${here}</div></div>`).join("") + `</div>`).join("");
  };
  f.addEventListener("click", (e) => { const c = e.target.closest(".chip"); if (c) draw(c.dataset.g); });
  draw("All");
}

fetch("data.json").then((r) => r.json()).then((data) => {
  const A = data.summary.find((s) => s.variant === "A");
  const runs = data.attempts.length;
  $("headline").innerHTML = [
    ["17", both("bugs I planted", "tasks")],
    [String(runs), both("times the AI tried", "attempts")],
    [`1 in ${Math.round(1 / A.false_done_rate)}`, both(`times it said "done" and was wrong`,  `false-done rate, bare (${pct(A.false_done_rate)})`)],
    [`$${Math.round(data.total_cost)}`, both("total cost", "API spend incl. pilots", "total cost to find out")],
  ].map(([n, l]) => `<div class="stat"><div class="num">${n}</div><div class="label">${l}</div></div>`).join("");

  replay(data);
  playground(data);
  fair(data);
  hooks(data);
  judge(data);
  variance(data);
  failures(data);
  hill(data);
  tools();
});
