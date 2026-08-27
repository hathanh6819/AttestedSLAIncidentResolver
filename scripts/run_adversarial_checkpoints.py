import time
import genlayer_py

TARGET = "0x990426E42A2a322fb350F41A931d9C97aAD8f48B"
PRI = "https://raw.githubusercontent.com/hathanh6819/AttestedSLAIncidentResolver/main/samples/sla-breach.json"
FALL = "https://raw.github.com/hathanh6819/AttestedSLAIncidentResolver/main/samples/sla-breach.json"

def call(c, account, **kw):
    for i in range(10):
        try: return c.write_contract(account=account, **kw)
        except Exception as e:
            if "rate limit" not in str(e).lower() and "-32029" not in str(e): raise
            time.sleep(8 + i * 2)
    raise RuntimeError("rate limit retries exhausted")

def wait(c, h):
    for _ in range(40):
        time.sleep(6)
        r = c.get_transaction_receipt(h)
        if r and r.get("status") is not None: return r
    raise TimeoutError(h)

def tx(c, account, fn, args):
    h = call(c, account, address=TARGET, function_name=fn, args=args)
    r = wait(c, h)
    detail = c.get_transaction(h)
    agreed = [v for v in detail.get("consensus_data", {}).get("validators", []) if v.get("vote") == "agree"]
    execution_results = {v.get("execution_result") for v in agreed}
    print(fn, h, "status", r.get("status"), "execution", execution_results)
    if r.get("status") != 1: raise RuntimeError(f"{fn} failed: {r}")
    if execution_results != {"SUCCESS"}:
        errors = [(v.get("genvm_result") or {}).get("stderr", "")[-500:] for v in agreed]
        raise RuntimeError(f"{fn} GenVM failed: {errors}")
    return h

def main():
    a = genlayer_py.create_account()
    c = genlayer_py.create_client(chain=genlayer_py.studionet, account=a)
    print("account", a.address)
    c.fund_account(a.address, 10_000_000_000_000_000_000)

    # Scenario A: two overlapping 100-160 outage observations must merge to 60 min.
    tx(c, a, "create_policy", [a.address, "Overlap checkpoint clean", "/v1/mainnet/rpc", 99, 90, 2, "us-east-1", "https://specs.example.com/sla/v1.json"])
    tx(c, a, "open_incident", [4, 100, 200, "Overlap checkpoint clean"])
    tx(c, a, "submit_observation", [4, "Datadog-A", "TELEMETRY_LOG", "IPFS", "sla-breach.json", PRI, FALL])
    tx(c, a, "submit_observation", [4, "Statuspage-B", "TELEMETRY_LOG", "IPFS", "sla-breach.json", PRI, FALL])
    tx(c, a, "attest_observation", [2]); tx(c, a, "attest_observation", [3])
    tx(c, a, "close_observation_intake", [4]); tx(c, a, "settle_incident", [4])
    print("overlap verdict:", c.read_contract(address=TARGET, function_name="get_incident_verdict", args=[4]))

    # Scenario B: evidence window 100-160 is outside incident 500-600; must be insufficient.
    tx(c, a, "create_policy", [a.address, "Irrelevant checkpoint clean", "/v1/mainnet/rpc", 99, 30, 2, "us-east-1", "https://specs.example.com/sla/v1.json"])
    tx(c, a, "open_incident", [5, 500, 600, "Out-of-window checkpoint clean"])
    tx(c, a, "submit_observation", [5, "Datadog-outside-window", "TELEMETRY_LOG", "IPFS", "sla-breach.json", PRI, FALL])
    tx(c, a, "attest_observation", [4]); tx(c, a, "close_observation_intake", [5]); tx(c, a, "settle_incident", [5])
    print("irrelevant verdict:", c.read_contract(address=TARGET, function_name="get_incident_verdict", args=[5]))
    print("Explorer: https://explorer-studio.genlayer.com/address/" + TARGET)

if __name__ == "__main__": main()
