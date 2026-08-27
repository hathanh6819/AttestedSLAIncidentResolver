import time
import genlayer_py
import sys
import os

TARGET_CONTRACT = "0x990426E42A2a322fb350F41A931d9C97aAD8f48B"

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
    print(f"=== EXECUTING CLEAN 5-STEP LIFECYCLE ON FRESH USER CONTRACT: {target} ===")
    
    private_key = os.environ.get("ATTESTED_TEST_PRIVATE_KEY")
    if not private_key:
        raise RuntimeError("ATTESTED_TEST_PRIVATE_KEY is required; refusing ephemeral owner")
    caller = genlayer_py.create_account(private_key)
    client = genlayer_py.create_client(chain=genlayer_py.studionet, account=caller)
    print(f"Caller & Owner & Attestor Account: {caller.address}")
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
    print(f"create_policy Tx Hash: {tx1}")
    r1 = custom_wait_receipt(client, tx1)
    print(f"create_policy Confirmed! Status: {r1.get('status')}")

    # 2. open_incident
    print(f"\n[Step 2/5] Calling open_incident for Policy 1 on {target}...")
    time.sleep(5)
    tx2 = safe_call(
        client.write_contract,
        address=target,
        function_name="open_incident",
        account=caller,
        args=[
            1,
            100,
            200,
            "Suspected RPC endpoint outage in us-east-1"
        ]
    )
    print(f"open_incident Tx Hash: {tx2}")
    r2 = custom_wait_receipt(client, tx2)
    print(f"open_incident Confirmed! Status: {r2.get('status')}")

    # 3. submit_observation with dual distinct origin hosts
    print(f"\n[Step 3/5] Calling submit_observation for Incident 1 on {target}...")
    time.sleep(5)
    pri_url = "https://raw.githubusercontent.com/hathanh6819/AttestedSLAIncidentResolver/main/samples/sla-breach.json"
    fb_url = "https://raw.github.com/hathanh6819/AttestedSLAIncidentResolver/main/samples/sla-breach.json"
    
    tx3 = safe_call(
        client.write_contract,
        address=target,
        function_name="submit_observation",
        account=caller,
        args=[
            1,
            "Datadog-Monitor-01",
            "TELEMETRY_LOG",
            "IPFS",
            "sla-breach.json",
            pri_url,
            fb_url
        ]
    )
    print(f"submit_observation Tx Hash: {tx3}")
    r3 = custom_wait_receipt(client, tx3)
    print(f"submit_observation Confirmed! Status: {r3.get('status')}")

    # 4. attest_observation
    print(f"\n[Step 4/5] Calling attest_observation for Obs 1 on {target}...")
    time.sleep(5)
    tx4 = safe_call(
        client.write_contract,
        address=target,
        function_name="attest_observation",
        account=caller,
        args=[1]
    )
    print(f"attest_observation Tx Hash: {tx4}")
    r4 = custom_wait_receipt(client, tx4)
    print(f"attest_observation Confirmed! Status: {r4.get('status')}")

    # 5. close_observation_intake
    print(f"\n[Step 5/6] Closing observation intake for Incident 1 on {target}...")
    tx_close = safe_call(
        client.write_contract,
        address=target,
        function_name="close_observation_intake",
        account=caller,
        args=[1]
    )
    print(f"close_observation_intake Tx Hash: {tx_close}")
    r_close = custom_wait_receipt(client, tx_close)
    print(f"close_observation_intake Confirmed! Status: {r_close.get('status')}")

    # 6. settle_incident
    print(f"\n[Step 6/6] Calling settle_incident for Incident 1 on {target}...")
    time.sleep(5)
    tx5 = safe_call(
        client.write_contract,
        address=target,
        function_name="settle_incident",
        account=caller,
        args=[1]
    )
    print(f"settle_incident Tx Hash: {tx5}")
    r5 = custom_wait_receipt(client, tx5)
    print(f"settle_incident Confirmed! Status: {r5.get('status')}")

    time.sleep(4)
    verdict = safe_call(client.read_contract, address=target, function_name="get_incident_verdict", args=[1])
    print(f"\n==========================================================================")
    print(f">>> Incident 1 Final Settled Verdict: {verdict} <<<")
    print(f">>> SUCCESS! ALL 6 LIFECYCLE TRANSACTIONS EXECUTED ON {target} <<<")
    print(f"Explorer URL: https://explorer-studio.genlayer.com/address/{target}")
    print("==========================================================================")
    
    with open("evidence/deployed_address.txt", "w", encoding="utf-8") as f:
        f.write(target + "\n")

if __name__ == "__main__":
    main()
