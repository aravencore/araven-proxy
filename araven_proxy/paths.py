from __future__ import annotations

from pathlib import Path

PACKAGE_DIR = Path(__file__).resolve().parent
SOURCE_ROOT = PACKAGE_DIR.parent


def running_from_source() -> bool:
    return (SOURCE_ROOT / "pyproject.toml").is_file()


def web_root() -> Path:
    packaged = PACKAGE_DIR / "web"
    if packaged.is_dir():
        return packaged
    return SOURCE_ROOT / "web"


def default_state_root() -> Path:
    if running_from_source():
        return SOURCE_ROOT / ".state"
    return Path.home() / ".araven-proxy"


def user_home() -> Path:
    return Path.home() / ".araven-proxy"


def config_path() -> Path:
    """Primary writable config file a developer should edit."""
    cwd_env = Path.cwd() / ".env"
    if cwd_env.is_file():
        return cwd_env
    if running_from_source():
        return SOURCE_ROOT / ".env"
    return user_home() / ".env"


def config_candidates() -> list[Path]:
    """Lowest priority first. Later files override earlier ones, but not the process environment."""
    paths = [
        user_home() / "config.env",
        user_home() / ".env",
    ]
    if running_from_source():
        paths.append(SOURCE_ROOT / ".env")
    cwd_env = Path.cwd() / ".env"
    if cwd_env not in paths:
        paths.append(cwd_env)
    return paths


def example_config_text() -> str:
    packaged = PACKAGE_DIR / "env.example"
    if packaged.is_file():
        return packaged.read_text(encoding="utf-8")
    source = SOURCE_ROOT / ".env.example"
    if source.is_file():
        return source.read_text(encoding="utf-8")
    return (
        "ARAVEN_PROXY_USER=proxy\n"
        "ARAVEN_PROXY_PASSWORD=choose-a-password\n"
        "ARAVEN_PROXY_PROXY_PORT=8888\n"
        "ARAVEN_PROXY_UI_PORT=9090\n"
    )


def addon_path() -> Path:
    return PACKAGE_DIR / "proxy_addon.py"
