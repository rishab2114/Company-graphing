"""Local receipt storage, searchable evidence and departmental links."""
from __future__ import annotations

import hashlib
import json
import re
import sqlite3
from contextlib import contextmanager
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from .evidence import STRATOS_CONTEXT_KEYS, TIER_RANK, verify_evidence_compatibility

THEMES = (
    "TAX_GRANTS", "PRODUCT_SAFETY", "TRADE_TARIFFS", "LABOUR_LICENSING",
    "ENV_ENERGY", "DATA_DIGITAL", "PROCUREMENT_FDI", "PATENTS_TECH",
)

INDIA_JURISDICTIONS = {
    "IN": ("India", "union"),
    "IN-AN": ("Andaman and Nicobar Islands", "union territory"),
    "IN-AP": ("Andhra Pradesh", "state"),
    "IN-AR": ("Arunachal Pradesh", "state"),
    "IN-AS": ("Assam", "state"),
    "IN-BR": ("Bihar", "state"),
    "IN-CG": ("Chhattisgarh", "state"),
    "IN-CH": ("Chandigarh", "union territory"),
    "IN-DH": ("Dadra and Nagar Haveli and Daman and Diu", "union territory"),
    "IN-DL": ("Delhi", "union territory"),
    "IN-GA": ("Goa", "state"),
    "IN-GJ": ("Gujarat", "state"),
    "IN-HP": ("Himachal Pradesh", "state"),
    "IN-HR": ("Haryana", "state"),
    "IN-JH": ("Jharkhand", "state"),
    "IN-JK": ("Jammu and Kashmir", "union territory"),
    "IN-KA": ("Karnataka", "state"),
    "IN-KL": ("Kerala", "state"),
    "IN-LA": ("Ladakh", "union territory"),
    "IN-LD": ("Lakshadweep", "union territory"),
    "IN-MH": ("Maharashtra", "state"),
    "IN-ML": ("Meghalaya", "state"),
    "IN-MN": ("Manipur", "state"),
    "IN-MP": ("Madhya Pradesh", "state"),
    "IN-MZ": ("Mizoram", "state"),
    "IN-NL": ("Nagaland", "state"),
    "IN-OD": ("Odisha", "state"),
    "IN-PB": ("Punjab", "state"),
    "IN-PY": ("Puducherry", "union territory"),
    "IN-RJ": ("Rajasthan", "state"),
    "IN-SK": ("Sikkim", "state"),
    "IN-TN": ("Tamil Nadu", "state"),
    "IN-TR": ("Tripura", "state"),
    "IN-TS": ("Telangana", "state"),
    "IN-UK": ("Uttarakhand", "state"),
    "IN-UP": ("Uttar Pradesh", "state"),
    "IN-WB": ("West Bengal", "state"),
}

DATES = ("published_on", "announced_on", "enacted_on", "effective_from", "effective_to")
_ATOM_COLUMNS = (
    "receipt_id", "source_locator", "title", "evidence_text", "value_json", "theme_code",
    *STRATOS_CONTEXT_KEYS, *DATES,
)


def connect(path: str | Path) -> sqlite3.Connection:
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    try:
        conn.execute("PRAGMA foreign_keys = ON")
        schema = Path(__file__).with_name("schema.sql").read_text(encoding="utf-8")
        columns = {row["name"] for row in conn.execute("PRAGMA table_info(ingestion_runs)")}
        if columns and "error_reason" not in columns:
            # Preserve run history in local databases made before fetch gaps were logged.
            conn.executescript(
                "BEGIN IMMEDIATE; ALTER TABLE ingestion_runs RENAME TO ingestion_runs_old; "
                + schema + """
                INSERT INTO ingestion_runs(id, layer, target, started_at, ended_at, status, atom_count, error_type)
                SELECT id, layer, target, started_at, ended_at, status, atom_count, error_type
                FROM ingestion_runs_old;
                DROP TABLE ingestion_runs_old; COMMIT;
                """
            )
        else:
            conn.executescript(schema)
    except BaseException:
        conn.close()
        raise
    return conn


def timestamp() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


def jurisdiction_code(value: str) -> str:
    value = value.strip().upper()
    if not re.fullmatch(r"[A-Z]{2}(?:-[A-Z0-9]{1,3})?", value):
        raise ValueError("use a country or subdivision code such as IN or IN-MH")
    if value.startswith("IN-") and value not in INDIA_JURISDICTIONS:
        raise ValueError(f"unknown Indian subdivision: {value}")
    return value


def latest_receipt(conn, url: str):
    return conn.execute(
        """SELECT r.*, b.body FROM source_receipts r JOIN source_blobs b USING (sha256)
           WHERE r.url = ? ORDER BY checked_at DESC, id DESC LIMIT 1""", (url,)
    ).fetchone()


def save_receipt(conn, url: str, final_url: str, media_type: str, body: bytes, ttl: int) -> sqlite3.Row:
    if ttl < 0:
        raise ValueError("TTL must be non-negative")
    sha = hashlib.sha256(body).hexdigest()
    now = timestamp()
    expires = (datetime.fromisoformat(now) + timedelta(seconds=ttl)).isoformat(timespec="microseconds")
    conn.execute("INSERT INTO source_blobs VALUES (?, ?) ON CONFLICT(sha256) DO NOTHING", (sha, body))
    return conn.execute(
        """INSERT INTO source_receipts(url, final_url, sha256, media_type, retrieved_at, checked_at, expires_at)
           VALUES (?, ?, ?, ?, ?, ?, ?)
           ON CONFLICT(url, sha256, final_url, media_type)
           DO UPDATE SET checked_at=excluded.checked_at, expires_at=excluded.expires_at
           RETURNING *""",
        (url, final_url, sha, media_type, now, now, expires),
    ).fetchone()


@contextmanager
def ingestion_run(conn, layer: str, target: str):
    with conn:
        run_id = conn.execute(
            "INSERT INTO ingestion_runs(layer, target, started_at, status) VALUES (?, ?, ?, 'running')",
            (layer, target, timestamp()),
        ).lastrowid
    result = {"status": "ok", "atom_count": 0, "error_type": None, "error_reason": None}
    try:
        with conn:
            yield result
            conn.execute(
                """UPDATE ingestion_runs SET ended_at=?, status=?, atom_count=?, error_type=?,
                   error_reason=? WHERE id=?""",
                (timestamp(), result["status"], result["atom_count"], result["error_type"],
                 result["error_reason"], run_id),
            )
    except Exception as exc:
        with conn:
            conn.execute(
                "UPDATE ingestion_runs SET ended_at=?, status='failed', error_type=? WHERE id=?",
                (timestamp(), type(exc).__name__, run_id),
            )
        raise


def screening_context(receipt, jurisdiction: str, metric_type: str) -> dict:
    return {
        "jurisdiction": jurisdiction, "as_of_date": receipt["retrieved_at"][:10],
        "sector_scope": "unspecified", "entity_role": ["unspecified"],
        "metric_type": metric_type, "unit_basis": "not_applicable",
        "currency_fx_basis": "not_applicable", "verification_tier": "secondary_screening",
    }


def add_atom(conn, receipt_id: int, atom: dict) -> int:
    context = atom.get("context", {})
    if any(not context.get(key) for key in STRATOS_CONTEXT_KEYS):
        raise ValueError("all eight evidence context keys are required")
    if context["verification_tier"] not in TIER_RANK or atom.get("theme_code") not in THEMES:
        raise ValueError("unknown theme or verification tier")
    roles = context["entity_role"]
    roles = [roles] if isinstance(roles, str) else roles
    if not isinstance(roles, list) or not all(isinstance(role, str) and role.strip() for role in roles):
        raise ValueError("entity_role must contain non-empty strings")
    clean = dict(context, entity_role=json.dumps(sorted(set(roles)), ensure_ascii=False),
                 jurisdiction=jurisdiction_code(context["jurisdiction"]))
    if any(not isinstance(clean[key], str) or not clean[key].strip() for key in STRATOS_CONTEXT_KEYS):
        raise ValueError("context fields other than entity_role must be non-empty strings")
    if any(not isinstance(atom.get(key), str) or not atom[key].strip()
           for key in ("source_locator", "title", "evidence_text")):
        raise ValueError("source_locator, title and evidence_text must be non-empty")
    dates = {key: date.fromisoformat(atom[key]).isoformat() if atom.get(key) else None for key in DATES}
    clean["as_of_date"] = date.fromisoformat(clean["as_of_date"]).isoformat()
    receipt = conn.execute("SELECT retrieved_at FROM source_receipts WHERE id=?", (receipt_id,)).fetchone()
    if receipt is None:
        raise ValueError(f"unknown receipt: {receipt_id}")
    if clean["as_of_date"] < receipt["retrieved_at"][:10]:
        raise ValueError("evidence as_of_date predates the stored snapshot")
    value = json.dumps(atom["value"], sort_keys=True, ensure_ascii=False, allow_nan=False) if "value" in atom else None
    record = dict(atom, **clean, **dates, receipt_id=receipt_id, value_json=value)
    canonical = json.dumps([record.get(key) for key in _ATOM_COLUMNS], ensure_ascii=False)
    record["fingerprint"] = hashlib.sha256(canonical.encode()).hexdigest()
    columns = ", ".join((*_ATOM_COLUMNS, "fingerprint"))
    placeholders = ", ".join(":" + key for key in (*_ATOM_COLUMNS, "fingerprint"))
    row = conn.execute(
        f"INSERT INTO evidence_atoms ({columns}) VALUES ({placeholders}) ON CONFLICT(fingerprint) DO NOTHING RETURNING id",
        record,
    ).fetchone()
    if row is None:
        row = conn.execute("SELECT id FROM evidence_atoms WHERE fingerprint=:fingerprint", record).fetchone()
    return row["id"]


def _evidence(row) -> dict:
    atom = dict(row)
    atom["atom_id"] = atom.pop("id")
    atom.pop("fingerprint")
    atom["context"] = {key: atom.pop(key) for key in STRATOS_CONTEXT_KEYS}
    atom["context"]["entity_role"] = json.loads(atom["context"]["entity_role"])
    value = atom.pop("value_json")
    if value is not None:
        atom["value"] = json.loads(value)
    return atom


_EVIDENCE_SELECT = """
SELECT a.*, r.url AS receipt_url, r.final_url, r.sha256 AS receipt_sha256,
       r.retrieved_at, r.checked_at, r.expires_at
FROM evidence_atoms a JOIN source_receipts r ON r.id = a.receipt_id
"""


def get_atom(conn, atom_id: int) -> dict:
    row = conn.execute(_EVIDENCE_SELECT + " WHERE a.id=?", (atom_id,)).fetchone()
    if row is None:
        raise ValueError(f"unknown evidence atom: {atom_id}")
    return _evidence(row)


def check_claim(conn, atom_id: int, claim: dict) -> dict:
    return verify_evidence_compatibility(claim, get_atom(conn, atom_id))


def _scope(jurisdiction: str | None) -> tuple:
    if jurisdiction is None:
        return None, None
    code = jurisdiction_code(jurisdiction)
    return code, code.split("-", 1)[0]


def add_reviewed_atom(conn, receipt_id: int, atom: dict) -> int:
    from .ingest_url import extract_document

    receipt = conn.execute(
        """SELECT r.media_type, b.body FROM source_receipts r
           JOIN source_blobs b USING (sha256) WHERE r.id=?""", (receipt_id,)
    ).fetchone()
    if receipt is None:
        raise ValueError(f"unknown receipt: {receipt_id}")
    _, extracted, _ = extract_document(receipt["body"], receipt["media_type"])
    excerpt = atom.get("evidence_text")
    if not isinstance(excerpt, str) or not excerpt.strip():
        raise ValueError("provide an excerpt from the stored document")
    if " ".join(excerpt.split()) not in " ".join(extracted.split()):
        raise ValueError("the supplied excerpt was not found in the extracted snapshot")
    return add_atom(conn, receipt_id, atom)


def search(conn, query: str, jurisdiction: str | None = None,
           theme: str | None = None, limit: int = 10, fresh_only: bool = False) -> list[dict]:
    # Bind one literal FTS phrase per whitespace-separated term, with no raw FTS syntax.
    terms = [term for term in query.split() if any(ch.isalnum() for ch in term)]
    if not terms or len(terms) > 32 or len(query) > 500 or limit < 1:
        raise ValueError("use a text query of up to 32 terms and 500 characters, and a positive limit")
    expression = " AND ".join('"' + term.replace('"', '""') + '"' for term in terms)
    code, parent = _scope(jurisdiction)
    rows = conn.execute(
        _EVIDENCE_SELECT.replace("SELECT a.*", "SELECT bm25(evidence_fts, 3.0, 1.0) AS rank, a.*", 1) +
        """ JOIN evidence_fts ON a.id = evidence_fts.rowid
            WHERE evidence_fts MATCH :expression
              AND (:code IS NULL OR a.jurisdiction IN (:code, :parent))
              AND (:theme IS NULL OR a.theme_code = :theme)
              AND (:fresh = 0 OR (r.expires_at > :now AND r.id = (
                  SELECT id FROM source_receipts newer WHERE newer.url = r.url
                  ORDER BY checked_at DESC, id DESC LIMIT 1)))
            ORDER BY rank, a.id LIMIT :limit""",
        {"expression": expression, "code": code, "parent": parent, "theme": theme,
         "fresh": fresh_only, "now": timestamp(), "limit": limit},
    )
    return [_evidence(row) for row in rows]


def add_link(conn, atom_id: int, activity: str, authority: str, authority_jurisdiction: str,
             predicate: str, direction: int, note: str) -> None:
    if not all(value.strip() for value in (activity, authority, note)):
        raise ValueError("activity, authority and rationale are required")
    conn.execute(
        """INSERT INTO cause_effect_links(atom_id, activity, authority, authority_jurisdiction,
             predicate, direction, note) VALUES (?, ?, ?, ?, ?, ?, ?) ON CONFLICT DO NOTHING""",
        (atom_id, activity.strip().casefold(), authority.strip(), jurisdiction_code(authority_jurisdiction),
         predicate, direction, note.strip()),
    )


def activity_links(conn, activity: str, jurisdiction: str | None = None) -> list[dict]:
    code, parent = _scope(jurisdiction)
    rows = conn.execute(
        """SELECT l.*, a.theme_code, a.jurisdiction AS rule_jurisdiction, a.title, a.source_locator,
                  a.verification_tier, a.effective_from, a.effective_to,
                  r.url AS receipt_url, r.sha256 AS receipt_sha256, r.expires_at
           FROM cause_effect_links l JOIN evidence_atoms a ON a.id=l.atom_id
           JOIN source_receipts r ON r.id=a.receipt_id
           WHERE l.activity=:activity AND (
               :code IS NULL OR (l.authority_jurisdiction IN (:code, :parent)
                                 AND a.jurisdiction IN (:code, :parent)))
           ORDER BY l.authority_jurisdiction, l.authority, l.atom_id, l.id""",
        {"activity": activity.strip().casefold(), "code": code, "parent": parent},
    )
    return [dict(row, output_label="Discovered hypothesis") for row in rows]
