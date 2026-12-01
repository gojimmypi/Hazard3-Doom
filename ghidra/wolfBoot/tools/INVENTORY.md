# Hazard3-Doom Inventory

This manifest identifies every Git-tracked file under `ghidra/wolfBoot/tools/`,
except the generated `INVENTORY.*` manifest files themselves.
Ignored and untracked local files are intentionally not inventoried.

It is intended to support integrity verification, reproducibility, release
auditing, and exact identification of tracked artifacts. A hash identifies
the bytes in a file; it does not by itself establish provenance or intent.

Project version: v0.2.1

Git source: current index (`git ls-files --cached`)

Files inventoried: 9

Total bytes: 34832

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
| `inspect-wolfboot.ps1` | 2792 | `dd90b1fb1e163ea3cd9c6742ea543c4f5a9f4c8006aef30e465509c845398cd5` | REVIEW | File |
| `inspect-wolfboot.sh` | 1766 | `6f69a244b100faf586c1f011c178d5eb8e5999ceae857b684ce7e658dde8519c` | REVIEW | Shell script |
| `rebuild.ps1` | 4411 | `8458e83400125b650c0d2860dd6aa91e7a0e1604ad98dd7e48ee61e906c345eb` | REVIEW | File |
| `test-headless.ps1` | 7629 | `257e0de716ec8164dde030a620ad5e17de1e221201e4cb7571aebdbab691eb6a` | REVIEW | File |
| `test-headless.sh` | 7818 | `2076663548dabd256f715040c20cbb9c2d6f494aa78dc331c0b9c2b9bed75950` | REVIEW | Shell script |
| `test-parser.ps1` | 1938 | `dd04cab8711dee46df51c1493d59a18b05a9b3b9276451fd0bcef108c6db9911` | REVIEW | File |
| `test-parser.sh` | 1523 | `4c4f69368c6402b28dc49567e4399925cb4e23c85faba7fb64851a982a6bb14e` | REVIEW | Shell script |
