"""ProofPack mempool enqueue — opt-in, fail-closed, not finality."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock

import pytest

from api.proofpack_intake import ProofPackIntakeError, accept_commitment
from api.proofpack_tx import (
    COMMIT_DATA_PREFIX,
    commitment_data_payload,
    enqueue_commitment_tx,
    is_proofpack_commitment_data,
)


@dataclass
class _Cfg:
    db_path: str
    feature_proofpack_tx: bool = False
    proofpack_tx_gas: int = 0
    proofpack_tx_sink: str = ""
    chain_id: int = 778888


class _FakeTip:
    hash = "a" * 64


class _FakeBC:
    def __init__(self) -> None:
        self.db = MagicMock()
        self.db.get_nonce.return_value = 3

    def get_height(self) -> int:
        return 42

    def get_last_block(self):
        return _FakeTip()


class _FakeWallet:
    address = "0x" + "11" * 20

    def sign_transaction(self, to, value, nonce, chain_id=1, data="", gas_limit=None, *, amount_satoshi=None):
        assert gas_limit and int(gas_limit) > 0
        assert int(amount_satoshi or 0) == 0
        assert str(data).startswith(COMMIT_DATA_PREFIX)
        return {
            "from": self.address,
            "to": to,
            "value": 0,
            "amount_satoshi": 0,
            "nonce": nonce,
            "gas_limit": int(gas_limit),
            "gas": int(gas_limit),
            "data": data,
            "signature": "sig",
            "public_key": "pk",
            "hash": "ee" * 32,
        }


def test_commitment_data_payload_and_detect():
    dig = "ab" * 32
    payload = commitment_data_payload(dig)
    assert payload == f"{COMMIT_DATA_PREFIX}{dig}"
    assert is_proofpack_commitment_data(payload) is True
    assert is_proofpack_commitment_data("0x" + dig) is False
    assert is_proofpack_commitment_data(COMMIT_DATA_PREFIX + "zz") is False


def test_enqueue_refuses_when_feature_off():
    with pytest.raises(ProofPackIntakeError, match="feature_proofpack_tx disabled"):
        enqueue_commitment_tx(
            "ab" * 32,
            bc=_FakeBC(),
            mp=MagicMock(),
            cfg=_Cfg(db_path="x", feature_proofpack_tx=False),
            wallet=_FakeWallet(),
            submit_fn=lambda *a, **k: "dead",
        )


def test_enqueue_refuses_without_gas():
    with pytest.raises(ProofPackIntakeError, match="proofpack_tx_gas"):
        enqueue_commitment_tx(
            "ab" * 32,
            bc=_FakeBC(),
            mp=MagicMock(),
            cfg=_Cfg(db_path="x", feature_proofpack_tx=True, proofpack_tx_gas=0),
            wallet=_FakeWallet(),
            submit_fn=lambda *a, **k: "dead",
        )


def test_enqueue_success_mempool_pending():
    submitted: list[dict] = []

    def _submit(body, bc, mp, cfg):
        submitted.append(body)
        return "ff" * 32

    meta = enqueue_commitment_tx(
        "cd" * 32,
        bc=_FakeBC(),
        mp=MagicMock(get_sorted_transactions=lambda: []),
        cfg=_Cfg(
            db_path="x",
            feature_proofpack_tx=True,
            proofpack_tx_gas=50000,
        ),
        wallet=_FakeWallet(),
        submit_fn=_submit,
    )
    assert meta["tx_ref"] == "ff" * 32
    assert meta["tx_ref_status"] == "mempool_pending"
    assert meta["nonce"] == 3
    assert submitted[0]["amount_satoshi"] == 0
    assert "finality" not in meta["note"].lower() or "!= finality" in meta["note"]


def test_accept_journals_tx_meta(tmp_path: Path):
    cfg = _Cfg(db_path=str(tmp_path / "chain.db"))
    body = {
        "schema": "proofpack.dup_commit_request.v1",
        "commitment_sha256": "11" * 32,
    }
    receipt = accept_commitment(
        body,
        cfg=cfg,
        blockchain=_FakeBC(),
        tx_meta={
            "tx_ref": "aa" * 32,
            "tx_ref_status": "mempool_pending",
            "enqueue_status": "submitted",
            "from_addr": "0x" + "11" * 20,
            "gas": 50000,
        },
    )
    assert receipt["tx_ref"] == "aa" * 32
    assert receipt["tx_ref_status"] == "mempool_pending"
    assert "mempool_pending" in receipt["note"]


def test_resolve_included():
    from api.proofpack_tx import commitment_data_payload, resolve_commitment_tx

    dig = "cd" * 32
    ref = "ee" * 32
    bc = MagicMock()
    bc.get_height.return_value = 91
    bc.get_transaction.return_value = {
        "data": commitment_data_payload(dig),
        "block_height": 90,
        "block_hash": "bb" * 32,
    }
    db = MagicMock()
    db.get_tx_receipt.return_value = {
        "block_height": 90,
        "block_hash": "bb" * 32,
        "status": "success",
    }
    out = resolve_commitment_tx(
        ref,
        commitment_sha256=dig,
        bc=bc,
        mp=MagicMock(),
        db=db,
        confirmations_required=3,
    )
    assert out["status"] == "included"
    assert out["included_height"] == 90
    assert out["confirmations"] == 2
    assert out["finality"] == "not_claimed"


def test_resolve_confirmed_depth():
    from api.proofpack_tx import commitment_data_payload, resolve_commitment_tx

    dig = "cd" * 32
    ref = "ee" * 32
    bc = MagicMock()
    bc.get_height.return_value = 100
    bc.get_transaction.return_value = {
        "data": commitment_data_payload(dig),
        "block_height": 90,
        "block_hash": "bb" * 32,
    }
    db = MagicMock()
    db.get_tx_receipt.return_value = {
        "block_height": 90,
        "block_hash": "bb" * 32,
        "status": "success",
    }
    out = resolve_commitment_tx(
        ref,
        commitment_sha256=dig,
        bc=bc,
        mp=MagicMock(),
        db=db,
        confirmations_required=3,
    )
    assert out["status"] == "confirmed_depth"
    assert out["confirmations"] == 11
    assert out["finality"] == "not_claimed"
    assert out["quorum_live"] is False


def test_resolve_finalized_requires_quorum_live():
    from api.proofpack_tx import commitment_data_payload, resolve_commitment_tx

    dig = "cd" * 32
    ref = "ee" * 32
    bc = MagicMock()
    bc.get_height.return_value = 100
    bc.get_transaction.return_value = {
        "data": commitment_data_payload(dig),
        "block_height": 90,
        "block_hash": "bb" * 32,
    }
    db = MagicMock()
    db.get_tx_receipt.return_value = {
        "block_height": 90,
        "block_hash": "bb" * 32,
        "status": "success",
    }
    # Without quorum_live: even if height under floor → confirmed_depth, not finalized
    out = resolve_commitment_tx(
        ref,
        commitment_sha256=dig,
        bc=bc,
        mp=MagicMock(),
        db=db,
        confirmations_required=3,
        finality_view={
            "quorum_live": False,
            "finalized_height": 95,
            "detail": "local_path_only",
        },
    )
    assert out["status"] == "confirmed_depth"
    assert out["finality"] == "not_claimed"

    out2 = resolve_commitment_tx(
        ref,
        commitment_sha256=dig,
        bc=bc,
        mp=MagicMock(),
        db=db,
        confirmations_required=3,
        finality_view={
            "quorum_live": True,
            "finalized_height": 95,
            "justified_height": 95,
            "detail": "quorum_certificate_reached",
        },
    )
    assert out2["status"] == "finalized"
    assert out2["finality"] == "quorum_live"
    assert out2["quorum_live"] is True


def test_resolve_mempool_pending():
    from api.proofpack_tx import resolve_commitment_tx

    dig = "cd" * 32
    ref = "ee" * 32
    bc = MagicMock()
    bc.get_height.return_value = 50
    bc.get_transaction.return_value = None
    db = MagicMock()
    db.get_tx_receipt.return_value = None
    mp = MagicMock()
    mp.has_transaction.return_value = True
    out = resolve_commitment_tx(ref, commitment_sha256=dig, bc=bc, mp=mp, db=db)
    assert out["status"] == "mempool_pending"
    assert out["finality"] == "not_claimed"


def test_resolve_unavailable_and_mismatch():
    from api.proofpack_tx import commitment_data_payload, resolve_commitment_tx

    dig = "cd" * 32
    ref = "ee" * 32
    bc = MagicMock()
    bc.get_height.return_value = 10
    bc.get_transaction.return_value = None
    db = MagicMock()
    db.get_tx_receipt.return_value = None
    mp = MagicMock()
    mp.has_transaction.return_value = False
    out = resolve_commitment_tx(ref, commitment_sha256=dig, bc=bc, mp=mp, db=db)
    assert out["status"] == "unavailable"

    bc.get_transaction.return_value = {
        "data": commitment_data_payload("ff" * 32),
        "block_height": 5,
        "block_hash": "aa" * 32,
    }
    db.get_tx_receipt.return_value = {"block_height": 5, "block_hash": "aa" * 32}
    bad = resolve_commitment_tx(ref, commitment_sha256=dig, bc=bc, mp=mp, db=db)
    assert bad["status"] == "unavailable"
    assert bad["reason"] == "tx_data_mismatch"
