import time
import genlayer_py

TARGET_CONTRACT = "0x54f3d11c5e4F48D971710bAA3FF18798c93d9636"

def safe_call(fn, *args, **kwargs):
    for attempt in range(10):
        try:
            return fn(*args, **kwargs)
        except Exception as e:
            err_str = str(e).lower()
            if "rate limit" in err_str or "-32029" in err_str:
                sleep_time = 8 + attempt * 2
                print(f"[RateLimit] Hit 30 req/min limit. Sleeping {sleep_time}s (attempt {attempt+1}/10)...")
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
    print(f"=== EXECUTING LIFECYCLE DIRECTLY ON USER DEPLOYED CONTRACT: {TARGET_CONTRACT} ===")
    client = genlayer_py.create_client(chain=genlayer_py.studionet)
    
    # Create caller account and fund it
    caller_account = genlayer_py.create_account()
    print(f"Caller Account: {caller_account.address}")
    print("Funding caller account with 10 GEN...")
    time.sleep(5)
    safe_call(client.fund_account, caller_account.address, 10000000000000000000)
    print("Caller account funded successfully.")

    # 1. Call create_policy
    print(f"\n[Step 1/5] Calling create_policy on {TARGET_CONTRACT}...")
    time.sleep(5)
    tx1 = safe_call(
        client.write_contract,
        address=TARGET_CONTRACT,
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

    # 2. Call open_incident
    print(f"\n[Step 2/5] Calling open_incident on {TARGET_CONTRACT}...")
    time.sleep(5)
    tx2 = safe_call(
        client.write_contract,
        address=TARGET_CONTRACT,
        function_name="open_incident",
        account=caller_account,
        args=[
            1,  # policy_id
            100,  # window_start_minutes
            200,  # window_end_minutes
            "Suspected RPC endpoint outage in us-east-1"  # summary
        ]
    )
    print(f"open_incident Tx Hash: {tx2}")
    r2 = custom_wait_receipt(client, tx2)
    print(f"open_incident Confirmed! Status: {r2.get('status')}")

    # 3. Call submit_observation
    print(f"\n[Step 3/5] Calling submit_observation on {TARGET_CONTRACT}...")
    time.sleep(5)
    tx3 = safe_call(
        client.write_contract,
        address=TARGET_CONTRACT,
        function_name="submit_observation",
        account=caller_account,
        args=[
            1,  # incident_id
            "Datadog-Monitor-01",  # source_key
            "TELEMETRY_LOG",  # source_type
            "IPFS",  # kind
            "QmXoypizjW3WknFiJnKLwHCnL72vedxjQkDDP1mXWo6uco",  # immutable_id
            "https://gateway.ipfs.io/ipfs/QmXoypizjW3WknFiJnKLwHCnL72vedxjQkDDP1mXWo6uco",  # primary_url
            "https://cloudflare-ipfs.com/ipfs/QmXoypizjW3WknFiJnKLwHCnL72vedxjQkDDP1mXWo6uco"  # fallback_url
        ]
    )
    print(f"submit_observation Tx Hash: {tx3}")
    r3 = custom_wait_receipt(client, tx3)
    print(f"submit_observation Confirmed! Status: {r3.get('status')}")

    # 4. Call attest_observation
    print(f"\n[Step 4/5] Calling attest_observation on {TARGET_CONTRACT}...")
    time.sleep(5)
    tx4 = safe_call(
        client.write_contract,
        address=TARGET_CONTRACT,
        function_name="attest_observation",
        account=caller_account,
        args=[1]  # observation_id
    )
    print(f"attest_observation Tx Hash: {tx4}")
    r4 = custom_wait_receipt(client, tx4)
    print(f"attest_observation Confirmed! Status: {r4.get('status')}")

    # 5. Call settle_incident
    print(f"\n[Step 5/5] Calling settle_incident on {TARGET_CONTRACT}...")
    time.sleep(5)
    tx5 = safe_call(
        client.write_contract,
        address=TARGET_CONTRACT,
        function_name="settle_incident",
        account=caller_account,
        args=[1]  # incident_id
    )
    print(f"settle_incident Tx Hash: {tx5}")
    r5 = custom_wait_receipt(client, tx5)
    print(f"settle_incident Confirmed! Status: {r5.get('status')}")

    print("\n==========================================================================")
    print(f">>> SUCCESS! ALL 5 LIFECYCLE TRANSACTIONS EXECUTED ON {TARGET_CONTRACT} <<<")
    print(f"Explorer URL: https://explorer-studio.genlayer.com/address/{TARGET_CONTRACT}")
    print("==========================================================================")
    
    with open("evidence/deployed_address.txt", "w", encoding="utf-8") as f:
        f.write(TARGET_CONTRACT + "\n")

if __name__ == "__main__":
    main()
