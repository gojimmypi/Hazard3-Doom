# Hazard3-Doom Inventory

This manifest identifies every Git-tracked file under `ghidra/wolfBoot/tools/`,
except the generated `INVENTORY.*` manifest files themselves.
Ignored and untracked local files are intentionally not inventoried.

It is intended to support integrity verification, reproducibility, release
auditing, and exact identification of tracked artifacts. A hash identifies
the bytes in a file; it does not by itself establish provenance or intent.

Project version: v0.2.1

Git source: current index (`git ls-files --cached`)

Files inventoried: 10

Total bytes: 55270

## Verification

```bash
(cd ghidra/wolfBoot/tools && sha256sum -c INVENTORY.sha256)
```

The `component` column is an identification aid. Any entry marked `REVIEW`
should be identified before a public release.

| Path | Bytes | SHA-256 | Component | Kind |
|---|---:|---|---|---|
| `README.md` | 221 | `2978946f0a745c8cd5f981a666f663500feafe880b89995d1c1ac57fa392660d` | REVIEW | Markdown documentation |
| `extension-status.ps1` | 6734 | `7f111bad9e771ca0ec282b6a895aa981a87c412f7ef0658675c7d22b577103fe` | REVIEW | File |
| `extract-keystore-public-key.py` | 2939 | `97ffc98c1a974b52ff82b51c51e005ba303e1945b90ddbaf07f7303a34f8c2f7` | REVIEW | File |
| `inspect-wolfboot.ps1` | 3160 | `a02f2a1f3334910a1a71bb91f64243015cf3d24824d6f4f7c963075b5b91b636` | REVIEW | File |
| `inspect-wolfboot.sh` | 2125 | `2f815393940252ca716561cf27c117ad401617834b2d8c019d209cb515c3b97a` | REVIEW | Shell script |
| `rebuild.ps1` | 4506 | `0ae4fb56a2e48d4aa443a2c24054cf9bb352d52b7e55e398782bbc72325c8bb5` | REVIEW | File |
| `test-headless.ps1` | 17139 | `0b700cf68a1725e4a4e68c412e7ebcf14c04aa557c38c1173afbe18b87e86d6d` | REVIEW | File |
| `test-headless.sh` | 14985 | `a2d2a5b740b7e45050e9eb49e16d015eea0b2b034f832b01df0f33b198e6162b` | REVIEW | Shell script |
| `test-parser.ps1` | 1938 | `dd04cab8711dee46df51c1493d59a18b05a9b3b9276451fd0bcef108c6db9911` | REVIEW | File |
| `test-parser.sh` | 1523 | `4c4f69368c6402b28dc49567e4399925cb4e23c85faba7fb64851a982a6bb14e` | REVIEW | Shell script |
