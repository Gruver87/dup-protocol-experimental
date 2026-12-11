"""ProofPack commitment intake — observation journal, not consensus."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pytest

from api.proofpack_intake import (
    ProofPackIntakeError,
    accept_commitment,
    lookup_commitment,
    validate_request,
    verify_journal,
)


@dataclass
class _Cfg:
    db_path: str


class _FakeTip:
    hash = "a" * 64


class _FakeBC:
    def get_height(self) -> int:
        return 42

    def get_last_block(self):
        return _FakeTip()


def test_validate_request_ok():
    req = validate_request(
        {
            "schema": "proofpack.dup_commit_request.v1",
            "commitment_sha256": "b" * 64,
            "manifest_sha256": "c" * 64,
            "content_sha256": "d" * 64,
        }
    )
    assert req["commitment_sha256"] == "b" * 64


def test_validate_request_refuse_bad_hex():
    with pytest.raises(ProofPackIntakeError):
        validate_request({"commitment_sha256": "zz"})


def test_accept_and_lookup(tmp_path: Path):
    cfg = _Cfg(db_path=str(tmp_path / "chain.db"))
    body = {
        "schema": "proofpack.dup_commit_request.v1",
        "commitment_sha256": "11" * 32,
        "manifest_sha256": "22" * 32,
        "content_sha256": "33" * 32,
    }
    receipt = accept_commitment(body, cfg=cfg, blockchain=_FakeBC())
    assert receipt["ok"] is True
    assert receipt["accepted"] is True
    assert receipt["height"] == 42
    assert receipt["tip_hash"] == "a" * 64
    assert receipt["receipt"]
    assert receipt["tx_ref"] is None

    found = lookup_commitment("11" * 32, cfg=cfg)
    assert found["found"] is True
    assert found["latest"]["tip_height"] == 42

    chain = verify_journal(cfg=cfg)
    assert chain["ok"] is True
    assert chain["events"] == 1
