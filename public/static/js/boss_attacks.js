/* =========================================================
   Python Quest — Boss Fight attacks (shared by every boss fight)

   Correct run  -> the main character attacks the boss.
   Wrong run    -> the boss attacks the main character.

   Every attack = a move name + a spoken line (shown as a caption in
   the arena). The one who gets hit also reacts with a "hurt" line.
   Pictures are optional: drop them in static/images/attacks/ and they
   are picked up automatically. Names:
     hero_tier1_attack.png ... hero_tier5_attack.png
     hero_tier1_hurt.png   ... hero_tier5_hurt.png
     boss_<key>_attack.png / boss_<key>_hurt.png
       <key> = variables, strings, numeric, boolean, function,
               loops, dictionaries, classes, oop, final
   (png / webp / jpg all work). No picture = caption only.

   DOWN STATE: when the main character's hearts hit 0 he goes down (uses
   the hurt picture, or lies on his side if there is none yet) and stands
   up again when healed. When the boss HP hits 0 it goes down on its hurt
   picture (no picture = the normal dissolve) and stands again on a
   replay. This script watches #hearts and #bossBar, so the boss fight
   scripts need no extra code.
   ========================================================= */
(() => {
  "use strict";

  /* ---------------------------------------------------------
     ATTACK ART — fill these in when new pictures are ready.
     Paths are relative to /static/images/attacks/
     (null = no picture yet, caption only)
     --------------------------------------------------------- */
  const HERO_ART = {
    tier1: "hero_tier1_attack.png",   // Tattered Squire (LV 1-9)
    tier2: null,                      // Bronze Warrior  (LV 10-19)
    tier3: null,                      // Silver Knight   (LV 20-29)
    tier4: null,                      // Crimson Champion (LV 30-39)
    tier5: null,                      // Golden Sovereign (LV 40+)
  };
  const BOSS_ART = {
    variables:    "boss_variables_attack.png",   // Report Card Printer (Variable and Datatype Village)
    strings:      null,
    numeric:      null,
    boolean:      null,
    function:     null,
    loops:        null,
    dictionaries: null,
    classes:      null,
    oop:          null,
    final:        null,   // Vexar, the Null Archmage (Final Battle)
  };

  /* ---------------------------------------------------------
     MAIN CHARACTER attack dialogue, one set per hero tier
     --------------------------------------------------------- */
  const HERO_ATTACKS = {
    tier1: {   // Tattered Squire
      moves: ["Borrowed Blade Slash", "Squire's Swing", "Rusty Cleave"],
      lines: [
        "Take this! Straight from a borrowed sword!",
        "Correct code, sharp blade!",
        "Patched leather, perfect syntax!",
        "I may be tattered, but my logic isn't!",
        "One valid line, one clean cut!",
        "Not bad for a squire, huh?!",
      ],
    },
    tier2: {   // Bronze Warrior
      moves: ["Bronze Bash", "Shield Rush", "Dented Strike"],
      lines: [
        "Every dent in this armor taught me something. Feel it!",
        "That's a clean line. Here's a clean hit!",
        "Bronze Warrior, bug-free strike!",
        "My code compiles, and so does my fist!",
        "Hold the line, and run it again!",
        "Real plate, real code, real damage!",
      ],
    },
    tier3: {   // Silver Knight
      moves: ["Griffin's Verdict", "Silver Arc", "Knight's Commit"],
      lines: [
        "By the griffin's crest, that line was flawless!",
        "Steel and syntax, in perfect form!",
        "Precision isn't luck. It's discipline!",
        "Silver Knight strikes true!",
        "No wasted lines, no wasted swings!",
        "My reputation precedes me. So does my blade!",
      ],
    },
    tier4: {   // Crimson Champion
      moves: ["Phoenix Burst", "Crimson Crescent", "Champion's Flare"],
      lines: [
        "Rise, phoenix! Burn through his defenses!",
        "Crimson Champion, zero errors!",
        "The villages are watching. Let's give them a show!",
        "Gold trim, clean code, no mercy!",
        "That's how a champion writes it!",
        "From the ashes of a bug comes a flawless line!",
      ],
    },
    tier5: {   // Golden Sovereign
      moves: ["Sovereign's Decree", "Golden Judgment", "Royal Compile"],
      lines: [
        "By royal decree, that code is correct!",
        "Kneel before a perfectly written line!",
        "This realm's problems are beneath me. So are you!",
        "Gilded blade, gilded syntax!",
        "A crown is earned one clean line at a time!",
        "Sovereign strike. Absolutely no debugging required!",
      ],
    },
  };

  /* ---------------------------------------------------------
     BOSS attack dialogue, one set per village boss
     (keys match the bf-body--<key> class on each boss page)
     --------------------------------------------------------- */
  const BOSS_ATTACKS = {
    variables: {   // Report Card Printer, the code-scarred serpent
      moves: ["Syntax Venom Breath", "Type Error Blast", "Corrupted Constructor Spray"],
      lines: [
        "Sssyntax Error Breath! Feel the ssstatic!",
        "Wrong type, wrong line... ssssizzle!",
        "Sssomeone forgot a quote. Sssomeone pays!",
        "Your variable hasss no value. NEITHER DO YOU!",
        "Hsssss! Another bite for the sssloppy coder!",
      ],
    },
    strings: {   // The String Splicer
      moves: ["Cable Lash", "Splice Snap", "Concatenation Crunch"],
      lines: [
        "Sssplice! Your quotes just came undone!",
        "I'll cut your string right down the middle!",
        "TypeError! You can't glue a number to a ssstring!",
        "Wrong index, wrong cut. Ssshame!",
        "Snip! Sssnap! One heart, sliced clean!",
      ],
    },
    numeric: {   // Glacius, the Equation Serpent
      moves: ["Frostbite Fang", "Absolute Zero Breath", "Decimal Chill"],
      lines: [
        "Feel the frost! Your math just froze solid!",
        "Off by a decimal, off by a heart!",
        "Sssubtract one heart. The equation balances!",
        "Division by zero... and you're the remainder!",
        "Cold, hard arithmetic! Ssshiver!",
      ],
    },
    boolean: {   // Spoiler, Wraith of the Ticket Booth
      moves: ["Contradiction Curse", "False Positive Haunt", "Void Ticket Slash"],
      lines: [
        "FALSE! Your ticket isss void. Take the curse!",
        "Contradiction! Your logic collapsesss!",
        "Not True. Not False. Just wrong. Sssuffer!",
        "Your condition never passesss. Neither do you!",
        "The booth isss closed. And you're ssstill inside!",
      ],
    },
    function: {   // Namespace, the Scope Serpent
      moves: ["Scope Leak", "None Return Strike", "Local Variable Lash"],
      lines: [
        "Leaked! Your name isn't in this ssscope!",
        "You returned NONE. Take my sssting instead!",
        "NameError! You can't sssee past my walls!",
        "A function with no return. A coder with no hearts!",
        "Out of ssscope... and out of luck!",
      ],
    },
    loops: {   // Iterax, the Infinite Hydra
      moves: ["Infinite Loop Lash", "Three-Head Strike", "Index Out of Range"],
      lines: [
        "Round and round! Your heart goesss around too!",
        "IndexError! That index never existed!",
        "Three heads, three bites, no break statement!",
        "You forgot to ssstop the loop. I won't ssstop either!",
        "Again! And again! And AGAIN!",
      ],
    },
    dictionaries: {   // Aethryn, the Keyed Serpent
      moves: ["Frost Key Fang", "KeyError Freeze", "Duplicate Purge"],
      lines: [
        "KeyError! That key isn't in my vault!",
        "Duplicatesss are ssswept away. So are you!",
        "No key, no value, no mercy!",
        "Wrong key, wrong heart. Sssnap!",
        "Frozen in place, ssset-keeper!",
      ],
    },
    classes: {   // Initra, the Blueprint Cobra
      moves: ["Missing Self Strike", "Blueprint Snap", "Init Error Venom"],
      lines: [
        "No self? No ssshelter, suki! Take that!",
        "TypeError! Your blueprint is incomplete!",
        "__init__ needs TWO underscores. Ssstrike!",
        "A product with no price tag. Sorry, builder!",
        "Your object never existed. Neither did your defense!",
      ],
    },
    oop: {   // Polymorra, the Pillar Serpent
      moves: ["Encapsulation Break", "Super-less Strike", "Polymorph Slam"],
      lines: [
        "Your secret isn't ssso private anymore!",
        "A child with no super(). Ssso sad. Ssstrike!",
        "Pillar broken! Feel the weight of it!",
        "Contract violated. Penalty: one heart!",
        "Inheritance denied. Take this instead!",
      ],
    },
    final: {   // Vexar, the Null Archmage
      moves: ["Null Pulse", "Void Collapse", "Erase Everything"],
      lines: [
        "One wrong line, and it all becomes None!",
        "Your code is empty. So is your heart bar!",
        "Void Collapse! Feel the silence!",
        "Null... null... null! Take it!",
        "The Gate hungers for your mistakes, keeper!",
      ],
    },
  };

  /* ---------------------------------------------------------
     HURT dialogue — what each one says when they get hit.
     Hero is hurt when the student's code is WRONG.
     Boss is hurt when the student's code is CORRECT.
     --------------------------------------------------------- */
  const HERO_HURT = {
    tier1: [   // Tattered Squire
      "Ow! That went right through the patches!",
      "Argh! My leather is already torn enough!",
      "Okay... that one hurt. I'm still standing!",
      "My borrowed sword is shaking... but so am I!",
      "Ugh! I'll fix that line. Give me a second!",
    ],
    tier2: [   // Bronze Warrior
      "Ngh! Another dent for the collection!",
      "My bronze held... barely!",
      "That hit hard. I'll hit back harder!",
      "Argh! Shield up! Next line, no mistakes!",
      "One more dent. I'm not going down!",
    ],
    tier3: [   // Silver Knight
      "Hrgh! A knight bleeds like anyone else!",
      "Steel bent, but it didn't break!",
      "My crest is scratched... and so is my pride!",
      "A mistake in my line. It won't happen twice!",
      "Argh! Focus, knight. Read the error!",
    ],
    tier4: [   // Crimson Champion
      "Gah! Even a phoenix gets singed!",
      "That cost me a heart. It won't cost me the fight!",
      "The villages are watching. I can't fall here!",
      "Ngh! Back on my feet. Champions don't stay down!",
      "A wrong line? Let me rise from the ashes!",
    ],
    tier5: [   // Golden Sovereign
      "Impudent! You dare mark my gilded armor?!",
      "A scratch... on a sovereign. You'll pay for that!",
      "Hmph. A rare mistake. Watch me correct it!",
      "My crown slipped. It won't slip again!",
      "Even kings read the error message. Let me see...",
    ],
  };

  const BOSS_HURT = {
    variables: [   // Report Card Printer
      "Argh! That line ssstung!",
      "Impossssible... it'sss valid!",
      "My scalesss... they're finding their typesss!",
      "Ssstop typing correctly!",
      "Hsssss! My code-scalesss are cracking!",
    ],
    strings: [   // The String Splicer
      "Argh! My cablesss... they're being sssliced cleanly!",
      "Ssstop! That concatenation ssstung!",
      "Impossssible... that f-ssstring is valid!",
      "My quotesss! You closed them all!",
      "Ngh! The ssslice landed right on my wiresss!",
    ],
    numeric: [   // Glacius
      "Argh! That sssum was correct!",
      "My frossst... it'sss thawing to the last digit!",
      "Impossssible... that float isss valid!",
      "Crack! My ice is breaking, one decimal at a time!",
      "Ssstop calculating correctly!",
    ],
    boolean: [   // Spoiler
      "Argh! That condition wasss ssound!",
      "Impossssible... that comparisssson holdsss!",
      "My contradictionsss... they're ssettling to the lassst branch!",
      "Ssstop deciding correctly!",
      "The ticket isss valid?! NOOO!",
    ],
    function: [   // Namespace
      "Argh! That ssscope wasss ssssealed tight!",
      "Impossssible... that function actually workssss!",
      "My leaksss... they're ssettling back where they belong!",
      "Ssstop returning ssssomething ussseful!",
      "You returned it right... my walls are cracking!",
    ],
    loops: [   // Iterax
      "Argh! That loop actually endsss!",
      "Impossssible... that index isss in range!",
      "My coilsss... they're ssstraightening out!",
      "One head down! The loop endsss!",
      "Ssstop counting sssso carefully!",
    ],
    dictionaries: [   // Aethryn
      "Argh! That key actually exisssts!",
      "Impossssible... that lookup hasss a default!",
      "My coilsss... they're ssstraightening out!",
      "Ssstop being sssso unique!",
      "Crack! My frost keysss are shattering!",
    ],
    classes: [   // Initra
      "Argh! That object actually exists!",
      "Impossible... that method has a self!",
      "My coils... they're straightening out!",
      "Stop being so well-initialized!",
      "Another stall relit... stop that!",
    ],
    oop: [   // Polymorra
      "Argh! That attribute is actually private!",
      "Impossible... that child remembers its parent!",
      "My coils... they're straightening out!",
      "Stop being so well-encapsulated!",
      "Another pillar raised... stop that!",
    ],
    final: [   // Vexar
      "Argh! That value is actually kept!",
      "Impossible... that code runs clean!",
      "The void... it's shrinking!",
      "Stop being so well-structured!",
      "Another line holds. Another crack in my gate!",
    ],
  };

  /* ---------------------------------------------------------
     Helpers
     --------------------------------------------------------- */
  const pick = (arr) => arr[Math.floor(Math.random() * arr.length)];
  const HERO_MS = 1100;
  const BOSS_MS = 1250;

  function scriptBase() {
    const s = document.currentScript || document.querySelector('script[src*="boss_attacks.js"]');
    const src = s ? s.src : "";
    // .../static/js/boss_attacks.js -> .../static/images/attacks/
    return src.replace(/js\/boss_attacks\.js.*$/, "images/attacks/");
  }
  const BASE = scriptBase();

  function bossKey() {
    const m = (document.body.className || "").match(/bf-body--([a-z]+)/);
    return m ? m[1] : "variables";
  }
  function heroTierKey(portrait) {
    const m = String(portrait || "").match(/hero_lvl(\d+)/);
    const lvl = m ? parseInt(m[1], 10) : 1;
    if (lvl >= 40) return "tier5";
    if (lvl >= 30) return "tier4";
    if (lvl >= 20) return "tier3";
    if (lvl >= 10) return "tier2";
    return "tier1";
  }

  // Picture auto-detect: tries <prefix>_<key>_<kind>.(png|webp|jpg|jpeg)
  function probe(names, done) {
    let i = 0;
    (function next() {
      if (i >= names.length) return;
      const name = names[i++];
      const img = new Image();
      img.onload = () => done(name);
      img.onerror = next;
      img.src = BASE + name;
    })();
  }
  function candidates(prefix, key, kind) {
    const keys = [key];
    if (key.endsWith("s")) keys.push(key.slice(0, -1));   // strings -> string
    const out = [];
    keys.forEach((k) => ["png", "webp", "jpg", "jpeg"].forEach((ext) => out.push(prefix + "_" + k + "_" + kind + "." + ext)));
    return out;
  }

  /* ---------------------------------------------------------
     CSS for the DOWN state (injected here so only this file changes)
     --------------------------------------------------------- */
  const DOWN_CSS = `
    .bf-down { position: absolute; inset: 0; z-index: 3; pointer-events: none; overflow: hidden; }
    .bf-down .bf-atk-art { animation: none !important; }
    .bf-arena.down-hero .bf-hero-art { visibility: hidden; }
    .bf-arena.down-boss .bf-boss-art { visibility: hidden; animation: none; }
    /* no hurt picture for the hero yet: lie on his side, dimmed */
    .bf-arena.down-hero-fallback .bf-hero-art {
      transform-origin: 50% 100%;
      transform: rotate(90deg) translate(-8%, 38%);
      filter: grayscale(0.7) brightness(0.65) drop-shadow(5px 6px 0 rgba(0,0,0,0.55));
    }
    @media (max-width: 1180px) {
      .bf-down { display: none; }
      .bf-arena.down-hero .bf-hero-art {
        visibility: visible; transform-origin: 50% 100%;
        transform: rotate(90deg) translate(-8%, 38%);
        filter: grayscale(0.7) brightness(0.65) drop-shadow(5px 6px 0 rgba(0,0,0,0.55));
      }
      .bf-arena.down-boss .bf-boss-art { visibility: visible; filter: grayscale(0.8) brightness(0.6); }
    }`;
  function injectCss() {
    if (document.getElementById("bf-down-css")) return;
    const st = document.createElement("style");
    st.id = "bf-down-css";
    st.textContent = DOWN_CSS;
    document.head.appendChild(st);
  }

  /* ---------------------------------------------------------
     Public API:  BossAttacks.create({ heroPortrait, heroName, bossName })
       -> { hero(final), boss(), clear() }
     hero(final): student's code is CORRECT -> hero attacks, boss is hurt.
                  Pass true on the last step (the boss dissolves instead).
     boss():      student's code is WRONG   -> boss attacks, hero is hurt.
     --------------------------------------------------------- */
  function create(opts) {
    opts = opts || {};
    const arena = document.getElementById("arena");
    const heroArt = document.getElementById("heroArt");
    const heroKey = heroTierKey(opts.heroPortrait || (heroArt && heroArt.getAttribute("src")));
    const bKey = opts.bossKey || bossKey();
    const heroName = opts.heroName || "Hero";
    const bossName = String(opts.bossName || "Boss").split(",")[0];

    const sets = {
      heroAtk: HERO_ATTACKS[heroKey] || HERO_ATTACKS.tier1,
      bossAtk: BOSS_ATTACKS[bKey] || BOSS_ATTACKS.variables,
      heroHurt: HERO_HURT[heroKey] || HERO_HURT.tier1,
      bossHurt: BOSS_HURT[bKey] || BOSS_HURT.variables,
    };
    const files = { heroAtk: HERO_ART[heroKey], bossAtk: BOSS_ART[bKey], heroHurt: null, bossHurt: null };
    const where = {
      heroAtk: ["hero", heroKey, "attack"], bossAtk: ["boss", bKey, "attack"],
      heroHurt: ["hero", heroKey, "hurt"], bossHurt: ["boss", bKey, "hurt"],
    };
    Object.keys(files).forEach((slot) => {
      if (files[slot]) { const i = new Image(); i.src = BASE + files[slot]; return; }
      const w = where[slot];
      probe(candidates(w[0], w[1], w[2]), (f) => { files[slot] = f; if (typeof syncDown === "function") syncDown(); });
    });

    injectCss();
    let timer = null;
    let layer = null;

    /* ---- DOWN state: read hearts / boss bar straight from the page ---- */
    const heartsEl = document.getElementById("hearts");
    const barEl = document.getElementById("bossBar");
    let downHero = false, downBoss = false, downLayer = null;
    const fullHearts = () => {
      if (!heartsEl) return -1;
      const all = heartsEl.querySelectorAll(".bf-heart");
      if (!all.length) return -1;                       // not drawn yet
      return [].filter.call(all, (h) => /^full/.test(h.getAttribute("aria-label") || "")).length;
    };
    const bossLeft = () => {
      if (!barEl) return -1;
      if (!barEl.querySelector(".seg")) return -1;      // not drawn yet
      return barEl.querySelectorAll(".seg.full").length;
    };
    function hideDown() {
      if (!arena) return;
      arena.classList.remove("down-hero", "down-boss", "down-hero-fallback");
      if (downLayer) downLayer.innerHTML = "";
    }
    function renderDown() {
      if (!arena) return;
      if (!downLayer) {
        downLayer = document.createElement("div");
        downLayer.className = "bf-down";
        downLayer.setAttribute("aria-hidden", "true");
        arena.appendChild(downLayer);
      }
      downLayer.innerHTML = "";
      const heroPic = downHero && files.heroHurt;
      const bossPic = downBoss && files.bossHurt;
      arena.classList.toggle("down-hero-fallback", downHero && !heroPic);
      arena.classList.toggle("down-hero", !!heroPic);
      arena.classList.toggle("down-boss", !!bossPic);
      [[heroPic, "hero"], [bossPic, "boss"]].forEach(([f, side]) => {
        if (!f) return;
        const img = document.createElement("img");
        img.className = "bf-atk-art is-" + side + " is-down";
        img.src = BASE + f;
        img.alt = "";
        downLayer.appendChild(img);
      });
    }
    function syncDown() {
      if (!arena || layer) return;                      // an attack is playing; clear() re-syncs
      const fh = fullHearts(), bl = bossLeft();
      if (fh === 0) downHero = true; else if (fh > 0) downHero = false;
      if (bl === 0) downBoss = true; else if (bl > 0) downBoss = false;
      renderDown();
    }
    if (window.MutationObserver) {
      const mo = new MutationObserver(syncDown);
      if (heartsEl) mo.observe(heartsEl, { childList: true });
      if (barEl) mo.observe(barEl, { childList: true });
    }
    setTimeout(syncDown, 0);

    function clear(sync) {
      clearTimeout(timer);
      if (layer) { layer.remove(); layer = null; }
      if (arena) arena.classList.remove("atk-hero", "atk-boss");
      if (sync !== false) syncDown();
    }

    function addArt(file, side, hurt) {
      const img = document.createElement("img");
      img.className = "bf-atk-art is-" + side + (hurt ? " is-hurt" : "");
      img.src = BASE + file;
      img.alt = "";
      layer.appendChild(img);
      arena.classList.add(side === "hero" ? "atk-hero" : "atk-boss");   // idle sprite steps aside
    }
    function addCap(side, hurt, tag, who, line) {
      const cap = document.createElement("div");
      cap.className = "bf-atk-cap is-" + side + (hurt ? " hurt" : "");
      const mv = document.createElement("span");
      mv.className = "mv";
      mv.textContent = tag;
      const tx = document.createElement("span");
      tx.className = "tx";
      tx.textContent = who + ": " + line;   // textContent: never parsed as HTML
      cap.appendChild(mv);
      cap.appendChild(tx);
      layer.appendChild(cap);
    }

    function play(attacker, final) {
      if (!arena) return "";
      clear(false);
      hideDown();
      const heroAtt = attacker === "hero";
      const victim = heroAtt ? "boss" : "hero";
      const aSet = heroAtt ? sets.heroAtk : sets.bossAtk;
      const vSet = heroAtt ? sets.bossHurt : sets.heroHurt;
      const aFile = heroAtt ? files.heroAtk : files.bossAtk;
      const vFile = heroAtt ? files.bossHurt : files.heroHurt;
      const aWho = heroAtt ? heroName : bossName;
      const vWho = heroAtt ? bossName : heroName;
      const line = pick(aSet.lines);

      layer = document.createElement("div");
      layer.className = "bf-atk bf-atk--" + attacker;
      layer.setAttribute("aria-hidden", "true");

      if (aFile) addArt(aFile, attacker, false);
      if (vFile) addArt(vFile, victim, true);

      addCap(attacker, false, pick(aSet.moves).toUpperCase() + "!", aWho, line);
      addCap(victim, true, heroAtt ? "-1 HP" : "-1 \u2665", vWho, pick(vSet));

      arena.appendChild(layer);
      timer = setTimeout(clear, heroAtt ? HERO_MS : BOSS_MS);
      return line;
    }

    return {
      hero: (final) => play("hero", !!final),
      boss: () => play("boss", false),
      clear: () => clear(true),
    };
  }

  window.BossAttacks = { create };
})();
