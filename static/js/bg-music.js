/* ---------- Background Music Manager ----------
 * Put the two mp3 files here:
 *   static/audio/medieval-theme.mp3   -> plays on every normal page
 *   static/audio/boss-battle.mp3      -> plays on mission / boss-fight pages
 *
 * Which track plays is decided by the `data-bgm` attribute on <body>:
 *   <body data-bgm="medieval">  (default, used on regular pages)
 *   <body data-bgm="boss">      (used on boss fight pages)
 *
 * Navigation on this site doesn't reload the whole browser page — see
 * page-nav.js, which swaps in the new page's content and then re-runs
 * this script. Because of that, the <audio id="bgm-player"> element
 * this script creates is the SAME element across every page switch
 * (page-nav.js carries it over on purpose), so as long as the next
 * page wants the same track, playback just keeps going with zero
 * interruption. We only touch `.src` (which restarts playback) when
 * the element is brand new or the page actually asks for a different
 * track, e.g. walking into a boss fight.
 * ------------------------------------------------ */
(function () {
  const TRACKS = {
    medieval: "/static/audio/medieval-theme.mp3",
    boss: "/static/audio/boss-battle.mp3",
  };

  const MUTE_KEY = "pq_bgm_muted";
  const VOL_KEY = "pq_bgm_volume";

  function tryPlay(audio) {
    if (audio.muted) return;
    const p = audio.play();
    if (p && p.catch) {
      p.catch(function () {
        // Autoplay blocked by the browser until the user interacts once.
        const resume = function () {
          audio.play().catch(function () {});
        };
        document.addEventListener("click", resume, { once: true });
        document.addEventListener("keydown", resume, { once: true });
      });
    }
  }

  function loadTrack(audio, trackName) {
    const src = TRACKS[trackName];
    if (!src) return;
    const posKey = "pq_bgm_pos_" + trackName;

    audio.dataset.track = trackName;
    audio.src = src;

    const isMuted = localStorage.getItem(MUTE_KEY) === "1";
    const savedVol = parseFloat(localStorage.getItem(VOL_KEY));
    audio.volume = isNaN(savedVol) ? 0.45 : savedVol;
    audio.muted = isMuted;

    // Resume roughly where this track last left off (e.g. after a real
    // browser refresh, or coming back to it after a boss fight).
    const savedPos = parseFloat(sessionStorage.getItem(posKey));
    if (!isNaN(savedPos) && isFinite(savedPos)) {
      audio.addEventListener(
        "loadedmetadata",
        function () {
          if (savedPos < audio.duration) audio.currentTime = savedPos;
        },
        { once: true }
      );
    }

    tryPlay(audio);

    // Save playback position periodically and on real page unload. This
    // is set up only once per audio element (guarded below), not once
    // per page switch, so we never stack up duplicate timers/listeners.
    if (!audio._pqTracking) {
      audio._pqTracking = true;
      setInterval(function () {
        sessionStorage.setItem("pq_bgm_pos_" + audio.dataset.track, String(audio.currentTime));
      }, 2000);
      // `pagehide` (not `beforeunload`) so the browser can still use its
      // fast back/forward cache on a real navigation away from the app.
      window.addEventListener("pagehide", function () {
        sessionStorage.setItem("pq_bgm_pos_" + audio.dataset.track, String(audio.currentTime));
      });
    }
  }

  function wireToggleButton(audio) {
    // Reuses the button that used to be the dark/light toggle
    // (id="bgmToggleBtn" + span#bgmIcon) wherever the page already has
    // one; otherwise falls back to a small floating button (used on
    // pages with no nav bar, e.g. boss fight screens). This is looked
    // up fresh every time because the button itself is ordinary page
    // content that page-nav.js swaps out like everything else — only
    // the audio element is carried over.
    let btn = document.getElementById("bgmToggleBtn");
    let icon = document.getElementById("bgmIcon");
    let isFloating = false;

    if (!btn) {
      isFloating = true;
      btn = document.getElementById("bgm-toggle-btn");
      if (!btn) {
        btn = document.createElement("button");
        btn.id = "bgm-toggle-btn";
        btn.type = "button";
        btn.setAttribute("aria-label", "Toggle background music");
        document.body.appendChild(btn);
      }
    }

    function updateIcon() {
      const label = audio.muted ? "🔇" : "🔊";
      if (isFloating) {
        btn.textContent = label;
      } else if (icon) {
        icon.textContent = label;
      }
      btn.classList.toggle("bgm-muted", audio.muted);
      btn.setAttribute(
        "aria-label",
        audio.muted ? "Turn music on" : "Turn music off"
      );
    }
    updateIcon();
    btn.addEventListener("click", function () {
      audio.muted = !audio.muted;
      localStorage.setItem(MUTE_KEY, audio.muted ? "1" : "0");
      if (!audio.muted) tryPlay(audio);
      updateIcon();
    });
  }

  function init() {
    const trackName = document.body.dataset.bgm || "medieval";
    if (!TRACKS[trackName]) return;

    let audio = document.getElementById("bgm-player");
    let isNew = false;
    if (!audio) {
      isNew = true;
      audio = document.createElement("audio");
      audio.id = "bgm-player";
      audio.loop = true;
      audio.preload = "auto";
      document.body.appendChild(audio);
    }

    // Brand-new element, or the page wants a different track (e.g.
    // stepping into a boss fight) -> (re)load it. Same track as before
    // -> do nothing and let it keep playing without any gap.
    if (isNew || audio.dataset.track !== trackName) {
      loadTrack(audio, trackName);
    }

    wireToggleButton(audio);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init, { once: true });
  } else {
    // Already-parsed document: either a very fast real load, or this
    // script just got re-run by page-nav.js after an in-app navigation.
    init();
  }
})();
