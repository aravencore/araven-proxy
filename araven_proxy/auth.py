from __future__ import annotations

import hmac
import hashlib
import os
import secrets
import time
from pathlib import Path

from araven_proxy.config import ensure_user_config, load_config
from araven_proxy.network import env
from araven_proxy.paths import default_state_root

COOKIE_NAME = "araven_proxy_session"
SESSION_TTL_SECONDS = int(env("ARAVEN_PROXY_SESSION_TTL", str(7 * 24 * 3600)))
DEFAULT_USER = "proxy"


def _state_root() -> Path:
    return Path(env("ARAVEN_PROXY_STATE", str(default_state_root())))


def ensure_credentials() -> tuple[str, str, bool]:
    """Resolve UI user/password. Generate and persist a password if none is set."""
    ensure_user_config()
    load_config()
    user = env("ARAVEN_PROXY_USER", DEFAULT_USER).strip() or DEFAULT_USER
    password = env("ARAVEN_PROXY_PASSWORD", "").strip()
    from_config = bool(password)
    state = _state_root()
    state.mkdir(parents=True, exist_ok=True)
    pw_file = state / "ui-password"
    if not password:
        if pw_file.is_file():
            password = pw_file.read_text(encoding="utf-8").strip()
        if not password:
            password = secrets.token_urlsafe(12)
            pw_file.write_text(password + "\n", encoding="utf-8")
            pw_file.chmod(0o600)
        os.environ["ARAVEN_PROXY_PASSWORD"] = password
    os.environ["ARAVEN_PROXY_USER"] = user
    _ensure_session_secret(state)
    return user, password, from_config


def _ensure_session_secret(state: Path) -> str:
    secret = env("ARAVEN_PROXY_SESSION_SECRET", "").strip()
    if secret:
        return secret
    path = state / "session.secret"
    if path.is_file():
        secret = path.read_text(encoding="utf-8").strip()
    if not secret:
        secret = secrets.token_hex(32)
        path.write_text(secret + "\n", encoding="utf-8")
        path.chmod(0o600)
    os.environ["ARAVEN_PROXY_SESSION_SECRET"] = secret
    return secret


def expected_user() -> str:
    load_config()
    return env("ARAVEN_PROXY_USER", DEFAULT_USER).strip() or DEFAULT_USER


def expected_password() -> str:
    load_config()
    return env("ARAVEN_PROXY_PASSWORD", "").strip()


def session_secret() -> bytes:
    secret = env("ARAVEN_PROXY_SESSION_SECRET", "").strip()
    if not secret:
        secret = _ensure_session_secret(_state_root())
    return secret.encode("utf-8")


def sign_session(username: str) -> str:
    expires = int(time.time()) + SESSION_TTL_SECONDS
    payload = f"{username}:{expires}"
    digest = hmac.new(session_secret(), payload.encode("utf-8"), hashlib.sha256).hexdigest()
    return f"{payload}:{digest}"


def verify_session(token: str | None) -> str | None:
    if not token:
        return None
    try:
        username, expires, digest = token.rsplit(":", 2)
        if int(expires) < int(time.time()):
            return None
        payload = f"{username}:{expires}"
        expected = hmac.new(session_secret(), payload.encode("utf-8"), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(digest, expected):
            return None
        if username != expected_user():
            return None
        return username
    except (ValueError, TypeError):
        return None


def check_password(username: str, password: str) -> bool:
    expected = expected_password()
    expected_name = expected_user()
    if not expected or not password:
        return False
    if len(username) != len(expected_name) or len(password) != len(expected):
        return False
    user_ok = hmac.compare_digest(username, expected_name)
    pass_ok = hmac.compare_digest(password, expected)
    return user_ok and pass_ok


def safe_next_path(value: str | None) -> str:
    raw = (value or "/").strip() or "/"
    if not raw.startswith("/") or raw.startswith("//"):
        return "/"
    return raw
