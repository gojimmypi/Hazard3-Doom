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

Total bytes: 117393

## Verification

```bash
(cd docs/tests && sha256sum -c INVENTORY.sha256)
```

The `component` column is an identification aid. Any entry marked `REVIEW`
should be identified before a public release.

| Path | Bytes | SHA-256 | Component | Kind |
|---|---:|---|---|---|
| `browser_presentation.py` | 47258 | `8b4bfdfc2be59c85b77d2c1e121e73e7d7ed83f87b0d0950de2c68a4679c538a` | REVIEW | File |
| `test_glossary.py` | 8223 | `814d8e92c86f82e3a265a56669c0602d6748b8295036ef843864694f570eef95` | REVIEW | File |
| `test_language_imports.py` | 2183 | `c01c68111bdcdbea99fced220ab97a12965a4290a7ce77a3f63889ae3fb92565` | REVIEW | File |
| `test_presentation.py` | 23631 | `c811b4967fb22c461fa63cfe954445a76b3c5632fee2846b99792252dd2e8b9f` | REVIEW | File |
| `test_preview_docs.py` | 4116 | `2a538b6d64d758d21a04c7b6a2f0b1e7e6dcf5e821f44ff03d3c285408d23dbd` | REVIEW | File |
| `test_whats_new.py` | 11812 | `e2787bc5d081b6c2e360991d2a3bdea040417c113184e72b9b3abd3304182081` | REVIEW | File |
| `whats_new_baseline.json` | 20170 | `818eeb67183be754e78a9c32423e10fdba232dafd4c48afc99126a8e90c3e576` | REVIEW | File |
