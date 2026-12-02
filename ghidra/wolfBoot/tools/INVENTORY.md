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

Total bytes: 43603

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
| `extract-keystore-public-key.py` | 2939 | `97ffc98c1a974b52ff82b51c51e005ba303e1945b90ddbaf07f7303a34f8c2f7` | REVIEW | Python script |
| `inspect-wolfboot.ps1` | 2904 | `b29e0bab539faa5c8a14a0debf7d5d16769a3bf50a597ef31d3f6b798875bd6e` | REVIEW | File |
| `inspect-wolfboot.sh` | 1869 | `2d39917f6877b7f5a2097917e2ad3f0ad9586cd7e818f5001900a4bfd0872933` | REVIEW | Shell script |
| `rebuild.ps1` | 4411 | `8458e83400125b650c0d2860dd6aa91e7a0e1604ad98dd7e48ee61e906c345eb` | REVIEW | File |
| `test-headless.ps1` | 10730 | `1c117449e7f95df7709e13b4c92c804438ee35ec7a47f2b8a6a8b96c539377b7` | REVIEW | File |
| `test-headless.sh` | 10334 | `6f9dafd187ee8ba0c970f5b364c55b74a8ec16a6f3e5e229b774001eba54e9d7` | REVIEW | Shell script |
| `test-parser.ps1` | 1938 | `dd04cab8711dee46df51c1493d59a18b05a9b3b9276451fd0bcef108c6db9911` | REVIEW | File |
| `test-parser.sh` | 1523 | `4c4f69368c6402b28dc49567e4399925cb4e23c85faba7fb64851a982a6bb14e` | REVIEW | Shell script |
