"""Bounded metadata retrieval from the Federal Register and OpenAlex."""

from __future__ import annotations

import json
import os
import re
from datetime import date
from urllib.parse import urlencode

from . import db
from .ingest_url import DEFAULT_TTL, fetch_document, fetch_gap, fetch_source

ENDPOINTS = {
    "federal-register": "https://www.federalregister.gov/api/v1/documents.json",
    "openalex": "https://api.openalex.org/works",
}


def _items(provider: str, term: str, limit: int) -> dict:
    if provider == "federal-register":
        return {"conditions[term]": term, "per_page": limit, "order": "newest"}
    return {"search": term, "per_page": limit}


def _record(provider: str, item: dict) -> tuple:
    if provider == "federal-register":
        return (
            item.get("document_number"), item.get("title"), item.get("abstract"),
            item.get("html_url"), item.get("publication_date"), item.get("effective_on"),
        )
    return (
        item.get("id"), item.get("display_name") or item.get("title"), None,
        item.get("doi") or item.get("id"), item.get("publication_date"), None,
    )


def ingest_api(conn, provider: str, term: str, theme: str, *, limit: int = 20,
               jurisdiction: str | None = None, ttl: int = DEFAULT_TTL,
               refresh: bool = False, mailto: str | None = None, fetch=fetch_document) -> dict:
    if provider not in ENDPOINTS or theme not in db.THEMES or not term.strip() or not 1 <= limit <= 100 or ttl < 0:
        raise ValueError("use a supported provider, theme, search term, limit (1–100) and non-negative TTL")
    if provider == "federal-register":
        if mailto is not None:
            raise ValueError("--mailto applies only to OpenAlex")
        if jurisdiction is not None and db.jurisdiction_code(jurisdiction) != "US":
            raise ValueError("the Federal Register adapter is scoped to US federal notices")
        jurisdiction = "US"
    else:
        if jurisdiction is not None and db.jurisdiction_code(jurisdiction) != "ZZ":
            raise ValueError("OpenAlex results have unspecified legal jurisdiction; omit jurisdiction or use ZZ")
        jurisdiction = "ZZ"

    params = _items(provider, term.strip(), limit)
    receipt_url = ENDPOINTS[provider] + "?" + urlencode(params)
    with db.ingestion_run(conn, "api", receipt_url) as run:
        cached = db.latest_receipt(conn, receipt_url)
        if cached is not None and cached["expires_at"] > db.timestamp() and not refresh:
            receipt, body = cached, cached["body"]
            run["status"] = "cache_hit"
        else:
            request_params = {}
            options = {"allow_redirects": False}
            if provider == "openalex":
                email = mailto if mailto is not None else os.environ.get("STRATOS_OPENALEX_MAILTO")
                if email:
                    if not re.fullmatch(r"[^@\s]+@[^@\s]+", email) or not email.isascii():
                        raise ValueError("OpenAlex mailto must be one ASCII email address")
                    request_params["mailto"] = email
                    options["user_agent"] = f"STRATOS prototype/0.1 (mailto:{email})"
                if key := os.environ.get("OPENALEX_API_KEY"):
                    request_params["api_key"] = key
            request_url = receipt_url + ("&" + urlencode(request_params) if request_params else "")
            response = fetch_source(fetch, request_url, run, retries=2 if provider == "openalex" else 0, **options)
            if response is None:
                return fetch_gap(run, receipt_url)
            _, media_type, body = response
            receipt = db.save_receipt(conn, receipt_url, receipt_url, media_type, body, ttl)

        payload = json.loads(body)
        if not isinstance(payload, dict) or not isinstance(payload.get("results"), list):
            raise ValueError("expected an API response with a results list")
        ids = []
        for item in payload["results"][:limit]:
            if not isinstance(item, dict):
                raise ValueError("expected an API result object")
            item_id, title, abstract, source_url, published, effective = _record(provider, item)
            if not item_id or not title:
                continue
            ids.append(db.add_atom(conn, receipt["id"], {
                "title": title, "evidence_text": abstract or title, "source_locator": str(item_id),
                "value": {"source_url": source_url, "provider": provider}, "theme_code": theme,
                "context": db.screening_context(receipt, jurisdiction, "source_metadata"),
                "published_on": date.fromisoformat(published).isoformat() if published else None,
                "effective_from": date.fromisoformat(effective).isoformat() if effective else None,
            }))
        run["atom_count"] = len(ids)
        return {"receipt_id": receipt["id"], "sha256": receipt["sha256"], "atom_ids": ids,
                "cache_hit": run["status"] == "cache_hit"}
