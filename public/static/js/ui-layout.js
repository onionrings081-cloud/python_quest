/* UI Editor runtime.
 * Turns the admin's saved edits (see services/ui_layout_service.py) into CSS and
 * applies image/text swaps. Used on every student-facing page, and by the admin
 * UI Editor (static/js/ui-editor.js) to show edits live while they are made.
 *
 * Data shape: { pageKey, global: {selector: props}, page: {selector: props} }
 * props: dx dy (move px) · w h (size px) · rot (deg) · op (opacity 0-1) · z (layer)
 *        pos (needs position:relative for z) · ib (inline-block) · hid (hidden)
 *        bg (image url) · bgs (size) · bgc (colour) · src (img url)
 *        text · fs (font px) · col (text colour)
 * Move/resize/rotate only apply on screens wider than 900px, so phones keep the
 * original responsive layout; everything else applies everywhere.
 */
(function () {
  "use strict";
  if (window.pqUiApply) return;

  var STYLE_ID = "pq-ui-style";
  var observer = null;
  var timer = null;
  var current = { map: {}, edit: false };

  function px(v) { return (Math.round(v * 100) / 100) + "px"; }
  function has(v) { return typeof v === "number" && isFinite(v); }

  function rulesFor(p, edit) {
    var layout = [], style = [];
    if (has(p.dx) || has(p.dy)) layout.push("translate:" + px(p.dx || 0) + " " + px(p.dy || 0) + " !important");
    if (has(p.rot) && p.rot !== 0) layout.push("rotate:" + p.rot + "deg !important");
    if (has(p.w) || has(p.h)) layout.push("box-sizing:border-box !important");
    if (has(p.w)) layout.push("width:" + px(p.w) + " !important", "max-width:none !important", "min-width:0 !important", "flex-shrink:0 !important");
    if (has(p.h)) layout.push("height:" + px(p.h) + " !important", "max-height:none !important", "min-height:0 !important");
    if (p.ib) layout.push("display:inline-block !important");

    if (has(p.op)) style.push("opacity:" + p.op + " !important");
    if (has(p.z)) {
      style.push("z-index:" + Math.round(p.z) + " !important");
      if (p.pos) style.push("position:relative !important");
    }
    if (p.bgc) style.push("background-color:" + p.bgc + " !important");
    if (p.bg) {
      style.push("background-image:url('" + p.bg + "') !important");
      style.push("background-size:" + (p.bgs || "cover") + " !important");
      style.push("background-position:center center !important", "background-repeat:no-repeat !important");
    } else if (p.bgs) {
      style.push("background-size:" + p.bgs + " !important");
    }
    if (has(p.fs)) style.push("font-size:" + px(p.fs) + " !important");
    if (p.col) style.push("color:" + p.col + " !important");
    if (p.hid) {
      // The editor keeps hidden things visible-but-faded so they can still be selected and un-hidden.
      if (edit) style.push("opacity:.3 !important", "outline:1px dashed #f5a524 !important");
      else style.push("display:none !important");
    }
    return { layout: layout, style: style };
  }

  function buildCss(map, edit) {
    var layout = "", style = "";
    Object.keys(map).forEach(function (sel) {
      var r = rulesFor(map[sel] || {}, edit);
      if (r.layout.length) layout += sel + "{" + r.layout.join(";") + "}\n";
      if (r.style.length) style += sel + "{" + r.style.join(";") + "}\n";
    });
    return style + (layout ? "@media (min-width:901px){\n" + layout + "}\n" : "");
  }

  // Puts back the original image/text of anything that is no longer overridden
  // (e.g. after "Reset element" or undo in the editor), so a removed edit really disappears.
  function restoreUnwanted(map) {
    var wantSrc = [], wantText = [];
    Object.keys(map).forEach(function (sel) {
      var p = map[sel] || {}, els;
      try { els = document.querySelectorAll(sel); } catch (e) { return; }
      Array.prototype.forEach.call(els, function (el) {
        if (p.src) wantSrc.push(el);
        if (typeof p.text === "string") wantText.push(el);
      });
    });
    Array.prototype.forEach.call(document.querySelectorAll("[data-pq-src0]"), function (el) {
      if (wantSrc.indexOf(el) === -1) {
        el.setAttribute("src", el.getAttribute("data-pq-src0"));
        el.removeAttribute("data-pq-src0");
      }
    });
    Array.prototype.forEach.call(document.querySelectorAll("[data-pq-text0]"), function (el) {
      if (wantText.indexOf(el) === -1) {
        el.textContent = el.getAttribute("data-pq-text0");
        el.removeAttribute("data-pq-text0");
      }
    });
  }

  function applyDom(map) {
    if (window.__pqUiPaused) return;
    Object.keys(map).forEach(function (sel) {
      var p = map[sel] || {}, els;
      try { els = document.querySelectorAll(sel); } catch (e) { return; }
      Array.prototype.forEach.call(els, function (el) {
        if (el.tagName === "IMG") {
          if (p.src) {
            if (el.getAttribute("data-pq-src0") === null) el.setAttribute("data-pq-src0", el.getAttribute("src") || "");
            if (el.getAttribute("src") !== p.src) { el.setAttribute("src", p.src); el.removeAttribute("srcset"); }
          }
        }
        if (typeof p.text === "string") {
          if (el.getAttribute("data-pq-text0") === null) el.setAttribute("data-pq-text0", el.textContent);
          if (el.textContent !== p.text) el.textContent = p.text;
        }
      });
    });
  }

  function schedule() {
    clearTimeout(timer);
    timer = setTimeout(function () { applyDom(current.map); }, 60);
  }

  function ensureObserver() {
    if (observer || !window.MutationObserver) return;
    observer = new MutationObserver(schedule);
    observer.observe(document.documentElement, { childList: true, subtree: true });
  }

  function merge(data) {
    var m = {}, g = (data && data.global) || {}, pg = (data && data.page) || {};
    Object.keys(g).forEach(function (k) { m[k] = g[k]; });
    Object.keys(pg).forEach(function (k) { m[k] = pg[k]; });
    return m;
  }

  window.pqUiApply = function (data, opts) {
    var edit = !!(opts && opts.edit);
    var map = merge(data);
    current = { map: map, edit: edit };

    var st = document.getElementById(STYLE_ID);
    if (!st) {
      st = document.createElement("style");
      st.id = STYLE_ID;
      (document.head || document.documentElement).appendChild(st);
    }
    var css = buildCss(map, edit);
    if (st.textContent !== css) st.textContent = css;

    if (document.body) { restoreUnwanted(map); applyDom(map); }
    else document.addEventListener("DOMContentLoaded", function () { applyDom(current.map); }, { once: true });
    ensureObserver();
  };
})();
