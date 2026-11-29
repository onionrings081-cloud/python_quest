/* Optional "super transparent" UI for Dictionaries and Sets Village.
 *
 * The eye button in the top nav bar only appears while the current page is a
 * Dictionaries and Sets Village page (map detail, lesson, quiz, ...). Pressing it
 * toggles the class `pq-glass-max` on <html>, which makes the cards and buttons
 * almost see-through so the background photo is clear. The choice is remembered.
 *
 * This file is re-run on every in-app page swap (see page-nav.js), so everything
 * here is safe to run more than once: no listeners are stacked.
 */
(function () {
  "use strict";
  var KEY = "pq_glass_max";
  var root = document.documentElement;

  function saved() { try { return localStorage.getItem(KEY) === "1"; } catch (e) { return false; } }
  function store(on) { try { localStorage.setItem(KEY, on ? "1" : "0"); } catch (e) { /* private mode */ } }

  function sync() {
    var btn = document.getElementById("uiGlassBtn");
    var onVillage = !!document.querySelector(".dictionaries-sets-village-page");
    var on = saved();
    root.classList.toggle("pq-glass-max", on);
    if (!btn) return;
    btn.hidden = !onVillage;
    btn.classList.toggle("active", on);
    btn.setAttribute("aria-pressed", on ? "true" : "false");
    btn.setAttribute("data-tip", on ? "Super Transparent UI: ON" : "Super Transparent UI: OFF");
    btn.onclick = function () {      // assigned (not added) so re-runs never stack handlers
      var next = !saved();
      store(next);
      sync();
    };
  }
  sync();
})();
