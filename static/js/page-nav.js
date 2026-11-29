/* ---------- In-app page navigation ----------
 * Python Quest is a normal server-rendered (Flask) site: every link
 * click used to be a full browser page reload. That's exactly why the
 * background music (bg-music.js) had a little gap on every page
 * switch — the whole document, audio element included, was destroyed
 * and rebuilt from scratch each time.
 *
 * This script intercepts normal same-site link clicks, fetches the
 * destination page in the background, and swaps its <body> in without
 * a real navigation. Because the actual <audio id="bgm-player">
 * element from the previous page is carried over on purpose (see
 * extractPersistent/restorePersistent below), it's never disconnected
 * from the document, so the browser never pauses or restarts it — the
 * music keeps playing straight through the page switch, with zero
 * gap, as long as the destination page wants the same track.
 *
 * Every other script on the site (main.js, dialogue.js, boss_fight.js,
 * daily_quiz.js, and the inline <script> blocks in a few templates)
 * keeps working unmodified: after the swap, this file re-creates and
 * re-runs every <script> found in the new page content, in order, so
 * they execute exactly as if the page had just loaded normally.
 * ------------------------------------------------ */
(function () {
  "use strict";

  // This controller's own <script> tag is part of every page's body, so
  // it gets swept up and re-run by its own runScripts() on every single
  // navigation (needed for all the OTHER scripts on a page). Without
  // this guard, each re-run would register another set of click/
  // popstate listeners on `document`/`window` — which never get
  // destroyed by a page swap — stacking up duplicates that each redo
  // the same navigation. One-time setup only.
  if (window.__pqPageNavInitialized) return;
  window.__pqPageNavInitialized = true;

  // Elements that must physically survive a page swap untouched.
  // Currently just the background-music player.
  const PERSISTENT_IDS = ["bgm-player"];

  function shouldIntercept(link) {
    if (!link || !link.getAttribute) return false;
    const href = link.getAttribute("href");
    if (!href) return false;
    if (link.hasAttribute("data-no-ajax")) return false;
    if (link.hasAttribute("download")) return false;
    if (link.target && link.target !== "" && link.target !== "_self") return false;

    let url;
    try {
      url = new URL(href, window.location.href);
    } catch (e) {
      return false;
    }

    if (url.origin !== window.location.origin) return false;
    if (url.protocol !== "http:" && url.protocol !== "https:") return false;

    // Plain in-page anchors (e.g. "#top" on the current page) keep
    // their native, instant behavior.
    if (
      url.pathname === window.location.pathname &&
      url.search === window.location.search &&
      url.hash
    ) {
      return false;
    }

    return true;
  }

  function extractPersistent() {
    const found = {};
    PERSISTENT_IDS.forEach(function (id) {
      const el = document.getElementById(id);
      if (el) {
        // Re-parent to <html> rather than detaching it: a playing
        // <audio>/<video> element only pauses once it's fully removed
        // from the document, so keeping it attached somewhere (even
        // outside <body> for an instant) means playback never stops.
        document.documentElement.appendChild(el);
        found[id] = el;
      }
    });
    return found;
  }

  function restorePersistent(found) {
    Object.keys(found).forEach(function (id) {
      const el = found[id];
      const dupe = document.getElementById(id);
      if (dupe && dupe !== el) dupe.remove();
      document.body.appendChild(el);
    });
  }

  // Pages can ship their own inline <style> block in <head> (the Profile page
  // does). Only <link rel="stylesheet"> tags used to be carried over, so a page
  // reached by in-app navigation lost that CSS and its layout fell apart (huge
  // portraits, no grid...) until a hard refresh. Page-owned <style> tags are
  // marked here so they can be swapped out cleanly on every navigation.
  const PAGE_STYLE_ATTR = "data-pq-page-style";
  Array.prototype.forEach.call(document.head.querySelectorAll("style"), function (st) {
    st.setAttribute(PAGE_STYLE_ATTR, "");
  });

  function syncHeadAssets(newHead) {
    const current = document.head;

    Array.prototype.forEach.call(
      current.querySelectorAll("style[" + PAGE_STYLE_ATTR + "]"),
      function (st) { st.remove(); }
    );
    Array.prototype.forEach.call(newHead.querySelectorAll("style"), function (st) {
      const clone = document.createElement("style");
      clone.setAttribute(PAGE_STYLE_ATTR, "");
      clone.textContent = st.textContent;
      current.appendChild(clone);
    });

    const currentHrefs = new Set(
      Array.prototype.map.call(
        current.querySelectorAll('link[rel="stylesheet"]'),
        function (l) { return l.href; }
      )
    );
    Array.prototype.forEach.call(
      newHead.querySelectorAll('link[rel="stylesheet"]'),
      function (link) {
        if (!currentHrefs.has(link.href)) {
          const clone = document.createElement("link");
          clone.rel = "stylesheet";
          clone.href = link.href;
          current.appendChild(clone);
        }
      }
    );
    const newTitle = newHead.querySelector("title");
    if (newTitle) document.title = newTitle.textContent;

    const newHtml = newHead.parentElement;
    if (newHtml && newHtml.hasAttribute("data-theme")) {
      document.documentElement.setAttribute("data-theme", newHtml.getAttribute("data-theme"));
    }
  }

  function isRunnableScript(el) {
    // <script type="application/json"> etc. are data blocks: nothing to run,
    // and they never fire a load event, so they must not be waited on.
    const t = (el.getAttribute("type") || "").trim().toLowerCase();
    return t === "" || t === "text/javascript" || t === "application/javascript" || t === "module";
  }

  function runScripts(root) {
    // Assigning parsed HTML into the live document never executes the
    // <script> tags inside it (by design, per the HTML spec) — so every
    // script has to be swapped for a fresh, live one to actually run.
    //
    // They must also run ONE AT A TIME, IN ORDER, waiting for each external
    // file to finish loading before the next script starts. Scripts created
    // from JS load asynchronously, but an inline <script> executes the moment
    // it is inserted — so without waiting, a page's inline code (the dialogue
    // cutscenes, the shop vendor, the Mike Q&A...) ran BEFORE dialogue.js had
    // loaded and died with "DialogueSystem is not defined". That is why every
    // dialogue vanished whenever a page was reached by in-app navigation.
    const scripts = Array.prototype.slice.call(root.querySelectorAll("script"));
    return scripts.reduce(function (chain, old) {
      return chain.then(function () {
        return new Promise(function (resolve) {
          if (!old.parentNode) { resolve(); return; } // page was swapped again meanwhile
          const fresh = document.createElement("script");
          Array.prototype.forEach.call(old.attributes, function (attr) {
            fresh.setAttribute(attr.name, attr.value);
          });
          fresh.textContent = old.textContent;

          const waitForLoad = old.hasAttribute("src") && isRunnableScript(old);
          if (waitForLoad) {
            const done = function () { clearTimeout(timer); resolve(); };
            const timer = setTimeout(resolve, 8000); // never let a stuck file freeze navigation
            fresh.onload = done;
            fresh.onerror = done;
          }
          try {
            old.replaceWith(fresh);
          } catch (e) {
            resolve();
            return;
          }
          if (!waitForLoad) resolve();
        });
      });
    }, Promise.resolve());
  }

  function setBarActive(active) {
    let bar = document.getElementById("pq-nav-bar");
    if (!bar) {
      bar = document.createElement("div");
      bar.id = "pq-nav-bar";
      bar.style.cssText =
        "position:fixed;top:0;left:0;height:3px;width:0;z-index:99999;" +
        "background:linear-gradient(90deg,#f5c542,#e0733c);" +
        "transition:width .3s ease,opacity .3s ease;opacity:0;pointer-events:none;";
      document.documentElement.appendChild(bar);
    }
    if (active) {
      bar.style.transition = "none";
      bar.style.width = "0";
      bar.style.opacity = "1";
      // Force reflow so the next transition actually animates from 0.
      void bar.offsetWidth;
      bar.style.transition = "width 2.5s cubic-bezier(0.1,0.6,0.2,1),opacity .3s ease";
      bar.style.width = "80%";
    } else {
      bar.style.transition = "width .2s ease";
      bar.style.width = "100%";
      setTimeout(function () {
        bar.style.opacity = "0";
      }, 150);
    }
  }

  let navToken = 0;

  function navigate(url, push) {
    const token = ++navToken;
    setBarActive(true);

    fetch(url, { credentials: "same-origin" })
      .then(function (res) {
        if (!res.ok) throw new Error("navigation fetch failed: " + res.status);
        const ctype = res.headers.get("content-type") || "";
        if (ctype.indexOf("text/html") === -1) throw new Error("non-html response");
        return res.text().then(function (html) {
          return { html: html, finalUrl: res.url };
        });
      })
      .then(function (result) {
        if (token !== navToken) return; // a newer navigation started meanwhile
        const newDoc = new DOMParser().parseFromString(result.html, "text/html");

        // Give the page that's about to be removed a chance to clean up
        // anything it owns that wouldn't otherwise die with its DOM —
        // a setInterval, a document/window-level listener, etc. (e.g.
        // the daily-quiz countdown timer). Scripts listen for this via
        // `document.addEventListener("pq:pageleave", fn, { once: true })`.
        document.dispatchEvent(new CustomEvent("pq:pageleave"));

        const persisted = extractPersistent();
        document.body.replaceWith(newDoc.body);
        syncHeadAssets(newDoc.head);
        restorePersistent(persisted);
        return runScripts(document.body).then(function () {
          if (token !== navToken) return; // a newer navigation took over
          if (push) history.pushState({ pqNav: true }, "", result.finalUrl);
          window.scrollTo(0, 0);
          setBarActive(false);
        });
      })
      .catch(function () {
        // Anything unexpected (network hiccup, a redirect to a
        // non-HTML response, etc.) — fall back to a real navigation so
        // the click never just silently does nothing.
        window.location.href = url;
      });
  }

  document.addEventListener("click", function (e) {
    if (e.defaultPrevented || e.button !== 0) return;
    if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    const link = e.target.closest ? e.target.closest("a") : null;
    if (!shouldIntercept(link)) return;
    e.preventDefault();
    navigate(link.href, true);
  });

  window.addEventListener("popstate", function () {
    navigate(window.location.href, false);
  });
})();
