# Araven Proxy

Open-source local HTTP(S) proxy. See what a phone or app sends, in any browser.

Araven Proxy runs on your computer. A device on the same Wi-Fi sends traffic through it. A browser on that network shows the live request list: method, URL, status, headers, and body.

- Intended GitHub home: https://github.com/aravencore/araven-proxy
- License: [Apache License 2.0](LICENSE)
- Publisher: Induva Labs PVT LTD
- Website: not published yet. Use this repository README until a site exists.

## Product description

Araven Proxy is a local debugging tool for developers. It records HTTP and HTTPS requests that you choose to send through it, then shows them in a browser.

It is useful when you need to see:

- which API an app called
- request and response headers
- status codes and timing
- JSON and text bodies

It is a traffic viewer. It is not a VPN, not a content-protection system, and not a scanner that probes other people's servers.

## Community and Pro

| Plan | Price | What you get |
|---|---|---|
| **Community** | Free | This repository. Proxy, browser UI, QR setup, search, filters, redaction, and the integration guides below. Apache-2.0. |
| **Pro** | Paid add-on from Induva Labs PVT LTD | HAR export, saved sessions, saved filters, request replay, and a larger history. Unlocked with `license.jwt`. Not included in this repository. |

Community is free to run.

## What you can inspect

| Visible | Not visible |
|---|---|
| Method, URL, host, path, status, duration | Traffic that never used the proxy |
| Request and response headers | Secrets: `Authorization`, cookies, tokens, signatures (redacted) |
| Text and JSON bodies, with a size limit | Full binary bodies |
| TLS errors when the app rejects the lab certificate | App logs such as Android `logcat` |

## How to use

Community is free and open source.

Preferred install: **pip**. Git clone is optional.

Requirements: Python 3.10 or newer.

On Ubuntu, install inside a virtual environment. System `pip install` is blocked.

Local source folder, use this now:

```bash
python3 -m venv .venv
.venv/bin/pip install .
cp .env.example .env
# edit .env: ARAVEN_PROXY_USER and ARAVEN_PROXY_PASSWORD
.venv/bin/araven-proxy start
```

After PyPI publish:

```bash
python3 -m venv .venv
.venv/bin/pip install araven-proxy
.venv/bin/araven-proxy start
```

Windows after publish:

```bat
py -m venv .venv
.venv\Scripts\pip install araven-proxy
.venv\Scripts\araven-proxy start
```

See [Install](docs/install.md) and [Configure](docs/configure.md).

Then:

1. Open the Login or UI URL printed in the terminal. Default UI port is **9090**.
2. Sign in with the User and Password printed at start, or the values in `.env`. Default user is `proxy`.
3. On the phone, scan the QR code or open the setup URL.
4. Download and install the CA certificate.
5. Set the phone Wi-Fi proxy to the printed host and port. Default proxy port is **8888**.
6. Use the app. Requests appear in the browser.
7. Press **Ctrl+C** to stop. Set the phone proxy back to **None**.

Optional:

```bash
araven-proxy status
araven-proxy stop
araven-proxy config
araven-proxy start --proxy-port 8082 --ui-port 9092
```

Developers can update login and ports after pip install. Run `araven-proxy config`, edit the printed `.env` file, then restart. A `.env` in the current folder is also loaded. Environment variables override the file. CLI flags override both. See [Configure](docs/configure.md).

## Integration guides

| Guide | Use it when |
|---|---|
| [Install](docs/install.md) | pip, ZIP, or optional clone on macOS, Windows, Linux |
| [Configure](docs/configure.md) | UI username and password |
| [How to use](docs/how-to-use.md) | First run on a laptop and phone |
| [Architecture](docs/architecture.md) | You want the design before integrating |
| [Android](docs/android.md) | A physical Android device |
| [Android emulator](docs/android-emulator.md) | Android Studio emulator |
| [Android debug trust](docs/android-app-debug.md) | Your own debug app must trust the user CA |
| [iOS](docs/ios.md) | iPhone or iPad on the same Wi-Fi |
| [Desktop](docs/desktop.md) | Chrome or the system proxy |
| [curl and scripts](docs/curl.md) | Command-line clients |
| [Limits](docs/limits.md) | An app does not appear |
| [Troubleshooting](docs/troubleshooting.md) | Empty list, TLS errors, ports |
| [Security](docs/security.md) | Who may be inspected |
| [License](docs/license.md) | What the open-source license allows |
| [Validate](docs/validate.md) | Sample backend and Android app checks |

## Tests

```bash
python3 -m venv .venv
.venv/bin/pip install -e ".[test]"
.venv/bin/araven-proxy start --help
.venv/bin/python -m pytest -q
```

## Open source

Araven Proxy Community is licensed under the [Apache License, Version 2.0](LICENSE).

You may use, copy, modify, and distribute it, including in commercial products, if you keep the license, notices, and attribution. The license does not grant trademark rights in the names Araven, Araven Proxy, or Induva Labs. A fork may say it is based on Araven Proxy. It may not present itself as official Induva Labs software.

Third-party components are listed in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). The proxy engine is [mitmproxy](https://mitmproxy.org/) (MIT).

Inspect only devices and apps you own or are authorized to test.
