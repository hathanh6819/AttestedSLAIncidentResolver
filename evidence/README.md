# Deployment & Consensus Evidence

This folder holds finalized deployment artifacts and verified on-chain lifecycle transaction evidence for the `AttestedSLAIncidentResolver` Intelligent Contract on GenLayer Studionet.

## Deployment Information

- **Contract Name**: `AttestedSLAIncidentResolver`
- **Deployed Contract Address**: [`0x54f3d11c5e4F48D971710bAA3FF18798c93d9636`](https://explorer-studio.genlayer.com/address/0x54f3d11c5e4F48D971710bAA3FF18798c93d9636)
- **Creator Address**: `0xa365F55A3bf352767bc5c5739FfDDAee8FcF3a19`
- **Deployment Status**: `FINALIZED` (All 6 Lifecycle transactions confirmed on-chain)
- **Compiler Version**: `# v0.2.16`
- **Runner Dependency**: `py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6`

---

## On-Chain Lifecycle Transactions (Verified on GenLayer Explorer)

| Step | Method / Action | Transaction Hash | GenVM Result | Consensus Result |
| --- | --- | --- | --- | --- |
| 1 | `deploy_contract` (Deploy) | [`0x151df73167f40776b055cbdb6aa4072fdf40c3132e0388d076d370da268e4fa0`](https://explorer-studio.genlayer.com/tx/0x151df73167f40776b055cbdb6aa4072fdf40c3132e0388d076d370da268e4fa0) | `SUCCESS` | `Accepted` |
| 2 | `create_policy` | [`0x16d5603660a99e12c5b78173f322a2e064d28150c5c163c2825456c9b5cfcab1`](https://explorer-studio.genlayer.com/tx/0x16d5603660a99e12c5b78173f322a2e064d28150c5c163c2825456c9b5cfcab1) | `SUCCESS` | `Accepted` |
| 3 | `open_incident` | [`0xc8ae50049458f15957681efd80168a9aca0324a352c0035e907e8cd077d3af3b`](https://explorer-studio.genlayer.com/tx/0xc8ae50049458f15957681efd80168a9aca0324a352c0035e907e8cd077d3af3b) | `SUCCESS` | `Accepted` |
| 4 | `submit_observation` | [`0x3762d4c91d0279186f6426e50bacf1c76b05e36a24657a8e03033dca6fab6f7e`](https://explorer-studio.genlayer.com/tx/0x3762d4c91d0279186f6426e50bacf1c76b05e36a24657a8e03033dca6fab6f7e) | `SUCCESS` | `Accepted` |
| 5 | `attest_observation` | [`0xb192c45ec07437ed681c7a4f9dac6b818e6123dc08f8c6d0dd16d6dd4c92df2e`](https://explorer-studio.genlayer.com/tx/0xb192c45ec07437ed681c7a4f9dac6b818e6123dc08f8c6d0dd16d6dd4c92df2e) | `SUCCESS` | `Accepted` |
| 6 | `settle_incident` | [`0x8464dfa0fb647bce64082150fd0dba239800ea298f53cd3d524364ce601fdc26`](https://explorer-studio.genlayer.com/tx/0x8464dfa0fb647bce64082150fd0dba239800ea298f53cd3d524364ce601fdc26) | `SUCCESS` | `Accepted` |

## Evidence Files

- [`deployed_address.txt`](file:///d:/Genlayer%20Dino/AttestedSLAIncidentResolver/evidence/deployed_address.txt): Raw deployed contract address.
