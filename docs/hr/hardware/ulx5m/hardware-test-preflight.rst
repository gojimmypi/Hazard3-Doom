.. NOTE: English fallback - Croatian translation pending.

Hardware Test Preflight Checklist
=================================

Use this checklist before an ULX5M-GS V005 bench test, especially a startup,
PLL, USB or reset investigation. It applies to the GateMate board on a
carrier with a Tigard JTAG adapter and Saleae Logic Pro 16. Verify the
actual board revision, carrier routing and tool versions. It supplements
:doc:`index` and :doc:`serv-bootloader`; it does not authorize a flash
write, a hardware modification or operation outside electrical ratings.

1. Record the test and make the bench safe
------------------------------------------

* Record board and carrier revisions, power source, USB cable/port, JP1,
  SW1, tool versions, source commit, build profile, seed, bitstream hash
  and the intended test (read-only, volatile SRAM, or persistent flash).
* Stop any running process that can access the target. Before attaching,
  removing or reversing wiring, remove power from the ULX5M, carrier,
  Tigard and analyzer, including their USB connections and any other
  supply. Confirm the rails have discharged. Do not rely on dark LEDs
  as proof that power is absent.
* Check the board schematic and actual GPIO bank voltage; the V005
  nominal GPIO and JTAG level is 1.8 V, not a guarantee that every bank
  is at that voltage. Observe the East-bank warning in :doc:`index`.
  Check for competing drivers, pullups, carrier peripherals and alternate
  power paths. Do not drive diagnostic GPIO.
* With power off, select SW1 ON/ON for JTAG development or OFF/OFF for
  SPI boot. Record JP1 (open or closed); do not change it merely to retry
  a test. Closing JP1 enables internal POR and requires the design to
  reserve the POR_EN pin (IO_WA_A3, U1) safely. Follow the project's
  POR pin safety audit and board-specific approval process first.

2. Saleae wiring: colors up, black grounds down
-----------------------------------------------

.. warning::

   For the Gen 2 Saleae Logic Pro 16 harness, insert each 2x4 connector
   at the **analyzer** with the colored signal wires on top (logo side)
   and black ground wires on the bottom. Check the analyzer's printed
   pinout and harness orientation; do not infer pinout from the cable
   position at the target. Check every connector independently before
   applying power. If in doubt, stop.

* Trace each colored lead to the intended signal and each black lead to
  a confirmed ground on the target. Use the schematic and continuity
  checks with power removed. Never attach a black lead to a signal,
  supply, reset or other non-ground pin.
* The analyzer input grounds share a common connection with one another,
  the USB connection and the PC. Reversing the analyzer connector can
  put colored leads on ground pins, short active FPGA outputs or a
  supply to ground, and place black ground leads on signal inputs.
  Input voltage protection does not protect a target output against a
  direct ground short. Neither the absence of visible damage nor a subsequent successful
  capture establishes that the hardware escaped damage.
* If reversal is suspected, remove all power immediately; correct the
  orientation and inspect the wiring, rails and affected I/O before
  authorizing power again. Do not just flip the powered connector and
  retry. Record the incident and any limitations of subsequent tests.
* Make at least one explicit ground connection to the target; for
  fast clock measurements use a short local ground near each signal
  where practical. All grounds must be at the same potential. Consider
  ground paths through the analyzer, programmer, target USB and PC;
  do not defeat protective earth or use grounds to bridge different
  voltage domains.
* In Logic 2, select the threshold appropriate to the measured signal
  domain (1.8 V for the verified 1.8 V diagnostic GPIO). The Logic Pro 16
  digital threshold applies to all channels; do not assume mixed-voltage
  signals will all be interpreted correctly. Label channels by physical
  pin and signal; record the mapping and sample rate.
* Check the capture against an expected active signal before interpreting
  a flat trace. Missing transitions can be a wiring, channel, threshold,
  configuration or startup problem rather than a PLL failure.

3. Tigard setup and power-up
----------------------------

* Set Tigard to JTAG/SPI mode and 1.8 V I/O for the verified 1.8 V JTAG
  interface. With the ULX5M separately powered and Tigard using a fixed
  voltage setting, leave Tigard VTGT disconnected; it can source voltage
  at this setting. Use common ground and verify TCK, TMS, TDI and TDO
  end-to-end; do not connect TRST or an unverified reset lead.
* Use a known-good direct USB data connection for ULX5M; avoid hubs for
  initial USB qualification. Follow the power sequence for the selected
  procedure in :doc:`serv-bootloader` and record it. Avoid driving an
  unpowered target.
* Check all three Tigard indicators before JTAG detection: PWR (USB
  power), EN (FTDI operating) and VTGT (level-shifter supply). EN may
  take longer to illuminate than PWR; wait for it rather than assuming
  the adapter is ready. A delayed EN was observed on the bench, but no
  normal delay limit or cause was established. Stop if a required LED
  stays off or the adapter disappears. All three lit is necessary for
  this setup, not proof of a working JTAG chain.
* On native Linux, check enumeration and the tool path:

  .. code-block:: bash

     lsusb
     command -v openocd
     openocd --version

  Tigard was seen as USB ``0403:6010`` and Logic Pro 16 as
  ``21a9:1006``. Enumeration alone is not proof of correct wiring.

4. Detect JTAG before loading anything
--------------------------------------

For the tested native Linux OSS CAD Suite OpenOCD configuration, run this
read-only TAP check (the established openFPGALoader procedure is also
documented in :doc:`serv-bootloader`):

.. code-block:: bash

   openocd -f interface/ftdi/tigard.cfg -f fpga/gatemate.cfg -c "adapter speed 1000; init; scan_chain; shutdown"

Expect the GateMate TAP IDCODE ``0x20000001``. The FPGA-only configuration
can warn that there is no GDB target; this alone is not a scan failure.
Stop on an unexpected IDCODE, all-ones or all-zero scan, IR capture error,
or bypassed JTAG setup. In particular, an IR capture of ``0x3f`` rather
than ``0x01`` is a failure. A shutdown message or zero process status
does not override these errors.

Recheck grounds, wiring, target power, SW1, adapter LEDs and USB
enumeration. Retest at 100 kHz (replace ``1000`` with ``100``) if needed.
A successful scan followed by a failed scan after a load was observed;
a lower speed and reconnecting the adapter alone did not establish
recovery. Record the result, not just the exit status.

5. Verify the exact bitstream
-----------------------------

Download the artifact for the intended CI run, not the latest similarly
named file. For example, with the GitHub CLI on Bash, set REPO to the
repository, RUN_ID to its successful run number, ARTIFACT to the exact
artifact name, and DEST to a new local directory. Use a single command
line to avoid clipboard corruption of shell continuation characters.

.. code-block:: bash

   gh run download "$RUN_ID" --repo "$REPO" --name "$ARTIFACT" --dir "$DEST"
   cd "$DEST" && sha256sum *.bit && cat build.ok

Run the second command only after the download succeeds. Check the run's source commit, profile, seed, expected SHA-256 and the
actual file against its receipt (where supplied). Stop for missing or
mismatched metadata, an ambiguous file selection, or a failed build.
Do not mistake a diagnostic image for the packaged bootloader. A
successful CI build and matching SHA-256 establish file identity, not
that the FPGA is running that image.

6. Volatile SRAM test only
--------------------------

.. warning::

   Obtain approval for the specific hardware operation and image.
   A configuration load into SRAM is not a flash installation, but the
   loaded logic can itself access or modify flash. Use only an approved
   image and test path that have been reviewed for flash safety. Do not
   issue DFU download, factory install, flash erase, program or repair
   operations as part of this checklist.

For an approved startup diagnostic SRAM load on the tested OpenOCD
version, first complete the successful read-only scan above, then run
from the verified artifact directory:

.. code-block:: bash

   openocd -f interface/ftdi/tigard.cfg -f fpga/gatemate.cfg -c "adapter speed 1000; init; pld load gatemate.pld top_ulx5m_gs_bootloader-STARTUP-DIAGNOSTIC.bit; shutdown"

Use the actual verified filename if different. The older numeric PLD
index ``0`` is deprecated in the tested OpenOCD build. Stop on JTAG errors
even if OpenOCD continues. No flash command is part of this SRAM load.
Confirm the expected behavior of this particular image before claiming
it loaded. Repeat read-only JTAG detection if access is required.

Record OD1/OD2, D0-D7 and their behavior before and after the load. A
previous DFU-like state had OD1/OD2 on, D0/D1 and D4/D5/D6 on, D2/D3
off and D7 blinking. This pattern alone cannot distinguish the diagnostic
from other images. Check USB identity and descriptor revision when USB
is expected (for example ``1d50:614b``, DFU ``bcdDevice 0002`` versus
runtime ``0100``). Use ``lsusb`` and, if present, inspect the descriptor
with ``sudo lsusb -v -d 1d50:614b``. Enumeration is not proof of the
intended clock frequency or reliable control transfers.

7. Manual RST_N recovery before declaring a startup failure
-----------------------------------------------------------

If scan or startup fails and no flash operation is in progress, a
controlled manual reset can help distinguish reset/startup effects from
a persistent JTAG problem. Only attempt this with approval and an
electrically verified reset connection; otherwise use the documented
power-cycle recovery sequence. Do not probe or short adjacent pads on
a powered board.

* On V005, RST_N is the active-low reset net; candidate access points
  are R111 pad 2 / C138 pad 1 on the underside (verify the actual
  schematic, layout and continuity with power off). The carrier may
  not expose a reset header. Do not confuse RST_N with POR_EN, PMIC
  enable, or a supply rail. Arrange a safe, ground-referenced,
  non-driving-when-released reset connection before applying power.
* With target supply stable, assert RST_N low and release it using the
  verified reset connection. Do not drive the net high with an external
  voltage. Observe and record reset and rail behavior if accessible,
  LED changes, and the time of the reset. Never assert reset or remove
  power during a flash operation.
* With SW1 ON/ON, a reset can leave user LEDs dark and require a new
  SRAM load; a dark board is not proof of damage or recovery. In one
  bench test the LEDs remained dark after manual reset. Repeat the
  read-only TAP check, then reload the verified approved SRAM image
  only after detection succeeds.
* If still unsuccessful, stop and investigate the power/reset sequence
  and wiring, or use the documented power-cycle recovery with both
  devices off. Record whether the target and/or adapter was power-cycled
  or reconnected; do not infer the sequence retrospectively.

8. Capture and record the test outcome
--------------------------------------

For the opt-in startup diagnostic, use the channel/pin mapping in
``bootloader-serv/ULX5M-STARTUP-DIAGNOSTIC.md`` for the exact image.
Start acquisition before the event being tested (power-up, reset or
SRAM load) and confirm that the expected signals actually toggle.

* Expect clock witnesses of 12.5 MHz (25 MHz reference divided by two)
  and 24 MHz (48 MHz USB PLL divided by two) once configured; the raw
  lock and boot mode valid should be high, configuration and internal
  reset low in the stable operating state. Before configuration, these
  pins may be undriven. A flat capture alone is inconclusive.
* For the 24 MHz witness, use at least 100 MS/s digital sampling and
  preferably 250 MS/s or higher if available for the chosen channels.
  Use short high-rate captures for frequency and glitches, and suitable
  longer status captures for lock and reset. Record sample rate,
  acquisition duration, measured frequency and measurement uncertainty;
  multiply the PLL witness frequency by two. A lock indication is not
  a frequency measurement.
* Record failures as well as successes: cold and warm startup, lock
  continuity, USB attach and descriptors, control transfers, and DFU
  entry/return where applicable. Perform the separately approved
  qualification plan (including sustained monitoring) before declaring
  PLL or USB reliability. Do not treat a single successful measurement
  as qualification.
* For SRAM-only work, leave persistent flash untouched. To return to
  normal SPI boot, follow :doc:`serv-bootloader`: power off, disconnect
  test wiring as required, restore the approved SW1 and JP1 settings
  with power off, and verify the expected installed image behavior.
  Persistent updates require the guarded installation/recovery workflow,
  separate authorization, verified backups and readback. Never use a
  diagnostic artifact with the factory installer.

Manufacturer references
-----------------------

* `Saleae: connecting accessories <https://www.saleae.com/support/logic-software/capturing-data/connecting-accessories>`_
  and `setup <https://www.saleae.com/support/getting-started/setup>`_.
* `Saleae: common ground connections <https://www.saleae.com/support/specifications-hardware/electrical-characteristics/are-the-ground-pins-required-for-each-input-used>`_,
  `supported voltages <https://www.saleae.com/support/specifications-hardware/electrical-characteristics/supported-voltages>`_
  and `Logic Pro 16 datasheet <https://downloads.saleae.com/specs/logic_pro_16_data_sheet.pdf>`_.
* `Tigard: hardware setup and indicators <https://github.com/tigard-tools/tigard/blob/master/README.md#debugging>`_.
* `Intergalaktik: ULX5M-GS board files and schematics <https://github.com/intergalaktik/ulx5m-gs>`_.
* `OpenOCD: PLD/FPGA commands <https://openocd.org/doc/html/PLD_002fFPGA-Commands.html>`_.
