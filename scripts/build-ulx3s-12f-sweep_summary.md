# ulx3s-12f seed sweep summary

## OSS CAD Suite 2026-12-05

From: https://github.com/gojimmypi/Hazard3-Doom/actions/runs/47555000792

Default routing settings: `scripts/ecp5-board-defaults.sh`.

## Generated ulx3s-12f seed sweep summary

- Synthesis duration: 0:27 (27 seconds)
- Seeds expected: 260
- Routes completed: 260
- Timed-out seeds: 0
- TIMEOUT seed values: none
- Timing-passing seeds: 149
- PASS seed values: 1, 4, 5, 6, 7, 8, 15, 16, 17, 18, 19, 20, 21, 24, 25, 26, 27, 29, 31, 32, 33, 36, 40, 41, 42, 43, 44, 45, 46, 50, 52, 53, 54, 57, 58, 60, 62, 63, 64, 65, 66, 67, 69, 70, 72, 73, 76, 79, 80, 83, 84, 85, 88, 89, 90, 91, 92, 94, 95, 98, 99, 101, 102, 103, 104, 105, 107, 108, 111, 112, 115, 117, 120, 123, 126, 129, 131, 133, 134, 137, 140, 141, 142, 144, 145, 148, 152, 157, 158, 160, 162, 164, 165, 166, 169, 170, 173, 174, 175, 176, 177, 178, 179, 180, 181, 182, 183, 184, 185, 188, 189, 192, 193, 194, 197, 198, 199, 200, 201, 202, 203, 204, 205, 210, 211, 212, 214, 215, 216, 217, 218, 219, 220, 223, 225, 226, 228, 229, 230, 232, 235, 240, 244, 247, 250, 257, 258, 259, 260
- Best combined-margin PASS seed: 43
- Fastest timing-passing seed: 52
- Completed routes with timing failure: 111
- Route/tool failures: 0
- Missing seed results: 0

## Recommended seeds

Preferred worst-clock margin: 10% (selection policy, not a timing requirement).

A CI/default seed favors short routing time while meeting the preferred margin.
Only timing-passing seeds are considered. If none meets the margin preference,
the highest-margin passing seed is reported as a fallback.

| Selection | Seed | Limiting clock | Worst ratio | Margin | Route time |
| :--- | ---: | :--- | ---: | ---: | ---: |
| Recommended CI/default | 43 | clk_sys | 1.063x | 6.3% | 0:54 |
| Highest timing margin | 43 | clk_sys | 1.063x | 6.3% | 0:54 |
| Fastest timing PASS | 52 | clk_sys | 1.017x | 1.7% | 0:41 |
| Fastest PASS with >= 10% margin | none | - | - | - | - |

No timing-passing seed met the preferred margin; the recommendation is a fallback.

## Required clocks


Frozen netlist SHA-256: `09a5c69d97f3231b21b7349691e1a431631f13ab1274898b9beef417fdd22475`
- clk_sys: 40.00 MHz
- video pixel: 50.00 MHz
- TMDS x5: 250.00 MHz

## Per-clock closure

- clk_sys: 163/260
- video pixel: 260/260
- TMDS x5: 235/260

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
- netlist: build/fpga_ulx3s_12f.json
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
- sweep_dir: build/ulx3s-12f-seed-sweep/32m
- synth_oss_cad_suite_version: 2026-12-05
- target: ulx3s-12f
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
| 43 | PASS | 42.54 | 88.17 | 284.50 | clk_sys_mhz | 1.063x | 0:54 |
| 201 | PASS | 42.34 | 88.88 | 271.59 | clk_sys_mhz | 1.058x | 1:23 |
| 104 | PASS | 42.12 | 91.83 | 306.00 | clk_sys_mhz | 1.053x | 1:07 |
| 184 | PASS | 42.09 | 90.74 | 287.77 | clk_sys_mhz | 1.052x | 0:53 |
| 133 | PASS | 42.05 | 89.47 | 278.47 | clk_sys_mhz | 1.051x | 1:04 |
| 230 | PASS | 42.00 | 93.01 | 280.66 | clk_sys_mhz | 1.050x | 0:59 |
| 27 | PASS | 41.96 | 91.38 | 290.78 | clk_sys_mhz | 1.049x | 0:51 |
| 76 | PASS | 41.95 | 89.21 | 296.38 | clk_sys_mhz | 1.049x | 0:59 |
| 8 | PASS | 41.92 | 93.22 | 277.24 | clk_sys_mhz | 1.048x | 1:06 |
| 157 | PASS | 41.91 | 89.37 | 295.33 | clk_sys_mhz | 1.048x | 0:49 |
| 260 | PASS | 41.90 | 91.33 | 263.37 | clk_sys_mhz | 1.048x | 0:57 |
| 218 | PASS | 41.83 | 92.89 | 287.03 | clk_sys_mhz | 1.046x | 1:02 |
| 24 | PASS | 41.82 | 100.23 | 309.89 | clk_sys_mhz | 1.046x | 1:12 |
| 144 | PASS | 41.80 | 89.90 | 311.43 | clk_sys_mhz | 1.045x | 0:53 |
| 185 | PASS | 41.79 | 92.25 | 307.22 | clk_sys_mhz | 1.045x | 0:59 |
| 229 | PASS | 41.79 | 88.84 | 314.17 | clk_sys_mhz | 1.045x | 0:57 |
| 85 | PASS | 41.77 | 91.26 | 301.57 | clk_sys_mhz | 1.044x | 0:59 |
| 192 | PASS | 41.76 | 93.52 | 302.21 | clk_sys_mhz | 1.044x | 0:55 |
| 111 | PASS | 41.73 | 86.66 | 271.96 | clk_sys_mhz | 1.043x | 1:09 |
| 210 | PASS | 41.71 | 88.85 | 284.50 | clk_sys_mhz | 1.043x | 0:57 |

## Timing-passing seeds by combined margin

| Seed | Result | clk_sys | video pixel | TMDS x5 | Limiting | Worst ratio | Route time |
| ---: | :---: | ---: | ---: | ---: | :--- | ---: | ---: |
| 43 | PASS | 42.54 | 88.17 | 284.50 | clk_sys_mhz | 1.063x | 0:54 |
| 201 | PASS | 42.34 | 88.88 | 271.59 | clk_sys_mhz | 1.058x | 1:23 |
| 104 | PASS | 42.12 | 91.83 | 306.00 | clk_sys_mhz | 1.053x | 1:07 |
| 184 | PASS | 42.09 | 90.74 | 287.77 | clk_sys_mhz | 1.052x | 0:53 |
| 133 | PASS | 42.05 | 89.47 | 278.47 | clk_sys_mhz | 1.051x | 1:04 |
| 230 | PASS | 42.00 | 93.01 | 280.66 | clk_sys_mhz | 1.050x | 0:59 |
| 27 | PASS | 41.96 | 91.38 | 290.78 | clk_sys_mhz | 1.049x | 0:51 |
| 76 | PASS | 41.95 | 89.21 | 296.38 | clk_sys_mhz | 1.049x | 0:59 |
| 8 | PASS | 41.92 | 93.22 | 277.24 | clk_sys_mhz | 1.048x | 1:06 |
| 157 | PASS | 41.91 | 89.37 | 295.33 | clk_sys_mhz | 1.048x | 0:49 |
| 260 | PASS | 41.90 | 91.33 | 263.37 | clk_sys_mhz | 1.048x | 0:57 |
| 218 | PASS | 41.83 | 92.89 | 287.03 | clk_sys_mhz | 1.046x | 1:02 |
| 24 | PASS | 41.82 | 100.23 | 309.89 | clk_sys_mhz | 1.046x | 1:12 |
| 144 | PASS | 41.80 | 89.90 | 311.43 | clk_sys_mhz | 1.045x | 0:53 |
| 185 | PASS | 41.79 | 92.25 | 307.22 | clk_sys_mhz | 1.045x | 0:59 |
| 229 | PASS | 41.79 | 88.84 | 314.17 | clk_sys_mhz | 1.045x | 0:57 |
| 85 | PASS | 41.77 | 91.26 | 301.57 | clk_sys_mhz | 1.044x | 0:59 |
| 192 | PASS | 41.76 | 93.52 | 302.21 | clk_sys_mhz | 1.044x | 0:55 |
| 111 | PASS | 41.73 | 86.66 | 271.96 | clk_sys_mhz | 1.043x | 1:09 |
| 210 | PASS | 41.71 | 88.85 | 284.50 | clk_sys_mhz | 1.043x | 0:57 |

## Fastest timing-passing seeds

| Seed | Result | clk_sys | video pixel | TMDS x5 | Limiting | Worst ratio | Route time |
| ---: | :---: | ---: | ---: | ---: | :--- | ---: | ---: |
| 52 | PASS | 40.69 | 92.16 | 278.71 | clk_sys_mhz | 1.017x | 0:41 |
| 53 | PASS | 40.01 | 91.09 | 294.20 | clk_sys_mhz | 1.000x | 0:42 |
| 79 | PASS | 40.02 | 93.79 | 303.67 | clk_sys_mhz | 1.000x | 0:43 |
| 69 | PASS | 40.92 | 88.43 | 284.33 | clk_sys_mhz | 1.023x | 0:44 |
| 217 | PASS | 41.03 | 92.70 | 311.14 | clk_sys_mhz | 1.026x | 0:44 |
| 17 | PASS | 40.58 | 89.51 | 274.65 | clk_sys_mhz | 1.014x | 0:45 |
| 112 | PASS | 40.98 | 91.30 | 279.17 | clk_sys_mhz | 1.024x | 0:45 |
| 140 | PASS | 40.38 | 88.68 | 265.75 | clk_sys_mhz | 1.010x | 0:45 |
| 20 | PASS | 40.13 | 91.30 | 290.87 | clk_sys_mhz | 1.003x | 0:46 |
| 240 | PASS | 40.06 | 86.35 | 285.96 | clk_sys_mhz | 1.002x | 0:46 |
| 26 | PASS | 40.50 | 84.67 | 289.10 | clk_sys_mhz | 1.012x | 0:47 |
| 126 | PASS | 40.62 | 97.03 | 299.49 | clk_sys_mhz | 1.016x | 0:47 |
| 141 | PASS | 41.90 | 90.88 | 250.56 | clk_tmds_mhz | 1.002x | 0:47 |
| 216 | PASS | 41.33 | 86.27 | 300.75 | clk_sys_mhz | 1.033x | 0:47 |
| 250 | PASS | 41.36 | 88.94 | 295.86 | clk_sys_mhz | 1.034x | 0:47 |
| 16 | PASS | 41.00 | 92.11 | 301.48 | clk_sys_mhz | 1.025x | 0:48 |
| 21 | PASS | 40.07 | 94.67 | 282.49 | clk_sys_mhz | 1.002x | 0:48 |
| 41 | PASS | 40.34 | 87.73 | 307.50 | clk_sys_mhz | 1.008x | 0:48 |
| 91 | PASS | 40.21 | 92.61 | 303.58 | clk_sys_mhz | 1.005x | 0:48 |
| 188 | PASS | 40.36 | 89.28 | 284.01 | clk_sys_mhz | 1.009x | 0:48 |

The complete per-seed data is in `summary.csv`. Timing PASS/FAIL is
recomputed from the required clocks in the frozen sweep metadata.
`toolchain-performance.csv` records distributions and run provenance for comparison.

## Historical sweep (OSS CAD Suite 2026-07-20)

Apply updates to default ECP5 seeds in `scripts/ecp5-board-defaults.sh`.

From https://github.com/gojimmypi/Hazard3-Doom/actions/runs/38201459493/job/114659796436

Using Hazard3 [7743b30](https://github.com/gojimmypi/Hazard3/tree/7743b3089b1ded8b74d0d51e201b3554e310b5a3) WIP: 
Merge ULX3S GPIO/reset and ULX5M support into ulx-doom-dev

The paths recorded below are historical workflow metadata from that run.
Current scripts keep netlists, logs, and sweep results under top-level `build/`.

## Generated ulx3s-12f seed sweep summary

- Synthesis duration: 0:56 (56 seconds)
- Seeds expected: 260
- Routes completed: 260
- Timed-out seeds: 0
- TIMEOUT seed values: none
- Timing-passing seeds: 222
- PASS seed values: 2, 3, 5, 6, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 31, 32, 33, 35, 36, 37, 38, 39, 40, 42, 43, 44, 45, 46, 47, 48, 50, 51, 52, 53, 54, 55, 56, 57, 58, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 75, 76, 77, 78, 79, 81, 82, 83, 84, 85, 86, 87, 88, 89, 91, 92, 94, 95, 96, 97, 98, 99, 100, 101, 102, 103, 105, 106, 107, 109, 110, 111, 112, 113, 115, 116, 117, 118, 119, 120, 121, 122, 123, 124, 125, 126, 127, 128, 129, 131, 132, 133, 134, 135, 136, 137, 138, 139, 142, 143, 144, 145, 146, 147, 148, 149, 150, 151, 152, 153, 155, 157, 158, 159, 160, 161, 162, 163, 164, 166, 167, 168, 169, 170, 171, 172, 175, 176, 177, 178, 179, 180, 181, 182, 184, 186, 187, 189, 190, 191, 193, 195, 196, 197, 198, 199, 200, 201, 202, 204, 205, 207, 208, 209, 210, 211, 212, 213, 214, 215, 216, 217, 218, 219, 221, 222, 225, 226, 227, 228, 229, 230, 231, 232, 234, 235, 236, 237, 239, 240, 241, 242, 243, 244, 245, 248, 249, 250, 251, 252, 253, 255, 256, 257, 258, 259, 260
- Best combined-margin PASS seed: 151
- Fastest timing-passing seed: 239
- Completed routes with timing failure: 38
- Route/tool failures: 0
- Missing seed results: 0

## Required clocks

- clk_sys: 40.00 MHz
- video pixel: 50.00 MHz
- TMDS x5: 250.00 MHz

## Per-clock closure

- clk_sys: 243/260
- video pixel: 260/260
- TMDS x5: 238/260

## Workflow configuration

- heap_critexp: 2
- heap_timingweight: 10
- max_parallel: 20
- netlist: build/fpga_ulx3s_12f.json
- nextpnr_extra_args: (none)
- placer: heap
- retain_bitstreams: false
- route_constraint: third_party/Hazard3/example_soc/synth/fpga_ulx3s.lpf
- route_kill_after_seconds: 30
- route_oss_cad_suite_version: 2026-07-20
- route_timeout_seconds: 7200
- router: router1
- router2_alt_weights: false
- seed_first: 1
- seed_kill_after_seconds: 30
- seed_last: 260
- seed_timeout_seconds: 7600
- seeds_per_job: 2
- sweep_dir: build/ulx3s-12f-seed-sweep/32m
- synth_oss_cad_suite_version: 2026-07-20
- target: ulx3s-12f
- timing_constraint: (none)
- tmg_ripup: false
- ulx3s_12f_memory_profile: 32m
- ulx3s_85f_extended_modes: 1
- ulx4m_litedram_cpu: serv
- ulx4m_sys_clk_mhz: 40
- ulx5m_heap_beta: 0.6

## Closest to full timing closure

| Seed | Result | clk_sys | video pixel | TMDS x5 | Limiting | Worst ratio | Route time |
| ---: | :---: | ---: | ---: | ---: | :--- | ---: | ---: |
| 151 | PASS | 42.96 | 99.58 | 290.95 | clk_sys_mhz | 1.074x | 1:08 |
| 225 | PASS | 42.81 | 90.78 | 292.31 | clk_sys_mhz | 1.070x | 1:05 |
| 242 | PASS | 42.69 | 96.53 | 284.90 | clk_sys_mhz | 1.067x | 1:06 |
| 89 | PASS | 42.68 | 95.43 | 300.21 | clk_sys_mhz | 1.067x | 0:59 |
| 54 | PASS | 42.66 | 93.55 | 276.24 | clk_sys_mhz | 1.067x | 1:16 |
| 22 | PASS | 42.64 | 93.23 | 301.39 | clk_sys_mhz | 1.066x | 1:17 |
| 83 | PASS | 42.63 | 92.83 | 323.73 | clk_sys_mhz | 1.066x | 1:01 |
| 248 | PASS | 42.59 | 90.16 | 302.11 | clk_sys_mhz | 1.065x | 1:04 |
| 40 | PASS | 42.58 | 96.21 | 318.57 | clk_sys_mhz | 1.065x | 1:09 |
| 257 | PASS | 42.57 | 96.02 | 302.57 | clk_sys_mhz | 1.064x | 1:09 |
| 134 | PASS | 42.54 | 95.17 | 270.64 | clk_sys_mhz | 1.063x | 1:08 |
| 138 | PASS | 42.54 | 94.87 | 284.01 | clk_sys_mhz | 1.063x | 1:02 |
| 191 | PASS | 42.54 | 84.90 | 297.80 | clk_sys_mhz | 1.063x | 1:11 |
| 13 | PASS | 42.52 | 95.48 | 293.17 | clk_sys_mhz | 1.063x | 1:03 |
| 222 | PASS | 42.49 | 93.51 | 307.03 | clk_sys_mhz | 1.062x | 1:03 |
| 167 | PASS | 42.47 | 89.32 | 298.24 | clk_sys_mhz | 1.062x | 0:59 |
| 81 | PASS | 42.39 | 94.68 | 301.20 | clk_sys_mhz | 1.060x | 0:58 |
| 190 | PASS | 42.35 | 95.30 | 275.18 | clk_sys_mhz | 1.059x | 1:01 |
| 169 | PASS | 42.32 | 90.61 | 278.16 | clk_sys_mhz | 1.058x | 0:53 |
| 45 | PASS | 42.30 | 89.35 | 272.63 | clk_sys_mhz | 1.058x | 1:06 |

## Timing-passing seeds by combined margin

| Seed | Result | clk_sys | video pixel | TMDS x5 | Limiting | Worst ratio | Route time |
| ---: | :---: | ---: | ---: | ---: | :--- | ---: | ---: |
| 151 | PASS | 42.96 | 99.58 | 290.95 | clk_sys_mhz | 1.074x | 1:08 |
| 225 | PASS | 42.81 | 90.78 | 292.31 | clk_sys_mhz | 1.070x | 1:05 |
| 242 | PASS | 42.69 | 96.53 | 284.90 | clk_sys_mhz | 1.067x | 1:06 |
| 89 | PASS | 42.68 | 95.43 | 300.21 | clk_sys_mhz | 1.067x | 0:59 |
| 54 | PASS | 42.66 | 93.55 | 276.24 | clk_sys_mhz | 1.067x | 1:16 |
| 22 | PASS | 42.64 | 93.23 | 301.39 | clk_sys_mhz | 1.066x | 1:17 |
| 83 | PASS | 42.63 | 92.83 | 323.73 | clk_sys_mhz | 1.066x | 1:01 |
| 248 | PASS | 42.59 | 90.16 | 302.11 | clk_sys_mhz | 1.065x | 1:04 |
| 40 | PASS | 42.58 | 96.21 | 318.57 | clk_sys_mhz | 1.065x | 1:09 |
| 257 | PASS | 42.57 | 96.02 | 302.57 | clk_sys_mhz | 1.064x | 1:09 |
| 134 | PASS | 42.54 | 95.17 | 270.64 | clk_sys_mhz | 1.063x | 1:08 |
| 138 | PASS | 42.54 | 94.87 | 284.01 | clk_sys_mhz | 1.063x | 1:02 |
| 191 | PASS | 42.54 | 84.90 | 297.80 | clk_sys_mhz | 1.063x | 1:11 |
| 13 | PASS | 42.52 | 95.48 | 293.17 | clk_sys_mhz | 1.063x | 1:03 |
| 222 | PASS | 42.49 | 93.51 | 307.03 | clk_sys_mhz | 1.062x | 1:03 |
| 167 | PASS | 42.47 | 89.32 | 298.24 | clk_sys_mhz | 1.062x | 0:59 |
| 81 | PASS | 42.39 | 94.68 | 301.20 | clk_sys_mhz | 1.060x | 0:58 |
| 190 | PASS | 42.35 | 95.30 | 275.18 | clk_sys_mhz | 1.059x | 1:01 |
| 169 | PASS | 42.32 | 90.61 | 278.16 | clk_sys_mhz | 1.058x | 0:53 |
| 45 | PASS | 42.30 | 89.35 | 272.63 | clk_sys_mhz | 1.058x | 1:06 |

## Fastest timing-passing seeds

| Seed | Result | clk_sys | video pixel | TMDS x5 | Limiting | Worst ratio | Route time |
| ---: | :---: | ---: | ---: | ---: | :--- | ---: | ---: |
| 239 | PASS | 43.37 | 90.42 | 255.17 | clk_tmds_mhz | 1.021x | 0:37 |
| 240 | PASS | 40.21 | 94.58 | 303.49 | clk_sys_mhz | 1.005x | 0:38 |
| 12 | PASS | 40.89 | 89.42 | 273.67 | clk_sys_mhz | 1.022x | 0:39 |
| 3 | PASS | 42.22 | 92.52 | 325.84 | clk_sys_mhz | 1.056x | 0:40 |
| 153 | PASS | 41.38 | 93.67 | 293.77 | clk_sys_mhz | 1.034x | 0:42 |
| 11 | PASS | 40.36 | 96.38 | 299.76 | clk_sys_mhz | 1.009x | 0:44 |
| 62 | PASS | 40.58 | 92.36 | 301.48 | clk_sys_mhz | 1.014x | 0:44 |
| 78 | PASS | 40.30 | 92.77 | 290.53 | clk_sys_mhz | 1.008x | 0:46 |
| 107 | PASS | 40.86 | 93.18 | 298.15 | clk_sys_mhz | 1.022x | 0:47 |
| 50 | PASS | 42.14 | 90.49 | 318.57 | clk_sys_mhz | 1.054x | 0:48 |
| 228 | PASS | 42.30 | 87.92 | 312.99 | clk_sys_mhz | 1.058x | 0:48 |
| 61 | PASS | 41.03 | 98.88 | 299.94 | clk_sys_mhz | 1.026x | 0:51 |
| 98 | PASS | 40.80 | 91.89 | 304.60 | clk_sys_mhz | 1.020x | 0:51 |
| 227 | PASS | 42.08 | 89.46 | 320.31 | clk_sys_mhz | 1.052x | 0:51 |
| 26 | PASS | 40.13 | 90.83 | 280.11 | clk_sys_mhz | 1.003x | 0:52 |
| 111 | PASS | 42.24 | 89.95 | 289.10 | clk_sys_mhz | 1.056x | 0:52 |
| 136 | PASS | 40.94 | 94.01 | 331.35 | clk_sys_mhz | 1.024x | 0:52 |
| 182 | PASS | 42.47 | 88.64 | 262.05 | clk_tmds_mhz | 1.048x | 0:52 |
| 100 | PASS | 41.69 | 92.40 | 254.52 | clk_tmds_mhz | 1.018x | 0:53 |
| 129 | PASS | 40.73 | 95.45 | 298.69 | clk_sys_mhz | 1.018x | 0:53 |

The complete per-seed data is in `summary.csv`. Timing PASS/FAIL is
recomputed from the required clocks in the frozen sweep metadata.
