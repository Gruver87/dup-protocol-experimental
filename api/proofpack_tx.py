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
