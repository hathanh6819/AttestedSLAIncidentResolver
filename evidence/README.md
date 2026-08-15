# Deployment & Consensus Evidence

This folder holds finalized deployment artifacts and verified on-chain lifecycle transaction evidence for the `AttestedSLAIncidentResolver` Intelligent Contract on GenLayer Studionet.

## Deployment Information

- **Contract Name**: `AttestedSLAIncidentResolver`
- **Deployed Contract Address**: [`0xB8AB869D875dec0D3f204A9718435BF973A6F042`](https://explorer-studio.genlayer.com/address/0xB8AB869D875dec0D3f204A9718435BF973A6F042)
- **Creator Address**: `0xa365F55A3bf352767bc5c5739FfDDAee8FcF3a19`
- **Deployment Status**: `FINALIZED` (100% SUCCESS and MAJORITY_AGREE Consensus across all transactions)
- **Compiler Version**: `# v0.2.16`
- **Runner Dependency**: `py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6`

---

## On-Chain Lifecycle Transactions (Verified on GenLayer Explorer)

| Step | Method / Action | Transaction Hash | GenVM Result | Consensus Result |
| --- | --- | --- | --- | --- |
| 1 | `(construct...)` [Deploy] | [`0xB8AB869D875dec0D3f204A9718435BF973A6F042`](https://explorer-studio.genlayer.com/address/0xB8AB869D875dec0D3f204A9718435BF973A6F042) | `SUCCESS` | `Accepted` |
| 2 | `create_policy` | [`0xb3641cc79fd1ed9c61a8f58e211062d21d4aa80f792551f7150da0e5f2cd68c8`](https://explorer-studio.genlayer.com/tx/0xb3641cc79fd1ed9c61a8f58e211062d21d4aa80f792551f7150da0e5f2cd68c8) | `SUCCESS` | `Accepted` |
| 3 | `open_incident` | [`0x3c2b4e40c9627221f212a81d1d34e7e4ebeef120a4ccebc3c45c56aecfd9df52`](https://explorer-studio.genlayer.com/tx/0x3c2b4e40c9627221f212a81d1d34e7e4ebeef120a4ccebc3c45c56aecfd9df52) | `SUCCESS` | `Accepted` |
| 4 | `submit_observation` | [`0x26500efe7c9404853983faa3a1e4bd711e12b66a3b51704715b66eec27abebe5`](https://explorer-studio.genlayer.com/tx/0x26500efe7c9404853983faa3a1e4bd711e12b66a3b51704715b66eec27abebe5) | `SUCCESS` | `Accepted` |
| 5 | `attest_observation` | [`0x47359d87cb5f8e0f616c3aa58ced79f41604fd4a29d198981b1c0486b7c487bc`](https://explorer-studio.genlayer.com/tx/0x47359d87cb5f8e0f616c3aa58ced79f41604fd4a29d198981b1c0486b7c487bc) | `SUCCESS` | `Accepted` |
| 6 | `settle_incident` | [`0x372174b66bb6ab32fadd9da1d38c990e4635b825828d56f569652b6ad4d82709`](https://explorer-studio.genlayer.com/tx/0x372174b66bb6ab32fadd9da1d38c990e4635b825828d56f569652b6ad4d82709) | `SUCCESS` | `Accepted` |

## Evidence Files

- [`deployed_address.txt`](file:///d:/Genlayer%20Dino/AttestedSLAIncidentResolver/evidence/deployed_address.txt): Raw deployed contract address.
