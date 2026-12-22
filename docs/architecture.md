# Architecture

Araven Proxy is a local HTTP(S) inspector. One process starts a proxy and a browser UI. The phone or app sends traffic to the proxy. The UI lists what passed through.

```text
Phone, emulator, browser, or script
        |
        | HTTP or HTTPS
        v
Computer :8888  (mitmproxy)
        |
        +--> origin server (API, website, media)
        |
        +--> flow addon (redact, then POST JSON)
                    |
                    v
             Computer :9090
             browser UI + WebSocket
```

## Processes

| Piece | Role |
|---|---|
| `araven-proxy` launcher | Creates a virtualenv, then starts the supervisor |
| Supervisor | Starts the UI server and `mitmdump`, prints URLs, QR, and login |
| mitmproxy | Accepts the proxy connection, forwards requests, records flows |
| Local CA | Unique Araven Proxy CA created on first start under `.state/`. Installed only on devices you are testing |
| Flow addon | Turns a finished request into JSON and sends it to the UI |
| Redaction | Replaces authorization headers, cookies, tokens, and signatures before the UI stores them |
| Flow store | Keeps about the last 500 requests in memory. Restart clears them |
| Browser UI | Search, filters, request detail, setup page, certificate download |
| Session cookie | Protects the UI on the local network |

## Ports

| Port | Purpose |
|---|---|
| 8888 | Default HTTP proxy. Clients point here |
| 9090 | Default browser UI, setup page, certificate download, WebSocket |

Both listen on the LAN interface so a phone on the same Wi-Fi can reach them. Do not publish these ports on the public internet.

Override order: `--proxy-port` / `--ui-port`, then `ARAVEN_PROXY_PROXY_PORT` / `ARAVEN_PROXY_UI_PORT`, then `.env`, then the defaults.

## HTTPS

For plain HTTP, the proxy only needs the client to use it.

For HTTPS, the client must trust the Araven Proxy CA. The setup page downloads that certificate. Android and iOS require the user to confirm installation. A QR code cannot install the certificate or change Wi-Fi settings by itself.

Apps that pin certificates, or that ignore user-installed CAs, will fail TLS or will not show bodies. A debug build of your own app can trust user CAs. See [Android debug trust](android-app-debug.md).

## What is stored

- Request metadata and redacted headers
- A bounded preview of text and JSON bodies
- The CA and UI password under `.state/` on the computer running Araven Proxy

`.state/` is local and must not be committed.

## What this design leaves out

- No VPN and no traffic capture for cellular data
- No rewrite, replay, or mock server in v0.1
- No device log stream
- No decryption of application payloads beyond what TLS inspection already shows
