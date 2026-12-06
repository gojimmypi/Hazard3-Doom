# ulx3s-85f seed sweep summary

## OSS CAD Suite 2026-12-05

From: https://github.com/gojimmypi/Hazard3-Doom/actions/runs/47554998615

Default routing settings: `scripts/ecp5-board-defaults.sh`.

## Generated ulx3s-85f seed sweep summary

- Synthesis duration: 0:42 (42 seconds)
- Seeds expected: 260
- Routes completed: 260
- Timed-out seeds: 0
- TIMEOUT seed values: none
- Timing-passing seeds: 260
- PASS seed values: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 75, 76, 77, 78, 79, 80, 81, 82, 83, 84, 85, 86, 87, 88, 89, 90, 91, 92, 93, 94, 95, 96, 97, 98, 99, 100, 101, 102, 103, 104, 105, 106, 107, 108, 109, 110, 111, 112, 113, 114, 115, 116, 117, 118, 119, 120, 121, 122, 123, 124, 125, 126, 127, 128, 129, 130, 131, 132, 133, 134, 135, 136, 137, 138, 139, 140, 141, 142, 143, 144, 145, 146, 147, 148, 149, 150, 151, 152, 153, 154, 155, 156, 157, 158, 159, 160, 161, 162, 163, 164, 165, 166, 167, 168, 169, 170, 171, 172, 173, 174, 175, 176, 177, 178, 179, 180, 181, 182, 183, 184, 185, 186, 187, 188, 189, 190, 191, 192, 193, 194, 195, 196, 197, 198, 199, 200, 201, 202, 203, 204, 205, 206, 207, 208, 209, 210, 211, 212, 213, 214, 215, 216, 217, 218, 219, 220, 221, 222, 223, 224, 225, 226, 227, 228, 229, 230, 231, 232, 233, 234, 235, 236, 237, 238, 239, 240, 241, 242, 243, 244, 245, 246, 247, 248, 249, 250, 251, 252, 253, 254, 255, 256, 257, 258, 259, 260
- Best combined-margin PASS seed: 72
- Fastest timing-passing seed: 111
- Completed routes with timing failure: 0
- Route/tool failures: 0
- Missing seed results: 0

## Recommended seeds

Preferred worst-clock margin: 10% (selection policy, not a timing requirement).

A CI/default seed favors short routing time while meeting the preferred margin.
Only timing-passing seeds are considered. If none meets the margin preference,
the highest-margin passing seed is reported as a fallback.

| Selection | Seed | Limiting clock | Worst ratio | Margin | Route time |
| :--- | ---: | :--- | ---: | ---: | ---: |
| Recommended CI/default | 111 | clk_sys | 1.167x | 16.7% | 1:20 |
| Highest timing margin | 72 | clk_sys | 1.371x | 37.1% | 3:12 |
| Fastest timing PASS | 111 | clk_sys | 1.167x | 16.7% | 1:20 |
| Fastest PASS with >= 10% margin | 111 | clk_sys | 1.167x | 16.7% | 1:20 |

## Required clocks


Frozen netlist SHA-256: `d74ddc38c6244d6a18e68ae798b501c8a35881d3ea9bba49f290510c26e335e0`
- clk_sys: 25.00 MHz
- video pixel: 25.00 MHz
- TMDS x5: 125.00 MHz

## Per-clock closure

- clk_sys: 260/260
- video pixel: 260/260
- TMDS x5: 260/260

## Workflow configuration

- experiment_init_target_mhz: 25.00
- experiment_litedram_target_mhz: 60.01
- experiment_sys_target_mhz: board-default
- experiment_tmds_target_mhz: board-default
- experiment_video_target_mhz: board-default
- git_sha: 104a32d67872a7055154556fef28a03e8b7fd5bb
- hdmi_output_resolution: 640x480
- heap_critexp: 2
- heap_timingweight: 10
- max_parallel: 4
- netlist: build/fpga_ulx3s_85f.json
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
- sweep_dir: build/ulx3s-seed-sweep-25mhz-vga640-standard-rh0-swb1-dp0-tagp0-trm0-cap0
- synth_oss_cad_suite_version: 2026-12-05
- target: ulx3s-85f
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
| 72 | PASS | 34.28 | 49.62 | 253.23 | clk_sys_mhz | 1.371x | 3:12 |
| 68 | PASS | 33.13 | 49.25 | 235.46 | clk_sys_mhz | 1.325x | 3:03 |
| 228 | PASS | 33.13 | 45.00 | 214.00 | clk_sys_mhz | 1.325x | 1:40 |
| 145 | PASS | 32.95 | 45.56 | 215.75 | clk_sys_mhz | 1.318x | 2:00 |
| 174 | PASS | 32.94 | 46.54 | 220.80 | clk_sys_mhz | 1.318x | 4:09 |
| 118 | PASS | 32.84 | 52.45 | 242.54 | clk_sys_mhz | 1.314x | 3:49 |
| 94 | PASS | 32.81 | 48.90 | 235.90 | clk_sys_mhz | 1.312x | 3:21 |
| 131 | PASS | 32.77 | 47.03 | 227.01 | clk_sys_mhz | 1.311x | 4:27 |
| 13 | PASS | 32.62 | 45.40 | 244.74 | clk_sys_mhz | 1.305x | 2:49 |
| 159 | PASS | 32.58 | 45.56 | 235.90 | clk_sys_mhz | 1.303x | 2:34 |
| 205 | PASS | 32.85 | 44.09 | 162.87 | clk_tmds_mhz | 1.303x | 2:34 |
| 126 | PASS | 32.36 | 44.49 | 203.54 | clk_sys_mhz | 1.294x | 1:55 |
| 114 | PASS | 32.35 | 49.09 | 203.50 | clk_sys_mhz | 1.294x | 1:55 |
| 247 | PASS | 32.29 | 45.17 | 227.01 | clk_sys_mhz | 1.292x | 3:08 |
| 81 | PASS | 32.28 | 45.69 | 235.46 | clk_sys_mhz | 1.291x | 3:08 |
| 1 | PASS | 32.25 | 49.01 | 215.75 | clk_sys_mhz | 1.290x | 3:10 |
| 129 | PASS | 32.22 | 45.16 | 177.59 | clk_sys_mhz | 1.289x | 3:17 |
| 50 | PASS | 32.14 | 46.16 | 237.14 | clk_sys_mhz | 1.286x | 2:08 |
| 100 | PASS | 32.14 | 45.26 | 227.58 | clk_sys_mhz | 1.286x | 2:12 |
| 191 | PASS | 32.14 | 51.03 | 274.50 | clk_sys_mhz | 1.286x | 2:57 |

## Timing-passing seeds by combined margin

| Seed | Result | clk_sys | video pixel | TMDS x5 | Limiting | Worst ratio | Route time |
| ---: | :---: | ---: | ---: | ---: | :--- | ---: | ---: |
| 72 | PASS | 34.28 | 49.62 | 253.23 | clk_sys_mhz | 1.371x | 3:12 |
| 68 | PASS | 33.13 | 49.25 | 235.46 | clk_sys_mhz | 1.325x | 3:03 |
| 228 | PASS | 33.13 | 45.00 | 214.00 | clk_sys_mhz | 1.325x | 1:40 |
| 145 | PASS | 32.95 | 45.56 | 215.75 | clk_sys_mhz | 1.318x | 2:00 |
| 174 | PASS | 32.94 | 46.54 | 220.80 | clk_sys_mhz | 1.318x | 4:09 |
| 118 | PASS | 32.84 | 52.45 | 242.54 | clk_sys_mhz | 1.314x | 3:49 |
| 94 | PASS | 32.81 | 48.90 | 235.90 | clk_sys_mhz | 1.312x | 3:21 |
| 131 | PASS | 32.77 | 47.03 | 227.01 | clk_sys_mhz | 1.311x | 4:27 |
| 13 | PASS | 32.62 | 45.40 | 244.74 | clk_sys_mhz | 1.305x | 2:49 |
| 159 | PASS | 32.58 | 45.56 | 235.90 | clk_sys_mhz | 1.303x | 2:34 |
| 205 | PASS | 32.85 | 44.09 | 162.87 | clk_tmds_mhz | 1.303x | 2:34 |
| 126 | PASS | 32.36 | 44.49 | 203.54 | clk_sys_mhz | 1.294x | 1:55 |
| 114 | PASS | 32.35 | 49.09 | 203.50 | clk_sys_mhz | 1.294x | 1:55 |
| 247 | PASS | 32.29 | 45.17 | 227.01 | clk_sys_mhz | 1.292x | 3:08 |
| 81 | PASS | 32.28 | 45.69 | 235.46 | clk_sys_mhz | 1.291x | 3:08 |
| 1 | PASS | 32.25 | 49.01 | 215.75 | clk_sys_mhz | 1.290x | 3:10 |
| 129 | PASS | 32.22 | 45.16 | 177.59 | clk_sys_mhz | 1.289x | 3:17 |
| 50 | PASS | 32.14 | 46.16 | 237.14 | clk_sys_mhz | 1.286x | 2:08 |
| 100 | PASS | 32.14 | 45.26 | 227.58 | clk_sys_mhz | 1.286x | 2:12 |
| 191 | PASS | 32.14 | 51.03 | 274.50 | clk_sys_mhz | 1.286x | 2:57 |

## Fastest timing-passing seeds

| Seed | Result | clk_sys | video pixel | TMDS x5 | Limiting | Worst ratio | Route time |
| ---: | :---: | ---: | ---: | ---: | :--- | ---: | ---: |
| 111 | PASS | 29.18 | 52.94 | 264.48 | clk_sys_mhz | 1.167x | 1:20 |
| 30 | PASS | 28.50 | 53.95 | 275.94 | clk_sys_mhz | 1.140x | 1:24 |
| 216 | PASS | 30.22 | 52.51 | 227.01 | clk_sys_mhz | 1.209x | 1:26 |
| 29 | PASS | 28.01 | 51.29 | 196.97 | clk_sys_mhz | 1.120x | 1:27 |
| 70 | PASS | 26.38 | 46.72 | 245.88 | clk_sys_mhz | 1.055x | 1:28 |
| 59 | PASS | 29.82 | 55.50 | 198.45 | clk_sys_mhz | 1.193x | 1:30 |
| 36 | PASS | 26.85 | 56.13 | 273.75 | clk_sys_mhz | 1.074x | 1:33 |
| 56 | PASS | 28.27 | 44.87 | 242.01 | clk_sys_mhz | 1.131x | 1:33 |
| 242 | PASS | 29.63 | 50.97 | 294.72 | clk_sys_mhz | 1.185x | 1:33 |
| 61 | PASS | 27.26 | 51.33 | 242.54 | clk_sys_mhz | 1.090x | 1:36 |
| 51 | PASS | 29.75 | 45.30 | 253.36 | clk_sys_mhz | 1.190x | 1:37 |
| 169 | PASS | 29.50 | 53.80 | 251.76 | clk_sys_mhz | 1.180x | 1:39 |
| 228 | PASS | 33.13 | 45.00 | 214.00 | clk_sys_mhz | 1.325x | 1:40 |
| 226 | PASS | 31.12 | 55.33 | 301.30 | clk_sys_mhz | 1.245x | 1:41 |
| 243 | PASS | 27.52 | 44.55 | 260.35 | clk_sys_mhz | 1.101x | 1:41 |
| 31 | PASS | 27.64 | 43.89 | 227.01 | clk_sys_mhz | 1.106x | 1:42 |
| 138 | PASS | 30.41 | 46.28 | 196.35 | clk_sys_mhz | 1.216x | 1:43 |
| 99 | PASS | 29.76 | 54.30 | 289.86 | clk_sys_mhz | 1.190x | 1:44 |
| 45 | PASS | 28.86 | 44.44 | 250.44 | clk_sys_mhz | 1.154x | 1:45 |
| 58 | PASS | 29.00 | 52.18 | 244.02 | clk_sys_mhz | 1.160x | 1:45 |

The complete per-seed data is in `summary.csv`. Timing PASS/FAIL is
recomputed from the required clocks in the frozen sweep metadata.
`toolchain-performance.csv` records distributions and run provenance for comparison.

## Historical sweep (OSS CAD Suite 2026-07-20)

Apply updates to default ECP5 seeds in `scripts/ecp5-board-defaults.sh`.

From: https://github.com/gojimmypi/Hazard3-Doom/actions/runs/38148573801/job/114557646830

Using Hazard3 [7743b30](https://github.com/gojimmypi/Hazard3/tree/7743b3089b1ded8b74d0d51e201b3554e310b5a3) WIP: 
Merge ULX3S GPIO/reset and ULX5M support into ulx-doom-dev

The paths recorded below are historical workflow metadata from that run.
Current scripts keep netlists, logs, and sweep results under top-level `build/`.

## Generated ulx3s-85f seed sweep summary

- Synthesis duration: 1:13 (73 seconds)
- Seeds expected: 260
- Routes completed: 258
- Timed-out seeds: 2
- TIMEOUT seed values: 82, 139
- Timing-passing seeds: 106
- PASS seed values: 1, 2, 3, 6, 8, 14, 16, 17, 18, 22, 25, 27, 29, 35, 38, 41, 43, 44, 46, 51, 53, 54, 55, 60, 61, 65, 66, 72, 74, 78, 80, 81, 85, 86, 87, 90, 91, 94, 96, 99, 102, 103, 107, 108, 110, 111, 112, 115, 116, 117, 120, 123, 125, 127, 128, 131, 132, 133, 134, 135, 136, 137, 142, 145, 146, 147, 161, 163, 166, 167, 168, 169, 171, 172, 179, 181, 183, 184, 185, 189, 191, 193, 195, 199, 202, 207, 209, 210, 211, 212, 213, 214, 216, 218, 221, 223, 224, 227, 232, 233, 236, 240, 242, 248, 252, 256
- Best combined-margin PASS seed: 248
- Fastest timing-passing seed: 163
- Completed routes with timing failure: 152
- Route/tool failures: 0
- Missing seed results: 0

## Required clocks

- clk_sys: 50.00 MHz
- video pixel: 50.00 MHz
- TMDS x5: 250.00 MHz

## Per-clock closure

- clk_sys: 106/258
- video pixel: 258/258
- TMDS x5: 258/258

## Workflow configuration

- heap_critexp: 2
- heap_timingweight: 10
- max_parallel: 20
- netlist: build/fpga_ulx3s_85f.json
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
- sweep_dir: build/ulx3s-seed-sweep
- synth_oss_cad_suite_version: 2026-07-20
- target: ulx3s-85f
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
| 248 | PASS | 57.17 | 84.10 | 369.41 | clk_sys_mhz | 1.143x | 39:13 |
| 3 | PASS | 57.16 | 85.63 | 330.80 | clk_sys_mhz | 1.143x | 40:37 |
| 131 | PASS | 56.40 | 75.45 | 352.49 | clk_sys_mhz | 1.128x | 37:15 |
| 85 | PASS | 56.20 | 84.95 | 337.04 | clk_sys_mhz | 1.124x | 36:47 |
| 211 | PASS | 55.73 | 87.02 | 304.60 | clk_sys_mhz | 1.115x | 4:04 |
| 133 | PASS | 55.55 | 78.78 | 351.99 | clk_sys_mhz | 1.111x | 7:40 |
| 147 | PASS | 55.20 | 79.78 | 328.95 | clk_sys_mhz | 1.104x | 45:28 |
| 46 | PASS | 55.14 | 84.70 | 303.95 | clk_sys_mhz | 1.103x | 34:20 |
| 167 | PASS | 55.13 | 81.46 | 452.08 | clk_sys_mhz | 1.103x | 3:07 |
| 102 | PASS | 55.05 | 82.59 | 336.81 | clk_sys_mhz | 1.101x | 4:10 |
| 169 | PASS | 55.04 | 84.65 | 339.90 | clk_sys_mhz | 1.101x | 20:08 |
| 123 | PASS | 54.98 | 78.24 | 321.54 | clk_sys_mhz | 1.100x | 17:28 |
| 214 | PASS | 54.80 | 84.84 | 303.86 | clk_sys_mhz | 1.096x | 11:15 |
| 38 | PASS | 54.76 | 82.39 | 323.00 | clk_sys_mhz | 1.095x | 10:43 |
| 55 | PASS | 54.43 | 74.89 | 303.58 | clk_sys_mhz | 1.089x | 7:58 |
| 135 | PASS | 54.40 | 79.97 | 303.49 | clk_sys_mhz | 1.088x | 49:57 |
| 72 | PASS | 54.17 | 85.30 | 329.92 | clk_sys_mhz | 1.083x | 6:46 |
| 65 | PASS | 54.02 | 86.27 | 323.00 | clk_sys_mhz | 1.080x | 10:53 |
| 27 | PASS | 53.94 | 84.26 | 292.91 | clk_sys_mhz | 1.079x | 7:29 |
| 66 | PASS | 53.88 | 80.04 | 321.54 | clk_sys_mhz | 1.078x | 6:50 |

## Timing-passing seeds by combined margin

| Seed | Result | clk_sys | video pixel | TMDS x5 | Limiting | Worst ratio | Route time |
| ---: | :---: | ---: | ---: | ---: | :--- | ---: | ---: |
| 248 | PASS | 57.17 | 84.10 | 369.41 | clk_sys_mhz | 1.143x | 39:13 |
| 3 | PASS | 57.16 | 85.63 | 330.80 | clk_sys_mhz | 1.143x | 40:37 |
| 131 | PASS | 56.40 | 75.45 | 352.49 | clk_sys_mhz | 1.128x | 37:15 |
| 85 | PASS | 56.20 | 84.95 | 337.04 | clk_sys_mhz | 1.124x | 36:47 |
| 211 | PASS | 55.73 | 87.02 | 304.60 | clk_sys_mhz | 1.115x | 4:04 |
| 133 | PASS | 55.55 | 78.78 | 351.99 | clk_sys_mhz | 1.111x | 7:40 |
| 147 | PASS | 55.20 | 79.78 | 328.95 | clk_sys_mhz | 1.104x | 45:28 |
| 46 | PASS | 55.14 | 84.70 | 303.95 | clk_sys_mhz | 1.103x | 34:20 |
| 167 | PASS | 55.13 | 81.46 | 452.08 | clk_sys_mhz | 1.103x | 3:07 |
| 102 | PASS | 55.05 | 82.59 | 336.81 | clk_sys_mhz | 1.101x | 4:10 |
| 169 | PASS | 55.04 | 84.65 | 339.90 | clk_sys_mhz | 1.101x | 20:08 |
| 123 | PASS | 54.98 | 78.24 | 321.54 | clk_sys_mhz | 1.100x | 17:28 |
| 214 | PASS | 54.80 | 84.84 | 303.86 | clk_sys_mhz | 1.096x | 11:15 |
| 38 | PASS | 54.76 | 82.39 | 323.00 | clk_sys_mhz | 1.095x | 10:43 |
| 55 | PASS | 54.43 | 74.89 | 303.58 | clk_sys_mhz | 1.089x | 7:58 |
| 135 | PASS | 54.40 | 79.97 | 303.49 | clk_sys_mhz | 1.088x | 49:57 |
| 72 | PASS | 54.17 | 85.30 | 329.92 | clk_sys_mhz | 1.083x | 6:46 |
| 65 | PASS | 54.02 | 86.27 | 323.00 | clk_sys_mhz | 1.080x | 10:53 |
| 27 | PASS | 53.94 | 84.26 | 292.91 | clk_sys_mhz | 1.079x | 7:29 |
| 66 | PASS | 53.88 | 80.04 | 321.54 | clk_sys_mhz | 1.078x | 6:50 |

## Fastest timing-passing seeds

| Seed | Result | clk_sys | video pixel | TMDS x5 | Limiting | Worst ratio | Route time |
| ---: | :---: | ---: | ---: | ---: | :--- | ---: | ---: |
| 163 | PASS | 50.12 | 82.42 | 317.97 | clk_sys_mhz | 1.002x | 1:52 |
| 54 | PASS | 51.32 | 76.30 | 400.16 | clk_sys_mhz | 1.026x | 1:57 |
| 1 | PASS | 50.07 | 88.87 | 421.94 | clk_sys_mhz | 1.001x | 2:04 |
| 167 | PASS | 55.13 | 81.46 | 452.08 | clk_sys_mhz | 1.103x | 3:07 |
| 181 | PASS | 50.94 | 86.49 | 393.24 | clk_sys_mhz | 1.019x | 3:14 |
| 134 | PASS | 53.81 | 83.44 | 390.17 | clk_sys_mhz | 1.076x | 3:17 |
| 191 | PASS | 51.12 | 82.64 | 390.17 | clk_sys_mhz | 1.022x | 3:47 |
| 211 | PASS | 55.73 | 87.02 | 304.60 | clk_sys_mhz | 1.115x | 4:04 |
| 102 | PASS | 55.05 | 82.59 | 336.81 | clk_sys_mhz | 1.101x | 4:10 |
| 53 | PASS | 52.75 | 85.21 | 369.28 | clk_sys_mhz | 1.055x | 4:17 |
| 74 | PASS | 51.57 | 76.56 | 408.33 | clk_sys_mhz | 1.031x | 4:20 |
| 2 | PASS | 52.88 | 85.56 | 369.28 | clk_sys_mhz | 1.058x | 4:55 |
| 179 | PASS | 51.37 | 84.08 | 384.02 | clk_sys_mhz | 1.027x | 5:09 |
| 18 | PASS | 50.67 | 86.42 | 397.14 | clk_sys_mhz | 1.013x | 5:20 |
| 94 | PASS | 51.33 | 85.11 | 397.77 | clk_sys_mhz | 1.027x | 5:40 |
| 80 | PASS | 50.14 | 84.85 | 320.92 | clk_sys_mhz | 1.003x | 5:43 |
| 209 | PASS | 50.63 | 79.43 | 354.48 | clk_sys_mhz | 1.013x | 5:56 |
| 120 | PASS | 50.02 | 85.52 | 324.57 | clk_sys_mhz | 1.000x | 6:17 |
| 202 | PASS | 53.67 | 78.21 | 323.00 | clk_sys_mhz | 1.073x | 6:23 |
| 35 | PASS | 53.39 | 84.08 | 352.49 | clk_sys_mhz | 1.068x | 6:40 |

The complete per-seed data is in `summary.csv`. Timing PASS/FAIL is
recomputed from the required clocks in the frozen sweep metadata.
