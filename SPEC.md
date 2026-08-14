# AttestedSLAIncidentResolver Technical Specification

## Overview

The `AttestedSLAIncidentResolver` is an Intelligent Contract primitive built on GenLayer for decentralized SLA incident verification. It aggregates independently attested observation receipts (IPFS / Arweave HTTPS dual gateways), classifies bounded facts via GenLayer strict consensus (`gl.eq_principle.strict_eq`), and deterministically derives SLA breach verdicts based on policy thresholds.

---

## Input Boundaries & Resource Limits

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

## Source Model

Each observation receipt relies on an immutable multi-gateway source record:

| Field | Validation Rule |
| --- | --- |
| `source_key` | Submitter's identifier for the telemetry provider or monitor. |
| `source_type` | Telemetry type (e.g., `LOG`, `METRIC`, `STATUS_PAGE`). |
| `kind` | `IPFS` or `ARWEAVE`. |
| `immutable_id` | IPFS CID or Arweave Transaction Hash. |
| `primary_url` | Primary HTTPS gateway (e.g. `https://gateway.ipfs.io/ipfs/{CID}`). |
| `fallback_url` | Fallback HTTPS gateway (e.g. `https://cloudflare-ipfs.com/ipfs/{CID}`). Must have a different domain origin from primary. |

---

## Storage Invariants

1. `policy_count`: Strict append-only counter for SLA policies.
2. `incident_count`: Strict append-only counter for registered incidents.
3. `observation_count`: Strict append-only counter for submitted observations.
4. `policies`: `TreeMap[u256, PolicyRecord]` mapping `policy_id` to policy.
5. `incidents`: `TreeMap[u256, IncidentRecord]` mapping `incident_id` to incident.
6. `observations`: `TreeMap[u256, ObservationRecord]` mapping `observation_id` to observation.
7. `seen_sources`: `TreeMap[str, bool]` mapping `{incident_id}:{source_key}:{immutable_id}` to prevent duplicate submission of the same evidence receipt.

---

## Settlement Decision Matrix

The final incident verdict is calculated **deterministically** from attested observation facts:

| Verdict Code | Verdict Name | Condition |
| --- | --- | --- |
| `u256(1)` | `NO_VIOLATION` | Attested observations show no outage or irrelevant events. |
| `u256(2)` | `SLA_BREACH` | Total supporting outage duration >= `max_outage_minutes` AND max severity >= `severity_threshold`. |
| `u256(3)` | `PARTIAL_BREACH` | Outage detected but supporting duration or severity is below policy threshold. |
| `u256(4)` | `INSUFFICIENT_EVIDENCE` | Zero attested observations exist OR all dual gateways returned `UNAVAILABLE`. |
| `u256(5)` | `CONTRADICTORY_OBSERVATIONS` | Material `SUPPORTS_OUTAGE` and `CONTRADICTS_OUTAGE` observations co-exist for the same incident window. |

---

## Validator Signature & Consensus Binding Matrix

To ensure validators agree on substantive semantic facts rather than superficial JSON formatting, the contract constructs a canonical signature:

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
