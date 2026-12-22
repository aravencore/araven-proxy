from pathlib import Path

from araven_proxy.auth import ensure_credentials


def test_password_from_env_is_marked_configured(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("ARAVEN_PROXY_STATE", str(tmp_path))
    monkeypatch.setenv("ARAVEN_PROXY_USER", "proxy")
    monkeypatch.setenv("ARAVEN_PROXY_PASSWORD", "from-env-password")
    monkeypatch.setattr("araven_proxy.auth.ensure_user_config", lambda: tmp_path / ".env")
    monkeypatch.setattr("araven_proxy.auth.load_config", lambda: None)
    user, password, from_config = ensure_credentials()
    assert user == "proxy"
    assert password == "from-env-password"
    assert from_config is True


def test_generated_password_is_not_marked_configured(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("ARAVEN_PROXY_STATE", str(tmp_path))
    monkeypatch.setenv("ARAVEN_PROXY_USER", "proxy")
    monkeypatch.delenv("ARAVEN_PROXY_PASSWORD", raising=False)
    monkeypatch.setattr("araven_proxy.auth.ensure_user_config", lambda: tmp_path / ".env")
    monkeypatch.setattr("araven_proxy.auth.load_config", lambda: None)
    user, password, from_config = ensure_credentials()
    assert user == "proxy"
    assert password
    assert from_config is False
    assert (tmp_path / "ui-password").is_file()
