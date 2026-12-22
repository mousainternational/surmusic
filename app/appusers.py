"""Who uses the Android app: phone model, country, store, plays and minutes, for the owner's admin page.

The app (from 2.5.7) sends a small message to /api/app/usage when it is opened, at most once a day, and after listening.
Google Play never tells anybody the names of the people who download an app, so each phone is known only by a random
number made by the app. The country comes from the connection; the IP address itself is not stored.
"""
import hashlib
import re
from datetime import datetime, timedelta, timezone

from flask import Blueprint, jsonify, render_template, request

from . import geo
from .db import get_db, utcnow
from .security import admin_required, client_ip, rate_limited

bp = Blueprint("appusers", __name__)

KEEP_DAYS = 400                    # a phone that has been silent this long is forgotten
PLAY_STORE = "com.android.vending"
STORES = {PLAY_STORE: "Google Play", "com.sec.android.app.samsungapps": "Samsung Galaxy Store",
          "com.huawei.appmarket": "Huawei AppGallery"}


def _text(value, limit):
    return " ".join(value.split())[:limit] if isinstance(value, str) else ""


def _count(value, top):
    return min(max(value, 0), top) if isinstance(value, int) and not isinstance(value, bool) else 0


def store_name(package):
    return STORES.get(package) or "APK file / other"


def _phone_name(maker, model):
    if maker and not model.lower().startswith(maker.lower()):
        model = f"{maker} {model}".strip()
    return (model[:1].upper() + model[1:])[:80] or "Android phone"


@bp.route("/api/app/usage", methods=["POST"])
def api_app_usage():
    data = request.get_json(silent=True)
    data = data if isinstance(data, dict) else {}
    install = data.get("id")
    if not (isinstance(install, str) and re.fullmatch(r"[A-Za-z0-9-]{16,80}", install)):
        return jsonify({"ok": False}), 400
    if rate_limited("appusage", 600, 3600):            # many phones share one address on mobile networks
        return jsonify({"ok": False}), 429
    db, now, stamp = get_db(), datetime.now(timezone.utc), utcnow()
    key = hashlib.sha256(install.encode()).hexdigest()
    country = geo.lookup(client_ip())["country"]
    if not country:
        region = _text(data.get("region"), 2).upper()
        country = region if re.fullmatch(r"[A-Z]{2}", region) else ""
    phone = _phone_name(_text(data.get("maker"), 40), _text(data.get("model"), 60))
    if data.get("tv") is True:
        phone += " (TV)"
    values = [phone, _text(data.get("os"), 20), _text(data.get("app"), 20), _text(data.get("store"), 80), country,
              _count(data.get("plays"), 10_000_000), _count(data.get("minutes"), 100_000_000), stamp]
    row = db.one("SELECT last_seen FROM app_phones WHERE install_hash = ?", (key,))
    if row is None:
        first = stamp                                  # the phone knows when the app was installed (older installs too)
        installed = data.get("installed")
        if isinstance(installed, int) and 1_760_000_000 < installed < now.timestamp():
            first = datetime.fromtimestamp(installed, timezone.utc).replace(microsecond=0).isoformat()
        db.execute("DELETE FROM app_phones WHERE last_seen < ?",
                   ((now - timedelta(days=KEEP_DAYS)).replace(microsecond=0).isoformat(),))
        db.execute("INSERT INTO app_phones (phone, os, app_version, store, country, plays, minutes, last_seen, installed_at, "
                   "days_used, install_hash) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?) ON CONFLICT (install_hash) DO NOTHING",
                   (*values, first, key))
    else:
        new_day = 1 if row["last_seen"][:10] != stamp[:10] else 0
        db.execute("UPDATE app_phones SET phone = ?, os = ?, app_version = ?, store = ?, country = ?, plays = ?, minutes = ?, "
                   "last_seen = ?, days_used = days_used + ? WHERE install_hash = ?", (*values, new_day, key))
    db.commit()
    return jsonify({"ok": True})


@bp.route("/admin/app-users")
@admin_required
def admin_app_users():
    db = get_db()
    only_play = request.args.get("store") != "all"     # Google Play is what the owner asked for; "all" adds APK files
    where, args = ("WHERE store = ?", (PLAY_STORE,)) if only_play else ("WHERE store <> ?", ("-",))

    def since(days):
        return (datetime.now(timezone.utc) - timedelta(days=days)).replace(microsecond=0).isoformat()

    def number(extra="", more=()):
        return db.scalar(f"SELECT COUNT(*) FROM app_phones {where} {extra}", (*args, *more)) or 0

    def groups(column):
        return [dict(r) for r in db.all(f"SELECT {column} AS label, COUNT(*) AS visitors FROM app_phones {where} "
                                        f"GROUP BY {column} ORDER BY visitors DESC, label LIMIT 30", args)]

    totals = {"all": number(), "week": number("AND installed_at > ?", (since(7),)),
              "played": number("AND plays > 0"), "active": number("AND last_seen > ?", (since(7),))}
    countries = groups("country")
    for r in countries:
        r["flag"], r["label"] = geo.flag(r["label"]), geo.country_name(r["label"]) or "Unknown"
    rows = [dict(r) for r in db.all("SELECT phone, os, app_version, store, country, plays, minutes, days_used, installed_at, "
                                    f"last_seen FROM app_phones {where} ORDER BY installed_at DESC LIMIT 300", args)]
    for r in rows:
        r["flag"], r["country"] = geo.flag(r["country"]), geo.country_name(r["country"]) or "Unknown"
        r["store"] = store_name(r["store"])
    return render_template("admin/app_users.html", meta={"title": "App users | Sur Music", "noindex": True}, totals=totals,
                           countries=countries, phones=groups("phone"), rows=rows, only_play=only_play)
