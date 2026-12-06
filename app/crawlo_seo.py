"""Crawlo SEO plugin for Python websites (Django, Flask, FastAPI or any WSGI app).

What it does: reads crawlo-seo.json (made by Crawlo) and, on each HTML page, sets ONLY
  - the <title>
  - the meta description
  - image alt text that is missing or empty
Nothing else in the page is touched. Delete crawlo-seo.json (or remove the plugin) and the site is exactly as before.

Flask / any WSGI app:
    from crawlo_seo import CrawloSEOMiddleware
    app.wsgi_app = CrawloSEOMiddleware(app.wsgi_app, "crawlo-seo.json")

Django: add "crawlo_seo.DjangoMiddleware" to MIDDLEWARE and set CRAWLO_SEO_FILE = BASE_DIR / "crawlo-seo.json" in settings.py.
Needs only the Python standard library.
"""
import html as _html
import json
import os
import re
from urllib.parse import urlsplit

__all__ = ["apply_seo", "load_seo", "CrawloSEOMiddleware", "DjangoMiddleware"]

_TITLE = re.compile(r"<title\b[^>]*>.*?</title\s*>", re.I | re.S)
_HEAD = re.compile(r"<head\b[^>]*>", re.I)
_META = re.compile(r"<meta\b[^>]*\bname\s*=\s*([\"']?)description\1[^>]*>", re.I | re.S)
_IMG = re.compile(r"<img\b[^>]*>", re.I | re.S)
_ATTR = r"(?:\s|^){}\s*=\s*(\"[^\"]*\"|'[^']*'|[^\s>]+)"


def _norm_path(p):
    p = urlsplit(p).path or "/"
    return p if p == "/" else p.rstrip("/")


def _attr(tag, name):
    m = re.search(_ATTR.format(name), tag, re.I)
    return m.group(1).strip("\"'") if m else None


def load_seo(path):
    """Read the Crawlo file. Returns {} if it is missing or broken, so the site keeps working."""
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        pages = data.get("pages") or {}
        return {_norm_path(k): v for k, v in pages.items() if isinstance(v, dict)}
    except Exception:
        return {}


def apply_seo(page_html, entry):
    """Return page_html with the SEO fields from `entry` applied. Pure function."""
    out = page_html
    title = (entry.get("title") or "").strip()
    desc = (entry.get("meta_description") or "").strip()
    if title:
        t = "<title>%s</title>" % _html.escape(title, quote=False)
        if _TITLE.search(out):
            out = _TITLE.sub(lambda m: t, out, count=1)
        elif _HEAD.search(out):
            out = _HEAD.sub(lambda m: m.group(0) + t, out, count=1)
    if desc:
        m = '<meta name="description" content="%s">' % _html.escape(desc, quote=True)
        if _META.search(out):
            out = _META.sub(lambda x: m, out, count=1)
        elif _HEAD.search(out):
            out = _HEAD.sub(lambda x: x.group(0) + m, out, count=1)
    imgs = dict(entry.get("images") or {})
    for k, v in list(imgs.items()):  # Crawlo stores full image links; pages often use relative ones
        imgs.setdefault(urlsplit(k).path, v)
    if imgs:
        def fix_img(mt):
            tag = mt.group(0)
            src = _attr(tag, "src") or _attr(tag, "data-src")
            alt = (imgs.get(src) or imgs.get(urlsplit(src).path)) if src else None
            if not alt:
                return tag
            cur = _attr(tag, "alt")
            if cur is not None and cur.strip():
                return tag  # never replace alt text that already exists
            q = _html.escape(alt, quote=True)
            if cur is None:
                return tag[:-1].rstrip("/").rstrip() + ' alt="%s"%s' % (q, "/>" if tag.endswith("/>") else ">")
            return re.sub(_ATTR.format("alt"), lambda x: ' alt="%s"' % q, tag, count=1, flags=re.I)
        out = _IMG.sub(fix_img, out)
    return out


class _Cache:
    def __init__(self, path):
        self.path, self.mtime, self.pages = path, None, {}

    def get(self):
        try:
            m = os.path.getmtime(self.path)
        except OSError:
            self.mtime, self.pages = None, {}
            return self.pages
        if m != self.mtime:
            self.mtime, self.pages = m, load_seo(self.path)
        return self.pages


class CrawloSEOMiddleware:
    """WSGI middleware (Flask, Django's wsgi.py, Bottle, Pyramid...)."""

    def __init__(self, app, seo_file="crawlo-seo.json"):
        self.app, self.cache = app, _Cache(seo_file)

    def __call__(self, environ, start_response):
        entry = self.cache.get().get(_norm_path(environ.get("PATH_INFO", "/")))
        if not entry or environ.get("REQUEST_METHOD", "GET") not in ("GET", "HEAD"):
            return self.app(environ, start_response)
        cap = {}

        def sr(status, headers, exc=None):
            cap["s"], cap["h"], cap["e"] = status, list(headers), exc
            return lambda data: None

        body = b"".join(self.app(environ, sr))
        h = cap["h"]
        hd = {k.lower(): v for k, v in h}
        ok = cap["s"].startswith("200") and "text/html" in hd.get("content-type", "") and "content-encoding" not in hd
        if ok:
            try:
                enc = re.search(r"charset=([\w-]+)", hd["content-type"], re.I)
                enc = enc.group(1) if enc else "utf-8"
                body = apply_seo(body.decode(enc), entry).encode(enc)
                h = [(k, str(len(body)) if k.lower() == "content-length" else v) for k, v in h]
            except Exception:
                pass  # on any problem, serve the page unchanged
        start_response(cap["s"], h, cap["e"])
        return [body]


class DjangoMiddleware:
    """Django middleware. Set CRAWLO_SEO_FILE in settings.py."""

    def __init__(self, get_response):
        from django.conf import settings
        self.get_response = get_response
        self.cache = _Cache(str(getattr(settings, "CRAWLO_SEO_FILE", "crawlo-seo.json")))

    def __call__(self, request):
        resp = self.get_response(request)
        entry = self.cache.get().get(_norm_path(request.path))
        if (entry and request.method in ("GET", "HEAD") and resp.status_code == 200
                and "text/html" in resp.get("Content-Type", "") and not resp.has_header("Content-Encoding")
                and not getattr(resp, "streaming", False)):
            try:
                resp.content = apply_seo(resp.content.decode(resp.charset or "utf-8"), entry).encode(resp.charset or "utf-8")
            except Exception:
                pass
        return resp
