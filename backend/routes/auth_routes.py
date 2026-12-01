"""
TravelPlannerAgent - Authentication Routes (Blueprint)
"""

from flask import (
    Blueprint, request, render_template, redirect,
    url_for, session, flash, jsonify
)
from functools import wraps
from backend.models.user import (
    create_user, get_user_by_email, verify_password,
    update_last_login, get_user_by_id
)

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


# ── Decorators ────────────────────────────────────────────────

def login_required(f):
    """Ensure authenticated or isolated guest session so planning is never blocked."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            from backend.models.user import create_isolated_guest_user
            user_id = create_isolated_guest_user()
            session.permanent = True
            session["user_id"]   = user_id
            session["user_name"] = "Traveler"
            session["user_role"] = "guest"
            session["is_guest"]  = True
        return f(*args, **kwargs)
    return decorated


def strict_login_required(f):
    """Require a real signed-in user (blocks unauthenticated and guest sessions)."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get("user_id") or session.get("is_guest"):
            flash("Please sign in to access this page.", "info")
            return redirect(url_for("auth.login", next=request.full_path))
        return f(*args, **kwargs)
    return decorated


def admin_required(f):
    """Redirect unless the logged-in user has admin role."""
    @wraps(f)
    def decorated(*args, **kwargs):
        user = get_user_by_id(session.get("user_id"))
        if not user or user["role"] != "admin":
            flash("Admin access required.", "danger")
            return redirect(url_for("main.dashboard"))
        return f(*args, **kwargs)
    return decorated


def strict_login_required(f):
    """Require a real signed-in user (blocks unauthenticated and guest sessions)."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get("user_id") or session.get("is_guest"):
            flash("Please sign in to access this page.", "info")
            return redirect(url_for("auth.login", next=request.full_path))
        return f(*args, **kwargs)
    return decorated


# ── Routes ────────────────────────────────────────────────────

@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    """User registration."""
    next_page = request.args.get("next") or request.form.get("next")
    if "user_id" in session and not session.get("is_guest"):
        return redirect(next_page or url_for("main.dashboard"))

    if request.method == "POST":
        name     = request.form.get("name", "").strip()
        email    = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm  = request.form.get("confirm_password", "")

        # Validations
        if not name or not email or not password:
            flash("All fields are required.", "danger")
            return render_template("auth/register.html", next=next_page)

        if len(password) < 8:
            flash("Password must be at least 8 characters.", "danger")
            return render_template("auth/register.html", next=next_page)

        if password != confirm:
            flash("Passwords do not match.", "danger")
            return render_template("auth/register.html", next=next_page)

        if get_user_by_email(email):
            flash("Email already registered. Please login.", "warning")
            return redirect(url_for("auth.login", next=next_page))

        try:
            old_guest_id = session.get("user_id") if session.get("is_guest") else None
            user_id = create_user(name, email, password)
            if old_guest_id:
                from backend.models.user import migrate_guest_trips_to_user
                migrate_guest_trips_to_user(old_guest_id, user_id)
            session.permanent = True
            session["user_id"]   = user_id
            session["user_name"] = name
            session["user_role"] = "user"
            session.pop("is_guest", None)
            flash(f"Welcome, {name}! Your account has been created.", "success")
            return redirect(next_page or url_for("main.home"))
        except Exception as e:
            flash(f"Registration failed: {e}", "danger")
            return render_template("auth/register.html", next=next_page)

    return render_template("auth/register.html", next=next_page)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    """User login."""
    next_page = request.args.get("next") or request.form.get("next")
    if "user_id" in session and not session.get("is_guest"):
        return redirect(next_page or url_for("main.home"))

    if request.method == "POST":
        email    = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = get_user_by_email(email)
        if user and verify_password(password, user["password"]):
            old_guest_id = session.get("user_id") if session.get("is_guest") else None
            if old_guest_id and old_guest_id != user["id"]:
                from backend.models.user import migrate_guest_trips_to_user
                migrate_guest_trips_to_user(old_guest_id, user["id"])
            session.permanent = True
            session["user_id"]   = user["id"]
            session["user_name"] = user["name"]
            session["user_role"] = user["role"]
            session.pop("is_guest", None)
            update_last_login(user["id"])
            flash(f"Welcome back, {user['name']}!", "success")
            return redirect(next_page or url_for("main.home"))
        else:
            flash("Invalid email or password.", "danger")

    return render_template("auth/login.html", next=next_page)


@auth_bp.route("/logout")
def logout():
    """Clear session and redirect to home."""
    name = session.get("user_name", "User")
    session.clear()
    flash(f"Goodbye, {name}! You have been logged out.", "info")
    return redirect(url_for("main.home"))


@auth_bp.route("/profile", methods=["GET"])
@login_required
def profile():
    """User profile page."""
    user = get_user_by_id(session["user_id"])
    return render_template("auth/profile.html", user=user)


# ── Google OAuth 2.0 Sign-In ──────────────────────────────────

def _get_google_redirect_uri() -> str:
    """Build exact OAuth callback URI, honoring GOOGLE_REDIRECT_URI or proxy HTTPS headers."""
    import os
    explicit = os.getenv("GOOGLE_REDIRECT_URI", "").strip()
    if explicit:
        return explicit
    uri = url_for("auth.google_callback", _external=True)
    fwd_proto = request.headers.get("X-Forwarded-Proto", "").split(",")[0].strip().lower()
    if fwd_proto == "https" and uri.startswith("http://"):
        uri = "https://" + uri[len("http://"):]
    return uri


@auth_bp.route("/google", methods=["GET"])
def google_login():
    """Initiate Google OAuth 2.0 Sign-In flow."""
    import os
    import secrets
    import urllib.parse

    client_id = os.getenv("GOOGLE_CLIENT_ID", "").strip()
    client_secret = os.getenv("GOOGLE_CLIENT_SECRET", "").strip()
    if not client_id or not client_secret:
        flash("Google Sign-In is not configured yet. Add GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET to .env.", "warning")
        return redirect(url_for("auth.login"))

    state = secrets.token_urlsafe(24)
    session["google_oauth_state"] = state
    session["google_oauth_next"] = request.args.get("next") or ""

    redirect_uri = _get_google_redirect_uri()
    params = urllib.parse.urlencode({
        "client_id": client_id,
        "redirect_uri": redirect_uri,
        "response_type": "code",
        "scope": "openid email profile",
        "state": state,
        "prompt": "select_account",
        "access_type": "online",
    })
    return redirect(f"https://accounts.google.com/o/oauth2/v2/auth?{params}")


@auth_bp.route("/google/callback", methods=["GET"])
def google_callback():
    """Handle Google OAuth 2.0 callback, create/fetch user, and start session."""
    import os
    import requests as http_req
    from backend.models.user import get_or_create_google_user, migrate_guest_trips_to_user

    if request.args.get("error"):
        flash("Google Sign-In was cancelled or denied.", "warning")
        return redirect(url_for("auth.login"))

    expected_state = session.pop("google_oauth_state", None)
    next_page = session.pop("google_oauth_next", "") or None
    req_state = request.args.get("state")
    code = request.args.get("code")

    if not expected_state or req_state != expected_state or not code:
        flash("Invalid or expired Google Sign-In state. Please try again.", "danger")
        return redirect(url_for("auth.login"))

    client_id = os.getenv("GOOGLE_CLIENT_ID", "").strip()
    client_secret = os.getenv("GOOGLE_CLIENT_SECRET", "").strip()
    redirect_uri = _get_google_redirect_uri()

    try:
        tok_resp = http_req.post(
            "https://oauth2.googleapis.com/token",
            data={
                "code": code,
                "client_id": client_id,
                "client_secret": client_secret,
                "redirect_uri": redirect_uri,
                "grant_type": "authorization_code",
            },
            timeout=10,
        )
        tok_resp.raise_for_status()
        access_token = tok_resp.json().get("access_token")
        if not access_token:
            raise ValueError("Missing access token from Google.")

        info_resp = http_req.get(
            "https://www.googleapis.com/oauth2/v2/userinfo",
            headers={"Authorization": f"Bearer {access_token}"},
            timeout=10,
        )
        info_resp.raise_for_status()
        g_user = info_resp.json()
        email = (g_user.get("email") or "").strip().lower()
        if not email:
            raise ValueError("Google account did not return an email address.")

        name = g_user.get("name") or email.split("@")[0]
        avatar = g_user.get("picture")

        old_guest_id = session.get("user_id") if session.get("is_guest") else None
        user = get_or_create_google_user(name=name, email=email, avatar=avatar)
        if old_guest_id and old_guest_id != user["id"]:
            migrate_guest_trips_to_user(old_guest_id, user["id"])

        session.permanent = True
        session["user_id"] = user["id"]
        session["user_name"] = user["name"]
        session["user_role"] = user["role"]
        if avatar:
            session["user_avatar"] = avatar
        session.pop("is_guest", None)

        flash(f"Signed in with Google as {user['name']}!", "success")
        return redirect(next_page or url_for("main.home"))
    except Exception as exc:
        flash(f"Google Sign-In failed: {exc}", "danger")
        return redirect(url_for("auth.login"))
