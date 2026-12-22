from pathlib import Path

from cryptography import x509
from cryptography.x509.oid import NameOID
from mitmproxy.certs import CertStore

from araven_proxy.cert import CA_CN, CA_ORG, ensure_ca, is_araven_ca, is_default_mitmproxy_ca


def _subject(confdir: Path) -> tuple[str | None, str | None]:
    cert = x509.load_pem_x509_certificate((confdir / "mitmproxy-ca-cert.pem").read_bytes())
    cn = cert.subject.get_attributes_for_oid(NameOID.COMMON_NAME)[0].value
    org = cert.subject.get_attributes_for_oid(NameOID.ORGANIZATION_NAME)[0].value
    return str(cn), str(org)


def test_ensure_ca_writes_branded_unique_certs(tmp_path: Path) -> None:
    first = tmp_path / "one"
    second = tmp_path / "two"
    ensure_ca(first)
    ensure_ca(second)

    assert is_araven_ca(first)
    assert _subject(first) == (CA_CN, CA_ORG)
    assert (first / "mitmproxy-ca.pem").is_file()
    assert (first / "mitmproxy-ca-cert.cer").is_file()
    first_key = (first / "mitmproxy-ca.pem").read_bytes()
    second_key = (second / "mitmproxy-ca.pem").read_bytes()
    assert first_key != second_key


def test_ensure_ca_reuses_existing_araven_ca(tmp_path: Path) -> None:
    ensure_ca(tmp_path)
    original = (tmp_path / "mitmproxy-ca.pem").read_bytes()
    ensure_ca(tmp_path)
    assert (tmp_path / "mitmproxy-ca.pem").read_bytes() == original


def test_ensure_ca_replaces_default_mitmproxy_ca(tmp_path: Path) -> None:
    CertStore.create_store(tmp_path, "mitmproxy", 2048)
    assert is_default_mitmproxy_ca(tmp_path)
    old = (tmp_path / "mitmproxy-ca.pem").read_bytes()
    ensure_ca(tmp_path)
    assert is_araven_ca(tmp_path)
    assert (tmp_path / "mitmproxy-ca.pem").read_bytes() != old
    assert _subject(tmp_path) == (CA_CN, CA_ORG)
