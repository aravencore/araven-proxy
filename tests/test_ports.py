from pathlib import Path

from araven_proxy.__main__ import resolve_ports
from araven_proxy.config import load_config


def test_default_ports(monkeypatch) -> None:
    monkeypatch.setattr("araven_proxy.__main__.load_config", lambda: None)
    monkeypatch.delenv("ARAVEN_PROXY_PROXY_PORT", raising=False)
    monkeypatch.delenv("ARAVEN_PROXY_UI_PORT", raising=False)
    assert resolve_ports(None, None) == (8888, 9090)


def test_env_overrides_defaults(monkeypatch) -> None:
    monkeypatch.setattr("araven_proxy.__main__.load_config", lambda: None)
    monkeypatch.setenv("ARAVEN_PROXY_PROXY_PORT", "8082")
    monkeypatch.setenv("ARAVEN_PROXY_UI_PORT", "9092")
    assert resolve_ports(None, None) == (8082, 9092)


def test_cli_overrides_environment(monkeypatch) -> None:
    monkeypatch.setattr("araven_proxy.__main__.load_config", lambda: None)
    monkeypatch.setenv("ARAVEN_PROXY_PROXY_PORT", "8082")
    monkeypatch.setenv("ARAVEN_PROXY_UI_PORT", "9092")
    assert resolve_ports(7777, 9099) == (7777, 9099)


def test_dotenv_overrides_defaults(tmp_path: Path, monkeypatch) -> None:
    path = tmp_path / ".env"
    path.write_text(
        "ARAVEN_PROXY_PROXY_PORT=8082\nARAVEN_PROXY_UI_PORT=9092\n",
        encoding="utf-8",
    )
    monkeypatch.delenv("ARAVEN_PROXY_PROXY_PORT", raising=False)
    monkeypatch.delenv("ARAVEN_PROXY_UI_PORT", raising=False)
    monkeypatch.setattr("araven_proxy.__main__.load_config", lambda: load_config(path))
    assert resolve_ports(None, None) == (8082, 9092)


def test_environment_overrides_dotenv(tmp_path: Path, monkeypatch) -> None:
    path = tmp_path / ".env"
    path.write_text(
        "ARAVEN_PROXY_PROXY_PORT=8082\nARAVEN_PROXY_UI_PORT=9092\n",
        encoding="utf-8",
    )
    monkeypatch.setenv("ARAVEN_PROXY_PROXY_PORT", "7777")
    monkeypatch.setenv("ARAVEN_PROXY_UI_PORT", "9099")
    monkeypatch.setattr("araven_proxy.__main__.load_config", lambda: load_config(path))
    assert resolve_ports(None, None) == (7777, 9099)
