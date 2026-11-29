/* =========================================================
   Python Quest — onboarding tour (steps 3-5)
   Mike the Great points at the REAL navigation links and the real
   level bar. Targets come from the server (services/onboarding_service),
   which builds them from existing routes, so nothing here can point at a
   feature that doesn't exist. The tour never completes a lesson or awards
   anything; it only saves which step you're on.
   ========================================================= */
(function () {
  "use strict";
  const T = window.__PQ_TOUR__;
  if (!T || window.__pqTourBooted) return;
  window.__pqTourBooted = true;

  const reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const steps = T.steps;
  let i = Math.max(0, Math.min(T.step || 0, steps.length - 1));
  let timer = null, typing = false, fullText = "", openedSidebar = false;

  async function post(url, body) {
    try {
      const r = await fetch(url, { method: "POST", credentials: "same-origin",
        headers: { "Content-Type": "application/json" }, body: JSON.stringify(body || {}) });
      return (await r.json().catch(() => null)) || { ok: false };
    } catch (e) { return { ok: false }; }
  }

  /* ---------- DOM ---------- */
  const root = document.createElement("div");
  root.className = "pqt-root";
  root.setAttribute("role", "dialog");
  root.setAttribute("aria-modal", "true");
  root.setAttribute("aria-label", "Guided tour with Mike the Great");
  root.innerHTML =
    '<div class="pqt-block"></div>' +
    '<div class="pqt-spot none"></div>' +
    '<button type="button" class="ob-btn pqt-skip">Skip Tutorial</button>' +
    '<div class="pqt-card">' +
      '<div class="pqt-face"><img alt="Mike the Great"></div>' +
      '<div class="pqt-main">' +
        '<div class="ob-nameplate" style="margin-bottom:6px">Mike the Great</div>' +
        '<div class="pqt-title"></div>' +
        '<p class="pqt-text"></p>' +
        '<div class="pqt-foot"><span class="pqt-steps"></span>' +
          '<div class="pqt-nav"><button type="button" class="ob-btn pqt-prev">Previous</button>' +
          '<button type="button" class="ob-btn ob-btn-gold pqt-next">Next</button></div></div>' +
      '</div>' +
    '</div>' +
    '<div class="ob-modal" hidden><div class="ob-modal-box"><h2>Skip the tutorial?</h2>' +
      '<p>Mike won\'t show you the rest, but everything is still in the menu whenever you need it.</p>' +
      '<div class="ob-modal-actions"><button type="button" class="ob-btn pqt-keep">Keep going</button>' +
      '<button type="button" class="ob-btn ob-btn-gold pqt-yes">Skip Tutorial</button></div></div></div>' +
    '<div class="ob-sr" aria-live="polite"></div>';
  document.body.appendChild(root);

  const q = (sel) => root.querySelector(sel);
  const spot = q(".pqt-spot"), card = q(".pqt-card"), titleEl = q(".pqt-title"), textEl = q(".pqt-text");
  const stepsEl = q(".pqt-steps"), prev = q(".pqt-prev"), next = q(".pqt-next"), live = q(".ob-sr");
  const modal = q(".ob-modal");
  q(".pqt-face img").src = T.mike;

  // Nothing underneath can be clicked or tabbed to while the tour is open.
  const shell = document.querySelector(".app-shell");
  if (shell) shell.setAttribute("inert", "");

  /* ---------- helpers ---------- */
  function visible(el) {
    if (!el) return false;
    const r = el.getBoundingClientRect();
    return r.width > 0 && r.height > 0 && r.right > 0 && r.bottom > 0 && r.left < window.innerWidth && r.top < window.innerHeight;
  }
  function findTarget(sel) {
    let el = document.querySelector(sel);
    if (el && !visible(el)) {
      // narrow screens keep the menu off-canvas: open it (same class the app uses), then look again
      const sb = document.getElementById("sidebar");
      if (sb && !sb.classList.contains("open")) { sb.classList.add("open"); openedSidebar = true; }
      if (!visible(el)) el = null;
    }
    return el;
  }
  function closeSidebarIfWeOpenedIt() {
    if (!openedSidebar) return;
    const sb = document.getElementById("sidebar");
    if (sb) sb.classList.remove("open");
    openedSidebar = false;
  }

  function type(text) {
    clearInterval(timer); fullText = text; live.textContent = text;
    if (reduce) { textEl.textContent = text; typing = false; return; }
    let n = 0; textEl.textContent = ""; typing = true;
    timer = setInterval(() => {
      n++; textEl.textContent = fullText.slice(0, n);
      if (n >= fullText.length) { clearInterval(timer); typing = false; }
    }, 16);
  }
  function finishTyping() {
    if (!typing) return false;
    clearInterval(timer); typing = false; textEl.textContent = fullText; return true;
  }

  function place() {
    const s = steps[i];
    const el = findTarget(s.selector);
    const pad = 6, vw = window.innerWidth, vh = window.innerHeight;
    if (el) {
      if (!(el.closest("#sidebar"))) el.scrollIntoView({ block: "center", inline: "nearest" });
      const r = el.getBoundingClientRect();
      spot.classList.remove("none");
      spot.style.top = (r.top - pad) + "px"; spot.style.left = (r.left - pad) + "px";
      spot.style.width = (r.width + pad * 2) + "px"; spot.style.height = (r.height + pad * 2) + "px";
      const cw = Math.min(card.offsetWidth || 520, vw - 24), ch = card.offsetHeight || 190;
      const sb = document.getElementById("sidebar");
      const sbr = sb ? sb.getBoundingClientRect() : null;
      const vertical = sbr && sbr.height > sbr.width * 1.6 && el.closest("#sidebar");
      let top, left;
      if (vertical && sbr.right + cw + 24 < vw) {            // side menu: card to its right
        left = sbr.right + 18; top = r.top + r.height / 2 - ch / 2;
      } else if (r.bottom + pad + 16 + ch < vh) {             // room below
        top = r.bottom + pad + 16; left = r.left;
      } else if (r.top - pad - 16 - ch > 0) {                 // room above
        top = r.top - pad - 16 - ch; left = r.left;
      } else {                                                // no room: bottom of screen
        top = vh - ch - 14; left = (vw - cw) / 2;
      }
      left = Math.max(12, Math.min(left, vw - cw - 12));
      top = Math.max(12, Math.min(top, vh - ch - 12));
      card.style.left = left + "px"; card.style.top = top + "px";
    } else {
      // target isn't on screen (e.g. different page / hidden menu): plain centered card
      spot.classList.add("none");
      spot.style.top = (vh / 2) + "px"; spot.style.left = (vw / 2) + "px"; spot.style.width = "0px"; spot.style.height = "0px";
      const cw = Math.min(card.offsetWidth || 520, vw - 24), ch = card.offsetHeight || 190;
      card.style.left = Math.max(12, (vw - cw) / 2) + "px";
      card.style.top = Math.max(12, (vh - ch) / 2) + "px";
    }
  }

  function render(save) {
    const s = steps[i];
    closeSidebarIfWeOpenedIt();
    titleEl.textContent = s.title;
    stepsEl.textContent = "Step " + s.group + " of 5";
    prev.disabled = i === 0;
    next.textContent = i === steps.length - 1 ? "Finish Tour" : "Next";
    type(s.text);
    // position after the (typed) text has its final height
    place();
    requestAnimationFrame(place);
    next.focus({ preventScroll: true });
    if (save) post(T.urls.step, { step: i });
  }

  /* ---------- controls ---------- */
  textEl.addEventListener("click", finishTyping);
  prev.addEventListener("click", () => { if (i > 0) { i--; render(true); } });
  next.addEventListener("click", async () => {
    if (finishTyping()) { place(); return; }
    if (i < steps.length - 1) { i++; render(true); return; }
    next.disabled = true;
    const r = await post(T.urls.advance, { to: "profile" });
    if (r.ok) { window.location.href = T.urls.welcome; }
    else { next.disabled = false; textEl.textContent = "Something went wrong saving your progress. Please try again."; }
  });
  q(".pqt-skip").addEventListener("click", () => { modal.hidden = false; q(".pqt-keep").focus(); });
  q(".pqt-keep").addEventListener("click", () => { modal.hidden = true; next.focus(); });
  q(".pqt-yes").addEventListener("click", async () => {
    const r = await post(T.urls.advance, { to: "complete", skipped: true });
    if (r.ok) window.location.href = T.urls.welcome;
    else { modal.hidden = true; textEl.textContent = "Couldn't skip right now. Please try again."; }
  });
  document.addEventListener("keydown", (e) => { if (e.key === "Escape" && !modal.hidden) modal.hidden = true; });
  window.addEventListener("resize", place);

  render(false);
})();
