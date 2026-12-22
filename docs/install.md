# Install Araven Proxy

Community is free and open source.

Git is **not** required.

On Ubuntu and Debian, do **not** use system `pip install`. Create a virtual environment.

## Local source folder, recommended now

```bash
cd tools/araven-proxy
python3 -m venv .venv
.venv/bin/pip install .
cp .env.example .env
# edit .env and set ARAVEN_PROXY_USER and ARAVEN_PROXY_PASSWORD
.venv/bin/araven-proxy start
```

The existing helper also creates `.venv`:

```bash
./araven-proxy start
```

Stop:

```bash
.venv/bin/araven-proxy stop
```

## After PyPI publish

macOS / Linux:

```bash
python3 -m venv .venv
.venv/bin/pip install araven-proxy
.venv/bin/araven-proxy start
```

Windows:

```bat
py -m venv .venv
.venv\Scripts\pip install araven-proxy
.venv\Scripts\araven-proxy start
```

Optional:

```bash
pipx install araven-proxy
araven-proxy start
```

## Backup: ZIP, no Git

1. Download the release ZIP when it exists.
2. Unzip it.
3. Create a venv, install, and start as above.

## Optional: git clone

```bash
git clone https://github.com/aravencore/araven-proxy.git
cd araven-proxy
python3 -m venv .venv
.venv/bin/pip install .
.venv/bin/araven-proxy start
```

## Login config

After install, developers can update `.env` values:

```bash
araven-proxy config
```

Edit the printed file, then restart. See [Configure](configure.md).

## Commands

```bash
araven-proxy start
araven-proxy status
araven-proxy stop
```

Open the UI URL printed at start. Default ports: proxy **8888**, UI **9090**.
