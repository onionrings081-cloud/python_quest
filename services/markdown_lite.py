"""A tiny, dependency-free Markdown renderer.

Mission readings are written in Markdown (headings, bullets, fenced code
blocks, inline code). This converts that into safe HTML so lessons look like
a real tutorial page instead of one giant paragraph.

Only the subset we actually use is supported — no external packages needed.
"""
import html
import re

_FENCE = re.compile(r"^```([A-Za-z0-9_+-]*)\s*$")
_HEADING = re.compile(r"^(#{1,6})\s+(.*)$")
_BULLET = re.compile(r"^[-*+]\s+")


def _inline(text):
    """Handles inline `code`, **bold** and *italic* inside a line of text."""
    s = html.escape(text)
    s = re.sub(r"`([^`]+)`", r'<code class="inline-code">\1</code>', s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", s)
    return s


def render_markdown(text):
    if not text:
        return ""

    lines = text.replace("\r\n", "\n").split("\n")
    out = []
    i = 0
    in_list = False

    def close_list():
        nonlocal in_list
        if in_list:
            out.append("</ul>")
            in_list = False

    while i < len(lines):
        raw = lines[i]
        stripped = raw.strip()

        # ---- fenced code block ----
        fence = _FENCE.match(stripped)
        if fence:
            lang = fence.group(1) or "python"
            i += 1
            buf = []
            while i < len(lines) and not lines[i].strip().startswith("```"):
                buf.append(lines[i])
                i += 1
            i += 1  # skip the closing fence
            close_list()
            code = html.escape("\n".join(buf).strip("\n"))
            out.append(
                f'<pre class="code-editor lesson-code" data-lang="{html.escape(lang)}">'
                f"<code>{code}</code></pre>"
            )
            continue

        # ---- blank line ----
        if not stripped:
            close_list()
            i += 1
            continue

        # ---- heading ----
        heading = _HEADING.match(stripped)
        if heading:
            close_list()
            level = min(len(heading.group(1)) + 2, 6)
            out.append(f"<h{level}>{_inline(heading.group(2))}</h{level}>")
            i += 1
            continue

        # ---- bullet list ----
        if _BULLET.match(stripped):
            if not in_list:
                out.append("<ul class='lesson-list'>")
                in_list = True
            out.append(f"<li>{_inline(_BULLET.sub('', stripped))}</li>")
            i += 1
            continue

        # ---- paragraph (join consecutive plain lines) ----
        close_list()
        para = [stripped]
        i += 1
        while i < len(lines):
            nxt = lines[i].strip()
            if (not nxt or nxt.startswith("```")
                    or _BULLET.match(nxt) or _HEADING.match(nxt)):
                break
            para.append(nxt)
            i += 1
        out.append(f"<p>{_inline(' '.join(para))}</p>")

    close_list()
    return "".join(out)
