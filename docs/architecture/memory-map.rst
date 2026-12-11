Memory Map
==========

The addresses on this page belong to the Hazard3-Doom **SoC integration**, not
to the RISC-V ISA or a fixed Hazard3 processor memory map. Hazard3 issues normal
instruction/data transactions; the surrounding SoC decodes these physical
address windows. See :doc:`hazard3/memory-and-bus` for the CPU/bus boundary.


APB peripheral space
--------------------

CPU addresses beginning at ``0x40000000`` are routed through the SoC
AHB-to-APB bridge. The current integration provides timer, UART, GPIO, SAO,
micro-SD SPI, and HDMI/video APB slaves. See
:doc:`../reference/apb-peripherals` for the decoder windows, complete register
map, bit definitions, and standalone C examples.

Internal SRAM
-------------

On ULX3S 85F and ULX4M-LD, the 128 KiB ECP5 EBR SRAM is divided as follows:

.. list-table::
   :header-rows: 1

   * - Range
     - Use
   * - ``0x00000000-0x0000FFFF``
     - Resident monitor, traps, and monitor/Doom stack.
   * - ``0x00010000-0x0001F9FF``
     - Doom 320x200 indexed working screen.
   * - ``0x0001FA00-0x0001FFFF``
     - Unused internal SRAM.

Firmware linker regions and ELF segments
----------------------------------------

The standard internal SRAM map above applies to the resident monitor on
ULX3S 85F and ULX4M-LD. The compact ULX3S 12F instead embeds a small bootstrap
in its 1 KiB EBR and loads the full monitor into SDRAM. The linker regions
below are reservations, not the actual size of each linked executable.

.. list-table::
   :header-rows: 1

   * - Firmware / linker script
     - Linker region (inclusive)
     - Entry address
   * - ULX3S 85F / ULX4M-LD monitor (``src/link.ld``)
     - ``0x00000000-0x0000FFFF`` (64 KiB)
     - ``0x00000040``
   * - ULX3S 12F monitor (``src/link-12f-sdram.ld``)
     - ``0x20000000-0x2003FFFF`` (256 KiB)
     - ``0x20000040``
   * - Doom image (``doom/doom_image_link.ld``)
     - ``0x20100000-0x203FFFFF`` (3 MiB)
     - ``0x20100000``

The ULX3S 12F bootstrap starts at ``0x00000040``; see
:doc:`../getting-started/build` for loading the SDRAM-resident monitor.

The monitor and Doom linker scripts define explicit ELF program headers
(``PHDRS``) with separate :term:`PT_LOAD` segments:

.. list-table::
   :header-rows: 1

   * - Segment
     - ELF flags
     - Contents
   * - ``text``
     - ``FLAGS(5)`` (RX; R E in readelf)
     - Executable code, monitor vectors, and read-only data.
   * - ``data``
     - ``FLAGS(6)`` (RW)
     - Initialized writable data and uninitialized data (BSS).

BSS occupies memory but has no section payload in the ELF file. A firmware
with no writable allocated data may have only an RX load segment, as in the
12F bootstrap. The RX/RW boundary depends on the linked section sizes; it is
not a fixed SoC address boundary. These program headers describe the intended
ELF load permissions without changing the linker memory reservations. They do
not configure hardware memory protection or enforce write/execute restrictions
on the underlying RAM. See :doc:`../reference/scripts` for ELF validation
and :doc:`../reference/h3img-format` for the packaged Doom image.

64 MiB SDRAM profile
--------------------

Used by ULX3S 85F and ULX4M-LD 85F. ULX3S 12F also supports this optional
profile when equipped with suitable SDRAM:

.. list-table::
   :header-rows: 1

   * - Range
     - Use
   * - ``0x20000000-0x23FFFFFF``
     - Physical 64 MiB external memory.
   * - ``0x24000000-0x27FFFFFF``
     - Uncached diagnostic alias.
   * - ``0x20100000-0x203FFFFF``
     - Cached linked Doom image.
   * - ``0x20400000-0x22BFFFFF``
     - Cached Doom heap and zone memory.
   * - ``0x22C00000-0x23BFFFFF``
     - Cached IWAD reservation, 16 MiB.
   * - ``0x23C00000-0x23FFFFFF``
     - Uncached video reservation.

For ULX4M-LD, this is a **software-visible 64 MiB profile**, not the physical
DDR3 chip capacity. The currently qualified Micron ``MT41K512M16HA`` population
is an 8 Gbit/x16 device (1 GiB), and the project also supports the smaller
Alliance ``AS4C256M16D3`` population through a separate generated LiteDRAM
profile. Hazard3-Doom deliberately uses only the 64 MiB range above, so the
software memory map remains stable across those board populations.

32 MiB SDRAM profile
--------------------

Used by ULX4M-LS 85F and ULX3S 12F (default profile):

.. list-table::
   :header-rows: 1

   * - Range
     - Use
   * - ``0x20000000-0x21FFFFFF``
     - Physical 32 MiB SDRAM.
   * - ``0x24000000-0x25FFFFFF``
     - Uncached diagnostic alias.
   * - ``0x20100000-0x203FFFFF``
     - Cached linked Doom image.
   * - ``0x20400000-0x20FFFFFF``
     - Cached Doom heap, 12 MiB.
   * - ``0x21000000-0x21BFFFFF``
     - Cached IWAD reservation, 12 MiB.
   * - ``0x21C00000-0x21FFFFFF``
     - Uncached video reservation.
