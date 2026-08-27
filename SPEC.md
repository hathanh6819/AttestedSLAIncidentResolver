# AttestedSLAIncidentResolver Technical Specification

## Overview

The `AttestedSLAIncidentResolver` is an Intelligent Contract primitive built on GenLayer for decentralized SLA incident verification. It aggregates independently attested observation receipts (IPFS / Arweave HTTPS dual gateways), classifies bounded facts via GenLayer strict consensus (`gl.eq_principle.strict_eq`), and deterministically derives SLA breach verdicts based on policy thresholds.

---

## Caller Roles & Authority Invariants

- **`owner`**: Automatically bound from `_get_sender_hex()` on `create_policy`. Has authority to open incidents and trigger settlement.
- **`attestor`**: Explicitly registered 42-character hex address on `create_policy`. Authorized to attest observation evidence and trigger settlement.
- **`submitter`**: Automatically recorded from `_get_sender_hex()` on `submit_observation`.

---

## Settlement-Readiness & Cross-Field Invariants

1. **Settlement Readiness**:
   - `settle_incident` requires `total_observations > 0`.
   - `close_observation_intake` is required before settlement and prevents any later observation submission.
   - `settle_incident` rejects settlement if intake is open or any submitted observation is pending attestation (`pending_submitted_count > 0`).
   - At most 16 observations may be submitted to one incident.
2. **Cross-Field Match Invariants**:
   - **Endpoint Match**: `observation.normalized_endpoint` must match `policy.endpoint_id`. Otherwise `stance = IRRELEVANT (3)`.
   - **Region Match**: `observation.affected_region` must match `policy.covered_region` or `"GLOBAL"`. Otherwise `stance = IRRELEVANT (3)`.
   - **Incident Window Overlap**: `[observation.start_time, observation.end_time]` must overlap with `[incident.window_start, incident.window_end]`. Otherwise `stance = IRRELEVANT (3)`.

---

## Input Boundaries & Resource Limits

- **Attestor Address**: 42 ASCII hexadecimal characters (`0x...`).
- **Service Name**: 1 to 64 ASCII characters.
- **Endpoint ID**: 1 to 64 ASCII characters.
- **Covered Region**: 1 to 64 ASCII characters.
- **SLA Source URI**: 1 to 512 ASCII characters.
- **Summary**: 1 to 256 ASCII characters.
- **Source Key**: 1 to 64 ASCII characters.
- **Source Type**: 1 to 32 ASCII characters.
- **Immutable ID**: 1 to 128 ASCII characters.
- **Gateway URLs (Primary & Fallback)**: Must start with `https://`, length <= 512 characters, different origin hosts, and end with the `immutable_id` path.
- **Max Evidence Fetch**: Bounded to 4,000 UTF-8 characters per gateway. Exceeding text sets `truncated = True`.
- **Diagnostic Text**: Normalized and bounded to 256 ASCII characters.

---

## Settlement Decision Matrix

The final incident verdict is calculated **deterministically** from attested observation facts:

| Verdict Code | Verdict Name | Condition |
| --- | --- | --- |
| `u256(1)` | `NO_VIOLATION` | At least one relevant attested observation contradicts an outage and no supporting outage remains. |
| `u256(2)` | `SLA_BREACH` | Unique merged supporting outage duration >= `max_outage_minutes` AND max severity >= `severity_threshold`. Overlapping intervals count once and are clipped to the incident window. |
| `u256(3)` | `PARTIAL_BREACH` | Outage detected but supporting duration or severity is below policy threshold. |
| `u256(4)` | `INSUFFICIENT_EVIDENCE` | Zero valid observations, all observations are irrelevant/unavailable, or all dual gateways returned `UNAVAILABLE`. |
| `u256(5)` | `CONTRADICTORY_OBSERVATIONS` | Material `SUPPORTS_OUTAGE` and `CONTRADICTS_OUTAGE` observations co-exist for the same incident window. |

---

## Validator Signature & Consensus Binding Matrix

```text
OBS:{observation_id}|SRC:{source_key}:{immutable_id}|GW:{gateway_used}|TRUNC:{truncated}|EP:{normalized_endpoint}|START:{normalized_start_time}|END:{normalized_end_time}|DUR:{duration_minutes}|REG:{affected_region}|SEV:{severity}|STANCE:{stance}|DIAG:{diagnostic_text}
```

### Consensus Binding Matrix

| Field | Origin | Persisted? | Downstream Effect | Validator Binding | Differential Test |
| --- | --- | --- | --- | --- | --- |
| `source_key` & `immutable_id` | User input | Yes | Evidence identity & deduplication | Exact string in signature | Mutate ID -> validator rejects |
| `gateway_used` & `truncated` | Web fetch decoder | Yes | Data completeness audit | Exact string/bool in signature | Mutate flag -> validator rejects |
| `normalized_endpoint` | LLM classifier | Yes | Service target validation | Exact string in signature | Mutate endpoint -> validator rejects |
| `normalized_start_time` & `end_time` | LLM classifier | Yes | Incident window validation | Exact integer string in signature | Mutate time -> validator rejects |
| `duration_minutes` | LLM classifier | Yes | Outage threshold evaluation | Exact integer string in signature | Mutate duration -> validator rejects |
| `affected_region` | LLM classifier | Yes | Regional policy scope check | Exact string in signature | Mutate region -> validator rejects |
| `severity` | LLM classifier | Yes | Severity threshold evaluation | Exact code string in signature | Mutate severity -> validator rejects |
| `stance` | LLM classifier | Yes | Outage proof / contradiction check | Exact code string in signature | Mutate stance -> validator rejects |
| `diagnostic_text` | LLM classifier | Yes | Supporting evidence audit | Exact string in signature | Mutate summary -> validator rejects |
