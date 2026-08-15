# Deployment & Consensus Evidence

This folder holds finalized deployment artifacts and verified on-chain lifecycle transaction evidence for the `AttestedSLAIncidentResolver` Intelligent Contract on GenLayer Studionet.

## Deployment Information

- **Contract Name**: `AttestedSLAIncidentResolver`
- **Deployed Contract Address**: [`0x75F639cFab8E51Ef60410e7a2DBfE3dd2f25Ee37`](https://explorer-studio.genlayer.com/address/0x75F639cFab8E51Ef60410e7a2DBfE3dd2f25Ee37)
- **Deployment Status**: `FINALIZED` (All 6 Lifecycle transactions confirmed on-chain)
- **Compiler Version**: `# v0.2.16`
- **Runner Dependency**: `py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6`

---

## On-Chain Lifecycle Transactions (Verified on GenLayer Explorer)

| Step | Method / Action | Transaction Hash | GenVM Result | Consensus Result |
| --- | --- | --- | --- | --- |
| 1 | `deploy_contract` (Deploy) | [`0x69ba5b8f7ed7810a2a98a0c3fa9fb0d6abfb3d50afbf3a362a088fc5067ffdb3`](https://explorer-studio.genlayer.com/tx/0x69ba5b8f7ed7810a2a98a0c3fa9fb0d6abfb3d50afbf3a362a088fc5067ffdb3) | `SUCCESS` | `Accepted` |
| 2 | `create_policy` | [`0xef430b3c2e82adf32636255334f0a584ba86daf02c582bdf57537991d2264629`](https://explorer-studio.genlayer.com/tx/0xef430b3c2e82adf32636255334f0a584ba86daf02c582bdf57537991d2264629) | `SUCCESS` | `Accepted` |
| 3 | `open_incident` | [`0x5f91302105f255438c16f03d5f2884cee244c9787fa0a2c1f3de2262cb61a435`](https://explorer-studio.genlayer.com/tx/0x5f91302105f255438c16f03d5f2884cee244c9787fa0a2c1f3de2262cb61a435) | `SUCCESS` | `Accepted` |
| 4 | `submit_observation` | [`0x451d006da868fae90cfd9af2c5b76820d93be9dd863416ffcc29fd6dcd96a8ff`](https://explorer-studio.genlayer.com/tx/0x451d006da868fae90cfd9af2c5b76820d93be9dd863416ffcc29fd6dcd96a8ff) | `SUCCESS` | `Accepted` |
| 5 | `attest_observation` | [`0xf91f89703fe5444001c85d99abe1bb32ce12a233870fca1c5987ef729cb0f4f6`](https://explorer-studio.genlayer.com/tx/0xf91f89703fe5444001c85d99abe1bb32ce12a233870fca1c5987ef729cb0f4f6) | `SUCCESS` | `Accepted` |
| 6 | `settle_incident` | [`0xf4608c9209e00a7027ef50fe972bf4773f5622e80285f1bb4b29fc1818eb8df6`](https://explorer-studio.genlayer.com/tx/0xf4608c9209e00a7027ef50fe972bf4773f5622e80285f1bb4b29fc1818eb8df6) | `SUCCESS` | `Accepted` |

## Evidence Files

- [`deployed_address.txt`](file:///d:/Genlayer%20Dino/AttestedSLAIncidentResolver/evidence/deployed_address.txt): Raw deployed contract address.
