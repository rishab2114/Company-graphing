"""Offline tests through the SQLite, fetch and evidence interfaces."""
import json
import socket
import sqlite3
from contextlib import closing
from datetime import date
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, urlsplit

import pytest

from stratos import db
from stratos.cli import main
from stratos.ingest_api import ingest_api
from stratos.ingest_url import ingest_url

PAGE = "https://example.org/rule"
HTML = b"<title>Building rule</title><p>Construction clearance</p><style>secretword</style>"


def html_fetch(url):
    return url, "text/html; charset=utf-8", HTML


@pytest.fixture
def conn():
    with closing(db.connect(":memory:")) as connection:
        yield connection


def test_receipt_cache_expiry_content_dedup_and_source_provenance(conn):
    seen = []

    def fetch(url):
        seen.append(url)
        return html_fetch(url)

    first = ingest_url(conn, PAGE + "#page", "IN-MH", "ENV_ENERGY", ttl=0, fetch=fetch)
    second = ingest_url(conn, PAGE, "IN-MH", "ENV_ENERGY", fetch=fetch)
    cached = ingest_url(conn, PAGE, "IN-MH", "ENV_ENERGY", fetch=fetch)
    alias = ingest_url(conn, PAGE + "2", "IN-MH", "ENV_ENERGY", fetch=fetch)
    assert seen == [PAGE, PAGE, PAGE + "2"]
    assert first["atom_id"] == second["atom_id"] == cached["atom_id"]
    assert cached["cache_hit"] and alias["receipt_id"] != cached["receipt_id"]
    assert alias["sha256"] == cached["sha256"]
    assert conn.execute("SELECT count(*) FROM source_blobs").fetchone()[0] == 1
    assert len(db.search(conn, "construction clearance")) == 2
    assert db.search(conn, "secretword") == []


def test_refresh_excludes_older_snapshot_in_fresh_search(conn):
    old = ingest_url(conn, PAGE, "IN", "ENV_ENERGY", fetch=html_fetch)
    new = ingest_url(conn, PAGE, "IN", "ENV_ENERGY", refresh=True,
                     fetch=lambda url: (url, "text/plain", b"Updated construction document"))
    assert new["receipt_id"] != old["receipt_id"]
    assert len(db.search(conn, "clearance")) == 1
    assert db.search(conn, "clearance", fresh_only=True) == []
    assert db.search(conn, "updated", fresh_only=True)[0]["receipt_id"] == new["receipt_id"]


def test_pdf_receipt_survives_missing_extractor(conn, monkeypatch):
    monkeypatch.setattr("stratos.ingest_url.shutil.which", lambda program: None)
    result = ingest_url(conn, PAGE, "IN", "PRODUCT_SAFETY",
                        fetch=lambda url: (url, "application/pdf", b"%PDF-1.4 test"))
    assert result["atom_id"] is None
    assert "unavailable" in result["extraction"]
    assert db.latest_receipt(conn, PAGE)["sha256"] == result["sha256"]


def test_pdf_text_is_searchable(conn, monkeypatch):
    from types import SimpleNamespace
    monkeypatch.setattr("stratos.ingest_url.shutil.which", lambda program: "/mock/pdftotext")
    monkeypatch.setattr("stratos.ingest_url.subprocess.run",
                        lambda *args, **kwargs: SimpleNamespace(stdout="पर्यावरण मंजूरी".encode()))
    ingest_url(conn, PAGE, "IN-MH", "ENV_ENERGY",
               fetch=lambda url: (url, "application/pdf", b"%PDF-1.4 mock"))
    assert len(db.search(conn, "पर्यावरण", jurisdiction="IN-MH")) == 1


def test_india_scopes_and_cross_department_activity(conn):
    assert len(db.INDIA_JURISDICTIONS) == 37
    assert sum(level == "state" for _, level in db.INDIA_JURISDICTIONS.values()) == 28
    assert sum(level == "union territory" for _, level in db.INDIA_JURISDICTIONS.values()) == 8
    with pytest.raises(ValueError, match="unknown Indian subdivision"):
        ingest_url(conn, PAGE, "IN-XYZ", "ENV_ENERGY", fetch=html_fetch)
    for index, (scope, authority, theme) in enumerate([
        ("IN", "Union environment authority", "ENV_ENERGY"),
        ("IN-MH", "State planning authority", "PRODUCT_SAFETY"),
        ("IN-MH", "State tax authority", "TAX_GRANTS"),
        ("IN-GJ", "Other state authority", "ENV_ENERGY"),
    ]):
        atom_id = ingest_url(conn, f"{PAGE}/{index}", scope, theme, fetch=html_fetch)["atom_id"]
        with conn:
            db.add_link(conn, atom_id, "Construction", authority, scope, "GOVERNED_BY", -1, "Scope to check")
    assert len(db.search(conn, "clearance", "IN-MH")) == 3
    assert len(db.search(conn, "clearance", "IN")) == 1
    assert len(db.search(conn, "clearance", "IN-MH", "TAX_GRANTS")) == 1
    links = db.activity_links(conn, "construction", "IN-MH")
    assert {link["authority"] for link in links} == {
        "Union environment authority", "State planning authority", "State tax authority",
    }
    assert all(link["output_label"] == "Discovered hypothesis" for link in links)


def test_reviewed_atom_calls_existing_context_gate(conn):
    imported = ingest_url(conn, PAGE, "IN-MH", "ENV_ENERGY", fetch=html_fetch)
    context = dict(db.get_atom(conn, imported["atom_id"])["context"],
                   entity_role=["contractor", "owner"], metric_type="approval_requirement",
                   verification_tier="verified_primary")
    atom = dict(title="Clearance excerpt", evidence_text="Construction clearance",
                source_locator="heading: building rule", theme_code="ENV_ENERGY", context=context)
    with conn:
        atom_id = db.add_reviewed_atom(conn, imported["receipt_id"], atom)
    assert db.check_claim(conn, atom_id, {"context": dict(context, entity_role="owner")})["decision"] == "compatible"
    assert db.check_claim(conn, atom_id, {"context": dict(context, entity_role="equipment supplier")})["fields"] == [
        "entity_role",
    ]
    assert db.check_claim(conn, atom_id, {"context": dict(context, jurisdiction="IN")})["decision"] == "wrong_context"
    with pytest.raises(ValueError, match="excerpt was not found"):
        db.add_reviewed_atom(conn, imported["receipt_id"], dict(atom, evidence_text="Fabricated text"))


@pytest.mark.parametrize("provider,item,scope", [
    ("federal-register", {"document_number": "111-1", "title": "Construction notice",
                          "abstract": "Sample notice", "publication_date": "2026-01-01",
                          "effective_on": "2026-12-01"}, "US"),
    ("openalex", {"id": "https://openalex.org/W1", "display_name": "Construction paper",
                  "publication_date": "2026-01-02"}, "ZZ"),
])
def test_api_uses_sources_as_screening_metadata(conn, monkeypatch, provider, item, scope):
    monkeypatch.setenv("OPENALEX_API_KEY", "test-credential")

    def fetch(url, *, allow_redirects):
        assert not allow_redirects
        assert ("test-credential" in url) == (provider == "openalex")
        return url, "application/json", json.dumps({"results": [item]}).encode()

    result = ingest_api(conn, provider, "construction", "PATENTS_TECH", fetch=fetch)
    atom = db.get_atom(conn, result["atom_ids"][0])
    assert atom["context"]["jurisdiction"] == scope
    assert atom["context"]["verification_tier"] == "secondary_screening"
    assert atom["context"]["as_of_date"] == date.fromisoformat(atom["retrieved_at"][:10]).isoformat()
    assert "test-credential" not in atom["receipt_url"]
    assert "test-credential" not in conn.execute("SELECT target FROM ingestion_runs").fetchone()[0]


def test_invalid_api_rolls_back_document_and_logs_failure(conn):
    with pytest.raises(ValueError, match="results list"):
        ingest_api(conn, "openalex", "test", "PATENTS_TECH",
                   fetch=lambda url, **kwargs: (url, "application/json", b'{"error":"test"}'))
    assert conn.execute("SELECT count(*) FROM source_receipts").fetchone()[0] == 0
    assert conn.execute("SELECT status FROM ingestion_runs").fetchone()[0] == "failed"


def test_cli_reopens_local_db(tmp_path, capsys):
    path = tmp_path / "evidence.sqlite3"
    with closing(db.connect(path)) as connection:
        ingest_url(connection, PAGE, "IN-MH", "ENV_ENERGY", fetch=html_fetch)
    assert main(["ingest", "--database", str(path), "search", "clearance", "--jurisdiction", "IN-MH"]) == 0
    assert json.loads(capsys.readouterr().out)[0]["context"]["jurisdiction"] == "IN-MH"


@pytest.mark.parametrize("error_factory,reason", [
    (lambda: HTTPError(PAGE, 429, "Too Many Requests", None, None), "HTTP 429: Too Many Requests"),
    (lambda: HTTPError(PAGE, 503, "Service Unavailable", None, None), "HTTP 503: Service Unavailable"),
    (lambda: URLError(socket.gaierror(-2, "Name or service not known")), "DNS: [Errno -2] Name or service not known"),
    (lambda: socket.gaierror(-2, "Name or service not known"), "DNS: [Errno -2] Name or service not known"),
    (lambda: TimeoutError("read timed out"), "Timeout: read timed out"),
])
def test_url_fetch_errors_return_and_log_gap(conn, error_factory, reason):
    def fail(url):
        raise error_factory()

    result = ingest_url(conn, PAGE, "IN-MH", "ENV_ENERGY", fetch=fail)
    assert result["status"] == "error" and result["gap"]["code"] == "fetch_failed"
    assert result["gap"]["target"] == PAGE and result["gap"]["reason"] == reason
    row = conn.execute("SELECT status, error_reason, ended_at FROM ingestion_runs").fetchone()
    assert tuple(row)[:2] == ("error", reason) and row["ended_at"]
    assert db.latest_receipt(conn, PAGE) is None


@pytest.mark.parametrize("succeeds", [True, False])
def test_openalex_contact_and_bounded_429_backoff(conn, monkeypatch, succeeds):
    attempts, delays = [], []
    monkeypatch.setattr("stratos.ingest_url.time.sleep", delays.append)
    monkeypatch.setenv("STRATOS_OPENALEX_MAILTO", "env@example.org")
    monkeypatch.setenv("OPENALEX_API_KEY", "private-key")
    contact = "env@example.org" if succeeds else "flag@example.org"

    def fetch(url, *, allow_redirects, user_agent):
        assert not allow_redirects
        assert parse_qs(urlsplit(url).query)["mailto"] == [contact]
        assert f"mailto:{contact}" in user_agent
        attempts.append(url)
        if len(attempts) < 3 or not succeeds:
            raise HTTPError(url, 429, "Too Many Requests", {"Retry-After": "90"}, None)
        return url, "application/json", b'{"results": []}'

    result = ingest_api(conn, "openalex", "test", "PATENTS_TECH",
                        mailto=None if succeeds else contact, fetch=fetch)
    assert len(attempts) == 3 and delays == [5, 5]
    run = conn.execute("SELECT status, target, error_reason FROM ingestion_runs").fetchone()
    assert contact not in run["target"] and "private-key" not in run["target"]
    if succeeds:
        assert run["status"] == "ok" and result["atom_ids"] == []
    else:
        assert result["gap"]["code"] == "fetch_failed"
        assert run["status"] == "error" and run["error_reason"] == "HTTP 429: Too Many Requests"


def test_api_503_returns_gap_without_retries(conn):
    attempts = []

    def fetch(url, **kwargs):
        attempts.append(url)
        raise HTTPError(url, 503, "Service Unavailable", None, None)

    result = ingest_api(conn, "federal-register", "test", "ENV_ENERGY", fetch=fetch)
    assert len(attempts) == 1
    assert result["gap"]["reason"] == "HTTP 503: Service Unavailable"
    assert tuple(conn.execute("SELECT status, error_reason FROM ingestion_runs").fetchone()) == (
        "error", "HTTP 503: Service Unavailable",
    )


def test_db_upgrades_existing_run_log(tmp_path):
    path = tmp_path / "old.db"
    with closing(sqlite3.connect(path)) as old:
        old.executescript("""
            CREATE TABLE ingestion_runs (id INTEGER PRIMARY KEY, layer TEXT, target TEXT,
                started_at TEXT, ended_at TEXT, status TEXT CHECK(status IN ('ok', 'failed')),
                atom_count INTEGER, error_type TEXT);
            INSERT INTO ingestion_runs VALUES (1, 'url', 'old', 'started', 'ended', 'ok', 1, NULL);
        """)
    with closing(db.connect(path)) as upgraded:
        def fetch(url):
            raise TimeoutError("read timed out")
        ingest_url(upgraded, PAGE, "IN", "ENV_ENERGY", fetch=fetch)
        rows = upgraded.execute("SELECT status, error_reason FROM ingestion_runs ORDER BY id").fetchall()
        assert [tuple(row) for row in rows] == [("ok", None), ("error", "Timeout: read timed out")]
