.. NOTE: English fallback - Croatian translation pending.

V005 blank-flash evidence
=========================

.. warning::

   Evidence only; no erase or write is authorized. Preserve independent
   backups of working boards. Never install the FWPM SRAM maintenance
   image. No automatic rollback, protection changes, bit realignment or
   retries. See :doc:`hardware-test-preflight` before approved bench work.

Offline verification
--------------------

From the repository root run::

   python3 -B openocd/test-ulx5m-evidence.py
   python3 -B openocd/test-ulx5m-blank.py
   python3 -B openocd/ulx5m_evidence.py /path/to/stock/build/openFPGALoader

The tests use offline fixtures. The last command hashes the actual ELF
and primary, reconstructs the payload in memory and checks these pins:

* Stock openFPGALoader v1.2.0, revision
  ``befbab4f646207dbaf1daf8b144dd980ad283dd5``:
  ``fdfb074c15bd7416ab54458ba4b1781c81686b53b992d8f5639e4e3e7804b508``.
* Seed-160 FWTF-RUNTIME primary, revision
  ``914447610b705d12c2132ba6f2cfd25785708761``,
  ``bin/fpga_ulx5m_gs_bootloader.bit`` (421539 bytes):
  ``a757e0378cd7975d165644e0cf19a297996faab348507fc7080ae87f093ce2c5``.
* Primary-only payload (524288 bytes, FF padded):
  ``20a17c098c85b5afb495d61e254f6bb19d60a5cbe4e11fa6c27bc530319bbc08``.

Append ``--compare JTAG_FILE NATIVE_FILE`` to compare two existing full
4 MiB readbacks against the primary-only image (payload at offset zero,
FF everywhere else). A match does not establish acquisition provenance.

Read-only evidence requirements
-------------------------------

For a previously populated board, require all of the following:

#. Independent full-array JTAG and native preimages, matching a trusted
   off-host digest and containing non-FF data. Bind the board, physical
   port, capture times and hashes to one supervised session.
#. Actual idle/WEL/BUSY/idle telemetry from a separately approved erase
   implementation, with clean completion and final drain. The raw trace
   uses five-byte samples (RDID, SR1, SR2): exact JEDEC at both idle
   endpoints, zero RDID padding during WEL and BUSY, at least one BUSY
   sample, and unchanged final idle status. Never synthesize telemetry.
#. ``read_jtag``: pinned reader, fresh directory, clean SW1 ON/ON cold
   start (board before Tigard), 1 MHz, one TAP 0x20000001, IR length 6.
   All 32 addressed 128 KiB chunks must report JEDEC 1F 42 16,
   Renesas AT25QL321, 64 sectors, 32 Mbit, exact length and completion.
#. ``verify_erasure``: supply the evidence directory, already claimed
   hash-pinned FWTF SRAM device, expected port, both preimages, trusted
   digest and raw cycle. It rechecks JTAG evidence and reads all 4 MiB
   independently using vendor IN requests, with exact layout, idle FWTF
   and dfuIDLE checks, native identity/status at each chunk boundary and
   physical RDID per 32-byte read. Retain native.bin, observations.json
   and raw JTAG evidence. Maintain board continuity across SRAM loading.

Stop on any diagnostic, nonzero exit, short/stale output, wrong identity,
geometry, status or data, or uncertain provenance. All FF alone is
indeterminate: even two paths can share an array-read fault. Require
live known non-FF controls on both paths. A factory-blank board requires
separate provenance, not a fabricated erase transition.

Limitations and authorization
-----------------------------

The stock reader can discard operation and file-output errors, continue
with unknown flash identity, and cannot supply the required erase trace.
Progress, exit zero and idle status are not proof of erasure. AT25QL321
SR1 bits 6..2 are reserved; SRP1/SRP0 protect status-register writes, not
array blocks. See the
`Renesas Rev. E datasheet <https://www.renesas.com/en/document/dst/at25ql321-datasheet>`_
(sections 7, 8.5 and 8.20). Reject unknown status without changing QE,
OTP or protection. Existing maintenance backup and draft bootstrap
tools are not qualified blank verifiers or writers.

Any future persistent operation requires separate authorization, audited
same-session identity, geometry and protection checks before write-enable,
propagated errors and final drain. After a clean JTAG restart, restrict
primary installation to [0, 0x80000), require full JTAG readback, then
cold SPI boot with probes disconnected and independent native comparison
from claimed idle FWTF revision 0002 before separately authorizing runtime
at 0x201000.

Persistent boot and read-only BRAM qualification do not qualify blank
erase, programming or SRAM evidence acquisition. No physical blank-flash
qualification has been completed.
