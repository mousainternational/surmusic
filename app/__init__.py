"""Sur Music Radio & Podcasts — website (by Mousa International Software House)."""
import hashlib
import logging
import os
from datetime import datetime

import click
from flask import Flask, g, redirect, render_template, request, url_for
from werkzeug.exceptions import HTTPException
from werkzeug.middleware.proxy_fix import ProxyFix
from werkzeug.security import generate_password_hash

from . import db as dbmod
from .config import Config
from .security import csp_nonce, csrf_protect, csrf_token, current_user, security_headers
from .settings import ads_active, get_settings
from .util import human_size, render_markdown, valid_email

__version__ = "1.7.63"


# Scrapers and SEO-tool crawlers: they bring no visitors and load the small server. Search engines, AI-answer bots and
# social-share previews are NOT in this list.
BAD_BOTS = ("semrush", "ahrefs", "mj12bot", "dotbot", "blexbot", "dataforseo", "serpstatbot", "zoominfobot", "barkrowler",
            "megaindex", "seokicks", "screaming frog", "linkdex", "rogerbot", "siteauditbot", "imagesiftbot", "awariosmartbot",
            "turnitin")


# Pages with private addresses (sign-in, password reset and unsubscribe links carry tokens) are never sent to Google.
NO_GA_PATHS = ("/admin", "/account", "/login", "/signup", "/forgot", "/reset", "/verify", "/unsubscribe")


def _google_analytics_id():
    from flask import current_app
    from . import analytics
    if request.path.startswith(NO_GA_PATHS) or analytics.is_owner_device() or analytics.is_bot():
        return ""
    return current_app.config.get("GA_MEASUREMENT_ID", "")


def _crawlo_fix_key():
    """Search engines need this script too, so only private addresses are left out (their links carry tokens)."""
    from flask import current_app
    key = current_app.config.get("CRAWLO_FIX_KEY", "")
    return "" if request.path.startswith(NO_GA_PATHS) else key


def _no_ads_for_this_visitor():
    """Robots and the owner's own devices never get the AdSense code: nothing for a bot to click, no accidental own clicks."""
    from . import analytics
    if analytics.is_owner_device():
        return True
    # Google's own AdSense crawler must see the code, or the site can never be verified or reviewed
    if "mediapartners-google" in request.headers.get("User-Agent", "").lower():
        return False
    return analytics.is_bot()


def _block_bad_bots():
    if request.path == "/robots.txt":
        return None
    ua = request.headers.get("User-Agent", "").lower()
    if any(b in ua for b in BAD_BOTS):
        return ("Automated access is not allowed.", 403, {"Content-Type": "text/plain"})
    return None


def create_app(overrides=None):
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except ImportError:  # pragma: no cover
        pass

    app = Flask(__name__, static_folder="static", template_folder="templates")
    app.config.from_object(Config)
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", app.config["SECRET_KEY"])
    if overrides:
        app.config.update(overrides)
    if len(app.config["SECRET_KEY"] or "") < 32:
        raise RuntimeError("SECRET_KEY must be set to a random value of at least 32 characters (see .env.example).")

    if app.config["TRUSTED_PROXIES"] > 0:
        n = app.config["TRUSTED_PROXIES"]
        app.wsgi_app = ProxyFix(app.wsgi_app, x_for=n, x_proto=n, x_host=n)

    # Crawlo SEO file: when app/data/crawlo-seo.json exists (made by Crawlo, saved by the owner) each listed page gets its
    # new title, description and missing image text. No file, no change; deleting the file undoes everything.
    from .crawlo_seo import CrawloSEOMiddleware
    app.wsgi_app = CrawloSEOMiddleware(app.wsgi_app, os.environ.get("CRAWLO_SEO_FILE")
                                       or os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "crawlo-seo.json"))

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    dbmod.ensure_dirs(app)
    _database_or_fallback(app)
    dbmod.migrate(app.config["DATABASE_URL"])
    from . import persist as _persist
    app.config["STORAGE_PERSISTENT"] = _persist.storage_is_persistent(app.config["STORAGE_DIR"])
    if not app.config.get("TESTING"):
        # free hosting without a permanent disk: bring accounts, admin and settings back from the private copy
        app.config["DATA_RESTORE"] = _persist.restore_if_empty(app.config["DATABASE_URL"])
        app.config["STATS_RESTORE"] = _persist.restore_stats_if_empty(app.config["DATABASE_URL"])
    _bootstrap_admin(app)
    _reset_two_step(app)
    _migrate_app_devices(app)
    _apply_setting_changes(app)
    if not app.config["STORAGE_PERSISTENT"] and "GEOIP_AUTO" not in os.environ:
        # no permanent disk: the ~120 MB city database would be downloaded again after every restart or wake-up
        # (Render counts that as bandwidth, and it needs memory), so it stays off unless GEOIP_AUTO=1 is set
        app.config["GEOIP_AUTO"] = False
    from . import geo as _geo
    _geo.start_auto_update(app)
    app.config["APP_VERSION"] = __version__
    from . import indexnow as _indexnow
    _indexnow.start(app)
    from . import directory as _directory
    _directory.start(app)
    _persist.start(app)

    from .admin import bp as admin_bp
    from .auth import bp as auth_bp
    from .public import bp as public_bp
    app.register_blueprint(public_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    from .subscriptions import bp as subs_bp
    app.register_blueprint(subs_bp)
    from .appusers import bp as appusers_bp
    app.register_blueprint(appusers_bp)
    from .gsc import bp as gsc_bp
    app.register_blueprint(gsc_bp)

    app.teardown_appcontext(dbmod.close_db)
    app.before_request(_block_bad_bots)
    app.before_request(_to_main_address)
    app.before_request(_lowdb_touch)
    app.before_request(csrf_protect)
    from . import i18n
    i18n.init(app)

    @app.after_request
    def _headers(resp):
        if request.path == "/ping":
            return resp
        try:   # accounts/settings changed: save the backup copy within seconds (a restart can come any time)
            if resp.status_code < 400 and (request.method == "POST" or request.path.startswith("/verify/")) \
                    and not request.path.startswith("/api/"):
                from . import persist as _p
                _p.schedule_push(app)
        except Exception:  # pragma: no cover
            pass
        try:
            ads = ads_active()
        except Exception:  # database unavailable during an error page
            ads = False
        resp = security_headers(resp, ads_enabled=ads)
        if request.path.startswith("/static/"):
            # files linked with ?v=<hash> never change under that address: keep them for a year; fonts and images for 30 days
            resp.headers["Cache-Control"] = ("public, max-age=31536000, immutable" if request.args.get("v")
                                             else "public, max-age=2592000")
        return resp

    asset_hashes = {}

    def asset(filename):
        """Static URL with a hash of the file's contents, so browsers always load the newest version."""
        path = os.path.join(app.static_folder, filename)
        try:
            mtime = os.path.getmtime(path)
        except OSError:
            return url_for("static", filename=filename)
        cached = asset_hashes.get(filename)
        if not cached or cached[0] != mtime:
            with open(path, "rb") as fh:
                cached = (mtime, hashlib.sha256(fh.read()).hexdigest()[:12])
            asset_hashes[filename] = cached
        return url_for("static", filename=filename, v=cached[1])

    def _np_all_themes():
        """All 15 Now Playing themes are free for everyone; only removing the ads is paid."""
        return True
        u = current_user()
        if not u:
            return False
        if u["role"] == "admin":
            return True
        try:
            from .subscriptions import active_until
            return bool(active_until(dbmod.get_db(), u["id"]))
        except Exception:
            return False

    @app.context_processor
    def _globals():
        return {
            "S": get_settings(),
            "csrf_token": csrf_token,
            "csp_nonce": csp_nonce,
            "user": current_user(),
            "ads_on": ads_active() and not _no_ads_for_this_visitor(),
            "ga_id": _google_analytics_id(),
            "crawlo_fix_key": _crawlo_fix_key(),
            "now_year": datetime.now().year,
            "geoip_on": _geo_available(),
            "app_version": __version__,
            "asset": asset,
            "np_all": _np_all_themes(),
        }

    app.jinja_env.filters["markdown"] = render_markdown
    app.jinja_env.filters["filesize"] = human_size
    app.jinja_env.filters["date"] = lambda v: (v or "")[:10]

    @app.errorhandler(HTTPException)
    def _http_error(err):
        if request.path.startswith("/api/") or request.path == "/healthz":
            return {"error": err.name}, err.code
        title = "Page not found" if err.code == 404 else "Something went wrong"
        tpl = "errors/404.html" if err.code == 404 else "errors/error.html"
        return render_template(tpl, error=err, meta={"title": f"{title} | Sur Music", "noindex": True}), err.code

    @app.errorhandler(Exception)
    def _server_error(err):
        app.logger.exception("Unhandled error")
        if request.path.startswith("/api/"):
            return {"error": "Server error"}, 500
        return render_template("errors/error.html", error=None,
                               meta={"title": "Something went wrong | Sur Music", "noindex": True}), 500

    register_cli(app)
    try:
        from . import podcasts as _podcasts
        _podcasts.start_warming(app)
    except Exception:  # pragma: no cover - warming is only a speed-up
        pass
    try:
        from . import radio as _radio
        _radio.start_list_warming(app)
    except Exception:  # pragma: no cover - warming is only a speed-up
        pass
    try:
        from . import public as _public
        _public.start_people_check(app)
    except Exception:  # pragma: no cover - the check is only a speed-up
        pass
    return app


def _geo_available():
    from . import geo
    return geo.available()


def register_cli(app):
    @app.cli.command("import-geoip")
    @click.argument("csv_file", type=click.Path(exists=True, dir_okay=False))
    def import_geoip(csv_file):
        """Import the free DB-IP 'IP to City Lite' (or Country Lite) CSV for visitor locations."""
        from . import geo
        dest = app.config["GEOIP_DB"]
        os.makedirs(os.path.dirname(dest) or ".", exist_ok=True)
        click.echo(f"Importing {csv_file} → {dest} (this can take a few minutes)…")
        n = geo.import_csv(csv_file, dest, progress=lambda c: click.echo(f"  {c:,} ranges…"))
        click.echo(f"Done: {n:,} IP ranges. Visitor cities and countries will now appear in the admin panel.")

    @app.cli.command("create-admin")
    @click.option("--email", prompt=True)
    @click.password_option()
    def create_admin(email, password):
        """Create an administrator (or make an existing account admin and reset its password)."""
        from .db import Database, utcnow
        email = email.strip().lower()
        if not valid_email(email):
            raise click.ClickException("Please enter a valid email address.")
        if len(password) < 12:
            raise click.ClickException("Admin password must be at least 12 characters.")
        db = Database(app.config["DATABASE_URL"])
        try:
            h = generate_password_hash(password, method="scrypt")
            row = db.one("SELECT id FROM users WHERE email = ?", (email,))
            if row:
                db.execute("UPDATE users SET password_hash = ?, role = 'admin', is_active = 1, email_verified = 1, "
                           "session_version = session_version + 1, failed_attempts = 0, locked_until = NULL "
                           "WHERE id = ?", (h, row["id"]))
                db.execute("DELETE FROM user_2fa WHERE user_id = ?", (row["id"],))
                click.echo("Account updated to administrator; its sessions were signed out and 2-step sign-in "
                           "was switched off (turn it on again in My account).")
            else:
                db.insert("users", {"email": email, "password_hash": h, "display_name": "Admin", "role": "admin",
                                    "is_active": 1, "email_verified": 1, "created_at": utcnow()})
                click.echo("Administrator created.")
            db.commit()
        finally:
            db.close()


def _bootstrap_admin(app):
    """Free hosts (Render free) have no shell for `create-admin`, so the first admin can come from
    ADMIN_EMAIL + ADMIN_PASSWORD. A NEW account is created only if that email is not registered yet;
    an existing account is never changed. Remove both variables after the first sign-in."""
    email = (os.environ.get("ADMIN_EMAIL") or "").strip().lower()
    password = os.environ.get("ADMIN_PASSWORD") or ""
    if not email and not password:
        return
    if not valid_email(email) or len(password) < 12:
        app.logger.warning("ADMIN_EMAIL / ADMIN_PASSWORD ignored: need a valid email and a 12+ character password.")
        return
    from .db import Database, utcnow
    db = Database(app.config["DATABASE_URL"])
    try:
        if db.one("SELECT id FROM users WHERE email = ?", (email,)):
            return
        db.insert("users", {"email": email, "password_hash": generate_password_hash(password, method="scrypt"),
                            "display_name": "Admin", "role": "admin", "is_active": 1, "email_verified": 1,
                            "created_at": utcnow()})
        db.commit()
        app.logger.info("Administrator %s created from ADMIN_EMAIL. Remove ADMIN_PASSWORD from the host now.", email)
    except Exception:  # two workers starting together: the other one created it
        db.rollback()
    finally:
        db.close()


def _reset_two_step(app):
    """Emergency switch for an owner locked out of two-step sign-in (for example after SECRET_KEY changed, which
    makes the saved authenticator secret unreadable). Set RESET_2FA_EMAIL=<account email> on the host: when the
    site starts, that account's two-step sign-in is switched off and its sign-in lock is cleared. Only someone who
    can edit the host's settings can use it. Remove the variable afterwards."""
    email = (os.environ.get("RESET_2FA_EMAIL") or "").strip().lower()
    if not email:
        return
    from .db import Database
    db = Database(app.config["DATABASE_URL"])
    try:
        row = db.one("SELECT id FROM users WHERE email = ?", (email,))
        if not row:
            app.logger.warning("RESET_2FA_EMAIL ignored: no account with that email.")
            return
        db.execute("DELETE FROM user_2fa WHERE user_id = ?", (row["id"],))
        db.execute("UPDATE users SET failed_attempts = 0, locked_until = NULL WHERE id = ?", (row["id"],))
        db.commit()
        app.logger.warning("Two-step sign-in switched off for %s by RESET_2FA_EMAIL. Remove the variable now.", email)
    except Exception:
        db.rollback()
    finally:
        db.close()


def _migrate_app_devices(app):
    """v1.7.31: the phone model and Android version are kept next to the phone a subscription is tied to."""
    from .db import Database
    db = Database(app.config["DATABASE_URL"])
    try:
        for col in ("device", "os"):
            try:
                db.execute(f"ALTER TABLE app_devices ADD COLUMN {col} TEXT NOT NULL DEFAULT ''")
                db.commit()
            except Exception:      # already there
                db.rollback()
    finally:
        db.close()


def _apply_setting_changes(app):
    """One-time changes to saved settings when an update changes a default (each runs once per database)."""
    from .db import Database
    db = Database(app.config["DATABASE_URL"])
    try:
        # v1.2: listening is free for everyone; the owner can switch "sign in to listen" back on in Settings
        if not db.scalar("SELECT COUNT(*) FROM settings WHERE key = ?", ("_done_free_listening_v12",)):
            db.execute("DELETE FROM settings WHERE key = ?", ("play_requires_login",))
            db.execute("INSERT INTO settings (key, value) VALUES (?, ?)", ("_done_free_listening_v12", "1"))
            db.commit()
        # v1.6: the home page title/description name more kinds of radio (only if never changed by the owner)
        if not db.scalar("SELECT COUNT(*) FROM settings WHERE key = ?", ("_done_seo_text_v16",)):
            from .settings import DEFAULTS
            for key, old in (("seo_default_title", "Sur Music — Live Bollywood, Lollywood & Hollywood Radio"),
                             ("seo_default_description", "Listen free to live Bollywood, Lollywood (Pakistani) and "
                              "Hollywood radio. Hindi, Urdu, Punjabi and English music stations — by Mousa "
                              "International Software House.")):
                db.execute("UPDATE settings SET value = ? WHERE key = ? AND value = ?", (DEFAULTS[key], key, old))
            db.execute("INSERT INTO settings (key, value) VALUES (?, ?)", ("_done_seo_text_v16", "1"))
            db.commit()
        # v1.7.4: a shorter home title that fits in a Google result (only if the owner never changed it)
        if not db.scalar("SELECT COUNT(*) FROM settings WHERE key = ?", ("_done_seo_text_v17",)):
            from .settings import DEFAULTS
            db.execute("UPDATE settings SET value = ? WHERE key = ? AND value = ?",
                       (DEFAULTS["seo_default_title"], "seo_default_title",
                        "Sur Music — Live Radio: Naat, Quran, Qawwali, News, Bollywood & Pakistani FM"))
            db.execute("INSERT INTO settings (key, value) VALUES (?, ?)", ("_done_seo_text_v17", "1"))
            db.commit()
        # v1.7.6: home description names the big countries and music types (only if the owner never changed it)
        if not db.scalar("SELECT COUNT(*) FROM settings WHERE key = ?", ("_done_seo_text_v18",)):
            from .settings import DEFAULTS
            db.execute("UPDATE settings SET value = ? WHERE key = ? AND value = ?",
                       (DEFAULTS["seo_default_description"], "seo_default_description",
                        "Listen free to live radio from around the world: Naat, Quran, qawwali, ghazal, Urdu news, "
                        "Bollywood, Pakistani FM and English hits. No download, no sign-up."))
            db.execute("INSERT INTO settings (key, value) VALUES (?, ?)", ("_done_seo_text_v18", "1"))
            db.commit()
        # v1.7.11: the home sub-heading no longer lists qawwali (only if the owner never changed it)
        if not db.scalar("SELECT COUNT(*) FROM settings WHERE key = ?", ("_done_hero_v111",)):
            from .settings import DEFAULTS
            db.execute("UPDATE settings SET value = ? WHERE key = ? AND value = ?",
                       (DEFAULTS["hero_subtitle"], "hero_subtitle",
                        "Bollywood hits, Pakistani songs, ghazals, qawwali and Hollywood top 40 — thousands of live "
                        "stations. No download needed."))
            db.execute("INSERT INTO settings (key, value) VALUES (?, ?)", ("_done_hero_v111", "1"))
            db.commit()
        # brand: "Sur Music Radio" first in the home title so Google ties the name to the site
        if not db.scalar("SELECT COUNT(*) FROM settings WHERE key = ?", ("_done_brand_title_v1",)):
            from .settings import DEFAULTS as _D
            db.execute("UPDATE settings SET value = ? WHERE key = ? AND value = ?",
                       (_D["seo_default_title"], "seo_default_title", "Sur Music — Live Radio: Quran, Naat, News, Bollywood"))
            db.execute("UPDATE settings SET value = ? WHERE key = ? AND value LIKE ?",
                       (_D["seo_default_description"], "seo_default_description", "Sur Music: free live radio%"))
            db.execute("INSERT INTO settings (key, value) VALUES (?, ?)", ("_done_brand_title_v1", "1"))
            db.commit()
        # v1.7.31: the app is now sold directly (account login + payment you approve), not through Google Play
        if not db.scalar("SELECT COUNT(*) FROM settings WHERE key = ?", ("_done_privacy_app_v118",)):
            from .settings import DEFAULTS as _D
            import re as _re
            row = db.one("SELECT value FROM settings WHERE key = ?", ("privacy_md",))
            if row and "sold through Google Play" in row["value"]:
                new_par = _re.search(r"### Android app subscription\n\n(.+?)\n", _D["privacy_md"] + "\n", _re.S).group(1)
                fixed = _re.sub(r"(### Android app subscription\n\n)[^\n]*", lambda m: m.group(1) + new_par, row["value"], count=1)
                db.execute("UPDATE settings SET value = ? WHERE key = ?", (fixed, "privacy_md"))
            db.execute("INSERT INTO settings (key, value) VALUES (?, ?)", ("_done_privacy_app_v118", "1"))
            db.commit()
        # Dec 2026: one name everywhere, as in the home page headline
        if not db.scalar("SELECT COUNT(*) FROM settings WHERE key = ?", ("_done_one_site_name",)):
            db.execute("UPDATE settings SET value = REPLACE(value, ?, ?) WHERE value LIKE ?",
                       ("Sur Music Player & Radio", "Sur Music Radio & Podcasts", "%Sur Music Player & Radio%"))
            db.execute("INSERT INTO settings (key, value) VALUES (?, ?)", ("_done_one_site_name", "1"))
            db.commit()
        # Dec 2026: a spelling mistake in the saved home page text
        if not db.scalar("SELECT COUNT(*) FROM settings WHERE key = ?", ("_done_scholars_spelling",)):
            db.execute("UPDATE settings SET value = REPLACE(REPLACE(value, 'Scholors', 'Scholars'), 'scholors', 'scholars') WHERE value LIKE ?", ("%scholors%",))
            db.execute("INSERT INTO settings (key, value) VALUES (?, ?)", ("_done_scholars_spelling", "1"))
            db.commit()
        # v1.7.63: the privacy policy tells people what the app's usage message contains
        if not db.scalar("SELECT COUNT(*) FROM settings WHERE key = ?", ("_done_privacy_app_usage",)):
            from .settings import DEFAULTS as _D
            note = "\n\n### Android app usage" + _D["privacy_md"].split("### Android app usage", 1)[1].split("\n### ", 1)[0].rstrip()
            db.execute("UPDATE settings SET value = value || ? WHERE key = ? AND value NOT LIKE ?",
                       (note, "privacy_md", "%### Android app usage%"))
            db.execute("INSERT INTO settings (key, value) VALUES (?, ?)", ("_done_privacy_app_usage", "1"))
            db.commit()
        # the saved privacy policy also gets the paragraphs about the app's ads and its microphone button (as in Google Play's Data safety form)
        if not db.scalar("SELECT COUNT(*) FROM settings WHERE key = ?", ("_done_privacy_app_ads_voice",)):
            from .settings import DEFAULTS as _D
            for head in ("### Android app: ads in the free version", "### Android app voice commands"):
                note = "\n\n" + head + _D["privacy_md"].split(head, 1)[1].split("\n### ", 1)[0].rstrip()
                db.execute("UPDATE settings SET value = value || ? WHERE key = ? AND value NOT LIKE ?", (note, "privacy_md", "%" + head + "%"))
            db.execute("INSERT INTO settings (key, value) VALUES (?, ?)", ("_done_privacy_app_ads_voice", "1"))
            db.commit()
        # v1.7.10: the privacy policy tells people what the Android subscription check stores
        if not db.scalar("SELECT COUNT(*) FROM settings WHERE key = ?", ("_done_privacy_app_v110",)):
            note = ("\n\n### Android app subscription\n\nThe Android app is a yearly subscription sold through Google Play. "
                    "Google handles the payment and we never see your card or bank details. To keep one subscription on "
                    "one phone, the app sends a random number made when it is first opened and the Google Play purchase "
                    "token to our server, which stores only a fingerprint (hash) of each, with the date it was last used. "
                    "This is not used for advertising and is not shared.")
            db.execute("UPDATE settings SET value = value || ? WHERE key = ? AND value NOT LIKE ?",
                       (note, "privacy_md", "%Android app subscription%"))
            db.execute("INSERT INTO settings (key, value) VALUES (?, ?)", ("_done_privacy_app_v110", "1"))
            db.commit()
    except Exception:  # two workers starting together
        db.rollback()
    finally:
        db.close()


def _database_or_fallback(app):
    """If the Postgres database cannot be reached (e.g. a free Render database that expired), keep the site up
    with a SQLite file on the permanent disk instead of crashing. Turn off with DB_FALLBACK_SQLITE=0."""
    url = app.config["DATABASE_URL"]
    if not dbmod._is_pg(url) or os.environ.get("DB_FALLBACK_SQLITE", "1") == "0" or app.config.get("TESTING"):
        return
    fallback = "sqlite:///" + os.path.join(app.config["STORAGE_DIR"], "surmusic-fallback.db")
    marker = os.path.join(app.config["STORAGE_DIR"], ".use-sqlite")
    if os.path.exists(marker):              # once switched, stay on the disk database (no more remote transfer)
        app.config["DATABASE_URL"] = fallback
        app.config["DB_FALLBACK_ACTIVE"] = True
        return
    try:
        import psycopg
        with psycopg.connect(url, connect_timeout=6) as conn:
            conn.execute("SELECT 1").fetchone()
        return
    except Exception as exc:  # database down, over its free quota, expired or deleted
        logging.getLogger(__name__).error("Postgres not usable (%s) — switching to %s", exc.__class__.__name__, fallback)
        app.config["DATABASE_URL"] = fallback
        app.config["DB_FALLBACK_ACTIVE"] = True
        try:
            with open(marker, "w", encoding="utf-8") as fh:
                fh.write("switched to the disk database because Postgres was not usable\n")
        except OSError:
            pass


def _to_main_address():
    """After your own domain is set in SITE_URL, send visitors (and Google) from the old *.onrender.com
    address to it with a permanent redirect, so search engines see one website, not two."""
    from urllib.parse import urlsplit
    from flask import current_app
    if request.path in ("/ping", "/healthz"):
        return None
    site = urlsplit(current_app.config.get("SITE_URL", ""))
    host = (request.host or "").split(":")[0].lower()
    if site.scheme == "https" and site.hostname and not site.hostname.endswith(".onrender.com") \
            and host.endswith(".onrender.com"):
        target = f"https://{site.netloc}{request.full_path if request.query_string else request.path}"
        return redirect(target, code=301)
    return None


def _lowdb_touch():
    from . import lowdb
    if lowdb.enabled():
        lowdb.touch_request()
        if request.path.startswith(("/admin", "/account")):
            lowdb.flush()                  # up-to-date numbers and sign-ins (the database is awake for these anyway)
    return None

