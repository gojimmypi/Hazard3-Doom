# Hazard3-Doom Inventory

This manifest identifies every Git-tracked file under `bootloader-serv/tests/`,
except the generated `INVENTORY.*` manifest files themselves.
Ignored and untracked local files are intentionally not inventoried.

It is intended to support integrity verification, reproducibility, release
auditing, and exact identification of tracked artifacts. A hash identifies
the bytes in a file; it does not by itself establish provenance or intent.

Project version: v0.2.1

Git source: current index (`git ls-files --cached`)

Files inventoried: 27

Total bytes: 237458

## Verification

```bash
(cd bootloader-serv/tests && sha256sum -c INVENTORY.sha256)
```

The `component` column is an identification aid. Any entry marked `REVIEW`
should be identified before a public release.

| Path | Bytes | SHA-256 | Component | Kind |
|---|---:|---|---|---|
| `bootstrap-ulx5m-cfg-cmd.py` | 2006 | `7ae69665ed6fb48ef1e9e940cf4caf3d08137de32f216f16f415dd730bad58da` | REVIEW | File |
| `cfgcmd_codec.py` | 4040 | `4867f90a1b1bd185d29434af26b72f242459bf936a54a9180ebcc6522f178e40` | REVIEW | File |
| `derive-ulx5m-cfg-cmd.py` | 2259 | `a0a6cf084a6bd2f9916822554ea42e47fbb7b374d0d5fed121a3be7688cb41a5` | REVIEW | File |
| `qualify-ulx5m-bootloader.py` | 4960 | `86e58536e5d594fc7fb01ee20b4fe9235b7c2ec4187de244acbe0ea329af0a3d` | REVIEW | File |
| `tb_ulx5m_btn2_boot_select.v` | 2110 | `df87d910d7da6b7e3b3289e325d57efc2c4520d6f0274e21cc74cb5060ae59c8` | REVIEW | File |
| `tb_ulx5m_cfg_autoboot_25.v` | 3069 | `e8cff18f9fb80b54aca466337961d90f7aaa364b88809f68eb6a93b07aa83e41` | REVIEW | File |
| `tb_ulx5m_cfg_return.v` | 3142 | `81890acba8e0d7eb02cf3667001e4a52e6aa4c582c6c49eafaf5c582d3623745` | REVIEW | File |
| `tb_ulx5m_dfu_entry_window.v` | 2455 | `8bd371154b9c4a5ca6ef8f54200c1baee867ac5121b31d10c4929c176b28bc1a` | REVIEW | File |
| `tb_ulx5m_gs_secondary.v` | 791 | `568f4a04808fcdc6a52ac9f53a132dd2810984f7da0e6e952f8f738f54bcdd38` | REVIEW | File |
| `tb_ulx5m_normal_boot_reset.v` | 1779 | `8dfd1c56369638c2ca3d0252460ae1ce9a0dd8335b7f3352e1d0b3d7e3d746e3` | REVIEW | File |
| `test-ulx5m-dfu-runtime.c` | 4228 | `5479d7de8da7118291c70fe0d91f896bcf20d9ade84087be5d87e4450412213b` | REVIEW | File |
| `test-ulx5m-ep0-recovery.c` | 2687 | `fb0307849f9248f81132bf172c2647f417b71af7226b2ab58e4a96be27f21e43` | REVIEW | File |
| `test-ulx5m-primary-maintenance.c` | 5490 | `3fe819acac54253faa528ea835b6c03eb93f544c8c3ec5b72005c827ffc66736` | REVIEW | File |
| `test-ulx5m-recover-secondary.py` | 683 | `4879c244f495e87a8bbee1bcc48a3ba70efaab04f59bc6a479d0fa23c5bfbc5f` | REVIEW | File |
| `test-ulx5m-serv-at25ql321-chain.c` | 20317 | `4680001fcd63d7315560a12819e23e5dd78e1b23b89cec463a5666cad64ee2e3` | REVIEW | File |
| `test-ulx5m-serv-at25ql321-protected.c` | 1062 | `929ce293f3db9e0e9a2cf9d68f2d11ef4dea15f955c3745570b5e12f432ba918` | REVIEW | File |
| `test-ulx5m-serv-at25ql321.c` | 3562 | `b4019f4ac6d43b63c19980da2ed15c6259614602f161094b4bfec5627914408b` | REVIEW | File |
| `test-ulx5m-serv-flash-program-protected.c` | 1606 | `69d6dc7de59ab1690798a977aebaea51e1d97237e0015e698301f346bd2d5163` | REVIEW | File |
| `test_ulx5m_bootloader.py` | 52620 | `2d7d1968a8da544eeb44b1a97c29c50b3cc091dac63a149b95b9c052a8862f3b` | REVIEW | File |
| `test_ulx5m_runtime.py` | 17601 | `c9d27dbb43948794613f9e4ee792042035e91989a79075577c0aa4b33680ca9c` | REVIEW | File |
| `ulx5m-at25ql321-mock.c` | 4371 | `d78b34368777ff93f8b3da1902b67cdc0aa3240aea2d70fbb64413aee5d13cb3` | REVIEW | File |
| `ulx5m-at25ql321-mock.h` | 799 | `696efd553b06cd9f6188b7d0d37b86850d788e78657a9ffdde6cfa0205f50aeb` | REVIEW | File |
| `ulx5m_acceptance.py` | 24281 | `b219d07b4c26eb6394a6c562a597069dffd5a3c0f91e0741ff977aa75feca412` | REVIEW | File |
| `ulx5m_bootloader.py` | 17917 | `99244ee8c1ad3b77e255d720bfa6f272493c37ba1bd677c692a90d79702a471c` | REVIEW | File |
| `ulx5m_dfu_update.py` | 10425 | `bcf332af68eafca0e75032874c6dfc364dc393d9e05f6d3c6d426af5e3da38a1` | REVIEW | File |
| `ulx5m_flash_install.py` | 26644 | `88358d1c43155d037fb3ae8f26565d70ada408af1e69de2e9719eda6bafd20e0` | REVIEW | File |
| `ulx5m_runtime.py` | 16554 | `d11011ec5642d8379704b166713ff9d891641a46c2d5af96951996576f5604de` | REVIEW | File |
