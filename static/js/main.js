function initToasts() {
  // Auto-dismiss toasts after 5s
  document.querySelectorAll(".toast").forEach((el, i) => {
    setTimeout(() => {
      el.style.transition = "opacity .3s ease";
      el.style.opacity = "0";
      setTimeout(() => el.remove(), 300);
    }, 5000 + i * 300);
  });
}

// Pages here are swapped in by page-nav.js without a real reload, so
// DOMContentLoaded only ever fires once for the very first page. Run
// immediately whenever the document is already parsed (i.e. every
// in-app navigation after the first).
if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", initToasts, { once: true });
} else {
  initToasts();
}
