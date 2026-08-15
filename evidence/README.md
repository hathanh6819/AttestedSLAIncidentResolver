# Deployment & Consensus Evidence

This folder holds finalized deployment artifacts and verified on-chain lifecycle transaction evidence for the `AttestedSLAIncidentResolver` Intelligent Contract on GenLayer Studionet.

## Deployment Information

- **Contract Name**: `AttestedSLAIncidentResolver`
- **Deployed Contract Address**: [`0x08E176564d6051702c9632EB9eC62eD5047Ec0b2`](https://explorer-studio.genlayer.com/address/0x08E176564d6051702c9632EB9eC62eD5047Ec0b2)
- **Deployment Status**: `FINALIZED` (All 6 Lifecycle transactions confirmed on-chain with 100% SUCCESS)
- **Compiler Version**: `# v0.2.16`
- **Runner Dependency**: `py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6`

---

## On-Chain Lifecycle Transactions (Verified on GenLayer Explorer)

| Step | Method / Action | Transaction Hash | GenVM Result | Consensus Result |
| --- | --- | --- | --- | --- |
| 1 | `deploy_contract` (Deploy) | [`0x3abbd6d33d3377e0620e1cd75300a7b7e1e25a1ad1bb9e0ab950a4995465e7b5`](https://explorer-studio.genlayer.com/tx/0x3abbd6d33d3377e0620e1cd75300a7b7e1e25a1ad1bb9e0ab950a4995465e7b5) | `SUCCESS` | `Accepted` |
| 2 | `create_policy` | [`0x73a97818e927ae9f3ae47160c17721c6336c44f6e9846b940a2f46b8a612a1b4`](https://explorer-studio.genlayer.com/tx/0x73a97818e927ae9f3ae47160c17721c6336c44f6e9846b940a2f46b8a612a1b4) | `SUCCESS` | `Accepted` |
| 3 | `open_incident` | [`0xb9f75227ab3eb8edb6702ad2391e35455798c9fad7fab5ee74b053bbbd38ab0f`](https://explorer-studio.genlayer.com/tx/0xb9f75227ab3eb8edb6702ad2391e35455798c9fad7fab5ee74b053bbbd38ab0f) | `SUCCESS` | `Accepted` |
| 4 | `submit_observation` | [`0xc10e52dd260c3c5a98d3e07362d764779f716c9754d6643500949f7008a19c56`](https://explorer-studio.genlayer.com/tx/0xc10e52dd260c3c5a98d3e07362d764779f716c9754d6643500949f7008a19c56) | `SUCCESS` | `Accepted` |
| 5 | `attest_observation` | [`0xadc3be2d7de3bfc76d6a188f5ce5d5022e3e84e3b8c77838912c927e888d7597`](https://explorer-studio.genlayer.com/tx/0xadc3be2d7de3bfc76d6a188f5ce5d5022e3e84e3b8c77838912c927e888d7597) | `SUCCESS` | `Accepted` |
| 6 | `settle_incident` | [`0x90baa567e8d3365f73455caafe2466380e8582a652fac2afdba38a5d0ee7c170`](https://explorer-studio.genlayer.com/tx/0x90baa567e8d3365f73455caafe2466380e8582a652fac2afdba38a5d0ee7c170) | `SUCCESS` | `Accepted` |

## Evidence Files

- [`deployed_address.txt`](file:///d:/Genlayer%20Dino/AttestedSLAIncidentResolver/evidence/deployed_address.txt): Raw deployed contract address.
