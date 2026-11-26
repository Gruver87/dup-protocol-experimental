<p align="center">
  <a href="https://github.com/Gruver87">
    <img src="https://raw.githubusercontent.com/Gruver87/Gruver87/main/assets/card-dup-protocol-experimental.png" alt="dup-protocol-experimental — Next-Epoch Consensus & EVM Frontier" width="880" />
  </a>
</p>

# DUP Protocol — Experimental (DUP Labs)

![DUP Protocol Experimental — DUP Labs R&D sandbox](docs/assets/repo-banner.svg)

**Brand:** [DUP Labs](docs/BRAND.md) · product **DUP Protocol** · author Uladzimir Dabranski (D.U.P.).  
**R&D only.** rust-libp2p · Long-Range · EVM depth. **Not** the audit-freeze tree.  
Former name: Absolute Blockchain Experimental (same codebase). GitHub: [`dup-protocol-experimental`](https://github.com/Gruver87/dup-protocol-experimental).

Canonical docs language is **English**. If GitHub shows a translation, open **View original**.

[![Release](https://img.shields.io/github/v/release/Gruver87/dup-protocol-experimental?label=release)](https://github.com/Gruver87/dup-protocol-experimental/releases/tag/rd-1.0.0)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Experimental R&D](https://github.com/Gruver87/dup-protocol-experimental/actions/workflows/experimental-rd.yml/badge.svg?branch=main)](https://github.com/Gruver87/dup-protocol-experimental/actions/workflows/experimental-rd.yml)
[![Tests CI](https://github.com/Gruver87/dup-protocol-experimental/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/Gruver87/dup-protocol-experimental/actions/workflows/test.yml)
[![Security checks](https://github.com/Gruver87/dup-protocol-experimental/actions/workflows/security-audit.yml/badge.svg?branch=main)](https://github.com/Gruver87/dup-protocol-experimental/actions/workflows/security-audit.yml)
[![Community health](https://img.shields.io/badge/community%20health-100%25-brightgreen)](https://github.com/Gruver87/dup-protocol-experimental#docs-map)

> **Industrial pin lives next door:** [`dup-protocol`](https://github.com/Gruver87/dup-protocol) (**DUP Protocol** industrial pin) · tag [`v1.3.1339-tip-v2-industrial`](https://github.com/Gruver87/dup-protocol/releases/tag/v1.3.1339-tip-v2-industrial)  
> **This repo:** Profile F labs. Do not port these kernels onto the industrial pin.

**Showcase front door:** [SHOWCASE](docs/SHOWCASE.md) · **Skimmer (60s):** [AT_A_GLANCE](docs/AT_A_GLANCE.md) · **Funds / ПВТ (15 min):** [DILIGENCE_BRIEF](docs/DILIGENCE_BRIEF.md) · **Fund card:** [FUND_READINESS](docs/FUND_READINESS.md) · **FAQ:** [FAQ](docs/FAQ.md) · **One-pager:** [ONE_PAGER](docs/ONE_PAGER.md) / [RU](docs/ONE_PAGER_RU.md) · **Brand:** [BRAND](docs/BRAND.md) · **Evidence:** [EVIDENCE_MATRIX](docs/EVIDENCE_MATRIX.md)  
**Project vision (industrial pin, honest scope):** [VISION](https://github.com/Gruver87/dup-protocol/blob/master/docs/VISION.md)

---

## Who this is for

| Audience | Start here |
|----------|------------|
| **Architects / principals** | [AT_A_GLANCE](docs/AT_A_GLANCE.md) → [ARCHITECTURE](docs/ARCHITECTURE.md) → ADR [0017](docs/adr/0017-long-range-research.md) / [0019](docs/adr/0019-rust-libp2p-industrial.md) / [0020](docs/adr/0020-libp2p-industrial-mesh.md) |
| **Grant officers / diligence / ПВТ** | [SHOWCASE](docs/SHOWCASE.md) → [DILIGENCE_BRIEF](docs/DILIGENCE_BRIEF.md) · [FUND_READINESS](docs/FUND_READINESS.md) · [FAQ](docs/FAQ.md) · [ONE_PAGER_RU](docs/ONE_PAGER_RU.md) · pin [VISION](https://github.com/Gruver87/dup-protocol/blob/master/docs/VISION.md) · [EVIDENCE_MATRIX](docs/EVIDENCE_MATRIX.md) (Phases 1–5 STRICT packs; Phase 6 org) |
| **Operators** | [Start in 60 seconds](#start-in-60-seconds) · `python scripts/verify_experimental_rd.py` · optional `python scripts/verify_parallel_rd_batch.py` · thin SDK [`sdk/README.md`](sdk/README.md) |
| **Auditors (this tree)** | R&D sandbox · Phase 6 **prep** [`phase6prep1`](docs/evidence/runs/phase6prep1/) / [FIRM_KICKOFF_CHECKLIST](docs/FIRM_KICKOFF_CHECKLIST.md) — firm PDF lives with the [industrial pin](https://github.com/Gruver87/dup-protocol/blob/master/docs/AUDIT_ENGAGEMENT_BRIEF.md) |

Sandbox rules: [EXPERIMENTAL_SANDBOX.md](EXPERIMENTAL_SANDBOX.md) · Profile F: [EXPERIMENTAL_RD_PROFILE](docs/sprouts/EXPERIMENTAL_RD_PROFILE.md)

---

## Start in 60 seconds

```bash
git clone https://github.com/Gruver87/dup-protocol-experimental.git
cd dup-protocol-experimental
pip install -r requirements.txt && cp .env.example .env
```

| OS | Native | R&D self-check | ADR 0019 hard (libp2p) |
|----|--------|----------------|------------------------|
| **Windows** | `.\scripts\build_native.ps1` | `python scripts/verify_experimental_rd.py` | `.\scripts\verify_adr0019_libp2p_hard.ps1 -Rebuild` |
| **Linux / macOS** | `make build` | same Python | `python scripts/verify_adr0019_libp2p_hard.py --rebuild` |

Explorer (solo): http://localhost:8080

---

## Proven vs not

| Claim | Status | Proof |
|-------|--------|-------|
| ADR 0019 rust-libp2p slices **A–DB** (phase 105) | **Lab PASS** | hard gate **117** steps with `--rebuild` |
| Circuit never occupies crate ExternalAddresses | **Lab PASS** | Slices CW–CX |
| AutoNAT/UPnP confirm gated to advertised cap | **Lab PASS** | Slice CY |
| Identify observed confirm charges canonical key | **Lab PASS** | Slice CZ |
| Add/remove/expire match canonical charge key | **Lab PASS** | Slice DA |
| Persist JSON load collapses `/p2p/<peer>` suffix | **Lab PASS** | Slice DB |
| Experimental mesh transport | **ADR 0020 libp2p** | `feature_libp2p=true` on Experimental prod mesh JSON; Hybrid pin stays TCP+TLS |
| Prod libp2p 48h soak (B1) | **PASS** | 2026-09-01→03 [`3c801b87`](docs/evidence/runs/3c801b87/) · host `00b1bf86` · `hard_fails=0` · `mesh_warn=0` · prior FAIL ×2 (`35104db0`, `87f51b3e`) |
| 48h soak on this tree (TCP+TLS) | **PASS** | 2026-08-20→22 [`0a7932c4`](docs/evidence/runs/0a7932c4/) · host `a8756d14` — not libp2p; not Hybrid `375d14f` |
| ADR 0017 Long-Range lab mesh 2h | **PASS** | [`lr2hmesh`](docs/evidence/runs/lr2hmesh/) · Ed25519 committee · tip growth · solo prior [`lr2h9f3a`](docs/evidence/runs/lr2h9f3a/) |
| Long-Range lab 48h (B2) | **PASS** | 2026-09-09→11 [`lr48pass1`](docs/evidence/runs/lr48pass1/) · git `18c85dbb` · `hard_fails=0` · `mesh_warn=0` · prior FAIL [`lr48fail1`](docs/evidence/runs/lr48fail1/) · intensify [`lr2hintensify`](docs/evidence/runs/lr2hintensify/) |
| Long-Range lab STRICT 48h | **PASS** | 2026-09-26→28 [`lrstrict1`](docs/evidence/runs/lrstrict1/) · host `edbfbcd9` · `strict=true` · `hard_fails=0` · `mesh_warn=0` · tip ~18646→~30096 · autonomous WS roll-forward |
| Long-Range prod arm / BLS | **Not claimed** | `feature_long_range=false` on prod `778888` (+ staging hard-off) |
| Libp2p STRICT 48h | **PASS** | [`lp2pstrict1`](docs/evidence/runs/lp2pstrict1/) · host `c458ff57` · IntervalSec=60 · `hard_fails=0` · `mesh_warn=0` · warn_lines=0 |
| Phase 3 post-EVM-prep mesh 48h | **PASS** | 2026-09-11→13 [`evm48pass1`](docs/evidence/runs/evm48pass1/) · host `8b0657cc` · tip ~10125→~19197 · `hard_fails=0` · `mesh_warn=0` · **not** EVM-only 48h |
| EVM STRICT 48h | **PASS** | 2026-09-28→30 [`evmstrict1`](docs/evidence/runs/evmstrict1/) · host `0c369045` · IntervalSec=60 · `hard_fails=0` · `mesh_warn=0` · tip ~85200→~96089 · **not** EVM-only / not geth |
| Mempool + validation STRICT 48h | **PASS** | [`mempool48pass1`](docs/evidence/runs/mempool48pass1/) · host `42b56ee` · `hard_fails=0` · `mesh_warn=0` · sidecar refuse_fail=0 · ADR 0021 · **not** mainnet |
| Local 5h STRICT (harsh, not pipeline) | **FAIL** | Operator `logs/soak_report_5h_strict.json` · `hard_fails=177` (honest; do not relabel) · **out of 48h pipeline** · see [AUDIT_FULL_SCAN_2026-10-03](docs/AUDIT_FULL_SCAN_2026-10-03.md) |
| Wire fee/amount satoshi cutover | **Landed** | `verify_adr0021_wire_satoshi.ps1` · dual-write + mismatch refuse |
| Float-only wire refuse (MED) | **Landed** | `p2p_mempool_require_wire_satoshi=true` · lab escape hatch |
| Hot persist PersistError + native f64 refuse | **Landed** | `verify_persist_fail_closed.ps1` · `verify_native_f64_hygiene.ps1` |
| Industrial HIGH honesty + host verify restore | **Landed** | `verify_industrial_high_honesty.ps1` · waves+pytest 2734 · mesh probe tip ~44442 |
| Industrial polish tip 48h (ADR 0021 wire on mesh) | **PASS** | 2026-09-21→23 [`ind48pass1`](docs/evidence/runs/ind48pass1/) · tip ~46099→~56972 · `hard_fails=0` · git `719deb4` |
| Fund / diligence card | **Landed** | [DILIGENCE_BRIEF](docs/DILIGENCE_BRIEF.md) · [FUND_READINESS](docs/FUND_READINESS.md) |
| Phase 6 firm kickoff **prep** | **PREP** (not firm PASS) | [`phase6prep1`](docs/evidence/runs/phase6prep1/) · [FIRM_KICKOFF_CHECKLIST](docs/FIRM_KICKOFF_CHECKLIST.md) · `.\scripts\verify_audit_engagement_prep.ps1` |
| Thin operator SDK v0 (`dup_sdk`) | **Landed** (lab) | [`sdk/README.md`](sdk/README.md) · package `sdk/dup_sdk` **v0.1.2** · `python scripts/dup_sdk_lab.py` · TLS on · satoshi-honest · JWT/API key via env. **Not** pin SDK / **not** custody |
| AI / MEV sprouts harden | **Lab closed** (mid-soak disk 2026-10-03) | [AI_LAB_PROFILE](docs/sprouts/AI_LAB_PROFILE.md) · `python scripts/ai_lab.py`. HTTP gated · forge unhooked · prod `feature_ai_*` / `feature_mev` **false**. **Not** consensus / **not** soak PASS |
| NFT marketplace satoshi lab | **Lab closed** (mid-soak disk 2026-10-03) | [NFT_LAB_PROFILE](docs/sprouts/NFT_LAB_PROFILE.md) · `python scripts/nft_lab.py` · soft escrow + `_nft_sprout_enabled`. Prod `feature_nft=false`. **Not** ERC-721 / **not** soak PASS |
| Critical-path audit scan (2026-10-01) | **Landed** (code+gate) | [AUDIT_FULL_SCAN_2026-10-01](docs/AUDIT_FULL_SCAN_2026-10-01.md) · `python scripts/audit_critical_paths.py`. **Not** soak / **not** mesh L1 claim |
| EVM labs + post-prep mesh | **Lab + packaged 48h** | waves + `evm_pre_48h_harness.py` · packs [`evm48pass1`](docs/evidence/runs/evm48pass1/) · [`evmstrict1`](docs/evidence/runs/evmstrict1/) · prod `feature_*` sprouts **off** |
| Oracle / shard labs | **Lab only** | sprout flags **off** on prod JSON · **no** dedicated 48h pack (not claimed as soak) |
| Hybrid 48h soak / firm audit / public mainnet | **No — other repo** | [Industrial pin](https://github.com/Gruver87/dup-protocol) |

**Jump:** [Pipeline](#rd-pipeline-honest-chain) · [Tracks](#what-is-active-here) · [Verify](#clone--verify) · [Docs](#docs-map) · [Contribute](CONTRIBUTING.md)

---

## R&D pipeline (honest chain)

What is closed vs open on **this** tree. Columns = execution order ([EXECUTION_ORDER](docs/EXECUTION_ORDER.md)).

| Phase | Track | Status | Evidence |
|:-----:|-------|--------|----------|
| **1** | libp2p industrial mesh 48h (ADR 0020) | **DONE** | [`3c801b87`](docs/evidence/runs/3c801b87/) |
| **2a** | Long-Range lab solo 2h | **DONE** | [`lr2h9f3a`](docs/evidence/runs/lr2h9f3a/) |
| **2b** | Long-Range lab 3-node mesh 2h + Ed25519 committee | **DONE** | [`lr2hmesh`](docs/evidence/runs/lr2hmesh/) |
| **2c** | Long-Range lab 48h | **DONE** (B2 closed) | [`lr48pass1`](docs/evidence/runs/lr48pass1/) · prior FAIL [`lr48fail1`](docs/evidence/runs/lr48fail1/) · intensify [`lr2hintensify`](docs/evidence/runs/lr2hintensify/) |
| **2d** | Long-Range lab STRICT 48h | **DONE** | [`lrstrict1`](docs/evidence/runs/lrstrict1/) · [STRICT_SOAK_PARITY](docs/sprouts/STRICT_SOAK_PARITY.md) |
| **3** | EVM mesh regression + post-prep 48h | **DONE** | [`evm48pass1`](docs/evidence/runs/evm48pass1/) · STRICT [`evmstrict1`](docs/evidence/runs/evmstrict1/) · preflight `evm_pre_48h_harness.py` |
| **4** | Mempool / validation → Rust | **DONE** (phases 0–3 + mesh bake + global audit + STRICT 48h) | [`adr0021gaudit1`](docs/evidence/runs/adr0021gaudit1/) · [`mempool48pass1`](docs/evidence/runs/mempool48pass1/) · [ADR 0021](docs/adr/0021-mempool-validation-rust-phases.md) |
| **5** | Industrial polish (wire satoshi · persist · native f64 · HIGH · MED · verify restore · tip 48h) | **DONE** | [INDUSTRIAL_MAX_SCAN](docs/INDUSTRIAL_MAX_SCAN_2026-09-20.md) · [`ind48pass1`](docs/evidence/runs/ind48pass1/) · [DILIGENCE_BRIEF](docs/DILIGENCE_BRIEF.md) · [FUND_READINESS](docs/FUND_READINESS.md) |
| **6** | External audit / ceremony live | **Org / PREP** | [MAINNET_GAP_ANALYSIS](docs/MAINNET_GAP_ANALYSIS.md) · prep [`phase6prep1`](docs/evidence/runs/phase6prep1/) · [FIRM_KICKOFF_CHECKLIST](docs/FIRM_KICKOFF_CHECKLIST.md) (**not** firm PASS) |
| **6+** | Oracles / shard / council / NFT / AI (lab) | **Lab parallel** (AI+NFT mid-soak honesty **closed** 2026-10-03) | flags **off** on prod JSON · SDK [`sdk/`](sdk/) · [AI_LAB_PROFILE](docs/sprouts/AI_LAB_PROFILE.md) · [NFT_LAB_PROFILE](docs/sprouts/NFT_LAB_PROFILE.md) |
| — | Hybrid audit pin / public mainnet | **Other repo** | never claimed here |

```mermaid
flowchart LR
  P1["Phase1 libp2p 48h\nPASS 3c801b87"]
  P2a["Phase2a LR solo 2h\nPASS lr2h9f3a"]
  P2b["Phase2b LR mesh 2h\nPASS lr2hmesh"]
  P2c["Phase2c LR lab 48h\nPASS lr48pass1"]
  P2d["Phase2d LR STRICT 48h\nPASS lrstrict1"]
  P3["Phase3 mesh 48h\nPASS evm48pass1"]
  P3b["Phase3b EVM STRICT\nPASS evmstrict1"]
  P4["Phase4 Mempool Rust\nPASS adr0021gaudit1"]
  P1 --> P2a --> P2b --> P2c --> P2d --> P3 --> P3b --> P4
```

Full layer map: [ARCHITECTURE](docs/ARCHITECTURE.md#rd-execution-chain).

---

## What is active here

| Track | Status | Entry |
|-------|--------|-------|
| **ADR 0019 rust-libp2p** | Slices **A–DB** (phase 105) behind Cargo `libp2p` | [ADR 0019](docs/adr/0019-rust-libp2p-industrial.md) |
| **ADR 0020 Experimental mesh** | libp2p on `778888` · **B1 CLOSED** 48h PASS | [`3c801b87`](docs/evidence/runs/3c801b87/) · [EXECUTION_ORDER](docs/EXECUTION_ORDER.md) |
| **ADR 0017 Long-Range** | Lab mesh 2h + lab 48h + **STRICT 48h PASS** · B2 closed · not BLS/prod | [`lrstrict1`](docs/evidence/runs/lrstrict1/) · [`lr48pass1`](docs/evidence/runs/lr48pass1/) · [LONG_RANGE_LAB_PROFILE](docs/sprouts/LONG_RANGE_LAB_PROFILE.md) |
| **EVM depth / RPC honesty** | Waves 8–11 + Phase 3 mesh 48h + **STRICT 48h PASS** | [`evmstrict1`](docs/evidence/runs/evmstrict1/) · [`evm48pass1`](docs/evidence/runs/evm48pass1/) · [EVM_COMPAT_MATRIX](docs/sprouts/EVM_COMPAT_MATRIX.md) |
| **ADR 0021 mempool Rust** | Phases 0–3 + mesh bake + global audit + **STRICT 48h** + wire satoshi cutover | [`mempool48pass1`](docs/evidence/runs/mempool48pass1/) · [`adr0021gaudit1`](docs/evidence/runs/adr0021gaudit1/) · [ADR 0021](docs/adr/0021-mempool-validation-rust-phases.md) |
| **Thin operator SDK** | v0 lab client (`dup_sdk`) — status/health/balance_satoshi/tx + NFT reads | [`sdk/README.md`](sdk/README.md) |
| **AI / MEV / NFT sprouts** | Satoshi-honest labs; prod flags **false** | [AI_LAB_PROFILE](docs/sprouts/AI_LAB_PROFILE.md) · [NFT_LAB_PROFILE](docs/sprouts/NFT_LAB_PROFILE.md) |
| **Phase 6 engagement prep** | Docs + checklist on disk; firm kickoff still **human** | [`phase6prep1`](docs/evidence/runs/phase6prep1/) · [FIRM_KICKOFF_CHECKLIST](docs/FIRM_KICKOFF_CHECKLIST.md) |
| **Critical-path audit scan** | Fail-closed money default · NFT auction satoshi · prod CORS `*` refuse | [AUDIT_FULL_SCAN_2026-10-01](docs/AUDIT_FULL_SCAN_2026-10-01.md) |

Latest ADR 0019 work lands on `main`. Historical slice PRs: [#16](https://github.com/Gruver87/dup-protocol-experimental/pull/16).

---

## Clone & verify

### Experimental only — global R&D audit (recommended)

```powershell
# FullLaunch rebuilds mesh image, runs ADR 0021 + probe + EVM + prepare (does NOT start soak)
.\scripts\verify_global_rd_audit.ps1 -Mode FullLaunch -Rebuild
# Pre-soak only (mesh already up):
.\scripts\verify_pre_soak.ps1
```

Report: `logs/verify_global_rd_audit.json` · evidence pack: [`adr0021gaudit1`](docs/evidence/runs/adr0021gaudit1/)

### Experimental ADR 0019 hard (116 steps, 117 with `--rebuild`)

```powershell
# Windows — rebuild native libp2p wheel when Rust changed
powershell -ExecutionPolicy Bypass -File scripts\verify_adr0019_libp2p_hard.ps1 -Rebuild
```

```bash
python scripts/verify_adr0019_libp2p_hard.py --rebuild
python scripts/verify_experimental_rd.py
```

### Hybrid + Experimental as one operator view

If the audit-freeze Hybrid clone sits next to this folder:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\verify_absolute_unified.ps1 -Mode Standard
```

Report: `data/verify_absolute_unified.json`  
Honesty: two repos, one check — **not** a git merge / **not** prod libp2p.

---

## Build rust-libp2p wheel (opt-in)

```powershell
cd native\abs_native
$env:CARGO_TARGET_DIR = (Resolve-Path .\target).Path
maturin build --release --features "pyo3/extension-module,libp2p" --out ".\target\wheels"
cd ..\..
python -m pip install --force-reinstall --no-deps .\native\abs_native\target\wheels\abs_native-0.1.0-cp310-abi3-win_amd64.whl
```

Default Hybrid CI / prod mesh builds **without** the `libp2p` feature.

---

## Honesty (read this)

- Green lab / hard verify ≠ tip existence proof ≠ firm audit PDF.
- Experimental prod mesh JSON (`778888`) is **libp2p** (ADR 0020) with **48h PASS** [`3c801b87`](docs/evidence/runs/3c801b87/). Hybrid audit-pin JSON stays `feature_libp2p=false`. TCP+TLS soak `0a7932c4` is a separate historical PASS — not libp2p.
- Long-Range is **lab-only** (`feature_long_range=false` on prod JSON + staging hard-off). Lab mesh 2h [`lr2hmesh`](docs/evidence/runs/lr2hmesh/) + lab 48h [`lr48pass1`](docs/evidence/runs/lr48pass1/) + STRICT 48h [`lrstrict1`](docs/evidence/runs/lrstrict1/) ≠ BLS ≠ prod arm ≠ mainnet.
- Phase 3 post-EVM-prep mesh 48h PASS [`evm48pass1`](docs/evidence/runs/evm48pass1/) ≠ EVM-only 48h ≠ full geth.
- EVM STRICT 48h PASS [`evmstrict1`](docs/evidence/runs/evmstrict1/) ≠ EVM-only 48h ≠ geth ≠ EIP-4844 ≠ mainnet.
- Phase 4 ADR 0021 global audit PASS [`adr0021gaudit1`](docs/evidence/runs/adr0021gaudit1/) ≠ mainnet. STRICT mempool+validation 48h is separate PASS [`mempool48pass1`](docs/evidence/runs/mempool48pass1/).
- Wire satoshi / PersistError / native f64 hygiene = operator verify scripts ≠ new 48h soak ≠ mainnet.
- Phase 6 prep [`phase6prep1`](docs/evidence/runs/phase6prep1/) ≠ firm audit PDF ≠ pen-test PASS.
- Thin SDK / AI / NFT labs ≠ prod feature flags on `778888` ≠ consensus-wired marketplace.
- Do **not** push R&D into the audit-freeze Hybrid repo.
- ABS tokenomics in-repo model ≠ listed asset / public mainnet.
- Experimental tags are `rd-X.Y.Z` — **never** the Hybrid `v1.3.*-industrial` line.

---

## Docs map

| Need | Open |
|------|------|
| **Showcase front door (funds / ПВТ / demo)** | [SHOWCASE](docs/SHOWCASE.md) |
| **Verify pin + Exp (one suite)** | [VERIFY_SUITE](docs/VERIFY_SUITE.md) · `.\scripts\verify_dup_suite.ps1 -Mode Standard` |
| FAQ / one-pager EN+RU / elevator | [FAQ](docs/FAQ.md) · [ONE_PAGER](docs/ONE_PAGER.md) · [ONE_PAGER_RU](docs/ONE_PAGER_RU.md) · [ELEVATOR_PITCH](docs/ELEVATOR_PITCH.md) |
| Vision (industrial pin) | [VISION](https://github.com/Gruver87/dup-protocol/blob/master/docs/VISION.md) |
| One-screen card | [AT_A_GLANCE](docs/AT_A_GLANCE.md) |
| Brand (DUP Labs / DUP Protocol) | [BRAND](docs/BRAND.md) |
| Diligence brief (funds / ПВТ, 15 min) | [DILIGENCE_BRIEF](docs/DILIGENCE_BRIEF.md) |
| Funds / diligence (honest) | [FUND_READINESS](docs/FUND_READINESS.md) |
| Execution order (blockers) | [EXECUTION_ORDER](docs/EXECUTION_ORDER.md) |
| Evidence ledger | [EVIDENCE_MATRIX](docs/EVIDENCE_MATRIX.md) |
| Sandbox rules | [EXPERIMENTAL_SANDBOX.md](EXPERIMENTAL_SANDBOX.md) |
| rust-libp2p industrial slices | [docs/adr/0019-rust-libp2p-industrial.md](docs/adr/0019-rust-libp2p-industrial.md) |
| Architecture | [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) |
| Profile F flags | [docs/sprouts/EXPERIMENTAL_RD_PROFILE.md](docs/sprouts/EXPERIMENTAL_RD_PROFILE.md) |
| Long-Range lab profile | [docs/sprouts/LONG_RANGE_LAB_PROFILE.md](docs/sprouts/LONG_RANGE_LAB_PROFILE.md) |
| Thin operator SDK | [sdk/README.md](sdk/README.md) |
| AI / MEV lab | [docs/sprouts/AI_LAB_PROFILE.md](docs/sprouts/AI_LAB_PROFILE.md) |
| NFT marketplace lab | [docs/sprouts/NFT_LAB_PROFILE.md](docs/sprouts/NFT_LAB_PROFILE.md) |
| Phase 6 firm prep | [FIRM_KICKOFF_CHECKLIST](docs/FIRM_KICKOFF_CHECKLIST.md) · [`phase6prep1`](docs/evidence/runs/phase6prep1/) |
| Critical-path audit scan | [AUDIT_FULL_SCAN_2026-10-01](docs/AUDIT_FULL_SCAN_2026-10-01.md) |
| Releasing | [docs/RELEASING.md](docs/RELEASING.md) · [CHANGELOG](CHANGELOG.md) |
| Security / contribute | [SECURITY](SECURITY.md) · [CONTRIBUTING](CONTRIBUTING.md) · [SUPPORT](SUPPORT.md) · [Code of Conduct](CODE_OF_CONDUCT.md) |
| Cite this software | [CITATION.cff](CITATION.cff) |
| GitHub About paste | [REPO_PROFILE](.github/REPO_PROFILE.md) |
| Audit pin (other repo) | [`dup-protocol`](https://github.com/Gruver87/dup-protocol) · [EVIDENCE_MATRIX](https://github.com/Gruver87/dup-protocol/blob/master/docs/EVIDENCE_MATRIX.md) |

---

## Contribute

1. **Star** · **Watch → Releases**
2. Issues with lab/gate evidence — [CONTRIBUTING.md](CONTRIBUTING.md)
3. PRs to **`main`** (this sandbox). Never open Hybrid PRs for R&D kernels.

## License

**MIT** — [LICENSE](LICENSE)  
Copyright © 2025–2026 **Uladzimir Dabranski (D.U.P.) / DUP Labs**

Attribution and brand (honest limits): [NOTICE](NOTICE) · [docs/IP_AND_ATTRIBUTION.md](docs/IP_AND_ATTRIBUTION.md) · cite [CITATION.cff](CITATION.cff)

Open source allows viewing, testing, and forking. It does **not** mean the work is unowned, or that a clone may be presented as the official DUP Protocol without attribution to the canonical repos.

---

*Author: ULADZIMIR DABRANSKI (D.U.P.) · Owner: [Gruver87](https://github.com/Gruver87) · Default branch: `main`*  
*Last surface update: **2026-10-03** — showcase pack (SHOWCASE / FAQ / ONE_PAGER EN+RU) · mid-soak AI+NFT honesty closed · Phases 1–5 + STRICT packs · Phase 6 **prep**. Live EVM STRICT soak not claimed here. Not BLS / not public mainnet / not firm PASS / not industrial pin freeze.*
