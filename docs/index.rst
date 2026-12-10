Hazard3-Doom
============

**Doom running on the Hazard3 RISC-V CPU in an ECP5 FPGA - and a hands-on playground for learning how processors, FPGA logic, memory, video, firmware, and software fit together.**

Hazard3-Doom is more than just Doom running on another FPGA board. It is an
educational hardware and software ecosystem built around the open-source
Hazard3 RISC-V processor and the ULX3S and ULX4M ECP5 FPGA families.


:doc:`whats-new` - Recent documentation additions and updates.

:doc:`glossary` - Definitions and terminology previews throughout the documentation.

**Reading and copying:** Use Light, Dark or System in the navigation header
(open the menu on small screens). Select the copy icon above a code sample
to copy it. Review copied commands before running them.

.. admonition:: The same Hazard3 CPU used in Raspberry Pi RP2350
   :class: important

   Hazard3 is not a one-off processor created for this project. Raspberry Pi's
   RP2350 microcontroller contains a pair of open-hardware Hazard3 RISC-V cores,
   selectable in place of its Arm Cortex-M33 pair, and RP2350 powers the
   Raspberry Pi Pico 2 family. Hazard3-Doom synthesizes that same open-source
   Hazard3 processor architecture into the ECP5 FPGA.

   The processor configuration is not identical: RP2350 and Hazard3-Doom enable
   different optional Hazard3 features and ISA extensions for their respective
   SoCs. The common CPU lineage and RTL make Hazard3-Doom a useful way to study
   the processor architecture in a system you can rebuild and modify.

   * `Raspberry Pi RP2350 <https://www.raspberrypi.com/products/rp2350/>`_
   * `RP2350 datasheet - Hazard3 processor <https://datasheets.raspberrypi.com/rp2350/rp2350-datasheet.pdf>`_
   * `Raspberry Pi Pico 2 <https://www.raspberrypi.com/products/raspberry-pi-pico-2/>`_
   * `Upstream Hazard3 RTL <https://github.com/Wren6991/Hazard3>`_

.. warning::

   Release ``v0.2.0`` selects the wrong FPGA device by default for ULX3S 85F:
   nextpnr uses ``--um5g-85k`` instead of ``--85k --speed 6`` for the
   ``LFE5U-85F-6``. Timing results and bitstreams built with this setting
   should not be considered qualified for the intended device. The default
   will be corrected in ``v0.2.1`` and later releases. See
   `Hazard3-Doom issue #21 <https://github.com/ulx3s/Hazard3-Doom/issues/21>`_ and
   `Hazard3 issue #10 <https://github.com/ulx3s/Hazard3/issues/10>`_.

The project brings together C and Verilog examples, FPGA board designs, HDMI
video and framebuffer support, external memory controllers, SD card access,
UART and JTAG debugging, a resident boot monitor, host-side upload tools, and a
loadable DoomGeneric application.

There's also an I2C diagnostic tool, based on the `I2CDriver <https://i2cdriver.com/>`_
by Excamera Labs. Leveraging the same code - there's also a bonus
:doc:`Hackaday Supercon SAO feature <user-guide/sao>`.

You can use Hazard3-Doom simply to play Doom on a RISC-V soft CPU, or dig deeper
into the system to see how a complete FPGA-based computer is built. Explore
processor integration, memory interfaces, clocking and timing, video generation,
peripherals, boot and upload mechanisms, debugging tools, and the boundary
between hardware and software.

Whether you are experimenting with RISC-V, learning Verilog, exploring FPGA
development, or just curious about what it takes to make Doom run on hardware
you can inspect and modify from top to bottom, Hazard3-Doom is designed to give
you plenty to explore.

.. note::

   These pages describe the selected documentation version. Features that are
   still evolving are called out explicitly. The detailed processor
   architecture pages are additionally anchored to the exact Hazard3 source
   snapshot named in :doc:`architecture/hazard3/index`.

.. important:: Windows source builds use WSL

   On Windows, the build-from-source and development instructions require
   **WSL with Ubuntu and Bash**. PowerShell and ``cmd.exe`` are not supported
   build shells for the repository scripts. Native Windows is used only where
   a page explicitly calls for the browser Device Tool, USB driver management,
   a COM-port uploader, or a bundled Windows ``.exe``. The browser-only
   :doc:`getting-started/no-install` path does not require WSL.

   The explicitly labeled native Windows CMake host builds in
   :doc:`walkthroughs/index` are an additional exception. FPGA and RISC-V
   firmware source builds continue to use WSL.

Start here
----------

* :doc:`video-demos` - Watch the project video demonstrations.
* :doc:`about/index` - understand what the project is and what you can learn from it.
* :doc:`getting-started/no-install` - run a ULX3S from prebuilt images with the browser Device Tool and no FPGA build toolchain.
* :doc:`getting-started/quick-start` - install the development tools and build the FPGA, resident monitor, and Doom image from source.
* :doc:`user-guide/web-tool` - use the browser Device Tool for common board bring-up and interactive tasks.

Explore further
---------------

* :doc:`walkthroughs/index` - complete guided, practical embedded systems exercises.
* :doc:`walkthroughs/renode` - Execute RISC-V firmware and virtual LED tests without an FPGA.
* :doc:`hardware/index` - explore ULX3S/ULX4M hardware and ULX5M-GS V005 bring-up notes.
* :doc:`hardware/ulx5m/index` - ULX5M-GS V005 GPIO voltages, JTAG, USB, and bootloader bring-up.
* :doc:`user-guide/pinouts` - find board pinouts and practical UART/JTAG wiring.
* :doc:`user-guide/jtag-debugging` - debug Hazard3 through OpenOCD/GDB or VisualGDB.
* :doc:`user-guide/i2cdriver` - scan and interact with the SAO I2C bus.
* :doc:`user-guide/web-flasher` - program the ULX3S FPGA directly with WebUSB.
* :doc:`architecture/hazard3/index` - learn the Hazard3 RISC-V processor, pipeline, ISA configuration, buses, and debug architecture.
* :doc:`architecture/system` - understand how the FPGA, monitor, memory, HDMI, SD, SAO, and ESP32 pieces fit together.
* :doc:`reference/apb-peripherals` - inspect every APB peripheral address, register, bit field, and standalone C example.
* :doc:`reference/timing-sweeps` - run ECP5 seed sweeps and interpret timing results.
* :doc:`user-guide/sd-card` - configure standalone cold boot from micro-SD.
* :doc:`getting-started/tiny-tapeout-ulx3s` - build Tiny Tapeout projects for ULX3S ECP5.

.. toctree::
   :maxdepth: 3
   :caption: Project Overview

   whats-new
   about/index
   video-demos

.. toctree::
   :maxdepth: 2
   :caption: Getting Started

   getting-started/index

.. toctree::
   :maxdepth: 2
   :caption: Educational Walkthroughs

   walkthroughs/index

.. toctree::
   :maxdepth: 2
   :caption: Hardware

   hardware/index

.. toctree::
   :maxdepth: 2
   :caption: User Guide

   user-guide/index

.. toctree::
   :maxdepth: 2
   :caption: Architecture

   architecture/index

.. toctree::
   :maxdepth: 2
   :caption: Reference

   reference/index
   glossary
   faq
   troubleshooting
   contributing

Project links
-------------

* `Hazard3-Doom repository <https://github.com/ulx3s/Hazard3-Doom>`_
* `ULX3S Hazard3 hardware fork on ulx-doom branch <https://github.com/ulx3s/Hazard3/tree/ulx-doom>`_
* `Hazard3 upstream <https://github.com/Wren6991/Hazard3>`_
* `Hazard3 Design Guide and Reference Manual <https://wren.wtf/hazard3/doc/>`_
* `Hazard3 documentation source <https://github.com/Wren6991/Hazard3/tree/stable/doc>`_
* `Hazard3-libfpga fork on ulx-doom branch <https://github.com/ulx3s/Hazard3-libfpga/tree/ulx-doom>`_
* `Hazard3-libfpga upstream <https://github.com/Wren6991/libfpga>`_
* `DoomGeneric upstream <https://github.com/ozkl/doomgeneric>`_
* `ULX4M hardware sources <https://github.com/intergalaktik/ulx4m>`_
* `ULX4M hardware documentation <https://github.com/intergalaktik/ulx4m-documentation>`_
* `ULX4M Crowd Supply page <https://www.crowdsupply.com/intergalaktik/ulx4m>`_
* `ULX3S Pinout Tool <https://github.com/ulx3s/ulx3s-pinout>`_
* `ULX3S ulx3s.github.io <https://github.com/ulx3s/ulx3s.github.io>`_
* `Tiny Tapeout for the ULX3S <https://github.com/ulx3s/ttsky-verilog-template/tree/ulx3s>`_
* `ULX3S Tiny Tapeout GitHub Action <https://github.com/ulx3s/tt-gds-action/tree/experimental>`_
* `ULX3S Tiny Tapeout support tools <https://github.com/ulx3s/tt-support-tools/tree/experimental>`_
* `Verilog Language Extension for Visual Studio <https://github.com/gojimmypi/VerilogLanguageExtension>`_
