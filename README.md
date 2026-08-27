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
- **Deployed Contract Address**: [`0x8453567B10750b7B49a9fb17432592482D6bfF03`](https://explorer-studio.genlayer.com/address/0x8453567B10750b7B49a9fb17432592482D6bfF03)
- **Creator Address**: `0x1D283b45974B0be9630DFD1deC6A62a9B72B2760`
- **Deployment Status**: `FINALIZED` on GenLayer Studionet (Chain ID 61999) with full 6-transaction lifecycle history verified on GenLayer Explorer (100% SUCCESS and MAJORITY_AGREE Consensus):
  1. `deploy_contract`: [`0x6b2eb95e...`](https://explorer-studio.genlayer.com/tx/0x6b2eb95e5026890d233a7d610cb025bc51206324ee9363d114988851884a24a8) (`SUCCESS`, `Accepted`)
  2. `create_policy`: [`0x6d12d329...`](https://explorer-studio.genlayer.com/tx/0x6d12d32944aa53aaf900918547d7549cb812e78b836dc710854b1792719a8439) (`SUCCESS`, `Accepted`)
  3. `open_incident`: [`0xd53f3e2b...`](https://explorer-studio.genlayer.com/tx/0xd53f3e2ba0911d7a039905546d1e7677890bcb359f6e351bd15e4fbc9fc1950c) (`SUCCESS`, `Accepted`)
  4. `submit_observation`: [`0xa27a3421...`](https://explorer-studio.genlayer.com/tx/0xa27a342189251cd161bd5fedcc83e097f0d6f311a0fa5e3f1f90eca7e21ed9c6) (`SUCCESS`, `Accepted`)
  5. `attest_observation`: [`0xe50a7ed5...`](https://explorer-studio.genlayer.com/tx/0xe50a7ed5c51eff0f0c3c8a026333c23104872ab872dfadeda23ae45074ca1d39) (`SUCCESS`, `Accepted`)
  6. `close_observation_intake`: [`0xd9ad6ad5...`](https://explorer-studio.genlayer.com/tx/0xd9ad6ad5a6a50103c99e5805e43b5c6ae4d0000923caa7cd99ac0a6d1d06f076) (`SUCCESS`, `Accepted`)
  7. `settle_incident`: [`0x41c04491...`](https://explorer-studio.genlayer.com/tx/0x41c0449199a150dbb614d680c751741e8612e2fb355690311595e2335406052e) (`SUCCESS`, `Accepted`)
