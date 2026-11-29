/* =========================================================
   Python Quest — Boss Fight typing animation (shared by every boss fight)

   Every keystroke in the code editor advances the main character one
   frame (4 frames per level: stance -> raise -> swing -> impact).
   When the student stops typing the hero returns to the normal portrait.

   Frames live in static/images/characters/hero_frames/
     hero_lvl<1|10|20|30|40>_f<1..4>.png
   ========================================================= */
(() => {
  "use strict";

  const FRAMES = 4;
  const IDLE_MS = 700;   // no typing for this long -> back to the normal portrait

  function init() {
    const code = document.getElementById("code");
    const hero = document.getElementById("heroArt");
    if (!code || !hero) return;

    const idleSrc = hero.getAttribute("src");
    const m = String(idleSrc).match(/hero_lvl(\d+)\.(png|webp|jpg|jpeg)/);
    if (!m) return;
    const lvl = m[1];
    const base = idleSrc.replace(/hero_lvl\d+\.[a-z]+.*$/, "hero_frames/");
    const frame = (n) => base + "hero_lvl" + lvl + "_f" + n + ".png";

    // preload so there is no flicker on the first keystrokes
    for (let i = 1; i <= FRAMES; i++) { const im = new Image(); im.src = frame(i); }

    let idx = 0;
    let timer = null;

    function step() {
      idx = idx % FRAMES + 1;
      hero.src = frame(idx);
      clearTimeout(timer);
      timer = setTimeout(rest, IDLE_MS);
    }
    function rest() {
      idx = 0;
      hero.src = idleSrc;
    }

    // "input" fires for typing, deleting, paste and mobile keyboards.
    code.addEventListener("input", step);
    // Tab / Enter / arrows don't always fire "input", so count them too.
    code.addEventListener("keydown", (e) => {
      if (e.ctrlKey || e.metaKey || e.altKey) return;
      if (e.key === "Tab" || e.key === "Enter") step();
    });
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
