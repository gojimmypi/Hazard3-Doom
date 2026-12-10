# Hazard3-Doom Inventory

This manifest identifies every Git-tracked file under `docs/tests/`,
except the generated `INVENTORY.*` manifest files themselves.
Ignored and untracked local files are intentionally not inventoried.

It is intended to support integrity verification, reproducibility, release
auditing, and exact identification of tracked artifacts. A hash identifies
the bytes in a file; it does not by itself establish provenance or intent.

Project version: v0.2.1

Git source: current index (`git ls-files --cached`)

Files inventoried: 8

Total bytes: 122857

## Verification

```bash
(cd docs/tests && sha256sum -c INVENTORY.sha256)
```

The `component` column is an identification aid. Any entry marked `REVIEW`
should be identified before a public release.

| Path | Bytes | SHA-256 | Component | Kind |
|---|---:|---|---|---|
| `browser_presentation.py` | 47581 | `c624a50d81e20b7fd0153fa7a40041ca6177d05d4eb23a1a699b05429b50c3ce` | REVIEW | File |
| `test_glossary.py` | 8375 | `303bd7d6e4df5810c0b5bdac6eecb148932fcee7735f02f4668d1191e939c3d8` | REVIEW | File |
| `test_language_imports.py` | 2335 | `b3117e3d8a19875024393af3cf5ff6cd7ca66cbfbf872a33663bac89d0835e44` | REVIEW | File |
| `test_presentation.py` | 23783 | `0d464a7427b22de9cd1d5287cacd1d84cf4dd65e831901205388bd876eb32f54` | REVIEW | File |
| `test_preview_docs.py` | 4268 | `78b5969d8e0935b8493c29f9e1d83096c0a5b08bbcd34f70c35c8c5107bf9fb9` | REVIEW | File |
| `test_readthedocs_runner.py` | 4381 | `504f1bb3476bbe09ee39d80888fa0c3b5e548b8ba17bec041daa148b599fc346` | REVIEW | File |
| `test_whats_new.py` | 11964 | `f14298d44a744ae8203b5d124319ee2f9b06fde14221e8c2bc6b9b781a2aa552` | REVIEW | File |
| `whats_new_baseline.json` | 20170 | `818eeb67183be754e78a9c32423e10fdba232dafd4c48afc99126a8e90c3e576` | REVIEW | File |
