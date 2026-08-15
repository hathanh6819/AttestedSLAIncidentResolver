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
- **Settlement Readiness Rule**: Incidents cannot be settled prematurely while observation receipts are pending attestation.
- **Cross-Field Invariant Enforcement**: Observation facts are automatically verified against policy endpoints, covered regions, and incident timestamp windows. Mismatched observations are flagged as `IRRELEVANT`.
- **Fact Classification Only**: GenLayer validators classify bounded observation facts (duration, region, severity, stance, endpoints). The LLM is **explicitly forbidden** from deciding the final operational SLA breach verdict.
- **Deterministic Settlement State Machine**: The contract calculates `NO_VIOLATION`, `SLA_BREACH`, `PARTIAL_BREACH`, `INSUFFICIENT_EVIDENCE`, or `CONTRADICTORY_OBSERVATIONS` mathematically by comparing aggregated attested facts against policy thresholds.

---

## Public API Reference

### Write Methods

- **`create_policy(attestor_address, service_name, endpoint_id, required_uptime_percentage, max_outage_minutes, severity_threshold, covered_region, sla_source_uri) -> u256`**
  Creates an SLA policy with caller as `owner` and assigns designated `attestor`. Returns `policy_id`.

- **`open_incident(policy_id, window_start_minutes, window_end_minutes, summary) -> u256`**
  Opens a suspected incident window under a policy (caller must be owner or attestor). Returns `incident_id`.

- **`submit_observation(incident_id, source_key, source_type, kind, immutable_id, primary_url, fallback_url) -> u256`**
  Appends an immutable observation receipt (IPFS / Arweave) to an open incident. Records caller as `submitter`. Returns `observation_id`.

- **`attest_observation(observation_id) -> u256`**
  Executes non-deterministic web retrieval and LLM fact classification under `gl.eq_principle.strict_eq`. Enforces cross-field matching against policy parameters. Returns `observation_id`.

- **`settle_incident(incident_id) -> u256`**
  Enforces settlement readiness and deterministically derives final incident verdict from attested facts against policy thresholds. Returns `final_verdict` code.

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
   - `INSUFFICIENT_EVIDENCE` (4): Zero valid observations exist or all dual gateways failed.
   - `CONTRADICTORY_OBSERVATIONS` (5): Material outage and contradiction observations co-exist for the same window.
   - `SLA_BREACH` (2): Total supporting outage duration >= `max_outage_minutes` AND severity >= `severity_threshold`.
   - `PARTIAL_BREACH` (3): Outage detected but below threshold.
   - `NO_VIOLATION` (1): Telemetry confirms normal operation or only irrelevant events.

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
- **Deployed Contract Address**: [`0x75F639cFab8E51Ef60410e7a2DBfE3dd2f25Ee37`](https://explorer-studio.genlayer.com/address/0x75F639cFab8E51Ef60410e7a2DBfE3dd2f25Ee37)
- **Deployment Status**: `FINALIZED` on GenLayer Studionet (Chain ID 61999) with full 6-transaction lifecycle history verified on GenLayer Explorer:
  1. `deploy_contract`: [`0x69ba5b8f...`](https://explorer-studio.genlayer.com/tx/0x69ba5b8f7ed7810a2a98a0c3fa9fb0d6abfb3d50afbf3a362a088fc5067ffdb3) (`SUCCESS`, `Accepted`)
  2. `create_policy`: [`0xef430b3c...`](https://explorer-studio.genlayer.com/tx/0xef430b3c2e82adf32636255334f0a584ba86daf02c582bdf57537991d2264629) (`SUCCESS`, `Accepted`)
  3. `open_incident`: [`0x5f913021...`](https://explorer-studio.genlayer.com/tx/0x5f91302105f255438c16f03d5f2884cee244c9787fa0a2c1f3de2262cb61a435) (`SUCCESS`, `Accepted`)
  4. `submit_observation`: [`0x451d006d...`](https://explorer-studio.genlayer.com/tx/0x451d006da868fae90cfd9af2c5b76820d93be9dd863416ffcc29fd6dcd96a8ff) (`SUCCESS`, `Accepted`)
  5. `attest_observation`: [`0xf91f8970...`](https://explorer-studio.genlayer.com/tx/0xf91f89703fe5444001c85d99abe1bb32ce12a233870fca1c5987ef729cb0f4f6) (`SUCCESS`, `Accepted`)
  6. `settle_incident`: [`0xf4608c92...`](https://explorer-studio.genlayer.com/tx/0xf4608c9209e00a7027ef50fe972bf4773f5622e80285f1bb4b29fc1818eb8df6) (`SUCCESS`, `Accepted`)
