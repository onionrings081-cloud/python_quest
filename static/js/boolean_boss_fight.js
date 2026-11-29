/* =========================================================
   Python Quest — Boss Fight: The Ticket Booth
   Front-end for the Boolean and Conditional Village boss (Spoiler).

   The server (services/boolean_boss_service.py) grades every run and owns
   hearts / hint tokens / coins. This file only draws the fight:
   steps on the left, compiler in the middle, terminal on the right.
   Reuses DialogueSystem (dialogue.js) for every conversation.
   ========================================================= */
(() => {
  "use strict";

  const CFG = JSON.parse(document.getElementById("bf-config").textContent);
  const $ = (id) => document.getElementById(id);
  const TOTAL = CFG.steps.length;
  const LS_STATE = "pq_boss_bv_state_" + CFG.userId;
  const LS_INTRO = "pq_boss_bv_intro_" + CFG.userId;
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
    boss:   { name: BOSS, portrait: CFG.img.boss, side: "left", big: true },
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
    b("*The projector flickers. Ticket stubs swirl through the dark like snow, and unspooled film hangs from the box-office ceiling like cobwebs.*"),
    b("Sssso. Another patron wandersss into my Ticket Booth."),
    p("Ticket Booth? Looks more like a haunted popcorn stand. Did you scare off the actual usher?"),
    b("Insssolent. Do you know what I did to thisss village'sss booking sssystem, coder?"),
    p("Let me guess. You let in every troublemaker and turned away every honest customer, and called it quality control."),
    b("Every ssingle verdict, ssscrambled. They call me Spoiler — I don't check conditionsss. I contradict them."),
    p("Contradicting a condition isn't a rule, Spoiler. That's just chaos with a name tag."),
    b("Sssuch confidence. Age checksss, memberssship dealsss, sssshowtime restrictionsss... I have watched a thousand coderss turned away at their own booth."),
    p("Then I'll be the one who doesn't. Fix the booking system first, then we can talk about your spoilers."),
    b("Sssso ssure, for sssomeone whossse terminal isss ssstill empty. Sssstart from nothing, coder. Let'sss ssee who you let in."),
    p("Watch me. One condition at a time — and every clean one prints another ticket."),
    r("Listen up, kid. Every wrong line costs you a heart. Hit zero and you're done."),
    r("Stuck? Drink a Hint Potion and I'll step in and whisper what you're missing."),
    m("And if you're running low on hearts, drink a Life Potion. I'll patch you up myself."),
    p("Hearts, hints, healing. Got it."),
    b("Sssso be it. Sssstep up to the terminal... and mind your conditionsss. Every loossse comparisssson bitesss."),
  ];

  const MID = {
    3: [
      b("An if... one meassly comparisssson... and you think that'sss a rule?"),
      p("Every rule starts with one honest question, Spoiler. You just never learned to ask them."),
    ],
    5: [
      b("An elssse now? You dare give my contradictionsss ssssomewhere to land?"),
      p("That's the point of else, Spoiler. Every condition deserves an answer — even the ones that fail."),
      r("Nice, kid. Every door needs a second one."),
    ],
    9: [
      b("You gave my chaossss a printed recssseipt?! Disssgusting."),
      p("Receipts don't lie. Neither does a discount that actually adds up."),
    ],
    11: [
      b("Wait... you jussst turned your own memberssship off?! Ssssabotage!"),
      p("Not sabotage — a test. and needs both sides honest, Spoiler. One lie and the whole deal falls apart."),
      r("That's the trick with and, kid — half true is still false."),
    ],
    14: [
      b("or?! One truth isss all it takesss now?! You're ssstealing my loopholesss!"),
      p("That's not a loophole, Spoiler. That's just how or works — one clean truth is enough."),
    ],
    17: [
      b("Parenthesesss?! You dare cage my confusssion in neat little groupsss?!"),
      p("Confusion doesn't need a cage, Spoiler. It needs an order — even yours."),
      r("Trickiest rule in the whole booth, kid. You just wrote it clean."),
    ],
    20: [
      b("Gold, Premium... you sssort my patronsss like ticket ssstubsss now?"),
      p("Every seat gets its price, Spoiler. No more guessing which one is correct."),
    ],
  };

  const VICTORY = [
    b("No... my contradictionsss... they're... resssolving..."),
    p("One clean final price, printed once. No scrambled charges, no phantom discounts."),
    b("You ssssealed every loopholesss... with a ssingle recssseipt..."),
    p("Certainty isn't never facing a hard condition, Spoiler. It's knowing exactly which branch to trust."),
    b("*The reels stop unspooling. Ticket stubs settle mid-air and drift to the floor as the wraith dissolves into a wisp of stale popcorn smoke.*"),
    m("Look at that... the Ticket Booth is running clean again. Every seat, every discount, exactly where it should be."),
    r("Not bad, kid. Not bad at all. I'll allow it."),
    p("Careful, Russel. Keep talking like that and I might start to believe you."),
    m("Then let's go home, " + HERO + ". Boolean and Conditional Village owes you everything."),
  ];

  const KO_SCENE = [
    b("Sssso uncertain. Sssso ssslow. Heartsss break like a bad condition, coder."),
    p("...why is my keyboard stuck between True and False?"),
    m("Get up, " + HERO + "! I can patch you with a Life Potion. Or retreat and come back stronger. Your call."),
  ];

  const HEAL_SCENE = [
    m("Hold still, " + HERO + ". This won't hurt... much."),
    m("*Mike pours the Life Potion over your wounds. Warm golden light steadies the flicker in your hands.*"),
    p("Ahh... my hearts are back. Thanks, Mike."),
    b("Sssso you sssteady yourself. It changesss nothing, coder."),
    p("We'll see about that."),
  ];

  const TAUNT_MISS = [
    "Contradiction detected. Sssweet, sssweet error.",
    "Ssso closssse. Sso off by one condition.",
    "Did you forget your elssse again?",
    "Another loosse condition... another heart!",
    "and? or? Even YOU don't know which ticket'sss valid.",
  ];

  const TAUNT_HIT = [
    "Argh! That condition wasss ssound!",
    "Ssstop deciding correctly!",
    "Impossssible... that comparisssson holdsss!",
    "My contradictionsss... they're ssettling to the lassst branch!",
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
  const TOKEN = /(#.*$)|(f?'(?:[^'\\\n]|\\.)*'?|f?"(?:[^"\\\n]|\\.)*"?)|\b(True|False|None)\b|\b(print|type|isinstance|int|float|str|bool|len|round)\b(?=\s*\()|\b(\d+\.?\d*)\b/gm;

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
    termLine("python ticket_booth.py", "cmd");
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
    termLine("python ticket_booth.py", "cmd");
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
      say("Mike the Great", "Hearts restored. Go finish that serpent.", "");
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
        ? "Spoiler creeps closer. Drink a Life Potion to get back up, or retreat and come back stronger."
        : "Spoiler creeps closer — and you can't afford a Life Potion (" + CFG.lifePrice + " coins). Retreat, earn some coins, and come back.";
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
    say(BOSS, "No... my contradictionsss...", "boss hurt");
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
    say(BOSS, "Sssso you come back for more...", "boss");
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

    if (S.step > 1) say(BOSS, "Sssso you return. Sssstep " + S.step + " awaitsss.", "boss");
    else say(BOSS, "Ssssstep up to the terminal, coder...", "boss");

    if (S.hp <= 0) { showKo(false); return; }
    let seen = false;
    try { seen = !!localStorage.getItem(LS_INTRO); localStorage.setItem(LS_INTRO, "1"); } catch (e) { /* ignore */ }
    if (!seen) scene(INTRO, () => codeEl.focus({ preventScroll: true }));
    else codeEl.focus({ preventScroll: true });
  })();
})();
