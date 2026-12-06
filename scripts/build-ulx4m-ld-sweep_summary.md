# ulx4m-ld-85f seed sweep

## OSS CAD Suite 2026-12-05

From: https://github.com/gojimmypi/Hazard3-Doom/actions/runs/47555006125

Default routing settings: `scripts/ecp5-board-defaults.sh`.

## Generated ulx4m-ld-85f seed sweep summary

- Synthesis duration: 0:46 (46 seconds)
- Seeds expected: 260
- Routes completed: 260
- Timed-out seeds: 0
- TIMEOUT seed values: none
- Timing-passing seeds: 239
- PASS seed values: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 14, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 75, 76, 77, 78, 79, 80, 81, 82, 83, 84, 85, 86, 87, 88, 89, 90, 91, 93, 94, 95, 96, 97, 98, 99, 100, 101, 102, 103, 104, 105, 106, 107, 108, 109, 110, 111, 112, 113, 114, 115, 117, 118, 119, 120, 121, 122, 123, 124, 125, 126, 127, 128, 129, 131, 132, 133, 134, 135, 137, 138, 139, 141, 142, 144, 145, 146, 147, 148, 149, 151, 152, 153, 154, 155, 156, 157, 158, 159, 161, 162, 163, 164, 165, 166, 168, 169, 170, 171, 172, 173, 174, 175, 176, 177, 179, 180, 181, 182, 183, 184, 185, 186, 188, 189, 190, 191, 192, 193, 194, 195, 196, 197, 198, 199, 200, 201, 202, 203, 204, 205, 206, 207, 208, 209, 210, 211, 212, 213, 214, 215, 217, 218, 219, 220, 221, 222, 223, 226, 227, 228, 229, 230, 231, 232, 233, 235, 236, 237, 238, 239, 240, 241, 242, 244, 245, 246, 248, 249, 250, 251, 252, 253, 254, 255, 256, 257, 258, 259, 260
- Best combined-margin PASS seed: 95
- Fastest timing-passing seed: 1
- Completed routes with timing failure: 21
- Route/tool failures: 0
- Missing seed results: 0

## Recommended seeds

Preferred worst-clock margin: 10% (selection policy, not a timing requirement).

A CI/default seed favors short routing time while meeting the preferred margin.
Only timing-passing seeds are considered. If none meets the margin preference,
the highest-margin passing seed is reported as a fallback.

| Selection | Seed | Limiting clock | Worst ratio | Margin | Route time |
| :--- | ---: | :--- | ---: | ---: | ---: |
| Recommended CI/default | 80 | clk_sys | 1.101x | 10.1% | 1:53 |
| Highest timing margin | 95 | clk_sys | 1.129x | 12.9% | 2:22 |
| Fastest timing PASS | 1 | clk_sys | 1.089x | 8.9% | 1:47 |
| Fastest PASS with >= 10% margin | 80 | clk_sys | 1.101x | 10.1% | 1:53 |

## Required clocks


Frozen netlist SHA-256: `d6a9388a453c71791c334b50f0ddba711a66b41336e38f689a5f6cb7e35edace`
- clk_sys: 40.00 MHz
- LiteDRAM user: 60.01 MHz
- video pixel: 50.00 MHz
- TMDS x5: 250.00 MHz
- init_clk: 25.00 MHz

## Per-clock closure

- clk_sys: 244/260
- LiteDRAM user: 256/260
- video pixel: 260/260
- TMDS x5: 260/260
- init_clk: 260/260

## Workflow configuration

- experiment_init_target_mhz: 25.00
- experiment_litedram_target_mhz: 60.01
- experiment_sys_target_mhz: board-default
- experiment_tmds_target_mhz: board-default
- experiment_video_target_mhz: board-default
- git_sha: 104a32d67872a7055154556fef28a03e8b7fd5bb
- hdmi_output_resolution: 1024x600
- heap_critexp: 2
- heap_timingweight: 30
- max_parallel: 4
- netlist: build/fpga_ulx4m_ld.json
- nextpnr_extra_args: (none)
- nextpnr_version: "nextpnr-ecp5" -- Next Generation Place and Route (Version nextpnr-0.11.1-146-gff473630)
- packer_name: ecppack
- packer_sha256: 3485a54d9015b8f08a6ed1c22155ddc9b8b2d1f210997dd1c9a7c7e95ce86aec
- placer: heap
- retain_bitstreams: false
- route_constraint: third_party/Hazard3/example_soc/synth/fpga_ulx4m_ld.lpf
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
- sweep_dir: build/ulx4m-ld-seed-sweep/40mhz-serv-tw30
- synth_oss_cad_suite_version: 2026-12-05
- target: ulx4m-ld-85f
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

| Seed | Result | clk_sys | LiteDRAM user | video pixel | TMDS x5 | init_clk | Limiting | Worst ratio | Route time |
| ---: | :---: | ---: | ---: | ---: | ---: | ---: | :--- | ---: | ---: |
| 95 | PASS | 45.18 | 75.83 | 59.40 | 346.50 | 346.62 | clk_sys_mhz | 1.129x | 2:22 |
| 145 | PASS | 45.10 | 72.17 | 66.62 | 336.47 | 370.51 | clk_sys_mhz | 1.127x | 2:44 |
| 96 | PASS | 44.99 | 68.39 | 60.12 | 364.83 | 359.32 | clk_sys_mhz | 1.125x | 2:56 |
| 155 | PASS | 44.92 | 70.26 | 61.29 | 300.03 | 339.33 | clk_sys_mhz | 1.123x | 2:48 |
| 33 | PASS | 44.91 | 68.13 | 68.12 | 353.48 | 338.18 | clk_sys_mhz | 1.123x | 3:05 |
| 172 | PASS | 44.87 | 68.45 | 72.90 | 326.80 | 340.25 | clk_sys_mhz | 1.122x | 2:25 |
| 110 | PASS | 44.86 | 67.84 | 67.78 | 344.00 | 380.37 | clk_sys_mhz | 1.121x | 3:40 |
| 39 | PASS | 44.81 | 72.52 | 59.71 | 351.12 | 361.27 | clk_sys_mhz | 1.120x | 2:59 |
| 171 | PASS | 44.77 | 72.45 | 64.53 | 356.25 | 339.79 | clk_sys_mhz | 1.119x | 2:32 |
| 16 | PASS | 44.75 | 71.33 | 65.86 | 324.25 | 348.55 | clk_sys_mhz | 1.119x | 3:13 |
| 50 | PASS | 44.72 | 73.04 | 60.13 | 335.91 | 359.97 | clk_sys_mhz | 1.118x | 2:37 |
| 146 | PASS | 45.26 | 67.00 | 65.87 | 347.10 | 302.21 | litedram_user_mhz | 1.116x | 3:25 |
| 76 | PASS | 44.61 | 73.60 | 70.39 | 337.95 | 337.72 | clk_sys_mhz | 1.115x | 3:09 |
| 42 | PASS | 44.60 | 69.70 | 63.79 | 375.23 | 316.66 | clk_sys_mhz | 1.115x | 3:06 |
| 64 | PASS | 44.59 | 70.17 | 65.77 | 301.48 | 305.25 | clk_sys_mhz | 1.115x | 3:30 |
| 118 | PASS | 44.59 | 67.63 | 66.51 | 365.76 | 315.36 | clk_sys_mhz | 1.115x | 3:06 |
| 169 | PASS | 44.59 | 69.08 | 70.87 | 377.79 | 307.69 | clk_sys_mhz | 1.115x | 3:06 |
| 37 | PASS | 44.47 | 72.30 | 72.99 | 340.25 | 359.45 | clk_sys_mhz | 1.112x | 2:55 |
| 233 | PASS | 45.75 | 66.65 | 70.96 | 340.48 | 313.48 | litedram_user_mhz | 1.111x | 2:49 |
| 86 | PASS | 44.41 | 67.50 | 61.09 | 369.41 | 303.58 | clk_sys_mhz | 1.110x | 2:58 |

## Timing-passing seeds by combined margin

| Seed | Result | clk_sys | LiteDRAM user | video pixel | TMDS x5 | init_clk | Limiting | Worst ratio | Route time |
| ---: | :---: | ---: | ---: | ---: | ---: | ---: | :--- | ---: | ---: |
| 95 | PASS | 45.18 | 75.83 | 59.40 | 346.50 | 346.62 | clk_sys_mhz | 1.129x | 2:22 |
| 145 | PASS | 45.10 | 72.17 | 66.62 | 336.47 | 370.51 | clk_sys_mhz | 1.127x | 2:44 |
| 96 | PASS | 44.99 | 68.39 | 60.12 | 364.83 | 359.32 | clk_sys_mhz | 1.125x | 2:56 |
| 155 | PASS | 44.92 | 70.26 | 61.29 | 300.03 | 339.33 | clk_sys_mhz | 1.123x | 2:48 |
| 33 | PASS | 44.91 | 68.13 | 68.12 | 353.48 | 338.18 | clk_sys_mhz | 1.123x | 3:05 |
| 172 | PASS | 44.87 | 68.45 | 72.90 | 326.80 | 340.25 | clk_sys_mhz | 1.122x | 2:25 |
| 110 | PASS | 44.86 | 67.84 | 67.78 | 344.00 | 380.37 | clk_sys_mhz | 1.121x | 3:40 |
| 39 | PASS | 44.81 | 72.52 | 59.71 | 351.12 | 361.27 | clk_sys_mhz | 1.120x | 2:59 |
| 171 | PASS | 44.77 | 72.45 | 64.53 | 356.25 | 339.79 | clk_sys_mhz | 1.119x | 2:32 |
| 16 | PASS | 44.75 | 71.33 | 65.86 | 324.25 | 348.55 | clk_sys_mhz | 1.119x | 3:13 |
| 50 | PASS | 44.72 | 73.04 | 60.13 | 335.91 | 359.97 | clk_sys_mhz | 1.118x | 2:37 |
| 146 | PASS | 45.26 | 67.00 | 65.87 | 347.10 | 302.21 | litedram_user_mhz | 1.116x | 3:25 |
| 76 | PASS | 44.61 | 73.60 | 70.39 | 337.95 | 337.72 | clk_sys_mhz | 1.115x | 3:09 |
| 42 | PASS | 44.60 | 69.70 | 63.79 | 375.23 | 316.66 | clk_sys_mhz | 1.115x | 3:06 |
| 64 | PASS | 44.59 | 70.17 | 65.77 | 301.48 | 305.25 | clk_sys_mhz | 1.115x | 3:30 |
| 118 | PASS | 44.59 | 67.63 | 66.51 | 365.76 | 315.36 | clk_sys_mhz | 1.115x | 3:06 |
| 169 | PASS | 44.59 | 69.08 | 70.87 | 377.79 | 307.69 | clk_sys_mhz | 1.115x | 3:06 |
| 37 | PASS | 44.47 | 72.30 | 72.99 | 340.25 | 359.45 | clk_sys_mhz | 1.112x | 2:55 |
| 233 | PASS | 45.75 | 66.65 | 70.96 | 340.48 | 313.48 | litedram_user_mhz | 1.111x | 2:49 |
| 86 | PASS | 44.41 | 67.50 | 61.09 | 369.41 | 303.58 | clk_sys_mhz | 1.110x | 2:58 |

## Fastest timing-passing seeds

| Seed | Result | clk_sys | LiteDRAM user | video pixel | TMDS x5 | init_clk | Limiting | Worst ratio | Route time |
| ---: | :---: | ---: | ---: | ---: | ---: | ---: | :--- | ---: | ---: |
| 1 | PASS | 43.57 | 66.93 | 68.40 | 343.52 | 330.80 | clk_sys_mhz | 1.089x | 1:47 |
| 141 | PASS | 43.43 | 66.45 | 70.81 | 341.30 | 354.61 | clk_sys_mhz | 1.086x | 1:47 |
| 38 | PASS | 43.26 | 67.32 | 71.06 | 344.23 | 335.68 | clk_sys_mhz | 1.081x | 1:53 |
| 80 | PASS | 44.02 | 72.31 | 66.81 | 350.88 | 269.25 | clk_sys_mhz | 1.101x | 1:53 |
| 71 | PASS | 42.67 | 71.98 | 59.12 | 358.04 | 321.65 | clk_sys_mhz | 1.067x | 1:58 |
| 210 | PASS | 42.48 | 70.74 | 72.74 | 384.47 | 335.23 | clk_sys_mhz | 1.062x | 1:58 |
| 81 | PASS | 42.20 | 67.97 | 71.86 | 309.98 | 358.55 | clk_sys_mhz | 1.055x | 2:00 |
| 90 | PASS | 41.50 | 64.44 | 69.87 | 375.94 | 351.25 | clk_sys_mhz | 1.038x | 2:02 |
| 164 | PASS | 42.65 | 68.22 | 70.10 | 338.29 | 338.87 | clk_sys_mhz | 1.066x | 2:02 |
| 54 | PASS | 42.59 | 71.84 | 71.65 | 332.67 | 291.12 | clk_sys_mhz | 1.065x | 2:03 |
| 70 | PASS | 43.90 | 67.49 | 68.52 | 339.10 | 363.64 | clk_sys_mhz | 1.097x | 2:04 |
| 57 | PASS | 41.57 | 66.89 | 62.11 | 343.88 | 335.80 | clk_sys_mhz | 1.039x | 2:05 |
| 132 | PASS | 42.95 | 68.05 | 70.89 | 347.71 | 362.71 | clk_sys_mhz | 1.074x | 2:06 |
| 63 | PASS | 42.58 | 63.25 | 72.12 | 369.82 | 332.23 | litedram_user_mhz | 1.054x | 2:09 |
| 181 | PASS | 42.69 | 67.28 | 67.61 | 341.06 | 308.93 | clk_sys_mhz | 1.067x | 2:09 |
| 189 | PASS | 42.47 | 71.98 | 69.97 | 350.88 | 299.04 | clk_sys_mhz | 1.062x | 2:09 |
| 121 | PASS | 44.09 | 73.31 | 67.70 | 338.29 | 358.42 | clk_sys_mhz | 1.102x | 2:11 |
| 208 | PASS | 43.81 | 66.20 | 69.45 | 369.82 | 357.53 | clk_sys_mhz | 1.095x | 2:13 |
| 6 | PASS | 43.36 | 78.81 | 69.66 | 339.44 | 342.82 | clk_sys_mhz | 1.084x | 2:14 |
| 31 | PASS | 43.22 | 65.92 | 71.10 | 313.48 | 377.22 | clk_sys_mhz | 1.081x | 2:14 |

The complete per-seed data is in `summary.csv`. Timing PASS/FAIL is
recomputed from the required clocks in the frozen sweep metadata.
`toolchain-performance.csv` records distributions and run provenance for comparison.

## Historical sweep (OSS CAD Suite 2026-07-20)

Apply updates to default ECP5 seeds in `scripts/ecp5-board-defaults.sh`.

From: https://github.com/gojimmypi/Hazard3-Doom/actions/runs/38184822196

Using Hazard3 [7743b30](https://github.com/gojimmypi/Hazard3/tree/7743b3089b1ded8b74d0d51e201b3554e310b5a3) WIP: 
Merge ULX3S GPIO/reset and ULX5M support into ulx-doom-dev

The paths recorded below are historical workflow metadata from that run.
Current scripts keep netlists, logs, and sweep results under top-level `build/`.

## Generated ulx4m-ld-85f seed sweep summary

- Synthesis duration: 1:10 (70 seconds)
- Seeds expected: 260
- Routes completed: 260
- Timed-out seeds: 0
- TIMEOUT seed values: none
- Timing-passing seeds: 101
- PASS seed values: 1, 2, 3, 7, 8, 18, 19, 25, 27, 30, 32, 33, 35, 38, 39, 40, 42, 43, 44, 45, 47, 51, 52, 53, 56, 58, 62, 65, 69, 73, 76, 77, 79, 89, 92, 93, 94, 97, 100, 101, 102, 103, 105, 110, 112, 117, 120, 125, 126, 129, 134, 135, 136, 142, 144, 149, 150, 153, 155, 157, 158, 159, 161, 162, 163, 164, 166, 169, 174, 178, 180, 182, 185, 186, 192, 194, 195, 196, 199, 200, 202, 209, 210, 212, 217, 218, 220, 221, 222, 223, 228, 231, 232, 237, 239, 243, 247, 250, 256, 257, 259
- Best combined-margin PASS seed: 89
- Fastest timing-passing seed: 97
- Completed routes with timing failure: 159
- Route/tool failures: 0
- Missing seed results: 0

## Required clocks

- clk_sys: 40.00 MHz
- LiteDRAM user: 60.01 MHz
- video pixel: 50.00 MHz
- TMDS x5: 250.00 MHz
- init_clk: 25.00 MHz

## Per-clock closure

- clk_sys: 106/260
- LiteDRAM user: 244/260
- video pixel: 260/260
- TMDS x5: 260/260
- init_clk: 260/260

## Workflow configuration

- heap_critexp: 2
- heap_timingweight: 30
- max_parallel: 20
- netlist: build/fpga_ulx4m_ld.json
- nextpnr_extra_args: (none)
- placer: heap
- retain_bitstreams: true
- route_constraint: third_party/Hazard3/example_soc/synth/fpga_ulx4m_ld.lpf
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
- sweep_dir: build/ulx4m-ld-seed-sweep/40mhz-serv-tw30
- synth_oss_cad_suite_version: 2026-07-20
- target: ulx4m-ld-85f
- timing_constraint: (none)
- tmg_ripup: false
- ulx3s_12f_memory_profile: 32m
- ulx3s_85f_extended_modes: 1
- ulx4m_litedram_cpu: serv
- ulx4m_sys_clk_mhz: 40
- ulx5m_heap_beta: 0.6

## Closest to full timing closure

| Seed | Result | clk_sys | LiteDRAM user | video pixel | TMDS x5 | init_clk | Limiting | Worst ratio | Route time |
| ---: | :---: | ---: | ---: | ---: | ---: | ---: | :--- | ---: | ---: |
| 89 | PASS | 43.09 | 69.40 | 71.80 | 310.37 | 272.11 | clk_sys_mhz | 1.077x | 2:52 |
| 157 | PASS | 42.38 | 67.08 | 68.83 | 364.56 | 293.94 | clk_sys_mhz | 1.060x | 2:29 |
| 56 | PASS | 42.14 | 64.08 | 68.94 | 333.78 | 310.85 | clk_sys_mhz | 1.054x | 3:49 |
| 159 | PASS | 42.04 | 65.82 | 59.09 | 295.33 | 350.02 | clk_sys_mhz | 1.051x | 4:49 |
| 182 | PASS | 41.98 | 63.72 | 66.17 | 323.31 | 291.38 | clk_sys_mhz | 1.050x | 2:45 |
| 228 | PASS | 41.96 | 62.84 | 58.24 | 280.90 | 282.41 | litedram_user_mhz | 1.047x | 3:22 |
| 32 | PASS | 41.63 | 65.36 | 71.64 | 290.36 | 290.70 | clk_sys_mhz | 1.041x | 3:24 |
| 221 | PASS | 41.62 | 63.97 | 57.82 | 310.17 | 366.03 | clk_sys_mhz | 1.040x | 3:52 |
| 97 | PASS | 41.61 | 65.66 | 67.77 | 350.88 | 277.09 | clk_sys_mhz | 1.040x | 2:04 |
| 256 | PASS | 41.57 | 63.97 | 60.92 | 326.90 | 290.19 | clk_sys_mhz | 1.039x | 3:03 |
| 27 | PASS | 41.52 | 63.28 | 67.44 | 307.88 | 273.22 | clk_sys_mhz | 1.038x | 3:45 |
| 161 | PASS | 41.45 | 63.81 | 69.20 | 285.96 | 356.00 | clk_sys_mhz | 1.036x | 3:32 |
| 30 | PASS | 41.39 | 65.28 | 68.70 | 333.78 | 361.79 | clk_sys_mhz | 1.035x | 3:48 |
| 79 | PASS | 41.34 | 65.26 | 70.47 | 327.87 | 300.21 | clk_sys_mhz | 1.034x | 3:22 |
| 162 | PASS | 41.33 | 64.17 | 60.56 | 316.76 | 296.56 | clk_sys_mhz | 1.033x | 3:09 |
| 202 | PASS | 41.30 | 66.81 | 66.24 | 288.27 | 299.22 | clk_sys_mhz | 1.032x | 3:22 |
| 40 | PASS | 41.29 | 62.72 | 67.54 | 283.93 | 351.00 | clk_sys_mhz | 1.032x | 3:07 |
| 102 | PASS | 41.23 | 64.31 | 59.91 | 262.33 | 278.63 | clk_sys_mhz | 1.031x | 2:37 |
| 120 | PASS | 41.23 | 65.46 | 66.95 | 295.51 | 278.86 | clk_sys_mhz | 1.031x | 2:39 |
| 155 | PASS | 41.23 | 66.93 | 62.68 | 323.52 | 333.56 | clk_sys_mhz | 1.031x | 2:49 |

## Timing-passing seeds by combined margin

| Seed | Result | clk_sys | LiteDRAM user | video pixel | TMDS x5 | init_clk | Limiting | Worst ratio | Route time |
| ---: | :---: | ---: | ---: | ---: | ---: | ---: | :--- | ---: | ---: |
| 89 | PASS | 43.09 | 69.40 | 71.80 | 310.37 | 272.11 | clk_sys_mhz | 1.077x | 2:52 |
| 157 | PASS | 42.38 | 67.08 | 68.83 | 364.56 | 293.94 | clk_sys_mhz | 1.060x | 2:29 |
| 56 | PASS | 42.14 | 64.08 | 68.94 | 333.78 | 310.85 | clk_sys_mhz | 1.054x | 3:49 |
| 159 | PASS | 42.04 | 65.82 | 59.09 | 295.33 | 350.02 | clk_sys_mhz | 1.051x | 4:49 |
| 182 | PASS | 41.98 | 63.72 | 66.17 | 323.31 | 291.38 | clk_sys_mhz | 1.050x | 2:45 |
| 228 | PASS | 41.96 | 62.84 | 58.24 | 280.90 | 282.41 | litedram_user_mhz | 1.047x | 3:22 |
| 32 | PASS | 41.63 | 65.36 | 71.64 | 290.36 | 290.70 | clk_sys_mhz | 1.041x | 3:24 |
| 221 | PASS | 41.62 | 63.97 | 57.82 | 310.17 | 366.03 | clk_sys_mhz | 1.040x | 3:52 |
| 97 | PASS | 41.61 | 65.66 | 67.77 | 350.88 | 277.09 | clk_sys_mhz | 1.040x | 2:04 |
| 256 | PASS | 41.57 | 63.97 | 60.92 | 326.90 | 290.19 | clk_sys_mhz | 1.039x | 3:03 |
| 27 | PASS | 41.52 | 63.28 | 67.44 | 307.88 | 273.22 | clk_sys_mhz | 1.038x | 3:45 |
| 161 | PASS | 41.45 | 63.81 | 69.20 | 285.96 | 356.00 | clk_sys_mhz | 1.036x | 3:32 |
| 30 | PASS | 41.39 | 65.28 | 68.70 | 333.78 | 361.79 | clk_sys_mhz | 1.035x | 3:48 |
| 79 | PASS | 41.34 | 65.26 | 70.47 | 327.87 | 300.21 | clk_sys_mhz | 1.034x | 3:22 |
| 162 | PASS | 41.33 | 64.17 | 60.56 | 316.76 | 296.56 | clk_sys_mhz | 1.033x | 3:09 |
| 202 | PASS | 41.30 | 66.81 | 66.24 | 288.27 | 299.22 | clk_sys_mhz | 1.032x | 3:22 |
| 40 | PASS | 41.29 | 62.72 | 67.54 | 283.93 | 351.00 | clk_sys_mhz | 1.032x | 3:07 |
| 102 | PASS | 41.23 | 64.31 | 59.91 | 262.33 | 278.63 | clk_sys_mhz | 1.031x | 2:37 |
| 120 | PASS | 41.23 | 65.46 | 66.95 | 295.51 | 278.86 | clk_sys_mhz | 1.031x | 2:39 |
| 155 | PASS | 41.23 | 66.93 | 62.68 | 323.52 | 333.56 | clk_sys_mhz | 1.031x | 2:49 |

## Fastest timing-passing seeds

| Seed | Result | clk_sys | LiteDRAM user | video pixel | TMDS x5 | init_clk | Limiting | Worst ratio | Route time |
| ---: | :---: | ---: | ---: | ---: | ---: | ---: | :--- | ---: | ---: |
| 97 | PASS | 41.61 | 65.66 | 67.77 | 350.88 | 277.09 | clk_sys_mhz | 1.040x | 2:04 |
| 112 | PASS | 40.80 | 62.35 | 58.38 | 307.98 | 293.17 | clk_sys_mhz | 1.020x | 2:10 |
| 25 | PASS | 40.40 | 66.78 | 61.70 | 327.44 | 344.95 | clk_sys_mhz | 1.010x | 2:18 |
| 62 | PASS | 40.63 | 66.25 | 70.98 | 328.84 | 287.85 | clk_sys_mhz | 1.016x | 2:24 |
| 19 | PASS | 40.11 | 64.21 | 70.15 | 316.56 | 287.85 | clk_sys_mhz | 1.003x | 2:25 |
| 52 | PASS | 40.86 | 67.60 | 71.56 | 333.11 | 338.29 | clk_sys_mhz | 1.022x | 2:26 |
| 51 | PASS | 40.03 | 66.51 | 74.14 | 335.57 | 356.13 | clk_sys_mhz | 1.001x | 2:27 |
| 157 | PASS | 42.38 | 67.08 | 68.83 | 364.56 | 293.94 | clk_sys_mhz | 1.060x | 2:29 |
| 125 | PASS | 41.67 | 61.57 | 64.30 | 306.28 | 301.66 | litedram_user_mhz | 1.026x | 2:34 |
| 194 | PASS | 40.20 | 64.43 | 64.86 | 304.88 | 345.90 | clk_sys_mhz | 1.005x | 2:35 |
| 102 | PASS | 41.23 | 64.31 | 59.91 | 262.33 | 278.63 | clk_sys_mhz | 1.031x | 2:37 |
| 120 | PASS | 41.23 | 65.46 | 66.95 | 295.51 | 278.86 | clk_sys_mhz | 1.031x | 2:39 |
| 45 | PASS | 40.56 | 64.64 | 61.09 | 279.56 | 263.92 | clk_sys_mhz | 1.014x | 2:43 |
| 1 | PASS | 42.37 | 61.69 | 72.56 | 313.09 | 292.40 | litedram_user_mhz | 1.028x | 2:45 |
| 53 | PASS | 40.33 | 69.55 | 69.01 | 300.03 | 256.28 | clk_sys_mhz | 1.008x | 2:45 |
| 158 | PASS | 40.67 | 63.20 | 71.28 | 319.28 | 335.46 | clk_sys_mhz | 1.017x | 2:45 |
| 182 | PASS | 41.98 | 63.72 | 66.17 | 323.31 | 291.38 | clk_sys_mhz | 1.050x | 2:45 |
| 212 | PASS | 40.85 | 66.82 | 59.00 | 324.25 | 258.13 | clk_sys_mhz | 1.021x | 2:45 |
| 73 | PASS | 41.08 | 64.25 | 63.19 | 338.29 | 288.77 | clk_sys_mhz | 1.027x | 2:46 |
| 94 | PASS | 41.04 | 63.73 | 72.68 | 326.48 | 292.83 | clk_sys_mhz | 1.026x | 2:47 |

The complete per-seed data is in `summary.csv`. Timing PASS/FAIL is
recomputed from the required clocks in the frozen sweep metadata.