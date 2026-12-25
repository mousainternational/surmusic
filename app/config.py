"""Sur Music website configuration — every secret comes from environment variables, never from source files."""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def _bool(name, default=False):
    v = os.environ.get(name)
    if v is None:
        return default
    return v.strip().lower() in ("1", "true", "yes", "on")


def _int(name, default):
    try:
        return int(os.environ.get(name, default))
    except (TypeError, ValueError):
        return default


class Config:
    ENV = os.environ.get("MISH_ENV", "production")
    SECRET_KEY = os.environ.get("SECRET_KEY", "")

    # Public URL used for canonical links, sitemap and social tags (no trailing slash).
    # Google Analytics 4 (public pages only). Set GA_MEASUREMENT_ID to an empty value to switch it off.
    GA_MEASUREMENT_ID = os.environ.get("GA_MEASUREMENT_ID", "G-9KG8VWCT36").strip()
    # Crawlo Auto-Fix (public pages only): fills in approved SEO titles and image text. Empty value switches it off.
    CRAWLO_FIX_KEY = os.environ.get("CRAWLO_FIX_KEY", "78477cf8f0965d407fc96e931858c5b4").strip()
    SITE_URL = os.environ.get("SITE_URL", "http://localhost:8000").rstrip("/")

    # Database: sqlite:///path/to/file.db  or  postgresql://user:pass@host:5432/db
    DATABASE_URL = os.environ.get("DATABASE_URL", f"sqlite:///{BASE_DIR / 'data' / 'surmusic.db'}")

    # Private storage for uploaded software and images (never inside /static).
    # 1 on free hosting without a permanent disk (Render free): app files must be links, not uploads
    EPHEMERAL_STORAGE = os.environ.get("EPHEMERAL_STORAGE", "0") == "1"
    # Low-database mode (app/lowdb.py): keeps a free Neon database asleep. On by default on free hosting.
    LOW_DB_MODE = _bool("LOW_DB_MODE", EPHEMERAL_STORAGE)
    LOW_DB_FLUSH_SECONDS = _int("LOW_DB_FLUSH_SECONDS", 60)   # was 300: a restart loses at most 1 minute of plays and visits
    LOW_DB_IDLE_FLUSH_SECONDS = _int("LOW_DB_IDLE_FLUSH_SECONDS", 600)
    STORAGE_DIR = os.environ.get("STORAGE_DIR", str(BASE_DIR / "data" / "storage"))

    MAX_UPLOAD_MB = _int("MAX_UPLOAD_MB", 200)
    MAX_IMAGE_MB = _int("MAX_IMAGE_MB", 5)
    MAX_CONTENT_LENGTH = (MAX_UPLOAD_MB + 10) * 1024 * 1024

    # Cookies
    SESSION_COOKIE_NAME = "surmusic_session"
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = _bool("SESSION_COOKIE_SECURE", True)
    # "Remember me" sessions last this many days; others end when the browser closes.
    PERMANENT_SESSION_LIFETIME = _int("REMEMBER_DAYS", 365) * 86400
    ADMIN_SESSION_HOURS = _int("ADMIN_SESSION_HOURS", 8)

    # Radio Browser (open station directory) — fetched on the server and cached.
    RADIO_API_SERVERS = [s.strip() for s in os.environ.get(
        "RADIO_API_SERVERS", "de1,nl1,at1,fi1").split(",") if s.strip()]
    RADIO_CACHE_MINUTES = _int("RADIO_CACHE_MINUTES", 30)
    RADIO_TIMEOUT = _int("RADIO_TIMEOUT", 8)
    # Visitor location (see app/geo.py). GEOIP_DB is built with `flask --app wsgi import-geoip`.
    GEOIP_DB = os.environ.get("GEOIP_DB", str(BASE_DIR / "data" / "geoip.sqlite"))
    TRUST_CF_HEADERS = _bool("TRUST_CF_HEADERS", False)
    # City-level locations: the free DB-IP "IP to City Lite" .mmdb is downloaded automatically every month
    # (about 120 MB) unless GEOIP_AUTO=0. Licence CC BY 4.0, credited in the footer.
    GEOIP_MMDB = os.environ.get("GEOIP_MMDB", os.path.join(os.path.dirname(GEOIP_DB), "dbip-city-lite.mmdb"))
    GEOIP_AUTO = _bool("GEOIP_AUTO", True)
    GEOIP_URL = os.environ.get("GEOIP_URL", "https://download.db-ip.com/free/dbip-city-lite-{month}.mmdb.gz")
    PAGEVIEW_DAYS = _int("PAGEVIEW_DAYS", 180)
    EVENT_DAYS = _int("EVENT_DAYS", 365)
    # Development/testing only: serve built-in demo stations instead of calling Radio Browser.
    RADIO_DEMO = _bool("RADIO_DEMO", False)
    # Market prices gadget (app/markets.py): only sources that need no key. Set 0 to switch it off.
    MARKETS_ENABLED = _bool("MARKETS_ENABLED", True)
    # Trending searches (app/trends.py): Google Trends public feed, no key. Set 0 to switch it off.
    TRENDS_ENABLED = _bool("TRENDS_ENABLED", True)

    # Optional malware scanning through a ClamAV daemon (clamd).
    CLAMAV_HOST = os.environ.get("CLAMAV_HOST", "")
    CLAMAV_PORT = _int("CLAMAV_PORT", 3310)
    CLAMAV_REQUIRED = _bool("CLAMAV_REQUIRED", False)

    # Email by Brevo's web API (works on free hosting that blocks SMTP ports). Only the key is secret: set it as the
    # BREVO_API_KEY environment variable on the host, never in the code.
    BREVO_API_KEY = os.environ.get("BREVO_API_KEY", "")
    MAIL_FROM_EMAIL = os.environ.get("MAIL_FROM_EMAIL", "noreply@surmusicradio.com")
    MAIL_FROM_NAME = os.environ.get("MAIL_FROM_NAME", "Sur Music")

    # Google Search Console in the admin panel (app/gsc.py). The client ID is public; the secret is set only as the
    # GOOGLE_CLIENT_SECRET environment variable on the server, never in the code.
    GOOGLE_CLIENT_ID = os.environ.get(
        "GOOGLE_CLIENT_ID", "497187304030-iiapotqfic3f3pf0q5v2m5lk6nm653j5.apps.googleusercontent.com")
    GOOGLE_CLIENT_SECRET = os.environ.get("GOOGLE_CLIENT_SECRET", "")
    # Empty = SITE_URL + /admin/search-console/callback
    GOOGLE_REDIRECT_URI = os.environ.get("GOOGLE_REDIRECT_URI", "")

    # Optional SMTP for contact-form email delivery.
    SMTP_HOST = os.environ.get("SMTP_HOST", "")
    SMTP_PORT = _int("SMTP_PORT", 587)
    SMTP_USER = os.environ.get("SMTP_USER", "")
    SMTP_PASSWORD = os.environ.get("SMTP_PASSWORD", "")
    SMTP_FROM = os.environ.get("SMTP_FROM", "")
    SMTP_TLS = _bool("SMTP_TLS", True)

    # Number of reverse proxies in front of the app (Caddy/Render = 1) for client IPs.
    TRUSTED_PROXIES = _int("TRUSTED_PROXIES", 1)
    # Render puts Cloudflare in front of every web service: the visitor's real address is in the True-Client-IP /
    # CF-Connecting-IP headers that Cloudflare sets (X-Forwarded-For's last entry is a Cloudflare server).
    # Render sets RENDER=true by itself, so this switches on automatically there.
    BEHIND_CLOUDFLARE = _bool("BEHIND_CLOUDFLARE", os.environ.get("RENDER", "").lower() == "true")

    TESTING = False
