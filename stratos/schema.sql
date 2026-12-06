CREATE TABLE IF NOT EXISTS source_blobs (
    sha256 TEXT PRIMARY KEY CHECK (length(sha256) = 64),
    body BLOB NOT NULL
);

CREATE TABLE IF NOT EXISTS source_receipts (
    id INTEGER PRIMARY KEY,
    url TEXT NOT NULL,
    final_url TEXT NOT NULL,
    sha256 TEXT NOT NULL REFERENCES source_blobs(sha256),
    media_type TEXT NOT NULL,
    retrieved_at TEXT NOT NULL,
    checked_at TEXT NOT NULL,
    expires_at TEXT NOT NULL,
    UNIQUE (url, sha256, final_url, media_type)
);
CREATE INDEX IF NOT EXISTS receipts_by_url ON source_receipts(url, checked_at DESC, id DESC);

CREATE TABLE IF NOT EXISTS evidence_atoms (
    id INTEGER PRIMARY KEY,
    receipt_id INTEGER NOT NULL REFERENCES source_receipts(id),
    fingerprint TEXT NOT NULL UNIQUE,
    source_locator TEXT NOT NULL,
    title TEXT NOT NULL,
    evidence_text TEXT NOT NULL,
    value_json TEXT CHECK (value_json IS NULL OR json_valid(value_json)),
    theme_code TEXT NOT NULL CHECK (theme_code IN (
        'TAX_GRANTS', 'PRODUCT_SAFETY', 'TRADE_TARIFFS', 'LABOUR_LICENSING',
        'ENV_ENERGY', 'DATA_DIGITAL', 'PROCUREMENT_FDI', 'PATENTS_TECH')),
    jurisdiction TEXT NOT NULL,
    as_of_date TEXT NOT NULL,
    sector_scope TEXT NOT NULL,
    entity_role TEXT NOT NULL CHECK (json_type(entity_role) = 'array' AND json_array_length(entity_role) > 0),
    metric_type TEXT NOT NULL,
    unit_basis TEXT NOT NULL,
    currency_fx_basis TEXT NOT NULL,
    verification_tier TEXT NOT NULL CHECK (verification_tier IN (
        'illustrative_assumption', 'secondary_screening', 'verified_primary')),
    published_on TEXT,
    announced_on TEXT,
    enacted_on TEXT,
    effective_from TEXT,
    effective_to TEXT,
    CHECK (effective_from IS NULL OR effective_to IS NULL OR effective_from <= effective_to)
);
CREATE INDEX IF NOT EXISTS atoms_by_scope ON evidence_atoms(jurisdiction, theme_code);

CREATE TABLE IF NOT EXISTS cause_effect_links (
    id INTEGER PRIMARY KEY,
    atom_id INTEGER NOT NULL REFERENCES evidence_atoms(id),
    activity TEXT NOT NULL,
    authority TEXT NOT NULL,
    authority_jurisdiction TEXT NOT NULL,
    predicate TEXT NOT NULL CHECK (predicate IN (
        'GOVERNED_BY', 'ELIGIBLE_FOR', 'SPILLOVER_TO', 'SUBSTITUTES',
        'INDUCES_DEMAND_FOR', 'DOWNSTREAM_OF', 'ADJACENT_REUSE')),
    direction INTEGER NOT NULL CHECK (direction IN (-1, 0, 1)),
    note TEXT NOT NULL,
    UNIQUE (atom_id, activity, authority, authority_jurisdiction, predicate, direction, note)
);
CREATE INDEX IF NOT EXISTS links_by_activity ON cause_effect_links(activity, authority_jurisdiction);

CREATE TABLE IF NOT EXISTS ingestion_runs (
    id INTEGER PRIMARY KEY,
    layer TEXT NOT NULL CHECK (layer IN ('api', 'url')),
    target TEXT NOT NULL,
    started_at TEXT NOT NULL,
    ended_at TEXT,
    status TEXT NOT NULL CHECK (status IN ('running', 'ok', 'cache_hit', 'failed', 'error')),
    atom_count INTEGER NOT NULL DEFAULT 0,
    error_type TEXT,
    error_reason TEXT
);

CREATE VIRTUAL TABLE IF NOT EXISTS evidence_fts USING fts5(
    title, evidence_text, content='evidence_atoms', content_rowid='id',
    tokenize = 'unicode61 remove_diacritics 0 categories ''L* N* Co M*'''
);
CREATE TRIGGER IF NOT EXISTS evidence_insert AFTER INSERT ON evidence_atoms BEGIN
    INSERT INTO evidence_fts(rowid, title, evidence_text) VALUES (new.id, new.title, new.evidence_text);
END;
CREATE TRIGGER IF NOT EXISTS evidence_delete AFTER DELETE ON evidence_atoms BEGIN
    INSERT INTO evidence_fts(evidence_fts, rowid, title, evidence_text)
    VALUES ('delete', old.id, old.title, old.evidence_text);
END;
CREATE TRIGGER IF NOT EXISTS evidence_update AFTER UPDATE ON evidence_atoms BEGIN
    INSERT INTO evidence_fts(evidence_fts, rowid, title, evidence_text)
    VALUES ('delete', old.id, old.title, old.evidence_text);
    INSERT INTO evidence_fts(rowid, title, evidence_text) VALUES (new.id, new.title, new.evidence_text);
END;
