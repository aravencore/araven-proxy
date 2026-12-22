from pathlib import Path

from araven_proxy.config import load_config


def test_config_file_sets_missing_values(tmp_path: Path, monkeypatch) -> None:
    path = tmp_path / "config.env"
    path.write_text(
        "ARAVEN_PROXY_USER=devuser\nARAVEN_PROXY_PASSWORD=from-file\n",
        encoding="utf-8",
    )
    monkeypatch.delenv("ARAVEN_PROXY_USER", raising=False)
    monkeypatch.delenv("ARAVEN_PROXY_PASSWORD", raising=False)
    load_config(path)
    import os

    assert os.environ["ARAVEN_PROXY_USER"] == "devuser"
    assert os.environ["ARAVEN_PROXY_PASSWORD"] == "from-file"


def test_ensure_user_config_creates_editable_env(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr("araven_proxy.config.config_path", lambda: tmp_path / ".env")
    monkeypatch.setattr("araven_proxy.config.user_home", lambda: tmp_path)
    from araven_proxy.config import ensure_user_config

    path = ensure_user_config()
    assert path == tmp_path / ".env"
    text = path.read_text(encoding="utf-8")
    assert "ARAVEN_PROXY_USER=" in text
    path.write_text("ARAVEN_PROXY_USER=edited\nARAVEN_PROXY_PASSWORD=updated\n", encoding="utf-8")
    monkeypatch.delenv("ARAVEN_PROXY_USER", raising=False)
    monkeypatch.delenv("ARAVEN_PROXY_PASSWORD", raising=False)
    load_config(path)
    import os

    assert os.environ["ARAVEN_PROXY_USER"] == "edited"
    assert os.environ["ARAVEN_PROXY_PASSWORD"] == "updated"


def test_environment_overrides_config_file(tmp_path: Path, monkeypatch) -> None:
    path = tmp_path / "config.env"
    path.write_text("ARAVEN_PROXY_USER=from-file\n", encoding="utf-8")
    monkeypatch.setenv("ARAVEN_PROXY_USER", "from-env")
    load_config(path)
    import os

    assert os.environ["ARAVEN_PROXY_USER"] == "from-env"
