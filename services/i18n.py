"""Language switch (English / Tagalog / Chinese).

The student's choice is stored on their account (User.language) and read on
every request through get_lang(). Pages use the t() helper in templates,
game dialogue uses services/mission_dialogue.build(world, number, lang).
Anything that has no translation yet falls back to English, so a missing
string never breaks a page.
"""
from flask import request
from flask_login import current_user

LANGUAGES = {
    "en": "English",
    "tl": "Tagalog",
    "zh": "中文 (Chinese)",
}
DEFAULT_LANG = "en"

# UI strings used by templates:  {{ t('settings.title') }}
STRINGS = {
    "settings.title": {"en": "Settings", "tl": "Mga Setting", "zh": "设置"},
    "settings.theme": {"en": "Theme", "tl": "Tema", "zh": "主题"},
    "settings.theme_help": {
        "en": "Use the toggle in the sidebar to switch between dark and light mode. Your preference is saved to your account.",
        "tl": "Gamitin ang toggle sa sidebar para magpalit sa pagitan ng dark at light mode. Nase-save sa account mo ang pinili mo.",
        "zh": "使用侧边栏中的开关在深色和浅色模式之间切换。你的偏好会保存到你的账号。",
    },
    "settings.sound": {"en": "Sound", "tl": "Tunog", "zh": "声音"},
    "settings.sound_enable": {"en": "Enable game sounds", "tl": "I-enable ang mga tunog ng laro", "zh": "开启游戏音效"},
    "settings.language": {"en": "Language", "tl": "Wika", "zh": "语言"},
    "settings.language_help": {
        "en": "Choose the language for missions, boss fights and dialogue.",
        "tl": "Piliin ang wika para sa mga mission, boss fight, at dialogue.",
        "zh": "选择任务、Boss 战和对话所使用的语言。",
    },
    "settings.save": {"en": "Save Settings", "tl": "I-save ang mga Setting", "zh": "保存设置"},
    "settings.saved": {"en": "Settings updated.", "tl": "Na-update na ang mga setting.", "zh": "设置已更新。"},
}


def get_lang():
    """Language code for the current request."""
    code = None
    if current_user.is_authenticated:
        code = getattr(current_user, "language", None)
    if not code:
        code = request.cookies.get("lang")
    return code if code in LANGUAGES else DEFAULT_LANG


def t(key, lang=None):
    entry = STRINGS.get(key)
    if not entry:
        return key
    lang = lang or get_lang()
    return entry.get(lang) or entry[DEFAULT_LANG]


# ---------------------------------------------------------------------------
# Content translation (missions, quizzes, boss fights, UI text)
#
# Translations live in translations/<lang>_*.py, each defining T = {english: translated}.
# Lookup is by the exact English text, so anything without a translation is
# simply shown in English. Nothing is ever written back to the database.
# ---------------------------------------------------------------------------
import importlib
import json
import os
import pkgutil
import re

_CACHE = {}


def _table(lang):
    if lang not in _CACHE:
        merged, patterns = {}, []
        try:
            pkg = importlib.import_module("translations")
            for m in pkgutil.iter_modules(pkg.__path__):
                if m.name.startswith(lang + "_"):
                    mod = importlib.import_module(f"translations.{m.name}")
                    merged.update(getattr(mod, "T", {}))
                    patterns.extend(getattr(mod, "PATTERNS", []))
        except ImportError:
            pass
        compiled = []
        for pat, repl in patterns:
            try:
                compiled.append((re.compile(pat), repl))
            except re.error:      # a bad pattern must never break a page
                continue
        _CACHE[lang] = (merged, compiled)
    return _CACHE[lang]


def tr(text, lang=None):
    """Translate one English string (exact match). Unknown text is returned unchanged."""
    if not isinstance(text, str) or not text.strip():
        return text
    lang = lang or get_lang()
    if lang == DEFAULT_LANG:
        return text
    table, patterns = _table(lang)
    hit = table.get(text)
    if hit is None:
        core = text.strip()
        hit = table.get(core)
        if hit is not None:
            lead = text[: len(text) - len(text.lstrip())]
            trail = text[len(text.rstrip()):]
            return lead + hit + trail
        for rx, repl in patterns:
            m = rx.fullmatch(core)
            if m:
                return repl.format(*[tr(g, lang) for g in m.groups()])
        return text
    return hit


def tr_deep(obj, lang=None):
    """tr() applied to every string inside dicts / lists / tuples."""
    lang = lang or get_lang()
    if lang == DEFAULT_LANG:
        return obj
    if isinstance(obj, str):
        return tr(obj, lang)
    if isinstance(obj, dict):
        return {k: tr_deep(v, lang) for k, v in obj.items()}
    if isinstance(obj, list):
        return [tr_deep(v, lang) for v in obj]
    if isinstance(obj, tuple):
        return tuple(tr_deep(v, lang) for v in obj)
    return obj


_FENCE = re.compile(r"(```.*?```)", re.S)


def split_markdown(md):
    """[(kind, text)] with kind 'code' (a fenced block, kept as is), 'text'
    (one prose paragraph) or 'sep' (the blank-line separator between them)."""
    out = []
    for part in _FENCE.split(md):
        if part.startswith("```") and part.endswith("```"):
            out.append(("code", part))
            continue
        for piece in re.split(r"(\n\s*\n)", part):
            if not piece:
                continue
            kind = "sep" if piece.strip() == "" and "\n" in piece else "text"
            if kind == "text" and piece.strip() == "":
                out.append(("sep", piece))
            else:
                out.append((kind, piece.strip("\n") if kind == "text" else piece))
    return out


def tr_markdown(md, lang=None):
    """Translate a Markdown reading paragraph by paragraph; code blocks stay as they are."""
    lang = lang or get_lang()
    if lang == DEFAULT_LANG or not md:
        return md
    return "".join(tr(text, lang) if kind == "text" else text for kind, text in split_markdown(md))


# --- translate rendered HTML (UI text) -------------------------------------
_SKIP = ("script", "style", "pre", "textarea", "code")
_TAG = re.compile(r"(<!--.*?-->|<[^>]+>)", re.S)
_ATTR = re.compile(r'(\s(?:placeholder|title|aria-label|alt)=")([^"]+)(")')


def translate_html(html, lang=None):
    lang = lang or get_lang()
    if lang == DEFAULT_LANG:
        return html
    out, skip = [], None
    for piece in _TAG.split(html):
        if piece.startswith("<!--"):
            out.append(piece)
        elif piece.startswith("<"):
            m = re.match(r"<(/?)([a-zA-Z0-9]+)", piece)
            if m:
                name = m.group(2).lower()
                if name in _SKIP:
                    if m.group(1) == "/" and skip == name:
                        skip = None
                    elif not m.group(1) and not piece.rstrip().endswith("/>"):
                        skip = skip or name
            out.append(_ATTR.sub(lambda a: a.group(1) + tr(a.group(2), lang) + a.group(3), piece))
        elif skip or not piece.strip():
            out.append(piece)
        else:
            out.append(tr(piece, lang))
    return "".join(out)


def client_table(lang=None):
    """Short UI strings for the browser, so text created by JavaScript is translated too."""
    lang = lang or get_lang()
    if lang == DEFAULT_LANG:
        return {}
    table, _ = _table(lang)
    return {k: v for k, v in table.items() if len(k) <= 220 and "\n" not in k}
