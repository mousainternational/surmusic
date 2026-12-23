"""Google Search Console for the owner (admin panel only).

* OAuth 2.0 authorization-code flow with PKCE; everything secret happens on the server.
* GOOGLE_CLIENT_SECRET comes from the environment only. It is never shown, logged or sent to the browser.
* The refresh token is stored encrypted (key derived from SECRET_KEY) in the settings table.
"""
import base64
import hashlib
import hmac
import json
import re
import secrets
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from urllib.parse import quote, urlencode, urlparse

from cryptography.fernet import Fernet, InvalidToken
from flask import Blueprint, current_app, flash, redirect, render_template, request, session, url_for

from .db import get_db
from .security import admin_required, audit

bp = Blueprint("gsc", __name__, url_prefix="/admin/search-console")
META = {"title": "Search Console | Sur Music", "noindex": True}
SCOPE = "https://www.googleapis.com/auth/webmasters.readonly"
AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
TOKEN_URL = "https://oauth2.googleapis.com/token"
API = "https://www.googleapis.com/webmasters/v3"
TOKEN_KEY = "gsc_token_enc"
SITE_KEY = "gsc_site"
DAYS = 28


class GscError(Exception):
    """A plain message that is safe to show. It never contains a token or the client secret."""


def client_id():
    return current_app.config.get("GOOGLE_CLIENT_ID", "").strip()


def client_secret():
    return current_app.config.get("GOOGLE_CLIENT_SECRET", "").strip()


def redirect_uri():
    return (current_app.config.get("GOOGLE_REDIRECT_URI", "").strip()
            or current_app.config["SITE_URL"].rstrip("/") + "/admin/search-console/callback")


# ---------------------------------------------------------------- storage

def _fernet():
    key = hashlib.sha256((current_app.config["SECRET_KEY"] + "|search-console").encode()).digest()
    return Fernet(base64.urlsafe_b64encode(key))


def _read(key):
    return get_db().scalar("SELECT value FROM settings WHERE key = ?", (key,)) or ""


def _write(key, value):
    db = get_db()
    db.execute("DELETE FROM settings WHERE key = ?", (key,))
    if value:
        db.execute("INSERT INTO settings (key, value) VALUES (?, ?)", (key, value))
    db.commit()


def refresh_token():
    sealed = _read(TOKEN_KEY)
    if not sealed:
        return ""
    try:
        return _fernet().decrypt(sealed.encode()).decode()
    except InvalidToken:
        return ""


# ---------------------------------------------------------------- Google

def _http(url, form=None, body=None, token=None):
    """Returns (status, parsed JSON). Bodies are never logged: they can hold tokens."""
    headers, data = {"Accept": "application/json"}, None
    if form is not None:
        data = urlencode(form).encode()
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    elif body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    if token:
        headers["Authorization"] = "Bearer " + token
    req = urllib.request.Request(url, data=data, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=20) as r:  # noqa: S310 (fixed https Google hosts)
            status, raw = r.status, r.read()
    except urllib.error.HTTPError as e:
        status, raw = e.code, e.read()
    except (urllib.error.URLError, TimeoutError, OSError):
        raise GscError("Google could not be reached. Try again in a minute.") from None
    try:
        return status, json.loads(raw or b"{}")
    except ValueError:
        return status, {}


def _access_token():
    token = refresh_token()
    if not token:
        raise GscError("Google is not connected.")
    status, data = _http(TOKEN_URL, form={"client_id": client_id(), "client_secret": client_secret(),
                                          "refresh_token": token, "grant_type": "refresh_token"})
    if status == 200 and data.get("access_token"):
        return data["access_token"]
    if data.get("error") == "invalid_grant":
        raise GscError("Google's permission has ended. Press Connect again.")
    if data.get("error") == "invalid_client":
        raise GscError("Google does not accept the client ID and secret. Check GOOGLE_CLIENT_SECRET on the server.")
    raise GscError(f"Google did not renew the permission (HTTP {status}).")


def _api(path, token, body=None):
    status, data = _http(API + path, token=token, body=body)
    if status == 200:
        return data
    text = json.dumps(data)
    if "SERVICE_DISABLED" in text or "accessNotConfigured" in text:
        raise GscError("The Google Search Console API is switched off. Enable it in Google Cloud, wait a few minutes and try again.")
    if status in (401, 403):
        raise GscError("This Google account has no permission for that property.")
    raise GscError(f"Google answered HTTP {status}.")


def list_sites(token):
    rows = _api("/sites", token).get("siteEntry", [])
    return [r["siteUrl"] for r in rows if r.get("siteUrl") and r.get("permissionLevel") != "siteUnverifiedUser"]


def pick_site(sites, wanted=""):
    """The saved property, else the one that belongs to this website. Never guesses another website."""
    if wanted in sites:
        return wanted
    host = (urlparse(current_app.config["SITE_URL"]).hostname or "").lower()
    bare = host[4:] if host.startswith("www.") else host
    for site in sites:
        if site.lower() == "sc-domain:" + bare:
            return site
    for site in sites:
        if (urlparse(site).hostname or "").lower() in (host, bare, "www." + bare):
            return site
    return ""


def report(token, site):
    end = datetime.now(timezone.utc).date() - timedelta(days=3)      # Google's numbers arrive 2-3 days late
    start = end - timedelta(days=DAYS - 1)
    path = f"/sites/{quote(site, safe='')}/searchAnalytics/query"

    def ask(dims, limit):
        body = {"startDate": start.isoformat(), "endDate": end.isoformat(), "rowLimit": limit}
        if dims:
            body["dimensions"] = dims
        return [{"key": (r.get("keys") or [""])[0], "clicks": int(r.get("clicks", 0)),
                 "impressions": int(r.get("impressions", 0)), "ctr": round(r.get("ctr", 0) * 100, 1),
                 "position": round(r.get("position", 0), 1)} for r in _api(path, token, body).get("rows", [])]
    total = ask(None, 1)
    return {"from": start.isoformat(), "to": end.isoformat(), "total": total[0] if total else None,
            "queries": ask(["query"], 20), "pages": ask(["page"], 20)}


# ---------------------------------------------------------------- pages

@bp.route("/")
@admin_required
def page():
    ctx = {"configured": bool(client_id() and client_secret()), "connected": bool(refresh_token()),
           "redirect_uri": redirect_uri(), "sites": [], "site": "", "data": None, "error": ""}
    if ctx["configured"] and ctx["connected"]:
        try:
            token = _access_token()
            ctx["sites"] = list_sites(token)
            ctx["site"] = pick_site(ctx["sites"], _read(SITE_KEY))
            if ctx["site"]:
                ctx["data"] = report(token, ctx["site"])
        except GscError as e:
            ctx["error"] = str(e)
    return render_template("admin/search_console.html", meta=META, **ctx)


@bp.route("/connect")
@admin_required
def connect():
    """A normal link, not a form: the site's CSP does not let a form end on another website."""
    if not (client_id() and client_secret()):
        flash("Set GOOGLE_CLIENT_SECRET on the server first.", "error")
        return redirect(url_for("gsc.page"))
    state, verifier = secrets.token_urlsafe(32), secrets.token_urlsafe(48)
    # kept on the server: Flask's session cookie is signed but readable
    _write("gsc_flow_enc", _fernet().encrypt(json.dumps({"v": verifier, "t": int(time.time())}).encode()).decode())
    session["gsc_state"] = state
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip("=")
    return redirect(AUTH_URL + "?" + urlencode({
        "client_id": client_id(), "redirect_uri": redirect_uri(), "response_type": "code", "scope": SCOPE,
        "access_type": "offline", "prompt": "consent", "state": state,
        "code_challenge": challenge, "code_challenge_method": "S256"}))


@bp.route("/callback")
@admin_required
def callback():
    back = redirect(url_for("gsc.page"))
    good, sent = session.pop("gsc_state", ""), request.args.get("state", "")
    sealed = _read("gsc_flow_enc")
    _write("gsc_flow_enc", "")
    try:
        flow = json.loads(_fernet().decrypt(sealed.encode())) if sealed else {}
    except (InvalidToken, ValueError):
        flow = {}
    if not good or not hmac.compare_digest(good.encode(), sent.encode()) or time.time() - flow.get("t", 0) > 900:
        flash("That Google link is old or not from this browser. Press Connect again.", "error")
        return back
    code = request.args.get("code", "")
    if request.args.get("error") or not code:
        flash("Google did not connect: the permission was not given.", "error")
        return back
    try:
        status, data = _http(TOKEN_URL, form={"code": code, "client_id": client_id(), "client_secret": client_secret(),
                                              "redirect_uri": redirect_uri(), "grant_type": "authorization_code",
                                              "code_verifier": flow["v"]})
    except GscError as e:
        flash(str(e), "error")
        return back
    if status != 200 or not data.get("refresh_token"):
        reason = re.sub(r"[^a-z_]", "", str(data.get("error", "")))[:40]
        flash(f"Google did not connect ({reason or 'HTTP ' + str(status)}). Check the client secret and the redirect address.", "error")
        return back
    if SCOPE not in str(data.get("scope", "")).split():
        flash("The Search Console box was not ticked on Google's page. Press Connect again and tick it.", "error")
        return back
    _write(TOKEN_KEY, _fernet().encrypt(data["refresh_token"].encode()).decode())
    audit("search_console_connect")
    flash("Google Search Console is connected.", "ok")
    return back


@bp.route("/site", methods=["POST"])
@admin_required
def choose():
    wanted = request.form.get("site", "")
    try:
        if wanted in list_sites(_access_token()):
            _write(SITE_KEY, wanted)
        else:
            flash("That property is not in your Google account.", "error")
    except GscError as e:
        flash(str(e), "error")
    return redirect(url_for("gsc.page"))


@bp.route("/disconnect", methods=["POST"])
@admin_required
def disconnect():
    # Only this website forgets the token. Revoking it at Google would also cut off the other sites on the same client.
    _write(TOKEN_KEY, "")
    _write(SITE_KEY, "")
    audit("search_console_disconnect")
    flash("Google Search Console is disconnected from this website.", "ok")
    return redirect(url_for("gsc.page"))
