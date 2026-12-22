from __future__ import annotations

import argparse
import contextlib
import io
import os
import shutil
import signal
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import qrcode

from araven_proxy.cert import ensure_ca
from araven_proxy.config import load_config
from araven_proxy.network import env, lan_ip, port_open
from araven_proxy.paths import addon_path, default_state_root

TOOL_ROOT = Path(__file__).resolve().parent.parent
STATE_ROOT = default_state_root()
PID_FILE = STATE_ROOT / "supervisor.pid"
DEFAULT_PROXY_PORT = 8888
DEFAULT_UI_PORT = 9090


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="araven-proxy",
        description="Local HTTP(S) proxy. Watch phone and app traffic in any browser.",
    )
    subparsers = parser.add_subparsers(dest="command")
    start = subparsers.add_parser("start", help="Start proxy and browser UI")
    start.add_argument("--proxy-port", type=int, default=None)
    start.add_argument("--ui-port", type=int, default=None)
    start.add_argument("--listen-host", default="0.0.0.0")
    start.add_argument(
        "--advertise-host",
        help="LAN IP clients use (auto-detected by default)",
    )
    subparsers.add_parser("status", help="Check default ports and supervisor PID")
    subparsers.add_parser("stop", help="Stop a running foreground supervisor")
    subparsers.add_parser("config", help="Create or show the editable .env path")
    return parser


def _alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
        return True
    except (OSError, ProcessLookupError):
        return False


def _current_pid() -> int | None:
    try:
        pid = int(PID_FILE.read_text(encoding="utf-8").strip())
        return pid if _alive(pid) else None
    except (OSError, ValueError):
        return None


def _suspended(pid: int) -> bool:
    """True when the process is stopped (Ctrl+Z), so its ports listen but never answer."""
    if os.name != "posix" or not Path("/proc").is_dir():
        return False
    try:
        stat = Path(f"/proc/{pid}/stat").read_text(encoding="utf-8")
    except OSError:
        return False
    fields = stat.rpartition(")")[2].split()
    return bool(fields) and fields[0] in {"T", "t"}


def _mitmdump() -> str:
    scripts = Path(sys.prefix) / ("Scripts" if os.name == "nt" else "bin")
    name = "mitmdump.exe" if os.name == "nt" else "mitmdump"
    candidate = scripts / name
    if candidate.is_file():
        return str(candidate)
    found = shutil.which("mitmdump")
    if found:
        return found
    raise RuntimeError("mitmdump was not found. Reinstall Araven Proxy with pip.")


def _continue_process(pid: int) -> None:
    sigcont = getattr(signal, "SIGCONT", None)
    if sigcont is None:
        return
    with contextlib.suppress(OSError):
        os.kill(pid, sigcont)


def _wait_for_server(port: int, process: subprocess.Popen[bytes]) -> None:
    deadline = time.monotonic() + 20
    url = f"http://127.0.0.1:{port}/health"
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise RuntimeError("Browser server exited during startup")
        try:
            with urllib.request.urlopen(url, timeout=1):
                return
        except (urllib.error.URLError, TimeoutError):
            time.sleep(0.25)
    raise RuntimeError(f"Browser server did not become ready at {url}")


def _ascii_qr(url: str) -> str:
    qr = qrcode.QRCode(border=1)
    qr.add_data(url)
    qr.make(fit=True)
    output = io.StringIO()
    qr.print_ascii(out=output, tty=False, invert=True)
    return output.getvalue()


def _load_pro() -> bool:
    if os.environ.get("ARAVEN_PROXY_ENABLE_PRO") != "1":
        return False
    try:
        from araven_proxy_pro.boot import prepare_environment
    except ImportError:
        return False
    prepare_environment()
    return True


def parse_port(raw: str, name: str) -> int:
    try:
        port = int(raw)
    except ValueError as exc:
        raise ValueError(f"{name} must be a number") from exc
    if port < 1 or port > 65535:
        raise ValueError(f"{name} must be between 1 and 65535")
    return port


def resolve_port(cli_value: int | None, env_name: str, default: int) -> int:
    if cli_value is not None:
        return parse_port(str(cli_value), env_name)
    raw = os.environ.get(env_name, "").strip()
    if raw:
        return parse_port(raw, env_name)
    return default


def resolve_ports(proxy_port: int | None, ui_port: int | None) -> tuple[int, int]:
    load_config()
    return (
        resolve_port(proxy_port, "ARAVEN_PROXY_PROXY_PORT", DEFAULT_PROXY_PORT),
        resolve_port(ui_port, "ARAVEN_PROXY_UI_PORT", DEFAULT_UI_PORT),
    )


def start(args: argparse.Namespace) -> int:
    running = _current_pid()
    if running:
        print(f"Araven Proxy is already supervised by PID {running}.", file=sys.stderr)
        if _suspended(running):
            print(
                "That supervisor is suspended (Ctrl+Z), so its ports accept connections "
                "but never answer. Resume it with 'fg' or 'kill -CONT "
                f"{running}', or run 'araven-proxy stop' and start again.",
                file=sys.stderr,
            )
        return 1
    try:
        args.proxy_port, args.ui_port = resolve_ports(args.proxy_port, args.ui_port)
    except ValueError as error:
        print(str(error), file=sys.stderr)
        return 1
    if port_open("127.0.0.1", args.proxy_port) or port_open("127.0.0.1", args.ui_port):
        print("Proxy or UI port is already in use. Choose --proxy-port/--ui-port.", file=sys.stderr)
        return 1

    pro_enabled = _load_pro()
    advertise_host = args.advertise_host or lan_ip()
    mitm_state = STATE_ROOT / "mitmproxy"
    mitm_state.mkdir(parents=True, exist_ok=True)
    STATE_ROOT.mkdir(parents=True, exist_ok=True)
    ensure_ca(mitm_state)
    PID_FILE.write_text(str(os.getpid()), encoding="utf-8")
    env_map = os.environ.copy()
    env_map.update(
        {
            "ARAVEN_PROXY_STATE": str(STATE_ROOT),
            "ARAVEN_PROXY_ADVERTISE_HOST": advertise_host,
            "ARAVEN_PROXY_UI_PORT": str(args.ui_port),
            "ARAVEN_PROXY_PROXY_PORT": str(args.proxy_port),
            "ARAVEN_PROXY_CA": str(mitm_state / "mitmproxy-ca-cert.cer"),
            "ARAVEN_PROXY_INGEST_URL": f"http://127.0.0.1:{args.ui_port}/api/flows",
        }
    )
    os.environ.update({"ARAVEN_PROXY_STATE": str(STATE_ROOT)})
    from araven_proxy.auth import ensure_credentials

    user, password, password_from_config = ensure_credentials()
    env_map["ARAVEN_PROXY_USER"] = user
    env_map["ARAVEN_PROXY_PASSWORD"] = password
    env_map["ARAVEN_PROXY_SESSION_SECRET"] = os.environ.get("ARAVEN_PROXY_SESSION_SECRET", "")
    if pro_enabled:
        env_map["ARAVEN_PROXY_PRO_CAPTURE"] = "1"
        os.environ["ARAVEN_PROXY_PRO_CAPTURE"] = "1"

    server_cmd = [
        sys.executable,
        "-m",
        "uvicorn",
        "araven_proxy.server:app",
        "--host",
        args.listen_host,
        "--port",
        str(args.ui_port),
        "--log-level",
        "warning",
    ]
    proxy_cmd = [
        _mitmdump(),
        "--listen-host",
        args.listen_host,
        "--listen-port",
        str(args.proxy_port),
        "--set",
        f"confdir={mitm_state}",
        "--set",
        "block_global=false",
        "--quiet",
        "-s",
        str(addon_path()),
    ]

    server: subprocess.Popen[bytes] | None = None
    proxy: subprocess.Popen[bytes] | None = None
    stopping = False

    def request_stop(_signum: int, _frame: object) -> None:
        nonlocal stopping
        stopping = True

    signal.signal(signal.SIGTERM, request_stop)
    signal.signal(signal.SIGINT, request_stop)

    try:
        server = subprocess.Popen(server_cmd, cwd=TOOL_ROOT, env=env_map)
        _wait_for_server(args.ui_port, server)
        proxy = subprocess.Popen(proxy_cmd, cwd=TOOL_ROOT, env=env_map)
        time.sleep(0.75)
        if proxy.poll() is not None:
            raise RuntimeError("mitmproxy exited during startup")

        ui_url = f"http://{advertise_host}:{args.ui_port}"
        setup_url = f"{ui_url}/setup"
        edition = "Pro" if pro_enabled else "Community"
        print(f"\nAraven Proxy {edition} is running")
        print("  Community · Apache-2.0 open source · Induva Labs PVT LTD")
        print(f"  Proxy     {advertise_host}:{args.proxy_port}")
        print(f"  UI        {ui_url}")
        print(f"  Login     {ui_url}/login")
        print(f"  Setup     {setup_url}")
        print(f"  User      {user}")
        if password_from_config:
            print("  Password  set in .env")
        else:
            print(f"  Password  {password}")
        from araven_proxy.config import ensure_user_config

        print(f"  Config    {ensure_user_config()}")
        print()
        print("  Change ports in .env:")
        print("    ARAVEN_PROXY_PROXY_PORT   proxy port, default 8888")
        print("    ARAVEN_PROXY_UI_PORT      browser UI port, default 9090")
        print("  Or start with --proxy-port and --ui-port.")
        print("  Phone Wi-Fi proxy: use the Proxy host and port above.")
        print("\nScan for phone setup:\n")
        print(_ascii_qr(setup_url))
        print("Press Ctrl+C to stop (Ctrl+Z only suspends it).\n", flush=True)

        while not stopping:
            if server.poll() is not None:
                raise RuntimeError("Browser server stopped unexpectedly")
            if proxy.poll() is not None:
                raise RuntimeError("mitmproxy stopped unexpectedly")
            time.sleep(0.5)
        return 0
    except RuntimeError as error:
        print(f"Startup/runtime error: {error}", file=sys.stderr)
        return 1
    finally:
        for process in (proxy, server):
            if process and process.poll() is None:
                process.terminate()
                _continue_process(process.pid)
        for process in (proxy, server):
            if process:
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
        PID_FILE.unlink(missing_ok=True)


def status() -> int:
    pid = _current_pid()
    try:
        proxy_port, ui_port = resolve_ports(None, None)
    except ValueError as error:
        print(str(error), file=sys.stderr)
        return 1
    proxy = "open" if port_open("127.0.0.1", proxy_port) else "closed"
    ui = "open" if port_open("127.0.0.1", ui_port) else "closed"
    if pid and _suspended(pid):
        state = f"SUSPENDED PID {pid} (resume: kill -CONT {pid})"
    elif pid:
        state = f"running PID {pid}"
    else:
        state = "stopped"
    print(f"Supervisor: {state}")
    print(f"Proxy :{proxy_port}: {proxy}")
    print(f"UI :{ui_port}:    {ui}")
    return 0 if pid else 1


def stop() -> int:
    pid = _current_pid()
    if not pid:
        print("Araven Proxy is not running.")
        PID_FILE.unlink(missing_ok=True)
        return 0
    os.kill(pid, signal.SIGTERM)
    _continue_process(pid)
    print(f"Stop requested for PID {pid}.")
    return 0


def main() -> int:
    args = _parser().parse_args()
    command = args.command or "start"
    if command == "start":
        if args.command is None:
            args.proxy_port = None
            args.ui_port = None
            args.listen_host = "0.0.0.0"
            args.advertise_host = None
        return start(args)
    if command == "status":
        return status()
    if command == "config":
        from araven_proxy.config import ensure_user_config

        path = ensure_user_config()
        print(path)
        print("Edit that .env file, then restart Araven Proxy.")
        return 0
    return stop()


if __name__ == "__main__":
    raise SystemExit(main())
