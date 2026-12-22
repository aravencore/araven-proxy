# Configure login and ports

The username, password, and ports below are only for the local Araven Proxy UI and proxy.

Developers can edit these values after a pip install. Restart Araven Proxy after changing the file.

## Where to set it

| How you run Araven Proxy | Config file to edit |
|---|---|
| Current folder contains `.env` | `./.env` |
| Local source folder | `tools/araven-proxy/.env` |
| pip or pipx install | `~/.araven-proxy/.env` |

Show or create the file:

```bash
araven-proxy config
```

Then edit the printed path:

```bash
ARAVEN_PROXY_USER=devuser
ARAVEN_PROXY_PASSWORD=choose-a-password
ARAVEN_PROXY_PROXY_PORT=8888
ARAVEN_PROXY_UI_PORT=9090
```

Default proxy port is **8888**. Default UI port is **9090**.

Windows pip install path: `%USERPROFILE%\.araven-proxy\.env`

`~/.araven-proxy/config.env` is still read if it exists.

Do not commit `.env` or `config.env`.

## Update after publish

1. Install the package.
2. Run `araven-proxy config`.
3. Edit the `.env` file.
4. Restart: `araven-proxy stop` then `araven-proxy start`.

## Priority

1. CLI flags `--proxy-port` and `--ui-port`, when starting
2. Environment variables, if set
3. `./.env` in the current folder
4. Source `.env` or `~/.araven-proxy/.env`
5. `~/.araven-proxy/config.env`
6. Default user `proxy`, a generated password, proxy port `8888`, and UI port `9090`

Environment override:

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
