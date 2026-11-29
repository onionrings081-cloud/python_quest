/* Daily Quiz widget (dashboard).
 * Draws itself from the JSON in #dqData, sends answers to the server for
 * grading, and updates the XP / coins / level strip at the top of the page.
 * Everything is built with textContent / DOM nodes, never innerHTML.
 */
(function () {
  "use strict";

  const root = document.getElementById("dqRoot");
  const dataEl = document.getElementById("dqData");
  if (!root || !dataEl) return;

  const state = JSON.parse(dataEl.textContent);
  const answerUrl = root.dataset.answerUrl;
  const trackEl = document.getElementById("dqTrack");
  const stageEl = document.getElementById("dqStage");
  const LETTERS = ["A", "B", "C", "D", "E", "F"];

  let view = firstOpenSlot() || "summary";   // slot number or "summary"
  let busy = false;
  let countdownTimer = null;

  /* ------------------------------------------------------------ helpers */
  function el(tag, cls, text) {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text !== undefined && text !== null) n.textContent = text;
    return n;
  }
  function slotData(n) { return state.slots.find((s) => s.slot === n); }
  function firstOpenSlot() {
    const s = state.slots.find((x) => !x.answered);
    return s ? s.slot : null;
  }
  function pad2(n) { return String(n).padStart(2, "0"); }

  /* -------------------------------------------- tiny Python highlighter */
  const KW = new Set(("def return if elif else for while in not and or is class import from as try " +
    "except finally pass break continue lambda None True False with raise global nonlocal yield del assert").split(" "));
  const BUILTIN = new Set(("print len range int str float bool list dict set tuple input type isinstance " +
    "sum sorted any all min max abs round super self").split(" "));
  const TOKEN = /(#.*)|("(?:[^"\\\n]|\\.)*"|'(?:[^'\\\n]|\\.)*')|(\b\d+(?:\.\d+)?\b)|([A-Za-z_]\w*)/g;

  function highlightLine(line) {
    const out = document.createDocumentFragment();
    let last = 0, m;
    TOKEN.lastIndex = 0;
    while ((m = TOKEN.exec(line))) {
      if (m.index > last) out.append(line.slice(last, m.index));
      let cls = null;
      if (m[1]) cls = "tk-c";
      else if (m[2]) cls = "tk-s";
      else if (m[3]) cls = "tk-n";
      else if (KW.has(m[4])) cls = "tk-k";
      else if (BUILTIN.has(m[4])) cls = "tk-b";
      out.append(cls ? el("span", cls, m[0]) : m[0]);
      last = m.index + m[0].length;
    }
    if (last < line.length) out.append(line.slice(last));
    return out;
  }

  function buildCode(code) {
    const box = el("div", "dq-code");
    const bar = el("div", "dq-code-bar");
    bar.append(el("i"), el("i"), el("i"), el("span", null, "main.py"));
    const pre = el("pre");
    const codeEl = el("code");
    code.split("\n").forEach((line) => {
      const ln = el("span", "dq-ln");
      if (line === "") ln.append("\u200b"); else ln.append(highlightLine(line));
      codeEl.append(ln);
    });
    pre.append(codeEl);
    box.append(bar, pre);
    return box;
  }

  /* ---------------------------------------------------------- the track */
  function renderTrack() {
    trackEl.textContent = "";
    const open = firstOpenSlot();
    state.slots.forEach((s) => {
      const li = el("li", "dq-node-wrap");
      const b = el("button", "dq-node");
      b.type = "button";
      b.textContent = s.answered ? (s.correct ? "✓" : "✗") : String(s.slot);
      const status = s.answered ? (s.correct ? "correct" : "wrong") : (s.slot === open ? "up next" : "locked");
      b.setAttribute("aria-label", "Question " + s.slot + " (" + s.diffLabel + "), " + status);
      b.title = "Q" + s.slot + " · " + s.diffLabel;
      if (s.answered) b.classList.add(s.correct ? "is-correct" : "is-wrong");
      else if (s.slot === open) b.classList.add("is-open");
      else b.classList.add("is-locked");
      if (view === s.slot) b.classList.add("is-viewing");
      b.disabled = !(s.answered || s.slot === open);
      b.addEventListener("click", () => go(s.slot));
      li.append(b);
      trackEl.append(li);
    });
    const end = el("li", "dq-node-wrap dq-node-end");
    const eb = el("button", "dq-node dq-node-trophy");
    eb.type = "button";
    eb.textContent = "★";
    eb.title = "Results";
    eb.setAttribute("aria-label", "Results");
    eb.disabled = !state.complete;
    eb.classList.add(state.complete ? "is-correct" : "is-locked");
    if (view === "summary") eb.classList.add("is-viewing");
    eb.addEventListener("click", () => go("summary"));
    end.append(eb);
    trackEl.append(end);
  }

  /* ---------------------------------------------------------- slides */
  function renderSlide(s) {
    const slide = el("article", "dq-slide dq-enter dq-diff-" + s.diff);
    slide.tabIndex = -1;
    slide.dataset.slot = s.slot;

    const meta = el("div", "dq-meta");
    meta.append(
      el("span", "dq-qnum", "QUESTION " + s.slot + " / " + state.total),
      el("span", "dq-chip dq-chip-topic", s.topicLabel),
      el("span", "dq-chip dq-chip-" + s.diff, s.diffLabel)
    );
    const worth = el("span", "dq-worth");
    worth.append(el("span", null, "⚡ +" + s.xp + " XP"), el("span", null, "🪙 +" + s.coins));
    worth.title = "Reward for a correct answer";
    meta.append(worth);
    slide.append(meta);

    slide.append(el("h4", "dq-question", s.question));
    if (s.code) slide.append(buildCode(s.code));

    const opts = el("div", "dq-options");
    opts.setAttribute("role", "group");
    opts.setAttribute("aria-label", "Answers");
    s.options.forEach((text, i) => {
      const b = el("button", "dq-option");
      b.type = "button";
      b.dataset.index = i;
      b.append(el("span", "dq-key", LETTERS[i]), el("span", "dq-opt-text", text), el("span", "dq-mark"));
      if (s.answered) markOption(b, s, i);
      else b.addEventListener("click", () => choose(s.slot, i, b));
      opts.append(b);
    });
    if (s.answered) opts.classList.add("is-locked");
    slide.append(opts);

    const fb = el("div", "dq-feedback");
    fb.setAttribute("role", "status");
    slide.append(fb);
    if (s.answered) fillFeedback(fb, s);

    const actions = el("div", "dq-actions");
    if (s.answered) {
      actions.append(el("span", "dq-keyhint", "Press Enter for next"), nextButton(s));
    } else {
      actions.append(el("span", "dq-keyhint", "Tip: press 1–" + s.options.length + " or A–" + LETTERS[s.options.length - 1] + " to answer"));
    }
    slide.append(actions);
    return slide;
  }

  function markOption(b, s, i) {
    b.disabled = true;
    const mark = b.querySelector(".dq-mark");
    if (i === s.correctIndex) { b.classList.add("is-correct"); mark.textContent = "✓"; }
    else if (i === s.chosen) { b.classList.add("is-wrong"); mark.textContent = "✗"; }
    else b.classList.add("is-dim");
    if (i === s.chosen) b.classList.add("is-chosen");
  }

  function fillFeedback(fb, s) {
    fb.textContent = "";
    fb.className = "dq-feedback is-open " + (s.correct ? "is-correct" : "is-wrong");
    const head = el("div", "dq-fb-head");
    head.append(el("span", "dq-fb-verdict", s.correct ? "✔ CORRECT!" : "✘ NOT QUITE"));
    if (s.correct) {
      const r = el("span", "dq-fb-rewards");
      r.append(el("span", "dq-reward-pill", "⚡ +" + s.xpEarned + " XP"), el("span", "dq-reward-pill", "🪙 +" + s.coinsEarned));
      head.append(r);
    } else {
      head.append(el("span", "dq-fb-none", "No reward this time"));
    }
    fb.append(head);
    if (!s.correct) {
      const ans = el("div", "dq-fb-answer");
      ans.append(el("span", "dq-fb-label", "Correct answer"), el("code", null, s.options[s.correctIndex]));
      fb.append(ans);
    }
    const why = el("div", "dq-fb-why");
    why.append(el("span", "dq-fb-label", "💡 Why"), el("p", null, s.why));
    fb.append(why);
  }

  function nextButton(s) {
    const isLast = s.slot === state.total;
    const b = el("button", "btn btn-primary dq-next");
    b.type = "button";
    b.textContent = isLast && state.complete ? "See results ▶" : (isLast ? "Continue ▶" : "Next question ▶");
    b.addEventListener("click", goNext);
    return b;
  }

  function goNext() {
    if (view === "summary") return;
    const n = view + 1;
    if (n <= state.total) go(n);
    else go(state.complete ? "summary" : firstOpenSlot());
  }

  /* --------------------------------------------------------- summary */
  const VERDICTS = {
    5: ["PERFECT RUN!", "Flawless. The Quest Master bows to you."],
    4: ["SHARP MIND!", "One slip, but a very strong day."],
    3: ["SOLID WORK!", "More right than wrong. Keep the streak alive."],
    2: ["GETTING THERE", "Read the explanations. They stick better than you think."],
    1: ["KEEP TRAINING", "Every hero starts somewhere. Tomorrow's set is fresh."],
    0: ["KEEP TRAINING", "Every hero starts somewhere. Tomorrow's set is fresh."],
  };

  function renderSummary() {
    const box = el("article", "dq-slide dq-summary dq-enter");
    box.tabIndex = -1;
    const [title, blurb] = VERDICTS[state.correct] || VERDICTS[0];
    box.dataset.perfect = state.correct === state.total ? "1" : "0";

    const top = el("div", "dq-sum-top");
    const score = el("div", "dq-sum-score");
    score.append(el("span", "dq-sum-num", String(state.correct)), el("span", "dq-sum-of", "/ " + state.total));
    const txt = el("div", "dq-sum-text");
    txt.append(el("div", "dq-sum-title", title), el("p", "dq-sum-blurb", blurb));
    const stars = el("div", "dq-stars");
    stars.setAttribute("aria-hidden", "true");
    for (let i = 0; i < state.total; i++) stars.append(el("span", i < state.correct ? "is-on" : "", "★"));
    txt.append(stars);
    top.append(score, txt);
    box.append(top);

    const tally = el("div", "dq-sum-tally");
    tally.append(
      tallyBox("⚡", state.xpTotal, "XP earned", "of " + state.maxXp + " possible"),
      tallyBox("🪙", state.coinsTotal, "Coins earned", "of " + state.maxCoins + " possible")
    );
    box.append(tally);

    const list = el("ol", "dq-recap");
    state.slots.forEach((s) => {
      const li = el("li");
      const b = el("button", "dq-recap-row " + (s.correct ? "is-correct" : "is-wrong"));
      b.type = "button";
      b.append(
        el("span", "dq-recap-mark", s.correct ? "✓" : "✗"),
        el("span", "dq-recap-q", recapLabel(s)),
        el("span", "dq-chip dq-chip-topic", s.topicLabel),
        el("span", "dq-recap-reward", s.correct ? "+" + s.xpEarned + " XP · +" + s.coinsEarned + "🪙" : "—")
      );
      b.title = "Review this question";
      b.addEventListener("click", () => go(s.slot));
      li.append(b);
      list.append(li);
    });
    box.append(list);

    const next = el("div", "dq-next-quiz");
    next.append(el("span", "dq-next-label", "NEXT QUIZ IN"), el("span", "dq-countdown", "--:--:--"));
    next.querySelector(".dq-countdown").dataset.dq = "countdown";
    next.append(el("span", "dq-next-sub", "5 brand-new questions at midnight"));
    box.append(next);
    return box;
  }

  // "What does this print?" repeats a lot, so show the code line instead
  function recapLabel(s) {
    if (!s.code) return s.question;
    const lines = s.code.split("\n").map((l) => l.trim()).filter(Boolean);
    return lines[lines.length - 1];
  }

  function tallyBox(icon, value, label, sub) {
    const t = el("div", "dq-tally");
    t.append(el("span", "dq-tally-icon", icon));
    const body = el("div");
    body.append(el("div", "dq-tally-value", String(value)), el("div", "dq-tally-label", label), el("div", "dq-tally-sub", sub));
    t.append(body);
    return t;
  }

  /* -------------------------------------------------------- navigation */
  function go(target, opts) {
    if (target === null || target === undefined) target = "summary";
    view = target;
    render(opts && opts.focus === false ? false : true);
  }

  function render(focus) {
    renderTrack();
    stageEl.textContent = "";
    let node;
    if (view === "summary") node = renderSummary();
    else node = renderSlide(slotData(view));
    stageEl.append(node);
    if (focus) node.focus({ preventScroll: true });
    if (view === "summary") { startCountdown(); if (node.dataset.perfect === "1") sparkle(node); }
    else stopCountdown();
  }

  /* --------------------------------------------------------- answering */
  async function choose(slot, index, btn) {
    if (busy) return;
    busy = true;
    const slide = stageEl.querySelector(".dq-slide");
    slide.querySelectorAll(".dq-option").forEach((b) => (b.disabled = true));
    btn.classList.add("is-pending");

    let res, data;
    try {
      res = await fetch(answerUrl, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ slot: slot, choice: index }),
      });
      data = await res.json();
    } catch (e) {
      data = { ok: false, error: "Couldn't reach the server. Check your connection and try again." };
    }

    if (!data.ok) {
      busy = false;
      if (data.already || data.stale) { window.location.reload(); return; }
      btn.classList.remove("is-pending");
      slide.querySelectorAll(".dq-option").forEach((b) => (b.disabled = false));
      const fb = slide.querySelector(".dq-feedback");
      fb.className = "dq-feedback is-open is-error";
      fb.textContent = data.error || "Something went wrong.";
      return;
    }

    // merge the graded answer into local state
    const s = slotData(slot);
    Object.assign(s, {
      answered: true, chosen: data.chosen, correct: data.correct, correctIndex: data.correctIndex,
      why: data.why, xpEarned: data.xpEarned, coinsEarned: data.coinsEarned,
    });
    Object.assign(state, data.summary);

    // redraw the slide in its answered state, then play the reveal
    renderTrack();
    const fresh = renderSlide(s);
    fresh.classList.remove("dq-enter");
    stageEl.textContent = "";
    stageEl.append(fresh);
    fresh.classList.add(data.correct ? "dq-flash-ok" : "dq-flash-bad");
    const chosenBtn = fresh.querySelector('.dq-option[data-index="' + data.chosen + '"]');
    if (data.correct && chosenBtn) rewardPop(chosenBtn, data.xpEarned, data.coinsEarned);
    fresh.querySelector(".dq-feedback").scrollIntoView({ block: "nearest", behavior: "smooth" });
    const nb = fresh.querySelector(".dq-next");
    if (nb) nb.focus({ preventScroll: true });

    updateHeader(data.summary);
    applyProfile(data.profile, data.correct);
    (data.levelEvents || []).forEach(levelToast);
    busy = false;
  }

  function rewardPop(anchor, xp, coins) {
    const pop = el("span", "dq-pop");
    pop.append(el("b", null, "+" + xp + " XP"), el("b", null, "+" + coins + " 🪙"));
    anchor.append(pop);
    setTimeout(() => pop.remove(), 1400);
  }

  function updateHeader(sum) {
    setText('[data-dq="xp-total"]', sum.xpTotal);
    setText('[data-dq="coins-total"]', sum.coinsTotal);
    bump(root.querySelector(".dq-earned"));
  }

  function setText(sel, value) {
    const n = document.querySelector(sel);
    if (n) n.textContent = value;
  }
  function bump(node) {
    if (!node) return;
    node.classList.remove("dq-bump");
    void node.offsetWidth;
    node.classList.add("dq-bump");
  }

  /* --------------------------- keep the top-of-page strip in sync */
  function heartsSvg(hp, max) {
    const NS = "http://www.w3.org/2000/svg";
    const frag = document.createDocumentFragment();
    for (let i = 0; i < max; i++) {
      const svg = document.createElementNS(NS, "svg");
      svg.setAttribute("viewBox", "0 0 24 24");
      svg.setAttribute("fill", i < hp ? "#ff5c6c" : "none");
      svg.setAttribute("stroke", "#ff5c6c");
      svg.setAttribute("stroke-width", "2");
      const p = document.createElementNS(NS, "path");
      p.setAttribute("d", "M12 21s-7-4.6-9.7-9C.6 8.6 2 5 5.4 5c2 0 3.4 1.2 4.1 2.3.7-1.1 2.1-2.3 4.1-2.3 3.4 0 4.8 3.6 3.1 7-2.7 4.4-9.7 9-9.7 9z");
      svg.append(p);
      frag.append(svg);
    }
    return frag;
  }

  function live(name) { return document.querySelector('[data-live="' + name + '"]'); }

  function applyProfile(p, gained) {
    const lt = live("level-title"), xt = live("xp-text"), xf = live("xp-fill"),
          co = live("coins"), tag = live("level-tag"), hh = live("hearts");
    if (lt) lt.textContent = "LEVEL " + pad2(p.level) + " — " + p.title;
    if (xt) xt.textContent = p.xp + " / " + p.xpNeeded + " XP";
    if (xf) xf.style.width = (p.xpNeeded ? Math.round((p.xp / p.xpNeeded) * 1000) / 10 : 0) + "%";
    if (co) co.textContent = "🪙 " + p.coins;
    if (tag) tag.textContent = "Level " + p.level;
    if (hh) { hh.textContent = ""; hh.append(heartsSvg(p.hp, p.maxHp)); }
    if (gained) { bump(co); bump(xt); }
  }

  function levelToast(ev) {
    const stack = document.getElementById("toastStack");
    if (!stack) return;
    const t = el("div", "toast toast-levelup",
      "LEVEL UP! You reached Level " + ev.level + " — " + ev.title + " (+" + ev.coins_awarded + " coins)");
    stack.append(t);
    setTimeout(() => { t.style.transition = "opacity .3s ease"; t.style.opacity = "0"; setTimeout(() => t.remove(), 300); }, 5500);
  }

  /* -------------------------------------------------------- countdown */
  function startCountdown() {
    stopCountdown();
    const started = Date.now();
    const total = state.secondsLeft;
    const tick = () => {
      const left = Math.max(0, total - Math.floor((Date.now() - started) / 1000));
      const n = document.querySelector('[data-dq="countdown"]');
      if (n) n.textContent = pad2(Math.floor(left / 3600)) + ":" + pad2(Math.floor((left % 3600) / 60)) + ":" + pad2(left % 60);
      if (left <= 0) { stopCountdown(); window.location.reload(); }
    };
    tick();
    countdownTimer = setInterval(tick, 1000);
  }
  function stopCountdown() { if (countdownTimer) { clearInterval(countdownTimer); countdownTimer = null; } }

  /* perfect-run confetti: a few pixel squares that fall once */
  function sparkle(host) {
    const colors = ["#e3b24a", "#b34c28", "#7bb662", "#f3e6c8"];
    for (let i = 0; i < 18; i++) {
      const p = el("i", "dq-confetti");
      p.style.left = Math.round(Math.random() * 100) + "%";
      p.style.background = colors[i % colors.length];
      p.style.animationDelay = (Math.random() * 0.6).toFixed(2) + "s";
      p.style.animationDuration = (1.4 + Math.random() * 1.1).toFixed(2) + "s";
      host.append(p);
      setTimeout(() => p.remove(), 3200);
    }
  }

  /* -------------------------------------------------------- keyboard */
  // Named + removed on page-leave below: this listener lives on
  // `document`, which survives an in-app page switch (page-nav.js)
  // even though this widget's own elements don't. Without the cleanup,
  // navigating away from the dashboard and back would stack up one of
  // these per visit, and the countdown timer's `window.location.reload()`
  // could unexpectedly fire while the user is reading a totally
  // different page.
  function onDailyQuizKeydown(e) {
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    const tag = (e.target && e.target.tagName) || "";
    if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT") return;
    if (busy) return;

    if (view !== "summary") {
      const s = slotData(view);
      if (!s) return;
      if (!s.answered) {
        let idx = -1;
        if (/^[1-9]$/.test(e.key)) idx = parseInt(e.key, 10) - 1;
        else if (/^[a-fA-F]$/.test(e.key)) idx = e.key.toLowerCase().charCodeAt(0) - 97;
        if (idx >= 0 && idx < s.options.length) {
          const b = stageEl.querySelector('.dq-option[data-index="' + idx + '"]');
          if (b && !b.disabled) { e.preventDefault(); b.click(); }
        }
        return;
      }
      if ((e.key === "Enter" && tag !== "BUTTON") || e.key === "ArrowRight") { e.preventDefault(); goNext(); }
    }
  }
  document.addEventListener("keydown", onDailyQuizKeydown);

  document.addEventListener("pq:pageleave", () => {
    stopCountdown();
    document.removeEventListener("keydown", onDailyQuizKeydown);
  }, { once: true });

  render(false);
})();
