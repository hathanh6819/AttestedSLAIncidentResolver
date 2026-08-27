# AttestedSLAIncidentResolver (GenLayer Intelligent Contract)

An auditable, standalone GenLayer Intelligent Contract primitive that resolves Service Level Agreement (SLA) incidents by aggregating independently attested observation receipts across IPFS / Arweave dual gateways.

---

## Purpose

Service Level Agreements (SLAs) govern infrastructure providers, RPC nodes, oracle feeds, and SaaS platforms. Traditional smart contracts cannot resolve SLA disputes because telemetry logs, status reports, and outage receipts are external, unformatted, and nondeterministic. Centralized SLA Oracles introduce single-point-of-failure risks.

`AttestedSLAIncidentResolver` uses GenLayer Intelligent Contracts to independently fetch telemetry receipts, perform LLM semantic fact classification under strict consensus, and derive SLA breach verdicts deterministically.

---

## Architecture Difference Statement (Originality Gate)

Unlike generic document review or locked-artifact approval primitives, **AttestedSLAIncidentResolver** uses a **staged attestation and deterministic settlement architecture**:

- **Real Caller Identification & Authority Guards**: Automatically binds `owner` and `submitter` from sender address, requires authorized `attestor` address, and enforces access control on `open_incident`, `attest_observation`, and `settle_incident`.
- **Closed Intake Settlement Rule**: The owner/attestor must explicitly close observation intake; after closure no new receipt can block settlement, and pending receipts must still be attested before settlement.
- **Cross-Field Invariant Enforcement**: Observation facts are automatically verified against policy endpoints, covered regions, and incident timestamp windows. Mismatched observations are flagged as `IRRELEVANT`.
- **Fact Classification Only**: GenLayer validators classify bounded observation facts (duration, region, severity, stance, endpoints). The LLM is **explicitly forbidden** from deciding the final operational SLA breach verdict.
- **Deterministic Settlement State Machine**: The contract calculates `NO_VIOLATION`, `SLA_BREACH`, `PARTIAL_BREACH`, `INSUFFICIENT_EVIDENCE`, or `CONTRADICTORY_OBSERVATIONS` mathematically by comparing merged (non-overlapping) attested intervals against policy thresholds. Irrelevant-only evidence is `INSUFFICIENT_EVIDENCE`, never `NO_VIOLATION`.

---

## Public API Reference

### Write Methods

- **`create_policy(attestor_address, service_name, endpoint_id, required_uptime_percentage, max_outage_minutes, severity_threshold, covered_region, sla_source_uri) -> u256`**
  Creates an SLA policy with caller as `owner` and assigns designated `attestor`. Returns `policy_id`.

- **`open_incident(policy_id, window_start_minutes, window_end_minutes, summary) -> u256`**
  Opens a suspected incident window under a policy (caller must be owner or attestor). Returns `incident_id`.

- **`submit_observation(incident_id, source_key, source_type, kind, immutable_id, primary_url, fallback_url) -> u256`**
  Appends an immutable observation receipt (IPFS / Arweave) to an open incident before intake is closed. Records caller as `submitter`; a bounded per-incident cap prevents spam. Returns `observation_id`.

- **`close_observation_intake(incident_id) -> str`**
  Closes the bounded evidence intake so no later caller can keep settlement pending. Returns `INTAKE_CLOSED`.

- **`attest_observation(observation_id) -> u256`**
  Executes non-deterministic web retrieval and LLM fact classification under `gl.eq_principle.strict_eq`. Enforces cross-field matching against policy parameters. Returns `observation_id`.

- **`settle_incident(incident_id) -> u256`**
  Requires closed intake and no pending receipts, merges overlapping supporting intervals, and deterministically derives the final incident verdict from attested facts against policy thresholds. Returns `final_verdict` code.

### View Methods

- **`get_policy(policy_id) -> typing.Any`**
- **`get_incident(incident_id) -> typing.Any`**
- **`get_observation(observation_id) -> typing.Any`**
- **`get_incident_verdict(incident_id) -> str`**

---

## Lifecycle & State Machine

```text
[ create_policy ] ───► [ Policy Created ]
                             │
                             ▼ (open_incident - owner/attestor only)
                      [ Incident OPEN ] ◄──────────────┐
                             │                         │ (submit_observation)
                             ▼                         │
                   [ submit_observation ] ─────────────┘
                             │
                             ▼ (attest_observation - attestor/owner only)
                   [ observation ATTESTED / IRRELEVANT ]
                             │
                             ▼ (settle_incident - readiness check)
                     [ Incident SETTLED ]
                             │
                             ▼
                    (get_incident_verdict)
```

---

## Consensus & Deterministic Settlement

1. **Meaning, Not JSON Formatting**: Consensus is achieved when validators agree on substantive observation facts (duration minutes, start/end timestamps, affected region, severity, stance, normalized diagnostic summary).
2. **Deterministic Settlement Rules**:
   - `INSUFFICIENT_EVIDENCE` (4): Zero valid observations, all observations are irrelevant/unavailable, or all dual gateways failed.
   - `CONTRADICTORY_OBSERVATIONS` (5): Material outage and contradiction observations co-exist for the same window.
   - `SLA_BREACH` (2): Unique merged supporting outage duration >= `max_outage_minutes` AND severity >= `severity_threshold`; overlap is counted once and clipped to the incident window.
   - `PARTIAL_BREACH` (3): Outage detected but below threshold.
   - `NO_VIOLATION` (1): At least one relevant attested observation contradicts an outage and no supporting outage remains. Irrelevant-only evidence is insufficient.

---

## Consensus Binding Matrix

| Field | Validator Signature Binding | Test Verification |
| --- | --- | --- |
| `source_key` & `immutable_id` | Bound in signature | Mutate ID -> validator rejects |
| `gateway_used` & `truncated` | Bound in signature | Mutate flag -> validator rejects |
| `normalized_endpoint` | Bound in signature | Mutate endpoint -> validator rejects |
| `normalized_start_time` & `end_time` | Bound in signature | Mutate timestamp -> validator rejects |
| `duration_minutes` | Bound in signature | Mutate duration -> validator rejects |
| `affected_region` | Bound in signature | Mutate region -> validator rejects |
| `severity` | Bound in signature | Mutate severity -> validator rejects |
| `stance` | Bound in signature | Mutate stance -> validator rejects |
| `diagnostic_text` | Bound in signature | Mutate summary -> validator rejects |

---

## Local Verification Commands

Run the test suite locally:

```bash
# 1. AST compilation check
python -m py_compile contracts/attested_sla_incident_resolver.py

# 2. Static header & ASCII scan
python tests/test_static.py

# 3. Direct mode functional & differential validator tests
python tests/test_contract.py
```

---

## Honest Limitations

1. **Dual Gateway Reliance**: If both primary and fallback IPFS/Arweave gateways fail for an observation, it is marked `UNAVAILABLE`.
2. **Text Payload Bounds**: Evidence payloads exceeding 4,000 characters are truncated with `truncated = True`.

---

## Deployment Status & On-Chain Lifecycle Evidence

- **GitHub Repository**: [`https://github.com/hathanh6819/AttestedSLAIncidentResolver`](https://github.com/hathanh6819/AttestedSLAIncidentResolver)
- **Deployed Contract Address**: [`0xB8AB869D875dec0D3f204A9718435BF973A6F042`](https://explorer-studio.genlayer.com/address/0xB8AB869D875dec0D3f204A9718435BF973A6F042)
- **Creator Address**: `0xa365F55A3bf352767bc5c5739FfDDAee8FcF3a19`
- **Deployment Status**: `FINALIZED` on GenLayer Studionet (Chain ID 61999) with full 6-transaction lifecycle history verified on GenLayer Explorer (100% SUCCESS and MAJORITY_AGREE Consensus):
  1. `deploy_contract`: [`0xB8AB869D...`](https://explorer-studio.genlayer.com/address/0xB8AB869D875dec0D3f204A9718435BF973A6F042) (`SUCCESS`, `Accepted`)
  2. `create_policy`: [`0xb3641cc7...`](https://explorer-studio.genlayer.com/tx/0xb3641cc79fd1ed9c61a8f58e211062d21d4aa80f792551f7150da0e5f2cd68c8) (`SUCCESS`, `Accepted`)
  3. `open_incident`: [`0x3c2b4e40...`](https://explorer-studio.genlayer.com/tx/0x3c2b4e40c9627221f212a81d1d34e7e4ebeef120a4ccebc3c45c56aecfd9df52) (`SUCCESS`, `Accepted`)
  4. `submit_observation`: [`0x26500efe...`](https://explorer-studio.genlayer.com/tx/0x26500efe7c9404853983faa3a1e4bd711e12b66a3b51704715b66eec27abebe5) (`SUCCESS`, `Accepted`)
  5. `attest_observation`: [`0x47359d87...`](https://explorer-studio.genlayer.com/tx/0x47359d87cb5f8e0f616c3aa58ced79f41604fd4a29d198981b1c0486b7c487bc) (`SUCCESS`, `Accepted`)
  6. `settle_incident`: [`0x372174b6...`](https://explorer-studio.genlayer.com/tx/0x372174b66bb6ab32fadd9da1d38c990e4635b825828d56f569652b6ad4d82709) (`SUCCESS`, `Accepted`)
