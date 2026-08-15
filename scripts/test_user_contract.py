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
                print(f"[RateLimit] Hit limit. Sleeping {sleep_time}s (attempt {attempt+1}/10)...")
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
    print(f"=== EXECUTING COMPLETE LIFECYCLE ON USER DEPLOYED CONTRACT: {target} ===")
    
    caller_account = genlayer_py.create_account()
    client = genlayer_py.create_client(chain=genlayer_py.studionet, account=caller_account)
    print(f"Caller & Owner & Attestor Account: {caller_account.address}")
    print("Funding caller account with 10 GEN...")
    time.sleep(5)
    safe_call(client.fund_account, caller_account.address, 10000000000000000000)
    print("Caller account funded successfully.")

    # 1. Call create_policy
    print(f"\n[Step 1/5] Calling create_policy on {target}...")
    time.sleep(5)
    tx1 = safe_call(
        client.write_contract,
        address=target,
        function_name="create_policy",
        account=caller_account,
        args=[
            caller_account.address,  # attestor_address
            "Web3 RPC Gateway Node",  # service_name
            "/v1/mainnet/rpc",  # endpoint_id
            99,  # required_uptime_percentage
            30,  # max_outage_minutes
            2,  # severity_threshold (MATERIAL)
            "us-east-1",  # covered_region
            "https://specs.example.com/sla/v1.json"  # sla_source_uri
        ]
    )
    print(f"create_policy Tx Hash: {tx1}")
    r1 = custom_wait_receipt(client, tx1)
    print(f"create_policy Confirmed! Status: {r1.get('status')}")

    # We determine policy ID by checking which policy ID we can fetch
    current_pol_id = 1
    for p_id in range(1, 20):
        try:
            p_data = safe_call(client.read_contract, address=target, function_name="get_policy", args=[p_id])
            if p_data.get("owner", "").lower() == caller_account.address.lower():
                current_pol_id = p_id
                break
        except Exception:
            pass
    print(f"Active Policy ID: {current_pol_id}")

    # 2. Call open_incident
    print(f"\n[Step 2/5] Calling open_incident for Policy {current_pol_id} on {target}...")
    time.sleep(5)
    tx2 = safe_call(
        client.write_contract,
        address=target,
        function_name="open_incident",
        account=caller_account,
        args=[
            current_pol_id,  # policy_id
            100,  # window_start_minutes
            200,  # window_end_minutes
            "Suspected RPC endpoint outage in us-east-1"  # summary
        ]
    )
    print(f"open_incident Tx Hash: {tx2}")
    r2 = custom_wait_receipt(client, tx2)
    print(f"open_incident Confirmed! Status: {r2.get('status')}")

    current_inc_id = 1
    for inc_id in range(1, 20):
        try:
            inc_data = safe_call(client.read_contract, address=target, function_name="get_incident", args=[inc_id])
            if int(inc_data.get("policy_id", 0)) == current_pol_id:
                current_inc_id = inc_id
                break
        except Exception:
            pass
    print(f"Active Incident ID: {current_inc_id}")

    # 3. Call submit_observation with reliable sample endpoint
    print(f"\n[Step 3/5] Calling submit_observation for Incident {current_inc_id} on {target}...")
    time.sleep(5)
    sample_url = "https://raw.githubusercontent.com/hathanh6819/AttestedSLAIncidentResolver/main/samples/sla-breach.json"
    tx3 = safe_call(
        client.write_contract,
        address=target,
        function_name="submit_observation",
        account=caller_account,
        args=[
            current_inc_id,  # incident_id
            f"Datadog-P{current_pol_id}-I{current_inc_id}",  # source_key
            "TELEMETRY_LOG",  # source_type
            "IPFS",  # kind
            f"sla-breach-{current_inc_id}.json",  # immutable_id
            sample_url,  # primary_url
            sample_url   # fallback_url
        ]
    )
    print(f"submit_observation Tx Hash: {tx3}")
    r3 = custom_wait_receipt(client, tx3)
    print(f"submit_observation Confirmed! Status: {r3.get('status')}")

    current_obs_id = 1
    for obs_id in range(1, 50):
        try:
            obs_data = safe_call(client.read_contract, address=target, function_name="get_observation", args=[obs_id])
            if int(obs_data.get("incident_id", 0)) == current_inc_id:
                current_obs_id = obs_id
                break
        except Exception:
            pass
    print(f"Active Observation ID: {current_obs_id}")

    # 4. Call attest_observation
    print(f"\n[Step 4/5] Calling attest_observation for Observation {current_obs_id} on {target}...")
    time.sleep(5)
    tx4 = safe_call(
        client.write_contract,
        address=target,
        function_name="attest_observation",
        account=caller_account,
        args=[current_obs_id]  # observation_id
    )
    print(f"attest_observation Tx Hash: {tx4}")
    r4 = custom_wait_receipt(client, tx4)
    print(f"attest_observation Confirmed! Status: {r4.get('status')}")

    # 5. Call settle_incident
    print(f"\n[Step 5/5] Calling settle_incident for Incident {current_inc_id} on {target}...")
    time.sleep(5)
    tx5 = safe_call(
        client.write_contract,
        address=target,
        function_name="settle_incident",
        account=caller_account,
        args=[current_inc_id]  # incident_id
    )
    print(f"settle_incident Tx Hash: {tx5}")
    r5 = custom_wait_receipt(client, tx5)
    print(f"settle_incident Confirmed! Status: {r5.get('status')}")

    time.sleep(4)
    verdict = safe_call(client.read_contract, address=target, function_name="get_incident_verdict", args=[current_inc_id])
    print(f"\n>>> Incident {current_inc_id} Final Settled Verdict: {verdict} <<<")

    print("\n==========================================================================")
    print(f">>> SUCCESS! ALL 5 LIFECYCLE TRANSACTIONS EXECUTED ON {target} <<<")
    print(f"Explorer URL: https://explorer-studio.genlayer.com/address/{target}")
    print("==========================================================================")
    
    with open("evidence/deployed_address.txt", "w", encoding="utf-8") as f:
        f.write(target + "\n")

if __name__ == "__main__":
    main()
