Your First FPGA Design: Blinky
==============================

How do I turn a Verilog file into a .bit file for my FPGA?

This standalone example blinks LED 0 on the ULX3S. You do not need Doom,
Hazard3, a Makefile, or any repository submodules.

1. Install the tools
--------------------

Download the appropriate archive from the
`OSS CAD Suite releases <https://github.com/YosysHQ/oss-cad-suite-build/releases/latest>`_
and extract it. On Linux or WSL, assuming it was extracted in your home
directory, activate the tools:

.. code-block:: bash

   source ~/oss-cad-suite/environment
   mkdir -p ~/ulx3s-blinky
   cd ~/ulx3s-blinky

2. Write the Verilog
--------------------

Create a plain text file named ``blinky.v``:

.. code-block:: verilog

   module blinky (
       input clk_25mhz,
       output led
   );
       reg [23:0] counter = 0;
       always @(posedge clk_25mhz)
           counter <= counter + 1;
       assign led = counter[23];
   endmodule

The onboard 25 MHz clock increments a binary counter. Its highest bit
changes slowly enough to see: approximately 1.49 complete on/off cycles
per second.

3. Assign the FPGA pins
-----------------------

Create a second plain text file named ``blinky.lpf`` in the same directory:

.. code-block:: text

   LOCATE COMP "clk_25mhz" SITE "G2";
   IOBUF PORT "clk_25mhz" IO_TYPE=LVCMOS33;
   FREQUENCY PORT "clk_25mhz" 25 MHZ;
   LOCATE COMP "led" SITE "B2";
   IOBUF PORT "led" IO_TYPE=LVCMOS33;

The Lattice Preference File (LPF) connects the Verilog port names to
physical FPGA package pins. G2 is the onboard clock and B2 is LED 0.
Confirm these assignments against the constraints for your PCB revision
(see :doc:`pinout-and-revisions`).

4. Build the bitstream
----------------------

Run these commands in the directory containing both files.

First, Yosys converts Verilog into a synthesized circuit:

.. code-block:: bash

   yosys -p "synth_ecp5 -top blinky -json blinky.json" blinky.v

Next, nextpnr maps that circuit onto the physical FPGA and routes its
connections. Select the option matching the FPGA fitted to your board:

* 12F: ``--12k``
* 25F: ``--25k``
* 45F: ``--45k``
* 85F: ``--85k``

For example, on an 85F board:

.. code-block:: bash

   nextpnr-ecp5 --85k --package CABGA381 --json blinky.json --lpf blinky.lpf --textcfg blinky.config

Finally, ecppack converts the routed design into a configuration bitstream:

.. code-block:: bash

   ecppack blinky.config blinky.bit

You now have the FPGA bitstream, ``blinky.bit``. The complete flow is:

.. code-block:: text

   blinky.v -> Yosys -> blinky.json
   blinky.json + blinky.lpf -> nextpnr-ecp5 -> blinky.config
   blinky.config -> ecppack -> blinky.bit

5. Load the FPGA
----------------

Connect the ULX3S US1 USB port to your computer with a data-capable cable.

.. code-block:: bash

   openFPGALoader -b ulx3s blinky.bit

LED 0 should blink. This loads volatile FPGA configuration memory, not
SPI flash. Power cycling restores the previous flash-based boot behavior.
Do not add the flash-writing option for this exercise.

If you use WSL, USB programming requires the device to be attached to
WSL (for example using usbipd-win), or you can program the generated
bitstream with a native Windows installation of openFPGALoader.

If something goes wrong
-----------------------

* Command not found: check that the OSS CAD Suite environment is active.
* Placement fails: check the FPGA density, package, and LPF port names.
* Programmer cannot find the board: check US1, the USB data cable, USB
  permissions on Linux, and USB attachment if using WSL.
* LED does not blink: check that programming succeeded and verify the
  pin assignments for your board revision.

Try changing counter[23] to counter[22], rebuilding, and programming
again. The LED should blink twice as fast.
