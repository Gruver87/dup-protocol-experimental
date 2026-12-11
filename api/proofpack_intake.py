"""ProofPack commitment intake — node observation registry (not consensus).

Accepts proofpack.dup_commit_request.v1, binds current tip height/hash, appends
a hash-chained local journal. Returns a receipt ProofPack can store.

Honesty:
  - Proves this node saw the commitment digests at observed tip.
  - Does NOT prove consensus inclusion, finality, authorship, or PASS.
  - Optional ``feature_proofpack_tx`` enqueue yields ``tx_ref`` = mempool_pending only
    (operator-sponsored). Still not finality / not authorship / not PASS.
"""

from __future__ import annotations

import json
import os
import re
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

_HEX64 = re.compile(r"^[0-9a-fA-F]{64}$")
_GENESIS_PREV = "0" * 64
_LOCK = threading.Lock()
SCHEMA_REQ = "proofpack.dup_commit_request.v1"
SCHEMA_EVT = "proofpack.dup_commit_event.v1"


class ProofPackIntakeError(ValueError):
    """Fail-closed validation / IO refusal."""


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _sha256_hex(raw: bytes) -> str:
    import hashlib

    return hashlib.sha256(raw).hexdigest()


def journal_path_for_config(cfg: Any) -> Path:
    db_path = getattr(cfg, "db_path", None) or "data/blockchain.db"
    base = Path(str(db_path)).expanduser()
    parent = base.parent if base.suffix else base
    if not str(parent):
        parent = Path("data")
    return parent / "proofpack_commits.jsonl"


def _validate_hex64(name: str, value: Any) -> str:
    if value is None or not isinstance(value, str) or not _HEX64.match(value.strip()):
        raise ProofPackIntakeError(f"refuse: {name} must be 64 hex chars")
    return value.strip().lower()


def validate_request(body: dict) -> dict[str, str]:
    if not isinstance(body, dict):
        raise ProofPackIntakeError("refuse: body must be a JSON object")
    schema = str(body.get("schema") or SCHEMA_REQ)
    if schema != SCHEMA_REQ:
        raise ProofPackIntakeError(
            f"refuse: unsupported schema {schema!r}; want {SCHEMA_REQ}"
        )
    commitment = _validate_hex64("commitment_sha256", body.get("commitment_sha256"))
    manifest = body.get("manifest_sha256")
    content = body.get("content_sha256")
    out = {
        "schema": SCHEMA_REQ,
        "commitment_sha256": commitment,
        "manifest_sha256": _validate_hex64("manifest_sha256", manifest)
        if manifest
        else "",
        "content_sha256": _validate_hex64("content_sha256", content) if content else "",
        "sealed_at_claim": str(body.get("sealed_at_claim") or "")[:128],
    }
    return out


def _event_hash(prev: str, body: dict[str, Any]) -> str:
    payload = {"prev_sha256": prev, **body}
    raw = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode(
        "utf-8"
    )
    return _sha256_hex(raw)


def _tail_prev(path: Path) -> str:
    if not path.is_file():
        return _GENESIS_PREV
    prev = _GENESIS_PREV
    with path.open("r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            if isinstance(row, dict) and row.get("event_sha256"):
                prev = str(row["event_sha256"])
    return prev


def _tip_snapshot(blockchain: Any) -> tuple[Optional[int], Optional[str]]:
    height: Optional[int] = None
    tip_hash: Optional[str] = None
    if blockchain is None:
        return None, None
    try:
        if hasattr(blockchain, "get_height"):
            height = int(blockchain.get_height())
        elif hasattr(blockchain, "height"):
            height = int(blockchain.height)
    except Exception:
        height = None
    try:
        tip = None
        if hasattr(blockchain, "get_last_block"):
            tip = blockchain.get_last_block()
        elif hasattr(blockchain, "last_block"):
            tip = blockchain.last_block
        if tip is not None:
            tip_hash = getattr(tip, "hash", None) or getattr(tip, "block_hash", None)
            if isinstance(tip, dict):
                tip_hash = tip.get("hash") or tip.get("block_hash")
            if tip_hash is not None:
                tip_hash = str(tip_hash).lower().replace("0x", "")
                if not _HEX64.match(tip_hash):
                    tip_hash = None
    except Exception:
        tip_hash = None
    return height, tip_hash


def accept_commitment(
    body: dict,
    *,
    cfg: Any,
    blockchain: Any = None,
    tx_meta: Optional[dict[str, Any]] = None,
) -> dict[str, Any]:
    """Validate + append observation; return ProofPack-compatible receipt.

    ``tx_meta`` (optional) records mempool enqueue outcome in the same journal
    event (tx_ref / enqueue_status). Never invents inclusion/finality.
    """
    req = validate_request(body)
    height, tip_hash = _tip_snapshot(blockchain)
    path = journal_path_for_config(cfg)
    path.parent.mkdir(parents=True, exist_ok=True)
    observed_at = _utc_now()
    meta = dict(tx_meta or {})
    tx_ref = meta.get("tx_ref")
    tx_ref_status = meta.get("tx_ref_status")
    enqueue_status = meta.get("enqueue_status")

    with _LOCK:
        prev = _tail_prev(path)
        event_body = {
            "schema": SCHEMA_EVT,
            "at": observed_at,
            "observed_at": observed_at,
            "commitment_sha256": req["commitment_sha256"],
            "manifest_sha256": req["manifest_sha256"] or None,
            "content_sha256": req["content_sha256"] or None,
            "sealed_at_claim": req["sealed_at_claim"] or None,
            "tip_height": height,
            "tip_hash": tip_hash,
            "tx_ref": tx_ref,
            "tx_ref_status": tx_ref_status,
            "enqueue_status": enqueue_status,
            "note": (
                "Local node observation of ProofPack commitment digests. "
                "Not consensus inclusion, not finality, not authorship, not PASS. "
                "tx_ref when present is mempool_pending (operator-sponsored) only."
            ),
        }
        event_sha = _event_hash(prev, event_body)
        row = {"prev_sha256": prev, **event_body, "event_sha256": event_sha}
        with path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
            fh.flush()
            os.fsync(fh.fileno())

    note = (
        "ProofPack intake receipt — tip-bound observation on this node only. "
        "Does not prove L1 consensus inclusion or finality."
    )
    if tx_ref:
        note = (
            "ProofPack intake + mempool_pending tx_ref (operator-sponsored). "
            "Not block inclusion, not finality, not authorship, not PASS."
        )

    out: dict[str, Any] = {
        "ok": True,
        "accepted": True,
        "height": height,
        "tip_hash": tip_hash,
        "receipt": event_sha,
        "tx_ref": tx_ref,
        "tx_ref_status": tx_ref_status,
        "enqueue_status": enqueue_status,
        "observed_at": observed_at,
        "journal": str(path),
        "note": note,
    }
    if meta.get("from_addr"):
        out["from_addr"] = meta.get("from_addr")
    if meta.get("gas") is not None:
        out["gas"] = meta.get("gas")
    return out


def lookup_commitment(commitment_sha256: str, *, cfg: Any) -> dict[str, Any]:
    dig = _validate_hex64("commitment_sha256", commitment_sha256)
    path = journal_path_for_config(cfg)
    if not path.is_file():
        return {
            "ok": False,
            "found": False,
            "commitment_sha256": dig,
            "note": "no proofpack commit journal on this node",
        }
    matches: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            if (
                isinstance(row, dict)
                and str(row.get("commitment_sha256") or "").lower() == dig
            ):
                matches.append(row)
    if not matches:
        return {
            "ok": True,
            "found": False,
            "commitment_sha256": dig,
            "count": 0,
        }
    latest = matches[-1]
    return {
        "ok": True,
        "found": True,
        "commitment_sha256": dig,
        "count": len(matches),
        "latest": {
            "event_sha256": latest.get("event_sha256"),
            "observed_at": latest.get("observed_at"),
            "tip_height": latest.get("tip_height"),
            "tip_hash": latest.get("tip_hash"),
            "tx_ref": latest.get("tx_ref"),
            "tx_ref_status": latest.get("tx_ref_status"),
            "enqueue_status": latest.get("enqueue_status"),
        },
        "note": (
            "Observation lookup only — journal fields are not consensus inclusion. "
            "Attach live tx resolution via resolve_commitment_tx when tx_ref present."
        ),
    }


def verify_journal(*, cfg: Any) -> dict[str, Any]:
    path = journal_path_for_config(cfg)
    if not path.is_file():
        return {"ok": True, "empty": True, "events": 0, "path": str(path)}
    prev = _GENESIS_PREV
    count = 0
    with path.open("r", encoding="utf-8") as fh:
        for lineno, line in enumerate(fh, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                return {"ok": False, "error": f"bad JSON line {lineno}", "path": str(path)}
            if str(row.get("prev_sha256")) != prev:
                return {"ok": False, "error": f"chain break line {lineno}", "path": str(path)}
            body = {k: v for k, v in row.items() if k not in ("prev_sha256", "event_sha256")}
            if _event_hash(prev, body) != row.get("event_sha256"):
                return {"ok": False, "error": f"hash mismatch line {lineno}", "path": str(path)}
            prev = str(row.get("event_sha256"))
            count += 1
    return {"ok": True, "events": count, "head_sha256": prev if count else None, "path": str(path)}
