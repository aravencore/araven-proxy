# Araven Proxy

**Inspect HTTP and HTTPS traffic from phones and apps in any browser.**

Araven Proxy is an open-source, lightweight HTTP/HTTPS debugging proxy that allows developers to inspect network traffic from mobile devices and web applications directly through a browser-based dashboard.

Run it on your computer, point a device on the same Wi-Fi at it, and watch live requests. There is no dedicated desktop application to install. Setup is Python-based, inspection happens in the browser, and Android, iOS, and local web clients can all send traffic through the same local proxy.

[![PyPI](https://img.shields.io/pypi/v/araven-proxy.svg)](https://pypi.org/project/araven-proxy/)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://pypi.org/project/araven-proxy/)
[![License](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)
[![GitHub issues](https://img.shields.io/github/issues/aravencore/araven-proxy.svg)](https://github.com/aravencore/araven-proxy/issues)
[![GitHub](https://img.shields.io/badge/GitHub-aravencore%2Faraven--proxy-181717.svg)](https://github.com/aravencore/araven-proxy)

<p align="center">
  <img src="images/requests.png" alt="Araven Proxy traffic dashboard and request inspector" width="960">
</p>

Python 3.10 or newer is required. Inspect only devices and apps you own or are authorized to test.

## Contents

- [Key features](#key-features)
- [Screenshots](#screenshots)
- [Quick Start](#quick-start)
- [Installation](#installation)
- [Configuration](#configuration)
- [Connecting Android devices](#connecting-android-devices)
- [Connecting iOS devices](#connecting-ios-devices)
- [Connecting a web browser](#connecting-a-web-browser)
- [Using the browser dashboard](#using-the-browser-dashboard)
- [Supported functionality](#supported-functionality)
- [CLI commands](#cli-commands)
- [Requirements and compatibility](#requirements-and-compatibility)
- [Security and HTTPS certificates](#security-and-https-certificates)
- [Troubleshooting](#troubleshooting)
- [Frequently Asked Questions](#frequently-asked-questions)
- [Contributing](#contributing)
- [License](#license)

## Key features

| Feature | What you get |
|---|---|
| HTTP/HTTPS interception | Captures traffic that a device or app sends through the local proxy |
| Browser dashboard | Live request list with method, status, host, path, size, and duration |
| Request and response inspection | Headers and bodies for each captured call |
| JSON and raw viewers | Switch headers and bodies between JSON and raw text |
| Search and filtering | Search URL, method, status, headers, or body; filter by host, API, HTTP, HTTPS, and status class |
| Copy as cURL | Copy the selected request as a `curl` command |
| QR-based setup | Scan the terminal or Setup page QR code to open device setup |
| Android and iOS setup | Guided CA install and manual Wi-Fi proxy steps |
| Secret redaction | Tokens, cookies, and passwords are hidden unless you choose **Show secrets** at sign-in |

## Screenshots

### Traffic dashboard and inspector

The dashboard lists captured requests. Select a row to inspect request headers, request body, response headers, and response body.

<p align="center">
  <img src="images/requests.png" alt="Araven Proxy request and response inspector" width="960">
</p>

### Sign-in

<p align="center">
  <img src="images/login.png" alt="Araven Proxy login page" width="960">
</p>

### Device configuration

The Setup page has **Web**, **Android**, and **iOS** tabs, plus a QR code, host, and port.

<p align="center">
  <img src="images/setup.png" alt="Araven Proxy web setup page" width="720">
</p>

<p align="center">
  <img src="images/setup-android.png" alt="Araven Proxy Android setup" width="720">
</p>

<p align="center">
  <img src="images/setup-ios.png" alt="Araven Proxy iOS setup" width="720">
</p>

### Start output

<p align="center">
  <img src="images/start.png" alt="Araven Proxy start output with proxy host, UI URLs, and setup QR code" width="720">
</p>

## Quick Start

This is the shortest install path. The last two commands are verified `araven-proxy` CLI actions.

```bash
pip install araven-proxy
araven-proxy config
araven-proxy start
```

- `pip install araven-proxy` installs the package and the `araven-proxy` command from [PyPI](https://pypi.org/project/araven-proxy/).
- `araven-proxy config` creates the editable `.env` file if needed and prints its path.
- `araven-proxy start` starts the proxy and the browser dashboard.

On Ubuntu and other systems that block system-wide `pip`, use the virtual environment steps in [Installation](#installation). After `start`, open the **Login** URL printed in the terminal. Default ports are proxy `8888` and dashboard `9090`.

A first inspection usually takes about five minutes, plus any extra time your phone needs to install and trust the CA certificate.

## Installation

Use a virtual environment. That is the reliable path on Ubuntu, macOS, and Windows.

### Ubuntu / Linux

```bash
sudo apt install python3-venv python3-pip
python3 -m venv .venv
.venv/bin/pip install araven-proxy
.venv/bin/araven-proxy config
.venv/bin/araven-proxy start
```

### macOS

```bash
python3 -m venv .venv
.venv/bin/pip install araven-proxy
.venv/bin/araven-proxy config
.venv/bin/araven-proxy start
```

### Windows

```bat
py -m venv .venv
.venv\Scripts\pip install araven-proxy
.venv\Scripts\araven-proxy config
.venv\Scripts\araven-proxy start
```

`config` prints the `.env` path. Edit that file, set a dashboard password, then start again. See [Configuration](#configuration).

When Araven Proxy is running, the terminal prints:

- **Proxy** host and port for the device
- **Login** URL for the dashboard
- **Setup** URL and a QR code for phone setup
- the dashboard username, and whether the password comes from `.env`

Open the Login URL in a browser on the same computer, or use the LAN URL from another device on the same network. Sign in, then connect the phone or browser as described below.

Stop the process with **Ctrl+C**. On Linux and macOS, **Ctrl+Z** only suspends it.

### From source

```bash
git clone https://github.com/aravencore/araven-proxy.git
cd araven-proxy
python3 -m venv .venv
.venv/bin/pip install .
.venv/bin/araven-proxy config
.venv/bin/araven-proxy start
```

On a Linux or macOS source checkout, `./araven-proxy start` creates `.venv` if needed and starts the same CLI.

### Uninstall

#### Linux

```bash
.venv/bin/pip uninstall -y araven-proxy
rm -rf .venv ~/.araven-proxy
```

#### macOS

```bash
.venv/bin/pip uninstall -y araven-proxy
rm -rf .venv ~/.araven-proxy
```

#### Windows

```bat
.venv\Scripts\pip uninstall -y araven-proxy
rmdir /s /q .venv
rmdir /s /q %USERPROFILE%\.araven-proxy
```

Removing `~/.araven-proxy` or `%USERPROFILE%\.araven-proxy` deletes the saved config, generated CA, and local UI password for a pip install.

## Configuration

`araven-proxy config` prints the file to edit. After a pip install, that file is:

| OS | Path | Open with |
|---|---|---|
| Linux | `~/.araven-proxy/.env` | `nano ~/.araven-proxy/.env` |
| macOS | `~/.araven-proxy/.env` | `open -e ~/.araven-proxy/.env` |
| Windows | `%USERPROFILE%\.araven-proxy\.env` | `notepad %USERPROFILE%\.araven-proxy\.env` |

If a `.env` file already exists in the current working directory, that file is used instead. A source checkout uses the project `.env`.

Set these values:

```bash
ARAVEN_PROXY_USER=proxy
ARAVEN_PROXY_PASSWORD=choose-a-password
ARAVEN_PROXY_PROXY_PORT=8888
ARAVEN_PROXY_UI_PORT=9090
```

Change `choose-a-password` before you use the dashboard on a shared network. Save the file, then restart Araven Proxy.

Environment variables override the file. `araven-proxy start --proxy-port` and `--ui-port` override both. If the password is left empty, Araven Proxy generates one, stores it in the local state directory, and prints it at start.

## Connecting Android devices

Phone and computer must use the same Wi-Fi. Turn mobile data off.

1. Start Araven Proxy.
2. On the phone, scan the QR code or open the Setup URL.
3. Download the CA certificate.
4. Install it: **Settings → Security → Encryption & credentials → Install a certificate → CA certificate**.
5. Open Wi-Fi settings for the current network.
6. Set **Proxy = Manual**.
7. Host = the printed LAN IP. Port = `8888`, or the proxy port you configured.
8. Save, then open the app.

<p align="center">
  <img src="images/setup-android.png" alt="Araven Proxy Android setup" width="720">
</p>

Menus vary by phone brand. Android 7 and later apps ignore user-installed CAs unless the app is built to trust them, so Play Store apps usually will not show HTTPS bodies. Use a debug build of an app you control when you need HTTPS inspection.

Optional USB path, after USB debugging is enabled:

```bash
adb devices
adb shell settings put global http_proxy <LAN-IP>:8888
```

Turn that proxy off with:

```bash
adb shell settings put global http_proxy :0
```

When finished: set Wi-Fi proxy to **None** and remove the user CA.

## Connecting iOS devices

1. Start Araven Proxy.
2. Open the Setup URL in Safari.
3. Download the CA certificate.
4. Install the profile: **Settings → Profile Downloaded**, or **Settings → General → VPN & Device Management**.
5. Enable full trust: **Settings → General → About → Certificate Trust Settings**.
6. Set proxy: **Settings → Wi-Fi → i → Configure Proxy → Manual**.
7. Server = the printed LAN IP. Port = `8888`, or the proxy port you configured.

<p align="center">
  <img src="images/setup-ios.png" alt="Araven Proxy iOS setup" width="720">
</p>

Downloading the certificate is not enough on iOS. Install the profile, then enable full trust.

When finished: set HTTP Proxy to **Off**, remove the profile, and turn off certificate trust.

## Connecting a web browser

The Setup page **Web** tab covers desktop browsers.

1. Start Araven Proxy and open the Setup page **Web** tab.
2. Download the CA certificate.
3. In Chrome, open `chrome://certificate-manager/`, import `araven-proxy-ca.cer`, and trust it for websites.
4. Enable a manual HTTP and HTTPS proxy with the printed LAN IP and proxy port.
5. Restart the browser and open a website.

Proxy menus:

- Ubuntu: **Settings → Network → Network Proxy → Manual**
- macOS: **System Settings → Network → Wi-Fi → Details → Proxies**. Turn on Web Proxy (HTTP) and Secure Web Proxy (HTTPS).
- Windows: **Settings → Network & internet → Proxy → Manual proxy setup**

<p align="center">
  <img src="images/setup.png" alt="Araven Proxy web setup" width="720">
</p>

When finished: set the network proxy to **Off** and remove the imported certificate.

## Using the browser dashboard

1. Open the **Login** URL printed in the terminal.
2. Sign in with `ARAVEN_PROXY_USER` and `ARAVEN_PROXY_PASSWORD`.
3. Leave **Show secrets** off unless you need tokens and passwords visible.
4. Open **Phone setup**, or scan the QR code, and connect the device.
5. Use the app. Requests appear in the live list.
6. Select a request to inspect headers and bodies.
7. Use search, the host filter, or the chips for API, Manifest, HTTPS, HTTP, 2xx, 4xx, and 5xx.
8. Copy headers, bodies, or the request as cURL.
9. Use **Pause** to hold the live list, or **Clear** to empty it.
10. Stop with **Ctrl+C**. Set the device proxy back to **None** or **Off**.

The dashboard keeps the latest 500 requests in memory. Restarting Araven Proxy clears that history.

## Supported functionality

| Area | Supported |
|---|---|
| Capture | HTTP and HTTPS requests that pass through the proxy |
| Request list | Time, method, status, type, host/path, size, duration |
| Request details | URL, headers, body, timing, size, and proxy errors |
| Response details | Status, headers, and body |
| Body display | Text, JSON, XML, form, and JavaScript previews; JSON and raw views |
| Search | URL, method, status, headers, and body text |
| Filters | Host, `/api/`, `.m3u8`, HTTP, HTTPS, 2xx, 4xx, 5xx |
| Copy | Request/response headers and bodies, plus Copy as cURL |
| Setup | Public Setup page, QR code, CA download, Android, iOS, and web steps |
| Live updates | New requests appear in the dashboard while capture is running |

Current limits:

- Traffic that never used the proxy does not appear.
- The dashboard stores the latest 500 requests in memory only.
- Text bodies are previewed up to 4096 characters.
- Most binary bodies are omitted. HLS media segments can show a short base64 preview.
- Apps that pin certificates, or that reject user-installed CAs, can fail HTTPS inspection.

## CLI commands

| Command | Purpose |
|---|---|
| `araven-proxy` | Starts the proxy and dashboard. Same as `araven-proxy start`. |
| `araven-proxy start` | Starts the proxy and browser UI. |
| `araven-proxy start --proxy-port 8082 --ui-port 9092` | Starts with custom ports. |
| `araven-proxy start --listen-host 0.0.0.0` | Sets the bind address. Default is `0.0.0.0`. |
| `araven-proxy start --advertise-host <LAN-IP>` | Sets the LAN IP printed for clients. Auto-detected by default. |
| `araven-proxy status` | Shows supervisor state and whether the proxy and UI ports are open. |
| `araven-proxy stop` | Stops a running supervisor. |
| `araven-proxy config` | Creates or shows the editable `.env` path. |
| `araven-proxy --help` | Lists commands. |
| `araven-proxy start --help` | Lists start options. |

In a virtual environment, prefix these commands with `.venv/bin/` on Linux and macOS, or `.venv\Scripts\` on Windows.

## Requirements and compatibility

| Item | Requirement |
|---|---|
| Python | 3.10 or newer |
| Install | `pip`, preferably inside a virtual environment |
| Computer OS | Linux, macOS, and Windows |
| Dashboard | A current web browser |
| Phone or client | Same Wi-Fi as the computer, or the Android `adb` proxy path |
| Network | Device can reach the computer on the proxy port and UI port. Defaults: `8888` and `9090` |

Araven Proxy is a local debugging proxy. It is a traffic viewer for apps and devices you choose to send through it.

## Security and HTTPS certificates

HTTPS interception needs a local certificate authority. Browsers and phones encrypt HTTPS with the real server certificate. Araven Proxy can show that traffic only after the client trusts the Araven Proxy CA and sends the request through the proxy.

On first start, Araven Proxy creates a unique CA:

- pip install: `~/.araven-proxy/mitmproxy/`
- source checkout: `.state/mitmproxy/`

The public certificate is downloaded from the Setup page as `araven-proxy-ca.cer`. The CA private key is stored in `mitmproxy-ca.pem` in that same directory. Keep that directory private. Anyone who has the private key can impersonate HTTPS sites to devices that trust this CA. Do not copy the key to phones, chat, or tickets. `.gitignore` already excludes `.state/`, `.env`, and CA key files.

Dashboard access:

- The request dashboard and its APIs require the UI username and password.
- Sign-in sets an HTTP-only session cookie.
- **Setup**, CA download, and the QR code stay public so a phone can finish setup.
- Captured secrets such as `Authorization`, cookies, and tokens are redacted unless **Show secrets** is selected at sign-in.
- The proxy and dashboard listen on `0.0.0.0` by default so phones on the LAN can connect. Use this on a trusted local network, and set a strong password.

Android and iOS trust:

- Android: install the CA as a user certificate. Many store apps still refuse user CAs for HTTPS.
- iOS: install the profile, then enable full trust in Certificate Trust Settings.
- Certificate pinning: if an app trusts only its own server certificate, HTTPS inspection fails even after the Araven CA is installed.

When you finish debugging, turn the device proxy off and remove the CA or profile.

Current limitations, separate from the controls above:

- The dashboard is served over HTTP on the local network.
- Setup, certificate download, and the QR code are reachable without signing in.
- There is no built-in login rate limit.

## Troubleshooting

| Problem | What to do |
|---|---|
| UI password rejected | Open the `.env` file and use `ARAVEN_PROXY_USER` and `ARAVEN_PROXY_PASSWORD`. If the password was generated, use the value printed at start. |
| No requests in the UI | Use the same Wi-Fi, set the proxy to the printed host and port, and keep Araven Proxy running. |
| Phone cannot open Setup | Use the LAN Setup URL, not `127.0.0.1`. Allow the UI port through the computer firewall if needed. |
| HTTPS or SSL error | Install and trust the CA. On Android, use a debug app that trusts user certificates. |
| App works, UI stays empty | The app is not using the proxy. Confirm the proxy is Manual and mobile data is off. |
| Port already in use | Change `ARAVEN_PROXY_PROXY_PORT` and `ARAVEN_PROXY_UI_PORT` in `.env`, then restart. |
| Start says already supervised | Run `araven-proxy status`, then `araven-proxy stop`, then start again. |
| Ports are open but nothing answers | The process may be suspended with **Ctrl+Z**. Resume it, or run `araven-proxy stop` and start again. |
| Phone on mobile data | Turn the Wi-Fi proxy off. Cellular traffic does not use this proxy. |
| `pip install` fails on Ubuntu | Use a virtual environment. System-wide pip is blocked on many Ubuntu installs. |

## Frequently Asked Questions

**Do I need a desktop app?**  
No. Install the Python package, start `araven-proxy`, and use the browser dashboard.

**Why does the phone need the CA certificate?**  
HTTP can be inspected without it. HTTPS bodies stay encrypted unless the device trusts the Araven Proxy CA.

**Why is the Setup page available without signing in?**  
A phone needs to open Setup, download the CA, and read the proxy host and port before the dashboard login is useful.

**Where did my requests go after restart?**  
Capture history is kept in memory. Restarting Araven Proxy clears the list.

**Can I inspect any Android or iOS app?**  
You can inspect apps that use the system proxy and trust the installed CA. Apps that ignore the proxy, pin certificates, or reject user CAs will not show HTTPS bodies.

**How do I change the dashboard password or ports?**  
Run `araven-proxy config`, edit the printed `.env` file, and restart.

**Is this a VPN?**  
No. It is a local HTTP/HTTPS proxy. Only traffic sent to the proxy host and port is captured.

## Contributing

Issues and pull requests are welcome at [github.com/aravencore/araven-proxy](https://github.com/aravencore/araven-proxy).

To work from a clone:

```bash
python3 -m venv .venv
.venv/bin/pip install -e ".[test]"
.venv/bin/araven-proxy start --help
.venv/bin/python -m pytest -q
```

Sample apps for local checks live in [`examples/sample-backend`](examples/sample-backend/README.md) and [`examples/sample-android`](examples/sample-android/README.md).

## License

[Apache-2.0](LICENSE). Copyright 2026 Induva Labs PVT LTD.

See [NOTICE](NOTICE) and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) for attribution. The proxy engine is [mitmproxy](https://mitmproxy.org/).
