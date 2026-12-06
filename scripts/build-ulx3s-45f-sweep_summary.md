# ulx3s-45f seed sweep summary

## OSS CAD Suite 2026-12-05

From: https://github.com/gojimmypi/Hazard3-Doom/actions/runs/47555003575

Default routing settings: `scripts/ecp5-board-defaults.sh`.

## Generated ulx3s-45f seed sweep summary

- Synthesis duration: 0:27 (27 seconds)
- Seeds expected: 260
- Routes completed: 260
- Timed-out seeds: 0
- TIMEOUT seed values: none
- Timing-passing seeds: 134
- PASS seed values: 2, 10, 11, 12, 16, 18, 21, 22, 23, 24, 25, 26, 32, 34, 35, 36, 40, 44, 46, 48, 49, 50, 51, 53, 54, 55, 56, 57, 59, 60, 61, 62, 66, 67, 68, 69, 70, 74, 76, 77, 78, 82, 83, 84, 85, 87, 88, 90, 91, 92, 93, 97, 99, 100, 102, 104, 105, 108, 109, 110, 111, 112, 116, 117, 119, 120, 123, 124, 126, 127, 128, 129, 131, 132, 133, 137, 138, 139, 143, 145, 147, 149, 151, 152, 154, 156, 160, 163, 165, 166, 167, 169, 171, 173, 175, 178, 181, 182, 184, 185, 188, 192, 195, 196, 199, 201, 205, 207, 208, 212, 213, 216, 217, 218, 220, 224, 225, 228, 229, 231, 234, 237, 238, 241, 242, 248, 251, 252, 253, 254, 255, 256, 257, 258
- Best combined-margin PASS seed: 23
- Fastest timing-passing seed: 82
- Completed routes with timing failure: 126
- Route/tool failures: 0
- Missing seed results: 0

## Recommended seeds

Preferred worst-clock margin: 10% (selection policy, not a timing requirement).

A CI/default seed favors short routing time while meeting the preferred margin.
Only timing-passing seeds are considered. If none meets the margin preference,
the highest-margin passing seed is reported as a fallback.

| Selection | Seed | Limiting clock | Worst ratio | Margin | Route time |
| :--- | ---: | :--- | ---: | ---: | ---: |
| Recommended CI/default | 23 | clk_sys | 1.061x | 6.1% | 1:09 |
| Highest timing margin | 23 | clk_sys | 1.061x | 6.1% | 1:09 |
| Fastest timing PASS | 82 | clk_sys | 1.016x | 1.6% | 0:34 |
| Fastest PASS with >= 10% margin | none | - | - | - | - |

No timing-passing seed met the preferred margin; the recommendation is a fallback.

## Required clocks


Frozen netlist SHA-256: `09a5c69d97f3231b21b7349691e1a431631f13ab1274898b9beef417fdd22475`
- clk_sys: 40.00 MHz
- video pixel: 50.00 MHz
- TMDS x5: 250.00 MHz

## Per-clock closure

- clk_sys: 159/260
- video pixel: 260/260
- TMDS x5: 212/260

## Workflow configuration

- experiment_init_target_mhz: 25.00
- experiment_litedram_target_mhz: 60.01
- experiment_sys_target_mhz: board-default
- experiment_tmds_target_mhz: board-default
- experiment_video_target_mhz: board-default
- git_sha: 104a32d67872a7055154556fef28a03e8b7fd5bb
- hdmi_output_resolution: 1024x600
- heap_critexp: 2
- heap_timingweight: 10
- max_parallel: 4
- netlist: build/fpga_ulx3s_45f.json
- nextpnr_extra_args: (none)
- nextpnr_version: "nextpnr-ecp5" -- Next Generation Place and Route (Version nextpnr-0.11.1-146-gff473630)
- packer_name: ecppack
- packer_sha256: 3485a54d9015b8f08a6ed1c22155ddc9b8b2d1f210997dd1c9a7c7e95ce86aec
- placer: heap
- retain_bitstreams: false
- route_constraint: third_party/Hazard3/example_soc/synth/fpga_ulx3s.lpf
- route_kill_after_seconds: 30
- route_oss_cad_suite_version: 2026-12-05
- route_timeout_seconds: 7200
- router: router1
- router2_alt_weights: false
- seed_first: 1
- seed_kill_after_seconds: 30
- seed_last: 260
- seed_timeout_seconds: 7600
- seeds_per_job: 2
- sweep_dir: build/ulx3s-45f-seed-sweep/32m
- synth_oss_cad_suite_version: 2026-12-05
- target: ulx3s-45f
- timing_constraint: (none)
- tmg_ripup: false
- ulx3s_12f_memory_profile: 32m
- ulx3s_85f_cache_addr_pipeline: 0
- ulx3s_85f_cache_tag_pipeline: 0
- ulx3s_85f_extended_modes: 0
- ulx3s_85f_registered_read_hits: 0
- ulx3s_85f_sram_dual_port_rw: 0
- ulx3s_85f_sram_write_buffer: 1
- ulx3s_85f_tag_ram_mode: 0
- ulx4m_litedram_cpu: serv
- ulx4m_sys_clk_mhz: 40
- ulx5m_heap_beta: 0.6
- ulx5m_sys_clk_mhz: 12
- yosys_version: Yosys 0.71+207 (git sha1 1813f7b2b, Release, Clang /usr/bin/clang++ 21.1.8)

## Closest to full timing closure

| Seed | Result | clk_sys | video pixel | TMDS x5 | Limiting | Worst ratio | Route time |
| ---: | :---: | ---: | ---: | ---: | :--- | ---: | ---: |
| 23 | PASS | 42.44 | 92.61 | 283.37 | clk_sys_mhz | 1.061x | 1:09 |
| 56 | PASS | 42.26 | 92.51 | 273.82 | clk_sys_mhz | 1.056x | 1:09 |
| 57 | PASS | 42.07 | 88.83 | 272.11 | clk_sys_mhz | 1.052x | 1:15 |
| 117 | PASS | 42.07 | 95.31 | 269.83 | clk_sys_mhz | 1.052x | 0:46 |
| 18 | PASS | 42.04 | 86.63 | 272.93 | clk_sys_mhz | 1.051x | 0:57 |
| 218 | PASS | 42.02 | 96.48 | 283.37 | clk_sys_mhz | 1.050x | 0:48 |
| 50 | PASS | 41.90 | 88.14 | 269.18 | clk_sys_mhz | 1.048x | 0:58 |
| 44 | PASS | 41.84 | 94.95 | 269.61 | clk_sys_mhz | 1.046x | 1:07 |
| 252 | PASS | 41.79 | 98.72 | 288.77 | clk_sys_mhz | 1.045x | 0:58 |
| 237 | PASS | 41.77 | 94.28 | 274.57 | clk_sys_mhz | 1.044x | 1:00 |
| 212 | PASS | 41.74 | 89.08 | 279.10 | clk_sys_mhz | 1.044x | 1:13 |
| 175 | PASS | 41.73 | 91.96 | 285.55 | clk_sys_mhz | 1.043x | 0:58 |
| 216 | PASS | 41.72 | 91.77 | 315.66 | clk_sys_mhz | 1.043x | 0:53 |
| 255 | PASS | 41.68 | 90.28 | 282.09 | clk_sys_mhz | 1.042x | 0:42 |
| 154 | PASS | 41.95 | 90.64 | 260.21 | clk_tmds_mhz | 1.041x | 0:56 |
| 192 | PASS | 41.60 | 93.93 | 281.21 | clk_sys_mhz | 1.040x | 1:04 |
| 60 | PASS | 41.55 | 94.25 | 328.08 | clk_sys_mhz | 1.039x | 0:58 |
| 156 | PASS | 41.54 | 98.63 | 276.01 | clk_sys_mhz | 1.038x | 0:44 |
| 129 | PASS | 41.48 | 93.06 | 260.82 | clk_sys_mhz | 1.037x | 0:49 |
| 124 | PASS | 41.47 | 90.12 | 290.28 | clk_sys_mhz | 1.037x | 0:58 |

## Timing-passing seeds by combined margin

| Seed | Result | clk_sys | video pixel | TMDS x5 | Limiting | Worst ratio | Route time |
| ---: | :---: | ---: | ---: | ---: | :--- | ---: | ---: |
| 23 | PASS | 42.44 | 92.61 | 283.37 | clk_sys_mhz | 1.061x | 1:09 |
| 56 | PASS | 42.26 | 92.51 | 273.82 | clk_sys_mhz | 1.056x | 1:09 |
| 57 | PASS | 42.07 | 88.83 | 272.11 | clk_sys_mhz | 1.052x | 1:15 |
| 117 | PASS | 42.07 | 95.31 | 269.83 | clk_sys_mhz | 1.052x | 0:46 |
| 18 | PASS | 42.04 | 86.63 | 272.93 | clk_sys_mhz | 1.051x | 0:57 |
| 218 | PASS | 42.02 | 96.48 | 283.37 | clk_sys_mhz | 1.050x | 0:48 |
| 50 | PASS | 41.90 | 88.14 | 269.18 | clk_sys_mhz | 1.048x | 0:58 |
| 44 | PASS | 41.84 | 94.95 | 269.61 | clk_sys_mhz | 1.046x | 1:07 |
| 252 | PASS | 41.79 | 98.72 | 288.77 | clk_sys_mhz | 1.045x | 0:58 |
| 237 | PASS | 41.77 | 94.28 | 274.57 | clk_sys_mhz | 1.044x | 1:00 |
| 212 | PASS | 41.74 | 89.08 | 279.10 | clk_sys_mhz | 1.044x | 1:13 |
| 175 | PASS | 41.73 | 91.96 | 285.55 | clk_sys_mhz | 1.043x | 0:58 |
| 216 | PASS | 41.72 | 91.77 | 315.66 | clk_sys_mhz | 1.043x | 0:53 |
| 255 | PASS | 41.68 | 90.28 | 282.09 | clk_sys_mhz | 1.042x | 0:42 |
| 154 | PASS | 41.95 | 90.64 | 260.21 | clk_tmds_mhz | 1.041x | 0:56 |
| 192 | PASS | 41.60 | 93.93 | 281.21 | clk_sys_mhz | 1.040x | 1:04 |
| 60 | PASS | 41.55 | 94.25 | 328.08 | clk_sys_mhz | 1.039x | 0:58 |
| 156 | PASS | 41.54 | 98.63 | 276.01 | clk_sys_mhz | 1.038x | 0:44 |
| 129 | PASS | 41.48 | 93.06 | 260.82 | clk_sys_mhz | 1.037x | 0:49 |
| 124 | PASS | 41.47 | 90.12 | 290.28 | clk_sys_mhz | 1.037x | 0:58 |

## Fastest timing-passing seeds

| Seed | Result | clk_sys | video pixel | TMDS x5 | Limiting | Worst ratio | Route time |
| ---: | :---: | ---: | ---: | ---: | :--- | ---: | ---: |
| 82 | PASS | 40.63 | 89.57 | 289.69 | clk_sys_mhz | 1.016x | 0:34 |
| 229 | PASS | 40.21 | 96.47 | 295.42 | clk_sys_mhz | 1.005x | 0:34 |
| 83 | PASS | 41.33 | 89.68 | 276.85 | clk_sys_mhz | 1.033x | 0:36 |
| 88 | PASS | 40.12 | 90.64 | 282.49 | clk_sys_mhz | 1.003x | 0:37 |
| 105 | PASS | 40.85 | 91.77 | 254.97 | clk_tmds_mhz | 1.020x | 0:38 |
| 112 | PASS | 40.00 | 94.10 | 274.57 | clk_sys_mhz | 1.000x | 0:38 |
| 241 | PASS | 40.97 | 95.97 | 297.62 | clk_sys_mhz | 1.024x | 0:38 |
| 248 | PASS | 40.79 | 97.41 | 284.01 | clk_sys_mhz | 1.020x | 0:39 |
| 188 | PASS | 40.23 | 92.67 | 253.16 | clk_sys_mhz | 1.006x | 0:40 |
| 225 | PASS | 40.87 | 93.89 | 304.23 | clk_sys_mhz | 1.022x | 0:40 |
| 228 | PASS | 40.05 | 96.13 | 277.39 | clk_sys_mhz | 1.001x | 0:40 |
| 147 | PASS | 40.14 | 97.59 | 253.23 | clk_sys_mhz | 1.004x | 0:41 |
| 185 | PASS | 41.35 | 89.29 | 281.77 | clk_sys_mhz | 1.034x | 0:41 |
| 207 | PASS | 40.51 | 89.37 | 265.04 | clk_sys_mhz | 1.013x | 0:41 |
| 224 | PASS | 40.08 | 95.03 | 257.67 | clk_sys_mhz | 1.002x | 0:41 |
| 184 | PASS | 41.40 | 94.13 | 298.51 | clk_sys_mhz | 1.035x | 0:42 |
| 254 | PASS | 40.66 | 93.24 | 267.59 | clk_sys_mhz | 1.016x | 0:42 |
| 255 | PASS | 41.68 | 90.28 | 282.09 | clk_sys_mhz | 1.042x | 0:42 |
| 85 | PASS | 41.31 | 94.11 | 302.66 | clk_sys_mhz | 1.033x | 0:43 |
| 110 | PASS | 40.36 | 96.65 | 275.56 | clk_sys_mhz | 1.009x | 0:43 |

The complete per-seed data is in `summary.csv`. Timing PASS/FAIL is
recomputed from the required clocks in the frozen sweep metadata.
`toolchain-performance.csv` records distributions and run provenance for comparison.
