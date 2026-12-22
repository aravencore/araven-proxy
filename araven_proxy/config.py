from __future__ import annotations

import os
from pathlib import Path

from araven_proxy.paths import config_candidates, config_path, example_config_text, user_home


def _apply_file(path: Path) -> None:
    if not path.is_file():
        return
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError:
        return
    for raw in lines:
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        name, value = line.split("=", 1)
        key = name.strip()
        if not key or os.environ.get(key):
            continue
        os.environ[key] = value.strip().strip("'").strip('"')


def load_config(path: Path | None = None) -> Path | None:
    """Load ARAVEN_PROXY_* values from config files without overriding the environment."""
    if path is not None:
        _apply_file(path)
        return path if path.is_file() else None
    loaded = None
    for candidate in reversed(config_candidates()):
        if candidate.is_file():
            _apply_file(candidate)
            if loaded is None:
                loaded = candidate
    return loaded


def ensure_user_config() -> Path:
    """Create the editable .env for a pip/pipx install if it does not exist."""
    target = config_path()
    if target.is_file():
        return target
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(example_config_text(), encoding="utf-8")
    try:
        target.chmod(0o600)
    except OSError:
        pass
    user_home().mkdir(parents=True, exist_ok=True)
    return target
