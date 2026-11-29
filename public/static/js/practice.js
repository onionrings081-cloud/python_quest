(function () {
  const $ = (id) => document.getElementById(id);
  const codeEl = $("code");
  const term = $("term");
  const btnRun = $("btnRun");
  const btnClear = $("btnClear");

  const STARTER = codeEl.dataset.starter || "";

  /* ---------- syntax highlight + gutter ---------- */
  const esc = (s) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  const TOKEN = /(#.*$)|('(?:[^'\\\n]|\\.)*'?|"(?:[^"\\\n]|\\.)*"?)|\b(True|False|None)\b|\b(print|type|isinstance|int|float|str|bool|len|range|input)\b(?=\s*\()|\b(\d+\.?\d*)\b/gm;

  function highlight(text) {
    let out = "", last = 0, mt;
    TOKEN.lastIndex = 0;
    while ((mt = TOKEN.exec(text)) !== null) {
      out += esc(text.slice(last, mt.index));
      const cls = mt[1] ? "c" : mt[2] ? "s" : mt[3] ? "k" : mt[4] ? "f" : "n";
      out += `<span class="${cls}">${esc(mt[0])}</span>`;
      last = mt.index + mt[0].length;
      if (mt[0].length === 0) TOKEN.lastIndex++;
    }
    return out + esc(text.slice(last));
  }

  function refreshEditor() {
    const text = codeEl.value;
    $("hl").innerHTML = highlight(text) + "\n ";
    const lines = text.split("\n").length;
    let nums = "";
    for (let i = 1; i <= lines; i++) nums += i + (i < lines ? "\n" : "");
    $("gutter").textContent = nums;
    syncScroll();
  }
  function syncScroll() {
    $("hl").scrollTop = codeEl.scrollTop;
    $("hl").scrollLeft = codeEl.scrollLeft;
    $("gutter").scrollTop = codeEl.scrollTop;
  }

  codeEl.addEventListener("input", refreshEditor);
  codeEl.addEventListener("scroll", syncScroll);
  codeEl.addEventListener("keydown", (e) => {
    if (e.key === "Tab") {
      e.preventDefault();
      const s = codeEl.selectionStart, en = codeEl.selectionEnd;
      codeEl.value = codeEl.value.slice(0, s) + "    " + codeEl.value.slice(en);
      codeEl.selectionStart = codeEl.selectionEnd = s + 4;
      refreshEditor();
    } else if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) {
      e.preventDefault();
      run();
    }
  });

  /* ---------- terminal: appended as inline text, not one div per call,
     so an input() prompt and the field the student types into can sit
     on the same visual line like a real terminal ---------- */
  function termClear() { term.innerHTML = ""; }
  function appendText(text, cls) {
    if (!text) return;
    const span = document.createElement("span");
    if (cls) span.className = cls;
    span.textContent = text;
    term.appendChild(span);
    term.scrollTop = term.scrollHeight;
  }
  function termIdle() {
    termClear();
    appendText("Waiting for your code...\n", "sys");
    appendText("Press RUN CODE (or Ctrl + Enter) to run it.", "sys");
  }

  /* ---------- run / interactive input ---------- */
  let busy = false;

  async function postForm(url, params) {
    const body = Object.keys(params)
      .map((k) => k + "=" + encodeURIComponent(params[k]))
      .join("&");
    const res = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
      body,
      credentials: "same-origin",
    });
    return res.json();
  }

  function handleProgramResponse(data) {
    busy = false;
    btnRun.disabled = false;

    if (!data.ok) {
      appendText((data.error || "Something went wrong.") + "\n", "err");
      return;
    }
    if (data.stdout) appendText(data.stdout, "out");
    if (data.stderr) {
      appendText(data.stderr, "err");
      if (data.stderr.includes("EOFError: EOF when reading a line")) {
        appendText(
          "\n💡 The program tried to read input but got cut off — press RUN CODE and answer each prompt as it appears.\n",
          "sys"
        );
      }
    }
    if (data.done) {
      appendText("\n[program finished]", "sys");
    } else {
      promptForInput();
    }
  }

  function promptForInput() {
    const inputEl = document.createElement("input");
    inputEl.type = "text";
    inputEl.className = "term-input";
    inputEl.autocomplete = "off";
    inputEl.spellcheck = false;
    term.appendChild(inputEl);
    term.scrollTop = term.scrollHeight;
    inputEl.focus();

    inputEl.addEventListener("keydown", async (e) => {
      if (e.key !== "Enter" || busy) return;
      e.preventDefault();
      const val = inputEl.value;
      inputEl.remove();
      appendText(val + "\n", "typed");
      busy = true;
      let data;
      try {
        data = await postForm(PRACTICE_INPUT_URL, { text: val });
      } catch (err) {
        appendText("Couldn't reach the server. Your run may have been lost — press RUN CODE to try again.\n", "err");
        busy = false;
        return;
      }
      handleProgramResponse(data);
    });
  }

  async function run() {
    if (busy) return;
    busy = true;
    btnRun.disabled = true;
    termClear();
    appendText("python practice.py\n", "cmd");
    appendText("Running...\n", "sys");

    let data;
    try {
      data = await postForm(PRACTICE_START_URL, { code: codeEl.value });
    } catch (e) {
      termClear();
      appendText("Couldn't reach the server. Check your connection and run again.\n", "err");
      busy = false;
      btnRun.disabled = false;
      return;
    }
    termClear();
    appendText("python practice.py\n", "cmd");
    handleProgramResponse(data);
  }

  btnRun.addEventListener("click", run);
  btnClear.addEventListener("click", () => {
    postForm(PRACTICE_STOP_URL, {}).catch(() => {});
    codeEl.value = STARTER;
    refreshEditor();
    termIdle();
    codeEl.focus();
  });

  window.addEventListener("beforeunload", () => {
    // best-effort: free the server-side process if the student navigates away mid-run
    try {
      navigator.sendBeacon(PRACTICE_STOP_URL, new Blob([], { type: "application/x-www-form-urlencoded" }));
    } catch (e) { /* ignore */ }
  });

  /* ---------- init ---------- */
  codeEl.value = STARTER;
  refreshEditor();
  termIdle();
})();
