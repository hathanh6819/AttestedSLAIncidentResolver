import time
import genlayer_py
import sys

TARGET_CONTRACT = "0x14eE23f8DAC4F81504Ea63713BAce9e65Fbb5229"

def safe_call(fn, *args, **kwargs):
    for attempt in range(10):
        try:
            return fn(*args, **kwargs)
        except Exception as e:
            err_str = str(e).lower()
            if "rate limit" in err_str or "-32029" in err_str:
                sleep_time = 8 + attempt * 2
                print(f"[RateLimit] Sleeping {sleep_time}s (attempt {attempt+1}/10)...")
                time.sleep(sleep_time)
            else:
                raise e
    raise Exception("Max retries exceeded")

def custom_wait_receipt(client, tx_hash, max_timeout=180):
    start = time.time()
    while time.time() - start < max_timeout:
        time.sleep(6)
        try:
            r = safe_call(client.get_transaction_receipt, tx_hash)
            if r is not None and r.get("status") is not None:
                return r
        except Exception as e:
            print(f"Polling receipt notice: {e}")
    raise TimeoutError(f"Transaction {tx_hash} receipt timed out")

def main():
    target = sys.argv[1] if len(sys.argv) > 1 else TARGET_CONTRACT
    print(f"=== EXECUTING CLEAN 5-STEP LIFECYCLE ON {target} ===")
    
    caller = genlayer_py.create_account()
    client = genlayer_py.create_client(chain=genlayer_py.studionet, account=caller)
    print(f"Caller Account: {caller.address}")
    print("Funding caller account with 10 GEN...")
    time.sleep(4)
    safe_call(client.fund_account, caller.address, 10000000000000000000)
    print("Caller account funded successfully.")

    # 1. create_policy
    print(f"\n[Step 1/5] Calling create_policy on {target}...")
    time.sleep(5)
    tx1 = safe_call(
        client.write_contract,
        address=target,
        function_name="create_policy",
        account=caller,
        args=[
            caller.address,
            "Web3 RPC Gateway Node",
            "/v1/mainnet/rpc",
            99,
            30,
            2,
            "us-east-1",
            "https://specs.example.com/sla/v1.json"
        ]
    )
    print(f"create_policy Tx: {tx1}")
    r1 = custom_wait_receipt(client, tx1)
    print(f"create_policy Confirmed! Status: {r1.get('status')}")

    # 2. open_incident
    print(f"\n[Step 2/5] Calling open_incident on {target}...")
    time.sleep(5)
    # Find newest policy ID
    pol_id = 1
    for i in range(1, 20):
        try:
            p = safe_call(client.read_contract, address=target, function_name="get_policy", args=[i])
            if p.get("owner", "").lower() == caller.address.lower():
                pol_id = i
        except Exception:
            break
    print(f"Using Policy ID: {pol_id}")

    tx2 = safe_call(
        client.write_contract,
        address=target,
        function_name="open_incident",
        account=caller,
        args=[
            pol_id,
            100,
            200,
            "Suspected RPC endpoint outage in us-east-1"
        ]
    )
    print(f"open_incident Tx: {tx2}")
    r2 = custom_wait_receipt(client, tx2)
    print(f"open_incident Confirmed! Status: {r2.get('status')}")

    # 3. submit_observation
    print(f"\n[Step 3/5] Calling submit_observation on {target}...")
    time.sleep(5)
    inc_id = 1
    for i in range(1, 20):
        try:
            inc = safe_call(client.read_contract, address=target, function_name="get_incident", args=[i])
            if int(inc.get("policy_id", 0)) == pol_id:
                inc_id = i
        except Exception:
            break
    print(f"Using Incident ID: {inc_id}")

    sample_url = "https://raw.githubusercontent.com/hathanh6819/AttestedSLAIncidentResolver/main/samples/sla-breach.json"
    tx3 = safe_call(
        client.write_contract,
        address=target,
        function_name="submit_observation",
        account=caller,
        args=[
            inc_id,
            f"Datadog-P{pol_id}-I{inc_id}",
            "TELEMETRY_LOG",
            "IPFS",
            f"sla-breach-p{pol_id}.json",
            sample_url,
            sample_url
        ]
    )
    print(f"submit_observation Tx: {tx3}")
    r3 = custom_wait_receipt(client, tx3)
    print(f"submit_observation Confirmed! Status: {r3.get('status')}")

    # 4. attest_observation
    print(f"\n[Step 4/5] Calling attest_observation on {target}...")
    time.sleep(5)
    obs_id = 1
    for i in range(1, 50):
        try:
            obs = safe_call(client.read_contract, address=target, function_name="get_observation", args=[i])
            if int(obs.get("incident_id", 0)) == inc_id:
                obs_id = i
        except Exception:
            break
    print(f"Using Observation ID: {obs_id}")

    tx4 = safe_call(
        client.write_contract,
        address=target,
        function_name="attest_observation",
        account=caller,
        args=[obs_id]
    )
    print(f"attest_observation Tx: {tx4}")
    r4 = custom_wait_receipt(client, tx4)
    print(f"attest_observation Confirmed! Status: {r4.get('status')}")

    # 5. close_observation_intake
    print(f"\n[Step 5/6] Closing observation intake on {target}...")
    tx_close = safe_call(client.write_contract, address=target, function_name="close_observation_intake", account=caller, args=[inc_id])
    r_close = custom_wait_receipt(client, tx_close)
    print(f"close_observation_intake Tx: {tx_close}")
    print(f"close_observation_intake Confirmed! Status: {r_close.get('status')}")

    # 6. settle_incident
    print(f"\n[Step 6/6] Calling settle_incident on {target}...")
    time.sleep(5)
    tx5 = safe_call(
        client.write_contract,
        address=target,
        function_name="settle_incident",
        account=caller,
        args=[inc_id]
    )
    print(f"settle_incident Tx: {tx5}")
    r5 = custom_wait_receipt(client, tx5)
    print(f"settle_incident Confirmed! Status: {r5.get('status')}")

    time.sleep(4)
    verdict = safe_call(client.read_contract, address=target, function_name="get_incident_verdict", args=[inc_id])
    print(f"\n>>> Incident {inc_id} Settled Verdict: {verdict} <<<")

    print("\n==========================================================================")
    print(f">>> SUCCESS! ALL 6 LIFECYCLE TRANSACTIONS EXECUTED ON {target} <<<")
    print(f"Explorer URL: https://explorer-studio.genlayer.com/address/{target}")
    print("==========================================================================")

if __name__ == "__main__":
    main()
