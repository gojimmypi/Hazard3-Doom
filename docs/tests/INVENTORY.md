# Hazard3-Doom Inventory

This manifest identifies every Git-tracked file under `docs/tests/`,
except the generated `INVENTORY.*` manifest files themselves.
Ignored and untracked local files are intentionally not inventoried.

It is intended to support integrity verification, reproducibility, release
auditing, and exact identification of tracked artifacts. A hash identifies
the bytes in a file; it does not by itself establish provenance or intent.

Project version: v0.2.1

Git source: current index (`git ls-files --cached`)

Files inventoried: 7

Total bytes: 85321

## Verification

```bash
(cd docs/tests && sha256sum -c INVENTORY.sha256)
```

The `component` column is an identification aid. Any entry marked `REVIEW`
should be identified before a public release.

| Path | Bytes | SHA-256 | Component | Kind |
|---|---:|---|---|---|
| `browser_presentation.py` | 35389 | `8f1567f0a456e7c03d3c655efa7af607f210ccebecc737a1f847af106bb6e67d` | REVIEW | File |
| `test_glossary.py` | 8223 | `814d8e92c86f82e3a265a56669c0602d6748b8295036ef843864694f570eef95` | REVIEW | File |
| `test_language_imports.py` | 2183 | `c01c68111bdcdbea99fced220ab97a12965a4290a7ce77a3f63889ae3fb92565` | REVIEW | File |
| `test_presentation.py` | 5024 | `cdbf2a31a3ac915e327c8c985cddeb83771c2d759b9d4195ea065b9904ae41b3` | REVIEW | File |
| `test_preview_docs.py` | 2520 | `8ba64f3e5dd07cb929aeed4f78fb21b8c93a0a7ab5880032d680d001ee4b57c4` | REVIEW | File |
| `test_whats_new.py` | 11812 | `e2787bc5d081b6c2e360991d2a3bdea040417c113184e72b9b3abd3304182081` | REVIEW | File |
| `whats_new_baseline.json` | 20170 | `818eeb67183be754e78a9c32423e10fdba232dafd4c48afc99126a8e90c3e576` | REVIEW | File |
