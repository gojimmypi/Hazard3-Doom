# Hazard3-Doom Inventory

This manifest identifies every Git-tracked file under `renode/tools/`,
except the generated `INVENTORY.*` manifest files themselves.
Ignored and untracked local files are intentionally not inventoried.

It is intended to support integrity verification, reproducibility, release
auditing, and exact identification of tracked artifacts. A hash identifies
the bytes in a file; it does not by itself establish provenance or intent.

Project version: v0.2.1

Git source: current index (`git ls-files --cached`)

Files inventoried: 7

Total bytes: 12861

## Verification

```bash
(cd renode/tools && sha256sum -c INVENTORY.sha256)
```

The `component` column is an identification aid. Any entry marked `REVIEW`
should be identified before a public release.

| Path | Bytes | SHA-256 | Component | Kind |
|---|---:|---|---|---|
| `build-probes.sh` | 1764 | `8f4bf56d8f08effb17e131b5a72ccb0be3f155acaad70db1b026d02fe51acc15` | REVIEW | Shell script |
| `check-elf.py` | 2432 | `e96d12dbb00606b52aaaa667c16e1fbb84c1e94b0219799b7833f742652d9574` | REVIEW | File |
| `check-robot-results.py` | 1289 | `9db18676cd58373caf943b631d713a310ffc3a2836ac5012d3776637b34b95a3` | REVIEW | File |
| `test-crypto.sh` | 1717 | `bb5672ed6560e727c619c6443ebdca172ae147f12d846adde9c56bf9e4cfa85f` | REVIEW | Shell script |
| `test-environment.sh` | 1405 | `3b5c8e843a50f07c855f97bdeca2f8226e75df7e3ff444d92533fc01e219ea39` | REVIEW | Shell script |
| `test-renode.sh` | 2333 | `5ae6a3012d9bfb30607069b3062bd80ae62f475b24bb9e191fedf14fa8f57a3e` | REVIEW | Shell script |
| `test-reproducibility.sh` | 1921 | `f8f02e893ba520c3333eba887c49efe3023092ec02b70ce421256e2480ee1852` | REVIEW | Shell script |
