/* =========================================================
   Python Quest — FINAL BATTLE: The Void Gate
   Front-end for the final boss (Vexar, the Null Archmage).

   One 36-step hands-on project that mixes every village:
   variables, strings, numbers, conditionals, functions, loops,
   dictionaries & sets, classes, and the four pillars of OOP.

   The server (services/final_boss_service.py) grades every run
   and owns hearts / hint tokens / coins. This file only draws the fight:
   steps on the left, compiler in the middle, terminal on the right.
   Reuses DialogueSystem (dialogue.js) for every conversation.
   ========================================================= */
(() => {
  "use strict";

  const CFG = JSON.parse(document.getElementById("bf-config").textContent);
  const $ = (id) => document.getElementById(id);
  const TOTAL = CFG.steps.length;
  const LS_STATE = "pq_final_state_" + CFG.userId;
  const LS_INTRO = "pq_final_intro_" + CFG.userId;
  const HERO = CFG.heroName;
  const BOSS = CFG.bossName;

  const S = {
    step: 1,
    cleared: 0,
    hp: CFG.state.hp,
    maxHp: CFG.state.max_hp,
    coins: CFG.state.coins,
    hints: CFG.state.hint_tokens,
    busy: false,
    scene: false,
    over: false,
    opened: new Set(),
    replay: CFG.alreadyDefeated,
  };

  /* ---------------------------------------------------------
     Small helpers: storage, toast, sound
     --------------------------------------------------------- */
  function save() {
    try { localStorage.setItem(LS_STATE, JSON.stringify({ step: S.step, code: $("code").value })); } catch (e) { /* private mode */ }
  }
  function load() {
    try { return JSON.parse(localStorage.getItem(LS_STATE) || "null"); } catch (e) { return null; }
  }
  function clearSaved() { try { localStorage.removeItem(LS_STATE); } catch (e) { /* ignore */ } }

  let toastTimer = null;
  function toast(msg) {
    const el = $("toast");
    el.textContent = msg;
    el.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => el.classList.remove("show"), 3200);
  }

  let actx = null;
  function beep(freq, dur, type = "square", vol = 0.045, delay = 0) {
    if (!CFG.soundOn) return;
    try {
      actx = actx || new (window.AudioContext || window.webkitAudioContext)();
      const t0 = actx.currentTime + delay;
      const osc = actx.createOscillator();
      const gain = actx.createGain();
      osc.type = type;
      osc.frequency.setValueAtTime(freq, t0);
      gain.gain.setValueAtTime(vol, t0);
      gain.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
      osc.connect(gain).connect(actx.destination);
      osc.start(t0);
      osc.stop(t0 + dur);
    } catch (e) { /* audio blocked — fine */ }
  }
  const sfx = {
    hit:  () => { beep(180, 0.09, "sawtooth"); beep(320, 0.12, "square", 0.05, 0.08); },
    hurt: () => { beep(200, 0.12, "sawtooth", 0.06); beep(110, 0.22, "sawtooth", 0.06, 0.1); },
    heal: () => { [392, 523, 659, 784].forEach((f, i) => beep(f, 0.14, "triangle", 0.06, i * 0.09)); },
    win:  () => { [523, 659, 784, 1046].forEach((f, i) => beep(f, 0.2, "square", 0.05, i * 0.14)); },
    ko:   () => { [300, 240, 180, 120].forEach((f, i) => beep(f, 0.22, "sawtooth", 0.06, i * 0.16)); },
  };

  /* ---------------------------------------------------------
     Dialogue (single DialogueSystem instance, reused per scene)
     --------------------------------------------------------- */
  const CHARS = {
    boss:   { name: BOSS, portrait: CFG.img.boss, side: "left" },   // tall, hooded archmage
    mike:   { name: "Mike the Great", portrait: CFG.img.mike, side: "left" },
    russel: { name: "Russel", portrait: CFG.img.russel, side: "left" },
    player: { name: HERO, portrait: CFG.img.hero, side: "right" },
  };
  const vn = new DialogueSystem({ characters: CHARS, script: [] });
  const ATK = window.BossAttacks ? window.BossAttacks.create({ heroPortrait: CFG.img.hero, heroName: HERO, bossName: BOSS }) : null;

  function scene(script, done) {
    S.scene = true;
    vn.script = script;
    vn.onComplete = () => { S.scene = false; if (done) done(); };
    vn.play(true);
  }
  const b = (line) => ({ speaker: "boss", line });
  const p = (line) => ({ speaker: "player", line });
  const m = (line) => ({ speaker: "mike", line });
  const r = (line) => ({ speaker: "russel", line });

  const INTRO = [
    b("*The sky above the realm tears open like burnt paper. A whirl of violet void energy spirals down onto the Void Gate, and from its center steps a hooded figure in black armor, silver runes crawling along his cloak. Everything his gloved hand touches goes quiet, and turns into None.*"),
    b("So. The little keeper who walked through all nine villages. I am VEXAR, the Null Archmage."),
    p("Vexar... so you're the one blanking out the villages. Variables, strings, numbers, all of it gone empty."),
    b("Not erased. SIMPLIFIED. Every value, every name, every object... one day it all ends as None. No bugs. No errors. No code."),
    p("That's not a world. That's a blank file."),
    b("Exactly! Peace. Silence. Null. And the Void Gate will carry it to every village, one by one."),
    m("Listen close, " + HERO + ". The Void Gate can only be sealed by a ritual program, one single void_gate.py that uses EVERYTHING you learned. Variables, strings, numbers, logic, functions, loops, dictionaries, classes, and the four pillars of OOP."),
    r("Thirty-six steps, kid. Keep ALL your earlier code. It's one big project, not thirty-six small ones, and every step builds on the last."),
    r("Same rules as before. Every wrong run costs a heart. A Hint Potion buys you a whisper from me, and Mike can patch you up with a Life Potion."),
    p("Nine villages, nine bosses. I've seen every trick you've got, Vexar."),
    b("You've seen NINE serpents. I am not a serpent. I am the reason they exist. Show me your code, little keeper, and let us see if even one line survives the void."),
    p("Watch me. Salamat, Mike. Salamat, Russel. Let's seal this gate."),
  ];

  const MID = {
    3: [
      b("Names, types, a converted number... you hold your values tightly, little keeper."),
      p("Every village starts here, Vexar. If you can't name it and type it, you can't keep it."),
    ],
    6: [
      b("Words! Slice them, trim them, rename them... I will silence every one!"),
      p("Strings never change in place, so there's nothing for you to overwrite. strip(), title() and replace() all hand me a NEW string."),
    ],
    9: [
      b("Numbers! Damage, crates, mana... I shall divide it all by zero!"),
      p("// and % split the crates evenly, and round() keeps the decimals honest."),
      r("Don't tell him that dividing by zero actually works on programs, kid. Let him find out."),
    ],
    12: [
      b("A rank. A gate that opens only for the worthy. Who decides who passes?!"),
      p("The conditions do. and, or, not, and a whole if / elif / else. Your void doesn't get a vote."),
      r("And the empty loot list was falsy, so 'Empty bag' showed up exactly when it should. Nice."),
    ],
    16: [
      b("Functions... reusable spells. And a shield that changes from the OUTSIDE?!"),
      p("A local shield stays local. To change the real one I declared global. Scope decides what a name can reach, Vexar."),
    ],
    21: [
      b("Lists! Loops! You walk through everything one item at a time, and it never ends!"),
      p("It ends, because every loop has an end condition. for, range, enumerate, zip, while, comprehensions, even a lambda."),
      m("The whole Loops and Sequence Village is cheering for you, " + HERO + "."),
    ],
    25: [
      b("Keys and values... a whole archive of names. I will swallow every key!"),
      p("Then I'll use .get() with a default, so a missing key never crashes me. And sets keep only what is unique."),
      r("Counting words with a dictionary. That one never gets old, kid."),
    ],
    29: [
      b("A blueprint?! You turned the guardian into a template I can't erase?!"),
      p("A class is the blueprint, and aria and rook are real objects built from it. Methods, __str__, __eq__, even setattr at run time."),
    ],
    30: [
      b("I reached for the hp... and the property REFUSED me?!"),
      p("The hp is private now. The setter checks the value first, so a negative number raises ValueError and the real hp survives."),
      r("Encapsulation, kid. This is how real libraries guard their data."),
    ],
    31: [
      b("A Mage that borrows EVERYTHING from the Hero?!"),
      p("That's inheritance. Merlin is a Hero with mana, and super().__init__ sets up the Hero part properly."),
    ],
    32: [
      b("Three heroes, one call, three different answers!"),
      p("Polymorphism. The loop just says attack(), and each class answers in its own way. Even Rook, who is down, answers correctly."),
    ],
    33: [
      b("A spell that cannot even exist until somebody fills in its power?!"),
      p("Spell is a contract. Python refuses to create it directly, and Fireball and Heal each keep their end of the deal."),
      r("Textbook, kid. That TypeError is the contract doing its job."),
    ],
    34: [
      b("A Party full of heroes, and I can't reach inside it?!"),
      p("The Party HAS heroes, and keeps its list private. It only hands out a copy, so nobody sneaks a member in or out."),
    ],
    35: [
      b("Forty-eight... then eighty... NO. The Gate's energy is draining!"),
      p("Damage is power times level, divided by 10. Aria took the first bite and Merlin finished it. One step left, Vexar."),
      r("It's sealed by hand, kid. Now make the Ritual do it for real."),
    ],
  };

  const VICTORY = [
    b("Impossible... every pillar... every village... all standing together in a single file..."),
    p("That's what you never understood, Vexar. Nine villages were never nine separate worlds. Variables, strings, numbers, logic, functions, loops, dictionaries, classes and objects all work together."),
    b("A Hero... a Mage... a Party... a Spell... a Gate... and a Ritual to bind them all. You didn't erase a single thing. You BUILT it."),
    p("That's what code is for. Not to turn everything into None, but to make something out of nothing."),
    b("*The violet void folds in on itself. The Void Gate shrieks, then seals with a sound like a book closing. Vexar's hood falls back, and for one moment the archmage looks almost relieved before the dark dissolves into drifting sparks.*"),
    m("It's quiet... the good kind of quiet. Every village is back, " + HERO + ". Every variable, every string, every object."),
    r("Thirty-six steps, one program, zero crashes at the end. I'll say it once, kid: that was impressive."),
    p("Careful, Russel. Keep talking like that and I might actually start to believe you."),
    m("The whole realm owes you its code, " + HERO + ". You've mastered Python, but the best programmers never stop building. Go on. Make something nobody has made yet."),
  ];

  const KO_SCENE = [
    b("Another error, another heart. The void doesn't crash, coder. It simply waits."),
    p("...the gate is still open, and my terminal keeps screaming."),
    m("Get up, " + HERO + "! I can patch you with a Life Potion. Or retreat, review the villages, and come back stronger. Your call."),
  ];

  const HEAL_SCENE = [
    m("Hold still, " + HERO + ". Mike the Great does not lose his heroes to a missing colon."),
    m("*Mike pours the Life Potion over your wounds. Warm golden light pushes the cold of the void back from your hands.*"),
    p("Ahh... my hearts are back. Salamat, Mike."),
    b("So you steady yourself. Good. It would be dull if you stopped now."),
    p("Not a chance. Watch me."),
  ];

  const TAUNT_MISS = [
    "One wrong line, and the void grows a little wider.",
    "Everything you build... None.",
    "A missing colon. A missing self. A missing heart.",
    "The Gate hungers for your mistakes, keeper.",
    "Null... null... null... and a little bit of you.",
  ];

  const TAUNT_HIT = [
    "Argh! That value is actually kept!",
    "Impossible... that code runs clean!",
    "The void... it's shrinking!",
    "Stop being so well-structured!",
    "Another line holds. Another crack in my gate!",
  ];
  const pick = (arr) => arr[Math.floor(Math.random() * arr.length)];

  /* ---------------------------------------------------------
     Arena: hearts, boss bar, speech, animations
     --------------------------------------------------------- */
  const HEART = [
    ".XX...XX.",
    "XXXX.XXXX",
    "XXXXXXXXX",
    "XXXXXXXXX",
    ".XXXXXXX.",
    "..XXXXX..",
    "...XXX...",
    "....X....",
  ];
  function heartSvg(full) {
    let rects = "";
    HEART.forEach((row, y) => {
      [...row].forEach((c, x) => {
        if (c !== "X") return;
        let fill = full ? "#e0432f" : "#2c2230";
        if (full && (y === 1 && (x === 1 || x === 2))) fill = "#ff9a86"; // highlight
        rects += `<rect x="${x}" y="${y}" width="1" height="1" fill="${fill}"/>`;
      });
    });
    return `<svg class="bf-heart" viewBox="0 0 9 8" shape-rendering="crispEdges" role="img" aria-label="${full ? "full" : "empty"} heart">${rects}</svg>`;
  }
  function renderHearts(animate) {
    const box = $("hearts");
    box.innerHTML = "";
    for (let i = 0; i < S.maxHp; i++) {
      const wrap = document.createElement("span");
      wrap.innerHTML = heartSvg(i < S.hp);
      const svg = wrap.firstChild;
      if (animate === "lose" && i === S.hp) svg.classList.add("lose");
      if (animate === "gain" && i < S.hp) svg.classList.add("gain");
      box.appendChild(svg);
    }
    $("hpLabel").textContent = S.hp + " / " + S.maxHp + " hearts";
  }

  function renderBoss(hitIndex) {
    const bar = $("bossBar");
    bar.innerHTML = "";
    const left = TOTAL - S.cleared;
    for (let i = 0; i < TOTAL; i++) {
      const seg = document.createElement("i");
      seg.className = "seg" + (i < left ? " full" : "");
      if (hitIndex !== undefined && i === hitIndex) seg.classList.add("hit");
      bar.appendChild(seg);
    }
    $("bossHpText").textContent = "HP " + left + " / " + TOTAL;
  }

  function renderBag() {
    $("coinCount").textContent = S.coins;
    $("btnHeal").disabled = S.hp >= S.maxHp;
    disarm();   // also refreshes the potion labels
  }

  function say(who, text, cls) {
    const box = $("say");
    box.className = "bf-say " + (cls || "");
    $("sayWho").textContent = who;
    $("sayText").textContent = text;
  }

  function floatText(text, cls, host, x, y) {
    const el = document.createElement("div");
    el.className = "bf-float " + cls;
    el.textContent = text;
    el.style.left = x + "px";
    el.style.top = y + "px";
    host.appendChild(el);
    setTimeout(() => el.remove(), 1200);
  }
  function retrigger(el, cls) {
    el.classList.remove(cls);
    void el.offsetWidth;
    el.classList.add(cls);
  }
  function flash(kind) { retrigger($("flash"), kind); }

  function animHeroHit() {
    const arena = $("arena");
    retrigger(arena, "shake");
    retrigger($("bossArt"), "lunge");
    flash("red");
    const r = $("hearts").getBoundingClientRect();
    const a = arena.getBoundingClientRect();
    floatText("-1 ♥", "bad", arena, r.left - a.left + 10, r.top - a.top - 8);
  }
  function animBossHit() {
    retrigger($("bossArt"), "hit");
    const a = $("arena").getBoundingClientRect();
    const r = $("bossArt").getBoundingClientRect();
    floatText("-1 HP", "good", $("arena"), r.left - a.left + r.width * 0.45, r.top - a.top + 30);
  }

  /* ---------------------------------------------------------
     Steps panel (left)
     --------------------------------------------------------- */
  function renderSteps() {
    const list = $("stepsList");
    list.innerHTML = "";
    CFG.steps.forEach((st, i) => {
      const n = i + 1;
      const state = n < S.step ? "done" : n === S.step ? "current" : "locked";
      const open = state === "current" || (state === "done" && S.opened.has(n));

      const sec = document.createElement("section");
      sec.className = "bf-step";
      sec.dataset.state = state;
      sec.id = "step-" + n;

      const head = document.createElement("button");
      head.type = "button";
      head.className = "bf-step-head";
      head.disabled = state === "locked";
      const mark = state === "done" ? "✔ done" : state === "current" ? "▶ now" : "🔒";
      head.innerHTML = `<span>Step ${n}</span><span>${mark}</span>`;
      if (state === "done") {
        head.addEventListener("click", () => {
          if (S.opened.has(n)) S.opened.delete(n); else S.opened.add(n);
          renderSteps();
        });
      }
      sec.appendChild(head);

      if (open) {
        const body = document.createElement("div");
        body.className = "bf-step-body";
        st.blocks.forEach((blk) => {
          const el = document.createElement(blk.type === "code" ? "pre" : "p");
          el.textContent = blk.text;   // textContent: step text is never parsed as HTML
          body.appendChild(el);
        });
        sec.appendChild(body);
      }
      list.appendChild(sec);
    });
    $("stepCount").textContent = Math.min(S.step, TOTAL) + " / " + TOTAL;
    const cur = $("step-" + Math.min(S.step, TOTAL));
    if (cur) {   // scroll only the steps list — never the whole page
      const top = cur.getBoundingClientRect().top - list.getBoundingClientRect().top + list.scrollTop - 8;
      list.scrollTo({ top: Math.max(0, top), behavior: "smooth" });
    }
  }

  /* ---------------------------------------------------------
     Compiler (middle): line numbers + light syntax colour
     --------------------------------------------------------- */
  const codeEl = $("code");
  const esc = (s) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  const TOKEN = /(#.*$)|(f?'(?:[^'\\\n]|\\.)*'?|f?"(?:[^"\\\n]|\\.)*"?)|\b(True|False|None)\b|\b(print|type|isinstance|issubclass|int|float|str|bool|len|round|enumerate|range|list|sum|sorted|max|min|zip|super|hasattr|getattr|setattr)\b(?=\s*\()|\b(\d+\.?\d*)\b/gm;

  function highlight(text) {
    let out = "", last = 0, mt;
    TOKEN.lastIndex = 0;
    while ((mt = TOKEN.exec(text)) !== null) {
      out += esc(text.slice(last, mt.index));
      const cls = mt[1] ? "c" : mt[2] ? "s" : mt[3] ? "k" : mt[4] ? "f" : "n";
      out += `<span class="${cls}">${esc(mt[0])}</span>`;
      last = mt.index + mt[0].length;
      if (mt[0].length === 0) TOKEN.lastIndex++;
    }
    return out + esc(text.slice(last));
  }
  function refreshEditor() {
    const text = codeEl.value;
    $("hl").innerHTML = highlight(text) + "\n ";
    const lines = text.split("\n").length;
    let nums = "";
    for (let i = 1; i <= lines; i++) nums += i + (i < lines ? "\n" : "");
    $("gutter").textContent = nums;
    syncScroll();
  }
  function syncScroll() {
    $("hl").scrollTop = codeEl.scrollTop;
    $("hl").scrollLeft = codeEl.scrollLeft;
    $("gutter").scrollTop = codeEl.scrollTop;
  }
  let saveTimer = null;
  codeEl.addEventListener("input", () => { refreshEditor(); clearTimeout(saveTimer); saveTimer = setTimeout(save, 250); });
  codeEl.addEventListener("scroll", syncScroll);
  codeEl.addEventListener("keydown", (e) => {
    if (e.key === "Tab") {
      e.preventDefault();
      const s = codeEl.selectionStart, en = codeEl.selectionEnd;
      codeEl.value = codeEl.value.slice(0, s) + "    " + codeEl.value.slice(en);
      codeEl.selectionStart = codeEl.selectionEnd = s + 4;
      refreshEditor();
    } else if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) {
      e.preventDefault();
      run();
    }
  });

  /* ---------------------------------------------------------
     Terminal (right)
     --------------------------------------------------------- */
  const term = $("term");
  function termClear() { term.innerHTML = ""; }
  function termLine(text, cls) {
    const d = document.createElement("div");
    d.className = cls;
    d.textContent = text;
    term.appendChild(d);
    term.scrollTop = term.scrollHeight;
    return d;
  }
  function termIdle() {
    termClear();
    termLine("Waiting for your code...", "sys");
    termLine("Press RUN CODE (or Ctrl + Enter) to run it.", "sys");
    const c = document.createElement("span");
    c.className = "cursor";
    term.appendChild(c);
  }

  /* ---------------------------------------------------------
     Actions: run, hint, heal
     --------------------------------------------------------- */
  function locked() { return S.busy || S.scene || S.over; }

  async function postJson(url, body) {
    const res = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body || {}),
      credentials: "same-origin",
    });
    return res.json();
  }
  function applyState(d) {
    if (typeof d.hp === "number") S.hp = d.hp;
    if (typeof d.max_hp === "number") S.maxHp = d.max_hp;
    if (typeof d.coins === "number") S.coins = d.coins;
    if (typeof d.hint_tokens === "number") S.hints = d.hint_tokens;
  }

  async function run() {
    if (locked()) return;
    if (S.hp <= 0) { showKo(false); return; }
    S.busy = true;
    $("btnRun").disabled = true;
    termClear();
    termLine("python void_gate.py", "cmd");
    termLine("Running...", "sys");

    let d;
    try {
      d = await postJson(CFG.urls.run, { step: S.step, code: codeEl.value });
    } catch (e) {
      termClear();
      termLine("Couldn't reach the server. Check your connection and run again.", "err");
      S.busy = false; $("btnRun").disabled = false;
      return;
    }
    S.busy = false;
    $("btnRun").disabled = false;

    if (!d.ok) {
      applyState(d); renderHearts(); renderBag();
      if (d.error === "no_hp") { showKo(false); return; }
      termClear();
      termLine(d.error || "Something went wrong.", "err");
      return;
    }

    // ---- terminal output ----
    const hpBefore = S.hp;
    applyState(d);
    const lostHeart = S.hp < hpBefore;   // sandbox-rule blocks don't cost a heart
    termClear();
    termLine("python void_gate.py", "cmd");
    if (d.stdout) termLine(d.stdout, "out");
    if (d.stderr) termLine(d.stderr, "err");
    if (!d.stdout && !d.stderr) {
      if (d.passed && d.prints_expected === false) {
        termLine("(no output — this step just sets up values, nothing to print yet)", "sys");
      } else {
        termLine("(no output)", "sys");
      }
    }

    if (d.passed) {
      termLine("✔ " + d.message, "ok");
      onStepCleared(d);
    } else {
      termLine("✖ " + d.message + (lostHeart ? "  (-1 ♥)" : ""), "bad");
      onMistake(lostHeart);
    }
  }

  function onMistake(lostHeart) {
    renderHearts(lostHeart ? "lose" : undefined);
    renderBag();
    if (lostHeart) {
      sfx.hurt();
      animHeroHit();
      if (ATK) ATK.boss();
      say(BOSS, pick(TAUNT_MISS), "boss hurt");
    } else {
      say("Sandbox", "That code isn't allowed here, so it didn't cost a heart.", "");
    }
    if (S.hp <= 0) setTimeout(() => showKo(true), 900);
  }

  function onStepCleared(d) {
    S.cleared = d.step;
    renderHearts(); renderBag();
    renderBoss(TOTAL - d.step);
    animBossHit();
    if (ATK) ATK.hero(d.step >= TOTAL);
    sfx.hit();

    if (d.step >= TOTAL) { victory(d); return; }

    S.step = d.step + 1;
    save();
    renderSteps();
    say(BOSS, pick(TAUNT_HIT), "boss");
    const after = () => codeEl.focus({ preventScroll: true });
    if (MID[d.step]) setTimeout(() => scene(MID[d.step], after), 850);
  }

  /* ---------------------------------------------------------
     Hint Potion -> Russel
     --------------------------------------------------------- */
  let armed = null, armTimer = null;
  function disarm() {
    clearTimeout(armTimer);
    if (armed) { armed.classList.remove("armed"); }
    armed = null;
    renderBagLabels();
  }
  function renderBagLabels() {
    $("hintSub").textContent = S.hints > 0 ? "×" + S.hints + " in bag" : "Buy · " + CFG.hintPrice + " 🪙";
    $("healSub").textContent = S.hp >= S.maxHp ? "Hearts are full" : "Full ♥ · " + CFG.lifePrice + " 🪙";
  }
  // Coin-spending potions need a second click within 3s, so a stray click never costs coins.
  function confirmClick(btn, subEl, price) {
    if (armed === btn) { disarm(); return true; }
    disarm();
    armed = btn;
    btn.classList.add("armed");
    subEl.textContent = "Click again · " + price + " 🪙";
    armTimer = setTimeout(disarm, 3000);
    return false;
  }

  async function useHint() {
    if (locked()) return;
    if (S.hints <= 0 && !confirmClick($("btnHint"), $("hintSub"), CFG.hintPrice)) return;
    disarm();
    S.busy = true;
    let d;
    try { d = await postJson(CFG.urls.hint, { step: S.step }); }
    catch (e) { S.busy = false; toast("Couldn't reach the server."); return; }
    S.busy = false;
    applyState(d); renderBag();
    if (!d.ok) { toast(d.error || "Couldn't use the potion."); return; }
    const lines = [r("Psst, kid. That potion's working. Listen close.")]
      .concat(d.lines.map((l) => ({ ...r(l), copyable: true })))
      .concat([p("Got it. Thanks, Russel.")]);
    scene(lines, () => codeEl.focus({ preventScroll: true }));
  }

  /* ---------------------------------------------------------
     Life Potion -> Mike the Great
     --------------------------------------------------------- */
  async function useHeal(fromKo) {
    if (S.busy || S.scene) return;
    if (S.hp >= S.maxHp) { toast("Your hearts are already full."); return; }
    if (!fromKo && !confirmClick($("btnHeal"), $("healSub"), CFG.lifePrice)) return;
    disarm();
    S.busy = true;
    let d;
    try { d = await postJson(CFG.urls.heal, {}); }
    catch (e) { S.busy = false; toast("Couldn't reach the server."); return; }
    S.busy = false;
    if (!d.ok) { applyState(d); renderBag(); toast(d.error || "Couldn't use the potion."); return; }

    $("koModal").classList.remove("open");
    S.coins = d.coins;
    $("coinCount").textContent = S.coins;
    scene(HEAL_SCENE, () => {
      applyState(d);
      renderHearts("gain"); renderBag();
      flash("green");
      sfx.heal();
      const a = $("arena").getBoundingClientRect();
      const h = $("hearts").getBoundingClientRect();
      floatText("♥ FULL", "good", $("arena"), h.left - a.left + 10, h.top - a.top - 8);
      say("Mike the Great", "Hearts restored. Now go seal that gate.", "");
      codeEl.focus({ preventScroll: true });
    });
  }

  /* ---------------------------------------------------------
     K.O. and victory
     --------------------------------------------------------- */
  function showKo(playScene) {
    if (S.over) return;
    const open = () => {
      $("koText").textContent = S.coins >= CFG.lifePrice
        ? "Vexar's void creeps closer around the Gate. Drink a Life Potion to get back up, or retreat and come back stronger."
        : "Vexar's void creeps closer around the Gate, and you can't afford a Life Potion (" + CFG.lifePrice + " coins). Retreat, earn some coins, and come back.";
      $("btnKoHeal").disabled = S.coins < CFG.lifePrice;
      $("koModal").classList.add("open");
    };
    if (playScene) { sfx.ko(); scene(KO_SCENE, open); } else { open(); }
  }

  function victory(d) {
    S.over = true;
    S.step = TOTAL + 1;          // every step shows as done
    renderSteps();
    clearSaved();
    retrigger($("bossArt"), "defeated");
    say(BOSS, "No... my void... my gate... it was all... code...", "boss hurt");
    sfx.win();
    setTimeout(() => scene(VICTORY, () => showWin(d)), 1400);
  }

  function showWin(d) {
    const box = $("winRewards");
    box.innerHTML = "";
    const add = (t) => { const el = document.createElement("div"); el.textContent = t; box.appendChild(el); };
    if (d.first_win) {
      add("+" + d.boss_xp + " XP   +" + d.boss_coins + " 🪙");
      (d.level_events || []).forEach((ev) => add("🎉 LEVEL UP! Level " + ev.level + " — " + ev.title));
      (d.achievements || []).forEach((a) => add("🏆 Achievement unlocked: " + a.name));
    } else {
      add("Practice run — no rewards this time.");
    }
    // restart the "printing" animation each time the card is shown
    const card = $("reportCard");
    const clone = card.cloneNode(true);
    card.parentNode.replaceChild(clone, card);
    $("winModal").classList.add("open");
  }

  function fightAgain() {
    $("winModal").classList.remove("open");
    S.step = 1; S.cleared = 0; S.over = false; S.replay = true;
    S.opened.clear();
    codeEl.value = "";
    $("bossArt").classList.remove("defeated");
    $("practiceTag").classList.add("on");
    $("practiceTag").textContent = "· Practice run — no rewards";
    save(); refreshEditor(); renderSteps(); renderBoss(); renderHearts(); renderBag();
    termIdle();
    say(BOSS, "You dare come back to the Gate? Again?", "boss");
    codeEl.focus({ preventScroll: true });
  }

  /* ---------------------------------------------------------
     Wire up + boot
     --------------------------------------------------------- */
  $("btnRun").addEventListener("click", run);
  $("btnHint").addEventListener("click", useHint);
  $("btnHeal").addEventListener("click", () => useHeal(false));
  $("btnKoHeal").addEventListener("click", () => useHeal(true));
  $("btnAgain").addEventListener("click", fightAgain);
  $("btnReplayIntro").addEventListener("click", () => { if (!S.busy && !S.scene) scene(INTRO, () => codeEl.focus({ preventScroll: true })); });

  (function boot() {
    const saved = load();
    if (saved && Number.isInteger(saved.step) && saved.step >= 1 && saved.step <= TOTAL) {
      S.step = saved.step;
      S.cleared = saved.step - 1;
      codeEl.value = typeof saved.code === "string" ? saved.code : "";
    }
    refreshEditor(); renderSteps(); renderBoss(); renderHearts(); renderBag(); termIdle();

    if (S.step > 1) say(BOSS, "You return, keeper. Step " + S.step + " awaits.", "boss");
    else say(BOSS, "Step up to the Gate, keeper. Show me your first line.", "boss");

    if (S.hp <= 0) { showKo(false); return; }
    let seen = false;
    try { seen = !!localStorage.getItem(LS_INTRO); localStorage.setItem(LS_INTRO, "1"); } catch (e) { /* ignore */ }
    if (!seen) scene(INTRO, () => codeEl.focus({ preventScroll: true }));
    else codeEl.focus({ preventScroll: true });
  })();
})();
