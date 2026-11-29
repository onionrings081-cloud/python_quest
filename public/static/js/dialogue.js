/* =========================================================
   Python Quest — Dialogue System
   A small, reusable visual-novel style dialogue engine.

   Usage:
     const vn = new DialogueSystem({
       characters: {
         mike:   { name: "Mike the Great", portrait: "/static/images/characters/mike_the_great.png", side: "left"  },
         player: { name: "Aran",           portrait: "/static/images/characters/hero_lvl1.png",       side: "right" }
       },
       script: [
         { speaker: "mike",   line: "Welcome, traveler..." },
         { speaker: "player", line: "Who are you?" }
       ],
       onComplete: () => console.log("done"),
       storageKey: "intro_seen_42"   // optional: if set + already seen, play() no-ops
     });
     vn.play();

   The engine builds its own DOM (overlay, portraits, box) the first
   time it runs, so a page only needs to include dialogue.css and
   dialogue.js and then construct + play() a DialogueSystem.
   ========================================================= */

// Defined through `window` (and only if it isn't there yet) because page-nav.js
// re-runs every page's <script> tags on in-app navigation. A plain
// `class DialogueSystem {}` re-declared a second time throws
// "Identifier 'DialogueSystem' has already been declared".
window.DialogueSystem = window.DialogueSystem || class DialogueSystem {
  constructor({ characters, script, onComplete = null, typeSpeed = 22, storageKey = null,
                seenOnServer = false, markSeenUrl = null }) {
    this.characters = characters;
    this.script = script;
    this.onComplete = onComplete;
    this.typeSpeed = typeSpeed;
    this.storageKey = storageKey;
    // Server-side "already seen" flag (from the student's saved profile) and the
    // endpoint to report it there. This is the source of truth — localStorage is
    // kept only as a same-browser fast path. Without this, a fresh account could
    // look "already seen" purely because an older account's flag is still sitting
    // in this browser's localStorage (e.g. after resetting/reseeding the database).
    this.seenOnServer = seenOnServer;
    this.markSeenUrl = markSeenUrl;
    this._serverMarked = false;

    this.index = -1;
    this.typing = false;
    this.typeTimer = null;
    // Width used for a character flagged `big: true` (bosses, reveals) — noticeably
    // larger than the standard clamp(160px, 22vw, 280px) so they dominate the shot.
    this.bigPortraitWidth = "clamp(260px, 36vw, 460px)";

    this._buildDom();
  }

  alreadySeen() {
    if (this.seenOnServer) return true;
    return this.storageKey ? !!localStorage.getItem(this.storageKey) : false;
  }

  markSeen() {
    if (this.storageKey) localStorage.setItem(this.storageKey, "1");
    if (this.markSeenUrl && !this._serverMarked) {
      this._serverMarked = true;
      fetch(this.markSeenUrl, { method: "POST" }).catch(() => {});
    }
  }

  _buildDom() {
    // Reuse a single overlay instance across all DialogueSystem objects on the page.
    this.overlay = document.getElementById("vnOverlay");
    if (!this.overlay) {
      this.overlay = document.createElement("div");
      this.overlay.id = "vnOverlay";
      this.overlay.className = "vn-overlay";
      this.overlay.innerHTML = `
        <div class="vn-stage">
          <div class="vn-portrait vn-portrait-left" id="vnPortraitLeft"><img alt=""></div>
          <div class="vn-portrait vn-portrait-right" id="vnPortraitRight"><img alt=""></div>
          <button type="button" class="vn-skip" id="vnSkip">SKIP ▸▸</button>
          <div class="vn-box" id="vnBox">
            <span class="vn-nametag" id="vnNametag">???</span>
            <div class="vn-text" id="vnText"></div>
            <div class="vn-choices" id="vnChoices"></div>
            <div class="vn-continue" id="vnContinue">▼ CLICK</div>
          </div>
        </div>`;
      document.body.appendChild(this.overlay);

      this.overlay.querySelector("#vnBox").addEventListener("click", () => {
        if (this.choicesVisible) return; // ignore background clicks while a choice menu is showing
        // Highlighting text to copy (hint lines) must not count as a click-to-advance.
        const sel = window.getSelection && window.getSelection();
        if (sel && !sel.isCollapsed && this.textEl.contains(sel.anchorNode)) return;
        this._advance();
      });
      this.overlay.querySelector("#vnSkip").addEventListener("click", (e) => {
        e.stopPropagation();
        this._finish();
      });
      document.addEventListener("keydown", (e) => {
        if (!this.overlay.classList.contains("active")) return;
        if (e.code === "Space" || e.code === "Enter") { if (!this.choicesVisible) this._advance(); }
        if (e.code === "Escape") this._finish();
      });
    }

    this.portraitLeft = this.overlay.querySelector("#vnPortraitLeft");
    this.portraitRight = this.overlay.querySelector("#vnPortraitRight");
    this.box = this.overlay.querySelector("#vnBox");
    this.nametag = this.overlay.querySelector("#vnNametag");
    this.textEl = this.overlay.querySelector("#vnText");
    this.choicesEl = this.overlay.querySelector("#vnChoices");
    this.continueEl = this.overlay.querySelector("#vnContinue");
  }

  play(force = false) {
    if (!force && this.alreadySeen()) return;
    // Mark as seen the moment the cutscene actually starts (not when it finishes).
    // If we waited until the end, a player who navigates away, refreshes, or logs
    // out mid-scene would never get flagged and the same intro would replay on
    // every future visit. Recording it here means it only ever plays once, no
    // matter how the player exits it.
    this.markSeen();

    // Pre-load only the portrait each side will show FIRST in this script — not
    // just whichever character happens to be declared last in `characters`.
    // A multi-character script that reuses a side (e.g. mike -> elder -> boss ->
    // russel, all on "left") would otherwise flash whoever's listed last (russel)
    // before their actual line ever comes up.
    const sides = { left: this.portraitLeft, right: this.portraitRight };
    const firstForSide = {};
    this.script.forEach((entry) => {
      const c = this.characters[entry.speaker];
      if (c && sides[c.side] && !firstForSide[c.side]) firstForSide[c.side] = c;
    });
    Object.entries(firstForSide).forEach(([side, c]) => {
      const el = sides[side];
      el.querySelector("img").src = c.portrait;
      el.dataset.name = c.name;
      el.style.width = c.big ? this.bigPortraitWidth : (c.width || "");
    });

    this.overlay.classList.add("active");
    this.choicesVisible = false;
    this.choicesEl.style.display = "none";
    this.sequenceEndAction = null; // reaching the end of the script fully closes the overlay
    this.typing = false;
    clearInterval(this.typeTimer);
    this.index = -1;
    this._advance();
  }

  /**
   * Opens a branching Q&A hub: a host character says an opening line, then
   * the player sees a list of question buttons. Picking one plays that
   * question + its answer, then returns to the question list.
   *
   *   menu = {
   *     host: "mike",                // key into this.characters (defaults to "mike")
   *     intro: "Ask away.",          // host's opening line
   *     questions: [
   *       { question: "...", answer: "..." },
   *       ...
   *     ],
   *     leaveLabel: "Leave"          // optional, defaults to "Leave"
   *   }
   */
  playMenu(menu) {
    const sides = { left: this.portraitLeft, right: this.portraitRight };
    Object.values(this.characters).forEach((c) => {
      const el = sides[c.side];
      if (!el) return;
      el.querySelector("img").src = c.portrait;
      el.dataset.name = c.name;
    });

    this.menuConfig = menu;
    this.overlay.classList.add("active");
    this.choicesVisible = false;
    this.choicesEl.style.display = "none";
    this.typing = false;
    clearInterval(this.typeTimer);
    this.script = [{ speaker: menu.host || "mike", line: menu.intro }];
    this.index = -1;
    this.sequenceEndAction = () => this._renderChoices();
    this._advance();
  }

  _renderChoices() {
    this.choicesVisible = true;
    this.continueEl.style.visibility = "hidden";
    this.portraitLeft.classList.add("menu-hidden");
    this.portraitRight.classList.add("menu-hidden");
    this.choicesEl.innerHTML = "";
    this.choicesEl.style.display = "flex";

    this.menuConfig.questions.forEach((q) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "vn-choice-btn";
      btn.textContent = q.question;
      btn.addEventListener("click", (e) => {
        e.stopPropagation();
        this._askQuestion(q);
      });
      this.choicesEl.appendChild(btn);
    });

    const leaveBtn = document.createElement("button");
    leaveBtn.type = "button";
    leaveBtn.className = "vn-choice-btn vn-choice-leave";
    leaveBtn.textContent = this.menuConfig.leaveLabel || "Leave";
    leaveBtn.addEventListener("click", (e) => {
      e.stopPropagation();
      this._finish();
    });
    this.choicesEl.appendChild(leaveBtn);
  }

  _askQuestion(q) {
    this.choicesVisible = false;
    this.choicesEl.style.display = "none";
    this.typing = false;
    clearInterval(this.typeTimer);
    this.script = [
      { speaker: "player", line: q.question },
      { speaker: this.menuConfig.host || "mike", line: q.answer }
    ];
    this.index = -1;
    this.sequenceEndAction = () => this._renderChoices(); // loop back to the question list
    this._advance();
  }

  _advance() {
    if (this.typing) {
      this._skipTyping();
      return;
    }
    this.index += 1;
    if (this.index >= this.script.length) {
      this._endSequence();
      return;
    }
    this._renderLine(this.script[this.index]);
  }

  _endSequence() {
    if (typeof this.sequenceEndAction === "function") {
      const fn = this.sequenceEndAction;
      this.sequenceEndAction = null;
      fn();
    } else {
      this._finish();
    }
  }

  _renderLine(entry) {
    const character = this.characters[entry.speaker];
    const sides = { left: this.portraitLeft, right: this.portraitRight };

    this.portraitLeft.classList.remove("speaking", "menu-hidden");
    this.portraitRight.classList.remove("speaking", "menu-hidden");
    if (character) {
      // Swap in this line's portrait/name on its side — lets a single script walk
      // through more than two characters (e.g. mike -> elder -> boss -> russel)
      // while the other side keeps showing whoever last spoke there.
      const el = sides[character.side];
      const img = el.querySelector("img");
      if (character.portrait && img.getAttribute("src") !== character.portrait) {
        img.src = character.portrait;
      }
      el.dataset.name = character.name;
      el.style.width = character.big ? this.bigPortraitWidth : (character.width || "");
      el.classList.add("speaking");
      this.nametag.textContent = character.name;
      this.nametag.className = "vn-nametag" + (character.side === "right" ? " side-right" : "");
    }

    // Hint lines are flagged `copyable` so the player can select + copy them.
    this.textEl.classList.toggle("vn-copyable", !!entry.copyable);

    this._typeText(entry.line || "");
  }

  _typeText(fullText) {
    this.typing = true;
    this.continueEl.style.visibility = "hidden";
    this.textEl.textContent = "";
    let i = 0;

    clearInterval(this.typeTimer);
    this.typeTimer = setInterval(() => {
      i += 1;
      this.textEl.textContent = fullText.slice(0, i);
      if (i >= fullText.length) {
        clearInterval(this.typeTimer);
        this.typing = false;
        this.continueEl.style.visibility = "visible";
      }
    }, this.typeSpeed);
  }

  _skipTyping() {
    clearInterval(this.typeTimer);
    const entry = this.script[this.index];
    this.textEl.textContent = entry ? (entry.line || "") : "";
    this.typing = false;
    this.continueEl.style.visibility = "visible";
  }

  _finish() {
    clearInterval(this.typeTimer);
    this.typing = false;
    this.sequenceEndAction = null;
    this.choicesVisible = false;
    this.choicesEl.style.display = "none";
    this.overlay.classList.remove("active");
    this.portraitLeft.classList.remove("speaking", "menu-hidden");
    this.portraitRight.classList.remove("speaking", "menu-hidden");
    this.markSeen();
    if (typeof this.onComplete === "function") this.onComplete();
  }
};
