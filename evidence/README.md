# Deployment & Consensus Evidence

This folder holds finalized deployment artifacts and verified on-chain lifecycle transaction evidence for the `AttestedSLAIncidentResolver` Intelligent Contract on GenLayer Studionet.

## Deployment Information

- **Contract Name**: `AttestedSLAIncidentResolver`
- **Deployed Contract Address**: [`0x8453567B10750b7B49a9fb17432592482D6bfF03`](https://explorer-studio.genlayer.com/address/0x8453567B10750b7B49a9fb17432592482D6bfF03)
- **Creator Address**: `0x1D283b45974B0be9630DFD1deC6A62a9B72B2760`
- **Deployment Status**: `FINALIZED` (100% SUCCESS and MAJORITY_AGREE Consensus across all transactions)
- **Compiler Version**: `# v0.2.16`
- **Runner Dependency**: `py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6`

---

## On-Chain Lifecycle Transactions (Verified on GenLayer Explorer)

| Step | Method / Action | Transaction Hash | GenVM Result | Consensus Result |
| --- | --- | --- | --- | --- |
| 1 | `(construct...)` [Deploy] | [`0x6b2eb95e5026890d233a7d610cb025bc51206324ee9363d114988851884a24a8`](https://explorer-studio.genlayer.com/tx/0x6b2eb95e5026890d233a7d610cb025bc51206324ee9363d114988851884a24a8) | `SUCCESS` | `Accepted` |
| 2 | `create_policy` | [`0x6d12d32944aa53aaf900918547d7549cb812e78b836dc710854b1792719a8439`](https://explorer-studio.genlayer.com/tx/0x6d12d32944aa53aaf900918547d7549cb812e78b836dc710854b1792719a8439) | `SUCCESS` | `Accepted` |
| 3 | `open_incident` | [`0xd53f3e2ba0911d7a039905546d1e7677890bcb359f6e351bd15e4fbc9fc1950c`](https://explorer-studio.genlayer.com/tx/0xd53f3e2ba0911d7a039905546d1e7677890bcb359f6e351bd15e4fbc9fc1950c) | `SUCCESS` | `Accepted` |
| 4 | `submit_observation` | [`0xa27a342189251cd161bd5fedcc83e097f0d6f311a0fa5e3f1f90eca7e21ed9c6`](https://explorer-studio.genlayer.com/tx/0xa27a342189251cd161bd5fedcc83e097f0d6f311a0fa5e3f1f90eca7e21ed9c6) | `SUCCESS` | `Accepted` |
| 5 | `attest_observation` | [`0xe50a7ed5c51eff0f0c3c8a026333c23104872ab872dfadeda23ae45074ca1d39`](https://explorer-studio.genlayer.com/tx/0xe50a7ed5c51eff0f0c3c8a026333c23104872ab872dfadeda23ae45074ca1d39) | `SUCCESS` | `Accepted` |
| 6 | `close_observation_intake` | [`0xd9ad6ad5a6a50103c99e5805e43b5c6ae4d0000923caa7cd99ac0a6d1d06f076`](https://explorer-studio.genlayer.com/tx/0xd9ad6ad5a6a50103c99e5805e43b5c6ae4d0000923caa7cd99ac0a6d1d06f076) | `SUCCESS` | `Accepted` |
| 7 | `settle_incident` | [`0x41c0449199a150dbb614d680c751741e8612e2fb355690311595e2335406052e`](https://explorer-studio.genlayer.com/tx/0x41c0449199a150dbb614d680c751741e8612e2fb355690311595e2335406052e) | `SUCCESS` | `Accepted` |

## Evidence Files

- [`deployed_address.txt`](file:///d:/Genlayer%20Dino/AttestedSLAIncidentResolver/evidence/deployed_address.txt): Raw deployed contract address.
