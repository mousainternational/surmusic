"""Accounts: sign up, sign in, email verification, password reset, account management."""
import hashlib
import json
from datetime import datetime, timedelta, timezone

from flask import (Blueprint, Response, current_app, flash, g, redirect, render_template, request, session,
                   url_for)
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer
from werkzeug.security import check_password_hash, generate_password_hash

from . import analytics, digest, twofa
from .db import get_db, utcnow
from .mailer import send_mail, send_mail_later, smtp_ready
from .security import current_user, login_required, rate_limited, safe_next, start_session
from .settings import get_settings
from .util import valid_email

bp = Blueprint("auth", __name__)
LOCK_AFTER, LOCK_MINUTES = 5, 15
MIN_PASSWORD = 10
COMMON_PASSWORDS = {
    "1234567890", "12345678910", "123456789a", "password123", "password1234", "qwertyuiop", "1q2w3e4r5t",
    "iloveyou123", "pakistan123", "pakistan786", "abc1234567", "asdfghjkl1", "qwerty1234", "1111111111",
    "0000000000", "zaq12wsxcde", "welcome123", "admin12345", "letmein123", "football123", "aaaaaaaaaa",
    "abcdefghij", "sunshine123", "princess123", "surmusic123", "mousa12345",
}
META = {"noindex": True}


def _signer(salt):
    return URLSafeTimedSerializer(current_app.config["SECRET_KEY"], salt=salt)


def _pw_fingerprint(password_hash):
    return hashlib.sha256(password_hash.encode()).hexdigest()[:16]


def password_problem(password, email=""):
    if len(password) < MIN_PASSWORD:
        return f"Password must be at least {MIN_PASSWORD} characters."
    if len(password) > 200:
        return "Password is too long."
    low = password.lower()
    if low in COMMON_PASSWORDS or len(set(password)) < 4:
        return "This password is too easy to guess. Please choose a stronger one."
    if email and low == email.lower():
        return "Password must not be your email address."
    return None


def _form_ok():
    """Honeypot field for bots."""
    return not request.form.get("website")


def _send_verification(user):
    token = _signer("verify").dumps({"uid": user["id"], "email": user["email"]})
    link = current_app.config["SITE_URL"] + url_for("auth.verify", token=token)
    s = get_settings()
    return send_mail(user["email"], f"Confirm your {s['site_name']} account",
                     f"Assalam o Alaikum{', ' + user['display_name'] if user['display_name'] else ''}!\n\n"
                     f"Please confirm your email address for {s['site_full_name']}:\n{link}\n\n"
                     "This link works for 48 hours. If you did not sign up, ignore this email.\n\n"
                     f"— {s['site_name']} by {s['owner_name']}")


def verification_required():
    return get_settings().get("require_email_verification") == "1" and smtp_ready()


# ---------------------------------------------------------------- sign up / in / out

@bp.route("/signup", methods=["GET", "POST"])
def signup():
    s = get_settings()
    nxt = safe_next(request.args.get("next"), url_for("public.home"))
    if current_user():
        return redirect(nxt)
    if s.get("signup_enabled") != "1":
        return render_template("auth/closed.html", meta=META)
    form, errors = {}, {}
    if request.method == "POST":
        form = {"email": (request.form.get("email") or "").strip().lower(),
                "display_name": " ".join((request.form.get("display_name") or "").split())[:40]}
        password = request.form.get("password") or ""
        if not valid_email(form["email"]):
            errors["email"] = "Please enter a valid email address."
        problem = password_problem(password, form["email"])
        if problem:
            errors["password"] = problem
        elif password != (request.form.get("password2") or ""):
            errors["password2"] = "The two passwords do not match."
        if not request.form.get("agree"):
            errors["agree"] = "Please accept the Terms and Privacy Policy."
        if not _form_ok():
            errors["form"] = "Sign-up rejected."
        db = get_db()
        if not errors and db.one("SELECT id FROM users WHERE email = ?", (form["email"],)):
            errors["email"] = "An account with this email already exists. Try signing in or resetting your password."
        if not errors and rate_limited("signup", 5, 3600):
            errors["form"] = "Too many sign-ups from your connection. Please try again later."
        if not errors:
            uid = db.insert("users", {"email": form["email"],
                                      "password_hash": generate_password_hash(password, method="scrypt"),
                                      "display_name": form["display_name"], "role": "user", "is_active": 1,
                                      "email_verified": 0, "created_at": utcnow()})
            db.commit()
            analytics.record("signup", uid, detail=form["display_name"])
            if request.form.get("digest"):
                digest.set_optin(db, uid, True)
            user = db.one("SELECT * FROM users WHERE id = ?", (uid,))
            status = _send_verification(user) if smtp_ready() else "pending_setup"
            if verification_required():
                flash("Account created. We sent a confirmation link to your email — open it to sign in.", "success")
                return redirect(url_for("auth.login"))
            start_session(user, remember=True)
            if status == "sent":
                flash("Welcome to Sur Music! Press play to start listening. We also sent a link to confirm your "
                      "email.", "success")
            else:
                flash("Welcome to Sur Music! Your account is ready — press play to start listening.", "success")
            return redirect(nxt)
    return render_template("auth/signup.html", meta={"title": "Create your account | Sur Music", "noindex": True},
                           form=form, errors=errors), (400 if errors else 200)


@bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user():
        return redirect(safe_next(request.args.get("next"), url_for("public.home")))
    error, email = None, ""
    if request.method == "POST":
        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""
        db = get_db()
        if not _form_ok():
            error = "Sign-in rejected."
        elif rate_limited("login", 20, 900):
            error = "Too many sign-in attempts. Please wait 15 minutes."
        else:
            row = db.one("SELECT * FROM users WHERE email = ?", (email,))
            now = datetime.now(timezone.utc)
            if row and row["locked_until"] and datetime.fromisoformat(row["locked_until"]) > now:
                error = "This account is temporarily locked after several failed attempts. Try again in 15 minutes."
            elif row and check_password_hash(row["password_hash"], password):
                if not row["is_active"]:
                    error = "This account has been suspended. Contact us if you think this is a mistake."
                elif verification_required() and not row["email_verified"] and row["role"] != "admin":
                    error = "Please confirm your email first. Check your inbox, or request a new link below."
                    session["resend_uid"] = row["id"]
                elif twofa.is_enabled(row["id"]):
                    # password is right; now ask for the code from the authenticator app
                    geo = (session.get("geo_c"), session.get("geo_r"))
                    session.clear()
                    if geo[0]:
                        session["geo_c"], session["geo_r"] = geo
                    session["2fa_uid"], session["2fa_at"] = row["id"], utcnow()
                    session["2fa_remember"] = bool(request.form.get("remember"))
                    session["2fa_next"] = safe_next(request.args.get("next"), "")
                    return redirect(url_for("auth.login_code"))
                else:
                    return _finish_login(row, bool(request.form.get("remember")), request.args.get("next"))
            else:
                if row:
                    fails = row["failed_attempts"] + 1
                    lock = (now + timedelta(minutes=LOCK_MINUTES)).replace(microsecond=0).isoformat() \
                        if fails >= LOCK_AFTER else None
                    db.execute("UPDATE users SET failed_attempts = ?, locked_until = ? WHERE id = ?",
                               (0 if lock else fails, lock, row["id"]))
                    db.commit()
                error = "Incorrect email or password."
                analytics.record("login_failed", row["id"] if row else None, detail=email[:100])
    return render_template("auth/login.html", meta={"title": "Sign in | Sur Music", "noindex": True},
                           error=error, email=email, can_resend=bool(session.get("resend_uid"))), \
        (401 if error else 200)


def _finish_login(row, remember, nxt):
    db = get_db()
    db.execute("UPDATE users SET failed_attempts = 0, locked_until = NULL, last_login_at = ? WHERE id = ?",
               (utcnow(), row["id"]))
    db.commit()
    start_session(row, remember=remember)
    analytics.record("login", row["id"])
    if row["role"] == "admin":
        from .security import audit
        audit("admin_login", row["email"])
    default = url_for("admin.dashboard") if row["role"] == "admin" else url_for("public.home")
    return redirect(safe_next(nxt, default))


@bp.route("/login/code", methods=["GET", "POST"])
def login_code():
    """Second step of sign-in: 6-digit code from the authenticator app (or a recovery code)."""
    uid, started = session.get("2fa_uid"), session.get("2fa_at")
    if not uid or not started or (datetime.now(timezone.utc) - datetime.fromisoformat(started)).total_seconds() > 300:
        for k in ("2fa_uid", "2fa_at", "2fa_remember", "2fa_next"):
            session.pop(k, None)
        flash("Please sign in again.", "error")
        return redirect(url_for("auth.login"))
    error = None
    if request.method == "POST":
        db = get_db()
        row = db.one("SELECT * FROM users WHERE id = ?", (uid,))
        if not _form_ok() or not row or not row["is_active"]:
            error = "Sign-in rejected."
        elif rate_limited("login_code", 10, 900):
            error = "Too many wrong codes. Please wait 15 minutes and sign in again."
        else:
            used = twofa.verify(uid, request.form.get("code"))
            if used:
                nxt, remember = session.get("2fa_next"), session.get("2fa_remember")
                if used == "recovery":
                    flash(f"You used a recovery code. {twofa.recovery_left(uid)} left — make new ones in My account "
                          "if you are running low.", "success")
                return _finish_login(row, remember, nxt)
            error = "That code is not right. Use the newest code in your authenticator app."
            analytics.record("login_failed", uid, detail="wrong 2-step code")
    return render_template("auth/login_code.html", meta={"title": "Sign-in code | Sur Music", "noindex": True},
                           error=error), (401 if error else 200)


@bp.route("/account/two-step", methods=["GET", "POST"])
@login_required
def two_step():
    """Turn the authenticator-app code on or off for my own account."""
    db = get_db()
    me = db.one("SELECT * FROM users WHERE id = ?", (g.user["id"],))
    codes = None
    if request.method == "POST":
        action = request.form.get("action")
        if action == "start":
            twofa.start_setup(me["id"])
        elif action == "confirm":
            codes = twofa.enable(me["id"], request.form.get("code"))
            if codes:
                from .security import audit
                audit("two_step_on", me["email"])
            else:
                flash("That code is not right. Check that your phone's time is automatic, then try the newest code.",
                      "error")
        elif action in ("disable", "new_codes"):
            if not check_password_hash(me["password_hash"], request.form.get("password") or ""):
                flash("Your password is incorrect.", "error")
            elif not twofa.verify(me["id"], request.form.get("code")):
                flash("That code is not right.", "error")
            elif action == "disable":
                twofa.disable(me["id"])
                from .security import audit
                audit("two_step_off", me["email"])
                flash("2-step sign-in is off.", "success")
                return redirect(url_for("auth.account"))
            else:
                codes = twofa.regenerate_recovery(me["id"])
        elif action == "cancel":
            if not twofa.is_enabled(me["id"]):
                twofa.disable(me["id"])
            return redirect(url_for("auth.account"))
        if not codes:
            return redirect(url_for("auth.two_step"))
    enabled = twofa.is_enabled(me["id"])
    secret = None if enabled else twofa.pending_secret(me["id"])
    return render_template("account/two_step.html", meta={"title": "2-step sign-in | Sur Music", "noindex": True},
                           enabled=enabled, secret=secret, pretty=twofa.pretty(secret) if secret else "",
                           uri=twofa.otpauth_uri(secret, me["email"]) if secret else "", codes=codes,
                           left=twofa.recovery_left(me["id"]) if enabled else 0)


@bp.route("/logout", methods=["GET", "POST"])
def logout():
    if request.method == "GET":          # typed or opened as a link: nothing is signed out by a plain visit, so show the home page instead of an error
        return redirect(url_for("public.home"))
    u = current_user()
    if u:
        analytics.stop_listening(u["id"])
        analytics.record("logout", u["id"])
    geo = (session.get("geo_c"), session.get("geo_r"))
    session.clear()
    if geo[0]:
        session["geo_c"], session["geo_r"] = geo
    flash("You are signed out.", "success")
    return redirect(url_for("public.home"))


# ---------------------------------------------------------------- email verification

@bp.route("/verify/<token>")
def verify(token):
    try:
        data = _signer("verify").loads(token, max_age=48 * 3600)
    except (BadSignature, SignatureExpired):
        flash("This confirmation link is invalid or has expired. Sign in to get a new one.", "error")
        return redirect(url_for("auth.login"))
    db = get_db()
    row = db.one("SELECT * FROM users WHERE id = ? AND email = ?", (data.get("uid"), data.get("email")))
    if not row:
        flash("This confirmation link is no longer valid.", "error")
        return redirect(url_for("auth.login"))
    db.execute("UPDATE users SET email_verified = 1 WHERE id = ?", (row["id"],))
    # The owner gets admin back after a database move: only when the site has NO admin at all, and only for
    # the owner's own addresses — proven by opening this link from that inbox.
    import os as _os
    owners = {e.strip().lower() for e in (_os.environ.get("OWNER_EMAILS") or
              "mousainternational@gmail.com,bawadon909@gmail.com").split(",") if e.strip()}
    if row["email"].lower() in owners and not db.scalar("SELECT COUNT(*) FROM users WHERE role = 'admin'"):
        db.execute("UPDATE users SET role = 'admin' WHERE id = ?", (row["id"],))
        current_app.logger.warning("Owner admin restored for %s", row["email"])
    db.commit()
    flash("Thank you — your email is confirmed.", "success")
    return redirect(url_for("auth.account") if current_user() else url_for("auth.login"))


@bp.route("/verify/resend", methods=["POST"])
def verify_resend():
    uid = current_user()["id"] if current_user() else session.get("resend_uid")
    if uid and smtp_ready() and not rate_limited("verify-resend", 3, 3600):
        row = get_db().one("SELECT * FROM users WHERE id = ?", (uid,))
        if row and not row["email_verified"]:
            _send_verification(row)
    flash("If your email still needs confirming, a new link is on its way.", "success")
    return redirect(url_for("auth.account") if current_user() else url_for("auth.login"))


# ---------------------------------------------------------------- password reset

@bp.route("/forgot", methods=["GET", "POST"])
def forgot():
    if request.method == "POST":
        email = (request.form.get("email") or "").strip().lower()
        if valid_email(email) and _form_ok() and not rate_limited("forgot", 5, 3600):
            row = get_db().one("SELECT * FROM users WHERE email = ? AND is_active = 1", (email,))
            if row and smtp_ready():
                token = _signer("reset").dumps({"uid": row["id"], "fp": _pw_fingerprint(row["password_hash"])})
                link = current_app.config["SITE_URL"] + url_for("auth.reset", token=token)
                s = get_settings()
                send_mail_later(row["email"], f"Reset your {s['site_name']} password",
                          f"Someone (hopefully you) asked to reset the password for {row['email']}.\n\n"
                          f"Choose a new password here (valid for 1 hour, works once):\n{link}\n\n"
                          "If you did not ask for this, ignore this email — your password stays the same.")
        # Same answer whether or not the account exists (prevents email discovery).
        msg = "If an account exists for that email, we sent a reset link. Check your inbox and spam folder."
        if not smtp_ready():
            msg = ("Automatic reset emails are not switched on yet. Please email "
                   f"{get_settings().get('app_contact_email') or 'us'} from the email address of your account, "
                   "or use the Contact page, and we will send you a reset link.")
        flash(msg, "success" if smtp_ready() else "warning")
        # after asking for the link, go to the sign-in page (the message stays on top): the person then opens the
        # e-mail, chooses a new password and signs in here
        return redirect(url_for("auth.login") if smtp_ready() else url_for("auth.forgot"))
    return render_template("auth/forgot.html", meta={"title": "Forgot password | Sur Music", "noindex": True})


@bp.route("/reset/<token>", methods=["GET", "POST"])
def reset(token):
    try:
        data = _signer("reset").loads(token, max_age=3600)
    except (BadSignature, SignatureExpired):
        flash("This reset link is invalid or has expired. Please request a new one.", "error")
        return redirect(url_for("auth.forgot"))
    db = get_db()
    row = db.one("SELECT * FROM users WHERE id = ?", (data.get("uid"),))
    if not row or _pw_fingerprint(row["password_hash"]) != data.get("fp"):
        flash("This reset link was already used. Please request a new one.", "error")
        return redirect(url_for("auth.forgot"))
    error = None
    if request.method == "POST":
        password = request.form.get("password") or ""
        error = password_problem(password, row["email"])
        if not error and password != (request.form.get("password2") or ""):
            error = "The two passwords do not match."
        if not error and twofa.is_enabled(row["id"]) and not twofa.verify(row["id"], request.form.get("code")):
            # an email link alone is not enough when 2-step sign-in is on (a stolen inbox must not take the account)
            error = "The code from your authenticator app is not correct. Please try again."
        if not error:
            db.execute("UPDATE users SET password_hash = ?, session_version = session_version + 1, "
                       "failed_attempts = 0, locked_until = NULL, email_verified = 1 WHERE id = ?",
                       (generate_password_hash(password, method="scrypt"), row["id"]))
            db.commit()
            analytics.record("password_reset", row["id"])
            _security_notice(row, "Your password was reset")
            session.clear()
            flash("Your password was changed. Please sign in.", "success")
            return redirect(url_for("auth.login"))
    return render_template("auth/reset.html", meta={"title": "Choose a new password | Sur Music", "noindex": True},
                           error=error, two_step=twofa.is_enabled(row["id"])), (400 if error else 200)


def _security_notice(user, what):
    """Email the account owner when the password changes (time and device), in the background."""
    try:
        from datetime import datetime, timezone
        when = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        device = (request.headers.get("User-Agent") or "unknown device")[:160]
        s = get_settings()
        send_mail_later(user["email"], f"{what} — {s['site_name']}",
                        f"{what} on {when}.\nDevice: {device}\n\nIf this was you, nothing else is needed.\n"
                        f"If it was NOT you, use 'Forgot password' now and contact us: "
                        f"{s.get('app_contact_email') or s.get('contact_email') or ''}")
    except Exception:  # never block the change itself
        pass


# ---------------------------------------------------------------- my account

@bp.route("/account", methods=["GET", "POST"])
@login_required
def account():
    db = get_db()
    me = db.one("SELECT * FROM users WHERE id = ?", (g.user["id"],))
    if request.method == "POST":
        action = request.form.get("action")
        if action == "profile":
            name = " ".join((request.form.get("display_name") or "").split())[:40]
            db.execute("UPDATE users SET display_name = ? WHERE id = ?", (name, me["id"]))
            db.commit()
            flash("Profile saved.", "success")
        elif action == "password":
            cur, new, again = (request.form.get(k) or "" for k in ("current", "new", "again"))
            problem = password_problem(new, me["email"])
            if not check_password_hash(me["password_hash"], cur):
                flash("Your current password is incorrect.", "error")
            elif problem:
                flash(problem, "error")
            elif new != again:
                flash("The two new passwords do not match.", "error")
            elif twofa.is_enabled(me["id"]) and not twofa.verify(me["id"], request.form.get("code")):
                flash("The code from your authenticator app is not correct. Please try again.", "error")
            else:
                sv = me["session_version"] + 1
                db.execute("UPDATE users SET password_hash = ?, session_version = ? WHERE id = ?",
                           (generate_password_hash(new, method="scrypt"), sv, me["id"]))
                db.commit()
                session["sv"] = sv  # keep this device signed in, sign out every other device
                _security_notice(me, "Your password was changed")
                flash("Password changed. You were signed out on all other devices.", "success")
        elif action == "digest":
            digest.set_optin(db, me["id"], bool(request.form.get("digest")))
            flash("You will get the weekly message." if request.form.get("digest") else "The weekly message is switched off.", "success")
        elif action == "signout_all":
            sv = me["session_version"] + 1
            db.execute("UPDATE users SET session_version = ? WHERE id = ?", (sv, me["id"]))
            db.commit()
            session["sv"] = sv
            flash("Signed out on all other devices.", "success")
        return redirect(url_for("auth.account"))
    stats = {
        "favorites": db.scalar("SELECT COUNT(*) FROM favorites WHERE user_id = ?", (me["id"],)),
        "history": db.scalar("SELECT COUNT(*) FROM history WHERE user_id = ?", (me["id"],)),
    }
    recent = [json.loads(r["station_json"]) | {"played_at": r["played_at"]} for r in
              db.all("SELECT station_json, played_at FROM history WHERE user_id = ? ORDER BY played_at DESC LIMIT 10",
                     (me["id"],))]
    signins = [e for e in analytics.recent(user_id=me["id"], limit=60) if e["kind"] in ("login", "signup")][:5]
    return render_template("account/account.html", meta={"title": "My account | Sur Music", "noindex": True},
                           me=me, stats=stats, recent=recent, smtp=smtp_ready(), signins=signins,
                           minutes=analytics.listening_minutes(me["id"]), two_step=twofa.is_enabled(me["id"]),
                           digest_on=digest.is_on(db, me["id"]))


@bp.route("/account/export")
@login_required
def account_export():
    db = get_db()
    me = db.one("SELECT email, display_name, role, email_verified, created_at, last_login_at FROM users WHERE id = ?",
                (g.user["id"],))
    data = {
        "account": me,
        "favorites": [json.loads(r["station_json"]) for r in
                      db.all("SELECT station_json FROM favorites WHERE user_id = ?", (g.user["id"],))],
        "history": [dict(json.loads(r["station_json"]), played_at=r["played_at"]) for r in
                    db.all("SELECT station_json, played_at FROM history WHERE user_id = ? ORDER BY played_at DESC",
                           (g.user["id"],))],
    }
    return Response(json.dumps(data, indent=1, ensure_ascii=False), mimetype="application/json",
                    headers={"Content-Disposition": 'attachment; filename="surmusic-my-data.json"'})


@bp.route("/account/delete", methods=["POST"])
@login_required
def account_delete():
    db = get_db()
    me = db.one("SELECT * FROM users WHERE id = ?", (g.user["id"],))
    if me["role"] == "admin":
        flash("Administrator accounts cannot be deleted here.", "error")
        return redirect(url_for("auth.account"))
    if not check_password_hash(me["password_hash"], request.form.get("password") or ""):
        flash("Password is incorrect — your account was not deleted.", "error")
        return redirect(url_for("auth.account"))
    db.execute("DELETE FROM favorites WHERE user_id = ?", (me["id"],))
    db.execute("DELETE FROM history WHERE user_id = ?", (me["id"],))
    db.execute("DELETE FROM live_sessions WHERE user_id = ?", (me["id"],))
    db.execute("UPDATE events SET user_id = NULL WHERE user_id = ?", (me["id"],))
    db.execute("DELETE FROM user_2fa WHERE user_id = ?", (me["id"],))
    db.execute("DELETE FROM digest_optin WHERE user_id = ?", (me["id"],))
    db.execute("DELETE FROM users WHERE id = ?", (me["id"],))
    db.commit()
    analytics.record("account_deleted")
    session.clear()
    flash("Your account and all its data were deleted. Thank you for listening to Sur Music.", "success")
    return redirect(url_for("public.home"))

