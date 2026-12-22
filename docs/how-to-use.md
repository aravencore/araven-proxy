# How to use Araven Proxy

Use Araven Proxy when you want to see HTTP traffic from a phone, emulator, browser, or script in a normal browser.

Community is free and open source. The username and password below are only for the local UI.

## Before you start

1. Put the computer and the device on the **same Wi-Fi**.
2. Install Python 3.10 or newer.
3. On Ubuntu, use a virtual environment. Do not run system `pip install`.

Git clone is optional. A release ZIP is a backup. See [Install](install.md).

## Install and start

Local source folder, use this now:

```bash
python3 -m venv .venv
.venv/bin/pip install .
.venv/bin/araven-proxy config
# edit the printed .env file: ARAVEN_PROXY_USER and ARAVEN_PROXY_PASSWORD
.venv/bin/araven-proxy start
```

After PyPI publish:

```bash
python3 -m venv .venv
.venv/bin/pip install araven-proxy
.venv/bin/araven-proxy config
# edit ~/.araven-proxy/.env
.venv/bin/araven-proxy start
```

Windows after publish:

```bat
py -m venv .venv
.venv\Scripts\pip install araven-proxy
.venv\Scripts\araven-proxy config
.venv\Scripts\araven-proxy start
```

The terminal prints:

- **Proxy**: LAN IP and port the phone must use, for example `192.168.0.193:8888`
- **UI**, **Login**, and **Setup**: the same LAN address on the UI port, default **9090**
- **User** and **Password**: the UI login. If the password is already in `.env`, start prints `set in .env` instead of the value
- **Config**: the `.env` file path
- Apache-2.0 open source, from Induva Labs PVT LTD
- how to change the proxy port and browser UI port
- a QR code for the setup page

You do not type the IP by hand in normal use. Araven Proxy detects the Wi-Fi address. If the printed IP is wrong, restart with `--advertise-host` and the correct LAN IP.

Open the UI in Chrome, Firefox, or Safari and sign in with the `.env` values, or with the username and password printed at start. If start says the password is set in `.env`, use that file. The phone setup page does not need that login.

## Connect a client

1. Open the setup URL from the terminal.
2. Choose the Web, Android, or iOS tab.
3. Follow the 3 steps: install CA, set proxy, open the app or website.
4. Return to the UI. New requests appear in the list.

Araven Proxy can inspect website traffic from Chrome, Firefox, Safari, Edge, curl, and other HTTP clients that honor a proxy.

Search by URL, method, status, or body text. Open a row for headers and body. JSON and raw views are both available.

Phone details: [Android](android.md), [Android emulator](android-emulator.md), [iOS](ios.md).

## Stop

1. On the phone, set Wi-Fi proxy to **None**.
2. Remove the user CA from the device when you are finished testing.
3. On the computer, press **Ctrl+C**, or run `araven-proxy stop`.

Ctrl+Z only suspends the process. If the page hangs and a new start says the proxy is already supervised, run `araven-proxy status`, then `fg` or `araven-proxy stop`.

## Change the UI login

```bash
araven-proxy config
```

Edit the printed `.env` file, then restart. After pip install that file is `~/.araven-proxy/.env`. A `.env` in the current folder is also loaded. See [Configure](configure.md).

Environment variables override the file:

macOS / Linux:

```bash
export ARAVEN_PROXY_USER=devuser
export ARAVEN_PROXY_PASSWORD='choose-a-password'
araven-proxy start
```

Windows:

```bat
set ARAVEN_PROXY_USER=devuser
set ARAVEN_PROXY_PASSWORD=choose-a-password
araven-proxy start
```

## Next

- [Install](install.md)
- [Configure](configure.md)
- [Android](android.md)
- [Android emulator](android-emulator.md)
- [Desktop](desktop.md)
- [curl and scripts](curl.md)
- [Troubleshooting](troubleshooting.md)
- [Validate](validate.md)
