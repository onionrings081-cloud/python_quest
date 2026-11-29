/* Admin UI Editor — a Figma-style editor for the real student portal pages.
 *
 * The student page runs inside an iframe (same origin, read-only preview mode).
 * This script sits in the parent window and:
 *   - lets the admin select / drag / resize / restyle any element in the frame,
 *   - keeps every change as data ({selector: props}) — never by touching the page's files,
 *   - renders that data live with the same runtime students get (static/js/ui-layout.js),
 *   - saves it to the server only when "Save changes" is pressed.
 */
(function () {
  "use strict";

  var CFG = window.PQ_EDITOR;
  var $ = function (id) { return document.getElementById(id); };
  var frame = $("edFrame");

  var STATE_CLASS = /^(active|selected|open|opened|show|shown|visible|hidden|hide|disabled|locked|unlocked|complete|completed|current|focus|focused|hover|loading|loaded|on|off|done|correct|wrong|incorrect|is-.*|has-.*|pq-.*|js-.*)$/i;
  var GLOBAL_SCOPE = ".sidebar, .screen-fx, .toast-stack";

  var S = {
    key: null, label: "", G: {}, P: {},
    sel: null, selector: null, scope: "P",
    hist: [], fut: [], saved: "", dirty: false,
    device: "desktop", defaultScope: "P", editing: null, drag: null, resize: null,
    win: null, doc: null, raf: 0, frameN: 0,
    lastCommit: { k: null, t: 0 }, wanted: null
  };

  CFG.state = S;   // handy for debugging from the browser console

  /* ------------------------------------------------------------ helpers */
  function clone(o) { return JSON.parse(JSON.stringify(o)); }
  function snap() { return JSON.stringify({ G: S.G, P: S.P }); }
  function round(n) { return Math.round(n * 100) / 100; }
  function interactive() { return S.device === "desktop" && !!S.doc; }

  var toastTimer = null;
  function toast(msg, kind) {
    var t = $("edToast");
    t.textContent = msg; t.className = "ed-toast " + (kind || ""); t.hidden = false;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { t.hidden = true; }, 3200);
  }
  function hint(msg) {
    var h = $("edHint");
    if (!msg) { h.hidden = true; return; }
    h.textContent = msg; h.hidden = false;
  }
  function setStatus(text, cls) {
    var s = $("edStatus"); s.textContent = text; s.title = text; s.className = "ed-status " + (cls || "");
  }
  function rgbToHex(c) {
    var m = /rgba?\(\s*(\d+)[,\s]+(\d+)[,\s]+(\d+)/.exec(c || "");
    if (!m) return "#000000";
    return "#" + [m[1], m[2], m[3]].map(function (v) { return ("0" + (+v).toString(16)).slice(-2); }).join("");
  }
  function post(url, body) {
    return fetch(url, { method: "POST", credentials: "same-origin", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) })
      .then(function (r) { return r.json(); });
  }

  /* ------------------------------------------------------------ selectors */
  function cssPath(el) {
    var doc = el.ownerDocument, parts = [], n = el;
    while (n && n.nodeType === 1 && n !== doc.documentElement) {
      if (n === doc.body) { parts.unshift("body"); break; }
      if (n.id && /^[A-Za-z][\w-]*$/.test(n.id) && n.id.indexOf("pq-") !== 0 &&
          doc.querySelectorAll("#" + n.id).length === 1) {
        parts.unshift("#" + n.id); break;
      }
      var seg = n.tagName.toLowerCase();
      var cls = Array.prototype.filter.call(n.classList, function (c) {
        return /^[A-Za-z_][\w-]*$/.test(c) && !STATE_CLASS.test(c);
      }).slice(0, 2);
      seg += cls.map(function (c) { return "." + c; }).join("");
      var idx = Array.prototype.indexOf.call(n.parentElement.children, n) + 1;
      seg += ":nth-child(" + idx + ")";
      parts.unshift(seg);
      n = n.parentElement;
    }
    return parts.join(" > ");
  }
  function findBySelector(sel) {
    try { return S.doc.querySelector(sel); } catch (e) { return null; }
  }
  function describe(el) {
    if (!el) return "(not on screen right now)";
    var d = el.tagName.toLowerCase();
    if (el.id) d += "#" + el.id;
    else if (el.classList.length) d += "." + el.classList[0];
    if (el.tagName === "IMG") {
      var src = (el.getAttribute("src") || "").split("/").pop().split("?")[0];
      d += " · " + src;
    } else if (!el.children.length && el.textContent.trim()) {
      d += " · “" + el.textContent.trim().slice(0, 22) + "”";
    }
    return d;
  }

  /* ------------------------------------------------------------ state ↔ page */
  function mapOf() { return S.scope === "G" ? S.G : S.P; }
  function props(create) {
    var m = mapOf(), p = m[S.selector];
    if (!p && create) p = m[S.selector] = {};
    return p || null;
  }
  function prune() {
    var m = mapOf();
    if (m[S.selector] && !Object.keys(m[S.selector]).length) delete m[S.selector];
  }
  function setProp(k, v) {
    var p = props(true);
    if (v === undefined || v === null || v === "" || (typeof v === "number" && isNaN(v))) delete p[k];
    else p[k] = v;
    prune();
  }
  function apply() {
    if (S.win && S.win.pqUiApply) S.win.pqUiApply({ pageKey: S.key, global: S.G, page: S.P }, { edit: true });
  }
  function refreshDirty() {
    S.dirty = snap() !== S.saved;
    $("edSave").disabled = !S.dirty;
    $("edUndo").disabled = S.hist.length < 2;
    $("edRedo").disabled = !S.fut.length;
    setStatus(S.dirty ? "Unsaved changes" : "All changes saved", S.dirty ? "dirty" : "ok");
  }
  function commit(coalesce) {
    apply();
    var s = snap(), now = Date.now();
    if (coalesce && S.lastCommit.k === coalesce && now - S.lastCommit.t < 700 && S.hist.length > 1) {
      S.hist[S.hist.length - 1] = s;
    } else {
      S.hist.push(s);
      if (S.hist.length > 100) S.hist.shift();
    }
    S.lastCommit = { k: coalesce || null, t: now };
    S.fut = [];
    refreshDirty(); refreshPanel(); renderChanged();
  }
  function restore(json) {
    var o = JSON.parse(json);
    S.G = o.G; S.P = o.P;
    apply();
    if (S.selector) {
      var el = findBySelector(S.selector);
      if (el) S.sel = el; else deselect();
    }
    refreshDirty(); refreshPanel(); renderChanged();
  }
  function undo() {
    if (S.hist.length < 2) return;
    S.fut.push(S.hist.pop());
    restore(S.hist[S.hist.length - 1]);
  }
  function redo() {
    if (!S.fut.length) return;
    var s = S.fut.pop();
    S.hist.push(s);
    restore(s);
  }

  /* ------------------------------------------------------------ selection */
  function select(el) {
    if (S.sel === el) { refreshPanel(); return; }
    S.sel = el;
    S.selector = cssPath(el);
    // shared navigation is always global; otherwise keep wherever the element already has edits,
    // else use the "New edits apply to" choice from Options
    if (el.closest(GLOBAL_SCOPE)) S.scope = "G";
    else if (S.G[S.selector]) S.scope = "G";
    else if (S.P[S.selector]) S.scope = "P";
    else S.scope = S.defaultScope;
    refreshPanel();
  }
  function deselect() {
    S.sel = null; S.selector = null;
    refreshPanel();
  }
  function isTextLeaf(el) {
    return el && !el.children.length && el.tagName !== "IMG" && (el.textContent.trim().length > 0 || el.hasAttribute("data-pq-text0"));
  }
  // A plain click selects what a person would call "the thing": a whole icon (not one <path>
  // inside it) or a whole button/link (not the text span inside it). Alt+click digs deeper.
  function smart(el) {
    var svg = el.closest("svg");
    if (svg) return svg;
    if (isTextLeaf(el)) {
      var c = el.closest("a, button");
      if (c && c !== el && c !== S.doc.body) return c;
    }
    return el;
  }
  function rawAt(x, y) {
    return S.doc.elementsFromPoint(x, y).filter(function (e) {
      return e.nodeType === 1 && e !== S.doc.documentElement && !e.closest("#pq-ed-root");
    });
  }
  function pick(x, y, alt) {
    var list = rawAt(x, y);
    if (!list.length) return null;
    if (alt && S.sel) return list[(list.indexOf(S.sel) + 1) % list.length] || list[0];
    return smart(list[0]);
  }

  /* ------------------------------------------------------------ overlay (inside the frame) */
  var EDITOR_CSS =
    "#pq-ed-root{position:fixed;left:0;top:0;width:0;height:0;z-index:2147483647;pointer-events:none}" +
    "#pq-ed-hover{position:fixed;display:none;border:1px solid #7c5cff;background:rgba(124,92,255,.10);pointer-events:none}" +
    "#pq-ed-box{position:fixed;display:none;border:1.5px solid #7c5cff;pointer-events:none}" +
    "#pq-ed-box .pq-h{position:absolute;width:10px;height:10px;margin:-6px 0 0 -6px;background:#fff;border:1.5px solid #7c5cff;border-radius:2px;pointer-events:auto}" +
    ".pq-h[data-h=nw]{left:0;top:0;cursor:nwse-resize}.pq-h[data-h=n]{left:50%;top:0;cursor:ns-resize}.pq-h[data-h=ne]{left:100%;top:0;cursor:nesw-resize}" +
    ".pq-h[data-h=e]{left:100%;top:50%;cursor:ew-resize}.pq-h[data-h=se]{left:100%;top:100%;cursor:nwse-resize}.pq-h[data-h=s]{left:50%;top:100%;cursor:ns-resize}" +
    ".pq-h[data-h=sw]{left:0;top:100%;cursor:nesw-resize}.pq-h[data-h=w]{left:0;top:50%;cursor:ew-resize}" +
    "#pq-ed-tag{position:absolute;left:-1.5px;top:-24px;background:#7c5cff;color:#fff;font:11px/1 system-ui,sans-serif;padding:4px 7px;border-radius:4px;white-space:nowrap;pointer-events:none}" +
    "html,body{cursor:default !important}[contenteditable=true]{outline:2px solid #3ddc97 !important;cursor:text !important}";

  function buildOverlay() {
    var d = S.doc;
    var st = d.createElement("style"); st.id = "pq-ed-style"; st.textContent = EDITOR_CSS;
    d.head.appendChild(st);
    var root = d.createElement("div"); root.id = "pq-ed-root";
    root.innerHTML = '<div id="pq-ed-hover"></div><div id="pq-ed-box"><div id="pq-ed-tag"></div>' +
      ["nw", "n", "ne", "e", "se", "s", "sw", "w"].map(function (h) { return '<div class="pq-h" data-h="' + h + '"></div>'; }).join("") +
      "</div>";
    d.documentElement.appendChild(root);
    Array.prototype.forEach.call(root.querySelectorAll(".pq-h"), function (h) {
      h.addEventListener("mousedown", function (e) { startResize(e, h.getAttribute("data-h")); });
    });
  }

  function placeBox(box, r) {
    box.style.display = "block";
    box.style.left = r.left + "px"; box.style.top = r.top + "px";
    box.style.width = r.width + "px"; box.style.height = r.height + "px";
  }
  var frameCount = 0;
  function tick() {
    S.raf = requestAnimationFrame(tick);
    if (!S.doc) return;
    var box = S.doc.getElementById("pq-ed-box");
    if (!box) return;
    if (!interactive() || !S.sel) { box.style.display = "none"; return; }
    if (!S.sel.isConnected) {
      var again = S.selector && findBySelector(S.selector);
      if (again) S.sel = again; else { box.style.display = "none"; return; }
    }
    var r = S.sel.getBoundingClientRect();
    placeBox(box, r);
    S.doc.getElementById("pq-ed-tag").textContent = describe(S.sel).split(" · ")[0] + "  " + Math.round(r.width) + " × " + Math.round(r.height);
    if ((S.drag && S.drag.moved) || S.resize) { if (++frameCount % 3 === 0) refreshPanel(true); }
  }
  function hover(el) {
    var h = S.doc && S.doc.getElementById("pq-ed-hover");
    if (!h) return;
    if (!el || el === S.sel || !interactive()) { h.style.display = "none"; return; }
    placeBox(h, el.getBoundingClientRect());
  }

  /* ------------------------------------------------------------ interactions in the frame */
  function onDown(e) {
    if (e.button !== 0 || !interactive()) return;
    if (e.target.closest && e.target.closest("#pq-ed-root")) return;       // a resize handle handles itself
    if (S.editing) {
      if (S.editing.contains(e.target)) return;                            // caret placement while typing
      S.editing.blur();
    }
    e.preventDefault(); e.stopPropagation(); e.stopImmediatePropagation();
    var el = pick(e.clientX, e.clientY, e.altKey);
    if (!el) { deselect(); return; }
    select(el);
    var p = props(false) || {};
    S.drag = { sx: e.clientX, sy: e.clientY, dx: p.dx || 0, dy: p.dy || 0, moved: false };
  }
  function onMove(e) {
    if (!interactive()) return;
    if (S.resize) { doResize(e); return; }
    if (S.drag) {
      var mx = e.clientX - S.drag.sx, my = e.clientY - S.drag.sy;
      if (!S.drag.moved && Math.abs(mx) < 3 && Math.abs(my) < 3) return;
      S.drag.moved = true;
      if (e.shiftKey) { if (Math.abs(mx) > Math.abs(my)) my = 0; else mx = 0; }
      var p = props(true);
      p.dx = round(S.drag.dx + mx); p.dy = round(S.drag.dy + my);
      apply();
      return;
    }
    if (!S.editing) hover(pick(e.clientX, e.clientY, false));
  }
  function onUp() {
    if (S.resize) { S.resize = null; commit("resize"); return; }
    if (S.drag) {
      var moved = S.drag.moved;
      S.drag = null;
      if (moved) commit("drag");
    }
  }
  function onDbl(e) {
    if (!interactive()) return;
    e.preventDefault(); e.stopPropagation();
    var raw = rawAt(e.clientX, e.clientY)[0];
    if (raw && isTextLeaf(raw)) { select(raw); startEdit(raw); }
  }
  function block(e) {
    if (S.editing && S.editing.contains(e.target)) {
      // typing: hide the keys from the page's own shortcuts but let the browser type them
      if (/^key/.test(e.type)) e.stopPropagation();
      return;
    }
    e.preventDefault(); e.stopPropagation(); e.stopImmediatePropagation();
  }
  // Pointer/touch events must NOT be preventDefault-ed: that would stop the browser
  // from firing the mouse events the editor relies on. Just keep the page from seeing them.
  function quiet(e) {
    if (S.editing && S.editing.contains(e.target)) return;
    e.stopPropagation(); e.stopImmediatePropagation();
  }

  function startEdit(el) {
    var orig = originalText(el);   // read before the first keystroke changes the text
    S.editing = el;
    S.win.__pqUiPaused = true;
    el.contentEditable = "true";
    el.focus();
    var range = S.doc.createRange(); range.selectNodeContents(el);
    var sel = S.win.getSelection(); sel.removeAllRanges(); sel.addRange(range);
    el.addEventListener("blur", function () {
      var value = el.textContent;
      el.removeAttribute("contenteditable");
      S.editing = null;
      S.win.__pqUiPaused = false;
      setText(value, orig);
      commit("text");
    }, { once: true });
  }
  function originalText(el) {
    var o = el.getAttribute("data-pq-text0");
    return o !== null ? o : el.textContent;
  }
  function setText(value, orig) {
    var p = props(true);
    if (orig === undefined) orig = originalText(S.sel);
    if (value === orig) delete p.text; else p.text = value;
    prune();
  }

  /* ------------------------------------------------------------ resize */
  function ensureBox(p) {
    if (S.win.getComputedStyle(S.sel).display === "inline") p.ib = 1;
  }
  function startResize(e, h) {
    if (e.button !== 0 || !S.sel || !interactive()) return;
    e.preventDefault(); e.stopPropagation();
    var p = props(true);
    ensureBox(p); apply();
    var r = S.sel.getBoundingClientRect();
    S.resize = { h: h, sx: e.clientX, sy: e.clientY, r: r, ratio: r.width / Math.max(1, r.height), lock: S.sel.tagName === "IMG" };
  }
  function doResize(e) {
    var z = S.resize, h = z.h, r = z.r, p = props(true);
    var mx = e.clientX - z.sx, my = e.clientY - z.sy;
    var L = r.left, T = r.top, R = r.right, B = r.bottom;
    if (h.indexOf("e") > -1) R += mx;
    if (h.indexOf("w") > -1) L += mx;
    if (h.indexOf("s") > -1) B += my;
    if (h.indexOf("n") > -1) T += my;
    var w = R - L, hh = B - T;
    if ((z.lock || e.shiftKey) && h.length === 2) {
      if (Math.abs(mx) >= Math.abs(my * z.ratio)) hh = w / z.ratio; else w = hh * z.ratio;
    }
    w = Math.max(8, w); hh = Math.max(8, hh);
    if (h !== "n" && h !== "s") p.w = Math.round(w);
    if (h !== "e" && h !== "w") p.h = Math.round(hh);
    apply();
    if (!p.rot) {   // keep the opposite edge pinned, like Figma
      var dl = h.indexOf("w") > -1 ? r.right - w : r.left;
      var dt = h.indexOf("n") > -1 ? r.bottom - hh : r.top;
      var nr = S.sel.getBoundingClientRect();
      var sx = dl - nr.left, sy = dt - nr.top;
      if (h === "n" || h === "s") sx = 0;
      if (h === "e" || h === "w") sy = 0;
      if (Math.abs(sx) > 0.4 || Math.abs(sy) > 0.4) {
        p.dx = round((p.dx || 0) + sx); p.dy = round((p.dy || 0) + sy);
        apply();
      }
    }
  }

  /* ------------------------------------------------------------ keyboard */
  function typingInParent(t) { return t && /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName); }
  function onKey(e, inFrame) {
    var mod = e.ctrlKey || e.metaKey, k = e.key;
    if (S.editing && inFrame) {
      e.stopPropagation();
      if (k === "Escape" || (k === "Enter" && !e.shiftKey)) { e.preventDefault(); S.editing.blur(); }
      return;
    }
    if (!inFrame && typingInParent(e.target) && !(mod && (k === "s" || k === "S"))) return;
    if (mod && (k === "s" || k === "S")) { e.preventDefault(); e.stopPropagation(); save(); return; }
    if (mod && (k === "z" || k === "Z")) { e.preventDefault(); e.stopPropagation(); if (e.shiftKey) redo(); else undo(); return; }
    if (mod && (k === "y" || k === "Y")) { e.preventDefault(); e.stopPropagation(); redo(); return; }
    if (!S.sel || !interactive()) { if (inFrame) { e.stopPropagation(); } return; }
    var step = e.shiftKey ? 10 : 1, handled = true, p;
    if (k === "ArrowLeft" || k === "ArrowRight" || k === "ArrowUp" || k === "ArrowDown") {
      p = props(true);
      if (k === "ArrowLeft") p.dx = (p.dx || 0) - step;
      if (k === "ArrowRight") p.dx = (p.dx || 0) + step;
      if (k === "ArrowUp") p.dy = (p.dy || 0) - step;
      if (k === "ArrowDown") p.dy = (p.dy || 0) + step;
      commit("nudge");
    } else if (k === "Delete" || k === "Backspace") {
      setProp("hid", 1); commit();
      toast("Hidden. You can bring it back from “Changed on this page”.");
    } else if (k === "Escape") {
      deselect();
    } else { handled = false; }
    if (handled) { e.preventDefault(); }
    if (inFrame) e.stopPropagation();
  }

  /* ------------------------------------------------------------ panel */
  function setIfIdle(input, value) {
    if (S.doc && input.ownerDocument.activeElement === input) return;
    input.value = value === undefined || value === null ? "" : value;
  }
  function refreshPanel(live) {
    var has = !!(S.sel && interactive());
    $("edEmpty").hidden = has;
    $("edProps").hidden = !has;
    if (!has) { if (!live) renderChanged(); return; }
    var el = S.sel, p = props(false) || {}, cs = S.win.getComputedStyle(el), r = el.getBoundingClientRect();
    $("pName").textContent = describe(el).split(" · ")[0];
    var shared = !!el.closest(GLOBAL_SCOPE);
    $("pScope").textContent = shared ? "Part of the shared navigation — always shows on every page"
      : (S.scope === "G" ? "Shows on every page that has this same element" : "Shows on this page only");
    Array.prototype.forEach.call($("pScopeSeg").children, function (b) {
      b.classList.toggle("on", b.getAttribute("data-scope") === S.scope);
      b.disabled = shared;
    });
    setIfIdle($("pX"), p.dx || 0); setIfIdle($("pY"), p.dy || 0);
    setIfIdle($("pW"), p.w !== undefined ? p.w : Math.round(r.width));
    setIfIdle($("pH"), p.h !== undefined ? p.h : Math.round(r.height));
    setIfIdle($("pRot"), p.rot || 0);
    setIfIdle($("pOp"), p.op !== undefined ? p.op : round(parseFloat(cs.opacity) || 1));
    $("pHide").textContent = p.hid ? "Show" : "Hide";
    if (live) return;

    var isImg = el.tagName === "IMG";
    $("grpImage").hidden = !isImg;
    if (isImg) $("pImgThumb").style.backgroundImage = "url('" + (p.src || el.currentSrc || el.src) + "')";

    var isText = isTextLeaf(el);
    $("grpText").hidden = !isText;
    if (isText) {
      setIfIdle($("pText"), p.text !== undefined ? p.text : el.textContent);
      setIfIdle($("pFs"), p.fs !== undefined ? p.fs : Math.round(parseFloat(cs.fontSize)));
      $("pCol").value = p.col && /^#[0-9a-f]{6}$/i.test(p.col) ? p.col : rgbToHex(cs.color);
    }
    $("pBgc").value = p.bgc && /^#[0-9a-f]{6}$/i.test(p.bgc) ? p.bgc : rgbToHex(cs.backgroundColor);
    var bgImg = p.bg ? "url('" + p.bg + "')" : (cs.backgroundImage !== "none" ? cs.backgroundImage : "");
    $("pBgThumb").style.backgroundImage = bgImg;
    $("pBgThumb").textContent = bgImg ? "" : "No background image";
    $("pBgs").value = p.bgs || "";
  }

  function renderChanged() {
    var ul = $("edChanged"), n = 0;
    ul.innerHTML = "";
    [["P", S.P], ["G", S.G]].forEach(function (pair) {
      var scope = pair[0], map = pair[1];
      Object.keys(map).forEach(function (sel) {
        n++;
        var el = S.doc ? findBySelector(sel) : null, p = map[sel], bits = [];
        if (p.dx !== undefined || p.dy !== undefined) bits.push("moved");
        if (p.w !== undefined || p.h !== undefined) bits.push("resized");
        if (p.src) bits.push("image"); if (p.bg || p.bgc) bits.push("background");
        if (p.text !== undefined) bits.push("text"); if (p.hid) bits.push("hidden");
        var li = document.createElement("li");
        li.innerHTML = '<span class="nm"></span>' + (scope === "G" ? '<span class="tag">all pages</span>' : "") + '<button class="x" title="Undo this element\'s changes">×</button>';
        var nm = li.querySelector(".nm");
        nm.textContent = describe(el) + (bits.length ? " — " + bits.join(", ") : "");
        if (!el) nm.classList.add("gone");
        li.addEventListener("click", function (ev) {
          if (ev.target.classList.contains("x")) {
            var m = scope === "G" ? S.G : S.P;
            delete m[sel];
            if (S.selector === sel) deselect();
            commit();
            return;
          }
          if (!el) { toast("That element isn't on screen right now (the page may have changed)."); return; }
          el.scrollIntoView({ block: "center" });
          select(el);
        });
        ul.appendChild(li);
      });
    });
    $("edChangedCount").textContent = n;
  }

  function bindPanel() {
    function num(id, key, opts) {
      $(id).addEventListener("input", function () {
        if (!S.sel) return;
        var v = parseFloat(this.value);
        if (isNaN(v)) { setProp(key, undefined); commit(key); return; }
        if (opts && opts.min !== undefined) v = Math.max(opts.min, v);
        if (opts && opts.max !== undefined) v = Math.min(opts.max, v);
        var p = props(true);
        if ((key === "w" || key === "h")) ensureBox(p);
        if (key === "op" && v === 1) { delete p.op; prune(); } else if (key === "rot" && v === 0) { delete p.rot; prune(); } else p[key] = v;
        commit(key);
      });
    }
    num("pX", "dx"); num("pY", "dy"); num("pW", "w", { min: 1 }); num("pH", "h", { min: 1 });
    num("pRot", "rot", { min: -360, max: 360 }); num("pOp", "op", { min: 0, max: 1 }); num("pFs", "fs", { min: 6, max: 200 });

    $("pText").addEventListener("input", function () { if (S.sel) { setText(this.value); commit("text"); } });
    $("pCol").addEventListener("input", function () { if (S.sel) { setProp("col", this.value); commit("col"); } });
    $("pColClear").addEventListener("click", function () { if (S.sel) { setProp("col"); commit(); } });
    $("pBgc").addEventListener("input", function () { if (S.sel) { setProp("bgc", this.value); commit("bgc"); } });
    $("pBgcClear").addEventListener("click", function () { if (S.sel) { setProp("bgc"); commit(); } });
    $("pBgs").addEventListener("change", function () { if (S.sel) { setProp("bgs", this.value); commit(); } });
    $("pBgClear").addEventListener("click", function () { if (S.sel) { setProp("bg"); setProp("bgs"); commit(); } });
    $("pImgClear").addEventListener("click", function () { if (S.sel) { setProp("src"); commit(); } });
    $("pBgPick").addEventListener("click", function () {
      if (!S.sel) return;
      openPicker(function (url) { setProp("bg", url); commit(); });
    });
    $("pImgPick").addEventListener("click", function () {
      if (!S.sel) return;
      openPicker(function (url) { setProp("src", url); commit(); });
    });
    $("pHide").addEventListener("click", function () {
      if (!S.sel) return;
      var p = props(true);
      if (p.hid) delete p.hid; else p.hid = 1;
      prune(); commit();
    });
    $("pReset").addEventListener("click", function () {
      if (!S.sel) return;
      delete mapOf()[S.selector];
      commit();
    });
    $("pParent").addEventListener("click", function () {
      if (S.sel && S.sel.parentElement && S.sel.parentElement !== S.doc.documentElement) select(S.sel.parentElement);
    });
    Array.prototype.forEach.call($("pScopeSeg").children, function (b) {
      b.addEventListener("click", function () {
        var to = b.getAttribute("data-scope");
        if (!S.sel || to === S.scope || S.sel.closest(GLOBAL_SCOPE)) return;
        var from = mapOf(), moving = from[S.selector];
        delete from[S.selector];
        S.scope = to;
        if (moving) mapOf()[S.selector] = Object.assign(mapOf()[S.selector] || {}, moving);
        commit();
        toast(to === "G" ? "This element's changes now show on every page." : "This element's changes now show on this page only.");
      });
    });
    function layer(z) {
      if (!S.sel) return;
      var p = props(true);
      if (S.win.getComputedStyle(S.sel).position === "static") p.pos = 1;
      p.z = z; commit();
    }
    $("pFront").addEventListener("click", function () { layer(50); });
    $("pBack").addEventListener("click", function () { layer(-1); });
  }

  /* ------------------------------------------------------------ image picker */
  var assetCache = null, pickCb = null;
  function openPicker(cb) {
    pickCb = cb;
    $("edModal").hidden = false;
    var body = $("edAssets");
    if (assetCache) { renderAssets(); return; }
    body.textContent = "Loading images…";
    fetch(CFG.assetsUrl, { credentials: "same-origin" }).then(function (r) { return r.json(); }).then(function (d) {
      assetCache = d; renderAssets();
    }).catch(function () { body.textContent = "Couldn't load the image list."; });
  }
  function renderAssets() {
    var body = $("edAssets");
    body.innerHTML = "";
    function section(title, urls) {
      if (!urls.length) return;
      var h = document.createElement("div"); h.className = "ed-assets-title"; h.textContent = title;
      var g = document.createElement("div"); g.className = "ed-assets-grid";
      urls.forEach(function (u) {
        var a = document.createElement("div"); a.className = "ed-asset";
        a.style.backgroundImage = "url('" + u + "')";
        a.innerHTML = "<span></span>"; a.firstChild.textContent = u.split("/").pop();
        a.addEventListener("click", function () { choose(u); });
        g.appendChild(a);
      });
      body.appendChild(h); body.appendChild(g);
    }
    section("Your uploads", assetCache.uploads || []);
    section("Game art", assetCache.art || []);
    if (!(assetCache.uploads || []).length && !(assetCache.art || []).length) body.textContent = "No images found.";
  }
  function choose(url) {
    $("edModal").hidden = true;
    var cb = pickCb; pickCb = null;
    if (cb) cb(url);
  }
  function bindPicker() {
    $("edModalClose").addEventListener("click", function () { $("edModal").hidden = true; });
    $("edModal").addEventListener("mousedown", function (e) { if (e.target === this) this.hidden = true; });
    $("edFile").addEventListener("change", function () {
      var f = this.files[0]; this.value = "";
      if (!f) return;
      var fd = new FormData(); fd.append("file", f);
      toast("Uploading…");
      fetch(CFG.uploadUrl, { method: "POST", body: fd, credentials: "same-origin" })
        .then(function (r) { return r.json(); })
        .then(function (d) {
          if (!d.ok) { toast(d.error || "Upload failed.", "err"); return; }
          assetCache = null;
          choose(d.url);
          toast("Image uploaded.", "ok");
        })
        .catch(function () { toast("Upload failed.", "err"); });
    });
  }

  /* ------------------------------------------------------------ loading the preview page */
  function currentOption() { var s = $("edPage"); return s.options[s.selectedIndex]; }
  function studentId() { var s = $("edStudent"); return s.disabled ? "" : s.value; }

  function loadFrame() {
    var opt = currentOption();
    var url = opt.value + (opt.value.indexOf("?") > -1 ? "&" : "?") + "pq_edit=1&pq_as=" + encodeURIComponent(studentId()) + "&_=" + Date.now();
    setStatus("Loading…");
    S.doc = null; S.win = null; S.sel = null; S.selector = null;
    refreshPanel();
    frame.src = url;
  }

  function onFrameLoad() {
    var win, doc;
    try { win = frame.contentWindow; doc = frame.contentDocument; } catch (e) { return; }
    if (!doc || !doc.body || doc.location.href === "about:blank") return;

    if (!win.__PQ_UI || !win.pqUiApply) {
      S.doc = null; S.win = null;
      setStatus("This page can't be edited", "dirty");
      hint("This page didn't load as a student page (it may need a student account that has unlocked it, or it redirected). Pick another page or student.");
      refreshPanel();
      return;
    }
    S.win = win; S.doc = doc; S.frameN++;
    S.key = win.__PQ_UI.pageKey;
    S.label = currentOption().textContent;
    S.G = clone(win.__PQ_UI.global || {});
    S.P = clone(win.__PQ_UI.page || {});
    S.sel = null; S.selector = null; S.drag = null; S.resize = null; S.editing = null;

    var expected = currentOption().getAttribute("data-key");
    var opts = $("edPage").options, matched = false;
    if (expected !== S.key) {
      for (var i = 0; i < opts.length; i++) if (opts[i].getAttribute("data-key") === S.key) { $("edPage").selectedIndex = i; matched = true; break; }
      S.label = currentOption().textContent;
      hint(matched
        ? "That page wasn't available for this student, so the editor opened “" + S.label + "” instead. Choose a student who is further along to edit locked pages."
        : "The page redirected to a different one.");
    } else if (win.innerWidth <= 900) {
      hint("Widen the window: moving and resizing only show on screens wider than 900px.");
    } else {
      hint("");
    }
    $("edPage").dataset.prev = $("edPage").selectedIndex;

    // keep the preview silent and inert
    try { win.HTMLMediaElement.prototype.play = function () { return Promise.resolve(); }; } catch (e) {}
    var quiet = function () {
      Array.prototype.forEach.call(doc.querySelectorAll("audio,video"), function (m) { try { m.pause(); m.muted = true; } catch (e) {} });
    };
    quiet(); setTimeout(quiet, 600); setTimeout(quiet, 2000);

    buildOverlay();
    ["click", "auxclick", "contextmenu", "submit", "dragstart", "keypress", "keyup", "selectstart"].forEach(function (t) {
      win.addEventListener(t, block, true);
    });
    ["pointerdown", "pointerup", "touchstart", "touchend"].forEach(function (t) {
      win.addEventListener(t, quiet, true);
    });
    win.addEventListener("mousedown", onDown, true);
    win.addEventListener("mousemove", onMove, true);
    win.addEventListener("mouseup", onUp, true);
    win.addEventListener("dblclick", onDbl, true);
    win.addEventListener("keydown", function (e) { onKey(e, true); }, true);
    win.addEventListener("mouseleave", function () { hover(null); });
    doc.addEventListener("scroll", function () { hover(null); }, true);

    apply();
    S.hist = [snap()]; S.fut = []; S.saved = snap();
    refreshDirty(); refreshPanel(); renderChanged();
    cancelAnimationFrame(S.raf); tick();
  }

  /* ------------------------------------------------------------ save / reset / navigation */
  function save() {
    if (!S.key || !S.dirty) return Promise.resolve();
    $("edSave").disabled = true; setStatus("Saving…");
    var sent = snap();
    return post(CFG.saveUrl, { page_key: S.key, label: S.label, page: S.P, global: S.G }).then(function (d) {
      if (!d.ok) { toast(d.error || "Couldn't save.", "err"); refreshDirty(); return; }
      S.saved = sent; refreshDirty();
      toast("Saved! Students will see this the next time they open the page.", "ok");
    }).catch(function () { toast("Couldn't reach the server.", "err"); refreshDirty(); });
  }
  function confirmDiscard() { return !S.dirty || window.confirm("You have unsaved changes. Leave without saving?"); }

  function bindTop() {
    $("edSave").addEventListener("click", save);
    $("edUndo").addEventListener("click", undo);
    $("edRedo").addEventListener("click", redo);
    $("edReset").addEventListener("click", function () {
      if (!S.key) return;
      if (!window.confirm("Remove every edit on “" + S.label + "” and go back to the original design? (Shared sidebar edits stay.)")) return;
      post(CFG.resetUrl, { page_key: S.key, label: S.label, scope: "page" }).then(function (d) {
        if (!d.ok) { toast(d.error || "Couldn't reset.", "err"); return; }
        S.dirty = false; loadFrame(); toast("Page reset to the original design.", "ok");
      });
    });
    $("edPage").addEventListener("change", function () {
      if (!confirmDiscard()) { this.selectedIndex = +this.dataset.prev || 0; return; }
      S.dirty = false; loadFrame();
    });
    $("edStudent").addEventListener("change", function () {
      if (!confirmDiscard()) return;
      var sel = this;
      post(CFG.asUrl, { user_id: sel.value }).then(function (d) {
        if (!d.ok) { toast(d.error || "Couldn't switch student.", "err"); return; }
        S.dirty = false; loadFrame();
      });
    });
    Array.prototype.forEach.call(document.querySelectorAll("#edDevice button"), function (b) {
      b.addEventListener("click", function () {
        Array.prototype.forEach.call(document.querySelectorAll("#edDevice button"), function (x) { x.classList.toggle("on", x === b); });
        S.device = b.getAttribute("data-device");
        $("edFrameWrap").classList.toggle("mobile", S.device === "mobile");
        if (S.device === "mobile") { deselect(); hover(null); hint("Phone preview — editing is switched off here. Phones keep their normal layout; only images, text, colors and visibility edits show."); }
        else hint("");
        refreshPanel();
      });
    });
    var optBtn = $("edOptBtn"), opt = $("edOpt");
    function toggleOpt(show) { opt.hidden = !show; optBtn.setAttribute("aria-expanded", show ? "true" : "false"); }
    optBtn.addEventListener("click", function (e) { e.stopPropagation(); toggleOpt(opt.hidden); });
    document.addEventListener("mousedown", function (e) { if (!opt.hidden && !opt.contains(e.target) && !optBtn.contains(e.target)) toggleOpt(false); });
    frame.addEventListener("load", function () { toggleOpt(false); });
    Array.prototype.forEach.call($("edScopeDefault").children, function (b) {
      b.addEventListener("click", function () {
        S.defaultScope = b.getAttribute("data-scope");
        Array.prototype.forEach.call($("edScopeDefault").children, function (x) { x.classList.toggle("on", x === b); });
      });
    });
    $("edExit").addEventListener("click", function (e) { if (!confirmDiscard()) e.preventDefault(); });
    document.addEventListener("keydown", function (e) { onKey(e, false); }, true);
    window.addEventListener("beforeunload", function (e) { if (S.dirty) { e.preventDefault(); e.returnValue = ""; } });
    window.addEventListener("pagehide", function () { if (navigator.sendBeacon) navigator.sendBeacon(CFG.exitUrl); });
  }

  /* ------------------------------------------------------------ boot */
  frame.addEventListener("load", onFrameLoad);
  bindTop(); bindPanel(); bindPicker();
  var first = $("edStudent");
  if (!first.disabled) {
    post(CFG.asUrl, { user_id: first.value }).then(loadFrame, loadFrame);
  } else {
    loadFrame();
  }
})();
