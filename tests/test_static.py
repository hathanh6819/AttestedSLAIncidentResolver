import ast
import os
import py_compile
import sys

CONTRACT_PATH = os.path.abspath(
    os.path.join(
        os.path.dirname(__file__), "..", "contracts", "attested_sla_incident_resolver.py"
    )
)


def test_header_lines():
    with open(CONTRACT_PATH, "r", encoding="utf-8") as f:
        lines = [f.readline() for _ in range(3)]

    assert (
        lines[0].strip() == "# v0.2.16"
    ), f"Line 1 must be '# v0.2.16', got '{lines[0].strip()}'"
    assert (
        lines[1].strip()
        == '# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }'
    ), f"Line 2 runner comment mismatch: '{lines[1].strip()}'"
    assert (
        lines[2].strip() == "from genlayer import *"
    ), f"Line 3 must be 'from genlayer import *', got '{lines[2].strip()}'"
    print("[PASS] Header verification")


def test_ascii_scan():
    with open(CONTRACT_PATH, "rb") as f:
        content = f.read()

    non_ascii_indices = [
        (i, byte) for i, byte in enumerate(content) if byte > 127
    ]
    assert (
        len(non_ascii_indices) == 0
    ), f"Found {len(non_ascii_indices)} non-ASCII bytes in contract source: {non_ascii_indices[:5]}"
    print("[PASS] Pure ASCII scan")


def test_ast_parse():
    with open(CONTRACT_PATH, "r", encoding="utf-8") as f:
        source = f.read()

    try:
        tree = ast.parse(source)
    except SyntaxError as e:
        assert False, f"AST Parse failed with SyntaxError: {e}"

    py_compile.compile(CONTRACT_PATH, doraise=True)
    print("[PASS] AST compilation check")


def test_no_payable_or_transfer():
    with open(CONTRACT_PATH, "r", encoding="utf-8") as f:
        source = f.read().lower()

    forbidden = ["payable", "transfer(", "send_ether", "msg.value", "self.balance"]
    for term in forbidden:
        assert term not in source, f"Found forbidden payable/transfer code: '{term}'"
    print("[PASS] No payable/transfer functionality check")


def test_public_api_exists():
    with open(CONTRACT_PATH, "r", encoding="utf-8") as f:
        source = f.read()

    tree = ast.parse(source)
    methods = []
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            methods.append(node.name)

    required_methods = [
        "create_policy",
        "open_incident",
        "submit_observation",
        "close_observation_intake",
        "attest_observation",
        "settle_incident",
        "get_policy",
        "get_incident",
        "get_observation",
        "get_incident_verdict",
    ]
    for method in required_methods:
        assert method in methods, f"Required public API method '{method}' missing!"
    print("[PASS] Public API methods presence check")


if __name__ == "__main__":
    test_header_lines()
    test_ascii_scan()
    test_ast_parse()
    test_no_payable_or_transfer()
    test_public_api_exists()
    print("ALL STATIC TESTS PASSED SUCCESSFULLY.")
