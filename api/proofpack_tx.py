"""ProofPack mempool commit — opt-in tip-bound zero-value tx (not finality).

When ``feature_proofpack_tx`` is on and the client requests ``enqueue_tx``,
the node operator wallet sponsors a zero-value transfer whose ``data`` carries
``proofpack.commitment.v1:<sha256>``. Mempool accept ⇒ ``tx_ref`` pending only.

Honesty:
  - ``from`` is the node wallet (operator-sponsored), not authorship proof.
  - ``tx_ref`` / mempool_pending ≠ block inclusion ≠ finality ≠ PASS.
  - Gas must come from explicit ``proofpack_tx_gas`` (no invent 21000).
  - Requires JWT admin at HTTP layer (not public money path).
"""

from __future__ import annotations

from typing import Any, Callable, Optional

from api.proofpack_intake import ProofPackIntakeError, _validate_hex64

COMMIT_DATA_PREFIX = "proofpack.commitment.v1:"
DEFAULT_SINK = "0x0000000000000000000000000000000000000000"


def commitment_data_payload(commitment_sha256: str) -> str:
    dig = _validate_hex64("commitment_sha256", commitment_sha256)
    return f"{COMMIT_DATA_PREFIX}{dig}"


def is_proofpack_commitment_data(data: str | None) -> bool:
    raw = str(data or "")
    if not raw.startswith(COMMIT_DATA_PREFIX):
        return False
    rest = raw[len(COMMIT_DATA_PREFIX) :]
    try:
        _validate_hex64("commitment_sha256", rest)
        return True
    except ProofPackIntakeError:
        return False


def _pending_nonce(bc: Any, mp: Any, address: str) -> int:
    tip = 0
    try:
        tip = int(bc.db.get_nonce(address) or 0)
    except Exception as exc:
        raise ProofPackIntakeError(f"refuse: cannot read nonce: {exc}") from exc
    highest = tip - 1
    try:
        rows = []
        if mp is not None and hasattr(mp, "get_sorted_transactions"):
            rows = list(mp.get_sorted_transactions() or [])
        elif mp is not None and hasattr(mp, "transactions"):
            rows = list(getattr(mp, "transactions").values())  # type: ignore[union-attr]
        for row in rows:
            if isinstance(row, dict):
                frm = str(row.get("from") or row.get("from_addr") or "")
                if frm.lower() != address.lower():
                    continue
                highest = max(highest, int(row.get("nonce") or 0))
            else:
                frm = str(getattr(row, "from_addr", "") or "")
                if frm.lower() != address.lower():
                    continue
                highest = max(highest, int(getattr(row, "nonce", 0) or 0))
    except Exception:
        pass
    return max(tip, highest + 1)


def enqueue_commitment_tx(
    commitment_sha256: str,
    *,
    bc: Any,
    mp: Any,
    cfg: Any,
    wallet: Any,
    submit_fn: Callable[[dict, Any, Any, Any], str],
) -> dict[str, Any]:
    """Sign + admit zero-value commitment data tx. Returns mempool_pending meta."""
    if not getattr(cfg, "feature_proofpack_tx", False):
        raise ProofPackIntakeError("refuse: feature_proofpack_tx disabled")
    gas_raw = getattr(cfg, "proofpack_tx_gas", None)
    if gas_raw is None or str(gas_raw).strip() == "":
        raise ProofPackIntakeError(
            "refuse: proofpack_tx_gas must be set (>0) when feature_proofpack_tx"
        )
    try:
        gas = int(gas_raw)
    except (TypeError, ValueError) as exc:
        raise ProofPackIntakeError("refuse: proofpack_tx_gas unparseable") from exc
    if gas <= 0:
        raise ProofPackIntakeError("refuse: proofpack_tx_gas must be positive")
    if wallet is None:
        raise ProofPackIntakeError("refuse: node wallet required for proofpack tx enqueue")
    from_addr = getattr(wallet, "address", None)
    if not from_addr:
        raise ProofPackIntakeError("refuse: wallet has no address")

    sink = str(getattr(cfg, "proofpack_tx_sink", "") or "").strip() or DEFAULT_SINK
    data = commitment_data_payload(commitment_sha256)
    nonce = _pending_nonce(bc, mp, str(from_addr))
    chain_id = int(getattr(cfg, "chain_id", 1) or 1)

    try:
        signed = wallet.sign_transaction(
            sink,
            0,
            nonce,
            chain_id,
            data=data,
            gas_limit=gas,
            amount_satoshi=0,
        )
    except Exception as exc:
        raise ProofPackIntakeError(f"refuse: wallet sign failed: {exc}") from exc

    body = dict(signed)
    if "gas" not in body and "gas_limit" in body:
        body["gas"] = body["gas_limit"]
    body["amount_satoshi"] = 0
    body["value"] = 0

    try:
        tx_hash = submit_fn(body, bc, mp, cfg)
    except Exception as exc:
        raise ProofPackIntakeError(f"refuse: mempool enqueue failed: {exc}") from exc

    return {
        "tx_ref": str(tx_hash),
        "tx_ref_status": "mempool_pending",
        "from_addr": str(from_addr),
        "to_addr": sink,
        "gas": gas,
        "nonce": nonce,
        "data_prefix": COMMIT_DATA_PREFIX,
        "note": (
            "Operator-sponsored zero-value mempool tx carrying commitment digest. "
            "mempool_pending != block inclusion != finality != authorship != PASS."
        ),
    }


def _normalize_tx_ref(tx_ref: str) -> str:
    raw = str(tx_ref or "").strip().lower().replace("0x", "")
    if not raw or len(raw) != 64:
        raise ProofPackIntakeError("refuse: tx_ref must be 64 hex chars")
    _validate_hex64("tx_ref", raw)
    return raw


def _tx_data(obj: Any) -> str:
    if obj is None:
        return ""
    if isinstance(obj, dict):
        return str(obj.get("data") or obj.get("input") or "")
    return str(getattr(obj, "data", "") or getattr(obj, "input", "") or "")


def _tx_block_height(obj: Any) -> int | None:
    if obj is None:
        return None
    if isinstance(obj, dict):
        h = obj.get("block_height")
        if h is None:
            h = obj.get("blockNumber") or obj.get("block_number")
    else:
        h = getattr(obj, "block_height", None)
    if h is None or str(h).strip() == "":
        return None
    try:
        if isinstance(h, str) and h.startswith("0x"):
            return int(h, 16)
        return int(h)
    except (TypeError, ValueError):
        return None


def _tx_block_hash(obj: Any) -> str | None:
    if obj is None:
        return None
    if isinstance(obj, dict):
        bh = obj.get("block_hash") or obj.get("blockHash")
    else:
        bh = getattr(obj, "block_hash", None)
    if bh is None or str(bh).strip() == "":
        return None
    return str(bh).lower().replace("0x", "")


def _finality_snapshot(finality_view: Any = None) -> dict[str, Any]:
    """Normalize FinalityView / dict into an honesty snapshot (never invent live)."""
    snap = {
        "quorum_live": False,
        "finalized_height": 0,
        "justified_height": 0,
        "detail": "local_path_only",
        "local_attestations_present": False,
    }
    if finality_view is None:
        return snap
    if isinstance(finality_view, dict):
        snap["quorum_live"] = bool(finality_view.get("quorum_live"))
        snap["finalized_height"] = int(finality_view.get("finalized_height") or 0)
        snap["justified_height"] = int(finality_view.get("justified_height") or 0)
        snap["detail"] = str(finality_view.get("detail") or "local_path_only")
        snap["local_attestations_present"] = bool(
            finality_view.get("local_attestations_present")
        )
        return snap
    snap["quorum_live"] = bool(getattr(finality_view, "quorum_live", False))
    snap["finalized_height"] = int(getattr(finality_view, "finalized_height", 0) or 0)
    snap["justified_height"] = int(getattr(finality_view, "justified_height", 0) or 0)
    snap["detail"] = str(getattr(finality_view, "detail", "") or "local_path_only")
    snap["local_attestations_present"] = bool(
        getattr(finality_view, "local_attestations_present", False)
    )
    return snap


def resolve_commitment_tx(
    tx_ref: str,
    *,
    commitment_sha256: str,
    bc: Any,
    mp: Any = None,
    db: Any = None,
    confirmations_required: int = 3,
    finality_view: Any = None,
) -> dict[str, Any]:
    """Resolve journal tx_ref against local node state.

    Status ladder (fail-closed):
      ``mempool_pending`` → ``included`` → ``confirmed_depth`` → ``finalized``
      or ``unavailable``.

    ``finalized`` only when FinalityView.quorum_live and
    included_height <= finalized_height. Confirmations depth is never finality.
    """
    dig = _validate_hex64("commitment_sha256", commitment_sha256)
    ref = _normalize_tx_ref(tx_ref)
    expected_data = commitment_data_payload(dig)
    try:
        conf_need = max(1, int(confirmations_required))
    except (TypeError, ValueError):
        conf_need = 3
    fin = _finality_snapshot(finality_view)

    tip_height: int | None = None
    try:
        if bc is not None and hasattr(bc, "get_height"):
            tip_height = int(bc.get_height())
    except Exception:
        tip_height = None

    store = db if db is not None else getattr(bc, "db", None) if bc is not None else None
    receipt = None
    tx_row = None
    if store is not None and hasattr(store, "get_tx_receipt"):
        try:
            receipt = store.get_tx_receipt(ref)
        except Exception:
            receipt = None
    if bc is not None and hasattr(bc, "get_transaction"):
        try:
            tx_row = bc.get_transaction(ref)
        except Exception:
            tx_row = None

    included_height = _tx_block_height(receipt)
    if included_height is None:
        included_height = _tx_block_height(tx_row)
    block_hash = _tx_block_hash(receipt) or _tx_block_hash(tx_row)

    # Mempool-only markers from HTTP fallback shape
    if isinstance(tx_row, dict) and tx_row.get("mempool") is True:
        tx_row_included = False
    else:
        tx_row_included = included_height is not None and int(included_height) > 0

    if tx_row_included or (receipt is not None and included_height is not None and int(included_height) > 0):
        data = _tx_data(tx_row) or _tx_data(receipt)
        if data and data != expected_data and not data.endswith(dig):
            # Strict: must match ProofPack commitment carrier when data present
            if COMMIT_DATA_PREFIX in str(data) or len(str(data)) >= 10:
                if str(data) != expected_data:
                    return {
                        "ok": False,
                        "status": "unavailable",
                        "tx_ref": ref,
                        "reason": "tx_data_mismatch",
                        "finality": "not_claimed",
                        "finality_detail": fin["detail"],
                        "quorum_live": fin["quorum_live"],
                        "note": (
                            "On-disk tx/receipt exists but data does not match "
                            "proofpack.commitment.v1:<sha256>. Not inclusion for this commitment."
                        ),
                    }
        conf = None
        if tip_height is not None and included_height is not None:
            conf = max(1, int(tip_height) - int(included_height) + 1)
        height_i = int(included_height) if included_height is not None else None

        # finalized: only live quorum + height under finalized floor
        if (
            fin["quorum_live"]
            and height_i is not None
            and height_i <= int(fin["finalized_height"])
        ):
            return {
                "ok": True,
                "status": "finalized",
                "tx_ref": ref,
                "included_height": height_i,
                "block_hash": block_hash,
                "confirmations": conf,
                "confirmations_required": conf_need,
                "tip_height": tip_height,
                "finality": "quorum_live",
                "finality_detail": fin["detail"],
                "quorum_live": True,
                "finalized_height": int(fin["finalized_height"]),
                "justified_height": int(fin["justified_height"]),
                "note": (
                    "Tx height <= L1 finalized_height with quorum_live. "
                    "finalized != authorship != PASS != soak."
                ),
            }

        # confirmed_depth: N confirmations under tip — still not finality
        if conf is not None and conf >= conf_need:
            return {
                "ok": True,
                "status": "confirmed_depth",
                "tx_ref": ref,
                "included_height": height_i,
                "block_hash": block_hash,
                "confirmations": conf,
                "confirmations_required": conf_need,
                "tip_height": tip_height,
                "finality": "not_claimed",
                "finality_detail": fin["detail"],
                "quorum_live": bool(fin["quorum_live"]),
                "finalized_height": int(fin["finalized_height"]),
                "note": (
                    f"Tx has confirmations>={conf_need} under local tip. "
                    "confirmed_depth != finality != authorship != PASS. "
                    f"finality_detail={fin['detail']}."
                ),
            }

        return {
            "ok": True,
            "status": "included",
            "tx_ref": ref,
            "included_height": height_i,
            "block_hash": block_hash,
            "confirmations": conf,
            "confirmations_required": conf_need,
            "tip_height": tip_height,
            "finality": "not_claimed",
            "finality_detail": fin["detail"],
            "quorum_live": bool(fin["quorum_live"]),
            "finalized_height": int(fin["finalized_height"]),
            "note": (
                "Tx observed in local block/receipt. "
                "included != confirmed_depth != finality != authorship != PASS."
            ),
        }

    in_mempool = False
    if mp is not None and hasattr(mp, "has_transaction"):
        try:
            in_mempool = bool(mp.has_transaction(ref))
        except Exception:
            in_mempool = False
    if isinstance(tx_row, dict) and (tx_row.get("mempool") or tx_row.get("status") == "pending"):
        in_mempool = True

    if in_mempool:
        return {
            "ok": True,
            "status": "mempool_pending",
            "tx_ref": ref,
            "tip_height": tip_height,
            "finality": "not_claimed",
            "finality_detail": fin["detail"],
            "quorum_live": bool(fin["quorum_live"]),
            "note": "Still in local mempool — not block inclusion, not finality.",
        }

    return {
        "ok": False,
        "status": "unavailable",
        "tx_ref": ref,
        "reason": "no_receipt_or_mempool",
        "tip_height": tip_height,
        "finality": "not_claimed",
        "finality_detail": fin["detail"],
        "quorum_live": bool(fin["quorum_live"]),
        "note": (
            "No local receipt/block row and not in mempool "
            "(dropped, never mined, or wrong node view)."
        ),
    }
