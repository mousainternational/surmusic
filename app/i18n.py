"""Site languages. The page is written in English and translated on its way out with a table of exact phrases
(app/data/ui_translations.txt) and, for country names, Unicode CLDR through Babel. A visitor picks a language with the
globe button in the header (a cookie remembers it); a first visit follows the browser's language. Search-engine bots
send no language and always get English. Long articles are not translated yet: they stay in English."""
import html as _html
import os
import re

from flask import redirect, request

LANGS = [  # code, name in its own language, right-to-left
    ("en", "English", False), ("ur", "اردو", True), ("hi", "हिन्दी", False), ("ar", "العربية", True),
    ("de", "Deutsch", False), ("it", "Italiano", False), ("es", "Español", False), ("tr", "Türkçe", False),
    ("fa", "فارسی", True), ("fr", "Français", False), ("id", "Bahasa Indonesia", False), ("bn", "বাংলা", False),
    ("ru", "Русский", False)]
CODES = [c for c, _, _ in LANGS]
COOKIE = "sm_lang"
_TABLE = None
_COUNTRIES = {}
_SKIP = ("/admin", "/api/", "/static/", "/media/", "/healthz", "/ping", "/robots", "/sitemap", "/embed", "/lang/", "/app/")


def _table():
    global _TABLE
    if _TABLE is None:
        _TABLE = {c: {} for c in CODES[1:]}
        path = os.path.join(os.path.dirname(__file__), "data", "ui_translations.txt")
        with open(path, encoding="utf-8") as f:
            for line in f:
                if line.startswith("#") or " || " not in line:
                    continue
                en, tr = line.rstrip("\n").split(" || ", 1)
                parts = tr.split(" | ")
                if len(parts) == len(CODES) - 1:
                    for code, text in zip(CODES[1:], parts):
                        _TABLE[code][en.strip()] = text.strip()
    return _TABLE


def _country_names(lang):
    if lang in _COUNTRIES:
        return _COUNTRIES[lang]
    names = {}
    try:
        from babel import Locale
        en, loc = Locale("en").territories, Locale(lang).territories
        for code, name in en.items():
            if len(code) == 2 and code in loc:
                names[name] = loc[code]
        names.update({"USA": loc.get("US"), "UK": loc.get("GB"), "UAE (Dubai)": loc.get("AE"), "Turkey": loc.get("TR")})
        names = {k: v for k, v in names.items() if v}
    except Exception:                                     # no Babel: country names stay English
        names = {}
    _COUNTRIES[lang] = names
    return names


def current():
    """The language of this request: the cookie, else the browser's first language, else English."""
    c = request.cookies.get(COOKIE)
    if c in CODES:
        return c
    first = (request.headers.get("Accept-Language", "").split(",")[0] or "").strip().lower()[:2]
    return first if first in CODES else "en"


_TEXT = re.compile(r">([^<>]+)<")
_ATTR = re.compile(r'\b(aria-label|title|placeholder|alt)="([^"]+)"')
_BLOCK = re.compile(r"(<script\b.*?</script>|<style\b.*?</style>)", re.S | re.I)


def translate(markup, lang):
    if lang == "en" or lang not in CODES:
        return markup
    tab, names = _table()[lang], _country_names(lang)

    def look(raw):
        plain = _html.unescape(" ".join(raw.split()))
        return tab.get(plain) or names.get(plain)

    def text(m):
        raw = m.group(1)
        new = look(raw)
        if not new:
            return m.group(0)
        lead = raw[: len(raw) - len(raw.lstrip())]
        trail = raw[len(raw.rstrip()):]
        return ">" + lead + _html.escape(new, quote=False) + trail + "<"

    def attr(m):
        new = look(m.group(2))
        return f'{m.group(1)}="{_html.escape(new, quote=True)}"' if new else m.group(0)

    out = []
    for part in _BLOCK.split(markup):
        if part[:7].lower() in ("<script", "<style>") or part[:6].lower() == "<style":
            out.append(part)
        else:
            out.append(_ATTR.sub(attr, _TEXT.sub(text, part)))
    html = "".join(out)
    rtl = next(r for c, _, r in LANGS if c == lang)
    return html.replace('<html lang="en">', f'<html lang="{lang}"{" dir=" + chr(34) + "rtl" + chr(34) if rtl else ""}>', 1)


def init(app):
    @app.route("/lang/<code>")
    def set_language(code):
        nxt = request.args.get("next", "/")
        if not nxt.startswith("/") or nxt.startswith("//") or "\\" in nxt:
            nxt = "/"
        resp = redirect(nxt if code in CODES else "/")
        if code in CODES:
            resp.set_cookie(COOKIE, code, max_age=365 * 24 * 3600, samesite="Lax", path="/")
        return resp

    @app.after_request
    def _translate(resp):
        if (resp.status_code != 200 or resp.mimetype != "text/html" or resp.direct_passthrough
                or request.path.startswith(_SKIP)):
            return resp
        resp.headers["Vary"] = "Cookie, Accept-Language"
        lang = current()
        if lang != "en":
            resp.set_data(translate(resp.get_data(as_text=True), lang))
        return resp

    @app.context_processor
    def _lang_menu():
        cur = current()
        return {"lang_list": [(c, n) for c, n, _ in LANGS], "lang_cur": cur,
                "lang_cur_name": next(n for c, n, _ in LANGS if c == cur)}
