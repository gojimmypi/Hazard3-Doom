# Hazard3-Doom Inventory

This manifest identifies every Git-tracked file under `ghidra/wolfBoot/tools/`,
except the generated `INVENTORY.*` manifest files themselves.
Ignored and untracked local files are intentionally not inventoried.

It is intended to support integrity verification, reproducibility, release
auditing, and exact identification of tracked artifacts. A hash identifies
the bytes in a file; it does not by itself establish provenance or intent.

Project version: v0.2.1

Git source: current index (`git ls-files --cached`)

Files inventoried: 16

Total bytes: 101462

## Verification

```bash
(cd ghidra/wolfBoot/tools && sha256sum -c INVENTORY.sha256)
```

The `component` column is an identification aid. Any entry marked `REVIEW`
should be identified before a public release.

| Path | Bytes | SHA-256 | Component | Kind |
|---|---:|---|---|---|
| `README.md` | 2521 | `3def983dc1064545a4c276540617c966f63dc30b0eeecdd30739e69d651aa897` | REVIEW | Markdown documentation |
| `extension-status.ps1` | 6816 | `d733451e52d85822373c44d1f104756b323a170f27b884f806be1b1ac8ea20b2` | REVIEW | File |
| `extract-keystore-public-key.py` | 2939 | `97ffc98c1a974b52ff82b51c51e005ba303e1945b90ddbaf07f7303a34f8c2f7` | REVIEW | File |
| `ghidra-defaults.conf` | 729 | `0e12f7307254a23fc702439797d16412cd124b3ab191949ab0fc31535aee387c` | REVIEW | File |
| `ghidra-environment.ps1` | 7527 | `38c77ee08a47de4d3debc27160c763256a641520dd8a32b9a791662f366fedd3` | REVIEW | File |
| `ghidra-environment.sh` | 6498 | `724dd174e3528b92c98f3477bd99de0c2d527ded24ddb3c257d1ad9c68ecfa65` | REVIEW | Shell script |
| `inspect-wolfboot.ps1` | 3508 | `82514ef1534bbaa2ca48784d10aaa0ed13b50ed8b7c3fb22b6508e0f94626fa3` | REVIEW | File |
| `inspect-wolfboot.sh` | 2473 | `0ea40f87aa707079f8bfbf1453ef6f6c7466a2f3b95d70434dcb2ffd3a6c4e0f` | REVIEW | Shell script |
| `rebuild.ps1` | 4715 | `e76c61f685ab40b6c1e1e8d75638dc9d0da92327e7596856e6ec144e0b4bd0ec` | REVIEW | File |
| `rebuild.sh` | 3566 | `e4a00a59d7f7b2127ddd0ea8c7332938811d5a125aa5a16b0acb312939e9940c` | REVIEW | Shell script |
| `test-gradle-native-access.ps1` | 4319 | `288ccee59e5a178e59f1fffe54cdf5d86cfbf0702bd390a48df728e7d4227ed9` | REVIEW | File |
| `test-gradle-native-access.sh` | 2710 | `76eb12d31d8d98921f972e35d092b54a0ac948c0be50328dbf68861023478d15` | REVIEW | Shell script |
| `test-headless.ps1` | 27250 | `1d11753bc6bf0f51b836882c4aff7fbfedfee76b83523118d219e3aa67f96a83` | REVIEW | File |
| `test-headless.sh` | 22430 | `350c2efa8a557f01f6260a0ffefd925840c17f9f9e277b6ef98aa369d02c7b3d` | REVIEW | Shell script |
| `test-parser.ps1` | 1938 | `dd04cab8711dee46df51c1493d59a18b05a9b3b9276451fd0bcef108c6db9911` | REVIEW | File |
| `test-parser.sh` | 1523 | `4c4f69368c6402b28dc49567e4399925cb4e23c85faba7fb64851a982a6bb14e` | REVIEW | Shell script |
