# Araven Proxy

**See what your phone or app sends — in any browser.**

Araven Proxy is a local HTTP(S) inspector. Run it on your computer, point a device on the same Wi-Fi at it, and watch live requests.

[![PyPI](https://img.shields.io/pypi/v/araven-proxy.svg)](https://pypi.org/project/araven-proxy/)
[![Python](https://img.shields.io/pypi/pyversions/araven-proxy.svg)](https://pypi.org/project/araven-proxy/)
[![License](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)
[![GitHub](https://img.shields.io/badge/GitHub-aravencore%2Faraven--proxy-181717.svg)](https://github.com/aravencore/araven-proxy)

<p align="center">
  <img src="images/requests.png" alt="Araven Proxy request inspector" width="960">
</p>

Python 3.10+ required. Inspect only devices and apps you own or are authorized to test.

## Install

### Linux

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

## Edit the `.env` file

`araven-proxy config` prints the file path. After pip install it is:

| OS | Path | Open with |
|---|---|---|
| Linux | `~/.araven-proxy/.env` | `nano ~/.araven-proxy/.env` |
| macOS | `~/.araven-proxy/.env` | `open -e ~/.araven-proxy/.env` |
| Windows | `%USERPROFILE%\.araven-proxy\.env` | `notepad %USERPROFILE%\.araven-proxy\.env` |

Set these values:

```bash
ARAVEN_PROXY_USER=proxy
ARAVEN_PROXY_PASSWORD=choose-a-password
ARAVEN_PROXY_PROXY_PORT=8888
ARAVEN_PROXY_UI_PORT=9090
```

Save the file, then start Araven Proxy again.

<p align="center">
  <img src="images/start.png" alt="Araven Proxy start output" width="720">
</p>

## Use

1. Open the **Login** URL printed in the terminal.
2. Sign in with `ARAVEN_PROXY_USER` and `ARAVEN_PROXY_PASSWORD`.
3. Open **Setup**, or scan the QR code.
4. Install the CA certificate.
5. Set the device proxy to the printed host and port.
6. Use the app. Requests appear in the UI.
7. Stop with **Ctrl+C**. Set the device proxy back to **None**.

<p align="center">
  <img src="images/login.png" alt="Araven Proxy login" width="960">
</p>

<p align="center">
  <img src="images/setup.png" alt="Araven Proxy setup" width="720">
</p>

Phone and computer must use the same Wi-Fi. Turn mobile data off.

## Android

1. Start Araven Proxy.
2. On the phone, scan the QR code or open the Setup URL.
3. Download the CA certificate.
4. Install it: **Settings → Security → Encryption & credentials → Install a certificate → CA certificate**.
5. Open Wi-Fi settings for the current network.
6. Set **Proxy = Manual**.
7. Host = the printed LAN IP. Port = `8888`.
8. Save, then open the app.

<p align="center">
  <img src="images/setup-android.png" alt="Araven Proxy Android setup" width="720">
</p>

Menus vary by phone brand. Play Store apps usually will not show HTTPS bodies.

When finished: set Wi-Fi proxy to **None** and remove the user CA.

## iOS

1. Start Araven Proxy.
2. Open the Setup URL in Safari.
3. Download the CA certificate.
4. Install the profile: **Settings → Profile Downloaded**, or **Settings → General → VPN & Device Management**.
5. Enable full trust: **Settings → General → About → Certificate Trust Settings**.
6. Set proxy: **Settings → Wi-Fi → i → Configure Proxy → Manual**.
7. Server = the printed LAN IP. Port = `8888`.

<p align="center">
  <img src="images/setup-ios.png" alt="Araven Proxy iOS setup" width="720">
</p>

When finished: set HTTP Proxy to **Off**, remove the profile, and turn off certificate trust.

## Linux web browser

1. Start Araven Proxy and open the Setup page **Web** tab.
2. Download the CA certificate.
3. In Chrome, open `chrome://certificate-manager/`, import `araven-proxy-ca.cer`, and trust it for websites.
4. Open **Settings → Network → Network Proxy → Manual**.
5. Host = the printed LAN IP. Port = `8888` for HTTP and HTTPS.
6. Restart Chrome and open a website.

<p align="center">
  <img src="images/setup.png" alt="Araven Proxy web setup" width="720">
</p>

When finished: set Network Proxy to **Off**.

## Uninstall

### Linux

```bash
.venv/bin/pip uninstall -y araven-proxy
rm -rf .venv ~/.araven-proxy
```

### macOS

```bash
.venv/bin/pip uninstall -y araven-proxy
rm -rf .venv ~/.araven-proxy
```

### Windows

```bat
.venv\Scripts\pip uninstall -y araven-proxy
rmdir /s /q .venv
rmdir /s /q %USERPROFILE%\.araven-proxy
```

## Troubleshooting

| Problem | What to do |
|---|---|
| UI password rejected | Open the `.env` file and use `ARAVEN_PROXY_USER` and `ARAVEN_PROXY_PASSWORD` |
| No requests in the UI | Same Wi-Fi, proxy set to the printed host and port, Araven Proxy still running |
| Phone cannot open Setup | Use the LAN Setup URL, not `127.0.0.1` |
| HTTPS or SSL error | Install the CA. On Android, use a debug app that trusts user certificates |
| App works, UI stays empty | The app is not using the proxy. Confirm proxy is Manual |
| Port already in use | Change `ARAVEN_PROXY_PROXY_PORT` and `ARAVEN_PROXY_UI_PORT` in `.env`, then restart |
| Start says already supervised | Run `araven-proxy status`, then `araven-proxy stop`, then start again |
| Phone on mobile data | Turn the Wi-Fi proxy off. Cellular does not use this proxy |

## License

[Apache-2.0](LICENSE). Copyright 2026 Induva Labs PVT LTD.
