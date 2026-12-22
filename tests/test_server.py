from fastapi.testclient import TestClient

from araven_proxy.auth import COOKIE_NAME, check_password, safe_next_path
from araven_proxy.server import app, store

USER = "proxy"
PASSWORD = "test-proxy-pass"


def _client() -> TestClient:
    return TestClient(app)


def _login(client: TestClient, password: str = PASSWORD) -> None:
    response = client.post(
        "/login",
        data={"username": USER, "password": password, "next": "/"},
        follow_redirects=False,
    )
    assert response.status_code == 303
    assert COOKIE_NAME in response.cookies


def test_health_is_public() -> None:
    payload = _client().get("/health").json()
    assert payload["ok"] is True
    assert payload["edition"] in {"community", "pro"}


def test_ui_requires_login() -> None:
    response = _client().get("/", follow_redirects=False)
    assert response.status_code == 302
    assert "/login" in response.headers["location"]


def test_login_then_ui() -> None:
    client = _client()
    _login(client)
    response = client.get("/")
    assert response.status_code == 200
    assert "Araven Proxy" in response.text
    assert "Sign out" in response.text
    assert 'href="https://github.com/aravencore/araven-proxy"' in response.text
    assert ">GitHub</a>" in response.text


def test_setup_is_public_for_phone_setup() -> None:
    response = _client().get("/setup", follow_redirects=False)
    assert response.status_code == 200
    assert ">Web</button>" in response.text
    assert ">Android</button>" in response.text
    assert ">iOS</button>" in response.text
    assert "Android emulator" not in response.text


def test_bad_password() -> None:
    response = _client().post(
        "/login",
        data={"username": USER, "password": "wrong", "next": "/setup"},
        follow_redirects=False,
    )
    assert response.status_code == 303
    assert "error=1" in response.headers["location"]
    assert "next=" in response.headers["location"]


def test_clear_flows_requires_login() -> None:
    store.add({"id": "example"})
    denied = _client().delete("/api/flows")
    assert denied.status_code == 401
    client = _client()
    _login(client)
    assert client.delete("/api/flows").json() == {"cleared": True}
    assert len(store) == 0


def test_setup_and_qr_are_public() -> None:
    client = _client()
    setup = client.get("/setup").text
    assert "Araven Proxy" in setup
    assert ">Web</button>" in setup
    assert ">Android</button>" in setup
    assert ">iOS</button>" in setup
    assert "Android emulator" not in setup
    assert "Download the certificate" in setup
    assert "Import the certificate in Chrome" in setup
    assert "Copy this link and paste it in the browser address bar to import the certificate." in setup
    assert "Enable manual proxy" in setup
    assert "Ask an AI model for your device" in setup
    assert "Copy the prompt below and paste it into an AI model." in setup
    assert setup.count("Integration and other questions") == 3
    assert setup.count("https://github.com/aravencore/araven-proxy") == 3
    assert setup.count("Open GitHub guides") == 3
    assert "answers to common doubts" in setup
    assert "Phone and computer must be on the same Wi-Fi" in setup
    assert "Copy host" in setup
    assert "Copy port" in setup
    assert "macOS:" in setup
    assert "Windows:" in setup
    assert "Open viewer on the computer" in setup
    assert setup.count("<details") >= 8
    assert setup.count("Copy prompt") == 3
    assert "ChatGPT" not in setup
    assert "10.0.2.2" not in setup
    assert "No ADB devices yet" not in setup
    assert "USB debugging" in setup
    assert "adb shell settings put global http_proxy" in setup
    assert "VPN &amp; Device Management" in setup
    assert "Certificate Trust Settings" in setup
    assert "Configure Proxy" in setup
    assert setup.count("How this proxy works") == 2
    assert setup.count("Check setup") == 3
    assert "Apache-2.0 open source" in setup
    assert "Your device" in setup
    assert "SHA-256 fingerprint" not in setup
    assert "Network Proxy" in setup
    assert "chrome://certificate-manager/" in setup
    assert 'href="chrome://' not in setup
    assert "Firefox" not in setup
    assert "127.0.0.1:8888" not in setup
    assert setup.count("Download CA") >= 3
    assert "/qr.svg" in setup
    assert "/cert" in setup
    assert "induva.stack.url" not in setup
    assert client.get("/qr.svg").headers["content-type"] == "image/svg+xml"
    assert client.get("/cert").status_code in {200, 503}


def test_safe_next_path() -> None:
    assert safe_next_path("/setup") == "/setup"
    assert safe_next_path("https://evil.example") == "/"
    assert safe_next_path("//evil.example") == "/"


def test_check_password() -> None:
    assert check_password(USER, PASSWORD)
    assert not check_password(USER, "nope")


def test_login_page_is_branded() -> None:
    text = _client().get("/login").text
    assert "Araven Proxy" in text
    assert "See what your app sends" in text
    assert "/assets/logo.svg" in text
    assert 'name="showSecrets"' in text
    assert "Show secrets" in text
    assert "Apache-2.0 open source" in text


def test_inspector_has_no_settings_button() -> None:
    client = _client()
    _login(client)
    text = client.get("/").text
    assert "Settings" not in text
    assert "Copied to clipboard" in text
    assert "copy-btn" in text
    assert "Copy as cURL" in text
    assert text.count(">JSON</button>") == 4
    assert text.count(">RAW</button>") == 4
    assert "Apache-2.0" in text
    assert 'href="https://github.com/aravencore/araven-proxy"' in text
    assert 'id="hostFilter"' in text
    assert ">HTTPS</button>" in text
    assert ">HTTP</button>" in text
    assert ">2xx</button>" in text


def test_secrets_hidden_unless_login_toggle_selected() -> None:
    store.clear()
    store.add(
        {
            "id": "secret-flow",
            "url": "https://example.test/?token=[REDACTED]",
            "request": {"headers": {"Authorization": "[REDACTED]"}, "body": None},
            "response": {"headers": {}, "body": None},
            "secret": {
                "url": "https://example.test/?token=real-token",
                "request": {"headers": {"Authorization": "Bearer real-token"}, "body": None},
                "response": {"headers": {}, "body": None},
            },
        }
    )
    client = _client()
    _login(client)
    hidden = client.get("/api/flows").json()["flows"][0]
    assert hidden["request"]["headers"]["Authorization"] == "[REDACTED]"
    assert "secret" not in hidden

    revealed = _client()
    response = revealed.post(
        "/login",
        data={"username": USER, "password": PASSWORD, "next": "/", "showSecrets": "1"},
        follow_redirects=False,
    )
    assert response.status_code == 303
    shown = revealed.get("/api/flows").json()["flows"][0]
    assert shown["request"]["headers"]["Authorization"] == "Bearer real-token"
    assert shown["url"].endswith("token=real-token")
    store.clear()


def test_community_hides_replay_payload() -> None:
    store.clear()
    store.add({"id": "secret", "replay": {"url": "https://example.test"}})
    client = _client()
    _login(client)
    flows = client.get("/api/flows").json()["flows"]
    assert flows[0]["id"] == "secret"
    assert "replay" not in flows[0]
    store.clear()
