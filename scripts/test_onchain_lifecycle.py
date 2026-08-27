import time
import genlayer_py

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

def get_contract_address(client, tx_hash):
    receipt = custom_wait_receipt(client, tx_hash)
    if receipt.get("to"):
        return receipt.get("to")
    if receipt.get("logs") and len(receipt["logs"]) > 0:
        return receipt["logs"][0]["address"]
    tx = safe_call(client.get_transaction, tx_hash)
    return tx.get("to_address") or tx.get("recipient")

def main():
    print("=== STARTING ON-CHAIN LIFECYCLE AUTOMATION ON GENLAYER STUDIONET ===")
    with open("contracts/attested_sla_incident_resolver.py", "r", encoding="utf-8") as f:
        contract_code = f.read()

    client = genlayer_py.create_client(chain=genlayer_py.studionet)
    
    # 0. Create deployer/owner account and fund it
    owner_account = genlayer_py.create_account()
    print(f"Owner Account: {owner_account.address}")
    print("Funding account with 10 GEN...")
    time.sleep(5)
    safe_call(client.fund_account, owner_account.address, 10000000000000000000)
    print("Account funded successfully.")

    # 1. Deploy Contract
    print("\n[Step 1/6] Deploying Contract to Studionet...")
    time.sleep(5)
    deploy_tx = safe_call(
        client.deploy_contract,
        code=contract_code,
        account=owner_account,
        leader_only=False
    )
    print(f"Deploy Tx Hash: {deploy_tx}")
    contract_address = get_contract_address(client, deploy_tx)
    print(f"Contract Successfully Finalized at Address: {contract_address}")

    # 2. Call create_policy
    print("\n[Step 2/6] Executing create_policy transaction...")
    time.sleep(5)
    tx1 = safe_call(
        client.write_contract,
        address=contract_address,
        function_name="create_policy",
        account=owner_account,
        args=[
            owner_account.address,  # attestor_address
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

    # 3. Call open_incident
    print("\n[Step 3/6] Executing open_incident transaction...")
    time.sleep(5)
    tx2 = safe_call(
        client.write_contract,
        address=contract_address,
        function_name="open_incident",
        account=owner_account,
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

    # 4. Call submit_observation
    print("\n[Step 4/6] Executing submit_observation transaction...")
    time.sleep(5)
    tx3 = safe_call(
        client.write_contract,
        address=contract_address,
        function_name="submit_observation",
        account=owner_account,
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

    # 5. Call attest_observation
    print("\n[Step 5/6] Executing attest_observation (Consensus & LLM Fact Classification)...")
    time.sleep(5)
    tx4 = safe_call(
        client.write_contract,
        address=contract_address,
        function_name="attest_observation",
        account=owner_account,
        args=[1]  # observation_id
    )
    print(f"attest_observation Tx Hash: {tx4}")
    r4 = custom_wait_receipt(client, tx4)
    print(f"attest_observation Confirmed! Status: {r4.get('status')}")

    # 6. Close observation intake
    print("\n[Step 6/7] Executing close_observation_intake...")
    tx_close = safe_call(client.write_contract, address=contract_address, function_name="close_observation_intake", account=owner_account, args=[1])
    r_close = custom_wait_receipt(client, tx_close)
    print(f"close_observation_intake Tx Hash: {tx_close}")
    print(f"close_observation_intake Confirmed! Status: {r_close.get('status')}")

    # 7. Call settle_incident
    print("\n[Step 7/7] Executing settle_incident (Deterministic Settlement)...")
    time.sleep(5)
    tx5 = safe_call(
        client.write_contract,
        address=contract_address,
        function_name="settle_incident",
        account=owner_account,
        args=[1]  # incident_id
    )
    print(f"settle_incident Tx Hash: {tx5}")
    r5 = custom_wait_receipt(client, tx5)
    print(f"settle_incident Confirmed! Status: {r5.get('status')}")

    print("\n==========================================================================")
    print(">>> SUCCESS! ALL 6 LIFECYCLE TRANSACTIONS FINALIZED ON GENLAYER STUDIONET <<<")
    print(f"Contract Address: {contract_address}")
    print(f"Explorer URL: https://explorer-studio.genlayer.com/address/{contract_address}")
    print("==========================================================================")
    
    with open("evidence/deployed_address.txt", "w", encoding="utf-8") as f:
        f.write(contract_address + "\n")

if __name__ == "__main__":
    main()
