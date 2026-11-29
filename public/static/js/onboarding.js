/* =========================================================
   Python Quest — First-time onboarding (standalone page)
   Stages come from the server (window.__OB__.stage) and every move
   forward is saved there, so refresh / logout / closing the browser
   always resumes at the right place. localStorage is only used for
   the sound preference (same key as the in-game music).
   ========================================================= */
(function () {
  "use strict";
  const S = window.__OB__;
  const $ = (id) => document.getElementById(id);
  const reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const stageEl = $("obStage");

  /* ---------------------------------------------------- server calls */
  async function post(url, body) {
    try {
      const r = await fetch(url, {
        method: "POST", credentials: "same-origin",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body || {}),
      });
      const d = await r.json().catch(() => null);
      if (!d) return { ok: false, error: "Your session may have expired. Please log in again." };
      return d;
    } catch (e) {
      return { ok: false, error: "Network problem. Check your connection and try again." };
    }
  }

  /* ---------------------------------------------------- sound */
  const MUTE_KEY = "pq_bgm_muted";   // same keys as the in-game music (bg-music.js)
  const VOL_KEY = "pq_bgm_volume";
  const POS_KEY = "pq_bgm_pos_medieval";
  let muted = false;
  try { muted = localStorage.getItem(MUTE_KEY) === "1"; } catch (e) {}

  const music = new Audio("/static/audio/medieval-theme.mp3");
  music.loop = true;
  music.preload = "auto";
  try {
    const v = parseFloat(localStorage.getItem(VOL_KEY));
    music.volume = isNaN(v) ? 0.4 : Math.min(v, 0.6);
    const pos = parseFloat(sessionStorage.getItem(POS_KEY));
    if (!isNaN(pos) && isFinite(pos)) music.currentTime = pos;
  } catch (e) { music.volume = 0.4; }
  music.muted = muted;

  function playMusic() {
    if (muted) return;
    const p = music.play();
    if (p && p.catch) p.catch(() => {});
  }
  // Browsers block autoplay until the first click/tap/key: start then.
  ["pointerdown", "keydown"].forEach((ev) => document.addEventListener(ev, function once() {
    playMusic(); document.removeEventListener(ev, once);
  }, { passive: true }));
  window.addEventListener("pagehide", () => {
    try { sessionStorage.setItem(POS_KEY, String(music.currentTime || 0)); } catch (e) {}
  });

  let ac = null;
  function audioCtx() {
    if (!ac) { try { ac = new (window.AudioContext || window.webkitAudioContext)(); } catch (e) { ac = null; } }
    if (ac && ac.state === "suspended") ac.resume().catch(() => {});
    return ac;
  }
  function tone(freq, dur, type, vol, when, endFreq) {
    if (muted) return;
    const a = audioCtx(); if (!a || a.state !== "running") return;
    const t0 = a.currentTime + (when || 0);
    const o = a.createOscillator(), g = a.createGain();
    o.type = type || "square";
    o.frequency.setValueAtTime(freq, t0);
    if (endFreq) o.frequency.exponentialRampToValueAtTime(endFreq, t0 + dur);
    g.gain.setValueAtTime(vol || 0.03, t0);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
    o.connect(g); g.connect(a.destination);
    o.start(t0); o.stop(t0 + dur + 0.03);
  }
  const sfx = {
    blip: () => tone(280 + Math.random() * 70, 0.04, "square", 0.015),
    whoosh: () => tone(180, 0.5, "sawtooth", 0.02, 0, 700),
    chime: () => [523, 659, 784, 1047].forEach((f, i) => tone(f, 0.28, "triangle", 0.05, i * 0.09)),
    click: () => tone(420, 0.05, "square", 0.02),
  };

  const ICON_ON = '<svg viewBox="0 0 16 16" fill="currentColor" shape-rendering="crispEdges"><path d="M2 6h3l3-3v10L5 10H2z"/><path d="M10 5h1v6h-1zM12 3h1v10h-1z"/></svg>';
  const ICON_OFF = '<svg viewBox="0 0 16 16" fill="currentColor" shape-rendering="crispEdges"><path d="M2 6h3l3-3v10L5 10H2z"/><path d="M10 6h1v1h1v1h1V7h1V6h-1V5h-1v1h-1V5h-1zM11 8h1v1h-1zM10 9h1v1h1v1h-1v-1h-1z"/></svg>';
  function paintSound() {
    $("obSoundIcon").innerHTML = muted ? ICON_OFF : ICON_ON;
    $("obSoundLabel").textContent = muted ? "Sound off" : "Sound on";
    $("obSound").setAttribute("aria-pressed", muted ? "false" : "true");
  }
  $("obSound").addEventListener("click", () => {
    muted = !muted;
    try { localStorage.setItem(MUTE_KEY, muted ? "1" : "0"); } catch (e) {}
    music.muted = muted;
    if (!muted) { playMusic(); sfx.click(); } else { music.pause(); }
    paintSound();
  });
  paintSound();

  /* ---------------------------------------------------- embers (canvas) */
  (function embers() {
    const cv = $("obFx"); if (!cv || reduce) return;
    const ctx = cv.getContext("2d");
    let w = 0, h = 0, dpr = Math.min(window.devicePixelRatio || 1, 1.5);
    const N = window.innerWidth < 700 ? 34 : 64;
    const COLORS = ["#b48cff", "#7650ad", "#e8b84a", "#f3d9a4"];
    const P = [];
    function size() { w = cv.clientWidth; h = cv.clientHeight; cv.width = w * dpr; cv.height = h * dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0); }
    function spawn(p, first) {
      p.x = Math.random() * w; p.y = first ? Math.random() * h : h + 10;
      p.s = (Math.random() < 0.25 ? 4 : 2); p.vy = 0.15 + Math.random() * 0.55; p.vx = (Math.random() - 0.5) * 0.25;
      p.c = COLORS[(Math.random() * COLORS.length) | 0]; p.a = 0.25 + Math.random() * 0.6; p.t = Math.random() * 6;
      return p;
    }
    size(); window.addEventListener("resize", size);
    for (let i = 0; i < N; i++) P.push(spawn({}, true));
    (function tick() {
      if (!document.hidden) {
        ctx.clearRect(0, 0, w, h);
        for (const p of P) {
          p.t += 0.03; p.y -= p.vy; p.x += p.vx + Math.sin(p.t) * 0.2;
          if (p.y < -10) spawn(p, false);
          ctx.globalAlpha = p.a * (0.6 + 0.4 * Math.sin(p.t * 2));
          ctx.fillStyle = p.c; ctx.fillRect(p.x | 0, p.y | 0, p.s, p.s);
        }
        ctx.globalAlpha = 1;
      }
      requestAnimationFrame(tick);
    })();
  })();

  /* ---------------------------------------------------- helpers */
  function showScreen(id) {
    document.querySelectorAll(".ob-screen").forEach((s) => { s.hidden = (s.id !== id); });
  }
  function fadeThen(fn) {
    const f = $("obFade");
    f.classList.add("on");
    setTimeout(() => { fn(); requestAnimationFrame(() => f.classList.remove("on")); }, reduce ? 50 : 700);
  }
  function announce(text) { const l = $("obLive"); if (l) l.textContent = text; }

  function makeTyper(el, talkEl) {
    let timer = null, full = "", active = false, cb = null;
    function stop() {
      clearInterval(timer); timer = null; active = false;
      el.classList.remove("typing"); if (talkEl) talkEl.classList.remove("talking");
    }
    return {
      start(text, onDone, speed) {
        stop(); full = text; cb = onDone || null; announce(text);
        if (reduce) { el.textContent = text; if (cb) cb(); return; }
        let i = 0; el.textContent = ""; active = true;
        el.classList.add("typing"); if (talkEl) talkEl.classList.add("talking");
        timer = setInterval(() => {
          i++; el.textContent = full.slice(0, i);
          if (i % 3 === 0 && full[i - 1] !== " ") sfx.blip();
          if (i >= full.length) { stop(); if (cb) cb(); }
        }, speed || 22);
      },
      finish() { if (!active) return false; stop(); el.textContent = full; if (cb) cb(); return true; },
      stop,
      get active() { return active; },
    };
  }

  /* nickname rules (mirror of services/onboarding_service.validate_nickname) */
  function cleanNick(raw) {
    const nick = String(raw || "").replace(/\s+/g, " ").trim();
    if (!nick) return { error: "A nickname can't be empty." };
    if (nick.length < S.min) return { error: "Use at least " + S.min + " characters." };
    if (nick.length > S.max) return { error: "Keep it to " + S.max + " characters or fewer." };
    if (!/^[\p{L}\p{N}_ .'\-]+$/u.test(nick) || !/[\p{L}\p{N}]/u.test(nick)) {
      return { error: "Use letters, numbers, spaces, and . _ - ' only." };
    }
    return { nick };
  }
  let nickname = S.nickname;           // what Mike calls the player
  let nickSaved = !!S.hasNickname;     // saved on the server?
  const resumedWithNick = !!S.hasNickname;

  /* =================================================================
     PHASE 1 — cinematic intro (14 s)
     ================================================================= */
  let introDone = false, introTimers = [];
  function runVideoIntro() {
    showScreen("scIntro");
    const sc = $("scIntro"), v = $("introVideo");
    sc.classList.add("has-video");
    v.hidden = false;
    v.src = S.introVideo;
    v.muted = true;                  // the video is always silent: the background music scores it
    v.defaultMuted = true;
    let started = false, fellBack = false;
    const fallback = () => {                 // video missing/unplayable: use the built-in intro
      if (fellBack || introDone) return; fellBack = true;
      v.pause(); v.hidden = true; sc.classList.remove("has-video"); runIntro();
    };
    v.addEventListener("error", fallback);
    v.addEventListener("playing", () => { started = true; });
    v.addEventListener("ended", () => endIntro(false));
    v.play().catch(fallback);
    playMusic();
    setTimeout(() => { if (!started && !fellBack && !introDone) fallback(); }, 8000);
    $("introSkip").onclick = () => endIntro(true);
  }

  function runIntro() {
    showScreen("scIntro");
    const sc = $("scIntro");
    const at = (ms, fn) => introTimers.push(setTimeout(fn, ms));
    const typer = makeTyper($("introSayText"), $("introMike"));
    playMusic();

    stageEl.dataset.lit = "0";
    sc.dataset.scene = "0";

    const slides = S.story || [];
    const SLIDE = 4300, MIKE_PART = 7300, HEAD = 6000;
    const total = HEAD + slides.length * SLIDE + MIKE_PART;
    const bar = $("introBar");
    const setBar = (frac, ms) => { bar.style.transition = "width " + ms + "ms linear"; bar.style.width = (Math.min(frac, 1) * 100) + "%"; };
    setBar(0, 0);
    requestAnimationFrame(() => requestAnimationFrame(() => setBar(HEAD / total, HEAD)));
    slides.forEach((sl) => { const im = new Image(); im.src = sl.src; });   // preload the pictures

    // --- picture story ---
    const pics = $("storyPics"), dots = $("storyDots");
    const storyTyper = makeTyper($("storyText"), null);
    pics.innerHTML = ""; dots.innerHTML = "";
    slides.forEach((sl) => {
      const im = document.createElement("img"); im.src = sl.src; im.alt = ""; pics.appendChild(im);
      dots.appendChild(document.createElement("i"));
    });
    let idx = -1, storyTimer = null, storyOn = false;
    function showSlide(i) {
      idx = i;
      pics.querySelectorAll("img").forEach((im, k) => { im.classList.toggle("on", k === i); });
      dots.querySelectorAll("i").forEach((d, k) => { d.className = k < i ? "done" : k === i ? "now" : ""; });
      storyTyper.start(slides[i].text, null, 20);
      setBar((HEAD + (i + 1) * SLIDE) / total, SLIDE);
      clearTimeout(storyTimer);
      storyTimer = setTimeout(nextSlide, SLIDE);
    }
    function nextSlide() {
      if (introDone || !storyOn) return;
      if (idx + 1 < slides.length) showSlide(idx + 1); else { storyOn = false; clearTimeout(storyTimer); storyTimer = null; mikeAndTitle(); }
    }
    function startStory() {
      storyOn = true; sc.dataset.scene = "5"; stageEl.dataset.lit = "2"; sfx.whoosh(); showSlide(0);
    }
    // tap / click / arrow keys move the story along
    sc.addEventListener("click", (e) => { if (storyOn && !e.target.closest("button")) { if (storyTyper.finish()) return; nextSlide(); } });
    document.addEventListener("keydown", (e) => { if (storyOn && (e.key === "ArrowRight" || e.key === " ")) { e.preventDefault(); nextSlide(); } });
    introTimers.push({ clear: () => { clearTimeout(storyTimer); storyOn = false; } });

    // --- Mike the Great + title ---
    function mikeAndTitle() {
      setBar(1, MIKE_PART);
      sc.dataset.scene = "3"; stageEl.dataset.lit = "1"; sfx.whoosh();
      at(900,  () => typer.start("Hey, adventurer! I've been waiting for you. Your journey to becoming a Python master starts today!", null, 24));
      at(4000, () => { typer.stop(); sc.dataset.scene = "4"; stageEl.dataset.lit = "2"; sfx.chime(); });
      at(MIKE_PART - 700, () => endIntro(false));      // + 0.7 s fade
    }

    at(60,   () => { sc.dataset.scene = "1"; });                                          // the beginning
    at(3000, () => { sc.dataset.scene = "2"; stageEl.dataset.lit = "1"; sfx.whoosh(); }); // the world
    at(HEAD, () => { if (slides.length) startStory(); else mikeAndTitle(); });            // picture story, then Mike

    $("introSkip").onclick = () => endIntro(true);
  }
  function endIntro(skipped) {
    if (introDone) return; introDone = true;
    introTimers.forEach((t) => { if (t && t.clear) t.clear(); else clearTimeout(t); });
    const iv = $("introVideo"); if (iv) iv.pause();

    $("introSkip").disabled = true;
    post(S.urls.advance, { to: "tutorial", skipped: !!skipped });   // saved on the server either way
    fadeThen(() => { stageEl.dataset.lit = "2"; showTutorial(); });
  }

  /* =================================================================
     PHASE 2 — Mike the Great tutorial (steps 1–2 here, 3–5 = real-UI tour)
     ================================================================= */
  const TOTAL = 5;
  const TUT = [
    { label: "Welcome, Adventurer!", text: "Welcome to Python Quest! I'm Mike the Great, and I'll be your guide throughout this adventure." },
    { label: "Choose Your Identity", text: "Before we begin, every adventurer needs a name. What should I call you?", nick: true },
  ];
  let tutIndex = 0, tutTyper = null;

  function showTutorial() {
    showScreen("scTutorial");
    stageEl.dataset.lit = "2";
    tutTyper = tutTyper || makeTyper($("tutText"), $("tutMike"));
    tutIndex = Math.max(0, Math.min(S.step || 0, TUT.length - 1));
    $("nickInput").value = nickname;
    $("nickPreview").textContent = nickname;
    renderTut(false);
  }

  function renderProgress(i) {
    const box = $("tutProgress"); box.innerHTML = "";
    for (let n = 0; n < TOTAL; n++) {
      const s = document.createElement("span");
      s.className = "pip" + (n < i ? " done" : n === i ? " now" : "");
      box.appendChild(s);
    }
    const l = document.createElement("span");
    l.className = "lbl"; l.textContent = "Step " + (i + 1) + " of " + TOTAL;
    box.appendChild(l);
    box.setAttribute("aria-label", "Step " + (i + 1) + " of " + TOTAL + ": " + TUT[i].label);
  }

  function updateNext() {
    const step = TUT[tutIndex];
    $("tutNext").disabled = !!(step.nick && !nickSaved);
    $("tutPrev").disabled = tutIndex === 0;
  }

  function renderTut(save) {
    const step = TUT[tutIndex];
    renderProgress(tutIndex);
    $("nickPanel").hidden = !step.nick;
    $("tutHero").classList.toggle("show", !!step.nick);
    $("scTutorial").classList.toggle("has-hero", !!step.nick);
    updateNext();
    let text = step.text;
    if (step.nick && nickSaved && resumedWithNick) text = "Welcome back, " + nickname + "! Happy with that name? Press Next when you're ready.";
    tutTyper.start(text, null, 22);
    if (save) post(S.urls.step, { step: tutIndex });
    if (step.nick) setTimeout(() => { try { $("nickInput").focus({ preventScroll: true }); } catch (e) {} }, 60);
  }

  $("tutText").addEventListener("click", () => { if (tutTyper) tutTyper.finish(); });
  $("tutPrev").addEventListener("click", () => {
    if (tutIndex > 0) { tutIndex--; sfx.click(); renderTut(true); }
  });
  $("tutNext").addEventListener("click", async () => {
    if (tutTyper && tutTyper.finish()) return;           // first press just completes the line
    sfx.click();
    if (tutIndex < TUT.length - 1) { tutIndex++; renderTut(true); return; }
    // last on-page step -> the guided tour runs over the real game UI
    $("tutNext").disabled = true;
    const r = await post(S.urls.advance, { to: "tour" });
    if (r.ok) { sfx.whoosh(); fadeThen(() => { window.location.href = r.next || S.urls.dashboard; }); }
    else { $("nickMsg").textContent = r.error || "Could not continue. Please try again."; $("nickMsg").className = "ob-nick-msg err"; $("tutNext").disabled = false; }
  });

  /* nickname panel */
  const nickInput = $("nickInput");
  nickInput.addEventListener("input", () => {
    const v = nickInput.value.replace(/\s+/g, " ").trim();
    $("nickPreview").textContent = v || "…";
    const c = cleanNick(nickInput.value);
    nickInput.classList.toggle("bad", !!c.error && nickInput.value.length > 0);
    $("nickMsg").className = "ob-nick-msg" + (c.error ? " err" : "");
    $("nickMsg").textContent = c.error && nickInput.value.length ? c.error : "";
    nickSaved = !c.error && c.nick === nickname && S.hasNickname;   // edited -> must save again
    updateNext();
  });
  nickInput.addEventListener("keydown", (e) => { if (e.key === "Enter") { e.preventDefault(); $("nickSave").click(); } });
  $("nickSave").addEventListener("click", async () => {
    const c = cleanNick(nickInput.value);
    if (c.error) { nickInput.classList.add("bad"); $("nickMsg").className = "ob-nick-msg err"; $("nickMsg").textContent = c.error; return; }
    $("nickSave").disabled = true;
    const r = await post(S.urls.nickname, { nickname: c.nick });
    $("nickSave").disabled = false;
    if (!r.ok) { $("nickMsg").className = "ob-nick-msg err"; $("nickMsg").textContent = r.error || "Could not save your nickname."; return; }
    nickname = r.nickname; nickSaved = true; S.hasNickname = true;
    nickInput.value = nickname; nickInput.classList.remove("bad");
    $("nickPreview").textContent = nickname;
    $("nickMsg").className = "ob-nick-msg ok"; $("nickMsg").textContent = "Saved. Your in-game name is " + nickname + ".";
    sfx.chime(); updateNext();
    tutTyper.start("Nice to meet you, " + nickname + "! Now let me show you around the realm.", null, 22);
  });

  /* skip tutorial -> straight to the completion screen */
  function askSkip() { $("skipModal").hidden = false; $("skipNo").focus(); }
  $("tutSkip").addEventListener("click", askSkip);
  $("skipNo").addEventListener("click", () => { $("skipModal").hidden = true; });
  $("skipYes").addEventListener("click", async () => {
    $("skipYes").disabled = true;
    const r = await post(S.urls.advance, { to: "complete", skipped: true });
    $("skipYes").disabled = false;
    $("skipModal").hidden = true;
    if (!r.ok) { $("nickMsg").className = "ob-nick-msg err"; $("nickMsg").textContent = r.error || "Could not skip right now."; return; }
    if (tutTyper) tutTyper.stop();
    fadeThen(showComplete);
  });
  document.addEventListener("keydown", (e) => { if (e.key === "Escape" && !$("skipModal").hidden) $("skipModal").hidden = true; });

  /* =================================================================
     PHASE 3 — adventurer profile
     ================================================================= */
  function fillProfile() {
    $("cardName").textContent = nickname;
    $("cardRank").textContent = S.rank;
    $("cardLevel").textContent = String(S.level);
    $("cardXp").textContent = S.xp + " / " + S.xpNeeded;
  }
  function showProfile() {
    showScreen("scProfile");
    stageEl.dataset.lit = "2";
    fillProfile();
    sfx.chime();
  }
  $("cardEdit").addEventListener("click", () => {
    const box = $("cardEditBox"); box.hidden = !box.hidden;
    if (!box.hidden) { $("cardInput").value = nickname; $("cardInput").focus(); }
  });
  $("cardInput").addEventListener("keydown", (e) => { if (e.key === "Enter") { e.preventDefault(); $("cardSave").click(); } });
  $("cardSave").addEventListener("click", async () => {
    const c = cleanNick($("cardInput").value);
    const msg = $("cardMsg");
    if (c.error) { msg.className = "ob-nick-msg err"; msg.textContent = c.error; return; }
    const r = await post(S.urls.nickname, { nickname: c.nick });
    if (!r.ok) { msg.className = "ob-nick-msg err"; msg.textContent = r.error || "Could not save your nickname."; return; }
    nickname = r.nickname; nickSaved = true; S.hasNickname = true;
    fillProfile(); msg.className = "ob-nick-msg ok"; msg.textContent = "Saved."; sfx.chime();
    setTimeout(() => { $("cardEditBox").hidden = true; msg.textContent = ""; }, 700);
  });
  $("cardContinue").addEventListener("click", async () => {
    $("cardContinue").disabled = true;
    const r = await post(S.urls.advance, { to: "complete" });
    $("cardContinue").disabled = false;
    if (!r.ok) { $("cardMsg").className = "ob-nick-msg err"; $("cardMsg").textContent = r.error || "Could not continue."; $("cardEditBox").hidden = false; return; }
    fadeThen(showComplete);
  });

  /* =================================================================
     PHASE 4 — completion screen
     ================================================================= */
  function showComplete() {
    showScreen("scComplete");
    stageEl.dataset.lit = "1";
    const upper = nickname.toLocaleUpperCase();
    $("endTitle").textContent = "WELCOME TO PYTHON QUEST, " + upper + "!";
    $("endSub").textContent = "Your journey is officially beginning, " + nickname + ".";
    $("endLevel").textContent = String(S.level);
    $("endRank").textContent = S.rank;
    const t = makeTyper($("endText"), document.querySelector(".ob-mike-end"));
    sfx.chime(); confetti();
    setTimeout(() => $("endTitle").classList.add("show"), 250);
    setTimeout(() => { $("endSub").classList.add("show"); $("endChips").classList.add("show"); }, 600);
    setTimeout(() => t.start("That's everything, adventurer! Your journey is officially beginning. Remember, becoming a great programmer isn't about knowing everything. It's about never giving up and learning something new every day!", null, 20), 900);
    setTimeout(() => $("endStart").classList.add("show"), 1200);
    $("endText").addEventListener("click", () => t.finish());
  }
  $("endStart").addEventListener("click", async () => {
    const btn = $("endStart"); btn.disabled = true; sfx.click();
    const r = await post(S.urls.finish, {});
    if (!r.ok) { btn.disabled = false; $("endSub").textContent = r.error || "Could not save your progress. Please try again."; return; }
    sfx.whoosh();
    fadeThen(() => { window.location.href = r.next || S.urls.dashboard; });
  });

  function confetti() {
    const cv = $("obConfetti"); if (!cv) return;
    const ctx = cv.getContext("2d");
    const dpr = Math.min(window.devicePixelRatio || 1, 1.5);
    const w = cv.clientWidth, h = cv.clientHeight;
    cv.width = w * dpr; cv.height = h * dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    if (reduce) return;
    const COLORS = ["#e8b84a", "#b48cff", "#7650ad", "#f3d9a4", "#c79a3c", "#ffffff"];
    const N = w < 700 ? 90 : 170, P = [];
    for (let i = 0; i < N; i++) {
      P.push({ x: w / 2 + (Math.random() - 0.5) * w * 0.3, y: h * 0.45, vx: (Math.random() - 0.5) * 14, vy: -6 - Math.random() * 11,
               s: 4 + ((Math.random() * 3) | 0) * 2, c: COLORS[(Math.random() * COLORS.length) | 0], rot: Math.random() * 6, vr: (Math.random() - 0.5) * 0.3 });
    }
    const t0 = performance.now();
    (function frame(now) {
      const el = now - t0;
      ctx.clearRect(0, 0, w, h);
      let alive = 0;
      for (const p of P) {
        p.vy += 0.28; p.vx *= 0.992; p.x += p.vx; p.y += p.vy; p.rot += p.vr;
        if (p.y < h + 20) alive++;
        ctx.save(); ctx.translate(p.x, p.y); ctx.rotate(p.rot);
        ctx.globalAlpha = Math.max(0, 1 - el / 7000);
        ctx.fillStyle = p.c; ctx.fillRect(-p.s / 2, -p.s / 2, p.s, p.s); ctx.restore();
      }
      if (alive && el < 7000) requestAnimationFrame(frame); else ctx.clearRect(0, 0, w, h);
    })(t0);
  }

  /* ---------------------------------------------------- boot: resume at the saved stage */
  switch (S.stage) {
    case "tutorial": showTutorial(); break;
    case "profile": showProfile(); break;
    case "complete": showComplete(); break;
    default: if (S.introVideo) runVideoIntro(); else runIntro();
  }
  playMusic();
})();
