from __future__ import annotations

import os
import socket


def env(name: str, default: str = "") -> str:
    """Read an environment variable, or return default when unset or empty."""
    value = os.environ.get(name)
    if value:
        return value
    return default


def lan_ip() -> str:
    """Return the IPv4 address other LAN devices should use."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.connect(("8.8.8.8", 80))
            return str(sock.getsockname()[0])
    except OSError:
        pass
    try:
        return socket.gethostbyname(socket.gethostname())
    except OSError:
        return "127.0.0.1"


def port_open(host: str, port: int) -> bool:
    try:
        with socket.create_connection((host, port), timeout=0.5):
            return True
    except OSError:
        return False
