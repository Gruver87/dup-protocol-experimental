#!/usr/bin/env python3
"""ADR 0007-D: follower nodes must load wallet.json for ValidatorKeys / prevote QC."""

from __future__ import annotations

from pathlib import Path


def test_follower_branch_loads_wallet_not_ignore():
    """Regression: ignored private_key → Wallet.create_new() → unknown_validator_vote."""
    src = Path(__file__).resolve().parents[2] / "main.py"
    text = src.read_text(encoding="utf-8")
    assert "Follower attestation wallet loaded" in text
    assert "private_key ignored" not in text or "ADR 0007-D" in text
    # Must import_wallet on follower path (not only print-and-skip).
    idx = text.index("and _follower_node:")
    chunk = text[idx : idx + 900]
    assert "Wallet.import_wallet" in chunk
    assert "Follower attestation wallet loaded" in chunk
    # Comment may mention create_new as the bug; executable path must import.
    assert chunk.index("Wallet.import_wallet") < chunk.index(
        "Follower attestation wallet loaded"
    )
