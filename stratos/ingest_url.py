"""On-demand fetching of public HTML, text and PDFs for the local CLI."""

from __future__ import annotations

import ipaddress
import shutil
import socket
import subprocess
import time
from email.message import Message
from html.parser import HTMLParser
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, quote_plus, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from . import db

MAX_BYTES = 8 * 1024 * 1024
TEXT_LIMIT = 250_000
DEFAULT_TTL = 86_400


def _public_url(url: str) -> str:
    parts = urlsplit(url)
    if (parts.scheme not in {"http", "https"} or not parts.hostname
            or parts.username is not None or parts.password is not None
            or parts.port not in {None, 80, 443}):
        raise ValueError("use a public HTTP(S) URL without credentials or a custom port")
    return parts._replace(fragment="").geturl()


def _check_host(url: str) -> None:
    parts = urlsplit(_public_url(url))
    port = parts.port or (443 if parts.scheme == "https" else 80)
    addresses = socket.getaddrinfo(parts.hostname, port, type=socket.SOCK_STREAM)
    if not addresses or any(not ipaddress.ip_address(item[4][0]).is_global for item in addresses):
        raise ValueError("URL must resolve to public addresses")


class _Redirects(HTTPRedirectHandler):
    def __init__(self, allow_redirects: bool):
        self.allow_redirects = allow_redirects

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not self.allow_redirects:
            raise ValueError("unexpected API redirect")
        _check_host(newurl)
        if urlsplit(req.full_url).scheme == "https" and urlsplit(newurl).scheme != "https":
            raise ValueError("refusing HTTPS downgrade")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def fetch_document(url: str, *, allow_redirects: bool = True,
                   user_agent: str = "STRATOS prototype/0.1") -> tuple[str, str, bytes]:
    _check_host(url)
    opener = build_opener(_Redirects(allow_redirects))
    request = Request(url, headers={"User-Agent": user_agent})
    with opener.open(request, timeout=20) as response:
        body = response.read(MAX_BYTES + 1)
        if len(body) > MAX_BYTES:
            raise ValueError("source response exceeds the 8 MiB limit")
        return response.geturl(), response.headers.get("Content-Type", "application/octet-stream"), body


def _retry_delay(error: HTTPError, attempt: int) -> float:
    header = error.headers.get("Retry-After", "") if error.headers else ""
    return min(5, int(header)) if header.isascii() and header.isdigit() and len(header) <= 8 else 2 ** attempt


def _error_reason(error: OSError, url: str) -> str:
    if isinstance(error, HTTPError):
        reason = f"HTTP {error.code}: {error.reason}"
    else:
        cause = error.reason if isinstance(error, URLError) else error
        detail = str(cause) or type(cause).__name__
        if isinstance(cause, socket.gaierror):
            reason = f"DNS: {detail}"
        elif isinstance(cause, TimeoutError):
            reason = f"Timeout: {detail}"
        else:
            reason = detail
    params = parse_qs(urlsplit(url).query)
    for key in ("api_key", "mailto"):
        for value in params.get(key, []):
            reason = reason.replace(quote_plus(value), "[redacted]").replace(value, "[redacted]")
    return reason


def fetch_source(fetch, url: str, run: dict, *, retries: int = 0, **request_options):
    """Return a fetched snapshot or register an actionable fetch failure on the run."""
    for attempt in range(retries + 1):
        try:
            return fetch(url, **request_options)
        except (HTTPError, URLError, TimeoutError, socket.gaierror, ConnectionError) as exc:
            if isinstance(exc, HTTPError):
                exc.close()
                if exc.code == 429 and attempt < retries:
                    time.sleep(_retry_delay(exc, attempt))
                    continue
            run.update(status="error", error_type=type(exc).__name__, error_reason=_error_reason(exc, url))
            return None


def fetch_gap(run: dict, target: str) -> dict:
    return {"status": "error", "gap": {"code": "fetch_failed", "target": target,
                                       "error_type": run["error_type"], "reason": run["error_reason"]}}


class _PageText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ignored = 0
        self.in_title = False
        self.title = []
        self.text = []

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style", "template"}:
            self.ignored += 1
        elif tag == "title":
            self.in_title = True

    def handle_endtag(self, tag):
        if tag in {"script", "style", "template"} and self.ignored:
            self.ignored -= 1
        elif tag == "title":
            self.in_title = False

    def handle_data(self, data):
        if not self.ignored and data.strip():
            self.text.append(data.strip())
            if self.in_title:
                self.title.append(data.strip())


def extract_document(body: bytes, media_type: str) -> tuple[str, str, str]:
    header = Message()
    header["Content-Type"] = media_type
    kind = header.get_content_type()
    if kind == "application/pdf" or body.startswith(b"%PDF-"):
        extractor = shutil.which("pdftotext")
        if extractor is None:
            return "", "", "PDF cached; pdftotext unavailable"
        try:
            result = subprocess.run(
                [extractor, "-f", "1", "-l", "30", "-enc", "UTF-8", "-", "-"],
                input=body, capture_output=True, check=True, timeout=15,
            )
        except (subprocess.SubprocessError, OSError):
            return "", "", "PDF cached; text extraction failed"
        text = result.stdout.decode("utf-8", errors="replace").strip()
        return "", text[:TEXT_LIMIT], "PDF pages 1–30" if text else "PDF cached; no extractable text"
    if not (kind.startswith("text/") or kind == "application/xhtml+xml"):
        return "", "", "receipt only; unsupported text format"
    try:
        text = body.decode(header.get_content_charset() or "utf-8", errors="replace")
    except LookupError:
        text = body.decode("utf-8", errors="replace")
    if kind in {"text/html", "application/xhtml+xml"}:
        parser = _PageText()
        parser.feed(text)
        parser.close()
        return " ".join(parser.title), " ".join(parser.text)[:TEXT_LIMIT], "HTML text"
    return "", text.strip()[:TEXT_LIMIT], "document text"


def ingest_url(conn, url: str, jurisdiction: str, theme: str, ttl: int = DEFAULT_TTL,
               refresh: bool = False, *, fetch=fetch_document) -> dict:
    url = _public_url(url)
    jurisdiction = db.jurisdiction_code(jurisdiction)
    if theme not in db.THEMES or ttl < 0:
        raise ValueError("use a valid theme and non-negative TTL")
    with db.ingestion_run(conn, "url", url) as run:
        cached = db.latest_receipt(conn, url)
        if cached is not None and cached["expires_at"] > db.timestamp() and not refresh:
            receipt, body = cached, cached["body"]
            run["status"] = "cache_hit"
        else:
            response = fetch_source(fetch, url, run)
            if response is None:
                return fetch_gap(run, url)
            final_url, media_type, body = response
            receipt = db.save_receipt(conn, url, final_url, media_type, body, ttl)
        title, text, locator = extract_document(body, receipt["media_type"])
        atom_id = None
        if text.strip():
            atom_id = db.add_atom(conn, receipt["id"], {
                "title": title or url, "evidence_text": text, "source_locator": locator,
                "theme_code": theme, "context": db.screening_context(receipt, jurisdiction, "source_document"),
            })
            run["atom_count"] = 1
        return {"receipt_id": receipt["id"], "sha256": receipt["sha256"], "expires_at": receipt["expires_at"],
                "atom_id": atom_id, "cache_hit": run["status"] == "cache_hit", "extraction": locator}
