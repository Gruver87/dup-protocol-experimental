# ADR 0007-D — Experimental mesh prevote-QC finality (interim)

- **Status:** Accepted (Experimental mesh only)
- **Date:** 2026-12-11
- **Parent:** [ADR 0007](0007-consensus-boundary.md)

## Context

ADR 0007 A–C ships RoundStateMachine + ports but keeps `finality_quorum_live`
**False**: domain SM ≠ live mesh BFT, and Precommit is not a distinct signed
wire type (attestations canonically sign `{validator,target_hash,target_height,slot}`).

ProofPack Stage 1 already consumes `FinalityView`: `finalized` only when
`quorum_live` and `included_height <= finalized_height`. Without an armed live
path, packs stop at `confirmed_depth`.

## Decision

On **Experimental** prod-profile 3-node mesh:

1. Add Config field `finality_quorum_live` (default **False**; mesh JSON may arm).
2. Mesh gossip remains attestation → `ConsensusAdapter.attest()` → **PREVOTE**.
3. When **armed** and prevote `QuorumCertificate.reached` for the round tip hash,
   the adapter advances RoundStateMachine finalized floor for that hash
   (`finalize_from_prevote_qc`) and `finality_status().quorum_live` may be **True**.
4. `/status` reports adapter `FinalityView.quorum_live` (not invented from local
   attestation counts alone).

This is an **interim** policy: prevote ≥⅔ stake QC is the live certificate that
arms ProofPack `finalized`. Distinct signed **Precommit** wire (vote_type in
canonical attestation + native verify) remains a follow-up.

## Honesty limits

- Not Tendermint wire; not economic slash gossip.
- Not pin `v1.3.1339` / industrial freeze claim.
- Not 48h soak / PASS by itself — needs separate evidence pack if claimed.
- Disarm (`finality_quorum_live=false`) ⇒ `quorum_live` stays False (fail-closed).

## Consequences

### Positive

- ProofPack can observe honest `finalized` on Experimental mesh when QC forms.
- Keeps ADR 0007 ports/SM; no forged peer Precommits.

### Negative

- Finalize floor advances on **prevote** QC while armed — weaker than two-phase
  Precommit QC; documented as interim.

## Definition of Done

- Config field + mesh JSON arm on Experimental 3-node
- Unit: armed + prevote QC ⇒ `quorum_live` and finalized height advances
- Unit: disarmed ⇒ never `quorum_live`
- Live mesh: ProofPack e2e can reach `status=finalized` with `finality=quorum_live`
- EVIDENCE_MATRIX / CHANGELOG note interim prevote-QC policy

## Live evidence (2026-12-11)

- `/status` on :18180–:18182: `finality_quorum_live=true`, `finality_detail=quorum_certificate_reached`
- `e2e_dup_commit_mesh.ps1 -Enqueue -RequireFinalized` → `status=finalized` `finality=quorum_live`
- `probe_prod_mesh.ps1 -Quick` → `RESULT: OK`
- **Not** 48h soak / **not** PASS claim
