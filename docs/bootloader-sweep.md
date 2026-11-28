# ULX5M-GS SERV bootloader timing sweep (GitHub Actions)

The current workflow `.github/workflows/ulx5m-bootloader-seed-sweep.yml`
(**ULX5M-GS SERV bootloader seed sweep**) is separate from the Hazard3 FPGA
seed sweep. Run it manually on the desired branch. Each seed performs a full
canonical Makefile build and qualification, including both 25 MHz and 48 MHz
clock domains, packing and final-image checks. It does not program hardware.
Use the same OSS CAD Suite snapshot for synthesis and routing.

| Input | Default | Choices |
| --- | --- | --- |
| `seed_first` | `1` | — |
| `seed_count` | `512` | — |
| `max_parallel` | `20` | `4`, `8`, `12`, `20` |
| `seeds_per_job` | `4` | `1`, `2`, `4`, `5`, `10` |
| `retain_bitstreams` | `false` | `false`, `true` |
| `oss_cad_suite_version` | `2026-07-20` | — |
| `ulx5m_heap_beta` | `0.6` | `0.4`, `0.5`, `0.6`, `0.7`, `0.8` |
| `timeout_seconds` | `540` | `180`, `300`, `540`, `600`, `900` |
| `nextpnr_extra_args` | — | — |

`seed_first` is positive; `seed_count` is 1–512. The matrix may contain at
most 256 jobs. `retain_bitstreams=false` retains each group's best qualified
image, rather than every qualified image. `timeout_seconds` covers a complete
build and qualification for one seed. `nextpnr_extra_args` is optional and
should be recorded with experimental results.

Run local commands from Ubuntu/WSL Bash, with the matching toolchain installed:

```bash
cd bootloader-serv
make -f Makefile.ulx5m-gs build SEED=160
make -f Makefile.ulx5m-gs qualify SEED=160
```

The live collector and final ranking report complete coverage; missing groups
must not be interpreted as timing failures or silently discarded. Available
partial results are preserved and an incomplete sweep fails. The collector
terminates after ranking finishes even if an artifact is absent. Zero qualified
images is not hardware qualification; inspect the final results, not only the
workflow status. The separate `ulx5m-serv-tests.yml` regression workflow checks
software, RTL and synthesis without routing or hardware operation.

Keep the known-good hardware-tested bitstream and provenance separate from
experimental sweep outputs. Timing and image qualification do not establish
USB/DFU operation, flash programming, or autonomous boot on hardware.
