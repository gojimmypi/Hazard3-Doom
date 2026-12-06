# ulx5m-gs seed sweep summary

## OSS CAD Suite 2026-12-05

From: https://github.com/gojimmypi/Hazard3-Doom/actions/runs/47555008189

Default routing settings: `scripts/gatemate-board-defaults.sh`.

## Generated ulx5m-gs seed sweep summary

- Synthesis duration: 0:13 (13 seconds)
- Seeds expected: 260
- Routes completed: 260
- Timed-out seeds: 0
- TIMEOUT seed values: none
- Timing-passing seeds: 260
- PASS seed values: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 75, 76, 77, 78, 79, 80, 81, 82, 83, 84, 85, 86, 87, 88, 89, 90, 91, 92, 93, 94, 95, 96, 97, 98, 99, 100, 101, 102, 103, 104, 105, 106, 107, 108, 109, 110, 111, 112, 113, 114, 115, 116, 117, 118, 119, 120, 121, 122, 123, 124, 125, 126, 127, 128, 129, 130, 131, 132, 133, 134, 135, 136, 137, 138, 139, 140, 141, 142, 143, 144, 145, 146, 147, 148, 149, 150, 151, 152, 153, 154, 155, 156, 157, 158, 159, 160, 161, 162, 163, 164, 165, 166, 167, 168, 169, 170, 171, 172, 173, 174, 175, 176, 177, 178, 179, 180, 181, 182, 183, 184, 185, 186, 187, 188, 189, 190, 191, 192, 193, 194, 195, 196, 197, 198, 199, 200, 201, 202, 203, 204, 205, 206, 207, 208, 209, 210, 211, 212, 213, 214, 215, 216, 217, 218, 219, 220, 221, 222, 223, 224, 225, 226, 227, 228, 229, 230, 231, 232, 233, 234, 235, 236, 237, 238, 239, 240, 241, 242, 243, 244, 245, 246, 247, 248, 249, 250, 251, 252, 253, 254, 255, 256, 257, 258, 259, 260
- Best combined-margin PASS seed: 53
- Fastest timing-passing seed: 5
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
| Recommended CI/default | 5 | clk_sys | 1.377x | 37.7% | 1:17 |
| Highest timing margin | 53 | clk_sys | 1.512x | 51.2% | 1:55 |
| Fastest timing PASS | 5 | clk_sys | 1.377x | 37.7% | 1:17 |
| Fastest PASS with >= 10% margin | 5 | clk_sys | 1.377x | 37.7% | 1:17 |

## Required clocks


Frozen netlist SHA-256: `6d3f1945d06bf2c82452111b5a84ee719ff946fe155b28003d4c376b1435c556`
- clk_sys: 12.00 MHz

## Per-clock closure

- clk_sys: 260/260

## Workflow configuration

- experiment_init_target_mhz: 25.00
- experiment_litedram_target_mhz: 60.01
- experiment_sys_target_mhz: board-default
- experiment_tmds_target_mhz: board-default
- experiment_video_target_mhz: board-default
- git_sha: 104a32d67872a7055154556fef28a03e8b7fd5bb
- hdmi_output_resolution: headless
- heap_critexp: 2
- heap_timingweight: 10
- max_parallel: 4
- netlist: build/ulx5m-gs/sweep-synth/fpga_ulx5m_gs.json
- nextpnr_extra_args: (none)
- nextpnr_version: "nextpnr-himbaechel" -- Next Generation Place and Route (Version nextpnr-0.11.1-146-gff473630)
- packer_name: gmpack
- packer_sha256: 244094253e1a740f3e13f90d21f280dc4c1952277284a9fb027ede84198db1a6
- placer: heap
- retain_bitstreams: false
- route_constraint: third_party/Hazard3/example_soc/synth/fpga_ulx5m_gs.ccf
- route_kill_after_seconds: 30
- route_oss_cad_suite_version: 2026-12-05
- route_timeout_seconds: 540
- router: router2
- router2_alt_weights: false
- seed_first: 1
- seed_kill_after_seconds: 30
- seed_last: 260
- seed_timeout_seconds: 600
- seeds_per_job: 2
- sweep_dir: build/ulx5m-gs-seed-sweep-beta0p6
- synth_oss_cad_suite_version: 2026-12-05
- target: ulx5m-gs
- timing_constraint: third_party/Hazard3/example_soc/synth/fpga_ulx5m_gs.sdc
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

| Seed | Result | clk_sys | Limiting | Worst ratio | Route time |
| ---: | :---: | ---: | :--- | ---: | ---: |
| 53 | PASS | 18.15 | clk_sys_mhz | 1.512x | 1:55 |
| 88 | PASS | 17.92 | clk_sys_mhz | 1.493x | 1:32 |
| 102 | PASS | 17.84 | clk_sys_mhz | 1.487x | 2:16 |
| 149 | PASS | 17.67 | clk_sys_mhz | 1.472x | 2:01 |
| 33 | PASS | 17.62 | clk_sys_mhz | 1.468x | 1:50 |
| 151 | PASS | 17.58 | clk_sys_mhz | 1.465x | 1:43 |
| 112 | PASS | 17.56 | clk_sys_mhz | 1.463x | 2:01 |
| 226 | PASS | 17.54 | clk_sys_mhz | 1.462x | 1:56 |
| 250 | PASS | 17.54 | clk_sys_mhz | 1.462x | 1:50 |
| 187 | PASS | 17.44 | clk_sys_mhz | 1.453x | 1:54 |
| 29 | PASS | 17.42 | clk_sys_mhz | 1.452x | 2:05 |
| 89 | PASS | 17.39 | clk_sys_mhz | 1.449x | 1:54 |
| 73 | PASS | 17.37 | clk_sys_mhz | 1.448x | 1:44 |
| 172 | PASS | 17.37 | clk_sys_mhz | 1.448x | 1:19 |
| 260 | PASS | 17.37 | clk_sys_mhz | 1.448x | 1:47 |
| 32 | PASS | 17.36 | clk_sys_mhz | 1.447x | 2:02 |
| 195 | PASS | 17.36 | clk_sys_mhz | 1.447x | 2:01 |
| 130 | PASS | 17.35 | clk_sys_mhz | 1.446x | 1:58 |
| 123 | PASS | 17.34 | clk_sys_mhz | 1.445x | 1:37 |
| 233 | PASS | 17.34 | clk_sys_mhz | 1.445x | 2:11 |

## Timing-passing seeds by combined margin

| Seed | Result | clk_sys | Limiting | Worst ratio | Route time |
| ---: | :---: | ---: | :--- | ---: | ---: |
| 53 | PASS | 18.15 | clk_sys_mhz | 1.512x | 1:55 |
| 88 | PASS | 17.92 | clk_sys_mhz | 1.493x | 1:32 |
| 102 | PASS | 17.84 | clk_sys_mhz | 1.487x | 2:16 |
| 149 | PASS | 17.67 | clk_sys_mhz | 1.472x | 2:01 |
| 33 | PASS | 17.62 | clk_sys_mhz | 1.468x | 1:50 |
| 151 | PASS | 17.58 | clk_sys_mhz | 1.465x | 1:43 |
| 112 | PASS | 17.56 | clk_sys_mhz | 1.463x | 2:01 |
| 226 | PASS | 17.54 | clk_sys_mhz | 1.462x | 1:56 |
| 250 | PASS | 17.54 | clk_sys_mhz | 1.462x | 1:50 |
| 187 | PASS | 17.44 | clk_sys_mhz | 1.453x | 1:54 |
| 29 | PASS | 17.42 | clk_sys_mhz | 1.452x | 2:05 |
| 89 | PASS | 17.39 | clk_sys_mhz | 1.449x | 1:54 |
| 73 | PASS | 17.37 | clk_sys_mhz | 1.448x | 1:44 |
| 172 | PASS | 17.37 | clk_sys_mhz | 1.448x | 1:19 |
| 260 | PASS | 17.37 | clk_sys_mhz | 1.448x | 1:47 |
| 32 | PASS | 17.36 | clk_sys_mhz | 1.447x | 2:02 |
| 195 | PASS | 17.36 | clk_sys_mhz | 1.447x | 2:01 |
| 130 | PASS | 17.35 | clk_sys_mhz | 1.446x | 1:58 |
| 123 | PASS | 17.34 | clk_sys_mhz | 1.445x | 1:37 |
| 233 | PASS | 17.34 | clk_sys_mhz | 1.445x | 2:11 |

## Fastest timing-passing seeds

| Seed | Result | clk_sys | Limiting | Worst ratio | Route time |
| ---: | :---: | ---: | :--- | ---: | ---: |
| 5 | PASS | 16.52 | clk_sys_mhz | 1.377x | 1:17 |
| 172 | PASS | 17.37 | clk_sys_mhz | 1.448x | 1:19 |
| 119 | PASS | 16.27 | clk_sys_mhz | 1.356x | 1:23 |
| 164 | PASS | 16.33 | clk_sys_mhz | 1.361x | 1:23 |
| 163 | PASS | 16.93 | clk_sys_mhz | 1.411x | 1:26 |
| 246 | PASS | 16.13 | clk_sys_mhz | 1.344x | 1:26 |
| 171 | PASS | 16.24 | clk_sys_mhz | 1.353x | 1:29 |
| 155 | PASS | 16.78 | clk_sys_mhz | 1.398x | 1:30 |
| 209 | PASS | 16.50 | clk_sys_mhz | 1.375x | 1:31 |
| 6 | PASS | 16.92 | clk_sys_mhz | 1.410x | 1:32 |
| 88 | PASS | 17.92 | clk_sys_mhz | 1.493x | 1:32 |
| 120 | PASS | 16.54 | clk_sys_mhz | 1.378x | 1:32 |
| 18 | PASS | 16.97 | clk_sys_mhz | 1.414x | 1:33 |
| 91 | PASS | 16.10 | clk_sys_mhz | 1.342x | 1:33 |
| 210 | PASS | 16.78 | clk_sys_mhz | 1.398x | 1:33 |
| 245 | PASS | 16.98 | clk_sys_mhz | 1.415x | 1:33 |
| 98 | PASS | 16.54 | clk_sys_mhz | 1.378x | 1:34 |
| 259 | PASS | 17.11 | clk_sys_mhz | 1.426x | 1:34 |
| 46 | PASS | 17.00 | clk_sys_mhz | 1.417x | 1:35 |
| 124 | PASS | 16.99 | clk_sys_mhz | 1.416x | 1:35 |

The complete per-seed data is in `summary.csv`. Timing PASS/FAIL is
recomputed from the required clocks in the frozen sweep metadata.
`toolchain-performance.csv` records distributions and run provenance for comparison.

## Historical sweep (OSS CAD Suite 2026-07-20)

Apply updates to default GateMate seeds in `scripts/ecp5-board-defaults.sh`.

From: https://github.com/gojimmypi/Hazard3-Doom/actions/runs/38313653780/job/115036324942

Using Hazard3 [7743b30](https://github.com/gojimmypi/Hazard3/tree/7743b3089b1ded8b74d0d51e201b3554e310b5a3) WIP: 
Merge ULX3S GPIO/reset and ULX5M support into ulx-doom-dev

The paths recorded below are historical workflow metadata from that run.
Current scripts keep netlists, logs, and sweep results under top-level `build/`.

## Generatedulx5m-gs seed sweep summary

- Synthesis duration: 0:37 (37 seconds)
- Seeds expected: 260
- Routes completed: 249
- Timed-out seeds: 11
- TIMEOUT seed values: 8, 9, 13, 35, 41, 77, 99, 105, 145, 168, 203
- Timing-passing seeds: 178
- PASS seed values: 2, 3, 5, 6, 7, 11, 12, 15, 16, 17, 18, 19, 21, 22, 24, 25, 26, 28, 32, 33, 34, 37, 38, 39, 40, 42, 48, 49, 51, 52, 53, 59, 61, 63, 64, 65, 66, 67, 68, 69, 70, 72, 74, 76, 79, 83, 84, 85, 86, 90, 91, 92, 93, 95, 97, 98, 100, 101, 102, 104, 106, 107, 108, 111, 112, 113, 114, 115, 116, 117, 118, 121, 122, 123, 124, 125, 126, 127, 128, 129, 130, 131, 133, 134, 135, 138, 139, 140, 141, 142, 143, 144, 147, 148, 150, 151, 153, 155, 156, 157, 158, 159, 160, 161, 162, 163, 164, 165, 167, 169, 170, 171, 172, 173, 174, 175, 176, 178, 179, 180, 183, 185, 186, 187, 188, 190, 192, 193, 196, 199, 200, 201, 202, 205, 206, 207, 208, 209, 210, 211, 212, 213, 214, 215, 216, 218, 220, 221, 222, 223, 224, 225, 227, 228, 230, 231, 233, 234, 235, 238, 239, 240, 243, 244, 246, 247, 248, 249, 250, 251, 252, 253, 254, 255, 256, 257, 259, 260
- Best combined-margin PASS seed: 101
- Fastest timing-passing seed: 16
- Completed routes with timing failure: 71
- Route/tool failures: 0
- Missing seed results: 0

## Required clocks

- clk_sys: 12.00 MHz

## Per-clock closure

- clk_sys: 179/249

## Workflow configuration

- heap_critexp: 2
- heap_timingweight: 10
- max_parallel: 20
- netlist: build/ulx5m-gs/sweep-synth/fpga_ulx5m_gs.json
- nextpnr_extra_args: (none)
- placer: heap
- retain_bitstreams: false
- route_constraint: third_party/Hazard3/example_soc/synth/fpga_ulx5m_gs.ccf
- route_kill_after_seconds: 30
- route_oss_cad_suite_version: 2026-07-20
- route_timeout_seconds: 540
- router: router2
- router2_alt_weights: false
- seed_first: 1
- seed_kill_after_seconds: 30
- seed_last: 260
- seed_timeout_seconds: 600
- seeds_per_job: 2
- sweep_dir: build/ulx5m-gs-seed-sweep-beta0p6
- synth_oss_cad_suite_version: 2026-07-20
- target: ulx5m-gs
- timing_constraint: third_party/Hazard3/example_soc/synth/fpga_ulx5m_gs.sdc
- tmg_ripup: false
- ulx3s_12f_memory_profile: 32m
- ulx3s_85f_extended_modes: 1
- ulx4m_litedram_cpu: serv
- ulx4m_sys_clk_mhz: 40
- ulx5m_heap_beta: 0.6
- ulx5m_sys_clk_mhz: 12

## Closest to full timing closure

| Seed | Result | clk_sys | Limiting | Worst ratio | Route time |
| ---: | :---: | ---: | :--- | ---: | ---: |
| 101 | PASS | 14.12 | clk_sys_mhz | 1.177x | 1:18 |
| 102 | PASS | 13.74 | clk_sys_mhz | 1.145x | 1:15 |
| 16 | PASS | 13.71 | clk_sys_mhz | 1.143x | 1:07 |
| 207 | PASS | 13.61 | clk_sys_mhz | 1.134x | 1:49 |
| 65 | PASS | 13.47 | clk_sys_mhz | 1.123x | 1:33 |
| 59 | PASS | 13.46 | clk_sys_mhz | 1.122x | 1:33 |
| 107 | PASS | 13.43 | clk_sys_mhz | 1.119x | 1:25 |
| 91 | PASS | 13.38 | clk_sys_mhz | 1.115x | 1:43 |
| 117 | PASS | 13.36 | clk_sys_mhz | 1.113x | 1:32 |
| 196 | PASS | 13.34 | clk_sys_mhz | 1.112x | 1:17 |
| 104 | PASS | 13.33 | clk_sys_mhz | 1.111x | 1:36 |
| 67 | PASS | 13.32 | clk_sys_mhz | 1.110x | 1:54 |
| 160 | PASS | 13.32 | clk_sys_mhz | 1.110x | 1:21 |
| 131 | PASS | 13.28 | clk_sys_mhz | 1.107x | 1:32 |
| 225 | PASS | 13.28 | clk_sys_mhz | 1.107x | 1:13 |
| 246 | PASS | 13.25 | clk_sys_mhz | 1.104x | 1:35 |
| 49 | PASS | 13.19 | clk_sys_mhz | 1.099x | 1:35 |
| 130 | PASS | 13.19 | clk_sys_mhz | 1.099x | 1:44 |
| 174 | PASS | 13.19 | clk_sys_mhz | 1.099x | 1:39 |
| 249 | PASS | 13.16 | clk_sys_mhz | 1.097x | 1:18 |

## Timing-passing seeds by combined margin

| Seed | Result | clk_sys | Limiting | Worst ratio | Route time |
| ---: | :---: | ---: | :--- | ---: | ---: |
| 101 | PASS | 14.12 | clk_sys_mhz | 1.177x | 1:18 |
| 102 | PASS | 13.74 | clk_sys_mhz | 1.145x | 1:15 |
| 16 | PASS | 13.71 | clk_sys_mhz | 1.143x | 1:07 |
| 207 | PASS | 13.61 | clk_sys_mhz | 1.134x | 1:49 |
| 65 | PASS | 13.47 | clk_sys_mhz | 1.123x | 1:33 |
| 59 | PASS | 13.46 | clk_sys_mhz | 1.122x | 1:33 |
| 107 | PASS | 13.43 | clk_sys_mhz | 1.119x | 1:25 |
| 91 | PASS | 13.38 | clk_sys_mhz | 1.115x | 1:43 |
| 117 | PASS | 13.36 | clk_sys_mhz | 1.113x | 1:32 |
| 196 | PASS | 13.34 | clk_sys_mhz | 1.112x | 1:17 |
| 104 | PASS | 13.33 | clk_sys_mhz | 1.111x | 1:36 |
| 67 | PASS | 13.32 | clk_sys_mhz | 1.110x | 1:54 |
| 160 | PASS | 13.32 | clk_sys_mhz | 1.110x | 1:21 |
| 131 | PASS | 13.28 | clk_sys_mhz | 1.107x | 1:32 |
| 225 | PASS | 13.28 | clk_sys_mhz | 1.107x | 1:13 |
| 246 | PASS | 13.25 | clk_sys_mhz | 1.104x | 1:35 |
| 49 | PASS | 13.19 | clk_sys_mhz | 1.099x | 1:35 |
| 130 | PASS | 13.19 | clk_sys_mhz | 1.099x | 1:44 |
| 174 | PASS | 13.19 | clk_sys_mhz | 1.099x | 1:39 |
| 249 | PASS | 13.16 | clk_sys_mhz | 1.097x | 1:18 |

## Fastest timing-passing seeds

| Seed | Result | clk_sys | Limiting | Worst ratio | Route time |
| ---: | :---: | ---: | :--- | ---: | ---: |
| 16 | PASS | 13.71 | clk_sys_mhz | 1.143x | 1:07 |
| 76 | PASS | 12.14 | clk_sys_mhz | 1.012x | 1:07 |
| 222 | PASS | 12.38 | clk_sys_mhz | 1.032x | 1:09 |
| 15 | PASS | 12.21 | clk_sys_mhz | 1.018x | 1:12 |
| 61 | PASS | 12.09 | clk_sys_mhz | 1.008x | 1:12 |
| 176 | PASS | 13.02 | clk_sys_mhz | 1.085x | 1:12 |
| 95 | PASS | 13.04 | clk_sys_mhz | 1.087x | 1:13 |
| 225 | PASS | 13.28 | clk_sys_mhz | 1.107x | 1:13 |
| 254 | PASS | 12.20 | clk_sys_mhz | 1.017x | 1:13 |
| 64 | PASS | 12.44 | clk_sys_mhz | 1.037x | 1:14 |
| 126 | PASS | 12.43 | clk_sys_mhz | 1.036x | 1:14 |
| 175 | PASS | 12.56 | clk_sys_mhz | 1.047x | 1:14 |
| 199 | PASS | 12.53 | clk_sys_mhz | 1.044x | 1:14 |
| 24 | PASS | 12.70 | clk_sys_mhz | 1.058x | 1:15 |
| 102 | PASS | 13.74 | clk_sys_mhz | 1.145x | 1:15 |
| 167 | PASS | 12.13 | clk_sys_mhz | 1.011x | 1:16 |
| 39 | PASS | 12.52 | clk_sys_mhz | 1.043x | 1:17 |
| 52 | PASS | 12.32 | clk_sys_mhz | 1.027x | 1:17 |
| 83 | PASS | 12.16 | clk_sys_mhz | 1.013x | 1:17 |
| 196 | PASS | 13.34 | clk_sys_mhz | 1.112x | 1:17 |

The complete per-seed data is in `summary.csv`. Timing PASS/FAIL is
recomputed from the required clocks in the frozen sweep metadata.
