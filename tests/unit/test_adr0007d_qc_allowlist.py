"""ADR 0007-D: ceremony manifest allowlist for QC stake when finality_quorum_live."""

from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock

from consensus.registry_adapter import AdapterValidatorRegistry


def test_manifest_allowlist_deactivates_orphans(tmp_path: Path):
    manifest = {
        "validators": [
            {"address": "0xaaa0000000000000000000000000000000000001", "stake": 5000},
            {"address": "0xbbb0000000000000000000000000000000000002", "stake": 3000},
        ]
    }
    path = tmp_path / "validators.manifest.json"
    path.write_text(json.dumps(manifest), encoding="utf-8")

    reg = MagicMock()
    reg.get_all_validators.return_value = [
        {
            "address": "0xaaa0000000000000000000000000000000000001",
            "stake": 5000,
            "active": True,
            "slashed": False,
        },
        {
            "address": "0xbbb0000000000000000000000000000000000002",
            "stake": 3000,
            "active": True,
            "slashed": False,
        },
        {
            "address": "0xorphan000000000000000000000000000000003",
            "stake": 9000,
            "active": True,
            "slashed": False,
        },
    ]
    adapter = SimpleNamespace(
        config=SimpleNamespace(
            finality_quorum_live=True,
            validators_manifest_path=str(path),
        ),
        validator_registry=reg,
        engine=SimpleNamespace(validators={}),
    )
    port = AdapterValidatorRegistry(adapter)
    active = port.list_active()
    assert len(active) == 2
    assert all("orphan" not in v.validator_id.lower() for v in active)
    # Orphan still listed but inactive (KeepVolumes inflation filtered for QC)
    snap = port.snapshot()
    orphans = [v for v in snap.validators if "orphan" in v.validator_id.lower()]
    assert orphans and orphans[0].active is False
    assert port.total_active_stake() > 0


def test_allowlist_off_when_disarmed(tmp_path: Path):
    path = tmp_path / "validators.manifest.json"
    path.write_text(
        json.dumps(
            {
                "validators": [
                    {"address": "0xaaa0000000000000000000000000000000000001", "stake": 1}
                ]
            }
        ),
        encoding="utf-8",
    )
    reg = MagicMock()
    reg.get_all_validators.return_value = [
        {
            "address": "0xaaa0000000000000000000000000000000000001",
            "stake": 1,
            "active": True,
            "slashed": False,
        },
        {
            "address": "0xorphan000000000000000000000000000000003",
            "stake": 99,
            "active": True,
            "slashed": False,
        },
    ]
    adapter = SimpleNamespace(
        config=SimpleNamespace(
            finality_quorum_live=False,
            validators_manifest_path=str(path),
        ),
        validator_registry=reg,
        engine=SimpleNamespace(validators={}),
    )
    port = AdapterValidatorRegistry(adapter)
    assert len(port.list_active()) == 2
