from __future__ import annotations

from pathlib import Path

from cryptography import x509
from cryptography.x509.oid import NameOID

CA_CN = "Araven Proxy CA"
CA_ORG = "Induva Labs Pvt Ltd"
CA_BASENAME = "mitmproxy"
CA_KEY_SIZE = 2048

_CA_FILES = (
    "mitmproxy-ca.pem",
    "mitmproxy-ca.p12",
    "mitmproxy-ca-cert.pem",
    "mitmproxy-ca-cert.cer",
    "mitmproxy-ca-cert.p12",
)


def _name_value(name: x509.Name, oid: NameOID) -> str | None:
    attrs = name.get_attributes_for_oid(oid)
    if not attrs:
        return None
    value = attrs[0].value
    return value if isinstance(value, str) else None


def _load_public_cert(confdir: Path) -> x509.Certificate | None:
    for filename in ("mitmproxy-ca-cert.pem", "mitmproxy-ca-cert.cer", "mitmproxy-ca.pem"):
        path = confdir / filename
        if not path.is_file():
            continue
        certs = x509.load_pem_x509_certificates(path.read_bytes())
        if certs:
            return certs[0]
    return None


def is_default_mitmproxy_ca(confdir: Path) -> bool:
    cert = _load_public_cert(confdir)
    if cert is None:
        return False
    cn = _name_value(cert.subject, NameOID.COMMON_NAME)
    org = _name_value(cert.subject, NameOID.ORGANIZATION_NAME)
    return cn == "mitmproxy" or org == "mitmproxy"


def is_araven_ca(confdir: Path) -> bool:
    cert = _load_public_cert(confdir)
    if cert is None:
        return False
    cn = _name_value(cert.subject, NameOID.COMMON_NAME)
    org = _name_value(cert.subject, NameOID.ORGANIZATION_NAME)
    return cn == CA_CN and org == CA_ORG


def _remove_ca_files(confdir: Path) -> None:
    for filename in _CA_FILES:
        (confdir / filename).unlink(missing_ok=True)


def ensure_ca(confdir: Path) -> None:
    """Create a branded Araven CA unless one is already present."""
    confdir.mkdir(parents=True, exist_ok=True)
    ca_file = confdir / "mitmproxy-ca.pem"
    if ca_file.is_file() and is_araven_ca(confdir):
        return
    if ca_file.is_file() and not is_default_mitmproxy_ca(confdir):
        return
    if ca_file.is_file():
        _remove_ca_files(confdir)

    from mitmproxy.certs import CertStore

    CertStore.create_store(
        confdir,
        CA_BASENAME,
        CA_KEY_SIZE,
        organization=CA_ORG,
        cn=CA_CN,
    )
    for filename in ("mitmproxy-ca.pem", "mitmproxy-ca.p12"):
        path = confdir / filename
        if path.is_file():
            path.chmod(0o600)
