.. NOTE: English fallback - Croatian translation pending.

ULX5M-GS JP1 and POR_EN Probe Walkthrough
=========================================

This bench exercise checks the sampled level of the GateMate power-on
reset enable (POR_EN) on a ULX5M-GS V005. It uses the original 1319-byte
SRAM-only diagnostic preserved in PR #36, not the SERV bootloader or a
new FPGA build.

Closing JP1 selects the internal power-on reset. GateMate support
explained that, with POR_EN high, the FPGA waits for RST_N to be released
and the internal POR to see VDD and VDD_CLK as stable. This motivated
the cold-start investigation. A GPIO sample of POR_EN is not itself a
measurement of the internal POR timing.

.. warning::

   Never install this diagnostic in SPI flash, use it with the factory
   installer, or include its pin assignment in a production build.
   POR_EN (IO_WA_A3, ball U1) is reserved. The diagnostic is input-only
   with its pull-up, pull-down and keeper disabled. Do not drive POR_EN
   externally or from user logic. Do not bridge, remove or change JP1
   as part of the diagnostic procedure. Test the existing, separately
   approved jumper configuration. For any board change, follow
   :doc:`hardware-test-preflight` and the board-specific POR pin safety
   audit before applying power.

1. Prepare the bench
--------------------

* Confirm V005, record the installed JP1 state (open or closed), board
  and carrier revisions, and the image and tool versions.
* Complete :doc:`hardware-test-preflight`, including the voltage-domain
  warnings in :doc:`index`. With all power removed and rails discharged,
  set SW1 ON/ON for JTAG development.
* Connect Tigard in JTAG mode at the verified 1.8 V I/O setting with
  common GND. Leave VTGT and TRST disconnected. Check the wiring
  before powering up; do not drive an unpowered target.
* Power up following the preflight sequence and wait for all three
  Tigard indicators (PWR, EN and VTGT). EN can take longer to illuminate.

2. Verify the preserved image
-----------------------------

From the root of a checkout containing PR #36, on native Linux with a
GateMate-capable openFPGALoader and suitable USB permissions:

.. code-block:: bash

   sha256sum bin/fpga_ulx5m_gs_por_probe-SRAM-ONLY.bit

Expected SHA-256:

.. code-block:: text

   6f4b0299eb43e7947e16d1d4948c5e9384b1c4f44088e58f7651ac5213bac857

Stop if the file is missing or the hash differs. Do not rebuild or
substitute a similarly named artifact. The preserved original binary
and historical build evidence are described in the
`POR probe record <https://github.com/gojimmypi-test/Hazard3-Doom/pull/36>`_.

3. Detect the FPGA, then load SRAM only
---------------------------------------

.. code-block:: bash

   openFPGALoader -c tigard --freq 1000k --detect

Expect the GateMate IDCODE ``0x20000001`` and IR length 6. Stop on an
unexpected IDCODE, all-ones/all-zero response or IR capture error.
Use the preflight recovery procedure if the chain cannot be detected.

After successful detection and approval for this specific SRAM load:

.. code-block:: bash

   openFPGALoader -c tigard --freq 1000k -m bin/fpga_ulx5m_gs_por_probe-SRAM-ONLY.bit

The ``-m`` option selects volatile SRAM configuration. Never use
``-f`` or any flash erase, program or DFU download command for this test.
Do not proceed on a failed load.

4. Read the LEDs
----------------

The probe drives two active-high outputs: D0 follows POR_EN and D1 is
its complement. Only D0 and D1 are defined diagnostic outputs.

.. list-table::
   :header-rows: 1

   * - D0
     - D1
     - Sampled POR_EN
     - Expected jumper selection
   * - OFF
     - ON
     - LOW
     - JP1 open
   * - ON
     - OFF
     - HIGH
     - JP1 closed
   * - ON
     - ON
     - Inconclusive
     - Stop and investigate
   * - OFF
     - OFF
     - Inconclusive
     - Stop and investigate

A complementary pattern matching the recorded physical jumper state
is a pass for the pin-level check. Record OD1/OD2 and all D0-D7 LEDs,
but do not use other LEDs to interpret POR_EN. A mismatch is not a
reason to change the jumper while powered.

Reported hardware observations on V005:

* December 18, 2026: JP1 open; D0 OFF, D1 ON. Consistent with POR_EN LOW.
* December 22, 2026: JP1 closed; OD1/OD2 ON, D0 and D3 ON, D1 and
  D2 and D4-D7 OFF. D0/D1 indicate POR_EN HIGH. D3 is not a defined
  output of this probe; its observed illumination is unexplained.

These observations support both sampled states of the original
diagnostic. They do not qualify the internal POR, prove that flash
boot works reliably, or establish that the reset sequencing problem
has been resolved. Reconfiguration of the GPIO bank may also affect
subsequent JTAG access. If that occurs, record the error and use the
power-cycle recovery procedure in the preflight checklist.

5. Return to SPI boot and test cold starts separately
-----------------------------------------------------

Only proceed if the existing persistent primary and secondary images
have been reviewed for POR pin safety and the current JP1 configuration
is approved. Do not install or update flash as part of this exercise.

* Remove all power and allow rails to discharge. Disconnect Tigard
  and unnecessary test wiring with all supplies off.
* Leave the approved JP1 state unchanged. Set SW1 OFF/OFF for SPI-active
  boot, leave BTN2 released, and use a known-good direct USB connection.
* Power up and observe whether the installed walking-LED secondary
  starts. Record the complete LED pattern, time to startup and any
  available USB identity. Allow a consistent observation window (for
  example 30 seconds) on every attempt.
* Repeat for ten independent, fully discharged cold starts, recording
  each success or failure separately and any recovery actions.
  Separate the cold-start results from warm-reset or JTAG tests.

Report the count of successful cold starts out of the total, including
failures. Ten successful trials are an initial screening result, not
a reliability qualification. A failure is evidence for further reset,
rail and configuration investigation, not authorization to rewrite flash.
