from __future__ import annotations

import asyncio
import html
import io
from pathlib import Path
from typing import Any

import qrcode
from qrcode.image.svg import SvgPathImage
from urllib.parse import parse_qs, quote

from fastapi import FastAPI, HTTPException, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles

from araven_proxy.auth import (
    COOKIE_NAME,
    SESSION_TTL_SECONDS,
    check_password,
    ensure_credentials,
    safe_next_path,
    sign_session,
    verify_session,
)
from araven_proxy.network import env, lan_ip
from araven_proxy.paths import default_state_root, web_root
from araven_proxy.store import FlowStore

TOOL_ROOT = Path(__file__).resolve().parent.parent
WEB_ROOT = web_root()
STATE_ROOT = Path(env("ARAVEN_PROXY_STATE", str(default_state_root())))
CA_PATH = Path(
    env(
        "ARAVEN_PROXY_CA",
        str(STATE_ROOT / "mitmproxy" / "mitmproxy-ca-cert.cer"),
    )
)
ADVERTISE_HOST = env("ARAVEN_PROXY_ADVERTISE_HOST", "127.0.0.1")
UI_PORT = int(env("ARAVEN_PROXY_UI_PORT", "9090"))
PROXY_PORT = int(env("ARAVEN_PROXY_PROXY_PORT", "8888"))
PRO_ENABLED = False
GITHUB_REPO = "https://github.com/aravencore/araven-proxy"

app = FastAPI(title="Araven Proxy", docs_url=None, redoc_url=None)
app.mount("/assets", StaticFiles(directory=WEB_ROOT), name="assets")


@app.middleware("http")
async def disable_asset_cache(request: Request, call_next):
    response = await call_next(request)
    if request.url.path.startswith("/assets/"):
        response.headers["Cache-Control"] = "no-store"
    return response
store = FlowStore(limit=500)

PUBLIC_PATHS = {"/health", "/login", "/logout", "/favicon.ico", "/setup", "/cert", "/qr.svg"}
PUBLIC_PREFIXES = ("/assets/",)


class SocketHub:
    def __init__(self) -> None:
        self._clients: set[WebSocket] = set()
        self._lock = asyncio.Lock()

    async def connect(self, socket: WebSocket) -> None:
        await socket.accept()
        async with self._lock:
            self._clients.add(socket)

    async def disconnect(self, socket: WebSocket) -> None:
        async with self._lock:
            self._clients.discard(socket)

    async def broadcast(self, message: dict[str, Any]) -> None:
        async with self._lock:
            clients = list(self._clients)
        stale: list[WebSocket] = []
        for socket in clients:
            try:
                await socket.send_json(message)
            except Exception:
                stale.append(socket)
        if stale:
            async with self._lock:
                for socket in stale:
                    self._clients.discard(socket)


hub = SocketHub()
ensure_credentials()


def _session_user(request: Request) -> str | None:
    return verify_session(request.cookies.get(COOKIE_NAME))


def _is_loopback(host: str) -> bool:
    return host in {"127.0.0.1", "::1"}


def _public_host() -> str:
    if ADVERTISE_HOST in {"127.0.0.1", "localhost", "::1"}:
        detected = lan_ip()
        if detected not in {"127.0.0.1", "localhost", "::1"}:
            return detected
    return ADVERTISE_HOST


SECRETS_COOKIE = "araven_proxy_show_secrets"


def _flow_diagram(nodes: list[str], caption: str) -> str:
    parts: list[str] = []
    for index, node in enumerate(nodes):
        if index:
            parts.append('<div class="flow-arrow" aria-hidden="true">→</div>')
        parts.append(f'<div class="flow-node">{html.escape(node)}</div>')
    escaped_caption = html.escape(caption)
    return (
        f'<div class="flow-diagram" role="img" aria-label="{escaped_caption}">'
        + "".join(parts)
        + "</div>"
        + f'<p class="flow-caption">{escaped_caption}</p>'
    )


def _show_secrets(request: Request | WebSocket) -> bool:
    return request.cookies.get(SECRETS_COOKIE) == "1"


def _public_flow(flow: dict[str, Any], *, reveal: bool = False) -> dict[str, Any]:
    public = dict(flow)
    public.pop("replay", None)
    secret = public.pop("secret", None)
    if reveal and isinstance(secret, dict):
        if secret.get("url"):
            public["url"] = secret["url"]
        if isinstance(secret.get("request"), dict):
            public["request"] = secret["request"]
        if isinstance(secret.get("response"), dict):
            public["response"] = secret["response"]
    return public


@app.middleware("http")
async def require_login(request: Request, call_next):
    path = request.url.path
    if path in PUBLIC_PATHS or path.startswith(PUBLIC_PREFIXES):
        return await call_next(request)
    if request.method == "POST" and path == "/api/flows":
        return await call_next(request)
    if _session_user(request):
        return await call_next(request)
    if path.startswith("/api/") or path.startswith("/ws/"):
        return JSONResponse({"error": "unauthorized"}, status_code=401)
    next_path = quote(path)
    if request.url.query:
        next_path += "?" + quote(request.url.query, safe="=&")
    return RedirectResponse(url=f"/login?next={next_path}", status_code=302)


@app.get("/login", include_in_schema=False)
async def login_page(request: Request):
    if _session_user(request):
        return RedirectResponse("/", status_code=302)
    return FileResponse(WEB_ROOT / "login.html")


@app.post("/login", include_in_schema=False)
async def login(request: Request) -> RedirectResponse:
    content_type = request.headers.get("content-type", "")
    show_secrets = False
    if "application/json" in content_type:
        data = await request.json()
        username = str(data.get("username", "")).strip()
        password = str(data.get("password", ""))
        next_path = safe_next_path(str(data.get("next") or "/"))
        show_secrets = bool(data.get("showSecrets"))
    else:
        raw = (await request.body()).decode("utf-8")
        parsed = parse_qs(raw, keep_blank_values=True)
        username = (parsed.get("username") or [""])[0].strip()
        password = (parsed.get("password") or [""])[0]
        next_path = safe_next_path((parsed.get("next") or ["/"])[0])
        show_secrets = (parsed.get("showSecrets") or [""])[0] in {"1", "on", "true", "True"}
    if check_password(username, password):
        response = RedirectResponse(next_path, status_code=303)
        response.set_cookie(
            COOKIE_NAME,
            sign_session(username),
            httponly=True,
            samesite="lax",
            max_age=SESSION_TTL_SECONDS,
            path="/",
        )
        if show_secrets:
            response.set_cookie(
                SECRETS_COOKIE,
                "1",
                httponly=True,
                samesite="lax",
                max_age=SESSION_TTL_SECONDS,
                path="/",
            )
        else:
            response.delete_cookie(SECRETS_COOKIE, path="/")
        return response
    return RedirectResponse(
        f"/login?error=1&next={quote(next_path)}",
        status_code=303,
    )


@app.get("/logout", include_in_schema=False)
async def logout() -> RedirectResponse:
    response = RedirectResponse("/login", status_code=302)
    response.delete_cookie(COOKIE_NAME, path="/")
    response.delete_cookie(SECRETS_COOKIE, path="/")
    return response


@app.get("/", include_in_schema=False)
async def index() -> HTMLResponse:
    page = (WEB_ROOT / "index.html").read_text(encoding="utf-8")
    injection = f"<script>window.ARAVEN_PROXY_PORT={PROXY_PORT};</script>"
    return HTMLResponse(page.replace("</head>", injection + "\n</head>", 1))


@app.get("/health", include_in_schema=False)
async def health() -> dict[str, Any]:
    return {"ok": True, "flows": len(store), "edition": "pro" if PRO_ENABLED else "community"}


@app.get("/api/edition")
async def edition() -> dict[str, Any]:
    return {"edition": "pro" if PRO_ENABLED else "community", "pro": PRO_ENABLED}


@app.get("/api/settings")
async def get_settings(request: Request) -> dict[str, bool]:
    return {"showSecrets": _show_secrets(request)}


@app.post("/api/settings")
async def set_settings(request: Request) -> JSONResponse:
    payload = await request.json()
    show = bool(payload.get("showSecrets")) if isinstance(payload, dict) else False
    response = JSONResponse({"showSecrets": show})
    if show:
        response.set_cookie(
            SECRETS_COOKIE,
            "1",
            httponly=True,
            samesite="lax",
            max_age=SESSION_TTL_SECONDS,
            path="/",
        )
    else:
        response.delete_cookie(SECRETS_COOKIE, path="/")
    return response


@app.get("/api/flows")
async def flows(request: Request) -> dict[str, Any]:
    reveal = _show_secrets(request)
    return {"flows": [_public_flow(flow, reveal=reveal) for flow in store.all()]}


@app.post("/api/flows", status_code=202)
async def ingest(request: Request) -> JSONResponse:
    # Addon ingestion is local-only. LAN clients may view but cannot inject flows.
    client_host = request.client.host if request.client else ""
    if not _is_loopback(client_host):
        raise HTTPException(status_code=403, detail="Local ingestion only")
    value = await request.json()
    if not isinstance(value, dict) or not isinstance(value.get("id"), str):
        raise HTTPException(status_code=400, detail="Invalid flow")
    store.add(value)
    await hub.broadcast(
        {
            "type": "flow",
            "flow": _public_flow(value),
            "revealed": _public_flow(value, reveal=True),
        }
    )
    return JSONResponse({"accepted": True}, status_code=202)


@app.delete("/api/flows")
async def clear_flows() -> dict[str, bool]:
    store.clear()
    await hub.broadcast({"type": "clear"})
    return {"cleared": True}


@app.websocket("/ws/flows")
async def flow_socket(socket: WebSocket) -> None:
    if not verify_session(socket.cookies.get(COOKIE_NAME)):
        await socket.close(code=4401)
        return
    await hub.connect(socket)
    reveal = _show_secrets(socket)
    try:
        await socket.send_json(
            {
                "type": "snapshot",
                "flows": [_public_flow(flow, reveal=reveal) for flow in store.all()],
            }
        )
        while True:
            await socket.receive_text()
    except WebSocketDisconnect:
        pass
    finally:
        await hub.disconnect(socket)


@app.get("/qr.svg", include_in_schema=False)
async def qr() -> Response:
    setup_url = f"http://{_public_host()}:{UI_PORT}/setup"
    image = qrcode.make(setup_url, image_factory=SvgPathImage)
    output = io.BytesIO()
    image.save(output)
    return Response(output.getvalue(), media_type="image/svg+xml")


@app.get("/cert", include_in_schema=False)
async def certificate() -> FileResponse:
    if not CA_PATH.is_file():
        raise HTTPException(
            status_code=503,
            detail="Certificate is still being created; refresh in a few seconds.",
        )
    return FileResponse(
        CA_PATH,
        media_type="application/x-x509-ca-cert",
        filename="araven-proxy-ca.cer",
    )


@app.get("/setup", include_in_schema=False)
async def setup() -> HTMLResponse:
    host = html.escape(_public_host())
    proxy = f"{host}:{PROXY_PORT}"
    cert_url = f"http://{host}:{UI_PORT}/cert"
    setup_url = f"http://{host}:{UI_PORT}/setup"
    overview_diagram = _flow_diagram(
        ["Your device", "Araven Proxy", "Website or API"],
        "The CA lets Araven Proxy decrypt HTTPS from devices that trust it, show the request in the inspector, then forward it to the real server.",
    )
    android_diagram = _flow_diagram(
        ["Android phone", "Wi-Fi or ADB proxy", "Araven Proxy", "Website or API"],
        "The phone sends HTTP and HTTPS to Araven Proxy. After the CA is trusted, HTTPS can be shown in the inspector, then forwarded to the real server.",
    )
    ios_diagram = _flow_diagram(
        ["iPhone or iPad", "Wi-Fi HTTP proxy", "Araven Proxy", "Website or API"],
        "The device sends traffic to Araven Proxy. The trusted CA lets HTTPS appear in the inspector, then the proxy forwards the request to the real server.",
    )
    github_help = f"""      <details class="step-card docs-help">
        <summary>
          <p class="step-label">Guides</p>
          <h2>Integration and other questions</h2>
        </summary>
        <p>Open the Araven Proxy GitHub repository for install steps, device setup, and answers to common doubts.</p>
        <p><a class="button secondary" href="{GITHUB_REPO}" target="_blank" rel="noopener noreferrer">Open GitHub guides</a></p>
      </details>"""
    page = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>Set up Araven Proxy</title>
  <link rel="stylesheet" href="/assets/styles.css?v=20261222b">
</head>
<body class="setup-page">
  <main class="setup-card">
    <p class="eyebrow">ARAVEN PROXY</p>
    <h1>Setup</h1>
    <p class="warning">Phone and computer must be on the same Wi-Fi. Turn mobile data off.</p>
    {overview_diagram}
    <div class="setup-toolbar">
      <div class="setup-tabs" role="tablist">
        <button class="setup-tab active" type="button" data-tab="web">Web</button>
        <button class="setup-tab" type="button" data-tab="android">Android</button>
        <button class="setup-tab" type="button" data-tab="ios">iOS</button>
      </div>
      <div class="setup-pin">
        <div>
          <span>Host</span>
          <code id="pinHost">{host}</code>
          <button type="button" data-copy="pinHost">Copy host</button>
        </div>
        <div>
          <span>Port</span>
          <code id="pinPort">{PROXY_PORT}</code>
          <button type="button" data-copy="pinPort">Copy port</button>
        </div>
      </div>
    </div>

    <section id="tab-web" class="setup-panel">
      <div class="step-card">
        <p class="step-label">Step 1</p>
        <h2>Download the certificate</h2>
        <p>Scan the QR code, or download the CA on this computer.</p>
        <img class="qr" src="/qr.svg" alt="QR code to this setup page" width="148" height="148">
        <a class="button" href="{cert_url}">Download CA</a>
      </div>
      <div class="step-card">
        <p class="step-label">Step 2</p>
        <h2>Import the certificate in Chrome</h2>
        <p>Copy this link and paste it in the browser address bar to import the certificate.</p>
        <div class="proxy-value"><code id="chromeCertUrl">chrome://certificate-manager/</code>
          <button type="button" data-copy="chromeCertUrl">Copy</button>
        </div>
        <p>Then import the CA and trust it for websites.</p>
      </div>
      <div class="step-card">
        <p class="step-label">Step 3</p>
        <h2>Enable manual proxy</h2>
        <p>Turn on Manual proxy and enter this host and port. Use the same values for HTTP and HTTPS. Do not add a space after the IP.</p>
        <div class="proxy-fields">
          <div><span>Host</span><code id="webHost">{host}</code></div>
          <div><span>Port</span><code id="webPort">{PROXY_PORT}</code></div>
        </div>
        <div class="proxy-value"><code id="webProxy">{proxy}</code>
          <button type="button" data-copy="webProxy">Copy</button>
        </div>
        <p>Ubuntu: Settings → Network → Network Proxy → Manual.</p>
        <p>macOS: System Settings → Network → Wi-Fi → Details → Proxies. Turn on Web Proxy (HTTP) and Secure Web Proxy (HTTPS).</p>
        <p>Windows: Settings → Network &amp; internet → Proxy → Manual proxy setup. Turn on Use a proxy server.</p>
        <p>Restart the browser after the proxy is set.</p>
      </div>
      <div class="step-card">
        <p class="step-label">Step 4</p>
        <h2>Check setup</h2>
        <p>Open a website in Chrome and confirm the request appears in the Araven Proxy UI.</p>
        <p>If the list stays empty, the browser is not using the proxy.</p>
      </div>
      <div class="step-card">
        <p class="step-label">Disconnect</p>
        <h2>Turn the proxy off and remove the certificate</h2>
        <p>Set Network Proxy to Off. Then remove the imported browser certificate.</p>
      </div>
      <details class="step-card">
        <summary>
          <p class="step-label">Need help?</p>
          <h2>Ask an AI model for your device</h2>
        </summary>
        <p>Copy the prompt below and paste it into an AI model. Replace the last line with your device and browser, then follow the steps it gives you.</p>
        <pre class="setup-cmd" id="webPrompt">I am setting up Araven Proxy on my computer.
LAN IP / proxy host: {host}
Proxy port: {PROXY_PORT}
Certificate download: {cert_url}
Give exact steps for my operating system and browser to:
1. Import and trust the Araven CA certificate
2. Enable a manual HTTP and HTTPS proxy with the host and port above
3. Disconnect by turning the proxy off and removing the certificate
My device and browser are: [Mac / Windows / Ubuntu / other] + Chrome</pre>
        <button type="button" data-copy="webPrompt">Copy prompt</button>
      </details>
{github_help}
    </section>

    <section id="tab-android" class="setup-panel" hidden>
      <div class="step-card">
        <p class="step-label">Step 1</p>
        <h2>Download the certificate</h2>
        <p>Scan the QR code on the phone, then download the CA.</p>
        <img class="qr" src="/qr.svg" alt="QR code to this setup page" width="148" height="148">
        <a class="button" href="{cert_url}">Download CA</a>
      </div>
      <div class="step-card">
        <p class="step-label">Step 2</p>
        <h2>Install the certificate</h2>
        <p>Settings → Security → Install a certificate → CA certificate.</p>
      </div>
      <div class="step-card">
        <p class="step-label">Step 3</p>
        <h2>Enable manual proxy</h2>
        <div class="proxy-fields">
          <div><span>Host</span><code>{host}</code></div>
          <div><span>Port</span><code>{PROXY_PORT}</code></div>
        </div>
        <div class="proxy-value"><code id="androidProxy">{proxy}</code>
          <button type="button" data-copy="androidProxy">Copy</button>
        </div>
        <p>Wi-Fi: Settings → Network → Internet → your network → Proxy → Manual.</p>
      </div>
      <div class="step-card">
        <p class="step-label">Step 4</p>
        <h2>Check setup</h2>
        <p>Open the app or a website and confirm the request appears in the Araven Proxy UI.</p>
        <p>If the list stays empty, the phone is not using the proxy.</p>
      </div>
      <div class="step-card">
        <p class="step-label">Disconnect</p>
        <h2>Turn the proxy off and remove the certificate</h2>
        <p>Set Wi-Fi proxy to None. Then remove the user CA.</p>
      </div>
      <details class="step-card">
        <summary>
          <p class="step-label">Optional</p>
          <h2>Enable USB debugging and set the proxy with commands</h2>
        </summary>
        <p>On the phone: Settings → About phone → tap Build number 7 times → Developer options → USB debugging. Connect the phone by USB.</p>
        <pre class="setup-cmd" id="androidAdbOn">adb devices
adb shell settings put global http_proxy {proxy}</pre>
        <button type="button" data-copy="androidAdbOn">Copy commands</button>
        <p>Turn the command proxy off with:</p>
        <pre class="setup-cmd" id="androidAdbOff">adb shell settings put global http_proxy :0</pre>
        <button type="button" data-copy="androidAdbOff">Copy disconnect command</button>
      </details>
      <details class="step-card">
        <summary>
          <p class="step-label">Optional</p>
          <h2>How this proxy works</h2>
        </summary>
        {android_diagram}
      </details>
      <details class="step-card">
        <summary>
          <p class="step-label">Need help?</p>
          <h2>Ask an AI model for your device</h2>
        </summary>
        <p>Copy the prompt below and paste it into an AI model. Replace the last line with your phone and Android version, then follow the steps it gives you.</p>
        <pre class="setup-cmd" id="androidPrompt">I am setting up Araven Proxy on Android.
LAN IP / proxy host: {host}
Proxy port: {PROXY_PORT}
Certificate download: {cert_url}
Setup page: {setup_url}
Give exact steps for my Android phone to:
1. Download and install the CA certificate
2. Set a manual Wi-Fi proxy with the host and port above
3. Optionally enable USB debugging and set the proxy with adb
4. Disconnect by turning the proxy off and removing the certificate
My device is: Android phone + Android version</pre>
        <button type="button" data-copy="androidPrompt">Copy prompt</button>
      </details>
{github_help}
    </section>

    <section id="tab-ios" class="setup-panel" hidden>
      <div class="step-card">
        <p class="step-label">Step 1</p>
        <h2>Download the certificate</h2>
        <p>Open this page in Safari, scan the QR code, then download the CA.</p>
        <img class="qr" src="/qr.svg" alt="QR code to this setup page" width="148" height="148">
        <a class="button" href="{cert_url}">Download CA</a>
      </div>
      <div class="step-card">
        <p class="step-label">Step 2</p>
        <h2>Install and trust the certificate</h2>
        <p>Downloading the CA is not enough. Install the profile, then enable full trust.</p>
        <p>Settings → Profile Downloaded, or Settings → General → VPN &amp; Device Management → Install.</p>
        <p>Then Settings → General → About → Certificate Trust Settings → Enable full trust.</p>
      </div>
      <div class="step-card">
        <p class="step-label">Step 3</p>
        <h2>Enable manual proxy</h2>
        <p>Settings → Wi-Fi → i → Configure Proxy → Manual. Enter this server and port.</p>
        <div class="proxy-fields">
          <div><span>Server</span><code>{host}</code></div>
          <div><span>Port</span><code>{PROXY_PORT}</code></div>
        </div>
        <div class="proxy-value"><code id="iosProxy">{proxy}</code>
          <button type="button" data-copy="iosProxy">Copy</button>
        </div>
      </div>
      <div class="step-card">
        <p class="step-label">Step 4</p>
        <h2>Check setup</h2>
        <p>Open a website in Safari and confirm the request appears in the Araven Proxy UI.</p>
      </div>
      <div class="step-card">
        <p class="step-label">Disconnect</p>
        <h2>Turn the proxy off and remove the certificate</h2>
        <p>Set HTTP Proxy to Off. Then remove the profile and turn off certificate trust.</p>
      </div>
      <details class="step-card">
        <summary>
          <p class="step-label">Optional</p>
          <h2>How this proxy works</h2>
        </summary>
        {ios_diagram}
      </details>
      <details class="step-card">
        <summary>
          <p class="step-label">Need help?</p>
          <h2>Ask an AI model for your device</h2>
        </summary>
        <p>Copy the prompt below and paste it into an AI model. Replace the last line with your iPhone or iPad and iOS version, then follow the steps it gives you.</p>
        <pre class="setup-cmd" id="iosPrompt">I am setting up Araven Proxy on iOS.
LAN IP / proxy server: {host}
Proxy port: {PROXY_PORT}
Certificate download: {cert_url}
Setup page: {setup_url}
Give exact steps for my iPhone or iPad to:
1. Download the CA in Safari, install the profile, and enable full trust
2. Set a manual HTTP proxy with the server and port above
3. Check that a Safari request appears in Araven Proxy
4. Disconnect by turning the proxy off and removing the certificate
My device is: [iPhone / iPad] + iOS version</pre>
        <button type="button" data-copy="iosPrompt">Copy prompt</button>
      </details>
{github_help}
    </section>

    <div class="setup-footer">
      <a class="button secondary" href="/">Open viewer on the computer</a>
    </div>
    <p class="count">Apache-2.0 open source · Induva Labs PVT LTD</p>
    <p id="copyStatus" class="count" hidden>Copied to clipboard</p>
    <script>
      async function copyText(value) {{
        try {{
          await navigator.clipboard.writeText(value);
        }} catch {{
          const area = document.createElement("textarea");
          area.value = value;
          document.body.appendChild(area);
          area.select();
          document.execCommand("copy");
          area.remove();
        }}
        document.getElementById("copyStatus").hidden = false;
      }}
      document.querySelectorAll("[data-copy]").forEach((button) => {{
        button.addEventListener("click", () => {{
          copyText(document.getElementById(button.dataset.copy).textContent);
        }});
      }});
      function showTab(name) {{
        document.querySelectorAll(".setup-tab").forEach((item) => item.classList.toggle("active", item.dataset.tab === name));
        document.querySelectorAll(".setup-panel").forEach((panel) => {{
          panel.hidden = panel.id !== "tab-" + name;
        }});
      }}
      document.querySelectorAll(".setup-tab").forEach((tab) => {{
        tab.addEventListener("click", () => showTab(tab.dataset.tab));
      }});
      const ua = navigator.userAgent || "";
      if (/Android/i.test(ua)) showTab("android");
      else if (/iPhone|iPad|iPod/i.test(ua)) showTab("ios");
    </script>
  </main>
</body>
</html>"""
    return HTMLResponse(page)


def _try_enable_pro() -> None:
    global PRO_ENABLED
    if env("ARAVEN_PROXY_ENABLE_PRO") != "1":
        return
    try:
        from araven_proxy_pro.plugin import register
    except ImportError:
        return
    register(app, store, hub)
    PRO_ENABLED = True


_try_enable_pro()
