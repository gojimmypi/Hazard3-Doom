ECP5 Timing and Seed Sweeps
===========================

Hazard3-Doom uses repeated nextpnr-ecp5 place-and-route runs to characterize
ECP5 timing, select useful seeds, compare place-and-route settings, and catch
timing regressions after RTL or generated-core changes. The same sweep scripts
are used locally and by the GitHub Actions ``FPGA seed sweep`` workflow.

A sweep is more than a search for a lucky seed. It is also a reproducible
experiment: synthesize one netlist, route that exact netlist many times, record
the toolchain and configuration, and compare every required clock domain.

Board defaults and overrides
----------------------------

Default routing seeds and HeAP timing weights are defined per board in
``scripts/ecp5-board-defaults.sh`` and shared with production builds. Use
``SWEEP_NEXTPNR_HEAP_TIMINGWEIGHT`` to test a different sweep weight; use
``NEXTPNR_HEAP_TIMINGWEIGHT`` to override the production build. Record the
selected seed, netlist hash, tool versions, and all tuning arguments with
sweep results.

For the October 2026 ULX4M-LD 40 MHz SERV netlist with SHA256
``9403efe0ff3fb55866be8afbfed0261a5769dd98e4c150fa81aa3520f5ea3173``,
seed 8 passed at HeAP weight 30: ``clk_sys`` 40.47 MHz, LiteDRAM clocks
65.71 / 66.05 MHz. This is a routed timing result, not a hardware
qualification. Seed 8 at weight 10 reached 40.82 MHz on the same sweep
series; keep routing weights consistent when comparing seeds.

The December 2026 results and selected seeds are listed in
:doc:`board-profiles`. The recommendation favors the shortest route among
seeds passing every required clock with at least 10% worst-clock margin.
Margin is the minimum of (routed Fmax / required frequency - 1) across
all required clocks. If no passing seed reaches 10%, select the passing
seed with the highest such margin. The 10% threshold is a preference,
not a timing requirement.

Why seeds matter
----------------

nextpnr uses the seed to influence randomized decisions in placement and
routing. Different seeds therefore explore different legal implementations of
the same synthesized design. A seed can improve one clock domain while making
another worse.

The seed does **not** repair an RTL timing problem, and seed numbers do not have
an inherent quality ordering. Seed 250 is not intrinsically better than seed 5.
A seed that passed an older netlist should be treated only as a historical
reference after any material change to RTL, generated LiteDRAM code, clocks,
memory geometry, framebuffer structure, constraints, synthesis settings, or
CAD tools.

For meaningful A/B experiments, use the **same seed set** for each configuration.
That makes a placer, router, or synthesis change easier to distinguish from
ordinary seed-to-seed variation.

What counts as a timing pass
----------------------------

A routed seed passes only when every required clock for that target meets its
constraint in the same route. The sweep scripts parse nextpnr timing results and
write a target-specific CSV result for each seed.

Current nominal timing requirements are:

.. list-table:: Required routed clocks
   :header-rows: 1
   :widths: 22 18 18 18 18 18

   * - Target
     - ``clk_sys``
     - LiteDRAM user
     - Video pixel
     - TMDS x5
     - LiteDRAM init
   * - ULX3S 85F
     - 25 MHz (40/50 experimental)
     - n/a
     - 25 MHz
     - 125 MHz
     - n/a
   * - ULX3S 12F / 45F
     - 40 MHz
     - n/a
     - 50 MHz
     - 250 MHz
     - n/a
   * - ULX4M-LD 85F
     - Selected by workflow; 40 MHz default
     - 60.01 MHz
     - 50 MHz
     - 250 MHz
     - 25 MHz
   * - ULX5M-GS
     - 12 MHz
     - n/a
     - n/a
     - n/a
     - n/a

A line such as ``1 warning, 0 errors`` is not enough to determine timing status.
Likewise, a route process can exit successfully while the timing result is
``FAIL`` because the sweep intentionally uses nextpnr's timing-allow-fail mode
to collect data from routes that miss timing.

Qualified ULX4M-LD 40/60 MHz checkpoint
---------------------------------------

The current hardware-qualified ULX4M-LD checkpoint uses:

.. code-block:: text

   Hazard3/AHB:          40 MHz
   LiteDRAM user:        60 MHz
   LiteDRAM reference:   25 MHz
   LiteDRAM init:        25 MHz
   LiteDRAM init CPU:    SERV
   nextpnr placer:       heap
   timingweight:         30
   critexp:              3
   timing-driven rip-up: enabled
   seed:                 2

The frozen synthesized netlist SHA256 is:

.. code-block:: text

   160c536b12e46667990c887571da6f443ccc6c5a2ba644033db43fc783ea9453

For that exact netlist, seed 2 reached ``clk_sys`` 43.94 MHz and the LiteDRAM
user clock 67.81 MHz, passing the 40/60 MHz requirements. The exact locally
hardware-tested bitstream SHA256 is:

.. code-block:: text

   294602982dfc4a9906961f2e8b6f43de925d8c11a7e5e6bb0f5e392965a868de

The same netlist and seeds did **not** close reliably with the earlier HeAP
``timingweight=10``, ``critexp=2``, no-rip-up defaults. This is why the sweep
metadata must record placer/router tuning in addition to seed and netlist hash.

Static timing was followed by real DDR qualification on the Micron-populated
board. The route passed the 1 MiB sequential test, complete 64 MiB sparse alias
test, four-region pseudorandom test, repeated ``q`` qualification, 40 MiB heap
stress, Doom memory/timer smoke test, and copied RV32 execution from DDR. Do
not label a new route hardware-qualified based only on nextpnr timing.

To reproduce the known-good routing experiment against an already-frozen
matching netlist:

.. code-block:: bash

   SWEEP_SKIP_SYNTH=1 \
   SWEEP_JOBS=1 \
   SWEEP_ROUTE_TIMEOUT_SECONDS=1200 \
   SWEEP_NEXTPNR_HEAP_TIMINGWEIGHT=30 \
   SWEEP_NEXTPNR_HEAP_CRITEXP=3 \
   SWEEP_NEXTPNR_TMG_RIPUP=1 \
       ./scripts/sweep-ecp5.sh ulx4m-ld-85f 2

Only use ``SWEEP_SKIP_SYNTH=1`` after verifying the frozen netlist hash and all
profile metadata. A rebuilt monitor preload, DDR-device profile, generated
LiteDRAM core, clock, RTL change, or synthesis-tool change invalidates the
frozen-netlist comparison and requires a new synthesis followed by a new sweep.


Retaining an ULX4M-LD hardware-test bitstream
---------------------------------------------

To retain a timing-passing ULX4M-LD bitstream, enable packing in the same
route invocation. Run from Ubuntu/WSL Bash with the exact installed FPGA
selected and a matching frozen netlist. Example using the historical seed-2
route settings (not a new hardware qualification):

.. code-block:: bash

   SWEEP_SKIP_SYNTH=1 \
   SWEEP_PACK_BITSTREAMS=1 \
   SWEEP_JOBS=1 \
   SWEEP_ROUTE_TIMEOUT_SECONDS=1200 \
   SWEEP_NEXTPNR_HEAP_TIMINGWEIGHT=30 \
   SWEEP_NEXTPNR_HEAP_CRITEXP=3 \
   SWEEP_NEXTPNR_TMG_RIPUP=1 \
       ./scripts/sweep-ecp5.sh ulx4m-ld-85f 2

The sweep packs the same routed configuration using the selected FPGA IDCODE.
Do not reroute with different settings merely to generate a bitstream. Verify
the netlist hash, routing settings, seed and bitstream SHA256 before hardware
testing. In CI, set ``retain_bitstreams=true``.

Local sweep workflow
--------------------

The target dispatcher is ``scripts/sweep-ecp5.sh``. The target-specific scripts
provide convenient direct entry points:

.. code-block:: bash

   ./scripts/sweep-ecp5.sh --list-targets
   ./scripts/sweep-ulx3s-85f.sh 1-32
   ./scripts/sweep-ulx3s-12f.sh 1-32
   ./scripts/sweep-ulx3s-45f.sh 1-32
   ./scripts/sweep-ulx4m-ld.sh 1-32

Local parallelism is controlled with ``SWEEP_JOBS``. For example:

.. code-block:: bash

   SWEEP_JOBS=8 ./scripts/sweep-ulx4m-ld.sh 1-32

Each local nextpnr process can consume hundreds of MiB of memory. Increasing
``SWEEP_JOBS`` can shorten wall-clock time, but only until CPU, RAM, storage, or
WSL/host scheduling becomes the bottleneck.

.. _fig-concurrent-nextpnr-ecp5:

.. figure:: ../images/concurrent-nextpnr-ecp5.png
   :alt: Multiple concurrent nextpnr-ecp5 processes during a local sweep
   :class: screenshot

   Multiple local nextpnr-ecp5 routes can run concurrently. Size
   ``SWEEP_JOBS`` for the machine rather than simply choosing the largest value.

The sweep flow normally synthesizes once and reuses that netlist for all seeds.
``SWEEP_SKIP_SYNTH=1`` is useful only when the existing netlist is known to
match the current target, source, clock, and feature settings. When in doubt,
regenerate the netlist.

GitHub Actions sweep
--------------------

The repository workflow is currently
``.github/workflows/ulx4m-ld-seed-sweep.yml``. Its displayed name is
``FPGA seed sweep`` and its target selector supports ULX3S 85F, ULX3S 12F, ULX3S 45F,
ULX4M-LD 85F, and headless ULX5M-GS.

The workflow is manually started with ``workflow_dispatch``. It deliberately
separates synthesis from routing so every route job works from the same frozen
netlist.

Workflow concurrency is grouped by target and Git ref with
``cancel-in-progress: false``. A second run for the same target/ref is therefore
not used to cancel a sweep that is already collecting results.

Configurable clock targets, ECP5 device and HDMI output
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Board, device and physical clocks are independent settings. The defaults below
are design baselines, not proof of hardware compatibility or timing closure.
All ECP5 workflow targets use ``CABGA381``. System clock choices are in MHz.

.. list-table::
   :header-rows: 1

   * - Target
     - Default part
     - System MHz
     - Pixel MHz
     - TMDS MHz
     - Raster
   * - ``ulx3s-85f``
     - ``LFE5U-85F-6``
     - ``25 (25/40/50)``
     - ``25``
     - ``125``
     - ``640x480``
   * - ``ulx3s-12f``
     - ``LFE5U-12F-6``
     - ``40``
     - ``50``
     - ``250``
     - ``1024x600``
   * - ``ulx3s-45f``
     - ``LFE5U-45F-6``
     - ``40``
     - ``50``
     - ``250``
     - ``1024x600``
   * - ``ulx4m-ld-85f``
     - ``LFE5UM-85F-8``
     - ``40 (25/40/50)``
     - ``50``
     - ``250``
     - ``1024x600``
   * - ``ulx5m-gs``
     - ``GateMate``
     - ``12 (12/20/25)``
     - ``—``
     - ``—``
     - ``headless``

The device resolver accepts LFE5U-85F and LFE5UM-85F at grades 6/7/8,
and LFE5UM5G-85F at grade 8, for either 85F board profile. ULX3S-12F
also accepts LFE5U-45F; ULX3S-85F permits LFE5U-45F experiments subject to
resource checks. The dedicated ULX3S-45F compact profile accepts LFE5U-45F
at grades 6/7/8. It is a sweep target, not a hardware-qualified production
Doom build. Select the exact installed chip; do not program a mismatched
bitstream. Family and package migration require physical compatibility checks.
The part selects the nextpnr timing model and ecppack IDCODE, not the clocks.

All ECP5 designs share clock discovery using PLL divider/feedback parameters,
output ports and connected netlist bits, independent of flattened instance
names and device family. The final nextpnr report must contain every required
clock and its correct physical constraint (0.01 MHz rounding tolerance).
Equal-frequency domains are not interchangeable. Missing, ambiguous or
incorrectly constrained clocks are errors, not ordinary timing misses.
ULX4M additionally requires a physical 60 MHz LiteDRAM user clock (minimum
Fmax 60.01 MHz) and a 25 MHz initialization clock.

In CI, experimental ``sweep_*_target_mhz`` inputs are diagnostic only;
``board-default`` uses the baseline Fmax. Locally, ``SWEEP_*_TARGET_MHZ``
may raise qualification requirements but cannot lower the board floor.
Neither changes PLLs or LPF/SDC constraints. The local physical system clock
controls are ``HAZARD3_ULX3S_85F_SYS_CLK_MHZ``, ``HAZARD3_ULX4M_SYS_CLK_MHZ``
and ``ULX5M_SYS_CLK_MHZ``. ``SWEEP_HDMI_OUTPUT_RESOLUTION`` only validates the
implemented raster; extended framebuffer modes are separate.

Local device selection uses ``ECP5_PNR_DEVICE`` (preferred). The legacy
``ECP5_PNR_SPEED_GRADE`` override is same-family only; omit the device or
ensure both agree. ``ECP5_PNR_PACKAGE`` defaults to ``CABGA381``.

Run these examples in Ubuntu/WSL Bash, not PowerShell or CMD:

.. code-block:: bash

   ECP5_PNR_DEVICE=LFE5U-85F-6 SWEEP_JOBS=4 ./scripts/sweep-ulx4m-ld.sh 83-85
   ECP5_PNR_DEVICE=LFE5UM-85F-8 HAZARD3_ULX3S_85F_SYS_CLK_MHZ=40 ./scripts/sweep-ulx3s-85f.sh 1-3
   python3 scripts/sweep-ecp5-clocks.py profile ulx4m-ld-85f 40

The 25 inputs below are the complete current manual-dispatch interface.
``router1`` is fixed for ECP5 and ``router2`` for GateMate; other advanced
routing settings are local experiments, not CI dropdowns. CI uses HeAP weight
10 except ULX4M-LD (30), criticality exponent 2, no timing-driven rip-up and
no alternate Router2 weights.

.. list-table::
   :header-rows: 1
   :widths: 25 15 30 30

   * - Input
     - Default
     - Choices (— = free input)
     - Purpose
   * - ``breadcrumb``
     - —
     - —
     - Optional run-title label.
   * - ``target``
     - ``ulx3s-85f``
     - ``ulx3s-12f``, ``ulx3s-45f``, ``ulx3s-85f``, ``ulx4m-ld-85f``, ``ulx5m-gs``
     - Board/SoC profile.
   * - ``ecp5_fpga_part``
     - ``board-default``
     - ``board-default``, ``LFE5U-12F-6``, ``LFE5U-12F-7``, ``LFE5U-12F-8``, ``LFE5U-45F-6``, ``LFE5U-45F-7``, ``LFE5U-45F-8``, ``LFE5U-85F-6``, ``LFE5U-85F-7``, ``LFE5U-85F-8``, ``LFE5UM-85F-6``, ``LFE5UM-85F-7``, ``LFE5UM-85F-8``, ``LFE5UM5G-85F-8``
     - Exact installed FPGA part; see compatibility rules below.
   * - ``seed_first``
     - ``1``
     - —
     - First positive signed 32-bit seed.
   * - ``seed_last``
     - ``50``
     - —
     - Last inclusive seed; matrix capacity limits range.
   * - ``max_parallel``
     - ``20``
     - ``4``, ``8``, ``12``, ``20``
     - Concurrent route jobs.
   * - ``seeds_per_job``
     - ``2``
     - ``1``, ``2``, ``3``, ``4``, ``5``, ``9``
     - Serial seeds per route job.
   * - ``retain_bitstreams``
     - ``false``
     - ``false``, ``true``
     - Retain timing-passing bitstreams; ECP5 preflight still packs.
   * - ``ulx3s_85f_sys_clk_mhz``
     - ``25``
     - ``25``, ``40``, ``50``
     - Physical system clock, ULX3S-85F only.
   * - ``ulx3s_85f_50mhz_best_config``
     - ``false``
     - ``false``, ``true``
     - Experimental cache/SRAM profile; rejected on the current non-experimental branch.
   * - ``hdmi_output_resolution``
     - ``board-default``
     - ``board-default``, ``640x480``, ``1024x600``
     - Existing raster only, not a PLL override.
   * - ``ulx3s_85f_extended_modes``
     - ``0``
     - ``1``, ``0``
     - Internal framebuffer modes, ULX3S-85F only.
   * - ``ulx3s_12f_memory_profile``
     - ``32m``
     - ``32m``, ``64m``
     - Compact 12F/45F SDRAM map.
   * - ``ulx4m_sys_clk_mhz``
     - ``40``
     - ``25``, ``40``, ``50``
     - Physical system clock, ULX4M-LD only.
   * - ``ulx4m_litedram_cpu``
     - ``serv``
     - ``serv``, ``vexrisc``
     - Generated LiteDRAM initialization CPU.
   * - ``ulx4m_heap_timingweight``
     - ``30``
     - ``10``, ``20``, ``30``, ``40``
     - ULX4M-LD HeAP timing weight.
   * - ``ulx5m_sys_clk_mhz``
     - ``12``
     - ``12``, ``20``, ``25``
     - Physical system clock, GateMate only.
   * - ``ulx5m_heap_beta``
     - ``0.6``
     - ``0.4``, ``0.5``, ``0.6``, ``0.7``, ``0.8``
     - GateMate HeAP beta.
   * - ``sweep_sys_target_mhz``
     - ``board-default``
     - ``board-default``, ``12.00``, ``20.00``, ``25.00``, ``40.00``, ``50.00``, ``55.00``, ``60.00``
     - Diagnostic Fmax threshold, not physical system clock.
   * - ``sweep_video_target_mhz``
     - ``board-default``
     - ``board-default``, ``25.00``, ``30.00``, ``50.00``, ``60.00``
     - Diagnostic pixel Fmax threshold.
   * - ``sweep_tmds_target_mhz``
     - ``board-default``
     - ``board-default``, ``125.00``, ``150.00``, ``200.00``, ``250.00``, ``300.00``
     - Diagnostic TMDS Fmax threshold.
   * - ``sweep_litedram_target_mhz``
     - ``60.01``
     - ``60.01``
     - ULX4M-LD diagnostic LiteDRAM user Fmax.
   * - ``sweep_init_target_mhz``
     - ``25.00``
     - ``25.00``
     - ULX4M-LD diagnostic initialization Fmax.
   * - ``placer``
     - ``heap``
     - ``heap``, ``sa``
     - ECP5 placer; GateMate always uses heap.
   * - ``oss_cad_suite_version``
     - ``2026-12-05``
     - Any valid release date
     - One release for both synthesis and routing (YYYY-MM-DD).

For ECP5, the first seed runs alone as ``preflight``: it must route, report
valid clocks and pack successfully even if timing fails. A tool/report/pack
error blocks the remaining matrix. The first seed counts exactly once. The
remaining job count is ceil((N-1)/seeds_per_job), limited to 256. GateMate
skips preflight and uses ceil(N/seeds_per_job), also limited to 256. A
single-seed ECP5 run skips the remaining matrix. The default range 1–50
with two seeds per job gives one preflight and 25 remaining jobs.

Local ``SWEEP_PACK_BITSTREAMS`` defaults to 1 (pack PASS seeds), 0 skips
packing, and 2 packs every completed route for diagnostics. CI preflight
uses 2 but does not retain a timing-failing image; subsequent ECP5 jobs skip
packing if ``retain_bitstreams=false``. GateMate packing is unchanged.

The final workflow requires complete coverage, no tool errors and at least
one baseline timing PASS. Experimental PASS cannot override that gate.
``toolchain-performance.csv`` records timing, durations and provenance;
``toolchain-history-<board>`` merges up to five recent available histories
from the same repository, branch and board (and an earlier attempt of the
current run if available). Requested retention is 90 days, subject to
repository policy; archive important history externally.

``monthly-fpga-seed-sweeps.yml`` runs at 08:23 UTC on the first of each month
(or manually), targeting ``develop``. It resolves the latest OSS CAD Suite,
dispatches all five boards with seeds 1–260, two seeds per job, four parallel
route jobs per board, no retained per-seed bitstreams, and ``breadcrumb=monthly``.
Dispatcher success means launches succeeded, not that the child sweeps passed.
The separate SERV bootloader sweep is not dispatched by this schedule.

Why two seeds per GitHub job
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

A seed can occasionally take dramatically longer than its neighbors. Large
seed groups make such a straggler hold a runner and delay several seeds behind
it. Very small groups increase checkout, artifact, and runner startup overhead.
The default of two seeds per job is a practical compromise and keeps failures
localized.

The matrix uses ``fail-fast: false`` so one route group does not cancel all
other groups. This is important for characterization: a bad seed should not
hide useful results from unrelated seeds.

Workflow job architecture
-------------------------

The GitHub workflow has five logical jobs: ``prepare``, ``preflight`` (ECP5 only),
``watch``, ``route``, and ``summarize``.

.. list-table:: GitHub job-level timeouts
   :header-rows: 1
   :widths: 24 20 56

   * - Job
     - Timeout
     - Notes
   * - ``prepare``
     - 90 minutes
     - Synthesis, provenance capture, matrix generation, and frozen-input upload.
   * - ``watch``
     - 360 minutes
     - Live artifact collector; normally ends when the expected route groups are accounted for.
   * - ``preflight``
     - 350 minutes
     - First ECP5 seed, clock report and packing validation.
   * - ``route``
     - 350 minutes
     - Applies to a complete matrix group, including all serial seeds in that group.
   * - ``summarize``
     - 60 minutes
     - Final download, aggregation, completeness check, and artifact upload.

Because the route-job timeout covers the complete group, a large
``seeds_per_job`` value is risky when several seeds approach the per-seed
watchdog. This is another reason the default group size is small.

Prepare: synthesize once and freeze the experiment
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The ``prepare`` job:

* validates the target, seed range, and grouping inputs;
* restores or installs the selected synthesis OSS CAD Suite;
* initializes the Hazard3 submodule and the build-required nested submodules;
* synthesizes the selected target exactly once;
* records the sweep metadata and SHA256 of the synthesized netlist;
* records the Hazard3-Doom HEAD, Hazard3 gitlink/HEAD, and nested Hazard3
  ``libfpga`` and ``scripts`` gitlinks;
* records synthesis tool versions and every workflow parameter;
* builds the seed-group matrix; and
* uploads a frozen route-input archive for all route jobs.

This design prevents one route job from silently synthesizing a different
netlist from another route job. Every route runner extracts the same archive
and verifies the netlist SHA256 before invoking nextpnr.

The frozen input artifact and per-group route artifacts currently use seven-day
retention because they primarily coordinate one workflow run. The complete
summarized sweep artifact is retained for 14 days and should be downloaded or
archived elsewhere when it becomes a long-term project checkpoint.

Route: independent runners, serial seeds within a group
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Each matrix route job runs on its own GitHub-hosted Ubuntu runner. Runners do
not share a filesystem. Each job therefore downloads the frozen input artifact,
verifies the netlist hash, restores the requested route OSS CAD Suite, and then
routes its assigned seeds one at a time with ``SWEEP_JOBS=1`` and
``SWEEP_SKIP_SYNTH=1``.

Per seed, the job records:

* console output;
* nextpnr/routing log files when present;
* result CSV;
* elapsed seconds;
* route exit status;
* the netlist SHA256 observed after routing; and
* optionally the generated bitstream.

The netlist hash is checked again after each seed. A route must never mutate the
frozen synthesized input.

Watch: live timing collector
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Because GitHub-hosted route jobs are isolated, the live monitor cannot inspect
the route runners directly. Instead, each completed seed group uploads a small
artifact. The dedicated ``watch`` job uses the GitHub token to observe newly
available group artifacts and prints their results while routing continues.

The watcher is invoked as:

.. code-block:: bash

   ./scripts/watch-ecp5-sweep-results.sh \
       "${SWEEP_TARGET}" \
       "${SWEEP_SEED_FIRST}" \
       "${SWEEP_SEED_LAST}" \
       "${SWEEP_SEEDS_PER_JOB}"

A typical live block looks like:

.. code-block:: text

   ------------------------------------------------------------
   LIVE TIMING RESULTS
   Timing-passing seeds: 16 19 49
   Progress: 22/260 seeds | 11/130 groups | 11/130 jobs
   Status: PASS=3 FAIL=19 TIMEOUT=0 OTHER=0
   PASS route duration: avg=388s | fastest=254s (seed 19) | slowest=582s (seed 49)
   Best PASS max MHz: sys=51.27 (seed 19) | video=81.07 (seed 19) | tmds=370.78 (seed 19)
   Timeout seeds: none
   Other/problem seeds: none
   ------------------------------------------------------------

Artifact groups can arrive out of numerical order because fast jobs finish
first. That is normal. Progress counts are therefore more useful than assuming
seed 1 will be reported before seed 100.

The live highlight metrics are deliberately restricted to ``PASS`` seeds.
``PASS route duration`` excludes FAIL, TIMEOUT, and OTHER results, so a seed that
runs until the watchdog cannot become the reported slowest successful route.
``Best PASS max MHz`` likewise reports per-clock maxima only among seeds that
already satisfy every required timing domain. The individual group lines still
show FAIL and timeout results as useful diagnostic reference data.

When no seed has passed yet, the watcher reports that no timing-passing samples
are available instead of promoting a failing seed into a highlight. When a new
PASS appears, it is highlighted immediately rather than waiting for the complete
sweep.

Summarize: authoritative final result
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

After route jobs finish, the ``summarize`` job downloads all seed-group
artifacts and the frozen reference inputs. ``scripts/summarize-ecp5-sweep.py``
produces the final Markdown and CSV summary, inventories the artifact, writes
SHA256 checksums, and checks that every requested seed has a result or an
explicit failure/timeout classification.

The complete final artifact includes enough provenance to answer questions such
as:

* Which exact netlist was routed?
* Which source and submodule revisions produced it?
* Which synthesis and route tool versions were used?
* Which nextpnr parameters were selected?
* Which seeds passed each individual clock?
* Which seeds passed all timing requirements?
* Which seeds timed out or failed at the tool level?
* How long did each route take?

Timeouts and long-running seeds
-------------------------------

The current workflow has two levels of route protection:

.. list-table:: Current route watchdogs
   :header-rows: 1
   :widths: 32 22 46

   * - Limit
     - Current value
     - Purpose
   * - Route timeout
     - ECP5: 7200 seconds; GateMate: 540 seconds
     - Limits the nextpnr route inside the sweep implementation.
   * - Route kill-after
     - 30 seconds
     - Sends a hard kill if a timed-out route does not terminate promptly.
   * - Whole-seed timeout
     - ECP5: 7600 seconds; GateMate: 600 seconds
     - Wraps the complete per-seed sweep invocation in the GitHub route job.
   * - Whole-seed kill-after
     - 30 seconds
     - Escalates termination for a stuck whole-seed invocation.
   * - GitHub route-job timeout
     - 350 minutes
     - Bounds the complete matrix job containing one or more serial seeds.

Whole-seed timeout exit statuses 124 and 137 are recorded as timeout conditions
and the job proceeds to the next seed. Other unexpected nonzero route statuses
remain actionable errors and can fail the route group.

This distinction is intentional: timing misses are experimental data, and
known-long seeds should not prevent later seeds from being tried. Tool crashes,
missing files, netlist mismatches, and other integration failures must remain
fatal or explicitly visible.

Parameter selection strategy
----------------------------

For a new netlist, start by establishing a baseline rather than immediately
launching the largest possible sweep. A useful progression is:

#. Route seeds 1-32 with the normal HeAP/Router1 settings.
#. Repeat the **same 1-32 seeds** for each controlled placer/router experiment.
#. Promote the best one or two configurations to a larger range such as 1-128.
#. Run the full 1-260 workflow only when a configuration is worth the compute
   cost or when a broad distribution is needed.

For local HeAP experiments, compare the default timing weight/criticality pair first,
then test alternatives such as higher timing weights or criticality exponents
with the same seeds. Treat ``tmg_ripup`` and Router2 alternate weights as
explicit experiments, not automatic improvements.

Simulated annealing can be useful, but it can also be much slower than HeAP.
Use a small targeted seed set and retain the timeout protection when evaluating
SA.

For CI toolchain comparisons, repeat the same configuration and seed set
with a different ``oss_cad_suite_version``. Both stages use that version;
a new synthesis may change the netlist hash. Do not attribute a full-toolchain
comparison exclusively to nextpnr.

Interpreting results
--------------------

A sweep result contains several different concepts that should not be confused:

``PASS``
   Every required clock for the target passed in that route.

``FAIL``
   Routing completed, but at least one required clock missed its target. This
   can still have route exit status 0 because timing failure is intentionally
   allowed for data collection.

``WHOLE_SEED_TIMEOUT`` or another timeout status
   The watchdog ended a route that exceeded its allowed run time. This is not a
   timing measurement and should not be ranked with completed routes.

``NO_RESULT``
   The route command returned but no valid per-seed result CSV was produced.
   Treat this as a diagnostic problem, not as a timing failure.

``ERROR`` / other problem
   A non-timeout tool or integration failure occurred. Inspect the console and
   nextpnr logs.

When comparing failing seeds, max-frequency numbers help identify which clock
is limiting the design. For ULX4M-LD, for example, a seed can pass the selected
Hazard3 ``clk_sys`` requirement while still missing the independent 60 MHz
LiteDRAM user clock. The best ``clk_sys`` seed is therefore not necessarily the
best overall candidate.

Reproducibility checklist
-------------------------

Before comparing two sweep runs, verify all of the following:

* same synthesized netlist SHA256, unless synthesis is the variable being tested;
* same target and target-specific feature profile;
* same clock requirements;
* same LiteDRAM CPU/generated core when using ULX4M-LD;
* same LPF/constraints;
* same route nextpnr version;
* same placer/router settings and extra arguments; and
* same seed subset for controlled A/B comparisons.

After a generated-core change such as a LiteDRAM memory-device/geometry update,
resynthesize and establish a new seed baseline. Old seed rankings are not
portable to the new netlist.

Developer tips and common traps
-------------------------------

* Do not interpret ``--timing-allow-fail`` as a timing waiver or a pass. It only
  lets the route finish so the sweep can collect the failing timing numbers.
* Do not select a seed from a per-clock maximum unless that same seed satisfies
  every required domain.
* Do not use ``SWEEP_SKIP_SYNTH=1`` after an RTL, generated-core, clock, or
  constraint change unless the matching netlist was deliberately regenerated
  first.
* Keep ``seeds_per_job`` small when seeds have shown long-tail route times. A
  large serial group can turn one pathological seed into a multi-hour straggler.
* ``max_parallel`` is a GitHub runner concurrency limit, not the number of
  nextpnr processes inside a route job. Each route job intentionally routes one
  seed at a time.
* High local ``SWEEP_JOBS`` values can exhaust memory before CPU utilization
  looks saturated.
* Retain bitstreams only when needed. Timing logs and CSVs are much smaller and
  are sufficient for most exploration.
* Hardware-test a selected production candidate. Static timing closure is
  necessary evidence, but board-level qualification still matters.
* Preserve final sweep artifacts when a result becomes a project checkpoint;
  they contain the hashes, configuration, tool versions, and per-seed evidence
  needed to reproduce or audit the result later.

Related files
-------------

The main sweep implementation is spread across these files:

.. code-block:: text

   .github/workflows/ulx4m-ld-seed-sweep.yml
   scripts/sweep-ecp5.sh
   scripts/sweep-ecp5-common.sh
   scripts/sweep-ulx3s-85f.sh
   scripts/sweep-ulx3s-12f.sh
   scripts/sweep-ulx4m-ld.sh
   scripts/watch-ecp5-sweep-results.sh
   scripts/summarize-ecp5-sweep.py

See :doc:`scripts` for the broader script catalog and
:doc:`board-profiles` for target clocks and current routed checkpoints.

External References
-------------------

* `RISC-V GCC XPACK <https://github.com/xpack-dev-tools/riscv-none-elf-gcc-xpack/releases>`_
* `nextpnr-ecp5 <https://github.com/YosysHQ/nextpnr>`_
